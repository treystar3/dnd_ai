"""(f1001) Standing facts never grow without bound, and nothing held is ever lost to a cap (data/rules/lasting.yaml; engine/lasting.py).
Past a count the oldest that hold nothing and shut nothing end, a secret last; then the oldest that hold something and shut nothing are
folded into the place's heap, their things still held by their own ids. No count unbars a way, tells a secret or loses a thing. A fact
nobody could miss ends sixty days on, when a character next stands there; one that holds a thing or shuts a way never ends by age.
Run: python tools/sim/lasting_caps_1001_test.py"""
import sys

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 7))
SHOWN = simlib.quiet_console()
from core.models import Item
from engine import actor, features, holding, inventory, lasting, objects
from tools import turn_items

PLACE = "trading_square"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def act(ws, fn):
    out = []
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting) as saved:
        assert saved
        with ws.operation("test:f1001", "leave a thing") as op:
            out.append(fn())
    assert op.state == "committed", op.failure
    return out[0]


L = lasting.L
g = simlib.campaign("lasting_caps_1001", seed=7, location=PLACE)
ws, store = g.scene, g.store
ws.enter(PLACE)
me = ws.acting
with ws.operation("test", "stage"):
    doors = features.register(ws, PLACE, "the double doors", "tunnel", "A pair of tall doors.", "known", "authored")


def standing(place=""):
    return store.find_entities(kind="fact", state="standing", place=place or PLACE)


def bare(i, on="", **kw):
    return lasting.leave(ws, me, on=on or f"place:{PLACE}", at="on the long table", what=f"Tally {i} is cut in the long table.", **kw)


def holding_one(i, **kw):
    """A fact that holds a dagger of its own, given to the character first."""
    p = ws.player_of(me)
    p.character.inventory.append(Item(uid=f"D{i}", base="dagger", name="dagger"))
    store.save_player(p)
    ref = next(r for r in holding.reach(ws, me, ("pack",)) if r.id == f"D{i}")
    return lasting.leave(ws, me, on=f"place:{PLACE}", at="", what=f"Dagger {i} is driven into the post.", things=[ref], **kw)


# ---- the place's cap
wedge = act(ws, lambda: lasting.leave(ws, me, on=doors.ref, at="", what="Packed snow holds the doors.", shuts=True))
first_held = act(ws, lambda: holding_one(0))
bares = [act(ws, lambda i=i: bare(i)) for i in range(L["per_place"] - 2)]
check("a place holds its cap", len(standing()) == L["per_place"], len(standing()))
SHOWN.clear()
last = act(ws, lambda: bare(99))
left = {f.ref for f in standing()}
check("one more and the oldest that holds and shuts nothing goes, never the new one, the wedge or the dagger's", len(left) == L["per_place"]
      and bares[0].ref not in left and {last.ref, wedge.ref, first_held.ref, bares[1].ref} <= left, left)
check("...with its reason kept and no line for the player", store.load_entity(bares[0].ref).history[-1][3] == "faded" and not SHOWN, SHOWN)

# ---- rows stay flat
rows = lambda: store._db.execute("SELECT count(*) FROM entities WHERE kind = 'fact'").fetchone()[0]
def many():
    for i in range(1000):
        bare(1000 + i)
act(ws, many)
flat = rows()
check("a thousand more at one place and the save holds no more than the caps (a store that grows)", flat <= L["per_place"] + L["ended_kept"]
      and len(standing()) == L["per_place"] and wedge.ref in {f.ref for f in standing()}, flat)

# ---- when every one holds something or shuts a way, the oldest that shuts nothing is folded
def heaps(place=None):
    return [f for f in standing(place or PLACE) if f.data.get("loose")]
def set_apart(place=None):
    return [f for f in standing(place or PLACE) if not f.data.get("loose")]
def uids(f):
    return [d["uid"] for d in f.data["items"]]
for i in range(1, L["per_place"] - 1):
    act(ws, lambda i=i: holding_one(i))
check("(every fact here holds a thing or a way)", all(f.data["items"] or f.data["shuts"] for f in standing()) and len(standing()) == L["per_place"]
      and not heaps())
SHOWN.clear()
act(ws, lambda: holding_one(50))
check("one more, and the oldest dagger is in the heap by its own id, not the way unbarred (a count unbars a door, or doubles a thing)",
      [uids(f) for f in heaps()] == [["D0"]] and store.load_entity(first_held.ref).history[-1][3] == "folded"
      and store.load_entity(first_held.ref).data["items"] == [] and lasting.shuts(store, doors.ref).ref == wedge.ref, heaps())
check("...the heap counts toward no cap: one fact went, not two", len(set_apart()) == L["per_place"] and len(standing()) == L["per_place"] + 1)
check("...nothing is on the ground's clock and the checker is content", not store.load_place(PLACE).ground and turn_items.item_problems(store) == [])
check("...and the player, who sees it, is told", ("ledger", "Now lying loose here: dagger.") in SHOWN, SHOWN)
t = act(ws, lambda: lasting.take(ws, me, heaps()[0], next(r for r in holding.reach(ws, me, ("kept",)) if r.id == "D0")))
check("the folded dagger is taken from the heap by the ordinary reach, the very one, and the empty heap ends", t.delivered == 1 and not heaps()
      and "D0" in [i.uid for i in ws.player_of(me).character.inventory])

# ---- the long run with every fact holding something
def coins():
    for i in range(1000):
        lasting.leave(ws, me, on=f"place:{PLACE}", at="", what=f"Copper {i} is pressed into the wax.", coin=1)
ws.player_of(me).character.coins = 1000
act(ws, coins)
total = sum(f.data["coin"] for f in standing())
print(f"     rows after 1,000 holding leaves: {rows()} ({len(set_apart())} set apart, {len(heaps())} heap, {rows() - len(standing())} ended)", file=sys.__stdout__)
check("a thousand that each hold something, and the rows stay flat with not one copper lost", rows() <= L["per_place"] + 1 + L["ended_kept"]
      and total == 1000 and ws.player_of(me).character.coins == 0 and lasting.shuts(store, doors.ref) is not None, (rows(), total))

# ---- a count reveals or loses a hidden thing: another character's leaves push out a secret
def go(place):
    ws.player_of(me).location = place
    store.save_player(ws.player_of(me))
towns = [p for p in sorted(ws.world.places) if p != PLACE and not ws.world.places[p].danger][:4]
PLACE = towns[2]
act(ws, lambda: go(PLACE))
buried = act(ws, lambda: holding_one("SECRET", secret=True))
wall = act(ws, lambda: lasting.leave(ws, me, on=f"place:{PLACE}", at="", what="A bar is set across the arch.", shuts=True))
other = simlib.copy_for_guest(ws.player_of(me), "rowan")
other.character.inventory, other.character.equipment = [], {}
store.save_player(other, "rowan")
from ui import console
second = g.session.scene(g.catalog, store.load_player("rowan"), out=console.channel())
def press(i):
    second.player_of("rowan").character.inventory.append(Item(uid=f"R{i}", base="dagger", name="dagger"))
    store.save_player(second.player_of("rowan"))
    ref = next(r for r in holding.reach(second, "rowan", ("pack",)) if r.id == f"R{i}")
    return lasting.leave(second, "rowan", on=f"place:{PLACE}", at="", what=f"Dagger {i} stands in the beam.", things=[ref])
SHOWN.clear()
SAID = []
for i in range(L["per_place"] - 1):
    act(second, lambda: press(i))
hidden = [f for f in heaps() if f.data["secret"]]
seen_by_other = {r.id for r in lasting.held(store, PLACE, "rowan")}
check("another's leaves fold a secret into a heap as secret as it was: held, by its own id, in its maker's reach and no one else's",
      store.load_entity(buried.ref).state == "ended" and [uids(f) for f in hidden] == [["DSECRET"]] and hidden[0].data["known"] == [me]
      and "DSECRET" in {r.id for r in lasting.held(store, PLACE, me)} and "DSECRET" not in seen_by_other and not store.load_place(PLACE).ground, hidden)
check("...and the one whose act it was is told nothing of it (a secret told)", not any("hidden" in t or "loose" in t for _, t in SHOWN), SHOWN)
check("...nor is the arch unbarred", lasting.shuts(store, f"place:{PLACE}").ref == wall.ref)
act(second, lambda: press(98))
act(second, lambda: press(99))
check("the open heap beside it holds none of the secret", [len(uids(f)) for f in heaps() if not f.data["secret"]] == [2] and len(heaps()) == 2, heaps())

# ---- shut ways alone may stand past the count
PLACE = towns[3]
act(ws, lambda: go(PLACE))
bars = [act(ws, lambda i=i: lasting.leave(ws, me, on=f"place:{PLACE}", at="", what=f"Bar {i} is set across the arch.", shuts=True)) for i in range(L["per_place"] + 2)]
nick = act(ws, lambda: bare(1))
check("no count ends a shut way, and a new fact still stands", {f.ref for f in standing()} == {nick.ref, *(b.ref for b in bars)}, len(standing()))
act(ws, lambda: bare(2, secret=True)); act(ws, lambda: bare(3))
check("a bare secret stands no longer than a count allows, but goes after what is no secret", len(standing()) == len(bars) + 1)
PLACE = "guild_house" if "guild_house" in ws.world.places else towns[0]
act(ws, lambda: go(PLACE))
hush = act(ws, lambda: bare(0, secret=True))
for i in range(L["per_place"]):
    act(ws, lambda i=i: bare(i))
check("...the older secret outlasts a newer mark (a secret first to go)", lasting.standing(store, hush) is not None and len(standing()) == L["per_place"])

# ---- the character's cap, across places
HOME, n = towns[2], 100
PLACE = towns[0]
act(ws, lambda: go(PLACE))
mine = lambda: [f for f in store.find_entities(kind="fact", state="standing", owner=me) if f.data["items"] or f.data["coin"]]
while len(mine()) < L["holding_most"]:
    act(ws, lambda: holding_one(n)); n += 1
oldest, was = mine()[0], sum(f.data["coin"] for f in store.find_entities(kind="fact", state="standing"))
SHOWN.clear()
act(ws, lambda: holding_one(n))
check("past the character's count their oldest is folded where it stood, and nothing of it is lost", len(mine()) == L["holding_most"]
      and lasting.standing(store, oldest) is None and oldest.place != PLACE
      and sum(f.data["coin"] for f in store.find_entities(kind="fact", state="standing")) == was)
check("...with no word of what they cannot see from here", not any("loose" in t or "hidden" in t for _, t in SHOWN), SHOWN)

# ---- the person's cap
person = next(n for n in store.load_npcs(store.list_npcs()) if not n.gone)
with ws.operation("test", "bring them"):
    person.location = PLACE
    store.save_npc(person)
ws.present.append(person)
marks = [act(ws, lambda i=i: bare(i, on=f"npc:{person.id}")) for i in range(L["per_person"] + 1)]
on = [f.ref for f in lasting.on(store, f"npc:{person.id}")]
check("a person bears their cap and the oldest goes", on == [m.ref for m in marks[1:]], on)

# ---- age
act(ws, lambda: go(towns[1]))
PLACE = towns[1]
old = {"bare": act(ws, lambda: bare(1)), "secret": act(ws, lambda: bare(2, secret=True)), "shut": act(ws, lambda: bare(3, shuts=True)),
       "held": act(ws, lambda: holding_one(900)), "coin": act(ws, lambda: (setattr(ws.player_of(me).character, "coins", 500),
                                                                          store.save_player(ws.player_of(me)), bare(4, coin=100))[-1])}
edge = L["fade_days"] * 1440
act(ws, lambda: ws.advance(edge - 1))
check("a day short of the window nothing is gone", len(lasting.here(store, PLACE, me, ws.minutes)) == 5)
act(ws, lambda: ws.advance(1))
seen = {f.ref for f in lasting.here(store, PLACE, me, ws.minutes)}
check("past it the bare one is not seen, before anything has swept it", seen == {f.ref for k, f in old.items() if k != "bare"}, seen)
act(ws, lambda: lasting.fade(ws, me, PLACE))
check("...and its row ends when a character is there; what holds a thing or coin, shuts a way or is secret never ends by age",
      {k for k, f in old.items() if store.load_entity(f.ref).state == "standing"} == {"secret", "shut", "held", "coin"})

# ---- what a fact is on has gone
with ws.operation("test", "a crate"):
    box = objects.make(store, PLACE, "a low stool", "", "ruled", ws.minutes)
def leaning():
    p = ws.player_of(me)
    p.character.inventory.append(Item(uid="LEAN", base="quarterstaff", name="quarterstaff"))
    store.save_player(p)
    return lasting.leave(ws, me, on=box.ref, at="", what="A staff leans on the stool.", things=[next(r for r in holding.reach(ws, me, ("pack",)) if r.id == "LEAN")])
lean = act(ws, leaning)
act(ws, lambda: objects.change(store, store.load_entity(box.ref), "gone", ws.minutes, "burnt"))
act(ws, lambda: lasting.fade(ws, me, PLACE))
check("a fact on a thing that is gone ends and what it held is in the heap", store.load_entity(lean.ref).state == "ended"
      and [uids(f) for f in heaps()] == [["LEAN"]], heaps())
with ws.operation("test", "a wall falls"):
    gate = features.register(ws, PLACE, "the old arch", "tunnel", "A low arch.", "known", "authored")
under = act(ws, lambda: lasting.leave(ws, me, on=gate.ref, at="", what="A purse is wedged in the arch.", coin=7, shuts=True))
def fall():
    e = store.load_entity(gate.ref)
    e.state = "gone"
    store.save_entity(e)
act(ws, fall)
act(ws, lambda: lasting.fade(ws, me, PLACE))
check("...and so does one on a part that is gone (a fact on nothing)", lasting.standing(store, under) is None and heaps()[0].data["coin"] == 7
      and len(heaps()) == 1)

# ---- the lines
def rack():
    p = ws.player_of(me)
    p.character.inventory = [Item(uid=f"W{i}", base="dagger", name="dagger") for i in range(L["named_most"] + 2)]
    store.save_player(p)
    return lasting.leave(ws, me, on=f"place:{PLACE}", at="", what="A row of blades hangs from the beam.", things=holding.reach(ws, me, ("pack",)))
wide = act(ws, rack)
check("a line names so many of a fact's things and counts the rest", next(t for _, r, t in lasting.lines(ws, me, "ruling") if r == wide.ref).count("dagger")
      == L["named_most"] and "and 2 more" in next(t for _, r, t in lasting.lines(ws, me, "ruling") if r == wide.ref))
for i in range(L["per_place"]):
    act(ws, lambda i=i: bare(200 + i))
shut_ref = old["shut"].ref
for to, most in L["shown"].items():
    got = lasting.lines(ws, me, to)
    check(f"{to}: never more lines than the data's cap, a shut way first, then the newest", len(got) == most and got[0][1] == shut_ref
          and "shuts the way" in got[0][2] and [x[0] for x in got] == [f"k{i + 1}" for i in range(most)]
          and "Tally 211" in got[1][2], got[:2])
check("a line says where, what and whose, in words", lasting.lines(ws, me, "ruling")[1][2]
      == "on the long table: Tally 211 is cut in the long table. [left by you]", lasting.lines(ws, me, "ruling")[1])
check("a secret is no part of what a person speaking is shown", all(r != old["secret"].ref for _, r, _ in lasting.lines(ws, me, "speaker")))
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
