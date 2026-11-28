"""(f836) An authored line's slots, filled from a character's own record before anyone reads the line.

A bracket in a line of data ("use [ability] on the nearest wolf") is a slot named in data/rules/slots.yaml. The engine fills it with
the first ability the character brings that the slot allows and the fight would take from them at its first round (the order the fight
panel lists them, engine/loadout.py; the fight's own predicate, engine/combat.py refusal), so the model is never handed a bracket to copy
and the screen never shows one. A line whose slot nothing fills is left out; the list it stands in holds a line with no slot
(engine/data_check.py slot_problems), which also holds every slot to the places data/rules/slots.yaml says are read through here.
Nothing here talks to a model."""
from __future__ import annotations

import re
from pathlib import Path

from core import yamlio

ROOT = Path(__file__).resolve().parent.parent
_F = yamlio.safe_load((ROOT / "data" / "rules" / "slots.yaml").read_text(encoding="utf-8"))
S, AIMS = _F["fills"], _F["aims"]
SLOT = re.compile(r"\[\s*([A-Za-z]+)\s*\]")


class NothingToSay(LookupError):
    """(f836) Every line of a list held a slot this character cannot fill: the startup check makes it impossible in shipped data."""


class Filled(str):
    """(f836) A line with its slots filled, keeping the line as written (`source`) and what filled each slot (`words`), so a reader that
    picks phrases out of it can pick them from the authored words and fill them after."""
    source: str
    words: dict


def slots_in(text: str) -> list[str]:
    """The declared slots a line holds, in order."""
    return [m.group(1) for m in SLOT.finditer(text or "") if m.group(1) in S]


def put(text: str, words: dict) -> str:
    """The text with each slot that `words` fills put in; any other bracket left as it is."""
    return SLOT.sub(lambda m: words.get(m.group(1), m.group(0)), text)


def _ready(character, minute: int | None) -> tuple:
    """(the fighter the character would be at a fight's first round, [(move, ability)] in the panel's order). Built from one copy:
    settling a loadout writes the record, and a line being said must not."""
    from engine import combat, spells
    c = character.model_copy(deep=True)
    me = combat.fighter_from_character(c)
    spells.lock_days(me, c, minute)
    by_id = {a.id: a for a in c.actives}
    return me, [(m, by_id[m.id]) for m in me.moves if m.id in by_id]


def _word(slot: str, me, moves: list) -> str | None:
    """The first ability that the slot allows (resource, use in a fight, what its effect can be aimed at) and the fight would take."""
    from engine import combat, martial
    want = S[slot]
    aim = want.get("aim")
    for m, a in moves:
        if m.resource not in want["resource"] or getattr(a.context, "value", a.context) not in want["in_fight"]:
            continue
        if aim and (m.effect not in AIMS[aim] or martial.ground_aim(m)):
            continue
        if combat.refusal(None, me, m, give=[me] if aim == "self" else None) is None:
            return a.name
    return None


def fill(text: str, character, minute: int | None = None) -> str | None:
    """The line with each declared slot filled from this character's record (a Filled), or None when a slot has nothing to fill it.
    minute: the game minute, for a spell that may be cast once in some days (None holds back any with a day on record)."""
    want = list(dict.fromkeys(slots_in(text)))
    if not want:
        return text
    me, moves = _ready(character, minute)
    words = {}
    for slot in want:
        words[slot] = _word(slot, me, moves)
        if words[slot] is None:
            return None
    out = Filled(put(text, words))
    out.source, out.words = text, words
    return out


def fit(lines: list[str], character, minute: int | None = None) -> list[str]:
    """The lines this character can be told, each filled: a line whose slot nothing fills is left out."""
    return [t for t in (fill(x, character, minute) for x in lines) if t is not None]


def pick(options: list[str], n: int, where: str) -> str:
    """The nth of the lines left to say (rotating); NothingToSay, naming where they come from, when none is left."""
    if not options:
        raise NothingToSay(f"{where}: every line holds a slot this character cannot fill, and nothing is left to say")
    return options[n % len(options)]
