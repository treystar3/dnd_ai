"""(f1177) Doc 72 stage 4a, rows 1 to 4 and 6: picking up moves what was chosen through holding.move. Which thing is meant is chosen
exactly as before (rows 5, 7 and 9 wait for the owner).
Held here, on typed lines through the turn:
- a count is a count of every like pile: one of three leaves two, five of three and two takes both, in one line; never another make;
  a stack at another part of the place is not swept in, like gear anywhere here is;
- what has no room stays where it lies, told once; a loose good that has no room is not lost;
- a piece of gear keeps its id down and up again; two piles saved under one id are two piles; a thing from before things were numbered
  can be picked up;
- what is told is what moved, once, before and after a reload; a part of a name is no name ("a stick" beside a candlestick);
- a second character's pick-up is theirs alone; the body of a moved kind tells and takes nothing itself.
Run: python tools/sim/pick_up_moved_1177_test.py"""
import ast
import sys
from contextlib import closing
from pathlib import Path
sys.path[:0] = [".", "tools/sim"]
import simlib

stub = simlib.Stub("warrior", 1177)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False
from core.interrupts import Interrupt
from engine import actor, holding, inventory as inv, items, objects, outcome_prose
from llm.contracts import ActionIntent
from ui import console

PLACE = "willowmead"
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def good(uid, name, n=1, origin=""):
    return inv.make_good(name, n).model_copy(update={"uid": uid, "origin": origin})


def gear(uid, base="dagger", name="copper dagger", **fields):
    return items.make(base, "common", 1, name=name).model_copy(update={"uid": uid, **fields})


def stock(ws, pack=(), ground=(), loose=(), hand=()):
    """`ground`: piles, or (pile, the part it lies at); the rows are written as a save holds them."""
    me = ws.player_of(ws.acting)
    me.character.inventory = list(pack)
    ws.store.save_player(me)
    state = ws.store.load_place(PLACE)
    state.ground = [{"item": it.model_dump(), "minute": ws.minutes, **({"part": part} if part else {})}
                    for it, part in (g if isinstance(g, tuple) else (g, "") for g in ground)]
    ws.store.save_place(state)
    with ws.operation("test", "set the scene"):
        for name in (*loose, *hand):
            e = objects.make(ws.store, PLACE, name, minute=ws.minutes)
            if name in hand:
                objects.take(ws.store, e, ws.acting, ws.minutes)


def held(ws):
    return {it.uid: it.quantity for it in ws.store.load_player().character.inventory}


def lies(ws):
    return {it.uid: it.quantity for it in ws.ground_here()}


def pick(item, count=1, kind="pick_up"):
    return dict(kind=kind, item=item, count=count)


def played(line, *steps, room=None, before=None, after=None, **things):
    """The line typed in a new campaign: what is carried, what lies there, and what was told."""
    with closing(simlib.campaign("pick_up_moved_1177", seed=7, minutes=600, location=PLACE)) as g:
        ws = g.scene
        simlib.notes_seen(ws)
        stock(ws, **things)
        if before:
            before(ws)
        if room is not None:
            ws.pack_slots = lambda: room
        told, narrate = [], ws.narrate
        ws.narrate = lambda event, *a, **k: (told.append(str(event)), narrate(event, *a, **k))[1]
        stub.plan = list(steps)
        del shown[:]
        ws.turn(line)
        got = dict(pack=held(ws), names=sorted((it.name, it.quantity) for it in ws.pack), ground=lies(ws), hand=[o.name for o in objects.carried(ws.store, ws.acting)],
                   lying=[o.name for o in objects.here(ws.store, PLACE, ws.minutes)], told=told, page=[t for k, t in shown if k in ("note", "ledger")],
                   crash=ws.last_crash)
        if after:
            got["after"] = after(g, ws)
        return got


# ---- rows 1 and 2: the count said is the count lifted, over every pile just like the one chosen
r = played("I pick up one torch.", pick("torch"), ground=[good("A", "torch", 3)])
check("one of three torches: one in the pack, two still lying", r["names"] == [("torch", 1)] and r["ground"] == {"A": 2}, r)
r = played("I pick up two venison.", pick("venison", 2), ground=[good("A", "venison", 5)])
check("...food the same: two of five", r["names"] == [("venison", 2)] and r["ground"] == {"A": 3}, r)
r = played("I pick up five torches.", pick("torches", 5), ground=[good("A", "torch", 3), good("B", "torch", 2)])
check("five from a pile of three and one of two: all five, told in one line", r["names"] == [("torch", 5)] and not r["ground"]
      and r["page"] == ["Now in the pack: torch x5."] and r["told"] == ["The player picks up torch x5."], r)
r = played("I pick up four torches.", pick("torches", 4), ground=[good("A", "torch", 3), good("B", "torch", 2)])
check("four of the same: one is left in the second pile", r["names"] == [("torch", 4)] and r["ground"] == {"B": 1}, r)
r = played("I pick up nine torches.", pick("torches", 9), ground=[good("A", "torch", 3)])
check("nine asked and three there: three, and the line says three", r["page"] == ["Now in the pack: torch x3."] and not r["ground"], r)
r = played("I pick up five torches.", pick("torches", 5), ground=[(good("A", "torch", 3), "feature:willowmead:doors"), (good("B", "torch", 2), "feature:willowmead:barrel")])
check("a stack at another part of the place is not swept in", sum(r["pack"].values()) == 3 and r["ground"] == {"B": 2}, r)
r = played("I pick up both daggers.", pick("daggers", 2), ground=[(gear("A"), "feature:willowmead:doors"), gear("B")])
check("two like pieces of gear come up together wherever they lie here, each as itself", r["pack"] == {"A": 1, "B": 1} and not r["ground"], r)
with closing(simlib.campaign("pick_up_moved_1177_order", seed=7, minutes=600, location=PLACE)) as g:
    ws = g.scene
    stock(ws, ground=[gear("A"), gear("B", source=inv.MADE_TO_ORDER)])
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting), ws.operation("test", "two daggers"):
        got = holding.move(ws, ws.acting, next(r for r in holding.reach(ws, ws.acting, ("ground",)) if r.id == "A"), "pack", n=2, room=9)
    check("a piece made to order and a plain one are not just like each other (f972)", (got.delivered, got.why, held(ws), lies(ws)) == (1, "short", {"A": 1}, {"B": 1}), got)

# ---- rows 3 and 6: no room
r = played("I pick up the daggers.", pick("daggers", 3), room=2, pack=[gear("own", "longsword", "longsword")], ground=[gear("A"), gear("B"), gear("C")])
check("three daggers and one slot: one is taken, two stay, and both are told", r["pack"] == {"own": 1, "A": 1} and r["ground"] == {"B": 1, "C": 1}
      and [t for t in r["page"] if "No room" in t] == ["No room in your pack, so you leave copper dagger x2 where it lies."], r)
r = played("I pick up the dagger.", pick("dagger"), room=1, pack=[gear("own", "longsword", "longsword")], ground=[gear("A")])
check("no slot at all: nothing moves, the note is the answer, no passage has it taken", r["pack"] == {"own": 1} and r["ground"] == {"A": 1}
      and r["page"] == ["No room in your pack, so you leave copper dagger where it lies."] and not r["told"], r)
r = played("I pick up the torch.", pick("torch"), room=1, pack=[gear("own", "longsword", "longsword")], loose=["torch"])
check("a loose good with no room stays as it lay", r["pack"] == {"own": 1} and r["lying"] == ["the torch"] and not r["ground"]
      and r["page"] == ["No room in your pack, so you leave the torch where it lies."], r)

for line, item, things in (("I pick up the dagger, then look around.", "dagger", dict(room=1, pack=[gear("own", "longsword", "longsword")], ground=[gear("A")])),
                           ("I pick up the anvil, then look around.", "anvil", dict(loose=["anvil"]))):
    did = []
    def keep(ws):
        ws.on_look = lambda intent, text: did.append(ws.line_stood())
    r = played(line, pick(item), dict(kind="look"), before=keep, **things)
    check(f"nothing got is never kept as done, should a later step be lost: {item}", did == [[]], did)
for room, wrong in ((1, True), (2, False)):
    with closing(simlib.campaign("pick_up_moved_1177_claim", seed=7, minutes=600, location=PLACE)) as g:
        ws = g.scene
        stock(ws, pack=[gear("own", "longsword", "longsword")], ground=[gear("A")])
        ws.pack_slots, ws.narrate = lambda: room, lambda *a, **k: None
        with simlib.acts(ws):
            ws.on_pick_up(ActionIntent(kind="pick_up", item="dagger"), "I pick up the dagger.")
            said = outcome_prose.read(ws, ws.acting, ws.store.load_place(PLACE)).conflict("You take the copper dagger from the ground and put it in your pack.")
        check(f"a later passage that pockets it is {'turned away when it was left' if wrong else 'kept when it was taken'} (doc 72's S4)", bool(said) == wrong, said)

# ---- row 4: a thing is itself, down and up again
r = played("I drop the dagger and pick up the dagger.", pick("dagger", kind="drop"), pick("dagger"), pack=[gear("mine")])
check("a dagger set down and picked up again is the same dagger", r["pack"] == {"mine": 1} and not r["ground"], r)
r = played("I pick up three torches.", pick("torches", 3), ground=[good("A", "torch", 3), good("A", "torch", 2)])
check("two piles an old save holds under one id are two piles: one is lifted, the other stays", sum(r["pack"].values()) == 3
      and list(r["ground"].values()) == [2] and not r["crash"], r)

with closing(simlib.campaign("pick_up_moved_1177_box", seed=7, minutes=600, location=PLACE)) as g:
    ws = g.scene
    stock(ws, pack=[good("light", "torch", 2)])
    ws.player.stash = [good("box", "rope", 2)]
    ws.can_store, ws.narrate = lambda: True, lambda *a, **k: None
    for kind, item in (("drop", "torch"), ("drop", "torch"), ("retrieve", "rope"), ("retrieve", "rope")):
        ws.pack_slots = lambda: 0 if kind == "retrieve" else 9
        with simlib.acts(ws):
            getattr(ws, f"on_{kind}")(ActionIntent(kind=kind, item=item), f"I {kind} the {item}.")
    ws = g.reopen(opening=False)
    ids = [it.uid for it in ws.ground_here()]
    stub.plan = [pick("torches", 2), pick("rope", 2)]
    ws.turn("I pick up two torches and the two ropes.")
    stub.plan = None
    check("two drops from one stack and two takings from the item box with a full pack, reopened: four piles, all picked up (doc 72's S3)",
          len(set(ids)) == 4 and sorted((it.name, it.quantity) for it in ws.pack) == [("rope", 2), ("torch", 2)] and not lies(ws), (ids, held(ws), lies(ws)))


def unnumbered(ws):
    for e in objects.here(ws.store, PLACE, ws.minutes):
        e.data.pop("instance")
        ws.store.save_entity(e)


for name, where in (("brass lamp", "hand"), ("torch", "names")):
    r = played(f"I pick up the {name}.", pick(name), loose=[name], before=unnumbered)
    check(f"a thing made before things were numbered is picked up: {name}", r[where] and not r["lying"] and not r["crash"], r)

# ---- which thing is meant, and the words told, are as they were
r = played("I pick up a stick.", pick("stick"), loose=["brass candlestick"])
check("a part of a name is no name: 'a stick' never lifts a brass candlestick", not r["hand"] and len(r["lying"]) == 1, r)
r = played("I pick up the silk rope.", pick("silk rope"), loose=["silk rope"])
check("a loose good is told by its own name", r["told"] == ["The player picks up the silk rope."] and r["names"] == [("rope", 1)], r)
r = played("I pick up the brass lamp.", pick("brass lamp"), loose=["brass lamp"])
check("a thing that is no good goes to the hand", r["hand"] == ["the brass lamp"] and r["page"] == ["Now in hand: the brass lamp."]
      and r["told"] == ["The player picks up the brass lamp and carries it."], r)
r = played("I pick up the anvil.", pick("anvil"), loose=["anvil"])
check("a heavy thing stays", not r["hand"] and any("far too heavy" in t for t in r["told"]), r)
FULL = ["brass lamp", "tin cup", "clay jug", "glass bead"][:objects.O["carried_most"]]
r = played("I pick up the ribbon.", pick("ribbon"), loose=["ribbon"], hand=FULL)
check("with full hands a thing stays", any("hands are already full" in t for t in r["told"]) and any("ribbon" in n for n in r["lying"]), r)

# ---- told once, before and after a reload
with closing(simlib.campaign("pick_up_moved_1177_closed", seed=7, minutes=600, location=PLACE)) as g:
    stock(g.scene, ground=[good("A", "torch", 3)])
    stub.plan = [pick("torches", 2)]
    del shown[:]
    g.crash_after_commit("action:pick_up")
    try:
        g.scene.turn("I pick up two torches.")
    except Interrupt:
        pass
    before = [t for _, t in shown if "Now in the pack" in t]
    stub.plan = None
    ws = g.reopen(opening=False)
    ws.recover_unshown()
    after = [t for _, t in shown if "Now in the pack" in t]
    check("closed before it was told: told once at load, and lifted once", not before and after == ["Now in the pack: torch x2."]
          and sum(held(ws).values()) == 2 and lies(ws) == {"A": 1}, (before, after, held(ws), lies(ws)))

# ---- a second character (GOALS.md checklist 8)
with closing(simlib.campaign("pick_up_moved_1177_two", seed=7, minutes=600, location=PLACE)) as g:
    stock(g.scene, pack=[good("mine", "rope")], ground=[good("A", "torch", 3)], loose=["brass lamp"])
    other = simlib.copy_for_guest(g.scene.player_of(g.scene.acting), "rowan")
    other.character.inventory = []
    g.store.save_player(other, "rowan")
    guest = g.session.scene(g.catalog, g.store.load_player("rowan"), out=console.channel())
    guest.narrate = lambda *a, **k: None
    with actor.bind(guest.actor), guest.store.character_rows("rowan"), guest.operation("test", "I pick up two torches and the lamp.") as op:
        guest.on_pick_up(ActionIntent(kind="pick_up", item="torches", count=2), "I pick up two torches.")
        guest.on_pick_up(ActionIntent(kind="pick_up", item="brass lamp"), "I pick up the brass lamp.")
    of = lambda who: [(it.name, it.quantity) for it in g.store.load_player(*who).character.inventory]
    check("a second character's pick-up goes to their own pack and hand, on their own record", op.state == "committed" and of(["rowan"]) == [("torch", 2)]
          and of([]) == [("rope", 1)] and [o.name for o in objects.carried(g.store, "rowan")] == ["the brass lamp"] and not objects.carried(g.store, g.scene.acting)
          and {r["of"] for r in op.rows} == {"rowan"}, (op.state, op.failure, of(["rowan"]), of([]), op.rows))

# ---- the body of the moved kind: it chooses as before, and changes and tells nothing itself
source = Path("scenes/inventory_actions.py").read_text(encoding="utf-8")
methods = {n.name: ast.get_source_segment(source, n) for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)}
for name in ("on_pick_up", "lift"):
    found = [w for w in ("take_from_ground(", "save_place(", "save_player(", "to_pack(", "objects.take(", "objects.change(", "ledger.add(", "console.ledger(",
                         "console.note(", "operation.transfer(") if w in methods.get(name, w)]
    check(f"{name} moves and notes nothing itself", not found, found)
check("one mover: nothing else lifts a loose thing", "take_object" not in methods)

if bad:
    print("FAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)
print("all ok", file=sys.__stdout__)
