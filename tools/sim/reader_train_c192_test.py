"""(c192) A reader adapter learns reviewed answers after the actual direct-answer prefix."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import reader_train as train
from tools.reader_eval import review_prompt
from llm.outcome_reader import contract


class Tokenizer:
    def __init__(self, turn_end):
        self.turn_end = turn_end
        self.eos_token_id = 999
        self.all_special_ids = [999, 700, 701, 702]

    def apply_chat_template(self, messages, *, tokenize, add_generation_prompt, enable_thinking):
        assert [m["role"] for m in messages] == ["system", "user"]
        assert tokenize is False and add_generation_prompt and enable_thinking is False
        return "<closed-thought>"

    def encode(self, text, *, add_special_tokens):
        assert add_special_tokens is False
        if text == "<closed-thought>":
            return [700, 701]
        if text == self.turn_end:
            return [702]
        return [ord(c) for c in text]

    def get_vocab(self):
        return {self.turn_end: 702}

    def decode(self, ids, **kwargs):
        return "".join(map(chr, ids))

    def save_pretrained(self, path):
        Path(path).mkdir()
        (Path(path)/"tokenizer.json").write_text("{}", encoding="utf8")


request = [{"role": "system", "content": "Read the request."},
           {"role": "user", "content": "Offer the porter my kettle."}]
kept = dict(id="kettle", family="loans", split="train", reviewed_by="reader", messages=request,
            expected={"deeds": [{"words":request[1]["content"], "effect":"other", "timing":"now",
                                 "who":"self", "target":"", "listener":"", "amount":0, "condition":"", "price_words":""}]})
held = dict(id="lantern", family="test-family", split="test", reviewed_by="reader", messages=request,
            expected={"never-touch": object()})


def rejected(fn, exc, text):
    try:
        fn()
    except exc as e:
        assert text in str(e), (text, e)
    else:
        raise AssertionError("expected rejection: " + text)


for family, end in (("granite", "<|im_end|>"), ("gemma", "<turn|>")):
    tok = Tokenizer(end)
    prompt = train.prompt_ids(tok, request)
    dataset, info = train.prepare([kept, held], tok, family, max_length=512)
    assert len(dataset) == 1 and [r["id"] for r in info] == ["kettle"]
    expected_fingerprint = hashlib.sha256(review_prompt(kept).encode("utf8")).hexdigest()
    assert info[0]["prompt_sha256"] == expected_fingerprint
    row = dataset[0]
    answer = tok.encode(json.dumps(kept["expected"], separators=(",", ":")), add_special_tokens=False)
    assert row["input_ids"] == prompt + answer + [702]
    assert row["labels"] == [-100] * len(prompt) + answer + [702]
    # The final prompt logit predicts the first JSON token after causal loss shifts labels.
    assert row["labels"][1:][len(prompt)-1] == answer[0]
    assert row["labels"].count(702) == 1 and tok.eos_token_id not in row["labels"]
    assert train.prepare([kept], tok, family, len(row["labels"]))[0] == dataset
    rejected(lambda: train.prepare([kept], tok, family, len(row["labels"])-1), ValueError, "kettle")
    rejected(lambda: train.prepare([held], tok, family, 128), ValueError, "train")
    rejected(lambda: train.prepare([kept], Tokenizer("<wrong>"), family, 128), ValueError, end)

def with_scene(case, schema, name, place="Inn"):
    prompt = {"scene":{"options":{}, "here":place}, "player":request[1]["content"]}
    if schema is not None:
        prompt["response_schema"] = schema
    return dict(case, id=name, family=name, messages=[case["messages"][0], {"role":"user","content":json.dumps(prompt)}])

one = with_scene(kept, None, "one")
two = with_scene(kept, contract({}).model_json_schema(), "two")
three = with_scene(kept, None, "three", place="Wharf")
hashes = [train.prepare([item], tok, "gemma", 512)[1][0]["prompt_sha256"] for item in (one, two, three)]
assert hashes[0] == hashes[1] and hashes[0] != hashes[2]

with tempfile.TemporaryDirectory() as td:
    dest = Path(td) / "adapter"
    dest.mkdir()
    marker = dest / "model.safetensors"
    marker.write_bytes(b"keep")
    with patch.object(train, "load_cases", side_effect=AssertionError("existing artifact must be rejected first")):
        rejected(lambda: train.main(["--cases", str(Path(td)/"unused"), "--out", str(dest),
                                      "--model", "x", "--family", "granite", "--dry-run"]), FileExistsError, "exist")
    assert marker.read_bytes() == b"keep"

    base = Path(td)/"tiny-base"
    base.mkdir()
    (base/"config.json").write_text('{"model_type":"granite"}', encoding="utf8")
    parts = base/"shards"
    parts.mkdir()
    shard = parts/"part.safetensors"
    shard.write_bytes(b"first")
    index = base/"model.safetensors.index.json"
    index.write_text(json.dumps({"weight_map": {"embedding.weight":"shards/part.safetensors"}}), encoding="utf8")
    templates = base/"additional_chat_templates"
    templates.mkdir()
    template = templates/"reader.jinja"
    template.write_text("template", encoding="utf8")
    first_revision = train.local_revision(base)
    shard.write_bytes(b"another")
    second_revision = train.local_revision(base)
    template.write_text("revised template", encoding="utf8")
    assert len({first_revision, second_revision, train.local_revision(base)}) == 3
    index.write_text(json.dumps({"weight_map": {"embedding.weight":"../outside.safetensors"}}), encoding="utf8")
    rejected(lambda: train.local_revision(base), ValueError, "outside")
    index.write_text(json.dumps({"weight_map": {"embedding.weight":"shards/part.safetensors"}}), encoding="utf8")
    unused = Path(td)/"cases.json"
    config = SimpleNamespace(model_type="granite", get_text_config=lambda: SimpleNamespace(vocab_size=1024))
    fake = SimpleNamespace(AutoConfig=SimpleNamespace(from_pretrained=lambda *a, **k: config),
                           AutoTokenizer=SimpleNamespace(from_pretrained=lambda *a, **k: Tokenizer("<|im_end|>")))
    def dry(out, extra=()):
        return train.main(["--cases", str(unused), "--model", str(base), "--out", str(out),
                           "--family", "granite", "--dry-run", *extra])

    out = Path(td)/"checked"
    with patch.object(train, "load_cases", return_value=[kept, held]), patch.dict(sys.modules, {"transformers": fake}), \
            patch.object(train, "verify_training_grammar") as grammar_check:
        assert dry(out) == 0
    assert grammar_check.call_args.args[0] == [kept]
    manifest = json.loads((out/"manifest.json").read_text(encoding="utf8"))
    assert manifest["status"] == "dry-run" and manifest["adapter_path"] is None
    assert manifest["revision"] == train.local_revision(base) and manifest["model"] == str(base.resolve())
    assert manifest["settings_sha256"] == train.digest(manifest["settings"])
    assert manifest["tokenizer_files"]["tokenizer.json"] == train.file_hash(out/"tokenizer"/"tokenizer.json")
    assert manifest["train_data_sha256"] == train.digest(manifest["train_cases"])
    assert [(c["id"], c["family"]) for c in manifest["train_cases"]] == [("kettle", "loans")]
    assert all(secret not in str(manifest) for secret in ("lantern", "never-touch", "test-family"))
    failed = Path(td)/"failed"
    with patch.object(train, "load_cases", return_value=[held]):
        rejected(lambda: dry(failed), ValueError, "train")
    assert json.loads((failed/"manifest.json").read_text(encoding="utf8"))["status"] == "failed"
    assert not (failed/"adapter").exists()
print("reader_train_c192 ok")
