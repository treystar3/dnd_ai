"""(f1003) A standing fact that shuts a part shuts it for every reader of a shut way (engine/features.py obstruction; engine/lasting.py).
A staff slid through door handles was a sentence nobody's feet obeyed. Each check is named by the fault it catches; the second case is a
second character standing beside the first, and a second part (the wine cellar) beside the doors.
Run: python tools/sim/leaves_shut_1003_test.py"""
import ast
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish, leave, ruling

from engine import crossings, deed_marks, features, holding, lasting, operation, registered_opening, world_improv
from scenes import material_declaration

BARRED = "An ash quarterstaff is slid through the ring handles of the double doors."
SHUT = "The way to the double doors is shut. " + BARRED
CORD = "A cord is strung low across the wine cellar, tied off out of sight."
CORD_SHUT = "The way to the wine cellar is shut. " + CORD


def staff(ws, uid):
    return [r for r in holding.reach(ws, ws.acting, ("worn", "pack")) if r.id == uid]


def bar(room, who="", uid="STAFFA", on=None, what=BARRED, **more):
    return room.inside(lambda w: lasting.leave(w, w.acting, on=(on or room.doors).ref, at="", what=what, things=staff(w, uid) if uid else (),
                                               shuts=True, **more), who)[0]


def walk(room, to, who=""):
    r = room.say(f"I go to {to.name}.", who=who, kind="move", destination=to.ref)
    r.shown = [t for t in r.shown if not t.startswith("[scene ")]          # the stand-in counts its passages
    return r


def spot(room, who=""):
    return room.scenes[who].player_of(room.scenes[who].acting).spot


def bare(rows):
    """A line's rows without the ids an operation draws."""
    return [{k: v for k, v in r.items() if k not in ("op", "id")} for r in rows]


room = Room("leaves_shut_1003")
ws, me = room.ws, room.ws.acting
room.cellar, _ = room.inside(lambda w: features.register(w, PLACE, "the wine cellar", "tunnel", "A low vault of casks.", "known", "staged", extra={"holds": "none"}))

# ---------- nothing standing, and a fact that shuts nothing: the walk is what it was
walk(room, room.doors)
walk(room, room.cellar)                       # the first walk to a part is told as a first
plain = walk(room, room.doors)
check("with no fact standing the way is refused", spot(room) == room.doors.ref and any(r["kind"] == "moved" for r in plain.rows), plain)
walk(room, room.cellar)
room.inside(lambda w: lasting.leave(w, me, on=room.doors.ref, at="", what="Two initials are cut into the left door."))
noted = walk(room, room.doors)
check("a fact that shuts nothing changes the walk's rows, lines or time", (bare(noted.rows), noted.shown, noted.minutes) == (bare(plain.rows), plain.shown, plain.minutes),
      (plain, noted))
walk(room, room.cellar)

walk(room, room.cellar, SECOND)

# ---------- shut by a fact
fact = bar(room)
r = walk(room, room.doors)
check("a way shut by a fact is walked through", spot(room) == room.cellar.ref and not any(x["kind"] == "moved" for x in r.rows), (spot(room), r.rows))
check("the refusal does not say what holds the way shut", SHUT in r.shown and [x["say"] for x in r.rows if x["kind"] == "closed"] == [SHUT], (r.shown, r.rows))
check("being refused costs time", r.minutes == 0, r.minutes)
other = walk(room, room.doors, SECOND)
check("the way is shut to the one who shut it alone", spot(room, SECOND) != room.doors.ref and SHUT in other.shown, (spot(room, SECOND), other.shown))
room.reopen()
ws = room.ws
r = walk(room, room.doors)
check("after a load the way stands open", SHUT in r.shown and spot(room) == room.cellar.ref, r.shown)

# ---------- the part's own state is asked first, and stays when the fact goes
room.inside(lambda w: features.change(w, w.store.load_entity(room.doors.ref), "barred"))
r = walk(room, room.doors)
own = features.obstruction(ws.store.load_entity(room.doors.ref), ws.minutes)[1]
check("the part's own barred state lost its own line", own in r.shown and SHUT not in r.shown, (own, r.shown))
room.inside(lambda w: features.change(w, w.store.load_entity(room.doors.ref), "opened"))

# ---------- the thing taken back opens the way, in that same line, for whoever takes it
took = room.say("I pull the ash quarterstaff free and go to the double doors.", kind="pick_up", item="ash quarterstaff")
check("the fact's thing taken back leaves its fact standing", lasting.standing(room.store, fact.ref) is None and room.where("STAFFA") == ["first pack"],
      (room.where("STAFFA"), took.shown))
walk(room, room.doors)
check("...or leaves the way shut", spot(room) == room.doors.ref, spot(room))
walk(room, room.cellar)
fact = bar(room, uid="STAFFA")
room.stub.plan = [dict(kind="pick_up", item="ash quarterstaff", summary="pull the ash quarterstaff free"),
                  dict(kind="move", destination=room.doors.ref, summary="go to the double doors")]
room.ws.turn("I pull the ash quarterstaff free, then I go to the double doors.")
check("...or it is still shut to the rest of that same line", spot(room) == room.doors.ref and lasting.standing(room.store, fact.ref) is None, room.shown)
walk(room, room.cellar)
fact = bar(room, uid="STAFFA")
taken = room.say("I take the ash quarterstaff out of the handles.", who=SECOND, kind="pick_up", item="ash quarterstaff")
check("a second character cannot end what stops them", lasting.standing(room.store, fact.ref) is None and "second pack" in room.where("STAFFA"),
      (room.where("STAFFA"), taken.shown))
walk(room, room.doors, SECOND)
check("...and is still stopped", spot(room, SECOND) == room.doors.ref, spot(room, SECOND))
walk(room, room.cellar, SECOND)
walk(room, room.doors)

# ---------- a secret one: nobody is told of it until it stops them
hid = bar(room, uid="", on=room.cellar, what=CORD, secret=True)
second = room.scenes[SECOND]
room.store.save_player(second.player_of(SECOND), SECOND)
with_viewer = features.obstruction(room.cellar, ws.minutes, room.store, SECOND)
check("one who does not know of a hidden thing is told of it, or that the way is shut", with_viewer == (True, "")
      and not any(CORD in x or "shut" in x for x in features.lines(second)), (with_viewer, features.lines(second)))
check("...and the one who does is not told", any(CORD in x for x in features.lines(ws)), features.lines(ws))
walk(room, room.doors, SECOND)


def knows():
    return lasting.standing(room.store, hid.ref).data["known"]


def tells(rows, words):
    """The rows that carry these words and do not say whose eyes they are for."""
    return [x for x in rows if words in str({k: v for k, v in x.items() if k != "visible_to"}) and "visible_to" not in x]


looked, op = room.inside(lambda w: w.inspect_focused(SimpleNamespace(subject_ref=room.cellar.ref, action="inspect"), SimpleNamespace(seek=""), "I look at it."), SECOND)
check("a look from elsewhere tells a secret, or teaches it (inspect_focused)", looked is False and knows() == [me]
      and not any(CORD in t for _, t in room.shown) and CORD not in str(op.rows), (knows(), room.shown[-2:], op.rows))
book = room.store.load_entity(room.cellar.ref)
book.data.update(confidence_source="", private_account="The keeper owes nine silver.")
_, op = room.inside(lambda w: w.inspect_record(book, "reads_now"), SECOND)
check("...or a record read from elsewhere (inspect_record)", knows() == [me] and not any(CORD in t for _, t in room.shown) and CORD not in str(op.rows)
      and not book.data.get("readings"), (knows(), room.shown[-2:], op.rows))
access, _ = room.inside(lambda w: deed_marks.route_access(w, SECOND, w.store.load_entity(room.cellar.ref)), SECOND)
check("...or an arrow's way checked from elsewhere (deed_marks)", knows() == [me] and CORD not in str(access), (knows(), access))
access, _ = room.inside(lambda w: deed_marks.route_access(w, me, w.store.load_entity(room.cellar.ref)))
check("the arrow's way hides a secret from the one who knows it, or keeps it unmarked", CORD in access["reason"] and access.get("visible_to") == [f"character:{me}"], access)
_, op = room.inside(lambda w: w.inspect_focused(SimpleNamespace(subject_ref=room.cellar.ref, action="inspect"), SimpleNamespace(seek=""), "I look at it."))
check("a refused look writes a secret where everyone reads", any(CORD in str(x) for x in op.rows) and not tells(op.rows, CORD), op.rows)

r = walk(room, room.cellar, SECOND)
known = lasting.standing(room.store, hid.ref).data["known"]
check("whoever is stopped by a secret does not learn of it", CORD_SHUT in r.shown and known == [me, SECOND], (r.shown, known))
closed = [x for x in r.rows if x["kind"] == "closed"]
check("the row that tells a secret is open to everyone", len(closed) == 1 and sorted(closed[0].get("visible_to", [])) == sorted([f"character:{me}", f"character:{SECOND}"]), closed)
again = walk(room, room.cellar, SECOND)
check("it is learned twice", lasting.standing(room.store, hid.ref).data["known"] == [me, SECOND], again.rows)

# ---------- a step that fails takes back what was learned in it
unknown = bar(room, uid="", on=room.doors, what="A wedge is driven under the double doors.", secret=True)
got = {}
def fails(w):
    got["way"] = features.try_way(w, SECOND, w.store.load_entity(room.doors.ref))
    raise ZeroDivisionError("the step fails")
try:
    room.inside(fails, SECOND)
except ZeroDivisionError:
    pass
check("a step that failed leaves its lesson behind", not got["way"][0] and lasting.standing(room.store, unknown.ref).data["known"] == [me], got)
room.inside(lambda w: lasting.end(w, me, lasting.standing(room.store, unknown.ref)))

# ---------- every other reader of a shut way
room.inside(lambda w: lasting.end(w, me, hid))
fact = bar(room, uid="DAGGERA", what="A dagger pins the bar of the double doors.")
doors, ws, second = room.store.load_entity(room.doors.ref), room.ws, room.scenes[SECOND]
WHY = "The way to the double doors is shut. A dagger pins the bar of the double doors."
check("open_now and obstruction differ on a fact", features.open_now(doors, ws.minutes, room.store) == features.obstruction(doors, ws.minutes, room.store) == (False, WHY))
guard = material_declaration.BoundCondition(material_declaration.Condition(words="the way is open", ref=doors.ref, relation="accessible"), me, PLACE)
check("a condition on the way (material_declaration) reads it open", material_declaration.current(ws, guard) is False, guard)
check("an improvised block (world_improv.land) blocks what is shut already", world_improv.land(ws, "bar it", "success", effect="block", subject=doors) == [])
check("a chalk mark's directions (deed_marks) show it open",
      [d["open"] for d in deed_marks._directions(ws, me, SimpleNamespace(data={"links": [doors.ref]}, ref=room.cellar.ref, place=PLACE))] == [False])
access, _ = room.inside(lambda w: deed_marks.route_access(w, me, doors))
check("a chalk arrow's way (deed_marks.route_access) reads it open", (access["open"], access["reason"]) == (False, WHY), access)


def posted(w):
    w.postable_members = lambda me_: {"ally_x": "Bren"}
    return w.party_post("Bren, hold the double doors.")


walk(room, room.cellar)
check("a companion is posted past it (party_post)", room.inside(posted)[0] and WHY in [t for _, t in room.shown]
      and not ws.player_of(me).field.get("posts"), room.shown)
del ws.postable_members

clue = {"holds": "clue", "clue": "Tally marks are cut under the bar.", "holds_since": 0}
nook, _ = room.inside(lambda w: features.register(w, PLACE, "the coal nook", "ledge", "A nook black with coal.", "known", "staged", extra=clue))
walk(room, nook)
sooty = bar(room, uid="", on=nook, what="A plank is wedged across the coal nook.")
nook = room.store.load_entity(nook.ref)
nook.data["observations"] = {}
room.inside(lambda w: w.store.save_entity(nook))
NOOK = "The way to the coal nook is shut. A plank is wedged across the coal nook."
said, _ = room.inside(lambda w: w.search_part(SimpleNamespace(seek="", kind="search"), "I search the coal nook."))
check("what a shut part holds is read past the bar (search_part)", said and not any("Tally" in t for _, t in room.shown) and any(NOOK in t for _, t in room.shown), room.shown[-3:])
looked, _ = room.inside(lambda w: w.inspect_focused(SimpleNamespace(subject_ref=nook.ref, action="inspect"), SimpleNamespace(seek=""), "I look at it."))
check("...or by a close look (inspect_focused)", looked is False and any(NOOK in t for _, t in room.shown[-1:]), room.shown[-2:])
walk(room, room.cellar)


opening = registered_opening.Opening(nook.ref, True, me, "I open it.", 0)
nook.data["operable"] = {"position": "closed", "motion": "swing"}
room.inside(lambda w: w.store.save_entity(nook))
with patch.object(registered_opening, "reachable", return_value=True):
    (_, why, _), _ = room.inside(lambda w: registered_opening.check(w, me, opening))
check("a shut panel is opened past the bar (registered_opening)", why == NOOK, why)


def swing(w):
    op = operation.current()
    may = registered_opening.Opening(nook.ref, True, me, op.text, op.revision_seen)
    with patch.object(registered_opening, "reachable", return_value=True):
        return features.change(w, w.store.load_entity(nook.ref), "opened", opening=may)


swung, _ = room.inside(swing)
room.inside(lambda w: lasting.end(w, me, sooty))
check("...or by the part's own writer (features.change)", swung == "" and room.inside(swing)[0] != "", swung)
sooty = bar(room, uid="", on=nook, what="A plank is wedged across the coal nook.")
nook.data.pop("operable")
nook.data["depth"] = 3
room.inside(lambda w: w.store.save_entity(nook))
cellar = room.store.load_entity(room.cellar.ref)
cellar.data["links"] = [nook.ref]
room.inside(lambda w: w.store.save_entity(cellar))
with patch.object(features, "grow", return_value=None):
    room.inside(lambda w: w.go_deeper("I go further in."))
check("going further in goes past the bar (go_deeper)", spot(room) == room.cellar.ref and any(NOOK in t for _, t in room.shown), room.shown[-2:])
record = room.store.load_entity(nook.ref)
record.data.update(confidence_source="", private_account="The keeper owes nine silver.")
room.inside(lambda w: w.inspect_record(record, "reads_now"))
check("a private record is read past the bar (inspect_record)", not record.data.get("readings") and any(NOOK in t for _, t in room.shown[-1:]), room.shown[-1:])

# ---------- only what stands on a part shuts a way, and its line claims no more
with KEY():
    room.say("I tie a rope across the taproom to bar it.", ruling(leaves=[leave("here", "A rope is tied across the taproom.", ["rope"], blocks=True)]), who=SECOND)
rope = next(f for f in room.facts() if f.data["what"] == "A rope is tied across the taproom.")
line = next(x for _, ref, x in lasting.lines(room.ws, me, "narrator") if ref == rope.ref)
r = walk(room, room.table, SECOND)
walk(room, room.cellar, SECOND)
check("a fact on the place says it shuts a way no reader shuts, or stops a walk", not rope.data["shuts"] and "shuts the way" not in line
      and spot(room, SECOND) == room.cellar.ref, (line, spot(room, SECOND)))

# ---------- what it costs: every read of facts goes by the place, however many stand in the world
SQL = []


def traced(fn):
    """The reads of facts fn makes, as the store ran them."""
    SQL.clear()
    room.store._db.set_trace_callback(lambda q: SQL.append(q) if q.startswith("SELECT") and "FROM entities" in q and "'fact'" in q else None)
    try:
        fn()
    finally:
        room.store._db.set_trace_callback(None)
    return list(SQL)


def plan(sql):
    return " ".join(r[3] for r in room.store._db.execute("EXPLAIN QUERY PLAN " + sql))


for f in room.facts():
    room.inside(lambda w: lasting._let_go(w.store, me, f, "cleared", w.minutes, line="left", openly=True, sees=False) if not f.data.get("loose") else None)
free = room.store.load_entity(room.doors.ref)
reads = {"a walk's": traced(lambda: room.inside(lambda w: w.walk_to_part(free))),
         "a room with people's": traced(lambda: lasting.here(room.store, PLACE, me, people=["one", "two", "three"])),
         "one character's own": traced(lambda: room.store.find_entities(kind="fact", state="standing", owner=me))}
plans = {k: [plan(q) for q in qs] for k, qs in reads.items()}
check("a walk with nothing standing costs more than one read of facts", len(reads["a walk's"]) == 1, reads["a walk's"])
check("a read of facts goes through every fact of the world", all(plans.values()) and all("entities_place" in p for k in ("a walk's", "a room with people's") for p in plans[k])
      and all("entities_owner" in p for p in plans["one character's own"]), plans)
print("     the plan with people present:", plans["a room with people's"], file=sys.__stdout__)

# ---------- the Chalk Door stays another way in, and no reader is left out unsaid
wall = SimpleNamespace(warded=False, beyond=(PLACE, doors.ref), here=(PLACE, room.cellar.ref))
check("the Chalk Door is shut out by a fact", crossings._blocking(ws, wall) == "")
left_out = []
for path in [*Path("engine").glob("*.py"), *Path("scenes").glob("*.py"), *Path("npc").glob("*.py"), *Path("tools").glob("*.py")]:
    source = path.read_text(encoding="utf-8")
    if not re.search(r"open_now|obstruction", source):
        continue
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and (getattr(node.func, "attr", "") or getattr(node.func, "id", "")) in ("open_now", "obstruction") and len(node.args) < 3:
            left_out.append((path.as_posix(), node.lineno))
check("a reader of a shut way does not ask what stands", [p for p, _ in left_out] == ["engine/crossings.py", "engine/features.py"], left_out)

check("a thing is doubled or lost", room.sound() == [], room.sound())
finish()
