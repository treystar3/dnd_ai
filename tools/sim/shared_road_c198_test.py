"""(c198) An interrupted load follows the traveler only as far as they actually walk."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib

stub = simlib.Stub("warrior", 96)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import inventory, roads, shared_support
from scenes import shared_road
from ui import console
from ui.gui.handoff import AcceptedInput

console.put("status_block", lambda *args, **kwargs: None)


def walk(ws, dest, token):
    words = f"I walk to {ws.world.places[dest].name}."
    stub.plan = [dict(kind="move", destination=dest)]
    assert ws.store.input_outcomes.reserve(ws.acting, token, words) == "accepted"
    ws.play(AcceptedInput(words, token, words))
    receipt = ws.store.input_outcomes.get(ws.acting, token)
    return [fact for op in receipt["operations"] for fact in op["result_facts"].get("shared_support", [])]


def exercise():
    with closing(simlib.campaign("shared_road_interruption", location="parth", seed=96)) as game:
        ws = game.scene
        ws.enter("parth")
        shared_road.enroll(ws)
        site = shared_support.RULES["site"]
        grain = inventory.make_good("grain", 2)
        ws.player_of(ws.acting).character.inventory.append(grain)
        cart = shared_support.bind_carrier(ws, ws.acting, "carrier:farm", grain.uid, 2)

        def assert_load(place):
            held = ws.store.load_entity(cart.ref)
            assert held.place == place and ws.store.load_player(ws.acting).location == place
            assert [(i["uid"], i["quantity"]) for i in held.data["cargo"]] == [(grain.uid, 2)]

        with patch.dict(roads.R, leg_hours=1, min_trip_hours=1, chance_per_leg=1, hostile=0, kinds={"find": 1}), \
             patch.object(ws, "travel_fatigue", wraps=ws.travel_fatigue) as fatigue:
            when = ws.minutes
            assert walk(ws, "willowmead", "set-out") == []
            stop = ws.store.load_player(ws.acting).road
            assert stop and stop["kind"] == "find" and stop["bound"] == "willowmead"
            assert stop["place"]["name"] not in (site["near_name"], site["far_name"]), "an earlier stop was displayed as the bank"
            assert_load(stop["id"])
            assert [call.args[0] for call in fatigue.call_args_list] == [ws.minutes - when]
            assert 0 < ws.minutes - when < ws.world.travel_minutes("parth", site["near"])
        with patch.dict(roads.R, chance_per_leg=0):
            denied = walk(ws, "willowmead", "continue")
            assert len(denied) == 1 and not denied[0]["admitted"]
            assert_load(site["near"])
            assert stop["id"] not in ws.world.places
            assert shared_road.fork_distance(ws, site["near"], {"fork_minutes": 20, "members": [{"to": "willowmead"}]}) == 0
            when = ws.minutes
            assert not walk(ws, site["far"], "force")[0]["admitted"]
            assert ws.minutes == when
            assert_load(site["near"])
            with patch.object(ws, "shut_roads", return_value={site["road"]: "an old landslip"}):
                assert walk(ws, "parth", "retreat") == []
            assert_load("parth")
            # (c198) Each named waypoint uses a genuine authored way that avoids the King's Road.
            for index, waypoint in enumerate(["kelpmoor", "riverhaven", "willowmead"]):
                assert walk(ws, waypoint, f"detour-{index}") == []
                assert_load(waypoint)
            assert_load("willowmead")
            assert not walk(ws, "parth", "reverse")[0]["admitted"]
            assert_load(site["far"])
    with patch.object(config, "SHARED_CONSEQUENCES", False), patch.dict(roads.R, chance_per_leg=0):
        with closing(simlib.campaign("shared_road_interruption", fresh=False)) as reopened:
            ws = reopened.scene
            assert ws.player_of(ws.acting).location == site["far"] and shared_road.active(ws)
            before = ws.minutes
            repeated = walk(ws, "parth", "off-flag")
            assert len(repeated) == 1 and repeated[0]["required"] == "laden" and not repeated[0]["admitted"]
            assert_load(site["far"])
            assert ws.minutes == before
    print("The road interruption, retreat, opposite-bank attempt and loaded detour all preserve custody.")


def handoff():
    with closing(simlib.campaign("shared_road_handoff", location="parth", seed=96)) as game, patch.dict(roads.R, chance_per_leg=0):
        ws = game.scene
        ws.enter("parth")
        feature = shared_road.enroll(ws)
        grain = inventory.make_good("grain", 2)
        ws.player_of(ws.acting).character.inventory.append(grain)
        cart = shared_support.bind_carrier(ws, ws.acting, "carrier:private_driver_cart", grain.uid, 2)
        for dest, capacity, bank in (("willowmead", "closed", "Parth bank"), ("willowmead", "laden", "Willowmead bank"),
                                     ("parth", "laden", "Parth bank")):
            feature.data["capacity"] = capacity
            game.store.save_entity(feature)
            SHOWN.clear()
            with patch.object(stub, "a_Narration", wraps=stub.a_Narration) as writer:
                result = walk(ws, dest, dest + capacity)[0]
            assert result["admitted"] == (capacity == "laden")
            prompts = [call.args[0] for call in writer.call_args_list]
            notes = [s for kind, s in SHOWN if kind == "note"]
            manifests = [s for s in notes if "handcart" in s and "grain x2" in s and bank in s]
            assert len(manifests) == 1, ("driver's screen", capacity, dest, notes)
            assert any(manifests[0] in prompt for prompt in prompts), ("arrival prompt", dest, capacity)
            assert grain.uid not in manifests[0] and cart.ref not in manifests[0]
            if capacity == "closed":
                receipt = ws.store.input_outcomes.get(ws.acting, dest + capacity)
                private = [row for op in receipt["operations"] for row in op["rows"] if "grain x2" in row.get("say", "")]
                assert private and all(row["visible_to"] == ["character:" + ws.acting] for row in private)


if __name__ == "__main__":
    with patch.object(config, "SHARED_CONSEQUENCES", True):
        exercise()
        handoff()
