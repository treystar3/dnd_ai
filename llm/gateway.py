"""The one way the game asks the model (through llm/backend.py, whatever source answers there).

Every call is schema-constrained, validated, retried on failure, and logged.
On a failed validation the model is shown its answer and the reason it was
rejected, so the retry can fix the specific problem.
Callers get a validated proposal object or an LLMError, never raw text.
"""

import contextlib
import dataclasses
import hashlib
import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

import config

from core import paths
from core.interrupts import Interrupt   # (f449) an exception raised on purpose (a replay parted) is never a failed try
from llm.errors import Cancelled, Failure, LLMError   # (f514) the classes live where importing them starts nothing; LLMError stays here


_writes = 0                                     # rows written to the call log this session (trim_log counts them)
SYSTEM_PREVIEW = 300
from llm.sampling import RETRY_TEMPERATURE_STEP, shifted   # (f515) one sampling, worked out in llm/sampling.py; these names stay here

T = TypeVar("T", bound=BaseModel)


# (f516) What a failed try of each kind does: whether it ends the tries, whether the turn's budget is charged for it. A deadline ends the
# tries (a second request to a stalled server only queues behind the first); the server's failure is one failed try, charged, and the
# next goes; a server that cannot be reached, or a model still loading, ends the tries and costs nothing (f522 restarts the child); a
# request refused before it was read (too big for the context, or one the server calls invalid) ends the tries, costs nothing, and is
# filed apart from an outage (refusals: request_refused). Anything else the call raises is "the call failed", one failed try, charged,
# as before (f449). A cancel never gets here: it is an Interrupt (llm/backend.py _cancelled).
ENDS = frozenset({"deadline", "unreachable", "loading", "too_big", "invalid"})
FREE = frozenset({"unreachable", "loading", "too_big", "invalid"})
REFUSED = frozenset({"too_big", "invalid"})


def failed_try(e: BaseException, limit) -> tuple[str, str]:
    """(f516) A failed try's kind ('' for anything that is no Failure) and the words the logs give it. A Failure read from a plain error
    (llm/backend.py failure_of: a ConnectionError raised on purpose) is worded from that error, as it always was."""
    from llm import backend
    f = backend.failure_of(e)
    if f is None:
        return "", f"the call failed: {type(e).__name__}: {str(e)[:200]}"
    kind, kind_name = f.kind, (f.legacy or ("", ""))[0]
    text = (f.legacy or ("", f.detail))[1]
    if kind == "cancelled":
        return kind, f.detail or "cancelled"
    if kind == "deadline":                          # (f518, f532) worded from the turn's limit when the try had one: a source keeps the
        on_limit = limit is not None and not f.legacy    # limit itself; a replayed pair of the old client's is worded as the client's own
        return kind, timeout_words(limit, on_client=on_limit)
    if kind == "server":
        return kind, f"the model server failed: {text[:200] or kind_name or 'no reason given'}"
    if kind in ("unreachable", "loading"):
        return kind, f"the model server {'could not be reached' if kind == 'unreachable' else 'was still loading the model'}" \
                     + (f": {f.detail[:200]}" if f.detail else "")
    if kind in REFUSED:
        return kind, ("the request was refused before it was read: "
                      + ("too big for the model's context" if kind == "too_big" else "the server called it invalid")
                      + (f" ({f.detail[:200]})" if f.detail else ""))
    return kind, f"the call failed: {kind}: {f.detail[:200]}"


FALLBACKS: list[str] = []          # every task that gave up and left its caller to written lines, in order (the live check reads this)
OUTCOMES: list[tuple[str, bool, int]] = []      # (task, succeeded, attempts used), the most recent few hundred, for anyone measuring
TALLY: dict[str, dict[str, int]] = {}           # task -> {calls, failed, attempts} for the whole session (engine/turnlog.py writes it out)
CHECKED: dict[str, int] = {"told": 0, "phantom": 0, "spoken": 0, "stiff": 0, "purse": 0, "bracketed": 0}   # (f719) passages and spoken replies checked, and those sent back once
_TASK = threading.local()                       # (f468) the task the calling thread is making a call for (the recorder files it with the call)
_SEEN = {"input": None, "count": {}}             # (f585) this input's calls so far, by task: each call's place among its task's
_SEEN_LOCK = threading.Lock()


def request_seed(key: str, task: str, place: int, attempt: int) -> int | None:
    """(f585) A live call's seed: a hash of the campaign's seed and count of inputs (the streams' key, engine/streams.py, less the line
    typed), the task, the call's place among this input's calls of that task, and the try. A hash, never a draw: no die moves. None
    outside a campaign: the server draws its own. It narrows the noise between two runs on one card; it does not end it."""
    parts = (key or "").split(":", 2)
    if len(parts) < 2 or not parts[0].lstrip("-").isdigit() or not parts[1].isdigit():
        return None
    text = f"{parts[0]}|{parts[1]}|{task}|{int(place)}|{int(attempt)}"
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big") & 0x7FFFFFFF


def _mends() -> int:
    """(f587) Names mended so far: a told name written a letter off, a misspelt speaker."""
    from engine import names
    return names.REPAIRS["name"] + names.REPAIRS["speaker"]


def _mended(task: str, result: T, what: str, mend) -> T:
    """One mend of an answer already taken, whole or not at all: made on a copy, and the copy given back only when the mend ran through.
    A fault leaves the answer as it stood, written down once (crashlog.carried), and never costs it; a cancel goes on up."""
    from engine import crashlog
    with crashlog.carried(f"the gateway's mend of the {what} in a taken answer: {task}"):
        copy = result.model_copy(deep=True)
        mend(copy)
        return copy
    return result


def _place(task: str) -> tuple[str, int]:
    """(f585) This input's key and this call's place among its task's calls; counted per task, so another thread's call of another task
    (the background's) never shifts it, and from nothing at every input begun, so a line given back and typed again meets its seeds."""
    from engine import streams
    with _SEEN_LOCK:
        key, now = streams.key(), (streams.key(), streams.BEGUN)
        if _SEEN["input"] != now:
            _SEEN["input"], _SEEN["count"] = now, {}
        n = _SEEN["count"].get(task, 0)
        _SEEN["count"][task] = n + 1
    return key, n


def timeout_words(limit, on_client: bool = False) -> str:
    """(f493) A timed-out try, by the limit it had: the turn's time left when the budget's limit cut it (the source keeps the limit,
    llm/llama.py Server.request), else the source's own (config.REQUEST_TIMEOUT, or a slow machine's hang guard). The post-D night
    logged 'timed out after 120s' for tries cut at the budget's deadline some 44 seconds in."""
    if limit is not None and on_client:
        return f"timed out after {round(float(limit))}s (what was left of the turn's time)"
    from engine import budget
    if budget.SLOW:                                     # (f526) a slow machine's call is cut only at the hang guard
        return "timed out at the slow machine's hang guard"
    return f"timed out after {config.REQUEST_TIMEOUT}s"


def _chars(system: str, user) -> int:
    """(f468) What a call reads, in characters: the budget's price is from text alone."""
    from engine.prompt import Prompt
    return len(system or "") + len(user.render() if isinstance(user, Prompt) else str(user or ""))


def _earlier(turns) -> str:
    """(f1033) The earlier turns of a call as one text: what is counted, and what its key holds."""
    return "\x1e".join(x for pair in turns or () for x in pair)


def shape(system: str, typed, user_text, turns=()) -> dict:
    """(f475) A call's shape, logged beside it and outside its request's hash: what it reads in characters, where they go (the system
    prompt, then each typed part), the tail that changes from call to call (engine/prompt.py tail), and its prompt version, a hash of
    the system text and the layout (version.layout): new wording keeps the layout's half, a reordering moves it."""
    import hashlib
    system = system or ""
    if typed is not None:
        parts, tail, skel = typed.sizes(), len(typed.tail()), typed.skeleton()
    else:
        parts, tail, skel = [], len(str(user_text or "")), ""
    version = hashlib.sha256(system.encode("utf-8")).hexdigest()[:8] + "." + hashlib.sha256(skel.encode("utf-8")).hexdigest()[:6]
    before = sum(len(x) for pair in turns or () for x in pair)                # (f1033)
    return {"chars": len(system) + before + len(str(user_text or "")),
            "sizes": [["system", "", len(system)]] + ([["turns", "", before]] if before else []) + [[k, l, n] for k, l, n in parts],
            "tail_chars": tail, "prompt_version": version}


def _count(name: str, once: set) -> None:
    """(f719) One more passage or spoken reply checked, or sent back: each counted once a call, when it happens, so a call that
    fails after its send-back is still counted."""
    from engine import crashlog
    with crashlog.carried(f"the gateway's count of answers checked: {name}"):     # (f782) a count never costs the answer it counts
        if name not in once:
            once.add(name)
            CHECKED[name] += 1


def _tally(task: str, ok: bool, attempts: int) -> None:
    """Each task's calls, failures and tries, and the last few hundred calls' outcomes. (f782) Never costs the call it tallies."""
    from engine import crashlog
    with crashlog.carried(f"the gateway's tally of calls: {task}"):
        OUTCOMES.append((task, ok, attempts))
        del OUTCOMES[:-500]
        t = TALLY.setdefault(task, {"calls": 0, "failed": 0, "attempts": 0})
        t["calls"] += 1
        t["failed"] += not ok
        t["attempts"] += attempts


class _Shape:
    """(f1218) A plain schema where the interface wants a model's."""

    def __init__(self, schema: dict):
        self.schema, self.__name__ = schema, str(schema.get("title") or "Aside")

    def model_json_schema(self) -> dict:
        return self.schema


_ASIDE = {"top_k": 1, "top_p": 1.0, "min_p": 0.0, "typical_p": 1.0, "repeat_penalty": 1.0, "presence_penalty": 0.0, "frequency_penalty": 0.0,
          "dry_multiplier": 0.0, "xtc_probability": 0.0}         # (f1218) the likeliest answer, with nothing pushed away from it


def aside_of(system: str, user: str, schema: dict | None = None) -> tuple:
    """(f1220) A question aside as the interface takes it: its messages, its shape and its samplers."""
    from llm import sampling
    return ([{"role": "system", "content": system}, {"role": "user", "content": user}], _Shape(schema or {"title": "Pick", "type": "object"}),
            sampling.Sampling(0.0, dict(_ASIDE)))


def aside(task: str, system: str, user: str, *, schema: dict | None = None, pick: str = "", max_tokens: int = 8):
    """(f1218) A question about the game that is no part of it: asked once, on a background lane, and nothing of the turn hangs on the
    answer. So it is in no budget, tally, log of calls or list of fallbacks, and what goes wrong with it is the asker's to carry.
    An answer in `schema`'s form, or one of `pick`'s (a grammar) with its odds."""
    from llm import backend
    if backend.current_lane() != "background":
        raise RuntimeError(f"{task}: a question aside is asked beside the turn, never in it")
    with backend.task(task):
        return backend.chat(*aside_of(system, user, schema), max_tokens, pick=pick)


def choose(task: str, system: str, user: str, words: list[str]) -> str:
    """(f1237) One of `words`, picked by the model in the turn (a question aside is asked beside it): asked, budgeted and logged as
    generate's calls are, in the form an aside has. One try, and one more only after a failure of the sending that generate would try
    again; an answer that is none of the words is a failed pick. LLMError when none came: the asker has nothing written to fall back on."""
    from engine import asked, budget, operation
    if asked.wanted(task):
        return asked.call(task, asked.key(task, system, user, "Pick"), lambda: choose(task, system, user, words))
    budget.allow(task, _chars(system, user))
    operation.note_legacy(task)
    from llm import audit, backend
    pick = "root ::= " + " | ".join(f'"{w}"' for w in words)
    messages, form, sampling = aside_of(system, user)
    _TASK.shape = sized = shape(system, None, user)
    _TASK.name = task
    key, place = _place(task)
    answered, failure = False, ""

    def note(raw: str, error: str | None, usage=None) -> None:
        _log(task, attempt, time.perf_counter() - start, messages, raw, error, usage, shape=sized)
        audit.record(task, attempt, time.perf_counter() - start, messages, raw, error, None, config.MODEL)

    with backend.task(task):
        for attempt in range(2):
            start, limit = time.perf_counter(), budget.deadline()
            sampling = dataclasses.replace(sampling, seed=request_seed(key, task, place, attempt))
            _TASK.seed = sampling.seed
            try:
                reply = backend.chat(messages, form, sampling, 4, deadline=limit, pick=pick)
            except Interrupt:
                raise
            except Exception as e:
                failure, what = failed_try(e, limit)
                if failure == "cancelled":
                    raise Cancelled(what) from e
                if failure not in FREE:
                    budget.charge(task, _chars(system, user))
                note("", what)
                if failure in ENDS:
                    break
                continue
            raw, answered = (reply.text or "").strip(), True
            budget.charge(task, _chars(system, user), len(raw), budget.cached_share(reply.usage))
            what = None if raw in words else "the pick is none of the answers"
            note(raw, what, reply.usage)
            if what is None:
                _tally(task, True, attempt + 1)
                return raw
            break
    _tally(task, False, attempt + 1)
    from engine import refusals                            # counted with the night's, as a failed generate is
    refusals.note("bad_answer" if answered else "request_refused" if failure in REFUSED else "model_down", task, f"{what}; the question was asked again")
    raise LLMError(f"{task}: no pick after {attempt + 1} {'try' if not attempt else 'tries'}: {what}")


def generate(
    task: str,
    system: str,
    user,
    schema: type[T],
    temperature: float = config.DEFAULT_TEMPERATURE,
    retries: int = 2,
    validation_context: dict | None = None,
    max_tokens: int = config.MAX_TOKENS,
    relaxed_context: dict | None = None,
    _quiet: bool = False,
    *,
    outside: bool = False,
    turns: list[tuple[str, str]] = (),
) -> T:
    """`user` is a string, or an engine.prompt.Prompt of typed parts; with a Prompt, any speech in the answer (a schema's spoken()) is checked
    for words lifted from the instructions. With relaxed_context, a call that fails every try is made once more under those looser checks
    (the repetition guard off, say) before giving up: the fallback ladder every speaker shares.
    (f468) The turn's budget is asked first (engine/budget.py allow): a call it does not allow raises its own error, a kind of LLMError
    so the site's fallback stands, that is no failure of the model's (no fallback counted, no refusal filed, no tally).
    (f1033) turns: earlier (asked, answered) pairs sent between the system message and the request; none, the messages are as ever."""
    from engine import asked, budget, operation
    if asked.wanted(task):                          # (f485) an operation needs it: asked outside its transaction, and the operation run again
        from engine.prompt import Prompt
        read = user.render() if isinstance(user, Prompt) else str(user)
        k = asked.key(task, system, f"{_earlier(turns)}\x1e{read}" if turns else read, getattr(schema, "__name__", ""))      # (f1033)
        from engine import hygiene, purse
        seen = purse.reading() if task in hygiene.NARRATOR else None   # (f806) what its operation moved, before the stand-down takes it back
        return asked.call(task, k, lambda: purse.held(seen, lambda: generate(task, system, user, schema, temperature, retries,
                                                                             validation_context, max_tokens, relaxed_context, _quiet,
                                                                             turns=turns)),
                          outside=outside)  # (c158) A checked page may need the ordinary narrator before its action can be committed.
    budget.allow(task, _chars(system, user) + len(_earlier(turns)))
    operation.note_legacy(task)                     # (f470) made inside an operation's transaction: the ratchet's residue
    from llm import backend
    try:
        with backend.task(task):                    # (f536) the source may place the call by its task (the understanding's own slot)
            return _generate(task, system, user, schema, temperature, retries, validation_context, max_tokens, turns)
    except LLMError as e:
        again = (getattr(e, "failure", "") in ("unreachable", "loading", "thought_out") or getattr(e, "transport", False)
                 or (getattr(e, "failure", "") in REFUSED and getattr(e, "whole", True)))
        if relaxed_context is not None and not again:   # (f516) nothing there to read it, or the request as first made refused before it
            try:                                        # was read (too big, invalid), is refused again; a retry refused for the draft it
                                                        # carried is not, so the request as first made goes once more; (f527) nor after a
                                                        # transport failure on any try (the server, a timeout): looser checks mend no outage
                if "given_also" in (validation_context or {}) and "given_also" not in relaxed_context:
                    relaxed_context = {**relaxed_context, "given_also": validation_context["given_also"]}   # (f940) looser, never told less
                with backend.task(task), tagged(relaxed=True):    # (f587) logged as the relaxed try it is: never a first try
                    return _generate(task, system, user, schema, temperature, 1, relaxed_context, max_tokens, turns)
            except LLMError:
                pass
        if not _quiet:
            FALLBACKS.append(task)
            del FALLBACKS[:-200]
            try:
                from engine import refusals
                if getattr(e, "failure", "") in REFUSED:          # (f516) the request itself, not the model or the server
                    refusals.note("request_refused", task, "the request was refused before it was read; a written fallback was used")
                elif getattr(e, "transport", True):               # (f449) two different troubles, two kinds: the owner's log filed a refused line as an outage
                    refusals.note("model_down", task, "the model server failed or timed out; a written fallback was used")
                else:
                    refusals.note("bad_answer", task, "every answer was refused; a written fallback was used")
            except Exception:
                pass
        raise


def _generate(task, system, user, schema, temperature, retries, validation_context, max_tokens, turns=()):
    from engine.prompt import Prompt, copied
    from llm import audit
    from llm import plain as _plain
    typed = user if isinstance(user, Prompt) else None
    pf = _plain.field_for(task, schema)                  # (f793) the prose field a plain-text answer fills; '' asks for JSON
    if pf:
        system = _plain.system_for(system)
    messages = [
        {"role": "system", "content": system},
        *({"role": role, "content": text} for pair in turns or () for role, text in zip(("user", "assistant"), pair)),     # (f1033)
        {"role": "user", "content": typed.render() if typed else user},
    ]
    first, request = len(messages), messages[-1]["content"]                # (f1033) the request as first made, and what it asks
    earlier = {"turns": first - 2} if first > 2 else {}
    last_error: Exception | None = None
    _TASK.shape = form = shape(system, typed, request, turns)      # (f475) logged with every attempt; the recorder keeps it too

    from llm import backend, sampling
    plan = sampling.resolve(task, temperature)                  # (f515) the task's sampling, its ceiling and its shifts, once
    said = []                                   # (f447) the complaints so far: the same one twice running ends the tries
    phantom_sent = False                        # (f701) a passage sent back once already for a creature not here
    purse_sent = False                          # (f797) ...or for coin the purse does not show moving
    stiff_sent = False                          # (f714) speech sent back once already for reading stiff
    counted: set = set()                        # (f719) what this call has added to CHECKED
    transport = False                           # (f449) whether the call itself failed (a timeout, the server), as against every answer refused
    failure = ""                                # (f516) the last try's failure kind, '' when it was answered (and the answer refused)
    from engine import budget
    _TASK.name = task
    key, place = _place(task)
    for attempt in range(retries + 1):
        start = time.perf_counter()
        mended = _mends()                       # (f587) the names this try's answer has mended, counted if it is taken
        chars = sum(len(str(m.get("content") or "")) for m in messages)           # (f468) what this attempt reads: a retry reads the draft too
        limit = budget.deadline()                                               # (f493) the limit this try had, for its message
        try:                                                                      # (f515) through the game's own interface; until f528
            samp = plan.at(attempt)
            samp = dataclasses.replace(samp, seed=request_seed(key, task, place, attempt))           # (f585) this try's own seed
            _TASK.seed = samp.seed
            reply = backend.chat(messages, schema, samp, max_tokens, deadline=limit, plain=pf)   # its source sends today's request
        except Interrupt:
            raise                                                   # (f449) stopped on purpose (a replay parted), (f516) or cancelled: never a failed try
        except Exception as e:
            # A timeout, a dropped connection, a server error (a 500 when the model hits its own repeat limit) or a server that
            # cannot be reached at all (llama-server restarting, llm/runtime.py) is one failed attempt,
            # not the end of the game: the next try goes out warmer, and the turn rolls back if every try fails (f370). (f449) So is
            # anything else the call raises: on the owner's night of 2026-11-01 the third try failed in a way the list here did not name,
            # and the error climbed out of the turn and ended the game. And one timeout ends the tries: a second request to a stalled
            # server only queues behind the first (two tries cost four minutes of waiting), so the turn rolls back at the first.
            # (f516) Each on its kind (ENDS, FREE above); the old client's errors read exactly as they did.
            failure, what = failed_try(e, limit)
            if failure == "cancelled":
                raise Cancelled(what) from e
            if failure not in FREE:
                budget.charge(task, chars)                          # (f468) a try that failed cost what it would have written
            last_error = e.__cause__ if isinstance(e, Failure) and e.legacy and e.__cause__ is not None else e   # the client's own error kept
            transport = transport or failure not in REFUSED
            _log(task, attempt, time.perf_counter() - start, messages, "", what, shape=form, **earlier)
            audit.record(task, attempt, time.perf_counter() - start, messages, "", what, typed, config.MODEL, **earlier)
            _debug(f"{task} (attempt {attempt + 1}): {what}")
            if failure in ENDS:
                break
            continue
        failure = ""
        raw = (reply.text or "").replace("\ufffd", "-")                    # a broken character from the model becomes a dash
        elapsed = time.perf_counter() - start
        usage = reply.usage
        thinking = bool(getattr(plan.at(attempt), "think", None))  # (f533) a task chosen to think (config.THINK_TASKS)
        written = len(raw)
        if thinking and (usage or {}).get("out"):                   # (f533) its thinking is written too: priced from the tokens the server
            written = max(written, int(usage["out"] * float(budget.B.get("chars_per_token") or 4)))   # counted (a replay has them recorded)
        budget.charge(task, chars, written, budget.cached_share(usage))   # (f468) every attempt is charged, a rejected draft too (decision 9);
                                                                    # (f538) the prompt the server reused from its cache is not

        if reply.finish == "length" and (usage or {}).get("full"):
            # (f516) a full slot (the request and its answer filled the context, f521): the request was too big, not the answer long. No
            # cut-off retry is sent, and nobody is told they went round in circles. The try is charged above: it ran.
            failure = "too_big"
            last_error = Failure("too_big", "the request and its answer filled the model's context")
            what = "the request was too big: it and its answer filled the model's context"
            _log(task, attempt, elapsed, messages, _cut_answer(raw), what, usage, shape=form, **earlier)
            audit.record(task, attempt, elapsed, messages, raw, what, typed, config.MODEL, **earlier)
            break
        if reply.finish == "length" and thinking and not raw.strip():
            # (f533) the thinking used all the room before the answer began. Telling it to shorten its fields would not reach the
            # thinking, and the next try would think as long again: the tries end here, with the reason named.
            failure = "thought_out"                                     # read by generate(): no relaxed retry, which would think as long
            last_error = LLMError("the thinking used all the room before the answer began")
            what = "the thinking used all its room before the answer began"
            _log(task, attempt, elapsed, messages, "", what, usage, shape=form, **earlier)
            audit.record(task, attempt, elapsed, messages, "", what, typed, config.MODEL, **earlier)
            break
        if reply.finish == "length":
            last_error = LLMError("cut off at the length limit")
            reason = cut_off_reason(task, schema, max_tokens)
            _log(task, attempt, elapsed, messages, _cut_answer(raw), reason, usage, shape=form, **earlier)
            audit.record(task, attempt, elapsed, messages, raw, reason, typed, config.MODEL, **earlier)
            if said and said[-1] == reason:
                break
            said.append(reason)
            again = _plain.CUT if pf else "Respond again with the complete JSON."          # (f793) a plain passage is asked for as one
            messages = messages[:first] + [{"role": "user", "content": f"Your last answer was rejected: {reason} {again}"}]
            continue

        try:
            if pf:                                                              # (f793) a passage in its shape, wrapped into its contract
                misshapen = _plain.shape_problem(raw, task)
                if misshapen:
                    raise _plain.Shape(misshapen)
                result = _plain.wrap(schema, pf, raw, validation_context)
            else:
                result = schema.model_validate_json(raw, context=validation_context)
            from engine import hygiene
            as_written = result
            if any("\\" in s for s in hygiene.prose_of(result)):           # (f837) before any check reads it: an escape never costs the passage
                result = _mended(task, result, "escapes", lambda r: hygiene.unescape_answer(task, r))
            unescaped = result
            from engine import guard
            if guard.guarded(task) and any("_" in s for s in hygiene.prose_of(result)):     # (f920) nor a word joined with an underscore
                result = _mended(task, result, "ids",
                                 lambda r: hygiene.unjoin_answer(task, r, f"{system}\n{request}", hygiene.field_names(schema)))
            reason = ""
            if hasattr(result, "spoken"):
                from engine import truth
                given = system + "\n" + request + "".join("\n" + str(x) for x in (validation_context or {}).get("given_also", ()))   # (f486)
                known = (validation_context or {}).get("known", ())
                from engine import quirks
                from llm.contracts import bracket_reason
                for who, text in result.spoken():
                    if quirks.acts_in(text, spans=bool(getattr(type(result), "SPEECH", False))):                    # (f848, f913) a stage direction in brackets, whole or leading or trailing, is read on the page as a deed, never said
                        reason = f"{(who + ': ') if who else ''}{bracket_reason(type(result))}"
                        _count("bracketed", counted)
                        break
                    lifted = copied(text, system, typed) if typed is not None else ""
                    if lifted:
                        reason = (f"{(who + ': ') if who else ''}'{lifted}' is the instructions' own wording; they describe how to speak and are "
                                  "never lines to say. Say it in your own words")
                        break
                    wrong = truth.check_speech(text, given, known)          # (f315) nothing named that the speaker was not told of
                    if wrong:
                        reason = f"{(who + ': ') if who else ''}{wrong}"
                        break
            if not reason:                                                       # (f364) the content guard: the line the game draws
                from engine import guard
                if guard.guarded(task):
                    alien = guard.foreign(guard.strings_of(result), system + "\n" + str(request))   # (f390) another alphabet
                    cat, hit = ("script", alien) if alien else guard.check(guard.strings_of(result))
                    if not cat:                                                  # (f391) the machinery in the prose: JSON, codes, 'the player'
                        from engine import hygiene
                        kind, found = hygiene.problem(task, result)
                        if kind:
                            reason = f"{hygiene.reason(kind)} (not '{found}')"
                        elif not phantom_sent and attempt < retries:     # (f701) a creature or (f1058) a person not here: sent back once, never the telling lost
                            from engine import phantoms
                            if task in hygiene.NARRATOR:
                                _count("told", counted)
                            if ghost := phantoms.problem(task, _told(result), str(request)):
                                reason, phantom_sent = ghost, True
                                _count("phantom", counted)
                    if cat:
                        reason = f"{guard.script_reason() if cat == 'script' else guard.reason(cat)} (not '{hit}')"   # (f370) the word named, or the model writes it again
                        try:
                            from engine import refusals
                            refusals.note("guarded", task, f"{cat}: {hit}")
                        except Exception:
                            pass
            if not reason and not purse_sent and attempt < retries:              # (f797) coin told moving that the purse did not
                from engine import hygiene, purse
                miss = purse.found(task, _told(result))
                if miss:
                    reason, purse_sent = miss, True
                    _count("purse", counted)
            speaks = getattr(result, "REPLY", False) or getattr(result, "SPEAKS", False)        # (f714) a person's speech, never the world's prose
            relaxed = bool((getattr(_tag, "fields", None) or {}).get("relaxed"))              # ...and never again on the looser last pass
            if not reason and not stiff_sent and not relaxed and attempt < retries and speaks:   # stiff speech: sent back once,
                from engine import budget, hygiene                                                      # only when the turn has room for it
                easy = set((validation_context or {}).get("uncontracted_ok", ()))
                if budget.room_for_passage():
                    _count("spoken", counted)
                    if any(hygiene.stiff_speech(text) for who, text in result.spoken() if who not in easy):
                        reason, stiff_sent = hygiene.stiff_reason(), True
                        _count("stiff", counted)
            if not reason:
                _log(task, attempt, elapsed, messages, raw, None, usage, shape=form, **earlier)
                audit.record(task, attempt, elapsed, messages, raw, None, typed, config.MODEL, **earlier)
                from engine import guard, hygiene, names
                if as_written is not unescaped:                          # (f837) the escapes counted on an answer taken, as dashes are
                    hygiene.REPAIRS["backslash"] += sum(a != b for a, b in zip(hygiene.prose_of(as_written), hygiene.prose_of(unescaped)))
                hygiene.count_mends("joined", unescaped, result)         # (f920) ...and the joined words, apart from a leak the screen mends ("id")
                result = _mended(task, result, "dashes", lambda r: hygiene.undash_answer(task, r))   # (f396, f403) no dashes in the story
                try:
                    if guard.guarded(task):                              # (f412) a name it was told, written wrong ('Zorra' for Zurra)
                        named_in = system + "\n" + str(request)
                        result = _mended(task, result, "names", lambda r: names.mend_answer(r, named_in))
                finally:
                    if _mends() > mended:                                # (f782) the names the mend found, whether or not it ran through
                        names.BY_TASK[task] += _mends() - mended         # (f587) per task, for A1
                _tally(task, True, attempt + 1)                          # (f782) after the mends: a call cancelled inside one is no success
                return result
            last_error = LLMError(reason)
        except _plain.Shape as e:
            reason = str(e)
            last_error = LLMError(reason)
        except ValidationError as e:
            reason = _summarize(e)
            last_error = LLMError(reason)               # (f738) the words, not the error: a contract's refusal held would pin the line's stack
            from llm.contracts import BRACKETED
            if BRACKETED in reason:
                _count("bracketed", counted)            # (f848) a contract's own refusal of a paragraph wholly in brackets
        _log(task, attempt, elapsed, messages, raw, reason, usage, shape=form, **earlier)
        audit.record(task, attempt, elapsed, messages, raw, reason, typed, config.MODEL, **earlier)
        _debug(f"rejected {task} (attempt {attempt + 1}): {reason[:200]}")
        if said and said[-1] == reason:         # (f447) told the same thing twice and it answered the same way: a third try is wasted time
            break
        said.append(reason)
        messages = messages[:first] + [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": f"That answer was rejected: {reason}\n{_plain.AGAIN if pf else 'Fix this and respond again with the complete JSON.'}"},
        ]

    _tally(task, False, attempt + 1)
    err = LLMError(f"{task}: no valid response after {attempt + 1} attempts")
    err.transport = transport                   # (f449) read by generate(): a server down is not the same refusal as every answer refused
    err.failure = failure                       # (f516) ...and a request refused before it was read is neither
    err.whole = len(messages) == first              # (f516) whether that last try was the request as first made, or a retry carrying its draft
    err.speech = bool(getattr(schema, "REPLY", False))      # (f644) the words that did not come were someone's reply to the player
    raise err from last_error


def _debug(message: str) -> None:
    """A rejection, shown in debug mode as it happens (the audit log keeps the whole of it)."""
    from engine import actor
    if not actor.prefs().debug:
        return
    try:
        from ui import console
        console.debug(message)
    except Exception:
        pass


def _summarize(e: ValidationError) -> str:
    parts = []
    for err in e.errors():
        loc = ".".join(str(x) for x in err["loc"])
        msg = err["msg"].removeprefix("Value error, ")
        parts.append(f"{loc}: {msg}" if loc else msg)
    return "; ".join(parts)[:1500]


def _told(result) -> str:
    """The prose the narrator's checks read: (f1033) of a passage with words said aloud in it, what is told around them (its told())."""
    from engine import hygiene
    return result.told() if hasattr(result, "told") else " ".join(hygiene.prose_of(result))


def _compact(messages: list[dict], turns: int = 0) -> list[dict]:
    """Shorten system prompts for the log; they are the same on every call and make up most of its size. Kept whole under
    config.LOG_FULL_PROMPTS or config.KEEP_FULL_LOGS (f907)."""
    if config.LOG_FULL_PROMPTS or config.KEEP_FULL_LOGS:
        return messages
    out = []
    for i, m in enumerate(messages):
        if m["role"] == "system" and len(m["content"]) > SYSTEM_PREVIEW:
            out.append({"role": "system", "content": m["content"][:SYSTEM_PREVIEW] + " [...shortened in log]"})
        elif m["role"] == "assistant" and i > turns:                # (f1033) an earlier turn's answer was sent, and stands nowhere before
            out.append({"role": "assistant", "content": "[previous answer - see the entry before this one]"})
        else:
            out.append(m)
    return out


def _cut_answer(raw: str) -> str:
    """A cut-off answer as the call log keeps it: whole under config.KEEP_FULL_LOGS (f907), else its first 2000 characters."""
    return raw if config.KEEP_FULL_LOGS else raw[:2000]


def trim_log(path: Path | None = None) -> None:
    """Keep the log small: past LOG_MAX_MB, keep only the most recent LOG_KEEP_ENTRIES entries; none is cut under
    config.KEEP_FULL_LOGS (f907). (f566) Never raises: a trim the system refuses (another process holding the log, or trimming it too)
    is left for the next one, the log whole and no temp behind."""
    if config.KEEP_FULL_LOGS:
        return                                                        # (f907) playtesting keeps every log whole for training
    path = path or paths.written(config.LOG_PATH)                     # (f779) in the one logs folder
    tmp = path.with_name(f"{path.stem}.{os.getpid()}.{threading.get_ident()}.tmp")   # (f566) its own temp, never another trim's
    try:
        limit = config.LOG_MAX_MB * 1024 * 1024
        if not path.is_file() or path.stat().st_size <= limit:
            return
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        keep = lines[-config.LOG_KEEP_ENTRIES:]
        tmp.write_text("\n".join(keep) + "\n", encoding="utf-8", newline="\n")
        tmp.replace(path)
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


_log_lock = threading.Lock()


def cut_off_reason(task: str, schema, max_tokens: int) -> str:
    """(f433) What an answer cut off at its token ceiling is told on the retry. The owner: "No length limits on the narrator or the
    speakers" (GOALS.md, f375). The narrator and every speaker write under the runaway ceiling (PROSE_MAX_TOKENS), which no passage that
    holds what its moment holds comes near, so an answer cut off there went round in circles: it is told that, and never to be short,
    which was a length limit by the back door. A narrator's task, or any answer someone speaks in (a schema with spoken()), is told the
    same under a lower ceiling. Only the engine's own structured calls (reading a line, authoring records) are still asked to keep fields
    short so the JSON closes."""
    from engine import hygiene
    if task == "interpret_action":
        return "the reading was cut off before the JSON was finished. Include every action and omit unused optional fields."
    if max_tokens >= config.PROSE_MAX_TOKENS or task in hygiene.NARRATOR or hasattr(schema, "spoken"):
        return "the answer ran on until it was cut off, which means it went round in circles. Say what the moment holds once, then stop."
    return "the answer was cut off before the JSON was finished. Keep every field short."


_tag = threading.local()


@contextlib.contextmanager
def tagged(**fields):
    """(f385) Fields added to every call logged inside: a rewrite says it is one, and why, so its draft (the call before it, same task)
    reads as replaced in logs/llm_calls.jsonl."""
    before = getattr(_tag, "fields", None)
    _tag.fields = {**(before or {}), **fields}
    try:
        yield
    finally:
        _tag.fields = before


def _log(task, attempt, elapsed, messages, raw, error, usage=None, shape=None, turns=0):
    """One try's row in the call log (config.LOG_PATH). (f566) Never fails the call it records: (f782) a write the system refuses is
    only counted, any other fault is written down once (crashlog.carried), and a character the file cannot hold (half a surrogate pair)
    is written as its escape."""
    global _writes
    from engine import crashlog
    with crashlog.carried(f"the model's call log, a try's row: {task}", quiet=(OSError,)):
        path = paths.written(config.LOG_PATH)                         # (f779) in the one logs folder
        from engine import actor
        from llm import audit
        entry = {
            "time": datetime.now(timezone.utc).isoformat(),
            "turn": audit.current_turn(),                   # joins this call to its row in the turn log (engine/turnlog.py)
            "actor": actor.who(),                           # (f629) who the call was made for: the bound actor, none on a thread beside the turn
            "task": task,
            "model": config.MODEL,
            "attempt": attempt,
            "seconds": round(elapsed, 2),
            "messages": _compact(messages, turns) if turns else _compact(messages),
            "raw": raw,
            "error": error,
        }
        if usage:
            entry["tokens"] = usage                         # what the call cost the model (tools/latency.py reads these)
        if shape:
            entry.update(shape)                             # (f475) chars, sizes, tail_chars, prompt_version: the prompt's shape, measured
        entry.update(getattr(_tag, "fields", None) or {})
        if getattr(_TASK, "seed", None) is not None:
            entry["seed"] = _TASK.seed                      # (f585) the try's seed, kept with it (never in a recording's fingerprint)
        with _log_lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8", errors="backslashreplace", newline="\n") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            _writes += 1
            if _writes % 50 == 1:
                trim_log(path)
