"""(c168) A tool that attaches to the running game refuses a damaged run file, and still reads a sound one."""
import json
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
    for data in ({}, [], {"key": "private-test-material"}, {"port": "bad"}, {"port": 70000}, {"port": True}, {"port": 7.5},
                 {"port": 8080, "embed_port": "bad"}, {"port": 8080, "slot_of": ["malformed"]}):
        spec.write_text(json.dumps(data), encoding="utf-8")
        try:
            with patch("llm.llama.LlamaServer", side_effect=AssertionError("constructed from invalid descriptor")):
                runtime.attach(scratch)
        except Failure as exc:
            assert exc.kind == "unreachable" and "private-test-material" not in str(exc)
        else:
            raise AssertionError(data)
    for data in ({"port": "8080"}, {"port": 8080, "embed_port": None, "key": None},
                 {"port": 8080, "embed_port": 8081, "slot_of": {"interpret_action": 0}, "other_slot": 1}):
        spec.write_text(json.dumps(data), encoding="utf-8")
        source = runtime.attach(scratch)
        assert source.chat_server.port == 8080 and bool(source.embed_server) == bool(data.get("embed_port"))
        source.close()
print("PASS: a damaged run file is refused without showing its key, and a sound one still attaches")
