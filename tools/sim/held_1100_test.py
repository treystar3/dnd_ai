"""(f1100) A thing somebody holds up, over your hand or level with their own shoulder is in their hand still: only what is held out to you, or put
with you, passes. The check that nothing is given which the game has not given threw such a gesture away, and the joke in it."""
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1100))
simlib.quiet_console()
from engine import data_check                                                              # noqa: E402
from npc import passing, voiced                                                            # noqa: E402

BAD = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


went = lambda text: passing.refused(passing.passed(text))
KEPT = ["Bram holds the empty jar upside down over your hand, and one drop comes out.", "Odile pulls the flask out of her belt, holds it upside down over your hand, and one drop comes out.", "He holds the lamp above your head.",
        "She holds the measuring stick against your shoulder and frowns.", "Maren holds the knife out flat, level with her own shoulder.", "He holds the hook out at arm's length.", "The smith holds the blade out over the coals.",
        "She holds the letter out in front of her and squints.", "He holds the key out, away from you."]
GIVEN = ["Bram holds out a ring.", "She holds the key out.", "He holds the coin out to you.", "Odile holds the knife out, handle first.", "She holds out the purse over the counter.", "He lifts the chain over your head.", "She drops the key into your hand.",
         "He puts the letter in your hand and holds the lamp over your shoulder.", "She hands you the knife over your pack.", "He holds the ring over your palm, and drops it into your hand."]
for t in KEPT:
    check(f"held, and theirs still: {t}", went(t) == [], went(t))
for t in GIVEN:
    check(f"given: {t}", went(t) != [], went(t))
check("the table is sound", data_check.check() == [], data_check.check())
check("...and refuses no pattern", any("own_place" in p for p in voiced.problems({**voiced.V, "passing": {**voiced.V["passing"], "own_place": "("}})), "")
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
sys.exit(1 if BAD else 0)
