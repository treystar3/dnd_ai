"""(f852) Someone who goes along with a character by their own choice (data/rules/lifecycles.yaml goes_along). A row of the registry
names the person (links.npc), the character they go with (owner, by id) and, from the caller, the places of the range and the place
they are set down at (data). Along, they are wherever that character arrives within the range, at any hour, and never in the party;
arriving outside it, they are set down and wait there, keeping that place's hours as anyone of it; what would carry them elsewhere
leaves them there (held), what removes a person still removes them, and the character back anywhere in that town, within the range,
takes them up again. The scene's side is in scenes/arc_actions.py (bring_prisoners, begin_going_along, end_going_along)."""
from __future__ import annotations

from core.models import Entity
from engine import entities, pulse, roads

KIND = "goes_along"
ALONG, WAITING, PARTED = "along", "waiting", "parted"


def ref_of(npc_id: str) -> str:
    return f"{KIND}:{npc_id}"


def in_range(world, places, place_id: str) -> bool:
    """A place is in the range when it or its town is listed; a stop on the road when both its ends are."""
    if roads.is_stop(world, place_id):
        a, b, _ = roads.spot(world, place_id) or (place_id, place_id, 0.0)
        return a != place_id and in_range(world, places, a) and in_range(world, places, b)
    return place_id in places or pulse.town_of(world, place_id) in places


def begin(store, world, npc, who: str, places, set_down: str, minute: int) -> Entity:
    """A going-along begun, along: refused (ValueError) for a range or a set-down place the world does not hold, or one already going."""
    places = list(places or [])
    unknown = [p for p in places + [set_down] if p not in world.places or roads.is_stop(world, p)]
    if not places or unknown:
        raise ValueError(f"a going-along names places the world does not hold: {unknown or 'no range'}")
    was = store.load_entity(ref_of(npc.id))
    if was is not None and not entities.final(was):
        raise ValueError(f"{npc.id} already goes along with {was.owner}")
    return entities.begin(store, KIND, ref_of(npc.id), npc.name, minute, pronoun=entities.GENDER.get(npc.gender, "they"), people=npc.people,
                          place=npc.location, owner=who, links={"npc": npc.id}, data={"range": places, "set_down": set_down})


def set_down(store, e: Entity, minute: int) -> str:
    """The character went outside the range: the person is set down at the row's place, waiting. Returns where."""
    npc, at = store.load_npc(e.links["npc"]), e.data["set_down"]
    if npc.location != at:
        pulse.move_npc(store, npc, at)
    entities.move(store, e, WAITING, minute)
    return at


def lost(store, e: Entity, minute: int) -> bool:
    """A row whose person is gone or has no record: parted, so no state of it outlives them. True when it was."""
    nid = e.links.get("npc", "")
    if nid and store.npc_exists(nid) and not store.load_npc(nid).gone:
        return False
    if not entities.final(e):
        entities.move(store, e, PARTED, minute)
    return True


def person_gone(store, npc_id: str, minute: int) -> None:
    """The world has taken someone out of the story: their going-along, in any state, is parted with them."""
    e = store.load_entity(ref_of(npc_id))
    if e is not None and not entities.final(e):
        entities.move(store, e, PARTED, minute)


def take_up(store, world, who: str, place_id: str, minute: int) -> list[str]:
    """Those waiting for the character `who` in the town of this place, where their record says they stand, when this place is within
    their range: along again, for the caller to carry to this place."""
    out, town = [], pulse.town_of(world, place_id)
    for e in store.find_entities(kind=KIND, state=WAITING, owner=who):
        nid = e.links.get("npc", "")
        if lost(store, e, minute):
            continue
        if pulse.town_of(world, store.load_npc(nid).location) == town and in_range(world, e.data.get("range") or [], place_id):
            entities.move(store, e, ALONG, minute)
            out.append(nid)
    return out


def end(store, world, e: Entity, minute: int, place: str = "") -> None:
    """Parted: the person stays where they stand, or is left at `place`; never at a stop on the road, which goes with its people."""
    if place and (place not in world.places or roads.is_stop(world, place)):
        raise ValueError(f"no place {place!r} to leave them at")
    npc = store.load_npc(e.links["npc"]) if store.npc_exists(e.links.get("npc", "")) else None
    if npc is not None and not npc.gone:
        if not place and roads.is_stop(world, npc.location):
            place = e.data["set_down"]
        if place and npc.location != place:
            pulse.move_npc(store, npc, place)
    entities.move(store, e, PARTED, minute)


def kept(store, who: str = "") -> set[str]:
    """The people going along with a character now, by id: what would carry them elsewhere or take them out of the story leaves them
    where they are. (f1056) who: with this character alone."""
    return {e.links.get("npc", "") for e in store.find_entities(kind=KIND, state=ALONG, owner=who)} - {""}


def held(store) -> set[str]:
    """(f864) The people going along with a character or waiting for one, by id: what would carry them elsewhere leaves them where they
    are, so one waiting is found where they wait. What removes a person reads kept() instead."""
    return {e.links.get("npc", "") for e in store.find_entities(kind=KIND, state=(ALONG, WAITING))} - {""}
