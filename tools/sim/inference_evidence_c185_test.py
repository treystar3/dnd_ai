"""The evaluator records what the terminal rendered and all retained shop quotes owned by the actor."""
import json
from pathlib import Path
import subprocess
import sys
from contextlib import closing
from tempfile import TemporaryDirectory

sys.path.insert(0, ".")
import simlib
from engine import obligations
from tools import action_inference

with simlib.install(simlib.Stub("warrior", 88)), closing(simlib.campaign(
        "inference_evidence", seed=88, minutes=120, location="trading_square")) as game:
    scene = game.scene
    actor = scene.acting
    mine = obligations.open_(game.store, "shop_quote", "shop_a", actor, "Current offer", 120, {"listing": {"count": 2}})
    foreign = obligations.open_(game.store, "shop_quote", "shop_b", "visitor", "Private offer", 120, {"listing": {"count": 1}})
    rows = action_inference.snapshot(game, actor, "")["quotes"]
    assert [r["ref"] for r in rows] == [mine.ref] and all(r["ref"] != foreign.ref for r in rows), rows

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    manifest, fixtures = root / "inputs.json", root / "fixtures.json"
    manifest.write_text(json.dumps({"version": 1, "cases": [{"id": "view", "domain": "pack",
        "player": "#inventory", "expected": "Private test oracle."}]}), encoding="utf-8")
    fixtures.write_text(json.dumps({"version": 1, "cases": {"view": {
        "scene": {"location": "trading_square", "pack": ["lamp_oil"]}, "faithful": [{"kind": "look"}]}}}), encoding="utf-8")
    subprocess.run([sys.executable, str(action_inference.ROOT/"tools"/"action_inference.py"), str(manifest),
                    "--fixtures", str(fixtures), "--reader", "faithful", "--out", str(root/"run")], check=True,
                   stdout=subprocess.PIPE, encoding="utf-8")
    detail = json.loads((root/"run"/"view.json").read_bytes())
    assert "INVENTORY" in detail["terminal"] and "oil" in detail["terminal"].lower()
    assert not detail["calls"] or all(c["task"] != "interpret_action" for c in detail["calls"])
    summary = json.loads((root/"run"/"traces.jsonl").read_bytes())
    assert "INVENTORY" in summary["stages"]["page"]["text"] and "terminal" in summary["stages"]["page"]["source"]
print("PASS real actor-specific offer records and actual terminal, including read-only controls")
