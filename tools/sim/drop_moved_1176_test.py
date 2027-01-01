"""(f1176) Doc 72 section 4.6, build B5: drop and discard choose through holding.bind and move through holding.move.
Held here, on typed lines through the turn:
- which thing is meant: the pack's rope over the rope ladder in hand, a plural, a whole name over one that holds it, a key item by its
  name, a thing in hand when a key item fits no better; the reader's shorter word ("the axe") still finds the battleaxe;
- what is told is what moved: more asked than held, two like pieces of gear, a thing in hand; the line once, before and after a reload;
- the salvage perk's unit is saved, and kept when the pack is full; two one-unit drops from one stack lie under two ids;
- a refusal changes nothing and lets the rest of the line go on; a denial says "You hold off for now."; a missing thing keeps its words;
- discard hands its choice on without choosing twice, and asks about a key item only when the words name it;
- a second character's drop is theirs alone;
- the fence of commitments 1 and 4: the body of a moved kind finds, tells and notes nothing itself.
Run: python tools/sim/drop_moved_1176_test.py"""
import ast
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
sys.path[:0] = [".", "tools/sim"]
import simlib

stub = simlib.Stub("warrior", 1176)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False
from core.interrupts import Interrupt
from core.models import KeyItem
from engine import actor, combat, holding, inventory as inv, items, objects
from llm.contracts import ActionIntent
from ui import console
from finder_census_c267_test import METHOD_FINDERS

PLACE = "willowmead"
MISSING, NOT_HAD, HOLD = "You aren't carrying that.", "You don't have that.", "You hold off for now."
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def good(uid, name, n=1, origin=""):
    return inv.make_good(name, n).model_copy(update={"uid": uid, "origin": origin})


def gear(uid, base, name):
    return items.make(base, "common", 1, name=name).model_copy(update={"uid": uid})


def stock(ws, pack, hand=(), keys=()):
    c = ws.player_of(ws.acting).character
    c.inventory, c.key_items = list(pack), [KeyItem(id=k.replace(" ", "_"), name=k, description="kept") for k in keys]
    ws.store.save_player(ws.player_of(ws.acting))
    with ws.operation("test", "fill the hands"):
        for name in hand:
            objects.take(ws.store, objects.make(ws.store, PLACE, name, minute=ws.minutes), ws.acting, ws.minutes)


def held(ws):
    return {it.uid: it.quantity for it in ws.store.load_player().character.inventory}


def played(line, *steps, pack=(), hand=(), keys=(), before=None, after=None):
    """The line typed in a new campaign: what is left, what lies there, and what the page read."""
    with closing(simlib.campaign("drop_moved_1176", seed=7, minutes=600, location=PLACE)) as g:
        ws = g.scene
        simlib.notes_seen(ws)
        stock(ws, pack, hand, keys)
        if before:
            before(ws)
        stub.plan = list(steps)
        del shown[:]
        ws.turn(line)
        got = dict(pack=held(ws), ground=[(it.name, it.quantity, it.origin) for it in ws.ground_here()],
                   ids=[it.uid for it in ws.ground_here()], hand=[o.name for o in objects.carried(ws.store, ws.acting)],
                   lying=[o.name for o in objects.here(ws.store, PLACE, ws.minutes)], shown=list(shown),
                   page=[t for k, t in shown if k in ("note", "ledger")], crash=ws.last_crash, asked=(ws.store.load_question() or {}).get("kind"))
        if after:
            got["after"] = after(g, ws)
        return got


def drop(item, count=1, kind="drop"):
    return dict(kind=kind, item=item, count=count)


# ---- which thing is meant (section 4.6, rows 8 to 25)
r = played("I drop the rope.", drop("rope"), pack=[good("coil", "rope")], hand=["rope ladder"])
check("the rope is the pack's rope, not the rope ladder in hand", r["ground"] == [("rope", 1, "")] and r["hand"] == ["the rope ladder"], r)
r = played("I drop the longsword.", drop("longsword"), pack=[gear("iron", "longsword", "iron longsword"), gear("plain", "longsword", "longsword")])
check("a whole name wins over one that only holds it, whichever comes first", r["pack"] == {"iron": 1}, r)
r = played("I drop the leaves.", drop("leaves"), pack=[good("leaf", "silverleaf")])
check("an irregular plural names its thing", r["ground"] == [("silverleaf", 1, "")], r)
for line in ("I drop the axe.", "I set the axe down.", "I let go of the axe."):
    r = played(line, drop("axe"), pack=[gear("axe", "battleaxe", "battleaxe")])
    check(f"the reader's shorter word finds the battleaxe: {line}", r["pack"] == {} and len(r["ground"]) == 1, r)
r = played("I drop my axe", drop(""), pack=[gear("axe", "battleaxe", "battleaxe")])
check("with nothing from the reader, only a whole name is taken (D9)", r["pack"] == {"axe": 1} and MISSING in r["page"], r)
r = played("I drop the lamp, then examine the rope.", drop(""), dict(kind="look"), pack=[good("coil", "rope")])
check("...and never a name out of another step's words", r["pack"] == {"coil": 1}, r)
r = played("I drop the silver amulet.", drop("silver amulet"), pack=[good("leaf", "silverleaf")], keys=["silver amulet"])
check("a key item named is refused, and nothing else is dropped for it",
      r["page"] == ["Silver amulet is a key item. You can't drop it."] and r["pack"] == {"leaf": 1}, r)
r = played("I drop the old iron lantern.", drop("old iron lantern"), keys=["iron key"])
check("a stray word of a key item's name is not its name (f919)", r["page"] == [MISSING], r)
r = played("I drop the key because the rope is heavy.", drop("key"), pack=[good("coil", "rope")], keys=["iron key"])
check("the reason given for a drop is not what is dropped", r["page"] == ["Iron key is a key item. You can't drop it."] and r["pack"] == {"coil": 1}, r)
r = played("I drop the lamp as the torch flickers.", drop("lamp"), pack=[good("light", "torch")], hand=["brass lamp"])
check("words after 'as' name nothing dropped", r["hand"] == [] and r["pack"] == {"light": 1}, r)


def lantern_lies(ws):
    with ws.operation("test", "a lantern"):
        objects.make(ws.store, PLACE, "iron lantern", minute=ws.minutes)


r = played("I pick up the lantern and set it down.", drop("lantern", kind="pick_up"), drop("lantern"), before=lantern_lies)
check("'set it down' is the thing the step before picked up", r["hand"] == [] and r["lying"] == ["the iron lantern"] and MISSING not in r["page"], r)


# ---- what is told is what moved
def reopened(g, ws):
    del shown[:]
    ws = g.reopen(opening=False)
    return held(ws), [(it.name, it.quantity) for it in ws.ground_here()], [t for _, t in shown if "Left here" in t]


r = played("I drop five torches.", drop("torches", 5), pack=[good("light", "torch", 3)], after=reopened)
check("five asked and three held: three lie there and the one line says three",
      r["ground"] == [("torch", 3, "")] and r["page"] == ["Left here: torch x3. Items left behind vanish after 3 days."], r)
check("...and the save holds it, with nothing told again at load", r["after"] == ({}, [("torch", 3)], []), r["after"])
r = played("I drop both daggers.", drop("daggers", 2), pack=[gear("a", "dagger", "copper dagger"), gear("b", "dagger", "copper dagger")])
check("two like pieces of gear go together, told once (f980)", r["pack"] == {} and sorted(r["ids"]) == ["a", "b"]
      and len(r["page"]) == 1 and "copper dagger x2" in r["page"][0], r)
r = played("I drop the brass lamp.", drop("brass lamp"), hand=["brass lamp"])
check("a thing in hand is set down with its own line", r["lying"] == ["the brass lamp"] and r["page"] == ["Left here: the brass lamp."], r)
LOTS = (good("prey", "venison", 2, "prey_animal"), good("brute", "venison", 3, "brute_beast"))
r = played("I drop five brute beast venison.", drop("venison", 5), pack=LOTS)
check("a count past the lot the words choose never reaches into another lot",
      r["pack"] == {"prey": 2} and r["ground"] == [("venison", 3, "brute_beast")] and len(r["page"]) == 1 and "x3" in r["page"][0], r)
for word in ("venison", "meat"):
    r = played(f"I drop the {word}.", drop(word), pack=LOTS)
    check(f"two lots the words do not tell apart: asked, nothing moved [{word}]", r["pack"] == {"prey": 2, "brute": 3}
          and r["page"] == ["Which one: 1. venison (prey animal) or 2. venison (brute beast)?"], r)


def again(g, ws):
    ws.turn("I drop a torch.")
    return held(ws), [it.uid for it in ws.ground_here()]


r = played("I drop a torch.", drop("torch"), pack=[good("light", "torch", 3)], after=again)
check("two drops from one stack lie under two ids, neither the pack's (D8)",
      len(set(r["after"][1])) == 2 and "light" not in r["after"][1] and r["after"][0] == {"light": 1}, r["after"])


# ---- the salvage perk
def salvager(slots):
    def ready(ws):
        ws.owns = lambda perk: perk == "salvager"
        ws.pack_slots = lambda: slots
    return ready


r = played("I drop the copper dagger.", drop("copper dagger"), pack=[gear("a", "dagger", "copper dagger")], before=salvager(10))
check("the perk's unit of copper is in the pack and saved", len(r["pack"]) == 1 and "a" not in r["pack"] and any("Salvaged" in t for t in r["page"]), r)
r = played("I drop the copper dagger.", drop("copper dagger"),
           pack=[gear("a", "dagger", "copper dagger"), gear("b", "shortsword", "iron shortsword")], before=salvager(1))
check("...and with no room it lies beside the dagger, not lost", len(r["ground"]) == 2 and r["pack"] == {"b": 1}, r)

# ---- refusals and the rest of the line
r = played("I don't drop the torch.", drop("torch"), pack=[good("light", "torch")])
check("a denial holds it back in its own words", r["page"] == [HOLD] and r["pack"] == {"light": 1}, r)
r = played("I'm not going to stand here and drop the torch.", drop("torch"), pack=[good("light", "torch")])
check("...one that reaches a coordinated deed too, never told as a thing not carried", r["page"] == [HOLD] and r["pack"] == {"light": 1}, r)
with patch.object(holding, "move", lambda ws, who, ref, to, n=1, **k: holding.Transfer(n, why="gone")):
    r = played("I drop the torch.", drop("torch"), pack=[good("light", "torch"), good("coil", "rope")])
check("a thing gone since it was chosen: the plain refusal, nothing else taken for it", r["page"] == [MISSING] and len(r["pack"]) == 2, r)


# ---- (f1176) "without", a name shortened by the reader, and words no list holds
torch, rope = good("light", "torch"), good("coil", "rope")
iron, silver = gear("i", "longsword", "iron longsword"), gear("s", "longsword", "silver longsword")
for line, item, pack, hand, keys, page, left in (
        ("Without a word I drop the lamp.", "torch", [torch], [], [], [MISSING], {"light"}),
        ("Without hesitation I drop the rope.", "torch", [torch, rope], [], [], [MISSING], {"light", "coil"}),
        ("Without a word I drop the torch.", "", [torch, rope], [], [], None, {"coil"}),
        ("Without hesitation drop the rope.", "rope", [torch, rope], [], [], None, {"light"}),
        ("I hold the torch up without wanting to drop it.", "", [torch], [], [], [MISSING], {"light"}),
        ("I drop the silver longsword.", "longsword", [iron, silver], [], [], None, {"i"}),
        ("I drop the silver longsword.", "longsword", [silver, iron], [], [], None, {"i"}),
        ("I put my torch on the ground.", "", [torch, rope], [], [], None, {"coil"}),
        ("I leave the torch here.", "", [torch, rope], [], [], None, {"coil"}),
        ("I drop my key.", "", [torch], [], ["iron key"], [MISSING], {"light"})):
    r = played(line, drop(item), pack=pack, hand=hand, keys=keys)
    check(f"{line} [{item}]", set(r["pack"]) == left and (page is None or r["page"] == page), r)
r = played("I drop the iron lantern.", drop("lantern"), hand=["brass lantern", "iron lantern"])
check("of two in hand, the one named", r["hand"] == ["the brass lantern"], r)
r = played("I set down the rope ladder.", drop("rope"), pack=[rope], hand=["rope ladder"])
check("the rope ladder typed is not the rope read, though both are held", r["pack"] == {"coil": 1} and not r["hand"], r)
for line in ("I put my rope ladder on the ground", "I toss the rope ladder aside.", "I look around, then drop the rope ladder."):
    r = played(line, *([dict(kind="look")] if "look" in line else []), drop("rope"), pack=[rope], hand=["rope ladder"])
    check(f"...nor under a verb no list holds, or in a later step: {line}", r["pack"] == {"coil": 1} and not r["hand"], r)
LADDER = dict(pack=[rope], hand=["rope ladder"])
line = "I drop my rope ladder and sit down."
r = played(line, dict(drop("rope"), summary=line), dict(kind="wait", summary=line), **LADDER)
check("...nor where the reader gives each step the whole line", r["pack"] == {"coil": 1} and not r["hand"], r)
r = played("ok im done with this rope ladder, ditching it", dict(drop("rope", kind="discard"), summary="ditching it"), **LADDER)
check("...nor where the step's own words are only 'it'", r["pack"] == {"coil": 1} and not r["hand"], r)
for thing, stocked in (("lamp", dict(hand=["brass lamp"])), ("rope", dict(pack=[rope]))):
    r = played(f"I take out the {thing}, look at it one last time and leave it on the ground.", dict(kind="look", summary=f"I take out the {thing}"),
               dict(kind="look", summary="look at it one last time"), dict(drop(thing), summary="leave it on the ground"), **stocked)
    check(f"'leave it' is the thing an earlier step named: {thing}", not r["pack"] and not r["hand"], r)
for said, stocked in (("I show them the lamp", dict(hand=["brass lamp"])), ("I open the pouch, pull the rope out of it", dict(pack=[rope]))):
    r = played(f"{said} and drop it.", dict(kind="look", summary=said), dict(drop(said.split(" the ")[-1].split()[0]), summary="drop it"), **stocked)
    check(f"...also where that step says 'it' or 'them' of something else: {said}", not r["pack"] and not r["hand"], r)
BLADES = dict(pack=[gear("fe", "longsword", "iron longsword"), gear("ag", "longsword", "silver longsword"), gear("cu", "dagger", "copper dagger")])
for thing in ("silver longsword", "copper dagger", "longsword"):
    for between in ("and", ", look at it and"):
        looks = [dict(kind="look", summary="look at it")] if "look" in between else []
        r = played(f"I draw the {thing}{' ' * (between == 'and')}{between} drop it.", dict(kind="equip", item=thing, summary=f"I draw the {thing}"),
                   *looks, dict(drop(thing), summary="drop it"), **BLADES)
        check(f"'it' is the {thing} just drawn, never another blade ({between})", not r["ground"] and r["page"][-1] == MISSING, r)
for shorter in ("longsword", "sword"):
    r = played("I draw the silver longsword and drop it.", dict(kind="equip", item="silver longsword", summary="I draw the silver longsword"),
               dict(drop(shorter), summary="drop it"), **BLADES)
    check(f"...also where the reader names it shorter the second time: {shorter}", not r["ground"], r)
r = played("I draw the silver longsword, look at the iron longsword and drop it.", dict(kind="equip", item="silver longsword", summary="I draw the silver longsword"),
           dict(kind="look", summary="look at the iron longsword"), dict(drop("iron longsword"), summary="drop it"), **BLADES)
check("...while 'it' said of another blade is that one", [g[0] for g in r["ground"]] == ["iron longsword"], r)
for line in ("I keep the rope ladder and drop the coil.", "I climb the rope ladder and drop my coil."):
    r = played(line, drop("rope"), **LADDER)
    check(f"another deed's words do not choose the thing: {line}", r["pack"] == {} and r["hand"], r)
r = played("I raise the lamp, look at it and drop it.", dict(kind="equip", item="lamp", summary="I raise the lamp"), dict(kind="look", summary="look at it"),
           dict(drop("lamp"), summary="drop it"), hand=["brass lamp"])
check("...but a lamp read as drawn is no blade in use, and goes", not r["hand"], r)
r = played("I drop it.", drop("silver longsword"), pack=BLADES["pack"][:1],
           before=lambda ws: (ws.player_of(ws.acting).character.equipment.update(main_hand=BLADES["pack"][1]), ws.store.save_player(ws.player_of(ws.acting))))
check("...nor on a later turn", r["pack"] == {"fe": 1} and not r["ground"], r)
r = played("I draw the copper dagger, look at it and drop the iron longsword.", dict(kind="equip", item="copper dagger", summary="I draw the copper dagger"),
           dict(kind="look", summary="look at it"), dict(drop("iron longsword"), summary="drop the iron longsword"), **BLADES)
check("...while another blade named is dropped", [g[0] for g in r["ground"]] == ["iron longsword"], r)
r = played("I throw away the rope ladder.", drop("rope", kind="discard"), pack=[rope], hand=["rope ladder"])
check("...nor thrown away", r["pack"] == {"coil": 1} and not r["hand"], r)
r = played("I put my sword on the ground.", drop("sword"), pack=[gear("plain", "longsword", "longsword")], keys=["old sword hilt"])
check("a word the reader and the line share settles nothing new: the sword is no hilt", r["pack"] == {} and len(r["ground"]) == 1, r)
r = played("I drop the rope beside the rope ladder.", drop("rope"), pack=[rope], hand=["rope ladder"])
check("the rope typed beside the ladder is the rope", r["pack"] == {} and r["hand"], r)
r = played("I leave the rope and keep the rope ladder.", drop("rope"), pack=[rope], hand=["rope ladder"])
check("...and so with the ladder kept", r["pack"] == {} and r["hand"], r)
r = played("I drop the torch, then look around.", drop("torch"), dict(kind="look"), pack=[torch])
check("the rest of the line goes on after a drop", not r["pack"] and not r["crash"], r)
r = played("I throw away the torch.", drop("", kind="discard"), pack=[torch, rope], keys=["iron key"])
check("thrown away with nothing from the reader", r["pack"] == {"coil": 1} and r["asked"] is None, r)
r = played("I throw away the iron key.", drop("", kind="discard"), pack=[torch], keys=["iron key"])
check("...and a key item so named is asked about", r["asked"] == "discard", r)
for item in ("iron key", ""):
    r = played("I'm not going to stand here and discard the iron key.", drop(item, kind="discard"), keys=["iron key"])
    check(f"a denied discard of a key item asks nothing [{item}]", r["page"] == [HOLD] and r["asked"] is None, r)

# ---- discard
r = played("I discard the torch.", drop("torch", kind="discard"), pack=[good("light", "torch")], keys=["iron key"])
check("discard of a thing that is no key item is a drop", r["ground"] == [("torch", 1, "")] and r["asked"] is None, r)
r = played("I discard the lamp.", drop("lamp", kind="discard"), pack=[good("light", "torch")])
check("discard of what is not held", r["page"] == [NOT_HAD] and r["pack"] == {"light": 1}, r)
r = played("I discard the iron key.", drop("iron key", kind="discard"), pack=[good("light", "torch")], keys=["iron key"])
check("discard of a key item asks first", r["asked"] == "discard" and r["pack"] == {"light": 1}, r)
r = played("I discard the rope.", drop("", kind="discard"), pack=[good("coil", "rope")], keys=["guild badge"])
check("with nothing from the reader, discard never asks about a key item the words do not name", r["asked"] is None and r["ground"] == [("rope", 1, "")], r)
binds, real_bind = [], holding.bind
def counted(ws, who, kind, item, said, among):
    if "pack" in among:
        binds.append(kind)
    return real_bind(ws, who, kind, item, said, among)
with patch.object(holding, "bind", counted):
    played("I discard the torch.", drop("torch", kind="discard"), pack=[good("light", "torch")])
    played("I drop the torch.", drop("torch"), pack=[good("light", "torch")])
check("discard hands its choice on: chosen once each way", binds == ["discard", "drop"], binds)

# ---- a second character (GOALS.md checklist 8)
with closing(simlib.campaign("drop_moved_1176_two", seed=7, minutes=600, location=PLACE)) as g:
    ws = g.scene
    stock(ws, [good("mine", "torch", 2)])
    other = simlib.copy_for_guest(ws.player_of(ws.acting), "rowan")
    other.character.inventory = [good("theirs", "torch", 3)]
    g.store.save_player(other, "rowan")
    guest = g.session.scene(g.catalog, g.store.load_player("rowan"), out=console.channel())
    guest.narrate = lambda *a, **k: None
    with actor.bind(guest.actor), guest.store.character_rows("rowan"), guest.operation("test", "I drop a torch.") as op:
        guest.on_drop(ActionIntent(kind="drop", item="torch"), "I drop a torch.")
    of = lambda who: {it.uid: it.quantity for it in g.store.load_player(*who).character.inventory}
    check("a second character's drop takes from their own pack alone, on their own record",
          op.state == "committed" and of(["rowan"]) == {"theirs": 2} and of([]) == {"mine": 2} and [r["of"] for r in op.rows] == ["rowan"],
          (op.state, op.failure, of(["rowan"]), of([]), op.rows))

# ---- the passage lost, and the game closed between the change and its telling (S19)
with patch.object(stub, "a_Narration", lambda request, options: 1 / 0, create=True):
    r = played("I drop the torch.", drop("torch"), pack=[good("light", "torch")])
told = [t for _, t in r["shown"]]
check("with no passage, the engine's line tells it and nothing tells it twice",
      sum("torch" in t.lower() for t in told) == 1 and "Left here: torch." in told[0] and r["pack"] == {}, r)
with closing(simlib.campaign("drop_moved_1176_closed", seed=7, minutes=600, location=PLACE)) as g:
    stock(g.scene, [good("light", "torch", 3)])
    stub.plan = [drop("torch")]
    del shown[:]
    g.crash_after_commit("action:drop")
    try:
        g.scene.turn("I drop a torch.")
    except Interrupt:
        pass
    before = [t for _, t in shown if "Left here" in t]
    stub.plan = None
    ws = g.reopen(opening=False)
    ws.recover_unshown()
    after = [t for _, t in shown if "Left here" in t]
    check("closed before it was told: told once at load, and dropped once", not before and len(after) == 1 and held(ws) == {"light": 2}, (before, after, held(ws)))

# ---- a creature watched on a line that also shows "Left here", its passages turned away: the engine's line names it once
with closing(simlib.campaign("drop_moved_1176_seen", cls="ranger", seed=61, minutes=720, location="greywood")) as g:
    ws = g.scene
    ws.opening()
    stock(ws, [good("light", "torch")])
    wolf = ws.world.bestiary["wolf"]
    ws.keep_quarry(ws.acting, "sight", wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e1", wolf.name, "far")])
    ws.store.save_player(ws.player_of(ws.acting))
    stub.plan = [drop("torch"), dict(kind="approach_the_group")]
    del shown[:]
    with patch.object(ws, "resolve", return_value="success"), \
            patch.object(stub, "a_Narration", lambda request, options: {"text": "The wolf is gone from sight. Only tracks are visible."}, create=True):
        ws.play("I drop the torch and creep up to the wolf.")
    lines = [t for k, t in shown]
    check("a sighting beside 'Left here' is told once", any("Left here: torch" in t for t in lines) and sum("wolf" in t.lower() for t in lines) == 1, lines)

# ---- the fence of commitments 1 and 4: it grows by one with each kind moved
MOVED = ["drop"]
source = Path("scenes/inventory_actions.py").read_text(encoding="utf-8")
methods = {n.name: ast.get_source_segment(source, n) for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)}
for kind in MOVED:
    for name in (f"on_{kind}", f"prepare_{kind}"):
        body = methods.get(name, "")
        told = [w for w in (*(f".{m}(" for m in METHOD_FINDERS), "inv.find(", "inv.take(", "select_lot(", "objects.find(", "console.ledger(", "console.note(")
                if w in body]
        check(f"{name} finds, tells and notes nothing itself", not told, told)

if bad:
    print("FAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)
print("all ok", file=sys.__stdout__)
