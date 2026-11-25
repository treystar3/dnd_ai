"""(f460) A question the world asks in the middle of a turn ends the turn; the answer is the next line typed. (The rebuild's Stage 3,
Bundle C decision 10: a question inside a turn ends the operation, and the answer is the next input.) Before this, eleven places read the
answer at once with console.ask inside the turn: a y/n before an enchantment, an allocation or a discarded key item, which fork to
take, which roll to keep and whether to take the new ones, how to meet the watch, the stranger's two questions and the Executioner's one
in the quest Orenna, and the seal in the fight with the High Keeper. Each now asks with WorldScene.ask_next(kind, question, **data) and
finishes in on_answer_<kind>(asked, text) when the next line comes.

The question is kept in the save (storage/campaign.py save_question: the kv row `question`, present only while one stands), so a turn
rolled back takes its question back with it, a save closed on a question asks it again when it opens (run()), and a #command typed
meanwhile runs and leaves it standing. scenes/world.py handle() hands the next line to the handler before anything else reads it. A
handler returns True when the line was the answer (the turn is spent on it), False when it was not and the handler has said so in the
world's words, None when it was not and nothing was said: then handle() lets the question go with one of the lines here (dropped), and
either way the line is read as new. A question that needs a particular answer (a fork, a roll, the watch) is asked again instead, up to
TRIES lines, and then its own default applies, as the loops it replaces did. (f461) Maren's meeting, which read seven answers in one turn,
is stages of the same kind (scenes/mentor_actions.py on_answer_mentor), and fence() keeps every site honest: while a turn is open, any
console.ask that is not the game loop's own raises AskedInsideTurn, so the turn rolls back and the fault is in logs/crash.log.

The words that count as yes or no, TRIES and the dropped lines are in data/rules/questions.yaml, checked at startup (problems)."""
from __future__ import annotations

import random
import re
from contextlib import contextmanager
from pathlib import Path

import yaml
from core import yamlio
from engine import actor, streams
from engine.failures import DASH, MACHINERY

Q = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "questions.yaml").read_text(encoding="utf-8"))
TRIES: int = int(Q.get("tries") or 3)


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (text or "").lower()).split())


def _opens_with(text: str, phrase: str) -> bool:
    return bool(phrase) and (text == phrase or text.startswith(phrase + " "))


def yes_no(text: str) -> bool | None:
    """True for a line that says yes, False for one that says no, None for a line that is something else (an action, a question of the
    player's own). The longest opening that matches wins: "I do not" is a no though "I do" is a yes; "yesterday" is neither."""
    t = _norm(text)
    best, polarity = "", None
    for phrases, value in ((Q.get("yes") or [], True), (Q.get("no") or [], False)):
        for p in phrases:
            p = _norm(str(p))
            if _opens_with(t, p) and len(p) > len(best):
                best, polarity = p, value
    return polarity


def own_deed(text: str) -> bool:
    """(f713) A deed of the player's own, pointing at nothing asked ("I go to the Cinder Mug"): a new line, never an answer. (f833) The test
    at a question, read by the turn's rule (lets_go), the sale's who-question and the clarify question. It knows a line opening on "I" or
    "we" doing something (engine/actions.py first_person_action); a bare command ("go north") is not one. f674's PartyActions.own_deed is
    another test for another use (a clause beside words to a companion: any "I" or "let's" but speech tags, or an ability's name)."""
    from engine import actions, candidates
    return bool(actions.first_person_action(text) and not candidates.points_back(text))


def deed_row(asked: dict, data: dict | None = None):
    """(f833) What a deed of the player's own means at this question: its kind's row in questions.yaml deed, or its stage's row for a
    kind with stages. None for a kind or stage with no row (the startup check allows none)."""
    row = ((Q if data is None else data).get("deed") or {}).get((asked or {}).get("kind", ""))
    if isinstance(row, dict):
        row = row.get(((asked or {}).get("data") or {}).get("stage", ""))
    return row


def lets_go(asked: dict, text: str, acting: str, claims=None) -> bool:
    """(f833) Does this line, typed by the character `acting`, let the open question go? A deed of their own, at a question whose row says
    such a deed lets it go, that the kind does not claim as its answer first (`claims`: the scene's claims_<kind>(asked, text), when it
    has one). Never for a question whose data names another character (the sale's actor): that line is its handler's, as before."""
    who = ((asked or {}).get("data") or {}).get("actor")
    if who and who != acting:
        return False
    return deed_row(asked) == "let_go" and own_deed(text) and not (claims is not None and claims(asked, text))


def dropped(rng: random.Random | None = None, open_: bool = False) -> str:
    """The line read when a yes-or-no question was met with something else: the question is let go. Never the one shown last. (f844)
    `open_`: one of those that fit a question that is not yes or no (questions.yaml dropped_open)."""
    mine = actor.caches()
    lines_ = Q["dropped_open"] if open_ else Q["dropped"]
    pick = [l for l in lines_ if l != mine.said_question] or lines_
    mine.said_question = (rng or streams.get("scene")).choice(pick)
    return mine.said_question


def is_open(kind: str) -> bool:
    """(f845) Is a question of this kind one that is not yes or no (questions.yaml open_questions): its let-go line is dropped_open's."""
    return kind in (Q.get("open_questions") or ())


def open_problems(d: dict) -> list[str]:
    """(f845) For the startup check: open_questions is a list of the question kinds deed rows name, each once."""
    kinds, rows = d.get("open_questions"), d.get("deed") or {}
    if not isinstance(kinds, list) or not kinds or not all(isinstance(k, str) for k in kinds):
        return ["questions.yaml open_questions: needs a list of the kinds of question that are not yes or no"]
    bad = [f"questions.yaml open_questions: '{k}' is no question's kind (deed has no row for it)" for k in kinds if k not in rows]
    return bad + (["questions.yaml open_questions: a kind is there twice"] if len(set(kinds)) != len(kinds) else [])


def wait_answer(text: str) -> str:
    """(f844) The answer to "Sleep or wait?" in a line: "sleep", "wait" (awake), or "" when the line is neither (questions.yaml
    wait_lead, wait_tail, wait_sleep, wait_awake): "I'll sleep", "I'll stay up", "sleep, please"."""
    t = _norm(text)
    for _ in range(4):
        lead = next((w for w in sorted(Q["wait_lead"], key=len, reverse=True) if _opens_with(t, _norm(w))), "")
        tail = next((w for w in sorted(Q["wait_tail"], key=len, reverse=True) if t.endswith(" " + _norm(w))), "")
        if not lead and not tail:
            break
        t = t[len(_norm(lead)):].strip() if lead else t
        t = t[: -len(_norm(tail))].strip() if tail and t.endswith(_norm(tail)) else t
    return "sleep" if t in {_norm(w) for w in Q["wait_sleep"]} else "wait" if t in {_norm(w) for w in Q["wait_awake"]} else ""


def opens_on_wait(text: str) -> bool:
    """(f844) Does this line, its lead words set aside (questions.yaml wait_lead), open on a word of waiting or sleeping (wait_sleep,
    wait_awake): "I wait three hours", "I'll sleep until dawn"? Never a line of another deed ("I walk for three hours")."""
    t = _norm(text)
    for _ in range(4):
        lead = next((w for w in sorted(Q["wait_lead"], key=len, reverse=True) if _opens_with(t, _norm(w))), "")
        if not lead:
            break
        t = t[len(_norm(lead)):].strip()
    return any(_opens_with(t, _norm(w)) for w in Q["wait_sleep"] + Q["wait_awake"])


def wait_line(key: str, n: int = 0, **facts) -> str:
    """(f844) One of the wait's lines (questions.yaml wait_lines): asks, how_long or too_long, the n-th of its pool, facts filled in."""
    pool = Q["wait_lines"][key]
    return pool[n % len(pool)].format(**facts)


def coin_line(key: str, n: int = 0, **facts) -> str:
    """(f845) One of the coin question's lines (questions.yaml coin_lines): what_for, the n-th of its pool, facts filled in."""
    pool = Q["coin_lines"][key]
    return pool[n % len(pool)].format(**facts)


class AskedInsideTurn(RuntimeError):
    """(f461) console.ask was called while a turn was open. A question inside a turn ends the turn (WorldScene.ask_next); it is never
    read there."""


@contextmanager
def fence():
    """(f461) While a turn is open (scenes/world.py turn, and a #command), any console.ask that is not the game loop's own raises
    AskedInsideTurn: the turn rolls back and the fault is written down, so no site slips back to reading an answer in the middle of a
    turn. (f635) On the channel in use: whatever answers its ask at the time (the window's, a recording's, a test's) is wrapped and
    put back."""
    from ui import console
    ch = console.channel()
    real = ch.get("ask")

    def fenced(*a, **k):
        main = bool(k.get("main", a[0] if a else False))
        if not main:
            raise AskedInsideTurn("a line was asked for in the middle of a turn; a question ends the turn (engine/questions.py)")
        return real(*a, **k)
    ch.set("ask", fenced)
    try:
        yield
    finally:
        ch.set("ask", real)


DEED_WORDS = ("answer", "let_go")


def deed_problems(d: dict, scene=None) -> list[str]:
    """(f833) Every on_answer_<kind> the scene defines has a row in deed, and every row a handler; a kind whose handler reads stages
    (<kind>_stage_<stage> on the scene) has a row for each, and no other; every row says answer or let_go; a kind's settling
    (on_let_go_<kind>) and its claim on a deed as its answer (claims_<kind>) belong to a kind that lets a deed go. No default: a kind
    with no row is a problem."""
    if scene is None:
        from core.interrupts import Interrupt
        from engine import crashlog
        try:
            from scenes.world import WorldScene as scene
        except Interrupt:
            raise
        except Exception as e:                          # (f833) written down, and a problem line of the check, beside data_check's own
            crashlog.record(e, "startup check: the questions' handlers (questions.yaml deed)")
            return [f"questions.yaml deed: the scene cannot be imported to read its questions' handlers: {e}"]
    names = [n for n in dir(scene) if callable(getattr(scene, n, None))]
    kinds = {n[len("on_answer_"):] for n in names if n.startswith("on_answer_")}
    rows = d.get("deed")
    if not isinstance(rows, dict):
        return ["questions.yaml deed: needs a row for each question's kind (what a deed of the player's own means there): "
                + ", ".join(sorted(kinds))]
    bad = [f"questions.yaml deed: no row for '{k}' (the scene answers it with on_answer_{k})" for k in sorted(kinds - set(rows))]
    bad += [f"questions.yaml deed: '{k}' has no on_answer_{k} on the scene" for k in sorted(set(rows) - kinds)]
    for k, row in rows.items():
        stages = {n[len(f"{k}_stage_"):] for n in names if n.startswith(f"{k}_stage_")}
        if stages or isinstance(row, dict):
            if not isinstance(row, dict):
                bad.append(f"questions.yaml deed {k}: a row for each of its stages, {sorted(stages)}")
                continue
            bad += [f"questions.yaml deed {k}: no row for its stage '{s}'" for s in sorted(stages - set(row))]
            bad += [f"questions.yaml deed {k}: '{s}' is no stage of it ({k}_stage_{s})" for s in sorted(set(row) - stages)]
            words_ = list(row.items())
        else:
            words_ = [("", row)]
        bad += [f"questions.yaml deed {k}{' ' + s if s else ''}: '{w}' is not one of {list(DEED_WORDS)}" for s, w in words_ if w not in DEED_WORDS]
    for n in names:
        for head, what in (("on_let_go_", "settles a let go question of it"), ("claims_", "claims a deed of its own as its answer")):
            if n.startswith(head):
                k = n[len(head):]
                row = rows.get(k)
                if "let_go" not in (row.values() if isinstance(row, dict) else [row]):
                    bad.append(f"questions.yaml deed {k}: the scene {what} ({n}) but its row never lets one go")
    return bad


def problems(data: dict | None = None, scene=None) -> list[str]:
    """For engine/data_check.py: a whole number of tries, enough words each way and none counting both ways, and at least six dropped
    lines, all different, none machinery, none with a dash, none a question. (f833) And the deed rows against the scene's handlers."""
    d = Q if data is None else data
    bad = []
    if not isinstance(d, dict):
        return ["questions.yaml: needs a mapping"]
    bad += deed_problems(d, scene)
    bad += open_problems(d)                                            # (f845)
    t = d.get("tries")
    if not isinstance(t, int) or isinstance(t, bool) or t < 1:
        bad.append("questions.yaml tries: needs a whole number of 1 or more")
    for key in ("yes", "no"):
        words = d.get(key)
        if not isinstance(words, list) or len(words) < 3 or not all(isinstance(w, str) and w.strip() for w in words):
            bad.append(f"questions.yaml {key}: needs at least three words")
    both = {_norm(str(w)) for w in (d.get("yes") or [])} & {_norm(str(w)) for w in (d.get("no") or [])}
    if both:
        bad.append(f"questions.yaml: {sorted(both)} count as both yes and no")
    for key, what in (("sale_lead", "come before"), ("sale_tail", "follow")):
        words_ = d.get(key)
        if not isinstance(words_, list) or not words_ or not all(isinstance(w, str) and w.strip() for w in words_):
            bad.append(f"questions.yaml {key}: the words that may {what} a name in the answer to who is sold to")
    lines_ = d.get("dropped")
    if not isinstance(lines_, list) or len(lines_) < 6 or not all(isinstance(l, str) and l.strip() for l in lines_):
        bad.append("questions.yaml dropped: needs at least 6 lines of text")
        return bad
    if len({l.strip().lower() for l in lines_}) != len(lines_):
        bad.append("questions.yaml dropped: a line is there twice")
    for l in lines_:
        hit = MACHINERY.search(l)
        if hit:
            bad.append(f"questions.yaml dropped: '{l}' speaks of the machinery ('{hit.group(0)}'); say it in the world's words")
        if DASH.search(l):
            bad.append(f"questions.yaml dropped: '{l}' carries a dash; the page carries none")
        if "?" in l:
            bad.append(f"questions.yaml dropped: '{l}' asks something; it lets a question go")
    return bad


actor.moved(__name__, {"_last": "questions.dropped()"})
