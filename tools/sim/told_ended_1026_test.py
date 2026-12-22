"""(f1026) The narrator is told what ended here lately (engine/lasting.py told). The second character pulled the bar out of the doors, and the
first, who looked at them next, was told them barred: their own old passage said so and nothing said it was over. Each check is named by the
fault it catches, through the real turn, each character once as the one who left it and once as the one who ended it.
Run: python tools/sim/told_ended_1026_test.py"""
import copy
import itertools
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from engine import data_check, lasting

room = Room("told_ended_1026")
ws = room.ws
HEAD = lasting.L["told"].get("ended", "no such line") + ":\n"
RAW = []
MOST, HOURS = lasting.L.get("ended_told", 3), lasting.L.get("ended_told_hours", 24)
fact = lambda words: next((f for f in room.store.find_entities(kind="fact", state="standing") if words in f.data["what"]), None)     # on a person too
end = lambda who, words, **k: room.inside(lambda w: lasting.end(w, w.acting, fact(words), **k), who)


def left(who, what, **k):
    return room.inside(lambda w: lasting.leave(w, w.acting, what=what, **{"at": "", "on": room.table.ref, **k}), who)[0]


def look(who):
    """What the narrator of this character's next look is told is over: its lines, and the whole request."""
    room.say("I look at the doors.", who=who, kind="look")
    asked = next((t for t in room.told if "VISIBLE:" in t), "")
    assert asked, room.told
    rows = [x.strip() for x in itertools.takewhile(lambda x: x.startswith("  "), asked.partition(HEAD)[2].splitlines())]
    RAW[:] = rows                                           # as given, with where each stood
    return [x.partition(" (")[0] for x in rows], asked      # the sentences alone


with KEY():
    for who, other in (("", SECOND), (SECOND, "")):
        by = who or "the first"
        clear, asked = look(who)
        check("with nothing ended here a request is not what it was", clear == [] and HEAD not in asked, clear)
        # ---------- ended by another's act
        BAR = f"An ash quarterstaff is jammed through the door handles by {by}."
        room.say(f"I bar the doors for {by}.", ruling(leaves=[leave("the double doors", BAR, ["ash quarterstaff"], blocks=True)]), who=who)
        standing, asked = look(who)
        check("a thing that stands is told as over", standing == [] and BAR in asked, standing)
        room.say(f"I pull the staff out for {by}.", ruling(gone=[BAR]), who=other)
        assert fact(BAR) is None
        for one in (who, other):
            lines, asked = look(one)
            check(f"{'the one who left it' if one == who else 'the one who ended it'} is told of it as still so", lines == [BAR] and "the double doors" in RAW[0], (RAW, asked[-900:]))
        check("...with whoever reads, rules or speaks told of it too", BAR not in lasting.told(room.scenes[who], who or ws.acting, "reader") + room.seen_by(who).block()
              + lasting.told_person(room.scenes[who], room.scenes[who].present[0], who or ws.acting))
        # ---------- its last thing taken
        UNDER = f"A dagger lies under the bench, put there by {by}."
        room.say(f"I put my dagger there for {by}.", ruling(leaves=[leave("here", UNDER, ["dagger"])]), who=who)
        room.say("I pick up the dagger.", who=who, kind="pick_up", item="dagger")
        check("a thing whose last piece was taken is not told, or not the newest first", look(other)[0] == [UNDER, BAR], (look(other)[0], fact(UNDER)))

        # ---------- what a character never knew, a heap, and what stands again
        HID = f"A purse lies under the third board, hidden by {by}."
        left(who, HID, secret=True)
        end(who, HID)
        check("a secret they never knew is told them as over", HID not in "".join(look(other)[0]), look(other)[0])
        check("...or not the one who kept it", look(who)[0][:1] == [HID], look(who)[0])
        CROSS = f"A chalk cross marks the table for {by}."
        left(who, CROSS)
        end(other, CROSS)
        check("a mark rubbed out is not told", look(who)[0][:1] == [CROSS], look(who)[0])
        left(who, CROSS)
        check("a thing put back is told as over", CROSS not in look(who)[0] and CROSS not in look(other)[0], look(who)[0])
        end(who, CROSS)
        check("...or once for each time it ended", look(who)[0].count(CROSS) == 1, look(who)[0])
        check("the loose things are told as over", not any("in the open" in x or "out of sight" in x for x in look(who)[0]), look(who)[0])

        # ---------- only those who knew it while it stood: one who was away is told nothing, one who came upon it is
        away = room.scenes[other].player_of(room.scenes[other].acting)
        home, away.location = away.location, "trading_square"
        room.store.save_player(away, other) if other else room.store.save_player(away)
        GONE = f"A chair is wedged under the latch by {by}."
        left(who, GONE)
        end(who, GONE)
        away.location = home
        room.store.save_player(away, other) if other else room.store.save_player(away)
        check("one who was elsewhere while it stood and ended is told it is over", GONE not in "".join(look(other)[0]) and look(who)[0][:1] == [GONE], look(other)[0])
        CAME = f"A wet cloak hangs on the peg, hung by {by}."
        left(who, CAME, secret=False)
        room.inside(lambda w: lasting.fade(w, w.acting, room.place), other)        # as every arrival calls it
        end(who, CAME)
        check("one who came upon it while it stood is not told when it ends", look(other)[0][:1] == [CAME], look(other)[0])
        ARM = f"A red scarf is tied on, by {by}."
        keeper = room.scenes[who].present[0]
        room.inside(lambda w: w.advance(1), who)               # newest by the clock: facts that end in one minute have no order among them
        left(who, ARM, at="left arm", **{"on": f"npc:{keeper.id}"})
        end(who, ARM)
        check("a thing that was on a person is told as over with nobody it was on", look(who)[0][:1] == [ARM] and "left arm" in RAW[0], RAW)

        # ---------- a word said is never "no longer so", and what a bound ended is not a deed
        WORD = f"The stranger promised the innkeeper a goose, said to {by}."
        left(who, WORD, source={"said": "they promised to do something", "owes": "they", "line": "I promise a goose."}, **{"on": f"npc:{room.scenes[who].present[0].id}"})
        end(who, WORD)
        check("a word said, once its fact has ended, is told as no longer so", WORD not in "".join(look(who)[0]), look(who)[0])
        OLD = f"A scuff marks the floor by {by}."
        left(who, OLD)
        end(who, OLD, why=lasting.BOUNDS[0])
        check("a fact its age or a count ended is told as a thing that happened", OLD not in "".join(look(who)[0]), look(who)[0])

        # ---------- as many as the data says, for as long
        for i in range(MOST + 2):
            left(who, f"Tally {i} is chalked for {by}.")
            end(who, f"Tally {i} is chalked for {by}.")
        check("more is told than the count, or not the newest", look(other)[0] == [f"Tally {i} is chalked for {by}." for i in range(MOST + 1, 1, -1)], look(other)[0])
        room.inside(lambda w: w.advance(HOURS * 60 - 30), who)
        check("what ended within the hours is gone too soon", len(look(who)[0]) == MOST, look(who)[0])
        room.inside(lambda w: w.advance(60), who)
        after, asked = look(who)
        check("what ended long ago is still told", after == [] and HEAD not in asked, after)
    left("", "A ribbon hangs from the table.")
    end(SECOND, "A ribbon hangs")

for who in ("", SECOND):
    lines, asked = look(who)
    check("with the key off it is told", lines == [] and HEAD not in asked, lines)

for k, v in (("ended_told", 0), ("ended_told", lasting.L["ended_kept"] + 1), ("ended_told_hours", "day")):
    wrong = {**copy.deepcopy(lasting.L), k: v}
    check(f"{k} as {v!r} starts the game", any(k in x for x in lasting.problems(wrong)), lasting.problems(wrong))
wrong = copy.deepcopy(lasting.L)
wrong["told"]["ended"] = ""
check("...or no heading does", any("told.ended" in x for x in lasting.problems(wrong)), lasting.problems(wrong))
check("the data does not hold together", data_check.check() == [], data_check.check()[:5])
finish()
