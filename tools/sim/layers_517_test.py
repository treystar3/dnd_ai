"""(f517) The recorder, the night's counter and the window's busy light are layers of the game's own model interface, and a recording
whose calls overlapped is refused.

- The three layers, put on in every order and taken off in every order, leave none behind, and nest by rank (the recorder outermost).
- A recorded row is byte for byte the row the client patch wrote: the three kept recordings, made again in their own processes at
  the prices each one's meta carries (f811, tools/rerun.py prices_of, as a re-bless makes them), give the same rows (their time
  aside), turns and inputs, and stub_fight does so from a card profile set to other speeds first; the old client's own answer fields (done_reason, the raw token counts, the cached
  prompt tokens) and its errors are kept as they were; a cancelled call writes no row.
- The player's side deciding its line, and a closed session's thread, pass unrecorded, and are never counted as an overlap.
- Two recorded calls on their way at once: the second is marked, meta.json counts it, and tools/rerun.py refuses the recording; once
  both are done, the next call is not marked. A recorder closed while a call is on its way writes nothing after it.
- The busy light lights for a foreground chat and for the model's warm-up, never for an embedding or a background call.
- The night's counter counts the game's chats and embeds, `main` still meaning the main thread, and never the warm-up.

Run: python tools/sim/layers_517_test.py"""
# suite: serial (f717)

import itertools
import json
import os
import shutil
import subprocess
import sys
import threading
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.chdir(ROOT)
import simlib
stub = simlib.Stub("warrior", 17)
simlib.install(stub)
simlib.quiet_console()

from pydantic import create_model

import config
from engine import recording
from llm import backend
from llm.errors import Cancelled, Failure
from llm.sampling import Sampling
from storage.campaign import CampaignStore
from ui import console

bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


BASE = Path("saves/layers_517")
shutil.rmtree(BASE, ignore_errors=True)
BASE.mkdir(parents=True)
config.LOG_PATH = str(BASE / "llm_calls.jsonl")
Read = create_model("Read", x=(str, ""))


def chat(title="Read", messages=None):
    return backend.chat(messages or [{"role": "user", "content": title}], create_model(title, x=(str, "")), Sampling(0.5), 50)


def rows(folder) -> list:
    return recording.read_calls(folder)


shutil.rmtree("saves/layers_517_store", ignore_errors=True)
store = CampaignStore.open_or_create("layers_517_store")
n_rec = itertools.count()


def recorder():
    return recording.Recorder(store, folder=BASE / f"rec{next(n_rec)}")


def night_dir(name):
    d = BASE / name
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---- 1. the three layers in every order, on and off
from ui.gui.bridge import Bridge
import nightrun
import rerun
CONSOLE = {k: console.now(k) for k in console.NAMES}
src0 = backend.source()                                  # (f518) the source answering (the stub's stand-in)
orders_ok, nest_ok, own_ok, combos = True, True, True, 0
for on in itertools.permutations(("recorder", "counter", "busy")):
    for off in itertools.permutations(("recorder", "counter", "busy")):
        combos += 1
        rec, bridge, run = recorder(), Bridge(), nightrun.Run(night_dir("night"), 1, 1, live=False)
        put = {"recorder": lambda: rec.install(), "counter": lambda: run.install_client(), "busy": lambda: bridge.install()}
        take = {"recorder": rec.close, "counter": lambda: run.unwrap(), "busy": bridge.uninstall}
        for name in on:
            put[name]()
        got = backend.layers()
        nest_ok &= got == [rec._layer, got[1], bridge.busy_layer] and len(got) == 3
        left = {"recorder": rec._layer, "counter": got[1], "busy": bridge.busy_layer}
        for name in off:
            take[name]()
            left.pop(name)
            own_ok &= backend.layers() == [left[n] for n in ("recorder", "counter", "busy") if n in left]   # its own, and only it
        orders_ok &= backend.layers() == [] and backend.source() is src0
        for k, v in CONSOLE.items():
            console.put(k, v)                       # what answered on the terminal's channel before, put back (not this test's)
        sys.stdout = sys.__stdout__
check(f"the three layers put on in every order and taken off in every order leave none, the source untouched and the client never reached "
      f"({combos} orders)", orders_ok and combos == 36 and isinstance(src0, backend.StandIn) and src0.name == "stub", (src0, combos))
check("...each taking off exactly its own layer, the others left in their order", own_ok)
check("...and while all three are on they nest by rank: the recorder outermost, then the night's counter, then the busy light", nest_ok)

# ---- 2. the row form: the three kept recordings, made again in their own processes
CHILD = r'''
import json, os, shutil, sys
from pathlib import Path
ROOT = Path(sys.argv[1]); name = sys.argv[2]; W = Path(sys.argv[3]).resolve(); ODD = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
os.chdir(ROOT); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import nightrun, rerun, config
from engine import budget
budget.PROFILE.update(ODD)                     # (f811) whatever the card profile says before, the kept prices govern the re-make
before = dict(budget.PROFILE)
W.mkdir(parents=True, exist_ok=True)
for attr, fn in (("LOG_PATH", "llm_calls.jsonl"), ("TURN_LOG_PATH", "turns_log.jsonl"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                 ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl"), ("CRASH_LOG_PATH", "crash.log")):
    setattr(config, attr, str(W / fn))
config.AUDIT_LOG = config.REFUSALS_LOG = False
import storage.campaign as sc
sc.SAVES_DIR = W / "saves"
from engine import recording
recording.FOLDER = W / "recordings"
rerun.ROOT = W
folder = W / "rec"
shutil.rmtree(folder, ignore_errors=True)
kept = ROOT / "data/replay/sessions" / name
kept_meta = json.loads((kept / "meta.json").read_text())
with budget.priced(**rerun.prices_of(kept_meta)), rerun.ruling_protocol(kept_meta):
    if name == "stub_short":
        rerun.make_stub_recording(folder, 40)
    else:
        import importlib.util
        spec = importlib.util.spec_from_file_location("script_" + name, ROOT / "data/replay/scripts" / (name + ".py"))
        script = importlib.util.module_from_spec(spec); spec.loader.exec_module(script)
        script.record(folder, W)
def masked(r):
    r = dict(r); r.pop("seconds", None)
    return json.dumps(r, ensure_ascii=False, default=str)
old, new = recording.read_calls(kept), recording.read_calls(folder)
differ = [i for i, (a, b) in enumerate(zip(old, new)) if masked(a) != masked(b)]
turns = lambda p: (p / "turns.jsonl").read_text(encoding="utf-8")
inputs = lambda p: [l for l in (p / "inputs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
om, nm = json.loads((kept / "meta.json").read_text()), json.loads((folder / "meta.json").read_text())
print(json.dumps({"rows": [len(old), len(new)], "differ": differ[:10], "turns": turns(kept) == turns(folder),
                  "inputs": inputs(kept) == inputs(folder),
                  "meta_keys": [k for k in nm if k not in ("overlapped", "budget_cached")] == [k for k in om if k not in ("overlapped", "budget_cached")]
                               and list(nm)[-1:] == ["overlapped"] and nm.get("budget_cached") is True,      # (f538) a fresh recording says how it priced
                  "overlapped": nm.get("overlapped"),
                  "meta_moved": [k for k in om if om[k] != nm.get(k) and k not in ("made", "commit", "save")],
                  "put_back": dict(budget.PROFILE) == before}))
'''
env = dict(os.environ, MERAVIA_NO_SERVER="1", PYTHONHASHSEED="1")
ODD = {"read_tps": 333.3, "write_tps": 77.7, "embed_seconds_per_text": 0.042}     # (f811) neither a kept recording's speeds nor the card's
for name, odd in (("stub_short", None), ("stub_party", None), ("stub_fight", None), ("stub_fight", ODD)):
    r = subprocess.run([sys.executable, "-c", CHILD, str(ROOT), name, str(BASE / f"re_{name}{'_odd' if odd else ''}")]
                       + ([json.dumps(odd)] if odd else []), cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    try:
        got = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        got = {"error": (r.stdout + r.stderr)[-800:]}
    how = " from a card profile of other speeds" if odd else ""
    check(f"{name}, recorded again through the layer{how}, is the kept recording row for row (time aside), turn for turn and input for input",
          got.get("rows", [0, 1])[0] == got.get("rows", [0, 1])[1] and got.get("differ") == [] and got.get("turns") and got.get("inputs"), got)
    check(f"...its meta the same keys and values (the prices among them), with overlapped 0 at the end, and the card profile put back after",
          got.get("meta_keys") and got.get("overlapped") == 0 and got.get("meta_moved") == [] and got.get("put_back"), got)

# ---- 3. a stand-in's answer fields and errors, through the layer, as the client patch wrote them


class Answer:
    def __init__(self, **extra):
        self.message = types.SimpleNamespace(content='{"x": "ok"}')
        self.__dict__.update(extra)


ANSWERED = []


def one_row(chat_fn, title="Read"):
    held = simlib.stand_in(chat=chat_fn, embed=None)        # (f518) the old client's answer (or error), from a stand-in source
    rec = recorder().install()
    try:
        try:
            chat(title)
        except BaseException as e:
            pass
    finally:
        rec.close()
        held()
    ANSWERED.append((title, dict(held.src.calls), held.live()))
    rs = rows(rec.dir)
    return rs, json.loads((rec.dir / "meta.json").read_text())


rs, _ = one_row(lambda **k: Answer(done_reason=None, usage={"prompt": 812, "out": 40, "read_ms": 123, "write_ms": 10, "load_ms": 0,
                                                           "total_ms": 0, "cached": 300}))
check("(f527) an answer's counts are kept in the interface's form (usage: tokens and milliseconds, the cached prompt tokens), a done_reason "
      "of None as 'stop'", len(rs) == 1 and rs[0]["finish"] == "stop" and rs[0]["usage"] == {"prompt": 812, "out": 40, "read_ms": 123,
                                                                                             "write_ms": 10, "load_ms": 0, "total_ms": 0, "cached": 300}
      and rs[0]["answer"] == '{"x": "ok"}', rs)
received = []
rs, _ = one_row(lambda **k: (received.append(k), Answer())[1])
check("...and an answer with no done_reason at all recorded as 'stop', with no counts", len(rs) == 1 and rs[0]["finish"] == "stop"
      and rs[0]["usage"] == {}, rs)
check("...its row in the neutral order", list(rs[0]) == ["i", "input", "kind", "title", "req", "task", "request", "op", "need",
                                                       "seconds", "answer", "finish", "usage"], list(rs[0]))
k = received[0]
check("...its request the neutral form of what the stand-in was asked (the same messages, the schema's title) and its fingerprint that form's",
      len(received) == 1 and rs[0]["request"]["messages"] == k["messages"] and rs[0]["request"]["schema"] == k["format"]["title"]
      and rs[0]["title"] == k["format"]["title"] and set(rs[0]["request"]) == {"model", "messages", "schema", "schema_sha", "sampling", "max_tokens", "think", "voice"}
      and rs[0]["req"] == recording.request_hash(rs[0]["request"]) and "num_thread" not in json.dumps(rs[0]["request"]), (rs[0]["request"], k))


def down(**k):
    raise ConnectionError("the model server cannot be reached")


rs, _ = one_row(down)
check("(f527) a failed call's row holds the interface's own kind and the detail, not the old client's error",
      len(rs) == 1 and rs[0]["error"] == {"kind": "server", "detail": "the model server cannot be reached"} and list(rs[0])[-2:] == ["error", "seconds"], rs)
rs, _ = one_row(lambda **k: (_ for _ in ()).throw(Failure("deadline", "the deadline cut it")))     # (f532) a source's own deadline
check("...a timeout as a deadline", len(rs) == 1 and rs[0]["error"] == {"kind": "deadline", "detail": "the deadline cut it"}, rs)
check("...each of those four calls answered (or failed) by its stand-in, once, and each stand-in taken away after",
      len(ANSWERED) == 4 and all(calls == {t: 1} and not live for t, calls, live in ANSWERED), ANSWERED)


class Shape:
    name = "shape"

    def __init__(self, how):
        self.how = how

    def chat(self, req, deadline=None):
        if self.how == "failure":
            raise Failure("cancelled", "closing")
        if self.how == "raised":
            raise Cancelled("closing")
        return backend.Reply(text="", finish="cancelled")


for how in ("failure", "raised", "finish"):
    rec = recorder().install()
    undo = backend.use(Shape(how))
    try:
        try:
            chat()
        except Cancelled:
            pass
        undo()
        chat()
    finally:
        rec.close()
    rs = rows(rec.dir)
    check(f"a cancelled call ({how}) writes no row: the next call's row follows with its number, a gap the replayer accepts",
          [r["i"] for r in rs] == [1] and rerun.refusal(json.loads((rec.dir / "meta.json").read_text()), rs) == "", rs)

held = simlib.stand_in(embed=lambda **k: {"embeddings": [[1.0, 0.0] for _ in k["input"]]})    # (f518) the stub, with an embedder
rec = recorder().install()
try:
    backend.embed(["clustering: a gate", "clustering: a road"])
finally:
    rec.close()
    held()
rs = rows(rec.dir)
check("an embedding's row: the neutral request (the embedding model's id and the texts), its fingerprint, the vectors, in order",
      len(rs) == 1 and rs[0]["request"] == {"model": config.EMBED_MODEL, "input": ["clustering: a gate", "clustering: a road"]}
      and rs[0]["req"] == recording.request_hash(rs[0]["request"])
      and rs[0]["answer"] == {"embeddings": [[1.0, 0.0], [1.0, 0.0]]} and rs[0]["need"] == "embed" and rs[0]["title"] == ""
      and list(rs[0]) == ["i", "input", "kind", "title", "req", "task", "request", "op", "need", "seconds", "answer"], rs)

# ---- 4. the player's side and a closed session's thread pass unrecorded, and never count as an overlap; two recorded calls do


class Gate:
    """A source whose calls of a title wait until let go, so two calls can be made to be on their way at once."""
    name = "gate"

    def __init__(self):
        self.started, self.go = threading.Event(), threading.Event()

    def chat(self, req, deadline=None):
        title = req.schema.model_json_schema().get("title")
        if title == "Slow":
            self.started.set()
            self.go.wait(10)
        if title == "Boom":
            raise RuntimeError("the call fell over")
        return backend.Reply(text='{"x": "ok"}')


def background(title="Slow"):
    t = threading.Thread(target=lambda: chat(title))
    t.start()
    return t


real_ask = console.now("ask")


def ask(*a, **k):
    chat("PlayerLine")                                   # the player's side deciding its line, while the people are written
    return "I look around."


console.put("ask", ask)                                        # the recorder wraps the console's ask, which marks the asking thread
gate = Gate()
undo = backend.use(gate)
rec = recorder().install()
t = background()
gate.started.wait(5)
console.ask(main=True)
orphan_thread = threading.Thread(target=lambda: chat("Orphaned"))
recording.orphan([orphan_thread])
orphan_thread.start()
orphan_thread.join(5)
gate.go.set()
t.join(5)
chat("After")
rec.close()
undo()
console.put("ask", real_ask)
rs = rows(rec.dir)
meta = json.loads((rec.dir / "meta.json").read_text())
titles = [r["title"] for r in rs]
check("the player's side deciding its line, and a closed session's thread, pass unrecorded while a recorded call is on its way",
      "PlayerLine" not in titles and "Orphaned" not in titles and titles == ["Slow", "After"], titles)
check("...and neither is an overlap: nothing marked, meta.json counts 0, the replayer takes it", not any(r.get("overlap") for r in rs)
      and meta.get("overlapped") == 0 and rerun.refusal(meta, rs) == "", (meta.get("overlapped"), rs))
recording.ORPHANS.discard(orphan_thread)

gate = Gate()
undo = backend.use(gate)
rec = recorder().install()
t = background()
gate.started.wait(5)
chat("Second")
try:
    chat("Boom")
except Exception:
    pass
gate.go.set()
t.join(5)
chat("Later")
rec.close()
undo()
rs = rows(rec.dir)
meta = json.loads((rec.dir / "meta.json").read_text())
marked = [r["title"] for r in rs if r.get("overlap")]
check("two recorded calls on their way at once: the second is marked, and one that failed meanwhile too, keeping its error",
      sorted(marked) == ["Boom", "Second"] and next(r for r in rs if r["title"] == "Boom")["error"] == {"kind": "server", "detail": "RuntimeError: the call fell over"}, rs)
check("...meta.json counts them", meta.get("overlapped") == 2, meta.get("overlapped"))
check("...once both are done the next call is not marked", next(r for r in rs if r["title"] == "Later").get("overlap") is None)
try:
    rerun.load(rec.dir)
    refused = ""
except rerun.Unreplayable as e:
    refused = str(e)
check("...and the replayer refuses the recording, saying why", "overlapped" in refused, refused)
import contextlib
import io
rec_over = rec.dir
timed = rec_over / "timed.jsonl"
timed.write_text('{"i": 0, "kept": true}\n', encoding="utf-8")


def cli(*args):
    argv, sys.argv = sys.argv, ["rerun.py", *args]
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rc = rerun.main()
    finally:
        sys.argv = argv
    return rc, out.getvalue()


rc, said = cli(str(rec_over))
check("...from the command line too: it says why and exits 2", rc == 2 and said.startswith("refused:") and "overlapped" in said, (rc, said))
rc, said = cli(str(rec_over), "--time", "http://127.0.0.1:9")
check("...and with --time it refuses before it opens anything for writing: the recording's timings are kept",
      rc == 2 and timed.read_text(encoding="utf-8") == '{"i": 0, "kept": true}\n', (rc, said, timed.read_text(encoding="utf-8")))
check("...as it refuses one whose calls are out of their order", "out of their order" in rerun.refusal({}, [{"i": 0}, {"i": 2}, {"i": 1}]))
check("...while a recording made before f517 (no overlapped key, as the kept ones) or by hand ({seed: 1}) is taken",
      rerun.refusal({"seed": 1}, [{"i": 0}]) == "" and rerun.refusal({}, [{"i": 0}, {"i": 1}]) == "")

gate = Gate()
undo = backend.use(gate)
rec = recorder().install()
late = {}


def late_call():
    try:
        late["reply"] = chat("Slow")
    except BaseException as e:
        late["error"] = e


t = threading.Thread(target=late_call)
t.start()
gate.started.wait(5)
rec.close()
gate.go.set()
t.join(5)
undo()
check("a recorder closed while a call is on its way writes nothing after it: the call gets its answer, the file stays whole, no row",
      not t.is_alive() and isinstance(late.get("reply"), backend.Reply) and "error" not in late and rows(rec.dir) == []
      and json.loads((rec.dir / "meta.json").read_text()).get("overlapped") == 0, late)

# ---- 4b. through all three layers, a failed call's exception reaches the caller as the very same object
very = {"raised": RuntimeError("the source fell over"), "failure": Failure("server", "down", legacy=("ConnectionError", "down"))}


class Raises:
    name = "raises"

    def __init__(self, e):
        self.e = e

    def chat(self, req, deadline=None):
        raise self.e


same = []
for label, e in very.items():
    rec, bridge, run = recorder(), Bridge(), nightrun.Run(night_dir("night3"), 1, 1, live=False)
    rec.install(); run.install_client(); bridge.install()
    undo = backend.use(Raises(e))
    try:
        chat()
        caught = None
    except BaseException as x:
        caught = x
    finally:
        undo(); bridge.uninstall(); run.unwrap(); rec.close()
        for k, v in CONSOLE.items():
            console.put(k, v)
        sys.stdout = sys.__stdout__
    same.append(caught is e)
check("through the recorder, the counter and the busy light, a failed call's exception is the very one the source raised", all(same) and len(same) == 2, same)

# ---- 5. the busy light
events = []
bridge = Bridge()
bridge.busy = lambda on: events.append(on)
bridge.install()
undo = backend.use(Gate())
chat("Foreground")
lit_chat = list(events)
events.clear()
undo()
held = simlib.stand_in(embed=lambda **k: {"embeddings": [[1.0] for _ in k["input"]]})
vec_embed = backend.embed(["clustering: a gate"])
held()
lit_embed = list(events)
undo = backend.use(Gate())
events.clear()
with backend.lane("background"):
    chat("Background")
lit_background = list(events)
events.clear()
backend.loading(lambda: None)
lit_load = list(events)
undo()
bridge.uninstall()
for k, v in CONSOLE.items():
    console.put(k, v)
sys.stdout = sys.__stdout__
check("the busy light lights for a foreground chat, on then off", lit_chat == [True, False], lit_chat)
check("...never for an embedding (which was made, through the layer)", lit_embed == [] and vec_embed.vectors == [[1.0]] and held.src.calls == {"": 1},
      (lit_embed, vec_embed, dict(held.src.calls)))
check("...never for a call in the background lane (the lanes f523 names)", lit_background == [], lit_background)
check("...and for the model's warm-up at the home page, as when it patched the client", lit_load == [True, False], lit_load)
check("...and the server's load goes through the layers (llm/llama.py LlamaServer.load is the loading one)", "backend.loading(" in
      (ROOT / "llm/llama.py").read_text(encoding="utf-8"))

# ---- 6. the night's counter
run = nightrun.Run(night_dir("night2"), 1, 1, live=False)
handle = run.install_client()
undo = backend.use(Gate())
chat("Counted")
other = threading.Thread(target=lambda: chat("Elsewhere"))
other.start()
other.join(5)
backend.loading(lambda: None)
undo()
held = simlib.stand_in(embed=lambda **k: {"embeddings": [[1.0] for _ in k["input"]]})
backend.embed(["clustering: a", "clustering: b"])
held()
handle()
calls = [(c["kind"], c["schema"], c["main"]) for c in run.calls]
check("the night's counter counts the game's chats and embeds, `main` still the main thread, and never the warm-up",
      calls == [("chat", "Counted", True), ("chat", "Elsewhere", False), ("embed", "", True)] and run.calls[-1]["texts"] == 2, run.calls)
check("...and its handle takes it off", backend.layers() == [], backend.layers())

store.close()
shutil.rmtree("saves/layers_517_store", ignore_errors=True)
shutil.rmtree(BASE, ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
