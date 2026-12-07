"""(f814) The move's rule has one home (engine/ways.py) and the wind-up's miss one (engine/combat.py wind_up): the copies of either
in the game's code (game_files) are counted here, each a count that may only fall. A fall back's transition called outside the
battlefield, the pick of an elevated zone joined to the fighter's, a "covered" test of a line held in a zone, and a test of a
wind-up's miss by when its target last moved. Where a count falls, it is lowered here.
Run: python tools/sim/move_rule_guard_814_test.py"""
import re
import sys
from pathlib import Path
sys.path.insert(0, "tools/sim")
from game_files import game_files                               # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


# what, the pattern, its homes (not counted), the copies left elsewhere and why each is left
GUARDS = (
    ("a fall back's transition called", re.compile(r"\b(bf|battlefield)\.withdraw\("), ("engine/battlefield.py", "engine/ways.py"), 3,
     "combat.retreat (the action's, priced), FightService.apply_step (the free step back), movement.py shift (an ability's)"),
    ("an elevated zone picked from those joined", re.compile(r"adjacent\([^)]*\).*has\(.elevated"), ("engine/ways.py",), 0, ""),
    ("a line held in a zone tested for cover", re.compile(r"any\(.*can_hold\(.*hostile|any\(.*hostile.*can_hold\("),
     ("engine/ways.py",), 1, "battlefield.protected: a backliner screened from a blow, not a fighter leaving"),
    ("a wind-up's miss tested by when its target moved", re.compile(r"move_round\s*>="), (), 1, "engine/combat.py wind_up, the rule itself"),
)

files = [(p.as_posix(), (ROOT / p).read_text(encoding="utf-8").splitlines()) for p in game_files(ROOT)]
for what, pat, homes, most, why in GUARDS:
    found = [f"{rel}:{i}" for rel, lines in files if rel not in homes for i, line in enumerate(lines, 1) if pat.search(line)]
    check(f"{what}: no more than {most} outside its home ({why or 'none'})", len(found) <= most, found)
    check(f"...and where one has gone, the count here is lowered ({what})", len(found) >= most, (len(found), most))
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
