"""(f851) The game's first-time notes: what must be told to play, shown once to each character, from data/rules/notes.yaml.

A row hangs on a deed by its class name (read for the character whose deed it is: at_deed, subscribed beside the world's reactions)
or on a moment of a fight (HANGS), which the fight scene asks for the characters it names, each with their fighter (at_moment). A
row's reading (READINGS) answers whether the note is due to that character and fills the text's slots; it is handed the
character's id and reads nothing of the scene's own character. What each character has been shown is theirs, by id, in the
campaign's row (storage/campaign.py notes_shown), read fresh at every ask and written in the operation that shows the note, so a
rolled-back operation leaves it owed. The row holds only ids of this table: it is bounded by the table, and an id taken out of the
table is dropped when the row is next written. A note goes to the page through console.note and nothing else."""
from __future__ import annotations

from pathlib import Path

from core import yamlio
from ui import console

_T = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "notes.yaml").read_text(encoding="utf-8")) or {}
NOTES: dict[str, dict] = {str(k): dict(v or {}) for k, v in (_T.get("notes") or {}).items()}

# the moments of a fight a row may hang on, and what each is read with (scenes/combat_scene.py asks them)
HANGS = {
    "fight_opening": "as a fight opens, read for each fighter's character",
    "round_end": "at the end of a round, read for the character whose line it was",
    "fight_end": "at the end of a fight won with someone fallen or yielded and rewards given (not a trial, a taming alone, foes got away)",
}


def can_be_worked(ws, who: str, fight=None, fighter=None, event=None, worked=()) -> dict | None:
    """A won fight left fallen who can be worked (skinned, butchered, cut), as the fight scene hands them in by the service's own
    test (services/fight.py FightService.workable, which the rewards count by): {remains: how}, else None."""
    from engine import loot
    if fight is None or fight.over != "victory" or not worked:
        return None
    return {"remains": loot.remains_words(list(worked))}


def always(ws, who: str, fight=None, fighter=None, event=None, worked=()) -> dict:
    """Due whenever its hang is reached."""
    return {}


READINGS = {                                     # name: (the reading, the slots it fills)
    "can_be_worked": (can_be_worked, ("remains",)),
    "always": (always, ()),
}


def deed_class(name: str) -> bool:
    """Whether a hang names a Deed class of engine/domain_events.py."""
    from engine import domain_events as de
    c = getattr(de, str(name), None)
    return isinstance(c, type) and issubclass(c, de.Deed)


def due(ws, hang: str, who: str, **at) -> list[tuple[str, str]]:
    """The notes hung here that are owed to this character and whose reading holds for them, as (id, words), in the table's order."""
    rows = [(nid, r) for nid, r in NOTES.items() if r.get("hangs") == hang]
    if not rows or not who:
        return []
    seen = set(ws.store.load_notes_shown().get(who) or [])
    out = []
    for nid, r in rows:
        if nid in seen:
            continue
        slots = READINGS[r["reads"]][0](ws, who, **at)
        if slots is not None:
            out.append((nid, str(r["text"]).format(**slots)))
    return out


def show(ws, owed: dict[str, list[tuple[str, str]]]) -> None:
    """Each note owed shown once on the page, however many characters it is owed to, and marked for each of them."""
    if not any(owed.values()):
        return
    for text in dict.fromkeys(t for got in owed.values() for _nid, t in got):
        console.note(text)
    mark(ws.store, {who: [nid for nid, _t in got] for who, got in owed.items() if got})


def mark(store, add: dict[str, list[str]]) -> None:
    """The ids added to each character's row, and the row written holding only ids of the table."""
    row = store.load_notes_shown()
    for who, ids in add.items():
        row[who] = list(dict.fromkeys([*(row.get(who) or []), *ids]))
    kept = {who: [i for i in ids if i in NOTES] for who, ids in row.items()}
    store.save_notes_shown({who: ids for who, ids in kept.items() if ids})


def at_deed(ws, event) -> None:
    """A deed done: the notes hung on its class, for the character whose deed it is. A deed that names no one shows nothing."""
    who = getattr(event, "by", "")
    if who:
        show(ws, {who: due(ws, type(event).__name__, who, event=event)})


def at_moment(ws, moment: str, fight, readers: list, worked=()) -> None:
    """A moment of a fight, read for each (character id, their fighter) the scene hands in, with the fallen who can be worked."""
    if moment not in HANGS:
        raise ValueError(f"no such moment of a fight: {moment!r}")
    owed: dict = {}
    for who, fighter in readers:
        owed.setdefault(who, []).extend(due(ws, moment, who, fight=fight, fighter=fighter, worked=worked))
    show(ws, owed)
