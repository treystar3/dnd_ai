"""The inference bench sends only frozen player words, runs the real deed and reads the reopened save."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from contextlib import closing
from fake_llama import FakeLlama

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "action_inference.py"


def run(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)], cwd=ROOT, encoding="utf-8",
                          errors="replace", capture_output=True)


with TemporaryDirectory() as scratch:
    root = Path(scratch)
    manifest, fixtures = root / "frozen.json", root / "fixtures.json"
    area = {"location": "trading_square", "seed": 88, "minutes": 120}
    cases = [("road", "travel", "I walk to the watch tower.", {"kind": "move", "destination": "watch_tower"}, area),
             ("shelf", "commerce", "Buy a sack of flour.", {"kind": "buy", "ware": "flour"},
              dict(area, coins=550, partner_ware="flour")),
             ("hinge", "physical", "I look at the hinge of the gate.", {"kind": "look"},
              dict(area, location="watch_tower", start_at_feature=True, feature={"name": "the gate", "kind": "ruin",
                    "what": "An unbarred gate swings on an iron hinge.", "extra": {"holds": "none"}}, pack=["flour"]))]
    manifest.write_text(json.dumps({"version": 1, "cases": [
        {"id": key, "domain": dom, "player": line, "expected": "ORACLE ONLY 3982"} for key, dom, line, _, _ in cases]}))
    fixtures.write_text(json.dumps({"version": 1, "cases": {
        key: {"scene": scene, "faithful": [plan], "misleading": [{"kind": "look"}]}
        for key, _, _, plan, scene in cases}}))
    for arm in ("faithful", "misleading"):
        output = root / arm
        result = run(manifest, "--fixtures", fixtures, "--out", output, "--reader", arm)
        assert result.returncode == 0, result.stderr + result.stdout
        report = json.loads((output / "run.json").read_text(encoding="utf-8"))
        assert report["manifest_sha256"] == hashlib.sha256(manifest.read_bytes()).hexdigest()
        assert len(report["engine_source_sha256"]) == 64 and report["distinct_inputs"] == 3
        assert "DND_REGISTERED_OPENING" in report["trial_switches"] and "bind_typed_trades" in report["inventory_switches"]
        cards = [json.loads(line) for line in (output / "traces.jsonl").read_text(encoding="utf-8").splitlines()]
        assert len(cards) == 3 and report["reader"] == arm
        for card, (key, _, line, _, _) in zip(cards, cases):
            detail = json.loads((output / f"{key}.json").read_text(encoding="utf-8"))
            assert detail["source"] == line and "ORACLE ONLY 3982" not in json.dumps(detail["calls"])
            assert detail["wall_seconds"] > 0 and not detail["embeddings"]["available"] and not detail["embeddings"]["calls"]
            assert detail["reopened"] == detail["after"]
            assert card["stages"]["committed"]["status"] == "observed" and card["stages"]["page"]["status"] == "observed"
            assert detail["input_outcome"]["state"] == "complete"
            if key == "road":
                assert detail["reopened"]["location"] == ("watch_tower" if arm == "faithful" else "trading_square")
            elif key == "shelf" and arm == "faithful":
                assert (detail["before"]["coins"], detail["reopened"]["coins"]) == (550, 542)
            elif key == "hinge":
                assert detail["reopened"]["feature"]["ref"] == "feature:watch_tower:gate"
                assert detail["before"]["spot"] == detail["reopened"]["spot"] == detail["before"]["feature"]["ref"]
                assert any(i.get("good") == "flour" for i in detail["before"]["inventory"])
        assert run(manifest, "--fixtures", fixtures, "--out", output).returncode != 0
    blind = json.loads((root / "faithful" / "reader_requests.json").read_text(encoding="utf-8"))
    assert len(blind["requests"]) == 3 and all(set(r) == {"id", "messages", "schema"} for r in blind["requests"])
    assert "ORACLE ONLY" not in json.dumps(blind) and "misleading" not in blind
    answers = {r["id"]: {"actions": [{"kind": "look"}]} for r in blind["requests"]}
    answers_file = root / "answers.json"
    answers_file.write_text(json.dumps({"answers": answers}))
    result = run(manifest, "--fixtures", fixtures, "--out", root / "blind", "--reader", "supplied", "--answers", answers_file)
    assert result.returncode == 0, result.stderr
    supplied = json.loads((root / "blind" / "road.json").read_text(encoding="utf-8"))
    assert supplied["reopened"]["location"] == "trading_square"
    assert [c["reader"] for c in supplied["calls"] if c["primary"]] == ["supplied"]

    manifest.write_text(json.dumps({"version": 1, "cases": [json.loads(manifest.read_text())["cases"][0]]}))
    fixtures.write_text(json.dumps({"version": 1, "cases": {"road": json.loads(fixtures.read_text())["cases"]["road"]}}))
    recorded = json.loads((root / "faithful" / "road.json").read_text(encoding="utf-8"))["calls"]
    replies = {r["title"]: r["reply"] for r in recorded}
    with closing(FakeLlama()) as endpoint:
        def serve(path, body, index):
            grammar = body.get("grammar", "").splitlines()
            title = grammar[0].split()[2] if grammar else "Narration"
            return {"content": replies[title]}
        endpoint.script = serve
        for arm in ("live", "live-turn"):
            result = run(manifest, "--fixtures", fixtures, "--out", root / arm, "--reader", arm, "--endpoint", endpoint.url)
            assert result.returncode == 0, result.stderr
            row = json.loads((root / arm / "road.json").read_text(encoding="utf-8"))
            assert row["after"]["location"] == "watch_tower" and not row["call_failures"]
            assert next(c for c in row["calls"] if c["title"] == "Narration")["reader"] == (
                "controlled" if arm == "live" else "live-turn")
        assert len(endpoint.chats()) == 1 + len(recorded)
    missing = root / "missing-endpoint"
    result = run(manifest, "--fixtures", fixtures, "--out", root / "unavailable", "--reader", "live", "--attach-dir", missing)
    assert result.returncode != 0 and "attach" in result.stderr.lower() and not missing.exists()
    request = "I need two sacks of flour, please."
    measured = {"id": "preference", "player": request, "domain": "commerce", "expected": "quote the buyer"}
    another = dict(measured, id="repeat")
    manifest.write_text(json.dumps({"version": 1, "cases": [measured, another]}))
    projection = {"authorized": True, "question": "", "order": request, "lot": "two sacks of flour", "restrictions": [],
                  "clauses": [{"source": request, "role": "purchase", "timing": "now", "outcome": "ownership",
                               "lot_words": "two sacks of flour"}]}
    counter = {"scene": dict(area, coins=550, partner_ware="flour"), "faithful": [{"kind": "buy", "ware": "flour"}],
               "responses": {"PurchaseDeclaration": projection},
               "followup_after_reopen": {"when_page_contains": "16 copper", "player": "Yes."}}
    skip = dict(counter, followup_after_reopen={"when_page_contains": "an unrelated sign", "player": "Yes."})
    fixtures.write_text(json.dumps({"version": 1, "cases": {"preference": counter, "repeat": skip}}))
    result = run(manifest, "--fixtures", fixtures, "--out", root / "followup", "--purchase-authority", "on")
    assert result.returncode == 0, result.stderr
    chain = json.loads((root / "followup" / "preference.json").read_text(encoding="utf-8"))
    follow = chain["followup"]
    assert follow["visible_matches"] and follow["status"] == "played" and not follow["counts_as_independent_case"]
    assert chain["reopened"]["coins"] == follow["before"]["coins"] == 550
    assert follow["input_outcome"]["state"] == "complete" and follow["after"]["coins"] == follow["reopened"]["coins"] == 534
    assert json.loads((root / "followup" / "repeat.json").read_text(encoding="utf-8"))["followup"]["status"] == "condition_not_shown"
    assert json.loads((root / "followup" / "run.json").read_text(encoding="utf-8"))["distinct_inputs"] == 1
    print("PASS immutable source, separate oracle, both controlled readers, real travel, goods, feature and reopened record")
