"""(f1002) A later act undoes what an earlier one left (engine/act.py protocol 3, engine/lasting.py), through the real turn with the
stand-in handing the ruling. Each check is named by the fault it catches: what stands cannot be undone, or goes when nobody undid it; a
thing changes hands without a pick-up; a ruling is used again when what it was about is gone. The second character ends the first's.
Run: python tools/sim/leaves_ends_1002_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from core.models import Item
from engine import act, domain_events, lasting

BAR = leave("the double doors", "An ash quarterstaff is slid through both handles, holding the doors shut.", ["ash quarterstaff"], blocks=True)
CARVED = "The letters K.M. are carved into the top of the corner table."
room = Room("leaves_ends_1002")
stands = lambda: {f.data["what"][:20]: f for f in room.facts()}
with KEY():
    room.say("I bar the doors with my staff.", ruling(leaves=[BAR]))
    room.say("I carve K.M. into the table.", ruling(leaves=[leave("the corner table", CARVED)]))
    barred = next(f for f in room.facts() if f.data["shuts"])

    t = room.say("I pull my staff out of the handles.", ruling(gone=["quarterstaff"], works="You draw the staff out, and the doors swing free.",
                 leaves=[leave("the double doors", "The handles are clear of the staff.")]))
    check("a later act cannot undo what stands", lasting.shuts(room.store, room.doors.ref) is None and room.store.load_entity(barred.ref).state == "ended",
          (t.states, t.failures))
    check("its thing is lost, doubled, or left lying when the one who put it there takes it", room.where("STAFFA") == ["first pack"] and room.sound() == [],
          (room.where("STAFFA"), room.sound()))
    check("...and the receipt is not told, on the page and to the narrator", "Back in the pack: ash quarterstaff." in t.shown
          and "No longer so: An ash quarterstaff is slid" in t.told[0] and "The player took back ash quarterstaff." in t.told[0]
          and "WHAT IS TRUE FROM NOW ON" not in t.told[0], (t.shown, t.told[0][-700:]))
    check("a fact not marked gone is ended", [f.data["what"] for f in room.facts()] == [CARVED], stands())
    check("what ended leaves a fact that says only that it ended", not any("clear of the staff" in f.data["what"] for f in room.facts()))
    deed = next(e for e in reversed(domain_events.RECENT) if e.kind == "acted")
    check("the deed does not say what it ended", deed.ended == (barred.ref,) and deed.left == () and deed.ledger_row()["ended"] == [barred.ref], deed)

    # ---- the reuse rule
    look = "I run my thumb over the letters on the table."
    room.say(look, ruling())              # the time of day does not turn between these lines: a ruling reads it
    kept = room.say(look, ruling())
    check("the same act with nothing changed is asked again", kept.asked == [] and "it works" in kept.told[0], len(kept.asked))
    check("...or a ruling asked in one protocol is found by another", all(r["key"].endswith("|p3.1") for r in room.store.load_act_rulings()[room.ws.acting]))
    room.inside(lambda ws: ws.to_pack(Item(uid="CHISEL", base="dagger", name="chisel")))
    check("a ruling is used again once the character has a thing it was not shown", len(room.say(look, ruling()).asked) == 1 and room.say(look, ruling()).asked == [])
    room.say("I sand the letters away.", ruling(gone=["K.M."]))
    again = room.say(look, ruling())
    check("a kept ruling is used again once the fact it named is gone", len(again.asked) == 1 and "standing" not in again.asked[0].schema["anyOf"][0]["required"],
          len(again.asked))

    # ---- the second character ends the first's: nothing changes hands
    room.say("I bar the doors again.", ruling(leaves=[BAR]))
    t = room.say("I shake the doors until the staff falls out.", ruling("cost", gone=["quarterstaff"]), who=SECOND)
    check("ended by another, the thing is in their pack or hand, or gone", len(room.where("STAFFA")) == 1
          and not any(x.startswith(("second", "first")) for x in room.where("STAFFA")) and lasting.shuts(room.store, room.doors.ref) is None
          and room.where("STAFFB") == ["second worn"] and room.sound() == [], (room.where("STAFFA"), t.failures, room.sound()))

    # ---- a failed or half done undoing
    room.say("I tie a rope over the doors.", ruling(leaves=[leave("the double doors", "A rope is tied across the doors.", ["rope"], blocks=True)]))
    t = room.say("I worry at the knot.", ruling("cost", gone=["A rope is tied"]), who=SECOND, roll="failure")
    check("a failed act undoes it all the same", lasting.shuts(room.store, room.doors.ref) is not None and "FAILS" in t.told[0], t.told)

    # ---- the purse comes back whole
    room.say("I hide my purse.", ruling(leaves=[leave("here", "A coin purse lies hidden under the floor.", [act.PURSE], at="under the floor", secret=True)]))
    empty = room.character().coins
    room.say("I dig my purse up.", ruling(gone=["purse"]))
    check("a purse taken back is short, or twice full", (empty, room.character().coins, room.character(SECOND).coins) == (0, 1000, 1000),
          (empty, room.character().coins))

    # ---- what is kept of a ruling
    hang = ruling(leaves=[leave("the corner table", "A dagger lies on the table.", ["dagger"])])
    room.say("I lay my dagger on the table.", hang)
    room.say("I take my dagger back.", ruling(gone=["A dagger lies"]))
    S, rows = room.seen_by(), room.store.load_act_rulings()[room.ws.acting]
    row = next(r for r in rows if "dagger on table" in r["key"].replace("my ", "") and r["ruling"]["leaves"])
    check("what is kept of a ruling is a code, which stands for another thing next time", row["ruling"]["leaves"][0]["which"] == ["DAGGERA"]
          and row["ruling"]["leaves"][0]["on"] == "@" + room.table.ref, row["ruling"]["leaves"])
    back = act._from_refs(row["ruling"], S, act.context(room.ws, S))
    check("...it reads back by today's codes", back is not None and S.thing(back.leaves[0].which[0]).name == "dagger", back)
    S.things = [x for x in S.things if x.name != "dagger"]
    check("...or a kept ruling stands when the thing it left is no longer theirs", act._from_refs(row["ruling"], S, act.context(room.ws, S)) is None)
    check("anything is doubled or lost by the end", room.sound() == [], room.sound())
finish()
