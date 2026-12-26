"""(f1046) The first walk after a save is opened is an arrival. quirk_tick compared the place with a mark an open left empty, so the first
place walked to was never told to the world: no visit in the record, no errand, no view of the companions on where they had come.
Held here: the first walk after an open, by a line and by the map, and after a look around: one visit each; staying put: none; a walk a
fight broke into: the visit once the fight is over.
Run: python tools/sim/first_walk_1046_test.py"""
import io
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
sys.stdout = io.StringIO()                                   # the pane and the header: the checks print apart
from engine.domain_events import Visited

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("first_walk_1046", seed=4, minutes=600, turn=3, location="parth")


def visits(*lines) -> list[str]:
    """The save opened in Parth, these lines played: the places the world was told of."""
    ws = g.reopen()
    ws.enter("parth")
    ws.store.save_player(ws.player)
    ws = g.reopen()
    seen = []
    ws.session.bus.subscribe(Visited, lambda e: seen.append(e.place))
    for line, plan in lines:
        stub.plan = plan
        ws.play(line)
        stub.plan = None
    return seen


WALK = ("I walk to the trading square.", [{"kind": "move", "destination": "trading_square"}])
LOOK = ("I look around.", [{"kind": "look"}])
for name, lines, want in (("a walk", [WALK], ["trading_square"]), ("a walk by the map", [("#goto trading_square", None)], ["trading_square"]),
                          ("a look, then a walk", [LOOK, WALK], ["trading_square"]), ("a look alone", [LOOK], [])):
    got = visits(*lines)
    check(f"{name}, first thing after an open: {len(want)} visit", got == want, got)

ws = g.reopen()
seen = []
ws.session.bus.subscribe(Visited, lambda e: seen.append(e.place))
here = ws.player.location
with ws.operation("test", "a fight on arriving"):
    ws.enter("trading_square" if here != "trading_square" else "parth")
    ws.combat = object()
    ws.quirk_tick()
    during = list(seen)
    ws.combat = None
    ws.quirk_tick()
check("a walk a fight broke into: told once the fight is over", during == [] and seen == [ws.player.location], (during, seen))
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
