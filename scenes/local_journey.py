"""A nearby route can be chosen, asked about, or mentioned in someone else's plans."""
from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from engine import actions, addressing, candidates, clock, ledger, mapview, operation, questions, weather
from llm.contracts import ActionIntent
from llm.gateway import LLMError, generate
from llm.observation_reading import _deed_spans
from scenes import journey_motion, material_declaration


class RouteClause(BaseModel):
    words: str
    use: Literal["travel", "conditional_travel", "ask_way", "address", "wait", "background", "other_action", "unclear"]
    destination: str = ""
    listener: str = ""


class LocalJourney(BaseModel):
    clauses: list[RouteClause]


def contract(places, listeners):
    # (c183) The model selects the actual scene IDs even when it would normally write the display name.
    schema = LocalJourney.model_json_schema()
    fields = schema["$defs"]["RouteClause"]["properties"]
    fields["destination"]["enum"] = ["", *places]
    fields["listener"]["enum"] = ["", *listeners]

    class Shaped(LocalJourney):
        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            return copy.deepcopy(schema)

    Shaped.__name__ = Shaped.__qualname__ = "LocalJourney"
    return Shaped


def named(words, name):
    label = name.casefold().removeprefix("the ").split()
    if not label:
        return False
    endings = {name.casefold().removeprefix("the "), " ".join(label[-2:])}
    return any(re.search(r"(?<!\w)" + re.escape(end) + r"(?!\w)", words, re.I) for end in endings) or candidates.names_in(words, name)


def withheld(ws, clause):
    step = ActionIntent(kind="move", destination=clause.destination, summary=clause.words)
    step._source_clause = clause.words
    step._material_guard = material_declaration.BoundCondition(
        material_declaration.Condition(words=clause.words, relation="unknown"), ws.acting, ws.player_of(ws.acting).location)
    return step


def movement_places(ws):
    place = ws.player_of(ws.acting).location
    return {pid: (ws.world.places[pid].name, ws.world.places[pid].type) for pid in ws.world.neighbors(place)}


def bind_dispatch(ws, index, plan, declaration):
    step = plan[index]
    if step.kind != "move" or getattr(step, "_material_guard", None):
        return
    who = ws.player_of(ws.acting)
    if who.road or who.location not in ws.world.places:
        return
    places = movement_places(ws)
    if step.destination not in places:
        return
    allowed = getattr(step, "_local_route_authority", None)
    if allowed and allowed == (ws.acting, who.location, step.destination, declaration):
        return
    # (c183) Every neighboring move must own a distinct source occurrence, including moves from mixed plans.
    source = journey_motion.source_for_destination(declaration, step.destination, places)
    if source and not any(getattr(prior, "_local_route_source", "") == source for prior in plan[:index]):
        step._source_clause = step._local_route_source = source
    else:
        step._local_route_blocked = True


def listener_for(ws, words, candidates_here, proposed, partner, steps):
    people = {n.id: addressing.forms_of(n, ws.acting) for n in ws.present if n.id in candidates_here}
    named_listeners = {who for mention in addressing.addressed(words, people) for who in mention.who}
    if named_listeners:
        return next(iter(named_listeners)) if len(named_listeners) == 1 else ""
    # (c183) A default speaker cannot displace the person the character was already addressing.
    read = {s.target for s in steps if s.kind == "talk" and s.target in candidates_here}
    if partner:
        return partner
    if len(read) == 1 and proposed in read:
        return proposed
    return next(iter(candidates_here)) if len(candidates_here) == 1 else ""


class JourneyDependency(BaseModel):
    predicate: Literal["independent_now", "irrespective", "unknown"]
    condition: str
    governed: str
    destination_words: str


@dataclass(frozen=True)
class LocationGuard:
    actor: str
    origin: str
    destination: str
    area: str
    inside: bool

    def holds(self, ws):
        return (ws.acting == self.actor and ws.player_of(self.actor).location == self.origin and
                self.destination in ws.world.neighbors(self.origin) and
                (mapview.top_of(ws.world, self.destination) == self.area) == self.inside)


def mapped_condition(ws, clause, earlier):
    """Bind a complete local journey conditioned on its destination's map membership."""
    words = clause.words.strip().rstrip(".!")
    leading = re.fullmatch(r"(if|unless) (.+?),\s*(.+)", words, re.I)
    trailing = re.fullmatch(r"(.+?)\s+(if|unless) (.+)", words, re.I)
    if leading:
        relation, fact, motion = leading.groups()
    elif trailing:
        motion, relation, fact = trailing.groups()
        motion = motion.rstrip(",")
    else:
        return None
    location = re.fullmatch(r"(.+?)(?: is |['’]s )(not )?in (.+)", fact, re.I)
    if not location:
        return None
    subject = location[1].casefold().removeprefix("the ")
    area = next((p.id for p in ws.world.places.values() if not p.parent and p.name.casefold() == location[3].casefold()), "")
    endpoints = movement_places(ws)
    if earlier in endpoints:
        endpoints[earlier] = (*endpoints[earlier], "there")
    destination = journey_motion.chosen_destination(motion, endpoints)
    if not area or not destination:
        return None
    place = ws.world.places[destination]
    if subject != place.name.casefold().removeprefix("the ") and not (destination == earlier and subject in {"it", place.type.casefold()}):
        return None
    step = ActionIntent(kind="move", destination=destination, summary=motion)
    step._source_clause = clause.words
    inside = (relation.casefold() == "if") != bool(location[2])
    step._route_guard = LocationGuard(ws.acting, ws.player_of(ws.acting).location, destination, area, inside)
    return step


def expressly_irrespective(qualification):
    words = qualification.casefold().strip(" ,.!?")
    if re.search(r"\b(if|unless|when|once|after|before|until|provided|only|but|and|then)\b", words):
        return False
    if re.fullmatch(r"(?:whatever|regardless of|irrespective of) [\w'’ -]+", words):
        return True
    if re.fullmatch(r"whether (?:or not [\w'’ -]+|[\w'’ -]+ or not)", words):
        return True
    if words.endswith(" or not") and words.removesuffix(" or not") in weather.CONDITIONS:
        return True
    # (c183) Two possible departure times do not exhaust a present game state. These contrasts do.
    sides = words.split(" or ")
    return len(sides) == 2 and set(sides) in ({"wet", "dry"}, {"open", "closed"}, {"day", "night"})


def qualified_step(ws, c, frame, places, earlier, proposed):
    if grounded := mapped_condition(ws, c, earlier):
        return grounded
    # (c183) Compare both outcomes of the stated circumstance before treating it as a prerequisite.
    try:
        read = generate("audit_compare",
                        "Resolve the player's local journey in focus. Copy condition (the whole qualification) and governed "
                        "(the actual journey) verbatim; together they must cover the focus. If no condition governs the "
                        "journey, select independent_now, leave condition empty and copy the entire journey. "
                        "If the character goes under either "
                        "outcome of the mentioned circumstance, choose irrespective. Dependencies or mixed requirements are unknown. "
                        "Copy destination_words from the actual journey, including a pronoun if used. An area in a prerequisite "
                        "need not be where the character is going.",
                        json.dumps({"declaration": frame["declaration"], "focus": c.words, "places": places},
                                   ensure_ascii=False), JourneyDependency, retries=0, temperature=0, max_tokens=240)
    except LLMError:
        return withheld(ws, c)
    pieces = sorted([p for p in (read.condition, read.governed) if p], key=c.words.find)
    if (not material_declaration.complete_spans(c.words, pieces) or not read.destination_words
            or read.destination_words not in read.governed or "?" in read.governed
            or not next(_deed_spans(read.governed, read.governed, 0), None)):
        return withheld(ws, c)
    named_places = [pid for pid, name in places.items() if named(read.destination_words, name)]
    endpoints = movement_places(ws)
    if not named_places and questions.refers_to_previous(read.destination_words) and earlier:
        named_places = [earlier]
        endpoints[earlier] = (*endpoints[earlier], read.destination_words)
    if len(named_places) != 1:
        return withheld(ws, c)
    destination, = named_places
    if journey_motion.chosen_destination(read.governed, endpoints) != destination:
        return withheld(ws, c)
    step = ActionIntent(kind="move", destination=destination, summary=read.governed)
    step._source_clause = c.words
    if read.predicate in {"irrespective", "independent_now"}:
        agreed = any(s.kind == "move" and s.destination == destination for s in proposed)
        unconstrained = (expressly_irrespective(read.condition) if read.predicate == "irrespective" else
                         not read.condition and actions.first_person_action(read.governed))
        return step if agreed and unconstrained and not material_declaration.conditional(frame["declaration"]) else withheld(ws, c)
    return withheld(ws, c)


def prepare(ws, text, plan):
    if not plan or any(step.kind not in {"talk", "look", "other", "move", "wait"} for step in plan):
        return None
    who = ws.player_of(ws.acting)
    if who.road or who.location not in ws.world.places:
        return None
    places = {pid: ws.world.places[pid].name for pid in ws.world.neighbors(who.location)
              if named(text, ws.world.places[pid].name)}
    import config
    if not places:
        if config.SPOKEN_DESTINATIONS and ws.input_count:
            from scenes import spoken_destination
            return spoken_destination.prepare(ws, text, plan)
        return None
    listeners = {n.id: n.label(ws.acting) for n in ws.present if not n.gone}
    partner = ws.partner.id if ws.partner and ws.partner.id in listeners else ""
    speech_only = all(s.kind == "talk" and not s.force and not s.mark and (s.target or partner) in listeners for s in plan)
    frame = {"declaration": text, "actor": ws.acting, "here": ws.world.places[who.location].name,
             "nearby_places": places, "listeners": listeners, "interlocutor": partner}
    system = """Read what the role-playing player chooses to do on this turn, in order.
Divide the WHOLE declaration into consecutive verbatim clauses, including qualifications. Keep a condition with
the action it governs. Copy all words, spelling, punctuation, and apostrophes exactly. Do not invent a deed.
travel means the player takes their character to a listed place now. If a prerequisite governs that journey,
use conditional_travel and keep the prerequisite with the journey. ask_way means asking someone how to reach
a place or how long getting there takes. address means other words said to someone, including telling THEM to
go. A destination is a supplied place id for travel or ask_way. Supply the actual listener id for speech, or
leave it empty for the current interlocutor. wait means the player actually elects to spend time now.
A character's current situation, expectation, report, or deferred choice is background. A statement explaining
why someone is staying here does not itself advance the clock. Use other_action for a different deed being
performed and unclear for a material choice that cannot be resolved. Use the current declaration alone."""
    try:
        reading = generate("audit_compare", system, json.dumps(frame, ensure_ascii=False), contract(places, listeners),
                           temperature=0.0, retries=0, max_tokens=520)
    except LLMError:
        return None if speech_only else []
    if not material_declaration.complete_spans(text, [c.words for c in reading.clauses]):
        return None if speech_only else []
    if config.RESOLVED_JOURNEY_SEQUENCE and ws.input_count:
        from scenes import journey_sequence
        linked = journey_sequence.prepare(ws, text, plan, reading.clauses, movement_places(ws))
        if linked is not None:
            return linked
    uses = {c.use for c in reading.clauses}
    if "other_action" in uses:
        # (c183) Leave an unrelated deed to its owner; an unmatched journey cannot share its authority.
        return [] if any(s.kind == "move" for s in plan) else None
    if "unclear" in uses:
        return None if speech_only else []
    steps = []
    earlier_acts = set()
    bounded_waits = set()
    last_route = ""
    for index, c in enumerate(reading.clauses):
        words = c.words
        if c.use == "background":
            continue
        if c.use == "conditional_travel":
            steps.append(qualified_step(ws, c, frame, places, last_route, plan))
            continue
        if c.use in {"travel", "ask_way"} and c.destination not in places:
            return []
        if c.use == "travel":
            chosen = journey_motion.chosen_destination(words, movement_places(ws))
            following = reading.clauses[index + 1:index + 2]
            if chosen and following and following[0].use == "background":
                focus = journey_motion.qualified_focus(text, words, following[0].words, earlier_acts | bounded_waits)
                if focus:
                    complete = c.model_copy(update={"words": focus, "destination": chosen})
                    steps.append(qualified_step(ws, complete, frame, places, last_route, plan))
                    continue
            if chosen is None or not journey_motion.source_for_destination(text, chosen, movement_places(ws), previous=earlier_acts):
                if speech_only:
                    return None
                if len(reading.clauses) == 1:
                    return []
                steps.append(withheld(ws, c))
                continue
            step = ActionIntent(kind="move", destination=chosen)
        elif c.use == "wait":
            waits = [s for s in plan if s.kind == "wait"]
            duration = clock.sourced_wait(words, words, ws.minutes)
            if "ask_way" in uses and duration is None:
                continue
            if len(waits) != 1 or not next(_deed_spans(words, words, 0), None):
                return []
            step = waits[0]
            if step.wait_minutes and duration != step.wait_minutes:
                return []
            if journey_motion.bounded_wait(words, duration, ws.minutes):
                bounded_waits.add(words.rstrip(".!;"))
        else:
            listener = listener_for(ws, words, listeners, c.listener, partner, plan)
            if listener not in listeners:
                return []
            step = ActionIntent(kind="talk", target=listener, speech=words)
            if c.use == "address" and journey_motion.closed_address(words, listeners[listener]):
                earlier_acts.add(words.rstrip(".!;"))
            if c.use == "ask_way":
                step._route_question = c.destination
                last_route = c.destination
        step._source_clause = words
        steps.append(step)
    for step in steps:
        if step.kind == "move" and not getattr(step, "_material_guard", None):
            step._local_route_authority = (ws.acting, who.location, step.destination, text)
    return steps


def withhold(ws, step, text):
    """A journey this character never chose is left undone, and the narrator is told so."""
    words = getattr(step, "_source_clause", "") or text
    reason = "The declaration did not establish that this character chose this journey."
    operation.not_done(reason)
    fact = f"{reason} This requested step was left undone: {words}"
    ledger.add("not_done", steps=[words], visible_to=[f"character:{ws.acting}"], say=fact)
    ws.narrate(fact, words)


def answer_brief(ws, actor, npc, destination):
    start = ws.player_of(actor).location
    if destination not in ws.world.neighbors(start):
        return ""
    district = mapview.top_of(ws.world, start)
    if not any(resident.id == npc.id for resident in ws.residents) or mapview.top_of(ws.world, npc.location) != district:
        return "The speaker has no established local route knowledge. Answer according to what they know."
    place, goal = (ws.world.places[pid].name for pid in (start, destination))
    minutes = ws.world.travel_minutes(start, destination)
    region = (f" Both are in {ws.world.places[district].name}." if mapview.top_of(ws.world, destination) == district else "")
    return (f"The listener knows the direct local way from {place} to {goal}.{region} Normal walking time is {minutes} minutes. "
            "Answer the route question using those facts. Only give a compass bearing or named intermediate landmark "
            "if supplied here. The traveler has not set out by asking.")
