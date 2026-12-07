"""Reader predictions carry their origin and cannot see the reviewed outcome."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reader_run

source = "I ask Iri to mend my cloak."
messages = [{"role": "system", "content": "Read the request."},
            {"role": "user", "content": json.dumps({"scene": {}, "player": source})}]
reading = {"deeds": [{"words": source, "effect": "service", "timing": "now", "who": "listener",
                      "target": "", "listener": "", "amount": 0, "condition": "", "price_words": ""}]}
case = {"id": "cloak", "family": "mending", "split": "test", "messages": messages,
        "expected": reading, "reviewed_by": "bench reader", "note": "sealed judgement"}
seen = []

def predict(request):
    seen.append(request)
    return json.dumps(reading)

result = list(reader_run.generated_rows([case, dict(case, id="training", split="train")], "test", predict, {"kind": "control"}))
assert seen == [messages] and result[0]["reading"] == reading and len(result) == 1
assert result[0]["provenance"]["kind"] == "control" and "after" not in result[0]
assert result[0]["prompt_sha256"] and result[0]["messages_sha256"]
for conflict in ({"id":"cloak","family":"other","prompt_sha256":"different"},
                 {"id":"other","family":"Mending","prompt_sha256":"different"},
                 {"id":"other","family":"other","prompt_sha256":result[0]["prompt_sha256"]}):
    try:
        reader_run.check_held_out([case], "test", {"train_cases":[conflict]})
    except ValueError:
        pass
    else:
        raise AssertionError("a separately supplied training manifest leaked into evaluation")
bad = list(reader_run.generated_rows([case], "test", lambda _: "I cannot tell", {}))[0]
assert bad["reading"] is None and "I cannot tell" in bad["raw"]
ambiguous = reader_run.prediction("cloak", '{"deeds":["bad"],"deeds":[]}', {})
assert ambiguous["reading"] is None

with TemporaryDirectory() as scratch:
    root = Path(scratch)
    call = {"phase": "turn", "primary": True, "title": "OutcomeReading", "messages": messages,
            "task": "interpret_action", "reply": json.dumps(reading)}
    record = {"id": "cloak", "source": source, "after": {"coins": 5}, "reopened": {"coins": 5},
              "interpretations": [{"candidate": "outcomes", "origin": "ordinary_fallback", "reason": "no owned reference"}],
              "calls": [dict(call, title="ActionPlan", reply='{"actions":[]}'), call]}
    path = root / "cloak.json"
    path.write_text(json.dumps(record), encoding="utf8")
    row = list(reader_run.captured_rows([case], "test", root))[0]
    assert row["reading"] == reading and row["after"] == row["reopened"] == {"coins": 5}
    assert row["provenance"]["adapter_sha256"] is None
    assert row["provenance"]["reader_application"] == "ordinary_fallback"
    record["before"] = {"actor":"character-2"}
    record["input_outcome"] = {"character_id":"character-2"}
    path.write_text(json.dumps(record), encoding="utf8")
    good_actor = list(reader_run.captured_rows([dict(case, acting_id="character-2")], "test", root))[0]
    assert good_actor["provenance"]["acting_id"] == "character-2"
    try:
        list(reader_run.captured_rows([dict(case, acting_id="character-1")], "test", root))
    except ValueError:
        pass
    else:
        raise AssertionError("another actor with the same words and visible scene received credit")
    record["calls"] = [dict(call, title="ActionPlan")]
    record["terminal"] = "The parcel stays here."
    path.write_text(json.dumps(record), encoding="utf8")
    row = list(reader_run.captured_rows([case], "test", root))[0]
    assert row["reading"] is None and "raw" not in row and "after" in row and row["page"] == record["terminal"]
    record["calls"] = [dict(call, reply=None, error="context exhausted")]
    path.write_text(json.dumps(record), encoding="utf8")
    assert list(reader_run.captured_rows([case], "test", root))[0]["error"] == "context exhausted"
    record["calls"] = [dict(call, messages=[messages[0], {"role":"user","content":"another actor"}])]
    path.write_text(json.dumps(record), encoding="utf8")
    try:
        list(reader_run.captured_rows([case], "test", root))
    except ValueError:
        pass
    else:
        raise AssertionError("unrelated scene credited to this reading")
    for invalid_id in ("../elsewhere", "D:/elsewhere"):
        try:
            list(reader_run.captured_rows([dict(case, id=invalid_id)], "test", root))
        except ValueError:
            pass
        else:
            raise AssertionError("untrusted case id escaped the capture directory")
    old = root / "result.jsonl"
    old.write_text("keep", encoding="utf8")
    try:
        reader_run.write_rows(old, result)
    except FileExistsError:
        pass
    else:
        raise AssertionError("overwrote a previous evaluation")
    assert old.read_text(encoding="utf8") == "keep"
print("ok   recognition runner isolates labels, preserves failures and verifies capture identity")
