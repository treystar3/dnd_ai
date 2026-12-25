"""Carry qualified clauses from the player's current declaration to their engine owners (c162)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from engine import features, items, objects, operation
from scenes import investigation
from scenes.part_actions import _has_inspection_condition


class Condition(BaseModel):
    words: str
    subject_words: str = ""
    ref: str = ""
    relation: Literal["held", "on_ground", "at", "accessible", "present", "broken", "public_description", "unknown"]
    expected: bool = True


@dataclass(frozen=True)
class BoundCondition:
    condition: Condition
    actor: str
    place: str
    appearance: str = ""
    established: bool | None = None


def visible(scene, actor):
    me = scene.player_of(actor)
    nearby = objects.here(scene.store, me.location, scene.minutes) + objects.carried(scene.store, actor)
    names = {e.ref: (e.name, e.kind, e.data.get("what", "")) for e in [*nearby, *features.offered(scene, me.location)]} | {
        n.id: (n.label(actor), "person", "") for n in scene.present if not n.gone}
    for kind, goods in (("stock_held", me.character.inventory), ("stock_here", scene.ground_here())):
        for item in goods:
            ref = "stock:" + item.uid
            # (c162) A split stack may share a uid across pack and ground; neither pile uniquely identifies it.
            names[ref if ref not in names else kind + ":" + ref] = (items.display_name(item), kind, "")
    return names


def anchored(names, words):
    return [ref for ref, (name, _, _) in names.items() if words and objects.same_thing(name, words)]


def current(scene, guard):
    c = guard.condition
    if c.relation == "unknown" or scene.acting != guard.actor or scene.player_of(guard.actor).location != guard.place:
        return None
    if c.relation == "present":
        return any(n.id == c.ref and not n.gone for n in scene.present)
    names = visible(scene, guard.actor)
    if c.ref not in names:
        return None
    if names[c.ref][1] in {"stock_here", "stock_held"}:
        if len(anchored(names, c.subject_words)) != 1:
            return None
        return {"held": names[c.ref][1] == "stock_held", "on_ground": names[c.ref][1] == "stock_here"}.get(c.relation)
    e = scene.store.load_entity(c.ref)
    if not e:
        return None
    if c.relation == "held" and e.kind == "object":
        return e.state == "carried" and e.owner == guard.actor
    if c.relation == "on_ground" and e.kind == "object":
        return e.state in objects.LYING and not e.owner and e.place == guard.place
    if c.relation == "broken" and e.kind == "object":
        return objects.condition_of(e) == "broken"
    if c.relation == "at" and e.kind == "feature":
        return scene.player_of(guard.actor).spot == e.ref
    if c.relation == "accessible" and e.kind == "feature":
        return features.open_now(e, scene.minutes)[0]
    if c.relation == "public_description" and names[c.ref][2] == guard.appearance:
        return guard.established
    return None


def complete_spans(text, pieces, *, separators=" \t\r\n,.;:!?"):
    # (c162) Keep every substantive word in order, including negations and intervening clauses.
    for piece in pieces:
        if not piece.strip():
            return False
        gap, matched, text = text.partition(piece)
        if not matched or gap.strip(separators).casefold() not in {"", "and", "then", "and then"}:
            return False
    return bool(pieces) and not text.strip(separators)


def physical_words(text):
    return [words for manner, words in investigation.speech_segments(text) if manner != "speech"]


def conditional(text):
    return _has_inspection_condition(physical_words(text))


def blocked(scene, step):
    if (job := getattr(step, "_spoken_job", None)) and not job.holds(scene):
        return "The prerequisite is unverified: " + step._source_clause
    if (route := getattr(step, "_route_guard", None)) and not route.holds(scene):
        return "The prerequisite does not hold: " + step._source_clause
    guard = getattr(step, "_material_guard", None)
    if guard:
        fact = current(scene, guard)
        if fact is None or fact != guard.condition.expected:
            return ("The prerequisite is unverified" if fact is None else "The prerequisite does not hold") + ": " + guard.condition.words
    if delivery := getattr(step, "_private_delivery", None):
        if not investigation.private_here(scene, scene.acting, delivery):
            return "The intended private listener is no longer available"
    return ""


def withhold(scene, step, reason):
    alternative = getattr(step, "_settle_alternative", None)
    if alternative and alternative(scene):
        return
    operation.not_done(reason)
    scene.refuse_for(scene.acting, reason, shown=False, needed_by_rest=True)
    if getattr(step, "_private_delivery", None):
        from engine import failures
        from ui import console
        console.note(failures.not_taken(scene.rng))
        return
    from engine import ledger
    from scenes import physical_request
    guard = getattr(step, "_material_guard", None)
    facts = {"intended_deed": step.summary, "object": step.item, "performed": False, "elapsed_minutes": 0, "reason": reason}
    appearance = ""
    if guard:
        facts["prerequisite"] = guard.condition.words
        if guard.condition.relation == "public_description" and current(scene, guard) is False:
            facts["observed"] = appearance = guard.appearance
    physical_request.publish(scene, facts, appearance, "saved_appearance" if appearance else "turn_not_taken", ledger.this_turn()[-1])
