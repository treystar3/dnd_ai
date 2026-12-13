# Changes
# 2026-12-12 18:42 -0800 | codex | Replay November's blind speech sample on the trial pod with the original prompts, seeds and sampling.
# 2026-12-12 18:54 -0800 | codex | Send experiment 3 through the exact bench rewrite used for ordinary narration and preserve evidence-free controls.
# 2026-12-12 18:59 -0800 | codex | Compare archived decimal samplers at their recorded precision and send main's exact resolved values.
"""One first-attempt generation per archived request and blind seed, on an already running trial pod."""

import argparse
import copy
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path("/opt/meravia-trials")
ASSETS = ROOT / "inputs" / "november"
RESULTS = ROOT / "results"
ROUNDS = {"set1": "gemma", "set2": "set2"}
TASKS = ("npc_conversation", "hire_chat")
SEEDS = {"set1": {7003, 7008, 7012}, "set2": {7002, 7006, 7011}}
SPEECH = re.compile(r'"speech"\s*:\s*("(?:[^"\\]|\\.)*")')
UTC = lambda: datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(value).hexdigest()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
        name = f.name
    os.replace(name, path)


def label(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
        raise argparse.ArgumentTypeError("use a single run or panel name")
    return value


def archive(assets):
    sets = {}
    for name, rnd in ROUNDS.items():
        folder = assets / name
        reader = folder / "read" / rnd
        reqs = read(folder / "requests.json")
        key = read(reader / "key.json")
        ns = {r["n"] for r in reqs}
        grid = {(s["n"], s["seed"]) for s in key.values()}
        if len(reqs) != 8 or len(key) != 24 or grid != {(n, seed) for n in ns for seed in SEEDS[name]}:
            raise ValueError(f"unexpected November key or requests for {name}")
        sets[name] = reqs, key, reader
    return sets


def historic_sampling(assets):
    text = (assets / "set1" / "settings_gemma.json").read_text(encoding="utf-8").strip()
    decoder, today = json.JSONDecoder(), None
    while text:
        rec, end = decoder.raw_decode(text)
        if "today" in rec:
            if today and rec["today"] != today:
                raise ValueError("archived base sampler changed within set1")
            today = rec["today"]
        text = text[end:].lstrip()
    if not today or set(today) != set(TASKS):
        raise ValueError("missing November sampling")
    return today


def request_shape(r, contracts):
    keys = set(json.loads(r["raw"]))
    choices = [contracts.CompanionReply] if r["task"] == "hire_chat" else [contracts.NPCReply, contracts.NPCReplyPromised]
    for cls in choices:
        schema = cls.model_json_schema()
        props = set(schema["properties"])
        if keys <= props and (r["task"] == "hire_chat" or ("they_promised" in keys) == ("they_promised" in props)):
            return schema
    raise ValueError(f"no original speech contract for request {r['n']}")


def prompt_for(module, set_name, r):
    if module is None:
        return r["messages"], []
    case = {key: copy.deepcopy(r[key]) for key in ("n", "typed", "who", "task", "messages")}
    facts = module.moment_facts({"set": set_name, **case})
    messages = module.rewrite_messages(r["task"], copy.deepcopy(r["messages"]), enabled=True)
    if bool(facts) != (messages != r["messages"]):
        raise ValueError(f"bench rewrite disagrees with its fact manifest for {set_name}/{r['n']}")
    return messages, facts


def speech_of(raw):
    try:
        obj = json.loads(raw)
    except (ValueError, TypeError):
        match = SPEECH.search(raw)
        if match:
            try:
                return " ".join(json.loads(match[1]).split()), None, "recovered_from_incomplete_json"
            except ValueError:
                pass
        text = "" if raw.lstrip().startswith("{") else " ".join(raw.strip().strip('"').split())
        return text, None, "non_json"
    text = " ".join(str(obj.get("speech") or "").split()) if isinstance(obj, dict) else ""
    return text, obj, "json"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--label", required=True, type=label)
    ap.add_argument("--game", type=Path, default=ROOT / "game")
    ap.add_argument("--assets", type=Path, default=ASSETS)
    ap.add_argument("--results", type=Path, default=RESULTS)
    ap.add_argument("--set", choices=["all", *ROUNDS], default="all")
    ap.add_argument("--task", choices=["all", *TASKS], default="all")
    ap.add_argument("--cases", type=lambda s: set(map(int, s.split(","))), help="comma-separated archived request numbers")
    ap.add_argument("--facts", type=Path, help="bench module exporting moment_facts(case) and rewrite_messages(task, messages, enabled=True)")
    ap.add_argument("--slot", type=int, default=1, help="the dedicated speech slot")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--model", help="server model alias; default is the unique id at /v1/models")
    ap.add_argument("--lora-ids", help="comma-separated loaded ids, or 'none' for verified adapter-free server; default queries /lora-adapters")
    ap.add_argument("--retry-errors", action="store_true", help="reattempt transport failures only, preserving their records")
    ap.add_argument("--condition", default="", help="description of the server settings changed in this run")
    args = ap.parse_args()
    if args.slot < 0:
        ap.error("slot must be nonnegative")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.game.resolve()))
    import config
    from llm import contracts, llama, sampling

    today = historic_sampling(args.assets)
    for task in TASKS:
        resolved = sampling.resolve(task, 0.8).at(0).resolved()
        current = {k: resolved[k] for k in llama.SAMPLER_KEYS}
        if (current.keys() != today[task].keys() or config.PROSE_MAX_TOKENS != 2048
                or any(not math.isclose(value, today[task][k], rel_tol=0, abs_tol=1e-12) for k, value in current.items())):
            raise ValueError(f"current shipped recipe differs from the November base for {task}; inspect environment/config")
        today[task] = current
    sets = archive(args.assets)
    fact_module = None
    if args.facts:
        spec = importlib.util.spec_from_file_location("november_fact_callback", args.facts)
        fact_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fact_module)

    bearer = os.environ["MERAVIA_TRIAL_KEY"]
    local = build_opener(ProxyHandler({}))

    def api(path, body=None):
        req = Request(f"http://127.0.0.1:{args.port}{path}", data=None if body is None else json.dumps(body, ensure_ascii=False).encode(),
                      headers={"Authorization": f"Bearer {bearer}", "Content-Type": "application/json"})
        with local.open(req, timeout=900 if body else 30) as reply:
            return json.load(reply)

    model = args.model
    if not model:
        available = api("/v1/models")["data"]
        if len(available) != 1:
            ap.error("specify --model for this server")
        model = available[0]["id"]
    if args.lora_ids is None:
        adapters = api("/lora-adapters")
        if not isinstance(adapters, list):
            raise ValueError("unexpected /lora-adapters response; verify the loaded ids before passing --lora-ids")
        lora_ids = sorted({int(a["id"]) for a in adapters})
    else:
        lora_ids = [] if args.lora_ids == "none" else sorted({int(x) for x in args.lora_ids.split(",")})
    lora = [{"id": i, "scale": 0.0} for i in lora_ids]
    run = args.results / args.label / "november"
    run.mkdir(parents=True, exist_ok=True)
    (run / "TOOL-OUTPUT").touch(exist_ok=True)
    lock = (run / ".lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    recipe = {"label": args.label, "condition": args.condition, "model": model, "slot": args.slot, "port": args.port, "lora": lora,
              "cache_prompt": True, "thinking": False, "n_predict": 2048, "sampling": today, "first_attempt_only": True,
              "game_acceptance": "unmeasured; no turn, gameplay validation or retries",
              "harness_sha256": digest(Path(__file__).read_bytes()), "callback_sha256": digest(args.facts.read_bytes()) if args.facts else None,
              "archive_sha256": {name: digest([reqs, key]) for name, (reqs, key, _) in sets.items()}}
    manifest_path = run / "manifest.json"
    if manifest_path.exists():
        manifest = read(manifest_path)
        if manifest["recipe"] != recipe:
            raise ValueError("run label already belongs to another recipe; use another label")
    else:
        manifest = {"recipe": recipe, "started_utc": UTC(), "planned": []}
    plans = []
    for name, (reqs, key, _) in sets.items():
        if args.set not in ("all", name):
            continue
        for r in reqs:
            if args.task not in ("all", r["task"]) or (args.cases and r["n"] not in args.cases):
                continue
            messages, facts = prompt_for(fact_module, name, r)
            schema = request_shape(r, contracts)
            grammar = llama.grammar_of(schema)
            for seed in sorted({x["seed"] for x in key.values() if x["n"] == r["n"]}):
                id_ = f"{name}-{r['n']}-{seed}"
                plans.append((id_, name, r, seed, facts, messages, schema, grammar))
    if not plans:
        ap.error("requested filter matched no November cases")
    manifest["planned"] = sorted(set(manifest["planned"]) | {p[0] for p in plans})
    save(manifest_path, manifest)
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        Draft202012Validator = None

    for id_, name, r, seed, facts, messages, schema, grammar in plans:
        path = run / "raw" / (id_ + ".json")
        prior = read(path) if path.exists() else None
        body = {"model": model, "messages": messages, "grammar": grammar, **today[r["task"]], "seed": seed,
                "id_slot": args.slot, "lora": lora, "n_predict": 2048, "cache_prompt": True, "stream": False,
                "chat_template_kwargs": {"enable_thinking": False}}
        req_hash = digest(body)
        if prior and prior["request_sha256"] != req_hash:
            raise ValueError(f"cache entry {id_} has different request contents")
        if prior and not (args.retry_errors and prior.get("transport_error")):
            continue
        row = {"id": id_, "set": name, "n": r["n"], "seed": seed, "archived_game_seed": r.get("seed"), "task": r["task"],
               "slot": args.slot, "lora": lora, "cache_prompt": True, "model": model,
               "request_sha256": req_hash, "grammar_sha256": digest(grammar.encode()), "contract": schema["title"],
               "original_messages_sha256": digest(r["messages"]), "submitted_messages_sha256": digest(messages), "facts": facts,
               "started_utc": UTC(), "speech": "", "transport_error": None, "accepted_by_game": None}
        if prior:
            history = prior.pop("prior_transport_failures", [])
            row["prior_transport_failures"] = history + [prior]
        t0 = time.perf_counter()
        try:
            ans = api("/v1/chat/completions", body)
            elapsed = time.perf_counter() - t0
            ch = ans["choices"][0]
            raw = ch["message"].get("content") or ""
            speech, obj, kind = speech_of(raw)
            timing, usage = ans.get("timings") or {}, ans.get("usage") or {}
            draft, accepted = timing.get("draft_n"), timing.get("draft_n_accepted")
            row.update(http_status=200, raw=raw, speech=speech, extraction=kind, reasoning=ch["message"].get("reasoning_content"),
                       finish_reason=ch.get("finish_reason"), json_object=isinstance(obj, dict), response_model=ans.get("model"),
                       schema_valid=None if Draft202012Validator is None else isinstance(obj, dict) and Draft202012Validator(schema).is_valid(obj),
                       timings=timing, usage=usage, cached_prompt_tokens=timing.get("cache_n", (usage.get("prompt_tokens_details") or {}).get("cached_tokens")),
                       draft_tokens=draft, draft_tokens_accepted=accepted,
                       draft_acceptance=accepted / draft if isinstance(accepted, int) and draft else None,
                       fingerprint=ans.get("system_fingerprint"), response_id=ans.get("id"), server_created=ans.get("created"),
                       wall_ms=round(elapsed * 1000, 3))
        except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
            row.update(http_status=error.code if isinstance(error, HTTPError) else None, transport_error=f"{type(error).__name__}: {error}",
                       wall_ms=round((time.perf_counter() - t0) * 1000, 3))
            if isinstance(error, HTTPError):
                row["server_error"] = error.read(1600).decode(errors="replace")
        row["finished_utc"] = UTC()
        save(path, row)
        print(f"{args.label} {id_} {r['task']} {row['wall_ms']:.0f}ms " +
              ("transport error" if row["transport_error"] else "spoken" if row["speech"] else "no speech"), flush=True)
        if row.get("http_status") in (400, 401, 403, 404, 422):
            raise SystemExit(f"server refused the request; details in {path}")
    report = {"planned": len(manifest["planned"]), "completed_http": 0, "spoken": 0, "missing_speech": 0, "transport_errors": 0, "not_run": 0}
    for id_ in manifest["planned"]:
        file = run / "raw" / (id_ + ".json")
        if not file.exists():
            report["not_run"] += 1
            continue
        row = read(file)
        if row.get("transport_error"):
            report["transport_errors"] += 1
        else:
            report["completed_http"] += 1
            report["spoken" if row["speech"] else "missing_speech"] += 1
    save(run / "coverage.json", report)
    print(json.dumps(report), flush=True)
    if report["transport_errors"] or report["not_run"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
