"""(f468) The turn budget: the owner's decision that the longest turn finishes within 60 seconds of model time (GOALS.md, f459), kept by
arithmetic, not by a clock, (f811) priced on the card the startup check holds the profile to (engine/data_check.py
priced_on_problems). The suite has no clock and a replay must make the same choices as the recording, so every call is priced
from what the recording keeps: the prompt's characters and the answer's (or the task's expected size, data/rules/budget.yaml tasks)
over the card's measured speeds (data/measured/card_profile.yaml, or the speeds a recording's meta carries, tools/rerun.py), and
(f538) after a call, less the share of the prompt the server reported reusing from its cache.

One Budget is open per input (scenes/world.py new_input opens it, the executor closes it when the line is done): llm/gateway.py asks
allow() before a call's first attempt and charge()s after every attempt (a retry costs what it costs, decision 9). A required task
(the understanding, the outcome, the passage) is refused only when what is left is under the floor (BudgetSpent: the line is not taken,
or its passage is told by a stand-in); an optional task that does not fit after the reserve kept for the required calls still ahead is
deferred (Deferred, a later turn's: f469) or dropped (Dropped: the site's fallback stands now), as the table says. deadline() is what a
required call still running may take: the remainder, never under the floor; the gateway sets it on the client's own timeout.
Calls from other threads (the backfill's) are neither charged nor refused. (f633) The open budget and the last one's summary are the
turn's registers (engine/actor.py Registers), and the thread a budget belongs to is the one that plays the turn.

This module imports no clock (an AST fence in tools/sim/budget_468_test.py keeps it so): a second here is an estimate, the same in every
process."""
from __future__ import annotations

from pathlib import Path

import yaml
from core import yamlio
from engine import actor
from llm.errors import LLMError                     # (f514) from the module that imports no model client

ROOT = Path(__file__).resolve().parent.parent
B: dict = yamlio.safe_load((ROOT / "data" / "rules" / "budget.yaml").read_text(encoding="utf-8"))
TASKS: dict = B.get("tasks") or {}
DEFAULT_PROFILE = {"read_tps": 756.8, "write_tps": 31.7, "embed_seconds_per_text": 0.15}   # (f811) the 3060's f446 estimate, not the priced card's: only when the profile file is missing


def load_profile() -> dict:
    """The card's speeds, from data/measured/card_profile.yaml (tools/card_profile.py --write): prompt and answer tokens a second, and
    (f527) the embedder's seconds a text, moved there from budget.yaml because it measures the card."""
    p = ROOT / "data" / "measured" / "card_profile.yaml"
    try:
        m = yamlio.safe_load(p.read_text(encoding="utf-8")) or {}
    except OSError:
        m = {}
    read, write, emb = m.get("prompt_tokens_per_second"), m.get("answer_tokens_per_second"), m.get("embed_seconds_per_text")
    return {"read_tps": float(read) if read else DEFAULT_PROFILE["read_tps"], "write_tps": float(write) if write else DEFAULT_PROFILE["write_tps"],
            "embed_seconds_per_text": float(emb) if emb else DEFAULT_PROFILE["embed_seconds_per_text"]}


class priced:
    """(f527) `with budget.priced(read_tps=..., write_tps=..., embed_seconds_per_text=...):` every estimate inside is made at these speeds,
    PROFILE put back after: the gate (tools/latency.py) prices today's goldens at the baseline's own prices, whatever the card profile
    says now."""

    def __init__(self, **speeds):
        self.speeds = {k: float(v) for k, v in speeds.items() if k in DEFAULT_PROFILE and v is not None}

    def __enter__(self):
        self.before = dict(PROFILE)
        PROFILE.update(self.speeds)
        return PROFILE

    def __exit__(self, *exc):
        PROFILE.clear()
        PROFILE.update(self.before)


PROFILE: dict = load_profile()
# (f538) A call is charged for the prompt the server read, not the part it reused from its cache (the share it reported). A replay of a
# recording made before f538 turns this off (tools/rerun.py, the recording's meta budget_cached), so it defers where the recording did.
CACHED = True
# (f526) Below the minimum card (llm/launch.py): no wall-clock cut, so deadline() is None; the arithmetic stays (every call is still
# priced at PROFILE, (f811) the priced card's speeds), so a slow machine defers and drops exactly what that card does, slowly but whole.
SLOW = False


def need(task: str) -> str:
    """required | optional | tool, from the table; a task the table does not know is treated as required (the startup check keeps the
    table whole, engine/data_check.py)."""
    return (TASKS.get(task) or {}).get("need", "required")


def later(task: str) -> str:
    return (TASKS.get(task) or {}).get("later", "dropped")


def estimate(task: str, prompt_chars: int, answer_chars: int | None = None, cached: float = 0.0) -> float:
    """Seconds the call takes on the card, from text: the prompt read at the card's reading speed, the answer (its characters when it is
    known, else the task's expected size) written at its writing speed; chars_per_token is the one calibration. (f538) cached: the share
    of the prompt the server reused from its cache and did not read (0 to 1; 0 when it is not known)."""
    cpt = float(B.get("chars_per_token") or 4.0)
    tokens_in = max(0, prompt_chars) / cpt * (1.0 - min(1.0, max(0.0, float(cached or 0.0))))
    tokens_out = (max(0, answer_chars) / cpt) if answer_chars is not None else float((TASKS.get(task) or {}).get("answer_tokens") or 200)
    return tokens_in / PROFILE["read_tps"] + tokens_out / PROFILE["write_tps"]


class BudgetError(LLMError):
    """A call the budget did not allow: a kind of LLMError, so every site's own fallback stands, but one the gateway files no refusal
    for and counts as no failure of the model's (generate())."""
    budget = True

    def __init__(self, task: str, why: str):
        super().__init__(f"{task}: {why}")
        self.task = task


class BudgetSpent(BudgetError):
    """A required call with less than the floor left: the line is not taken, or its passage is told by a stand-in."""


class Deferred(BudgetError):
    """An optional call that does not fit now and is a later turn's (f469 queues it; until then its site's fallback stands)."""


class Dropped(BudgetError):
    """An optional call that does not fit now and is not kept: its site's fallback stands."""


class Budget:
    def __init__(self, limit: float | None = None, margin: float | None = None, floor: float | None = None, reserve: float | None = None):
        self.limit = float(B["limit_seconds"] if limit is None else limit)
        self.margin = float(B["margin_seconds"] if margin is None else margin)
        self.floor = float(B["floor_seconds"] if floor is None else floor)
        self.reserve = float(B["reserve_seconds"] if reserve is None else reserve)
        self.spent = 0.0                       # estimated seconds charged so far, every attempt counted
        self.required_seconds = 0.0            # ...of which the required path's (the understanding, the outcome, its passage, their embeds)
        self.passage_ahead = True              # the reserve is kept while a required passage is still to come (scenes/world.py passage_shown)
        self.charges: list[tuple[str, float]] = []
        self.deferred: list[str] = []
        self.dropped: list[str] = []
        self.refused: list[str] = []

    def mine(self) -> bool:
        """Whether the calling thread plays the turn: another thread's calls are not this budget's. One that is not the open
        budget (closed, and still held by whoever opened it) answers its holder."""
        mine = actor.registers()
        return mine.budget is not self or mine.mine()

    def remaining(self) -> float:
        return self.limit - self.margin - self.spent

    def allow(self, task: str, prompt_chars: int) -> None:
        """Before a call's first attempt. Raises BudgetSpent, Deferred or Dropped; returns for a call that may be made."""
        if not self.mine():
            return
        kind = need(task)
        if kind == "tool":
            return
        left = self.remaining()
        if kind == "required":
            if left < self.floor:
                self.refused.append(task)
                raise BudgetSpent(task, f"the turn's budget is spent ({left:.0f} s left, the floor is {self.floor:.0f} s)")
            return
        keep = self.reserve if self.passage_ahead else 0.0
        cost = estimate(task, prompt_chars)
        if cost > left - keep:
            if later(task) == "deferred":
                self.deferred.append(task)
                raise Deferred(task, f"deferred to a later turn ({cost:.0f} s wanted, {left:.0f} s left with {keep:.0f} s kept back)")
            self.dropped.append(task)
            raise Dropped(task, f"dropped this turn ({cost:.0f} s wanted, {left:.0f} s left with {keep:.0f} s kept back)")

    def charge(self, task: str, prompt_chars: int, answer_chars: int | None = None, cached: float = 0.0) -> float:
        """After every attempt, what it cost: the prompt as read, the answer as written (or the task's expected size when there was
        none). (f538) cached: the share of the prompt the server reused (its own count), not charged while CACHED. Returns the seconds
        charged."""
        if not self.mine() or need(task) == "tool":
            return 0.0
        cost = estimate(task, prompt_chars, answer_chars, cached if CACHED else 0.0)
        self.spent += cost
        if need(task) == "required":
            self.required_seconds += cost
        self.charges.append((task, cost))
        return cost

    def embed(self, texts: int) -> float:
        """One embedding call: its texts at the card's seconds a text; part of the required path (the checks the outcome needs)."""
        if not self.mine() or texts <= 0:
            return 0.0
        cost = texts * float(PROFILE.get("embed_seconds_per_text") or 0.0)      # (f527) the card's measured price
        self.spent += cost
        self.required_seconds += cost
        self.charges.append(("embed", cost))
        return cost

    def deadline(self) -> float:
        """What a required call still running may take: the remainder, never under the floor."""
        return max(self.floor, self.remaining())

    def summary(self) -> dict:
        return {"estimated": int(round(self.spent)), "required": round(self.required_seconds, 1), "deferred": list(self.deferred),
                "dropped": list(self.dropped), "refused": list(self.refused), "calls": len(self.charges)}


def open(**kw) -> Budget:
    """A new input's budget. One left open is dropped, and the turn is the calling thread's unless an operation is open."""
    b, mine = Budget(**kw), actor.registers()
    mine.budget = None
    mine.release()
    mine.claim()
    mine.budget = b
    return b


def opened() -> Budget | None:
    """The budget open now, whichever thread asks."""
    return actor.registers().budget


def close(stand_ins: list | None = None) -> dict:
    """The input is done: its budget closes and its summary is kept as the last one's (last())."""
    mine = actor.registers()
    b, mine.budget = mine.budget, None
    mine.release()
    mine.budget_last = {**b.summary(), "stand_ins": list(stand_ins or [])} if b is not None else {}
    return dict(mine.budget_last)


def last() -> dict:
    """The last closed budget's summary, with the stand-ins the line showed (the turn log and the night tool read it)."""
    return dict(actor.registers().budget_last)


def allow(task: str, prompt_chars: int) -> None:
    b = actor.registers().budget
    if b is None:
        return
    from engine import asked
    if asked.serving() is None:
        b.allow(task, prompt_chars)
        return

    def verdict():
        try:
            b.allow(task, prompt_chars)
            return None
        except BudgetError as e:
            return type(e).__name__, str(e).split(": ", 1)[-1]
    kept = asked.compute(f"allow:{task}", verdict)       # (f675) read once an operation: its attempt run again for an answer finds the same room
    if kept is not None:
        raise {"BudgetSpent": BudgetSpent, "Deferred": Deferred, "Dropped": Dropped}.get(kept[0], BudgetError)(task, kept[1])


def charge(task: str, prompt_chars: int, answer_chars: int | None = None, cached: float = 0.0) -> float:
    b = actor.registers().budget
    return b.charge(task, prompt_chars, answer_chars, cached) if b is not None else 0.0


def cached_share(usage: dict | None) -> float:
    """(f538) The share of a call's prompt the server reused from its cache, from its own counts (usage prompt and cached, the interface's
    form, llm/llama.py usage_of); 0 when it gave none (a stand-in, a failed try)."""
    u = usage or {}
    prompt, cached = u.get("prompt"), u.get("cached")
    if not isinstance(prompt, int) or not isinstance(cached, int) or isinstance(prompt, bool) or isinstance(cached, bool) or prompt <= 0:
        return 0.0
    return min(1.0, max(0.0, cached / prompt))


def embed(texts: int) -> float:
    b = actor.registers().budget
    return b.embed(texts) if b is not None else 0.0


def deadline() -> float | None:
    """The open budget's deadline for the calling thread's call; None with no budget open, or from another thread, or (f526) on a
    machine below the minimum card, where only the hang guard cuts a call."""
    if SLOW:
        return None
    b = actor.registers().budget
    return b.deadline() if b is not None and b.mine() else None


def room_for_passage() -> bool:
    """(f711) Whether the turn can still pay for a passage: what is left covers the floor and the reserve kept for a passage
    (budget.yaml). True with no budget open, or one that is not this thread's."""
    b = actor.registers().budget
    if b is None or not b.mine():
        return True
    return b.remaining() >= b.floor + b.reserve


def passage_shown() -> None:
    """The line's required passage has been shown (or stood in for): the reserve is no longer kept from the optional calls after it."""
    b = actor.registers().budget
    if b is not None:
        b.passage_ahead = False


actor.moved(__name__, {"CURRENT": "budget.opened()", "LAST": "budget.last()"})
