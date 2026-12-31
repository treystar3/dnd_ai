"""(f980) Gear is counted and moved as asked. "I give the Blade of Seven Stars to the smith" was seven of them, and refused; "both
copper daggers" dropped or stored one, and a gift of both was refused; "two bronze handaxes" named nothing, for "handaxes" and
"handaxe" were two words.
Held here: a number word in the thing's own name is no count; pieces alike in all a player can see (f822's alike) go by the count when
given (to a person, to a hire), dropped, picked up, stored and taken out; more asked than held: as for a stack; a piece that is not
alike never makes up the count; the salvage perk works once a piece; a word and its plural are one word for the axes too, and "axe" still finds a battleaxe.
Run: python tools/sim/gear_counted_980_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import actor, inventory as inv, items, quests
from llm.contracts import ActionIntent as A
from npc.models import NPC
from scenes import custody_give

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("gear_counted_980_test", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
me = ws.player
smith = next(n for n in ws.present if n.role == "smith")
for n in ws.present:
    simlib.view(n).met = True
ws.can_store = lambda: True
ws.on_talk = lambda *a, **k: None                        # what the smith answers is not this test's
ws.lot_recipient = lambda *a: True
COUNTS = []
custody_give.authorized = lambda scene, said, npc, name, count, **k: COUNTS.append(count) or True


def daggers(n=2, **other):
    return [items.make("dagger", "common", 1, name="copper dagger", **other) for _ in range(n)]


def fresh(*gear):
    me.character.inventory[:] = gear
    me.stash.clear()
    smith.possessions.clear()
    place = store.load_place("parth")
    place.ground = []
    store.save_place(place)
    store.save_player(me)
    ws.halted = False
    COUNTS.clear()
    shown.clear()


def do(kind, item, count, text, **k):
    ws.last_text = text
    with actor.bind(ws.actor), ws.operation("test", text):
        getattr(ws, f"on_{kind}")(A(kind=kind, item=item, count=count, **k), text)


units = lambda bag: sum(i.quantity for i in bag)
ground = lambda: units(ws.ground_here())
pack = me.character.inventory

# ---- a number in the name
blade = items.make("longsword", "rare", 5, name="Blade of Seven Stars")
fresh(blade)
do("give", "Blade of Seven Stars", 1, "I give the Blade of Seven Stars to the smith.", target=smith.id)
check("the Blade of Seven Stars is one blade, and given", COUNTS == [1] and [i.uid for i in smith.possessions] == [blade.uid] and not pack,
      (COUNTS, shown[-2:]))
check("a count in the item's words still counts", ws.how_many(A(kind="give", item="3 candles"), inv.make_good("candles", 5)) == 3)

# ---- both of a pair
fresh(*daggers())
do("give", "copper daggers", 2, "I give both copper daggers to the smith.", target=smith.id)
check("both given to the smith", COUNTS == [2] and units(smith.possessions) == 2 and not pack, (COUNTS, len(pack), shown[-2:]))
fresh(*daggers())
do("drop", "copper daggers", 2, "I drop both copper daggers.")
check("both dropped", (units(pack), ground()) == (0, 2), (units(pack), ground()))
check("...told once, as two", [t for k, t in shown if k == "ledger" and "x2" in t] and sum(k == "ledger" for k, _ in shown) == 1, shown)
do("pick_up", "copper daggers", 2, "I pick up both copper daggers.")
check("both picked up", (units(pack), ground()) == (2, 0), (units(pack), ground()))
do("store", "copper daggers", 2, "I store both copper daggers.")
check("both stored", (units(pack), units(me.stash)) == (0, 2), (units(pack), units(me.stash)))
do("retrieve", "copper daggers", 2, "I take both copper daggers out of the box.")
check("both taken out", (units(pack), units(me.stash)) == (2, 0), (units(pack), units(me.stash)))
check("...each a thing of its own", len({i.uid for i in pack}) == 2 and all(i.quantity == 1 for i in pack))
ws.pack_slots = lambda: 1
fresh()
me.stash.extend(daggers())
do("retrieve", "copper daggers", 2, "I take both copper daggers out of the box.")
check("room for one: one in the pack, one on the ground, and the line says one", (units(pack), ground()) == (1, 1)
      and any(k == "ledger" and t.endswith("copper dagger.") for k, t in shown), shown)
del ws.pack_slots
hire = {"id": "h980", "name": "Pae Lund", "permanent": True, "bond": 0}
fresh(*daggers())
with ws.operation("test", "a gift to a hire"):
    ws.give_to_hire(hire, A(kind="give", item="copper daggers", count=2, target="hire:h980"), "I give Pae both copper daggers.")
check("both given to a hire", not pack and hire.get("given") == ["copper dagger x2"], (len(pack), hire.get("given")))

# ---- one, too many, and not alike
fresh(*daggers())
do("drop", "copper dagger", 1, "I drop a copper dagger.")
check("one asked, one dropped", (units(pack), ground()) == (1, 1))
fresh(*daggers())
do("drop", "copper daggers", 3, "I drop three copper daggers.")
check("three asked and two held: the two dropped, as a stack's are", (units(pack), ground()) == (0, 2))
fresh(*daggers())
do("give", "copper daggers", 3, "I give three copper daggers to the smith.", target=smith.id)
check("...and a gift of three is refused, as a stack's is", units(pack) == 2 and not smith.possessions)
one, odd = daggers(1)[0], daggers(1, description="Its edge is notched.")[0]
fresh(one, odd)
check("(the two are not alike)", not inv.alike(one, odd))
do("drop", "copper daggers", 2, "I drop both copper daggers.")
check("a piece that is not alike never makes up the count", ground() == 1 and units(pack) == 1, (ground(), units(pack)))
fresh(*daggers())
stuff = []
ws.salvage = stuff.append
do("drop", "copper daggers", 2, "I drop both copper daggers.")
del ws.salvage
check("the salvage perk hears of each piece", len(stuff) == 2, len(stuff))

# ---- a word and its plural
for word in ("handaxe", "battleaxe", "greataxe", "axe", "torch", "box", "horse"):
    check(f"'{word}' and its plural are one word", inv._stem(word) == inv._stem(quests.plural(word)), (inv._stem(word), inv._stem(quests.plural(word))))
from engine import holding
check("'axe' still finds a battleaxe", bool(holding.shared_words(holding.words("axe"), holding.words("battleaxe"))))
fresh(*(items.make("handaxe", "common", 1, name="bronze handaxe") for _ in range(2)))
choice = ws.lot_for_action(pack, A(kind="sell", item="bronze handaxes", count=2), "I sell two bronze handaxes.")
check("'two bronze handaxes' names them", choice.item is not None, choice)
do("sell", "bronze handaxes", 2, "I sell two bronze handaxes to the smith.", target=smith.id)
check("...and a price is named for the two", any("two bronze handaxes" in t for _, t in shown), shown[-3:])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
