"""A corroborated local travel decision carries its actor, complete alternatives and live condition to ordinary movement."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import presence
from llm import outcome_reader
from scenes import inference_frame
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_RoutePolicy(self, request, kwargs):
        return self.policy

    def a_SourceRoutePolicy(self, request, kwargs):
        return {k: v for k, v in self.policy.items() if k != "traveler"}

    def a_LocalJourney(self, request, kwargs):
        return {"clauses": self.ordinary_routes}

    def a_AuditMeaning(self, request, kwargs):
        return {"meaning":"The stated condition governs the character's choice."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches":True,"reason":"Initial plan understood."}


source = "If the chandler is present, I head to the Tilted Plough. Otherwise I stay where I am."
reverse = "If the chandler is present, I stay here. Otherwise I head to the Tilted Plough."


def play(name, words, *, destination="tilted_plough", relation="person_here", false_walk=False,
         subject_role="chandler", accepted=True, moves=True, fake=None, enabled=True, stale=False, duplicate=False,
         ordinary_walk=False, mode="routes"):
    reader = Reader("warrior",88)
    with simlib.install(reader), patch.object(config, "LOCAL_JOURNEY_AUTHORITY", True), closing(
            simlib.campaign("route_policy_c186_" + name,seed=88,location="trading_square",minutes=120)) as game:
        ws = game.scene
        ws.opening()
        actor = ws.acting
        me = ws.player_of(actor)
        other = me.model_copy(deep=True)
        other.character.id = other.character.name = "Iona"
        game.store.save_player(other, "iona")
        _, refs = outcome_reader.menu(inference_frame.build(ws))
        route = next(k for k,v in refs.items() if v["kind"]=="place" and v["id"]==destination)
        who = next(k for k,v in refs.items() if v["kind"]=="person" and v["role"]==subject_role)
        if relation == "destination_in_area":
            who = route
        reader.policy = dict(test=relation, subject=who, when_true="stay" if false_walk else "walk_"+route,
                             when_false="walk_"+route if false_walk else "stay", traveler="self") | (fake or {})
        reader.calls.clear()
        reader.plan = [dict(kind="move",destination=destination)]
        reader.ordinary_routes = [dict(words=words,use="travel",destination=destination)] if ordinary_walk else []
        log = []
        request = AcceptedInput(words,name,words)
        assert game.store.input_outcomes.reserve(actor,name,words) == "accepted"
        prepare_step = ws.prepare_step
        actor_left = False
        def before_step(i,plan,submitted):
            nonlocal actor_left
            guard = getattr(plan[i], "_route_guard", None)
            if guard and getattr(guard,"program",None):
                # The same private policy cannot follow a different character or somebody who already traveled elsewhere.
                assert not guard.holds(type("DifferentActor", (), {"acting":"iona"})())
                wrong = me.model_copy(update={"location": "guild_house"})
                with patch.object(ws, "player_of", return_value=wrong):
                    assert not guard.holds(ws)
                if stale:
                    actor_left = True
            return prepare_step(i,plan,submitted)
        people_here = presence.people_for
        def neighbors(scene,acting):
            people = list(people_here(scene,acting))
            if actor_left:
                people = [n for n in people if n.id != refs[who]["id"]]
            if duplicate:
                double = next(n for n in people if n.role==subject_role)
                people.append(double.model_copy(update={"id":"second_visible_person"}))
            return people
        with patch.object(ws,"prepare_step",side_effect=before_step), patch.object(presence,"people_for",side_effect=neighbors):
            if enabled:
                with outcome_adapter.installed(ws,words,log,mode):
                    ws.play(request)
            else:
                ws.play(request)
        route_contract = "SourceRoutePolicy" if mode == "composed" else "RoutePolicy"
        assert bool(route_contract in reader.calls) == enabled, (name, reader.calls, log, game.store.input_outcomes.get(actor,name))
        if enabled:
            proposal, = log
            assert (proposal["origin"] == "routes") == accepted, (name, proposal)
            if accepted:
                trace = proposal["route_policy"]
                assert trace["applied"] and "LocalJourney" not in reader.calls
                assert trace["selected"] == ("walk" if moves or stale else "stay"), (name, trace,reader.calls)
                assert trace["last_guard_permitted"] == moves, (name, trace)
        destination = destination if moves else "trading_square"
        state = (game.store.load_player(actor).location, game.store.meta.minutes)
        assert state == (destination,125 if moves else 120), (name,state,reader.calls)
        assert game.store.load_player("iona").location == "trading_square"
        ws = game.reopen(opening=False)
        if enabled and accepted and not moves:
            record = game.store.input_outcomes.get(actor, name)
            resolution, = [op for op in record["operations"] if op["kind"] == "action:move"]
            if stale:
                assert not resolution["stood"] and not any(r.get("selected") == "stay" for r in resolution["rows"])
            else:
                assert resolution["stood"], (name, resolution)
                branch, = [r for r in resolution["rows"] if r.get("selected") == "stay"]
                assert (branch["location"], branch["elapsed_minutes"], branch["visible_to"]) == (
                    "trading_square", 0, ["character:" + actor])
                assert branch["physical_publication"] == "current_place", branch
                assert game.store.load_story()[1]["text"] == ws.place.name
        assert game.store.input_outcomes.reserve(actor,name,words) == "duplicate"
        ws.play(request)
        assert (game.store.load_player(actor).location,game.store.meta.minutes) == state


simlib.quiet_console()
play("present",source)
play("opposite",reverse,false_walk=True,moves=False)
play("unless",source.replace("If ","Unless "),false_walk=True,moves=False)
play("negated",reverse.replace("is present","is not here"),moves=True)
play("inside","If the Tilted Plough is in Parth, I head to the Tilted Plough. Otherwise I stay here.",relation="destination_in_area")
play("far","If the Tilted Plough is in Riverhaven, I head to the Tilted Plough. Otherwise I stay here.",
     relation="destination_in_area",moves=False)
for label,words in [
    ("report",'My cousin said, "'+source+'"'), ("coercion","I tell the guard: "+source),
    ("absent_name",source.replace("the chandler","the apothecary")),
    ("partial",source.replace("the chandler","the chand")), ("future",source.replace("is present","will be here tomorrow")),
    ("other_actor",source.replace("I head","My cousin heads")), ("other_condition",source.replace("is present","is willing")),
    ("more_actions",source+" I buy a spool."), ("false_idle",source.replace("stay where I am","ask for a map")),
]:
    play(label,words,accepted=False,moves=False)
play("wrong_subject",source,subject_role="baker",accepted=False,moves=False)
play("ambiguous",source,duplicate=True,accepted=False,moves=False)
play("stale_subject",source,stale=True,moves=False)
play("reversed_model",source,false_walk=True,accepted=False,moves=False)
play("wrong_traveler",source,fake={"traveler":"other"},accepted=False,moves=False)
play("disabled",source,accepted=False,moves=False,enabled=False)
play("ordinary_unconditional","I head to the Tilted Plough.",accepted=False,ordinary_walk=True)
play("composed_origin", source, mode="composed")
print("PASS conditional travel through ordinary movement, inverse and unknown branches, no reclassification or duplicate journey")
