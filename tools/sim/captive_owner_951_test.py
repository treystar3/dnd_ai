"""(f951) The room for another prisoner is counted from the captives of the character who fights, not from those of the literal id
"player": a second character's fight counted the first character's column against them and not their own. Cases: the first character
walks the most bound and the second wins a fight where someone yields (the second takes one); the second walks the most and the
first holds none (no room); one character, as before (room by what they walk, and none past the cap).
Run: python tools/sim/captive_owner_951_test.py"""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from engine import entities
from scenes import combat_scene as cs
from storage import saves

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NAME = "captive_owner_951"
g = simlib.campaign(NAME, cls="warrior", seed=5, location="parth")
ws, store, world = g.scene, g.store, g.scene.world
svc = cs.service_of(ws)
CAP = entities.L["captive"]["most_escorted"]
FIRST = ws.acting


def walk(owner, n, tag):
    """n captives walking bound at this owner's side."""
    for i in range(n):
        entities.begin(store, "captive", f"captive:{tag}{i}", f"{tag} {i}", ws.minutes, initial="escorted", owner=owner,
                       links={"npc": f"{tag}{i}"})


def yielded(i):
    return types.SimpleNamespace(category=world.bestiary["bandit"].category, name=f"bandit {i + 1}", level=3, creature="bandit", id=f"e{i}")


def taken(serial, n=2):
    return len(svc.captives(types.SimpleNamespace(serial=serial), [yielded(i) for i in range(n)], ws.player_of(ws.acting).location))


# ---- one character: room is the cap less what they walk
check("(one character, nobody walking: both who yielded are taken)", CAP >= 2 and taken(1) == 2, taken(1))
walk(FIRST, CAP - 1, "mine")
check("one character walking all but one: one more is taken", taken(2) == 1, taken(2))
walk(FIRST, 1, "last")
check("...and at the most, none", taken(3) == 0, taken(3))

# ---- the case that found it: the first character walks the most, the second fights
ws.player.character.id = "second"
check("(the fighting character goes by another id than the first's)", ws.acting == "second" and FIRST != "second")
check("the first character's column is not the second's: the second takes one", taken(4) >= 1, taken(4))

# ---- a second case of the kind: the second walks the most, the first holds none
for e in store.find_entities(kind="captive"):
    entities.move(store, e, "released", ws.minutes)
check("(the first character's captives are let go; the second fights alone)", not store.find_entities(kind="captive", state=("escorted",)))
walk("second", CAP, "theirs")
check("the second character walking the most has no room, whoever else holds none", taken(5) == 0, taken(5))
store.close()
saves.drop(NAME)
print("FAILED: " + ", ".join(bad) if bad else "all ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
