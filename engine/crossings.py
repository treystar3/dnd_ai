"""(c119) Shared walls join exact places or local features. A temporary door belongs to the wall."""
from dataclasses import dataclass
import hashlib

from engine import features, party, pulse

RULE = features.F["chalk_door"]


@dataclass(frozen=True)
class Wall:
    anchor: str
    here: tuple[str, str]
    beyond: tuple[str, str]
    label: str
    warded: bool = False

    @property
    def id(self):
        sides = sorted((self.here, self.beyond))
        key = "|".join(place + "/" + spot for place, spot in sides)
        return "wall_" + hashlib.sha256(key.encode()).hexdigest()[:24]


def traveler_position(state, traveler=""):
    if not traveler or traveler == state.character.id:
        return state.location, state.spot
    member = next((m for m in state.party if m["id"] == traveler), None)
    if member is not None:
        if not member.get("active", True) or any(member.get(k) for k in ("fallen", "down", "tutorial")):
            return None
        if member.get("station"):
            return tuple(member["station"])
        if member.get("held_at") or state.party_mode == "hold":
            return member.get("held_at") or state.party_hold_at, ""
        return state.location, state.spot
    companion = next((c for c in state.character.companions if c.id == traveler), None)
    if companion is not None and companion.active:
        return companion.station or (state.location, state.spot)
    return None


def _local(ws, place, spot):
    parts = {e.ref: e for e in features.here(ws.store, place.id)}
    if spot not in parts:
        return []
    # (c119) Authored walls also apply to parts already present in a campaign before this rule.
    own = {spec["id"]: features.ref_of(place.id, features.slug(spec["name"])) for spec in place.features}
    pairs = {}
    for spec in place.features:
        for dst, flags in spec.get("walls", {}).items():
            if dst in own:
                pairs[tuple(sorted((own[spec["id"]], own[dst])))] = flags or {}
    for e in parts.values():
        for dst, flags in e.data.get("walls", {}).items():
            pairs[tuple(sorted((e.ref, dst)))] = flags or {}
    out = []
    for pair, flags in pairs.items():
        if spot not in pair:
            continue
        dest = parts.get(pair[0] if pair[1] == spot else pair[1])
        if dest is None or dest.ref == spot:
            continue
        label = "the wall toward " + dest.name if dest.state != "unseen" else "the adjoining wall"
        out.append(Wall(place.id, (place.id, spot), (place.id, dest.ref), label, bool(flags.get("warded"))))
    return out


def _boundaries(ws, pos):
    if not pos:
        return []
    pid, spot = pos
    p = ws.world.places.get(pid)
    if p is None or not features.walked_to(p):
        return []
    if spot:
        return _local(ws, p, spot)
    out = []
    for other in ws.world.neighbors(pid):
        target = ws.world.places[other]
        inside = p if p.parent == other else target if target.parent == pid else None
        if inside is None or not inside.exterior_wall:
            continue
        out.append(Wall(inside.id, pos, (other, ""), "the outer wall of " + inside.name))
    return out


def _blocking(ws, wall):
    if wall.warded:
        return RULE["warded"]
    where, ref = wall.beyond
    if ref:
        target = ws.store.load_entity(ref)
        if target is None or target.state == "gone":
            return RULE["no_wall"]
        opened, reason = features.open_now(target, ws.minutes)     # (f1003) no store: what stands on the part never shuts this other way in
        return "" if opened else reason
    if where not in pulse.way_out(ws.world, wall.here[0]):
        reason = pulse.closed_reason(ws.store, where, ws.minutes)
        if reason:
            return reason
    return ""


def _at(ws, actor_id):
    state = ws.player_of(actor_id)
    return [] if state.delve or state.road or ws.combat else _boundaries(ws, traveler_position(state))


def _alive(ws, wall):
    row = ws.store.load_place(wall.anchor).chalk_doors.get(wall.id)
    return bool(row and row["until"] > ws.minutes)


def walls(ws, actor_id):
    return [{"id": w.id, "label": w.label} for w in _at(ws, actor_id) if not _blocking(ws, w)]


def entrances(ws, actor_id):
    state = ws.player_of(actor_id)
    return {("threshold:" + wall.id.removeprefix("wall_")): ws.world.places[wall.beyond[0]]
            for wall in _at(ws, actor_id) if not wall.beyond[1] and wall.anchor != state.location
            and ws.world.places[wall.beyond[0]].parent == state.location and not _blocking(ws, wall)}


def doors(ws, actor_id):
    return [{"id": w.id, "label": w.label} for w in _at(ws, actor_id) if _alive(ws, w)]


def magic_sources(ws, actor_id):
    return [w.label for w in _at(ws, actor_id) if w.warded or _alive(ws, w)]


def _select(candidates, choice):
    choice = (choice or "").strip().casefold()
    if not choice:
        return candidates[0] if len(candidates) == 1 else None
    direct = [w for w in candidates if choice in (w.id, w.label.casefold())]
    return direct[0] if len(direct) == 1 else None


def casting_wall(ws, actor_id, choice):
    close = _at(ws, actor_id)
    wall = next((w for w in close if w.id == choice), None)
    if wall is None:
        return None, RULE["choose"] if close else RULE["no_wall"]
    return wall, _blocking(ws, wall)


def draw(ws, wall):
    record = ws.store.load_place(wall.anchor)
    record.chalk_doors = {k: v for k, v in record.chalk_doors.items() if v["until"] > ws.minutes}
    if len(record.chalk_doors) >= RULE["cap"] and wall.id not in record.chalk_doors:
        return False
    record.chalk_doors[wall.id] = {"until": ws.minutes + RULE["minutes"], "open": False}
    ws.store.save_place(record)
    return True


def swing(ws, wall, opened):
    record = ws.store.load_place(wall.anchor)
    record.chalk_doors[wall.id]["open"] = opened
    ws.store.save_place(record)


def traversable(ws, actor_id, choice, traveler):
    state = ws.player_of(actor_id)
    if ws.combat or state.delve or state.road:
        return None, RULE["no_door"]
    pos = traveler_position(state, traveler)
    close = [w for w in _boundaries(ws, pos) if _alive(ws, w) and (state.location, state.spot) in (w.here, w.beyond)]
    wall = _select(close, choice)
    if wall is None:
        return None, RULE["no_door"]
    return wall, _blocking(ws, wall)


def travelers_here(ws, actor_id, live):
    state = ws.player_of(actor_id)
    door_ids = {row["id"] for row in live}
    reachable = {p for w in _at(ws, actor_id) if w.id in door_ids for p in (w.here, w.beyond)}
    members = [(m["id"], m["name"]) for m in state.party if m.get("name")]
    members.extend((c.id, c.name) for c in state.character.companions)
    return [f"{key}: {name}" for key, name in members if traveler_position(state, key) in reachable]


def send_companion(state, traveler, destination):
    station = None if party.stationed_here(state, destination) else destination
    for member in state.party:
        if member["id"] == traveler and member.get("active", True) and not any(member.get(k) for k in ("down", "fallen", "tutorial")):
            if station:
                member["station"] = list(station)
            else:
                member.pop("station", None)
            member.pop("held_at", None)
            return member["name"]
    for companion in state.character.companions:
        if companion.id == traveler and companion.active:
            companion.station = station
            return companion.name
    return ""
