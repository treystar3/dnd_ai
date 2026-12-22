"""(f931) The side version, fireside/ (its README.md): its own tests pass, and it and the main game cannot break each other, since neither
imports a line of the other. It asks for no package either: only Python itself.

Run: python tools/sim/fireside_931_test.py"""

import ast
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


def imported(path: Path) -> set[str]:
    """The first word of every module a file imports."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
        found |= {name.split(".")[0] for name in names}
    return found


side = sorted((ROOT / "fireside").glob("*.py"))
foreign = {f.name: extra for f in side if (extra := imported(f) - {"fireside"} - sys.stdlib_module_names)}
check("the side version is there, and imports only itself and what comes with Python", len(side) > 10 and not foreign, foreign)

mine = Path(__file__).resolve()
tracked = [ROOT / p for p in subprocess.run(["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()]
main_game = [p for p in tracked if p.is_file() and p.parent.name != "fireside" and p != mine]
users = [str(p.relative_to(ROOT)) for p in main_game if "fireside" in imported(p)]
check("no file of the main game imports it", len(main_game) > 100 and not users, users)

env = {k: v for k, v in os.environ.items() if not k.startswith("FIRESIDE_")}                     # no real model, whatever the shell names
r = subprocess.run([sys.executable, "-m", "unittest", "fireside.test_table"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
check("its own tests pass", r.returncode == 0 and "\nOK" in r.stderr, r.stderr[-2000:])

print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
