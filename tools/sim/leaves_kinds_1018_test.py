"""(f1018) The act's ruling says which of three kinds a line is (engine/act.py DOES, DOES_ASKS, ASKS): a deed, a deed asked about, or only
a question or a thing supposed. The engine does the first two alike and answers the third. Each check is named by the fault it catches,
through the real turn, and again on a second character's line.
Run: python tools/sim/leaves_kinds_1018_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from engine import act

room = Room("leaves_kinds_1018")
ws = room.ws
KINDS = ["does it", "does it and asks how it goes", "only asks or supposes"]
OLD = ["does it now", "only asks or plans"]
fact = lambda words: next((f for f in room.facts() if words in f.data["what"]), None)
kept = lambda who: len(room.store.load_act_rulings().get(who or ws.acting) or [])

with KEY():
    for who, mark in (("", "A"), (SECOND, "B")):
        by = who or "the first"
        # a deed, and the same deed with a question behind it
        told = []
        for kind, line in ((KINDS[0], "I wedge my dagger under the doors."), (KINDS[1], "I wedge my dagger under the doors, does it hold?")):
            WEDGE = f"The dagger is wedged under the doors by {by}."
            t = room.say(line, ruling(doing=kind, leaves=[leave("the double doors", WEDGE, ["dagger"], blocks=True)]), who=who)
            f = fact(WEDGE)
            check(f"'{line}' is only answered", f is not None and f.data["shuts"] and room.where(f"DAGGER{mark}") == ["fact standing"], (f, t.failures, t.told))
            check("...no time passes for it, or it is not kept", t.minutes == 10 and kept(who) > 0, (t.minutes, kept(who)))
            told.append((t.minutes, [r["kind"] for r in t.rows], "it works" in " ".join(t.told), "ONLY ASKS" in " ".join(t.told)))
            t = room.say(f"I pull it out again, {kind}.", ruling(doing=kind, gone=[WEDGE]), who=who)
            check("...or what it undoes stands", fact(WEDGE) is None and room.where(f"DAGGER{mark}") == [f"{'second' if who else 'first'} pack"], (room.facts(), t.failures))
        check("the two kinds of deed are not done alike", told[0] == told[1], told)
        t = room.say("I heave at the beam, does it shift?", ruling("cost", doing=KINDS[1]), who=who, roll="failure")
        check("a deed asked about is not rolled for", "Attempt: failure" in t.shown and "FAILS" in " ".join(t.told), (t.shown, t.told))

        # a thing only supposed
        before, facts = kept(who), len(room.facts())
        t = room.say("What would happen if I burned my dagger and climbed the table?", ruling(doing=KINDS[2], works="It would blacken and the table would creak.",
                     spends=["dagger"], ends_at="the corner table", took="half a day", leaves=[leave("the corner table", "The table is scorched.")]), who=who)
        check("a thing only supposed is done", len(room.facts()) == facts and room.where(f"DAGGER{mark}") == [f"{'second' if who else 'first'} pack"] and t.rows == []
              and room.scenes[who].player_of(who or ws.acting).spot != room.table.ref, (room.facts(), t.rows))
        check("...takes time, is rolled for, is kept, or goes unanswered", t.minutes == 0 and kept(who) == before and "THE PLAYER ONLY ASKS" in " ".join(t.told)
              and "would creak" in " ".join(t.told), (t.minutes, kept(who), t.told))
        t = room.say("Could I walk up the wall?", ruling("no", doing=KINDS[2], answer="The plaster would not hold a cat."), who=who)
        check("a question answered no is not told as the refusal it is, or is not kept", "does not happen" in " ".join(t.told) and "hold a cat" in " ".join(t.told)
              and any(r["kind"] == "refused" for r in t.rows) and t.minutes == 0 and kept(who) == before + 1, (t.told, t.rows, kept(who)))
        t = room.say("Could I walk up the wall?", None, who=who)
        check("...and is asked again", t.asked == [], len(t.asked))

        # the words there were before
        for old in OLD:
            t = room.say(f"I tap the table, {old}.", ruling(doing=old), who=who)
            check(f"the old word '{old}' passes", len(t.asked) > 1 and any(a.retry for a in t.asked) and not any("it works" in x or "ONLY ASKS" in x for x in t.told),
                  (len(t.asked), t.told))
            data = room.store.load_act_pending()
            data.pop(who or ws.acting, None)
            room.inside(lambda w: w.store.save_act_pending(data), who)                    # it waited for a ruling: let go
        TAP = "I drum on the table top."
        room.inside(lambda w: w.advance((14 * 60 - w.minutes) % 1440), who)
        room.say("I look about me.", ruling(), who=who)
        room.say(TAP, ruling("cost", fail="noticed"), who=who, roll="failure")

        def older(w):
            rows = w.store.load_act_rulings()
            for row in rows[w.acting]:
                row["key"] = row["key"].rsplit("|", 1)[0] + "|p3.1"
            w.store.save_act_rulings(rows)
        check("the same line in the same scene is asked again", room.say(TAP, ruling("cost", fail="noticed"), who=who, roll="failure").asked == [])
        room.inside(older, who)
        check("a ruling kept under the old words is handed back", len(room.say(TAP, ruling("cost", fail="noticed"), who=who, roll="failure").asked) == 1)

        S = room.seen_by(who)
        offered = [v["properties"]["doing"]["enum"] for v in act.shape3(room.scenes[who], S).model_json_schema()["anyOf"]]
        check("the grammar offers other words, or in another order", offered == [KINDS] * 5, offered[0])
        check("...or the contract takes others than the grammar", list(act.context(room.scenes[who], S)["doing"]) == KINDS)

own = act.SYSTEM3[act.SYSTEM3.index("  doing:"):act.SYSTEM3.index("  sense:")]
check("the instructions do not name the three, in their order", [own.find(f'"{k}"') for k in KINDS] == sorted(own.find(f'"{k}"') for k in KINDS) and all(f'"{k}"' in own for k in KINDS)
      and not any(f'"{k}"' in act.SYSTEM3 for k in OLD), own)
check("the act's data does not hold together", act.problems() == [], act.problems())
finish()
