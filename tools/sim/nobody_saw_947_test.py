"""(f947) A deed that waited for its ruling keeps who saw it, and "nobody saw it" stays nobody: an empty list of witnesses is not a
missing one. act_of read `witnesses_at or those present now`, so a deed made to wait with no one there was ruled with whoever had
arrived since as an eyewitness (they then heard of it: heard_by). Only a deed with no witnesses_at at all (ruled at once) is read
from the scene as it stands.
Run: python tools/sim/nobody_saw_947_test.py"""
import os
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
from engine import deeds, events, pulse, retrieval, situation_parts

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


g = simlib.campaign("nobody_saw_947", seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
town = pulse.town_of(ws.world, "trading_square")
folk = retrieval.people_in_town(store, ws.world, town)
a, b = folk[0], folk[1]
real_present = list(ws.present)


def waited(present):
    """A deed made to wait through the real _wait, with `present` there."""
    ws.present = list(present)
    th = {"id": "th947", "title": "Trouble", "waiting": []}
    d = deeds.log(store, "gift", ws.minutes, "trading_square", by=ws.acting, npc=a.id, item="a loaf", count=1)
    d = {k: v for k, v in d.items() if k != "witnesses_at"}
    events._wait(ws, th, d)
    return th["waiting"][0]


def seen_by(row, present):
    ws.present = list(present)
    return situation_parts.act_of(ws, row)["witnesses"]


row = waited([])
check("a deed made to wait with no one there is saved with an empty list of witnesses", row.get("witnesses_at") == [], row.get("witnesses_at"))
w = seen_by(row, [b])
check("...ruled when a townsperson has since arrived: they are not a witness", b.id not in w and w == [], w)
check("...and so the ruling does not count them as having heard of it", b.id not in situation_parts.heard_by(situation_parts.act_of(ws, row)) - {a.id})

row = waited([a])
w = seen_by(row, [b])
check("a deed that waited with one witness who has since left: still that witness, not those present now", w == [a.id], w)

w = seen_by({"kind": "gift", "npc": a.id, "item": "a loaf", "place": "trading_square"}, [a, b])
check("a deed with no witnesses_at at all (ruled at once): those present, as before", w == sorted([a.id, b.id]), w)
w = seen_by({"kind": "gift", "npc": a.id, "place": "trading_square", "witnesses_at": None}, [b])
check("...and one whose witnesses_at is None is the same", w == [b.id], w)

ws.present = real_present
if bad:
    print("FAILED:", bad)
    sys.exit(1)
print("ok")
