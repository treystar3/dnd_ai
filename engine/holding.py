"""(c267) Resolve a name against the lots reachable by one character."""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

from core.models import Entity, Item, KeyItem
from engine import inventory, items, objects


SMALL = frozenset(objects._STOP | {"leave"})
STORES = ("hand", "pack", "worn", "key", "ground", "lying")


@dataclass(frozen=True)
class Ref:
    """A lot's identity is its owner, store, place and id. The remaining fields describe the read."""
    owner: str
    store: str
    place: str
    id: str
    name: str = field(compare=False)
    extra: str = field(compare=False)
    n: int = field(compare=False)
    thing: Entity | Item | KeyItem = field(compare=False)
    slot: str = field(default="", compare=False)


@dataclass(frozen=True)
class Found:
    ref: Ref | None
    also: tuple[Ref, ...] = ()


def stem(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    key = inventory._stem(word)
    if len(key) >= 4 and key.endswith("ve"):
        return key[:-2] + "f"
    if len(key) >= 4 and key.endswith("ff"):
        return key[:-1]
    return key


def words(text: str | None) -> set[str]:
    keys = set()
    for word in re.findall(r"[a-z]+", (text or "").lower()):
        if len(word) > 1 and word not in SMALL:
            key = stem(word)
            if key not in SMALL:
                keys.add(key)
    return keys


def item_ref(owner: str, store: str, place: str, it: Item, slot: str = "") -> Ref:
    extra = " ".join(part for part in (it.title, it.good, it.material, items.base_of(it).name) if part)
    return Ref(owner, store, place, it.uid, it.name, extra, it.quantity, it, slot)


def reach(ws, actor_id: str, among: Iterable[str]) -> list[Ref]:
    """List just the requested stores, in order, from the named character's record and location."""
    player = ws.player_of(actor_id)
    character = player.character
    place = player.location
    refs = []
    for store in among:
        if store == "hand":
            refs.extend(Ref(actor_id, store, "", e.ref, e.name, "", 1, e)
                        for e in objects.carried(ws.store, actor_id))
        elif store == "pack":
            refs.extend(item_ref(actor_id, store, "", it) for it in character.inventory)
        elif store == "worn":
            refs.extend(item_ref(actor_id, store, "", it, slot) for slot, it in character.equipment.items())
        elif store == "key":
            refs.extend(Ref(actor_id, store, "", k.id, k.name, "", 1, k) for k in character.key_items)
        elif store == "ground":
            ground = inventory.ground_items(ws.store.load_place(place), ws.minutes)
            refs.extend(item_ref("", store, place, it) for it in ground)
        elif store == "lying":
            refs.extend(Ref("", store, place, e.ref, e.name, "", 1, e)
                        for e in objects.here(ws.store, place, ws.minutes))
        else:
            raise ValueError(f"unknown item store {store!r}")
    return refs


def same_lot(a: Ref, b: Ref) -> bool:
    if (a.owner, a.store, a.place) != (b.owner, b.store, b.place):
        return False
    if not isinstance(a.thing, Item) or not isinstance(b.thing, Item):
        return False
    return inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing)


def resolve(refs: Iterable[Ref], phrase: str | None, whole_words: bool = False) -> Found:
    """Rank full names before partial matches, keeping distinct ties in input order."""
    asked = words(phrase)
    if not asked:
        return Found(None)
    leaders: list[Ref] = []
    best_rank = (False, 0, 0)
    for ref in refs:
        own = words(ref.name)
        candidates = own | words(ref.extra)
        shared = asked & candidates
        if not whole_words:
            shared.update(w for w in asked - shared if len(w) >= 3 and any(w in c for c in candidates))
        if not shared:
            continue
        full = bool(own) and own <= asked
        rank = (full, len(own) if full else 0, len(shared))
        if rank > best_rank:
            leaders = [ref]
            best_rank = rank
        elif rank == best_rank and all(not same_lot(ref, old) for old in leaders):
            leaders.append(ref)
    if not leaders:
        return Found(None)
    return Found(leaders[0], tuple(leaders[1:]))
