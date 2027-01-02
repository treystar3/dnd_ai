"""(c114) Character buttons carry the intent and the exact place the player selected."""
import hashlib
import json

from engine import combat, crossings, loadout, martial, quarry, questions, world_perks
from llm.contracts import ActionIntent, fight_intent_contract


def choices(scene, who):
    state = scene.player_of(who)
    asked = scene.store.load_question(who)
    if asked and not (scene.combat and questions.door_kind(asked.get("kind", ""))):      # (f1237) in a fight a door question waits
        return {}
    picks = {}
    stamp = [who, state.location, state.spot, scene.minutes]

    def offer(label, intent):
        key = json.dumps([stamp, intent.model_dump(exclude_defaults=True)], sort_keys=True)
        token = hashlib.sha256(key.encode()).hexdigest()[:24]
        picks[token] = (label, intent)

    if state.quarry_ref and world_perks.owns(state.character, quarry.MERCY):
        key = scene.quarry_token(who, state.quarry_ref)
        sparing = state.mercy_ref == state.quarry_ref
        label = "Allow a killing blow" if sparing else "Take this quarry alive"
        contract = fight_intent_contract(mercy=True) if scene.combat else ActionIntent
        offer(label, contract(kind="ability", ability=quarry.MERCY, seek="lethal" if sparing else "mercy", item=key))

    if scene.combat:
        fight = scene.combat.fight
        actor = scene.combat.service.fighter_of(fight, who)
        if actor is None or not actor.alive or fight.over:
            return picks
        stamp.extend([fight.serial, fight.round, combat.actions_left(fight, actor)])
        for move in actor.moves:
            if martial.ground_aim(move) and fight.battlefield:
                zones = [z for z in fight.battlefield.zones if martial.in_bowshot(fight, actor, z)]
                contract = fight_intent_contract(zones)
                for zone in zones:
                    offer(f"{move.name}: {fight.battlefield.zones[zone].name}",
                          contract(kind="ability", ability=move.id, zone=zone))
            elif move.martial_form == "defer" and combat.can_defer(fight, actor):
                offer(move.name, fight_intent_contract()(kind="ability", ability=move.id))
        return picks

    from engine import mercy
    fallen = mercy.here(scene, who)
    if world_perks.owns(state.character, quarry.MERCY):
        for key, label in mercy.custody_choices(scene, who).items():
            offer(label, ActionIntent(kind="ability", ability=quarry.MERCY, seek="custody", target=key))
    for ability in loadout.prepared(state.character):
        if ability.field_use == "detect_magic":
            offer(ability.name, ActionIntent(kind="ability", ability=ability.id))
        elif ability.field_use == "expected_guest":
            from engine import invitations
            hosts = invitations.hosts(scene, who)
            for key, label in hosts:
                selected = {"item": key} if key.startswith("threshold:") else {"target": key}
                offer(f"{ability.name}: {label}", ActionIntent(kind="ability", ability=ability.id, **selected))
            if not hosts:
                offer(ability.name, ActionIntent(kind="ability", ability=ability.id))
        elif ability.field_use == "chalk_door":
            for wall in crossings.walls(scene, who):
                offer(f"{ability.name}: {wall['label']}", ActionIntent(kind="ability", ability=ability.id, item=wall["id"]))
        elif ability.effect.value == "healing" or ability.field_use == "treat":
            for ref, row in fallen.items():
                offer(f"{ability.name}: {mercy.label(scene, who, ref, row)}",
                      ActionIntent(kind="ability", ability=ability.id, target="fallen:" + ref))
    for wall in crossings.doors(scene, who):
        offer(f"Step through the chalk door in {wall['label']}", ActionIntent(kind="move", destination="chalk door", item=wall["id"]))
    return picks


def buttons(scene, who):
    return [{"label": label, "token": token} for token, (label, _) in choices(scene, who).items()]
