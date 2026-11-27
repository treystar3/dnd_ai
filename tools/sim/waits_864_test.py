"""(f864) Someone set down is found again in the town they were set down in (docs/design/48 machinery 3, after f852). The class is every
row of kind goes_along (engine/along.py); the case here is a made-up guide, a ferryman by trade, as f852's own test has, and nothing here
knows Maren. Held here:
- set down at an inn inside a town with parts, the guide is taken up when the character comes back to another place of that town: along,
  their record where the character stands, among the people present, at an hour outside their trade's hours; one waiting at a town's
  own place is taken up in a part of it;
- a place within the range in another town than the one the guide waits in takes nobody up, nor a place outside the range, nor a part
  of the guide's own town that is outside the range;
- while waiting, the pulse's move, drift's travellers and the flight in a town's fall leave the guide where they wait, while drift and
  the flight still take others; the pulse's leave still takes them, and the row is parted with them;
- rule 8: a guide waiting for a second character ("vessa") is not taken up when the scene's own character comes back into the town,
  and is when the second does, the two characters standing in different towns.
Run: python tools/sim/waits_864_test.py"""
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
from engine import clock, drift, events, pulse, roads
from npc.models import NPC
from storage import invariants, saves

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NAME = "waits_864"
R = roads.R
KEEP = {k: R[k] for k in ("chance_per_leg", "hostile", "kinds", "max_per_trip")}
TRAV = drift.rules()["travellers"]
KEEP_TRAV = dict(TRAV)
TOLL = dict(events.C["toll"])
FLEE = events.C["flee_share"]
RANGE, HOME, NEXT, AWAY = ["parth", "willowmead"], "parth", "willowmead", "riverhaven"
INN, SQUARE = "tilted_plough", "trading_square"     # two parts of Parth
ROLE = "ferryman"                                    # a trade with hours, and no place lists one: nobody else of it in the save


def fresh():
    g = simlib.campaign(NAME, seed=7, location=HOME, minutes=420)
    ws = g.scene
    ws.enter(HOME)
    g.store.save_player(ws.player)
    return g, ws


def guide(ws, name: str, at: str = HOME) -> str:
    """A made-up person of an ordinary trade, living at `at`."""
    nid = "guide_" + name.split()[0].lower()
    ws.store.save_npc(NPC(id=nid, name=name, gender="female", people="human", role=ROLE, location=at,
                          description="Weathered, with a walking staff and a pack."))
    p = ws.store.load_place(at)
    p.residents.append(nid)
    ws.store.save_place(p)
    if at == ws.player.location:
        ws.people_of(at)
    return nid


def walk(ws, dest: str) -> list:
    """One typed line through the game's input path, setting out for dest, met by nobody on the road."""
    R["chance_per_leg"] = 0.0
    try:
        stub.plan = [{"kind": "move", "destination": dest}]
        ws.play(f"I set out for {ws.world.places[dest].name}.")
        return [f"{o.kind}: {o.failure}" for o in ws.line_failed]
    finally:
        R.update(KEEP)


def to_hour(ws, h: int) -> None:
    ws.advance((h * 60 - clock.absolute(ws.minutes) % 1440) % 1440)


def off_hours(ws) -> bool:
    return not clock.in_hours(ws.minutes, ws.world.roles[ROLE].hours)


def here(ws, nid: str) -> bool:
    return any(n.id == nid for n in ws.present)


def row(ws, nid: str):
    return ws.store.load_entity(f"goes_along:{nid}")


def state(ws, nid: str) -> tuple:
    e, n = row(ws, nid), ws.store.load_npc(nid)
    return (e and e.state, e and e.owner, n.location, n.gone, ws.player.location, here(ws, nid), clock.absolute(ws.minutes) % 1440 // 60)


def problems(ws, ids) -> list:
    return [str(p) for p in invariants.validate_campaign(ws.store, ws.world) if any(i in str(p) for i in ids)]


def world_state(ws) -> dict:
    return {**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})}


g = None
try:
    # ---- set down at an inn in Parth by walking outside the range; taken up in another part of Parth
    g, ws = fresh()
    store = ws.store
    tam = guide(ws, "Tamsin Ord")
    ws.begin_going_along(ws.acting, tam, RANGE, INN)
    failed = walk(ws, NEXT) + walk(ws, AWAY)
    check("(walked outside the range, the guide is set down at the inn in Parth, waiting)", not failed and ws.player.location == AWAY
          and row(ws, tam).state == "waiting" and store.load_npc(tam).location == INN, (failed, state(ws, tam)))
    check("a place outside the range takes nobody up", row(ws, tam).state == "waiting" and not here(ws, tam), state(ws, tam))
    failed = walk(ws, NEXT)
    check("a place within the range in another town than the guide's takes nobody up: still waiting at the inn",
          not failed and ws.player.location == NEXT and row(ws, tam).state == "waiting" and store.load_npc(tam).location == INN
          and not here(ws, tam), (failed, state(ws, tam)))
    failed = walk(ws, HOME)
    to_hour(ws, 2)
    check("the character back in another place of the town the guide waits in: along again", not failed and ws.player.location == HOME
          and row(ws, tam).state == "along" and row(ws, tam).owner == ws.acting, (failed, state(ws, tam)))
    check("...their record where the character stands, and among the place's residents", store.load_npc(tam).location == HOME
          and tam in store.load_place(HOME).residents and tam not in store.load_place(INN).residents, state(ws, tam))
    check("...and among the people present, at an hour outside their trade's hours", off_hours(ws) and here(ws, tam), state(ws, tam))
    check("the campaign's check finds nothing wrong", not problems(ws, [tam]), problems(ws, [tam]))

    # ---- one waiting at the town's own place, taken up in a part of it; a part outside the range takes nobody up
    from engine import along
    ula = guide(ws, "Ula Fenn")
    ws.begin_going_along(ws.acting, ula, RANGE, HOME)
    along.set_down(store, row(ws, ula), ws.minutes)
    check("(one waits at Parth's own place)", row(ws, ula).state == "waiting" and store.load_npc(ula).location == HOME, state(ws, ula))
    ws.enter(INN)
    check("the character at a part of that town: one waiting at the town's own place is along again, where the character stands",
          row(ws, ula).state == "along" and store.load_npc(ula).location == INN and here(ws, ula), state(ws, ula))
    vea = guide(ws, "Vea Lund", at=INN)
    ws.begin_going_along(ws.acting, vea, [INN, NEXT], INN)          # a range of one part of Parth and another town
    along.set_down(store, row(ws, vea), ws.minutes)
    ws.enter(SQUARE)
    check("a part of the guide's own town that is outside the range takes nobody up", row(ws, vea).state == "waiting"
          and store.load_npc(vea).location == INN and not here(ws, vea), state(ws, vea))
    g.close()

    # ---- the world's movers, against one who waits
    g, ws = fresh()
    store = ws.store
    wil = guide(ws, "Wilma Crane")
    other = guide(ws, "Oda Pell")                                 # of the same trade, going along with nobody
    ws.begin_going_along(ws.acting, wil, RANGE, INN)
    along.set_down(store, row(ws, wil), ws.minutes)
    ws.enter(NEXT)
    check("(she waits at the inn, the character in another town)", row(ws, wil).state == "waiting" and store.load_npc(wil).location == INN,
          state(ws, wil))
    st = world_state(ws)
    out = pulse.apply_one(store, ws.world, g.catalog, st, {"kind": "move", "npc": wil, "place": NEXT}, "rare", ws.minutes, "a test")
    check("the pulse's move leaves one who waits where they wait", out.startswith("skipped") and store.load_npc(wil).location == INN
          and row(ws, wil).state == "waiting", (out, state(ws, wil)))
    TRAV.update(roles=[ROLE], chance=1.0, every_days=0)
    moved = " ".join(drift.travellers(store, ws.world, st, ws.minutes, random.Random(i)) for i in range(8))
    check("drift moves on another of the same trade, and never one who waits", store.load_npc(other).name in moved
          and store.load_npc(wil).name not in moved and store.load_npc(wil).location == INN, (moved, state(ws, wil)))
    TRAV.clear()
    TRAV.update(KEEP_TRAV)
    events.C["toll"].update(falls=100.0, holds=100.0)
    events.C["flee_share"] = 1.0
    try:
        fell = events._catch_people(store, ws.world, world_state(ws), {"id": "th864", "title": "the raiders' war", "antagonist": "the raiders"},
                                    HOME, True, "kelpmoor", ws.minutes, random.Random(3))
    finally:
        events.C["flee_share"] = FLEE
        events.C["toll"].update(TOLL)
    check("the flight in a town's fall leaves one who waits where they wait, alive", store.load_npc(wil).location == INN
          and not store.load_npc(wil).gone and store.load_npc(wil).name not in fell["fled"] and row(ws, wil).state == "waiting",
          (fell, state(ws, wil)))
    check("...while it takes others of the town", fell["fled"], fell)
    ws.enter(SQUARE)
    check("...and the character back in the town takes them up", row(ws, wil).state == "along" and store.load_npc(wil).location == SQUARE
          and here(ws, wil), state(ws, wil))
    if row(ws, wil).state == "along":
        along.set_down(store, row(ws, wil), ws.minutes)
    ws.enter(NEXT)
    st = world_state(ws)
    out = pulse.apply_one(store, ws.world, g.catalog, st, {"kind": "leave", "npc": wil, "text": "left for the coast"}, "rare", ws.minutes, "a test")
    check("the pulse's leave still takes one who waits out of the story, and the row is parted with them", out == "applied"
          and store.load_npc(wil).gone and row(ws, wil).state == "parted", (out, state(ws, wil)))
    ws.enter(SQUARE)
    check("...not taken up after, and the campaign's check finds nothing", row(ws, wil).state == "parted" and not here(ws, wil)
          and not problems(ws, [wil]), (state(ws, wil), problems(ws, [wil])))
    g.close()

    # ---- rule 8: one waiting for a second character
    g, ws = fresh()
    store = ws.store
    cai = guide(ws, "Caia Venn")
    simlib.stood_beside(ws, "vessa", location=SQUARE)
    ws.begin_going_along("vessa", cai, RANGE, INN)
    along.set_down(store, row(ws, cai), ws.minutes)
    check("(she waits at the inn for the second character)", row(ws, cai).owner == "vessa" and row(ws, cai).state == "waiting"
          and store.load_npc(cai).location == INN, state(ws, cai))
    ws.enter(SQUARE)
    check("the scene's own character back in the town she waits in does not take her up", row(ws, cai).state == "waiting"
          and store.load_npc(cai).location == INN, state(ws, cai))
    ws.enter(NEXT)                                                  # the two characters in different towns
    ws.bring_prisoners("vessa", SQUARE)
    check("the second character back in that town takes her up, though the scene's own character stands in another town",
          ws.player.location == NEXT and row(ws, cai).state == "along" and row(ws, cai).owner == "vessa"
          and store.load_npc(cai).location == SQUARE and cai in store.load_place(SQUARE).residents, state(ws, cai))
    check("...and the scene's present, where its own character stands, does not hold her", not here(ws, cai), state(ws, cai))
    del ws.player_of
    g.close()
except SystemExit:
    pass
finally:
    R.update(KEEP)
    TRAV.clear()
    TRAV.update(KEEP_TRAV)
    events.C["toll"].update(TOLL)
    events.C["flee_share"] = FLEE
    try:
        g.close()
    except Exception:
        pass
    check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
    saves.drop(NAME)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
