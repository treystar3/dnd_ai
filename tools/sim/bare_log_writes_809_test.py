"""(f809) A fight's log is written through one writer (engine/facts.py write and say), which keeps the outcome as a fact beside the
terminal's words. The writes to a fight's log that do not go through it are counted here, in the game's code (game_files): a count that
may only fall, and (f817) row 2f moved the last of them, with no word changed, so it stands at none. What stays a bare write is exempt
by name, each with why: the window's own log in ui/gui/bridge.py is not a fight's; two lines of engine/combat.py are no outcome.
Every line of a fight's log is a fact's line: tools/sim/log_is_facts_817_test.py plays it.
Run: python tools/sim/bare_log_writes_809_test.py"""
import re
import sys
from pathlib import Path
sys.path.insert(0, "tools/sim")
from game_files import game_files                               # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
LEFT = 0      # (f809) 161 before, 138 after f809; (f810) 86; (f814) 81; (f816) 79; (f817) none: the sweep of row 2f
WRITER = "engine/facts.py"
EXEMPT = {"ui/gui/bridge.py": "the window's own event log (self.log), not a fight's"}
# (f817) The bare writes left, by file and the words on their line: each is no outcome a fact could honestly be.
EXEMPT_LINES = {
    ("engine/combat.py", "is no longer tied to"): "a fight read from its row lets go of a stale tie (Combat.no_stale_tie): a load's note, outside "
                                                   "any round, and services/fight.py round() empties the log before anyone reads it",
    ("engine/combat.py", "is down and cannot leave the fight"): "combat.leave refused for one already down or gone: no leaving happened and "
                                                                 "no try of the fighter's came to nothing, so no fact kind is honest; its "
                                                                 "caller's line rides the same write (a fault for the owner: it says the "
                                                                 "leaving happened)",
}
BARE = re.compile(r"\.log\.(append|insert|extend)\(|\.log\[[^\]]*\]\s*=[^=]|\.log\s*\+=")

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


found, exempt = [], set()
for path in game_files(ROOT):
    rel = path.as_posix()
    if rel == WRITER or rel in EXEMPT:
        continue
    for i, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
        if BARE.search(line):
            key = next((k for k in EXEMPT_LINES if k[0] == rel and k[1] in line), None)
            if key:
                exempt.add(key)
            else:
                found.append(f"{rel}:{i}")
check(f"no more than {LEFT} writes to a fight's log outside the writer (a count that only falls)", len(found) <= LEFT, (len(found), found[:8]))
check("...and where one has gone, the count here is lowered", len(found) >= LEFT, (len(found), LEFT))
check("every exempt line is still there (one gone is taken off the list)", exempt == set(EXEMPT_LINES), set(EXEMPT_LINES) - exempt)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
