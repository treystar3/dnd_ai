"""(c198) Distinguish a personal roadside improvisation from shared permission to move a load."""
import json
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
import config

stub = simlib.Stub("warrior", 198)
simlib.install(stub)
from engine import inventory, roads
from ui import console
from ui.gui.handoff import AcceptedInput

SHOWN = simlib.quiet_console()
LOCATIONS = []
console.put("status_block", lambda when, weather, place, *args, **kwargs: LOCATIONS.append(place))
NEAR, FAR = "parth", "willowmead"
NEAR_BANK, FAR_BANK = "support_kings_road_parth_bank", "support_kings_road_willowmead_bank"
SITE, CART = "support:kings_road_crossing", "carrier:mill_handcart"
DRIVER = "sela"
FAVORABLE = {"sense": "yes", "works": "The support takes the full load.", "fail": "time_lost"}


def stock_departure():
    game = simlib.campaign("shared_consequence_c198_stock", location=NEAR, seed=198)
    try:
        scene = game.scene
        span = scene.world.travel_minutes(NEAR, FAR)
        stop = roads.make_stop(scene.world, NEAR, FAR, 0.4, span, "", "", "Road crossing")
        game.player.road = stop
        game.player.location = stop["id"]
        scene.ensure_road_place()
        scene.stop_waits(SimpleNamespace(title="Road crossing", detail="A low support spans the water."), "hazard", "normal")
        words = "I straighten the buckle of my boot."
        stub.plan = [{"kind": "other", "summary": words}]
        stub.act_ruling = {"sense": "yes", "works": "The buckle is straight.", "fail": "time_lost"}
        scene.play(words)
        assert not game.store.load_player().road["hazard"].get("dealt"), "an unsupported buckle change cleared the hazard"
        with patch.object(scene, "get_past", wraps=scene.get_past) as hazard_check, patch.dict(roads.R, chance_per_leg=0):
            stub.plan = [{"kind": "move", "destination": FAR}]
            scene.play("I walk to Willowmead.")
        assert hazard_check.call_count == 1, (scene.player.location, hazard_check.call_count)
        print("stock: an unsettled buckle change leaves the normal forward hazard check in force")
    finally:
        game.close()


def cart_state(store):
    cart = store.load_entity(CART)
    return cart.place, cart.owner, [(item["uid"], item["good"], item["quantity"]) for item in cart.data["cargo"]]


def capacity(store):
    return store.load_entity(SITE).data["capacity"]


def material(scene, uid):
    own = scene.player_of(scene.acting)
    return next((item.quantity for item in own.character.inventory if item.uid == uid), 0)


def submit(scene, words, request=None):
    if request is None:
        scene.play(words)
        return
    assert scene.store.input_outcomes.reserve(scene.acting, request, words) == "accepted"
    scene.play(AcceptedInput(words, request, words))


def result(scene, request):
    receipt = scene.store.input_outcomes.get(scene.acting, request)
    rows = [row for op in receipt["operations"] for row in op["result_facts"].get("shared_support", [])]
    assert len(rows) == 1 and rows[0]["subject"] == SITE and rows[0]["actor"] == scene.acting, (request, rows)
    return rows[0]


def go(scene, destination, request=None):
    stub.plan = [{"kind": "move", "destination": destination}]
    submit(scene, f"I walk to {scene.world.places[destination].name}.", request)


def act(scene, words, request=None):
    stub.plan = [{"kind": "other", "summary": words}]
    stub.act_ruling = dict(FAVORABLE)
    submit(scene, words, request)


def second_scene(game):
    with game.store.character_rows(DRIVER) as admitted:
        assert admitted
        return game.session.scene(game.catalog, game.store.load_player(DRIVER), out=console.channel())


def prepare(arm):
    from engine import shared_support
    from scenes import shared_road, support_actions

    with closing(simlib.campaign("shared_consequence_c198_" + arm, location=NEAR, seed=198)) as game:
        store, worker = game.store, game.scene
        worker.enter(NEAR)
        shared_road.enroll(worker)
        driver_row = worker.player_of(worker.acting).model_copy(deep=True)
        driver_row.character.id = DRIVER
        driver_row.heard.append(FAR)
        grain = inventory.make_good("grain", 3)
        driver_row.character.inventory.append(grain)
        store.save_player(driver_row, DRIVER)
        driver = second_scene(game)
        with store.character_rows(DRIVER):
            shared_support.bind_carrier(driver, DRIVER, CART, grain.uid, grain.quantity)
        payload = [(grain.uid, "grain", 3)]
        assert cart_state(store) == (NEAR, DRIVER, payload)
        assert material(driver, grain.uid) == 0, "binding the carrier duplicated its lot in the driver's pack"

        planks = inventory.make_good("sawn_planks", 3)
        worker.player_of(worker.acting).character.inventory.append(planks)
        store.save_player(worker.player_of(worker.acting))
        go(driver, FAR, "approach")
        assert store.load_player(DRIVER).location == NEAR_BANK, "loaded traversal crossed before any work"
        assert cart_state(store) == (NEAR_BANK, DRIVER, payload), "the cart and the lot must stop with their driver"
        refusal = result(driver, "approach")
        assert not refusal["admitted"] and refusal["required"] == "laden" and refusal["carrier_ref"] == CART
        assert refusal["heavy_lots"] == [[CART, grain.uid, 3]]
        go(worker, NEAR_BANK)
        assert store.load_player().location == NEAR_BANK
        before = capacity(store)
        for words in (
            "I straighten the buckle of my boot.",
            "Could I reinforce the crossing with sawn planks?",
            "I reinforce the crossing with sawn planks if the miller agrees.",
            "I reinforce the crossing with rope.",
            "I drill a hole in the crossing.",
            "I inspect the crossing without changing it.",
        ):
            act(worker, words)
            assert (capacity(store), material(worker, planks.uid)) == (before, 3), words

        page = driver.places_data()
        option = next(row for row in page["local"] + page["far"] if row["id"] == FAR)
        button = "#goto " + option["id"]
        with patch.object(driver, "travel_route", wraps=driver.travel_route) as itinerary:
            submit(driver, button, "first-trip")
        assert itinerary.called, "Places never reached the travel owner"
        assert result(driver, "first-trip") == refusal, "ordinary input and Places evaluated different loads or sites"
        assert store.load_player(DRIVER).location == NEAR_BANK and cart_state(store) == (NEAR_BANK, DRIVER, payload)
        words = "I inspect the crossing." if arm == "observe" else "I reinforce the crossing with sawn planks."
        degree = {"partial": "partial", "failure": "failure"}.get(arm, "success")
        SHOWN.clear()
        with patch("engine.checks.roll", return_value=(degree, 1)):
            when = worker.minutes
            act(worker, words, "work-1")
        after = capacity(store)
        cost = 3 - material(worker, planks.uid)
        expected = {"repair": ("laden", 1), "partial": ("light", 1), "failure": (before, 0), "observe": (before, 0)}
        assert (after, cost) == expected[arm], (arm, after, cost)
        facts = result(worker, "work-1")
        assert (facts["capacity_before"], facts["capacity_after"], facts["quantity_spent"]) == (before, after, cost), facts
        assert facts["minutes"] == worker.minutes - when == (2 if arm == "observe" else 10), (facts, worker.minutes - when)
        if cost:
            assert (facts["lot_uid"], facts["quantity_before"], facts["quantity_after"]) == (planks.uid, 3, 2)
        view = " ".join(line for _, line in SHOWN)
        assert support_actions.RULES["capacity"][after] in view and FAVORABLE["works"] not in view, (arm, view)
        assert store.load_player(DRIVER).location == NEAR_BANK and cart_state(store) == (NEAR_BANK, DRIVER, payload)
        go(worker, NEAR)
        assert store.load_player().location == NEAR and cart_state(store) == (NEAR_BANK, DRIVER, payload)
        return {"lot": grain.uid, "planks": planks.uid, "capacity": after, "cost": cost, "words": words}


def successor(arm, previous):
    from engine import shared_support

    with closing(simlib.campaign("shared_consequence_c198_" + arm, fresh=False)) as game:
        store, worker = game.store, game.scene
        driver = second_scene(game)
        cargo = [(previous["lot"], "grain", 3)]
        assert capacity(store) == previous["capacity"] and cart_state(store) == (NEAR_BANK, DRIVER, cargo)
        assert material(worker, previous["planks"]) == 3 - previous["cost"]
        assert store.input_outcomes.reserve(worker.acting, "work-1", previous["words"]) == "duplicate"
        before_retry = worker.minutes
        worker.play(AcceptedInput(previous["words"], "work-1", previous["words"]))
        assert worker.minutes == before_retry and material(worker, previous["planks"]) == 3 - previous["cost"]
        button = "#goto " + FAR
        assert store.input_outcomes.reserve(DRIVER, "first-trip", button) == "duplicate"
        before_retry = driver.minutes
        driver.play(AcceptedInput(button, "first-trip", button))
        assert driver.minutes == before_retry and cart_state(store) == (NEAR_BANK, DRIVER, cargo)
        assert store.load_player(DRIVER).location == NEAR_BANK, "retry of blocked movement crossed after the repair"
        SHOWN.clear()
        LOCATIONS.clear()
        go(driver, FAR, "new-trip")
        traversal = result(driver, "new-trip")
        assert traversal["admitted"] == (arm == "repair") and traversal["heavy_lots"] == [[CART, previous["lot"], 3]]
        expected = FAR if arm == "repair" else NEAR_BANK
        assert store.load_player(DRIVER).location == expected, (arm, store.load_player(DRIVER).location)
        assert cart_state(store) == (expected, DRIVER, cargo), (arm, cart_state(store))
        blocked = shared_support.RULES["site"]["blocked"]
        load_notes = [line for kind, line in SHOWN if kind == "note" and "handcart" in line and "grain x3" in line]
        assert len(load_notes) == 1 and game.world.places[expected].name in load_notes[0], SHOWN
        if arm == "repair":
            assert game.world.places[FAR].name in LOCATIONS and blocked not in load_notes[0], (LOCATIONS, SHOWN)
        else:
            assert blocked in load_notes[0] and game.world.places[FAR].name not in LOCATIONS, (LOCATIONS, SHOWN)
        assert store.load_player().location == NEAR, "the departed worker was moved by the driver's crossing"
        if arm == "partial":
            go(worker, FAR)
            assert store.load_player().location == FAR, "partial work that held a pedestrian failed to change their options"
            assert cart_state(store) == (NEAR_BANK, DRIVER, cargo)
            pack_lot = inventory.make_good("grain", 2)
            worker.player_of(worker.acting).character.inventory.append(pack_lot)
            store.save_player(worker.player_of(worker.acting))
            SHOWN.clear()
            go(worker, NEAR)
            assert store.load_player().location == FAR_BANK, "carrying the heavy lot on foot bypassed the same support in reverse"
            notes = [line for kind, line in SHOWN if kind == "note" and "grain x2" in line]
            assert len(notes) == 1 and "handcart" not in notes[0] and "grain x3" not in notes[0], SHOWN
            assert material(worker, pack_lot.uid) == 2 and cart_state(store) == (NEAR_BANK, DRIVER, cargo)
        print(f"{arm}: reopened successor at {expected}; same cart and three units of the original grain")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with patch.object(config, "SHARED_CONSEQUENCES", False, create=True):
            stock_departure()
    with patch.object(config, "SHARED_CONSEQUENCES", True, create=True), patch.dict(roads.R, chance_per_leg=0):
        if len(sys.argv) > 1:
            print(json.dumps(prepare(sys.argv[1])), file=sys.__stdout__)
        else:
            for mode in ("observe", "repair", "partial", "failure"):
                child = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), mode],
                                       capture_output=True, encoding="utf-8", timeout=60)
                assert child.returncode == 0, child.stdout + child.stderr
                successor(mode, json.loads(child.stdout.splitlines()[-1]))
