"""(f945) The fake model server's shared logs lose no record. The launchers of tools/sim/fake_runtime.py append a record to
FAKE_ARGV (one per launch) and to FAKE_BODIES (one per request). On Windows separate processes appending at the same moment could
choose the same offset and overwrite each other (four writers kept 803 of 1,000 records in a trial), so a test that counts those
records failed for nothing when fake launchers ran side by side in a parallel suite. Every append now goes through one helper,
fake_runtime.append_record, under an operating-system lock.
- eight processes, 125 records each, released together once every one is ready, append the argv kind of record (a list) to one file: all 1,000 lines are there, each one
  parses as JSON, and each writer's records are all present;
- the same for the bodies kind (a dict with a path and a body), a different shape and size;
- no single append waits more than half a second, and a reader reads the whole file again and again while the writers append
  and is never refused (the lock sits on a byte far past the data, as a locked byte cannot be read on Windows);
- the file's form is kept: one JSON text per line, ending in a newline, no carriage return;
- the launcher's source writes both logs through the helper and opens no log for plain appending.
The same writers with a plain open-append (the bodies kind) are run once for the record and only printed (the loss depends on timing).
Run: python tools/sim/fake_log_lock_945_test.py"""
import json
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

SIM = Path(__file__).resolve().parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM.parents[1]))

WRITERS, EACH = 8, 125
SLOWEST = 0.5                                        # no single append may wait longer than this (LK_LOCK waited a second)
bad = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


WRITER = '''
import json, sys, os, time
sys.path.insert(0, sys.argv[1])
mode, path, kind, tag, n, go, ready, stats = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), sys.argv[7], sys.argv[8], sys.argv[9]
if mode == "locked":
    from fake_runtime import append_record
open(ready, "w").close()
while not os.path.exists(go):
    time.sleep(0.001)
longest = 0.0
for i in range(n):
    row = ["cuda", "--port", str(i), tag] if kind == "argv" else {"path": "/v1/chat/completions", "tag": tag, "i": i, "messages": [{"role": "user", "content": "x" * 300}]}
    t0 = time.perf_counter()
    if mode == "locked":
        append_record(path, row)
    else:
        with open(path, "a") as f:
            f.write(json.dumps(row) + "\\n")
    longest = max(longest, time.perf_counter() - t0)
open(stats, "w").write(str(longest))
'''


def run(mode, kind, folder):
    """Writer processes released together once every one is ready; a reader thread reads the whole file while they append. Returns
    the raw bytes, the parsed rows, the torn lines, the exit codes, the longest single append and the reader's failures."""
    script = folder / "writer.py"
    script.write_text(WRITER, encoding="utf-8")
    tag = f"{mode}_{kind}"
    out, go = folder / f"{tag}.jsonl", folder / f"go_{tag}"
    readies = [folder / f"ready_{tag}_{w}" for w in range(WRITERS)]
    statses = [folder / f"stats_{tag}_{w}" for w in range(WRITERS)]
    procs = [subprocess.Popen([sys.executable, str(script), str(SIM), mode, str(out), kind, f"w{w}", str(EACH), str(go),
                               str(readies[w]), str(statses[w])]) for w in range(WRITERS)]
    reads, errors, stop = [0], [], threading.Event()

    def reader():
        while not stop.is_set():
            try:
                out.read_text(encoding="utf-8")
                reads[0] += 1
            except FileNotFoundError:
                pass
            except OSError as e:
                errors.append(repr(e))

    thread = threading.Thread(target=reader)
    try:
        t0 = time.time()
        while not all(r.exists() for r in readies):
            if time.time() - t0 > 90 or any(p.poll() not in (None, 0) for p in procs):
                break
            time.sleep(0.02)
        check(f"{tag}: every writer is ready before the gate opens", all(r.exists() for r in readies),
              [r.name for r in readies if not r.exists()])
        thread.start()
        go.write_text("go")
        for p in procs:
            p.wait(timeout=90)
    finally:
        stop.set()
        if thread.is_alive():
            thread.join()
        for p in procs:
            if p.poll() is None:
                p.kill()
                p.wait()
    raw = out.read_bytes() if out.exists() else b""
    rows, torn = [], 0
    for line in raw.decode("utf-8", "replace").splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            torn += 1
    longest = max([float(x.read_text()) for x in statses if x.exists()] or [0.0])
    return raw, rows, torn, [p.returncode for p in procs], longest, (reads[0], errors)


def tag_of(row):
    return row[3] if isinstance(row, list) else row["tag"]


with tempfile.TemporaryDirectory() as td:
    base = Path(td)
    for kind in ("argv", "bodies"):
        raw, rows, torn, codes, longest, (nreads, rerrors) = run("locked", kind, base)
        want = WRITERS * EACH
        check(f"{kind}: the writers all exit cleanly", codes == [0] * WRITERS, codes)
        check(f"{kind}: all {want} records are there", len(rows) == want and raw.count(b"\n") == want, (len(rows), raw.count(b"\n")))
        check(f"{kind}: every line parses as JSON", torn == 0, torn)
        check(f"{kind}: each writer's {EACH} records are present",
              all(sum(1 for r in rows if tag_of(r) == f"w{w}") == EACH for w in range(WRITERS)))
        print(f"INFO {kind}: longest single append {longest:.3f} s, {nreads} whole-file reads while writing")
        check(f"{kind}: no single append waits more than {SLOWEST} s", longest <= SLOWEST, round(longest, 3))
        check(f"{kind}: a reader reads the whole file while writers append, never refused", nreads > 0 and not rerrors, (nreads, rerrors[:2]))
        check(f"{kind}: one JSON text per line, newline only", b"\r" not in raw and raw.endswith(b"\n"))
    for kind in ("bodies",):
        raw, rows, torn, _, longest, _ = run("plain", kind, base)
        print(f"INFO {kind}, plain open-append: {len(rows)} of {WRITERS * EACH} records survive, {torn} torn lines, longest {longest:.3f} s")

import fake_runtime
src = fake_runtime.LAUNCHER
check("the launcher writes both logs through the helper",
      'append_record(os.environ["FAKE_ARGV"]' in src and "append_record(bodies" in src and "import append_record" in src)
check("the launcher opens no log for plain appending", 'open(os.environ["FAKE_ARGV"]' not in src and "open(bodies" not in src)

print("\n" + ("ALL PASS" if not bad else f"{len(bad)} FAILED: {bad}"))
sys.exit(1 if bad else 0)
