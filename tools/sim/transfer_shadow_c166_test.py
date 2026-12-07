"""(c166) Only committed, actor-visible gifts pair with the terminal page for a silent reader."""
import io
import json
import sys
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import inventory, regard
from tools import page_helper, transfer_shadow
from ui import console


class Reader(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The step matches."}


reader = Reader("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
game = simlib.campaign("transfer_shadow_c166_test", seed=8, minutes=120, location="tilted_plough")
rows = []


def exercise():
    scene = game.scene
    scene.enter("tilted_plough")
    first = scene.player_of(scene.acting)
    second = simlib.stood_beside(scene, "second")
    second.character.inventory = [inventory.make_good("wine", 3)]
    del scene.player_of
    game.store.save_player(first)
    game.store.save_player(second, "second")
    first_row = game.store.player_text()
    scene.player = second
    npc = next(n for n in scene.present if n.role == "innkeeper")
    regard.meet(npc, scene.acting, scene.minutes)
    game.store.save_npc(npc)
    scene.partner = npc

    def turn(text, count=1):
        reader.plan = [{"kind": "give", "target": npc.id, "item": "wine", "count": count}]
        screen = io.StringIO()
        with redirect_stdout(screen):
            result, row, coverage = transfer_shadow.capture(scene, text, str(len(rows) + 1), type(scene).play)
        assert result and row and row["page"] == screen.getvalue(), (row, screen.getvalue())
        assert coverage["delivery"] == "observed" and coverage["model_prose"] == ("none" if rows else "unverified")
        assert row["actor_id"] == row["recipient_id"] == "second"
        rows.append(row)
        return row["facts"]

    landed = turn("I give you my wine.")
    assert "wine" in landed["transfer.result"] and npc.label("second") in landed["transfer.result"], landed
    assert "recorded a gift" in landed["transfer.result"] and "pack decreased by 1" in landed["transfer.result"]
    assert "2" in landed["transfer.pack_after"], landed
    assert any("Gave wine" in row["page"] for row in rows)
    kept = turn("I will give you my wine if you let me sleep upstairs.")
    assert "transfer.refusal" in kept and "transfer.result" not in kept, kept
    quoted = turn('I said, "I give you my wine."')
    assert "transfer.refusal" in quoted and "transfer.result" not in quoted, quoted
    assert "engine refused the give action" in quoted["transfer.refusal"] and "attempted" not in quoted["transfer.refusal"]
    def with_prompt(scene, line):
        console.ask()
        return type(scene).play(scene, line)
    with patch("builtins.input", return_value=""):
        _, partial, seen_prompt = transfer_shadow.capture(
            scene, "I will give you my wine if you provide supper.", "prompt", with_prompt)
    assert partial is None and seen_prompt["delivery"] == "partial" and seen_prompt["gaps"] == ["nested terminal prompt"]
    reader.plan = [{"kind": "give", "target": npc.id, "item": "wine", "count": 1}]
    original_commit = game.store.commit_operation
    seen = []
    def fail_after_write(op):
        value = original_commit(op)
        if op.kind == "action:give":
            seen.append(value["id"])
            raise RuntimeError("the tentative gift cannot commit")
        return value
    with patch.object(game.store, "commit_operation", fail_after_write):
        _, discarded, missing = transfer_shadow.capture(scene, "I give you my wine.", "rolled-back", type(scene).play)
    assert seen and discarded is None and scene.stood is False and missing["transfer_evidence"] == "unsupported_or_unenrolled"
    reader.plan = [{"kind": "look"}]
    _, unrelated, _ = transfer_shadow.capture(scene, "I look around.", "look", type(scene).play)
    assert unrelated is None
    assert game.store.player_text() == first_row
    assert sum(i.quantity for i in game.store.load_player("second").character.inventory if i.good == "wine") == 2
    reopened = game.reopen(opening=False)
    assert sum(i.quantity for i in reopened.store.load_player("second").character.inventory if i.good == "wine") == 2
    first = reopened.player_of(reopened.acting)
    first.character.inventory = [inventory.make_good("wine", 3)]
    game.store.save_player(first)
    return npc.id


def cli(target, recipient):
    attached = []
    source = target.parent / "stub-runtime"
    @contextmanager
    def attach(run_dir):
        assert run_dir == source
        attached.append(True)
        yield "stub"

    reader.plan = [{"kind": "give", "target": recipient, "item": "wine", "count": 1}]
    lines = ["I give my wine to the innkeeper.", "I will give you my wine if I can stay here.", "#pack", "quit"]
    with (patch.object(sys, "argv", ["transfer_shadow.py", game.name, "--run-dir", str(source), "--out", str(target)]),
          patch.object(page_helper, "attached", attach), patch("builtins.input", side_effect=lines)):
        transfer_shadow.main()

    def read(name):
        return [json.loads(line) for line in (target / name).read_text(encoding="utf-8").splitlines()]

    public = read("pages.jsonl")
    seen = read("coverage.jsonl")
    controls = [r for r in read("recording/inputs.jsonl") if r["main"]]
    assert attached == [True] and [r["text"] for r in controls] == lines
    assert [r["id"] for r in public] == [f"{target.name}/{r['i']}" for r in controls[:2]]
    assert [r["id"] for r in seen] == [f"{target.name}/{r['i']}" for r in controls[:3]]
    assert seen[0]["model_prose"] == "unverified" and seen[1]["model_prose"] == "none"
    assert "transfer.custody" in public[0]["facts"] and "receiver inventory" not in seen[0]["unverified"]
    assert "player intent" in seen[1]["unverified"] and "transfer.custody" not in public[1]["facts"]
    assert seen[2]["transfer_evidence"] == "unsupported_or_unenrolled"
    assert "XP" in public[0]["page"] and public[0]["recipient_id"] == controls[0]["actor"]

    failed = target.parent / (target.name + "-aborted")
    play_slot = transfer_shadow.run_slot

    class Unwritable:
        def write(self, _):
            raise OSError("coverage write failed")

    def fail_coverage(slot, folder, pages, coverage):
        try:
            play_slot(slot, folder, pages, Unwritable())
        finally:
            assert pages.tell() > 0, "the failure occurred before a real page was written"

    args = ["transfer_shadow.py", game.name, "--run-dir", str(source), "--out", str(failed)]
    with (patch.object(sys, "argv", args), patch.object(page_helper, "attached", attach),
          patch.object(transfer_shadow, "run_slot", fail_coverage), patch("builtins.input", side_effect=lines)):
        try:
            transfer_shadow.main()
        except OSError as exc:
            assert str(exc) == "coverage write failed"
        else:
            raise AssertionError("the capture swallowed a coverage write failure")
    assert not failed.exists(), "a prefix of a failed capture was visible as a complete run"
    with TemporaryDirectory() as other:
        packet, taken = Path(other) / "packet", Path(other) / "claimed-by-another-run"
        packet.mkdir()
        (packet / "evidence").write_text("ready", encoding="utf-8")
        taken.mkdir()
        try:
            transfer_shadow.publish(packet, taken)
        except FileExistsError:
            pass
        else:
            raise AssertionError("a concurrently created empty destination was overwritten")
        assert not list(taken.iterdir()) and (packet / "evidence").is_file()


try:
    with console.use(console.Stdout()), redirect_stdout(io.StringIO()):
        recipient = exercise()
finally:
    game.close()
with TemporaryDirectory() as base, console.use(console.Stdout()), redirect_stdout(io.StringIO()):
    cli(Path(sys.argv[1]) if len(sys.argv) == 2 else Path(base) / "packet", recipient)
print("PASS transfer pages, scratch CLI recording and coverage, rollback, second actor and reopen")
