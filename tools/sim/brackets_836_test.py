"""(f836) No authored line holds a bracket the output gate would refuse, nor a command that names an ability outright. A line of the first
contract's said 'use [ability] on the nearest wolf' to two blind testers: the model was told to keep the words, the gate refuses a
bracketed note, and the brackets shipped. (f1059) Nothing fills a bracket any more, so none may stand in data/ at all.
Held here, on data the test writes, then on the game's own: a bracket is reported with its file and key, a bare one and one in a question
too; a command naming an ability is reported, and one that may name an item, with no word of which it is; a blow's tag, a pattern the
engine compiles and the shape of a model's answer are none of these; what the game does not read is not read; the startup check holds it.
Run: python tools/sim/brackets_836_test.py"""
import shutil
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
import simlib
from engine import data_check, hygiene

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


tmp = Path(tempfile.mkdtemp(prefix="brackets836_", dir=str(simlib.saves_path())))


def found(text: str, rel: str = "world/x.yaml") -> list:
    """What the check says of a data folder that holds this one file."""
    root = tmp / f"d{len(list(tmp.iterdir()))}"
    (root / rel).parent.mkdir(parents=True)
    (root / rel).write_text(text, encoding="utf-8")
    return data_check.bracket_problems(root=root)


got = found('lessons:\n  start:\n    - "Say \'use [thing] on it\'. Or guard, or step back, or wait."\n    - "Guard."\n')
check("a bracket is reported with its file and key", len(got) == 1 and "world/x.yaml lessons.start" in got[0] and "[thing]" in got[0], got)
got = found('a: "Name it: [thing]"\n')
check("...even a bare one at the end of a line, which the gate's own test lets by", any("[thing]" in p for p in got) and not hygiene.NOTE.search("Name it: [thing]"), got)
got = found('a: "Will you cast [spel]?"\n')
check("...and one before a question mark: words, not a pattern", any("[spel]" in p for p in got), got)
got = found('a: "[h3_extra] and [what is this thing] and [a/b]"\n')
check("the gate's own refused notes are reported", len(got) == 1 and "world/x.yaml" in got[0], got)
got = found('a:\n  - "Say \'cast fireball at the wolf\' now."\n  - "Say \'use the key\' or \'use\' it."\n  - "Guard."\n')
check("a command naming an ability outright is reported, with its file and key", len(got) == 1 and "world/x.yaml a" in got[0] and "fireball" in got[0], got)
got = found('a: "Say \'use rope\' to climb."\n')
check("...and one that may name an item, as the check cannot tell them apart", len(got) == 1 and "item" in got[0], got)
check("...and it says what it cannot see", all(w in (data_check.bracket_problems.__doc__ or "") for w in ("double quotes", "other verbs", "unquoted")))
got = found('a: "The blow lands [h3] and the wolf reels [h4]."\n')
check("the damage marker is not reported", got == [], got)
got = found('p: "\\\\b(?:coin|gold)[^.!?;]{0,40}\\\\bhand\\\\b"\nq: "^[aeiou]{2}"\nj: \'Answer as ["a", "b"] or []\'\n')
check("a pattern the engine compiles and a JSON example are not words (the rule that scopes the check)", got == [], got)
got = found('a: "Say [thing]"\n', "replay/x.yaml") + found('a: "Say [thing]"\n', "measured/y.yaml")
check("recordings and measurements are not read", got == [], got)
check("the shipped data passes", data_check.bracket_problems() == [], data_check.bracket_problems()[:5])
check("the startup check holds it", "bracket_problems()" in Path(data_check.__file__).read_text(encoding="utf-8").split("def check()")[1].split("\ndef ")[0])
shutil.rmtree(tmp, ignore_errors=True)

print("\nFAILED: " + ", ".join(bad) if bad else "\nALL PASS")
sys.exit(1 if bad else 0)
