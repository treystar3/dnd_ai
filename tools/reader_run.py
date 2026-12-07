"""Generate held-out OutcomeReading predictions or import them from a captured scratch turn."""
import argparse
import hashlib
import json
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@dataclass(frozen=True)
class GeneratedAnswer:
    text: str
    finish: str
    output_tokens: int
    runtime_grammar_sha256: str | None


def generated_rows(cases, split, predict, provenance):
    for case in cases:
        if case["split"] != split:
            continue
        reply = predict(case["messages"])  # (c192) Only the actual reader request reaches the model.
        raw = reply.text if isinstance(reply, GeneratedAnswer) else reply
        row = {**prediction(case["id"], raw, provenance), **request_identity(case)}
        if isinstance(reply, GeneratedAnswer):
            row["finish"] = reply.finish
            row["output_tokens_including_stop"] = reply.output_tokens
            if reply.runtime_grammar_sha256 is not None:
                row["runtime_grammar_sha256"] = reply.runtime_grammar_sha256
            if reply.finish != "stop":
                # (c193) A complete-looking JSON object can still be a cut-off game response.
                row["error"] = f"generation ended without its turn terminator ({reply.finish})"
        yield row


def request_identity(case):
    from tools.reader_eval import messages_sha256, prompt_sha256
    return {"messages_sha256": messages_sha256(case), "prompt_sha256": prompt_sha256(case)}


def prediction(case_id, raw, provenance):
    from tools.reader_eval import parse_json
    if raw is None:
        return {"id": case_id, "reading": None, "provenance": provenance}
    try:
        value = parse_json(raw) if isinstance(raw, str) else None
    except ValueError:
        value = None
    return {"id": case_id, "reading": value if isinstance(value, dict) else None,
            "raw": raw, "provenance": provenance}


def captured_rows(cases, split, directory):
    for case in cases:
        if case["split"] != split:
            continue
        key = case["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", key):
            raise ValueError(f"case ID {key!r} cannot name a capture")
        path = directory / (key + ".json")
        identity = request_identity(case)
        provenance = {"kind": "recorded_game", "file": str(path), "adapter_sha256": None,
                      "reader_application": "unmeasured"}
        if not path.exists():
            yield {**prediction(key, None, {**provenance, "missing": "capture"}), **identity}
            continue
        record = json.loads(path.read_text(encoding="utf-8-sig"))
        content = case["messages"][-1]["content"]
        player = json.loads(content)["player"] if content.lstrip().startswith("{") else content
        if record.get("id") != key or record.get("source") != player:
            raise ValueError(f"{key}: captured player input or ID differs from reviewed input")
        actors = {value for value in ((record.get("input_outcome") or {}).get("character_id"),
                                     (record.get("before") or {}).get("actor")) if value}
        if len(actors) > 1 or (case.get("acting_id") and case["acting_id"] not in actors):
            raise ValueError(f"{key}: the capture does not establish the reviewed acting character")
        provenance["acting_id"] = next(iter(actors), None)
        primary = [c for c in record["calls"] if c.get("phase") == "turn" and c.get("primary")]
        calls = [c for c in primary if c.get("title") == "OutcomeReading" and c.get("task") == "interpret_action"]
        if len(calls) > 1:
            raise ValueError(f"{key}: ambiguous capture with multiple primary OutcomeReading calls")
        if calls and calls[0].get("messages") != case["messages"]:
            raise ValueError(f"{key}: captured reader prompt differs from reviewed prompt")
        provenance["primary_contracts"] = [c.get("title") for c in primary]
        call = calls[0] if calls else {}
        provenance["source_reader"] = call.get("reader")
        provenance["finish"] = call.get("finish")
        traces = [t for t in record.get("interpretations", []) if t.get("candidate") in ("outcomes", "disclosed")]
        if len(traces) == 1:
            trace = traces[0]
            provenance["application_reason"] = trace.get("reason", "")
            if trace.get("origin") == "ordinary_fallback":
                provenance["reader_application"] = "ordinary_fallback"
            elif (call and not call.get("error") and call.get("finish") == "stop"
                  and trace.get("origin") == trace["candidate"] and trace.get("lowered")):
                provenance["reader_application"] = "applied"
        row = {**prediction(key, call.get("reply"), provenance), **identity}
        if call.get("error"):
            row["error"] = call["error"]
        if isinstance(record.get("terminal"), str):
            row["page"] = record["terminal"]
        else:
            seen = [s["text"] for turn in record.get("turn_log", []) if isinstance(turn, dict)
                    for s in turn.get("shown", []) if isinstance(s, dict) and isinstance(s.get("text"), str)]
            if seen:
                row["page"] = "\n".join(seen)
        for stage in ("after", "reopened"):
            if isinstance(record.get(stage), dict):
                row[stage] = record[stage]
        yield row


def write_rows(path, rows):
    with path.open("x", encoding="utf8") as destination:
        try:
            for row in rows:
                destination.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
        except BaseException:
            destination.close()
            path.unlink(missing_ok=True)
            raise


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def saved_adapter(run, family):
    from tools.reader_train import digest as data_digest
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf8"))
    if manifest.get("status") != "trained" or manifest.get("family") != family:
        raise ValueError("adapter is incomplete or belongs to a different model family")
    # (c193) The held-out check trusts the training identities recorded before optimization.
    training = manifest.get("train_cases")
    if not isinstance(training, list) or not training or data_digest(training) != manifest.get("train_data_sha256"):
        raise ValueError("training data fingerprint mismatch")
    folder = run / "adapter"
    files = manifest["adapter_files"]
    for name in ("adapter_model.safetensors", "adapter_config.json"):
        expected = files.get(name)
        if not expected or digest(folder / name) != expected:
            raise ValueError(f"adapter digest mismatch for {name}")
    return folder, manifest


def check_held_out(cases, split, manifest):
    from tools.reader_eval import normalized, prompt_sha256
    training = manifest["train_cases"]
    if not training or any(not entry.get("prompt_sha256") for entry in training):
        raise ValueError("adapter has no complete training input fingerprints")
    ids = {normalized(entry["id"]) for entry in training}
    families = {normalized(entry["family"]) for entry in training}
    prompts = {entry["prompt_sha256"] for entry in training}
    for case in cases:
        if (case["split"] == split and (normalized(case["id"]) in ids or normalized(case["family"]) in families
                                      or prompt_sha256(case) in prompts)):
            raise ValueError(f"{case['id']}: held-out case overlaps this adapter's training set")


def load_predictor(args, cases, *, with_finish=False):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from tools.reader_train import MODEL_TYPES, local_revision, prompt_ids, stop_token_id

    decoder = {"decoder": "greedy"}
    constrained = getattr(args, "runtime_grammar", False)
    if constrained:
        try:
            from xgrammar.contrib.hf import LogitsProcessor
        except ImportError as error:
            raise ValueError("--runtime-grammar requires xgrammar with Hugging Face support") from error
        from tools.reader_train import compile_reader_grammar, grammar_compiler
        decoder.update(decoder="runtime_grammar", grammar_engine="xgrammar",
                       grammar_engine_version=metadata.version("xgrammar"))

    folder, manifest = saved_adapter(args.adapter, args.family) if args.adapter else (None, {})
    if manifest:
        check_held_out(cases, args.split, manifest)
    source = Path(args.model)
    if source.is_dir():
        revision = local_revision(source)
        if args.revision and args.revision != revision:
            raise ValueError("requested local revision differs from checkpoint files")
        hub_args = {}
    else:
        from huggingface_hub import model_info
        pinned = args.revision or manifest.get("revision") or "main"
        revision = model_info(args.model, revision=pinned).sha
        hub_args = {"revision": revision}
    if manifest and manifest.get("revision") != revision:
        raise ValueError("adapter and evaluation base checkpoints differ")
    if manifest and not source.is_dir() and manifest.get("model") != args.model:
        raise ValueError("adapter and evaluation Hub model IDs differ")
    from transformers import AutoConfig
    if AutoConfig.from_pretrained(args.model, **hub_args).model_type not in MODEL_TYPES[args.family]:
        raise ValueError("evaluation model architecture differs from selected family")
    tokenizer = AutoTokenizer.from_pretrained(args.model, **hub_args)
    if args.device == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA was requested but is unavailable")
    cuda = args.device == "cuda"
    dtype = (torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16) if cuda else torch.float32
    config = {"dtype": dtype}
    if args.load_4bit:
        from transformers import BitsAndBytesConfig
        config.update(device_map={"": 0}, quantization_config=BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=dtype))
    model = AutoModelForCausalLM.from_pretrained(args.model, **hub_args, **config)
    if not args.load_4bit:
        model.to(args.device)
    if folder:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, str(folder))
    model.eval()
    stop = stop_token_id(tokenizer, args.family)
    if constrained:
        compiler = grammar_compiler(tokenizer, stop, vocab_size=model.get_output_embeddings().weight.shape[0])

    @torch.inference_mode()
    def predict(messages):
        ids = torch.tensor([prompt_ids(tokenizer, messages)], device=args.device)
        grammar_hash = None
        options = {}
        if constrained:
            compiled, grammar_hash = compile_reader_grammar(compiler, messages)
            # (c193) The matcher advances with generated tokens and belongs to exactly one request.
            options["logits_processor"] = [LogitsProcessor(compiled)]
        output = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids),
                                max_new_tokens=args.max_new_tokens, do_sample=False,
                                eos_token_id=stop, pad_token_id=stop, **options)
        tail = output[0, ids.shape[1]:].tolist()
        count = len(tail)
        if tail and tail[-1] == stop:
            tail.pop()
            finish = "stop"
        elif count == args.max_new_tokens:
            finish = "length"
        else:
            finish = "incomplete"
        raw = tokenizer.decode(tail, skip_special_tokens=False, clean_up_tokenization_spaces=False)
        return GeneratedAnswer(raw, finish, count, grammar_hash) if with_finish else raw

    provenance = {"kind": "hf_generation", "contract": "OutcomeReading", "model": args.model,
                  "revision": revision, "family": args.family, "device": args.device,
                  "base_precision": "nf4" if args.load_4bit else str(config["dtype"]),
                  "max_new_tokens": args.max_new_tokens, **decoder,
                  "adapter_sha256": digest(folder / "adapter_model.safetensors") if folder else None,
                  "adapter_config_sha256": digest(folder / "adapter_config.json") if folder else None}
    return predict, provenance


def main(argv=None):
    from llm.outcome_reader import MAX_OUTPUT_TOKENS
    from tools.reader_eval import load_cases

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="new JSONL predictions file")
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--captures", type=Path, help="folder of saved tools/action_inference.py turn details")
    mode.add_argument("--model", help="Hugging Face model ID or local checkpoint")
    parser.add_argument("--family", choices=("granite", "gemma"))
    parser.add_argument("--revision", help="base Hub revision or expected local checkpoint digest")
    parser.add_argument("--adapter", type=Path, help="completed reader_train.py run directory")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--load-4bit", action="store_true")
    parser.add_argument("--runtime-grammar", action="store_true",
                        help="constrain HF generation to the game grammar for each acting character's scene")
    parser.add_argument("--max-new-tokens", type=int, help="defaults to the game ceiling with --runtime-grammar, else 768")
    args = parser.parse_args(argv)
    if args.max_new_tokens is None:
        args.max_new_tokens = MAX_OUTPUT_TOKENS if args.runtime_grammar else 768
    if args.model and not args.family:
        parser.error("--model requires --family")
    if args.captures and (args.adapter or args.family or args.revision or args.load_4bit or args.runtime_grammar):
        parser.error("captured game evidence cannot be assigned a model, adapter or decoder after the fact")
    if args.max_new_tokens < 1 or (args.load_4bit and args.device != "cuda"):
        parser.error("check --max-new-tokens and select --device cuda for --load-4bit")
    cases = load_cases(args.cases)
    if not any(c["split"] == args.split for c in cases):
        parser.error(f"no cases in {args.split} split")
    if args.captures:
        rows = captured_rows(cases, args.split, args.captures)
    else:
        if args.out.exists():
            raise FileExistsError(args.out)
        predict, provenance = load_predictor(args, cases, with_finish=True)
        rows = generated_rows(cases, args.split, predict, provenance)
    write_rows(args.out, rows)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
