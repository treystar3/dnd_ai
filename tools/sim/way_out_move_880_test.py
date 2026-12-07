"""(f880) A move whose destination is a way out of here leaves by it (docs/design/77_engine_fault_fixes.md, f880; found by c248). In
Parth the reader's moves to `old_quarry_road`, `kings_pass`, `salt_road` and "a track northwest" each became five minutes inside
town, and in the Greywood "a track southeast" three hours of fruitless exploring: a road is not a place, so a move never reached the
ways out (engine/exits.py) that the shortcut and the pane's road button leave by.
Held here, mostly away from Parth and the Greywood, for every handle a reading can give a way out: a road's id or whole name (any
case, with or without "the"), the pane's label for a way, or a whole compass word. Each leaves by that way, as the button does: a
road named inside a fork is taken without the fork's question, a compass word or an unnamed label at a fork asks it, a name beats a
direction, a direction held inside a place's name ("north", the Northern Tundra) is the way. A road of the world that does not leave
here is refused, naming only the ends the character knows, with the shortcut's list of roads out; a compass word with no road is
refused in a settlement with the shortcut's own words and list, and still explores in the wild. Part of a name and a short form are
no way out (the reader's to resolve). A fresh trail and a landmark named wholly keep their older rulings; a spot, a person, a place
id, a road stop and a dungeon are as they were. A move to the Red Road and the button west end at the same place in the same minutes.
Run: python tools/sim/way_out_move_880_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the test hands over: what the engine does with it is the point
from llm.contracts import ActionIntent as A, RoadEvent
from engine import exits, features, ledger, roads
from world.loader import Place, Road
import scenes.road_actions as ra

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


ra.R["chance_per_leg"] = 0                            # no road events: where a move ends, and in how many minutes, is the point
GAME = {}
LEFT, CALLS = [], []
DASHES = ("\u2014", "\u2013", " - ", "--")


def at(where: str, name: str = "", known=(), heard=(), minutes: int = 600) -> object:
    """A fresh campaign standing at `where`, having been to `known` and heard of `heard` besides; its search, exploring and walks
    within a place watched (never run), and every leaving by a way recorded before it walks."""
    if GAME.get("g"):
        GAME["g"].close()
    g = simlib.campaign(name or f"way_out_880_{where}", seed=5, location=where, minutes=minutes)
    ws = g.scene
    ws.enter(where)
    ws.player.visited.extend(k for k in known if k not in ws.player.visited)
    ws.player.heard.extend(h for h in heard if h not in ws.player.heard)
    ws.show_exits = lambda *a, **k: None
    ws.on_explore = lambda intent, text, *a, **k: CALLS.append(("explore", intent.destination))
    ws.on_search = lambda intent, text, *a, **k: CALLS.append(("search", intent.destination))
    ws.within_place = lambda dest, text: CALLS.append(("within", dest))
    real = type(ws).leave_by

    def leave_by(gp, text, member=None):
        LEFT.append((gp["dir"], member["to"] if member else None))
        return real(ws, gp, text, member)
    ws.leave_by = leave_by
    GAME.update(g=g, ws=ws)
    return ws


def move(ws, dest: str, text: str = "") -> dict:
    """One move as the reader hands it over: where the character stands after, the minutes, what was said, asked and done."""
    shown.clear(); CALLS.clear(); LEFT.clear()
    ws.halted = False
    ws.store.clear_question()
    m0, loc0, ref0 = ws.minutes, ws.player.location, ledger.count("refused")
    ws.on_move(A(kind="move", destination=dest), text or f"I go to {dest}.")
    q = ws.store.load_question() or {}
    return {"loc": ws.player.location, "minutes": ws.minutes - m0, "left": list(LEFT), "calls": list(CALLS),
            "notes": [t for k, t in shown if k == "note"], "refused": ledger.count("refused") - ref0,
            "asked": q.get("question", "") if q.get("kind") == "fork" else "", "stayed": ws.player.location == loc0}


def way(top: str, to: str) -> dict:
    return next(m for gp in exits.groups(GAME["ws"].world, top) for m in gp["members"] if m["to"] == to)


def leaves(label: str, r: dict, top: str, to: str) -> None:
    check(f"{label}: leaves by the way to {to}, the road's own minutes, no question, nothing searched, nothing refused",
          r["loc"] == to and r["left"] and r["minutes"] == way(top, to)["minutes"] and not r["asked"] and not r["calls"]
          and r["refused"] == 0, r)


def no_way(label: str, r: dict, top: str) -> None:
    check(f"{label}: no way out (today's path): never left by a way, still in {top}, no way-out refusal",
          not r["left"] and r["stayed"] and not any("does not leave" in n or "No road leads" in n for n in r["notes"]), r)


def refused(label: str, r: dict, say: str) -> None:
    check(f"{label}: refused with {say!r}, no time, nowhere walked, nothing searched or explored",
          r["notes"] and r["notes"][-1] == say and r["refused"] == 1 and r["minutes"] == 0 and r["stayed"] and not r["left"]
          and not r["calls"] and not r["asked"], r)
    undashed(label, r["notes"][-1:])


def undashed(label: str, said: list) -> None:
    check(f"{label}: no dash in what the engine printed", said and not any(d in s for s in said for d in DASHES), said)


def rows_of(ws) -> str:
    rows = ", ".join(f"{r['dir']} ({r['name'].lower()})" for r in ws.road_rows())
    return f" Roads out of here: {rows}." if rows else ""


def landmark(ws, a: str, b: str, road_name: str) -> dict:
    """A sight kept on the road between a and b (f702), as road_seen_709 makes one."""
    ev = RoadEvent(title="The Echo of the Greywood", journey="You walk on.", kind="sight",
                   scene=f"On {road_name}, two dazed men sit huddled beneath a lean-to of sodden canvas, muttering of digging at night.")
    real_gen, saved = ra.generate, {k: ra.R[k] for k in ("hostile", "kinds")}
    ra.generate = lambda *x, **k: ev.model_copy(deep=True)
    ra.R["hostile"], ra.R["kinds"] = 0.0, {"sight": 1}
    try:
        ws.road_event([a, b], a, b, 300, 0.4, "We walk on.", [])
    finally:
        ra.generate = real_gen
        ra.R.update(saved)
    return (ws.store.load_world_state() or {})["landmarks"][-1]


# ---- the engine's rule alone: what a destination names, never part of a name, never a short form
W = at("riverhaven", "way_out_880_rule").world      # a campaign's world: no test of its own parses the world (one_constructor_450)
plain, way_named, ends = (getattr(exits, n, None) for n in ("plain", "way_named", "ends"))
check("engine/exits.py has plain, way_named and ends", plain and way_named and ends, (plain, way_named, ends))
if plain and way_named and ends:
    for said, want in (("the King's Road", "kings road"), ("North-East", "northeast"), ("a track north west", "track northwest"),
                       ("  The   Valley_Road ", "valley road"), ("south west", "southwest")):
        check(f"plain({said!r}) is {want!r}", plain(said) == want, plain(said))
    def named(top, dest, known=frozenset()):
        gp, m, why = way_named(W, top, dest, known)
        return (gp or {}).get("dir"), (m or {}).get("to"), why
    for top, dest, want in (("riverhaven", "valley_road", ("north", "lethoria", "")),
                            ("riverhaven", "The Lakeshore Road", ("northeast", "kingsmere", "")),
                            ("riverhaven", "a track southeast", ("southeast", None, "")),
                            ("riverhaven", "North-East", ("northeast", None, "")),
                            ("ironvein", "a track northwest", ("northwest", None, "")),
                            ("frostholm", "the North Road", ("south", "lethoria", "")),
                            ("redstone", "north", (None, None, "No road leads north from here.")),
                            ("redstone", "northeast", (None, None, "No road leads northeast from here.")),
                            ("redstone", "the Salt Road", (None, None, "The Salt Road does not leave Redstone.")),
                            ("parth", "quarry rd", (None, None, "")), ("parth", "the quarry road", (None, None, "")),
                            ("riverhaven", "NE", (None, None, "")), ("riverhaven", "n", (None, None, "")),
                            ("riverhaven", "lakeshore rd", (None, None, "")), ("parth", "rd", (None, None, ""))):
        check(f"way_named({top}, {dest!r}) is {want}", named(top, dest) == want, named(top, dest))
    check("a direction is only the way that leaves exactly that way, never the nearest either side (the shortcut's rule)",
          exits.match(W, "redstone", "head northeast")[0] is not None and named("redstone", "northeast")[0] is None)
    salt = W.roads["salt_road"]
    for known, tail in (({"redstone"}, ""), ({"redstone", "parth"}, " It runs from Parth."),
                        ({"redstone", "kelpmoor"}, " It runs from Kelpmoor."),
                        ({"redstone", "parth", "kelpmoor"}, " It runs between Parth and Kelpmoor.")):
        check(f"ends(the Salt Road, {sorted(known)}) names only the known ends: {tail!r}", ends(W, salt, known) == tail, ends(W, salt, known))
    lane = Road(id="test_lane_880", name="the Test Lane", from_="redstone", to="kelpmoor")
    W2 = W.model_copy(update={"roads": {**W.roads, lane.id: lane}})      # a copy: the campaign's own world is left as it was
    check("the Test Lane (Redstone to Kelpmoor) is no way out of Redstone: the guard below is about a road the ways do not hold",
          not any(m["road"] is lane for gp in exits.groups(W2, "redstone") for m in gp["members"]))
    for top in ("redstone", "kelpmoor"):
        got = way_named(W2, top, "the Test Lane"), way_named(W2, top, "test_lane_880")
        check(f"a road with an end in {top} that is not among its ways out is never refused as not leaving it",
              all(g == (None, None, "") for g in got), got)
    check("...while from a place it does not touch it is", way_named(W2, "riverhaven", "the Test Lane")[2]
          == "The Test Lane does not leave Riverhaven.", way_named(W2, "riverhaven", "the Test Lane"))

# ---- Riverhaven: a road's id and whole name, a fork, a compass word, a pane label, a direction held in a place's name
# each leaving from a fresh campaign at the same clock: a later start can meet rain, which slows the walk (travel_minutes)
for dest in ("valley_road", "The Valley Road", "valley road", "the VALLEY road"):
    leaves(f"Riverhaven, {dest!r}", move(at("riverhaven"), dest), "riverhaven", "lethoria")
r = move(at("riverhaven"), "lakeshore_road")
leaves("Riverhaven, a road named inside the northeast fork (`lakeshore_road`)", r, "riverhaven", "kingsmere")
check("...that road is taken at the fork, and said so", "You take the left fork, the Lakeshore Road." in r["notes"], r["notes"])
leaves("Riverhaven, 'the Lakeshore Road' (the fork's pane label is its named road's)", move(at("riverhaven"), "the Lakeshore Road"),
       "riverhaven", "kingsmere")
for dest in ("southwest", "South-West"):
    leaves(f"Riverhaven, a whole compass word {dest!r}", move(at("riverhaven"), dest, "go sw"), "riverhaven", "kelpmoor")
leaves("Riverhaven, the pane's label 'a track southeast'", move(at("riverhaven"), "a track southeast"), "riverhaven", "mirewater_fens")
r = move(at("riverhaven"), "north", "north")
leaves("Riverhaven, 'north' (held inside the Northern Tundra's name)", r, "riverhaven", "lethoria")
ws = at("riverhaven")
for dest in ("lakeshore rd", "NE", "the lakeshore"):
    no_way(f"Riverhaven, not a handle {dest!r}", move(ws, dest, f"go {dest}"), "riverhaven")
    ws.enter("riverhaven")
r = move(ws, "kelpmoor", "I go to Kelpmoor.")
check("unchanged: a place id travels as before, never by a way", r["loc"] == "kelpmoor" and not r["left"], r)

# ---- Frostholm: a name beats a direction
ws = at("frostholm")
r = move(ws, "the North Road", "take the north road")
leaves("Frostholm, 'the North Road' (it leaves south)", r, "frostholm", "lethoria")
check("...not the Cloud Stair north", r["loc"] != "hrimgard" and r["left"] == [("south", "lethoria")], r["left"])

# ---- a road from its other end
ws = at("kelpmoor")
leaves("Kelpmoor, `salt_road` (from its far end)", move(ws, "salt_road"), "kelpmoor", "parth")
ws = at("greyhollow")
leaves("Greyhollow, 'the Old Quarry Road' (from its far end)", move(ws, "the Old Quarry Road"), "greyhollow", "parth")

# ---- a landmark kept on a road, named wholly: there, not the far end (f709)
ws = at("kelpmoor", "way_out_880_mark")
mark = landmark(ws, "kelpmoor", "riverhaven", "the Coast Road")
ws.enter("kelpmoor")
went = []
ws.go_landmark = lambda m, t: went.append(m["id"])
r = move(ws, "coast_road", "We go back down the Coast Road to the two dazed men under the lean-to.")
check("a move down a road to a thing kept on it, named wholly, goes to it (f709), not the far end",
      went == [mark["id"]] and not r["left"] and r["refused"] == 0, (went, r))

# ---- Redstone: a fork asked as the button asks, a road named in it, a road that leaves elsewhere, a direction with no road
ws = at("redstone", known=())
east = next(gp for gp in exits.groups(ws.world, "redstone") if gp["dir"] == "east")
r = move(ws, "east", "east, then")
check("Redstone, 'east' at the fork: walked out to it and asked which way, as the button asks",
      r["asked"] and r["left"] == [("east", None)] and r["minutes"] == east["fork_minutes"] and r["stayed"] and r["refused"] == 0, r)
ws2 = at("redstone", "way_out_880_button_east")
shown.clear(); m0 = ws2.minutes
ws2.play("#goroad east")
q2 = ws2.store.load_question() or {}
check("...the same question, after the same walk, as '#goroad east'",
      q2.get("question") == r["asked"] and ws2.minutes - m0 == r["minutes"], (q2.get("question"), r["asked"], ws2.minutes - m0))
ws = at("redstone")
r = move(ws, "the Well Road")
leaves("Redstone, 'the Well Road' (named inside the east fork)", r, "redstone", "dustwell")
check("...taken at the fork, and said so", "You take the right fork, the Well Road." in r["notes"], r["notes"])
ws = at("redstone")
no_way("Redstone, 'the well' (part of a name)", move(ws, "the well", "to the well"), "redstone")
FRESH = ("The Salt Road does not leave Redstone. Roads out of here: east (the well road), southeast (a track southeast), "
         "south (the frontier road), west (the red road).")
refused("Redstone, 'the Salt Road' (it leaves elsewhere), neither end known", move(ws, "the Salt Road", "salt rd to sea pls"), FRESH)
refused("Redstone, `salt_road` by its id", move(ws, "salt_road"), FRESH)
NORTH = ("No road leads north from here. Roads out of here: east (the well road), southeast (a track southeast), "
         "south (the frontier road), west (the red road).")
refused("Redstone, 'north' (no road that way, in a town): the shortcut's own words and list", move(ws, "north", "north"), NORTH)
shown.clear(); m0 = ws.minutes
took = ws.exit_request("head north")
check("...the same text as the shortcut's 'head north'", took and [t for k, t in shown if k == "note"][-1:] == [NORTH] and ws.minutes == m0,
      [t for k, t in shown if k == "note"])
undashed("the shortcut's 'head north'", [t for k, t in shown if k == "note"][-1:])
refused("Redstone, 'northeast' (no road exactly that way; never the nearest either side)",
        move(ws, "northeast", "northeast"), NORTH.replace("north from", "northeast from"))
ws = at("redstone", "way_out_880_heard", heard=("parth",))
refused("Redstone with Parth heard of: one known end named", move(ws, "the Salt Road"),
        "The Salt Road does not leave Redstone. It runs from Parth. Roads out of here: east (the well road), "
        "southeast (a track southeast), south (the frontier road).")
ws = at("redstone", "way_out_880_both", known=("parth", "kelpmoor"))
refused("Redstone having been to Parth and Kelpmoor: both ends named", move(ws, "the Salt Road"),
        "The Salt Road does not leave Redstone. It runs between Parth and Kelpmoor. Roads out of here: east (the well road), "
        "southeast (a track southeast), south (the frontier road).")
ws = at("redstone", "way_out_880_all", known=("dustwell", "sunspire", "red_badlands", "frontier_garrison", "parth"))
refused("Redstone with every road out leading somewhere known: the line alone, no empty list", move(ws, "the Salt Road"),
        "The Salt Road does not leave Redstone. It runs from Parth.")
ws = at("redstone", "way_out_880_salt_mark")
mark = landmark(ws, "parth", "kelpmoor", "the Salt Road")
ws.enter("redstone")
went = []
ws.go_landmark = lambda m, t: went.append(m["id"])
r = move(ws, "the Salt Road", "We go back down the Salt Road to the two dazed men under the lean-to.")
check("Redstone, a seen landmark on the Salt Road named wholly: there (f709), not refused", went == [mark["id"]] and r["refused"] == 0
      and not any("does not leave" in n for n in r["notes"]), (went, r))

# ---- a known part named exactly like a way comes first; a part sharing only a word with it does not
def part(ws, name: str):
    return features.register(ws, "redstone", name, "tunnel", "A way along the town's edge.", "known", "ruled", extra={"holds": "none"})
ws = at("redstone", "way_out_880_part_exact")
road_part = part(ws, "the Frontier Road")
r = move(ws, "the Frontier Road", "I walk over to the Frontier Road.")
check("Redstone with a known part named 'the Frontier Road': the move goes to the part, not down the road",
      ws.player.spot == road_part.ref and r["stayed"] and not r["left"] and r["refused"] == 0 and not r["calls"], (ws.player.spot, r))
ws = at("redstone", "way_out_880_part_word")
gate, frontier_gate = part(ws, "the north gate"), part(ws, "the frontier gate")
check("the loose rule (features.find) would take 'north' and `frontier_road` for those parts: the rows below are the guard's own",
      getattr(features.find(ws, "north", "redstone"), "ref", "") == gate.ref
      and getattr(features.find(ws, "frontier_road", "redstone"), "ref", "") == frontier_gate.ref)
refused("Redstone with a part 'the north gate': 'north' is still no road north", move(ws, "north", "north"), NORTH)
leaves("Redstone with a part 'the frontier gate': `frontier_road` still leaves", move(ws, "frontier_road", "frontier rd"),
       "redstone", "frontier_garrison")

# ---- Ironvein: the pane's label of a fork with no named road asks the fork's question
ws = at("ironvein")
nw = next(gp for gp in exits.groups(ws.world, "ironvein") if gp["dir"] == "northwest")
r = move(ws, "a track northwest")
check("Ironvein, 'a track northwest' (an unnamed fork): walked out to it and asked which way",
      r["asked"] and r["left"] == [("northwest", None)] and r["minutes"] == nw["fork_minutes"] and r["stayed"], r)

# ---- Blackpine Forest (wild, with danger): a track, a road that leaves elsewhere, no road that way, a fresh trail
ws = at("blackpine_forest")
leaves("Blackpine Forest, the pane's label 'a track north'", move(ws, "a track north"), "blackpine_forest", "eldervale")
ws = at("blackpine_forest")
refused("Blackpine Forest, 'the Salt Road' (it leaves elsewhere, in the wild): refused, never explored",
        move(ws, "the Salt Road", "salt rd"),
        "The Salt Road does not leave the Blackpine Forest. Roads out of here: north (a track north), south (a track south).")
r = move(ws, "east", "east")
check("Blackpine Forest, 'east' (no road that way, in the wild): explores as before, no refusal",
      r["calls"] == [("explore", "east")] and not r["left"] and not any("No road leads" in n for n in r["notes"]), r)
ws.__dict__["_trail"] = {"place": "blackpine_forest", "minutes": ws.minutes, "creature": "wolf"}
r = move(ws, "a track north", "I follow the tracks north.")
check("Blackpine Forest, a fresh trail the same way as 'a track north': the trail is followed (f381), not the road",
      r["calls"] and r["calls"][0][0] == "search" and not r["left"] and r["stayed"], r)
ws.__dict__.pop("_trail", None)

# ---- unchanged: a road stop and a dungeon keep their own rules (f812)
ws = at("parth", "way_out_880_stop")
stop = roads.make_stop(ws.world, "parth", "greywood", 0.5, 30, "A cart waits by the way.", "", "A cart by the way")
stop.update(bound="greywood")
ws.player.road = stop
ws.ensure_road_place()
ws.enter(stop["id"])
for dest in ("a track northwest", "the Salt Road", "south"):
    r = move(ws, dest)
    check(f"unchanged: on a road's stop, {dest!r} is never a way out of here", not r["left"]
          and not any("does not leave" in n or "No road leads" in n for n in r["notes"]), r)
ws.player.road = None
ws.enter("greywood")
ws.world.add_place(Place(id="deep_880", name="The Test Deep (beneath the Greywood)", type="dungeon", region=ws.place.region,
                         connects={"greywood": 10}, biome=ws.place.biome, visible=["Steps lead down into the dark."]), replace=True)
ws.enter("deep_880")
for dest in ("a track southeast", "the Salt Road"):
    r = move(ws, dest)
    check(f"unchanged: in a dungeon, {dest!r} is never a way out of here", not r["left"]
          and not any("does not leave" in n or "No road leads" in n for n in r["notes"]), r)

# ---- the same as the button: a move to the Red Road from Redstone and '#goroad west', from one seed
def played(name: str, line: str, dest: str = "") -> tuple:
    ws = at("redstone", name)
    if dest:
        ws.interpret = lambda t, hint="": [A(kind="move", destination=dest)]
    m0 = ws.minutes
    ws.play(line)
    return ws.player.location, ws.minutes - m0
by_move, by_button = played("way_out_880_move", "red rd pls", "red_road"), played("way_out_880_button", "#goroad west")
check("a typed line read as a move to `red_road` ends where '#goroad west' does, in the same minutes",
      by_move == by_button and by_move[0] == "parth", (by_move, by_button))

# ---- unchanged in Parth: a spot named by the place, a person
ws = at("parth")
r = move(ws, "the river Wend", "I walk down to the river Wend.")
check("unchanged: a spot the place names is a walk within it", r["calls"] == [("within", "the river Wend")] and not r["left"], r)
ws = at("parth", "way_out_880_person", minutes=1800)                 # the second morning, when the smith is about (as roads_test)
smith = next((n for n in ws.present if n.role == "smith"), None)
r = move(ws, "smith", "I go to the smith.")
check("unchanged: a person here is walked over to", smith is not None and ws.last_spoken == smith.id and not r["left"], r)
r = move(at("parth"), "south", "south")
leaves("Parth, 'south' (held inside the South Fields' name): the track south", r, "parth", "south_fields")
r = move(at("parth"), "red_road", "red rd east")
leaves("Parth, `red_road` (named inside the east fork, in the start town)", r, "parth", "redstone")

# ---- the found cases, last (c248)
for dest, text, to in (("old_quarry_road", "n up the quarry rd", "greyhollow"), ("kings_pass", "go NE", "ironvein"),
                       ("salt_road", "salt rd to sea pls, even if map's wrong", "kelpmoor"),
                       ("a track northwest", "Follow that track NW out into the woods", "greywood")):
    ws = at("parth")
    leaves(f"c248, Parth, {dest!r} ({text!r})", move(ws, dest, text), "parth", to)
ws = at("greywood")
leaves("c248, the Greywood, 'a track southeast' ('go se')", move(ws, "a track southeast", "go se"), "greywood", "parth")

GAME["g"].close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
