"""(f907) Playtesting keeps every log whole, for training; the game ships with the switch off and then cuts as it always did.

The owner on 2026-12-10: "have logs not truncate so we can use the full logs players create for training for now", and, on the goal it
pulls against (nothing grows without bound), "this is something that will be shipped off but play testing with it on so we get data to
train on is valuable". One switch, config.KEEP_FULL_LOGS (DND_KEEP_FULL_LOGS=0 turns it off), read at each call. Five cuts were made:
the call log trimmed past LOG_MAX_MB (gateway.trim_log, for the call log, the turns, the sessions, the pulse and the refusals); its rows'
system prompts shortened and earlier answers replaced (gateway._compact); a cut-off answer logged as its first 2000 characters; the
audit folder pruned to keep_sessions files; a session's audit file stopped past max_mb. Held here, each in both settings:
- on: a log past LOG_MAX_MB is kept whole by trim_log and by its writers (the refusals, the pulse, the turns, the call log's own
  cadence); a logged row keeps a long system prompt and an earlier answer whole; a cut-off answer over 2000 characters is logged whole,
  on both paths that log one (a full slot, an answer cut at its ceiling); the audit folder keeps every session's file, and a session's
  file past max_mb is still written;
- off: each cuts exactly as before, and LOG_FULL_PROMPTS (the night tools') still keeps the prompts whole;
- the switch is on by default, and DND_KEEP_FULL_LOGS=0 in a fresh process turns it off.
Run: python tools/sim/full_logs_907_test.py"""
import contextlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
import simlib                                                         # saves and logs of the test's own
stub = simlib.Stub("warrior", 1)
simlib.install(stub)

from pydantic import BaseModel

import config
from engine import pulselog, refusals, turnlog
from llm import audit, backend, gateway
from llm.errors import LLMError

bad: list[str] = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


MISSING = object()


@contextlib.contextmanager
def replaced(obj, **values):
    """Each value set for the block, put back after (a name the object did not have is taken away again)."""
    was = {k: getattr(obj, k, MISSING) for k in values}
    for k, v in values.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in was.items():
            if v is MISSING:
                delattr(obj, k)
            else:
                setattr(obj, k, v)


def rows(p) -> list[str]:
    p = Path(p)
    return [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.is_file() else []


def attempt(fn):
    try:
        return fn()
    except Exception as e:
        return e


scratch = Path(tempfile.mkdtemp(prefix="f907_")).resolve()
for key in [n for n in dir(config) if n.endswith("_PATH")]:          # any write not asked for lands here, never in the project's logs/
    setattr(config, key, str(scratch / "stray" / Path(getattr(config, key)).name))
KEEP, TINY = 20, 0.001                   # the rows a trim keeps; a megabyte cap of about a kilobyte
CADENCE = 50                             # a writer that trims every fiftieth write holds at most KEEP + CADENCE - 1 rows
SMALL = dict(LOG_MAX_MB=TINY, LOG_KEEP_ENTRIES=KEEP)
SETTINGS = (("on", True), ("off", False))
held_audit = (dict(audit.A), audit._path, audit._full, audit._count, audit.FOLDER, audit._turn_written, dict(audit._system_seen),
              dict(audit._first_attempt))
try:
    # ---- the switch: on by default, DND_KEEP_FULL_LOGS=0 turns it off, in a fresh process
    probe = "import config; print(config.KEEP_FULL_LOGS)"
    plain = {k: v for k, v in os.environ.items() if k != "DND_KEEP_FULL_LOGS"}
    default = subprocess.run([sys.executable, "-c", probe], cwd=str(ROOT), env=plain, capture_output=True, text=True, timeout=120)
    off = subprocess.run([sys.executable, "-c", probe], cwd=str(ROOT), env={**plain, "DND_KEEP_FULL_LOGS": "0"}, capture_output=True,
                         text=True, timeout=120)
    check("config.KEEP_FULL_LOGS is on by default (playtesting keeps every log whole)", default.stdout.strip() == "True",
          (default.stdout.strip(), default.stderr.strip()[-300:]))
    check("...and DND_KEEP_FULL_LOGS=0 in a fresh process turns it off", off.stdout.strip() == "False",
          (off.stdout.strip(), off.stderr.strip()[-300:]))

    # ---- (a) trim_log, and the writers that call it
    lines = [json.dumps({"n": i, "raw": "x" * 100}) for i in range(40)]
    for label, on in SETTINGS:
        log = scratch / f"trim_{label}.jsonl"
        log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with replaced(config, KEEP_FULL_LOGS=on, LOG_MAX_MB=TINY, LOG_KEEP_ENTRIES=3):
            gateway.trim_log(log)
        got = log.read_text(encoding="utf-8").splitlines()
        if on:
            check("on: a log past LOG_MAX_MB is kept whole by trim_log", got == lines, len(got))
        else:
            check("off: a log past LOG_MAX_MB is cut to its last LOG_KEEP_ENTRIES, as before", got == lines[-3:], len(got))

    for label, on in SETTINGS:
        refused = scratch / f"refusals_{label}.jsonl"
        with replaced(config, KEEP_FULL_LOGS=on, REFUSALS_LOG=True, REFUSALS_LOG_PATH=str(refused), **SMALL):
            for i in range(60):
                refusals.note("refused", f"f907 refusal {i}", "a probe of the refusals log's trim")
        del refusals.SESSION[-60:]
        n = len(rows(refused))
        check(f"{label}: the refusals log written past its cap " + ("keeps all 60 rows" if on else "stays under it, as before"),
              n == 60 if on else 0 < n <= KEEP, n)

        pulse = scratch / f"pulse_{label}.jsonl"
        with replaced(config, KEEP_FULL_LOGS=on, PULSE_LOG_PATH=str(pulse), **SMALL):
            for i in range(200):
                pulselog.mark("moment", f"f907 pulse row {i}", i)
        pulselog.clear()
        n = len(rows(pulse))
        check(f"{label}: the pulse log written past its cap " + ("keeps all 200 rows" if on else "stays under it, as before"),
              n == 200 if on else 0 < n <= KEEP + CADENCE - 1, n)

        turns = scratch / f"turns_{label}.jsonl"
        with replaced(config, KEEP_FULL_LOGS=on, TURN_LOG_PATH=str(turns), **SMALL):
            for i in range(200):
                turnlog._write({"turn": i, "text": f"f907 turn row {i}"})
        n = len(rows(turns))
        check(f"{label}: the turn log written past its cap " + ("keeps all 200 rows" if on else "stays under it, as before"),
              n == 200 if on else 0 < n <= KEEP + CADENCE - 1, n)

        calls = scratch / f"calls_{label}.jsonl"
        with replaced(config, KEEP_FULL_LOGS=on, LOG_PATH=str(calls), **SMALL):
            for i in range(200):
                gateway._log("narrate", 0, 0.1, [{"role": "system", "content": "s"}, {"role": "user", "content": f"line {i}"}], "{}", None)
        n = len(rows(calls))
        check(f"{label}: the call log written past its cap " + ("keeps all 200 rows" if on else "stays under it, as before"),
              n == 200 if on else 0 < n <= KEEP + CADENCE - 1, n)

    # ---- (b) a logged row's system prompt and earlier answer
    SYSTEM = "You are the narrator of a long campaign in the valley; the rules follow and they are many. " * 12
    ANSWER = '{"text": "The rain comes down on the square, and the stalls are shut."}'
    SENT = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "I wait under the awning."},
            {"role": "assistant", "content": ANSWER}, {"role": "user", "content": "Your last answer was rejected: a probe."}]
    check("the probe's system prompt is longer than the log's preview", len(SYSTEM) > gateway.SYSTEM_PREVIEW, len(SYSTEM))

    def logged_messages(name: str, **values) -> list:
        path = scratch / f"compact_{name}.jsonl"
        with replaced(config, LOG_PATH=str(path), **values):
            gateway._log("narrate", 1, 0.1, [dict(m) for m in SENT], "{}", "a probe")
        got = rows(path)
        return json.loads(got[-1])["messages"] if got else []

    whole = logged_messages("on", KEEP_FULL_LOGS=True, LOG_FULL_PROMPTS=False)
    check("on: a logged row keeps the system prompt and the earlier answer whole, every message as it was sent", whole == SENT,
          [(m.get("role"), len(m.get("content", ""))) for m in whole])
    cut = logged_messages("off", KEEP_FULL_LOGS=False, LOG_FULL_PROMPTS=False)
    check("off: the system prompt is shortened to its preview and the earlier answer replaced, the user's lines kept, as before",
          len(cut) == 4 and cut[0]["content"] == SYSTEM[:gateway.SYSTEM_PREVIEW] + " [...shortened in log]"
          and cut[2]["content"] == "[previous answer - see the entry before this one]" and cut[1] == SENT[1] and cut[3] == SENT[3],
          [(m.get("role"), m.get("content", "")[:60]) for m in cut])
    night = logged_messages("night", KEEP_FULL_LOGS=False, LOG_FULL_PROMPTS=True)
    check("off: LOG_FULL_PROMPTS (the night tools') still keeps every message whole", night == SENT, len(night))

    # ---- (c) a cut-off answer longer than 2000 characters, on both paths that log one
    class Read(BaseModel):
        x: str

    class Source:
        """A model source answering one reply every try."""
        name = "f907"

        def __init__(self, reply):
            self.reply, self.asked = reply, 0

        def chat(self, req, deadline=None):
            self.asked += 1
            return self.reply

    LONG = '{"x": "' + "the road goes on and on " * 130          # an answer cut off past 3000 characters
    check("the probe's cut-off answer is longer than 2000 characters", len(LONG) > 2000, len(LONG))
    for k, (path_name, usage) in enumerate((("a full slot", {"full": True}), ("an answer cut at its ceiling", None))):
        for label, on in SETTINGS:
            path = scratch / f"cut_{label}_{k}.jsonl"
            undo = backend.use(Source(backend.Reply(text=LONG, finish="length", usage=usage)))
            try:
                with replaced(config, KEEP_FULL_LOGS=on, LOG_PATH=str(path)):
                    got = attempt(lambda: gateway.generate("canon_check", "You judge a claim.", "I wait.", Read, retries=0))
            finally:
                undo()
            logged = [json.loads(l) for l in rows(path)]
            raws = [r.get("raw") for r in logged]
            if on:
                check(f"on: {path_name}, cut off past 2000 characters, is logged whole", raws and all(r == LONG for r in raws),
                      ([len(r or "") for r in raws], repr(got)[:200]))
            else:
                check(f"off: {path_name} is logged as its first 2000 characters, as before",
                      raws and all(r == LONG[:2000] for r in raws), ([len(r or "") for r in raws], repr(got)[:200]))
            check(f"{label}: ...and the call ended as it did before ({path_name}: no answer taken)", isinstance(got, LLMError), repr(got)[:200])

    # ---- (d) the audit folder's window, and a session's file past max_mb
    window = audit.number("keep_sessions")
    check("audit_log.yaml holds the window the switch lifts (keep_sessions)", isinstance(window, (int, float)), window)
    window = int(window or 8)
    for label, on in SETTINGS:
        folder = scratch / f"audit_{label}"
        folder.mkdir(parents=True)
        for d in range(window + 3):
            (folder / f"2026-10-{d + 1:02d}_120000.md").write_text("# an older session\n", encoding="utf-8")
        audit.FOLDER, audit._path = folder, None
        with replaced(config, KEEP_FULL_LOGS=on):
            new = attempt(audit.path)
        sessions = sorted(p.name for p in folder.iterdir() if audit.SESSION_FILE.fullmatch(p.name))
        if on:
            check("on: a session opened in a folder past its window keeps every older session's file, and its own",
                  isinstance(new, Path) and len(sessions) == window + 4 and new.name in sessions, (repr(new), len(sessions)))
        else:
            check("off: the folder keeps keep_sessions files, the oldest going, as before",
                  isinstance(new, Path) and len(sessions) == window and new.name in sessions and "2026-10-01_120000.md" not in sessions,
                  (repr(new), len(sessions)))

    for label, on in SETTINGS:
        audit.A.clear()
        audit.A.update({**held_audit[0], "max_mb": 0.0001})          # about a hundred bytes: the session's heading passes it
        audit.FOLDER = scratch / f"audit_full_{label}"
        audit._path, audit._full, audit._count = None, False, 0
        audit._turn_written = (-2, "")
        audit._system_seen.clear()
        audit._first_attempt.clear()
        with replaced(config, KEEP_FULL_LOGS=on, AUDIT_LOG=True):
            for i in range(20):
                audit.record("narrate", 0, 0.1, [{"role": "system", "content": "s"}, {"role": "user", "content": f"f907 line {i}"}],
                             '{"a": 1}', None)
        text = Path(audit._path).read_text(encoding="utf-8") if audit._path else ""
        entries = text.count("\n## #")
        if on:
            check("on: a session's audit file past max_mb is still written: all 20 calls, and no line saying it stopped",
                  entries == 20 and "reached its size limit" not in text and "f907 line 19" in text, (entries, len(text)))
        else:
            check("off: a session's audit file stops at max_mb and says so once, as before",
                  text.count("reached its size limit") == 1 and entries < 20, (entries, len(text)))
finally:
    audit.A.clear()
    audit.A.update(held_audit[0])
    audit._path, audit._full, audit._count, audit.FOLDER = held_audit[1], held_audit[2], held_audit[3], held_audit[4]
    audit._turn_written = held_audit[5]
    audit._system_seen.clear()
    audit._system_seen.update(held_audit[6])
    audit._first_attempt.clear()
    audit._first_attempt.update(held_audit[7])
    shutil.rmtree(scratch, ignore_errors=True)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
