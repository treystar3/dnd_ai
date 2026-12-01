"""An inferred physical mechanism needs this actor's consent to the actual engine projection (c199)."""
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import patch
import json
import sys

sys.path.insert(0, ".")
import config
import simlib

stub = simlib.Stub("warrior", 203)
simlib.install(stub)
shown = simlib.quiet_console()

from engine import inventory, shared_support
from scenes import support_axis
from ui import console
from ui.gui.handoff import AcceptedInput


def axes(**kw):
    fields = dict(mechanism="rigid_load_path", means="planks", commitment="act_now", actor="self",
                  consequence="bear weight", required_load="unspecified", authority=[0], method=[1], guard=[])
    return SimpleNamespace(**(fields | kw))


def submit(ws, key, words, first, consent=True, *, grade="success", normal="other"):
    checks = []
    def check(raw, view, projection):
        assert raw == words and set(view) <= {"name", "aliases", "materials", "history"}
        allowed = {"actor", "site", "material", "quantity", "minutes", "effects", "risk"}
        assert set(projection) == (allowed | {"available"} if projection["material"] else allowed)
        assert shared_support.RULES["site"]["ref"] not in json.dumps(projection)
        assert not {"capacity_before", "incarnation", "uid"}.intersection(projection)
        checks.append(projection)
        return consent

    shown.clear()
    normal_step = normal if isinstance(normal, dict) else dict(kind=normal, wait_minutes=5 if normal == "wait" else 0)
    with patch.object(support_axis.reader, "read", return_value=first), \
            patch.object(support_axis.reader, "authorize", side_effect=check), \
            patch.object(stub, "plan", [dict(normal_step, summary=words)]), \
            patch("engine.checks.roll", return_value=(grade, 1)), patch.object(ws, "interpret", wraps=ws.interpret) as ordinary:
        assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
        ws.play(AcceptedInput(words, key, words))
        if checks and consent is False:
            assert not ordinary.called, "the rejected site operation opened a third interpretation"
    assert not ws.last_crash, ws.last_crash
    receipt = ws.store.input_outcomes.get(ws.acting, key)
    facts = [r for op in receipt["operations"] for r in op["result_facts"].get("shared_support", [])]
    return facts, checks, list(shown)


def run():
    trial = shared_support.RULES
    with patch.object(config, "SHARED_CONSEQUENCES", True), patch.object(config, "SUPPORT_READING", "grounded"), \
            closing(simlib.campaign("support_axis_c199", location="parth", seed=203)) as game:
        ws = game.scene
        ws.open_world()
        ws.enter(trial["site"]["near"])
        guest = ws.player_of(ws.acting).model_copy(deep=True)
        guest.character.id = "guest"
        lot = inventory.make_good("sawn_planks", 4)
        guest.character.inventory.append(lot)
        game.store.save_player(guest, "guest")
        with game.store.character_rows("guest"):
            peer = game.session.scene(game.catalog, game.store.load_player("guest"), out=console.channel())
        def stock():
            return sum(i.quantity for i in game.store.load_player("guest").character.inventory if i.uid == lot.uid)
        def capacity():
            return game.store.load_entity(trial["site"]["ref"]).data["capacity"]

        physical = "I seat the planks edgewise below the crossing so they take its weight."
        refused, checks, _ = submit(ws, "no-borrow", physical, axes())
        assert refused and not checks and not refused[0]["quantity_spent"] and stock() == 4
        for key, source, reading, authorization, nchecks in (
            ("adornment", "I nail my planks to the handcart to mount painted flags.", axes(), False, 1),
            ("speculation", "Could planks carry the crossing?", axes(commitment="ask"), True, 0),
            ("report", "Mira will place my planks below the crossing.", axes(actor="other"), True, 0),
            ("reserve", "I would prop it only if enough planks remain.", axes(guard=[4]), True, 0),
            ("wrong-binding", "I bind the crossing with my rope.", axes(mechanism="tension_binding"), True, 0),
            ("check-down", physical, axes(), None, 1),
            ("different-test", "I measure the space between the nails.", axes(mechanism="load_probe", means="none"), False, 1),
        ):
            before = peer.minutes
            facts, calls, page = submit(peer, key, source, reading, authorization)
            assert len(calls) == nchecks and facts, (key, calls, facts, page)
            assert not facts[0]["quantity_spent"] and not facts[0]["capacity_after"] and peer.minutes == before
            assert capacity() == "closed" and stock() == 4
        before = peer.minutes
        failure, calls, _ = submit(peer, "failed", physical, axes(), grade="failure")
        work = calls[0]
        assert (work["quantity"], work["minutes"], work["material"]) == (trial["recipes"]["brace"]["units"],
                trial["work_minutes"], lot.name)
        assert len(work["effects"]) >= 3 and work["risk"] and work["site"] == trial["site"]["name"]
        assert work["available"] == 4 and lot.uid not in json.dumps(work)
        assert failure[0]["reason"] == "check_failed" and stock() == 4 and peer.minutes - before == trial["work_minutes"]
        partial, _, _ = submit(peer, "partial", physical, axes(), grade="partial")
        assert partial[0]["capacity_after"] == "light" and stock() == 3
        success, _, story = submit(peer, "done", physical, axes(required_load="laden"))
        assert (success[0]["actor"], success[0]["lot_uid"], capacity(), stock()) == ("guest", lot.uid, "laden", 2)
        assert any("heavy load" in text for _, text in story)
        before = peer.minutes
        peer.play(AcceptedInput(physical, "done", physical))
        assert peer.minutes == before and stock() == 2
        question = "What load did I learn this crossing could bear?"
        known, calls, page = submit(peer, "recall", question, axes(mechanism="load_probe", means="none", commitment="ask"))
        assert known[0]["reason"] == "recalled" and calls[0]["minutes"] == 0 and peer.minutes == before
        assert any("Turn " in text and "heavy load" in text for _, text in page)
        probe = "I sound the footing to check what weight the crossing can bear."
        observed, calls, _ = submit(ws, "assess", probe, axes(mechanism="load_probe", means="none"))
        assert observed[0]["reason"] == "observed" and calls[0]["minutes"] == trial["inspect_minutes"]
        assert calls[0]["quantity"] == 0 and not calls[0]["material"] and stock() == 2
        before = ws.minutes
        unrelated, _, _ = submit(ws, "ordinary", "I wait five minutes.", None, normal="wait")
        assert not unrelated and ws.minutes - before == 5
        ordinary = axes(mechanism="none", means="none", consequence="ordinary independent activity")
        me = ws.player_of(ws.acting)
        food = inventory.make_good("trail_ration", 3)
        me.character.inventory = [i for i in me.character.inventory if i.good != food.good] + [food]
        game.store.save_player(me)
        for key, words, normal in (
                ("consume", "I eat my trail ration out of my pack.", dict(kind="use", item="trail ration", count=1)),
                ("survey", "I look around here.", dict(kind="look")),
                ("pray", "I pray silently.", dict(kind="pray")),
                ("pause", "I wait for nine minutes.", dict(kind="wait", wait_minutes=9))):
            before = ws.minutes
            facts, calls, _ = submit(ws, key, words, ordinary, normal=normal)
            assert not facts and not calls, (key, facts, calls)
            if key == "consume":
                assert next(i.quantity for i in game.store.load_player(ws.acting).character.inventory if i.uid == food.uid) == 2
            elif key == "pause":
                assert ws.minutes - before == 9
            else:
                assert ws.minutes > before
        for key, words, reading, wrong in (
                ("mismatched", "I pray silently.", ordinary, dict(kind="drop", item="trail ration")),
                ("unseen", "I inspect it.", ordinary, dict(kind="look")),
                ("other-lot", "I eat my trail ration.", ordinary, dict(kind="use", item="rope")),
                ("uncited", "I pray silently.", axes(mechanism="none", means="none", method=[2]), dict(kind="pray")),
                ("not-me", "Mira prays silently.", ordinary, dict(kind="pray")),
                ("guarded", "I pray only if Mira consents.", ordinary, dict(kind="pray"))):
            before = ws.minutes
            facts, calls, _ = submit(ws, key, words, reading, normal=wrong)
            assert facts and not calls and ws.minutes == before, (key, facts, calls)
        game.reopen(opening=False)
        assert capacity() == "laden" and stock() == 2

    with patch.object(config, "SHARED_CONSEQUENCES", True), patch.object(config, "SUPPORT_READING", "grounded"), \
            closing(simlib.campaign("support_axis_rope_c199", location="parth", seed=204)) as game:
        ws = game.scene
        ws.open_world()
        ws.enter(trial["site"]["near"])
        me = ws.player_of(ws.acting)
        rope = inventory.make_good("rope", 3)
        me.character.inventory = [i for i in me.character.inventory if i.good != "rope"] + [rope]
        game.store.save_player(me)
        tie = "I pull the crossing's joints together under tension with my rope."
        too_heavy = "I lash the joints of the crossing with my rope so a full freight cart can cross."
        before = ws.minutes
        impossible, calls, _ = submit(ws, "beyond-recipe", too_heavy,
                                      axes(mechanism="tension_binding", means="rope", required_load="laden"), True)
        assert (not calls and not impossible[0]["capacity_after"] and not impossible[0]["quantity_spent"]
                and ws.minutes == before), "even a favorable verifier cannot raise the material limit"
        reading = axes(mechanism="tension_binding", means="rope", required_load="light")
        facts, calls, _ = submit(ws, "tension", tie, reading)
        assert (facts[0]["lot_uid"], facts[0]["quantity_spent"], facts[0]["capacity_after"]) == (rope.uid, 1, "light")
        assert calls[0]["available"] == 3
        before = ws.minutes
        at_limit, _, _ = submit(ws, "already-at-limit", tie, reading)
        assert at_limit[0]["reason"] == "at_material_limit" and not at_limit[0]["quantity_spent"] and ws.minutes == before


if __name__ == "__main__":
    run()
    print("PASS grounded physical projection, independent check, real seat/costs, replay and displayed recall")
