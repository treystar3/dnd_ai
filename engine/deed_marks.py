"""(c204) Physical evidence left on an enrolled surface, read through a later actor's own footing."""
from dataclasses import dataclass

from engine import actor, features, objects, operation


PLACEMENTS = {"waterline": "at the waterline", "high_dry": "high on the dry surface",
              "low_dry": "low on the dry surface", "dry": "on the dry surface", "surface": "on the surface"}
SHAPES = ("arrow", "line", "dot")


def arrived(state, destination, previous_ref):
    # (c204) Only a real crossing into this surface can ground "the way I came in".
    if destination and previous_ref == destination.ref:
        return
    state.deed_arrival = None
    if destination and destination.data.get("deed_surface") and previous_ref and previous_ref in destination.data.get("links", ()):
        state.deed_arrival = (destination.ref, previous_ref)


def _surface(ws, who, arriving):
    if ws.acting != who:
        return None
    state = ws.player_of(who) if arriving else ws.store.load_player(who)
    if not state.spot:
        return None
    site = ws.store.load_entity(state.spot)
    if (site and site.place == state.location and site.kind == "feature" and site.state not in ("unseen", "gone")
            and isinstance(site.data.get("deed_surface"), dict) and site.data.get("incarnation")):
        return state, site
    return None


def _directions(ws, who, site):
    directions = []
    for ref in dict.fromkeys(site.data.get("links", ())):
        target = ws.store.load_entity(ref)
        if (target and target.ref != site.ref and target.kind == "feature" and target.place == site.place
                and target.state not in ("gone", "unseen") and features.in_sight(ws, target, who)):
            directions.append(dict(ref=ref, name=target.name, open=features.open_now(target, ws.minutes, ws.store, who)[0]))
    return directions


def _medium(entity):
    return entity.data.get("deed_medium") == "chalk" and bool(entity.data.get("incarnation"))


def view(ws, who, *, arriving=False):
    # (c204) The movement operation's own footing precedes its save and is the source of that arrival's page.
    located = _surface(ws, who, arriving)
    if located is None:
        return None
    state, site = located
    directions = _directions(ws, who, site)
    geometry = site.data["deed_surface"]
    band = features.tide(ws.minutes)[0] if geometry.get("waterline") is True else ""
    placements = ["surface", *geometry.get("placements", ())]
    if band:
        placements.append("waterline")
    source = ""
    if state.deed_arrival and state.deed_arrival[0] == site.ref:
        source = next((d["ref"] for d in directions if d["ref"] == state.deed_arrival[1]), "")
    surface = dict(ref=site.ref, name=geometry.get("name", site.name), aliases=geometry.get("aliases", []),
                   station_name=site.name)
    return dict(surface=surface, directions=directions, came_from=source,
                materials=[dict(ref=e.ref, name=e.name, medium=e.data["deed_medium"])
                           for e in objects.carried(ws.store, who) if _medium(e)],
                placements=placements, band=band, mark=site.data.get("deed_mark"))


@dataclass(frozen=True)
class Offer:
    actor: str
    action: str
    surface_ref: str
    material_ref: str
    shape: str
    placement: str
    direction_ref: str
    versions: tuple


@dataclass(frozen=True)
class Station:
    actor: str
    place: str
    facts: dict
    revision: int
    incarnation: int
    materials: dict
    destinations: dict

    def prepare(self, action, *, surface_ref, material_ref="", shape="", placement="", direction_ref=""):
        if self.facts["surface"]["ref"] != surface_ref:
            return None
        material_version = 0
        route_version = ()
        if action == "inscribe":
            if (self.facts["mark"] is not None or shape not in SHAPES or placement not in self.facts["placements"]
                    or (placement == "waterline" and not self.facts["band"]) or (shape == "arrow") != bool(direction_ref)):
                return None
            if direction_ref and direction_ref not in self.destinations:
                return None
            if material_ref not in self.materials:
                return None
            material_version = self.materials[material_ref].data["incarnation"]
        elif action == "route_status":
            mark = self.facts["mark"]
            route = self.destinations.get(direction_ref)
            if (not mark or mark["shape"] != "arrow" or mark["direction_ref"] != direction_ref or not route
                    or any((material_ref, shape, placement))):
                return None
            route_version = (tuple(sorted(mark.items())), route.data.get("incarnation"))
        elif action not in ("inspect", "compare", "observe") or any((material_ref, shape, placement, direction_ref)):
            return None
        if action == "observe" and not self.facts["band"]:
            return None
        band = self.facts["band"] if placement == "waterline" or action in ("compare", "observe") else ""
        versions = (self.revision, self.incarnation, material_version, band, *route_version)
        return Offer(self.actor, action, surface_ref, material_ref, shape, placement, direction_ref, versions)


def station(ws, who):
    # (c205) All offers for the current surface share a single inventory and exit snapshot.
    with ws.store.transaction():
        facts = view(ws, who)
        if not facts:
            return None
        site = ws.store.load_entity(facts["surface"]["ref"])
        materials = {m["ref"]: ws.store.load_entity(m["ref"]) for m in facts["materials"]}
        destinations = {d["ref"]: ws.store.load_entity(d["ref"]) for d in facts["directions"]}
        return Station(who, site.place, facts, ws.store.revision(), site.data["incarnation"], materials, destinations)


def prepare(ws, who, action, *, surface_ref, material_ref="", shape="", placement="", direction_ref=""):
    here = station(ws, who)
    if here is None:
        return None
    return here.prepare(action, surface_ref=surface_ref, material_ref=material_ref, shape=shape,
                        placement=placement, direction_ref=direction_ref)


def route_access(ws, who, target):
    """A way as this character finds it from where they are: a look, which teaches no secret (f1003)."""
    opened, reason, eyes = features.try_way(ws, who, target, stopped=False)
    facts = {"ref": target.ref, "name": target.name, "open": opened, "reason": reason, **eyes}
    if target.data.get("open") == "low_tide":
        facts["band"] = features.tide(ws.minutes)[0]
    return facts


def execute(ws, offer, *, keep_medium=False):
    op = operation.current()
    if not offer or not op or actor.current() is not ws.actor or not op.actor == ws.acting == offer.actor:
        return {"status": "unavailable"}
    with ws.store.transaction():
        current = prepare(ws, offer.actor, offer.action, surface_ref=offer.surface_ref, material_ref=offer.material_ref,
                          shape=offer.shape, placement=offer.placement, direction_ref=offer.direction_ref)
        if offer.action == "route_status" and current and current.versions[1:] == offer.versions[1:]:
            # (c205) Checking a formerly blocked way grants its present condition, never a crossing when it opens.
            target = ws.store.load_entity(offer.direction_ref)
            access = route_access(ws, offer.actor, target)
            return {"status": "route_open" if access["open"] else "route_closed", "surface_ref": offer.surface_ref,
                    "access": access}
        if current != offer:
            return {"status": "stale"}
        facts = view(ws, offer.actor)
        if offer.action == "observe":
            return dict(status="observed", surface_ref=offer.surface_ref, current_band=facts["band"])
        mark = facts["mark"]
        if offer.action == "inscribe":
            mark = dict(shape=offer.shape, placement=offer.placement, direction_ref=offer.direction_ref,
                        band=facts["band"] if offer.placement == "waterline" else "")
            site = ws.store.load_entity(offer.surface_ref)
            material = ws.store.load_entity(offer.material_ref)
            if keep_medium:
                mark["medium"] = material.data["deed_medium"]
            site.data["deed_mark"] = mark
            objects.change(ws.store, material, "gone", ws.minutes, "consumed")
            ws.store.save_entity(site)
            operation.transfer(offer.actor, "out", material.name)
        direction = next((d for d in facts["directions"] if mark and d["ref"] == mark["direction_ref"]), None)
        result = dict(surface_ref=offer.surface_ref, mark=mark, direction=direction)
        if offer.action == "compare" and facts["band"]:
            result["current_band"] = facts["band"]
        if offer.action == "inscribe":
            return dict(result, status="marked", consumed_ref=material.ref)
        if mark is None:
            return dict(result, status="no_mark")
        if offer.action == "inspect":
            return dict(result, status="inspected")
        if not (mark["band"] and facts["band"]):
            return dict(result, status="no_reference")
        return dict(result, status="compared", endpoint_bands="same" if facts["band"] == mark["band"] else "different")
