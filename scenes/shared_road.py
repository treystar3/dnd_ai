"""The enrolled support's two approaches and the point a journey actually reaches (c198)."""
from __future__ import annotations

from dataclasses import dataclass

import config
from core.models import Item
from engine import items, roads, shared_support
from ui import console
from world.loader import Place


def active(ws):
    return shared_support.RULES["site"]["near"] in ws.world.places


def enroll(ws):
    if not config.SHARED_CONSEQUENCES:
        return None
    site = shared_support.RULES["site"]
    feature = shared_support.enroll(ws.store, site["ref"], site["near"], site["far"], name=site["name"])
    restore(ws)
    return feature


def restore(ws):
    site = shared_support.RULES["site"]
    if not ws.store.load_entity(site["ref"]):
        return
    world = ws.world
    road = world.roads[site["road"]]
    span = world.travel_minutes(road.from_, road.to)
    near = round(site["fraction"] * span)
    for side, distance in (("near", near), ("far", near + 1)):
        anchor = world.places[road.from_ if side == "near" else road.to]
        world.add_place(Place(id=site[side], name=site[side + "_name"], type=roads.STOP_TYPE, region=anchor.region,
                              biome=anchor.biome, connects={road.from_: distance, road.to: span - distance}))
    world.link(site["near"], site["far"], 1)
    for record in ws.store.characters():
        if record.road:
            link_stop(world, record.road["id"])


def link_stop(world, place):
    site = shared_support.RULES["site"]
    if site["near"] not in world.places or place in (site["near"], site["far"]):
        return
    road = world.roads[site["road"]]
    if not roads.on_road(world, place, road.id):
        return
    for bank in (site["near"], site["far"]):
        distance = abs(_position(world, road, bank) - _position(world, road, place))
        world.link(place, bank, max(1, round(distance)))


def _position(world, road, place):
    span = world.travel_minutes(road.from_, road.to)
    if place == road.from_:
        return 0
    if place == road.to:
        return span
    if roads.on_road(world, place, road.id):
        ways = world.places[place].connects
        return span * ways[road.from_] / (ways[road.from_] + ways[road.to])
    return None


def stop_geometry(world, a, b):
    site = shared_support.RULES["site"]
    if site["near"] in world.places:
        road = world.roads[site["road"]]
        start, end = _position(world, road, a), _position(world, road, b)
        if start is not None and end is not None:
            return max(1, round(abs(start - end))), road.name
    return None


def closure_leg(ws, a, b, road_id, at):
    """A closure may share this segment. A traveler standing on it keeps their approach side."""
    site = shared_support.RULES["site"]
    if road_id != site["road"] or not active(ws):
        return None
    road = ws.world.roads[road_id]
    start, end = _position(ws.world, road, a), _position(ws.world, road, b)
    if start is None or end is None:
        return None
    mark = at * ws.world.travel_minutes(road.from_, road.to)
    stop = ws.here_stop() or {}
    behind = stop.get("behind") or stop.get("from")

    def far_side(place, distance):
        if distance == mark and place == stop.get("id"):
            return behind == road.to
        return distance > mark or (distance == mark and place == site["far"])

    crosses = far_side(a, start) != far_side(b, end)
    fraction = (mark - start) / (end - start) if end != start else 0
    return crosses, min(1, max(0, fraction))


def fork_distance(ws, top, group):
    distance = group["fork_minutes"]
    for choice in group["members"]:
        found = ws.world.path(top, choice["to"])
        if found and (passage := encounter(ws, found[0])):
            _, bank_distance = approach(ws, found[0], passage)
            distance = min(distance, bank_distance)
    return distance


@dataclass(frozen=True)
class Passage:
    index: int
    fraction: float
    bank: str
    assessment: shared_support.Passage

    def reached(self, stretches, walked):
        if not self.assessment.admitted:
            return walked >= sum(m for _, _, m in stretches)
        return walked >= sum(m for _, _, m in stretches[:self.index]) + stretches[self.index][2] * self.fraction


def encounter(ws, route):
    site = shared_support.RULES["site"]
    if site["near"] not in ws.world.places:
        return None
    road = ws.world.roads[site["road"]]
    mark = _position(ws.world, road, site["near"]) + 0.5
    for i, (a, b) in enumerate(zip(route, route[1:])):
        start, end = _position(ws.world, road, a), _position(ws.world, road, b)
        if start is None or end is None or (start < mark) == (end < mark):
            continue
        bank, opposite = (site["near"], site["far"]) if start < end else (site["far"], site["near"])
        assessment = shared_support.crossing(ws, ws.acting, site["ref"], bank, opposite)
        return Passage(i, (mark - start) / (end - start), bank, assessment)
    return None


def approach(ws, route, passage):
    clipped = route[:passage.index + 1]
    if clipped[-1] != passage.bank:
        clipped.append(passage.bank)
    return clipped, sum(ws.world.travel_minutes(a, b) for a, b in zip(clipped, clipped[1:]))


def _manifest(lots):
    return ", ".join(f"{items.display_name(item)} x{item.quantity}" for item in lots)


def acknowledge(ws, passage):
    result = passage.assessment
    me = ws.player_of(ws.acting)
    place = ws.world.places[me.location].name
    words = shared_support.RULES["travel"]
    if result.admitted:
        lines = [words["crossed"].format(origin=ws.world.places[result.origin].name, destination=ws.world.places[result.destination].name)]
    else:
        if me.location != result.origin:
            raise ValueError("refused traversal did not end at the approach")
        lines = [shared_support.RULES["site"]["blocked"], words["stayed"].format(place=place)]
    lots = {(ws.acting, item.uid): item for item in me.character.inventory}
    if result.carrier_ref:
        cart = shared_support.carrier_for(ws.store, ws.acting, me.location)
        if not cart or cart.ref != result.carrier_ref:
            raise ValueError("the bound carrier did not arrive with its operator")
        cargo = [Item.model_validate(row) for row in cart.data["cargo"]]
        lots.update({(cart.ref, item.uid): item for item in cargo})
        lines.append(words["loaded_cart" if cargo else "empty_cart"].format(carrier=cart.name, place=place, cargo=_manifest(cargo)))
    carried = []
    for holder, uid, quantity in result.heavy_lots:
        actual = lots.get((holder, uid))
        if actual is None or actual.quantity != quantity:
            raise ValueError("the assessed lot changed during travel")
        if holder == ws.acting:
            carried.append(actual)
    if carried:
        lines.append(words["pack"].format(cargo=_manifest(carried)))
    note = " ".join(lines)
    shared_support.record_crossing(ws, ws.acting, result)
    if result.admitted:
        console.note(note)
    else:
        ws.refuse_for(ws.acting, note, private=True)
    return note
