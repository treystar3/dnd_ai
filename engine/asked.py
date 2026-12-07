"""(f485, Bundle D R1: read, ask, commit) A model call an operation needs is asked outside the operation's transaction.

The executor runs an operation that may ask (scenes/world.py asked_operation) as a restartable attempt. When its body reaches a call of
a task named in data/rules/budget.yaml `asked_outside`, the gateway does not call the model inside the transaction: it raises
NeedAnswer, the operation rolls back as if it had never begun (nothing written, nothing shown, not counted as a failure), the executor
makes the call with no operation open, and the operation runs again from its start: the same id, the same dice (the streams put back as
they were), the same scene. At the same point the body is now given the answer, or the same failure (the site's own fallback then
stands, as it always did), and it goes on to the next call or to its commit. So the save never waits on the model, a reply that fails
leaves nothing behind, and nothing the commit does calls the model.

The answers are kept in the order they were asked, each with the hash of its request. Running again, the body must ask the same thing
at the same point: if a request differs, what the body read moved between the attempts (another writer, the background resident
thread), and the operation stops as a fault (Drift) with no second call: the line is not taken, as a failed reply is not."""
from __future__ import annotations

import hashlib
from pathlib import Path

import yaml
from core import yamlio
from engine import actor

ROOT = Path(__file__).resolve().parent.parent
_TASKS: frozenset | None = None


def tasks() -> frozenset:
    """The tasks asked outside the operation that needs them (budget.yaml asked_outside): a family moves out by being named here."""
    global _TASKS
    if _TASKS is None:
        B = yamlio.safe_load((ROOT / "data" / "rules" / "budget.yaml").read_text(encoding="utf-8")) or {}
        _TASKS = frozenset(B.get("asked_outside") or [])
    return _TASKS


_MOST: int | None = None


def most() -> int:
    """(f489) The most calls one operation may ask outside it (budget.yaml asked_max)."""
    global _MOST
    if _MOST is None:
        B = yamlio.safe_load((ROOT / "data" / "rules" / "budget.yaml").read_text(encoding="utf-8")) or {}
        _MOST = int(B.get("asked_max", 48))
    return _MOST


class NeedAnswer(BaseException):
    """The body reached a call that is asked outside: roll back, ask, run again. A BaseException, so no `except Exception` a body keeps
    for its own fallbacks can mistake it for a failure and go on."""

    def __init__(self, key: str, ask):
        super().__init__("asked outside the operation")
        self.key, self.ask = key, ask


class Drift(BaseException):
    """Running again, the body asked something other than what was asked for it: what it read moved between the attempts. The executor
    takes it as the game's own fault (logs/crash.log): the operation stands down, the line not taken."""


class _Serving:
    """The answers of one restartable operation, in the order asked, and how far the attempt now running has come."""

    def __init__(self):
        self.answers: list[tuple[str, object, BaseException | None]] = []
        self.at = 0


def _here() -> _Serving | None:
    """(f520) The serving, on the thread that plays the turn: a call made on another thread at the same moment (the people written
    behind the scenes, npc/backfill.py) neither enters it nor blanks it. (f633) It is one of the turn's registers."""
    mine = actor.registers()
    return mine.serving if mine.mine() else None


def serving() -> _Serving | None:
    return _here()


def begin(s: _Serving | None) -> None:
    """An attempt of a restartable operation begins, served from `s`; with None, it is over (end)."""
    mine = actor.registers()
    if s is None:
        mine.serving = None
        mine.release()
        return
    mine.claim()
    mine.serving = s
    s.at = 0


def end() -> None:
    begin(None)


_SEEN: dict[str, str] = {}                               # (f675) the request each recent key hashed, so a drift can say what moved


def key(task: str, system: str, user_text: str, schema_name: str) -> str:
    k = hashlib.sha256("\x1f".join((task, system, user_text, schema_name)).encode("utf-8")).hexdigest()[:20]
    _SEEN.pop(k, None)
    _SEEN[k] = f"{system}\n{user_text}"
    while len(_SEEN) > 2 * most():                       # an operation's own asks, twice over: the earlier attempt's are still held
        _SEEN.pop(next(iter(_SEEN)))
    return k


def _hashed(x: str) -> bool:
    """A request's key (key()): twenty hex digits, where a computed entry's key is the work's own name."""
    try:
        return len(x) == 20 and int(x, 16) >= 0
    except ValueError:
        return False


def moved(want: str, k: str) -> str:
    """(f675) The lines of the request that differ between the attempts, for the debug log: what the operation read that moved."""
    import difflib
    if not (_hashed(want) and _hashed(k)):               # a computed entry (compute's own key), not a request
        return f"the earlier attempt had {want!r} at this point, this one {k!r}: the order of the operation's asks moved"
    a, b = _SEEN.get(want), _SEEN.get(k)
    if a is None or b is None:
        return "(the earlier request is no longer held)"
    out = [ln for ln in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0) if ln[:1] in "+-" and ln[:3] not in ("+++", "---")]
    return "\n".join(x[:300] for x in out[:24])


def call(task: str, k: str, ask, *, outside: bool = False):
    """For the gateway, inside a restartable operation: the answer this point was given (or its failure, raised again). Reached for the
    first time, a task asked outside raises NeedAnswer (the executor makes `ask()` with no operation open); any other task is made here,
    inside, as it always was, and kept, so running the operation again never asks the model twice for one call."""
    s = _here()
    if s.at < len(s.answers):
        want, result, error = s.answers[s.at]
        if want != k:
            from ui import console
            console.debug(f"drift in {task}, what moved:\n{moved(want, k)}")
            raise Drift(f"{task}: the request at this point differs from the one asked ({want} -> {k}); what the operation read moved")
        s.at += 1
        if error is not None:
            raise error
        return result.model_copy(deep=True) if hasattr(result, "model_copy") else result
    if outside or task in tasks():
        raise NeedAnswer(k, ask)
    from core.interrupts import Interrupt
    mine = actor.registers()
    mine.serving = None                                  # made inside, as before: the call itself is no attempt's to serve
    try:                                                 # (f633) set aside, not ended: the turn stays this thread's
        result, error = ask(), None
    except BaseException as e:
        result, error = None, e
    finally:
        mine.serving = s
    if isinstance(error, (NeedAnswer, Drift, Interrupt)) or not isinstance(error, (Exception, type(None))):
        raise error                                      # an Interrupt and the executor's own signals pass straight through
    s.answers.append((k, result, error))
    s.at += 1
    if error is not None:
        raise error
    return result.model_copy(deep=True) if hasattr(result, "model_copy") else result


def wanted(task: str) -> bool:
    """Whether this call, now, goes through the operation's answers: any task, inside a restartable operation."""
    return _here() is not None                       # (f520) on this thread: another thread's call is never this operation's


def compute(key: str, fn):
    """(f500) Work an operation computes once, kept across its restarts like an inside call: an estimate that simulates (the fight's
    danger, eighty fights rolled), a pick that reads a helper model that may arrive between two attempts (the improv's effect). Inside a
    restartable operation the value is kept on the serving in order, so the attempt that stands finds what the first attempt found, and
    computes nothing twice; a key other than the one kept at this point is a Drift (what the operation read moved). Outside any serving
    it runs plainly. The value is deep-copied out, so a caller cannot change what is kept."""
    import copy
    s = _here()
    if s is None:
        return fn()
    if s.at < len(s.answers):
        want, result, error = s.answers[s.at]
        if want != key:
            from ui import console
            console.debug(f"drift in computed work, what moved:\n{moved(want, key)}")
            raise Drift(f"computed: the work at this point differs from the one kept ({want} -> {key}); what the operation read moved")
        s.at += 1
        return copy.deepcopy(result)
    result = fn()
    s.answers.append((key, result, None))
    s.at += 1
    return copy.deepcopy(result)


def problems(known: set[str], named: set[str] | None = None, known_as: str = "the code asks for") -> list[str]:
    """The startup check: every task named to be asked outside (named, else budget.yaml asked_outside) is one of known, the tasks
    known_as says: the code's, or in a built game, which carries no code to read, those budget.yaml knows."""
    named = tasks() if named is None else set(named)
    return [f"budget.yaml asked_outside: '{t}' is no task {known_as}" for t in sorted(named - set(known))]


actor.moved(__name__, {"_LOCAL": "asked.serving()"})
