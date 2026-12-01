"""Train an offline Meravia action-reader adapter from independently reviewed examples.

python tools/reader_train.py --cases cases.json --out scratch/new-run --family granite --model ibm-granite/granite-4.2-3b --device cuda --load-4bit
Install xgrammar in the training environment. --dry-run checks the real tokenizer and game grammar before loading weights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TURN_END = {"granite": "<|im_end|>", "gemma": "<turn|>"}
MODEL_TYPES = {"granite": {"granite"}, "gemma": {"gemma4_unified", "gemma4_unified_text"}}


def load_cases(path):
    from tools.reader_eval import load_cases as reviewed_cases
    return reviewed_cases(path)


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("utf8")).hexdigest()


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def local_revision(path: Path) -> str:
    path = Path(path).resolve()
    if not (path/"config.json").is_file():
        raise ValueError(f"local checkpoint has no config.json: {path}")
    extensions = {".json", ".safetensors", ".bin", ".model", ".jinja", ".txt", ".tiktoken"}
    files = {item for item in path.rglob("*") if item.suffix in extensions and item.is_file()}
    for index in sorted(files):
        if not index.name.endswith((".safetensors.index.json", ".bin.index.json")):
            continue
        mapping = json.loads(index.read_text(encoding="utf8")).get("weight_map")
        if not isinstance(mapping, dict) or not mapping or not all(isinstance(v, str) and v for v in mapping.values()):
            raise ValueError(f"invalid weight map in {index}")
        for name in set(mapping.values()):
            # (c192) Hash indexed shards by their local names, including normal Hub cache file links.
            shard = Path(os.path.abspath(index.parent/name))
            if Path(name).is_absolute() or not shard.is_relative_to(path):
                raise ValueError(f"shard outside local checkpoint: {name}")
            if not shard.is_file():
                raise ValueError(f"missing indexed shard: {name}")
            files.add(shard)
    return digest({f.relative_to(path).as_posix(): file_hash(f) for f in sorted(files)})


def prompt_ids(tokenizer, messages) -> list[int]:
    # (c192) Use the generation prefix used in play, including its closed thinking channel.
    rendered = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    ids = tokenizer.encode(rendered, add_special_tokens=False)
    if not ids:
        raise ValueError("empty reader generation prefix")
    return ids


def stop_token_id(tokenizer, family: str) -> int:
    end = TURN_END[family]
    token_id = tokenizer.get_vocab().get(end)
    if (token_id not in tokenizer.all_special_ids or
            tokenizer.encode(end, add_special_tokens=False) != [token_id]):
        raise ValueError(f"tokenizer does not have the single special turn terminator {end}")
    return token_id


def prepare(cases, tokenizer, family: str, max_length: int):
    from llm.outcome_reader import MAX_OUTPUT_TOKENS
    from tools.reader_eval import prompt_sha256, reading_of

    selected = [case for case in cases if case["split"] == "train"]
    if not selected:
        raise ValueError("no reviewed cases in the train split")
    stop = stop_token_id(tokenizer, family)
    rows, descriptions = [], []
    special_ids = set(tokenizer.all_special_ids)
    for case in selected:
        prefix = prompt_ids(tokenizer, case["messages"])
        # (c193) The grammar emits fields in contract order while evidence hashes sort keys.
        reading = {"deeds": reading_of(case["expected"])}
        text = json.dumps(reading, ensure_ascii=False, separators=(",", ":"))
        # (c193) Escape bytes disallowed by GBNF and the replacement character repaired by the gateway.
        text = text.replace("\x7f", r"\u007f").replace("\ufffd", r"\ufffd")
        answer = tokenizer.encode(text, add_special_tokens=False)
        if not answer or special_ids.intersection(answer):
            raise ValueError(f"{case['id']}: empty answer or embedded special token in the training target")
        if tokenizer.decode(answer, skip_special_tokens=False, clean_up_tokenization_spaces=False) != text:
            raise ValueError(f"{case['id']}: tokenizer changes the reviewed answer")
        target = answer + [stop]
        if len(target) > MAX_OUTPUT_TOKENS:
            raise ValueError(f"{case['id']}: {len(target)} answer/stop tokens exceed the reader's {MAX_OUTPUT_TOKENS} token output budget")
        if len(prefix) + len(target) > max_length:
            raise ValueError(f"{case['id']}: {len(prefix)} prompt + {len(target)} answer/stop tokens exceed {max_length}")
        rows.append({"input_ids": prefix + target, "labels": [-100] * len(prefix) + target})
        descriptions.append({"id": case["id"], "family": case["family"], "reviewed_by": case["reviewed_by"],
                             "prompt_sha256": prompt_sha256(case),
                             "case_sha256": digest(case), "token_ids_sha256": digest(prefix + target),
                             "prompt_tokens": len(prefix), "answer_and_stop_tokens": len(target)})
    return rows, descriptions


def grammar_compiler(tokenizer, stop, *, vocab_size=None):
    try:
        import xgrammar as xgr
    except ImportError as error:
        raise RuntimeError("install xgrammar in the reader training environment to check the game grammar") from error
    info = xgr.TokenizerInfo.from_huggingface(tokenizer, vocab_size=vocab_size, stop_token_ids=[stop])
    return xgr.GrammarCompiler(info, cache_limit_bytes=128 * 1024**2)


def compile_reader_grammar(compiler, messages):
    import xgrammar as xgr
    from llm.gbnf import grammar
    from llm.outcome_reader import contract
    from tools.reader_eval import public_request, public_scene

    _, scene = public_request({"messages": messages})
    source = grammar(contract(public_scene(scene)).model_json_schema())
    # (c193) XGrammar spells llama.cpp's empty alternative explicitly.
    ebnf = re.sub(r'(?m)^([\w-]+ ::=) \|', r'\1 "" |', source)
    compiled = compiler.compile_grammar(xgr.Grammar.from_ebnf(ebnf, root_rule_name="root"))
    return compiled, hashlib.sha256(source.encode("utf8")).hexdigest()


def verify_training_grammar(cases, rows, descriptions, tokenizer, family, *, vocab_size):
    for row, info in zip(rows, descriptions, strict=True):
        if any(token < 0 or token >= vocab_size for token in row["input_ids"]):
            raise ValueError(f"{info['id']}: token outside checkpoint text vocabulary (size {vocab_size})")
    compiler = grammar_compiler(tokenizer, stop_token_id(tokenizer, family), vocab_size=vocab_size)
    from xgrammar import GrammarMatcher

    for case, row, info in zip(cases, rows, descriptions, strict=True):
        compiled, grammar_hash = compile_reader_grammar(compiler, case["messages"])
        matcher = GrammarMatcher(compiled)
        for index, token in enumerate(row["labels"][info["prompt_tokens"]:]):
            if not matcher.accept_token(token):
                raise ValueError(f"{case['id']}: runtime grammar rejects supervised token {index} (ID {token})")
        if not matcher.is_terminated():
            raise ValueError(f"{case['id']}: supervised answer did not terminate in the runtime grammar")
        info["runtime_grammar_sha256"] = grammar_hash


def train(args, model_id, source_kwargs, rows, out):
    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (AutoModelForCausalLM, BitsAndBytesConfig, Trainer, TrainingArguments,
                              default_data_collator, set_seed)

    set_seed(args.seed)
    cuda = args.device == "cuda"
    if cuda and not torch.cuda.is_available():
        raise ValueError("CUDA was requested but is unavailable")
    bf16 = cuda and torch.cuda.is_bf16_supported()
    dtype = (torch.bfloat16 if bf16 else torch.float16) if cuda else torch.float32
    model_kwargs = {"dtype": dtype, **source_kwargs}
    if args.load_4bit:
        model_kwargs.update(device_map={"": torch.cuda.current_device()},
                            quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                                   bnb_4bit_compute_dtype=dtype))
    model = AutoModelForCausalLM.from_pretrained(model_id, **model_kwargs)
    if args.load_4bit:
        model = prepare_model_for_kbit_training(model, gradient_checkpointing_kwargs={"use_reentrant": False})
    model.config.use_cache = False
    adapter = get_peft_model(model, LoraConfig(r=args.rank, lora_alpha=2*args.rank, target_modules=["q_proj", "v_proj"],
                                               lora_dropout=0.0, bias="none", task_type="CAUSAL_LM"))
    trainable = [(name, p) for name, p in adapter.named_parameters() if p.requires_grad]
    if not trainable or any("lora_" not in name for name, _ in trainable):
        raise RuntimeError("only nonempty LoRA parameters may be trainable")

    def parameter_hash():
        hasher = hashlib.sha256()
        for name, parameter in trainable:
            value = parameter.detach()
            if not torch.isfinite(value).all().item():
                raise RuntimeError(f"nonfinite adapter parameter: {name}")
            hasher.update(name.encode("utf8"))
            hasher.update(value.cpu().contiguous().view(torch.uint8).numpy().tobytes())
        return hasher.hexdigest()

    initial = parameter_hash()
    options = TrainingArguments(output_dir=str(out/"checkpoints"), use_cpu=not cuda, bf16=bf16, fp16=cuda and not bf16,
                                num_train_epochs=args.epochs, max_steps=args.max_steps,
                                per_device_train_batch_size=1, gradient_accumulation_steps=args.gradient_accumulation,
                                learning_rate=args.learning_rate, seed=args.seed, data_seed=args.seed,
                                gradient_checkpointing=cuda, gradient_checkpointing_kwargs={"use_reentrant": False},
                                optim="adamw_torch", weight_decay=0.0, logging_steps=1, logging_nan_inf_filter=False,
                                save_strategy="no", report_to=[],
                                disable_tqdm=True, dataloader_pin_memory=cuda)
    trainer = Trainer(model=adapter, args=options, train_dataset=rows, data_collator=default_data_collator)
    result = trainer.train()
    if not result.global_step or not math.isfinite(result.training_loss):
        raise RuntimeError("trainer did not complete a finite optimization step")
    final = parameter_hash()
    if initial == final:
        raise RuntimeError("training completed without changing any adapter weight")
    adapter.save_pretrained(str(out/"adapter"), safe_serialization=True)
    if not (out/"adapter"/"adapter_model.safetensors").is_file():
        raise RuntimeError("trainer did not save the adapter weights")
    return {"steps": result.global_step, "loss": result.training_loss,
            "trainable_parameters": sum(p.numel() for _, p in trainable),
            "initial_parameters_sha256": initial, "final_parameters_sha256": final}


def write_manifest(out, manifest):
    temporary = out/"manifest.tmp"
    temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8")
    temporary.replace(out/"manifest.json")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--family", required=True, choices=TURN_END)
    parser.add_argument("--model", required=True)
    parser.add_argument("--revision", help="HF revision, resolved to an immutable commit before tokenizer and weights load")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--load-4bit", action="store_true")
    parser.add_argument("--max-length", type=int, default=4096)
    parser.add_argument("--max-steps", type=int, default=-1)
    parser.add_argument("--epochs", type=float, default=1)
    parser.add_argument("--rank", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=0.0002)
    parser.add_argument("--gradient-accumulation", type=int, default=1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.load_4bit and args.device != "cuda":
        parser.error("--load-4bit requires --device cuda")
    if (min(args.max_length, args.rank, args.gradient_accumulation) < 1 or args.max_steps == 0 or args.max_steps < -1
            or not all(math.isfinite(x) and x > 0 for x in (args.learning_rate, args.epochs))):
        parser.error("training lengths, rates and step counts must be positive (or -1 for unlimited max steps)")
    if args.out.exists():
        raise FileExistsError(f"output already exists: {args.out}")
    if Path(args.model).is_dir() and args.out.resolve().is_relative_to(Path(args.model).resolve()):
        raise ValueError("a new run inside the local model would change its fingerprint")
    args.out.mkdir(parents=True, exist_ok=False)
    settings = {k: v for k, v in vars(args).items() if k not in {"cases", "out", "model", "revision", "family"}}
    manifest = {"version": 1, "status": "preparing", "model": args.model, "family": args.family,
                "settings": settings, "settings_sha256": digest(settings)}
    write_manifest(args.out, manifest)
    try:
        cases = [case for case in load_cases(args.cases) if case["split"] == "train"]
        if not cases:
            raise ValueError("no reviewed cases in the train split")
        from transformers import AutoConfig, AutoTokenizer
        local = Path(args.model)
        if local.is_dir():
            if args.revision:
                raise ValueError("--revision selects a remote version and cannot be used on a local model")
            model_id = str(local.resolve())
            revision = local_revision(local)
            source_kwargs = {"local_files_only": True}
        else:
            from huggingface_hub import HfApi
            model_id = args.model
            revision = HfApi().model_info(model_id, revision=args.revision).sha
            if not revision:
                raise RuntimeError("could not resolve the base checkpoint's immutable revision")
            source_kwargs = {"revision": revision}
        config = AutoConfig.from_pretrained(model_id, **source_kwargs)
        if config.model_type not in MODEL_TYPES[args.family]:
            raise ValueError(f"checkpoint architecture {config.model_type} does not match family {args.family}")
        tokenizer = AutoTokenizer.from_pretrained(model_id, **source_kwargs)
        rows, descriptions = prepare(cases, tokenizer, args.family, args.max_length)
        verify_training_grammar(cases, rows, descriptions, tokenizer, args.family,
                                vocab_size=config.get_text_config().vocab_size)
        tokenizer.save_pretrained(str(args.out/"tokenizer"))
        tokenizer_files = {f.name: file_hash(f) for f in sorted((args.out/"tokenizer").iterdir()) if f.is_file()}
        packages = {}
        for package in ("transformers", "torch", "peft", "accelerate", "bitsandbytes", "tokenizers", "xgrammar"):
            try:
                packages[package] = metadata.version(package)
            except metadata.PackageNotFoundError:
                pass
        manifest.update(model=model_id, revision=revision, packages=packages, train_cases=descriptions,
                        target_format="OutcomeReading/runtime-grammar-v1",
                        train_data_sha256=digest(descriptions), tokenizer_files=tokenizer_files,
                        stop_token_id=stop_token_id(tokenizer, args.family))
        if args.dry_run:
            manifest.update(status="dry-run", adapter_path=None, adapter_files={})
        else:
            manifest.update(status="training")
            write_manifest(args.out, manifest)
            metrics = train(args, model_id, source_kwargs, rows, args.out)
            files = {f.name: file_hash(f) for f in sorted((args.out/"adapter").iterdir()) if f.is_file()}
            manifest.update(status="trained", adapter_path="adapter", adapter_files=files, metrics=metrics)
        write_manifest(args.out, manifest)
    except Exception as error:
        manifest.update(status="failed", error=f"{type(error).__name__}: {error}")
        write_manifest(args.out, manifest)
        raise
    print(f"{manifest['status']} with {len(descriptions)} training cases: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
