"""(f881) The reader is shown each way out of here (docs/design/77_engine_fault_fixes.md, f881; found by c248). The reader was shown the
ways out only as the places they lead to ("greywood: the Greywood (forest)"), with no road name and no direction, so it could not read
"go NE" or "the quarry rd" right: in Parth it sent "go NE" to the Greywood, which lies northwest. f880 leaves by a way when a reading
names it by a handle (a road's id, a compass word, the pane's label); this offers those handles, behind data/rules/interpret.yaml
ways_out_shown (shipped off until the live measure says keep it).
Held here, mostly away from Parth: candidates.places(..., ways=True) gives exactly each way out of the top place, a road by its id with
its name and direction ("at a fork" inside one), a fork also by its direction alone, an unnamed track by its direction with the pane's
label, and never where a way leads; in Riverhaven, Redstone (a fork), Frostholm, the Blackpine Forest (tracks only) and Parth; right
after the neighbouring places, inside most_places (the last tiers cut to make room); every top place's handles distinct, never a place's
id, ASCII with no dash. Through interpret(): with the key off the request is today's, byte for byte (Redstone's PLACES pinned as the
code before f881 wrote it), and with it on only the handle lines differ; none on a road's stop, in a dungeon, in a delve or in a fight,
judged by the acting character's record. With the key on a reading that names a shown handle (a road id; a compass word) leaves by
that way (f880). The startup check refuses a key that is not true or false. tools/interp_eval.py --ways-out sets the key for a run and
puts it back; the thirteen corpus cases the owner ruled are in the corpus and read right offline, each right reading a handle offered
there (or a place, or a road f880 refuses).
Run: python tools/sim/way_handles_881_test.py"""
import contextlib
import io
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the stub hands over: what the reader is shown is the point
from engine import candidates, data_check, exits, mapview, roads
from world.loader import Place
import scenes.road_actions as ra

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


ra.R["chance_per_leg"] = 0                            # no road events: where a move ends is the point
KEY = "ways_out_shown"
SHIPPED = candidates.I.get(KEY, "absent")
check("the key ships off, in the data file beside most_places", SHIPPED is False
      and "\nways_out_shown: false" in Path("data/rules/interpret.yaml").read_text(encoding="utf-8"), SHIPPED)
DASHES = ("\u2014", "\u2013", "-")
GAME = {}


def at(where: str, name: str = "") -> object:
    """A fresh campaign standing at `where`."""
    if GAME.get("g"):
        GAME["g"].close()
    g = simlib.campaign(name or f"way_handles_881_{where}", seed=5, location=where)
    ws = g.scene
    ws.enter(where)
    GAME.update(g=g, ws=ws)
    return ws


def keyed(on):
    """The key set for a block, and put back as it was (absent stays absent)."""
    class Keyed:
        def __enter__(self):
            self.had, self.was = KEY in candidates.I, candidates.I.get(KEY)
            candidates.I[KEY] = on
        def __exit__(self, *a):
            if self.had:
                candidates.I[KEY] = self.was
            else:
                candidates.I.pop(KEY, None)
    return Keyed()


# ---- the engine's list: exactly the handles, in order, for five places
W = at("parth", "way_handles_881_rule").world          # a campaign's world: no test of its own parses the world (one_constructor_450)


def listed(here: str, text: str = "look around", ways=True) -> list:
    try:
        return candidates.places(W, here, text, ways=ways)
    except TypeError as e:                             # before f881: no such argument
        return [("TypeError", str(e))]


def handles(here: str, text: str = "look around") -> list:
    return [(i, n) for i, n in listed(here, text) if i not in W.places]


RIVERHAVEN = [("valley_road", "the Valley Road (a road out of Riverhaven, north)"),
              ("lakeshore_road", "the Lakeshore Road (a road out of Riverhaven, northeast, at a fork)"),
              ("southern_route", "the southern trade route (a road out of Riverhaven, northeast, at a fork)"),
              ("northeast", "the way northeast (out of Riverhaven; it forks)"),
              ("supply_road", "the Supply Road (a road out of Riverhaven, east)"),
              ("southeast", "a track southeast (a way out of Riverhaven)"),
              ("jade_way", "the Jade Way (a road out of Riverhaven, south)"),
              ("coast_road", "the Coast Road (a road out of Riverhaven, southwest)"),
              ("river_road", "the River Road (a road out of Riverhaven, west)")]
REDSTONE = [("well_road", "the Well Road (a road out of Redstone, east, at a fork)"),
            ("sun_road", "the Sun Road (a road out of Redstone, east, at a fork)"),
            ("east", "the way east (out of Redstone; it forks)"),
            ("southeast", "a track southeast (a way out of Redstone)"),
            ("frontier_road", "the Frontier Road (a road out of Redstone, south)"),
            ("red_road", "the Red Road (a road out of Redstone, west)")]
FROSTHOLM = [("cloud_stair", "the Cloud Stair (a road out of Frostholm, north)"),
             ("northeast", "a track northeast (a way out of Frostholm)"),
             ("frostpass", "the Frostpass (a road out of Frostholm, southeast)"),
             ("north_road", "the North Road (a road out of Frostholm, south)"),
             ("old_forest_trail", "the Old Forest Trail (a road out of Frostholm, southwest)"),
             ("weather_road", "the Weather Road (a road out of Frostholm, west)"),
             ("northwest", "a track northwest (a way out of Frostholm)")]
BLACKPINE = [("north", "a track north (a way out of the Blackpine Forest)"),
             ("south", "a track south (a way out of the Blackpine Forest)")]
PARTH = [("old_quarry_road", "the Old Quarry Road (a road out of Parth, north, at a fork)"),
         ("north", "the way north (out of Parth; it forks)"),
         ("kings_pass", "the King's Pass (a road out of Parth, northeast)"),
         ("kings_road", "the King's Road (a road out of Parth, east, at a fork)"),
         ("red_road", "the Red Road (a road out of Parth, east, at a fork)"),
         ("east", "the way east (out of Parth; it forks)"),
         ("salt_road", "the Salt Road (a road out of Parth, southeast)"),
         ("south", "a track south (a way out of Parth)"),
         ("northwest", "a track northwest (a way out of Parth)")]
for here, want in (("riverhaven", RIVERHAVEN), ("redstone", REDSTONE), ("frostholm", FROSTHOLM), ("blackpine_forest", BLACKPINE),
                   ("trading_square", PARTH), ("parth", PARTH)):
    check(f"from {here}: exactly its ways out, each a handle", handles(here) == want, handles(here))
    top = mapview.top_of(W, here)
    ids = [i for i, _ in listed(here)]
    nbrs = list(mapview.graph(W).get(top, {}))
    last = max((ids.index(n) for n in nbrs if n in ids), default=-1)
    check(f"...right after the neighbouring places, in one run", ids[last + 1:last + 1 + len(want)] == [i for i, _ in want], ids)
    check(f"...and with ways off, today's list with no handle", listed(here, ways=False) == candidates.places(W, here, "look around")
          and not [i for i, _ in candidates.places(W, here, "look around") if i not in W.places])

# ---- inside most_places: the handles are never cut, the last tiers make room
for here, want in (("trading_square", PARTH), ("riverhaven", RIVERHAVEN)):
    off, on = candidates.places(W, here, "look around"), listed(here)
    most = candidates.I["most_places"]
    check(f"from {here} the list was full before (so the cut is exercised)", len(off) == most, len(off))
    check(f"...with the handles on it is no longer: the handles inside, the last {len(want)} of the rest cut to make room",
          len(on) == most and [x for x in on if x[0] not in W.places] == want and [x for x in on if x[0] in W.places] == off[:most - len(want)],
          (len(on), on[-12:]))

# ---- the class: every top place's handles
tops = [p for p in W.places if not W.places[p].parent and exits.groups(W, p)]
faults = []
for top in tops:
    hs = handles(top)
    ids = [i for i, _ in hs]
    town = W.places[top].name
    leads = {W.places[m["to"]].name for gp in exits.groups(W, top) for m in gp["members"]}
    if len(ids) != len(set(ids)) or any(i in W.places for i in ids):
        faults.append((top, "ids", ids))
    if any(not n.isascii() or any(d in n for d in DASHES) for _, n in hs):
        faults.append((top, "dash or not ASCII", hs))
    if any(lead in n[n.rfind("("):].replace(town, "") for _, n in hs for lead in leads):      # "out of the Willowmead wetlands" names here, not Willowmead
        faults.append((top, "names where a way leads", hs))
    want = sum(sum(1 for m in gp["members"] if m["road"]) + (1 if len(gp["members"]) > 1 or not any(m["road"] for m in gp["members"]) else 0)
               for gp in exits.groups(W, top))
    if len(hs) != want:
        faults.append((top, "count", len(hs), want))
check(f"every top place with ways out ({len(tops)}): one handle per road, one per fork and one per unnamed track; distinct, never a "
      "place's id, ASCII with no dash, and what the engine adds never names where a way leads", tops and not faults, faults[:4])

# ---- interpret(): what the reader is shown, the key off and on
REQ = []


def a_plan(u, k):
    if "repeat_clause" not in k["format"].get("properties", {}):                  # the reading, not the current-input check (c160)
        REQ.append(u)
    return {"actions": stub.plan or [{"kind": "look"}]}
stub.a_ActionPlan = a_plan


def request(ws, text: str, on) -> str:
    stub.plan = [{"kind": "look"}]
    REQ.clear()
    with keyed(on):
        ws.interpret(text)
    return REQ[0] if REQ else ""


def places_block(req: str) -> list:
    return req.split("PLACES", 1)[-1].split("PEOPLE HERE:", 1)[0].splitlines()[1:]


def has_handle(req: str) -> bool:
    return any(s in req for s in ("(a road out of ", "(a way out of ", "; it forks)"))


# Redstone's PLACES for "se pls" as the code before f881 wrote it (no handle, the list not cut): the off arm must be exactly this
TODAY = ["  redstone_inn: the Red Mile Inn (inn)", "  redstone_caravan: the Redstone caravan yard (yard)",
         "  redstone_smithy: the Redstone smithy (smithy)", "  parth: Parth", "  sunspire: Sunspire", "  red_badlands: the red badlands (badlands)",
         "  dustwell: Dustwell", "  frontier_garrison: Frontier Garrison", "  trading_square: the trading square (square, in Parth)",
         "  guild_house: the adventurers' guild house (guild, in Parth)", "  tilted_plough: the Tilted Plough (inn, in Parth)",
         "  parth_temple: the temple of Parth (temple, in Parth)", "  sunspire_guild: the Sunspire guild hall (guild, in Sunspire)",
         "  sunspire_inn: the Shaded Oasis (inn, in Sunspire)", "  sunspire_spice: the Sunspire spice house (shop, in Sunspire)",
         "  sunspire_silk: the Silk Row emporium (shop, in Sunspire)", "  sunspire_caravan: the Sunspire caravan yard (yard, in Sunspire)",
         "  sunspire_curios: the bazaar of lost things (shop, in Sunspire)", "  sunspire_temple: the water temple (temple, in Sunspire)",
         "  garrison_guild: the garrison guild post (guild, in Frontier Garrison)", "  garrison_mess: the Soldiers' Mess (inn, in Frontier Garrison)",
         "  garrison_quartermaster: the quartermaster's tent (shop, in Frontier Garrison)",
         "  garrison_smithy: the siege smithy (smithy, in Frontier Garrison)"]
ws = at("redstone")
off, on = request(ws, "se pls", False), request(ws, "se pls", True)
check("Redstone, the key off: the reader's PLACES are today's, line for line", places_block(off) == TODAY, places_block(off))
check("...no handle anywhere in the request", off and not has_handle(off))
lines = [f"  {i}: {n}" for i, n in REDSTONE]
cut = TODAY.index("  frontier_garrison: Frontier Garrison") + 1
o = off.splitlines()
k = o.index(TODAY[cut - 1]) + 1 if TODAY[cut - 1] in o else 0
check("...the key on: only the handle lines differ, each after the neighbouring places, the rest of the request the same",
      on.splitlines() == o[:k] + lines + o[k:], [l for l in on.splitlines() if l not in o])

# none where a way out is not this place's to offer: a road's stop, a dungeon, a delve, a fight; read for the acting character
check("Redstone, the key on, a plain town: handles shown (the control for what follows)", has_handle(request(ws, "se pls", True)))
was = ws.combat
ws.combat = object()                                   # a fight held by the scene: the reading here is never a way out of town
try:
    check("in a fight: no handle", not has_handle(request(ws, "se pls", True)))
finally:
    ws.combat = was
other = simlib.stood_beside(ws, ws.acting, delve={"dungeon": "d1", "floor": 0, "chamber": 1, "rest": False})
try:
    check("the acting character in a delve (the scene's player not): no handle, by that character's record",
          ws.player.delve is None and not has_handle(request(ws, "se pls", True)))
finally:
    del ws.player_of
ws.player.delve = {"dungeon": "d1", "floor": 0, "chamber": 1, "rest": False}
other = simlib.stood_beside(ws, ws.acting, delve=None)
try:
    check("...and the other way about (the scene's player in a delve, the acting character's record not): handles shown",
          has_handle(request(ws, "se pls", True)))
finally:
    del ws.player_of
    ws.player.delve = None
ws = at("parth", "way_handles_881_stop")
stop = roads.make_stop(ws.world, "parth", "greywood", 0.5, 30, "A cart waits by the way.", "", "A cart by the way")
stop.update(bound="greywood")
ws.player.road = stop
ws.ensure_road_place()
ws.enter(stop["id"])
check("on a road's stop: no handle", not has_handle(request(ws, "go se", True)))
ws.player.road = None
ws.enter("greywood")
check("the Greywood, a wild place (the control): handles shown", has_handle(request(ws, "go se", True)))
ws.world.add_place(Place(id="deep_881", name="The Test Deep (beneath the Greywood)", type="dungeon", region=ws.place.region,
                         connects={"greywood": 10}, biome=ws.place.biome, visible=["Steps lead down into the dark."]), replace=True)
ws.enter("deep_881")
check("in a dungeon: no handle", not has_handle(request(ws, "go se", True)))

# ---- the key on, a reading that names a shown handle leaves by that way (f880), away from Parth
for where, line, dest, shown_line, to in (("riverhaven", "sw pls", "coast_road", "  coast_road: the Coast Road (a road out of Riverhaven, southwest)", "kelpmoor"),
                                          ("redstone", "se pls", "southeast", "  southeast: a track southeast (a way out of Redstone)", "red_badlands")):
    ws = at(where, f"way_handles_881_go_{where}")
    stub.plan = [{"kind": "move", "destination": dest}]
    REQ.clear()
    with keyed(True), contextlib.redirect_stdout(io.StringIO()):          # the game's own panel stays off the report
        ws.play(line)
    check(f"{where}, {line!r}: the reader was shown {dest!r}", REQ and shown_line in REQ[0].splitlines(), REQ[:1])
    check(f"...and its reading, a move to {dest!r}, leaves by that way to {to}", ws.player.location == to, ws.player.location)
stub.plan = [{"kind": "look"}]

# ---- the startup check
with keyed("yes"):
    found = data_check.check()
check("the startup check refuses a key that is not true or false", any("ways_out_shown" in p for p in found), found[:3])
check("...and finds nothing in it as shipped", not any("ways_out_shown" in p for p in data_check.check()))

# ---- the corpus: the thirteen cases the owner ruled (doc 77, Q5), and --ways-out
from tools import interp_eval
CASES = {"go_ne_in_parth_is_the_kings_pass": ("trading_square", "go NE", "kings_pass"),
         "n_up_the_quarry_rd_is_the_old_quarry_road": ("trading_square", "n up the quarry rd", "old_quarry_road"),
         "following_that_track_nw_is_the_way_northwest": ("trading_square", "Follow that track NW out into the woods.", "northwest"),
         "sw_in_riverhaven_is_the_coast_road": ("riverhaven", "sw", "coast_road"),
         "the_lakeshore_rd_is_that_road_at_the_fork": ("riverhaven", "take the lakeshore rd", "lakeshore_road"),
         "go_e_at_redstones_fork_is_the_way_east": ("redstone", "go e", "east"),
         "se_pls_in_redstone_is_the_track_southeast": ("redstone", "se pls", "southeast"),
         "n_in_the_blackpine_forest_is_the_track_north": ("blackpine_forest", "n", "north"),
         "salt_rd_in_kelpmoor_is_the_salt_road": ("kelpmoor", "salt rd", "salt_road"),
         "the_blackpine_rd_from_greyhollow_is_that_road": ("greyhollow", "the blackpine rd", "blackpine_road"),
         "salt_rd_in_redstone_is_the_salt_road_by_name": ("redstone", "salt rd", "the salt road"),
         "walk_to_ironvein_is_the_place_not_the_road": ("trading_square", "walk to Ironvein", "ironvein"),
         "go_to_the_market_is_the_market_not_a_road": ("guild_house", "go to the market", "trading_square")}
cases = interp_eval.load_cases()
by = {c["name"]: c for c in cases}
missing = [n for n, (p, t, d) in CASES.items() if n not in by or (by[n].get("scene") or {}).get("place") != p or by[n]["text"] != t
           or by[n].get("plan") != [{"kind": "move", "destination": d}] or by[n].get("expect") != {"handled_by": "interpret", "moves": [d]}]
check("the thirteen cases are in the corpus: each line, its place, the right reading as its plan, by the reader, moving there",
      not missing, missing)
for n, (p, t, d) in CASES.items():
    offered = [i for i, _ in listed(p, t)]
    if d in W.places:
        check(f"{n}: the right reading is a place, offered with or without the handles", d in offered
              and d in [i for i, _ in candidates.places(W, p, t)])
    elif d in exits.SECTORS or d in W.roads:
        check(f"{n}: the right reading {d!r} is a handle the reader is shown there", d in offered and d not in W.places, offered)
    else:
        why = exits.way_named(W, mapview.top_of(W, p), d)[2]
        check(f"{n}: the right reading {d!r} is no handle there, a road f880 refuses by name", d not in offered
              and why.startswith("The Salt Road does not leave Redstone."), why)
SEEN = []
real_run = interp_eval.Bench.run


def run(self, case, plan=None):
    SEEN.append(candidates.I.get(KEY))
    return real_run(self, case, plan)
interp_eval.Bench.run = run
outs = {}
try:
    for state in (True, False, None):
        SEEN.clear()
        try:
            outs[state] = (interp_eval.evaluate([by[n] for n in CASES if n in by], quiet=True, save="way_handles_881", ways_out=state), list(SEEN))
        except TypeError as e:                         # before f881: no such argument
            outs[state] = ({"wrong": [str(e)], "cases": 0}, [])
finally:
    interp_eval.Bench.run = real_run
check("the thirteen read right offline, each by the reader (no intercept takes one)",
      outs[None][0]["wrong"] == [] and outs[None][0]["cases"] == 13, outs[None][0].get("wrong"))
check("--ways-out on: the key is on for every case of the run, and as data has it after",
      outs[True][1] == [True] * 13 and outs[True][0]["wrong"] == [] and candidates.I.get(KEY) is SHIPPED, outs[True][1])
check("--ways-out off: off for every case; unset: as data has it", outs[False][1] == [False] * 13 and outs[None][1] == [SHIPPED] * 13,
      (outs[False][1], outs[None][1]))
ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--ways-out", "on", "--only", ",".join(CASES)], capture_output=True, text=True,
                     encoding="utf-8")
check("the tool takes --ways-out on, says so, and reads the thirteen right", ran.returncode == 0 and "13/13 right" in ran.stdout
      and "ways out shown to the reader: on" in ran.stdout, (ran.returncode, ran.stdout[-400:], ran.stderr[-400:]))

GAME["g"].close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
