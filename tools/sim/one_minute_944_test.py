"""(f944) A count of one minute is worded in the singular, as one hour already was: "1 minute", "1 hour 1 minute", never "1 minutes".
describe_duration's other wordings stay: 0 minutes, 1 hour, 2 hours 5 minutes. A real caller, the map's view (a road and a place's
"away" text on the player's page), shows it for a one minute road.
Run: python tools/sim/one_minute_944_test.py"""
import os
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from engine import clock, mapview

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


CASES = {0: "0 minutes", 1: "1 minute", 2: "2 minutes", 59: "59 minutes", 60: "1 hour", 61: "1 hour 1 minute",
         62: "1 hour 2 minutes", 120: "2 hours", 121: "2 hours 1 minute", 125: "2 hours 5 minutes"}
for m, want in CASES.items():
    got = clock.describe_duration(m)
    check(f"describe_duration({m}) is {want!r}", got == want, repr(got))

# The map's view, driven with a world whose first road is one minute long.
simlib.install(simlib.Stub("warrior", 1))
g = simlib.campaign("one_minute_944")                    # (f450) the one way a test opens a campaign; its world is the map's
world = g.world
real = mapview.graph(world)
a = next(i for i in sorted(real) if real[i])
b = sorted(real[a])[0]
short = {k: dict(v) for k, v in real.items()}
short[a][b] = short[b][a] = 1
graph_of = mapview.graph
mapview.graph = lambda w: short
try:
    v = mapview.view(world, [b], a, clock.describe_duration)
finally:
    mapview.graph = graph_of
labels = [e["label"] for e in v["edges"] if {e["a"], e["b"]} == {a, b}]
aways = [n["away"] for n in v["nodes"] if n["id"] == b]
check("the map's one minute road reads '1 minute'", labels == ["1 minute"], labels)
check("the place one minute away reads '1 minute'", aways == ["1 minute"], aways)

g.close()
print()
print("FAIL: " + ", ".join(bad) if bad else "all ok")
sys.exit(1 if bad else 0)
