"""(c122) Which face a character presents and which witnesses saw both faces together."""
from __future__ import annotations

import unicodedata

from core.models import PublicPersona
from engine import items, regard, world_perks

KEY = "set-rogue-swashbuckler.02"


def alias_ref(actor_id: str) -> str:
    return f"persona:{actor_id}"


def wearable(item) -> bool:
    return item is not None and items.base_of(item).slot in ("head", "body")


def bind(state, actor_id: str, item, name: str) -> bool:
    char = state.character
    if char.id != actor_id or not world_perks.owns(char, KEY) or not wearable(item):
        return False
    if not any(worn.uid == item.uid and worn.base == item.base for worn in char.equipment.values()):
        return False
    if not name.isprintable():
        return False
    name = " ".join(unicodedata.normalize("NFKC", name).split())
    if (not any(ch.isalpha() for ch in name) or any(not (ch.isalnum() or ch in " '’-") for ch in name)
            or name.casefold() == " ".join(unicodedata.normalize("NFKC", char.name).casefold().split())):
        return False
    if state.public_persona is not None:
        return state.public_persona.name.casefold() == name.casefold() and state.public_persona.disguise == item.base
    state.public_persona = PublicPersona(name=name, disguise=item.base)
    return True


def state_for(scene, actor_id: str):
    """A present character may have a sheet before the scene can load their player state."""
    try:
        return scene.player_of(actor_id)
    except ValueError:
        if any(sheet.id == actor_id for sheet in scene.characters()):
            return None
        raise


def visible_ref(state, actor_id: str) -> str:
    persona = state.public_persona if state is not None else None
    if persona and state.character.id == actor_id and any(it.base == persona.disguise for it in state.character.equipment.values()):
        return alias_ref(actor_id)
    return actor_id


def face_of(scene, actor_id: str) -> str:
    return visible_ref(state_for(scene, actor_id), actor_id)


def display_name(state, actor_id: str, ref: str) -> str:
    if state.character.id != actor_id:
        return ""
    if ref == actor_id:
        return state.character.name
    if state.public_persona and ref == alias_ref(actor_id):
        return state.public_persona.name
    return ""


def linked(npc, actor_id: str) -> bool:
    return actor_id in npc.recognized_personas


def known_names(scene, npc, actor_id: str, face: str) -> tuple[str, ...]:
    """(c122) Names learned by introduction, overhearing, or a report carried to the observer's circle."""
    from engine import pulse, standing, truth
    seen = regard.of(npc, face)
    names = [seen.knows_as, seen.overheard.get("as", "")]
    town = pulse.town_of(scene.world, npc.location)
    groups = truth.viewer_for_npc(npc, scene.world).groups
    for report in standing.about_you(scene.store, scene.world, town, scene.minutes, actor_id, face):
        if groups.intersection(report.get("groups", ())):
            names.append(report["deed"].get("who", ""))
    return tuple(dict.fromkeys(name for name in names if name))


def conversation_view(npc, state, actor_id: str):
    """Project an observer's records onto the person in front of them for a single reply."""
    if state is None or state.public_persona is None:
        return npc
    alias = alias_ref(actor_id)
    face = visible_ref(state, actor_id)
    other = actor_id if face == alias else alias
    knows_both = linked(npc, actor_id)
    memories = []
    for row in npc.memories:
        if not knows_both and (row.subject == other or row.source == other):
            continue
        relabel = {key: actor_id for key in ("subject", "source") if getattr(row, key) == alias}
        memories.append(row.model_copy(update=relabel) if relabel else row)
    seen = regard.of(npc, face)
    # (c122) A speaker's recent lines mix both faces; give an unlinked witness only their scoped memories.
    return npc.model_copy(update={"memories": memories, "regard": {**npc.regard, actor_id: seen},
                                  "said": npc.said if knows_both else [], "heard": npc.heard if knows_both else []})


def observe_change(state, actor_id: str, before_ref: str, witnesses) -> list:
    """Return the NPC records to save with the clothing change; seeing a face alone teaches no link."""
    if (state.character.id != actor_id or state.public_persona is None
            or {before_ref, visible_ref(state, actor_id)} != {actor_id, alias_ref(actor_id)}):
        return []
    changed = []
    for npc in witnesses:
        if npc.location == state.location and not npc.gone and not linked(npc, actor_id):
            npc.recognized_personas[actor_id] = True
            changed.append(npc)
    return changed
