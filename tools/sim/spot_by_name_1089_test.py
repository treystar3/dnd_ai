"""(f1089) A part of a place is searched by its name. "The alcove" was taken for a hunt, because "the" is inside "panther" and the search asked
for the letters anywhere in a creature's name, so the clue there was missed. And in a hunt "the wolves" could turn up a panther.
Held here:
- a common word, or letters inside a name, names no creature; every creature is still found by its own name and its plural;
- a kind still finds its longer words (a werewolf is a wolf), and a word of a name still finds the name (dire, black);
- a search at a part is of the part by its own name, whatever creature shares a word of it, and by what is seen there; a search for a
  creature there is still a hunt.
Run: python tools/sim/spot_by_name_1089_test.py"""
import sys
import types
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from maren_day import WOOD, check, finish, game
from engine import encounters, notes, quests

g, ws = game("spot_by_name_1089", location=WOOD, mentor={"stage": "done", "paid": 0, "troll_done": True})
world, every = ws.world, list(ws.world.bestiary)
names = lambda seek: {world.bestiary[c].name for c in encounters.matching(world, every, seek)}
for seek in ("the alcove", "the marks on the wall", "the dry chamber", "the altar", "any", "all of them", "the", "for her", "the old well", "under the bed", "a light", "the hand"):
    check(f"{seek!r} names no creature", not names(seek), sorted(names(seek))[:5])
lost = [c for c in every for word in (world.bestiary[c].name, quests.plural(world.bestiary[c].name), notes.quarry_word(world, c)) if c not in encounters.matching(world, [c], word)]
check("every creature is found by its name, its plural, and the word its quarry is typed with", not lost, lost[:8])
check("'the wolves' are wolves, dire and were among them, and no panther", {"Wolf", "Dire Wolf", "Werewolf"} <= names("the wolves") and "Panther" not in names("the wolves"), names("the wolves"))
check("a word of a name finds it, and letters inside one do not", "Dire Wolf" in names("dire beasts") and "Pirate" not in " ".join(names("rats")) and "Triceratops" not in names("rats"), names("rats"))
check("a short word ends no longer one", "Cockatrice" not in names("ice") and "Feathered Wyrm" not in names("red"), names("ice"))
check("rats are wererats too, and a rat is one of a swarm of rats", "Wererat" in names("rats") and "Swarm of Rats" in names("a rat"), names("a rat"))
check("'a panther' is still a panther", "Panther" in names("a panther"))

part = lambda name, **data: types.SimpleNamespace(ref="feature:x", name=name, data={"holds": "none", **data})
here = lambda e, seek, text="": ws.about_spot(e, seek, text or f"I search {seek}")
alcove, tree = part("the dry alcove", clue="Three marks, cut low."), part("the old tree", clue="A name, cut in the bark.")
for e, seek in ((alcove, "the alcove"), (alcove, "alcove"), (alcove, "the dry alcove"), (alcove, "the marks on the wall"), (alcove, "scratches"), (alcove, ""), (tree, "the old tree"),
                (tree, "the tree"), (part("the wolf den"), "the den"), (part("the giant stones"), "the stones")):
    check(f"at {e.name}, {seek!r} is of the part", here(e, seek))
for e, seek in ((alcove, "wolves"), (alcove, "the wolves"), (tree, "wolves near the old tree"), (part("the wolf den"), "wolf"), (alcove, "any panthers"), (alcove, "harpies"), (alcove, "zombies"), (alcove, "ochre jellies"), (alcove, "a wererat"), (alcove, "boar tracks")):
    check(f"at {e.name}, {seek!r} is a hunt", not here(e, seek) and not here(e, seek, f"I look around for {seek}"))
check("a creature's describing word alone, said of a part, is no hunt", here(part("the black altar"), "the black altar") and here(part("the dry alcove", clue="x"), "the black marks on the wall"))
g.close()
finish()
