# Changes
# 2026-12-12 18:41 -0800 | codex | Capture the shipped game's strict request sequence, time each live request and compare greedy completions on the pod.
# 2026-12-12 18:45 -0800 | codex | Separate the live browser frame containing accepted words from an HTTP delta and keep the game's original output checks.
# 2026-12-12 18:52 -0800 | codex | Use c309 in the opt-in transport, keep per-turn state and page parity, and target the dedicated embed port.
# 2026-12-12 18:55 -0800 | codex | Isolate each prompt or slot experiment, preserve shared-prefix UI pairs, and stop stalled browser inputs with evidence.
# 2026-12-12 19:00 -0800 | codex | Match each first accepted narrate call to its released desktop event and measured Chromium line.
# 2026-12-12 19:15 -0800 | codex | Recover the recorded typed section boundaries outside the HTTP payload and keep browser runs off the recording writer.
# 2026-12-12 19:23 -0800 | codex | Verify a dialogue frame's player description against the separately recorded submitted line.
# 2026-12-12 20:19 -0800 | codex | Compare the live game's actual raw and final interpretation fields when tracing a difference in displayed text.
"""Meravia pod measurement. See each subcommand's --help. The model servers run separately.

prepare replays a kept recording with recorded answers and writes the actual HTTP request bodies.
bench sends those fixed bodies to an already-running loopback server. It does not play the live answers.
compare checks two complete greedy runs of identical requests, including completion bytes and finish reason.
visible plays the same typed lines through the actual game and Chromium, using live answers and the shipped checks.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path


DEFAULT_REPO = Path("/opt/meravia-trials/game")
DEFAULT_INPUTS = Path("/opt/meravia-trials/inputs")
COUNTERS = ("cache_n", "prompt_n", "prompt_ms", "predicted_n", "predicted_ms",
            "draft_n", "draft_n_accepted")


def digest(value):
    if not isinstance(value, bytes):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def read_rows(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_row(stream, value):
    stream.write(json.dumps(value, ensure_ascii=False) + "\n")
    stream.flush()


def write_summary(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def client_key(args):
    if args.key_file:
        return args.key_file.read_text(encoding="utf-8").strip()
    return os.environ.get("MERAVIA_TRIAL_KEY", "").strip()


def install_scratch(repo, work):
    sys.dont_write_bytecode = True
    os.environ["PYTHONUTF8"] = "1"
    for key, name in (("MERAVIA_SAVES", "saves"), ("MERAVIA_LOGS", "logs")):
        path = work / name
        path.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(path)
    os.environ["MERAVIA_RUN"] = str(work / "run")
    os.chdir(repo)
    sys.path[:0] = [str(repo / "tools"), str(repo)]


def find_recording(args):
    if args.recording:
        choices = [args.recording]
    else:
        choices = [args.inputs / "stub_short", args.inputs, args.repo / "data/replay/sessions/stub_short"]
    for choice in choices:
        if (choice / "meta.json").is_file():
            return choice.resolve()
    raise ValueError(f"No recording meta.json found in {choices}")


def reader_p_eligible(request, neutral):
    # On this frozen tree the actual world parse closure exposes the exact inputs to the proposed P selector.
    if (neutral.get("schema") != "ActionPlan" or neutral.get("schema_sha") != "f175e22c02468b29"
            or not str(neutral.get("model", "")).endswith("bb722270")
            or digest(request.messages[0]["content"])[:16] != "2f5c3069d4210c8c"):
        return False
    import inspect
    frame = inspect.currentframe()
    try:
        while frame:
            if frame.f_globals.get("__name__") == "scenes.world" and frame.f_code.co_name == "parse":
                args = frame.f_locals
                needed = {"note", "extra", "instruction", "trial", "self"}
                return (needed <= args.keys() and not any(args[key] for key in ("note", "extra", "instruction", "trial"))
                        and len(args["self"].store.characters()) == 1)
            frame = frame.f_back
        return False
    finally:
        del frame


def prepare(args, out):
    from engine import recording
    from llm import backend, llama, runtime
    import rerun

    folder = find_recording(args)
    call_log = recording.calls_file(folder)
    if call_log is None:
        raise ValueError("The source recording has no model call log")
    slots = runtime.slot_map(runtime.settings()["server"])
    input_rows = read_rows(folder / "inputs.jsonl")
    turns = {row["i"]: row for row in input_rows if row["main"]}
    count = 0
    with (out / "requests.jsonl").open("x", encoding="utf-8") as stream:
        def capture(row, neutral, request):
            nonlocal count
            task = row.get("task") or backend.current_task() or ""
            if row["kind"] == "chat":
                active_task = backend.current_task()
                if active_task and active_task != task:
                    raise RuntimeError(f"Task disagreement for call {row['i']}: {active_task} / {task}")
                slot = slots["tasks"].get(task, slots["default"])
                body = llama.llama_body(request, {"slot": slot})
                eligible = task == "interpret_action" and reader_p_eligible(request, neutral)
            else:
                body = llama.embed_body(list(request))
                eligible = False
            submitted = turns.get(row["input"], {})
            write_row(stream, {"call": row["i"], "input": row["input"], "engine_turn": submitted.get("turn"),
                               "input_text": submitted.get("text"), "kind": row["kind"], "task": task,
                               "schema": row.get("title", ""), "neutral_sha": row["req"],
                               "need": row.get("need"), "recorded_error": row.get("error"),
                               "reader_p_eligible": eligible, "wire": body})
            count += 1

        strict = rerun.replay(folder, on_call=capture)
    hashes = {path.name: digest(path.read_bytes()) for path in sorted(folder.iterdir())
              if path.name in {"meta.json", "turns.jsonl", "inputs.jsonl", "start.db"} or recording.is_calls(path.name)}
    success = (not strict["parted"] and strict["matched"] == strict["of"]
               and strict["calls"] == strict["recorded_calls"] == count)
    write_summary(out / "prepare.json", {"complete": success, "recording": str(folder), "hashes": hashes,
                                         "call_log": call_log.name,
                                         "main_inputs": len(turns), "source_calls": count,
                                         "request_file_sha": digest((out / "requests.jsonl").read_bytes()),
                                         "strict_replay": strict})
    if not success:
        raise RuntimeError(f"Strict replay parted: {strict}")
    return out / "requests.jsonl"


def server_pair(args):
    from llm import llama
    key = client_key(args)
    return (llama.Server(llama._port_of(args.chat_url, "--chat-url"), key),
            llama.Server(llama._port_of(args.embed_url, "--embed-url"), key))


def layout_body(body, task, args, sizes=None, player_text=None):
    if args.facts_last:
        from tools.gemma_facts import rewrite_messages
        return {**body, "messages": rewrite_messages(task, copy.deepcopy(body["messages"]), enabled=True,
                                                    sizes=sizes, player_text=player_text)}
    if args.speech_order or args.speech_slot:
        from tools.gemma_speech import speech_request
        if args.speech_order:
            return speech_request(copy.deepcopy(body), task, reorder=True, sizes=sizes)
        return speech_request(copy.deepcopy(body), task, dedicated=True, slots=3)
    return body


def layout_name(args):
    return next((name for name in ("facts_last", "speech_order", "speech_slot") if getattr(args, name)), None)


def effective_body(item, args, sizes=None):
    body = dict(item["wire"])
    if item["kind"] == "chat":
        body = layout_body(body, item["task"], args, sizes, item.get("input_text"))
        if args.temp_zero:
            body["temperature"] = 0.0
        if args.reader_adapter_id is not None:
            body["lora"] = [{"id": args.reader_adapter_id,
                             "scale": 1.0 if item["reader_p_eligible"] else 0.0}]
        elif args.mute_adapter_id is not None:
            body["lora"] = [{"id": args.mute_adapter_id, "scale": 0.0}]
    return body


def frozen_call_file(folder, manifest):
    from engine import recording

    hashes = manifest["hashes"]
    name = manifest.get("call_log")
    if name is None:
        # (c309) Older manifests retain the game's selection order in the set of files present at capture.
        name = next((candidate for candidate in recording.CALLS if candidate in hashes), None)
    if name not in recording.CALLS:
        raise ValueError("The frozen recording does not identify its call log")
    path = folder / name
    if not path.is_file() or digest(path.read_bytes()) != hashes.get(name):
        raise ValueError("Typed section sizes must come from the original recorded calls")
    return path


def bench(args, out):
    from llm import llama

    requests = args.requests or prepare(args, out)
    manifest = json.loads(requests.with_name("prepare.json").read_text(encoding="utf-8"))
    if not manifest["complete"] or manifest["request_file_sha"] != digest(requests.read_bytes()):
        raise ValueError("Request file does not match a complete strict replay")
    items = read_rows(requests)
    if len(items) != manifest["source_calls"]:
        raise ValueError("Request file length differs from its manifest")
    sizes = {}
    if args.facts_last or args.speech_order:
        from engine import recording
        folder = find_recording(args)
        call_file = frozen_call_file(folder, manifest)
        sizes = {(row["i"], row["req"]): (row.get("shape") or {}).get("sizes") for row in recording.read_calls(call_file)}
        if any((item["call"], item["neutral_sha"]) not in sizes for item in items):
            raise ValueError("A frozen request does not match its original typed section record")
    chat, embed = server_pair(args)
    counts = Counter()
    failures = []
    with (out / "jobs.jsonl").open("x", encoding="utf-8") as stream:
        for item in items:
            index = item["call"]
            body = effective_body(item, args, sizes.get((item["call"], item["neutral_sha"])))
            ask = time.perf_counter()
            evidence = {k: v for k, v in item.items() if k != "wire"}
            evidence.update(wire_sha=digest(llama.body_bytes(body)), slot=body.get("id_slot"),
                            temperature=body.get("temperature"), seed=body.get("seed"),
                            lora=body.get("lora"), cache_prompt=body.get("cache_prompt"),
                            request_changed=body != item["wire"], source_wire_sha=digest(llama.body_bytes(item["wire"])),
                            layout_changed=(body.get("messages"), body.get("id_slot")) !=
                                           (item["wire"].get("messages"), item["wire"].get("id_slot")),
                            layout_arm=layout_name(args))
            try:
                if item["kind"] == "chat":
                    status, payload, wall_ms, load_ms = chat.request("POST", "/v1/chat/completions", body, args.timeout)
                else:
                    status, payload, wall_ms, load_ms = embed.request("POST", "/v1/embeddings", body, args.timeout)
                if status != 200 or not isinstance(payload, dict):
                    raise RuntimeError(f"HTTP {status}: {str(payload)[:300]}")
                timing = payload.get("timings") or {}
                evidence.update(status=status, wall_ms=wall_ms, load_ms=load_ms, raw_timings=timing,
                                api_usage=payload.get("usage"), **{k: timing.get(k) for k in COUNTERS})
                if item["kind"] == "chat":
                    choice = payload["choices"][0]
                    content = choice["message"]["content"]
                    if not isinstance(content, str):
                        raise ValueError("Completion contents are missing")
                    evidence.update(completion=content, completion_sha=digest(content),
                                    finish=choice.get("finish_reason"), tokens=choice.get("tokens"))
                else:
                    vectors = [r["embedding"] for r in payload["data"]]
                    evidence["vector_sha"] = digest(llama.body_bytes(vectors))
                counts[item["kind"]] += 1
            except Exception as error:
                evidence["error"] = f"{type(error).__name__}: {str(error)[:450]}"
                failures.append(index)
            evidence["elapsed_ms"] = (time.perf_counter() - ask) * 1000
            write_row(stream, evidence)
    write_summary(out / "bench.json", {"complete": not failures, "request_file_sha": manifest["request_file_sha"],
                                      "calls": len(items), "success": dict(counts), "failed_calls": failures,
                                      "temp_zero": args.temp_zero, "recorded_error_calls_sent_live": [
                                          r["call"] for r in items if r.get("recorded_error")],
                                      "clock": "wall time per fixed HTTP request, recorded answers drive engine",
                                      "reader_adapter_id": args.reader_adapter_id,
                                      "muted_adapter_id": args.mute_adapter_id, "layout_arm": layout_name(args)})
    return int(bool(failures))


def compare(args, out):
    left, right = (json.loads((folder / "bench.json").read_text(encoding="utf-8")) for folder in (args.left, args.right))
    if (not all(arm["complete"] and arm["temp_zero"] and arm["calls"] > 0 for arm in (left, right))
            or left["request_file_sha"] != right["request_file_sha"]):
        raise ValueError("Parity requires complete temperature-zero arms from the same request fixture")
    a, b = (read_rows(folder / "jobs.jsonl") for folder in (args.left, args.right))
    if len(a) != len(b) or len(a) != left["calls"] or len(b) != right["calls"]:
        raise ValueError("Incomplete jobs files")
    differences, changed = [], []
    for x, y in zip(a, b, strict=True):
        if (x["call"], x["input"], x["neutral_sha"]) != (y["call"], y["input"], y["neutral_sha"]):
            raise ValueError("Job order or recorded requests differ")
        if x["wire_sha"] != y["wire_sha"]:
            changed.append(x["call"])
        keys = ("completion", "finish", "predicted_n") if x["kind"] == "chat" else ("vector_sha",)
        fields = [k for k in keys if x.get(k) != y.get(k)]
        if x.get("tokens") is not None and y.get("tokens") is not None and x["tokens"] != y["tokens"]:
            fields.append("token_ids")
        if fields:
            differences.append({"call": x["call"], "input": x["input"], "task": x["task"], "fields": fields})
    passed = not differences and not changed
    report = {"passed": passed, "jobs": len(a), "different_wire_requests": changed,
              "different_completions_or_finishes": differences,
              "comparison": "completion UTF-8 bytes, finish, output length and token IDs when supplied; embedding digest"}
    write_summary(out / "parity.json", report)
    print(json.dumps(report))
    return int(not passed)


FRAME_PROBE = r"""
(() => {
  const room = window.meraviaTrial = { armed: null, active: null, oldQuestion: null, desktopEvent: null };
  const NativeEvents = window.EventSource;
  window.EventSource = class extends NativeEvents {
    constructor(...args) {
      super(...args);
      this.addEventListener("message", message => {
        room.flushMutations?.();
        const ev = JSON.parse(message.data);
        room.desktopEvent = ev.k === "text" && ev.pane === "main" && message.lastEventId
          ? {id:Number(message.lastEventId), kind:ev.kind} : null;
      });
    }
  };
  const afterFrame = fn => requestAnimationFrame(() => requestAnimationFrame(fn));
  document.addEventListener("keydown", e => {
    if (!e.isTrusted || e.target.id !== "input" || e.key !== "Enter" || !room.armed) return;
    room.oldQuestion = typeof state === "undefined" ? null : state.question;
    room.active = { input: room.armed.input, text: room.armed.text, t0: performance.now(),
                    first_story: null, first_result_text: null, next_prompt_ms: null, lines: [], seen: new WeakSet() };
    room.armed = null;
  }, true);
  function firstVisibleWord(line, clip) {
    const walker = document.createTreeWalker(line, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      for (const m of n.textContent.matchAll(/[\p{L}\p{N}]+(?:['’][\p{L}\p{N}]+)*/gu)) {
        const range = document.createRange();
        range.setStart(n, m.index); range.setEnd(n, m.index + m[0].length);
        for (const rect of range.getClientRects()) {
          const x1 = Math.max(0, clip.left, rect.left), x2 = Math.min(innerWidth, clip.right, rect.right);
          const y1 = Math.max(0, clip.top, rect.top), y2 = Math.min(innerHeight, clip.bottom, rect.bottom);
          if (x2 <= x1 || y2 <= y1) continue;
          const top = document.elementFromPoint((x1+x2)/2, (y1+y2)/2);
          if (top && line.contains(top)) return m[0];
        }
      }
    }
    return null;
  }
  document.addEventListener("DOMContentLoaded", () => {
    const log = document.getElementById("log"), ticker = document.getElementById("ticker");
    const selector = "#log .k-narration .ln,#log .k-speech .ln,#log .k-note .ln,#log .k-combat .ln,#ticker .tk";
    let oldTicker = [];
    const record = (line, row) => {
      if (row.seen.has(line)) return;
      row.seen.add(line);
      const kind = line.closest("[data-kind]")?.dataset.kind || "ledger";
      const field = ["narration","speech"].includes(kind) ? "first_story" : "first_result_text";
      const text = line.innerText?.trim() || "";
      if (!text || !/[\p{L}\p{N}]/u.test(text)) return;
      const info = {kind, text, desktop_event_id:room.desktopEvent?.kind === kind ? room.desktopEvent.id : null,
                    inserted_ms: performance.now() - row.t0, visible_word: null};
      row.lines.push(info);
      requestAnimationFrame(() => {
        if (room.active !== row || !line.isConnected) return;
        const container = kind === "ledger" ? ticker : log;
        const word = firstVisibleWord(line, container.getBoundingClientRect());
        if (!word) return;
        const before = performance.now() - row.t0;
        requestAnimationFrame(() => {
          if (room.active !== row || !line.isConnected || firstVisibleWord(line, container.getBoundingClientRect()) !== word) return;
          info.visible_word = word;
          info.paint_lower_ms = before;
          info.paint_upper_ms = performance.now() - row.t0;
          if (!row[field] || before < row[field].paint_lower_ms) row[field] = info;
        });
      });
    };
    const collect = changes => {
      const row = room.active;
      // The ticker redraws its entire history whenever it appends one result. Only new tail entries belong to this input.
      const tick = [...ticker.querySelectorAll(".tk")], now = tick.map(x => x.innerText);
      let shared = Math.min(oldTicker.length, now.length);
      while (shared && !oldTicker.slice(-shared).every((s,i) => s === now[i])) shared--;
      if (row) for (const l of tick.slice(shared)) record(l,row);
      oldTicker = now;
      if (!row) return;
      for (const c of changes) {
        for (const node of c.addedNodes) {
          if (!(node instanceof Element) || node.closest("#ticker")) continue;
          if (node.matches(selector)) record(node,row);
          for (const line of node.querySelectorAll(selector)) record(line,row);
        }
      }
    };
    const observe = new MutationObserver(collect);
    room.flushMutations = () => {
      const pending = observe.takeRecords();
      if (pending.length) collect(pending);
    };
    observe.observe(log, {childList:true,subtree:true});
    observe.observe(ticker, {childList:true,subtree:true});
    const input = document.getElementById("input");
    new MutationObserver(() => {
      const row = room.active;
      if (row && row.next_prompt_ms === null && !input.disabled && typeof state !== "undefined" &&
          state.prompt && state.question !== room.oldQuestion) row.next_prompt_ms = performance.now()-row.t0;
    }).observe(input,{attributes:true,attributeFilter:["disabled"]});
  });
  room.settle = () => new Promise(resolve => afterFrame(() => afterFrame(resolve)));
  room.result = () => {
    const r = room.active;
    if (!r) return {};
    const words = [r.first_story,r.first_result_text].filter(Boolean).sort((a,b)=>a.paint_lower_ms-b.paint_lower_ms);
    return {input:r.input,input_text:r.text,first_story:r.first_story,first_result_text:r.first_result_text,
            first_accepted_text:words[0] || null,lines:r.lines,next_prompt_after_ms:r.next_prompt_ms};
  };
})();
"""


def stream_buffered(server, body, timeout, cancel=None):
    """Read private JSON narration deltas on loopback, passing only the final reply back to Meravia."""
    import http.client
    from llm import llama
    from llm.errors import Failure
    from tools.gemma_stream import NarrationStream
    if not body.get("stream") or "grammar" not in body:
        raise ValueError("JSON narration transport requires the opted-in production grammar")
    reader = NarrationStream()
    headers = {"Content-Type": "application/json"}
    if server.key:
        headers["Authorization"] = "Bearer " + server.key
    start = time.perf_counter()
    connection = http.client.HTTPConnection(server.host, server.port, timeout=timeout)
    try:
        connection.request("POST", "/v1/chat/completions", llama.body_bytes(body), headers)
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"chat stream HTTP {response.status}: {response.read(300)!r}")
        for raw in response:
            if cancel is not None and cancel.is_set():
                raise Failure("cancelled", "the narration stream was cancelled")
            if time.perf_counter() - start > timeout:
                raise TimeoutError("Chat stream exceeded its deadline")
            reader.feed(raw)
    finally:
        connection.close()
    elapsed = lambda at: (at - start) * 1000 if at is not None else None
    evidence = {"first_private_content_delta_ms": elapsed(reader.first_content_at), "first_private_word": reader.first_word,
                "first_private_word_ms": elapsed(reader.first_word_at)}
    return (200, reader.finish(), (time.perf_counter() - start) * 1000, 0), evidence


def browser_source(args, stream, active):
    from llm import backend, llama, runtime, worker
    settings = runtime.settings()["server"]
    serial = 0
    lock = threading.Lock()
    prose = {"narrate", "combat_opening", "combat_narrate", "combat_aftermath"}

    class ObservedServer:
        def __init__(self, real):
            self.real = real

        def __getattr__(self, key):
            return getattr(self.real, key)

        def request(self, method, path, body=None, deadline=None, cancel=None):
            nonlocal serial
            if path not in ("/v1/chat/completions", "/v1/embeddings"):
                return self.real.request(method, path, body, deadline, cancel)
            with lock:
                serial += 1
                ident = serial
            task = backend.current_task() or ""
            started = time.perf_counter()
            row = {"call": ident, "input_at_start": active["input"], "task": task, "lane": backend.current_lane(),
                   "kind": "chat" if "chat" in path else "embed", "slot": body.get("id_slot"),
                   "server_start_ns": time.monotonic_ns()}
            from llm import gateway
            sizes = (getattr(gateway._TASK, "shape", None) or {}).get("sizes")
            asked = layout_body(dict(body), task, args, sizes, active.get("text")) if row["kind"] == "chat" else dict(body)
            if row["kind"] == "chat":
                if args.temp_zero:
                    asked["temperature"] = 0.0
                if args.reader_adapter_id is not None:
                    # The adapter and all eligibility tests belong only to the world reader's original foreground call.
                    import inspect
                    frame = inspect.currentframe()
                    try:
                        while frame and not (frame.f_globals.get("__name__") == "llm.llama" and frame.f_code.co_name == "_send"):
                            frame = frame.f_back
                        req = frame.f_locals["req"] if frame else None
                        eligible = bool(req and task == "interpret_action" and reader_p_eligible(req, backend.neutral_request(req)))
                    finally:
                        del frame
                    asked["lora"] = [{"id": args.reader_adapter_id, "scale": 1.0 if eligible else 0.0}]
                elif args.mute_adapter_id is not None:
                    asked["lora"] = [{"id": args.mute_adapter_id, "scale": 0.0}]
            row.update(slot=asked.get("id_slot"), request_changed=asked != body, layout_arm=layout_name(args),
                       layout_changed=(asked.get("messages"), asked.get("id_slot")) != (body.get("messages"), body.get("id_slot")),
                       source_wire_sha=digest(llama.body_bytes(body)),
                       temperature=asked.get("temperature"), seed=asked.get("seed"), lora=asked.get("lora"),
                       request_sha=digest(llama.body_bytes(asked)), grammar_sha=digest(asked["grammar"]) if "grammar" in asked else None)
            try:
                if args.transport == "buffered-sse" and task in prose and row["kind"] == "chat":
                    from tools.gemma_stream import stream_body
                    asked = stream_body(task, asked, enabled=True)
                if asked.get("stream"):
                    row["request_sha"] = digest(llama.body_bytes(asked))
                    result, diagnostics = stream_buffered(self.real, asked, deadline or args.timeout, cancel)
                    row.update(transport="buffered-sse", request_changed=True, **diagnostics)
                else:
                    result = self.real.request(method, path, asked, deadline, cancel)
                    row.update(transport="whole", first_private_content_delta_ms=None)
                status, payload, wall, load = result
                row.update(status=status, http_wall_ms=wall, load_ms=load)
                if isinstance(payload, dict):
                    timing = payload.get("timings") or {}
                    row.update(raw_timings=timing, api_usage=payload.get("usage"), **{k: timing.get(k) for k in COUNTERS})
                    for choice in payload.get("choices", []):
                        row["completion"] = choice.get("message", {}).get("content")
                        row["finish"] = choice.get("finish_reason")
                return result
            except Exception as error:
                row["error"] = f"{type(error).__name__}: {str(error)[:450]}"
                raise
            finally:
                row["server_end_ns"] = time.monotonic_ns()
                row["elapsed_ms"] = (time.perf_counter() - started) * 1000
                with lock:
                    write_row(stream, row)

    chat, embed = server_pair(args)
    machine = {"slot_ctx": settings["slot_ctx"], "slots": runtime.slot_map(settings)}
    scheduler = worker.Worker(int(settings["max_cancels"]), float(settings["resume_idle_seconds"]),
                              max_wait=float(settings["max_wait_seconds"]))
    return llama.LlamaServer(ObservedServer(chat), ObservedServer(embed), machine, scheduler)


def narration_clock(measured, turns, released):
    """Identify the first nonempty accepted narrate call, its desktop event ids and the first visible word from those ids."""
    import textwrap
    from ui.gui.bridge import WRAP_WIDTH

    first = next(((i, j, entry) for i, turn in enumerate(turns) for j, entry in enumerate(turn.get("shown", []))
                  if entry.get("kind") == "narration" and entry.get("text", "").strip()), None)
    measured["first_accepted_narration"] = None
    if first is None:
        measured["narration_match"] = {"status": "no_accepted_narrate" if turns else "no_turn_record"}
        return
    i, j, event = first
    details = {"engine_row": i, "shown_index": j, "text": event["text"]}
    measured["narration_match"] = details
    # console.narrate sends one print per nonempty paragraph, using this same desktop wrap width.
    paragraphs = [textwrap.fill(p.strip(), WRAP_WIDTH) for p in event["text"].strip().split("\n") if p.strip()]
    published = [(key, e["text"].strip()) for key, e in released
                 if e.get("k") == "text" and e.get("pane") == "main" and e.get("kind") == "narration" and e["text"].strip()]
    count = len(paragraphs)
    matches = [[key for key, _ in published[start:start+count]] for start in range(len(published)-count+1)
               if [s for _, s in published[start:start+count]] == paragraphs]
    if len(matches) != 1:
        details["status"] = "ambiguous_desktop_match" if matches else "no_desktop_match"
        return
    details["desktop_event_ids"] = matches[0]
    visible = [line for line in measured["lines"] if line["kind"] == "narration" and line.get("desktop_event_id") in matches[0]
               and line.get("paint_lower_ms") is not None]
    if visible:
        measured["first_accepted_narration"] = min(visible, key=lambda line: line["paint_lower_ms"])
    details["status"] = "visible" if visible else "accepted_narration_not_observed_in_viewport"


def play_browser(args, out, folder, rows, active):
    from playwright.sync_api import sync_playwright, TimeoutError as BrowserTimeout
    from ui.gui import server
    from ui.gui.bridge import Bridge, Closed
    from engine.session import CampaignSession
    from npc.traits import load_traits
    from storage import saves
    from storage import statehash

    name = "meravia_trial_ui"
    db = saves.scratch(name) / "campaign.db"
    shutil.copyfile(folder / "start.db", db)
    bridge = Bridge()
    bridge.pinned = server.load_prefs()["pinned"]
    service = server.make_server(bridge)
    bridge.phone_host = service.phone
    server.serve(service)
    errors = []
    finished = threading.Event()
    bridge.install()

    def game():
        try:
            bridge.home_done()
            session = CampaignSession.open(name)
            try:
                store = session.store
                active["store"] = store
                meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
                if "shop_scope" in meta:
                    store.shop_scope = meta["shop_scope"]
                scene = session.scene(load_traits(), store.load_player())
                with bridge.campaign(name, scene.acting, outcomes=store.input_outcomes):
                    scene.run()
            finally:
                session.close()
        except (SystemExit, Closed):
            pass
        except BaseException as error:
            import traceback
            errors.append(traceback.format_exc())
        finally:
            bridge.flush_text()
            bridge.emit(k="ended")
            finished.set()

    thread = threading.Thread(target=game, daemon=True, name="trial-game")
    thread.start()
    typed = []
    stop = None
    turn_log = out / "game-logs/turns.jsonl"
    started_at = time.monotonic()
    default_limit = sum(1 for row in rows if row["main"] and row["text"].lower() != "quit")
    limit = min(default_limit, args.turns or default_limit)
    inputs = [r for r in rows if r["i"] <= limit and r["text"].lower() != "quit"]

    def budget_seconds(maximum):
        return max(0.001, min(maximum, args.wall_limit - (time.monotonic() - started_at)))

    def watchdog(page, row, reason):
        evidence = {"input": row.get("i") if row else None, "reason": reason,
                    "wall_seconds": time.monotonic() - started_at}
        try:
            evidence["page"] = page.evaluate("""() => ({ title:document.title, ready:document.readyState,
                prompt:typeof state !== "undefined" && state.prompt, main:typeof state !== "undefined" && state.atMain,
                last_text:document.querySelector('#log')?.innerText.slice(-500),
                partial:window.meraviaTrial?.result() || null })""")
            page.screenshot(path=str(out / "watchdog.png"), timeout=5000)
        except Exception as problem:
            evidence["snapshot_error"] = str(problem)[:250]
        write_summary(out / "watchdog.json", evidence)
        return evidence
    try:
        with sync_playwright() as pw:
            launch = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
            if args.chromium:
                launch["executable_path"] = str(args.chromium)
            browser = pw.chromium.launch(**launch)
            try:
                page = browser.new_page(viewport={"width": 1320, "height": 860}, device_scale_factor=1)
                page.set_default_timeout(args.timeout * 1000)
                page.add_init_script(script=FRAME_PROBE)
                page.goto(service.url, wait_until="domcontentloaded")
                try:
                    page.wait_for_function("typeof state !== 'undefined' && state.prompt && !document.querySelector('#input').disabled",
                                           timeout=1000*budget_seconds(args.startup_timeout))
                except BrowserTimeout:
                    stop = watchdog(page, None, "no first player prompt before startup watchdog")
                with (out / "visible.jsonl").open("x", encoding="utf-8") as output:
                    for row in inputs:
                        if stop:
                            break
                        if time.monotonic() - started_at >= args.wall_limit:
                            stop = watchdog(page, row, "browser session reached its wall limit")
                            break
                        # A live answer can branch into a different question. Stop at the point the recorded player could no longer type these words.
                        if bool(page.evaluate("state.atMain")) != bool(row["main"]):
                            stop = {"input": row["i"], "reason": "live prompt type diverged from the recorded input"}
                            break
                        active["input"] = row["i"]
                        active["text"] = row["text"]
                        log_start = turn_log.stat().st_size if turn_log.exists() else 0
                        with bridge.lock:
                            first_event_id = bridge.next_id
                        locator = page.locator("#input")
                        locator.fill(row["text"])
                        page.evaluate("(r) => { window.meraviaTrial.armed = r; }", {"input": row["i"], "text": row["text"]})
                        locator.press("Enter")
                        try:
                            page.wait_for_function("""() => window.meraviaTrial.active && window.meraviaTrial.armed === null &&
                                ((state.prompt && state.question !== window.meraviaTrial.oldQuestion) ||
                                  document.querySelector('#log .sys'))""", timeout=1000*budget_seconds(args.turn_timeout))
                        except BrowserTimeout:
                            stop = watchdog(page, row, "accepted input did not reach the next prompt before watchdog")
                            break
                        page.evaluate("window.meraviaTrial.settle()")
                        measured = page.evaluate("window.meraviaTrial.result()")
                        new_rows = []
                        if turn_log.exists():
                            with turn_log.open("rb") as kept:
                                kept.seek(log_start)
                                new_rows = [json.loads(line) for line in kept if line.strip()]
                        measured.update(source_engine_turn=row.get("turn"), main=row["main"], engine_rows=new_rows)
                        with bridge.lock:
                            released = [(key, ev) for key, ev in bridge.log if key >= first_event_id]
                        narration_clock(measured, new_rows, released)
                        if not finished.is_set():
                            measured["state_after"] = statehash.digest(active["store"])
                        write_row(output, measured)
                        typed.append(measured)
                        if finished.is_set():
                            stop = {"input": row["i"], "reason": "live campaign ended"}
                            break
                if not finished.is_set():
                    if page.evaluate("state.prompt && state.atMain"):
                        active["input"] = None
                        active["text"] = None
                        page.locator("#input").fill("quit")
                        page.locator("#input").press("Enter")
                        finished.wait(min(args.timeout, 30))
            finally:
                browser.close()
    finally:
        bridge.close()
        thread.join(timeout=30)
        service.shutdown()
        service.server_close()
        bridge.uninstall()
    if thread.is_alive():
        errors.append("The game's outstanding work exceeded its 30 s close window")
        final_state = None
    else:
        shutil.copyfile(db, out / "closed-campaign.db")
        reopened = CampaignSession.open(name)
        try:
            final_state = statehash.digest(reopened.store)
        finally:
            reopened.close()
    return {"complete": stop is None and not errors and len(typed) == len(inputs) and bool(typed),
            "rows": len(typed), "planned_rows": len(inputs), "stopped": stop, "layout_arm": layout_name(args),
            "engine_errors": errors, "qualifying_story_rows": sum(r["first_story"] is not None for r in typed),
            "result_text_rows": sum(r["first_result_text"] is not None for r in typed),
            "accepted_narration_rows": sum(r["first_accepted_narration"] is not None for r in typed),
            "clock": "trusted Chromium Enter to an in-viewport word; two frames bound paint; first_accepted_narration also matches the first recorded narrate passage to its released desktop event ids",
            "transport": args.transport, "plain_narration": args.plain_narration, "temp_zero": args.temp_zero,
            "reopened_state": final_state, "start_sha": digest((folder / "start.db").read_bytes()),
            "input_sha": digest((folder / "inputs.jsonl").read_bytes()), "recording": str(folder), "live_answers": True}


def compare_visible(args, out):
    folders = (args.left, args.right)
    summaries = [json.loads((d / "visible-summary.json").read_text(encoding="utf-8")) for d in folders]
    if not all(s["temp_zero"] for s in summaries):
        raise ValueError("Live parity requires two temperature-zero browser runs")
    for field in ("start_sha", "input_sha"):
        if summaries[0][field] != summaries[1][field]:
            raise ValueError(f"Browser runs used different {field}")
    arms = [read_rows(d / "visible.jsonl") for d in folders]
    keys = ("text", "actor", "handled_by", "interpreter", "raw", "final", "meaning", "verdict", "reason",
            "intent", "actions", "steps", "repairs", "changed", "deeds",
            "stood", "failure", "crash", "rolled_back", "world_failed", "ops", "stand_in", "rewrites", "shown")
    different, unmatched = [], []
    pairs = 0
    with (out / "paired-turns.jsonl").open("x", encoding="utf-8") as stream:
        for x, y in zip(*arms):
            if (x["input"], x["input_text"], x["main"]) != (y["input"], y["input_text"], y["main"]):
                break
            pairs += 1
            fields = []
            if x.get("state_after") != y.get("state_after"):
                fields.append("state_after")
            history = [[{k: r[k] for k in keys if k in r} for r in row["engine_rows"]] for row in (x,y)]
            if history[0] != history[1]:
                fields.append("recorded_actions_outcomes_or_shown")
            passages = [[(p["kind"], p["text"]) for p in row["lines"]] for row in (x,y)]
            if passages[0] != passages[1]:
                fields.append("rendered_lines")
            if fields:
                different.append({"input": x["input"], "fields": fields})
            write_row(stream, {"input": x["input"], "input_text": x["input_text"], "differences": fields,
                               "left_first_story": x["first_story"], "right_first_story": y["first_story"],
                               "left_first_accepted_narration": x.get("first_accepted_narration"),
                               "right_first_accepted_narration": y.get("first_accepted_narration"),
                               "left_renderings": x["lines"], "right_renderings": y["lines"]})
    for arm, name in zip(arms, ("left", "right")):
        unmatched.extend({"side": name, "input": r["input"], "input_text": r["input_text"]} for r in arm[pairs:])
    full = all(s["complete"] for s in summaries) and all(pairs == s["planned_rows"] for s in summaries)
    text_changes = [r["input"] for r in different if "rendered_lines" in r["fields"]]
    final_matches = (summaries[0]["reopened_state"] == summaries[1]["reopened_state"]) if full else None
    report = {"passed": False if text_changes else True if full else None, "paired_inputs": pairs,
              "coverage": "complete" if full else "partial", "paired_final_text_differences": text_changes,
              "different_trace_fields": different, "unmatched_rows": unmatched,
              "not_completed": [max(0,s["planned_rows"]-s["rows"]) for s in summaries],
              "stopped": [s["stopped"] for s in summaries], "reopened_state_matches": final_matches,
              "left": str(args.left), "right": str(args.right)}
    write_summary(out / "visible-parity.json", report)
    print(json.dumps(report))
    return int(bool(text_changes))


def visible(args, out):
    from llm import backend, plain
    folder = find_recording(args)
    rows = read_rows(folder / "inputs.jsonl")
    active = {"input": None}
    os.environ["MERAVIA_LOGS"] = str(out / "game-logs")
    (out / "game-logs").mkdir()
    if args.plain_narration:
        plain.RULES["plain_text"] = list(plain.RULES["can_be_plain"])
    with (out / "live-jobs.jsonl").open("x", encoding="utf-8") as stream:
        source = browser_source(args, stream, active)
        undo = backend.use(source)
        try:
            source.load()
            summary = play_browser(args, out, folder, rows, active)
        finally:
            source.close()
            undo()
    write_summary(out / "visible-summary.json", summary)
    return int(not summary["complete"])


def add_servers(parser):
    parser.add_argument("--chat-url", default="http://127.0.0.1:8080")
    parser.add_argument("--embed-url", default="http://127.0.0.1:18081")
    parser.add_argument("--key-file", type=Path, help="Optional key file. Otherwise reads MERAVIA_TRIAL_KEY.")
    parser.add_argument("--timeout", type=float, default=900, help="Seconds allowed per HTTP response")


def add_inputs(parser):
    parser.add_argument("--inputs", type=Path, default=DEFAULT_INPUTS)
    parser.add_argument("--recording", type=Path, help="Kept folder with start.db, meta, turns, inputs and calls. Default: stub_short.")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = cli.add_subparsers(dest="mode", required=True)
    commands = {"prepare": sub.add_parser("prepare", help="Build a frozen request file through a strict game replay"),
                "bench": sub.add_parser("bench", help="Measure every request, preserving rejected and failed fixture attempts"),
                "compare": sub.add_parser("compare", help="Compare two complete temperature-zero jobs.jsonl runs"),
                "compare-visible": sub.add_parser("compare-visible", help="Compare per-input live page text, outcome and reopened state, with both render clocks"),
                "visible": sub.add_parser("visible", help="Type real Enter in Chromium; measure committed, in-viewport text. Requires Python Playwright + Chromium.")}
    for command in commands.values():
        command.add_argument("--repo", type=Path, default=DEFAULT_REPO)
        command.add_argument("--out", required=True, type=Path, help="New evidence directory, outside the repo and recorded input")
    for name in ("prepare", "bench", "visible"):
        add_inputs(commands[name])
    run = commands["bench"]
    run.add_argument("--requests", type=Path, help="Prepared requests.jsonl and its adjacent prepare.json. Else prepare from recording.")
    for command in (run, commands["visible"]):
        add_servers(command)
        command.add_argument("--temp-zero", action="store_true", help="Override temperature for deterministic completion parity only")
        adapters = command.add_mutually_exclusive_group()
        adapters.add_argument("--reader-adapter-id", type=int, help="Loaded P ID. Only eligible bare world ActionPlan reads use scale 1.")
        adapters.add_argument("--mute-adapter-id", type=int, help="Loaded P ID. Force scale 0 on every request.")
        layouts = command.add_mutually_exclusive_group()
        layouts.add_argument("--facts-last", action="store_true", help="Apply the isolated c308 fixed-first, changing-facts-last prompt arm")
        layouts.add_argument("--speech-order", action="store_true", help="Apply only the speech prompt ordering arm")
        layouts.add_argument("--speech-slot", action="store_true", help="Place speech on slot 2 of a three-slot server")
    view = commands["visible"]
    view.add_argument("--chromium", type=Path, help="System Chromium binary, default is Playwright's install")
    view.add_argument("--turns", type=int, help="Default: every recorded main input except the terminal quit")
    view.add_argument("--turn-timeout", type=float, default=240, help="Seconds from a submitted Enter to the next player prompt")
    view.add_argument("--startup-timeout", type=float, default=180, help="Seconds allowed to reach the first playable prompt")
    view.add_argument("--wall-limit", type=float, default=1800, help="Wall seconds for the browser session, separate from individual turns")
    view.add_argument("--transport", choices=("whole", "buffered-sse"), default="whole",
                      help="Only the four eligible narration jobs may use private SSE. The game receives the whole checked passage.")
    view.add_argument("--plain-narration", action="store_true", help="Enable doc 36's four existing plain tasks for this arm")
    for name in ("compare", "compare-visible"):
        commands[name].add_argument("--left", type=Path, required=True)
        commands[name].add_argument("--right", type=Path, required=True)
    args = cli.parse_args(argv)
    if args.mode == "visible" and args.plain_narration and args.transport == "buffered-sse":
        cli.error("c309 times JSON grammar narration. Use --plain-narration with --transport whole for a separate doc 36 experiment.")
    for key in ("repo", "out", "inputs", "recording", "requests", "key_file", "chromium", "left", "right"):
        if getattr(args, key, None):
            setattr(args, key, getattr(args, key).resolve())
    roots = [args.repo]
    if args.mode in ("prepare", "bench", "visible") and not getattr(args, "requests", None):
        roots.append(find_recording(args))
    if any(args.out == root or args.out.is_relative_to(root) for root in roots):
        cli.error("--out must be outside the game and source recording")
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "TOOL-OUTPUT").touch()
    if args.mode == "compare":
        return compare(args, args.out)
    if args.mode == "compare-visible":
        return compare_visible(args, args.out)
    with tempfile.TemporaryDirectory(prefix="meravia-trial-") as work:
        install_scratch(args.repo, Path(work))
        if args.mode == "prepare":
            prepare(args, args.out)
            return 0
        if args.mode == "visible":
            return visible(args, args.out)
        return bench(args, args.out)


if __name__ == "__main__":
    raise SystemExit(main())
