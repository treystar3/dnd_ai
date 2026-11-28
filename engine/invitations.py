"""(c122) An invitation belongs to the host, the doorway and the faces present when they answered."""
from engine import body, clock, combat, crossings, features, memory, mentor, pools, public_identity, quarry, stats
from engine.names import cap_first


def _rule():
    from engine import court
    return court.A.get("invitation", {})


def problems():
    return [f"towns.yaml audience.invitation.{key}: expected a positive whole number"
            for key in ("minutes", "cap") if type(_rule().get(key)) is not int or _rule()[key] <= 0]


def _answerers(ws, actor_id):
    state = ws.player_of(actor_id)
    place = ws.world.places.get(state.location)
    if ws.combat or state.delve or state.road or not place or not (place.audience or place.exterior_wall):
        return []
    if state.spot and state.spot != getattr(features.entry_of(ws, state.location), "ref", None):
        return []
    role = (place.audience or {}).get("keeper")
    residents = {n.id for n in ws.residents}
    return [n for n in ws.present if n.location == state.location and n.id in residents and n.id not in state.prisoners
            and not n.gone and n.away_until <= ws.minutes and (not role or n.role == role)]


def hosts(ws, actor_id):
    return [(n.id, n.label(actor_id)) for n in _answerers(ws, actor_id)] + [
        (token, place.name + " door") for token, place in crossings.entrances(ws, actor_id).items() if place.residents]


def prepare_door(ws, actor_id, target, text):
    from npc import life
    place = crossings.entrances(ws, actor_id).get(target)
    if not place or not place.residents:
        return
    state = ws.store.load_place(place.id)
    if state.populated:
        return
    pending = life.prepare_residents(ws.store, ws.world, place.id)
    if pending:
        with ws.operation("door:answerers", text):
            life.place_residents(ws.store, ws.world, ws.catalog, place.id, pending)


def _outside_host(ws, actor_id, place):
    from engine import mercy, routines, threads
    state = ws.player_of(actor_id)
    rows = ws.store.load_npcs(ws.store.load_place(place.id).residents)
    asleep = mercy.sleepers(ws.store, ws.minutes)
    held = {r["bound_npc"] for r in asleep.values() if r.get("bound_npc")}
    cast = threads.street_now(ws.store.load_world_state() or {}, ws.world, place.id, ws.minutes)[1]
    keeper = (place.audience or {}).get("keeper")
    ready = [n for n in rows if n.location == place.id and not n.gone and n.away_until <= ws.minutes
             and n.id not in state.prisoners and "npc:" + n.id not in asleep and n.id not in held
             and (not keeper or n.role == keeper) and clock.in_hours(ws.minutes, ws.world.roles[n.role].hours)
             and not routines.away(ws.world, ws.store.meta.seed, n, ws.minutes, cast)]
    preferred = ws.ROLES_OF.get(place.type, ())
    return min(ready, key=lambda n: preferred.index(n.role) if n.role in preferred else len(preferred), default=None)


def _select(ws, actor_id, target):
    if target.startswith("threshold:"):
        place = crossings.entrances(ws, actor_id).get(target)
        if not place or not place.residents:
            return None, "That doorway is out of reach."
        host = _outside_host(ws, actor_id, place)
        return (host, None) if host else (None, "No one answers the door.")
    people = _answerers(ws, actor_id)
    if not people:
        return None, "There is no one here to answer the door."
    if target:
        person = next((n for n in people if n.id == target), None)
        return (person, None) if person else (None, "That person is not here to answer the door.")
    if len(people) == 1:
        return people[0], None
    partner = next((n for n in people if ws.partner and n.id == ws.partner.id), None)
    if partner:
        return partner, None
    return None, "Choose who answers the door."


def refusal(ws, actor_id, target=""):
    host, reason = _select(ws, actor_id, target)
    if reason:
        return reason
    if until(ws, host.location, actor_id, host.id):
        return "You already have their invitation."
    if sum(row["until"] > ws.minutes for row in ws.store.load_invitations()) >= _rule()["cap"]:
        return "The invitation cannot take hold right now."
    return None


def _guests(ws, actor_id):
    state = ws.player_of(actor_id)
    place = state.location, state.spot
    faces = [public_identity.visible_ref(state, actor_id)]
    for sheet in ws.characters():
        if sheet.id == actor_id:
            continue
        other = public_identity.state_for(ws, sheet.id)
        if other is not None and not other.delve and not other.road and (other.location, other.spot) == place:
            faces.append(public_identity.visible_ref(other, sheet.id))
    faces.extend(quarry.hire_ref(member, actor_id) for member in state.party if member.get("id")
                 and crossings.traveler_position(state, member["id"]) == place)
    faces.extend(quarry.companion_ref(c, actor_id) for c in state.character.companions
                 if crossings.traveler_position(state, c.id) == place)
    if mentor.stage(state) in ("hunt", "harvest") and ws.mentor_with(actor_id):
        faces.append("npc:" + mentor.M["npc"]["id"])
    return list(dict.fromkeys(faces))


def _remember(ws, host, row, text, key, minute):
    for face in row["guests"]:
        memory.keep(host, text, kind="experienced", importance=2, subject=face,
                    about=f"door:{key}:{row['place']}:{face}", minute=minute,
                    day=clock.day(minute), turn=ws.store.meta.turn)
    ws.store.save_npc(host)


def knock(ws, actor_id, target=""):
    host, reason = _select(ws, actor_id, target)
    if reason:
        return None
    state = ws.player_of(actor_id)
    label = cap_first(host.label(actor_id))
    with ws.store.transaction():
        expire(ws)
        rows = ws.store.load_invitations()
        if len(rows) >= _rule()["cap"] or until(ws, host.location, actor_id, host.id):
            return None
        power = stats.effective(state.character, pools.casting_attribute(state.character))
        chance = combat.resolve_chance(power, body.ordinary().attrs["wisdom"])
        if ws.rng.uniform(0, 100) < chance:
            return f"{label} answers your knock and resists the spell."
        row = {"host": host.id, "place": host.location, "guests": _guests(ws, actor_id),
               "until": ws.minutes + _rule()["minutes"]}
        ws.store.save_invitations([*rows, row])
        _remember(ws, host, row, "I answered the door and let {them} in.", "visit", ws.minutes)
    if target.startswith("threshold:"):
        ws.end_conversation()
        ws.enter(host.location)
    else:
        ws.refresh_present()
    party = " and your companions" if len(row["guests"]) > 1 else ""
    return f"{label} remembers inviting you{party} and lets you in."


def expire(ws):
    rows = ws.store.load_invitations()
    if not any(row["until"] <= ws.minutes for row in rows):
        return
    with ws.store.transaction():
        rows = ws.store.load_invitations()
        for row in rows:
            if row["until"] > ws.minutes or not ws.store.npc_exists(row["host"]):
                continue
            host = next((n for n in ws.present if n.id == row["host"]), None)
            if host is None:
                host = next((n for n in ws.residents if n.id == row["host"]), None)
            if host is None:
                host = ws.store.load_npc(row["host"])
            _remember(ws, host, row, "I realized I had never invited {them}.", "realized", row["until"])
        ws.store.save_invitations([row for row in rows if row["until"] > ws.minutes])


def until(ws, place_id, actor_id, host_id=""):
    state = ws.player_of(actor_id)
    face = public_identity.visible_ref(state, actor_id)
    best = 0
    for row in ws.store.load_invitations():
        if row["until"] <= ws.minutes or row["place"] != place_id or (host_id and row["host"] != host_id):
            continue
        if face in row["guests"]:
            best = max(best, row["until"])
        elif state.public_persona and {actor_id, public_identity.alias_ref(actor_id)}.intersection(row["guests"]):
            if ws.store.npc_exists(row["host"]) and public_identity.linked(ws.store.load_npc(row["host"]), actor_id):
                best = max(best, row["until"])
    return best


def talk_lines(ws, npc):
    if until(ws, npc.location, ws.acting, npc.id):
        return ["You remember inviting the visitor at your door. You welcomed them inside."]
    return []


def magic_sources(ws, actor_id):
    enchanted = {row["host"] for row in ws.store.load_invitations() if row["until"] > ws.minutes}
    return [n.label(actor_id) for n in ws.present if n.id in enchanted]
