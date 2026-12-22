"""(f1006) A step whose handler holds no record of what the line names goes to the act's one ruling, never to a parser line.
"I lean my quarterstaff beside the doors." was read as a drop, and the drop looks in the pack: "You aren't carrying that.", with the
staff in the character's hand. Held here, each check named by the fault it catches, over every kind declared to fall back
(engine/actions.py falls_back): with the key on (engine/lasting.py enabled) the step is ruled once, outside the transaction, and the
handler's own words are neither shown nor written; what a ruling picks up is in the hand after it. A rule's no, a deed the line
withholds, a pane's command, a kind whose point no ruling can do (a walk, a hide, a shirt put on) and a thing the game counts that is
not theirs (engine/holding.py counted_elsewhere) keep their refusal; with the key off every one answers as before. The second character
types them too.
Run: python tools/sim/leaves_no_record_1006_test.py"""
import re
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 6)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the test hands over: what the handler does with it is the point
from core.models import KeyItem
from engine import actions, holding, inventory as inv, items, lasting, objects, operation
from engine.actions import TIME_COST

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


YES = {"sense": "yes", "why": "nothing hinders it"}      # and a thing it leaves, another each line: an act that leaves nothing is unsettled
NO = {"sense": "no", "why": "the wall is sheer", "answer": "The stones give no hold for it."}
RULING = {"now": YES}
MAKES = {"now": None}                                     # the things the ruling needs, when not the one its line ends on
ASKED, LOG, TOLD = [], [], []


def ruling_for(u, k):
    m = re.search(r"THE PLAYER TRIES: (.*)", u)
    ASKED.append(m.group(1).strip() if m else "")
    left = {"kind": "thing", "name": f"a {ASKED[-1].split()[-1]}", "what": "a small thing, close by"}      # named by the line, as the act asks
    needs = [left] if MAKES["now"] is None else [{**left, "name": n} for n in MAKES["now"]]
    old = {**RULING["now"], "needs": needs} if RULING["now"] is YES else RULING["now"]
    fields = k["format"]["anyOf"][0]["properties"] if "anyOf" in k["format"] else {}
    return simlib.Stub._ruled3(old, fields) if "doing" in fields else old       # the ruling in the form the key asks for (f1002)


stub.a_ActRuling = ruling_for
real_chat = simlib.below()


def chat(**k):
    LOG.append((k["format"].get("title"), operation.current().kind if operation.current() else None))
    return real_chat.chat(**k)


held = simlib.stand_in(chat=chat, embed=None, name="no_record_1006_spy")


def line(ws, text, *steps, on=True):
    """One line through the real turn, the reading handed over as `steps`."""
    for x in (ASKED, LOG, TOLD, SHOWN):
        x.clear()
    stub.plan = [dict(s) for s in steps]
    m0 = ws.minutes
    with patch.dict(lasting.L, {"enabled": on}):
        ws.turn(text)
    rows = [r for op in ws.line_ops for r in op.rows]
    return {"asked": list(ASKED), "log": list(LOG), "told": list(TOLD), "page": [t for _, t in SHOWN], "minutes": ws.minutes - m0,
            "refused": [r for r in rows if r.get("kind") == "refused"], "ran": [op.kind for op in ws.line_ops]}


def says(r, words) -> bool:
    return any(words in t for t in r["page"] + r["told"]) or any(words.rstrip(".") in str(x.get("why", "")) + str(x.get("say", "")) for x in r["refused"])


def site(ws, label, text, step, words, *, row=True):
    """One place a handler finds no record: the old answer with the key off, the act's ruling with it on."""
    step = {"summary": text.removeprefix("I ").rstrip("."), **step}
    off = line(ws, text, step, on=False)
    check(f"{label}, key off: today's answer is gone or the act is asked", says(off, words) and not off["asked"] and bool(off["refused"]) == row, off)
    on = line(ws, text, step)
    check(f"{label}, key on: the step dies in its handler, or is handed over twice", on["asked"] == [step["summary"]], on)
    check(f"{label}, key on: the handler's words are still shown or written", not says(on, words) and not on["refused"], on)
    check(f"{label}, key on: the ruling is asked inside the operation's transaction", ("ActRuling", None) in on["log"]
          and not any(t == "ActRuling" and k for t, k in on["log"]), on["log"])
    return off, on


def stays(ws, label, text, step, words, on=True):
    step = {"summary": text.removeprefix("I ").rstrip("."), **step}
    r = line(ws, text, step, on=on)
    check(f"{label}: a no that is a rule's is handed over", says(r, words) and not r["asked"], r)
    return r


def outfit(ws):
    """The acting character as every site finds them: a staff in hand, bread and a dagger in the pack, one key item."""
    me = ws.player_of(ws.acting)
    c = me.character
    c.equipment.clear()
    c.inventory.clear()
    c.key_items.clear()
    c.equipment["main_hand"] = items.make("quarterstaff")
    c.inventory += [items.make("dagger"), inv.make_good(next(g.id for g in inv.GOODS.values() if g.kind == "trade"), 2)]
    c.key_items.append(KeyItem(id="warrant", name="brass warrant"))
    me.stash.clear()
    ws.store.save_player(me, ws.acting)
    return me


def staged(ws):
    real = ws.narrate

    def narrate(event, text="", *a, **k):
        TOLD.append(event)
        return real(event, text, *a, **k)
    ws.narrate = narrate


LEAN = "I lean my quarterstaff beside the doors."
DROP = {"kind": "drop", "item": "quarterstaff", "summary": "lean my quarterstaff beside the doors"}

g = simlib.campaign("no_record_1006", seed=6, minutes=600, location="riverhaven")
ws = g.scene
ws.enter("riverhaven")
staged(ws)
ws.maybe_encounter = lambda *a, **k: False
host = outfit(ws)
trade = next(it for it in host.character.inventory if it.good)
unkept = next(x.name for x in inv.GOODS.values() if x.id not in ("rope",) and x.id not in {k for r in inv.RECIPES.values() for k in r.makes}
              and inv.is_good(x.name) == x.id and x.id != trade.good and inv.find_recipe(x.name) is None)

# ---------------------------------------------------------------- 1. the found case, the time it takes, and a ruling that says no
off, on = site(ws, "a staff in hand, read as a drop", LEAN, DROP, "You aren't carrying that.")
check("...the staff left the hand, or a second one was made", host.character.equipment.get("main_hand") is not None
      and not any(it.base == "quarterstaff" for it in host.character.inventory), host.character.equipment)
other = line(ws, "I chalk a mark on the lintel.", {"kind": "other", "summary": "chalk a mark on the lintel"})
check("...it is charged another time than the same act read as 'other'", on["minutes"] == other["minutes"] >= TIME_COST["other"],
      (on["minutes"], other["minutes"]))
RULING["now"] = NO
r = line(ws, "I lean my quarterstaff against the sheer wall.", {**DROP, "summary": "lean my quarterstaff against the sheer wall"})
check("a ruling's no is said twice, or beside the handler's", r["asked"] == ["lean my quarterstaff against the sheer wall"]
      and len(r["refused"]) == 1 and NO["answer"] in str(r["refused"][0].get("say")) and not says(r, "You aren't carrying that."), r)
RULING["now"] = YES

# ---------------------------------------------------------------- 2. every other handler that can find no record
site(ws, "a thing never had, dropped", "I drop the oar.", {"kind": "drop", "item": "oar"}, "You aren't carrying that.")
site(ws, "a thing never had, thrown away", "I throw away the crate.", {"kind": "discard", "item": "crate"}, "You don't have that.")
site(ws, "a drop whose words were not found", "I sigh, stretch, then set my quarterstaff by the hearth.", {**DROP, "summary": "set my quarterstaff by the hearth"},
     "You aren't carrying that.")
site(ws, "a bit of the scenery", "I pocket a tuft of fleece.", {"kind": "pick_up", "item": "a tuft of fleece"}, "It is not anything the game keeps", row=False)
site(ws, "a thing never had, used", "I use the loose brick.", {"kind": "use", "item": "loose brick"}, "You have nothing like that you can use.")
site(ws, "a thing carried that has no use of its own, used", "I use my dagger to wedge the shutter.", {"kind": "use", "item": "dagger"}, "can't be used like that")
BOXLESS = patch.object(type(ws), "can_store", lambda self: False)       # riverhaven has a box of its own
with BOXLESS:
    site(ws, "no box to store in", "I stow my dagger under the bench.", {"kind": "store", "item": "dagger"}, "There's no item box here.")
    site(ws, "no box to take from", "I retrieve my quarterstaff from the gate.", {"kind": "retrieve", "item": "quarterstaff"}, "There's no item box here.")
with patch.object(type(ws), "can_store", lambda self: True):
    site(ws, "a thing never had, stored", "I store the paddle.", {"kind": "store", "item": "paddle"}, "You aren't carrying that.")
site(ws, "a thing with no recipe", "I craft a bird snare.", {"kind": "craft", "item": "bird snare"}, "You don't know how to make that.")
check("a kind nobody examined falls back", {a.kind for a in actions.ACTIONS if a.falls_back}
      == {"drop", "discard", "pick_up", "use", "store", "retrieve", "craft"} and actions.Action("new", "a new kind").falls_back is False)

# ---------------------------------------------------------------- 2b. what the ruling of a pick-up makes is picked up


def in_hand(ws) -> list:
    return [e.name for e in objects.carried(ws.store, ws.acting)]


def lying(ws) -> list:
    return [e.name for e in objects.here(ws.store, ws.player_of(ws.acting).location, ws.minutes)]


def picks(ws, text, item, makes) -> dict:
    MAKES["now"] = makes
    try:
        return line(ws, text, {"kind": "pick_up", "item": item, "summary": text.removeprefix("I ").rstrip(".")})
    finally:
        MAKES["now"] = None


r = picks(ws, "I pocket a sprig of heather.", "a sprig of heather", ["a sprig of heather"])
check("a trifle told as pocketed lies on the ground", "the sprig of heather" in in_hand(ws) and "the sprig of heather" not in lying(ws), (in_hand(ws), lying(ws), r))
check("...ruled twice, told twice, or its receipt not shown", len(r["asked"]) == 1 and sum(t == "Narration" for t, _ in r["log"]) == 1
      and "Now in hand: the sprig of heather." in r["page"], r)
before = in_hand(ws)
r = picks(ws, "I pocket a snail shell.", "a snail shell", [])
check("a pick-up whose ruling made nothing takes something", len(r["asked"]) == 1 and in_hand(ws) == before, (r, in_hand(ws)))
r = picks(ws, "I pocket a feather and its quill.", "a feather", ["a feather", "a quill"])
check("a pick-up whose ruling made two things takes one unasked", len(r["asked"]) == 1 and in_hand(ws) == before
      and {"the feather", "the quill"} <= set(lying(ws)), (r, in_hand(ws), lying(ws)))
RULING["now"] = NO
r = picks(ws, "I pocket a splinter of the beam.", "a splinter of the beam", None)
check("a pick-up refused by its ruling takes something", len(r["refused"]) == 1 and in_hand(ws) == before, (r, in_hand(ws)))
RULING["now"] = YES

# ---------------------------------------------------------------- 2c. the things the game counts
for name, want in (("steel longsword", True), ("ruby", True), ("bear hide", True), ("a healing draught", True), ("the old staff", True), ("iron gate", False),
                   ("tuft of fleece", False), ("loose brick", False), ("horseshoe", False), ("", False)):
    check(f"counted({name!r}) is {want}", bool(holding.counted(name)) is want, holding.counted(name))
hide = items.make_raw("bear_hide")
host.character.equipment["main_hand"] = items.make("longsword").model_copy(update={"name": "steel longsword"})
host.character.inventory.append(hide)
ws.store.save_player(host, ws.acting)
site(ws, "a steel longsword in hand, read as a drop", "I lean my steel longsword beside the fence.", {"kind": "drop", "item": "steel longsword"},
     "You aren't carrying that.")
site(ws, "a bear hide held, used as no rule covers", "I use my bear hide as a blanket.", {"kind": "use", "item": "bear hide"}, "can't be used like that")
check("...the hide or the sword is gone or doubled", [it.uid for it in host.character.inventory].count(hide.uid) == 1
      and host.character.equipment["main_hand"].name == "steel longsword", host.character)
host.character.equipment["main_hand"] = items.make("quarterstaff")
ws.store.save_player(host, ws.acting)
site(ws, "a staff called by less than its name", "I prop my staff beside the ladder.", {"kind": "drop", "item": "staff"}, "You aren't carrying that.")
for name in ("longsword", "ruby"):
    all_ = lambda: in_hand(ws) + lying(ws) + [it.name for it in host.character.inventory]
    MAKES["now"] = [f"a {name}"]
    r = line(ws, f"I dig a gleam out of the {name} seam.", {"kind": "other", "summary": f"dig a gleam out of the {name} seam"})
    check(f"a {name} the game counts is made by a ruling's need", r["asked"] and not any(name in n for n in all_()), (r, all_()))
    r = picks(ws, f"I pocket the gleam beside the {name}.", "the gleam", [f"a {name}"])
    check(f"...or picked up out of nothing ({name})", r["asked"] and not any(name in n for n in all_()), (r, all_()))
MAKES["now"] = None

# ---------------------------------------------------------------- 3. the steps after it
READ = {"kind": "retrieve", "item": "quarterstaff", "summary": "retrieve my quarterstaff from the pillar"}
AFTER = {"kind": "drop", "item": "dagger", "summary": "drop my dagger"}
TWO = "I retrieve my quarterstaff from the pillar and drop my dagger."
with BOXLESS:
    r = line(ws, TWO, READ, AFTER, on=False)
check("key off: the halt after a refusal is gone", not any("Left here" in t for t in r["page"]) and len(r["refused"]) == 1, r)
with BOXLESS:
    r = line(ws, TWO, READ, AFTER)
check("the steps after a handed-over step are halted as after a refusal", r["asked"] == [READ["summary"]] and any("Left here" in t for t in r["page"]), r)

# ---------------------------------------------------------------- 4. a no that is a rule's, a withheld deed, a counted good, coin, a pane
outfit(ws)
for on in (False, True):
    key = "key on" if on else "key off"
    stays(ws, f"a key item dropped ({key})", "I drop the brass warrant.", {"kind": "drop", "item": "brass warrant"}, "You can't drop it.", on)
    stays(ws, f"a deed the line withholds ({key})", "I don't drop my quarterstaff.", {"kind": "drop", "item": "quarterstaff"}, "You hold off for now.", on)     # (f930) its own answer
    stays(ws, f"a good the game counts, not lying here ({key})", f"I pick up the {unkept}.", {"kind": "pick_up", "item": unkept}, unkept, on)
    stays(ws, f"a good the game counts, with no recipe ({key})", f"I craft {unkept}.", {"kind": "craft", "item": unkept}, "You don't know how to make that.", on)
    for text, step, words in (
            ("I pick up the longsword.", {"kind": "pick_up", "item": "longsword"}, "It is not anything the game keeps"),
            ("I pick up the ruby.", {"kind": "pick_up", "item": "ruby"}, "It is not anything the game keeps"),
            ("I pick up the rope.", {"kind": "pick_up", "item": "rope"}, inv.GOODS["rope"].name),
            ("I drop my longsword.", {"kind": "drop", "item": "longsword"}, "You aren't carrying that."),
            ("I use the mana tonic.", {"kind": "use", "item": "mana tonic"}, "You have nothing like that you can use.")):
        stays(ws, f"a thing the game counts and they have not, {text} ({key})", text, step, words, on)
    for text, step, words in (
            ("I wear the barrel lid.", {"kind": "equip", "item": "barrel lid"}, "You aren't carrying anything matching"),
            ("I retrieve the kettle.", {"kind": "retrieve", "item": "kettle"}, "That isn't in your item box."),
            ("I skin the bark off the birch.", {"kind": "harvest"}, "There's nothing here to skin or butcher."),
            ("I descend into the well.", {"kind": "delve"}, "You need to be at a dungeon's entrance to go down."),
            ("I climb out of the ditch.", {"kind": "leave_dungeon"}, "You're not down in a dungeon."),
            ("I release the mooring line.", {"kind": "release"}, "There's no one here to let go."),
            ("I go to the zzyrm.", {"kind": "move", "destination": "zzyrm"}, "nothing here goes by that name")):
        stays(ws, f"a kind whose point no ruling can do, {step['kind']} ({key})", text, step, words, on)
    stays(ws, f"coin on the ground ({key})", "I pick up the coins.", {"kind": "pick_up", "item": "coins"}, "There's no coin lying here.", on)
    who = next(n for n in ws.present)
    stays(ws, f"a person who is no captive ({key})", f"I release {who.name}.", {"kind": "release", "target": who.id}, "There's no one here to let go.", on)
    sold = stays(ws, f"a sale of a thing not carried ({key})", f"I sell the oar to {who.name}.", {"kind": "sell", "item": "oar", "target": who.id}, "", on)
    check(f"...a sale of a thing not carried is not refused ({key})", len(sold["refused"]) == 1 and sold["refused"][0]["step"] == "sell", sold)
    me = ws.player_of(ws.acting)
    me.stash.append(items.make("spear"))
    ws.store.save_player(me, ws.acting)
    with BOXLESS:
        stays(ws, f"a thing in the box, no box here ({key})", "I retrieve my spear.", {"kind": "retrieve", "item": "spear"}, "There's no item box here.", on)
    me.stash.clear()
    a, b = items.make("dagger"), items.make("dagger")
    a.title, b.title = "Thorn", "Needle"
    pack = me.character.inventory
    kept = list(pack)
    pack[:] = [a, b]
    ws.store.save_player(me, ws.acting)
    stays(ws, f"a lot to choose among ({key})", "I drop my dagger.", {"kind": "drop", "item": "dagger"}, "Which one", on)
    pack[:] = [items.make("dagger") for _ in range(ws.pack_slots())]
    ws.store.save_player(me, ws.acting)
    state = ws.store.load_place(me.location)
    state.ground.clear()
    inv.leave_on_ground(state, items.make("spear"), ws.minutes)
    ws.store.save_place(state)
    stays(ws, f"a full pack ({key})", "I pick up the spear.", {"kind": "pick_up", "item": "spear"}, "No room in your pack", on)
    pack[:] = kept
    ws.store.save_player(me, ws.acting)
    for x in (ASKED, SHOWN):
        x.clear()
    with patch.dict(lasting.L, {"enabled": on}):
        ws.play("#equip oar")
    check(f"a pane's command is handed to the act ({key})", not ASKED and any("You aren't carrying anything matching" in t for _, t in SHOWN), (ASKED, SHOWN))

# ---------------------------------------------------------------- 5. a second character types them
me = ws.player
guest = simlib.copy_for_guest(me, "brin1006")
ws.store.save_player(guest, guest.character.id)
ws.player = guest
try:
    with ws.store.character_rows(guest.character.id) as present:
        assert present
        outfit(ws)
        site(ws, "the second character's staff in hand", LEAN, DROP, "You aren't carrying that.")
        site(ws, "the second character's bit of scenery", "I pocket a wisp of straw.", {"kind": "pick_up", "item": "a wisp of straw"},
             "It is not anything the game keeps", row=False)
        r = picks(ws, "I pocket a sprig of thyme.", "a sprig of thyme", ["a sprig of thyme"])
        check("the second character's trifle lies on the ground, or is in the first's hand", "the sprig of thyme" in in_hand(ws) and len(r["asked"]) == 1
              and "the sprig of thyme" not in [e.name for e in objects.carried(ws.store, me.character.id)], (in_hand(ws), r))
        with BOXLESS:
            site(ws, "the second character's missing box", "I retrieve my quarterstaff from the hatch.", {"kind": "retrieve", "item": "quarterstaff"}, "There's no item box here.")
        RULING["now"] = NO
        r = line(ws, "I lean my quarterstaff on the smooth pillar.", {**DROP, "summary": "lean my quarterstaff on the smooth pillar"})
        check("the second character's no is said twice", len(r["refused"]) == 1 and not says(r, "You aren't carrying that."), r)
        RULING["now"] = YES
        stays(ws, "the second character's key item", "I drop the brass warrant.", {"kind": "drop", "item": "brass warrant"}, "You can't drop it.")
        kept = ws.store.load_act_rulings()
        check("the act is ruled for another character than the one typing", kept.get("brin1006"), list(kept))
finally:
    ws.player = me
    ws.store.save_player(me)

# ---------------------------------------------------------------- 6. the walk after it, last: the road may bring a fight
outfit(ws)
near = next(p for p in ws.world.neighbors("riverhaven") if not ws.world.places[p].danger)
r = line(ws, f"I lean my quarterstaff by the trough and walk to {ws.world.places[near].name}.", {**DROP, "summary": "lean my quarterstaff by the trough"},
         {"kind": "move", "destination": near, "summary": f"walk to {ws.world.places[near].name}"})
check("a walk after a handed-over step is not walked", r["asked"] == ["lean my quarterstaff by the trough"] and "action:move" in r["ran"]
      and ws.player.location != "riverhaven", (r, ws.player.location))

check("an act_ruling was asked inside an operation's transaction", "act_ruling" not in operation.legacy(), operation.legacy())
g.close()
held()
check("something of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
