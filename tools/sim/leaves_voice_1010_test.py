"""(f1010) A walk that goes nowhere is an act here, with standing facts on (engine/lasting.py enabled). "I walk through the alley mouth." is
read as a move to the place the character stands in: it is ruled on once, and the narrator is told the character is still there. A
clause read as two moves is one walk, never walked and then ruled on. With the key off the line closes as it did. Each check is named
by the fault it catches, and a second character walks too. (The way out by road is f884's.)
Run: python tools/sim/leaves_voice_1010_test.py"""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 6)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the test hands over
from engine import act, actor, checks, features, lasting, operation
from engine.actions import TIME_COST

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


YES = {"sense": "yes", "why": "nothing hinders it", "works": "It goes as they mean it to."}
COST = {**YES, "sense": "cost", "stakes": {"check": "dexterity", "hard": "fair"}, "fail": "time_lost"}
NO = {"sense": "no", "why": "it cannot be", "answer": "The way is too narrow for that."}
RULING = {"now": YES}
ASKED, LOG, TOLD = [], [], []


def ruling_for(u, k):
    ASKED.append(u)
    fields = k["format"]["anyOf"][0]["properties"] if "anyOf" in k["format"] else {}
    return simlib.Stub._ruled3(RULING["now"], fields) if "doing" in fields else RULING["now"]


stub.a_ActRuling = ruling_for
below = simlib.below()


def chat(**k):
    LOG.append((k["format"].get("title"), operation.current().kind if operation.current() else None))
    return below.chat(**k)


held = simlib.stand_in(chat=chat, embed=None, name="voice_1010_spy")
HOME = "riverhaven"
g = simlib.campaign("leaves_voice_1010", seed=6, minutes=600, location=HOME)
ws = g.scene
ws.maybe_encounter = lambda *a, **k: False
real_narrate = ws.narrate
ws.narrate = lambda event, text="", *a, **k: (TOLD.append(event), real_narrate(event, text, *a, **k))[1]


def home():
    """The acting character at home at ten in the morning, rested, nothing asked of them."""
    actor.actor_of(ws).clock.advance((600 - ws.minutes) % 1440)
    me = ws.player_of(ws.acting)
    me.location, me.road, me.character.fatigue = HOME, None, 0
    ws.pending_clarify = None
    ws.store.clear_question(ws.acting)
    ws.store.save_player(me, ws.acting)
    ws.enter(HOME)
    ws.partner = None


def line(text, *steps, on=True, ruling=YES):
    """One line through the real turn, read as `steps`."""
    home()
    for x in (ASKED, LOG, TOLD, SHOWN):
        x.clear()
    stub.plan, RULING["now"] = [dict(s) for s in steps], ruling
    m0 = ws.minutes
    with patch.dict(lasting.L, {"enabled": on}):
        ws.turn(text)
    rows = [r for op in ws.line_ops for r in op.rows]
    me = ws.player_of(ws.acting)
    return {"asked": list(ASKED), "log": list(LOG), "told": list(TOLD), "page": [t for _, t in SHOWN], "minutes": ws.minutes - m0,
            "at": me.location, "pack": [it.base for it in me.character.inventory], "refused": [r for r in rows if r.get("kind") == "refused"],
            "ran": [op.kind for op in ws.line_ops], "reads": sum(t in ("ActionPlan", "ObservedActionPlan") for t, _ in LOG),
            "question": (ws.store.load_question(ws.acting) or {}).get("kind")}


def walk(words, dest=HOME):
    return {"kind": "move", "destination": dest, "summary": words}


NAME = ws.world.places[HOME].name
SILENT = type(ws).SILENT
ws.enter(HOME)
with patch.dict(lasting.L, {"enabled": True}), ws.store.character_rows(ws.acting), actor.bind(ws.actor), ws.operation("test", "stage"):
    alley = features.register(ws, HOME, "the alley mouth", "tunnel", "A gap between two tall houses.", "known", "authored")
    lasting.leave(ws, ws.acting, on=alley.ref, at="across it", what="A thin tripline is stretched across the alley mouth at the shin.")
assert lasting.on(ws.store, alley.ref, HOME)


def still(r) -> bool:
    want = act.A["leaves"]["telling"].get("still_here", "")
    return bool(want) and any(want.format(place=NAME) in str(t) for t in r["told"])


def door_a(who):
    r = line("I walk through the alley mouth.", walk("walk through the alley mouth"))
    check(f"{who}: a walk within the place is answered by the parser", SILENT not in r["page"] and len(r["asked"]) == 1, r)
    check(f"{who}: ...its ruling is not shown what stands on the part, or not the walk's own words", r["asked"] and "tripline" in r["asked"][0]
          and "walk through the alley mouth" in r["asked"][0], r["asked"])
    check(f"{who}: ...the narrator is not told they are still here", still(r), r["told"])
    check(f"{who}: ...the character is moved, or refused", r["at"] == HOME and not r["refused"], r)
    check(f"{who}: ...the ruling is asked inside the operation's transaction", [k for t, k in r["log"] if t == "ActRuling"] == [None], r["log"])
    return r


# ---------------------------------------------------------------- A. a walk that goes nowhere
r = door_a("the host")
other = line("I hum by the well.", {"kind": "other", "summary": "hum by the well"})
check("a walk here is charged another time than the same act read as 'other'", r["minutes"] == other["minutes"] >= TIME_COST["other"], (r["minutes"], other["minutes"]))
check("an act that was no walk is told as one", not still(other), other["told"])
r = line("I walk past the well.", walk("walk past the well", NAME))
check("a walk here said by the place's name is answered by the parser", SILENT not in r["page"] and len(r["asked"]) == 1 and still(r), r)
r = line("I slip round the well.", walk("slip round the well"), walk("slip round the well", NAME))
check("one deed read twice is ruled twice", len(r["asked"]) == 1, r["asked"])
for text, first, second in (("I walk over to the temple.", "riverhaven_temple", ws.world.places["riverhaven_temple"].name), ("I go in at the inn.", "riverhaven_inn", ws.world.places["riverhaven_inn"].name)):
    r = line(text, walk(text[2:-1], first), walk(text[2:-1], second))
    check(f"a walk read twice, by id and by name, is ruled on where it arrived ({first})", r["at"] == first and not r["asked"] and not still(r), r)
r = line("I walk past the well and back along the wall.", walk("walk past the well"), walk("walk back along the wall", NAME))
check("two walks here are ruled as one (each is its own act)", len(r["asked"]) == 2, r["asked"])
with patch.object(checks, "roll", lambda *a, **k: ("failure", 0)):
    r = line("I leap the alley's gap.", walk("leap the alley's gap"), ruling=COST)
check("a walk here that fails is told as gone", len(r["asked"]) == 1 and still(r) and r["at"] == HOME, r["told"])
r = line("I walk through the wall.", walk("walk through the wall"), ruling=NO)
check("a walk here refused by its ruling is refused twice, or not told", len(r["asked"]) == 1 and len(r["refused"]) == 1 and SILENT not in r["page"], r)
r = line("I don't walk through the alley mouth.", walk("walk through the alley mouth"))
check("a walk the line withholds is ruled on", not r["asked"], r)
r = line("I walk through the alley mouth.", walk("walk through the alley mouth"), on=False)
check("key off: a walk here no longer closes as before", SILENT in r["page"] and not r["asked"] and r["minutes"] == 0, r)
home()
ASKED.clear()
with patch.dict(lasting.L, {"enabled": True}):
    ws.play(f"#go {HOME}")
check("a pane's walk to where they stand is ruled on", not ASKED, ASKED)
real = act.A["leaves"]["telling"]
for broken in ({k: v for k, v in real.items() if k != "still_here"}, {**real, "still_here": "They are still here."}, {**real, "still_here": "Here \u2014 {place}."}):
    with patch.dict(act.A["leaves"], {"telling": broken}):
        check("the still here line may be missing, nameless or dashed in the data", any("telling" in p for p in act.problems()), broken)
check("the act's data is refused as it ships", act.problems() == [], act.problems())

# ---------------------------------------------------------------- B. a second character
home()
me = ws.player
guest = simlib.copy_for_guest(me, "brin1010")
ws.store.save_player(guest, guest.character.id)
ws.player = guest
try:
    with ws.store.character_rows(guest.character.id) as present:
        assert present
        door_a("the second character")
finally:
    ws.player = me
    ws.store.save_player(me)
check("the first character is moved by the second's walks", ws.player_of(ws.acting).location == HOME, ws.player_of(ws.acting).location)

check("an act_ruling was asked inside an operation's transaction", "act_ruling" not in operation.legacy(), operation.legacy())
g.close()
held()
check("something of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
