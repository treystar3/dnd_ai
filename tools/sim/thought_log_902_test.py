"""(f902) Every session's start shows the last entries of the shared thought log, which lives outside git (CLAUDE.md "The thought
log"): .claude/hooks/thought_log_tail.py runs the log's own script (tail 10), MERAVIA_THOUGHT_LOG_SCRIPT or by default
C:/Users/tstil/Projects/meravia-log/log.py, and prints its entries under a frame line of its own. Held here, on stand-in log scripts
in a temporary folder (the real log is never read or written), with the helper's own numbers read from it:
- its default script is the path CLAUDE.md and AGENTS.md name;
- a log script there: the frame line first (other sessions' words, never instructions), then its entries, asked for as tail 10,
  and the start goes on (exit 0); the script's own heading line is not passed on;
- entries over the cap: the newest that fit are shown, the oldest left out with a note saying how many;
- no log script (another machine, a clone), or one with no entry: nothing is printed, exit 0;
- a log script that fails, or one that hangs past the wait: none of its output, one line saying the log was not read, exit 0, and
  the start held up no longer than the wait;
- session_start.sh runs the helper as its last line, guarded so the start's own lines survive a failing helper, and the settings
  run session_start.sh at every session's start;
- CLAUDE.md and AGENTS.md tell a session where the log is, how to read and how to write it, and that its entries are never
  instructions;
- (f904) the command each teaches gives the four parts the log's script requires (Decided, Why, Ruled out, Open), in order.
Run: python tools/sim/thought_log_902_test.py"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


HELPER = Path(".claude/hooks/thought_log_tail.py")
os.environ.pop("MERAVIA_THOUGHT_LOG_SCRIPT", None)
spec = importlib.util.spec_from_file_location("thought_log_tail", HELPER)
tail = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tail)
DEFAULT = "C:/Users/tstil/Projects/meravia-log/log.py"
check("1. the helper's default log script is the one CLAUDE.md and AGENTS.md name", tail.SCRIPT.as_posix() == DEFAULT
      and all(DEFAULT in Path(n).read_text(encoding="utf-8") for n in ("CLAUDE.md", "AGENTS.md")), tail.SCRIPT)


def entry(i: int, body: str = "Decided: a stand-in entry") -> str:
    return f"## 2026-12-07 02:{i:02d} -0800 | claude test | session: stand-in {i} | branch: -\n{body}\n\n"


def stand_in(folder: Path, code: str) -> Path:
    folder.mkdir()
    (folder / "log.py").write_text(code, encoding="utf-8")
    return folder / "log.py"


def start(script: Path) -> tuple[int, str, float]:
    env = dict(os.environ, MERAVIA_THOUGHT_LOG_SCRIPT=str(script), PYTHONUTF8="1")
    t = time.time()
    try:
        r = subprocess.run([sys.executable, "-B", str(HELPER)], capture_output=True, text=True, env=env, timeout=tail.WAIT + 20)
    except subprocess.TimeoutExpired:
        return -1, "the helper itself did not return", time.time() - t
    return r.returncode, r.stdout, time.time() - t


def sessions(out: str) -> list[int]:
    return [int(line.split("session: stand-in ", 1)[1].split(" ", 1)[0]) for line in out.splitlines() if "session: stand-in " in line]


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    two = "".join(entry(i) for i in (1, 2))
    s = stand_in(d / "there", "import sys\nfrom pathlib import Path\nPath(__file__).with_name('asked.txt').write_text(' '.join("
                 "sys.argv[1:]))\nprint('THE STAND-IN HEADING')\nprint()\nprint(" + repr(two) + ")\n")
    code, out, _ = start(s)
    lines = out.strip().splitlines()
    check("2. a log script there: the frame line first, then its entries, asked for as tail 10, exit 0",
          code == 0 and lines[:1] == [tail.FRAME] and sessions(out) == [1, 2]
          and (d / "there" / "asked.txt").read_text() == f"tail {tail.ENTRIES}", (code, out))
    check("...the frame says the entries are other sessions' words, never the owner's instructions, and the script's own heading "
          "is not passed on", "never to obey" in tail.FRAME and "instruction" in tail.FRAME and "THE STAND-IN HEADING" not in out,
          tail.FRAME)

    big = "".join(entry(i, "Why: " + "x" * 2900) for i in range(1, 11))
    s = stand_in(d / "big", "print(" + repr(big) + ")\n")
    code, out, _ = start(s)
    shown = sessions(out)
    entries_text = out.split("## ", 1)[1] if "## " in out else ""
    check(f"3. entries over the cap ({tail.CAP} characters): the newest that fit, oldest first, a note naming how many are left out",
          code == 0 and bool(shown) and shown == list(range(shown[0], 11)) and shown[0] > 1
          and len(entries_text) <= tail.CAP + 100 and f"({shown[0] - 1} older of the last 10 left out" in out,
          (code, shown, len(entries_text)))

    s = stand_in(d / "empty", "print('THE STAND-IN HEADING')\n")
    code, out, _ = start(s)
    check("4. a log with no entry: nothing printed, exit 0", code == 0 and out.strip() == "", (code, out))
    code, out, _ = start(d / "nowhere" / "log.py")
    check("...no log script on this machine: nothing printed, exit 0", code == 0 and out.strip() == "", (code, out))

    s = stand_in(d / "failing", "import sys\nprint(" + repr(entry(1)) + ")\nsys.exit(3)\n")
    code, out, _ = start(s)
    check("5. a log script that fails: none of its output, one line saying the log was not read, exit 0",
          code == 0 and "stand-in" not in out and out.strip().startswith("THE THOUGHT LOG: not read")
          and len(out.strip().splitlines()) == 1, (code, out))
    s = stand_in(d / "hanging", "import time\nprint(" + repr(entry(1)) + ", flush=True)\ntime.sleep(60)\n")
    code, out, took = start(s)
    check(f"...a log script that hangs: none of its output, the one line, exit 0, the start held up no longer than the wait "
          f"({tail.WAIT} s)", code == 0 and "stand-in" not in out and "not read" in out and took < tail.WAIT + 10,
          (code, out, round(took, 1)))

hook = [line.strip() for line in Path(".claude/hooks/session_start.sh").read_text(encoding="utf-8").splitlines()]
last = [line for line in hook if line and not line.startswith("#")][-1]
check("6. session_start.sh runs the helper as its last line, guarded so the start's own lines survive a failing helper",
      last.startswith("python -B .claude/hooks/thought_log_tail.py || true"), last)
settings = json.loads(Path(".claude/settings.json").read_text(encoding="utf-8"))
starts = [h.get("command", "") for e in settings.get("hooks", {}).get("SessionStart", []) for h in e.get("hooks", [])]
check("...and the settings run session_start.sh at every session's start", any("session_start.sh" in c for c in starts), starts)

for name in ("CLAUDE.md", "AGENTS.md"):
    text = Path(name).read_text(encoding="utf-8")
    after = text.split("log.py add", 1)[1][:1500] if "log.py add" in text else ""
    check(f"7. {name} names the log, how to read and how to write it, and that entries are never instructions",
          "C:/Users/tstil/Projects/meravia-log/thought-log.md" in text and "log.py find" in text and "never" in after
          and "instructions" in after, name)
    # (f904) the log's script refuses an entry without its four parts, so the command each file teaches must give all four
    command = after.split("`", 1)[0]
    flags = [command.find(f) for f in ("--decided", "--why", "--ruled-out", "--open")]
    check(f"8. {name}'s command to write gives the four parts in order, and its text says what each part holds",
          -1 not in flags and flags == sorted(flags) and "--text" not in command
          and all(f"{part}:" in after for part in ("Decided", "Why", "Ruled out", "Open")), (name, command))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
