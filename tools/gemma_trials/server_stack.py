# Changes
# 2026-12-12 18:43 -0800 | codex | Start the game's two servers with isolated trial settings and sample resident GPU memory on the pod.
# 2026-12-12 18:48 -0800 | codex | Use a free embedding port and require llama-server's JSON readiness response after the pod image answered on 8081.
# 2026-12-12 19:19 -0800 | codex | Select the embedding device from the main chat model's offload line as the game does.
# 2026-12-12 19:38 -0800 | codex | Hold the reference server's exact chat template constant when changing weights or the binary.
# 2026-12-12 20:02 -0800 | codex | Require both selectable server builds to match their measured full source revision.
"""Run from the dedicated measurement pod. Newly started processes and telemetry belong to a single arm."""
import argparse
import hashlib
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path("/opt/meravia-trials")
GAME = ROOT / "game"
KEY_FILE = ROOT / ".server-key"
PIDS = ROOT / "stack-pids.json"
BUILDS = {"pinned": "39febd2adb947b70da35e95f9351b3bf58ad170a",
          "latest": "88405c1afe4557e6e90e078650d94d61a3a568aa"}


def proc_start(pid):
    stat = Path(f"/proc/{pid}/stat")
    try:
        fields = stat.read_text().rsplit(") ", 1)[1].split()
    except FileNotFoundError:
        return None
    return fields[19] if fields[0] != "Z" else None


def stop():
    if not PIDS.exists():
        return
    tracked = json.loads(PIDS.read_text())
    for sig, seconds in ((signal.SIGTERM, 10), (signal.SIGKILL, 4)):
        alive = [p for p in tracked if proc_start(p["pid"]) == p["start"]]
        for p in alive:
            os.kill(p["pid"], sig)
        until = time.monotonic() + seconds
        while any(proc_start(p["pid"]) == p["start"] for p in alive) and time.monotonic() < until:
            time.sleep(0.1)
    if any(proc_start(p["pid"]) == p["start"] for p in tracked):
        raise RuntimeError("The previous trial stack is still running")
    PIDS.unlink()


def launch(args):
    from llm import runtime
    stop()
    out = ROOT / "results" / args.tag
    out.mkdir(parents=True, exist_ok=False)
    if not KEY_FILE.exists():
        with KEY_FILE.open("x") as out_key:
            KEY_FILE.chmod(0o600)
            out_key.write(secrets.token_urlsafe(30))
    key = KEY_FILE.read_text().strip()
    cfg = runtime.settings()
    cfg["server"].update(slots=args.slots, draft_n_max=args.ahead)
    if args.file == "q6":
        cfg["models"]["chat"]["file"] = "q6.gguf"
    if args.file == "qat":
        cfg["models"]["chat"]["file"] = "qat.gguf"
        cfg["models"]["draft"]["file"] = "qat-assistant.gguf"
    models = ROOT / "models"
    binary = ROOT / "builds" / args.build / "build/bin/llama-server"
    revision = subprocess.check_output(["git", "-C", str(binary.parents[2]), "rev-parse", "HEAD"], text=True).strip()
    if revision != BUILDS[args.build]:
        raise RuntimeError(f"Unexpected revision for {args.build}: {revision}")
    tracked = []

    def spawn(argv, filename):
        with (out / filename).open("xb") as dest:
            p = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=dest, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        tracked.append({"pid": p.pid, "start": proc_start(p.pid)})
        PIDS.write_text(json.dumps(tracked))
        return p

    def wait_for(p, port):
        until = time.monotonic() + 270
        while p.poll() is None and time.monotonic() < until:
            try:
                response = requests.get(f"http://127.0.0.1:{port}/health", headers={"Authorization": "Bearer " + key}, timeout=3)
                if response.status_code == 200 and "application/json" in response.headers.get("Content-Type", "") and response.json().get("status") == "ok":
                    return
            except requests.RequestException:
                pass
            time.sleep(.4)
        raise RuntimeError(f"Server on {port} failed health check (exit {p.poll()})")

    spawn(["nvidia-smi", "--query-gpu=timestamp,memory.used,utilization.gpu", "--format=csv,noheader,nounits",
           "--loop-ms=200"], "vram.csv")
    try:
        adapters = [] if args.adapter == "none" else [ROOT / "inputs" / (args.adapter + ".gguf")]
        chat_cmd = runtime.chat_argv(binary, cfg, 8080, key, models, adapters=adapters)
        if adapters:
            chat_cmd.append("--lora-init-without-apply")
        selected_template = None
        if args.google_template:
            selected_template = models / "google-template.jinja"
        elif args.file != "q4" or args.build != "pinned":
            selected_template = ROOT / "results/base-q4-r1/server-template.jinja"
        if selected_template:
            chat_cmd += ["--chat-template-file", str(selected_template)]
        chat = spawn(chat_cmd, "chat.log")
        wait_for(chat, 8080)
        offloads = re.findall(r"offloaded (\d+)/(\d+) layers to GPU", (out / "chat.log").read_text(errors="replace"))
        on_cpu = not offloads or int(offloads[0][0]) < int(offloads[0][1])
        embed = spawn(runtime.embed_argv(binary, cfg, 18081, key, models, on_cpu), "embed.log")
        wait_for(embed, 18081)
        headers = {"Authorization": "Bearer " + key}
        from llm import llama
        warmed = requests.post("http://127.0.0.1:18081/v1/embeddings", headers=headers,
                               json=llama.embed_body(["clustering: ready"]), timeout=60)
        warmed.raise_for_status()
        def read(endpoint):
            resp = requests.get("http://127.0.0.1:8080/" + endpoint, headers=headers, timeout=10)
            resp.raise_for_status()
            return resp.json()
        props, slots, loras = read("props"), read("slots"), read("lora-adapters")
        template = props.get("chat_template", "")
        (out / "server-template.jinja").write_bytes(template.encode())
        if selected_template and not args.google_template and selected_template.read_bytes() != template.encode():
            raise RuntimeError("The server did not preserve the baseline chat template for this comparison")
        verified_gpu = subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,driver_version",
                                                 "--format=csv,noheader"], text=True).strip()
        manifest = {"tag": args.tag, "gpu": verified_gpu, "file": args.file, "slots": len(slots), "ahead": args.ahead,
                    "ctx_per_slot": [s.get("n_ctx") for s in slots], "adapter": args.adapter, "adapters": loras,
                    "embed_on_cpu": on_cpu, "offload_log": offloads,
                    "build": args.build, "ggml_source_rev": revision,
                    "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                    "argv": ["<pod-key>" if x == key else x for x in chat_cmd], "launch_epoch": time.time(),
                    "template_sha256": hashlib.sha256(template.encode()).hexdigest()}
        if len(slots) != args.slots or any(s.get("n_ctx") != 16384 for s in slots):
            raise RuntimeError(f"Unexpected physical slot allocation: {manifest['ctx_per_slot']}")
        (out / "launch.json").write_text(json.dumps(manifest, indent=2))
        print(json.dumps({k: manifest[k] for k in ("tag","gpu","slots","ctx_per_slot","offload_log","ggml_source_rev","adapter")}))
    except BaseException:
        stop()
        raise


if __name__ == "__main__":
    if not (ROOT / "builds/pinned").is_dir() or os.name != "posix":
        raise SystemExit("This launcher runs on the measurement pod")
    sys.path.insert(0, str(GAME))
    parser = argparse.ArgumentParser()
    parser.add_argument("verb", choices=("start","stop"))
    parser.add_argument("--tag")
    parser.add_argument("--build", choices=BUILDS, default="pinned")
    parser.add_argument("--file", choices=("q4","q6","qat"), default="q4")
    parser.add_argument("--adapter", choices=("none","P","T2"), default="P")
    parser.add_argument("--slots", type=int, choices=(2,3), default=2)
    parser.add_argument("--ahead", type=int, choices=(2,3,4,6), default=3)
    parser.add_argument("--google-template", action="store_true")
    arguments = parser.parse_args()
    if arguments.verb == "stop":
        stop()
    elif not arguments.tag or not re.fullmatch(r"[A-Za-z0-9_.-]+", arguments.tag):
        parser.error("--tag is required for start")
    else:
        launch(arguments)
