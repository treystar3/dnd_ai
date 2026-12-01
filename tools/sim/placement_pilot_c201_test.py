"""(c201) A new opt-in game can discover the placement experiment through its ordinary controls."""
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from ui.gui.handoff import AcceptedInput


def objects_at(store):
    return [e for e in store.find_entities(kind="object", place="parth") if "physical_item" in e.data]


def play(enabled):
    with patch.object(config, "PHYSICAL_PLACEMENT", enabled), simlib.install(simlib.Stub("warrior", 201)), closing(
            simlib.campaign(f"placement_pilot_c201_{enabled}", seed=201, location="parth")) as game:
        scene = game.scene
        scene.open_world()
        notes = objects_at(game.store)
        if not enabled:
            assert not notes
            return
        assert len(notes) == 1, "the fresh campaign never enrolled a physical play situation"
        note = notes[0]
        words = "Look around."
        assert game.store.input_outcomes.reserve(scene.acting, "look", words) == "accepted"
        scene.play(AcceptedInput(words, "look", words))
        assert not scene.last_crash
        result = game.store.input_outcomes.get(scene.acting, "look")
        shown = [row["text"] for op in result["operations"] for row in op["result_facts"].get("physical_placement", [])]
        assert any(note.name.casefold() in line.casefold() and "drawer" in line.casefold() for line in shown), shown
        game.reopen()
        kept = objects_at(game.store)
        assert [e.ref for e in kept] == [note.ref] and kept[0].data["incarnation"] == note.data["incarnation"]


for flag in (False, True):
    play(flag)
print("PASS optional fresh campaign and reopened placement")

