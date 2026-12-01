"""(c207) A private rules question can be answered while a character has an unfinished turn."""
import io
import json
import sys
from contextlib import closing, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.typed import help_question
from engine import mentor, recording
from scenes.goddess import Step, ThresholdScene
from storage import statehash
from ui import console


def shown(scene, line):
    output = io.StringIO()
    with redirect_stdout(output):
        assert scene.play(line)
    return output.getvalue()


with simlib.install(simlib.Stub("warrior", 207)), closing(simlib.campaign("help_c207")) as game:
    scene = game.scene
    game.store.save_question({"kind": "sale_buyer", "question": "Who do you sell it to?",
                              "speaker": "", "turn": game.store.meta.turn}, scene.acting)
    before = statehash.dump(game.store)
    writes = game.store._db.total_changes
    answer = shown(scene, "#help How much does it cost to join the guild?")
    assert mentor.topic_text("joining")[0] in answer, answer
    assert statehash.dump(game.store) == before, "help changed the campaign"
    assert "#inventory" in shown(scene, "#HeLp\tHow can I see what I carry?")
    assert "#equip" in shown(scene, "#help How do I equip a weapon?")
    assert "ability is used by its name" in shown(scene, "#help How do I cast a spell?").lower()
    assert "Nothing matches." in shown(scene, "#help Tell me who poisoned me.")
    unknown = shown(scene, "#help Would my spear make this bridge safe to cross?")
    assert "Nothing matches." in unknown and "Unknown command" not in unknown, unknown
    assert statehash.dump(game.store) == before
    assert game.store._db.total_changes == writes, "private help wrote to the save"
    assert game.store.load_question(scene.acting)["kind"] == "sale_buyer"
    assert "#help <question>" in shown(scene, "#help")
    assert "Unknown command" in shown(scene, "#helpful")
    scene = game.reopen(opening=False)
    assert game.store.load_question(scene.acting)["kind"] == "sale_buyer"

    # The main prompt can answer twice while a single campaign input is pending.
    lines = iter(["#help #inventory", "#help Who stole my equipment?", "quit"])
    snapshots = []
    def ask(*, main=False, **kwargs):
        assert main
        snapshots.append(statehash.digest(game.store))
        return next(lines)

    channel = console.Stdout()
    channel.set("ask", ask)
    with TemporaryDirectory() as temp, console.use(channel), redirect_stdout(io.StringIO()) as page, \
            patch.object(recording, "FOLDER", Path(temp)), patch.object(scene, "opening"), \
            patch.object(scene, "start_backfill") as start, patch.object(scene, "apply_backfill") as apply, \
            patch.object(scene, "repopulate") as populate:
        folder = Path(temp) / "play"
        recorder = recording.Recorder(game.store, folder=folder).install()
        try:
            scene.run()
        finally:
            recorder.close()
        assert len(snapshots) == 3 and all(s == snapshots[0] for s in snapshots)
        assert start.call_count == apply.call_count == populate.call_count == 1
        recorded = [json.loads(row)["text"] for row in (folder / "inputs.jsonl").read_text(encoding="utf-8").splitlines()]
        assert recorded == ["quit"], recorded
        assert not list(recording.read_calls(folder))
        assert "#inventory" in page.getvalue() and "Nothing matches." in page.getvalue(), page.getvalue()

assert help_question('Tell Mara "#help #equip"') is None
assert help_question("#helpful world") is None
assert help_question("#help  ") is None

def creation_help(drawn, first_prompt):
    scene = ThresholdScene()
    scene.step = Step.WHO if first_prompt else Step.NAME
    scene.drawn = drawn
    channel = console.Stdout()
    replies = iter(["#help How much does it cost to join the guild?", "#menu"])
    channel.set("ask", lambda **_: next(replies))
    pages = []
    channel.set("creation", lambda data: pages.append(data) or drawn)
    with console.use(channel), redirect_stdout(io.StringIO()) as output, \
            patch.object(scene, "interpret", side_effect=AssertionError("help reached the goddess")), \
            patch.object(scene, "opening"), patch("llm.audit.note_turn") as audit:
        if first_prompt:
            assert scene.who() is False
        else:
            with patch.object(scene, "who", return_value=True):
                assert scene.run() is None
        assert scene.transcript == [] and not any("#help" in str(call) for call in audit.call_args_list)
        result = [p["note"] for p in pages if p.get("note")] if drawn else [output.getvalue()]
        assert len(result) == 1 and mentor.topic_text("joining")[0] in result[0], result

for first_prompt in (False, True):
    for drawn in (False, True):
        creation_help(drawn, first_prompt)

print("PASS private help through the ordinary campaign input")
