"""(c121) Choosing a quarry in the Character pane submits the individual shown on its button."""
from contextlib import closing, redirect_stdout
import io
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from npc.models import NPC
from ui import console


def run():
    simlib.install(simlib.Stub("ranger", 121))
    notes = simlib.quiet_console()
    panels = []

    def capture(name, data):
        panels.append((name, data))
        return True

    console.put("panel", capture)
    with closing(simlib.campaign("quarry_controls", cls="ranger", seed=121, location="trading_square")) as game:
        scene = game.scene
        actor_id = scene.acting
        state = scene.player_of(actor_id)

        def character_pane():
            with redirect_stdout(io.StringIO()):
                scene.command("#character")
            return [data for name, data in panels if name == "character"][-1]

        assert "quarry" not in character_pane()
        state.character.passives.append(Passive(id="field", name="On the Hunt", description="",
                                               tier="light", mechanic="know_your_quarry"))
        guide = NPC(id="unseen_proper_name", name="Ada", role="guard", people="human", location=state.location)
        game.store.save_npc(guide)
        scene.present = [guide]
        available = character_pane()
        assert "quarry" in available, "An owned perk must be usable from the normal Character pane."
        options = available["quarry"]["choices"]
        assert len(options) == 1 and "unseen_proper_name" not in str(options)
        def choose(option):
            return {"pane": "character", "action": "mark_quarry", "choice": option["token"]}

        selection = choose(options[0])
        scene.play(selection)
        assert state.quarry_ref == "npc:" + guide.id
        assert panels[-1][0] == "character" and panels[-1][1]["quarry"]["bearing"] == "here"
        scene.present = []
        stranger = guide.model_copy(deep=True, update={"id": "different_guard", "name": "Bran"})
        game.store.save_npc(stranger)
        scene.present = [stranger]
        scene.play(selection)
        assert state.quarry_ref == "npc:" + guide.id, "A stale click must not mark a new occupant of the same row."
        refreshed = panels[-1][1]["quarry"]["choices"]
        assert refreshed[0]["token"] != selection["choice"]
        scene.play(choose(refreshed[0]))
        assert state.quarry_ref == "npc:" + stranger.id
        scene = game.reopen(opening=False)
        assert scene.player_of(actor_id).quarry_ref == "npc:" + stranger.id
        scene.present = [guide]
        scene.play("#quarry 1")
        assert scene.player_of(actor_id).quarry_ref == "npc:" + stranger.id
        assert any("Unknown command" in line for _, line in notes)
        assert "#quarry" not in str(character_pane()["passives"])
        print("PASS pane selection, hidden identities, stale clicks, replacement, reload and command removal")


if __name__ == "__main__":
    run()
