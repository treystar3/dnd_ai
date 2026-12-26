"""(f884) Behind its own key, the exit shortcut stands aside and the reader reads every leaving line (docs/design/77_engine_fault_fixes.md,
fault 4; found by c248). The exit intercept read the whole line before the reader and left at once, so "Buy a torch and light it, then
head down the salt road" never bought or lit the torch, "Take both things lying there and leave for the southeast" never picked them up,
and in Frostholm "take the north rd" left north by the Cloud Stair though the North Road leaves south. No fact the engine holds tells a
line of one act from a line of several before it is read; only the reader can, and with f880 a reading's move to a way out leaves as the
shortcut did. With data/rules/interpret.yaml exit_shortcut_aside on, the exit row and the hire's late row (a line said to a hire only by
f841's forms, the owner's Q13) take no line; Maren's rows stay (the owner, 2026-12-06: no model read added for each line typed while she
is beside the player, the decision of 2026-11-24); exit_request itself, and the pane's #goroad, are untouched.
Held here, the class away from the found towns first (Riverhaven, Redstone, Frostholm), the found lines of Parth and the Greywood last:
the key ships off and with it off the shortcut takes what it took; with it on no intercept takes a leaving line, a stubbed reading of
each line of several acts runs its steps in order and leaves last (a second character standing beside the first, untouched), "take
the north rd" read as the North Road leaves south, "Thanks Bram, off to the north gate" read as a word then a move does the word first,
then the move; Maren's rows still take a line said to her while she walks with them (the leaving in it lost, the cost the owner
accepted); a row before the exit (a hire spoken to by name) still takes its line, exit_request called directly still leaves and
refuses, and #goroad ends where it did; the startup check refuses the key on while ways_out_shown is off, and a name in
scenes/intercepts.py ASIDE that is no row; tools/interp_eval.py --exit-aside sets the key (and ways_out_shown) for a run, the corpus's
cases tied to the key read right both ways, the four lines the owner ruled (Q16) among them, and with the key off today's stage is
held out of the count and listed with what the shortcut did.
Run: python tools/sim/exit_aside_884_test.py"""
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
config.AUDIT_ENABLED = False                          # the reading is the plan the stub hands over: what the engine does with it is the point
from engine import candidates, data_check
import scenes.road_actions as ra

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


ra.R["chance_per_leg"] = 0                            # no road events: where a line ends, and in what order, is the point
KEY, WAYS = "exit_shortcut_aside", "ways_out_shown"
SHIPPED = candidates.I.get(KEY, "absent")
WAYS_SHIPPED = candidates.I.get(WAYS, "absent")                # f881's own key, as data ships it: read, never assumed
check("the key ships off, in the data file", SHIPPED is False
      and "\nexit_shortcut_aside: false" in Path("data/rules/interpret.yaml").read_text(encoding="utf-8"), SHIPPED)


def keyed(aside, ways=None):
    """The key (and ways_out_shown, which it needs: with it unless said) set for a block, and put back as they were."""
    class Keyed:
        def __enter__(self):
            self.was = {k: (k in candidates.I, candidates.I.get(k)) for k in (KEY, WAYS)}
            candidates.I[KEY] = aside
            candidates.I[WAYS] = aside if ways is None else ways
        def __exit__(self, *a):
            for k, (had, was) in self.was.items():
                if had:
                    candidates.I[k] = was
                else:
                    candidates.I.pop(k, None)
    return Keyed()


def played(where: str, line: str, plan: list, aside, name: str, ground=(), hire=False, second=False, maren=False) -> dict:
    """One line through the game's own turn on a fresh save, the reader stubbed with `plan`: which intercept took it, what ran in what
    order (the steps before a leaving recorded, a word to a hire or to Maren too, a pick-up done for real), where the character ends and
    what was asked. `second`: a second character stands beside the first (simlib.stood_beside), both here at once. `maren`: she walks
    with them (the hunt)."""
    g = simlib.campaign(name, seed=5, location=where, minutes=600)
    ws = g.scene
    ws.enter(where)
    beside = before = None
    if second:
        beside = simlib.stood_beside(ws, "second")
        first = ws.player
        ws.characters = lambda: [first.character, beside.character]
        before = (beside.location, len(beside.character.inventory), 2)
    took, order, talked = [], [], []
    if maren:
        from engine import mentor as _mentor
        ws.player.mentor.pop("never", None)
        _mentor.set_stage(ws.player, "hunt")
        ws.mentor_talk = lambda text, who="": (talked.append(("Maren", text)), order.append(("talk", "Maren")))
    real_took = ws.took
    ws.took = lambda text, by: (took.append(by), real_took(text, by))[1]
    for k in ("buy", "sell", "use"):
        setattr(ws, f"on_{k}", lambda intent, text, *a, k=k, **kw: order.append((k, intent.item or intent.ware)))
    real_pick = ws.on_pick_up
    ws.on_pick_up = lambda intent, text, *a, **kw: (order.append(("pick_up", intent.item)), real_pick(intent, text, *a, **kw))[1]
    real_leave = type(ws).leave_by

    def leave_by(gp, text, member=None):
        order.append(("leave", gp["dir"], (member or {}).get("to") or (gp["members"][0]["to"] if len(gp["members"]) == 1 else None)))
        return real_leave(ws, gp, text, member)
    ws.leave_by = leave_by
    if ground:
        from engine import inventory as inv, items
        ps = ws.store.load_place(where)
        for spec in ground:
            inv.leave_on_ground(ps, inv.make_good(spec, 1) if spec in inv.GOODS else items.make(spec, "common", 5), ws.minutes)
        ws.store.save_place(ps)
    if hire:
        ws.player.party = [{"id": "h0", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "people": "human", "said": []}]
        ws.player.party_mode = "with"
        ws.hire_talk = lambda m, t, **k: (talked.append((m["name"], t)), order.append(("talk", m["name"])))
        ws._hire_last = None
    stub.plan = plan
    m0 = ws.minutes
    with keyed(aside) if aside is not None else contextlib.nullcontext(), contextlib.redirect_stdout(io.StringIO()):
        ws.play(line)
    q = ws.store.load_question() or {}
    out = {"took": took, "order": order, "loc": ws.player.location, "asked": q.get("kind", ""), "talked": talked, "acting": ws.acting,
           "pack": sorted(i.name for i in ws.player.character.inventory), "minutes": ws.minutes - m0,
           "beside": (ws.player_of("second").location, len(ws.player_of("second").character.inventory), len(ws.characters()))
           if beside is not None else None, "beside_before": before}
    g.close()
    stub.plan = [{"kind": "look"}]
    return out


def leaves_last(label: str, r: dict, steps: list, way: tuple) -> None:
    check(f"{label}: no intercept took it, its steps ran in the order read, and it left last by {way}",
          r["took"] == [] and r["order"] == steps + [way] and r["loc"] == way[2], r)


# ---- with the key off, nothing changes: the shortcut takes the line whole, as before (today's stage, not right)
r = played("riverhaven", "sell the pelts to the hunter and head out on the river road",
           [{"kind": "sell", "item": "dire wolf pelt"}, {"kind": "move", "destination": "river_road"}], None, "exit_aside_884_off_river")
check("key off, Riverhaven: the shortcut takes 'sell the pelts ... and head out on the river road' whole and leaves west; the sale never runs",
      r["took"] == ["exit"] and r["order"] == [("leave", "west", "willowmead")] and r["loc"] == "willowmead", r)
r = played("frostholm", "take the north rd", [{"kind": "move", "destination": "north_road"}], None, "exit_aside_884_off_frost")
check("key off, Frostholm: 'take the north rd' is the shortcut's, north by the Cloud Stair (today's stage)",
      r["took"] == ["exit"] and r["order"] == [("leave", "north", "hrimgard")], r)
r = played("trading_square", "Thanks Bram, that was close", [{"kind": "look"}], None, "exit_aside_884_off_late", hire=True)
check("key off: a thanks to a hire by f841's forms alone is the late row's (hire_late)", r["took"] == ["hire_late"], r)

# ---- with the key on: Riverhaven, Redstone and Frostholm
r = played("riverhaven", "sell the pelts to the hunter and head out on the river road",
           [{"kind": "sell", "item": "dire wolf pelt"}, {"kind": "move", "destination": "river_road"}], True, "exit_aside_884_river")
leaves_last("key on, Riverhaven, 'sell the pelts to the hunter and head out on the river road'", r, [("sell", "dire wolf pelt")],
            ("leave", "west", "willowmead"))
r = played("riverhaven", "sell the pelts to the hunter and head out on the river road",
           [{"kind": "sell", "item": "dire wolf pelt"}, {"kind": "move", "destination": "river_road"}], True, "exit_aside_884_second", second=True)
leaves_last("key on, the same line with a second character standing beside the first (stood_beside, both here at once)", r,
            [("sell", "dire wolf pelt")], ("leave", "west", "willowmead"))
check("...the first, the acting one, left; the second, by its own id, stands where it stood with what it carried",
      r["acting"] != "second" and r["beside_before"] == ("riverhaven", r["beside_before"][1], 2) and r["beside"] == r["beside_before"],
      (r["acting"], r["beside_before"], r["beside"]))
r = played("redstone", "Buy two torches and head out west",
           [{"kind": "buy", "ware": "torch", "count": 2}, {"kind": "move", "destination": "west"}], True, "exit_aside_884_red")
leaves_last("key on, Redstone, 'Buy two torches and head out west'", r, [("buy", "torch")], ("leave", "west", "parth"))
r = played("frostholm", "take the north rd", [{"kind": "move", "destination": "north_road"}], True, "exit_aside_884_frost")
check("key on, Frostholm: 'take the north rd' read as the North Road leaves south by it, never north by the Cloud Stair",
      r["took"] == [] and r["order"] == [("leave", "south", "lethoria")] and r["loc"] == "lethoria", r)
r = played("frostholm", "Buy a torch, then take the Weather Road",
           [{"kind": "buy", "ware": "torch"}, {"kind": "move", "destination": "weather_road"}], True, "exit_aside_884_frost_two")
leaves_last("key on, Frostholm, 'Buy a torch, then take the Weather Road'", r, [("buy", "torch")], ("leave", "west", "whitehaven"))

# ---- the hire's late row stands aside too (Q13); Maren's rows stay; a row before the exit still takes its line
r = played("trading_square", "Thanks Bram, off to the north gate",
           [{"kind": "talk", "target": "hire:h0", "speech": "Thanks, Bram."}, {"kind": "move", "destination": "north"}], True,
           "exit_aside_884_bram", hire=True)
check("key on, 'Thanks Bram, off to the north gate' read as a word to him then a move: the word first (he is answered), then the move "
      "(the north road's fork walked to and asked)", r["took"] == [] and [n for n, _ in r["talked"]] == ["Bram Voss"]
      and r["order"] == [("talk", "Bram Voss"), ("leave", "north", None)] and r["asked"] == "fork", r)
r = played("trading_square", "Thanks Bram, that was close", [{"kind": "talk", "target": "hire:h0", "speech": "Thanks, Bram, that was close."}],
           True, "exit_aside_884_late", hire=True)
check("key on: a thanks to a hire by f841's forms alone goes to the reader, not the late row", r["took"] == [] and r["talked"], r)
r = played("trading_square", "Bram, how are you holding up?", [{"kind": "look"}], True, "exit_aside_884_hire", hire=True)
check("key on: a hire spoken to by name is still the hire row's (a row before the exit stays)", r["took"] == ["hire"] and r["talked"], r)
for line in ("Thanks Maren!", '"Thanks Maren!"'):
    r = played("trading_square", line, [{"kind": "look"}], True, f"exit_aside_884_maren_{len(line)}", maren=True)
    check(f"key on, Maren walking with them: {line!r} is still her late row's (her rows stay)",
          r["took"] in (["mentor_named_late"], ["mentor_quoted_late"]) and r["talked"], r)
r = played("trading_square", "Thanks Maren, off to the north gate",
           [{"kind": "talk", "target": "maren", "speech": "Thanks, Maren."}, {"kind": "move", "destination": "north"}], True,
           "exit_aside_884_maren_leave", maren=True)
check("key on, Maren walking with them: 'Thanks Maren, off to the north gate' is her late row's talk and the leaving is lost (the cost "
      "the owner accepted)", r["took"] == ["mentor_named_late"] and r["order"] == [("talk", "Maren")] and not r["asked"], r)
r = played("trading_square", "Thanks Maren, off to the north gate", [], None, "exit_aside_884_maren_leave_off", maren=True)
check("...with the key off the shortcut takes it and leaves, as before", r["took"] == ["exit"] and r["order"] == [("leave", "north", None)], r)

# ---- exit_request itself and the pane's button are untouched
g = simlib.campaign("exit_aside_884_direct", seed=5, location="redstone", minutes=600)
ws = g.scene
ws.enter("redstone")
NORTH = ("No road leads north from here. Roads out of here: east (the well road), southeast (a track southeast), "
         "south (the frontier road), west (the red road).")
with keyed(True):
    shown.clear()
    took = ws.exit_request("head north")
    refused = [t for k, t in shown if k == "note"][-1:]
    went = ws.exit_request("head west")
check("key on, exit_request called directly still refuses 'head north' in Redstone with the road list", took and refused == [NORTH], refused)
check("...and still leaves by 'head west' (the Red Road to Parth)", went and ws.player.location == "parth", ws.player.location)
g.close()


def button(aside, name):
    g = simlib.campaign(name, seed=5, location="redstone", minutes=600)
    ws = g.scene
    ws.enter("redstone")
    m0 = ws.minutes
    with keyed(aside) if aside is not None else contextlib.nullcontext(), contextlib.redirect_stdout(io.StringIO()):
        ws.play("#goroad west")
    out = (ws.player.location, ws.minutes - m0)
    g.close()
    return out
off_, on_ = button(None, "exit_aside_884_button_off"), button(True, "exit_aside_884_button_on")
check("#goroad west ends where it did, in the same minutes, with the key on", off_ == on_ and off_[0] == "parth", (off_, on_))

# ---- the startup check
with keyed(True, ways=False):
    found = data_check.check()
check("the startup check refuses the key on while ways_out_shown is off", any(KEY in p and WAYS in p for p in found), [p for p in found if KEY in p][:2])
with keyed(True):
    both = data_check.check()
check("...and takes it with ways_out_shown on", not any(KEY in p for p in both), [p for p in both if KEY in p][:2])
with keyed("yes", ways=False):
    odd = data_check.check()
check("...refuses a key that is not true or false", any(KEY in p for p in odd))
check("...and finds nothing in it as shipped", not any(KEY in p for p in data_check.check()))
from scenes import intercepts
from scenes.world import WorldScene
check("the rows that stand aside are the exit and the hire's late row; Maren's rows are not among them",
      intercepts.ASIDE == ("exit", "hire_late"), intercepts.ASIDE)
check("...each a row of the table: the startup guard finds nothing as shipped", not [p for p in intercepts.problems(WorldScene) if "aside" in p])
was_aside = intercepts.ASIDE
intercepts.ASIDE = was_aside + ("exit_renamed_884",)
try:
    renamed = [p for p in intercepts.problems(WorldScene) if "exit_renamed_884" in p]
finally:
    intercepts.ASIDE = was_aside
check("...and reports a name in ASIDE that is no row (a row renamed would no longer stand aside)", len(renamed) == 1, renamed)

# ---- the found lines of the c248 study, last: Parth and the Greywood
r = played("trading_square", "Buy a torch and light it, then head down the salt road",
           [{"kind": "buy", "ware": "torch"}, {"kind": "use", "item": "torch"}, {"kind": "move", "destination": "salt_road"}], True,
           "exit_aside_884_parth")
leaves_last("key on, Parth, 'Buy a torch and light it, then head down the salt road'", r, [("buy", "torch"), ("use", "torch")],
            ("leave", "southeast", "kelpmoor"))
BOTH = "Take the shortsword and the rope lying there and leave for the southeast"
PLAN = [{"kind": "pick_up", "item": "shortsword"}, {"kind": "pick_up", "item": "rope"}, {"kind": "move", "destination": "southeast"}]
r = played("greywood", BOTH, PLAN, True, "exit_aside_884_grey", ground=("shortsword", "rope"))
leaves_last(f"key on, the Greywood, {BOTH!r}", r, [("pick_up", "shortsword"), ("pick_up", "rope")], ("leave", "southeast", "parth"))
check("...and both things are in the pack when it leaves", {"rope", "shortsword"} <= {p.split(" (")[0].split()[-1] for p in r["pack"]}, r["pack"])
r = played("greywood", "Take both things lying there and leave for the southeast", PLAN, True, "exit_aside_884_grey_unnamed", ground=("shortsword", "rope"))
check("...the found line names neither thing, so B3's words rule (c307) takes none and the leaving waits with it",
      r["took"] == [] and r["order"] == [("pick_up", "shortsword")] and r["loc"] == "greywood" and not r["pack"], r)
r = played("greywood", "Take both things lying there and leave for the southeast", [], None, "exit_aside_884_grey_off", ground=("shortsword", "rope"))
check("key off, the Greywood: the shortcut leaves at once and nothing is picked up (today's stage)",
      r["took"] == ["exit"] and r["order"] == [("leave", "southeast", "parth")], r)

# ---- the corpus, tied to the key, and tools/interp_eval.py --exit-aside
from tools import interp_eval
cases = interp_eval.load_cases()
by = {c["name"]: c for c in cases}
NEW = {"buying_a_torch_lighting_it_then_the_salt_road_runs_in_order": ("trading_square", "Buy a torch and light it, then head down the salt road",
                                                                       ["buy", "use", "move"], ["salt_road"], ["kelpmoor"]),
       "taking_both_things_then_leaving_southeast_runs_in_order": ("greywood", "Take both things lying there and leave for the southeast",
                                                                   ["pick_up", "pick_up", "move"], ["southeast"], ["parth"]),
       "take_the_north_rd_in_frostholm_is_the_north_road": ("frostholm", "take the north rd", ["move"], ["north_road"], ["hrimgard"]),
       "selling_pelts_then_the_river_road_runs_in_order": ("riverhaven", "sell the pelts to the hunter and head out on the river road",
                                                           ["sell", "move"], ["river_road"], ["willowmead"])}
SHORTCUT = {"a_road_by_name_is_the_way_out": ["kings_road"], "a_gate_by_direction_is_the_way_out": ["north"],
            "goodbye_said_then_a_gate_taken_is_the_way_out": ["north"], "a_hire_thanked_on_the_way_out_is_the_leaving": ["north"]}
LATE = "a_hire_thanked_without_a_comma_is_theirs_late"
MAREN = ("maren_thanked_without_a_comma_is_hers_late", "maren_thanked_in_quotes_without_a_comma_is_hers_late")
MAREN_LEAVING = "maren_thanked_on_the_way_out_is_the_leaving"
wrong_new = [n for n, (p, t, kinds, moves, today) in NEW.items() if n not in by or by[n]["scene"].get("place") != p or by[n]["text"] != t
             or [s["kind"] for s in by[n].get("plan") or []] != kinds or (by[n].get("expect") or {}).get("handled_by") != "interpret"
             or by[n]["expect"].get("kinds") != kinds or by[n]["expect"].get("moves") != moves
             or by[n].get("shortcut") != {"handled_by": "exit", "moves": today}]
check("the four lines the owner ruled (Q16) are in the corpus: the right reading as the plan, by the reader in that order, and today's "
      "stage with the key off as `shortcut`", not wrong_new, wrong_new)
wrong_five = [n for n, moves in SHORTCUT.items() if n not in by or (by[n].get("expect") or {}).get("handled_by") != "exit"
              or (by[n].get("aside") or {}).get("handled_by") != "interpret" or by[n]["aside"].get("moves") != moves
              or [s.get("destination") for s in by[n].get("plan") or [] if s["kind"] == "move"] != moves]
check("four of the five the shortcut takes today keep it with the key off, and read as the reader's move to the way with it on (`aside`)",
      not wrong_five, wrong_five)
late = by.get(LATE) or {}
check("the hire's late thanks is the reader's talk to him with the key on (`aside`), its right reading the plan",
      late.get("plan") == [{"kind": "talk", "target": "hire:h0", "speech": "Thanks, Bram, that was close."}]
      and late.get("aside") == {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "hire:h0"}}, (late.get("plan"), late.get("aside")))
check("Maren's two late cases carry no `aside`: her rows take them with the key on as with it off",
      all(n in by and "aside" not in by[n] for n in MAREN), [by.get(n, {}).get("aside") for n in MAREN])
leaving = by.get(MAREN_LEAVING) or {}
check("(f884) at the board, where she does not walk with them, her thanks on the way out is the owner's reading with the key on: a "
      "talk to Maren, then the move north",
      leaving.get("plan") == [{"kind": "talk", "target": "maren", "speech": "Thanks, Maren."}, {"kind": "move", "destination": "north"}]
      and leaving.get("aside") == {"handled_by": "interpret", "kinds": ["talk", "move"], "moves": ["north"]}, (leaving.get("plan"), leaving.get("aside")))
raw = Path("data/replay/interp_cases.yaml").read_text(encoding="utf-8")
block = raw[raw.find(f"- name: {MAREN_LEAVING}"):][:600]
check("...and 'Thanks Maren, off to the north gate' says in an (f884) line what the key on costs while she walks with them",
      "\n  # (f884) key on: while she walks with them her late row takes this as a talk and the leaving is lost" in block, block[:300])
check("the corpus has no problem", interp_eval.problems(cases) == [], interp_eval.problems(cases)[:3])
TIED = [by[n] for n in list(NEW) + list(SHORTCUT) + [LATE] + list(MAREN) if n in by]
SEEN = []
real_run = interp_eval.Bench.run


def run(self, case, plan=None):
    out = real_run(self, case, plan)
    SEEN.append((case["name"], out.get("aside"), candidates.I.get(WAYS)))
    return out
interp_eval.Bench.run = run
outs = {}
try:
    for state in (True, False, None):
        SEEN.clear()
        try:
            outs[state] = (interp_eval.evaluate(TIED, quiet=True, save="exit_aside_884", exit_aside=state), list(SEEN))
        except TypeError as e:                         # before f884: no such argument
            outs[state] = ({"wrong": [str(e)], "cases": 0, "shortcut_took": []}, [])
finally:
    interp_eval.Bench.run = real_run
on, off, unset = outs[True][0], outs[False][0], outs[None][0]
check("--exit-aside on: every tied case reads right, none taken by the exit or the hire's late row, Maren's by hers, ways_out_shown on for each",
      on["wrong"] == [] and on["cases"] == len(TIED) and all(a is True and w is True for _, a, w in outs[True][1]), (on.get("wrong"), outs[True][1][:3]))
held = {t["name"]: t for t in off.get("shortcut_took") or [] if isinstance(t, dict)}
check("--exit-aside off: the rest as today, right; the four judged on today's stage and held out of the count",
      off["wrong"] == [] and sorted(held) == sorted(NEW) and off["cases"] == len(TIED) - len(NEW), (off.get("wrong"), off.get("shortcut_took")))
check("...each listed with what the shortcut did, so a measure counts it in both arms",
      all(held[n]["handled_by"] == "exit" and held[n]["moves"] == today and held[n]["kinds"] == []
          for n, (_, _, _, _, today) in NEW.items() if n in held), held)
check("unset, offline: as data has it, but a case right only with the key on is read with it on (as the fight's zone key, f819): all "
      "counted, all right", unset["wrong"] == [] and unset["cases"] == len(TIED) and not unset.get("shortcut_took")
      and {n for n, a, _ in outs[None][1] if a} == set(NEW), (unset.get("wrong"), outs[None][1]))
check("...and both keys are as data has them after", candidates.I.get(KEY) is SHIPPED and candidates.I.get(WAYS) is WAYS_SHIPPED,
      (candidates.I.get(KEY), candidates.I.get(WAYS), WAYS_SHIPPED))
ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--exit-aside", "on", "--only", ",".join(c["name"] for c in TIED)],
                     capture_output=True, text=True, encoding="utf-8")
check("the tool takes --exit-aside on, says it sets ways_out_shown on with it, and reads the tied cases right",
      ran.returncode == 0 and f"{len(TIED)}/{len(TIED)} right" in ran.stdout and "exit shortcut aside: on" in ran.stdout
      and "ways_out_shown on with it" in ran.stdout, (ran.returncode, ran.stdout[-500:], ran.stderr[-300:]))
ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--exit-aside", "on", "--ways-out", "off", "--only", "take_the_north_rd"],
                     capture_output=True, text=True, encoding="utf-8")
check("...and refuses --exit-aside on with --ways-out off, as the startup check does", ran.returncode != 0 and KEY in (ran.stdout + ran.stderr),
      (ran.returncode, ran.stdout[-300:], ran.stderr[-300:]))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
