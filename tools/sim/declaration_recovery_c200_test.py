"""An unresolved declaration can lead to a fresh, explicitly priced choice without granting authority (c200)."""
from contextlib import closing
from unittest.mock import patch
import sys

sys.path.insert(0, ".")
import config
import simlib
from engine import folio_seal
from llm import declaration_graph
from ui.gui.handoff import AcceptedInput

simlib.install(simlib.Stub("warrior", 200))
simlib.quiet_console()


def send(ws, request, words):
    assert ws.store.input_outcomes.reserve(ws.acting, request, words) == "accepted"
    ws.play(AcceptedInput(words, request, words))
    assert not ws.last_crash
    return [f for op in ws.store.input_outcomes.get(ws.acting, request)["operations"]
            for f in op["result_facts"].get("declaration", [])]


with patch.object(config, "DECLARATION_READING", "graph"), closing(
        simlib.campaign("declaration_recovery_c200", location="parth", seed=200)) as game:
    ws = game.scene
    ws.open_world()
    obj = folio_seal.enroll(game.store, "parth", ref="object:herbarium", name="herbarium")
    source = "I wish the herbarium could tell me which scholar thumbed through it."
    inquiry = "Would the herbarium remember a rainy afternoon?"
    question_node = declaration_graph.Node(refs=[0], act="recall", actor="self", authority="question",
            method="remember", subject="folio", target="herbarium", property="weather_memory",
            purpose="remember a rainy afternoon", words=inquiry)
    with patch.object(declaration_graph, "read", return_value=declaration_graph.Reading(scope="enrolled", nodes=[question_node])):
        info = send(ws, "inquire", inquiry)[0]
        assert "Show options for the herbarium" in info["text"] and not ws.store.load_question(ws.acting)
    with patch.object(declaration_graph, "read", return_value=None) as reader:
        held = send(ws, "original", source)[0]
        command = "Show options for the herbarium"
        assert command in held["text"] and not ws.store.load_question(ws.acting)
        assert len(folio_seal.materials(ws, ws.acting)) == 2 and reader.call_count == 1
        assert not send(ws, "options", command)
        question = ws.store.load_question(ws.acting)["question"]
        assert "Open breaks the seal" in question and "decoration after opening" in question
        assert "2 minutes" in question and "sealing wax" in question and "Cancel" in question
        assert len(folio_seal.materials(ws, ws.acting)) == 2
        send(ws, "cancel", "Cancel")
        assert not ws.store.load_question(ws.acting) and len(folio_seal.materials(ws, ws.acting)) == 2
        assert not send(ws, "options-again", command)
        ws = game.reopen(opening=False)
        result = send(ws, "pick-decoration", "2")[0]
        assert result["action"] == "decorate" and result["minutes"] == 2 and len(result["spent"]) == 2
        assert result["subject"] == obj.ref and result["decorated"] and result["indicator"] == "none"
        assert reader.call_count == 1 and not folio_seal.materials(ws, ws.acting)
        send(ws, "open", "Open the herbarium.")
        seen = send(game.reopen(opening=False), "check", "Inspect the herbarium.")[0]
        assert seen["decorated"] and seen["indicator"] == "none"

with patch.object(config, "DECLARATION_READING", "direct"), closing(
        simlib.campaign("declaration_menu_control_c200", location="parth", seed=203)) as game:
    ws = game.scene
    ws.open_world()
    atlas = folio_seal.enroll(game.store, "parth", ref="object:orchard_atlas", name="orchard atlas")
    send(ws, "open-atlas", "Open the orchard atlas.")
    before = ws.minutes
    lots = folio_seal.materials(ws, ws.acting)
    assert not send(ws, "atlas-menu", "Show options for the orchard atlas")
    lines = ws.store.load_question(ws.acting)["question"].splitlines()
    assert "must be closed" in lines[0] and "minutes" not in lines[0] and "Open breaks" not in lines[0], lines[0]
    assert "decoration after opening" in lines[1] and "2 minutes" in lines[1], lines[1]
    for i, words in enumerate(("the second one?", "2?")):
        assert not send(ws, f"answer-query-{i}", words), words
        assert ws.store.load_question(ws.acting)["question"].splitlines() == lines
        assert ws.minutes == before and folio_seal.materials(ws, ws.acting) == lots
    blocked = send(ws, "paste-blocked-row", lines[0])
    assert len(blocked) == 1 and blocked[0]["reason"] == "needs_closing" and not blocked[0]["spent"], blocked
    assert ws.minutes == before and folio_seal.materials(ws, ws.acting) == lots
    assert not send(ws, "atlas-menu-again", "Show options for the orchard atlas")
    assert not send(ws, "switch-object", "Show options for the dispatch folio")
    switched = ws.store.load_question(ws.acting)["question"].splitlines()
    assert "dispatch folio" in switched[0] and "orchard atlas" not in switched[0], switched
    assert ws.minutes == before and folio_seal.materials(ws, ws.acting) == lots
    label = switched[1].removeprefix("2. ")
    result = send(ws, "paste-label", label)
    assert len(result) == 1 and result[0]["status"] == "achieved" and result[0]["action"] == "decorate", result
    assert result[0]["name"] == "dispatch folio" and result[0]["subject"] != atlas.ref
    assert ws.minutes == before + 2 and not folio_seal.materials(ws, ws.acting)
    missing = send(ws, "menu-after-spending", "Show options for the orchard atlas")
    assert len(missing) == 1 and missing[0]["reason"] == "options_materials" and not missing[0]["spent"]
    assert not ws.store.load_question(ws.acting)
print("ok unresolved words, private catalogue, cancellation and a fresh priced selection after reopen")

