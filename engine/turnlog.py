"""The turn log: one row for every line the player typed, whoever handled it, and a summary of the session at the end.

A typed line is read by the model (the interpreter) or claimed before it reaches the model by one of the intercepts in
scenes/world.py handle(): a companion's errand answered, a companion addressed by name, a camp, a trial, a way out of town. Only the
interpreted lines used to be logged (by the audit, logs/turns.jsonl), so a line an intercept took left no trace. Now every typed
line is one row here with `handled_by` naming what took it, and an interpreted line carries every interpreter call made for it in
full (the request as the model saw it, the catalogues shown and left out, the plan read back), keyed by `turn` so it joins
logs/llm_calls.jsonl and the audit file. tools/replay.py --promote turns such a row into a replay case without loss.

The session summary (logs/sessions.jsonl, one line per session): how many lines each handler took, every model task's calls,
failures and attempts (llm/gateway.py TALLY), the written fallbacks used, and the refusals by kind. A change to the interpreter is
measured against these over real play, not against a feeling.

Both files are trimmed like the others (config.LOG_MAX_MB, LOG_KEEP_ENTRIES), so a long campaign never grows them without bound,
unless config.KEEP_FULL_LOGS (f907).

(f385) A row is written when its turn ends, with what the turn showed the player (`shown`: every passage, speech, note, ledger line
and question asked back, in order, with its kind), when the turn began (`started`) and how long it took (`turn_seconds`), and any
passage written twice (`rewrites`: why, and whether the draft or the rewrite was shown). Without them the third playthrough's logs
could not say what the player saw: notes, coins and refusals were missing, and a turn with two narration calls did not say which one
was printed. A # command or pane button that changed something (the clock, the place, the coin) or told the player anything in the
story's column is a row too, `handled_by: "command"`; a pane that only redraws a view is not: a pinned pane re-runs its command after
every turn, and those are not things the player did.

(f633) The turn being played and the count of things shown are the turn's registers (engine/actor.py Registers)."""
from __future__ import annotations

import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import config
from core import paths
from engine import actor, crashlog

COUNTS: dict[str, int] = {}          # handled_by -> lines this session
_writes = 0
_lock = threading.Lock()
_beside_lock = threading.Lock()                # (f1220) the files beside it
SHOWN_KINDS = {"narrate": "narration", "say": "speech", "npc_says": "speech", "dialogue": "speech", "note": "note", "wait": "wait",
               "ledger": "ledger", "combat_numbers": "numbers", "inventory_observation": "inventory"}
FIRST_RESULT, FIRST_RESULT_BY = "first_result", "first_result_by"   # (f821) a harness row's fields: seconds to the first result, what it was
PANE_DRAWN, PANE_HANDED = "pane_drawn", "pane_handed"                # (f821) the fight pane's state as the channel answered: drawn, or only handed
RESULTS = ("note", "ledger", "combat_numbers", "combat_panel", "legendary_reveal", "combat_state")   # (f821) what can show a result
PROSE = ("narration", "speech")                                      # (f821) the shown kinds that are first_word's, not a result's


def enabled() -> bool:
    return bool(config.TURN_LOG)


def path() -> Path:
    return paths.written(config.TURN_LOG_PATH)                                       # (f779) in the one logs folder


def _head() -> dict:
    """(f629) How every row begins: when, and who acted (the bound actor, engine/actor.py who)."""
    return {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "actor": actor.who()}


def record(turn: int, text: str, handled_by: str, **fields) -> None:
    """One typed line: `handled_by` is the intercept that took it ("errand", "trial", "camp", "exit"...), "combat" in a
    fight, or "interpret" when the model read it (then the audit's fields and every interpreter call ride along)."""
    COUNTS[handled_by] = COUNTS.get(handled_by, 0) + 1
    if not enabled():
        return
    entry = {**_head(), "turn": turn, "handled_by": handled_by, "text": text, **fields}
    playing = actor.registers().open_turn
    if playing is not None:
        playing["rows"].append(entry)
        return
    _write(entry)


def repair_noted(note: dict) -> None:
    """(f844) A note a step makes of the line's reading while it runs, put with the repairs of the line's interpreted row (written
    before its steps run), so a later count finds it there."""
    playing = actor.registers().open_turn
    rows = [r for r in (playing or {}).get("rows", []) if isinstance(r.get("repairs"), list)]
    if rows:
        rows[-1]["repairs"] = [*rows[-1]["repairs"], note]


def beside(name: str) -> Path:
    """(f1219) A file of its own beside the turn log, for what is learned of an input after its own row was written."""
    return path().with_name(name)


def add_beside(to: Path, entry: dict) -> None:
    """(f1220) A row in such a file, from a thread beside the turn: under a lock of its own, so that its trimming holds up no turn."""
    try:
        to.parent.mkdir(parents=True, exist_ok=True)
        with _beside_lock:
            with to.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
            _trim(to)
    except OSError:
        pass


def _write(entry: dict) -> None:
    global _writes
    try:
        p = path()
        p.parent.mkdir(parents=True, exist_ok=True)
        with _lock:
            with p.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
            _writes += 1
            if _writes % 50 == 1:
                _trim(p)
    except OSError:
        pass


def begin(taps: bool = False) -> None:
    """(f385) A turn starts: rows wait for its end, and (taps) what the console prints is kept for them."""
    if taps:
        tap()
    mine = actor.registers()
    mine.first_result = None                                   # (f821) each input stamps its own
    mine.open_turn = {"started": datetime.now(timezone.utc).isoformat(timespec="seconds"), "t0": time.perf_counter(), "rows": [],
                      "shown": [], "rewrites": [], "voiced": []}


def end(rolled_back: bool = False, command: dict | None = None, failure: str = "", crash: str = "", stood: str = "", stand_in: bool = False,
        world_failed: list | None = None, budget: dict | None = None, ops: list | None = None, recovered: int = 0, let_go: str = "", kept: str = "",
        deeds: list | None = None) -> None:
    """(f385) The turn is over: its rows are written, the last carrying what was shown, when it began and how long it took. `command`
    is a # command's row (its text, and whether it changed anything), written only when it did something or told the player
    something in the story's column. (f437) `failure`: why a turn rolled back, when a model call it needed failed; the row says the model
    failed, which is never a refusal of what the player typed. (f449) `crash`: the turn rolled back because the game itself raised; the
    row says so (crashed), apart from the model's failures, and logs/crash.log holds the traceback. (f466) `world_failed`: the world's
    own operations of the line that did not stand (kind, error, crash), rolled back alone with the player told nothing; the night's
    counts read them here, apart from the line's own failures. (f468) `budget`: the input's budget as it closed (engine/budget.py last):
    the model time it estimated (budget_seconds, whole), the required path's (required_seconds), the optional tasks it deferred or
    dropped, and the passages told by a stand-in (stand_ins), apart from hesitations and refusals. (f471) `ops`: the line's operations
    [{id, kind, index, state: stood | rolled_back | stand_in}] (scenes/world.py line_record), the key that joins the row to the save's
    record and to the audit log; `recovered`: outcomes told at the load before this input (recover_unshown), never hesitations."""
    mine = actor.registers()
    t, mine.open_turn = mine.open_turn, None
    if t is None or not enabled():
        return
    rows = t["rows"]
    if command is not None:
        told = any(s["kind"] != "note" or not command.get("view") for s in t["shown"])     # a view's own listing is not a thing done
        if not (command.get("changed") or told or crash or world_failed):                  # (f449) a fault always leaves its row
            return
        COUNTS["command"] = COUNTS.get("command", 0) + 1
        rows = rows or [{**_head(), "turn": command.get("turn"), "handled_by": "command", "text": command.get("text", ""),
                         "changed": command.get("changed", [])}]
    if not rows:
        if not t["shown"]:
            return
        rows = [{**_head(), "handled_by": "unrecorded", "text": ""}]
    rows[-1].update(started=t["started"], turn_seconds=round(time.perf_counter() - t["t0"], 2), shown=t["shown"],
                    **({"deeds": deeds} if deeds else {}))
    if t["rewrites"]:
        rows[-1]["rewrites"] = t["rewrites"]
    if t.get("voiced"):
        rows[-1]["voiced"] = t["voiced"]                       # (f1033) how each townsperson's passage ended
    if t.get("observations"):
        rows[-1]["observations"] = t["observations"]
    if stood:
        rows[-1]["stood"] = stood                              # (f463) all, part or none of what the line asked was done (f644: by its operations)
    if stand_in:
        rows[-1]["stand_in"] = True                            # (f464) a passage of the line could not be written; a stand-in told what stood
    if world_failed:
        rows[-1]["world_failed"] = world_failed                # (f466) the world's own operations that did not stand, apart from the line's
    if ops:
        rows[-1]["ops"] = list(ops)                            # (f471) the line's operations and how each ended
    if recovered:
        rows[-1]["recovered"] = int(recovered)                 # (f471) told at the load before this input
    if budget:                                                 # (f468) the budget's own measures, never hesitations
        rows[-1]["budget_seconds"] = int(budget.get("estimated") or 0)
        rows[-1]["required_seconds"] = budget.get("required") or 0
        for k in ("deferred", "dropped", "stand_ins"):
            if budget.get(k):
                rows[-1][k] = list(budget[k])
    if rolled_back or stood == "part":
        if rolled_back:
            rows[-1]["rolled_back"] = True
        if failure:
            rows[-1]["model_failed"] = failure[:200]
        if crash:
            rows[-1]["crashed"] = crash[:200]                  # (f449) the game's own fault, not the model's
    for r in rows:
        if let_go:
            r["let_go"] = let_go                               # (f833) the question the line left unanswered, on whatever row took it
        if kept:
            r["kept"] = kept                                   # (f846) the question the line met and left standing (a command ran beside it)
        _write(r)


def shown(kind: str, text: str) -> None:
    """(f385) Something the player was shown this turn."""
    if not (text or "").strip():
        return
    mine = actor.registers()
    mine.shown += 1
    if mine.open_turn is not None:
        mine.open_turn["shown"].append({"kind": kind, "text": text.strip()})
        if kind in PROSE:
            mine.open_turn["prose"] = True                     # (f821) prose was shown: no result stamps after it


def result_shown(name: str, a: tuple = (), own: bool = True) -> None:
    """(f821) A committed operation hands this call to the page (scenes/world.py release). The first result of one of the player's
    operations, before any prose of the input, stamps the input once, as it is handed: a result line, a refusal's note, a question, the
    fight pane's state. A world operation's call, a pause line, the pane's close, or anything after prose stamps nothing. Prose is any
    call of a story output, empty or not, as a harness counts its first word. A fault here is carried: it never undoes the operation."""
    with crashlog.carried("turnlog.first_result"):             # (f821) an instrument never abandons a commit that stood
        mine = actor.registers()
        t = mine.open_turn
        if not own or t is None or mine.first_result is not None or name not in RESULTS:
            return
        if name == "combat_state" and not (a and a[0] is not None):
            return
        if t.get("prose"):
            return
        mine.first_result = {"at": time.time(), "by": name, **({"drawn": None} if name == "combat_state" else {})}


def _prose_called() -> None:
    """(f821) A story output was called (narration or speech), whatever its words: what a harness counts as the first word."""
    with crashlog.carried("turnlog.first_result"):
        t = actor.registers().open_turn
        if t is not None:
            t["prose"] = True


def _pane_answered(drawn: bool) -> None:
    """(f821) The channel's answer to the pane just handed: whether it drew it (a window) or not (a terminal, a harness)."""
    with crashlog.carried("turnlog.first_result"):
        got = actor.registers().first_result
        if got and got.get("by") == "combat_state" and got.get("drawn") is None:
            got["drawn"] = bool(drawn)


def result_fields(since: float, mine=None) -> dict:
    """(f821) The first result's fields for a harness's turn row: seconds from `since` (the harness's own zero, the one first_word is
    measured from) and what it was, the pane named drawn or only handed by the channel's answer; None for both when the input showed no
    result before its prose, or when the stamp is older than `since` (an input before this one's, which an input that never reached
    play() left standing). `mine`: an actor (engine/actor.py ActorContext) whose registers are read, the bound one's when none is given;
    today every actor shares the process's one set, so it is the acting actor's own once actors have their own."""
    got = (mine.registers if mine is not None else actor.registers()).first_result
    if not got or got["at"] < since:
        return {FIRST_RESULT: None, FIRST_RESULT_BY: None}
    by = got["by"] if got["by"] != "combat_state" else (PANE_DRAWN if got.get("drawn") else PANE_HANDED)
    return {FIRST_RESULT: round(got["at"] - since, 2), FIRST_RESULT_BY: by}


def shown_count() -> int:
    """(f385) Things shown since the start: a turn that moved it not at all said nothing (scenes/world.py turn_ticks)."""
    return actor.registers().shown


def rewrite(task: str, why: list[str], kept: str, cause: str = "") -> None:
    """Record why a rewrite was tried and whether the draft, rewrite or engine result was shown."""
    playing = actor.registers().open_turn
    if playing is not None:
        playing["rewrites"].append({"task": task, "why": why, "shown": kept, **({"cause": cause} if cause else {})})   # (f807) 'failed': the call failed


def voiced(**ended) -> None:
    """(f1033) How one person's passage ended: first, second or draft, and why (npc/voiced.py); (f1054) or, said unasked, written."""
    playing = actor.registers().open_turn
    if playing is not None:
        playing["voiced"].append(ended)


def tap() -> None:
    """(f385) Wraps the story column's outputs so what they print is kept for the turn's row. (f635) On the channel in use: whatever
    answers there now is wrapped (the terminal's, a window's, a test's, a night run's), and only once."""
    from ui import console
    ch = console.channel()
    for name, kind in SHOWN_KINDS.items():
        fn = ch.get(name)
        if getattr(fn, "_turnlog", False):
            continue
        def wrapped(*a, _fn=fn, _name=name, _kind=kind, **k):
            if _name == "inventory_observation":
                visible = _fn(*a, **k)                         # (c190) A disconnected display still owes this private receipt.
                if visible:
                    shown(_kind, visible)
                return visible
            if _kind in PROSE:
                _prose_called()                                # (f821) empty words too, as the harness's first word counts them
            shown(_kind, _shown_text(_name, a, k))
            return _fn(*a, **k)
        wrapped._turnlog = True
        ch.set(name, wrapped)
    fn = ch.get("combat_state")
    if not getattr(fn, "_turnlog", False):
        def pane(*a, _fn=fn, **k):
            drawn = _fn(*a, **k)
            _pane_answered(drawn)                              # (f821) the row tells a pane drawn from one only handed
            return drawn
        pane._turnlog = True
        ch.set("combat_state", pane)


def _shown_text(name: str, a: tuple, k: dict) -> str:
    """The words as the player read them, with the speaker's name."""
    if name == "say":
        text, who = (a + ("", ""))[:2]
        return f"{k.get('speaker', who)}: {k.get('text', text)}" if (k.get("speaker", who)) else str(k.get("text", text))
    if name == "npc_says":
        label, speech, gesture = (a + ("", "", ""))[:3]
        return f'({label} {gesture})\n{label}: "{speech}"' if gesture else f'{label}: "{speech}"'
    if name == "dialogue":
        before, speaker, speech, after = (a + ("", "", "", ""))[:4]
        return "\n".join(x for x in (before, f'{speaker}: "{speech}"', after) if x and x.strip())
    if name == "combat_numbers":
        return "\n".join(str(l) for l in (a[0] if a else k.get("lines", [])))
    if name == "inventory_observation":
        return a[1] if len(a) > 1 else k["terminal"]
    return str(a[0] if a else next(iter(k.values()), ""))


def _trim(p: Path) -> None:
    try:
        from llm.gateway import trim_log
        trim_log(p)
    except Exception:
        pass


def session_stats() -> dict:
    """What this session's lines went to, and how the model did on each task."""
    tasks: dict[str, dict] = {}
    fallbacks = 0
    try:
        from llm import gateway
        tasks = {t: dict(v) for t, v in gateway.TALLY.items()}
        fallbacks = len(gateway.FALLBACKS)
    except Exception:
        pass
    kinds: dict[str, int] = {}
    try:
        from engine import refusals
        for r in refusals.SESSION:
            kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    except Exception:
        pass
    return {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "lines": dict(COUNTS), "tasks": tasks,
            "fallbacks": fallbacks, "refusals": kinds}


def write_session_stats() -> None:
    """One line for the session in logs/sessions.jsonl; nothing when nothing was typed (a tool run, a session that never started)."""
    if not COUNTS:
        return
    try:
        p = paths.written(config.SESSION_STATS_PATH)                                     # (f779) in the one logs folder
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(session_stats(), ensure_ascii=False) + "\n")
        _trim(p)
    except OSError:
        pass


actor.moved(__name__, {"_open": "the functions here (begin, end, record, shown)", "SHOWN": "turnlog.shown_count()"})
