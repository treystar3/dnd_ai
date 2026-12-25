"""(f908) The suite starts its slowest tests first. The runner keeps each test's wall seconds beside what it ran (tools/sim/.ran.json,
"seconds"), updated by every run that runs the test and passes it (a failed run keeps the old time; a test with no time takes its
first, passed or not), and orders the parallel lane by them, longest first: tests with no time go before the known ones, in
alphabetical order, ties alphabetical; with no record the order is alphabetical, as before. The serial lane is unchanged.
The case that found it: unread_body_903_test (136 s) starting last in the alphabet and leaving one lane busy. Second cases: a
failed test, a new failing test, --no-record, a record from before this, and one that cannot be read.
Played on a made-up tree in a temporary folder, one test at a time (-j 1) so the start order can be read.
Run: python tools/sim/suite_order_908_test.py"""
import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(".").resolve()
spec = importlib.util.spec_from_file_location("run_suite", ROOT / "tools" / "run_suite.py")
run_suite = importlib.util.module_from_spec(spec); spec.loader.exec_module(run_suite)

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


tmp = Path(tempfile.mkdtemp(prefix="suite908_"))
tree, out = tmp / "tree", tmp / "out"
order = tmp / "order.txt"
kept = tree / "tools" / "sim" / ".ran.json"


def fake(name: str, ok: bool = True, serial: bool = False) -> None:
    p = tree / "tools" / "sim" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(("# suite: serial\n" if serial else "") + f"open({str(order)!r}, 'a').write({name!r} + '\\n')\n"
                 + ("" if ok else "raise SystemExit(1)\n"), encoding="utf-8")


def seed(seconds: dict | None) -> None:
    """A record that holds these times and nothing else; None: none kept."""
    kept.unlink(missing_ok=True)
    if seconds is not None:
        kept.write_text(json.dumps({"keys": [], "tests": {}, "seconds": seconds}), encoding="utf-8")


def run(*args) -> tuple[int, list[str], str]:
    """The runner on the made-up tree: its exit code, the tests in the order they started, and what it printed."""
    order.unlink(missing_ok=True)
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        rc = run_suite.main(["--outdir", str(out), "-j", "1", *args], root=tree)
    started = order.read_text(encoding="utf-8").split() if order.exists() else []
    return rc, started, said.getvalue()


def times() -> dict:
    try:
        return json.loads(kept.read_text(encoding="utf-8")).get("seconds", {})
    except (OSError, ValueError):
        return {}


for n in ("a_test.py", "b_test.py", "c_test.py", "d_test.py", "e_test.py"):
    fake(n)
fake("z_test.py", serial=True)

# ---- the order
seed({"a_test.py": 5.0, "b_test.py": 20.0, "c_test.py": 1.0, "z_test.py": 100.0, "gone_test.py": 9.0})
rc, started, text = run()
check("with a record: unknown tests first (alphabetical), then the known, longest first; the serial test last, alone",
      rc == 0 and started == ["d_test.py", "e_test.py", "b_test.py", "a_test.py", "c_test.py", "z_test.py"], (rc, started))
t = times()
check("each passing test's time is stored, rounded to 0.1: a new one takes its first, a known one the new run's",
      all(isinstance(t.get(n), float) and 0 <= t[n] < 10 and round(t[n], 1) == t[n] for n in ("a_test.py", "b_test.py", "d_test.py", "z_test.py")), t)
check("a full run forgets the time of a test that is gone", "gone_test.py" not in t, t)

seed({"a_test.py": 3.0, "b_test.py": 3.0, "c_test.py": 3.0, "d_test.py": 3.0, "e_test.py": 3.0})
rc, started, text = run()
check("ties keep the alphabetical order", started == ["a_test.py", "b_test.py", "c_test.py", "d_test.py", "e_test.py", "z_test.py"], started)

seed(None)
rc, started, text = run()
check("with no record the order is the alphabetical one, as before", rc == 0 and started == sorted(started) and len(started) == 6, started)

# ---- a record from before this, and one that cannot be read
kept.write_text(json.dumps({"keys": [], "tests": {}}), encoding="utf-8")
rc, started, text = run()
check("an old record with no times runs, alphabetically", rc == 0 and started == sorted(started) and len(started) == 6, (rc, started))
kept.write_text("{not json", encoding="utf-8")
rc, started, text = run()
check("a record that cannot be read runs, alphabetically", rc == 0 and started == sorted(started) and len(started) == 6, (rc, started))

# ---- a failed test keeps its old time, a new failing test takes its first, FAILED lists names alphabetically
fake("f_test.py", ok=False)
fake("g_test.py", ok=False)
seed({"a_test.py": 5.0, "b_test.py": 20.0, "c_test.py": 1.0, "d_test.py": 2.0, "e_test.py": 2.0, "f_test.py": 7.0, "z_test.py": 4.0})
rc, started, text = run()
t = times()
check("a failed test keeps the time it had", rc == 1 and t.get("f_test.py") == 7.0, (rc, t))
check("a new test that fails takes its first time", isinstance(t.get("g_test.py"), float) and t["g_test.py"] < 10, t)
check("a test that passed takes the new time", t.get("b_test.py") != 20.0 and t.get("b_test.py") is not None, t)
check("g, with no time, started before f, which had one", started.index("g_test.py") < started.index("f_test.py"), started)
check("FAILED names the failures alphabetically, whatever order they ran in",
      "FAILED: f_test.py, g_test.py   (see " in text, text[-300:])
check("the printed lines keep their form", "ok   b_test.py  0 warnings (" in text and "FAIL f_test.py  0 warnings (" in text and "slowest: " in text
      and "passed in " in text and "the project's own logs/ and recordings/: " in text, text[-500:])

# ---- --no-record writes nothing, and --only still orders by the record
seed({"a_test.py": 5.0, "b_test.py": 20.0, "c_test.py": 1.0, "d_test.py": 2.0})
before = kept.read_bytes()
rc, started, text = run("--no-record", "--only", "a_test,b_test,c_test")
check("--no-record leaves the record as it was, and the order still follows it", kept.read_bytes() == before
      and started == ["b_test.py", "a_test.py", "c_test.py"], started)
rc, started, text = run("--only", "a_test,b_test,c_test")
t = times()
check("--only updates the times of the tests it ran, and keeps the others'", rc == 0 and t.get("b_test.py") != 20.0 and "b_test.py" in t
      and t.get("d_test.py") == 2.0 and "z_test.py" not in t, t)

shutil.rmtree(tmp, ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
