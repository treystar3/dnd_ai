"""(f522) The model server's children: llama-server started, watched and stopped by the game itself (GOALS.md, owner's decisions of
2026-11-05: llama.cpp's llama-server ships in the game's own folder, "started and stopped by the game itself", with the model files
in a Steam depot of their own; the context is two slots of 16,384 tokens: f536, the understanding's and every other call's, an open
question in GOALS.md until the owner confirms the change from "the turn's and the background's"). Behind a switch until
f528: config.BACKEND 'runtime', the default, makes main.py start the server; DND_BACKEND=llama names one started by hand.

Where things live (core/paths.py): RUNTIME, the server builds (runtime/<build>/llama-server), and MODELS, the model files, both outside
data/; RUN, the game's own run files (run/game.lock, run/server.json, run/server.pid), outside logs/ (which players send). The
settings are data/runtime/server.yaml, outside the data hash (storage/statehash.py), as data/measured is: they describe how this
machine runs the model, not the game. runtime_problems() holds them to what the game needs.

Starting a child (spawn): every child is started from one long-lived thread (the spawner), so Linux's parent-death signal, which fires
when the thread that started a child ends, cannot fire when a short-lived loading thread ends. Each child gets a free loopback port, a
fresh --api-key, --no-webui; two slots with the context at twice the slot's (-np 2 -c 32768; f536: the understanding's and every other
call's, by task, server.slot_of), --fit-ctx at the full context so the fit step moves layers to the processor rather than shrinking the
context (no -ngl: the fit decides it, every layer on the card when
it fits); --cache-ram capped from the settings; -lv 4 so the server's log carries the library's load lines, which say how many
layers went to the card (at the default verbosity it is silent on them, and the machine would always read as below the minimum);
its own process group (Linux: a new session plus the parent-death signal; Windows: a
new process group, no window and a kill-on-close Job Object, never DETACHED_PROCESS), so Ctrl+C at the game never reaches it. Its
output is read by the game (LogPump) into logs/llama-server.log, each file capped at server.log_kib with the one before kept, and its
tail goes to logs/crash.log, one entry in that file's own form, when it dies. A program that cannot be started is a Failure, never a
bare OSError, and no helper the game runs opens a console window. A child left by a crashed game is stopped before the load, and only
when its pid file's executable path is ours.

States: not_started, loading, ready, restarting, failed. load(progress) starts the chat server, waits for /health while reading the log's phases
(progress only ever rises), then reads /props, refusing a granted context below the settings' (the fit step may shrink it). A call
that finds the server gone restarts it once (that call is one failed try); a second death is 'failed'. close() is idempotent: it
cancels the calls in flight, stops every child and takes the run files away; it may come while a load or a restart runs, which then
ends at once (the children are stopped first, and every wait looks at the close), and nothing is started after it. main.py calls it from atexit and its finally; the
window's close and core/updates.py reach it through llm.backend.close().

One game at a time: main.py holds an OS lock on run/game.lock (GameLock); a second launch is told so in one plain line and exits. The
port and key go to run/server.json, so a developer tool can attach to the game's own server (attach()) and never starts a second
one while the game is open (refuse_unless_attached).

Under MERAVIA_NO_SERVER (the suite) nothing is ever spawned: load() raises NoServer."""

from __future__ import annotations

import json
import os
import queue
import re
import secrets
import signal
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import yaml
from core import yamlio

import config
from core import paths
from llm import llama
from llm import worker as worker_mod
from llm.errors import Failure, NoServer, NotFinal

STATES = ("not_started", "loading", "ready", "restarting", "failed")
SETTINGS = Path(paths.BUNDLE) / "data" / "runtime" / "server.yaml"
PHASES = [("load_model: loading model", 0.10), ("threadpool init", 0.45), ("loading draft model", 0.60),
          ("initializing, n_slots", 0.85), ("model loaded", 0.95)]       # the log's phases, and how far through the load each is
ANSWERS = Path(paths.BUNDLE) / "data" / "measured" / "answers.yaml"
_NO_WINDOW = 0x08000000 if os.name == "nt" else 0     # (f522) CREATE_NO_WINDOW: the shipped game has no console, so no helper opens one
_CLOSING = "the game closed while the model server started"


def settings(path: Path | str | None = None) -> dict:
    return yamlio.safe_load(Path(path or SETTINGS).read_text(encoding="utf-8")) or {}


def exe_name() -> str:
    return "llama-server.exe" if os.name == "nt" else "llama-server"


def no_server() -> bool:
    return os.environ.get("MERAVIA_NO_SERVER", "").strip() not in ("", "0")


# ------------------------------------------------------------------ the settings' check

def runtime_problems(cfg: dict | None = None, check_files: bool = False, runtime: Path | None = None, models: Path | None = None) -> list[str]:
    """What the settings must hold for the game to run: each slot's context holds the largest prompt the game sends (its ceiling, in
    characters, at the budget's characters a token) and twice the largest answer (the validation retry resends the draft); exactly one
    embedder; every file named once with its checksum and size; and, outside the tests (check_files), the files present."""
    cfg = settings() if cfg is None else cfg
    bad: list[str] = []
    s = cfg.get("server") or {}
    slot_ctx, slots = s.get("slot_ctx"), s.get("slots")
    if not isinstance(slot_ctx, int) or slot_ctx <= 0 or not isinstance(slots, int) or slots < 1:
        return ["data/runtime/server.yaml server: slot_ctx and slots must be whole numbers above zero"]
    if answers_file() is None:
        bad.append("data/measured/answers.yaml: max_tokens, the largest answer any call asks for, a whole number above zero")
    need = needed_context()
    if slot_ctx < need:
        bad.append(f"data/runtime/server.yaml server.slot_ctx: {slot_ctx} tokens cannot hold the largest prompt and twice the largest answer "
                   f"({need} tokens)")
    log_kib = s.get("log_kib")
    if not isinstance(log_kib, int) or isinstance(log_kib, bool) or log_kib < 64:
        bad.append("data/runtime/server.yaml server.log_kib: a whole number of KiB, 64 or more (each server log file's cap)")
    slot_of, other = s.get("slot_of"), s.get("other_slot")                     # (f536) the slot a task's calls take
    if not isinstance(slot_of, dict) or not all(isinstance(k, str) and isinstance(v, int) and not isinstance(v, bool) and 0 <= v < slots
                                                 for k, v in slot_of.items()):
        bad.append(f"data/runtime/server.yaml server.slot_of: task names to a slot number from 0 to {slots - 1}")
    else:
        try:
            from engine import budget
            known = set(budget.TASKS)
        except Exception:
            known = set()
        for k in slot_of:
            if known and k not in known:
                bad.append(f"data/runtime/server.yaml server.slot_of: {k!r} is no task the game prices (data/rules/budget.yaml tasks)")
    if not isinstance(other, int) or isinstance(other, bool) or not 0 <= other < slots:
        bad.append(f"data/runtime/server.yaml server.other_slot: a slot number from 0 to {slots - 1} (every call slot_of does not name)")
    mach = cfg.get("machine") or {}
    for k in ("minimum_cuda_mib", "minimum_vulkan_mib"):
        v = mach.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v <= 0:
            bad.append(f"data/runtime/server.yaml machine.{k}: a whole number of MiB above zero (the minimum card's memory)")
    for k in ("batch", "ubatch", "cache_ram_mib", "start_seconds", "hang_seconds", "restarts", "max_cancels", "ctx_checkpoints"):
        v = s.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            bad.append(f"data/runtime/server.yaml server.{k}: a whole number, zero or more")
    if s.get("kv_type") not in KV_TYPES:                                        # (f537) the server's own list of cache types
        bad.append(f"data/runtime/server.yaml server.kv_type: one of {', '.join(KV_TYPES)}")
    if not isinstance(s.get("cache_idle_slots"), bool):
        bad.append("data/runtime/server.yaml server.cache_idle_slots: true or false")
    idle = s.get("resume_idle_seconds")
    if isinstance(idle, bool) or not isinstance(idle, (int, float)) or idle < 0:
        bad.append("data/runtime/server.yaml server.resume_idle_seconds: a number of seconds, zero or more")
    most = s.get("max_wait_seconds")
    if isinstance(most, bool) or not isinstance(most, (int, float)) or most <= 0:
        bad.append("data/runtime/server.yaml server.max_wait_seconds: a number of seconds above zero")
    e = cfg.get("embed") or {}
    for k in ("ctx", "batch", "ubatch", "max_chars"):
        v = e.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v <= 0:
            bad.append(f"data/runtime/server.yaml embed.{k}: a whole number above zero")
    if isinstance(e.get("max_chars"), int) and e["max_chars"] < 601:
        bad.append("data/runtime/server.yaml embed.max_chars: under the 601 characters a kept recording embeds, so a replay would move")
    if e.get("device", "auto") not in ("auto", "card", "processor"):
        bad.append("data/runtime/server.yaml embed.device: auto, card or processor")
    models_ = cfg.get("models") or {}
    embedders = [k for k, m in models_.items() if (m or {}).get("role") == "embed"]
    if len(embedders) != 1:
        bad.append(f"data/runtime/server.yaml models: exactly one embedder (role embed), not {len(embedders)}")
    for role in ("chat", "draft"):
        if not any((m or {}).get("role") == role for m in models_.values()):
            bad.append(f"data/runtime/server.yaml models: no model with role {role}")
    files = [("models." + k, m) for k, m in models_.items()] + \
            [(f"builds.{b.get('id')}.{b.get('platform')}", f) for b in cfg.get("builds") or [] for f in b.get("files") or []]
    for where, f in files:
        f = f or {}
        if not re.fullmatch(r"[0-9a-f]{64}", str(f.get("sha256") or "")):
            bad.append(f"data/runtime/server.yaml {where}: a sha256 of 64 hex characters")
        if not isinstance(f.get("size"), int) or f.get("size", 0) <= 0:
            bad.append(f"data/runtime/server.yaml {where}: a size in bytes")
    if check_files and not no_server():
        for k, m in models_.items():
            if not ((models or paths.MODELS) / str(m.get("file") or "")).is_file():
                bad.append(f"the model file {m.get('file')} is missing from {models or paths.MODELS}")
        if not any(((runtime or paths.RUNTIME) / str(b.get("id")) / exe_name()).is_file() for b in cfg.get("builds") or []
                   if b.get("platform") == platform()):
            bad.append(f"no llama-server build in {runtime or paths.RUNTIME}")
    return bad


def needed_context() -> int:
    """The tokens one slot must hold: the largest prompt ceiling the game measures (data/measured/prompt_ceilings.yaml) at the budget's
    characters a token, plus twice the largest answer any call asks for (config's and the generate() sites' max_tokens)."""
    import math
    from engine import crashlog
    root = Path(paths.BUNDLE)
    chars, cpt = 36500, 4.0                            # what the context is sized from when the files cannot be read
    with crashlog.carried("the server's context: the measured prompt ceilings", sized_from=chars):   # (f781) and it is written down
        ceilings = yamlio.safe_load((root / "data" / "measured" / "prompt_ceilings.yaml").read_text(encoding="utf-8")) or {}
        chars = max(int((v or {}).get("chars") or 0) for v in (ceilings.get("ceilings") or {}).values())
    with crashlog.carried("the server's context: budget.yaml's characters a token", sized_at=cpt):
        cpt = float((yamlio.safe_load((root / "data" / "rules" / "budget.yaml").read_text(encoding="utf-8")) or {}).get("chars_per_token") or 4.0)
    return math.ceil(chars / cpt) + 2 * largest_answer()


def answers_file() -> int | None:
    """(f522) data/measured/answers.yaml's max_tokens: the largest answer any call asks for, kept equal to the source's own largest by
    tools/sim/server_522_test.py. None when it is missing or not a whole number above zero."""
    try:
        got = (yamlio.safe_load(ANSWERS.read_text(encoding="utf-8")) or {}).get("max_tokens")
    except (OSError, yaml.YAMLError, AttributeError):
        return None
    return got if isinstance(got, int) and not isinstance(got, bool) and got > 0 else None


def largest_answer() -> int:
    """The largest answer any call asks for: config's own and data/measured/answers.yaml's (read as data, so the shipped game, which
    carries no source, reads the number the source has; before f522 the source itself was parsed, at every launch). Unreadable, it is
    taken as 4096, more than any call asks for, so a slot too small is still named."""
    most = max(int(getattr(config, "MAX_TOKENS", 0) or 0), int(getattr(config, "PROSE_MAX_TOKENS", 0) or 0))
    return max(most, answers_file() or 4096)


def platform() -> str:
    return "windows" if os.name == "nt" else "linux"


# ------------------------------------------------------------------ starting a child

def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


KV_TYPES = ("f16", "bf16", "q8_0", "q4_0", "q4_1", "q5_0", "q5_1", "iq4_nl", "f32")     # (f537) llama-server's cache types (common/arg.cpp)


def chat_argv(exe: Path, cfg: dict, port: int, key: str, models: Path, device: str | None = None, adapters=()) -> list[str]:
    s, m = cfg["server"], cfg["models"]
    chat = next(v for v in m.values() if v.get("role") == "chat")
    draft = next((v for v in m.values() if v.get("role") == "draft"), None)
    ctx = int(s["slots"]) * int(s["slot_ctx"])
    argv = [str(exe), "--model", str(models / chat["file"]), "--host", "127.0.0.1", "--port", str(port), "--api-key", key, "--no-webui",
            "--jinja", "-np", str(s["slots"]), "-c", str(ctx), "--fit", "on", "--fit-ctx", str(ctx),
            "--cache-ram", str(s["cache_ram_mib"]), "--flash-attn", "auto", "-b", str(s["batch"]), "-ub", str(s["ubatch"]),
            # (f537) the prompt cache's shape, measured before any change: the checkpoints a slot keeps, the KV cache's type, and whether
            # an idle slot is saved to the RAM cache when a task starts (the server's defaults are 32, f16 and saving)
            "--ctx-checkpoints", str(s.get("ctx_checkpoints", 32)), "-ctk", str(s.get("kv_type", "f16")), "-ctv", str(s.get("kv_type", "f16")),
            "--cache-idle-slots" if s.get("cache_idle_slots", True) else "--no-cache-idle-slots",
            "-lv", "4"]       # (f526, the real card) the library's load lines ("offloaded 49/49 layers to GPU", the fit's decisions) are
                              # "trace", one above the default: without this the class is read as below the minimum on every machine
    if draft is not None:
        argv += ["--spec-type", "draft-mtp", "--spec-draft-n-max", str(s.get("draft_n_max", 3)), "--spec-draft-backend-sampling",
                 "--spec-draft-model", str(models / draft["file"])]
    threads = int(s.get("threads") or 0) or int(getattr(config, "NUM_THREAD", 0) or 0)
    if threads:
        argv += ["-t", str(threads)]
    if device:
        argv += ["--device", device]                    # (f526) the ladder's device: the Vulkan card with the most memory
    for a in adapters or ():                            # (f529) a voice's adapter (tools/lora_eval.py), numbered in this order; a request
        argv += ["--lora", str(a)]                      # names the one it wants (llm/llama.py llama_body), none by default
    return argv


def embed_argv(exe: Path, cfg: dict, port: int, key: str, models: Path, on_cpu: bool, device: str | None = None) -> list[str]:
    """(f524) The embedder's own server: the embedding model alone, mean pooling, one slot with its context, batch and micro-batch at the
    embed settings' size (a text longer than the batch is refused, never cut quietly, so texts are capped before they are sent), on the
    card unless the chat model would not otherwise sit wholly on it."""
    e, m = cfg.get("embed") or {}, cfg["models"]
    model = next(v for v in m.values() if v.get("role") == "embed")
    n = str(int(e.get("ctx", 2048)))
    argv = [str(exe), "--model", str(models / model["file"]), "--host", "127.0.0.1", "--port", str(port), "--api-key", key, "--no-webui",
            "--embeddings", "--pooling", "mean", "-np", "1", "-c", n, "-b", str(int(e.get("batch", 2048))), "-ub", str(int(e.get("ubatch", 2048)))]
    if on_cpu:
        argv += ["--device", "none"]
    elif device:
        argv += ["--device", device]                    # (f526's review) the chat's card, never llama.cpp's own choice of all
    return argv


def _pdeathsig():                                   # Linux: the child is told to end when the thread that started it ends
    try:
        import ctypes
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGTERM, 0, 0, 0)     # PR_SET_PDEATHSIG
    except Exception:
        pass


class _Job:
    """Windows: a Job Object that kills every process in it when the game's last handle to it closes (the game ending however it ends)."""

    def __init__(self):
        import ctypes
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k = k
        self.handle = k.CreateJobObjectW(None, None)

        class LIMITS(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

        class IO(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint64) for n in ("r", "w", "o", "rt", "wt", "ot")]

        class EXT(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", LIMITS), ("IoInfo", IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]
        info = EXT()
        info.BasicLimitInformation.LimitFlags = 0x2000      # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        k.SetInformationJobObject(self.handle, 9, ctypes.byref(info), ctypes.sizeof(info))   # JobObjectExtendedLimitInformation

    def add(self, proc) -> None:
        self.k.AssignProcessToJobObject(self.handle, int(proc._handle))


class Spawner:
    """The one long-lived thread every child is started from."""

    def __init__(self):
        self._q: queue.Queue = queue.Queue()
        self._job = None
        self._thread = threading.Thread(target=self._run, name="llama-spawner", daemon=True)
        self._thread.start()

    def _run(self):
        while True:
            argv, log, env, box = self._q.get()
            proc = None
            try:
                proc = self._start(argv, log, env)
            except BaseException as e:      # handed back to the caller
                box["error"] = e
            with box["lock"]:
                if box.get("abandoned") and proc is not None:
                    _end(proc)              # (f522) its caller stopped waiting (the game closing): never left running
                box["proc"] = proc
                box["done"].set()

    def _start(self, argv, log, env):
        kw = dict(stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=env, close_fds=True)
        if os.name == "nt":
            kw["creationflags"] = 0x00000200 | 0x08000000             # CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW
            proc = subprocess.Popen(argv, **kw)
            if self._job is None:
                self._job = _Job()
            self._job.add(proc)
            return proc
        return subprocess.Popen(argv, start_new_session=True, preexec_fn=_pdeathsig, **kw)

    def start(self, argv, log, env=None, stop: threading.Event | None = None, limit: float = 60.0) -> subprocess.Popen:
        """Start argv on the spawner's thread. (f522) A program that cannot be started (missing, refused by the system or an antivirus,
        not a program at all) is Failure('unreachable'), never a bare OSError; the wait ends when `stop` is set or after `limit`
        seconds, and a child started after that is ended at once."""
        box = {"done": threading.Event(), "lock": threading.Lock()}
        self._q.put((argv, log, env, box))
        end = time.monotonic() + limit
        while not box["done"].wait(0.1):
            closing = stop is not None and stop.is_set()
            if closing or time.monotonic() > end:
                with box["lock"]:
                    if not box["done"].is_set():
                        box["abandoned"] = True
                        raise Failure("unreachable", _CLOSING if closing else f"llama-server did not start within {int(limit)} s")
        if "error" in box:
            e = box["error"]
            if isinstance(e, OSError):
                raise Failure("unreachable", f"llama-server could not be started ({type(e).__name__}: {e})") from e
            raise e
        return box["proc"]


_SPAWNER: Spawner | None = None
_SPAWNER_LOCK = threading.Lock()


def spawner() -> Spawner:
    global _SPAWNER
    with _SPAWNER_LOCK:
        if _SPAWNER is None:
            _SPAWNER = Spawner()
        return _SPAWNER


# ------------------------------------------------------------------ a child left by a crashed game

def exe_of(pid: int) -> str | None:
    """The executable a running process was started from, or None (not running, or not ours to read)."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            k = ctypes.WinDLL("kernel32", use_last_error=True)
            h = k.OpenProcess(0x1000, False, int(pid))                 # PROCESS_QUERY_LIMITED_INFORMATION
            if not h:
                return None
            try:
                buf = ctypes.create_unicode_buffer(32768)
                size = wintypes.DWORD(len(buf))
                return buf.value if k.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)) else None
            finally:
                k.CloseHandle(h)
        return os.path.realpath(os.readlink(f"/proc/{int(pid)}/exe"))
    except (OSError, ValueError, AttributeError):
        return None


def _end(proc: subprocess.Popen) -> None:
    """End a child we started, its process group with it, now."""
    try:
        if os.name == "nt":
            proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
        proc.wait(timeout=5)
    except (OSError, subprocess.SubprocessError):
        pass


def _kill(pid: int) -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(int(pid))], capture_output=True, timeout=10, creationflags=_NO_WINDOW)
        else:
            os.kill(int(pid), signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        pass


def stop_stale(run_dir: Path, ours: Path, keep=()) -> list[int]:
    """Stop the children a crashed game left (run/server.pid), each only when its executable is the one recorded and lies under our
    runtime folder; returns the pids stopped. The pid file goes either way. (f524's review) `keep`: this game's own live children,
    never stopped (a chat server's restart found the live embedder in the file and killed it)."""
    p = run_dir / "server.pid"
    stopped = []
    try:
        rows = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return stopped
    root = os.path.realpath(str(ours))
    for r in rows if isinstance(rows, list) else []:
        pid, exe = int(r.get("pid") or 0), str(r.get("exe") or "")
        now = exe_of(pid) if pid else None
        if pid in set(keep):
            continue
        if now and os.path.realpath(exe) == os.path.realpath(now) and os.path.realpath(now).startswith(root + os.sep):
            _kill(pid)
            stopped.append(pid)
    try:
        p.unlink()
    except OSError:
        pass
    return stopped


# ------------------------------------------------------------------ one game at a time

class GameLock:
    """An OS lock on run/game.lock, held while the game runs: a second game cannot start a second server on the same card."""

    def __init__(self, run_dir: Path | None = None):
        self.path = Path(run_dir or paths.RUN) / "game.lock"
        self._fh = None

    def acquire(self) -> bool:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fh = open(self.path, "a+")
        try:
            if os.name == "nt":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            fh.close()
            return False
        self._fh = fh
        return True

    def release(self) -> None:
        if self._fh is not None:
            try:
                if os.name == "nt":
                    import msvcrt
                    self._fh.seek(0)
                    msvcrt.locking(self._fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            self._fh.close()
            self._fh = None


GAME_OPEN_LOOK = (0.05, 0.75)     # (f574) seconds between looks, and how long to look before a held lock is an open game


def game_open(run_dir: Path | None = None) -> bool:
    """Whether a game holds the lock now (another process, or this one). (f574) Asking takes the lock for a moment, so two tools asking at
    once can each find it held by the other's question: a held lock is looked at again for a moment, and only one still held then is a
    game (a game holds it for as long as it runs)."""
    import time
    step, patience = GAME_OPEN_LOOK
    lock, until = GameLock(run_dir), time.monotonic() + patience
    while True:
        if lock.acquire():
            lock.release()
            return False
        if time.monotonic() >= until:
            return True
        time.sleep(step)


def attach(run_dir: Path | None = None) -> llama.LlamaServer:
    """A source on the running game's own server (run/server.json), for a developer tool started with --attach."""
    p = Path(run_dir or paths.RUN) / "server.json"
    try:
        info = json.loads(p.read_text(encoding="utf-8"))
    except OSError as e:
        raise Failure("unreachable", "no game's server to attach to (run/server.json)") from e
    except (ValueError, RecursionError) as e:
        raise Failure("unreachable", "the game's run file is damaged (run/server.json)") from e
    def endpoint(port, key):
        if type(port) not in (int, str) or not 1 <= int(port) <= 65535:
            raise ValueError("invalid port")
        if key is None:
            key = ""
        if not isinstance(key, str) or (key and (not key.isascii() or not key.isprintable())):
            raise ValueError("invalid server key")
        return llama.Server(int(port), key)

    # (c168) A damaged attachment is an unavailable source for every planned reading.
    if not isinstance(info, dict):
        raise Failure("unreachable", "the game's run file is damaged (run/server.json)")
    try:
        chat = endpoint(info["port"], info.get("key", ""))
        embed = endpoint(info["embed_port"], info.get("embed_key", "")) if info.get("embed_port") else None
        slots = slot_map(info)                                              # (f536) the game's own map, from its run file
        slot_ctx = int(info["slot_ctx"]) if info.get("slot_ctx") is not None else None
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as e:
        raise Failure("unreachable", "the game's run file is damaged (run/server.json attachment settings)") from e
    return llama.LlamaServer(chat, embed, machine={"slot_ctx": slot_ctx, "slots": slots})


def slot_map(s: dict) -> dict:
    """(f536) The slot each call takes, from the server settings (or the run file that copied them): by the gateway's task name, else the
    other slot. The understanding alone on slot 0 keeps its system message's checkpoint alive from one turn to the next (llm/llama.py)."""
    return {"tasks": {str(k): int(v) for k, v in (s.get("slot_of") or {}).items()}, "default": int(s.get("other_slot") or 0)}


def refuse_unless_attached(argv: list[str], run_dir: Path | None = None) -> str | None:
    """A developer tool's start-up check: while the game is open, a tool runs only with --attach (it never starts a second server);
    returns the refusal's words, or None to go on."""
    if "--attach" in argv:
        return None
    if game_open(run_dir):
        return "The game is open, and its model server with it: run this tool with --attach to use that server, or close the game first."
    return None


# ------------------------------------------------------------------ the runtime

def _log_line(path: Path, text: str) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "ab") as f:
            f.write(("\n" + text + "\n").encode("utf-8"))
    except OSError:
        pass


class LogPump:
    """(f522) A child's output, read on a thread of its own: written to its log, each file capped at `cap` bytes with the one before
    kept as <name>.1 (logs/, which players send, never grows without bound: llama-server writes several lines a request), and its last
    stretch kept in memory, where the load's phases, the layers on the card and the crash note are read. A log that cannot be written
    costs the log, never the child: its output is still read, so it never blocks on a full pipe."""

    KEEP = 1 << 20

    def __init__(self, stream, path: Path, cap: int, header: str):
        self.path, self.cap = Path(path), max(65536, int(cap))
        self.buf = bytearray()
        self.lock = threading.Lock()
        self.f = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.f = open(self.path, "ab")
        except OSError:
            self.f = None
        self.write(header.encode("utf-8"))
        self.thread = threading.Thread(target=self._run, args=(stream,), name=f"log:{self.path.name}", daemon=True)
        self.thread.start()

    def _run(self, stream) -> None:
        try:
            read = getattr(stream, "read1", None) or stream.read
            while True:
                chunk = read(65536)
                if not chunk:
                    break
                self.write(chunk)
        except (OSError, ValueError):
            pass
        finally:
            try:
                stream.close()
            except OSError:
                pass
            with self.lock:
                if self.f is not None:
                    self.f.close()
                    self.f = None

    def write(self, data: bytes) -> None:
        with self.lock:
            self.buf += data
            if len(self.buf) > self.KEEP:
                del self.buf[:len(self.buf) - self.KEEP]
            if self.f is None:
                return
            try:
                if self.f.tell() and self.f.tell() + len(data) > self.cap:
                    self.f.close()                      # rotated before the write, so the newest output always ends the live file
                    self.f = None
                    os.replace(self.path, self.path.with_name(self.path.name + ".1"))
                    self.f = open(self.path, "ab")
                self.f.write(data)
                self.f.flush()
            except OSError:
                if self.f is None:
                    try:
                        self.f = open(self.path, "ab")
                    except OSError:
                        self.f = None

    def text(self, n: int | None = None) -> str:
        with self.lock:
            b = bytes(self.buf if n is None else self.buf[-n:])
        return b.decode("utf-8", errors="replace")


class Child:
    def __init__(self, name: str, argv: list[str], port: int, key: str, proc: subprocess.Popen, log_path: Path,
                 pump: LogPump | None = None):
        self.name, self.argv, self.port, self.key, self.proc, self.log_path = name, argv, port, key, proc, log_path
        self.pump = pump

    def alive(self) -> bool:
        return self.proc.poll() is None

    def gone(self, wait: float = 0.5) -> bool:
        """(f522) Whether it has ended, given a moment to: a reset socket can reach the caller before the dying process is reaped."""
        try:
            self.proc.wait(timeout=wait)
            return True
        except subprocess.TimeoutExpired:
            return False

    def text(self, n: int | None = None, settle: bool = False) -> str:
        """Its output so far (the last n bytes); settle waits a moment for the last of it, when it has ended."""
        if self.pump is None:
            return ""
        if settle:
            self.pump.thread.join(1.0)
        return self.pump.text(n)


class Runtime:
    """The game's model servers: the chat server (and, with f524, the embedder), their states, their files."""

    def __init__(self, cfg: dict | None = None, runtime: Path | None = None, models: Path | None = None, run_dir: Path | None = None,
                 logs: Path | None = None, build: str | None = None, adapters=None):
        self.cfg = settings() if cfg is None else cfg
        self.adapters = [Path(a) for a in (adapters or [])]      # (f529) LoRA adapters (GGUF) the chat server loads, each a voice by its stem
        self.runtime = Path(runtime or paths.RUNTIME)
        self.models = Path(models or paths.MODELS)
        self.run_dir = Path(run_dir or paths.RUN)
        self.logs = Path(logs or paths.written("logs"))         # (f777) placed by core.paths, with crash.log and the refusals
        self.build = build
        self.state = "not_started"
        self.chat: Child | None = None
        self.source: llama.LlamaServer | None = None
        self.restarts_left = int((self.cfg.get("server") or {}).get("restarts", 1))
        self.facts_: dict = {}
        self.worker = None
        self.embed: Child | None = None                 # (f524) the embedder's own server, and whether it is on for this session
        self.embed_state = "not_started"
        self.embed_why = ""
        self.embed_on: bool | None = None               # (f784) the session's decision on embeddings: None until a load makes it
        self.embed_restarts_left = int((self.cfg.get("server") or {}).get("restarts", 1))
        self._lock = threading.RLock()
        self._closed = False
        self._stopping = threading.Event()             # (f522) set by close(), first: every wait looks at it, and nothing starts after it
        self.device: dict | None = None                 # (f526) the device the ladder chose, and the load screen's two hooks
        self.device_id: str | None = None
        self.on_wait = None                             # called once as a call starts to wait for the load (the loading line)
        self.on_ready = None                            # called with the facts when a load is done (the slow warning)
        self.on_failed = None                           # (f526's review) called when a foreground call finds the load failed: the page
        self._listed: dict = {}                         # each build's --list-devices, read once a load
        self.list_seconds = 30.0                        # how long --list-devices may take

    # -- files
    def exe(self) -> Path:
        """This machine's llama-server: the build asked for, else (f526) the ladder's: the CUDA build when it lists an NVIDIA device,
        else the Vulkan build on its device with the most memory, else the processor's."""
        if self.build:
            p = self.runtime / str(self.build) / exe_name()
            if p.is_file():
                return p
            raise Failure("unreachable", f"no llama-server build {self.build} in {self.runtime}")
        from llm import launch
        builds = [str(b.get("id")) for b in self.cfg.get("builds") or [] if b.get("platform") == platform()]
        present = [i for i in builds if (self.runtime / i / exe_name()).is_file()]
        if not present:
            raise Failure("unreachable", f"no llama-server build in {self.runtime}")
        listed = {i: self.devices(self.runtime / i / exe_name()) for i in present if i in ("cuda", "vulkan")}
        self._listed = listed
        build, device_id = launch.choose_build(present, listed, self.cfg)
        self.build, self.device_id = build, device_id
        return self.runtime / str(build) / exe_name()

    def devices(self, exe: Path) -> list[str]:
        """What the build can run on (--list-devices), one line a device: (f522) with no console window, and given up when the game
        closes."""
        try:
            p = subprocess.Popen([str(exe), "--list-devices"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 creationflags=_NO_WINDOW)
        except (OSError, ValueError):
            return []
        end = time.monotonic() + self.list_seconds
        while True:
            try:
                out, _ = p.communicate(timeout=0.2)
                break
            except subprocess.TimeoutExpired:
                if self._stopping.is_set() or time.monotonic() > end:
                    p.kill()
                    out, _ = p.communicate()                # (f526's review) what it printed before it was cut still counts
                    break
        lines = [l.strip() for l in (out or b"").decode("utf-8", errors="replace").splitlines()]
        return [l for l in lines if l and not l.lower().startswith("available devices")]

    def _write_run_files(self) -> None:
        self.run_dir.mkdir(parents=True, exist_ok=True)
        c, e = self.chat, self.embed
        s = self.cfg.get("server") or {}
        info = {"port": c.port, "key": c.key, "pid": c.proc.pid, "slot_ctx": self.facts_.get("slot_ctx"), "build": self.build,
                "slot_of": dict(s.get("slot_of") or {}), "other_slot": int(s.get("other_slot") or 0)}      # (f536) for a tool that attaches
        pids = [{"pid": c.proc.pid, "exe": c.argv[0]}]
        if e is not None and e.alive():
            info.update(embed_port=e.port, embed_key=e.key)
            pids.append({"pid": e.proc.pid, "exe": e.argv[0]})
        (self.run_dir / "server.json").write_text(json.dumps(info), encoding="utf-8")
        (self.run_dir / "server.pid").write_text(json.dumps(pids), encoding="utf-8")

    def _remove_run_files(self) -> None:
        for name in ("server.json", "server.pid"):
            try:
                (self.run_dir / name).unlink()
            except OSError:
                pass

    # -- starting and waiting
    def _spawn_chat(self) -> Child:
        return self._spawn("chat", lambda exe, port, key: chat_argv(exe, self.cfg, port, key, self.models, self.device_id, self.adapters),
                           "llama-server.log")

    def _spawn(self, name: str, argv_of, log_name: str) -> Child:
        if self._stopping.is_set():
            raise Failure("unreachable", _CLOSING)
        exe = self.exe()
        log_path = self.logs / log_name
        port, key = free_port(), secrets.token_urlsafe(24)
        argv = argv_of(exe, port, key)
        try:
            proc = spawner().start(argv, subprocess.PIPE, stop=self._stopping)
        except Failure as f:
            if f.detail != _CLOSING:                   # the could-not-wake line points at this log, so the reason is written there
                _log_line(log_path, f"---- llama-server ({name}) could not start: {f.detail}")
            raise
        pump = LogPump(proc.stdout, log_path, self._log_cap(), f"\n---- llama-server ({name}) starting on port {port}\n")
        return Child(name, argv, port, key, proc, log_path, pump)

    def _log_cap(self) -> int:
        return int((self.cfg.get("server") or {}).get("log_kib") or 4096) * 1024

    def _start_embed(self) -> None:
        """(f524) The embedder's server, started once the chat model's place on the card is known; its first embed is its warm-up. A
        failure here turns embeddings off for this session (and says why) and never fails the load: every caller has its fallback."""
        e = self.cfg.get("embed") or {}
        device = str(e.get("device", "auto"))
        off = str(self.facts_.get("offloaded") or "")
        whole = True
        if "/" in off:
            done, total = off.split("/", 1)
            whole = int(done) >= int(total)
        on_cpu = device == "processor" or (device == "auto" and not whole)
        if self._closed or self._stopping.is_set() or self.state == "failed":
            self.embed_state, self.embed_why, self.embed_on = "failed", "the model server is not running", False
            return
        self.embed_state, self.embed_why = "loading", ""
        try:
            if self.embed is not None:
                self._stop(self.embed)                  # (f524's review) never a second embedder beside an earlier one
            spawn = lambda: self._spawn("embed", lambda exe, port, key: embed_argv(exe, self.cfg, port, key, self.models, on_cpu,
                                                                                    self.device_id), "llama-embed.log")
            self.embed = spawn()
            server = llama.Server(self.embed.port, self.embed.key)
            limit = float((self.cfg.get("server") or {}).get("start_seconds") or 300)
            start = time.monotonic()
            binds = 0
            while True:
                if self._stopping.is_set():
                    raise Failure("unreachable", _CLOSING)
                if not self.embed.alive():
                    if "couldn't bind" in self._tail(self.embed) and binds < 3:
                        binds += 1                      # (f524's review) the port was taken before the bind: another, as the chat's
                        self.embed = spawn()
                        server = llama.Server(self.embed.port, self.embed.key)
                        continue
                    raise Failure("unreachable", "the embedder's server ended while it loaded")
                h = server.health()
                if h == "ready":
                    break
                if time.monotonic() - start > limit:
                    raise Failure("loading", f"the embedder was still loading after {int(limit)} s")
                time.sleep(0.1)
            status, payload, _, _ = server.request("POST", "/v1/embeddings", llama.embed_body(["clustering: ready"]), 60.0)
            if status != 200:
                raise Failure("server", f"the embedder's warm-up answered {status}")
            if self.facts_.get("slow"):                     # (f526's review) a restarted embedder keeps the slow machine's hang guard
                server.no_deadline = float((self.cfg.get("server") or {}).get("hang_seconds") or 1800)
            if self.source is not None:
                self.source.embed_server = server
            self.embed_state = "ready"
            if self.embed_on is None:
                self.embed_on = True                    # decided at the load, once; a restart that answers keeps it
            self.facts_["embed_device"] = "processor" if on_cpu else "card"
        except Failure as f:
            self.embed_state, self.embed_why, self.embed_on = "failed", f.detail or f.kind, False
            if self.embed is not None:
                if not self._stopping.is_set():
                    self._crash_note(self.embed)
                self._stop(self.embed)
            if self.source is not None:
                self.source.embed_server = None
        self._write_run_files()

    def embed_call(self, texts: list[str]):
        """(f524) Embeddings on the embedder's own server, each text capped first (the batch refuses a longer one). A server found gone
        is started again once and the call made again; the next death turns embeddings off for this session, said once in crash.log."""
        cap = int((self.cfg.get("embed") or {}).get("max_chars") or 5000)
        texts = [str(t)[:cap] for t in texts]
        if self.embed_state == "loading" and self.embed_on:
            with self._lock:                            # (f524's review) the embedder is being started again: wait for it, never
                pass                                    # tell this call embeddings are off (llm/embed.py would turn them off for good)
        if self.embed_state != "ready" or self.source is None:
            said = ("the embedder waits for the model server's next load" if self.embed_on is None
                    else "the embedder is off for this session")
            raise Failure("unreachable", said + (f" ({self.embed_why})" if self.embed_why else ""))   # (f784) said by the decision
        emb = self.embed                                # (f522) read once: a restart or a close may change it meanwhile
        try:
            return self.source.embed(texts)
        except Failure as f:
            if f.kind != "unreachable" or emb is None or self._stopping.is_set() or not emb.gone():
                raise
            with self._lock:
                if self._closed or self._stopping.is_set():
                    raise                               # the game is closing: its embedder's end is no death, and nothing restarts
                if self.state == "failed" or self.embed_on is None:
                    raise                               # (f784) the runtime stopped it, or the next load decides it: no death
                if self.embed is emb:                   # another call may have restarted it already
                    self._crash_note(emb)
                    if self.embed_restarts_left > 0:
                        self.embed_restarts_left -= 1
                        self._start_embed()
                    else:
                        self.embed_state, self.embed_why = "failed", "its server stopped again after its restart"
                        self.embed_on = False
                        self.source.embed_server = None
                        self._note_line("the embedder's server stopped again after its restart: embeddings are off for this session")
                        if self.chat is not None:
                            self._write_run_files()     # the run files name the embedder no more
            if self.embed_state == "ready" and not self._stopping.is_set():
                return self.source.embed(texts)
            raise

    def _tail(self, child: Child, n: int = 4000) -> str:
        return child.text(n, settle=not child.alive())

    def _phase(self, child: Child) -> float:
        text = child.text()
        got = 0.0
        for marker, at in PHASES:
            if marker in text:
                got = max(got, at)
        return got

    def load(self, progress=None) -> None:
        """Start the chat server and wait until it is ready; progress(fraction) only ever rises, and ends at 1.0."""
        if no_server():
            raise NoServer("MERAVIA_NO_SERVER is set: no model server is started")
        with self._lock:
            if self.state == "ready":
                return
            if self._closed:
                self.embed_on, self.embed_state, self.embed_why = None, "not_started", ""   # a new session: decided again
            self._closed = False
            self._stopping.clear()
            self._load(progress)

    def _load(self, progress=None) -> None:
        """The load itself, the lock held: (f522) a restart calls this, never load(), so a close that came meanwhile is never undone."""
        self.state = "loading"
        shown = [0.0]

        def tell(x):
            if progress is not None and x > shown[0]:
                shown[0] = x
                progress(x)
        try:
            stop_stale(self.run_dir, self.runtime, keep=[c.proc.pid for c in (self.chat, self.embed) if c is not None and c.alive()])
            exe = self.exe()
            self.facts_["devices"] = self._listed.get(self.build) or self.devices(exe)     # read once a load
            self._listed = {}
            from llm import launch
            found = [d for d in launch.parse_devices(self.facts_["devices"]) if d["api"] == self.build]
            self.device = next((d for d in found if d["id"] == self.device_id), None) or (max(found, key=lambda d: d["mib"]) if found else None)
            tell(0.02)
            self.chat = self._spawn_chat()
            self._write_run_files()
            limit = float((self.cfg.get("server") or {}).get("start_seconds") or 300)
            server = llama.Server(self.chat.port, self.chat.key)
            start = time.monotonic()
            binds = 0
            while True:
                if self._stopping.is_set():
                    raise Failure("unreachable", _CLOSING)
                if not self.chat.alive():
                    if self._stopping.is_set():
                        raise Failure("unreachable", _CLOSING)
                    if "couldn't bind" in self._tail(self.chat) and binds < 3:
                        binds += 1                  # the port was taken between choosing it and binding it: another, never a failed load
                        self.chat = self._spawn_chat()
                        self._write_run_files()
                        server = llama.Server(self.chat.port, self.chat.key)
                        continue
                    self._crash_note(self.chat)
                    raise Failure("unreachable", "llama-server ended while it loaded")
                h = server.health()
                if h == "ready":
                    break
                if time.monotonic() - start > limit:
                    raise Failure("loading", f"the model was still loading after {int(limit)} s")
                tell(self._phase(self.chat))
                time.sleep(0.1)
            self._props(server)
            s = self.cfg.get("server") or {}
            emb_srv = (llama.Server(self.embed.port, self.embed.key)
                       if self.embed_on and self.embed is not None and self.embed.alive() and self.embed_state == "ready" else None)
            machine = {"slot_ctx": self.facts_["slot_ctx"], "slots": slot_map(s)}       # (f536) the slot by task, the understanding's apart
            if self.adapters:
                machine["lora"] = {a.stem: i for i, a in enumerate(self.adapters)}    # (f529) each voice's adapter, by the server's numbering
            self.source = llama.LlamaServer(server, emb_srv, machine=machine,
                                            worker=self.worker or worker_mod.Worker(int(s.get("max_cancels", 3)),
                                                                                    float(s.get("resume_idle_seconds", 2)),
                                                                                    max_wait=float(s.get("max_wait_seconds", 120))))
            self.worker = self.source.worker               # (f523) one worker for the session, kept across a restart
            self._write_run_files()
            tell(0.97)
            if self.embed_on is None:
                self._start_embed()                        # (f784) a load that gets this far decides; a restart keeps the decision
            if self._stopping.is_set():
                raise Failure("unreachable", _CLOSING)
            from llm import launch
            c = launch.classify(self.build, self.device, self.facts_.get("offloaded"), self.cfg)    # (f526) the machine's class
            self.facts_.update({"class": c["class"], "slow": c["slow"], "device": c["device"], "class_why": c["why"]})
            launch.apply_slow(c["slow"], self.cfg, self.source)     # below the minimum: the time limits lifted, the pricing kept
            self.state = "ready"
            tell(1.0)
            if self.on_ready is not None:
                try:
                    self.on_ready(dict(self.facts()))
                except Exception:
                    pass
        except BaseException:
            self.state = "failed"
            self._stop_children()
            if self.embed_on:                          # (f784) stopped with the chat server, no failure of its own: decided again
                self.embed_state, self.embed_why, self.embed_on = "not_started", "the model server stopped", None
            elif self.embed_state in ("ready", "loading"):
                self.embed_state, self.embed_why, self.embed_on = "failed", "the model server stopped", False
            raise

    def _props(self, server: llama.Server) -> None:
        want = int((self.cfg.get("server") or {}).get("slot_ctx") or 0)
        status, payload, _, _ = server.request("GET", "/props", None, 10.0)
        settings_ = (payload or {}).get("default_generation_settings") or {} if isinstance(payload, dict) else {}
        granted = int(settings_.get("n_ctx") or 0)
        self.facts_.update(slot_ctx=granted or want, slots=(payload or {}).get("total_slots") if isinstance(payload, dict) else None,
                           build=self.build, offloaded=self._offloaded())
        if granted and granted < want:
            raise Failure("too_big", f"the model server granted {granted} tokens a slot, under the {want} the game needs: "
                                     "the card's memory is too small for the context")

    def _offloaded(self) -> str | None:
        m = re.findall(r"offloaded (\d+)/(\d+) layers to GPU", self.chat.text()) if self.chat else []
        return f"{m[0][0]}/{m[0][1]}" if m else None        # (f524's review) the chat model's, loaded first; the draft's comes after

    def _note_line(self, text: str) -> None:
        from engine import crashlog
        crashlog.note("llama-server", text, to=self.logs / "crash.log")

    def _crash_note(self, child: Child) -> None:
        """(f522) One crash.log entry in that file's own form (so it is counted and trimmed as one), with the tail of what it said."""
        from engine import crashlog
        crashlog.note("llama-server", f"llama-server ({child.name}) ended with code {child.proc.poll()}\n{self._tail(child, 3000)}",
                      to=self.logs / "crash.log")

    # -- calls, restarts
    def chat_call(self, req, deadline=None):
        """A chat through the server; a server found gone is restarted once (this call one failed try), a second death is 'failed'."""
        src = self.source
        if self.state != "ready" or src is None:
            try:
                if self.state in ("loading", "restarting"):
                    self._wait_ready()
                    src = self.source
                else:
                    raise Failure("unreachable", f"the model server is {self.state}")
            except Failure:
                from llm import backend
                if (self.on_failed is None or self._closed or self._stopping.is_set() or backend.current_lane() != "foreground"
                        or not self.on_failed()):
                    raise                                   # (f526's review) else the page was shown and the server is ready again
                src = self.source
        chat = self.chat                                # (f522) read once: a restart or a close may change it meanwhile
        try:
            return src.chat(req, deadline=deadline)
        except Failure as f:
            if f.kind == "unreachable" and chat is not None and not self._stopping.is_set() and chat.gone():
                self._died(chat)
            raise

    def _wait_ready(self, limit: float = 600.0) -> None:
        start = time.monotonic()
        if self.on_wait is not None:                    # (f526) the loading line, once, as this call starts to wait
            try:
                self.on_wait()
            except Exception:
                pass
        while self.state in ("loading", "restarting") and not self._stopping.is_set() and time.monotonic() - start < limit:
            time.sleep(0.1)
        if self.state != "ready" or self._stopping.is_set():
            raise Failure("unreachable", f"the model server is {self.state}")

    def _died(self, chat: Child | None = None) -> None:
        """A chat server found gone: started again once, the next death 'failed'. (f522) Never after a close (the game closing ends its
        server; that is no death, and nothing is started after it), and once only for one death however many calls found it."""
        with self._lock:
            if self._closed or self._stopping.is_set():
                return
            if self.chat is None or (chat is not None and self.chat is not chat) or self.chat.alive():
                return
            self._crash_note(self.chat)
            if self.restarts_left <= 0:
                self.state = "failed"
                self._remove_run_files()
                return
            self.restarts_left -= 1
            self.state = "restarting"          # a call made meanwhile waits for the new server (chat_call), as during a load
            self.chat = None
            try:
                self._load()
            except Exception:
                self.state = "failed"

    # -- stopping
    def _stop(self, c: Child | None) -> None:
        if c is None or not c.alive():
            return
        try:
            if os.name == "nt":
                c.proc.terminate()
            else:
                os.killpg(c.proc.pid, signal.SIGTERM)
        except OSError:
            pass
        try:
            c.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                c.proc.kill()
                c.proc.wait(timeout=5)
            except (OSError, subprocess.SubprocessError):
                pass

    def _stop_children(self) -> None:
        self._stop(self.chat)
        self._stop(self.embed)
        self._remove_run_files()

    def close(self) -> None:
        """Cancel the calls in flight, stop every child, take the run files away. Safe to call twice, and from any thread. (f522) It may
        come while a load or a restart runs: the close is marked and the children stopped before the lock is waited for, so the load
        ends at once rather than holding the close (and the closed window's process) until it finishes, and nothing starts after it.
        (f783) Each stage runs whatever the one before it did, and the first error is raised once the last has run (crashlog.run_every):
        a source whose close raises still leaves no server running and no run files behind."""
        from engine import crashlog
        self._stopping.set()

        def calls() -> None:
            src = self.source
            if src is not None:
                src.close()                             # the calls in flight cancelled, and (f523) none left waiting for the card

        def servers() -> None:
            for c in (self.chat, self.embed):
                self._stop(c)

        def settled() -> None:
            with self._lock:
                if self._closed:
                    return
                self._closed = True
                self._stop_children()
                self.chat = self.embed = None
                from engine import budget
                budget.SLOW = False                     # (f526) the slow machine's lifted limits go with its server
                self.worker = None                      # a load after a close starts with a worker of its own
                if self.source is not None:
                    self.source.embed_server = None
                if self.state != "failed":
                    self.state = "not_started"
        crashlog.run_every("closing the model server", ("its calls", calls), ("its servers", servers), ("its run files and state", settled))

    def facts(self) -> dict:
        """What this machine runs, final once a load is: (f524) whether there is an embedder is decided at the load and holds until a
        failed load stops it with the chat server (f784), when the next load (Try again, Play slowly) decides it again; read while
        undecided, it would be a guess, so it is refused. A restart of the chat server keeps the decision (the embedder's own server goes
        on), so the facts are answered through it. While the runtime is failed there is no embedder."""
        if self.state in ("loading", "restarting") and self.embed_on is None:
            raise NotFinal("the model server's facts are read before its load is final")
        return {"source": "llama-server", "model": config.MODEL, "embed_model": config.EMBED_MODEL,
                "embedder": self.embed_on is True and self.state != "failed",   # (f784) none while failed: a call would end it for good
                "embed_failure": self.embed_why, "state": self.state, **self.facts_}


class Managed:
    """The runtime as a source on the interface (llm/backend.py): its calls go to the server it started, its close stops it."""

    name = "llama-server"

    def __init__(self, rt: Runtime):
        self.rt = rt

    def chat(self, req, deadline=None):
        return self.rt.chat_call(req, deadline)

    def embed(self, texts):
        return self.rt.embed_call(texts)

    def load(self, progress=None):
        self.rt.load(progress)

    def close(self):
        self.rt.close()

    def state(self):
        return self.rt.state

    def facts(self):
        return self.rt.facts()

    def cancel(self, thread_ident=None):
        return self.rt.source.cancel(thread_ident) if self.rt.source is not None else 0

    def promote(self, thread):
        if self.rt.source is not None:
            self.rt.source.promote(thread)

    def cancel_session(self, key):
        return self.rt.source.cancel_session(key) if self.rt.source is not None else 0

    def reopen_session(self, key):
        if self.rt.source is not None:
            self.rt.source.reopen_session(key)


# ------------------------------------------------------------------ the game's own server (main.py: the default start since f528)

# The two lines a player could see from here, kept for a tree without data/rules/launch.yaml (the owner's lines, f527); with the file
# there, llm/launch.py says its lines instead (line("already_open"), line("could_not_wake")).
ALREADY_OPEN = "Meravia is already open in another window."
COULD_NOT_WAKE = "The game could not start its model ({why}). The details are in logs/llama-server.log."

_GAME: dict = {}


def start_for_game(progress=None, say=print, on_failed=None) -> bool:
    """main.py's start: the lock, the files checked, the server loaded and made the interface's source. False (with one plain line said)
    when another game holds the lock or the server could not start; the game then ends."""
    from llm import backend
    lock = GameLock()
    try:
        held = lock.acquire()
    except OSError as e:                               # (f522) the run folder cannot be written: the plain line, never the crash screen
        say(COULD_NOT_WAKE.format(why=f"the folder run/ could not be written ({e})"))
        return False
    if not held:
        say(ALREADY_OPEN)
        return False
    problems = runtime_problems(check_files=True)
    if problems:
        lock.release()
        say(COULD_NOT_WAKE.format(why="; ".join(problems[:3])))
        return False
    rt = Runtime()
    rt.on_failed = on_failed
    try:
        rt.load(progress)
    except Exception as e:                             # (f522) any launch error is the plain line, the lock let go, the details kept
        if isinstance(e, (Failure, NoServer)):
            why = (e.detail or e.kind) if isinstance(e, Failure) else str(e)
        else:
            from engine import crashlog
            crashlog.record(e, "starting the model server")
            why = f"{type(e).__name__}: {e}"
        rt.close()
        lock.release()
        say(COULD_NOT_WAKE.format(why=why))
        return False
    _GAME.update(rt=rt, lock=lock, undo=backend.use(Managed(rt)))
    import atexit
    atexit.register(stop_for_game)
    return True


def wake_again() -> bool:
    """(f961) An on_failed for a host with nobody at the PC to press Try again (launch.Screen.recover): the game's failed server is loaded
    once more by the call that found it so. True when it can answer."""
    from engine import crashlog
    rt = _GAME.get("rt")
    if rt is not None and rt.state == "failed":
        with crashlog.carried("loading the model server again"):
            rt.load()
    return rt is not None and rt.state != "failed"


def stop_for_game() -> None:
    """Stop the game's server and let the lock go: safe to call twice, and from atexit, main's finally and an update's exit alike.
    (f783) Each stage runs whatever the one before it did (crashlog.run_every): a server whose close raises never leaves the lock held."""
    from engine import crashlog
    rt, lock, undo = _GAME.pop("rt", None), _GAME.pop("lock", None), _GAME.pop("undo", None)

    def server() -> None:
        if rt is not None:
            rt.close()

    def source() -> None:
        if undo is not None:
            undo()

    def let_go() -> None:
        if lock is not None:
            lock.release()
    crashlog.run_every("stopping the game's model server", ("the model server", server), ("the interface's source", source),
                       ("the lock", let_go))
