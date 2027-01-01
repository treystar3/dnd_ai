"""(f1178) Doc 72 stage 4a, rows 8 and 10: a thing set down is kept at the part of the place where its holder stands.
Held here:
- a pile dropped, what a full pack leaves over, a find on the road and a thing set down from the hand each lie at that character's part,
  before and after a reload; picked up, a thing lies nowhere;
- the storyteller, the people there and the rulings on unusual acts are told where; a part that is gone, unseen or of another place is not
  named, and neither is one a save never held;
- the reader of the player's line is sent what it was always sent (told where piles lie, it miscounts them);
- a thing that gives cover gives it where it was set down.
Run: python tools/sim/where_it_lies_1178_test.py"""
import sys
from contextlib import closing
sys.path[:0] = [".", "tools/sim"]
import simlib

stub = simlib.Stub("warrior", 1178)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False
from engine import battlefield_builder, features, inventory as inv, objects, targets
from llm.contracts import ActionIntent
from scenes import world_prompts as wp
from ui import console

PLACE = "willowmead"
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def good(uid, name, n=1):
    return inv.make_good(name, n).model_copy(update={"uid": uid})


def stand(ws, part, pack=()):
    me = ws.player_of(ws.acting)
    me.spot, me.character.inventory = part, list(pack)
    ws.store.save_player(me, ws.acting)


def rows(ws):
    return {g["item"]["uid"]: g.get("part", "") for g in ws.store.load_place(PLACE).ground}


def asked(name, call):
    """What the prompt builder `name` is handed while `call` runs: the strings in its arguments."""
    real, seen = getattr(wp, name), []
    def spy(*a, **k):
        seen.append([x for v in (*a, *k.values()) if isinstance(v, list) for x in v if isinstance(x, str)])
        return real(*a, **k)
    setattr(wp, name, spy)
    try:
        call()
    finally:
        setattr(wp, name, real)
    return seen[-1] if seen else []


with closing(simlib.campaign("where_it_lies_1178", seed=7, minutes=600, location=PLACE)) as g:
    ws = g.scene
    simlib.notes_seen(ws)
    with ws.operation("test", "three parts"):
        doors, barrel, cellar = (features.register(ws, PLACE, n, "room", "", "known", "authored").ref for n in ("the doors", "the rain barrel", "the wine cellar"))
        objects.make(ws.store, PLACE, "brass lamp", minute=ws.minutes)

    # ---- what is set down lies where its holder stands
    stand(ws, doors, [good("light", "torch", 3)])
    stub.plan = [dict(kind="drop", item="torch", count=3)]
    ws.turn("I drop the torches.")
    check("a pile dropped at the doors lies at the doors", rows(ws) == {"light": doors}, rows(ws))
    stand(ws, barrel)
    ws.pack_slots = lambda: 0
    with simlib.acts(ws):
        ws.to_pack(good("over", "rope", 2))
    del ws.pack_slots
    check("what a full pack leaves over lies where its holder stands", rows(ws).get("over") == barrel, rows(ws))
    stub.plan = [dict(kind="pick_up", item="brass lamp")]
    ws.turn("I pick up the brass lamp.")
    lamp, = objects.carried(ws.store, ws.acting)
    check("(a thing in hand lies nowhere)", not lamp.data.get("part"), lamp.data)
    stub.plan = [dict(kind="drop", item="brass lamp")]
    ws.turn("I set down the brass lamp.")
    stub.plan = None
    lies = lambda ws: ws.store.load_entity(lamp.ref).data.get("part")
    check("a thing set down from the hand lies there too", lies(ws) == barrel, lies(ws))
    stand(ws, "")
    with simlib.acts(ws):
        ws.to_pack(good("plain", "silverleaf"))
        ws.on_drop(ActionIntent(kind="drop", item="silverleaf"), "I drop the silverleaf.")
    check("with no known part underfoot nothing is said of one", "" in rows(ws).values() and rows(ws)["light"] == doors, rows(ws))
    ws = g.reopen(opening=False)
    simlib.notes_seen(ws)
    check("all of it is so after a reload", sorted(rows(ws).values()) == sorted([doors, barrel, ""]) and lies(ws) == barrel, (rows(ws), lies(ws)))

    stand(ws, cellar)
    with simlib.acts(ws):
        ws.stop_waits({}, "find", "", good("find", "lamp_oil"))
    check("a find on the way lies where its finder stands", rows(ws).pop("find", None) == cellar, rows(ws))
    state = ws.store.load_place(PLACE)
    inv.take_from_ground(state, "find", 1)
    ws.store.save_place(state)
    stand(ws, "")

    # ---- who is told (row 8)
    WHERE, PLAIN = ["torch x3 (at the doors)", "rope x2 (at the rain barrel)", "silverleaf"], ["torch x3", "rope x2", "silverleaf"]
    LAMP = "the brass lamp (at the rain barrel)"
    got = asked("narration_request", lambda: ws.place_passage_request("The player looks around.", "I look around.", []))
    check("the storyteller is told where each thing lies", {*WHERE, LAMP} <= set(got), got)
    check("...and so are the people there", ws.on_the_ground(ws.acting) == [*WHERE, LAMP], ws.on_the_ground(ws.acting))
    target = lambda: next(t for t in targets.targets_for(ws, ws.acting).rows if t.ref == lamp.ref)
    was = target()
    check("...and the rulings on unusual acts", "at the rain barrel" in was.line, was)
    stub.plan = [dict(kind="look")]
    sent = asked("interpret_request", lambda: ws.turn("I look around."))
    check("the reader of the line is sent what it always was: the things, and not where", {*PLAIN, "the brass lamp"} <= set(sent) and not [x for x in sent if "(at " in x], sent)

    # ---- a part that is no longer there, not yet found, or of another place
    part = ws.store.load_entity(barrel)
    for state in ("gone", "unseen"):
        part.state = state
        ws.store.save_entity(part)
        check(f"a part that is {state} is not named", ws.on_the_ground(ws.acting) == [WHERE[0], *PLAIN[1:], "the brass lamp"], ws.on_the_ground(ws.acting))
    check("...and a ruling on the thing is asked anew only when the thing has moved", target().state == was.state, (was, target()))
    part.state = "known"
    ws.store.save_entity(part)
    with ws.operation("test", "the lamp is moved"):
        objects.take(ws.store, lamp := ws.store.load_entity(lamp.ref), ws.acting, ws.minutes)
        objects.drop(ws.store, lamp, PLACE, ws.minutes, doors)
    check("...as it has here", target().state != was.state and "at the doors" in target().line, target())
    check("a part of another place is no part of this one", not features.name_in(ws.store, "parth", doors) and not features.name_in(ws.store, PLACE, ""))

    # ---- a second character sets a thing down where they stand, not where the first one does
    other = simlib.copy_for_guest(ws.player_of(ws.acting), "rowan")
    other.character.inventory, other.spot = [good("theirs", "healing_draught")], cellar
    g.store.save_player(other, "rowan")
    stand(ws, doors)
    guest = g.session.scene(g.catalog, g.store.load_player("rowan"), out=console.channel())
    guest.narrate = lambda *a, **k: None
    with simlib.acts(guest):
        guest.on_drop(ActionIntent(kind="drop", item="healing draught"), "I drop the healing draught.")
    check("a second character's thing lies where they stand", rows(guest).get("theirs") == cellar and "healing draught (at the wine cellar)" in guest.on_the_ground("rowan"), rows(guest))

# ---- row 10: cover where it was set down
with closing(simlib.campaign("where_it_lies_1178_cover", seed=7, minutes=600, location=PLACE)) as g:
    ws = g.scene
    with ws.operation("test", "a shield of planks"):
        here, there = (features.register(ws, PLACE, n, "ruin", "", "known", "authored", extra={"holds": "none"}).ref for n in ("the broken lane", "the quiet corner"))
        planks = objects.make(ws.store, PLACE, "tall plank screen", minute=ws.minutes)
        planks.data["tags"] = ["cover"]
        ws.store.save_entity(planks)
        objects.take(ws.store, planks, ws.acting, ws.minutes)

    def cover(part):
        stand(ws, part)
        field = battlefield_builder.for_scene(ws)
        return field.zones[field.player_start or field.start].has("cover")

    stand(ws, here)
    with simlib.acts(ws):
        ws.on_drop(ActionIntent(kind="drop", item="plank screen"), "I set down the plank screen.")
    check("a thing to hide behind gives cover where it was set down, and nowhere else", (cover(here), cover(there)) == (True, False),
          (ws.store.load_entity(planks.ref), cover(here), cover(there)))

if bad:
    print("FAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)
print("all ok", file=sys.__stdout__)
