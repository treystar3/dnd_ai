"""(f1012) The fishing repair mends a plan that fishes, not a line that says the word. "I ask the smith about fishing. Next I enter the
Tilted Plough." was read as talk and move, rightly, and the repair dropped the walk. Held here: words about fishing told to someone drop
no walk; a plan that fishes keeps a walk whose own words are another deed; fishing is still one attempt where they stand, and the way to
the water still goes unless the player said they go.
Run: python tools/sim/fishing_repair_1012_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
simlib.quiet_console()
import config
config.AUDIT_ENABLED = False
from llm.contracts import ActionIntent

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


g = simlib.campaign("fishing_repair_1012", seed=8, location="trading_square")
ws = g.scene
ws.enter("trading_square")


def repaired(text: str, *steps: dict) -> list:
    return [(a.kind, a.destination) for a in ws.repair(text, [ActionIntent(**s) for s in steps])]


def walk(to: str, said: str = "") -> dict:
    return {"kind": "move", "destination": to, "summary": said}


def talk(said: str) -> dict:
    return {"kind": "talk", "speech": said, "summary": said}


INN, RIVER = "tilted_plough", "great_river_reaches"
for line, to, said in (("I ask the smith about fishing. Next I enter the Tilted Plough.", INN, "ask the smith about fishing"),
                       ("I ask the ferryman about angling. Afterwards I stroll down onto the wharf.", "wharf", "ask about angling")):
    got = repaired(line, talk(said), walk(to))
    check(f"told to someone, the walk stays: {line!r}", got == [("talk", ""), ("move", to)], got)

got = repaired("I fish in the slow water for a while. Later I enter the Tilted Plough.",
               {"kind": "other", "summary": "fish in the slow water"}, walk(INN, "enter the Tilted Plough"))
check("a plan that fishes keeps the walk that is another deed, after it", got == [("other", ""), ("move", INN)], got)
got = repaired("I enter the Tilted Plough, and later I fish from its window.",
               walk(INN, "enter the Tilted Plough"), {"kind": "other", "summary": "fish from the window"})
check("...and before it", got == [("move", INN), ("other", "")], got)

for kind in ("search", "forage", "look"):
    got = repaired("I fish in the river for my supper", {"kind": kind, "seek": "fish", "summary": "fish for supper"})
    check(f"fishing read as {kind} is one attempt where they stand", got == [("other", "")], got)
for said in ("travel to the river to fish", "walk to the river", ""):
    got = repaired("I fish in the river for my supper", walk(RIVER, said), {"kind": "other", "summary": "fish in the river"})
    check(f"the way to the water goes (walk's summary {said!r})", got == [("other", "")], got)
got = repaired("I fish in the river for my supper", walk(RIVER), {"kind": "other"})
check("...and when no step has words of its own", got == [("other", "")], got)
got = repaired("I fish in the river for my supper", walk(RIVER, "travel to the river to fish"), {"kind": "search", "seek": "fish"})
check("...and when the reading hunts for the fish too", got == [("other", "")], got)
got = repaired("I go to the river and fish", walk(RIVER, "go to the river"), {"kind": "other", "summary": "fish"})
check("they said they go: the walk stays", got == [("move", RIVER), ("other", "")], got)

# the found line through the real turn: the character gets to the inn
stub.plan = [talk("ask about fishing"), walk(INN, "enter the Tilted Plough")]
ws.turn("I ask the smith about fishing. Next I enter the Tilted Plough.")
check("the smith line through the real turn walks to the inn", ws.player.location == INN, ws.player.location)

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
