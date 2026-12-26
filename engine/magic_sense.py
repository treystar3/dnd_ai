"""(c121) The locations of magic the acting character can sense in the world."""
from engine import crafting, crossings, inventory, invitations, locks


def carries_magic(item):
    return bool(item.enchantments or item.relic or item.legendary_effect or item.spell or item.trait)


def mark_effects(ws, actor_id, before):
    """Record the magical origin on the timed effect itself so using or removing it also removes its signal."""
    state = ws.player_of(actor_id)
    for key, effect in state.field.items():
        if isinstance(effect, dict) and "until" in effect and before.get(key) is not effect:
            effect["magic"] = True
            if "loc" in effect:
                effect["spot"] = state.spot
                effect["pos"] = ws.camp_pos()


def active_effects(ws, state, actor_id):
    for key, effect in state.field.items():
        if not isinstance(effect, dict) or effect.get("until", 0) <= ws.minutes:
            continue
        if not (effect.get("magic") or key in ("bless", "tether", "traceless", "box")):
            continue
        if "loc" in effect:
            if effect["loc"] == state.location and effect.get("spot", "") == state.spot and effect.get("pos") == ws.camp_pos():
                yield "the camp" if key == "camp" else "the ground around you"
        elif effect.get("npc"):
            person = next((n for n in ws.present if n.id == effect["npc"]), None)
            if person:
                yield person.label(actor_id)
        elif key == "lit":
            if state.delve and state.delve.get("dungeon") == effect.get("dungeon"):
                yield "the light around you"
        else:
            yield "the servant beside you" if key == "box" else "you"


def sensed(state, place) -> list[dict]:
    """The warded locks this character can sense from where they stand."""
    return [lock for lock in place.locks if locks.warded(lock) and lock.get("spot", "") == state.spot]


def sources(ws, actor_id: str) -> list[str]:
    state = ws.player_of(actor_id)
    sheet, now = state.character, ws.minutes
    found = []
    for item in sheet.equipment.values():
        if carries_magic(item):
            found.append(f"your {item.name}")
    for item in sheet.inventory:
        if carries_magic(item):
            found.append(f"the {item.name} in your pack")
    found.extend(active_effects(ws, state, actor_id))
    if state.mount == "phantom_steed":
        found.append("your mount")
    if not state.delve and not state.road:
        found.extend(invitations.magic_sources(ws, actor_id))
        place = ws.store.load_place(state.location)
        found.extend(lock["name"] for lock in sensed(state, place))
        for item in inventory.ground_items(place, now):
            if carries_magic(item):
                found.append(f"the {item.name} on the ground")
        for seller in ws.present:
            for item in crafting.stock_items(seller):
                if carries_magic(item):
                    found.append(f"the {item.name} among {seller.label(actor_id)}'s wares")
        found.extend(crossings.magic_sources(ws, actor_id))
    return list(dict.fromkeys(found))
