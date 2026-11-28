"""(c114) A spared quarry remains a living individual at the place where it fell."""
from engine import combat, quarry


def sleepers(store, now):
    data = store.load_quarry_evidence()
    return {ref: row for ref, row in (data or {}).get("unconscious", {}).items() if row["until"] > now}


def remember(ws, actor_id, fight):
    fallen = [f for f in fight.fighters if f.unconscious_round and f.quarry_ref and f.alive]
    if not fallen:
        return
    from engine import arcs
    state = ws.player_of(actor_id)
    with ws.store.transaction():
        data = ws.store.load_quarry_evidence()
        if not data:
            return
        rows = {ref: row for ref, row in data.get("unconscious", {}).items() if row["until"] > ws.minutes}
        for f in fallen:
            hit = ws.minutes + (f.unconscious_round - 1) * combat.RULES["round_seconds"] // 60
            rows[f.quarry_ref] = {"place": state.location, "depth": quarry.position_detail(state),
                                  "until": hit + combat.RULES["hunters_mercy"]["minutes"],
                                  "name": combat.plain_name(f.name, counted=True)}
            if f.category in arcs.A["people_categories"]:
                row = rows[f.quarry_ref]
                row["outlaw"] = {"id": f.id, "creature": f.creature, "level": f.level, "serial": fight.serial}
                if fight.purpose and fight.purpose.kind == "camp":
                    info = fight.purpose.data
                    if info.get("people", True) and info.get("leader") == f.name:
                        row["outlaw"].update(arc=info["arc"], node=info["node"])
            if f.spawn and f.rank == "boss":
                rows[f.quarry_ref]["boss_spawn"] = f.spawn
                if f.quarry_ref in data["animals"]:
                    data["animals"][f.quarry_ref]["recovering"] = True
        data["unconscious"] = rows
        ws.store.save_quarry_evidence(data)
        ws.__dict__.pop("_truth", None)


def here(ws, actor_id):
    state = ws.player_of(actor_id)
    depth = quarry.position_detail(state)
    return {ref: row for ref, row in sleepers(ws.store, ws.minutes).items()
            if row["place"] == state.location and row["depth"] == depth}


def label(ws, actor_id, ref, row):
    if ref.startswith("npc:") and ws.store.npc_exists(ref[4:]):
        return ws.store.load_npc(ref[4:]).label(actor_id)
    return row["name"]


def heal(ws, actor_id, target, percent):
    ref = target.removeprefix("fallen:")
    with ws.store.transaction():
        row = here(ws, actor_id).get(ref)
        if row is None or percent <= 0:
            return ""
        data = ws.store.load_quarry_evidence()
        animal = data["animals"].get(ref, {})
        if resources := animal.get("fighter", {}).get("resources"):
            resources["hp"] = min(resources["max_hp"], resources["hp"] + resources["max_hp"] * percent / 100)
        del data["unconscious"][ref]
        ws.store.save_quarry_evidence(data)
        ws.__dict__.pop("_truth", None)
        return label(ws, actor_id, ref, row)


def custody_choices(ws, actor_id):
    from engine import entities, world_perks
    state = ws.player_of(actor_id)
    if ws.combat or not world_perks.owns(state.character, quarry.MERCY):
        return {}
    picks = {}
    fallen = here(ws, actor_id)
    asleep = {row["bound_npc"] for row in fallen.values() if row.get("bound_npc")}
    depth = quarry.position_detail(state)
    room = len(state.prisoners) < entities.L["captive"]["most_escorted"]
    if room:
        for ref, row in fallen.items():
            if row.get("outlaw") and not row.get("bound_npc"):
                picks["fallen:" + ref] = "Bind " + label(ws, actor_id, ref, row)
    for nid, record in state.prisoners.items():
        if record.get("held_at") != [state.location, depth] or nid in asleep:
            continue
        captive = ws.store.load_entity("captive:" + nid)
        if captive and captive.state == "held" and captive.owner == actor_id:
            picks[nid] = "Escort " + ws.store.load_npc(nid).label(actor_id)
    return picks


def take_into_custody(ws, actor_id, target):
    from engine import entities, look, streams
    from npc import names
    from services.fight import Captive
    from ui import console
    with ws.store.transaction():
        if target not in custody_choices(ws, actor_id):
            ws.refuse_for(actor_id, "There is no one here you can take into custody that way.")
            return False
        state = ws.player_of(actor_id)
        if not target.startswith("fallen:"):
            captive = ws.store.load_entity("captive:" + target)
            npc = ws.npc_by_id(captive.links["npc"])
            npc.activity = "walking bound at your side"
            pr = state.prisoners[npc.id]
            pr.pop("held_at")
            pr["escort"] = True
            captive.data["note"] = "the player's captive, walking bound at their side"
            entities.move(ws.store, captive, "escorted", ws.minutes, "taken along")
            ws.store.save_npc(npc)
            ws.store.save_player(state, actor_id)
            ws.refresh_present()
            console.note(f"You take {npc.label(actor_id)} with you.")
            return True
        ref = target.removeprefix("fallen:")
        row = here(ws, actor_id)[ref]
        outlaw = row["outlaw"]
        npc = ws.npc_by_id(ref[4:]) if ref.startswith("npc:") else None
        people = look.people_named(outlaw["creature"], ws.world.peoples_at(state.location))
        namer = streams.keyed("captive_name", outlaw["serial"], ref)
        name, gender = names.pick(people, list(ws.store.npc_names()), namer)
        if outlaw.get("arc"):
            name = row["name"]
        captive = Captive(name, row["name"], outlaw["level"], outlaw["creature"], outlaw["id"], False,
                          people, gender, ref)
        ws.make_prisoner(name, "", arc=outlaw.get("arc", ""), node=outlaw.get("node", ""), named=bool(outlaw.get("arc")),
                         kind=row["name"], fighter=captive, held=True, npc=npc)
        return True
