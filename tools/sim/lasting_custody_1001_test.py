"""(f1001) A standing fact holds the very things that stay as part of it (engine/lasting.py; data/rules/lasting.yaml).
What a player improvised had no home in the save: a staff slid through door handles stayed in the hand while a second one was told in
the doors, and a purse hidden under a board never left the belt. Held here, each check named by the fault it catches: nothing is
doubled or lost on the way in or out, by its own id, from the worn slot, the pack, the hand and the purse; what is not the character's
is refused with nothing written; a step that fails gives the fact and the thing back together; a second character has their own things
and their own knowledge; and all of it is as it was after a load.
Run: python tools/sim/lasting_custody_1001_test.py"""
import sys
from dataclasses import replace

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 7))
SHOWN = simlib.quiet_console()
from core.models import Item
from engine import actor, features, holding, inventory, lasting, objects
from llm.gateway import LLMError
from storage import statehash
from tools import turn_items, turn_state
from ui import console

PLACE = "trading_square"
bad = []
ROWS = []                                   # the rows of each step, the last one's last


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def act(ws, fn, state="committed"):
    """fn() inside an operation of the scene's own character, under the checker of what each input left (c306)."""
    out = []
    ROWS.append([])
    with turn_state.check_world(ws, strict=True, live=True):
        with actor.bind(ws.actor), ws.store.character_rows(ws.acting) as saved:
            assert saved
            with ws.operation("test:f1001", "leave a thing") as op:
                out.append(fn())
                ROWS[-1] = list(op.rows)
    assert op.state == state, (op.state, op.failure)
    return out[0] if out else None


def ref_of(ws, store, uid):
    return next(r for r in holding.reach(ws, ws.acting, (store,)) if r.id == uid)


def where(store, uid) -> list[str]:
    """Every saved place that holds a thing of this id: characters' packs and worn slots, the ground, the facts, loose things' rows."""
    out = []
    for p in store.characters():
        c = p.character
        out += [f"{c.id} pack" for it in c.inventory if it.uid == uid] + [f"{c.id} {s}" for s, it in c.equipment.items() if it.uid == uid]
    for place in store.list_places():
        out += [f"{place} ground" for it in inventory.ground_items(store.load_place(place), store.meta.minutes) if it.uid == uid]
    for f in store.find_entities(kind="fact"):
        out += [f"{f.ref} {f.state}" for d in f.data["items"] if d["uid"] == uid]
    return out


def refused(fn):
    try:
        fn()
    except lasting.Refused as e:
        return e.reason
    return ""


g = simlib.campaign("lasting_custody_1001", seed=7, location=PLACE)
ws, store = g.scene, g.store
ws.enter(PLACE)
me = ws.acting
c = ws.player_of(me).character
c.equipment = {"main_hand": Item(uid="STAFF", base="quarterstaff", name="quarterstaff")}
c.inventory = [inventory.make_good("rope", 3).model_copy(update={"uid": "ROPE"})]
c.coins = 5000
store.save_player(ws.player_of(me))
with ws.operation("test", "stage"):
    doors = features.register(ws, PLACE, "the double doors", "tunnel", "A pair of tall doors.", "known", "authored")
    crate = objects.make(store, PLACE, "a tin whistle", "A child's whistle.", "authored", ws.minutes)
    assert not objects.take(store, crate, me, ws.minutes)
person = next(n for n in store.load_npcs(store.list_npcs()) if not n.gone)
def stand_by(ws):
    """The person stands in the square, whatever the hour."""
    person.location = PLACE
    with ws.operation("test", "stand by"):
        ws.store.save_npc(person)
    ws.present = [n for n in ws.present if n.id != person.id] + [person]
stand_by(ws)
SLID = "A quarterstaff is slid through both handles of the double doors, holding them shut."

# ---- a thing doubled or lost: the worn staff
SHOWN.clear()
fact = act(ws, lambda: lasting.leave(ws, me, on=doors.ref, at="the double doors", what=SLID, things=[ref_of(ws, "worn", "STAFF")], shuts=True))
check("a staff left in the doors is in one place alone, the fact, by its own id (doubled or lost)", where(store, "STAFF") == [f"{fact.ref} standing"],
      where(store, "STAFF"))
check("...and the player is told so once, in the engine's words", [t for k, t in SHOWN if k == "ledger"] == ["Left at the double doors: quarterstaff."], SHOWN)
check("...the row says what stands, where, on what, since when and by whom", (fact.kind, fact.state, fact.place, fact.owner, fact.links, fact.since)
      == ("fact", "standing", PLACE, me, {"on": doors.ref}, ws.minutes) and fact.data["what"] == SLID and fact.data["shuts"] is True
      and fact.data["known"] == [me] and person.id in fact.data["seen"] and fact.data["source"]["op"], fact)
check("...and the item checker finds no fault while the fact holds it", turn_items.item_problems(store) == [], turn_items.item_problems(store))
check("...a new item can never be given the id a fact holds", store.item_uid_held("STAFF", []))
check("the part it shuts answers with the fact, another part with none", lasting.shuts(store, doors.ref).ref == fact.ref
      and lasting.shuts(store, "feature:trading_square:well") is None)
check("what a fact here holds can be reached and named", [r.id for r in holding.reach(ws, me, ("kept",))] == ["STAFF"]
      and holding.resolve(holding.reach(ws, me, ("kept",)), "my staff").ref.id == "STAFF")

# ---- a load
ws = g.reopen(opening=False)
store = g.store
c = ws.player_of(me).character
kept = lasting.shuts(store, doors.ref)
check("after a load the fact, the id it holds and its flags are as they were", kept is not None and kept.model_dump() == fact.model_dump(),
      (kept, fact))

# ---- a second character beside the first
guest_id = "rowan"
other = simlib.copy_for_guest(ws.player_of(me), guest_id)
other.character.equipment = {"main_hand": Item(uid="GUEST", base="quarterstaff", name="quarterstaff")}
other.character.inventory = []
store.save_player(other, guest_id)
second = g.session.scene(g.catalog, store.load_player(guest_id), out=console.channel())
secret = act(ws, lambda: lasting.leave(ws, me, on=f"place:{PLACE}", at="under the third flagstone", what="Forty silver lies under the third flagstone.",
                                       things=[replace(ref_of(ws, "pack", "ROPE"), n=2)], coin=4000, secret=True))
now, LAST = ws.minutes, ROWS[-1]
check("a secret fact is seen by its maker and not by another (a secret told)", secret.ref in {f.ref for f in lasting.here(store, PLACE, me, now)}
      and {f.ref for f in lasting.here(store, PLACE, guest_id, now)} == {fact.ref}, [f.ref for f in lasting.here(store, PLACE, guest_id, now)])
check("...nor are its things in the other's reach", [r.id for r in lasting.held(store, PLACE, guest_id)] == ["STAFF"]
      and len(lasting.held(store, PLACE, me)) == 2)
check("...nor can the other end it, or take from it", [act(second, lambda: refused(f)) for f in (lambda: lasting.end(second, guest_id, secret),
      lambda: lasting.take(second, guest_id, secret, lasting.refs(store, secret)[0]))] == ["unknown", "unknown"]
      and store.load_entity(secret.ref).state == "standing")
check("...and every row of its making is for its maker's eyes", len(LAST) == 3 and all(r["visible_to"] == [f"character:{me}"] for r in LAST), LAST)
check("coin put by is out of the purse and in the fact", c.coins == 1000 and store.load_entity(secret.ref).data["coin"] == 4000
      and ("ledger", "Put by: 40 silver.") in SHOWN, (c.coins, SHOWN[-3:]))
split = store.load_entity(secret.ref).data["items"]
check("two of three ropes left: one rope stays, two are held, none is made", [(i.uid, i.quantity) for i in c.inventory] == [("ROPE", 1)]
      and [d["quantity"] for d in split] == [2] and split[0]["uid"] != "ROPE", (c.inventory, split))

got = []
act(second, lambda: got.extend(lasting.end(second, guest_id, fact, things="taken", why="drawn out")))
check("a second character ends a public fact and has the very staff; their own is untouched", where(store, "STAFF") == [f"{guest_id} pack"]
      and where(store, "GUEST") == [f"{guest_id} main_hand"], (where(store, "STAFF"), where(store, "GUEST")))
check("...the first character's things have not moved", [(i.uid, i.quantity) for i in store.load_player().character.inventory] == [("ROPE", 1)])
check("...the way is free again and the row keeps its reason", lasting.shuts(store, doors.ref) is None
      and store.load_entity(fact.ref).state == "ended" and store.load_entity(fact.ref).history[-1][3] == "drawn out")
check("...and the rows it declared are the second character's", got and all(r["of"] == guest_id for r in got), got)
check("...told to them once, as taken, never as taken back (f1025)", ("ledger", "Now in the pack: quarterstaff.") in SHOWN, SHOWN[-3:])

# ---- taken and left
act(ws, lambda: lasting.end(ws, me, secret))
c = ws.player_of(me).character
check("a fact ended as taken gives back its coin and its rope", c.coins == 5000 and sum(i.quantity for i in c.inventory) == 3
      and ("ledger", "Back in your purse: 40 silver.") in SHOWN, (c.coins, c.inventory))
c.inventory = [Item(uid="KNIFE", base="dagger", name="dagger"), *c.inventory]
act(ws, lambda: store.save_player(ws.player_of(me)))
wedge = act(ws, lambda: lasting.leave(ws, me, on=doors.ref, at="", what="A dagger is wedged under the double doors.", shuts=True, coin=50,
                                      things=[ref_of(ws, "pack", "KNIFE"), ref_of(ws, "hand", crate.ref)]))
check("a loose thing is held by the fact, in no hand and not on the ground", not objects.carried(store, me) and not objects.here(store, PLACE)
      and {r.id for r in holding.reach(ws, me, ("kept",))} == {"KNIFE", crate.ref} and turn_items.item_problems(store) == [],
      turn_items.item_problems(store))
act(ws, lambda: lasting.end(ws, me, wedge, things="left", why="kicked aside"))
loose = lasting.here(store, PLACE, guest_id, ws.minutes)
check("ended as left, the dagger, the whistle and the coin lie in one open heap by their own ids, for anyone", len(loose) == 1
      and where(store, "KNIFE") == [f"{loose[0].ref} standing"] and loose[0].data["things"] == [crate.ref] and loose[0].data["coin"] == 50
      and c.coins == 4950 and not ws.store.load_place(PLACE).ground and not objects.here(store, PLACE), loose)
check("...told once, in one line", [t for k, t in SHOWN if k == "ledger"][-1] == "Left lying here: dagger, the tin whistle, 50 copper.", SHOWN[-2:])
act(ws, lambda: ws.advance(200 * 1440))
check("...and no clock takes them (a thing lost to the ground's three days)", {r.id for r in lasting.held(store, PLACE, guest_id)} == {"KNIFE", crate.ref})
act(ws, lambda: lasting.end(ws, me, loose[0], things="left"))
check("...left again, the heap is as it was", lasting.standing(store, loose[0]) is not None and len(lasting.on(store, f"place:{PLACE}")) == 1)
act(ws, lambda: lasting.end(ws, me, loose[0]))
check("...picked up, each is where it came from and the heap is gone", ws.player_of(me).character.coins == 5000 and where(store, "KNIFE")
      == [f"{me} pack"] and [e.ref for e in objects.carried(store, me)] == [crate.ref] and not lasting.here(store, PLACE, me, ws.minutes))

# ---- one thing taken: the fact stands exactly while its support is there
c.inventory = [Item(uid="BAR", base="quarterstaff", name="quarterstaff"), *c.inventory]
act(ws, lambda: store.save_player(ws.player_of(me)))
both = act(ws, lambda: lasting.leave(ws, me, on=doors.ref, at="", what="A staff and a whistle hold the doors.", shuts=True,
                                     things=[ref_of(ws, "pack", "BAR"), ref_of(ws, "hand", crate.ref)]))
t = act(ws, lambda: lasting.take(ws, me, both, ref_of(ws, "kept", crate.ref)))
check("one of two things taken: it is in the hand and the fact stands on the other", t.delivered == 1 and [e.ref for e in objects.carried(store, me)]
      == [crate.ref] and lasting.shuts(store, doors.ref) is not None and ("ledger", "Back in hand: the tin whistle.") in SHOWN, SHOWN[-2:])
act(ws, lambda: lasting.take(ws, me, both, ref_of(ws, "kept", "BAR")))
check("the last taken: the fact ends in that same step, and the way is free (a way shut by nothing)", lasting.shuts(store, doors.ref) is None
      and where(store, "BAR") == [f"{me} pack"] and store.load_entity(both.ref).state == "ended", where(store, "BAR"))

# ---- a pack with no room
full = act(ws, lambda: lasting.leave(ws, me, on=doors.ref, at="", what="A staff bars the doors.", shuts=True, things=[ref_of(ws, "pack", "BAR")]))
kept_bag = list(ws.player_of(me).character.inventory)
ws.player_of(me).character.inventory = [Item(uid=f"full{i}", base="dagger", name="dagger") for i in range(ws.pack_slots())]
act(ws, lambda: store.save_player(ws.player_of(me)))
act(ws, lambda: lasting.end(ws, me, full))
heap = lasting.on(store, f"place:{PLACE}")
check("what does not fit lies in the open heap, never lost and never past the pack's room", [f.data["loose"] for f in heap] == [True]
      and where(store, "BAR") == [f"{heap[0].ref} standing"] and len(ws.player_of(me).character.inventory) == ws.pack_slots(), where(store, "BAR"))
act(ws, lambda: lasting.end(ws, me, heap[0]))
check("...and taking the heap with no room still leaves it there", lasting.standing(store, heap[0]).data["items"][0]["uid"] == "BAR")
ws.player_of(me).character.inventory = kept_bag
act(ws, lambda: store.save_player(ws.player_of(me)))

# ---- refusals write nothing
rope = next(r for r in holding.reach(ws, me, ("pack",)))
before = statehash.digest(store)["all"]
CASES = {
    "another character's staff": ("not_held", dict(things=[replace(rope, owner=guest_id, store="worn", id="GUEST")])),
    "a thing nobody holds": ("not_held", dict(things=[replace(rope, id="NOTHING")])),
    "more of a stack than there is": ("not_held", dict(things=[replace(rope, n=rope.n + 1)])),
    "the same thing twice": ("not_held", dict(things=[rope, rope])),
    "a thing lying in the heap": ("not_held", dict(things=[ref_of(ws, "kept", "BAR")])),
    "more coin than the purse holds": ("coin", dict(coin=10 ** 9)),
    "a part of some other place": ("not_here", dict(on="feature:redstone:gate")),
    "a person who is not here": ("not_here", dict(on="npc:nobody")),
}
for name, (reason, kw) in CASES.items():
    said, left = [], len(store.find_entities(kind="fact"))
    def body():
        said.append(refused(lambda: lasting.leave(ws, me, **{"on": doors.ref, "at": "", "what": "A rope holds the doors.", **kw})))
        said.append(len(store.find_entities(kind="fact")) == left and not store._later)
    act(ws, body)
    check(f"{name} is refused by reason, with nothing written", said == [reason, True], said)
# ---- a failed step
def failing():
    lasting.leave(ws, me, on=doors.ref, at="", what="A rope holds the doors.", things=[ref_of(ws, "pack", rope.id)], coin=100, shuts=True)
    raise LLMError("the model failed")
n = len(store.find_entities(kind="fact"))
act(ws, failing, state="rolled_back")
check("a step that fails gives back the fact, the rope and the coin together", len(store.find_entities(kind="fact")) == n
      and where(store, rope.id) == [f"{me} pack"] and ws.player_of(me).character.coins == 5000
      and any(i.uid == rope.id for i in ws.player_of(me).character.inventory) and lasting.shuts(store, doors.ref) is None)

# ---- a fact on a person goes where they go
stand_by(ws)
mark = act(ws, lambda: lasting.leave(ws, me, on=f"npc:{person.id}", at="on the back of the coat", what="A chalk cross is drawn on the coat."))
check("a fact on a person is found by the person, and where they stand", [f.ref for f in lasting.on(store, f"npc:{person.id}")] == [mark.ref]
      and mark.ref in {f.ref for f in lasting.here(store, person.location, guest_id, ws.minutes)})
npc = store.load_npc(person.id)
npc.location = "redstone"
act(ws, lambda: store.save_npc(npc))
check("...and has left with them (a mark that stays when its bearer goes)", mark.ref in {f.ref for f in lasting.here(store, "redstone", me, ws.minutes)}
      and mark.ref not in {f.ref for f in lasting.here(store, PLACE, me, ws.minutes)})


# ---- a thing is stranded on someone who has left the world, whichever way they went
def pinned(uid, who, **kw):
    ws.player_of(me).character.inventory.append(Item(uid=uid, base="dagger", name="dagger"))
    store.save_player(ws.player_of(me))
    return lasting.leave(ws, me, on=f"npc:{who.id}", at="", what="A dagger pins the sleeve.", things=[ref_of(ws, "pack", uid)], **kw)
from engine import pulse
def someone(i):
    return person.model_copy(deep=True, update={"id": f"someone{i}", "gone": "", "location": PLACE, "regard": {}})
others = [someone(i) for i in range(3)]
WAYS = {"with no place left to their name": lambda n: (setattr(n, "location", ""), setattr(n, "gone", "went her way"), store.save_npc(n)),
        "away first, then gone": lambda n: (pulse.take_out(store, n), setattr(n, "gone", "went her way"), store.save_npc(n)),
        "by the world's own hand": lambda n: pulse.remove_npc(store, ws.world, n, "died in the night", ws.minutes, dead=True)}
for i, ((way, go), who) in enumerate(zip(WAYS.items(), others)):
    who.name, who.epithet = "Orlo Quince", "the man in grey"
    act(ws, lambda: store.save_npc(who))
    ws.present = [who]
    pin = act(ws, lambda: pinned(f"PIN{i}", who))
    SHOWN.clear()
    act(ws, lambda: go(who))
    check(f"a person gone {way}: the fact on them ends and what it held is in the open heap, in reach (a thing stranded)",
          lasting.standing(store, pin) is None and f"PIN{i}" in {r.id for r in lasting.held(store, PLACE, guest_id)}
          and turn_items.item_problems(store) == [], where(store, f"PIN{i}"))
    check("...before the character's eyes, told once, by the name they know them by", [t for k, t in SHOWN if k == "ledger"]
          == ["Now lying loose here: dagger."] and [r["facts"]["what"] for r in ROWS[-1] if r["kind"] == "changed"] == ["the man in grey"], (SHOWN, ROWS[-1]))

# ---- another character is shown a name they never learned
known = someone(3)
known.name, known.epithet = "Tessaly Brand", "the woman in green"
from engine import regard
regard.meet(known, me, ws.minutes).name_known = True
act(ws, lambda: store.save_npc(known))
ws.present, second.present = [known], [known]
tag = act(ws, lambda: lasting.leave(ws, me, on=f"npc:{known.id}", at="", what="A ribbon is tied at the wrist."))
check("(its maker knows the name)", ROWS[-1][0]["facts"]["what"] == "Tessaly Brand", ROWS[-1])
line = next(t for _, r, t in lasting.lines(second, guest_id, "ruling") if r == tag.ref)
act(second, lambda: lasting.end(second, guest_id, tag))
check("a character who never learned a name is not shown it, in a line or a row", line.startswith("the woman in green") and "Tessaly" not in str(ROWS[-1])
      and ROWS[-1][0]["facts"]["what"] == "the woman in green", (line, ROWS[-1]))
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
