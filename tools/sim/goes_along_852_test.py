"""(f852) A person goes along with a character by their own choice, present wherever that character is within a range of places
(docs/design/48 machinery 3, row M3). The class is anyone who walks along; the case here is a made-up guide, a ferryman by trade, who
keeps working hours like anyone of a place. Nothing here knows Maren, and no game code begins a going-along yet (row M10a is the first).
Held here:
- begun in a town, the guide is present there at an hour outside their trade's hours, and is never in the party, its hires or its
  members;
- walked to a place in the range through a road stop, they are present at the stop and at the end; a fight there has them standing by,
  no fighter, and present when it ends;
- walked outside the range, they are set down at the place the caller named, waiting, not present where the character is; one set down
  where the character stands keeps their trade's hours there, and a place outside the range takes nobody up again;
- the character back at the place one waits in, within the range, takes them up again, at any hour; another town does not (f864: any
  place of that town does, tools/sim/waits_864_test.py);
- ended, they are parted and stay where they stand; a range or a set-down place the world does not hold is refused;
- an operation that began a going-along and walked the person on, rolled back, leaves no row, no moved person and no journal line; a
  save closed and opened again keeps the row and has them present;
- the pulse's move and leave, drift and a town's fall leave one who is along where they are, while drift and the fall still take
  others; (f864) the pulse's move leaves one who waits where they wait;
- the campaign's check finds nothing wrong with a live one;
- rule 8: a going-along of a second character ("vessa") is moved by that character's arrival and by no other's, and the scene's present
  (built where its own character stands) holds the guide only while the two stand in one place.
Run: python tools/sim/goes_along_852_test.py"""
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
from engine import clock, combat, drift, entities, events, presence, pulse, roads, routines
from npc.models import NPC
from storage import invariants, saves

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NAME = "goes_along_852"
R = roads.R
KEEP = {k: R[k] for k in ("chance_per_leg", "hostile", "kinds", "max_per_trip")}
TRAV = drift.rules()["travellers"]
KEEP_TRAV = dict(TRAV)
TOLL = dict(events.C["toll"])
RANGE, HOME, NEXT, AWAY = ["parth", "willowmead"], "parth", "willowmead", "riverhaven"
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


def walk(ws, dest: str, stops: bool) -> list:
    """One typed line through the game's input path, setting out for dest: stopped at a stop by someone met there when `stops`."""
    if stops:
        R.update(chance_per_leg=1.0, hostile=0.0, kinds={"meeting": 1}, max_per_trip=9)
    else:
        R["chance_per_leg"] = 0.0
    try:
        stub.plan = [{"kind": "move", "destination": dest}]
        ws.play(f"I set out for {ws.world.places[dest].name}.")
        return [f"{o.kind}: {o.failure}" for o in ws.line_failed]
    finally:
        R.update(KEEP)


def to_hour(ws, h: int) -> None:
    """Time passes to the next h:00."""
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


g = None
try:
    # ---- begun in a town, at an hour outside the guide's trade's hours
    g, ws = fresh()
    store = ws.store
    if not hasattr(ws, "begin_going_along"):
        check("the scene begins a going-along (begin_going_along)", False, "no such method")
        raise SystemExit
    tam = guide(ws, "Tamsin Ord")
    wyn = guide(ws, "Wynne Hale")
    ws.begin_going_along(ws.acting, tam, RANGE, HOME)
    ws.begin_going_along(ws.acting, wyn, RANGE, AWAY)            # the second is set down outside the range itself
    to_hour(ws, 2)
    check("(it is an hour outside the guide's trade's hours)", off_hours(ws), ws.minutes)
    check("begun, the guide goes along: the registry's row names the person and the character, by id", row(ws, tam) and row(ws, tam).state == "along"
          and row(ws, tam).owner == ws.acting and row(ws, tam).links.get("npc") == tam, state(ws, tam))
    check("...and they are present where the character stands, at an hour outside their hours", here(ws, tam) and here(ws, wyn), state(ws, tam))
    check("...and never in the party, among its hires or its members", not any(m.get("npc") in (tam, wyn) for m in ws.player.party)
          and not any(m.get("npc") in (tam, wyn) for m in presence.hires(ws)) and not ws.party_service.members
          and not store.find_entities(kind="hire"), ws.player.party)
    check("the campaign's check finds nothing wrong with one going along", not problems(ws, [tam, wyn]), problems(ws, [tam, wyn]))
    j = store.journal_tail(50, kind="state_changed", target=f"goes_along:{tam}")
    check("(the beginning is in the journal, as every move of the registry is)", len(j) == 1, j)
    try:
        ws.begin_going_along(ws.acting, guide(ws, "Ash Moray"), ["atlantis"], HOME)
        refused = False
    except ValueError:
        refused = True
    check("a range naming a place the world does not hold is refused", refused)
    try:
        ws.begin_going_along(ws.acting, "guide_ash", RANGE, "atlantis")
        refused = False
    except ValueError:
        refused = True
    check("...and a set-down place it does not hold", refused and row(ws, "guide_ash") is None, row(ws, "guide_ash"))
    try:
        ws.begin_going_along("nobody", "guide_ash", RANGE, HOME)
        refused = False
    except ValueError:
        refused = True
    check("...and a character the scene holds no record of", refused and row(ws, "guide_ash") is None, row(ws, "guide_ash"))

    # ---- walked to a place in the range, through a road stop
    failed = walk(ws, NEXT, stops=True)
    stop = dict(ws.player.road or {})
    check("(the walk is stopped at a stop between the two places of the range)", not failed and stop.get("id") == ws.player.location
          and roads.spot(ws.world, stop["id"])[:2] in ((HOME, NEXT), (NEXT, HOME)), (failed, stop.get("id"), ws.player.location))
    check("at the stop the guide stands with the character and is present", store.load_npc(tam).location == stop.get("id") and here(ws, tam)
          and row(ws, tam).state == "along", state(ws, tam))
    failed = walk(ws, NEXT, stops=False)
    to_hour(ws, 2)
    check("walked on into the next place of the range, they are there with the character, present at any hour",
          not failed and ws.player.location == NEXT and store.load_npc(tam).location == NEXT and here(ws, tam) and off_hours(ws)
          and tam in store.load_place(NEXT).residents and not store.load_npc(tam).gone, (failed, state(ws, tam)))

    # ---- a fight there: standing by, no fighter, present when it ends
    from scenes import combat_scene as cs
    wolf = ws.world.bestiary["wolf"]
    sc = cs.CombatScene.begin(ws, wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e1", name="wolf 1")], "It is on you:")
    ws.combat = sc
    f = sc.fight
    check("in a fight there the guide stands by: among the bystanders, as the character knows them", tam in sc.bystanders(ws.acting),
          sorted(sc.bystanders(ws.acting)))
    check("...and no fighter of it", not any(x.id in (tam, f"ally_npc_{tam}") or x.name == store.load_npc(tam).name for x in f.fighters),
          [(x.id, x.name) for x in f.fighters])
    for e in f.fighters:
        if e.side != "player" and e.id == "e1":
            e.hp = 0
    f.over = "victory"
    sc.finish()
    check("when the fight ends they are still present", ws.combat is None and here(ws, tam) and off_hours(ws), state(ws, tam))

    # ---- walked outside the range: set down
    failed = walk(ws, AWAY, stops=False)
    to_hour(ws, 2)
    check("walked outside the range, the guide does not come: set down at the place named, waiting there",
          not failed and ws.player.location == AWAY and store.load_npc(tam).location == HOME and row(ws, tam).state == "waiting"
          and tam in store.load_place(HOME).residents and tam not in store.load_place(NEXT).residents, (failed, state(ws, tam)))
    check("...and not present where the character is", not here(ws, tam), state(ws, tam))
    check("...nor walking with anyone", tam not in {e.links.get("npc") for e in entities.walking(store)})
    check("one set down where the character stands is there, waiting, and out of their hours not present: an ordinary person of the place",
          store.load_npc(wyn).location == AWAY and row(ws, wyn).state == "waiting" and wyn in store.load_place(AWAY).residents
          and off_hours(ws) and not here(ws, wyn), state(ws, wyn))
    to_hour(ws, 10)
    n = store.load_npc(wyn)
    ordinary = clock.in_hours(ws.minutes, ws.world.roles[ROLE].hours) and not routines.away(ws.world, store.meta.seed, n, ws.minutes, ws.streets_now()[1])
    check("...and within their hours, present as anyone of the place is", here(ws, wyn) == ordinary and row(ws, wyn).state == "waiting",
          (state(ws, wyn), ordinary))
    check("a place outside the range takes nobody up again, though one waits there", row(ws, wyn).state == "waiting")

    # ---- back within the range, then at the very place the guide waits in
    failed = walk(ws, NEXT, stops=False)
    check("back within the range but not where the guide waits, they still wait", not failed and ws.player.location == NEXT
          and row(ws, tam).state == "waiting" and store.load_npc(tam).location == HOME and not here(ws, tam), (failed, state(ws, tam)))
    failed = walk(ws, HOME, stops=False)
    to_hour(ws, 2)
    check("the character back at the very place the guide waits in: along again, present at any hour",
          not failed and ws.player.location == HOME and row(ws, tam).state == "along" and here(ws, tam) and off_hours(ws), (failed, state(ws, tam)))
    check("...while the one set down outside the range still waits there", row(ws, wyn).state == "waiting" and store.load_npc(wyn).location == AWAY,
          state(ws, wyn))

    # ---- ended
    ws.end_going_along(ws.acting, tam)
    check("ended, the guide is parted and stays where they stand", row(ws, tam).state == "parted" and store.load_npc(tam).location == HOME
          and tam in store.load_place(HOME).residents and not store.load_npc(tam).gone, state(ws, tam))
    check("...an ordinary person of the place again: out of their hours, not present", off_hours(ws) and not here(ws, tam), state(ws, tam))

    # ---- rolled back: no row, nobody moved, no journal line
    dag = guide(ws, "Dagny Rush")
    before = (store.load_npc(dag).location, list(store.load_place(HOME).residents), list(store.load_place(NEXT).residents))
    with ws.operation("test:settle", "the hour and the people kept, as a line's end keeps them", world=True):
        ws.refresh_present()
    scene0 = ([n.id for n in ws.residents], [n.id for n in ws.present])
    with ws.operation("test:goes_along", "a going-along that fails", world=True) as op:
        ws.begin_going_along(ws.acting, dag, RANGE, HOME)
        ws.bring_prisoners(ws.acting, NEXT)
        moved = store.load_npc(dag).location
        raise RuntimeError("the operation fails at its end")
    check("(inside it, the going-along walked the person on)", moved == NEXT and op.state == "rolled_back", (moved, op.state))
    check("an operation that began a going-along and rolled back leaves no row", row(ws, dag) is None, row(ws, dag))
    check("...nobody moved", (store.load_npc(dag).location, list(store.load_place(HOME).residents), list(store.load_place(NEXT).residents)) == before,
          (store.load_npc(dag).location, before[0]))
    check("...and no line of it in the journal", not store.journal_tail(50, kind="state_changed", target=f"goes_along:{dag}"))
    check("...and the scene's own residents and present are as they were", ([n.id for n in ws.residents], [n.id for n in ws.present]) == scene0,
          (scene0, [n.id for n in ws.residents], [n.id for n in ws.present]))

    # ---- kept by a save
    ws.begin_going_along(ws.acting, dag, RANGE, HOME)
    store.save_player(ws.player)
    ws = g.reopen()
    store = ws.store
    to_hour(ws, 2)
    check("a save closed and opened again keeps the going-along, and the guide is present at any hour", row(ws, dag) and row(ws, dag).state == "along"
          and row(ws, dag).owner == ws.acting and here(ws, dag) and off_hours(ws), state(ws, dag))

    # ---- the world does not move one who is along; one who parted, it does
    world, st = ws.world, {**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})}
    out = pulse.apply_one(store, world, g.catalog, st, {"kind": "move", "npc": dag, "place": NEXT}, "rare", ws.minutes, "a test")
    check("the pulse's move leaves one who is along where they are", store.load_npc(dag).location == HOME and out.startswith("skipped"), out)
    out = pulse.apply_one(store, world, g.catalog, st, {"kind": "leave", "npc": dag, "text": "left for the coast"}, "rare", ws.minutes, "a test")
    check("...and its leave does not take them away", not store.load_npc(dag).gone and out.startswith("skipped"), out)
    TRAV.update(roles=[ROLE], chance=1.0, every_days=0)
    moved = " ".join(drift.travellers(store, world, st, ws.minutes, random.Random(i)) for i in range(8))   # each draw a mover
    check("drift moves on another of the same trade who is not along, and never one who is along",
          moved and store.load_npc(dag).name not in moved and store.load_npc(dag).location == HOME, (moved, store.load_npc(dag).location))
    TRAV.clear()
    TRAV.update(KEEP_TRAV)
    events.C["toll"].update(falls=100.0, holds=100.0)
    th = {"id": "th852", "title": "the raiders' war", "antagonist": "the raiders"}
    fell = events._catch_people(store, world, st, th, HOME, True, "kelpmoor", ws.minutes, random.Random(3))
    check("a town's fall neither kills nor moves one who is along", store.load_npc(dag).location == HOME and not store.load_npc(dag).gone
          and store.load_npc(dag).name not in fell["dead"] + fell["fled"], fell)
    check("...while it takes others of the town", fell["dead"] or fell["fled"], fell)
    events.C["toll"].update(TOLL)
    check("the campaign's check finds nothing wrong with one going along after it all", not problems(ws, [dag]), problems(ws, [dag]))
    g.close()

    # ---- no going-along outlives its person, nor leaves them where they are lost
    g, ws = fresh()
    store = ws.store
    from engine import along
    fen, gil, hal, ivo = (guide(ws, n) for n in ("Fenna Wray", "Gilda Marsh", "Halle Brook", "Ivy Thorn"))
    for nid in (fen, gil, hal, ivo):
        ws.begin_going_along(ws.acting, nid, RANGE, HOME)
    along.set_down(store, row(ws, fen), ws.minutes)               # she waits in Parth, as one set down there does
    events.C["toll"].update(falls=100.0, holds=100.0)
    keep_flee = events.C["flee_share"]
    events.C["flee_share"] = 0.0
    try:
        events._catch_people(store, ws.world, {**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})},
                             {"id": "th852b", "title": "the raiders' war", "antagonist": "the raiders"}, HOME, True, "kelpmoor", ws.minutes,
                             random.Random(3))
    finally:
        events.C["flee_share"] = keep_flee
        events.C["toll"].update(TOLL)
    check("a waiting guide removed by a town's fall: the row is parted with them", store.load_npc(fen).gone and row(ws, fen).state == "parted",
          state(ws, fen))
    ws.enter(HOME)
    check("...and is not taken up where they stood, and the campaign's check finds nothing", row(ws, fen).state == "parted"
          and not here(ws, fen) and not problems(ws, [fen]), (state(ws, fen), problems(ws, [fen])))
    along.set_down(store, row(ws, gil), ws.minutes)               # along through the fall; now she waits in Parth
    n = store.load_npc(gil)
    n.gone = "took the road on"                                     # gone by a way that is not the one remover
    store.save_npc(n)
    ws.enter(HOME)
    check("a waiting guide whose record is gone by any way is not taken up: the row is parted", row(ws, gil).state == "parted"
          and not here(ws, gil) and not problems(ws, [gil]), (state(ws, gil), problems(ws, [gil])))
    along.set_down(store, row(ws, hal), ws.minutes)
    st = {**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})}
    out = pulse.apply_one(store, ws.world, g.catalog, st, {"kind": "move", "npc": hal, "place": NEXT}, "rare", ws.minutes, "a test")
    check("a waiting guide is not moved by the pulse: they stay where they wait", out.startswith("skipped") and store.load_npc(hal).location == HOME,
          (out, state(ws, hal)))
    ws.enter(HOME)
    check("...and is taken up again where they wait", row(ws, hal).state == "along" and here(ws, hal), state(ws, hal))
    failed = walk(ws, NEXT, stops=False)
    check("...and walks on with the character within the range", not failed and row(ws, hal).state == "along" and here(ws, hal)
          and store.load_npc(hal).location == NEXT, (failed, state(ws, hal)))
    pulse.remove_npc(store, ws.world, store.load_npc(ivo), "killed on the road", ws.minutes, dead=True, live=())
    check("a guide who is along, removed from the story, leaves a parted row and the campaign's check clean",
          row(ws, ivo).state == "parted" and not problems(ws, [ivo]), (state(ws, ivo), problems(ws, [ivo])))
    failed = walk(ws, HOME, stops=True)
    stop = dict(ws.player.road or {})
    check("(stopped at a stop on the road, the guide along there)", not failed and stop.get("id") == ws.player.location
          and store.load_npc(hal).location == stop.get("id"), (failed, state(ws, hal)))
    ws.end_going_along(ws.acting, hal)
    check("ended with no place at a stop, the guide is put at the set-down place, never left at the stop",
          row(ws, hal).state == "parted" and store.load_npc(hal).location == HOME and hal in store.load_place(HOME).residents
          and hal not in store.load_place(stop["id"]).residents, state(ws, hal))
    walk(ws, HOME, stops=False)
    check("...and the stop left behind takes nothing of them", not store.load_npc(hal).gone and store.load_npc(hal).location == HOME,
          state(ws, hal))
    g.close()

    # ---- rule 8: a going-along of a second character
    g, ws = fresh()
    store = ws.store
    cai = guide(ws, "Caia Venn")
    simlib.stood_beside(ws, "vessa", location=NEXT)
    ws.begin_going_along("vessa", cai, RANGE, HOME)
    e0 = row(ws, cai)
    check("a going-along names the character it is with, by id", e0.owner == "vessa" and e0.state == "along", (e0.owner, e0.state))
    ws.bring_prisoners("vessa", NEXT)
    ws.refresh_present()
    check("the arrival of that character moves the guide with them", store.load_npc(cai).location == NEXT and row(ws, cai).state == "along",
          state(ws, cai))
    # the scene builds one present, where its own character stands; a present for a second character elsewhere is doc 45's later stage
    check("...and the scene's present, where its own character stands apart from them, does not hold the guide", not here(ws, cai), state(ws, cai))
    e1 = row(ws, cai)
    ws.bring_prisoners(ws.acting, HOME)
    check("the arrival of the scene's own character moves no one of another's: the guide's place and row are as they were",
          store.load_npc(cai).location == NEXT and row(ws, cai).model_dump() == e1.model_dump(), state(ws, cai))
    del ws.player_of
    failed = walk(ws, NEXT, stops=False)
    to_hour(ws, 2)
    check("the two in one place: the guide is in the scene's present, at any hour, and still goes with the second",
          not failed and ws.player.location == NEXT and here(ws, cai) and off_hours(ws) and row(ws, cai).owner == "vessa"
          and row(ws, cai).state == "along" and store.load_npc(cai).location == NEXT, (failed, state(ws, cai)))
    g.close()
except SystemExit:
    pass
finally:
    R.update(KEEP)
    TRAV.clear()
    TRAV.update(KEEP_TRAV)
    events.C["toll"].update(TOLL)
    try:
        g.close()
    except Exception:
        pass
    check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
    saves.drop(NAME)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
