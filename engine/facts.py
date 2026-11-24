"""(f809) The round's record (docs/design/42 row 2a): a fight's outcomes written through write() as typed facts (who and on whom by
fighter id, the kind, the result, the figures, the round), so the terminal, the window's recap and the check on a round's passage read
one record. The terminal's words ride on the fact and go into combat.log by the same call, in their place: the log stays the writer's
stream (its length feeds a wording choice, engine/combat_improv.py). The narrator's EVENTS (tell) and a blow's working (combat.hits,
pointed at by `ref`) are not facts. Kept only while blows are recorded; saved with the fight; held to combat.yaml facts_keep.

The homes that write them: a blow's site (engine/combat.py apply_damage; a flurry folded in engine/martial.py), engine/damage.py's
health stages and its floors, engine/combat.py restore and engine/combat_perks.py mend, damage.fall_step, combat.leave (and an
unmaking, and the yielding at a won fight's end), the player's flight, engine/effects.py land and eligible, battlefield.enter_zone and
combat.enters. (f810) And the changes made around them, each at the place that makes it: a status lost (effects.lose), put on past
the stages (effects.put_raw), a guard set and spent, a wind-up begun and ended, a turn lost, an ability and what it cost, an
improvisation, words, a draught, mana got back (combat.gain_mana), a price or a drain paid outside the damage path (combat.paid)."""
from __future__ import annotations

from typing import NamedTuple

from pydantic import BaseModel, ConfigDict

KINDS: dict[str, tuple[str, ...]] = {
    "blow": ("hit", "crit", "graze", "miss", "phase"),
    "harm": ("dealt",),
    "held": ("held",),
    "heal": ("restored",),
    "fall": ("fell",),
    "leave": ("fled", "yielded", "gone"),
    "flight": ("escaped", "cut_off", "frozen", "blocked"),
    "status": ("gained", "refreshed", "refused", "lost"),
    "move": ("crossed", "high_ground", "none_here", "fell_back", "closed_in", "frozen",     # (f814) frozen: it was to move and did not
             "went"),                                                                       # (f828) to a named zone no short form reaches
    "arrive": ("arrived",),
    "guard": ("defend", "interpose", "steps_in", "no_one", "spent"),
    "winding": ("begun", "landed", "missed", "taken", "interrupted"),
    "turn_lost": ("lost",),
    "improvised": ("strong success", "success", "partial", "failure"),
    "ability": ("used", "resisted", "refused", "kept", "partial", "no_effect"),
    "item": ("used",),
    "talk": ("strong success", "success", "partial", "failure", "refused"),
    "charging": ("begun", "kept", "released", "broken"),
    "counter": ("readied", "spent", "lapsed"),
}
# (f810) The kinds whose fact always names who did it (`by`); the rest may name no one: a tick no one laid, the ground, a floor, a heal
# by regeneration, a fall to nothing named, a status with no source, an arrival.
ACTED: tuple[str, ...] = ("blow", "flight", "move", "guard", "winding", "turn_lost", "improvised", "ability", "item", "talk", "charging",
                          "counter")
EXITS: tuple[str, ...] = ("fall", "leave", "flight")     # never trimmed: who fell or left, for the whole fight


class Fact(BaseModel):
    """One outcome of a fight. by and on are fighter ids ("" for none: the ground, a tick no one laid); what is the thing (a status, a
    blow's label, a harm's word, a floor); why is how or why (the stage that refused, how a fall came, what unmade); figures are the
    numbers (hp and mana as changes to `on`, signed; paid_hp, paid_mana and paid_stamina what an ability cost `by`) and a move's zones
    (from, to); ref is the blow's record in combat.hits; line is the terminal's words this fact put in the log, "" when it put none."""
    model_config = ConfigDict(extra="forbid")
    n: int
    round: int
    kind: str
    by: str = ""
    on: str = ""
    result: str = ""
    what: str = ""
    why: str = ""
    figures: dict[str, float | str] = {}
    ref: str = ""
    line: str = ""


class Mark(NamedTuple):
    """Where a fact and its line go when they are written after what they set off (f757): the fact list's and the log's places."""
    fact: int
    log: int


def mark(combat) -> Mark:
    return Mark(len(combat.facts), len(combat.log))


def _id(x) -> str:
    return "" if x is None else (x if isinstance(x, str) else x.id)


def _figures(given: dict | None) -> dict:
    """Numbers as floats, rounded to two places, so a fact saved and read again is the fact it was (f497); words as they are."""
    out: dict = {}
    for k, v in (given or {}).items():
        out[k] = v if isinstance(v, str) else round(float(v), 2)
    return out


def write(combat, kind: str, by=None, on=None, result: str = "", what: str = "", why: str = "", figures: dict | None = None,
          ref: str = "", line: str = "", at: Mark | None = None) -> Fact | None:
    """The one writer: the line into the log (at `at`, else at the end), then the fact (at `at`, else at the end) when blows are being
    recorded. by and on take a fighter or its id. Returns the fact, or None when none is kept."""
    if kind not in KINDS:
        raise ValueError(f"a fight's fact is one of {', '.join(KINDS)}, not {kind!r}")
    if result not in KINDS[kind]:
        raise ValueError(f"a {kind} fact's result is one of {', '.join(KINDS[kind])}, not {result!r}")
    if line:
        if at is None:
            combat.log.append(line)
        else:
            combat.log.insert(at.log, line)
    if not getattr(combat, "record", False):                  # an estimate's copy, or a stand-in for a fight in a test
        return None
    combat.fact_seq += 1
    fact = Fact(n=combat.fact_seq, round=combat.round, kind=kind, by=_id(by), on=_id(on), result=result, what=what, why=why,
                figures=_figures(figures), ref=ref, line=line)
    if at is None:
        combat.facts.append(fact)
    else:
        combat.facts.insert(at.fact, fact)
    return fact


def say(combat, fact: Fact | None, line: str, log_at: int | None = None) -> None:
    """A fact's terminal words, known only once what it dealt is known (side harm, a rebound): into the log at its place, and onto the
    fact when there is one."""
    if not line:
        return
    if log_at is None:
        combat.log.append(line)
    else:
        combat.log.insert(log_at, line)
    if fact is not None:
        fact.line = line


def settle(combat, fact: Fact | None, result: str, line: str = "") -> None:
    """(f810) A fact written before its outcome was known (an ability's, at its cost) given that outcome, and its line in the log now,
    where the line always went."""
    if fact is not None:
        if result not in KINDS[fact.kind]:
            raise ValueError(f"a {fact.kind} fact's result is one of {', '.join(KINDS[fact.kind])}, not {result!r}")
        fact.result = result
    say(combat, fact, line)


def add_figures(fact: Fact | None, figures: dict) -> None:
    """(f810) Figures known only after a fact was written (what an ability cost, once its refunds are in): onto the fact."""
    if fact is not None:
        fact.figures = {**fact.figures, **_figures(figures)}


def last(combat, since: int, kind: str, on=None, by=None) -> Fact | None:
    """The latest written fact of this kind (on this fighter, by this one) of those numbered above `since`, or None."""
    who, doer = _id(on), _id(by)
    found = None
    for f in combat.facts:
        if f.n > since and f.kind == kind and (on is None or f.on == who) and (by is None or f.by == doer) and (found is None or f.n > found.n):
            found = f
    return found


def fold(combat, refs: list[str], result: str, what: str, line: str, log_from: int, rest: list[str]) -> None:
    """(f371) A flurry is one attack: its strikes' blow facts become the first strike's, their figures summed, with the one line the log
    holds for them; the log's slice from log_from becomes that line and the rest kept."""
    strikes = [f for f in combat.facts if f.kind == "blow" and f.ref in refs]
    if strikes:
        head = strikes[0]
        summed: dict = {}
        for s in strikes:
            for k, v in s.figures.items():
                if not isinstance(v, str):
                    summed[k] = round(summed.get(k, 0.0) + v, 2)
        head.figures, head.result, head.what, head.line = summed, result, what, line
        gone = {id(s) for s in strikes[1:]}
        combat.facts[:] = [f for f in combat.facts if id(f) not in gone]
    combat.log[log_from:] = [line] + rest


def decided(combat) -> int:
    """(f816) The round the pane's recap is of: the round the fight ended in, else the latest round its facts were written in before the
    one now begun (the counter moves on when a round finishes); 0 at the opening, before any round."""
    if combat.over and combat.rounds_fought:
        return combat.rounds_fought
    return max((f.round for f in combat.facts if f.round < combat.round), default=0)


def recap(combat, rnd: int | None = None) -> list[dict]:
    """(f816) The lines of the round just decided and of anything done since (a talk or a movement on its own is a free action of the round
    not yet decided), in the order the facts were written: one for each fact that has words, `{n, kind, by, on, line, hit}`. The words are the
    fact's own, the ones the log holds, a blow's included; `hit` is the blow's id for the hover while that working is still in the fight's
    hits ("" once it has been let go). With rnd, only that round's. No fact is worded here: one with no line has none in the recap."""
    first = decided(combat) if rnd is None else rnd
    hits = {h["id"] for h in combat.hits}
    return [{"n": f.n, "kind": f.kind, "by": f.by, "on": f.on, "line": f.line, "hit": f.ref if f.kind == "blow" and f.ref in hits else ""}
            for f in combat.facts if f.line and (f.round == rnd if rnd is not None else f.round >= first)]


def keep() -> int:
    from engine import combat as C
    return int(C.RULES["facts_keep"])


def trim(combat) -> None:
    """At a turn's start, the facts within facts_keep: the oldest go first, never a fall, a leaving or a flight (bounded by the
    fighters, they are kept even past the cap)."""
    limit = keep()
    rows = combat.facts
    if len(rows) <= limit:
        return
    over = len(rows) - limit
    out = []
    for f in rows:
        if over and f.kind not in EXITS:
            over -= 1
            continue
        out.append(f)
    combat.facts = out


def since(combat, n: int) -> list[Fact]:
    """The facts written after fact number n, in their order."""
    return [f for f in combat.facts if f.n > n]
