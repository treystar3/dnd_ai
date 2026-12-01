"""(c198) A visible site can be a method's target, or only where an unrelated deed happens."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib

stub = simlib.Stub("warrior", 321)
simlib.install(stub)
simlib.quiet_console()

from engine import inventory, shared_support
from scenes import shared_road, support_actions
from ui.gui.handoff import AcceptedInput


def run():
    with patch.object(config, "SHARED_CONSEQUENCES", True), closing(
            simlib.campaign("support_declaration_c198", seed=321, location="parth")) as game:
        scene = game.scene
        scene.open_world()
        assert shared_road.active(scene), "a fresh opt-in world should expose the support in ordinary play"
        site = shared_support.RULES["site"]
        scene.enter(site["near"])
        me = scene.player_of(scene.acting)
        boards = inventory.make_good("sawn_planks", 2)
        me.character.inventory.append(boards)
        game.store.save_player(me)

        audits = {}

        def play(words, request_id, **reading):
            stub.plan = [{"kind": "other", "summary": words, **reading}]
            stub.act_ruling = {"sense": "yes", "works": "The chosen work is done.", "fail": "time_lost"}
            assert game.store.input_outcomes.reserve(scene.acting, request_id, words) == "accepted"
            with patch.object(scene, "handled", wraps=scene.handled) as handled, patch("engine.checks.roll", return_value=("success", 1)):
                scene.play(AcceptedInput(words, request_id, words))
            audits[request_id] = [call.kwargs for call in handled.call_args_list]
            receipt = game.store.input_outcomes.get(scene.acting, request_id)
            return [row for op in receipt["operations"] for row in op["result_facts"].get("shared_support", [])]

        for i, declaration in enumerate(("I polish my buckle near the support.",
                                         "I brace my pack beside the crossing.")):
            assert not play(declaration, f"personal-{i}", target="buckle" if i == 0 else "pack"), "a landmark took over a deed aimed elsewhere"
            assert not any(row.get("audit") in {"material_unresolved", "support"} for row in audits[f"personal-{i}"])
        from llm.contracts import ActionIntent
        unknown = "I puncture the support."
        assert support_actions.prepare(scene, unknown, [ActionIntent(kind="other", target="my coat")]) is None
        assert support_actions.prepare(scene, unknown, [ActionIntent(kind="other")]) == []
        vague = [ActionIntent(kind="look")]
        assert support_actions.prepare(scene, "I look around.", vague) is None
        assert support_actions.prepare(scene, "I examine the underside of the crossing.", vague) == []
        [unresolved] = play(unknown, "unknown", target="support")
        assert unresolved["reason"] == "unknown_method" and unresolved["minutes"] == 0
        [detail] = play("I examine the joints of the support.", "detail", kind="look", target="support", seek="joints")
        assert (detail["mode"], detail["status"], detail["minutes"]) == ("observe_detail", "unresolved", 0)
        assert not detail["capacity_before"] and not detail["capacity_after"]
        for i, words in enumerate(("Could I shore up the crossing with sawn planks?",
                                   "I shore up the crossing with sawn planks if I get your permission.",
                                   "She said ‘I shore up the crossing with sawn planks.’",
                                   "I shore up the crossing with sawn planks, then take the cart.")):
            rows = play(words, f"scope-{i}", target="crossing", item="sawn planks")
            assert not any(row["mode"] == "reinforce" for row in rows)
            assert game.store.load_entity(site["ref"]).data["capacity"] == "closed" and boards.quantity == 2
        [safe] = play("I inspect the crossing without changing it.", "look", target="crossing", item="sawn planks")
        assert safe["mode"] == "observe" and not safe["quantity_spent"]
        [work] = play("Using my sawn planks, I brace the support.", "paid")
        assert (work["lot_uid"], work["quantity_spent"], work["capacity_after"]) == (boards.uid, 1, "laden")
        [audit] = [row for row in audits["paid"] if row.get("audit") == "support"]
        assert audit["clauses"] == [audit["raw"][0]["summary"]] == [audit["final"][0]["summary"]]
        assert len(audit["interpreter"]) == 1 and audit["interpreter"][0]["plan"] == audit["raw"]
        [missed] = [row for row in audits["scope-0"] if row.get("audit") == "material_unresolved"]
        assert not missed["final"] and missed["raw"][0]["target"] == "crossing"
        assert not support_actions.problems()


if __name__ == "__main__":
    run()
    print("support declarations: incidental landmark, unknown targeted work, and means-first action passed")
