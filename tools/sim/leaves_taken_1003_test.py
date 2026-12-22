"""(f1003) What a standing fact holds is picked up like anything else in reach (scenes/inventory_actions.py; engine/lasting.py take), and a
fact on a loose thing ends when that thing goes. A purse under a floorboard could not be had back, since no handler looked there. Each
check is named by the fault it catches; the second case is a second character standing beside the first. The key stays off: what stands
binds whatever it says. Run: python tools/sim/leaves_taken_1003_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish

from core.models import Item
from engine import holding, inventory, lasting, objects

room = Room("leaves_taken_1003")
me = room.ws.acting


def mine(ws, *uids):
    return [r for r in holding.reach(ws, ws.acting, ("worn", "pack", "hand")) if r.id in uids]


def leave(what, *uids, who="", on=None, **more):
    return room.inside(lambda w: lasting.leave(w, w.acting, on=on or f"place:{PLACE}", at=more.pop("at", ""), what=what, things=mine(w, *uids), **more), who)[0]


def pick(name, text="", who=""):
    r = room.say(text or f"I pick up the {name}.", who=who, kind="pick_up", item=name)
    check(f"after picking up the {name}: a thing is doubled or lost, or the step fails", room.sound() == [] and not r.failures, (room.sound(), r.failures))
    return r


def stands(fact):
    return lasting.standing(room.store, fact.ref) is not None


def rows(r, *kinds):
    return [x for x in r.rows if x["kind"] in kinds]


# ---------- an item, by name
hung = leave("An ash quarterstaff leans in the chimney corner.", "STAFFA")
r = pick("ash quarterstaff", "I take the ash quarterstaff back.")
check("a thing a fact holds cannot be had back, or comes back as another", room.where("STAFFA") == ["first pack"], (room.where("STAFFA"), r.shown))
ended = room.store.load_entity(hung.ref)
check("the fact stands on without it, or its row does not say why", ended.state == "ended" and "taken" in str(ended.model_dump()), ended)
check("the player is not told", any("Back in the pack: ash quarterstaff" in t for t in r.shown), r.shown)

# ---------- what lies here is still picked up, by the better name
leave("A dagger is stuck in the mantel.", "DAGGERA")
room.inside(lambda w: (lambda st: (inventory.leave_on_ground(st, Item(uid="HANDAXE", base="handaxe", name="handaxe"), w.minutes), w.store.save_place(st)))(w.store.load_place(PLACE)))
pick("handaxe")
check("what lies on the ground is not picked up beside a fact that holds something", "handaxe" in [i.name for i in room.character().inventory] and room.where("DAGGERA") == ["fact standing"],
      (room.where("HANDAXE"), room.where("DAGGERA")))

# ---------- absence binds the other rules, with no change to them
r = room.say("I drop the dagger.", kind="drop", item="dagger")
check("a thing in a fact's keeping is dropped", room.where("DAGGERA") == ["fact standing"] and rows(r, "refused"), (room.where("DAGGERA"), r.rows))
r = room.say("I equip the dagger.", kind="equip", item="dagger")
check("...or put on", room.where("DAGGERA") == ["fact standing"], (room.where("DAGGERA"), r.shown))
r = room.say("I sell the dagger.", kind="sell", item="dagger")
check("...or sold", room.where("DAGGERA") == ["fact standing"] and room.character().coins == 1000, (room.where("DAGGERA"), r.shown))

# ---------- a secret
board = leave("A coil of rope lies under the loose floorboard.", "ROPEA", secret=True, at="under the floorboard")
r = pick("rope", "I pick up the rope.", SECOND)
check("a thing a secret holds is offered to one who does not know of it", room.where("ROPEA") == ["fact standing"] and stands(board), (room.where("ROPEA"), r.shown))
check("...or the secret is told in the refusal", not any("floorboard" in t for t in r.shown), r.shown)
r = pick("rope", "I take back the rope.")
check("the one who hid it cannot have it back", room.where("ROPEA") == ["first pack"] and not stands(board), (room.where("ROPEA"), r.shown))

# ---------- a second character's, and one's own first
theirs = leave("A quarterstaff stands behind the door.", "STAFFB", who=SECOND)
own = leave("A quarterstaff stands by the hearth.", "STAFFA")
pick("ash quarterstaff", "I take my ash quarterstaff.")
check("the other's is taken for one's own", room.where("STAFFA") == ["first pack"] and room.where("STAFFB") == ["fact standing"], (room.where("STAFFA"), room.where("STAFFB")))
r = pick("ash quarterstaff", "I take the ash quarterstaff.")
check("a second character's open thing is out of everyone's reach", room.where("STAFFB") == ["first pack"] and not stands(theirs), room.where("STAFFB"))

# ---------- a full pack
full = leave("A dagger is pinned to the notice board.", "STAFFB")
c = room.character()
spare = list(c.inventory)
c.inventory += [Item(uid=f"FULL{i}", base="handaxe", name="handaxe") for i in range(room.ws.pack_slots() - len(c.inventory))]
room.store.save_player(room.ws.player_of(me))
r = pick("ash quarterstaff")
NO_ROOM = "There is no room in your pack for ash quarterstaff, so it stays where it is."
check("a full pack loses the thing or ends the fact", room.where("STAFFB") == ["fact standing"] and stands(full), room.where("STAFFB"))
check("...and the player is not told why", NO_ROOM in r.shown and rows(r, "refused"), r.shown)
room.character().inventory[:] = spare
room.store.save_player(room.ws.player_of(me))

room.inside(lambda w: lasting.end(w, me, full, things="left"))
pick("ash quarterstaff")


# ---------- a hidden thing not had: whatever refuses it, the rows are for those who know of it
def hidden_no(text, name, words):
    r = room.say(text, kind="pick_up", item=name)
    mine_only = [f"character:{me}"]
    named = [x for x in r.rows if x["kind"] in ("refused", "failed")]
    check(f"a hidden thing is named to everyone when it is not had ({words})", named and all(x.get("visible_to") == mine_only for x in named)
          and any(words in t for t in r.shown + r.told + [str(named)]), (r.rows, r.shown))


sack = leave("A dagger lies under the hearthstone.", "STAFFB", secret=True)
room.character().inventory += [Item(uid=f"FULL{i}", base="handaxe", name="handaxe") for i in range(room.ws.pack_slots() - len(room.character().inventory))]
room.store.save_player(room.ws.player_of(me))
hidden_no("I pick up the ash quarterstaff.", "ash quarterstaff", "no room in your pack")
room.character().inventory[:] = spare
toys = [room.inside(lambda w, i=i: objects.make(w.store, PLACE, f"a clay cup {i}", "A cup.", "authored", w.minutes))[0] for i in range(objects.O["carried_most"])]
bell = room.inside(lambda w: objects.make(w.store, PLACE, "a brass bell", "A bell.", "authored", w.minutes))[0]
room.inside(lambda w: objects.take(w.store, w.store.load_entity(bell.ref), me, w.minutes))
gong = leave("A brass bell lies under the hearthstone.", bell.ref, secret=True)
for t in toys:
    room.inside(lambda w: objects.take(w.store, w.store.load_entity(t.ref), me, w.minutes))
hidden_no("I pick up the brass bell.", "brass bell", "full")
for e in [e for e in objects.carried(room.store, me) if e.ref != room.whistle.ref]:
    room.inside(lambda w: objects.change(w.store, e, "destroyed", w.minutes, "broken up"))
room.character().inventory += [Item(uid=f"OLD{s}", base="quarterstaff", name="oak quarterstaff", source=s) for s in ("Old Tam", "Nell")]
room.store.save_player(room.ws.player_of(me))
two = leave("Two staves lie under the hearthstone.", "OLDOld Tam", "OLDNell", secret=True)
hidden_no("I pick up the oak quarterstaves.", "oak quarterstaves", "Which one")
for f in (sack, gong, two):
    room.inside(lambda w: lasting.end(w, me, f))
full = leave("A quarterstaff stands by the hearth.", "STAFFB")

# ---------- the heap, and loose things
heap_of = room.inside(lambda w: lasting.end(w, me, full, things="left"))
r = pick("ash quarterstaff")
check("what a fact let go of is out of reach", room.where("STAFFB") == ["first pack"], (room.where("STAFFB"), r.shown))
toy = leave("A tin whistle hangs from the lamp hook.", room.whistle.ref)
r = pick("tin whistle", who=SECOND)
row = room.store.load_entity(room.whistle.ref)
check("a loose thing a fact holds does not come back to the hand", (row.state, row.owner) == ("carried", SECOND) and not stands(toy), (row, r.shown))

# ---------- coin
purse = leave("A purse of coin lies in the flour jar.", coin=300, at="in the flour jar")
other = leave("Ten coppers lie on the sill.", who=SECOND, coin=10)
r = room.say("I take my coins back out of the flour jar.", kind="pick_up", item="coins")
check("coin a fact holds cannot be had back", room.character().coins == 1000 and not stands(purse) and stands(other), (room.character().coins, r.shown))
hidden = leave("Coin lies behind the loose brick.", coin=200, secret=True)
r = room.say("I pick up 5 copper from the sill.", who=SECOND, kind="pick_up", item="copper")
left = lasting.standing(room.store, other.ref)
check("the amount named is not the amount taken", room.character(SECOND).coins == 995 and left is not None and left.data["coin"] == 5, (room.character(SECOND).coins, left, r.shown))
r = room.say("I pick up the coins.", who=SECOND, kind="pick_up", item="coins")
r = room.say("I pick up the coins.", who=SECOND, kind="pick_up", item="coins")
check("coin a secret holds is found by one who does not know of it", room.character(SECOND).coins == 1000 and stands(hidden)
      and any("There's no coin lying here" in t for t in r.shown), (room.character(SECOND).coins, r.shown))

# ---------- a fact on a loose thing goes when the thing goes, in that same step
def tied(ref, what, **more):
    return leave(what, "ROPEA", on=ref, **more)


crate = room.inside(lambda w: objects.make(w.store, PLACE, "a small box", "A plain box.", "authored", w.minutes))[0]
knot = tied(crate.ref, "A rope is knotted round the small box.")
r = room.say("I pick up the small box.", kind="pick_up", item="small box")
check("a fact stands on a thing that was carried off", not stands(knot) and room.store.load_entity(crate.ref).state == "carried", (room.store.load_entity(knot.ref), r.shown))
check("...or what it held is lost", room.where("ROPEA") == ["fact ended", "fact standing"] or room.where("ROPEA") == ["fact standing"], room.where("ROPEA"))
check("...or nobody is told", any("Now lying loose here: 2 rope" in t or "Now lying loose here: rope" in t for t in r.shown), r.shown)
pick("rope")
room.inside(lambda w: objects.drop(w.store, w.store.load_entity(crate.ref), PLACE, w.minutes))
knot = tied(crate.ref, "A rope is knotted round the small box.")
room.inside(lambda w: objects.change(w.store, w.store.load_entity(crate.ref), "broken", w.minutes, "gave way"))
check("a fact on a thing that broke where it lies ends", stands(knot))
room.inside(lambda w: objects.change(w.store, w.store.load_entity(crate.ref), "destroyed", w.minutes, "burned"))
check("a fact stands on a thing that is destroyed", not stands(knot) and any(r.id == "ROPEA" for r in lasting.held(room.store, PLACE, SECOND)), room.where("ROPEA"))
pick("rope")


blanket = leave("A blanket lies over the stray dog.", on=room.dog.ref)


def move_and_mark(w):
    new = lasting.leave(w, me, on=room.dog.ref, at="", what="The stray dog sits at the corner table.")
    objects.displace(w.store, w.store.load_entity(room.dog.ref))
    return new


sat = room.inside(move_and_mark)[0]
check("a thing moved within the place keeps what stood on it before, or loses what this same act left on it", not stands(blanket) and stands(sat))

# ---------- coming to a place works out what no longer stands there
old = leave("Chalk dust lies on the sill.")
room.reopen()


def aged(w):
    f = lasting.standing(w.store, old.ref)
    f.since = w.minutes - 61 * 1440
    w.store.save_entity(f)


room.inside(aged)
away = next(p for p in room.ws.world.neighbors(PLACE))
room.inside(lambda w: w.enter(away))
check("leaving a place wears its facts away", stands(old))
room.inside(lambda w: w.enter(PLACE))
check("a fact past its days stands when someone comes to the place", not stands(old) and stands(hidden))

# ---------- found natively with the key on too: no ruling is asked
leave("A dagger is stuck in the mantel.", "ROPEA")
with KEY():
    r = room.say("I pick up the rope.", kind="pick_up", item="rope")
check("a thing a fact holds is sent to the ruling", not r.asked and room.where("ROPEA") == ["first pack"], (len(r.asked), room.where("ROPEA"), r.shown))
check("a thing is doubled or lost", room.sound() == [], room.sound())
finish()
