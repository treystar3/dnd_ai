"""(f1002) A line that only asks what would happen is answered and not done (engine/act.py decide3); one whose answer is no is refused
(f1008). Each check is named by the fault it catches, on a question of each character's, through the real turn.
Run: python tools/sim/leaves_asks_1002_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from engine import domain_events

room = Room("leaves_asks_1002")
ASKS = "only asks or plans"
BAR = leave("the double doors", "An ash quarterstaff is slid through both handles.", ["ash quarterstaff"], blocks=True)
CASES = [("", "Could I bar the doors with my staff?", ruling(doing=ASKS, works="You would need only to slide the staff through both handles.", leaves=[BAR]), "A"),
         (SECOND, "What would happen if I barred the doors with my staff?", ruling("cost", doing=ASKS, works="You would need only to slide the staff through.", leaves=[BAR]), "B")]
with KEY():
    room.say("I hum a tune.", ruling())
    rulings = lambda: {who: len(rows) for who, rows in room.store.load_act_rulings().items()}
    for who, line, answer, mark in CASES:
        before, deeds = rulings(), sum(e.kind == "acted" for e in domain_events.RECENT)
        t = room.say(line, answer, who=who)
        check(f"'{line}' is done: something is left, or a thing leaves the hand", room.facts() == [] and room.where(f"STAFF{mark}")
              == ["second worn" if who else "first worn"], (room.facts(), room.where(f"STAFF{mark}")))
        check("...time passes, a die is rolled or a row is written for it", t.minutes == 0 and not any("Attempt" in x for x in t.shown)
              and t.rows == [] and sum(e.kind == "acted" for e in domain_events.RECENT) == deeds, (t.minutes, t.shown, t.rows))
        check("...it is not answered", len(t.told) == 1 and "THE PLAYER ONLY ASKS OR CONSIDERS: nothing is done and nothing changes." in t.told[0]
              and "You would need only" in t.told[0], (t.told, t.failures))
        check("...or it is kept, so doing it later is taken for asking", rulings() == before, rulings())
    # (f1008) a real question whose answer is no is that answer, in the world's voice: told and kept as a refusal, and free as a question
    before = rulings()
    t = room.say("Could I fly out through the chimney?", ruling("no", doing=ASKS, answer="You would need wings, and you have none."))
    check("a question whose answer is no is passed over as only asked", "does not happen" in t.told[0] and "You would need wings" in t.told[0]
          and any(r["kind"] == "refused" for r in t.rows) and room.facts() == [], (t.told, t.rows))
    check("...or takes time, or is not kept", t.minutes == 0 and sum(rulings().values()) == sum(before.values()) + 1, (t.minutes, rulings()))
    # what the character can do is the engine's to say (f618), whatever the ruling called the line
    from engine import ruling as R
    t = room.say("I fly up to the rafters.", ruling(requires=["flight"], works="You rise to the rafters and perch there."))
    check("a yes that rests on a power the character lacks is granted", room.facts() == [] and any(r.get("kind") == "refused" for r in t.rows)
          and R.C["flight"]["lacking"] in " ".join(t.shown + t.told + [str(r.get("say")) for r in t.rows]), (t.shown, t.told, t.rows))
    t = room.say("I breathe underwater and swim down.", ruling("no", doing=ASKS, requires=["water_breathing"], answer="You cannot breathe water."), who=SECOND)
    check("a no the engine's own reading overturns stays undone because the ruling called the line a question",
          not any("ONLY ASKS" in x for x in t.told) and any("Attempt" in x for x in t.shown), (t.shown, t.told, t.rows))
finish()
