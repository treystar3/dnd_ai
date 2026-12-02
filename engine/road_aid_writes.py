"""Compare the road rule's permissions with the writes still inside its operation (c210)."""
from copy import deepcopy
from dataclasses import dataclass
import json

from engine import clock, memory, operation, presence, pulse, quirks, roads


TRAVEL = {"action:go", "command:goroad", "command:maproad", "command:goto", "command:mapgo"}


def require(ok, reason):
    if not ok:
        raise ValueError(f"Road aid write check: {reason}")


def watches(ws, actor_id, kind):
    if kind in TRAVEL or kind == "act:waiting":
        return True
    if kind == "line":
        return (ws.store.load_question(actor_id) or {}).get("kind") == "fork"
    if kind == "tail":
        return ws.walk_due()
    return kind.startswith("action:") and bool((ws.player_of(actor_id).road or {}).get("aid"))


@dataclass
class Permissions:
    attempted: bool = False
    creation: dict | None = None
    removal: dict | None = None
    settlement: dict | None = None


def permissions(actor_id):
    op = operation.current()
    if not op:
        return None
    permission = getattr(op, "road_permissions", None)
    if permission is not None:
        require(op.actor == actor_id, "attempt belongs to another actor")
    return permission


def authorize_attempt(ws, actor_id):
    if (permission := permissions(actor_id)) is not None:
        permission.attempted = True


def authorize_creation(ws, actor_id, condition):
    if (permission := permissions(actor_id)) is not None:
        op = operation.current()
        require(not permission.attempted and permission.creation is None, "need created during an attempted rescue")
        permission.creation = deepcopy(condition)


def authorize_removal(ws, actor_id, condition):
    if (permission := permissions(actor_id)) is not None:
        require(permission.attempted and permission.removal is None and not condition.get("removed"),
                "removal has no current attempt")
        permission.removal = deepcopy(condition)


def reactions(ws, actor_id):
    state = ws.player_of(actor_id)
    if ws.combat or state.delve or state.party_mode != "with":
        return {}
    expected = {}
    for member in presence.hires(ws, actor_id):
        if not member.get("permanent") or member.get("story") or not quirks.need_stance(member, "road_help"):
            continue
        count = member.get("quirks", {}).get("deeds_seen", {}).get("road_help", 0)
        strength = quirks._worn(quirks.Q["habituation"]["bond_share"], count)
        expected[member["id"]] = round(quirks.Q["approve_bond"] * strength)
    return expected


def possible_evictions(store, members):
    # (c210) The native memory cap may retire only the lowest ranked experience of a reacting hire.
    evictions = set()
    for member in members:
        holder = "hire:" + member
        rows = store._db.execute(
            "SELECT id FROM npc_memory WHERE npc_id=? AND kind='experienced' AND forgotten=0 "
            "ORDER BY importance, minute, id LIMIT ?", (holder, memory.cap(holder, "experienced"))).fetchall()
        if len(rows) == memory.cap(holder, "experienced"):
            evictions.add((holder, rows[0][0]))
    return evictions


def authorize_settlement(ws, actor_id, aid):
    permission = permissions(actor_id)
    if permission is None:
        return
    state = ws.player_of(actor_id)
    road = state.road
    require(road and state.location == road["id"] and aid is road.get("aid") and not aid.get("helped")
            and permission.settlement is None, "duplicate or unrelated settlement")
    if (condition := aid.get("condition")) is not None:
        require(permission.removal is not None and condition == dict(permission.removal, removed={
            "kind": "attempt", "actor": actor_id, "operation": operation.current().id}),
            "settlement lacks the rescuer's removal of this need")
    behind, ahead = roads.stop_ends(ws.world, road)
    tier = aid.get("tier", "normal")
    rates = range(1)
    reputation = dict(state.reputation)
    if behind:
        wilds = roads.nearby_wilds(ws.world, behind, ahead)
        level = state.character.level
        road_level = round(sum(ws.world.places[wilds[0]].danger) / 2) if wilds else level // 2
        scale = max(1, min(road_level, level) // 4)
        lo, hi = roads.R["aid"]["coins"][tier]
        rates = range(lo * scale, (hi + 1) * scale, scale)
        town = pulse.town_of(ws.world, behind)
        if not ws.world.places[town].danger:
            key = ws.standing_account(town)
            reputation[key] = min(100, max(-100, reputation.get(key, 0) + roads.R["aid"]["reputation"][tier]))
    witnessed = reactions(ws, actor_id)
    permission.settlement = dict(stop=road["id"], who=aid["who"], coins=state.character.coins,
                                 rates=rates, reputation=reputation, starting_reputation=dict(state.reputation), reactions=witnessed,
                                 evictions=possible_evictions(ws.store, witnessed),
                                 day=clock.day(ws.minutes))


def reaction_fields(member):
    q = member.get("quirks") or {}
    return (member.get("bond", 0), q.get("deeds_seen", {}).get("road_help", 0),
            q.get("reacted", {}).get("road_help"))


def check_party(before, after, settlement):
    old = {m["id"]: reaction_fields(m) for m in before.get("party", [])}
    expected = dict(old)
    for member, delta in (settlement or {}).get("reactions", {}).items():
        bond, count, _ = old[member]
        expected[member] = (bond + delta, count + 1, settlement["day"])
    require(expected == {m["id"]: reaction_fields(m) for m in after.get("party", [])},
            "companion bond or deed differs from the authorized witnesses")


def check_reaction_rows(writes, actor_id, settlement):
    expected = (settlement or {}).get("reactions", {})
    memories = set()
    inserted = set()
    evicted = set()
    journal = {}
    for key, old, row in writes.changes():
        if key[0] == "npc_memory" and row is None:
            require((old["npc_id"], old["id"]) in (settlement or {}).get("evictions", ()), "deleted an unrelated memory")
            evicted.add(old["npc_id"])
        if key[0] == "npc_memory" and row:
            member = row["npc_id"].removeprefix("hire:")
            require(member in expected and row["npc_id"] == "hire:" + member and row["about"] == "deed:road_help"
                    and row["subject"] == actor_id and row["source"] == "self" and row["kind"] == "experienced"
                    and not row["forgotten"] and row["day"] == settlement["day"] and bool(row["text"]) and member not in memories,
                    "memory has a different witness, deed or actor")
            if old:
                require(all(old[k] == row[k] for k in row if k not in {"day", "importance", "text", "times"}),
                        "rewrote the origin of a previous memory")
            memories.add(member)
            if old is None:
                inserted.add(row["npc_id"])
        if key[0] == "event_log" and row and row["kind"] == "deed_reaction":
            data = json.loads(row["data"])
            member = row["target"]
            require(not old and member not in journal and row["actor"] == actor_id and data.get("deed") == "road_help"
                    and data.get("how") == "approve", "journal misattributes a reaction")
            journal[member] = data.get("bond")
    require(set(expected) == memories and expected == journal, "reaction, memory and bond do not agree")
    require(evicted <= inserted, "retired a memory without a new experience at its cap")


def check_condition(op, permission, old, new):
    prior = old.get("aid") or {}
    current = new.get("aid") or {}
    previous = prior.get("condition")
    condition = current.get("condition")
    if old.get("id") != new.get("id") and not permission.attempted and not permission.settlement:
        require(condition == permission.creation, "arrival created an unapproved condition")
        if condition:
            require(not current.get("helped") and not condition.get("removed") and condition["holder"] == current["who"]
                    and condition["incarnation"] == new["id"] and condition["text"] == current["need"]
                    and condition["weight"] == "need" and condition["source"] == {
                        "kind": "road_event", "stop": new["id"], "operation": op.id, "actor": op.actor},
                    "condition differs from the arriving event")
        return
    expected = deepcopy(previous)
    if permission.removal is not None:
        require(previous == permission.removal and permission.settlement is not None, "changed condition incarnation")
        expected["removed"] = {"kind": "attempt", "actor": op.actor, "operation": op.id}
    require(condition == expected and permission.creation is None, "unauthorized condition change")
    if permission.attempted or permission.settlement or (prior and current):
        expected_aid = dict(prior)
        if permission.removal:
            expected_aid["condition"] = expected
        if permission.settlement:
            require(prior.get("who") == permission.settlement["who"] and old.get("id") == permission.settlement["stop"],
                    "the recipient of the reward differs from the recipient in the save")
            expected_aid["helped"] = True
        require(current == expected_aid, "saved aid differs from the authorized settlement")


def verify(ws, op, writes):
    permission = op.road_permissions
    require(writes is not None and not writes.overflow, "material writes exceeded the observation window")
    if permission.removal is not None:
        from engine import road_relief
        # (c210) the second lock: a removal stands only with a yes of the relief check held by the operation verified
        require(road_relief.held(op, op.actor, permission.removal["id"]), "removal has no yes of the relief check for this need")
    settlement = permission.settlement
    scoped = bool(permission.attempted or settlement)
    own = False
    for key, old, row in writes.changes():
        if key[0] != "players":
            continue
        if not old or not row:
            require(not scoped, "added or removed a player during a rescue")
            continue
        before, after = json.loads(old["json"]), json.loads(row["json"])
        old_road, new_road = before.get("road") or {}, after.get("road") or {}
        if key[1] != op.actor:
            require(not scoped and old_road.get("aid") == new_road.get("aid"), "changed another player's record")
            continue
        own = True
        check_condition(op, permission, old_road, new_road)
        if not scoped:
            continue
        require(before["character"]["id"] == after["character"]["id"] == op.actor, "changed the rescuer's identity")
        check_party(before, after, settlement)
        if settlement:
            if permission.attempted or op.kind == "action:other":
                require(before["character"]["coins"] == settlement["coins"]
                        and before["reputation"] == settlement["starting_reputation"], "charged before settling the rescue")
            reward = [r for r in op.rows if r.get("why") == "reward"]
            amount = after["character"]["coins"] - settlement["coins"]
            require(amount in settlement["rates"] and len(reward) == int(amount > 0)
                    and all(r.get("amount") == amount and r.get("of") == op.actor and r["kind"] == "received" for r in reward),
                    "saved purse differs from the authorized reward")
            require(after["reputation"] == settlement["reputation"], "changed unauthorized standing")
        else:
            require(before["character"]["coins"] == after["character"]["coins"] and before["reputation"] == after["reputation"],
                    "reward granted without settlement")
    require(own or not (permission.creation or permission.removal or settlement), "authorized state was never saved")
    if scoped:
        require(not ws.store._later, "unsaved material writes remain queued")
        check_reaction_rows(writes, op.actor, settlement)
