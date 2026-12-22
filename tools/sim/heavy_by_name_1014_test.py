"""(f1014) A thing is too heavy by what it is, its name, never by the sentence about it, which also says where it lies: a lantern lying by
the stalls was tagged heavy and stayed rooted to the ground. The tags read from the name alone are listed in data/rules/objects.yaml
(of_the_name); every other tag still reads the sentence. Each pick-up goes through the real turn, for a first and a second character.
Run: python tools/sim/heavy_by_name_1014_test.py"""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import PLACE, SECOND, Room, check, finish

from engine import objects

room = Room("heavy_by_name_1014")


def put(name, what):
    return room.inside(lambda w: objects.make(w.store, PLACE, name, what, "authored", w.minutes))[0]


def lying(thing):
    e = room.store.load_entity(thing.ref)
    return e is not None and e.state == "here"


# ---------- where a thing lies does not weigh it down
for who, name, short, what in (("", "a lantern", "lantern", "A tin lantern lying by the stalls."),
                               (SECOND, "a bone shield", "bone shield", "A bone shield on the merchant's stall, tagged at fourteen silver."),
                               (SECOND, "a dagger", "dagger", "A dagger stuck in the table."),
                               ("", "a coil of twine", "coil of twine", "Twine hanging on the fence post.")):
    thing = put(name, what)
    check(f"{name} is heavy for where it lies", "heavy" not in thing.data["tags"], thing.data["tags"])
    r = room.say(f"I pick up the {short}.", who=who, kind="pick_up", item=short)
    check(f"{name} cannot be picked up ({who or 'first'})", not lying(thing) and not r.failures
          and not any("too heavy" in t for t in r.shown + r.told), (r.shown, r.told, r.failures))

# ---------- what is heavy by its name stays where it is
for who, name, short, what in (("", "the oak table", "oak table", "Scarred and stained."),
                               (SECOND, "a boulder", "boulder", ""),
                               ("", "the anvil", "anvil", "Black iron, cold to the touch."),
                               (SECOND, "the stone fountain", "stone fountain", "Its basin worn smooth.")):
    thing = put(name, what)
    check(f"{name} is not heavy by its name", objects.heavy(thing), thing.data["tags"])
    room.say(f"I pick up the {short}.", who=who, kind="pick_up", item=short)
    check(f"{name} is carried off ({who or 'first'})", lying(thing))

# ---------- every other tag still reads the sentence
hung = put("a tin lamp", "A tin lamp hung on a rope.")
check("a thing can be climbed for what it hangs on", "climbable" not in hung.data["tags"] and "climbable" in objects.tags_for("a rope ladder"), hung.data["tags"])
rag = put("a rag", "An oily cloth.")
check("another tag no longer reads the sentence about a thing", "flammable" in rag.data["tags"], rag.data["tags"])

# ---------- the list is data, checked at startup
check("the data has a fault as shipped", objects.problems() == [], objects.problems())
for wrong in (["heavy", "weighty"], "heavy", None):
    with patch.dict(objects.O, {"of_the_name": wrong}):
        found = objects.problems()
    check(f"of_the_name {wrong!r} is not reported at startup", any("of_the_name" in p for p in found), found)

finish()
