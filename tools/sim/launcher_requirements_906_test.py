"""(f906) The launchers' environment never falls behind requirements.txt: .venv\\installed.flag holds a byte copy of the requirements last
installed successfully, and play.bat, nightrun.bat and eventrun.bat install again (then copy) when the two differ or the flag is missing.

Each real launcher runs in a temp folder with a stub pip, a stub model-file check and stub game scripts. For each launcher:
- an old flag holding "done" (the real state before f906): pip installs -r requirements.txt, the flag becomes a copy, the game runs;
- run again unchanged: no pip call, the game runs;
- requirements.txt gains a line: pip installs again and the flag follows;
- pip fails after another change: the flag is not updated and the game does not run; the next run, pip working, installs;
- no flag at all (a fresh environment): installs.

Run: python tools/sim/launcher_requirements_906_test.py"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


if os.name != "nt":
    print("skipped: the launchers are Windows batch files")
    sys.exit(0)

LAUNCHERS = {"play.bat": "main.py", "nightrun.bat": "tools/nightrun.py", "eventrun.bat": "tools/eventrun.py"}
STUB_RUN = "open('ran.txt', 'a').write('ran\\n')\n"
STUB_PIP = ("import os, sys\n"
            "open('pip_calls.txt', 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"
            "sys.exit(1 if os.path.exists('pip_fail') else 0)\n")

tmp_ctx = tempfile.TemporaryDirectory(prefix="launcher906_", ignore_cleanup_errors=True)
tmp = Path(tmp_ctx.name).resolve()
# the launchers' `where python` finds this Python, cmd skips any AutoRun, and `title` renames no console of the suite's
ENV = {**os.environ, "PATH": os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", "")}
subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(tmp / ".venv")], check=True, capture_output=True)
pipdir = tmp / ".venv" / "Lib" / "site-packages" / "pip"
pipdir.mkdir(parents=True)
(pipdir / "__init__.py").write_text("")
(pipdir / "__main__.py").write_text(STUB_PIP)
(tmp / "llm").mkdir()
(tmp / "llm" / "__init__.py").write_text("")
(tmp / "llm" / "runtime.py").write_text("def runtime_problems(check_files=True):\n    return []\n")
(tmp / "tools").mkdir()
for rel in LAUNCHERS.values():
    (tmp / rel).write_text(STUB_RUN)
FLAG = tmp / ".venv" / "installed.flag"
REQ = tmp / "requirements.txt"
CALLS = tmp / "pip_calls.txt"
RAN = tmp / "ran.txt"
FAIL = tmp / "pip_fail"


def run(bat):
    for f in (CALLS, RAN):
        f.unlink(missing_ok=True)
    r = subprocess.run(["cmd", "/d", "/c", str(tmp / bat)], cwd=tmp, stdin=subprocess.DEVNULL, capture_output=True, timeout=120,
                       env=ENV, creationflags=subprocess.CREATE_NO_WINDOW)
    calls = CALLS.read_text().splitlines() if CALLS.exists() else []
    return r, [c for c in calls if "install -r requirements.txt" in c], RAN.exists()


def flag():
    return FLAG.read_bytes() if FLAG.exists() else None


def flag_is_req():
    return flag() == REQ.read_bytes()


version = 0


def new_req():
    global version
    version += 1
    REQ.write_bytes(f"pyyaml>=6.0\r\nlib{version}>=1.0\r\n".encode())


try:
    for bat in LAUNCHERS:
        shutil.copyfile(ROOT / bat, tmp / bat)
        FAIL.unlink(missing_ok=True)
        new_req()
        FLAG.write_bytes(b"done\r\n")                      # what `echo done>` wrote before f906
        r, inst, ran = run(bat)
        check(f"{bat}: an old flag holding 'done' installs the requirements", len(inst) == 1, (inst, r.stdout[-300:]))
        check(f"{bat}: the flag is then a byte copy of requirements.txt", flag_is_req())
        check(f"{bat}: the game ran after the install", ran, r.stdout[-300:])

        r, inst, ran = run(bat)
        check(f"{bat}: unchanged requirements, no pip call", not inst and not (CALLS.exists() and CALLS.read_text()), CALLS.exists() and CALLS.read_text())
        check(f"{bat}: unchanged requirements, the game ran", ran)

        new_req()
        r, inst, ran = run(bat)
        check(f"{bat}: a new line in requirements.txt installs again", len(inst) == 1, inst)
        check(f"{bat}: the flag follows the new requirements", flag_is_req())
        check(f"{bat}: the game ran after the second install", ran)

        old = flag()
        new_req()
        FAIL.write_text("x")
        r, inst, ran = run(bat)
        check(f"{bat}: a failing pip leaves the flag as the earlier copy", old is not None and flag() == old and not flag_is_req())
        check(f"{bat}: a failing pip stops before the game", not ran and len(inst) == 1, (ran, inst))
        FAIL.unlink()
        r, inst, ran = run(bat)
        check(f"{bat}: the next run, pip working, installs again", len(inst) == 1 and flag_is_req(), inst)
        check(f"{bat}: and then the game runs", ran)

        FLAG.unlink(missing_ok=True)
        r, inst, ran = run(bat)
        check(f"{bat}: no flag at all installs", len(inst) == 1 and flag_is_req() and ran, (inst, ran))
except (OSError, subprocess.SubprocessError) as error:
    check("the launchers ran to the end of every case", False, repr(error))
finally:
    tmp_ctx.cleanup()
print(f"\n{'FAILED: ' + str(len(bad)) + ' check(s)' if bad else 'all checks passed'}")
sys.exit(1 if bad else 0)
