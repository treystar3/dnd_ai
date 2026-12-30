"""(f1098) What somebody brings up of their own is what the line put them in mind of: a line nearer to something else they know is about that, and
nothing of theirs is told over it. A joke about the draught they shared is not an opening to say that she could eat."""
import collections
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1098))
simlib.quiet_console()
from engine import data_check, mentor                                                      # noqa: E402
from npc import authored                                                                   # noqa: E402

BAD = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


MILLER = {"gender": "male", "knows": [
    {"id": "wheel", "asked": ["Who mended the broken wheel for you?"], "text": "You mended the wheel for him."},
    {"id": "drink", "asked": ["Will you have a drink with me?"], "text": "He drinks nothing but milk.", "brings": True},
    {"id": "flood", "asked": ["Is the weir open?"], "when": {"flood": True}, "text": "The weir is open.", "brings": True}]}
own = lambda line, told=(), **now: authored.known_lines(MILLER, line, now, told)
check("1. a line nearest to a thing of his brings it up", own("I could do with a drink.").brings[0] == "drink", own("I could do with a drink."))
both = own("I mended the broken wheel, so you owe me a drink.")
check("...one nearer to something else he knows does not, and that is what bears on it", both.brings == ("", "") and next(i for i, _ in both.rows if i) == "wheel", both)
check("...what is true only today he still brings up whatever is said", own("I mended the broken wheel, so you owe me a drink.", flood=True).brings[0] == "flood")
check("...a thing told is not brought up again", own("I could do with a drink.", told=("drink",)).brings == ("", ""))

# ---------------------------------------------------------------- Maren: the first two in the order the meaning model put them in (2026-12-29); the figures are only an order
from engine import relevance                                                               # noqa: E402
real = relevance.asked_for
NEAR = {"That bottle was mine, you know. You owe me a drink.": {"thanks_even": 0.80, "eat": 0.78}, "You were amazing.": {"thanks_even": 0.80, "hammer": 0.77}, "I could eat a horse.": {"eat": 0.82, "thanks_even": 0.62}}
relevance.asked_for = lambda line, asks, k=8, floor=None: {i: v for i, v in NEAR.get(line, {}).items() if i in asks and v >= (floor or 0.6)}
NOW = {"gave_draught": True, "troll": True, "fight": "", "last_day": False, "stage": "done", "answered": {}}
slots = collections.defaultdict(lambda: "x", who="you")
hers = lambda line: authored.known_lines(mentor.M["npc"], line, NOW, (), slots).brings[0]
check("2. a joke about the draught, or praise for the fight, is not told over with something of hers", [hers("That bottle was mine, you know. You owe me a drink."), hers("You were amazing.")] == ["", ""], [hers("That bottle was mine, you know. You owe me a drink."), hers("You were amazing.")])
check("...and talk of food still is", hers("I could eat a horse.") == "eat", hers("I could eat a horse."))
NEAR |= {"ah. trousers": {"hammer": 0.76}, "im the best": {"hammer": 0.92}, "nobody is as good as i am at this": {"hammer": 0.76}}      # as the meaning model put them
check("...a word or two brings a story up only when it all but asks for it (f1147)", [hers(x) for x in ("ah. trousers", "im the best", "nobody is as good as i am at this")] == ["", "hammer", "hammer"],
      [hers(x) for x in ("ah. trousers", "im the best", "nobody is as good as i am at this")])
relevance.asked_for = real
check("3. the tables are sound", data_check.check() == [], data_check.check())
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
sys.exit(1 if BAD else 0)
