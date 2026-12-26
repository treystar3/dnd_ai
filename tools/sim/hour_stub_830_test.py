"""(f830) The hour's runner on the stand-in model, from the command line (tools/hour_run.py), follows its script, and says so.

The stand-in used to read every line as `look`, so no run from the command line left the first place. Now the stand-in answers each scripted line
with that line's own expected reading (the corpus's `expect`): a move walks, a fight's lines are read as a fight's. Held here:
- --only names the segments to run and needs only those: a later segment's kept save need not exist; a segment that is not in the script is refused;
- a command-line run on the stand-in walks to another place, enters a fight and plays a move to a zone, a guard and an attack as scripted lines, the
  fight's turns stamped (first_result, pane_handed) and the round's facts on the judge's card;
- such a run says, in each line's record (reading_from: "script") and in the summary and the report, that the readings were the script's own and that
  misreads are not counted: no misread table, and no row of zeros that reads as none; its kept saves are still made on the stand-in, which a live
  run refuses; a run whose stand-in is not following the script (a test's own) still counts misreads and says reading_from "stand-in";
- a scripted line whose expect leaves open a field the stand-in's answer needs (a move with no destination, an attack with no target) is named, and its
  arm is thrown out as unanswerable before a line is played;
- a question a line brings up (the fork on the way out east of Parth) is answered from the line's `answers`, each answer's row saying so; with no answers
  the run is thrown out as a prompt with the question's words and the words last shown;
- the tutorial: Maren comes over at a turn's end and holds no question (f859), so the line after the walk to Parth is the reader's as scripted.
Run: python tools/sim/hour_stub_830_test.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
import yaml

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(tempfile.mkdtemp(prefix="hour_stub_830_"))
import atexit
atexit.register(shutil.rmtree, WORK, True)
import hour_run

def tool(*a):
    return subprocess.run([sys.executable, "tools/hour_run.py", *a], capture_output=True, text=True, encoding="utf-8", timeout=600)

def rows_of(run_folder, seg, arm="control"):
    return [json.loads(l) for l in (Path(run_folder) / seg / arm / "record.jsonl").read_text(encoding="utf-8").splitlines()]

MOVE = lambda to: {"handled_by": "interpret", "kinds": ["move"], "moves": [to]}
START = {"seed": 719, "tutorial": False, "facts": {"level": 1, "place": "south_fields"}}

# ---------------------------------------------------------------- --only
two = {"segments": [
    {"id": "first", "start": START, "lines": [{"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}}]},
    {"id": "later", "start": {"save": "never_kept", "facts": {"level": 1}}, "lines": [{"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}}]}]}
two_path = WORK / "two.yaml"
two_path.write_text(yaml.safe_dump(two), encoding="utf-8")
KEPT = WORK / "kept"
whole = hour_run.script_problems(two, KEPT)
only = hour_run.script_problems(two, KEPT, only=["first"])
check("a script whose later segment names a save that does not exist is refused whole, and with --only its first segment alone it is read with no problem",
      any("never_kept" in p for p in whole) and only == [], (whole, only))
check("--only naming a segment the script does not have is refused, in words, with the ids it has",
      any("nowhere" in p and "first" in p for p in hour_run.script_problems(two, KEPT, only=["nowhere"])), hour_run.script_problems(two, KEPT, only=["nowhere"]))
ran = tool(str(two_path), "--out", str(WORK / "only_out"), "--kept", str(KEPT), "--only", "first")
check("the command line runs the named segment of such a script and stands, exit 0 (the other segment is neither read nor played)",
      ran.returncode == 0 and (WORK / "only_out" / "first" / "control" / "record.jsonl").is_file() and not (WORK / "only_out" / "later").exists(), (ran.returncode, ran.stdout[-300:], ran.stderr[-300:]))
refused = tool(str(two_path), "--out", str(WORK / "only_out2"), "--kept", str(KEPT), "--only", "nowhere")
check("...and --only with a segment that is not there exits 2 and plays nothing", refused.returncode == 2 and "nowhere" in refused.stdout and not (WORK / "only_out2").exists(), (refused.returncode, refused.stdout[-300:]))

# ---------------------------------------------------------------- the stand-in follows the script: a walk, a fight, a move to a zone, a guard, an attack
FIGHT = {"segments": [{"id": "wood", "keep": "in_the_wood", "start": START, "lines": [
    {"say": "I head to Parth.", "expect": MOVE("parth"), "after": {"place": "parth"}},
    {"say": "I go to the Greywood.", "expect": MOVE("greywood"), "after": {"place": "greywood", "fight": True}},
    {"say": "I back into the dense brush.", "expect": {"handled_by": "fight", "kinds": ["move"], "first": {"move": "closer", "zone": "z2"}}, "after": {"fight": True}},
    {"say": "I guard.", "expect": {"handled_by": "fight", "kinds": ["defend"]}, "after": {"fight": True}},
    {"say": "I use brutal strike on wolf 1.", "expect": {"handled_by": "fight", "kinds": ["ability"], "first": {"ability": "brutal_strike", "target": "e1"}}},
]}]}
fight_path = WORK / "fight.yaml"
fight_path.write_text(yaml.safe_dump(FIGHT), encoding="utf-8")
ran = tool(str(fight_path), "--out", str(WORK / "fight_out"), "--kept", str(KEPT), "--keep")
rows = rows_of(WORK / "fight_out", "wood")
lines = [r for r in rows if r["row"] == "line"]
check("a command-line run on the stand-in walks to another place (Parth, then the Greywood), enters a fight, and stands",
      ran.returncode == 0 and [r["facts"]["place"] for r in lines][:2] == ["parth", "greywood"] and lines[1]["facts"]["fight"] is True and rows[-1]["thrown_out"] is None,
      (ran.returncode, ran.stdout[-500:], [(r["say"], r["facts"]["place"], r["facts"]["fight"]) for r in lines]))
check("...and plays a move to a zone, a guard and an attack as scripted lines, each read as the fight's reader's reading, from the script",
      [r["got"]["handled_by"] for r in lines[2:]] == ["fight"] * 3 and [r["got"]["kinds"] for r in lines[2:]] == [["move"], ["defend"], ["ability"]]
      and lines[2]["got"]["first"].get("move") == "closer" and lines[4]["got"]["first"].get("target") == "e1", [(r["got"]["handled_by"], r["got"]["first"]) for r in lines])
check("...the fight's turns are stamped (a first result, by the pane handed to the runner), and the round's facts are on the judge's card",
      all(r["first_result"] is not None for r in lines[2:]) and [r["first_result_by"] for r in lines[2:4]] == ["pane_handed"] * 2, [(r["first_result"], r["first_result_by"]) for r in lines[2:]])
sheet = subprocess.run([sys.executable, "tools/judge_sheet.py", "pack", str(WORK / "fight_out"), "--out", str(WORK / "sheet")], capture_output=True, text=True, encoding="utf-8")
pack = next((WORK / "sheet" / "pack").glob("pack_*.md")).read_text(encoding="utf-8") if (WORK / "sheet" / "pack").exists() else ""
cards = pack.split("## Card ")[1:]
check("...(the judge's sheet is made from the run and a card holds the round's settled facts: who attacked whom, for how much)",
      sheet.returncode == 0 and any("damage" in c and "(the record holds no fact" not in c for c in cards), (sheet.returncode, sheet.stdout[-200:], sheet.stderr[-200:], len(cards)))
check("every line of such a run says in its record that its reading came from the script (a line an intercept took says it was not read at all)",
      all(r["reading_from"] == "script" for r in lines), [r["reading_from"] for r in lines])
summary = json.loads((WORK / "fight_out" / "summary.json").read_text(encoding="utf-8"))
check("the summary says the readings were the script's own and that misreads are not counted, and holds no misread counts to be read as none",
      summary["readings_from"] == "script" and "not counted" in summary["misreads"] and all("misread" not in v for by in summary["by_arm"].values() for v in by.values())
      and all("misread" not in (r["counts"] or {}) for r in summary["runs"]), (summary.get("readings_from"), summary.get("misreads"), summary["by_arm"]))
check("the report says so in words, prints no table of misreads, and no line of zeros that reads as none",
      "the readings were the script's own" in ran.stdout and "misreads are not counted" in ran.stdout and "misreads by kind" not in ran.stdout and "0 misread" not in ran.stdout, ran.stdout[:900])
side = json.loads((KEPT / "in_the_wood.json").read_text(encoding="utf-8"))
live = hour_run.start_missing({"id": "next", "start": {"save": "in_the_wood", "facts": {"level": 1}}}, KEPT, True)
check("the save such a run keeps is still made on the stand-in, and a live run refuses to begin from it", side["made_on"] == "stand-in" and live and "stand-in" in live["says"], (side.get("made_on"), live))

# a stand-in that is not following the script (a test's own) counts misreads as before, and its rows say the reading was the stand-in's
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
os.environ.setdefault("MERAVIA_NO_SERVER", "1")
plain = {"segments": [{"id": "plain", "start": START, "lines": [{"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}}]}]}
res = hour_run.run_script(hour_run.normalized(plain, KEPT, check_saves=False), WORK / "plain_out", KEPT, stub=stub)
prow = [r for r in rows_of(WORK / "plain_out", "plain") if r["row"] == "line"][0]
check("a stand-in of a test's own, not following any script, still counts the misreads and says reading_from 'stand-in'",
      prow["reading_from"] == "stand-in" and prow["outcome"] == "right" and res["by_arm"]["control"]["look"]["right"] == 1 and "readings_from" not in res, (prow["reading_from"], res.get("by_arm")))

# ---------------------------------------------------------------- a line whose expect cannot be answered: the reader's own contract is the test
for what, expect, word in (("a reading that names no kind", {"handled_by": "interpret", "not_by": ["exit"]}, "kind"),
                           ("a fight reading of a kind the fight's reader does not have", {"handled_by": "fight", "kinds": ["buy"]}, "kind"),
                           ("a step with a field the contract refuses", {"handled_by": "interpret", "kinds": ["look"], "first": {"count": "many"}}, "count")):
    bad_script = {"segments": [{"id": "open", "start": START, "lines": [{"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}},
                                                                        {"say": "I do the thing.", "expect": expect}]}]}
    p = WORK / "open.yaml"
    p.write_text(yaml.safe_dump(bad_script), encoding="utf-8")
    out = WORK / f"open_out_{word}_{len(what)}"
    ran = tool(str(p), "--out", str(out), "--kept", str(KEPT))
    r_ = [r for r in rows_of(out, "open") if r["row"] == "end"][0]
    t_ = r_["thrown_out"]
    check(f"{what}: the line is named and the arm is thrown out as unanswerable before a line is played",
          ran.returncode == 1 and t_ and t_["why"] == "unanswerable" and t_["line"] == 2 and word in t_["says"] and not [r for r in rows_of(out, "open") if r["row"] == "line"], (ran.returncode, t_))
for what, expect in (("a buy that names only its ware", {"handled_by": "interpret", "kinds": ["buy"], "first": {"ware": "lantern"}}),
                     ("a buy that names only its item", {"handled_by": "interpret", "kinds": ["buy"], "first": {"item": "lantern"}}),
                     ("a move that names no destination", {"handled_by": "interpret", "kinds": ["move"]}),
                     ("a fight's attack that names no target", {"handled_by": "fight", "kinds": ["attack"]}),
                     ("a fight's move that names only its zone", {"handled_by": "fight", "kinds": ["move"], "first": {"zone": "z2"}})):
    check(f"{what} is answered with what the expect states and no more (the reader's contract accepts it)",
          hour_run.unanswerable({"id": "s", "lines": [{"say": "x", "expect": expect}]}) is None and hour_run.stand_in_reading(expect))

# ---------------------------------------------------------------- what read a line is what the turn says took it
check("the source of a reading is named from what took the line, by the game's own names: a reader (interpret, the fight's), an intercept, an answer, or no row",
      hour_run.reading_source("interpret", True, True) == "script" and hour_run.reading_source("fight", True, True) == "script"
      and hour_run.reading_source("interpret", False, True) == "stand-in" and hour_run.reading_source("interpret", False, False) == "model"
      and hour_run.reading_source("interpret", True, True, given=False) == "stand-in" and hour_run.reading_source("fight", True, True, given=False) == "stand-in"
      and hour_run.reading_source("trial", True, True) == "intercept" and hour_run.reading_source("exit", False, False) == "intercept"
      and hour_run.reading_source("answer:fork", True, True) == "answer" and hour_run.reading_source("nothing", True, True) == "none", "")
# (f859) her questions are gone: the way out east of Parth forks and asks which road; seed 722 walks to the fork with nothing on the road
SHORTCUT = """import runpy, sys
sys.path[:0] = [".", "tools"]
from engine import candidates
candidates.I.update(exit_shortcut_aside=False, ways_out_shown=False)
sys.argv = ["tools/hour_run.py", *sys.argv[1:]]
runpy.run_path("tools/hour_run.py", run_name="__main__")"""


def with_shortcut(*a):
    """(f1048) The runner in a game whose exit shortcut is on duty: the one intercept that takes a line and asks on."""
    return subprocess.run([sys.executable, "-c", SHORTCUT, *a], capture_output=True, text=True, encoding="utf-8", timeout=600)


FORK_START = {"seed": 722, "tutorial": False, "facts": {"level": 1, "place": "south_fields"}}
FORK_LINE = "I head out of town to the east."
FORK_HINT = "(no fork asked? seed 722 may have met a road event before the fork: the walk out rolls them)"
mixed = {"segments": [{"id": "mix", "start": FORK_START, "lines": [
    {"say": "I head to Parth.", "expect": MOVE("parth")},
    {"say": FORK_LINE, "expect": {"handled_by": "interpret", "kinds": ["look"]}, "answers": ["I turn back."]}]}]}
p = WORK / "mixed.yaml"
p.write_text(yaml.safe_dump(mixed), encoding="utf-8")
ran = with_shortcut(str(p), "--out", str(WORK / "mixed_out"), "--kept", str(KEPT))
mrows = rows_of(WORK / "mixed_out", "mix")
ml = [r for r in mrows if r["row"] == "line"]
msummary = json.loads((WORK / "mixed_out" / "summary.json").read_text(encoding="utf-8"))
check("a line scripted as one the reader reads, that an intercept took and asked on (the way out, at the fork): the record says the reader was not asked "
      "(intercept), counts it apart as taken by something else than the script said, and holds nothing in a form that reads as a misread",
      ml[1]["reading_from"] == "intercept" and ml[1]["outcome"] == "taken_by_other" and ml[1]["problems"] == [] and "exit" in " ".join(ml[1]["game_differs"])
      and ml[0]["reading_from"] == "script" and ml[0]["outcome"] == "scripted", [(r["reading_from"], r["outcome"], r.get("game_differs")) for r in ml])
arows = [r for r in mrows if r["row"] == "answer"]
mp = ml[1]["prompts"] if len(ml) > 1 else []
check("...the fork's question was asked and the script's answer typed and taken as its answer (answer:fork); the run is not thrown out",
      msummary["runs"][0]["thrown_out"] is None and len(mp) == 1 and mp[0]["kind"] == "fork" and mp[0]["answer"] == "I turn back."
      and mp[0]["scripted"] is True and mp[0]["handled_by"] == "answer:fork", (FORK_HINT, msummary["runs"][0]["thrown_out"], mp))
check("...the answers' rows say they were answers, and the summary and the report print the line and what took it, apart from the lines the script said",
      len(arows) >= 1 and all(r["reading_from"] == "answer" for r in arows)
      and msummary["runs"][0]["differs"][0]["was"] == "exit"
      and "taken by something other than the script said" in ran.stdout and "exit" in ran.stdout and "out of town to the east" in ran.stdout, ran.stdout[:700])
unans = {"segments": [{"id": "una", "start": FORK_START, "lines": [
    {"say": "I head to Parth.", "expect": MOVE("parth")},
    {"say": FORK_LINE, "expect": {"handled_by": "exit"}},
    {"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}}]}]}
p = WORK / "unanswered.yaml"
p.write_text(yaml.safe_dump(unans), encoding="utf-8")
with_shortcut(str(p), "--out", str(WORK / "una_out"), "--kept", str(KEPT))
usummary = json.loads((WORK / "una_out" / "summary.json").read_text(encoding="utf-8"))
ut = usummary["runs"][0]["thrown_out"] or {}
ul = [r for r in rows_of(WORK / "una_out", "una") if r["row"] == "line"]
up = ul[1]["prompts"] if len(ul) > 1 else []
check("the same question with no answer in the script throws the run out as a prompt, with the question's words and the words last shown kept; the next line is not played",
      ut.get("why") == "prompt" and ut.get("line") == 2 and "The road forks" in (ut.get("found") or {}).get("question", "") and len(ul) == 2
      and len(up) == 1 and up[0]["scripted"] is False and up[0]["answer"] is None and up[0]["question"] == ut["found"]["question"] and "Which way?" in up[0]["shown_last"],
      (FORK_HINT, ut, up))
reverse = {"segments": [{"id": "rev", "start": START, "lines": [{"say": "I look around.", "expect": {"handled_by": "exit"}}]}]}
p = WORK / "reverse.yaml"
p.write_text(yaml.safe_dump(reverse), encoding="utf-8")
ran = tool(str(p), "--out", str(WORK / "rev_out"), "--kept", str(KEPT))
rl = [r for r in rows_of(WORK / "rev_out", "rev") if r["row"] == "line"][0]
check("a line scripted as an intercept's that the reader read: the script gave the reader no reading, so the stand-in answered as it does by itself (reading_from stand-in), and the game's reading of it differs from what the script said",
      rl["reading_from"] == "stand-in" and rl["outcome"] == "taken_by_other" and "interpret" in " ".join(rl["game_differs"]), (rl["reading_from"], rl["outcome"], rl.get("game_differs")))

# ---------------------------------------------------------------- the judge's sheet and the pairs say what the run was
head_text = (WORK / "sheet" / "pack" / "pack_1.md").read_text(encoding="utf-8")
key = json.loads((WORK / "sheet" / "key.json").read_text(encoding="utf-8"))
check("a judge's pack made from a stand-in run that followed its script says so at its head and in its key, in plain words",
      "played on the stand-in model" in head_text.split("## Card")[0] and "script's own" in head_text.split("## Card")[0] and key["run"]["made_on"] == "stand-in" and key["run"]["readings_from"] == "script", head_text[:600])
(WORK / "reads.txt").write_text("# no marks yet\n", encoding="utf-8")
sc = subprocess.run([sys.executable, "tools/judge_sheet.py", "score", str(WORK / "sheet"), str(WORK / "reads.txt")], capture_output=True, text=True, encoding="utf-8")
check("...and the scores carry the same mark", "played on the stand-in model" in sc.stdout and "played on the stand-in model" in (WORK / "sheet" / "scores.md").read_text(encoding="utf-8"), sc.stdout[:300])
pairs_script = {"switches": {"zones": {"where": "engine.combat:RULES", "key": "move_names_zone", "off": False, "on": True, "reads": "engine.combat:move_names_zone"}},
                "segments": [{"id": "pr", "pair": "zones", "start": START, "lines": [{"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}}]}]}
p = WORK / "pairs.yaml"
p.write_text(yaml.safe_dump(pairs_script), encoding="utf-8")
ran = tool(str(p), "--out", str(WORK / "pairs_out"), "--kept", str(KEPT), "--pairs", "1")
psum = json.loads((WORK / "pairs_out" / "summary.json").read_text(encoding="utf-8"))
sentence = "on the stand-in the arms' readings are the script's own"
at = ran.stdout.find(sentence)
check("a pair on a stand-in run that follows its script says, in one line above the off and on tables and in the summary, that both arms got the script's own readings and nothing here measures the switch",
      at != -1 and 0 <= at < ran.stdout.find("turn seconds by shape, off arms") and sentence in psum["pairs_note"] and "measures the switch" in ran.stdout, (at, ran.stdout[:600]))


# ---------------------------------------------------------------- a reading the reader could never return is no answer: extra fields are refused, and the zone is the key's
from engine import combat
for what, expect in (("a fight's attack with a field the reader has not", {"handled_by": "fight", "kinds": ["attack"], "first": {"target": "nobody_here", "bogus": 1}}),
                     ("a talk carrying a field no reading has", {"handled_by": "interpret", "kinds": ["talk"], "first": {"fly": "yes"}})):
    check(f"{what} is unanswerable as written",
          hour_run.unanswerable({"id": "s", "lines": [{"say": "x", "expect": expect}]}) is not None, "")
check("...a target the scene does not hold is not the contract's to refuse: the reading is given, and the game's refusal is the game's",
      hour_run.unanswerable({"id": "s", "lines": [{"say": "x", "expect": {"handled_by": "fight", "kinds": ["attack"], "first": {"target": "nobody_here"}}}]}) is None)
zoned = {"handled_by": "fight", "kinds": ["move"], "first": {"move": "closer", "zone": "z2"}}
with hour_run.flipped({"where": "engine.combat:RULES", "key": "move_names_zone", "off": False, "on": True}, True):
    on_reading, on_dropped = hour_run.stand_in_reading(zoned)
with hour_run.flipped({"where": "engine.combat:RULES", "key": "move_names_zone", "off": False, "on": True}, False):
    off_reading, off_dropped = hour_run.stand_in_reading(zoned)
check("a fight move naming a zone is given with the key on (the zone variant of the reader's contract), and with it off is given without the zone, the zone named as not given",
      on_reading.get("zone") == "z2" and on_dropped == {} and "zone" not in off_reading and off_dropped == {"zone": "z2"}, (on_reading, on_dropped, off_reading, off_dropped))
# one of each kind the draft script uses (its file is not in the tree: the cases are the test's own)
DRAFT_KINDS = ["look", "search", "talk", "buy", "sell", "haggle", "give", "steal", "ability", "board", "accept_quest", "hand_over", "join_guild"]
cases = [{"handled_by": "interpret", "kinds": [k]} for k in DRAFT_KINDS] + [MOVE("parth"), {"handled_by": "interpret", "kinds": ["move", "talk"], "moves": ["tilted_plough"]},
         {"handled_by": "exit"}, {"handled_by": "hire"},
         {"handled_by": "fight", "kinds": ["move"]}, {"handled_by": "fight", "kinds": ["defend"]}, {"handled_by": "fight", "kinds": ["ability"]}]
check("a line of each kind the hour's draft uses (a look to a join, a move, an intercept's, a hire's, a fight's move, guard and ability) passes the check",
      all(hour_run.unanswerable({"id": "s", "lines": [{"say": "x", "expect": e}]}) is None for e in cases), [e for e in cases if hour_run.unanswerable({"id": "s", "lines": [{"say": "x", "expect": e}]})])
FIGHTP = json.loads(json.dumps(FIGHT))
FIGHTP["switches"] = {"zones": {"where": "engine.combat:RULES", "key": "move_names_zone", "off": False, "on": True, "reads": "engine.combat:move_names_zone"}}
FIGHTP["segments"][0].pop("keep")
FIGHTP["segments"][0]["pair"] = "zones"
p_ = WORK / "fightp.yaml"
p_.write_text(yaml.safe_dump(FIGHTP), encoding="utf-8")
ran = tool(str(p_), "--out", str(WORK / "fightp_out"), "--kept", str(KEPT), "--pairs", "1")
off_l = [r for r in rows_of(WORK / "fightp_out", "wood", "p1_off") if r["row"] == "line"][2]
on_l = [r for r in rows_of(WORK / "fightp_out", "wood", "p1_on") if r["row"] == "line"][2]
check("a pair on the zone key: the off arm's reading is given without the zone and the record says so plainly (not given: the zone), the line is not counted as changed by the game, and the on arm's reading holds the zone",
      off_l["stand_in_not_given"] == {"zone": "z2"} and off_l["outcome"] == "scripted" and off_l["game_differs"] == [] and on_l["got"]["first"].get("zone") == "z2" and not on_l["stand_in_not_given"]
      and "the zone key is off in this arm: the stand-in gave the reading without the zone" in ran.stdout and "changed by the game's repairs" not in ran.stdout, (off_l["stand_in_not_given"], off_l["outcome"], ran.stdout[:900]))
check("...and the report's count says 'changed by the game', which is all it can say", "changed by the game," in ran.stdout, ran.stdout[:400])

# ---------------------------------------------------------------- the judge's sheet says what a run was, or that it is not known
sys.path.insert(0, "tools")
import judge_sheet
night_stub, night_real, none_file = WORK / "night_stub", WORK / "night_real", WORK / "night_unknown"
for d, j in ((night_stub, {"stub": True}), (night_real, {"stub": False})):
    d.mkdir()
    (d / "run.json").write_text(json.dumps(j), encoding="utf-8")
none_file.mkdir()
old_hour = WORK / "old_hour"
old_hour.mkdir()
(old_hour / "rec.jsonl").write_text(json.dumps({"row": "run", "stub": True}) + "\n", encoding="utf-8")
(old_hour / "summary.json").write_text(json.dumps({"runs": [{"record": str(old_hour / "rec.jsonl")}]}), encoding="utf-8")
UNKNOWN = "Not known whether this run was played on the real model."
check("a night run played on the stand-in (its run.json says so) is marked as the stand-in's; one that says it was real is not marked; one with no record says it is not known",
      "played on the stand-in model" in judge_sheet.run_note(night_stub).get("words", "") and judge_sheet.run_note(night_real) == {} and judge_sheet.run_note(none_file).get("words") == UNKNOWN,
      (judge_sheet.run_note(night_stub), judge_sheet.run_note(night_real), judge_sheet.run_note(none_file)))
check("...an hour's summary from before the mark (no made_on) is read from its first record's head, and marked", "played on the stand-in model" in judge_sheet.run_note(old_hour).get("words", ""), judge_sheet.run_note(old_hour))

# ---------------------------------------------------------------- (f859) the tutorial: she comes over at a turn's end and holds no question
tut = {"segments": [{"id": "tut", "start": {"seed": 719, "facts": {"level": 1, "place": "south_fields"}}, "lines": [
    {"say": "I head to Parth.", "expect": MOVE("parth")},
    {"say": "I look around.", "expect": {"handled_by": "interpret", "kinds": ["look"]}}]}]}
p = WORK / "tut.yaml"
p.write_text(yaml.safe_dump(tut), encoding="utf-8")
ran = tool(str(p), "--out", str(WORK / "tut_out"), "--kept", str(KEPT))
trows = [r for r in rows_of(WORK / "tut_out", "tut") if r["row"] == "line"]
check("on the stand-in the tutorial walks to Parth and the next line there is the reader's, as the script said: no question is left open for a script to answer",
      len(trows) == 2 and trows[0]["facts"]["place"] == "parth" and trows[1]["outcome"] == "scripted" and not trows[-1].get("prompts"),
      [(r.get("outcome"), r.get("prompts")) for r in trows])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
