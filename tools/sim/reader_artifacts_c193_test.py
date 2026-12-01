"""(c193) A held-out score requires intact training identities and a completed generation."""
import json
import io
import sys
import tempfile
from contextlib import redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import reader_eval, reader_run, reader_train


def case(name, words):
    deed = dict(words=words, effect="wait", who="self", timing="now", target="", listener="",
                amount=0, condition="", price_words="")
    return dict(id=name, split="dev", family=name, reviewed_by="independent",
                messages=[dict(role="system", content="Read the declaration."), dict(role="user", content=words)],
                expected={"deeds": [deed]})


def rejected(func, word):
    try:
        func()
    except ValueError as error:
        assert word in str(error), error
    else:
        raise AssertionError("expected rejection for " + word)


cases = [case("fountain", "I wait by the fountain."), case("bell", "I wait for the bell.")]
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    run = root / "run"
    adapter = run / "adapter"
    adapter.mkdir(parents=True)
    for name in ("adapter_model.safetensors", "adapter_config.json"):
        (adapter / name).write_bytes(b"fixture")
    training = [dict(id=c["id"], family=c["family"], prompt_sha256=reader_eval.prompt_sha256(c)) for c in cases]
    manifest = dict(version=1, status="trained", family="granite", train_cases=training,
                    train_data_sha256=reader_train.digest(training),
                    adapter_files={f.name: reader_train.file_hash(f) for f in adapter.iterdir()})
    path = run / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf8")
    _, good = reader_run.saved_adapter(run, "granite")
    rejected(lambda: reader_run.check_held_out(cases[:1], "dev", good), "overlap")
    path.write_text(json.dumps(dict(manifest, train_cases=training[1:])), encoding="utf8")
    rejected(lambda: reader_run.saved_adapter(run, "granite"), "fingerprint")

    base = root / "base"
    base.mkdir()
    (base / "config.json").write_text("{}", encoding="utf8")
    bank, output = root / "bank.json", root / "predictions.jsonl"
    bank.write_text(json.dumps(dict(version=1, contract="OutcomeReading", cases=cases)), encoding="utf8")
    stop = 99
    raw = [json.dumps(c["expected"]) for c in cases]
    tokenizer = MagicMock()
    tokenizer.apply_chat_template.return_value = "prefix"
    tokenizer.get_vocab.return_value = {"<|im_end|>": stop}
    tokenizer.all_special_ids = [stop]
    tokenizer.encode.side_effect = lambda text, **_: [stop] if text == "<|im_end|>" else [2, 3]
    tokenizer.decode.side_effect = lambda ids, **_: {(10,): raw[0], (11, 12): raw[1]}[tuple(ids)]
    torch = MagicMock()
    torch.tensor.return_value.shape = (1, 2)
    torch.inference_mode.return_value = lambda f: f
    model = MagicMock()
    model.generate.return_value.__getitem__.return_value.tolist.side_effect = [[10, stop], [11, 12]]
    transformers = SimpleNamespace(AutoConfig=MagicMock(), AutoTokenizer=MagicMock(), AutoModelForCausalLM=MagicMock())
    transformers.AutoConfig.from_pretrained.return_value.model_type = "granite"
    transformers.AutoTokenizer.from_pretrained.return_value = tokenizer
    transformers.AutoModelForCausalLM.from_pretrained.return_value = model
    with patch.dict(sys.modules, {"torch": torch, "transformers": transformers}):
        reader_run.main(["--cases", str(bank), "--out", str(output), "--split", "dev", "--device", "cpu",
                         "--model", str(base), "--family", "granite", "--max-new-tokens", "2"])
    rows = [json.loads(line) for line in output.read_text(encoding="utf8").splitlines()]
    assert [row["raw"] for row in rows] == raw
    assert [r["finish"] for r in rows] == ["stop", "length"]
    assert [r["output_tokens_including_stop"] for r in rows] == [2, 2]
    assert rows[0]["provenance"] == rows[1]["provenance"]
    assert all(r["messages_sha256"] == reader_eval.messages_sha256(c) for r, c in zip(rows, cases))
    score = reader_eval.evaluate(cases, rows, split="dev")
    assert [c["reading"] for c in score["cases"]] == ["passed", "generation_error"]
    assert score["deeds"]["correct"] == 1 and score["combined"]["failed"] == 1

    model.generate.reset_mock()
    model.generate.return_value.__getitem__.return_value.tolist.side_effect = [[10, stop], [11, 12]]
    model.get_output_embeddings.return_value.weight.shape = (128, 4)
    processor = MagicMock(side_effect=lambda grammar: object())
    compilers = MagicMock()
    grammars = MagicMock(side_effect=[("first grammar", "a" * 64), ("second grammar", "b" * 64)])
    grammar_out = root / "constrained.jsonl"
    with (patch.dict(sys.modules, {"torch": torch, "transformers": transformers,
                                   "xgrammar.contrib.hf": SimpleNamespace(LogitsProcessor=processor)}),
          patch("importlib.metadata.version", return_value="test-version"),
          patch.object(reader_train, "grammar_compiler", compilers, create=True),
          patch.object(reader_train, "compile_reader_grammar", grammars, create=True)):
        reader_run.main(["--cases", str(bank), "--out", str(grammar_out), "--split", "dev", "--device", "cpu",
                         "--model", str(base), "--family", "granite", "--max-new-tokens", "2", "--runtime-grammar"])
    constrained = [json.loads(line) for line in grammar_out.read_text(encoding="utf8").splitlines()]
    compilers.assert_called_once_with(tokenizer, stop, vocab_size=128)
    assert [call.args for call in grammars.call_args_list] == [(compilers.return_value, c["messages"]) for c in cases]
    assert [call.args for call in processor.call_args_list] == [("first grammar",), ("second grammar",)]
    constraints = [call.kwargs["logits_processor"][0] for call in model.generate.call_args_list]
    assert len(constraints) == 2 and constraints[0] is not constraints[1]
    assert [row["runtime_grammar_sha256"] for row in constrained] == ["a" * 64, "b" * 64]
    assert constrained[0]["provenance"] == constrained[1]["provenance"]
    assert constrained[0]["provenance"]["grammar_engine_version"] == "test-version"
    assert constrained[0]["provenance"]["decoder"] != rows[0]["provenance"]["decoder"]
    assert "runtime_grammar_sha256" not in rows[0]
    assert reader_eval.evaluate(cases, constrained, split="dev")["reading"] == score["reading"]

    for flags, ceiling in (([], 768), (["--runtime-grammar"], 1800)):
        dest = root / f"default-{ceiling}.jsonl"
        with patch.object(reader_run, "load_predictor", return_value=(lambda _: None, {})) as load:
            reader_run.main(["--cases", str(bank), "--out", str(dest), "--model", str(base),
                             "--family", "granite", "--split", "dev", *flags])
            assert load.call_args.args[0].max_new_tokens == ceiling

    training = [{"id": "training", "family": "separate", "prompt_sha256": "0" * 64}]
    manifest.update(train_cases=training, train_data_sha256=reader_train.digest(training),
                    revision=reader_train.local_revision(base))
    args = SimpleNamespace(model=str(base), family="granite", adapter=run, split="dev", device="cpu",
                           load_4bit=False, revision=None, max_new_tokens=2)
    peft = SimpleNamespace(PeftModel=MagicMock())
    peft.PeftModel.from_pretrained.return_value = model
    identities = []
    for alpha in (8, 16):
        config = adapter / "adapter_config.json"
        config.write_text(json.dumps({"lora_alpha": alpha}), encoding="utf8")
        manifest["adapter_files"][config.name] = reader_run.digest(config)
        path.write_text(json.dumps(manifest), encoding="utf8")
        with patch.dict(sys.modules, {"torch": torch, "transformers": transformers, "peft": peft}):
            _, identity = reader_run.load_predictor(args, cases)
        assert identity["adapter_config_sha256"] == reader_run.digest(config)
        identities.append(identity)
    assert identities[0]["adapter_sha256"] == identities[1]["adapter_sha256"]
    mixed = [dict(row, provenance=identity) for row, identity in zip(rows, identities)]
    rejected(lambda: reader_eval.evaluate(cases, mixed, split="dev"), "mixed HF")

    err = io.StringIO()
    with redirect_stderr(err):
        try:
            reader_run.main(["--cases", str(bank), "--out", str(root/"capture.jsonl"),
                             "--captures", str(root), "--runtime-grammar"])
        except SystemExit as stopped:
            assert stopped.code == 2 and "capture" in err.getvalue()
        else:
            raise AssertionError("a saved game capture was relabeled as grammar-constrained HF")
print("reader_artifacts_c193 ok")
