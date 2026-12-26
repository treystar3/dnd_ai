"""(f1045) A plain deed is not refused over the words around it. "Hungry, I tear into a trail ration and look about" was answered "You have
nothing like that", the reader having named the ration and the line telling no clause of the step apart.
Held here, for a drop and a use, by the thing itself moving or staying:
1. several clauses, the deed's own not told apart, the thing named by the line: done;
2. what still holds back or refuses: a denial of the deed itself, one shared across an "and" too; a thing the reader named and the line
   did not.
Run: python tools/sim/plain_deed_1045_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import inventory as inv

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("plain_deed_1045", seed=7, minutes=600, location="willowmead")
ws, store = g.scene, g.store
simlib.notes_seen(ws)


def good(kind: str, n: int = 1):
    return inv.make_good(kind).model_copy(update={"quantity": n})


def held() -> dict:
    out: dict[str, int] = {}
    for it in ws.player.character.inventory:
        out[it.good] = out.get(it.good, 0) + it.quantity
    return out


def moved(line: str, *plan: dict) -> dict:
    """What the line took from the pack, by good."""
    c = ws.player.character
    c.inventory, c.health = [good("rope"), good("torch"), good("healing_draught", 2), good("trail_ration", 2)], 5.0
    store.save_player(ws.player)
    before = held()
    shown.clear()
    stub.plan = list(plan)
    ws.play(line)
    stub.plan = None
    after = held()
    return {k: before.get(k, 0) - after.get(k, 0) for k in {*before, *after} if before.get(k, 0) != after.get(k, 0)}


drop, torch = {"kind": "drop", "item": "rope"}, {"kind": "drop", "item": "torch"}
drink, eat = {"kind": "use", "item": "healing draught"}, {"kind": "use", "item": "trail ration"}
look = {"kind": "look"}
DRAUGHT, RATION = {"healing_draught": 1}, {"trail_ration": 1}

for line, plan, want in (("I sit, uncork the healing draught and swallow it.", [drink], DRAUGHT),
                         ("Hungry, I tear into a trail ration and look about the square.", [eat, look], RATION),
                         ("I look around, sit, and munch on a trail ration.", [look, eat], RATION),
                         ("Tired, I set the rope down, sit on a crate and rest.", [drop, {"kind": "wait", "wait_minutes": 10}], {"rope": 1})):
    got = moved(line, *plan)
    check(f"1. {line}", got == want, (got, shown[:4]))
for line, plan in (("I don't drop the rope and the torch.", [drop, torch]), ("I won't drop the rope and drop the torch.", [torch]),
                   ("I never drink the healing draught.", [drink]),
                   ("I won't uncork and drink the healing draught.", [drink]), ("I don't want to sit down and eat the trail ration.", [eat]),
                   ("I look around, sit, and munch on something.", [look, eat]), ("I sigh, stretch and tear into it, then look about.", [drink, look])):
    got = moved(line, *plan)
    check(f"2. {line} nothing moves", got == {}, (got, shown[:4]))
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
