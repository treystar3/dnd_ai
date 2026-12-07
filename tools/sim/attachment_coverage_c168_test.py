"""(c168) A broken native attachment retains all planned page readings as unassessed."""
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from llm import runtime
from llm.errors import Failure


with TemporaryDirectory() as tmp:
    scratch = Path(tmp)
    spec = scratch / "server.json"
    deep = 2 * sys.getrecursionlimit()
    spec.write_text("[" * deep + "]" * deep, encoding="utf-8")
    try:
        runtime.attach(scratch)
    except Failure as exc:
        assert exc.kind == "unreachable"
    else:
        raise AssertionError("nested invalid descriptor")
    for data in ({}, [], {"port": "bad"}, {"port": 70000}, {"port": True}, {"port": 7.5},
                 {"port": 8080, "embed_port": "bad"}, {"port": 8080, "slot_of": ["malformed"]}):
        spec.write_text(json.dumps(data), encoding="utf-8")
        try:
            with patch("llm.llama.LlamaServer", side_effect=AssertionError("constructed from invalid descriptor")):
                runtime.attach(scratch)
        except Failure as exc:
            assert exc.kind == "unreachable"
        else:
            raise AssertionError(data)
    for data in ({"port": "8080"}, {"port": 8080, "embed_port": None, "key": None},
                 {"port": 8080, "embed_port": 8081, "slot_of": {"interpret_action": 0}, "other_slot": 1}):
        spec.write_text(json.dumps(data), encoding="utf-8")
        source = runtime.attach(scratch)
        assert source.chat_server.port == 8080 and bool(source.embed_server) == bool(data.get("embed_port"))
        source.close()
    spec.write_text('{"key":"private-test-material"}', encoding="utf-8")
    cards = scratch / "cards.jsonl"
    output = scratch / "results.jsonl"
    rows = [{"id": who, "actor_id": who, "recipient_id": who, "facts": {"item": "The hat stayed put."},
             "page": "The hat stayed put."} for who in ("potter", "tailor")]
    cards.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    env = dict(os.environ, PYTHONUTF8="1", MERAVIA_SAVES=str(scratch / "campaigns"), MERAVIA_LOGS=str(scratch / "audit"))
    res = subprocess.run([sys.executable, str(ROOT / "tools/page_helper.py"), str(cards), "--out", str(output),
                          "--run-dir", str(scratch), "--bound-citations"], capture_output=True, text=True, env=env)
    assert res.returncode != 0 and "2 unassessed" in res.stderr and "Traceback" not in res.stderr, res.stderr
    reports = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
    assert [(r["id"], r["status"], r["citation_mode"]) for r in reports] == [
        (row["id"], "unassessed", "bound") for row in rows]
    assert "private-test-material" not in res.stderr + output.read_text(encoding="utf-8")
print("PASS: damaged descriptors retain coverage, and earlier valid descriptors still attach")
