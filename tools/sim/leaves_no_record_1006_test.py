"""(f1006) A step whose handler holds no record of what the line names goes to the act's one ruling, never to a parser line.
"I lean my quarterstaff beside the doors." was read as a drop, and the drop looks in the pack: "You aren't carrying that.", with the
staff in the character's hand. Held here, each check named by the fault it catches, over every kind that takes no coin and no goods and
is aimed at no person: with the key on (engine/lasting.py enabled) the step is ruled once, outside the transaction, and the handler's
own words are neither shown nor written; a rule's no, a deed the line withholds, a pane's command, a good the game counts and a kind
that takes coin keep their refusal; with the key off every one of them answers as before. The second character types them too.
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
from engine import act, inventory as inv, items, lasting, ledger, operation
from engine.actions import TIME_COST

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


YES = {"sense": "yes", "why": "nothing hinders it"}      # and a thing it leaves, another each line: an act that leaves nothing is unsettled
NO = {"sense": "no", "why": "the wall is sheer", "answer": "The stones give no hold for it."}
RULING = {"now": YES}
ASKED, LOG, TOLD = [], [], []


def ruling_for(u, k):
    m = re.search(r"THE PLAYER TRIES: (.*)", u)
    ASKED.append(m.group(1).strip() if m else "")
    left = {"kind": "thing", "name": f"a {ASKED[-1].split()[-1]}", "what": "it stands by the wall"}      # named by the line, as the act asks
    old = {**RULING["now"], "needs": [left]} if RULING["now"] is YES else RULING["now"]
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
unkept = next(x.name for x in inv.GOODS.values() if x.id not in act.A["carried_goods"] and x.id not in {k for r in inv.RECIPES.values() for k in r.makes}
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
site(ws, "a kit good that does not lie here", "I pick up the rope from the peg.", {"kind": "pick_up", "item": "rope"}, inv.GOODS["rope"].name)
site(ws, "a bit of the scenery", "I pocket a tuft of fleece.", {"kind": "pick_up", "item": "a tuft of fleece"}, "It is not anything the game keeps", row=False)
site(ws, "a thing never had, used", "I use the loose brick.", {"kind": "use", "item": "loose brick"}, "You have nothing like that you can use.")
site(ws, "a thing carried that has no use of its own, used", "I use my dagger to wedge the shutter.", {"kind": "use", "item": "dagger"}, "can't be used like that")
BOXLESS = patch.object(type(ws), "can_store", lambda self: False)       # riverhaven has a box of its own
with BOXLESS:
    site(ws, "no box to store in", "I stow my dagger under the bench.", {"kind": "store", "item": "dagger"}, "There's no item box here.")
    site(ws, "no box to take from", "I retrieve my quarterstaff from the gate.", {"kind": "retrieve", "item": "quarterstaff"}, "There's no item box here.")
with patch.object(type(ws), "can_store", lambda self: True):
    site(ws, "a thing never had, stored", "I store the paddle.", {"kind": "store", "item": "paddle"}, "You aren't carrying that.")
    site(ws, "a thing not in the box", "I retrieve the kettle.", {"kind": "retrieve", "item": "kettle"}, "That isn't in your item box.")
site(ws, "a thing never had, worn", "I wear the barrel lid.", {"kind": "equip", "item": "barrel lid"}, "You aren't carrying anything matching", row=False)
site(ws, "a thing with no recipe", "I craft a bird snare.", {"kind": "craft", "item": "bird snare"}, "You don't know how to make that.")
site(ws, "nothing to skin", "I skin the bark off the birch.", {"kind": "harvest"}, "There's nothing here to skin or butcher.")
site(ws, "no dungeon to go down", "I descend into the well.", {"kind": "delve"}, "You need to be at a dungeon's entrance to go down.")
site(ws, "no dungeon to leave", "I climb out of the ditch.", {"kind": "leave_dungeon"}, "You're not down in a dungeon.", row=False)
site(ws, "nobody to let go", "I release the mooring line.", {"kind": "release"}, "There's no one here to let go.")
site(ws, "no place of that name", "I go to the zzyrm.", {"kind": "move", "destination": "zzyrm"}, "nothing here goes by that name")

# ---------------------------------------------------------------- 3. the steps after it
READ = {"kind": "retrieve", "item": "quarterstaff", "summary": "retrieve my quarterstaff from the pillar"}
AFTER = {"kind": "drop", "item": "dagger", "summary": "drop my dagger"}
TWO = "I retrieve my quarterstaff from the pillar and drop my dagger."
r = line(ws, TWO, READ, AFTER, on=False)
check("key off: the halt after a refusal is gone", not any("Left here" in t for t in r["page"]) and len(r["refused"]) == 1, r)
r = line(ws, TWO, READ, AFTER)
check("the steps after a handed-over step are halted as after a refusal", r["asked"] == [READ["summary"]] and any("Left here" in t for t in r["page"]), r)

# ---------------------------------------------------------------- 4. a no that is a rule's, a withheld deed, a counted good, coin, a pane
outfit(ws)
for on in (False, True):
    key = "key on" if on else "key off"
    stays(ws, f"a key item dropped ({key})", "I drop the brass warrant.", {"kind": "drop", "item": "brass warrant"}, "You can't drop it.", on)
    stays(ws, f"a deed the line withholds ({key})", "I don't drop my quarterstaff.", {"kind": "drop", "item": "quarterstaff"}, "You aren't carrying that.", on)
    stays(ws, f"a thing in the pack with no such use ({key})", f"I use the {trade.name}.", {"kind": "use", "item": trade.name}, "can't be used like that", on)
    stays(ws, f"a good the game counts, not lying here ({key})", f"I pick up the {unkept}.", {"kind": "pick_up", "item": unkept}, unkept, on)
    stays(ws, f"a good the game counts, with no recipe ({key})", f"I craft {unkept}.", {"kind": "craft", "item": unkept}, "You don't know how to make that.", on)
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
