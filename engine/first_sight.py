"""(f1035) The end of a finished walk (scenes/road_actions.py finish_journey) at a town or in open country the character has not stood in
before, told so the player can picture the place (data/rules/voice.yaml first_sight). No other way of coming to a place is told by it.
Behind a switch: off, the arrival is asked for as it was before (PLAIN)."""
from __future__ import annotations

import re

from engine import voice_rules

PLAIN = "Give the place and one person doing one thing; the rest waits until they look."
TOWNS = ("city", "town", "village")
TEXTS = {"first": "place", "inside": "place", "build": "", "town": "", "open": "", "person": "who"}      # and the one name each is given
_DASH = re.compile("[\u2012-\u2015]")


def text(name: str, **names: str) -> str:
    """One of the block's wordings, as one line."""
    return " ".join(voice_rules.V["first_sight"][name].split()).format(**names)


def earned(place) -> bool:
    """Whether a place has a first sight of its own: a town or the open country, never a house inside a town (f347)."""
    return place.type in TOWNS or not place.parent


def been_inside(ws, actor_id: str, place) -> bool:
    """Whether this character has stood in a place that is part of this one: a walk to the inn goes through its town and never stops there."""
    for pid in ws.player_of(actor_id).visited:
        at = ws.world.places.get(pid)
        while at is not None and at.parent:
            if at.parent == place.id:
                return True
            at = ws.world.places.get(at.parent)
    return False


def local_seen(ws) -> str:
    """The first of the people the narrator is shown on walking in who did not come with the player, as the player knows them, or ""."""
    from engine import entities, truth
    came = {e.links.get("npc", "") for e in entities.walking(ws.store)}
    of_here = {p.label for p in truth.scene_of(ws).present_people() if p.kind == "npc" and p.id not in came}
    return next((label for label, _, _ in ws.first_seen(ws.people_view())[0] if label in of_here), "")


def directive(ws, actor_id: str) -> str:
    """How the narrator tells this character's arrival at a place they have not stood in: what it looks like, in an order only when it has
    lines enough for one, then one person of the place when there is one. "" when it is told as any arrival is."""
    R = voice_rules.V["first_sight"]
    if not R["enabled"] or not getattr(ws, "first_arrival", False):
        return ""
    place = ws.world.places[ws.player_of(actor_id).location]
    if not earned(place) or not place.visible:
        return ""
    known = been_inside(ws, actor_id, place)
    said = [text("inside" if known else "first", place=place.name), text("build")]
    if len(place.visible) >= R["order_least"]:
        said.append(text("town" if place.type in TOWNS and not known else "open"))       # out of its inn, there is no road inward
    who = local_seen(ws)
    return " ".join([*said, *([text("person", who=who)] if who else [])])


def problems(block=None) -> list[str]:
    """What is wrong with the block, for the check at startup (engine/data_check.py)."""
    B = voice_rules.V.get("first_sight") if block is None else block
    if not isinstance(B, dict):
        return ["voice.yaml first_sight: needs the block"]
    bad = [] if isinstance(B.get("enabled"), bool) else ["voice.yaml first_sight.enabled: true or false"]
    least = B.get("order_least")
    if not isinstance(least, int) or isinstance(least, bool) or least < 1:
        bad.append("voice.yaml first_sight.order_least: a whole number, 1 or more")
    for k, name in TEXTS.items():
        v = B.get(k)
        if not isinstance(v, str) or not v.strip() or _DASH.search(v):
            bad.append(f"voice.yaml first_sight.{k}: words, with no dash in them")
        elif re.findall(r"\{[^{}]*\}|[{}]", v) != ([f"{{{name}}}"] if name else []):
            bad.append(f"voice.yaml first_sight.{k}: " + (f"{{{name}}} once, and no other brace" if name else "no braces"))
    return bad + [f"voice.yaml first_sight.{k}: nothing reads it" for k in B if k not in ("enabled", "order_least", *TEXTS)]
