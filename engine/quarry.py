"""(c121) A Ranger's one quarry is an individual, wherever it moves after being seen."""
from engine import battlefield, combat, exits, mapview, mentor, public_identity, roads, routines, threads, world_perks

KEY = "know_your_quarry"
MERCY = "hunters_mercy"
PERKS = (KEY, MERCY)


def character_state(scene, owner):
    if owner == scene.acting:
        return scene.player_of(owner)
    from storage.campaign import PlayerState
    row = scene.store.player_text(owner)
    return PlayerState.model_validate_json(row) if row else None


def hire_ref(member, actor_id):
    if member.get("npc"):
        return "npc:" + member["npc"]
    if member.get("story") == "maren" or member.get("sheet") == "maren":
        return "npc:" + mentor.M["npc"]["id"]
    return f"hire:{actor_id}/{member['id']}"


def companion_ref(companion, actor_id):
    return companion.quarry_ref or f"companion:{actor_id}/{companion.id}"


def _room(state):
    return state.location, position_detail(state)


def position_detail(state):
    delve = state.delve or {}
    detail = {key: delve[key] for key in ("dungeon", "floor", "chamber") if key in delve}
    if state.spot:
        detail["spot"] = state.spot
    return detail


def _combatants(scene, actor_id, state):
    battle = scene.combat
    fight = battle.fight
    observer = battle.service.fighter_of(fight, actor_id)
    individuals = {"character:" + c.id: f for c, f in battle.service.cast(fight)}
    for member in state.party:
        ally = fight.get("ally_" + member["id"])
        if ally:
            individuals[hire_ref(member, actor_id)] = ally
    for companion in state.character.companions:
        ally = fight.get("ally_" + companion.id)
        if ally:
            ref = companion_ref(companion, actor_id)
            individuals[ref] = ally
    for f in fight.fighters:
        if f.ally_role == "mentor":
            individuals["npc:" + mentor.M["npc"]["id"]] = f
        if f.quarry_ref:
            individuals[f.quarry_ref] = f
    return observer, individuals


def visible_fighter(fight, observer, target):
    if not combat.in_fight(fight, target):
        return False
    if fight is None:
        return True
    if observer is None or "blinded" in observer.statuses:
        return False
    if not fight.battlefield:
        return "concealed" not in target.position_tags or "illuminated" in target.statuses
    return battlefield.attack_access(fight, observer, target, reach="ranged").ok


def _visible(scene, actor_id, state):
    from engine import quarry_evidence
    seen = {}
    fight = scene.combat.fight if scene.combat else None
    if fight:
        observer, individuals = _combatants(scene, actor_id, state)
        if observer is None or "blinded" in observer.statuses:
            return {}
        for ref, f in individuals.items():
            if f is observer or f.quarry_ref or not visible_fighter(fight, observer, f):
                continue
            if ref.startswith("character:"):
                oid = ref.removeprefix("character:")
                other = character_state(scene, oid)
                if other is None:
                    continue
                seen[ref] = _player_label(other, oid)
            else:
                seen[ref] = combat.label_of(fight, observer.id, f)
        seen.update(quarry_evidence.sightings(scene, actor_id))
        return seen
    if not state.delve:
        seen.update(("npc:" + n.id, n.label(actor_id)) for n in scene.present if not n.gone)
    if scene.mentor_with(actor_id):
        seen["npc:" + mentor.M["npc"]["id"]] = scene.mentor_label(actor_id)
    for other in scene.store.characters():
        oid = other.character.id
        if oid == actor_id or _room(state) != _room(other):
            continue
        seen["character:" + oid] = _player_label(other, oid)
    for member in state.party:
        if member.get("fallen") or not member.get("active", True) or _party_place(state, member) != state.location or member.get("station") and tuple(member["station"]) != (state.location, state.spot):
            continue
        ref = hire_ref(member, actor_id)
        if member.get("npc") and scene.store.npc_exists(member["npc"]):
            seen[ref] = scene.store.load_npc(member["npc"]).label(actor_id)
        else:
            seen.setdefault(ref, member["name"])
    for companion in state.character.companions:
        if companion.active and (not companion.station or companion.station == (state.location, state.spot)):
            ref = companion_ref(companion, actor_id)
            seen[ref] = companion.name
    if not state.delve:
        seen.update(quarry_evidence.sightings(scene, actor_id))
    return seen


def _player_label(state, actor_id):
    return "a masked traveler" if public_identity.visible_ref(state, actor_id) != actor_id else state.character.name


def choices(scene, actor_id: str) -> list[tuple[str, str]]:
    from engine import quarry_evidence
    state = scene.player_of(actor_id)
    tracking = world_perks.owns(state.character, KEY)
    if not tracking and not world_perks.owns(state.character, MERCY):
        return []
    if scene.combat:
        observer = scene.combat.service.fighter_of(scene.combat.fight, actor_id)
        if observer is None or "blinded" in observer.statuses:
            return []
    seen = _visible(scene, actor_id, state)
    tracks = quarry_evidence.tracks(scene, actor_id) if tracking else {}
    return [(f"sight:{ref}", name) for ref, name in seen.items()] + [
        (f"tracks:{ref}", f"{label} (tracks)") for ref, label in tracks.items()]


def mark(scene, actor_id: str, key: str) -> bool:
    if key not in dict(choices(scene, actor_id)):
        return False
    state = scene.player_of(actor_id)
    source, ref = key.split(":", 1)
    if source == "sight" and ref.startswith("npc:") and not scene.combat:
        if npc_place(scene, actor_id, ref.removeprefix("npc:")) != state.location:
            return False
    if state.quarry_ref != ref:
        state.mercy_ref = ""
    state.quarry_ref = ref
    scene.store.save_player(state, actor_id)
    return True


def _point(world, place_id):
    place = world.places[place_id]
    if place.x is not None and place.y is not None:
        return place.x, place.y
    if roads.is_stop(world, place_id):
        a, b, share = roads.spot(world, place_id)
        if a != b:
            start, end = mapview.position(world, a), mapview.position(world, b)
            return tuple(x + (y - x) * share for x, y in zip(start, end))
    point = mapview.position(world, place_id)
    if point == (0, 0) and place.parent:
        return _point(world, place.parent)
    return point


def direction(world, origin: str, target: str) -> str:
    if origin not in world.places or target not in world.places:
        return ""
    if origin == target:
        return "here"
    start, end = _point(world, origin), _point(world, target)
    if start != end:
        return exits.sector_of(exits.bearing_between(start, end))
    if any(place.id == target for place in world.place_chain(origin)):
        return "outside"
    if mapview.top_of(world, origin) == mapview.top_of(world, target):
        route = world.path(origin, target)
        if route and len(route[0]) > 1:
            return "toward " + world.places[route[0][1]].name
    return "nearby"


def _party_place(state, member):
    if member.get("station"):
        return member["station"][0]
    return member.get("held_at") or (state.party_hold_at if state.party_mode == "hold" else "") or state.location


def _party_position(state, member):
    if member.get("station"):
        loc, spot = member["station"]
        return loc, {"spot": spot} if spot else {}
    held = member.get("held_at") or state.party_mode == "hold"
    return _party_place(state, member), {} if held else position_detail(state)


def npc_place(scene, actor_id, npc_id):
    return npc_position(scene, actor_id, npc_id)[0]


def npc_position(scene, actor_id, npc_id, *, visitors=None):
    from engine import entities, field
    state = scene.player_of(actor_id)
    if npc_id == mentor.M["npc"]["id"]:
        if scene.mentor_with(actor_id):
            return state.location, position_detail(state)
        if mentor.stage(state) in ("invite", "sign", "board"):
            return mentor.M["gate"]["place"], {}
    if not scene.store.npc_exists(npc_id):
        return "", {}
    npc = scene.store.load_npc(npc_id)
    if npc.gone:
        bodies = field.keep_bodies(scene.store.load_place(npc.location).bodies, scene.minutes)
        if any(b.get("quarry_ref") == "npc:" + npc_id for b in bodies):
            return npc.location, {}
        return "", {}
    from engine import mercy
    sleeper = mercy.sleepers(scene.store, scene.minutes).get("npc:" + npc_id)
    if sleeper:
        return sleeper["place"], sleeper["depth"]
    for m in state.party:
        if m.get("npc") == npc_id:
            return _party_position(state, m)
    for row in entities.walking(scene.store):
        if row.links.get("npc") == npc_id:
            owner = character_state(scene, row.owner)
            if owner is not None:
                return owner.location, position_detail(owner)
    for visitor, until, place in scene.visitors if visitors is None else visitors:
        if visitor == npc_id and until > scene.minutes:
            return place, {}
    if npc.location == state.location and (roads.is_stop(scene.world, npc.location) or npc.id == scene.open_contact()):
        return state.location, {}
    current = scene.store.load_world_state() or {}
    _, cast = threads.street_now(current, scene.world, npc.location, scene.minutes)
    return routines.where_now(scene.world, scene.store.meta.seed, npc, scene.minutes, cast), {}


def _party_target(scene, ref):
    kind, _, key = ref.partition(":")
    owner, _, member_id = key.partition("/")
    state = character_state(scene, owner)
    if state is None:
        return "", {}
    if kind == "hire":
        member = next((m for m in state.party if m["id"] == member_id and not m.get("fallen")), None)
        if member:
            return _party_position(state, member)
        return "", {}
    member = next((c for c in state.character.companions if c.id == member_id and not c.dead), None)
    if member:
        if member.station:
            loc, spot = member.station
            return loc, {"spot": spot} if spot else {}
        return state.location, position_detail(state)
    return "", {}


def _local_direction(scene, state, dst):
    src = state.delve or {}
    if src.get("dungeon") and not dst.get("dungeon"):
        return "above"
    if dst.get("dungeon") and not src.get("dungeon"):
        return "below"
    if src and src.get("dungeon") == dst.get("dungeon"):
        for key, directions in (("floor", ("above", "below")), ("chamber", ("back", "ahead"))):
            if src.get(key, 0) != dst.get(key, 0):
                return directions[dst.get(key, 0) > src.get(key, 0)]
    if state.spot and dst.get("spot") and state.spot != dst["spot"]:
        from collections import deque
        from engine import features
        parts = {e.ref: e for e in features.here(scene.store, state.location)}
        todo = deque([(state.spot, "")])
        seen = {state.spot}
        while todo:
            at, first = todo.popleft()
            if at == dst["spot"]:
                return "toward " + parts[first].name if parts[first].state != "unseen" else "nearby"
            if at not in parts:
                continue
            for step in parts[at].data.get("links", []):
                if step in parts and step not in seen:
                    seen.add(step)
                    todo.append((step, first or step))
        return "nearby"
    return "here"


def bearing(scene, actor_id: str) -> str:
    from engine import quarry_evidence
    state = scene.player_of(actor_id)
    ref = state.quarry_ref
    if not ref or not world_perks.owns(state.character, KEY):
        return ""
    if scene.combat:
        observer, individuals = _combatants(scene, actor_id, state)
        other = individuals.get(ref)
        ground = scene.combat.fight.battlefield
        if observer and other and not other.fled and ground and observer.zone_id in ground.zones and other.zone_id in ground.zones:
            if observer.zone_id == other.zone_id:
                return "here"
            step = battlefield.next_toward(ground, observer.zone_id, other.zone_id)
            if step:
                return "toward " + ground.zones[step].name
    kind, _, target_id = ref.partition(":")
    if kind == "npc":
        place, detail = npc_position(scene, actor_id, target_id)
    elif kind == "character":
        other = character_state(scene, target_id)
        if other is None:
            return ""
        place, detail = other.location, position_detail(other)
    elif kind in ("hire", "companion"):
        place, detail = _party_target(scene, ref)
    else:
        place = quarry_evidence.locate(scene, actor_id, ref)
        detail = quarry_evidence.locate_depth(scene, actor_id, ref) if place == state.location else {}
    if place == state.location:
        return _local_direction(scene, state, detail)
    return direction(scene.world, state.location, place)
