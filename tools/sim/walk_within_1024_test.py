"""(f1024) A walk to somewhere within the place that is no known part of it is ruled on (scenes/plan_repairs.py move_elsewhere). "I go into
the back room" became a look, and the narrator, told of a look, walked them into a room nobody had made. Under the key the act's ruling
answers: there is no such room, or the place makes one. Each check is named by the fault it catches, through the real turn, and again on a
second character's line.
Run: python tools/sim/walk_within_1024_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from unittest.mock import patch

from leaves_stage_1002 import KEY, SECOND, Room, check, finish, ruling
from engine import act, features, intent_audit

room = Room("walk_within_1024")
ws = room.ws
me = lambda who: room.scenes[who].player_of(room.scenes[who].acting)
hearth, op = room.inside(lambda w: features.register(w, room.place, "the hearth", "ledge", "A wide stone hearth.", "known", "staged", extra={"holds": "none"}))
assert op.state == "committed", op.failure
walks = lambda t: [r["ref"] for r in t.rows if r["kind"] == "moved"]
parts = lambda: {e.name for e in features.here(room.store, room.place)}
plan = lambda who: [s.kind for s in room.scenes[who].plan_now]


def go(who, text, answer=None, dest="upstairs", **k):
    room.inside(lambda w: setattr(w.player_of(w.acting), "spot", room.doors.ref), who)
    return room.say(text, answer, who=who, kind="move", destination=dest, **k)


with KEY():
    for who, other, name in (("", SECOND, "the back room"), (SECOND, "", "the linen loft")):
        room.inside(lambda w: w.advance(90), who)                          # a place grows so many parts an hour, the staged ones among them
        before = parts()
        t = go(who, f"I go into {name}.", ruling("no", answer="There is only a wall there, and a row of casks."))
        check(f"a walk to {name}, which is no part of the place, is never ruled on", len(t.asked) == 1 and plan(who) == ["other"], (len(t.asked), plan(who)))
        check("...or the ruling's no is not told as the refusal it is", "does not happen" in " ".join(t.told) and "row of casks" in " ".join(t.told)
              and any(r["kind"] == "refused" for r in t.rows) and parts() == before and me(who).spot == room.doors.ref, (t.told, t.rows))
        check("...or the ruling is not asked of the walk's own words", f"I go into {name}." in t.asked[0].request, t.asked[0].request[-300:])
        t = go(who, f"I step through into {name} at last.", ruling(needs=[{"kind": "feature", "name": name, "what": "A narrow store behind the bar.", "where": "behind the bar"}],
               works="You step through into the store behind the bar."))
        check("a room the ruling needs is not made", name in parts() and "A narrow store" in " ".join(t.told), (parts(), t.told, t.failures))
        made = next((e.ref for e in features.here(room.store, room.place) if e.name == name), "")
        t = go(who, f"I go into {name} again.", ruling(), dest=name)
        check("...or is ruled on again once it is there", t.asked == [] and me(who).spot == made != "", (plan(who), me(who).spot, t.shown))
        t = go(who, f"I walk over to the hearth, {'then' if who else 'now'}.", ruling(), dest="the hearth")
        check("a walk to a part of the place is no longer the walk it is", t.asked == [] and plan(who) == ["move"] and me(who).spot == hearth.ref and walks(t) == [hearth.ref],
              (len(t.asked), plan(who), me(who).spot, t.shown))
        t = go(who, "I walk over to the fire in the room.", ruling(), dest=hearth.ref)
        check("...or one named by its own code", t.asked == [] and me(who).spot == hearth.ref, (len(t.asked), plan(who), me(who).spot, t.shown))
        t = go(who, "I walk up to the innkeeper at the bar.", ruling(), dest="the innkeeper")
        check("a walk to someone in the room is ruled on", t.asked == [], (plan(who), t.shown))

    # a bare "room" names no part, and a room they have rented here is the look's to show, as ever
    back = next(e.ref for e in features.here(room.store, room.place) if e.name == "the back room")
    for who in ("", SECOND):
        t = go(who, "I walk across the room.", ruling(works="You cross the room."), dest="the room")
        check("'the room' is taken for a part whose name only holds the word", me(who).spot != back and len(t.asked) == 1, (me(who).spot, len(t.asked)))
        scene = room.scenes[who]
        with patch.object(type(scene), "has_room", lambda self: True):
            t = go(who, "I go up to my room.", ruling("no", answer="There is no such room."))
            check("a walk to a room they have here is ruled on, and can be told there is none", t.asked == [] and plan(who) == ["look"], (len(t.asked), plan(who)))
            t = go(who, "I walk over to the hearth by my room.", ruling(), dest="the hearth")
            check("...or, with a room here, a walk to a known part is a look and never made", t.asked == [] and plan(who) == ["move"] and me(who).spot == hearth.ref,
                  (len(t.asked), plan(who), me(who).spot))

one = lambda *kinds: [{"kind": k} for k in kinds]
check("the audit takes a walk ruled on for a deed lost to a look", not intent_audit.fell_to_look(one("move"), one("other"), one("other"), one("move")))

for who in ("", SECOND):
    room.stub.act_ruling = {"sense": "yes", "why": "anyone can", "works": "You go in."}
    for text, dest in (("I go up to the attic room.", "upstairs"), ("I walk over to the hearth.", "the hearth")):
        t = go(who, text, None, dest=dest)
        check(f"with the key off '{text}' is no longer looked at", t.asked == [] and plan(who) == ["look"] and me(who).spot == room.doors.ref, (len(t.asked), plan(who), t.shown))
finish()
