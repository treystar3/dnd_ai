"""(c199) An unfamiliar method must keep its purpose and authority through the player's normal turn."""
import importlib.util
import sys
from contextlib import ExitStack, closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib

stub = simlib.Stub("warrior", 199)
simlib.install(stub)
SHOWN = simlib.quiet_console()

from engine import inventory, shared_support
from scenes import shared_road
from ui.gui.handoff import AcceptedInput


def play_case(game, words, clauses, proposals, key, *, compare=True, legacy_target="crossing"):
    ws = game.scene
    stub.plan = [{"kind": "other", "target": legacy_target, "summary": words}]
    stub.act_ruling = {"sense": "yes", "works": "The chosen work is done.", "fail": "time_lost"}
    with ExitStack() as stack:
        stack.enter_context(patch.object(config, "SUPPORT_READING", "compare" if compare else "direct", create=True))
        if importlib.util.find_spec("llm.support_reader"):
            from llm import support_reader
            declaration = support_reader.Declaration(clauses=clauses)
            stack.enter_context(patch.object(support_reader, "read", return_value=declaration))
            stack.enter_context(patch.object(support_reader, "options", return_value=[
                support_reader.Proposal(**p) for p in proposals[:None if compare else 1]]))
        stack.enter_context(patch("engine.checks.roll", return_value=("success", 1)))
        assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
        SHOWN.clear()
        ws.play(AcceptedInput(words, key, words))
        assert not ws.last_crash, ws.last_crash
    receipt = ws.store.input_outcomes.get(ws.acting, key)
    return [fact for op in receipt["operations"] for fact in op["result_facts"].get("shared_support", [])]


def clause(words, stance="attempt", method="wedge", means="sawn planks", target="crossing", **kw):
    return dict(words=words, stance=stance, method=method, means=means, target=target,
                agent="self" if stance == "attempt" else "unknown", actor_words="I" if stance == "attempt" else "",
                intent="place a brace underneath", site="damaged crossing" if target else "",
                good="sawn_planks" if means else "", **kw)


def proposal(mode="reinforce", **fields):
    return dict(dict(mode=mode, mechanism="structural_brace", evidence=[0], target="crossing",
                     means="sawn planks", site="damaged crossing", good="sawn_planks", goal="improve",
                     limitations=[]), **fields)


def run():
    with patch.object(config, "SHARED_CONSEQUENCES", True), closing(
            simlib.campaign("unfamiliar_support_c199", seed=199, location="parth")) as game:
        ws = game.scene
        ws.open_world()
        site = shared_support.RULES["site"]
        ws.enter(site["near"])
        me = ws.player_of(ws.acting)
        lot = inventory.make_good("sawn_planks", 3)
        me.character.inventory.append(lot)
        game.store.save_player(me)
        words = "I wedge my sawn planks diagonally beneath the crossing."
        facts = play_case(game, words, [clause(words)], [proposal()], "novel")
        assert [(r["quantity_spent"], r["capacity_after"]) for r in facts] == [(1, "laden")], (
            "ordinary typed unfamiliar brace did not reach the existing material rule", facts, SHOWN)
        assert any("heavy load" in line for kind, line in SHOWN if kind == "note")
        fresh = game.store.load_entity(site["ref"])
        fresh.data["capacity"] = "closed"
        game.store.save_entity(fresh)
        question = "What do I know about the crossing?"
        before = ws.minutes
        known = play_case(game, question, [clause(question, "inquiry", "know", "")],
                          [proposal("observe", mechanism="test_capacity", means="", good="", goal="current_capacity")],
                          "recall")
        assert known[0]["reason"] == "recalled" and ws.minutes == before, (known, SHOWN)
        assert any("heavy load" in line and line.startswith("Turn ") for kind, line in SHOWN if kind == "note")
        examples = [
            ("I wedge my sawn planks beneath the crossing if the owner agrees.",
             [clause("I wedge my sawn planks beneath the crossing"),
              clause("if the owner agrees.", "condition", "", "", "")], [proposal()]),
            ("I wedge my sawn planks beneath the crossing to paint it.",
             [clause("I wedge my sawn planks beneath the crossing"), clause("to paint it.", "purpose", "", "", "")],
             [proposal(goal="other", evidence=[0, 1])]),
            ("I might wedge my sawn planks under the crossing.",
             [clause("I might wedge my sawn planks under the crossing.")], [proposal(), proposal("withhold")]),
            ("I wedge my sawn planks under the crossing temporarily.",
             [clause("I wedge my sawn planks under the crossing temporarily.", limitations=["temporarily"])], [proposal()]),
        ]
        for i, (line, read, options) in enumerate(examples):
            before = ws.minutes
            result = play_case(game, line, read, options, f"no-{i}")
            assert not any(row.get("quantity_spent") for row in result), (line, result)
            assert ws.minutes == before and game.store.load_entity(site["ref"]).data["capacity"] == "closed", line
            assert next(x.quantity for x in game.store.load_player(ws.acting).character.inventory if x.uid == lot.uid) == 2
        line = "I wedge my sawn planks underneath the crossing."
        facts = play_case(game, line, [clause(line)], [proposal()], "direct", compare=False)
        assert [row["quantity_spent"] for row in facts] == [1], "direct dispatch needs the same world capability"
        line = "I press a pad between the loose faces until the rattle dies."
        when = ws.minutes
        result = play_case(game, line, [dict(clause(line, method="press", target="loose faces", means="pad"),
                                            site="", good="")], [], "unclaimed", legacy_target="loose faces")
        assert result and result[0]["status"] == "unresolved" and ws.minutes == when, (
            "an unbound physical subject reached generic success", result, SHOWN)


if __name__ == "__main__":
    run()
    print("unfamiliar support: paid work, source conditions, purpose, rivals, and direct control passed")
