"""(f851) The game's first-time notes: what must be told to play, shown once to each character, from data/rules/notes.yaml.

A row hangs on a deed by its class name (read for the character whose deed it is: at_deed, subscribed beside the world's reactions)
or on one or more moments (HANGS): a moment of a fight, which the fight scene asks for the characters it names, each with their
fighter (at_moment), or the turn's end, which the turn asks for the acting character (at_turn_end). A row's reading (READINGS)
answers whether the note is due to that character and fills the text's slots; it is handed the character's id and what the asker
knows of the moment (At), and reads nothing of the scene's own character. What each character has been shown is theirs, by id, in
the campaign's row (storage/campaign.py notes_shown), read fresh at every ask and written in the operation that shows the note, so a
rolled-back operation leaves it owed. The row holds only ids of this table: it is bounded by the table, and an id taken out of the
table is dropped when the row is next written. A note goes to the page through console.note and nothing else, and (f1058) one
noted while an input is played is the last thing of that input's page (engine/operation.py Operation.last)."""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path

from core import yamlio
from engine import operation, pools
from ui import console

_T = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "notes.yaml").read_text(encoding="utf-8")) or {}
NOTES: dict[str, dict] = {str(k): dict(v or {}) for k, v in (_T.get("notes") or {}).items()}

# the moments a row may hang on: who asks for each (a fight, or the turn), and what each is read with
HANGS = {
    "fight_opening": ("fight", "as a fight opens, read for each fighter's character"),
    "round_end": ("fight", "at the end of a round, read for the character whose line it was"),
    "fight_end": ("fight", "at the end of a fight won with someone fallen or yielded and rewards given (not a trial, a taming alone, "
                           "foes got away)"),
    "turn_end": ("turn", "once a typed line or a pane's command is played and told, outside a fight, read for the acting character"),
}


@dataclass(frozen=True)
class At:
    """(f854) What the asker knows of the moment, handed to every reading: the fight and the character's fighter at a fight's moment,
    the deed at a deed, the fallen the service says can be worked, and whose pack a hand-over takes from (the id, and the pack)."""
    fight: object = None
    fighter: object = None
    event: object = None
    worked: tuple = ()
    pack_of: str = ""
    pack: tuple = ()
    row: dict = field(default_factory=dict)      # (f1058) the row being read, for the numbers it gives its reading


def can_be_worked(ws, who: str, at: At) -> dict | None:
    """A won fight left fallen who can be worked (skinned, butchered, cut), as the fight scene hands them in by the service's own
    test (services/fight.py FightService.workable, which the rewards count by): {remains: how}, else None."""
    from engine import loot
    if at.fight is None or at.fight.over != "victory" or not at.worked:
        return None
    return {"remains": loot.remains_words(list(at.worked))}


def always(ws, who: str, at: At) -> dict:
    """Due whenever its hang is reached."""
    return {}


def _record(ws, who: str):
    """The character's own record by id, or None where the scene holds none for them."""
    try:
        return ws.player_of(who)
    except (ValueError, AttributeError):
        return None


def hall_unjoined(ws, who: str, at: At) -> dict | None:
    """(f854) N0: the character stands in a guild hall itself (f987) and has no rank. {fee}: the joining fee as the clerk's refusal
    says it."""
    from engine import money, quests
    me = _record(ws, who)
    if me is None or me.guild_rank or getattr(ws.world.places.get(me.location), "type", "") != "guild":
        return None
    return {"fee": money.words(quests.G["joining_fee"])}


def contract_afar(ws, who: str, at: At) -> dict | None:
    """(f854) N1, on a contract taken: its place lies outside the town it was taken in and a way there exists (world.path). {place},
    {walk} (clock.walk_words, which says the means itself) and {town}."""
    from engine import clock, mapview
    me, q = _record(ws, who), None
    if me is not None and at.event is not None:
        q = next((x for x in me.quests if str(x.get("id")) == str(getattr(at.event, "quest", ""))), None)
    place = (q or {}).get("place")
    if not place or place not in ws.world.places or me.location not in ws.world.places:
        return None
    town = mapview.top_of(ws.world, me.location)
    if mapview.top_of(ws.world, place) == town:
        return None
    way = ws.world.path(town, place)
    if way is None:
        return None
    return {"place": ws.world.places[place].name, "walk": clock.walk_words(way[1]), "town": ws.world.places[town].name}


def quarry_word(world, creature_id: str) -> str:
    """(f854) The word a search for this creature is typed with: the plural a hunt's title uses, where the search's own matching
    (engine/encounters.py matching) finds the creature by it, else the creature's name in lower case."""
    from engine import encounters, quests
    name = world.bestiary[creature_id].name
    many = quests.plural(name)
    return many if creature_id in encounters.matching(world, [creature_id], many) else name.lower()


def hunt_here(ws, who: str, at: At) -> dict | None:
    """(f854) N2: the character stands in the place of a hunt or bounty they hold, its quarry not yet all found (the test a search's
    quarry reads, scenes/world.py on_search). {quarry}: quarry_word."""
    me = _record(ws, who)
    if me is None:
        return None
    q = next((x for x in me.quests if x.get("kind") in ("hunt", "bounty") and x.get("place") == me.location
              and x.get("progress", 0) < x.get("count", 1) and x.get("creature") in ws.world.bestiary), None)
    return {"quarry": quarry_word(ws.world, q["creature"])} if q else None


def foe_word(world, fight) -> str:
    """(f854) A foe standing in the fight by its kind, in lower case: the creature it is (never a person's own name); '' when no foe
    standing is of a kind the bestiary holds."""
    from engine import combat
    return next((w for w in (combat.kind_word(world.bestiary, e) for e in fight.enemies()) if w), "")


def fight_foe(ws, who: str, at: At) -> dict | None:
    """(f854) N3: a fight with a foe of a kind standing. {foe}: foe_word."""
    foe = foe_word(ws.world, at.fight) if at.fight is not None else ""
    return {"foe": foe} if foe else None


def _own_word(fight, seen: str, allies: list, due=lambda a: True, head: bool = False):
    """(f854) The first of these allies for whom `due` holds and whose word, as the character behind `seen` knows them, no other of
    them shares (a form two share is no one's, scenes/combat_scene.py known_forms): (ally, word), or (None, '')."""
    from engine import combat
    words = [combat.called(fight, seen, a, short=True).lower() for a in allies]
    for a, w in zip(allies, words):
        if due(a) and words.count(w) == 1:
            return a, combat.called(fight, seen, a, short=True, head=head)
    return None, ""


def _items_allowed(at: At, who: str) -> bool:
    """(f854) The fight allows items (no trial), a foe stands, and the pack a hand-over takes from is this character's own: the
    item's use reads the scene's own character's pack (services/fight.py item_for), so any other character is told nothing of it."""
    f = at.fight
    return f is not None and not f.duel and bool(f.enemies()) and bool(who) and who == at.pack_of


def hurt_with_healer(ws, who: str, at: At) -> dict | None:
    """(f854) N4: the character's fighter is at or under the row's health_share (f1058), items are
    allowed, and their pack holds a good that heals in a fight (engine/inventory.py fight_healer, the one the hand-over falls back
    on). {item}: its name."""
    from engine import inventory
    x = at.fighter
    if x is None or not _items_allowed(at, who) or x.hp > at.row["health_share"] * x.max_hp:
        return None
    item = inventory.fight_healer(list(at.pack))
    return {"item": inventory.GOODS[item.good].name} if item is not None else None


def ally_hurt_with_healer(ws, who: str, at: At) -> dict | None:
    """(f854) N5: someone an item can be handed to (engine/combat.py takes_items, the hand-over's own test) is at or under the row's
    health_share (f1058), items are allowed, and the pack holds a good that heals. {name}: the first such ally whose word, as this character knows them, is theirs alone
    (_own_word); {item}."""
    from engine import combat, inventory
    if at.fighter is None or not _items_allowed(at, who):
        return None
    ally, name = _own_word(at.fight, at.fighter.id, [a for a in at.fight.allies() if combat.takes_items(a)],
                          lambda a: a.hp <= at.row["health_share"] * a.max_hp)
    item = inventory.fight_healer(list(at.pack)) if ally is not None else None
    if item is None:
        return None
    return {"name": name, "item": inventory.GOODS[item.good].name}


def _waits_on_word(fight) -> bool:
    """(f1058) Whether the fight will wait for one word of theirs (Combat.waits_on_word); a fight that knows of none waits for nothing."""
    return bool(getattr(fight, "waits_on_word", False))


def ally_takes_orders(ws, who: str, at: At) -> dict | None:
    """(f854) N6: someone who takes orders (engine/combat.py takes_orders, the orders' own test) fights beside the character, and a foe
    of a kind stands. {name}: the first such ally whose word is theirs alone (_own_word), opening the line; {foe}: foe_word, which an
    order is matched by (engine/combat.py by_kind). (f1058) Not while the fight waits for a word of theirs (_waits_on_word)."""
    from engine import combat
    f = at.fight
    if f is None or at.fighter is None or _waits_on_word(f):
        return None
    ally, name = _own_word(f, at.fighter.id, [a for a in f.allies() if combat.takes_orders(a)], head=True)
    foe = foe_word(ws.world, f) if ally is not None else ""
    if not foe:
        return None
    return {"name": name, "foe": foe}


def resting(ws, who: str, at: At) -> dict | None:
    """(f1058) The character is under the row's health_share, in no fight, where the rest command would take them
    (WorldScene.rest_barred) and nothing comes on a wait (WorldScene.wait_exposed). Both read the character whose turn it is, so no
    other is told."""
    me = _record(ws, who)
    if me is None or who != ws.acting or ws.combat:
        return None
    if pools.current(me.character, "health") >= at.row["health_share"] * pools.maximum(me.character, "health"):
        return None
    camped = ws.camp_active()
    if ws.rest_barred() or ws.wait_exposed(camped, camped and ws.plain_camped()):
        return None
    return {}


READINGS = {                                     # name: (the reading, the slots it fills)
    "can_be_worked": (can_be_worked, ("remains",)),
    "always": (always, ()),
    "hall_unjoined": (hall_unjoined, ("fee",)),
    "contract_afar": (contract_afar, ("place", "walk", "town")),
    "hunt_here": (hunt_here, ("quarry",)),
    "fight_foe": (fight_foe, ("foe",)),
    "hurt_with_healer": (hurt_with_healer, ("item",)),
    "ally_hurt_with_healer": (ally_hurt_with_healer, ("name", "item")),
    "ally_takes_orders": (ally_takes_orders, ("name", "foe")),
    "resting": (resting, ()),
}
# (f1058) readings that need the row's health_share, a share of maximum health (engine/data_check.py notes_problems)
NEEDS_SHARE = ("hurt_with_healer", "ally_hurt_with_healer", "resting")


def deed_class(name: str) -> bool:
    """Whether a hang names a Deed class of engine/domain_events.py."""
    from engine import domain_events as de
    c = getattr(de, str(name), None)
    return isinstance(c, type) and issubclass(c, de.Deed)


def hangs_of(row: dict) -> tuple:
    """(f854) What a row hangs on, as a tuple: one deed or moment, or a list of moments."""
    h = row.get("hangs")
    return tuple(h) if isinstance(h, list) else (h,)


def words_of(row: dict) -> str:
    """(f854) The row's words for the page in use: the terminal's own where the row has them and no window draws the game."""
    return str(row.get("text_terminal") if row.get("text_terminal") and not console.windowed() else row["text"])


def due(ws, hang: str, who: str, at: At) -> list[tuple[str, str]]:
    """The notes hung here that are owed to this character and whose reading holds for them, as (id, words), in the table's order."""
    rows = [(nid, r) for nid, r in NOTES.items() if hang in hangs_of(r)]
    if not rows or not who:
        return []
    seen = set(ws.store.load_notes_shown().get(who) or [])
    out = []
    for nid, r in rows:
        if nid in seen:
            continue
        slots = READINGS[r["reads"]][0](ws, who, replace(at, row=r))
        if slots is not None:
            text = words_of(r).format(**slots)
            out.append((nid, text[:1].upper() + text[1:]))      # (f854) a slot that opens the note opens it with a capital
    return out


def show(ws, owed: dict[str, list[tuple[str, str]]]) -> None:
    """Each note owed shown once on the page, however many characters it is owed to, and marked for each of them. (f1058) Inside an
    operation its call is set to be told last."""
    if not any(owed.values()):
        return
    op = operation.current()
    for text in dict.fromkeys(t for got in owed.values() for _nid, t in got):
        mark_at = len(op.held) if op is not None else 0
        console.note(text)
        if op is not None:
            op.last.extend(op.held[mark_at:])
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
        show(ws, {who: due(ws, type(event).__name__, who, At(event=event))})


def at_moment(ws, moment: str, fight, readers: list, worked=(), pack_of: str = "", pack=()) -> None:
    """A moment of a fight, read for each (character id, their fighter) the scene hands in, with the fallen who can be worked and
    whose pack a hand-over takes from."""
    if HANGS.get(moment, ("",))[0] != "fight":
        raise ValueError(f"no such moment of a fight: {moment!r}")
    owed: dict = {}
    for who, fighter in readers:
        at = At(fight=fight, fighter=fighter, worked=tuple(worked), pack_of=pack_of, pack=tuple(pack))
        owed.setdefault(who, []).extend(due(ws, moment, who, at))
    show(ws, owed)


def at_turn_end(ws, who: str) -> None:
    """(f854) The turn's end, outside a fight: the notes hung there, for the acting character, inside the operation that ends the turn
    so the note and its mark stand or fall together. A character shown them all costs one read of the row."""
    show(ws, {who: due(ws, "turn_end", who, At())})
