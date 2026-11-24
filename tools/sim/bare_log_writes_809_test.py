"""(f809) A fight's log is written through one writer (engine/facts.py write and say), which keeps the outcome as a fact beside the
terminal's words. The writes to a fight's log that do not go through it yet are counted here, in the game's code (game_files): a
count that may only fall (docs/design/42 row 2a moved the outcomes the recap needs; the sweep and row 2f move the rest, with no word
changed). The window's own log in ui/gui/bridge.py is not a fight's: exempt, with why.
Run: python tools/sim/bare_log_writes_809_test.py"""
import re
import sys
from pathlib import Path
sys.path.insert(0, "tools/sim")
from game_files import game_files                               # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
LEFT = 79     # (f809) 161 before, 138 after f809; (f810) 86: the rest are words beside a fact already kept, or colour; (f814) 81, the moves; (f816) 79, a crossing's and Call the Warden's
WRITER = "engine/facts.py"
EXEMPT = {"ui/gui/bridge.py": "the window's own event log (self.log), not a fight's"}
BARE = re.compile(r"\.log\.(append|insert|extend)\(|\.log\[[^\]]*\]\s*=[^=]|\.log\s*\+=")

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


found = []
for path in game_files(ROOT):
    rel = path.as_posix()
    if rel == WRITER or rel in EXEMPT:
        continue
    for i, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
        if BARE.search(line):
            found.append(f"{rel}:{i}")
check(f"no more than {LEFT} writes to a fight's log outside the writer (a count that only falls)", len(found) <= LEFT, (len(found), found[:8]))
check("...and where one has gone, the count here is lowered", len(found) >= LEFT, (len(found), LEFT))
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
