"""(f905) Every change says when, who and why. Outside git nothing records it, so a document written in the shared folders
(meravia-evidence, and the log's own script) keeps a Changes list of stamped lines; the log's script reports, after the entries
it shows, any document there changed after its last stamp or written with none, and the session's start passes that report on.
Held here, on stand-in log scripts in a temporary folder (the real log is never read or written):
- the start shows the report after the entries, on its own, outside the entries' cap, and shows it when the log has no entry;
- a start with no report is as before, and an old entry holding a line that opens with the report's mark stays an entry;
- CLAUDE.md and AGENTS.md name the one shared folder, what goes in it, and the stamped Changes list; the commit is the record
  inside git; AGENTS.md keeps Codex out of its own visualizations folder and has Codex's commits name Codex; both say what the
  check does, whose change a session stamps, and the file that leaves out a tool's folder;
- where the log's script is on this machine (it lives outside git): it reports under the same mark and has a stamps command, the
  stamp the files show is one it reads, and its check, run on a throwaway folder, reports what is unstamped and leaves out what a
  tool wrote.
Run: python tools/sim/stamps_905_test.py"""
import importlib.util
import os
import re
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
MARK = getattr(tail, "MARK", "UNSTAMPED CHANGES")


def entry(i: int, body: str = "Decided: a stand-in entry") -> str:
    return f"## 2026-12-08 20:{i:02d} -0800 | claude test | session: stand-in {i} | branch: -\n{body}\n\n"


def report(n: int) -> str:
    rows = "".join(f"  meravia-evidence/2026-12-09_x/doc{i}.md: written 2026-12-09 10:{i:02d} -0800 with no Changes line\n"
                   for i in range(n))
    return f"{MARK} outside git: {n} documents\n{rows}Fix: add a line to its Changes list\n"


def start(folder: Path, printed: str) -> tuple[int, str]:
    folder.mkdir()
    (folder / "log.py").write_text("print(" + repr(printed) + ")\n", encoding="utf-8")
    env = dict(os.environ, MERAVIA_THOUGHT_LOG_SCRIPT=str(folder / "log.py"), PYTHONUTF8="1")
    r = subprocess.run([sys.executable, "-B", str(HELPER)], capture_output=True, text=True, env=env, timeout=tail.WAIT + 20)
    return r.returncode, r.stdout


def sessions(out: str) -> list[int]:
    return [int(line.split("session: stand-in ", 1)[1].split(" ", 1)[0]) for line in out.splitlines() if "session: stand-in " in line]


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    code, out = start(d / "two", "thought log: the last 10\n\n" + entry(1) + entry(2) + "\n" + report(2))
    after = out.split("\n\n" + MARK, 1)
    check("1. the report follows the entries as a paragraph of its own, whole, and the start goes on",
          code == 0 and sessions(out) == [1, 2] and len(after) == 2 and "doc1.md" in after[1] and "Fix:" in after[1]
          and "doc0.md" not in after[0] and out.rstrip().endswith("Fix: add a line to its Changes list"), (code, out))

    size = (tail.CAP - 400) // 10
    fit = "".join(entry(i, "Why: " + "x" * (size - len(entry(i, "Why: ")))) for i in range(1, 11))
    code, out = start(d / "full", fit + report(10))
    check(f"2. entries that fit the cap ({tail.CAP} characters) all stay when a report follows: the report is not counted with them",
          code == 0 and sessions(out) == list(range(1, 11)) and "left out" not in out and out.count("with no Changes line") == 10,
          (code, sessions(out), len(fit)))

    code, out = start(d / "none", "thought log: the last 10\n\n" + report(1))
    check("3. a log with no entry still passes on its report", code == 0 and MARK in out and "doc0.md" in out, (code, out))

    code, out = start(d / "plain", entry(1) + entry(2))
    check("4. a start with no report is as before: the frame and the entries", code == 0 and sessions(out) == [1, 2]
          and MARK not in out and out.strip().splitlines()[0] == tail.FRAME, (code, out))

    big = "".join(entry(i, ("Why: " if i != 2 else f"{MARK} quoted in an old entry\n") + "x" * 2900) for i in range(1, 11))
    code, out = start(d / "quoted", big + report(1))
    check("...an entry holding a line that opens with the report's mark is still an entry: the cap holds and the report is last",
          code == 0 and f"older of the last 10 left out" in out and len(out) < tail.CAP + 1500
          and out.rstrip().endswith("Fix: add a line to its Changes list"), (code, len(out), sessions(out)))

STAMP = re.compile(r"`(\d{4}-\d{2}-\d{2} \d{2}:\d{2} [+-]\d{4} \| ([^|`]+?) \| [^`]+)`")
for name in ("CLAUDE.md", "AGENTS.md"):
    text = re.sub(r"\s+", " ", Path(name).read_text(encoding="utf-8"))
    check(f"5. {name} names one shared folder per task for what is not in git, proposals included until approved",
          "Run results and studies live outside git" not in text
          and "`C:/Users/tstil/Projects/meravia-evidence/<date>_<topic>/`" in text and "one folder per task" in text
          and "proposals and design-doc drafts until the owner approves them" in text
          and "The thought-log entry names the folder." in text, name)
    stamp = STAMP.search(text.split("Every change says when, who and why.", 1)[-1])
    check(f"6. {name}: every change says when, who and why, in a stamped Changes list outside git and in the commit inside it",
          "Every change says when, who and why." in text and "keeps a `Changes` list" in text and stamp is not None
          and stamp.group(2).strip().lower().startswith(("claude", "codex")) and "Inside git the commit is the record" in text,
          (name, stamp and stamp.group(1)))
agents = re.sub(r"\s+", " ", Path("AGENTS.md").read_text(encoding="utf-8"))
check("7. AGENTS.md keeps Codex out of its own visualizations folder and has Codex's commits name Codex",
      "never Codex's own visualizations folder" in agents and "`Co-Authored-By: Codex`" in agents)
for name in ("CLAUDE.md", "AGENTS.md"):
    text = re.sub(r"\s+", " ", Path(name).read_text(encoding="utf-8"))
    check(f"...{name} says what the check does: its report at each start, the command listing all, whose change to stamp, and "
          "the file that leaves out a tool's folder",
          "at each session's start and after each entry written" in text
          and "`python C:/Users/tstil/Projects/meravia-log/log.py stamps`" in text and "Stamp only your own change" in text
          and "\"stamped by <you>\"" in text and "empty file named `TOOL-OUTPUT`" in text, name)

LOG_SCRIPT = Path("C:/Users/tstil/Projects/meravia-log/log.py")
if LOG_SCRIPT.is_file():
    spec = importlib.util.spec_from_file_location("meravia_log_905", LOG_SCRIPT)
    log = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(log)
    example = STAMP.search(re.sub(r"\s+", " ", Path("CLAUDE.md").read_text(encoding="utf-8")).split("Every change says", 1)[-1])
    command = subprocess.run([sys.executable, "-B", str(LOG_SCRIPT), "stamps", "--help"], capture_output=True, text=True)
    check("8. the log's script reports under the start's mark, has a stamps command, and reads the stamp the files show",
          getattr(log, "MARK", None) == MARK and callable(getattr(log, "unstamped", None)) and command.returncode == 0
          and getattr(log, "TOOL_OUTPUT", None) == "TOOL-OUTPUT"
          and example is not None and bool(log.STAMP.match(example.group(1))), (getattr(log, "MARK", None), command.stderr))
    if callable(getattr(log, "unstamped", None)):
        with tempfile.TemporaryDirectory() as d:
            d, now = Path(d), time.time()
            stamp = f"{log.at(now)} | codex | written"
            cases = {"a/stamped.md": f"# Hand-off\n\n## Changes\n- `{stamp}`\n", "a/plain.md": "# A review, never stamped\n",
                     "a/late.md": f"text\n\n## Changes\n- {log.at(now - 4 * 3600)} | claude test | written\n",
                     "a/heading.md": f"## {log.at(now)} | codex | session: x | branch: -\nDecided: a quoted entry\n",
                     "a/probe.py": f"# Changes\n# {stamp}\nprint(1)\n", "a/run.json": "{}\n",
                     "b/TOOL-OUTPUT": "", "b/copied.md": "a tool's\n", "c/GOALS.md": "a copy\n", "c/docs/x.md": "a copy\n"}
            for rel, text in cases.items():
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                (d / rel).write_text(text, encoding="utf-8")
            found, finished = log.unstamped([d], since=now - 3600)
            flagged = sorted(p.relative_to(d).as_posix() for _, p, _ in found)
            check("9. the check, on a throwaway folder: an unstamped, a late and a quoted-heading document are reported; a stamped "
                  "one (in backticks too), a stamped script, JSON, a TOOL-OUTPUT folder and a copy of the project are not",
                  finished and flagged == ["a/heading.md", "a/late.md", "a/plain.md"], flagged)
else:
    print("skip 8. the log's script is not on this machine (it lives outside git)", file=sys.__stdout__)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
