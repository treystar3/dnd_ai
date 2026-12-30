"""The live tools' command lines work from a clean process, for the beam and for a case (c210 step S6c).

Each check runs a tool as a process of its own with none of the trial's switches in the environment, as the owner will: --prepare-only
writes a prepared folder (the beam, a case, the variant with no default check, and with a switch left on by the caller); --live and the
relief game check pass every check before the attach and stop at the attach, on an empty folder so nothing can attach or start.
(The other tests import the controlled fixture first, so none of them saw the order of imports a command line has.)

Run: python tools/sim/road_rescue_live_cli_c210_test.py"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, ".")
ROOT = Path(__file__).resolve().parents[2]
FAILS = []
TMP = []
CASE = "docs/measure/62_trial/l4-t01-inputs.json"
LINES = ("docs/measure/62_trial/bench/lines.json", "docs/measure/62_trial/bench/plain_help_lines.json")
CARD = "RTX 4070 Ti Super 16GB"
ATTACH = "no game's server to attach to"


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def folder():
    path = Path(tempfile.mkdtemp(prefix="c210_cli_"))
    TMP.append(path)
    return path


EMPTY = folder()


def environment(**extra):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("DND_") and k not in ("MERAVIA_NO_SERVER", "MERAVIA_SAVES", "MERAVIA_LOGS", "MERAVIA_RUN")}
    env.update(PYTHONUTF8="1", MERAVIA_RUN=str(EMPTY), **extra)
    return env


def run(script, *args, **extra):
    """(exit code, output) of one command line, in a process of its own, from the repository."""
    done = subprocess.run([sys.executable, str(ROOT / "tools" / script), *args], cwd=ROOT, env=environment(**extra),
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    return done.returncode, done.stdout + done.stderr


def reason(out):
    path = out / "incomplete.json"
    return json.loads(path.read_text(encoding="utf-8"))["reason"] if path.is_file() else None


def prepare(name, *args, **extra):
    """Prepare into a new folder; check the folder as a prepared one; return it."""
    out = folder() / "p"
    code, text = run("road_rescue_live.py", "--prepare-only", "--out", str(out), *args, **extra)
    made = out / "prepared.json"
    ok = code == 0 and made.is_file() and not (out / "incomplete.json").exists()
    check(ok, f"{name}: exit 0, prepared.json, no incomplete.json" + ("" if ok else f" (exit {code}, {reason(out)!r}, tail {text[-300:]!r})"))
    return out, (json.loads(made.read_text(encoding="utf-8")) if made.is_file() else {})


def holds(name, manifest, case, default_check=True):
    check(sorted(manifest.get("starts", {})) == ["conditions", "native"], f"{name}: both starts are in prepared.json")
    check(bool(manifest.get("case")) == case, f"{name}: the case block is " + ("in" if case else "not in") + " prepared.json")
    check(manifest.get("default_check") is default_check, f"{name}: default_check is {default_check}")


def stops_at_attach(name, script, *args):
    out = folder() / "o"
    code, text = run(script, *args, "--out", str(out), "--attach-dir", str(EMPTY))
    why = reason(out)
    check(code != 0 and why is not None and ATTACH in why, f"{name}: stops at the attach" + ("" if code != 0 and why and ATTACH in why
          else f" (exit {code}, reason {why!r}, tail {text[-300:]!r})"))


def main():
    beam, beam_manifest = prepare("prepare the beam")
    holds("beam", beam_manifest, False)
    case, case_manifest = prepare("prepare a case", "--inputs", CASE)
    holds("case", case_manifest, True)
    plain, plain_manifest = prepare("prepare a case, no default check", "--inputs", CASE, "--no-default-check")
    holds("no default check", plain_manifest, True, default_check=False)
    over, over_manifest = prepare("prepare a case with a switch left on by the caller", "--inputs", CASE, DND_IMPROVISED_EFFECT_CHOICES="1")
    holds("switch left on", over_manifest, True)
    check(bool(over_manifest.get("disabled_switches")) and over_manifest["disabled_switches"] == case_manifest.get("disabled_switches"),
          "a switch left on by the caller is overridden: the same profile is prepared")

    for name, prepared in (("beam", beam), ("case", case)):
        stops_at_attach(f"--live, {name}", "road_rescue_live.py", "--live", "--prepared", str(prepared), "--card", CARD)
        stops_at_attach(f"relief game check, {name}", "relief_game_check.py", *(a for line in LINES for a in ("--lines", line)),
                        "--prepared", str(prepared), "--card", CARD)


try:
    main()
finally:
    for path in TMP:
        shutil.rmtree(path, ignore_errors=True)
print("FAILED: " + "; ".join(FAILS) if FAILS else "all ok")
sys.exit(1 if FAILS else 0)
