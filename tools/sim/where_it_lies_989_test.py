"""(f989) Where a thing lies does not make it heavy, or cover: tags_for read every word of a thing's name and what it is, so a
lantern "hanging from one of the market stalls" was too heavy to carry off, for the stall. 'heavy' and 'cover' are read from what
the thing itself is (engine/objects.py _itself); every other tag is read from all the words, as before.
Held here, through the real pick-up: the lantern and others are carried, an anvil is not; by the tags: what is heavy stays heavy
and still gives cover, what a thing is made of after "of" counts, and a letter still burns.
Run: python tools/sim/where_it_lies_989_test.py"""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 989)
simlib.install(stub)
simlib.quiet_console()
from engine import battlefield_builder, features, objects   # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("where_it_lies_989_test", seed=989, location="parth")
ws, store = g.scene, g.store
here = ws.player.location
told = []
ws.narrate = lambda event, text="": told.append(str(event))


def pick_up(name, what):
    """A thing made here, then picked up by the typed line's own handler; its row afterwards."""
    with ws.operation("test", "make"):
        e = objects.make(store, here, name, what, minute=ws.minutes)
    told.clear()
    line = f"I pick up {objects.name_of(name)}"
    with ws.operation("action", line):
        ws.on_pick_up(types.SimpleNamespace(item=objects.name_of(name), count=1), line)
    got = store.load_entity(e.ref)
    with ws.operation("test", "clear"):
        for o in ws.carried_things():
            objects.drop(store, o, "where_it_lies_elsewhere", ws.minutes)
    return got


for name, what in (("a lantern", "hanging from one of the market stalls"), ("a mug", "left on a table"),
                   ("an empty sack", "by the mill door")):
    e = pick_up(name, what)
    check(f"{name}, {what}: carried off", e is not None and e.state == "carried", (e and e.state, e and e.data["tags"], told))
e = pick_up("an anvil", "")
check("an anvil is never carried off", e is not None and e.state == "here" and any("too heavy" in t for t in told),
      (e and e.state, told))

tags = objects.tags_for
for name, what in (("a cart", "loaded with hay"), ("a boulder", "half sunk in the mud"), ("a row of barrels", ""),
                   ("a stack of crates", "piled high"), ("the near wall", ""), ("a row of barrels", "standing shoulder high"),
                   ("a barricade of overturned carts", "")):
    got = tags(name, what)
    check(f"{name}, {what}: heavy", "heavy" in got, got)
for name, what in (("a row of barrels", ""), ("a stack of crates", "piled high"), ("the near wall", "")):
    got = tags(name, what)
    check(f"{name}, {what}: still gives cover", "cover" in got, got)
for name, what in (("the lantern", "hanging from one of the market stalls"), ("a mug", "left on a table"),
                   ("a handful of barrel staves", ""), ("a splinter of the door", ""), ("a coin", "among the tree roots"),
                   ("a loose plank", "off a broken cart"),
                   ("a coat", "draped upon a bench")):
    got = tags(name, what)
    check(f"{name}, {what}: neither heavy nor cover", not {"heavy", "cover"} & set(got), got)
got = tags("a sealed letter", "written on thick parchment")
check("the letter still burns: other tags read every word", "flammable" in got, got)
got = tags("the lantern", "hanging from one of the market stalls")
check("...and the lantern still gives light", "light_source" in got, got)

# a barricade is one itself, whatever it was thrown up from
got = tags("a barricade", "thrown up from market tables")
check("a barricade, thrown up from market tables: heavy and cover", {"heavy", "cover"} <= set(got), got)


def ground(spot, name, what):
    """The zone a fight opens in at a new part of the place where this thing stands."""
    with ws.operation("test", "set the ground"):
        part = features.register(ws, here, spot, "ruin", "", "known", "authored", extra={"holds": "none"})
        objects.make(store, here, name, what, minute=ws.minutes, part=part.ref)
    ws.player_of(ws.acting).spot = part.ref
    field = battlefield_builder.for_scene(ws)
    return field.zones[field.player_start or field.start]


zone = ground("the broken lane", "a barricade", "thrown up from market tables")
check("a fight where such a barricade stands has it as cover", zone.name == "the broken lane" and zone.has("cover"), zone)
zone = ground("the quiet corner", "a mug", "left on a table")
check("a fight where only a mug left on a table lies has no cover from it", not zone.has("cover"), zone)

g.close()
print("\n" + ("FAILED: " + ", ".join(bad) if bad else "all passed"))
sys.exit(1 if bad else 0)
