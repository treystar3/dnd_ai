"""(c121) A track and its maker keep the same identity through a sighting, fight or departure."""
from collections import Counter

from engine import combat, encounters, quarry


def keep_owner(store, actor_id, quarry):
    data = store.load_quarry_evidence()
    if data is None:
        data = {"next": 0, "animals": {}, "signs": [], "pins": {}}
    elif data["pins"].get(actor_id) == quarry:
        return
    data["pins"][actor_id] = quarry
    store.save_quarry_evidence(data)


def _trim(data):
    limit = encounters.E["quarry_signs_kept"]
    data["signs"] = data["signs"][-limit:]
    protected = set(data["pins"].values())
    protected.update(ref for ref, row in data["animals"].items() if row.get("in_encounter"))
    protected.update(data.get("unconscious", ()))
    protected.update(sign["ref"] for sign in data["signs"])
    for view in data.get("observed", {}).values():
        protected.update(f["identity"].get("quarry_ref") for f in view["fighters"])
    expendable = [ref for ref in data["animals"] if ref not in protected]
    for ref in expendable[:-limit]:
        del data["animals"][ref]


def _new(data, species, place):
    data["next"] += 1
    ref = f"beast:{data['next']}"
    data["animals"][ref] = {"species": species, "place": place}
    return ref


def _sign(data, ref, place, minute, depth=None, observer=None):
    depth = depth or {}
    data["signs"] = [s for s in data["signs"] if (s["ref"], s["place"], s.get("depth", {})) != (ref, place, depth)]
    data["signs"].append({"ref": ref, "place": place, "minute": minute, "depth": depth, "observer": observer})


def found_tracks(scene, actor_id, species, follow=""):
    store = scene.store
    with store.transaction():
        data = store.load_quarry_evidence()
        if data is None:
            return
        state = scene.player_of(actor_id)
        place, depth = state.location, quarry.position_detail(state)
        ref = follow if _available(data, follow, species, place, depth, scene.minutes) else _new(data, species, place)
        data["animals"][ref]["depth"] = depth
        _sign(data, ref, place, scene.minutes, depth, actor_id)
        _trim(data)
        store.save_quarry_evidence(data)
        return ref


def left_tracks(store, npc, destination):
    if npc.location == destination or npc.gone:
        return
    with store.transaction():
        data = store.load_quarry_evidence()
        if data is None:
            return
        _sign(data, f"npc:{npc.id}", npc.location, store.meta.minutes)
        _trim(data)
        store.save_quarry_evidence(data)


def _local_signs(scene, actor_id, data):
    state = scene.player_of(actor_id)
    depth = quarry.position_detail(state)
    fresh = encounters.E["trail"]["fresh_minutes"]
    return (s for s in reversed(data["signs"]) if s["place"] == state.location and s.get("depth", {}) == depth
            and scene.minutes - s["minute"] <= fresh)


def observed_tracks(scene, actor_id, species):
    with scene.store.transaction():
        data = scene.store.load_quarry_evidence()
        if data is None:
            return None
        for sign in _local_signs(scene, actor_id, data):
            row = data["animals"].get(sign["ref"], {})
            if row.get("species") == species and sign.get("observer") == actor_id:
                return sign["ref"]
        return found_tracks(scene, actor_id, species)


def fresh_trail(scene, actor_id):
    data = scene.store.load_quarry_evidence()
    if not data or actor_id not in data["pins"]:
        return None
    signs = [s for s in _local_signs(scene, actor_id, data) if s["ref"] in data["animals"]
             and (s.get("observer") == actor_id or s["ref"] == data["pins"][actor_id])]
    chosen = next((s for s in signs if s["ref"] == data["pins"][actor_id]), signs[0] if signs else None)
    if chosen:
        return {"ref": chosen["ref"], "creature": data["animals"][chosen["ref"]]["species"],
                "place": chosen["place"], "minutes": chosen["minute"]}


def tracks(scene, actor_id):
    data = scene.store.load_quarry_evidence()
    if data is None:
        return {}
    found = {}
    for sign in _local_signs(scene, actor_id, data):
        ref = sign["ref"]
        if ref.startswith("npc:"):
            found[ref] = "boot prints"
        elif ref in data["animals"]:
            found[ref] = scene.world.bestiary[data["animals"][ref]["species"]].name
    counts = Counter(found.values())
    ranks = Counter()
    for ref, label in found.items():
        if counts[label] > 1:
            ranks[label] += 1
            order = "freshest set" if ranks[label] == 1 else f"older set {ranks[label] - 1}"
            found[ref] = f"{label} ({order})"
    return found


def _available(data, ref, species, place, depth, now):
    row = data["animals"].get(ref, {})
    return (row.get("species") == species and row.get("place") == place and row.get("depth", {}) == depth
            and data.get("unconscious", {}).get(ref, {}).get("until", 0) <= now
            and not any(row.get(k) for k in ("dead", "companion", "npc", "spawn", "encounter_only", "in_encounter")))


def keep_fighter(store, fighter):
    """(c114) A surviving camp or dungeon occupant keeps its individual identity between visits."""
    ref = fighter.quarry_ref
    record = fighter.model_dump(mode="json", include={"identity": True, "stats": True, "resources": True, "kit": True,
                                                       "behaviour": {"boss", "behaviors", "temperament", "yields_at", "yield_text"}})
    if ref:
        with store.transaction():
            data = store.load_quarry_evidence()
            row = (data or {}).get("animals", {}).get(ref)
            if row:
                row["in_encounter"] = True
                row["fighter"] = record
                store.save_quarry_evidence(data)
                return {"ref": ref}
    return {"fighter": record}


def returning_fighter(store, saved, fresh=None):
    record = saved.get("fighter")
    if ref := saved.get("ref"):
        data = store.load_quarry_evidence()
        row = (data or {}).get("animals", {}).get(ref, {})
        if any(row.get(key) for key in ("dead", "npc", "companion")):
            return None
        record = row.get("fighter")
    base = fresh.model_dump() if fresh else {}
    return combat.Fighter.model_validate({**base, **record}) if record else None


def release_fighter(store, saved):
    if saved and (ref := saved.get("ref")):
        with store.transaction():
            data = store.load_quarry_evidence()
            row = (data or {}).get("animals", {}).get(ref, {})
            if row.pop("in_encounter", False):
                store.save_quarry_evidence(data)


def _sought(scene, actor_id, data, species, place):
    selected = data["pins"].get(actor_id)
    depth = quarry.position_detail(scene.player_of(actor_id))
    recent = (s["ref"] for s in _local_signs(scene, actor_id, data) if s.get("observer") == actor_id)
    for ref in (selected, *recent):
        if _available(data, ref, species, place, depth, scene.minutes):
            return ref
    return ""


def sought_kind(scene, actor_id, words):
    if not words:
        return ""
    data = scene.store.load_quarry_evidence()
    if not data:
        return ""
    ref = data["pins"].get(actor_id)
    row = data["animals"].get(ref, {})
    state = scene.player_of(actor_id)
    if not row or not _available(data, ref, row["species"], state.location, quarry.position_detail(state), scene.minutes):
        return ""
    if encounters.matching(scene.world, [row["species"]], words):
        return row["species"]
    return ""


def encountered(scene, actor_id, fighters, sought="", *, trail_ref=""):
    if all(f.quarry_ref for f in fighters):
        return
    store = scene.store
    with store.transaction():
        data = store.load_quarry_evidence()
        if data is None:
            return
        state = scene.player_of(actor_id)
        place, depth = state.location, quarry.position_detail(state)
        for f in fighters:
            if not f.creature:
                continue
            ref = f.quarry_ref
            if ref and ref in data["animals"]:
                continue
            if not ref and f.spawn and f.rank == "boss":
                ref = next((r for r, row in data["animals"].items() if row.get("boss_spawn") == f.spawn), "")
                if ref and data["animals"][ref].get("recovering"):
                    hp = min(f.max_hp, data["animals"][ref]["fighter"]["resources"]["hp"])
                    f.resources = f.resources.model_copy(update={"hp": hp})
            if not ref and sought and not f.spawn and f.creature in scene.world.bestiary and encounters.matching(scene.world, [f.creature], sought):
                if trail_ref:
                    if _available(data, trail_ref, f.creature, place, depth, scene.minutes):
                        ref = trail_ref
                else:
                    ref = _sought(scene, actor_id, data, f.creature, place)
                if ref:
                    sought = ""
                    old = data["animals"][ref]
                    if "fighter" in old:
                        record = {**f.model_dump(mode="json"), **old["fighter"], "id": f.id}
                        restored = combat.Fighter.model_validate(record)
                        f.identity, f.stats, f.resources, f.kit = restored.identity, restored.stats, restored.resources, restored.kit
            if not ref:
                ref = _new(data, f.creature, place)
            f.quarry_ref = ref
            data["animals"][ref] = {"species": f.creature, "place": place, "depth": depth,
                                    "fighter": f.model_dump(mode="json", include={"identity", "stats", "resources", "kit"})}
            if f.creature not in scene.world.bestiary:
                data["animals"][ref]["encounter_only"] = True
            if f.spawn:
                data["animals"][ref]["spawn"] = f.spawn
                if f.rank == "boss":
                    data["animals"][ref]["boss_spawn"] = f.spawn
        _trim(data)
        store.save_quarry_evidence(data)


def sightings(scene, actor_id):
    if scene.combat:
        fight = scene.combat.fight
        fighters = fight.fighters
        observer = scene.combat.service.fighter_of(fight, actor_id)
    else:
        fight = observer = None
        fighters = scene.wildlife[1] if scene.wildlife else ()
    return {f.quarry_ref: combat.plain_name(f.name, counted=True) for f in fighters
            if f.quarry_ref and f is not observer and quarry.visible_fighter(fight, observer, f)}


def locate_depth(scene, actor_id, ref):
    data = scene.store.load_quarry_evidence()
    row = (data or {}).get("animals", {}).get(ref, {})
    if row.get("companion"):
        owner, _ = row["companion"]
        state = quarry.character_state(scene, owner)
        return quarry.position_detail(state) if state else {}
    if row.get("npc"):
        return quarry.npc_position(scene, actor_id, row["npc"])[1]
    if row.get("spawn"):
        return {}
    return row.get("depth", {})


def locate(scene, actor_id, ref):
    data = scene.store.load_quarry_evidence()
    row = (data or {}).get("animals", {}).get(ref)
    if not row:
        return None
    sleeper = data.get("unconscious", {}).get(ref)
    if sleeper and sleeper["until"] > scene.minutes:
        return sleeper["place"]
    if row.get("npc"):
        return quarry.npc_place(scene, actor_id, row["npc"]) or None
    if row.get("encounter_only"):
        return row["place"] if scene.combat and any(f.quarry_ref == ref for f in scene.combat.fight.fighters) else None
    if "companion" in row:
        owner, cid = row["companion"]
        state = quarry.character_state(scene, owner)
        companion = next((c for c in state.character.companions if c.id == cid and not c.dead), None) if state else None
        if companion:
            return companion.station[0] if companion.station else state.location
        return None
    if row.get("dead"):
        from engine import field
        bodies = field.keep_bodies(scene.store.load_place(row["place"]).bodies, scene.minutes)
        return row["place"] if any(b.get("quarry_ref") == ref for b in bodies) else None
    if row.get("spawn"):
        from engine import events
        spawns = events.live_spawns(scene.store.load_world_state() or {}, scene.minutes)
        return next((s["place"] for s in spawns if s["id"] == row["spawn"]), None)
    return row.get("place") or None


def became_prisoner(store, fighter, npc_id, *, held=False):
    ref = getattr(fighter, "quarry_ref", "")
    if ref:
        with store.transaction():
            data = store.load_quarry_evidence()
            if data and (ref in data["animals"] or held and ref in data.get("unconscious", {})):
                if held:
                    data["unconscious"][ref]["bound_npc"] = npc_id
                if ref in data["animals"]:
                    data["animals"][ref]["npc"] = npc_id
                store.save_quarry_evidence(data)


def became_companion(store, owner, fighter, companion):
    companion.quarry_ref = fighter.quarry_ref
    if fighter.quarry_ref:
        with store.transaction():
            data = store.load_quarry_evidence()
            if data and fighter.quarry_ref in data["animals"]:
                data["animals"][fighter.quarry_ref]["companion"] = [owner, companion.id]
                store.save_quarry_evidence(data)


def released_companion(scene, actor_id, companion):
    if not companion.quarry_ref:
        return
    with scene.store.transaction():
        data = scene.store.load_quarry_evidence()
        row = (data or {}).get("animals", {}).get(companion.quarry_ref)
        if row and row.get("companion") == [actor_id, companion.id]:
            state = scene.player_of(actor_id)
            del row["companion"]
            row["place"], row["depth"] = state.location, quarry.position_detail(state)
            _disperse(scene, data, companion.quarry_ref, row)
            _trim(data)
            scene.store.save_quarry_evidence(data)


def keep_in_view(scene, actor_id):
    if not any(f.quarry_ref for f in scene.wildlife[1]):
        return
    store = scene.store
    with store.transaction():
        data = store.load_quarry_evidence()
        if data is not None:
            kind, pack = scene.wildlife
            data.setdefault("observed", {})[actor_id] = {
                "species": kind.id, "place": scene.player_of(actor_id).location,
                "minute": scene.minutes, "fighters": [f.model_dump(mode="json") for f in pack],
            }
            store.save_quarry_evidence(data)


def restore_view(scene, actor_id):
    data = scene.store.load_quarry_evidence()
    saved = (data or {}).get("observed", {}).get(actor_id)
    if saved and saved["place"] == scene.player_of(actor_id).location and (
        scene.minutes - saved["minute"] <= encounters.E["in_view_minutes"]
    ):
        pack = [combat.Fighter.model_validate(d) for d in saved["fighters"]]
        state = scene.player_of(actor_id)
        if all(_available(data, f.quarry_ref, f.creature, state.location, quarry.position_detail(state), scene.minutes) for f in pack):
            scene.wildlife = (scene.world.bestiary[saved["species"]], pack)
            scene.wildlife_at = saved["minute"]


def lost_sight(scene, actor_id):
    if not scene.wildlife or not any(f.quarry_ref for f in scene.wildlife[1]):
        return
    store = scene.store
    with store.transaction():
        data = store.load_quarry_evidence()
        if data and data.get("observed", {}).pop(actor_id, None):
            store.save_quarry_evidence(data)


def after_fight(scene, actor_id, fighters, fight=None):
    store = scene.store
    if not any(f.quarry_ref for f in fighters):
        return
    with store.transaction():
        data = store.load_quarry_evidence()
        if not data:
            return
        for fighter in fighters:
            row = data["animals"].get(fighter.quarry_ref)
            if not row:
                continue
            if row.get("npc") or row.get("companion"):
                continue
            if not fighter.alive:
                row["dead"] = True
            else:
                row["fighter"]["resources"] = fighter.resources.model_dump(mode="json")
                if fight:
                    _fled(scene, data, fight, fighter, row)
        _trim(data)
        store.save_quarry_evidence(data)


def _disperse(scene, data, ref, row):
    place = row["place"]
    if row.get("depth", {}).get("dungeon"):
        return
    paths = [p for p in scene.world.neighbors(place) if scene.world.places[p].danger]
    if paths:
        _sign(data, ref, place, scene.minutes, row.get("depth"))
        row["place"] = paths[int(ref.split(":")[1]) % len(paths)]
        row["depth"] = {}


def _fled(scene, data, fight, fighter, row):
    if not fighter.fled or fighter.surrendered or row.get("departure") == fight.serial or row.get("spawn") or row.get("encounter_only"):
        return
    row["departure"] = fight.serial
    if not any(fact.kind == "leave" and fact.on == fighter.id and fact.why == "persuaded" for fact in fight.facts):
        _disperse(scene, data, fighter.quarry_ref, row)


def fight_departures(scene, fight):
    escaped = [f for f in fight.fighters if f.quarry_ref and f.fled and not f.surrendered]
    if not escaped:
        return
    with scene.store.transaction():
        data = scene.store.load_quarry_evidence()
        if not data:
            return
        changed = False
        for f in escaped:
            row = data["animals"].get(f.quarry_ref)
            if row and not row.get("spawn") and row.get("departure") != fight.serial:
                _fled(scene, data, fight, f, row)
                changed = True
        if changed:
            _trim(data)
            scene.store.save_quarry_evidence(data)


def dispersed(scene, fighters):
    if not any(f.quarry_ref for f in fighters):
        return
    store = scene.store
    with store.transaction():
        data = store.load_quarry_evidence()
        if not data:
            return
        for fighter in fighters:
            row = data["animals"].get(fighter.quarry_ref)
            if row and row.get("place") and not row.get("spawn") and not row.get("companion"):
                _disperse(scene, data, fighter.quarry_ref, row)
        _trim(data)
        store.save_quarry_evidence(data)
