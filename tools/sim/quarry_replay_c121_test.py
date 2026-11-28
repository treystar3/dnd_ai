"""(c121) The Character pane's selected individual survives a recording and strict replay."""
import json
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import simlib
import rerun
from core.models import Passive
from engine import quarry, recording
from ui import console


def record(folder):
    simlib.install(simlib.Stub("ranger", 121))
    simlib.quiet_console(recording.STORY)
    game = simlib.campaign("quarry_pane_replay", cls="ranger", seed=121, location="parth")
    try:
        scene = game.scene
        ranger = scene.player_of(scene.acting)
        ranger.character.passives.append(Passive(id="trail", name="Trail", description="", tier="light", mechanic=quarry.KEY))
        game.store.save_player(ranger, scene.acting)
        witness = ranger.model_copy(deep=True)
        witness.character.id, witness.character.name = "other_walker", "Iven"
        game.store.save_player(witness, witness.character.id)

        action = {}
        def panel(name, data):
            if name == "character":
                choice = next(row for row in data["quarry"]["choices"] if row["label"] == witness.character.name)
                action.update(pane="character", action="mark_quarry", choice=choice["token"])
            return True

        inputs = iter(["#character", action, "I look around.", "quit"])
        console.put("panel", panel)
        console.put("ask", lambda main=False, **kw: next(inputs) if main else "yes")
        game.session.record(folder=folder)
        scene.run()
        marks = {state.character.id: state.quarry_ref for state in game.store.characters()}
        assert marks == {scene.acting: "character:" + witness.character.id, witness.character.id: ""}
        return action
    finally:
        game.close()


def run():
    with tempfile.TemporaryDirectory(prefix="quarry_replay_") as scratch:
        folder = Path(scratch) / "recording"
        action = record(folder)
        recorded = rerun.load(folder)
        main = [row for row in recorded["inputs"] if row["main"]]
        assert [row["text"] for row in main] == ["#character", action, "I look around.", "quit"]
        again = subprocess.run([sys.executable, str(ROOT / "tools" / "rerun.py"), str(folder)],
                               capture_output=True, text=True, timeout=120)
        assert again.returncode == 0 and "all 4 inputs matched" in again.stdout, (again.stdout, again.stderr)

        for script in ("stub_party", "stub_fight"):
            census = runpy.run_path(str(rerun.SCRIPTS / (script + ".py")))["census"]
            assert census(recorded), "the quarry session lacks the scripted session's promised coverage"

        for bad in (dict(main[1], main=False), dict(main[1], text=dict(action, choice="invalid"))):
            rows = [bad if row is main[1] else row for row in recorded["inputs"]]
            (folder / "inputs.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            try:
                rerun.load(folder)
            except rerun.Unreplayable:
                continue
            raise AssertionError(f"replay accepted {bad}")
    print("PASS Character pane selection, legacy typed inputs, strict replay and invalid pane input refusal")


if __name__ == "__main__":
    run()
