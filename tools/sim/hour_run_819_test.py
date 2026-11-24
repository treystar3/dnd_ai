"""(f819) The hour's runner (tools/hour_run.py, docs/design/42 row 3b) and the fight's reading sent on to the model (tools/interp_eval.py --live).

The runner plays a script of typed lines through the real turn (tools/nightrun.py's Run and the scripted bot are what types and records), in
segments, each from its own start: the first from a seed at level 1 (the tutorial plays), a later one from a kept save copied to scratch.
Held here, on the stand-in model, with the lines taken word for word from the reading corpus (data/replay/interp_cases.yaml):
- the script is checked when it is read, in words: a line with no expected reading, a switch key the game's data does not hold, a segment
  with neither a seed nor a save (or both), a save that does not exist, a fact or an expect key the runner cannot read from a played turn;
- a segment plays from a level 1 start with the tutorial, each line's reading is read from the turn's own row and judged by the corpus's
  expect grammar (the misreads counted by kind, no judge), and a segment's end state is kept as a save the next segment starts from, copied
  to a scratch of its own that the kept file never changes;
- a run is thrown out, and said to be, when it did not begin from the expected state (the facts, or the state hash and the tables that
  differ) or left the route after a line (where, what was expected, what was found); the lines after the break are not played or counted;
- a pair is the same segment with a data key flipped in memory for the arm: off, on, off, on; the key is as it was after, an arm that
  failed included; a pair with an arm thrown out is rejected, and counted and said so, and its lines are in no count;
- every arm has its own saves and logs, nothing is written under the repository's saves/, logs/ or data/measured, and an output
  folder inside them is refused;
- (interp_eval) --live sends a fight's line to the model as a line's: the fight's request goes out (the zone offered with the key on), the
  case is judged on what the engine made of the answer and counted by kind, a wrong or unusable answer counts wrong, no case is set aside.
Run: python tools/sim/hour_run_819_test.py"""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import types
from pathlib import Path
import atexit
for _name in ("MERAVIA_SAVES", "MERAVIA_LOGS"):
    if not os.environ.get(_name):                       # a run by hand: the interp_eval section's saves and logs are the test's own, never the checkout's
        os.environ[_name] = tempfile.mkdtemp(prefix=_name.lower() + "_")
        atexit.register(shutil.rmtree, os.environ[_name], True)
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
import yaml
from llm import backend

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

ROOT = Path(__file__).resolve().parents[2]
CASES = {c["name"]: c for c in yaml.safe_load((ROOT / "data" / "replay" / "interp_cases.yaml").read_text(encoding="utf-8"))}


WORK = Path(tempfile.mkdtemp(prefix="hour_run_819_"))                    # outside the repository
atexit.register(shutil.rmtree, WORK, True)
import hour_run
# ---------------------------------------------------------------- the repository's own folders are never written
# An audit hook sees every write this process makes under them while it is on, so a test running beside this one (the suite runs several,
# and some write there themselves) is never taken for it.
OWNERS = [os.path.normcase(str((ROOT / f).resolve())) for f in hour_run.OWNER]
WATCH = {"on": False, "hits": []}
def under(a):
    try:
        full = os.path.normcase(os.path.abspath(os.fsdecode(a)))
    except (TypeError, ValueError):
        return False
    return any(full == o or full.startswith(o + os.sep) for o in OWNERS)
def watcher(event, args):
    if not WATCH["on"]:
        return
    if event == "open":
        mode, flags = (args[1] if len(args) > 1 else None), (args[2] if len(args) > 2 else 0)
        writes = any(c in mode for c in "wax+") if isinstance(mode, str) else bool(isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC))
        if writes and under(args[0]):
            WATCH["hits"].append((event, str(args[0])))
    elif event in ("os.mkdir", "os.rmdir", "os.remove", "os.rename", "os.replace", "shutil.copyfile", "shutil.copytree", "shutil.rmtree", "shutil.move", "sqlite3.connect"):
        for a in args[:2]:
            if isinstance(a, (str, bytes, os.PathLike)) and under(a):
                WATCH["hits"].append((event, str(a)))
sys.addaudithook(watcher)
WATCH["on"] = True
watcher("open", (str(ROOT / "logs" / "x"), "w", 0))
watcher("open", (str(ROOT / "logs" / "x"), "r", 0))
watcher("os.mkdir", (str(WORK / "x"),))
check("(the watcher sees a write under the owner's folders, and neither a read of them nor a write elsewhere)", len(WATCH["hits"]) == 1, WATCH["hits"])
WATCH["hits"].clear()


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


# ---------------------------------------------------------------- interp_eval: a fight's reading goes to the model (row 3b)
from tools import interp_eval

def fight(name, text, plan, expect, foes, allies=(), zones=None, edges=None, **more):
    f = {"foes": foes, "allies": list(allies), "player_zone": "a"}
    if zones:
        f.update(zones=zones, edges=edges or [])
    return {"name": name, "text": text, "scene": {"place": "south_fields", "fight": f}, "plan": plan, "expect": {"handled_by": "fight", **expect}, **more}

WOLVES = [{"id": f"e{i}", "creature": "wolf", "name": f"wolf {i}", "zone": "a"} for i in (1, 2, 3)]
RISE = {"zones": [{"id": "a", "name": "a small clearing"}, {"id": "r", "name": "a rocky rise", "tags": ["elevated"]}], "edges": [["a", "r", "climb"]]}
KR = [{"id": "kennard", "name": "Kennard Holt", "role": "fighter"}]
fx_zone = fight("fx_zone", "I go up onto the rise.", {"kind": "move", "move": "high_ground", "target": "e1", "zone": "r"},
                {"kinds": ["move"], "first": {"zone": "r"}}, WOLVES[:1], **RISE)
fx_guard = fight("fx_guard", "I guard.", {"kind": "defend"}, {"kinds": ["defend"]}, WOLVES[:1], KR)
fx_aim = fight("fx_aim", "I attack wolf 2.", {"kind": "attack", "target": "e2"}, {"kinds": ["attack"], "first": {"target": "e2"}}, WOLVES)
fixtures = [fx_zone, fx_guard, fx_aim]
check("the fight fixtures are well formed", interp_eval.problems(fixtures) == [], interp_eval.problems(fixtures))

asked = []
answers = {}
def model(**k):
    title = (k.get("format") or {}).get("title")
    text = k["messages"][-1]["content"]
    asked.append({"title": title, "text": text, "zones": ((k.get("format") or {}).get("properties", {}).get("zone") or {}).get("enum")})
    typed = (re.search(r'PLAYER TYPED: "(.*)"', text) or [None, None])[1]            # a line that gives an order is read for the player's own part only
    for line, out in answers.items():
        if line in text or (typed and typed in line):
            reply = out if isinstance(out, str) else json.dumps(out)
            return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=reply))
    return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=json.dumps({"actions": [{"kind": "look"}]})))

def live(cs, **k):
    return quiet(interp_eval.evaluate, cs, live=True, save="hour_run_819", source=backend.StandIn(chat=model, name="the model"), **k)

for c in fixtures:
    answers[c["text"]] = c["plan"]
asked.clear()
got = live(fixtures, zone_key=True)
check("--live with the key on: a fight's lines are read by the model, none set aside, each counted by kind, the one that names a zone in its own group",
      got["cases"] == 3 and got["by_kind"].get("fight") == "2/2" and got["by_kind"].get("fight:zone") == "1/1" and got["wrong"] == [] and got["not_offered"] == []
      and got["zone_key"] is True and "unread" not in got, (got["by_kind"], got["wrong"], got.get("not_offered")))
check("...the fight's request really went out: the fight's reader's title, the line typed, and with the key on the zones offered",
      [a["title"] for a in asked].count("CombatIntent") == 3 and "ActionPlan" not in {a["title"] for a in asked}
      and any("I go up onto the rise." in a["text"] for a in asked) and any(a["zones"] and "r" in a["zones"] and "" in a["zones"] for a in asked)
      and any("a rocky rise" in a["text"] for a in asked), asked[:2])
asked.clear()
got = live(fixtures)
printed = io.StringIO()
with contextlib.redirect_stdout(printed):
    got = interp_eval.evaluate(fixtures, live=True, save="hour_run_819", source=backend.StandIn(chat=model, name="the model"))
check("...with the key as data has it (off) the case that names a zone is not offered: held out of the pass rate and said so, never counted wrong, never sent",
      got["not_offered"] == ["fx_zone"] and got["zone_key"] is False and got["cases"] == 2 and got["wrong"] == [] and "fight:zone" not in got["by_kind"]
      and "not offered with the key off: 1" in printed.getvalue() and "I go up onto the rise." not in " ".join(a["text"] for a in asked[-2:]), (got["not_offered"], got["cases"], printed.getvalue()[-200:]))
answers[fx_guard["text"]] = {"kind": "flee"}
got = live(fixtures, zone_key=True)
check("...a wrong reading is judged on what the engine made of it: the guard read as a flight is wrong, the others still right",
      got["wrong"] == ["fx_guard"] and got["by_kind"]["fight"] == "1/2" and got["by_kind"]["fight:zone"] == "1/1", (got["wrong"], got["by_kind"]))
answers[fx_guard["text"]] = "this is not an answer at all"
got = live(fixtures, zone_key=True)
check("...an unusable answer counts wrong as the model's failure and the run goes on to the next case",
      got["wrong"] == ["fx_guard"] and got["model_failed"] == 1 and got["by_kind"]["fight"] == "1/2", (got["wrong"], got["model_failed"]))
answers[fx_guard["text"]] = {"kind": "flee"}
marked = dict(fx_guard, name="fx_guard_marked", misread={"reading": {"kind": "flee"}, "record": "account", "seen": "a synthetic account"})
check("a fight's recorded misread is one intent, and the fixture is well formed", interp_eval.problems([marked]) == [], interp_eval.problems([marked]))
got = live([marked], zone_key=True)
check("...live it is counted on what the model returned: the same wrong reading again is still misread",
      [(s["name"], s["how"]) for s in got["known_misreads"]["still"]] == [("fx_guard_marked", "again")] and got["known_misreads"]["right"] == [], got["known_misreads"])
answers[fx_guard["text"]] = {"kind": "defend"}
got = live([marked], zone_key=True)
check("...and read right when the model returns the case's own reading", got["known_misreads"] == {"still": [], "right": ["fx_guard_marked"]}, got["known_misreads"])
RULES = __import__("engine.combat", fromlist=["x"]).RULES
check("the zone key is as data had it after a live run", RULES.get("move_names_zone") is False, RULES.get("move_names_zone"))
import live_gate
import interp_eval as plain                                   # the module live_gate imports (tools/ on the path), as it reads the corpus
was_load = plain.load_cases
with contextlib.redirect_stdout(io.StringIO()):
    plain.load_cases = lambda *a: [dict(c) for c in fixtures]
    try:
        gate = live_gate.reading(live=True, source=backend.StandIn(chat=model, name="the model"), n=3)
    finally:
        plain.load_cases = was_load
check("live_gate's reading reads the fight cases like any other, leaves the zone case out with the key off and says which state the key was in",
      gate["cases"] == 2 and "unread_fights" not in gate and "fight" in gate["by_kind"] and gate["not_offered"] == 1 and gate["zone_key"] is False, gate)
text = live_gate.report({"reading": gate, "inventions": {"passages_checked": 0, "phantoms": 0, "phantoms_per_100": None, "passages_shown": 0, "unknown_names": 0,
                        "unknown_names_per_100": None, "examples": []},
                        "speech": {"spoken_checked": 0, "stiff": 0, "stiff_sent_back_share": None, "leaks": None},
                        "time": {"inputs": 0, "median_seconds": None, "p95_seconds": None, "by_shape": {}, "over_limit": 0, "limit_seconds": 60.0, "stand_ins": 0, "model_failed": 0}},
                       [], {}, {"date": "x", "mode": "x", "model": "x"})
check("...and its report says how many fight cases that name a zone were not offered, and has no line about cases not read", "Not offered with the key off: 1" in text
      and "not read by the model" not in text, text[:300])
PENDING = Path("data/replay/interp_cases_pending.yaml")
if PENDING.exists():
    pend = [c for c in interp_eval.load_cases(PENDING) if interp_eval.fight_case(c)]
    answers.clear()
    for c in pend:
        answers[c["text"]] = c["plan"]
    asked.clear()
    got = live(pend, zone_key=True)
    check(f"the pending file's {len(pend)} fight lines, each answered with its own reading, go to the model and read right", len(pend) >= 1 and got["cases"] == len(pend)
          and got["model_failed"] == 0 and got["wrong"] == [] and [a["title"] for a in asked].count("CombatIntent") >= len(pend), (got["wrong"], got["model_failed"], len(asked)))
else:
    check("the pending file is absent: the fight lines of the plays are not tried here", True)


# ---------------------------------------------------------------- the runner
from engine import combat
simlib.install(stub)                                      # the benches above installed stand-ins of their own: this test's is the model again

L1 = "I examine the carvings on the old well"        # interp_cases.yaml: examining_a_thing_is_look
L2 = "I scout the treeline for anything hostile"     # interp_cases.yaml: scouting_for_enemies_is_search
L3 = "Let's go over to the guild hall"               # interp_cases.yaml: move_to_the_guild_hall
L4 = "Let's go to the market first"                  # interp_cases.yaml: market_first_is_not_the_hunt
check("the test's lines are the corpus's own, word for word", {c["text"] for c in CASES.values()} >= {L1, L2, L3, L4})
PLANS = {L1: [{"kind": "look"}], L2: [{"kind": "search"}], L3: [{"kind": "move", "destination": "guild_house"}], L4: [{"kind": "move", "destination": "trading_square"}]}
SAYS = dict(PLANS)
heard = []                                                # what the model was asked for, in order: (the typed line, the switch's value then)
def action_plan(u, k):
    line = next((t for t in SAYS if t in u), "")
    heard.append((line, combat.RULES["move_names_zone"]))
    out = SAYS.get(line)
    if callable(out):
        out = out(line)
    return {"actions": out or [{"kind": "look"}]}
stub.a_ActionPlan = action_plan

def say(text, kind, **more):
    return {"say": text, "expect": {"handled_by": "interpret", "kinds": [kind]}, **more}
FIELDS = {"id": "fields", "start": {"seed": 719, "cls": "warrior", "tutorial": False, "facts": {"level": 1, "place": "south_fields", "party": []}},
          "keep": "after_fields", "lines": [say(L1, "look", after={"fight": False}), say(L2, "search"), say(L4, "move", after={"place": "trading_square"})]}
MARKET = {"id": "market", "start": {"save": "after_fields", "facts": {"level": 1, "place": "trading_square"}}, "lines": [say(L3, "move", after={"place": "guild_house"})]}
SWITCH = {"where": "engine.combat:RULES", "key": "move_names_zone", "off": False, "on": True, "reads": "engine.combat:move_names_zone"}
def script(*segments, **top):
    return {"name": "test", "switches": {"zones": dict(SWITCH)}, "segments": [dict(s) for s in segments], **top}

# the script is checked where it is read, in words
KEPT = WORK / "kept"
def problems(raw, **k):
    return hour_run.script_problems(raw, KEPT, **k)
check("a script of two segments, the second from a save the first keeps, is read with no problem when the save is to be made by an earlier segment",
      problems(script(FIELDS, MARKET)) == [], problems(script(FIELDS, MARKET)))
check("...and the same second segment alone, its save not kept anywhere, is refused: a save that does not exist",
      any("after_fields" in p and "does not exist" in p for p in problems(script(MARKET))), problems(script(MARKET)))
check("...unless the saves are not checked (a reading copy of a script, its saves yet to be made)", problems(script(MARKET), check_saves=False) == [])
noexp = dict(FIELDS, lines=[{"say": L1}])
check("a line with no expected reading is refused, naming the segment and the line", any("fields" in p and "line 1" in p and "no expected reading" in p for p in problems(script(noexp))), problems(script(noexp)))
check("a line that says nothing is refused", any("says nothing" in p for p in problems(script(dict(FIELDS, lines=[{"say": " ", "expect": {"kinds": ["look"]}}])))))
neither = {"id": "n", "start": {}, "lines": [say(L1, "look")]}
both = {"id": "b", "start": {"seed": 1, "save": "x"}, "lines": [say(L1, "look")]}
check("a segment with neither a seed start nor a save is refused", any("neither" in p for p in problems(script(neither))), problems(script(neither)))
check("...and one with both is refused", any("both" in p for p in problems(script(both))), problems(script(both)))
check("an unknown switch key is refused, naming the holder it was looked for in",
      any("unknown switch key" in p and "no_such_key" in p for p in problems(script(FIELDS, switches={"zones": dict(SWITCH, key="no_such_key")}))),
      problems(script(FIELDS, switches={"zones": dict(SWITCH, key="no_such_key")})))
check("...a segment's pair that names no switch of the script is refused", any("pair" in p and "nothing" in p for p in problems(script(dict(FIELDS, pair="nothing")))), problems(script(dict(FIELDS, pair="nothing"))))
check("...a switch whose off and on are the same, or are not the key's kind, is refused",
      problems(script(FIELDS, switches={"zones": dict(SWITCH, on=False)})) and problems(script(FIELDS, switches={"zones": dict(SWITCH, on="yes")})))
check("a fact the runner cannot read, and an expect key it cannot read from a played turn (orders), are refused in words",
      any("fact" in p and "weather" in p for p in problems(script(dict(FIELDS, lines=[say(L1, "look", after={"weather": "fair"})]))))
      and any("orders" in p and "played turn" in p for p in problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"orders": []}}])))))
check("an expect key the corpus does not have is refused", any("sence" in p for p in problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"sence": 1}}])))))
check("a kind or an intercept name that the game does not have is refused, from the code's own lists (a typo would make every arm misread the line)",
      any("lok" in p for p in problems(script(dict(FIELDS, lines=[say(L1, "lok")]))))
      and any("mentor_intercpt" in p for p in problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"handled_by": "mentor_intercpt"}}]))))
      and any("zoom" in p for p in problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"handled_by": "fight", "first": {"kind": "zoom"}}}]))))
      and not problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"handled_by": "fight", "kinds": ["defend"]}}]))))
check("not_by and repairs name intercepts or plan repairs the scene has: a typo there would make the check always pass",
      any("mentor_hnt" in p for p in problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"handled_by": "interpret", "not_by": ["mentor_hnt"]}}]))))
      and any("quiet_partng" in p for p in problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"handled_by": "interpret", "repairs": ["quiet_partng"]}}]))))
      and not problems(script(dict(FIELDS, lines=[{"say": L1, "expect": {"handled_by": "interpret", "not_by": ["mentor_hunt", "local_building"]}}]))))
check("a seed start that names no facts and no hash checks nothing: refused; and so is a kept save with no state beside it and no hash in the script",
      any("checks nothing" in p for p in problems(script(dict(FIELDS, start={"seed": 719})))), problems(script(dict(FIELDS, start={"seed": 719}))))
(WORK / "nojson").mkdir()
(WORK / "nojson" / "bare.db").write_bytes(b"x")
bare_save = dict(MARKET, start={"save": "bare", "facts": {"level": 1}})
check("...a save with no state beside it is refused when the script is read", any("nothing says what state" in p for p in hour_run.script_problems(script(bare_save), WORK / "nojson")),
      hour_run.script_problems(script(bare_save), WORK / "nojson"))
check("...an answer that is no word, or answers that are no list, are refused", problems(script(dict(FIELDS, lines=[say(L1, "look", answers="yes")])))
      and problems(script(dict(FIELDS, lines=[say(L1, "look", answers=[""])]))) and not problems(script(dict(FIELDS, lines=[say(L1, "look", answers=["yes"])]))))
check("a segment's id and keep are named once each", any("twice" in p for p in problems(script(FIELDS, dict(FIELDS)))) and any("keep" in p and "twice" in p for p in problems(script(FIELDS, dict(MARKET, id="m2", start={"seed": 3}, keep="after_fields")))))
check("a seed start is a level 1 start: another level is refused", any("level" in p for p in problems(script(dict(FIELDS, start={"seed": 719, "level": 9})))), problems(script(dict(FIELDS, start={"seed": 719, "level": 9}))))
check("a line's `who` is a character id, and a fact in `after` or `facts` that names a bad value type is refused",
      problems(script(dict(FIELDS, lines=[say(L1, "look", who=3)]))) and problems(script(dict(FIELDS, lines=[say(L1, "look", after={"fight": "maybe"})]))))
path = WORK / "s.yaml"
path.write_text(yaml.safe_dump(script(noexp)), encoding="utf-8")
try:
    hour_run.load_script(path, KEPT)
    refused = ""
except hour_run.ScriptError as e:
    refused = str(e)
check("a script read from a file with problems is refused whole, every problem in its words", "no expected reading" in refused and str(path.name) in refused, refused)

hand = WORK / "hand.yaml"
hand.write_text("""switches:
  zones: {where: "engine.combat:RULES", key: move_names_zone, off: false, on: true}
segments:
  - id: fields
    start: {seed: 719, facts: {level: 1}}
    pair: zones
    lines:
      - say: "I examine the carvings on the old well"
        expect: {handled_by: interpret, kinds: [look]}
""", encoding="utf-8")
got = hour_run.load_script(hand, KEPT)
check("a switch written by hand with bare off and on keys (which YAML reads as booleans) is read as the switch's off and on",
      got["switches"]["zones"]["off"] is False and got["switches"]["zones"]["on"] is True and got["segments"][0]["pair"] == "zones", got["switches"])

# a data key flipped in memory for an arm, and put back
holder = hour_run.holder_of(SWITCH)
before = combat.RULES["move_names_zone"]
with hour_run.flipped(SWITCH, True):
    inside = combat.RULES["move_names_zone"]
check("a switch flips its data key in memory for the block and puts it back", inside is True and combat.RULES["move_names_zone"] is before, (inside, combat.RULES["move_names_zone"]))
try:
    with hour_run.flipped(SWITCH, True):
        raise RuntimeError("the arm failed")
except RuntimeError:
    pass
check("...and puts it back when the block raised", combat.RULES["move_names_zone"] is before)
from engine import law
nested = {"where": "engine.law:L", "key": "assault.needs_effect", "off": False, "on": True}
was = law.L["assault"]["needs_effect"]
with hour_run.flipped(nested, not was):
    inside = law.assault_needs_effect()
check("a key nested in its file (assault.needs_effect) flips the same way: the game reads it flipped while the block stands, and as it was after",
      hour_run.problems_of_switch("law", dict(nested, reads="engine.law:assault_needs_effect")) == [] and inside is (not was) and law.assault_needs_effect() is was and law.L["assault"]["needs_effect"] is was, (inside, was))
check("the data file itself is untouched by a flip", "move_names_zone: false" in (ROOT / "data" / "rules" / "combat.yaml").read_text(encoding="utf-8"))

def play(raw, out, pairs=0, kept=None, **k):
    return quiet(hour_run.run_script, hour_run.normalized(raw, kept or KEPT, check_saves=False), WORK / out, kept or KEPT, pairs=pairs, stub=stub, keep=True, **k)

# ---- a level 1 start plays the tutorial and the first segment; its end state is kept; the second segment starts from it
heard.clear()
res = play(script(FIELDS, MARKET), "run1")
runs = {r["segment"]: r for r in res["runs"]}
rec = lambda r: [json.loads(l) for l in Path(r["record"]).read_text(encoding="utf-8").splitlines()]
f_rows = rec(runs["fields"])
head, lines, end = f_rows[0], [r for r in f_rows if r["row"] == "line"], f_rows[-1]
check("the first segment starts from a seed at level 1: the record's head says the start, its facts, its state hash and whether the tutorial is on",
      head["row"] == "run" and head["start"]["kind"] == "seed" and head["start"]["facts"]["level"] == 1 and head["start"]["facts"]["place"] == "south_fields"
      and head["tutorial"] is False and len(head["start"]["digest"]["all"]) == 64, head)
check("...every scripted line was typed as written, in order, by the acting character, and its reading read from the turn's own row",
      [r["say"] for r in lines] == [L1, L2, L4] and all(r["who"] == "player" for r in lines)
      and [r["got"]["kinds"] for r in lines] == [["look"], ["search"], ["move"]] and lines[2]["got"]["moves"] == ["trading_square"], [(r["say"], r["got"]) for r in lines])
check("...each line was read right (no misread) and counted under its kind",
      all(r["misread"] is False for r in lines) and end["counts"]["lines"] == 3 and end["counts"]["misread"] == 0
      and end["counts"]["by_kind"] == {"look": {"of": 1, "right": 1, "misread": 0, "no_reading": 0, "no_row": 0}, "search": {"of": 1, "right": 1, "misread": 0, "no_reading": 0, "no_row": 0},
                                       "move": {"of": 1, "right": 1, "misread": 0, "no_reading": 0, "no_row": 0}}, end["counts"])
check("...the record holds what row 3c counts: the times (the first result and what it was, f821), the stand-in marks, and the turn's rows",
      all({"seconds", "first_word", "first_result", "first_result_by", "stand_ins", "stand_in", "told", "said", "shown", "outcomes", "notes", "state"} <= set(r) for r in lines)
      and all(isinstance(r["seconds"], (int, float)) for r in lines), sorted(lines[0]))
check("(f821) a line told only (a look) shows no result before its prose: None for both, never 0", lines[0]["first_result"] is None
      and lines[0]["first_result_by"] is None, lines[0])
check("...the route held (the place after the walk) and the first segment was not thrown out", end["thrown_out"] is None and runs["fields"]["thrown_out"] is None, end)

# ---- (f821) the first result in the hour's records: read from the night's row by turnlog's names, by arm in the summary and the report
from engine import turnlog
DROP = "I drop the golden crown"
SAYS[DROP] = [{"kind": "drop", "item": "golden crown"}]
check("(f821) the runner's names for the stamp are turnlog's own", hour_run.FIRST_RESULT == turnlog.FIRST_RESULT == "first_result"
      and hour_run.FIRST_RESULT_BY == turnlog.FIRST_RESULT_BY == "first_result_by")
res821 = play(script(dict(FIELDS, id="stamped", keep="", lines=[say(DROP, "drop"), say(L1, "look")])), "first_result")
s_lines = [r for r in rec(res821["runs"][0]) if r["row"] == "line"]
dropped = s_lines[0] if s_lines else {}
check("(f821) a refused drop, played through the runner: its record carries the first result, by note, never later than its first word",
      isinstance(dropped.get("first_result"), float) and dropped.get("first_result_by") == "note"
      and (dropped.get("first_word") is None or dropped["first_result"] <= dropped["first_word"]),
      {k: dropped.get(k) for k in ("say", "first_result", "first_result_by", "first_word", "notes")})
check("...the look after it has none: None for both, not 0", len(s_lines) == 2 and s_lines[1]["first_result"] is None and s_lines[1]["first_result_by"] is None,
      [(r["say"], r["first_result"], r["first_result_by"]) for r in s_lines])
fr = (res821.get("first_result") or {}).get("control") or {}
check("...the summary gives it by arm, what was seen apart from handed panes, with the lines that had none counted",
      fr.get("seen", {}).get("n") == 1 and fr.get("all", {}).get("n") == 1 and fr.get("handed") == 0 and fr.get("none") == 1, fr)
text821 = hour_run.report(res821)
check("...and the report says it in those words", "first result, control arms: seen p50" in text821 and "with a pane handed to the runner counted as drawn" in text821
      and "turns with no result first 1" in text821 and "turns that failed 0" in text821, text821[-400:])
failed_rec = WORK / "f821_failed.jsonl"
failed_rec.write_text("\n".join(json.dumps(r) for r in [{"row": "line", "first_result": None, "first_result_by": None, "hesitated": True},
                                                          {"row": "line", "first_result": None, "first_result_by": None, "crashed": True},
                                                          {"row": "line", "first_result": None, "first_result_by": None},
                                                          {"row": "answer", "first_result": 0.3, "first_result_by": "note"}]) + "\n", encoding="utf-8")
ff = hour_run.first_results([{"counted": True, "arm": "control", "record": str(failed_rec)}])["control"]
check("(f821) a turn that failed (the model failed, or the game crashed and rolled it back) is counted as failed, never as a turn with no result first",
      ff["failed"] == 2 and ff["none"] == 1, ff)
check("...and an answer is a turn too: its own row's first result is counted", ff["seen"]["n"] == 1 and ff["seen"]["p50"] == 0.3, ff)
side = json.loads((KEPT / "after_fields.json").read_text(encoding="utf-8"))
check("the segment's end state was kept as a save beside the state it was kept in",
      (KEPT / "after_fields.db").is_file() and len(side["state"]["all"]) == 64 and side["facts"]["place"] == "trading_square", side)
m_rows = rec(runs["market"])
m_head, m_lines, m_end = m_rows[0], [r for r in m_rows if r["row"] == "line"], m_rows[-1]
check("the second segment starts from the kept save, and the state it opened from is the state the save was kept in",
      m_head["start"]["kind"] == "save" and m_head["start"]["digest"]["all"] == side["state"]["all"] and m_end["thrown_out"] is None, (m_head["start"], m_end["thrown_out"]))
check("...and played its line from there, the character where the kept save left them", [r["say"] for r in m_lines] == [L3] and m_lines[0]["facts"]["place"] == "guild_house", m_lines)
check("each arm has saves and logs of its own, under the output folder, and the kept file was copied, not played in",
      runs["fields"]["folder"] != runs["market"]["folder"] and (Path(runs["market"]["folder"]) / "arm_saves").is_dir() and (Path(runs["market"]["folder"]) / "arm_logs").is_dir()
      and (Path(runs["fields"]["folder"]) / "arm_logs" / "turns_game.jsonl").exists(), runs)
kept_bytes = (KEPT / "after_fields.db").read_bytes()
play(script(MARKET), "run1b")
check("a later segment never changes the kept save it started from", (KEPT / "after_fields.db").read_bytes() == kept_bytes)
check("the summary counts the lines by kind over the runs that count, under the arm's own label (control), and says no pair was made when none was asked",
      list(res["by_arm"]) == ["control"] and res["by_arm"]["control"]["move"]["of"] == 2 and res["pairs"] == {"made": 0, "rejected": 0, "where": []}, res["by_arm"])
residue = simlib.residue()
check("nothing a campaign owns is left in the process after the runs", residue == {}, residue)

# ---- the seed start is the night run's own character-making (nightrun.begin_player), not a copy of it
import random as _random
from engine.session import CampaignSession
from npc.traits import load_traits
from storage import saves as game_saves, statehash
stub.rng, stub.calls = _random.Random(719), {}
simlib.NAME_COUNTER[0] = simlib.NARR_COUNTER[0] = simlib.MOMENT_COUNTER[0] = 0
game_saves.scratch("hour_bp")
bp = CampaignSession.open("hour_bp")
try:
    hour_run.nightrun.begin_player(bp, "warrior", 719, _random.Random(719), 1, None, True, turn=0)
    bp.scene(load_traits(), bp.store.load_player())
    made = statehash.digest(bp.store)
finally:
    bp.close()
check("a seed start's character is the one tools/nightrun.py's begin_player makes (turn 0 and level 1 here, turn 1 and a start's level in the night run): the same players table",
      made["players"] == head["start"]["digest"]["players"], (made["players"], head["start"]["digest"]["players"]))

# ---- the tutorial plays from a level 1 start: Maren's intercept takes the line said where she meets the player
tut = {"id": "tutorial", "start": {"seed": 719, "cls": "warrior", "facts": {"level": 1, "place": "south_fields"}},
       "lines": [say(L4, "move", after={"place": "trading_square"}), {"say": L3, "expect": {"handled_by": "mentor_intercept"}}]}
res = play(script(tut), "tutorial")
rows = rec(res["runs"][0])
t_lines = [r for r in rows if r["row"] == "line"]
check("a level 1 start plays the tutorial: on, in the record's head, and at the trading square the tutorial takes the line the model would otherwise have read; it leaves a question open, which a script must answer (here it does not: the run says so)",
      rows[0]["tutorial"] is True and [r["got"]["handled_by"] for r in t_lines] == ["interpret", "mentor_intercept"] and t_lines[1]["misread"] is False
      and res["runs"][0]["thrown_out"]["why"] == "prompt" and res["runs"][0]["thrown_out"]["found"]["question"] == "What brings you to Parth?", (res["runs"][0]["thrown_out"], [(r["got"]["handled_by"], r["misread"]) for r in t_lines]))

# ---- a misread counted under its kind (the stand-in reads L1 as a search)
SAYS[L1] = [{"kind": "search"}]
res = play(script(dict(FIELDS, keep="")), "misread")
rows = rec(res["runs"][0])
l1 = [r for r in rows if r["row"] == "line"][0]
end = rows[-1]
check("a line the model read as another kind is a misread, counted under the kind it should have been, with what was wrong in words",
      l1["misread"] is True and l1["kind"] == "look" and l1["problems"] and "search" in l1["problems"][0] and end["counts"]["misread"] == 1
      and end["counts"]["by_kind"]["look"] == {"of": 1, "right": 0, "misread": 1, "no_reading": 0, "no_row": 0} and res["by_arm"]["control"]["look"]["misread"] == 1, (l1["problems"], end["counts"]))
SAYS[L1] = PLANS[L1]

# ---- thrown out: it did not begin from the expected state
heard.clear()
wrong_start = dict(FIELDS, keep="", start={"seed": 719, "cls": "warrior", "facts": {"level": 1, "place": "trading_square", "party": ["Bram"]}})
res = play(script(wrong_start), "start_facts")
t = res["runs"][0]["thrown_out"]
rows = rec(res["runs"][0])
check("a run that did not begin from the expected facts is thrown out, and says what differed (the place and the party), at line 0",
      t and t["why"] == "start" and t["line"] == 0 and t["expected"] == {"place": "trading_square", "party": ["Bram"]}
      and t["found"] == {"place": "south_fields", "party": []} and "south_fields" in t["says"], t)
check("...no line of it was played or counted", not [r for r in rows if r["row"] == "line"] and heard == [] and res["by_arm"] == {} and res["thrown_out"] == [t], (heard, res["by_arm"]))
shutil.copytree(KEPT, WORK / "kept2")
side2 = json.loads((KEPT / "after_fields.json").read_text(encoding="utf-8"))
other = json.loads(json.dumps(side2))
other["state"]["all"] = "0" * 64
other["state"]["kv"] = "1" * 64
(WORK / "kept2" / "after_fields.json").write_text(json.dumps(other), encoding="utf-8")
res = play(script(MARKET), "start_hash", kept=WORK / "kept2")
t = res["runs"][0]["thrown_out"]
check("a run from a kept save whose state is not the state it was kept in is thrown out on the hash, naming the table that differs",
      t and t["why"] == "start" and t["expected"]["hash"] == "0" * 64 and t["found"]["hash"] == side2["state"]["all"] and "kv" in t["found"]["tables"]
      and "state hash" in t["says"], t)

# ---- thrown out: it left the route; the lines after it are not played or counted
heard.clear()
off = dict(FIELDS, keep="", lines=[say(L1, "look", after={"place": "guild_house"}), say(L2, "search"), say(L4, "move")])
res = play(script(off), "route")
t = res["runs"][0]["thrown_out"]
rows = rec(res["runs"][0])
line_rows = [r for r in rows if r["row"] == "line"]
print("one real report:", t["says"], file=sys.__stdout__)
check("a run that left the route is thrown out where it left: the segment, the line, what was expected and what was found",
      t and t["why"] == "route" and t["segment"] == "fields" and t["line"] == 1 and t["typed"] == L1 and t["expected"] == {"place": "guild_house"}
      and t["found"] == {"place": "south_fields"} and "line 1" in t["says"] and "fields" in t["says"] and L1 in t["says"], t)
check("...the lines after the break were not played (the model was asked once) and are in no record or count",
      len(line_rows) == 1 and [h[0] for h in heard] == [L1] and rows[-1]["counts"]["lines"] == 1 and rows[-1]["thrown_out"] == t and res["by_arm"] == {}, (heard, rows[-1]["counts"]))
res = play(script(dict(off, lines=[say(L1, "look", after={"fight": True})])), "route_fight")
t = res["runs"][0]["thrown_out"]
check("a fight that should have begun and did not is a route break too", t and t["expected"] == {"fight": True} and t["found"] == {"fight": False}, t)
res = play(script(dict(off, lines=[say(L1, "look", who="somebody_else")])), "route_who")
t = res["runs"][0]["thrown_out"]
check("a line typed by a character the scene does not act as is not played: thrown out before it is typed, naming both ids",
      t and t["why"] == "who" and t["found"] == {"who": "player"} and t["expected"] == {"who": "somebody_else"} and not [r for r in rec(res["runs"][0]) if r["row"] == "line"], t)

# ---- a pair: off, on, off, on, the key flipped in memory for the arm only
heard.clear()
PLACE = {"level": 1, "place": "south_fields"}
paired = dict(FIELDS, keep="", pair="zones", lines=[say(L1, "look"), say(L2, "search")], start={"seed": 719, "cls": "warrior", "facts": PLACE})
res = play(script(paired), "pairs", pairs=2)
seen = [v for _, v in heard]
check("a pair plays the same segment with the key off and then on, off, on, again: the model met the key in that order", seen == [False, False, True, True, False, False, True, True], seen)
check("...the arms are named so in the summary, in that order, each from a start of its own with the same state",
      [(r["arm"], r["pair"]) for r in res["runs"]] == [("off", 1), ("on", 1), ("off", 2), ("on", 2)]
      and len({rec(r)[0]["start"]["digest"]["all"] for r in res["runs"]}) == 1 and [rec(r)[0]["switch_seen"] for r in res["runs"]] == [False, True, False, True], res["runs"][0])
bare = dict(script(paired), switches={"zones": {k: v for k, v in SWITCH.items() if k != "reads"}})
res_bare = play(bare, "bare", pairs=1)
check("...the value the arm saw is read from the game's own accessor (reads); a switch with none has no such field to be mistaken for the game's word",
      "switch_seen" not in rec(res_bare["runs"][0])[0] and "switch_seen" in rec(res["runs"][0])[0], rec(res_bare["runs"][0])[0])
check("...the key is as it was after the run", combat.RULES["move_names_zone"] is False)
check("...two pairs made, none rejected, and every arm's lines counted, by the arm's value too",
      res["pairs"]["made"] == 2 and res["pairs"]["rejected"] == 0 and res["by_arm"]["off"]["look"]["of"] == 2 and res["by_arm"]["on"]["look"]["of"] == 2, (res["pairs"], res["by_arm"]))
# an arm that fails: the game stopped by an exception (an Interrupt goes through every catch), and a turn the model failed
from core.interrupts import Interrupt
def stop(u, k):
    raise Interrupt("the harness stops the game here")
stub.a_ActionPlan = stop
res = play(script(paired), "stopped", pairs=1)
t = res["runs"][0]["thrown_out"]
check("a key is put back when the arm's game was stopped by an exception; the arm is thrown out at the line it was playing, and its pair is rejected",
      combat.RULES["move_names_zone"] is False and not simlib.residue() and t and t["why"] == "error" and t["line"] == 1 and "Interrupt" in t["says"]
      and res["pairs"]["rejected"] == 1 and res["by_arm"] == {}, (combat.RULES["move_names_zone"], t, simlib.residue()))
def fail(u, k):
    raise RuntimeError("the model stand-in failed")
stub.a_ActionPlan = fail
res = play(script(paired), "failed", pairs=1)
r0 = res["runs"][0]
check("a turn the model failed (the game rolls it back) is a line with no reading: counted so, never as a misread, and the arm is not thrown out for it",
      r0["thrown_out"] is None and r0["counts"]["no_reading"] == 2 and r0["counts"]["misread"] == 0 and combat.RULES["move_names_zone"] is False, r0["counts"])
stub.a_ActionPlan = action_plan

# a pair with one arm thrown out is rejected, and its lines are in no count
on_seen = [0]
def moved_only_once(line):
    if line == L4 and combat.RULES["move_names_zone"]:
        on_seen[0] += 1
        if on_seen[0] == 2:
            return [{"kind": "look"}]                                  # the second on arm does not walk to the market
    return PLANS[line]
SAYS[L4] = moved_only_once
pr = dict(FIELDS, keep="", pair="zones", start={"seed": 719, "cls": "warrior", "facts": PLACE}, lines=[say(L1, "look"), say(L4, "move", after={"place": "trading_square"})])
res = play(script(pr), "reject", pairs=2)
check("a pair is rejected when either arm was thrown out: one of the two, said where the arm left the route",
      res["pairs"]["made"] == 2 and res["pairs"]["rejected"] == 1 and len(res["pairs"]["where"]) == 1
      and res["pairs"]["where"][0]["pair"] == 2 and res["pairs"]["where"][0]["arm"] == "on" and res["pairs"]["where"][0]["line"] == 2
      and res["pairs"]["where"][0]["expected"] == {"place": "trading_square"}, res["pairs"])
check("...the rejected pair's lines are in no count, its control arm's too: only the first pair's four lines are counted",
      sum(v["of"] for arm in res["by_arm"].values() for v in arm.values()) == 4 and res["by_arm"]["off"]["look"]["of"] == 1 and res["by_arm"]["on"]["move"]["of"] == 1
      and [r["counted"] for r in res["runs"]] == [True, True, False, False], ([r["counted"] for r in res["runs"]], res["by_arm"]))
SAYS[L4] = PLANS[L4]

# ---- a later segment whose save was never kept is thrown out, and the run goes on and writes its summary
res = play(script(dict(FIELDS, lines=[say(L1, "look", after={"place": "guild_house"})]), MARKET), "nokeep", kept=WORK / "kept_none")
t = res["runs"][1]["thrown_out"]
check("a segment whose save was never kept (the segment that keeps it left its route) is thrown out as a start that was not made: the run goes on, the summary is written",
      len(res["runs"]) == 2 and res["runs"][0]["thrown_out"]["why"] == "route" and t and t["why"] == "start" and "was not made" in t["says"] and (WORK / "nokeep" / "summary.json").is_file()
      and not (WORK / "kept_none" / "after_fields.db").exists(), (t, [r["thrown_out"] for r in res["runs"]]))
check("...and nothing is kept from an arm that was thrown out", not (WORK / "kept_none").exists() or not list((WORK / "kept_none").iterdir()))

# ---- an arm that stops for a reason that is not its script's is thrown out, with the reason
hour_run.SEGMENT_HOURS = 0.0
try:
    res = play(script(dict(FIELDS, keep="")), "limit")
finally:
    hour_run.SEGMENT_HOURS = 1.0
t = res["runs"][0]["thrown_out"]
check("an arm the time limit ended with lines unplayed is thrown out as stopped, naming the limit and how far it got (it is not counted clean)",
      t and t["why"] == "stopped" and "time limit" in t["says"] and t["found"]["played"] == 0 and res["by_arm"] == {} and res["thrown_out"] == [t], t)

# ---- a start that checks nothing, a kept save with no state beside it, and a pair whose arms began apart
shutil.copyfile(KEPT / "after_fields.db", WORK / "nojson" / "after_fields.db")
res = play(script(dict(MARKET, start={"save": "after_fields", "facts": {"level": 1}})), "nojson_play", kept=WORK / "nojson")
t = res["runs"][0]["thrown_out"]
check("a kept save with no state beside it and no hash in the script is no start the runner can check: thrown out at play too, not passed", t and t["why"] == "start" and "nothing says what state" in t["says"], t)
res = play(script(dict(MARKET, start={"save": "after_fields", "hash": side["state"]["all"]})), "explicit_hash", kept=WORK / "nojson")
check("...an explicit hash is a check: the same save from the same state passes", res["runs"][0]["thrown_out"] is None, res["runs"][0]["thrown_out"])
real_begin = hour_run.nightrun.begin_player
def begin_apart(session, *a, **k):
    out = real_begin(session, *a, **k)
    if combat.move_names_zone():                          # the on arm's start is another start
        session.store.meta.minutes += 1
        session.store.save_meta()
    return out
hour_run.nightrun.begin_player = begin_apart
try:
    res = play(script(paired), "apart", pairs=1)
finally:
    hour_run.nightrun.begin_player = real_begin
w = res["pairs"]["where"]
check("a pair whose two arms began from different states is rejected, and said to be (both hashes), and its lines are in no count",
      res["pairs"]["rejected"] == 1 and len(w) == 1 and w[0]["why"] == "start_differs" and w[0]["pair"] == 1 and "not one start" in w[0]["says"]
      and not any(r["counted"] for r in res["runs"]) and res["by_arm"] == {}, (res["pairs"], [r["counted"] for r in res["runs"]]))

# ---- a question a line leaves open is answered from the line's own `answers`, typed as the next line, and taken as its answer, and nothing else
from scenes import world as scene_world
real_take = scene_world.WorldScene.take_line
asks = {"n": 0}
QUESTION = "Old key is a key item. Discard it for good? (y/n)"
def asking(self, text, *a, **k):
    if text == L1 and asks["n"]:
        asks["n"] -= 1
        self.ask_next("discard", QUESTION, item="old key", text=text)         # a question the game really answers (inventory_actions on_answer_discard)
        self.took(text, "party")
        return True
    if text == "boom":
        raise RuntimeError("the game failed in the answer's turn")
    return real_take(self, text, *a, **k)
scene_world.WorldScene.take_line = asking
OPENS = {"say": L1, "expect": {"handled_by": "party"}}
try:
    one = dict(FIELDS, keep="")
    asks["n"] = 1
    res = play(script(dict(one, lines=[dict(OPENS, answers=["yes"]), say(L2, "search")])), "answered")
    rows_a = rec(res["runs"][0])
    row = [r for r in rows_a if r["row"] == "line"][0]
    check("a question a line leaves open is answered by the line's own answer, typed as the next line and taken by the game as the answer (answer:discard); question, answer and row are in the line's row; the play goes on",
          res["runs"][0]["thrown_out"] is None and len(row["prompts"]) == 1 and row["prompts"][0]["answer"] == "yes" and row["prompts"][0]["question"] == QUESTION
          and row["prompts"][0]["scripted"] is True and row["prompts"][0]["handled_by"] == "answer:discard" and [r["say"] for r in rows_a if r["row"] == "line"] == [L1, L2],
          (row["prompts"], res["runs"][0]["thrown_out"]))
    night = [json.loads(l) for l in (Path(res["runs"][0]["folder"]) / "arm_logs" / "turns.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ans = next((r for r in night if r.get("text") == "yes"), {})
    own = next((r for r in night if r.get("text") == L1), {})
    p0 = next((r for r in rows_a if r["row"] == "answer" and r["n"] == row["n"]), {})
    check("(f821) ...and the answer's own row carries the answer turn's first result, as its night row holds it (a kind, or None for both), not the line's",
          bool(ans) and bool(p0) and (p0.get("first_result"), p0.get("first_result_by")) == (ans.get("first_result"), ans.get("first_result_by"))
          and ((p0.get("first_result") is None) == (p0.get("first_result_by") is None)) and (row["first_result"], row["first_result_by"]) == (own.get("first_result"), own.get("first_result_by")),
          (p0, {k: ans.get(k) for k in ("text", "first_result", "first_result_by")}, {k: own.get(k) for k in ("text", "first_result", "first_result_by")}))
    asks["n"] = 1
    res = play(script(dict(one, lines=[dict(OPENS, answers=["go to the guild hall"]), say(L2, "search")])), "dropped")
    t = res["runs"][0]["thrown_out"]
    row = [r for r in rec(res["runs"][0]) if r["row"] == "line"][0]
    check("an answer the game did not take as the answer (it let the question go and read the words as a new line) throws the arm out as a prompt, saying what the game did with it; the next line is not played",
          t and t["why"] == "prompt" and t["found"] == {"handled_by": "interpret"} and t["expected"] == {"answer": "answer:discard"} and "was not taken as the answer" in t["says"]
          and row["prompts"][0]["handled_by"] == "interpret" and len([r for r in rec(res["runs"][0]) if r["row"] == "line"]) == 1, (t, row["prompts"]))
    SAYS["go to the guild hall"] = lambda line: (_ for _ in ()).throw(RuntimeError("the model stand-in failed"))
    asks["n"] = 1
    res = play(script(dict(one, lines=[dict(OPENS, answers=["go to the guild hall"]), say(L2, "search")])), "answer_failed")
    t = res["runs"][0]["thrown_out"]
    check("an answer whose turn the model failed (the turn is rolled back and the question restored) ends the arm as a failed answer, never as a shifted one",
          t and t["why"] == "answer_failed" and "rolled back" in t["says"] and len([r for r in rec(res["runs"][0]) if r["row"] == "line"]) == 1, t)
    del SAYS["go to the guild hall"]
    asks["n"] = 1
    res = play(script(dict(one, lines=[dict(OPENS, answers=["boom"]), say(L2, "search")])), "answer_crashed")
    t = res["runs"][0]["thrown_out"]
    check("an answer whose turn the game itself failed in ends the arm as a crash", t and t["why"] == "crash" and "rolled back" in t["says"], t)
    asks["n"] = 1
    res = play(script(dict(one, lines=[{"say": L1, "expect": {"handled_by": "party"}}, say(L2, "search")])), "unanswered")
    t = res["runs"][0]["thrown_out"]
    row = [r for r in rec(res["runs"][0]) if r["row"] == "line"][0]
    check("a question the line has no answer for is a route break after the line, with the question's words, and the next line is not played (it would answer the question)",
          t and t["why"] == "prompt" and t["found"]["question"] == QUESTION and row["prompts"][0]["scripted"] is False and row["prompts"][0]["answer"] is None
          and len([r for r in rec(res["runs"][0]) if r["row"] == "line"]) == 1, (t, row["prompts"]))
    asks["n"] = 0
    res = play(script(dict(one, lines=[dict(OPENS, answers=["yes"]), say(L2, "search")])), "unused")
    t = res["runs"][0]["thrown_out"]
    check("an answer a line carries that no question used is a route break too", t and t["why"] == "prompt" and t["found"] == {"unused": ["yes"]}, t)

    # an arm the limit stops part way, and one it stops with the last line's answers still to be typed
    real_done = hour_run.nightrun.Run.done
    def limit_after(n):
        def done(self):
            return real_done(self) or ("time limit (the test's)" if len(self.rows) >= n else "")
        return done
    hour_run.nightrun.Run.done = limit_after(2)
    try:
        res = play(script(dict(FIELDS, keep="")), "limit_mid")
        t = res["runs"][0]["thrown_out"]
        mid_rows = [r for r in rec(res["runs"][0]) if r["row"] == "line"]
        check("a limit that trips in the middle of a segment throws the arm out, after the lines it played (recorded, in no count), naming how far it got",
              t and t["why"] == "stopped" and t["found"]["played"] == 2 and len(mid_rows) == 2 and "stopped after 2 of 3 lines" in t["says"] and res["by_arm"] == {}, (t, len(mid_rows)))
        hour_run.nightrun.Run.done = limit_after(1)
        asks["n"] = 1
        res = play(script(dict(one, lines=[dict(OPENS, answers=["yes"])])), "limit_answers")
        t = res["runs"][0]["thrown_out"]
        check("an arm stopped with the last line's answers still to be typed is thrown out too, saying so (a script of one line whose end the limit took)",
              t and t["why"] == "stopped" and t["found"]["pending_answers"] == ["yes"] and "not typed" in t["says"], t)
    finally:
        hour_run.nightrun.Run.done = real_done
finally:
    scene_world.WorldScene.take_line = real_take

# ---- a hand-made save gets its sidecar by being opened as a start opens it
(WORK / "stamp").mkdir()
shutil.copyfile(KEPT / "after_fields.db", WORK / "stamp" / "hand.db")
shutil.copyfile(KEPT / "after_fields.db", WORK / "stamp" / "hand2.db")
stamped = hour_run.stamp_save(WORK / "stamp", "hand")
sc = json.loads(stamped.read_text(encoding="utf-8"))
check("a save made by hand is stamped by opening it as a start does: its state hash (the same as the save it was copied from), its facts, and made_on 'by hand'",
      sc["made_on"] == "by hand" and sc["state"]["all"] == side["state"]["all"] and sc["facts"]["place"] == "trading_square", sc.get("made_on"))
try:
    hour_run.stamp_save(WORK / "stamp", "hand")
    again_said = ""
except hour_run.Refused as e:
    again_said = str(e)
check("...a save that has its sidecar is never stamped over", "already there" in again_said, again_said)
hand_start = dict(MARKET, start={"save": "hand", "facts": {"level": 1, "place": "guild_house"}})
hand_start["start"]["facts"]["place"] = "trading_square"
res = play(script(hand_start), "stamped_start", kept=WORK / "stamp")
check("...and a segment begins from it with no hash in the script: the stamp is the check", res["runs"][0]["thrown_out"] is None, res["runs"][0]["thrown_out"])
res = quiet(hour_run.run_script, hour_run.normalized(script(hand_start), WORK / "stamp", check_saves=False), WORK / "stamped_live", WORK / "stamp", stub=stub, live=True)
check("...a live run accepts a save made by hand (a person played it on a model they chose); only a save the stand-in made is refused it", res["runs"][0]["thrown_out"] is None, res["runs"][0]["thrown_out"])

# ---- a line the turn left no row for is its own outcome, with why
res = play(script(dict(FIELDS, keep="", lines=[{"say": "#help", "expect": {"handled_by": "interpret", "kinds": ["look"]}}])), "norow")
r0 = res["runs"][0]
row = [r for r in rec(r0) if r["row"] == "line"][0]
check("a line no row of the turn log answers to is counted apart (no row), never as a misread, and the record says why",
      row["outcome"] == "no_row" and row["misread"] is None and row["no_row_why"] and r0["counts"]["misread"] == 0 and r0["counts"]["no_row"] == 1
      and r0["counts"]["by_kind"]["look"]["no_row"] == 1, (row["outcome"], row["no_row_why"], r0["counts"]))

# ---- a fight's reading is the intent the fight's reader returned, validated: the same object interp_eval judges
from scenes import combat_scene as cscene
from llm.contracts import fight_intent_contract
was_interpret = cscene.CombatScene.interpret
cscene.CombatScene.interpret = lambda self, text: fight_intent_contract(["r"])(kind="move", move="high_ground", zone="r", summary="up")
try:
    seen_intents = hour_run.Replies()
    with hour_run.fight_readings(seen_intents):
        returned = cscene.CombatScene.interpret(None, "I go up onto the rise.")
        wrapped = cscene.CombatScene.interpret is not was_interpret
    check("the fight's reader is wrapped for the arm and what it returns is kept as the validated intent (defaults left out), the reader's own return unchanged, the class put back after",
          wrapped and returned.zone == "r" and seen_intents.items == [("CombatIntent", {"kind": "move", "move": "high_ground", "zone": "r", "summary": "up"})]
          and hour_run.reading_of({"handled_by": "combat"}, seen_intents.items)["first"] == {"kind": "move", "move": "high_ground", "zone": "r"}, seen_intents.items)
finally:
    cscene.CombatScene.interpret = was_interpret

# ---- a kept save is kept once, from the control arm of the first pair that stands, never over another, from no rejected pair
kp = WORK / "kept_pairs"
on_seen[0] = 0
def first_on_fails(line):
    if line == L4 and combat.RULES["move_names_zone"]:
        on_seen[0] += 1
        if on_seen[0] == 1:
            return [{"kind": "look"}]                                  # the first on arm does not walk to the market: its pair is rejected
    return PLANS[line]
SAYS[L4] = first_on_fails
keeper = dict(pr, keep="kept_once")
res = play(script(keeper), "keep_pairs", pairs=2, kept=kp)
runs_k = res["runs"]
check("a save is kept once: from the off arm of the first pair that stands (the second, the first being rejected), and from no arm of a rejected pair",
      res["pairs"]["rejected"] == 1 and [r["counted"] for r in runs_k] == [False, False, True, True] and runs_k[2]["kept"] == str(kp / "kept_once.db") and (kp / "kept_once.db").is_file()
      and runs_k[0]["kept"] is None and not (Path(runs_k[0]["folder"]) / hour_run.HERE).exists() and not (Path(runs_k[2]["folder"]) / hour_run.HERE).exists()
      and sorted(f.name for f in kp.iterdir()) == ["kept_once.db", "kept_once.json"], ([r["kept"] for r in runs_k], sorted(f.name for f in kp.iterdir())))
side_k = json.loads((kp / "kept_once.json").read_text(encoding="utf-8"))
check("...the save says which model made it (the stand-in), and a run on the real model refuses to begin from it",
      side_k["made_on"] == "stand-in", side_k.get("made_on"))
live_try = quiet(hour_run.run_script, hour_run.normalized(script(dict(MARKET, start={"save": "kept_once", "facts": {"level": 1}})), kp, check_saves=False), WORK / "live_try", kp, stub=stub, live=True)
t = live_try["runs"][0]["thrown_out"]
check("...a live run is thrown out at the start of a segment whose save was made on the stand-in", t and t["why"] == "start" and "stand-in" in t["says"], t)
SAYS[L4] = lambda line: PLANS[line]
try:
    quiet(hour_run.run_script, hour_run.normalized(script(keeper), KEPT, check_saves=False), WORK / "keep_default", hour_run.KEPT, pairs=0, stub=stub, keep=True)
    default_said = ""
except hour_run.Refused as e:
    default_said = str(e)
check("a stand-in run does not keep saves in the repository's own folder of kept saves", "does not keep saves" in default_said and not (WORK / "keep_default").exists(), default_said)
SAYS[L4] = PLANS[L4]
none_stands = play(script(dict(keeper, lines=[say(L1, "look", after={"place": "guild_house"})])), "keep_none", pairs=1, kept=WORK / "kept_nothing")
check("a save is not kept from an arm that was thrown out", not (WORK / "kept_nothing" / "kept_once.db").exists(), none_stands["pairs"])

# ---- nothing reached the repository's folders; an output inside them is refused
check("no run wrote under the repository's saves/, logs/ or data/measured (every write of this process is watched)", not WATCH["hits"], WATCH["hits"][:4])
for inside in [ROOT / sub / "hour_out" for sub in hour_run.OWNER]:
    try:
        quiet(hour_run.run_script, hour_run.normalized(script(dict(FIELDS, keep="")), KEPT, check_saves=False), inside, KEPT, pairs=0, stub=stub)
        said = ""
    except hour_run.Refused as e:
        said = str(e)
    check(f"an output folder inside {inside.parent.relative_to(ROOT)} is refused, in words, and nothing is made there", "inside the repository" in said and not inside.exists(), said)
check("...and a kept-saves folder inside saves/ is refused too", hour_run.refuses(ROOT / hour_run.OWNER[0] / "kept") != "" and hour_run.refuses(WORK) == "")
check("...nor did a refused one, which made nothing before it said no", not WATCH["hits"], WATCH["hits"][:4])

# ---- the command line: the stand-in plays a script, keeps a save, refuses to keep it twice, refuses an output inside the repository, reads a script on its own
import subprocess
cli = WORK / "cli.yaml"
cli.write_text("""switches:
  zones: {where: "engine.combat:RULES", key: move_names_zone, off: false, on: true}
segments:
  - id: fields
    start: {seed: 719, tutorial: false, facts: {level: 1}}
    pair: zones
    keep: cli_after
    lines:
      - say: "I examine the carvings on the old well"
        expect: {handled_by: interpret, kinds: [look]}
""", encoding="utf-8")
def tool(*a):
    return subprocess.run([sys.executable, "tools/hour_run.py", *a], capture_output=True, text=True, encoding="utf-8", timeout=300)
ran = tool(str(cli), "--out", str(WORK / "cli_out"), "--kept", str(WORK / "cli_kept"), "--pairs", "1", "--keep")
summary = json.loads((WORK / "cli_out" / "summary.json").read_text(encoding="utf-8")) if (WORK / "cli_out" / "summary.json").exists() else {}
check("tools/hour_run.py plays a script on the stand-in model from the command line: a pair, a save kept, a summary, exit 0",
      ran.returncode == 0 and summary.get("pairs", {}).get("made") == 1 and (WORK / "cli_kept" / "cli_after.db").is_file() and "misreads are not counted" in ran.stdout, (ran.returncode, ran.stdout[-400:], ran.stderr[-400:]))
again = tool(str(cli), "--out", str(WORK / "cli_out2"), "--kept", str(WORK / "cli_kept"), "--keep")
check("...a save already kept is not kept again: said so, exit 2, nothing played", again.returncode == 2 and "already kept" in again.stdout and not (WORK / "cli_out2" / "summary.json").exists(), (again.returncode, again.stdout[-300:]))
bare_keep = tool(str(cli), "--out", str(WORK / "cli_out3"), "--keep")
check("...--keep without a --kept folder is refused on the command line (the repository's own is never the default for a keep), nothing played", bare_keep.returncode == 2
      and "--keep needs --kept" in bare_keep.stdout and not (WORK / "cli_out3").exists(), (bare_keep.returncode, bare_keep.stdout[-300:]))
logs_before = sorted(p.name for p in (ROOT / "logs").glob("hour*")) if (ROOT / "logs").exists() else []
live_refused = tool(str(cli), "--live", "--out", str(ROOT / "logs" / "hour_cli_live"), "--kept", str(WORK / "cli_kept2"))
check("...a live run's folders are refused before any server is started (no <out>/server is made), exit 2", live_refused.returncode == 2 and "inside the repository" in live_refused.stdout
      and not (ROOT / "logs" / "hour_cli_live").exists(), (live_refused.returncode, live_refused.stdout[-300:]))
inside = tool(str(cli), "--out", str(ROOT / "logs" / "hour_cli"), "--kept", str(WORK / "cli_kept2"))
check("...an output folder inside the repository's logs/ is refused on the command line, exit 2, nothing made", inside.returncode == 2 and "inside the repository" in inside.stdout and not (ROOT / "logs" / "hour_cli").exists(), (inside.returncode, inside.stdout[-300:]))
stamp_cli = tool("--stamp", "hand2", "--kept", str(WORK / "stamp"), str(cli))
check("...--stamp writes a hand-made save's sidecar from the command line, and refuses a folder inside the repository", stamp_cli.returncode == 0 and (WORK / "stamp" / "hand2.json").is_file()
      and tool("--stamp", "x", "--kept", str(ROOT / "logs" / "hour_stamp"), str(cli)).returncode == 2, (stamp_cli.returncode, stamp_cli.stdout[-200:], stamp_cli.stderr[-200:]))
checked = tool(str(path), "--kept", str(KEPT), "--check")
check("--check reads a script and says what is wrong, exit 2, playing nothing", checked.returncode == 2 and "no expected reading" in checked.stdout, (checked.returncode, checked.stdout[-300:]))
checked = tool(str(cli), "--check")
check("...and for one that is right says so, exit 0", checked.returncode == 0 and "no problem" in checked.stdout, (checked.returncode, checked.stdout[-300:]))

# ---- the reading of a line the fight's reader took, from what the model returned
row = {"handled_by": "combat", "text": "I go up onto the rise.", "place": "south_fields"}
got = hour_run.reading_of(row, [("CombatIntent", {"kind": "move", "move": "high_ground", "target": "e1", "zone": "r", "summary": ""})])
check("a fight's line is read from the intent the fight's reader got from the model (the row of a fight's line holds none), as a fight case is",
      got["handled_by"] == "fight" and got["kinds"] == ["move"] and got["first"]["zone"] == "r" and got["steps"] == [got["first"]], got)
fake = types.SimpleNamespace(combat=types.SimpleNamespace(fight=types.SimpleNamespace(round=3)), present=[types.SimpleNamespace(id="maren", name="Maren")],
                             player=types.SimpleNamespace(location="greywood", character=types.SimpleNamespace(level=2, companions=[]), party=[]), acting="player")
fake.player_of = lambda who: fake.player
facts = hour_run.facts_now(fake, None, "player")
check("the facts of a scene in a fight: the place, the level, the party, in a fight or not, its round, who is present",
      facts["fight"] is True and facts["round"] == 3 and facts["place"] == "greywood" and facts["level"] == 2 and facts["party"] == [] and "maren" in facts["present"], facts)
check("...a fact is held by its own comparison: a person present is by name or id, a round is exact",
      hour_run.holds("present", ["Maren"], facts["present"]) and not hour_run.holds("present", ["bram"], facts["present"])
      and hour_run.holds("round", 3, 3) and not hour_run.holds("round", 2, 3))
WATCH["on"] = False
logs_after = sorted(p.name for p in (ROOT / "logs").glob("hour*")) if (ROOT / "logs").exists() else []
check("...and the command line's refusals (another process, which the hook cannot see) made nothing in the folder they were refused, by its listing before and after",
      not WATCH["hits"] and logs_before == logs_after == [], (logs_before, logs_after, WATCH["hits"][:4]))
src = (ROOT / "tools" / "hour_run.py").read_text(encoding="utf-8")
import re as _re
check("the runner reads the acting character's own record (player_of), never the scene's `player`; its header names pillar 2; the header says nothing is read for the first result yet",
      not _re.search(r"\bws\.player\b(?!_)", src) and "Pillar 2" in src.split(chr(10) + chr(10))[0] and "Pillar 7" not in src, "")

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
