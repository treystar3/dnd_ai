"""Bind a single conditional journey proposal to the game's guarded local movement."""
from dataclasses import dataclass, replace

from engine import presence
from llm import route_policy_reader
from scenes import local_journey, material_declaration


@dataclass(frozen=True)
class Guard:
    program: route_policy_reader.Program
    condition: object
    trace: dict
    admitted_observation: bool | None = None

    def eligible(self, ws):
        p = self.program
        if ws.acting != p.actor:
            return False
        traveler = ws.player_of(p.actor)
        return (traveler.location == p.origin and not traveler.road and p.destination in ws.world.neighbors(p.origin)
                and not ws.shut_stretch(p.origin, p.destination, ws.shut_roads()))

    def observed(self, ws):
        if not self.eligible(ws):
            return None
        p = self.program
        if p.test == "destination_in_area":
            return self.condition.holds(ws)
        people = [n.id for n in presence.people_for(ws,p.actor) if not n.gone and route_policy_reader.names_person(
            p.object_words, dict(name=n.label(p.actor), role=n.role.replace("_"," ")))]
        if people != [p.subject]:
            return None
        return material_declaration.current(ws,self.condition)

    def holds(self, ws):
        observed = self.observed(ws)
        permits = observed is not None and observed == self.admitted_observation == self.program.walk_if_true
        self.trace.update(last_guard_observation=observed, last_guard_permitted=permits)
        return permits

    def settle_stay(self, ws):
        from engine import ledger, operation
        from scenes import physical_request

        observed = self.observed(ws)
        if observed is None or observed != self.admitted_observation or observed == self.program.walk_if_true:
            return False
        # (c186) A verified choice to remain has its own receipt even when the walking rule does nothing.
        program = self.program
        place = ws.world.places[program.origin].name
        op = operation.current()
        op.decision = None
        op.deed_effect = "remain"
        facts = dict(performed=True, selected="stay", current_place=place, elapsed_minutes=0,
                     intended_deed="remain in the current place", condition=program.condition,
                     tested_relation=program.test, observation=observed,
                     walk_when_relation_is=program.walk_if_true, travel_started=False)
        row = ledger.add("happened", of=program.actor, visible_to=["character:" + program.actor],
                         selected="stay", location=program.origin, elapsed_minutes=0, route_decision=facts,
                         say=f"The character chose to remain at {place}. No journey began or time passed.")
        physical_request.publish(ws, facts, place, "current_place", row)
        return True


def callbacks(ws, declaration):
    selected = None

    def nominate(reading, record):
        nonlocal selected
        p = getattr(reading,"_program",None)
        if not p or p.actor != ws.acting or p.origin != ws.player_of(ws.acting).location or p.source != declaration:
            return
        trace = dict(origin=p.origin,destination=p.destination,subject=p.subject,condition=p.condition,
                     test=p.test,walk_when=p.walk_if_true,selected="unknown",applied=False)
        record["route_policy"] = trace
        if p.test == "person_here":
            fact = material_declaration.Condition(words=p.condition,subject_words=p.object_words,ref=p.subject,relation="present")
            condition = material_declaration.BoundCondition(fact,p.actor,p.origin)
        else:
            areas = [r.id for r in ws.world.places.values() if not r.parent and
                     route_policy_reader.norm(r.name) == route_policy_reader.norm(p.area_words)]
            if len(areas) != 1:
                trace["reason"] = "unknown or ambiguous named map area"
                return
            condition = local_journey.LocationGuard(p.actor,p.origin,p.destination,areas[0],True)
        guard = Guard(p,condition,trace)
        observed = guard.observed(ws)
        if observed is None:
            trace["reason"] = "the actor's public observation is stale"
            return
        trace.update(observed=observed,selected="walk" if observed == p.walk_if_true else "stay")
        selected = replace(guard, admitted_observation=observed)

    def prepare(scene, words, plan):
        if not selected or scene is not ws or words != declaration:
            return None
        guard = selected
        trace = guard.trace
        p = guard.program
        if len(plan) != 1 or plan[0].kind != "move" or plan[0].destination != p.destination:
            trace["reason"] = "ordinary interpretation or audit selected a different plan"
            return None
        if guard.observed(ws) != guard.admitted_observation:
            trace["reason"] = "actor, origin, route or public observation changed"
            return []
        step, = plan
        step._source_clause = words
        step._local_route_authority = (p.actor,p.origin,p.destination,words)
        step._route_guard = guard
        step._settle_alternative = guard.settle_stay
        trace["applied"] = True
        return [step]
    return nominate,prepare
