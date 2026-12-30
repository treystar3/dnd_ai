"""(f820) The counts of docs/design/42 row 3c, in the tools: today's send-backs by the check that made them and how each ended, the sheet a
judge fills for what reached the page, and the turns over the bar beside every median and percentile of a turn's seconds.

The results pass (rows 4b and 4d) is not built, so "a result the prose contradicts, caught" has no count yet; what is counted is what the
gateway, the output gate, the content guard and the narrator's rewrite send back today, named by the code's own names and by the words data
gave as their reasons. Held here, on the stand-in model, on turns really played through the hour's runner (tools/hour_run.py, which types its
lines through tools/nightrun.py's Run) and through the night run itself, and on real gateway calls:
- every check the code names is in the tool's table and the table names nothing the code does not (a new reason cannot go uncounted);
- the endings, read from fields only: a retry that passed, a stand-in told for the very task that was lost, the turn rolled back, a written
  fallback, a rewrite shown, a draft kept, a draft kept after a failed rewrite; anything else is not joined, never guessed;
- the bar is the one in data, read in one place, and a turn over it (an injected clock) is counted beside the median and the 90th percentile;
  an answer to a question is a turn, with its own row, its own time and its own card;
- a table never reads nought for what was not counted: rows with no record, and the send-backs this tool only lists, are said so;
- the sheet: cards in an order of a seed kept in the key, no arm or segment on a card, facts uncut or marked cut, read back into counts per
  reader and arm, an unfinished sheet said to be, agreement and where readers differ.
Run: python tools/sim/turn_counts_820_test.py"""
import atexit
import contextlib
import inspect
import io
import json
import os
import re
import shutil
import statistics
import sys
import tempfile
import time as _time
from pathlib import Path
for _name in ("MERAVIA_SAVES", "MERAVIA_LOGS"):
    if not os.environ.get(_name):                       # a run by hand: the test's own folders, never the checkout's
        os.environ[_name] = tempfile.mkdtemp(prefix=_name.lower() + "_")
        atexit.register(shutil.rmtree, os.environ[_name], True)
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
import yaml

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(tempfile.mkdtemp(prefix="turn_counts_820_"))
atexit.register(shutil.rmtree, WORK, True)

try:
    import turn_counts
    import judge_sheet
except ImportError as e:
    check("tools/turn_counts.py and tools/judge_sheet.py are there", False, e)
    print("\nFAILED: " + ", ".join(bad))
    sys.exit(1)
import hour_run
import latency
import card_profile
import live_gate
from engine import hygiene, phantoms, guard, purse
from llm import gateway
from pydantic import BaseModel
from llm.contracts import PlayerLine


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


# ---------------------------------------------------------------- the bar is the one in data, read in one place, and counted strictly over
limit = float(yaml.safe_load((ROOT / "data" / "rules" / "budget.yaml").read_text(encoding="utf-8"))["limit_seconds"])
check("the bar is data/rules/budget.yaml's limit_seconds, read by the one tool reader of it (card_profile.budget_limit), which the live gate and latency go through",
      turn_counts.bar() == limit == card_profile.budget_limit() and "turn_counts.bar()" in inspect.getsource(live_gate.main) and "turn_counts.bar()" in inspect.getsource(latency.turns_table), (turn_counts.bar(), limit))
check("a turn is over the bar when it takes more than it: the limit itself is not over", turn_counts.over_bar([10, limit, limit + 0.5, 2 * limit]) == 2)
tr = turn_counts.time_row([10, 20, 30, limit + 5])
check("a time row is the turns, the median, the 90th percentile and the turns over the bar", tr["n"] == 4 and tr["median"] == statistics.median([10, 20, 30, limit + 5])
      and tr["p90"] == latency.pct([10, 20, 30, limit + 5], .9) and tr["over"] == 1 and tr["limit"] == limit, tr)
check("...and one with no turns says so: no median, no count of nought", turn_counts.time_row([])["median"] is None and turn_counts.time_row([])["over"] is None)
check("latency has no second copy of the 60 (the fallback is gone)", "or 60" not in inspect.getsource(latency.turns_table) and "= 60" not in inspect.getsource(latency.turns_table))
check("a turn's shape is one definition, the live gate's: 'fight' inside a fight, else the row's own word", turn_counts.shape_of({"combat": True, "kind": "talk"}) == "fight"
      and turn_counts.shape_of({"kind": "talk"}) == "talk" and turn_counts.shape_of({"shape": "answer", "kind": "x"}) == "answer" and turn_counts.shape_of({}) == "other"
      and "turn_counts.shape_of" in inspect.getsource(live_gate.timing))

# ---------------------------------------------------------------- the code's own lists against the table, both ways
check("every name the code holds is in the table and the table holds no other: nothing to say", turn_counts.problems() == [], turn_counts.problems())
gateway.CHECKED["newcheck"] = 0
try:
    found = turn_counts.problems()
    check("a check the gateway gains is a problem named (the test fails when the code gains a reason the tool does not know)", any("newcheck" in p for p in found), found)
finally:
    del gateway.CHECKED["newcheck"]
was = turn_counts.GATEWAY
turn_counts.GATEWAY = ("phantom", "stiff")
try:
    found = turn_counts.problems()
    check("...and a check the gateway holds that the table lost is one too", any("purse" in p for p in found), found)
finally:
    turn_counts.GATEWAY = was
check("the gateway's send-backs are four (f848: a speech wholly in brackets) and its two denominators are two, by name",
      set(gateway.CHECKED) == {"told", "phantom", "spoken", "stiff", "purse", "bracketed"} and set(turn_counts.GATEWAY) == {"phantom", "purse", "stiff", "bracketed"}
      and set(turn_counts.DENOMINATORS) == {"told", "spoken"}, (set(gateway.CHECKED), turn_counts.GATEWAY))
check("the checks are grouped as the world's state (a creature not there, coin that did not move, words put in a mouth) and the wording (stiff speech, speech wholly in brackets, stale phrasing, worn words, the output gate, the content guard)",
      {k for k, v in turn_counts.SEND_BACKS.items() if v == "the world's state"} == {"phantom", "purse", "invented speech", "lock or item outcome"}
      and {k for k, v in turn_counts.SEND_BACKS.items() if v == "the wording"} == {"stiff", "bracketed", "stale phrasing", "worn words", "hygiene", "guard"}, turn_counts.SEND_BACKS)

was = turn_counts.HARNESS_TASKS
turn_counts.HARNESS_TASKS = ()
try:
    found = turn_counts.problems()
    check("a gateway task a harness file gains is a problem named (tools/nightbot.py's player_line is the harness's today), so the night bot's calls cannot be counted as the game's",
          any("player_line" in p for p in found), found)
finally:
    turn_counts.HARNESS_TASKS = was
from llm import contracts
check("the harness's call moves no gateway count today, and that is checked: player_line is no narrator task and PlayerLine is no spoken reply", turn_counts.problems() == [])
hygiene.NARRATOR.add("player_line")
try:
    found = turn_counts.problems()
    check("...a harness task that becomes a narrator task is a problem named", any("player_line" in p and "narrator task" in p for p in found), found)
finally:
    hygiene.NARRATOR.discard("player_line")
for flag in ("REPLY", "SPEAKS"):
    setattr(contracts.PlayerLine, flag, True)
    try:
        found = turn_counts.problems()
        check(f"...and one whose answer schema becomes a spoken reply ({flag}) is a problem named", any("player_line" in p and "spoken reply" in p for p in found), found)
    finally:
        delattr(contracts.PlayerLine, flag)
check("...and one with no schema named is a problem too", (lambda: (setattr(turn_counts, "HARNESS_SCHEMAS", {}), any("no answer schema" in p for p in turn_counts.problems()))[1])() and
      turn_counts.__dict__.update(HARNESS_SCHEMAS={"player_line": "PlayerLine"}) is None)
check("...and the harness's own tasks are the ones its files name: player_line", set(turn_counts.HARNESS_TASKS) == {"player_line"})

# the narrator's rewrite names its reasons in prose of its own: every one it can give is one the tool knows
from engine import actor, turnlog
from scenes import voice
class Passage(BaseModel):
    text: str
def resp(text):
    return type("R", (), {"done_reason": "stop", "message": type("M", (), {"content": text})()})()
whys = set()
for draft in ('The road is quiet, and the air hangs heavy over it.', 'He says "the bridge is out past the mill" and walks on.',
              'A gloomy, gloomy, dreary road, and the dreary gloomy hedges.', 'You pocket the torch.'):
    answers = iter([json.dumps({"text": draft}), json.dumps({"text": "The road runs on, quiet."})])
    held = simlib.stand_in(chat=lambda **k: resp(next(answers)), embed=None, name="f820")
    try:
        turnlog.begin()
        voice.fresh("narrate", "You are the narrator.", "GAME STATE\nPLACE: the road", Passage, [], said="", worn=["gloomy", "dreary"],
                    outcome_feedback=lambda s: "The torch was left here." if s == "You pocket the torch." else "")
        whys |= {w for r in actor.registers().open_turn["rewrites"] for w in r["why"]}
        actor.registers().open_turn = None
    finally:
        held()
check("every reason the rewrite gives is named in the tool", whys == set(turn_counts.REWRITE_WHY), (whys, set(turn_counts.REWRITE_WHY)))
check("...the count of `parts.append(` in the rewrite is a tripwire only (a reason added another way it cannot see; such a reason prints as 'not known to this tool' when it is met)",
      inspect.getsource(voice.fresh).count("parts.append(") == len(turn_counts.REWRITE_WHY), inspect.getsource(voice.fresh).count("parts.append("))
check("a refused try is named by the words data gave as its reason: the output gate's, the content guard's, the purse's, the creature check's, stiff speech's; no other is",
      all(turn_counts.refused_by(hygiene.reason(k) + " (not 'x')") == "hygiene" for k in hygiene.H["reasons"])
      and all(turn_counts.refused_by(s["reason"] + " (not 'x')") == "guard" for s in guard.G["categories"].values() if s.get("reason"))
      and all(turn_counts.refused_by(r) == "purse" for r in purse.P["reasons"].values()) and all(turn_counts.refused_by(phantoms.reason("bat", kind)) == "phantom" for kind in ("reason", "elsewhere"))
      and turn_counts.refused_by(hygiene.stiff_reason()) == "stiff" and turn_counts.refused_by("the answer was cut off") == "" and turn_counts.refused_by(None) == "",
      list(hygiene.H["reasons"]))
check("...and a gate's fallback wording (its data lacks the kind) is named as unknown, never as nothing",
      turn_counts.refused_by(hygiene.reason("\0") + " (not 'x')") == "unknown:the output gate" and turn_counts.refused_by(guard.reason("\0")) == "unknown:the content guard")

# ---------------------------------------------------------------- rows with no record are no zeros
two = [{"seconds": 3}, {"seconds": 4}]
check("rows that carry no record of send-backs (a night summarised again) are said so and no table of nought is printed",
      turn_counts.send_back_table(two) == ["2 turns carry no record of send-backs: not counted."], turn_counts.send_back_table(two))
mixed = turn_counts.send_back_table(two + [{"sent_back": {"checked": {"told": 1}, "rewrites": [], "calls": [], "gave_up": []}}])
check("...and with some that do, the table is of those and says how many were not counted", any(l.startswith("2 turns carry no record") for l in mixed) and any("1 turns;" in l for l in mixed), mixed)

# ---------------------------------------------------------------- turns really played: the hour's runner on the stand-in model
L1 = "I examine the carvings on the old well"
KEPT = WORK / "kept"
SEG = {"id": "fields", "start": {"seed": 719, "cls": "warrior", "tutorial": False, "facts": {"level": 1, "place": "south_fields", "party": []}},
       "lines": [{"say": L1, "expect": {"handled_by": "interpret", "kinds": ["look"]}}]}
SWITCH = {"where": "engine.combat:RULES", "key": "move_names_zone", "off": False, "on": True, "reads": "engine.combat:move_names_zone"}
def script(*segs, **more):
    return {"name": "test", "switches": {"zones": dict(SWITCH)}, "segments": [dict(s, **more) for s in (segs or (SEG,))]}

class Clock:
    """The injected clock: the real time, and an offset the stand-in's narrator moves."""
    offset = 0.0
    def __getattr__(self, name):
        return getattr(_time, name)
    def time(self):
        return _time.time() + self.offset
CLK = Clock()
hour_run.nightrun.time = CLK
atexit.register(setattr, hour_run.nightrun, "time", _time)

QUEUE = []
CALLED = []
orig_narr = stub.a_Narration
def narr(u, k):
    CALLED.append(len(QUEUE))
    if QUEUE:
        x = QUEUE.pop(0)
        if x is not None:
            return x() if callable(x) else x
    return orig_narr(u, k)
stub.a_Narration = narr
_use = phantoms.use                                       # the scene says which creatures its place holds as it opens: here it is these
phantoms.use = lambda source, away=None: _use(lambda: ["awakened_tree", "wolf", "bat"], away)
atexit.register(setattr, phantoms, "use", _use)
CLEAN = {"text": "The carvings are worn smooth by hands, and a bee works the cracks."}
BAT = {"text": "Among the carvings a bat drops from the well's lip and is gone."}
STALE = {"text": "The well is old, and the air hangs heavy over its lip."}
PLAYER = {"text": "The player runs a thumb along the carvings."}
JUNK = "this is no answer at all"                           # json.dumps of a string is no object: every try is refused
def slow():
    CLK.offset += 2 * limit
    return CLEAN

def play(name, queue, scr=None, pairs=0, **more):
    QUEUE[:] = [None] + queue                         # the scene's own opening is told before the line is typed: it is no part of the line's turn
    CALLED.clear()
    res = quiet(hour_run.run_script, hour_run.normalized(scr or script(**more), KEPT, check_saves=False), WORK / name, KEPT, pairs=pairs, stub=stub, keep=False)
    run = res["runs"][0]
    rows = [json.loads(l) for l in Path(run["record"]).read_text(encoding="utf-8").splitlines()]
    line = next(r for r in rows if r["row"] == "line")
    night = [json.loads(l) for l in (Path(run["folder"]) / "arm_logs" / "turns.jsonl").read_text(encoding="utf-8").splitlines()]
    return res, line, night
pair = lambda events: sorted((e["reason"], e["ending"]) for e in events)

res0, line0, night0 = play("plain", [])
check("a plain turn is played, tells a passage and sends nothing back: its record carries the evidence and no event",
      not res0["thrown_out"] and CALLED and "sent_back" in line0 and turn_counts.events(line0) == [], (res0["thrown_out"], CALLED, line0.get("sent_back")))

_, line, _ = play("phantom_mended", [BAT, CLEAN])
ev = turn_counts.events(line)
check("a passage sent back for a creature not there, the second try passing: one event, by its name, ended as a retry that passed",
      pair(ev) == [("phantom", "retry_passed")] and ev[0]["group"] == "the world's state", (ev, line.get("sent_back")))

_, line, _ = play("phantom_lost", [BAT] + [JUNK] * 12)
ev = turn_counts.events(line)
check("...every try refused, the call gave up and the stand-in for that very telling was told: ended as a stand-in",
      pair(ev) == [("phantom", "stand_in")] and line["stand_ins"] == ["passage"] and "narrate" in line["sent_back"]["gave_up"], (ev, line["stand_ins"], line["sent_back"]))
check("...the refused junk tries are calls no check here names, counted as such",
      line["sent_back"]["calls"][0]["unnamed"] >= 1 and turn_counts.count([line])["other_calls"] == 1, line["sent_back"]["calls"])
mis = dict(line, stand_ins=["round"])
check("(a stand-in told for another telling than the one lost is not this call's ending: not joined; the row's field is set by hand, the evidence is the played turn's)",
      pair(turn_counts.events(mis)) == [("phantom", "not_joined")])

_, line, _ = play("gate_mended", [PLAYER, CLEAN])
ev = turn_counts.events(line)
check("a passage that shows the machinery ('the player') is the output gate's, found by the words data gave as its reason, and the retry passed",
      pair(ev) == [("hygiene", "retry_passed")] and ev[0]["group"] == "the wording", (ev, line.get("sent_back")))

_, line, _ = play("two", [BAT, PLAYER, CLEAN])
ev = turn_counts.events(line)
check("two checks sending one call back, three tries: one event for each, by its own name, both with the call's ending (a call is one unit)",
      pair(ev) == [("hygiene", "retry_passed"), ("phantom", "retry_passed")], (ev, line.get("sent_back")))
_, line, _ = play("gate_twice", [PLAYER, {"text": "The old_well_02 is worn smooth."}, CLEAN])     # (f920) a joined word alone is mended now
check("...and one check refusing the same call twice (two reasons of the gate) is still one event, with an ending known",
      pair(turn_counts.events(line)) == [("hygiene", "retry_passed")] and line["sent_back"]["calls"][0]["refused"] == 2, line.get("sent_back"))

saved = hygiene.H["reasons"].pop("player")
try:
    _, line, _ = play("unknown_gate", [PLAYER, CLEAN])
    ev = turn_counts.events(line)
    text = "\n".join(turn_counts.send_back_table([line]))
finally:
    hygiene.H["reasons"]["player"] = saved
check("a reason the data does not give (the gate's fallback wording) lands in 'not known to this tool', never nowhere",
      pair(ev) == [("unrecognised", "not_joined")] and "not known to this tool" in text and "output gate" in text, (ev, text[-600:]))

_, line, _ = play("stale_shown", [STALE, CLEAN])
ev = turn_counts.events(line)
check("a passage written twice for stale phrasing, the rewrite shown: the rewrite's own ending, read from the turn's row",
      pair(ev) == [("stale phrasing", "rewrite_shown")] and ev[0]["group"] == "the wording", (ev, line.get("sent_back")))

_, line, _ = play("stale_failed", [STALE, JUNK, JUNK, JUNK, JUNK])
check("...the rewrite failing, the draft stands: draft kept after a failed rewrite; the rewrite's refused tries are named too (here no check names them)",
      pair(turn_counts.events(line)) == [("stale phrasing", "draft_kept_rewrite_failed")] and not line["stand_ins"] and not line["hesitated"]
      and turn_counts.count([line])["other_calls"] == 1, (turn_counts.events(line), line.get("sent_back")))
_, line, _ = play("stale_and_bat", [STALE, BAT, CLEAN])
check("...a creature sent back inside a rewrite is counted with it: both, each with its ending",
      pair(turn_counts.events(line)) == [("phantom", "retry_passed"), ("stale phrasing", "rewrite_shown")], (turn_counts.events(line), line.get("sent_back")))
_, line, _ = play("stale_and_gate", [STALE, PLAYER, CLEAN])
check("...and the output gate's refusal inside a rewrite as well (it was skipped before)",
      pair(turn_counts.events(line)) == [("hygiene", "retry_passed"), ("stale phrasing", "rewrite_shown")], (turn_counts.events(line), line.get("sent_back")))

# the gateway's own calls, around which the evidence is taken as a run takes it: a spoken reply sent back as stiff
from typing import ClassVar
class Said(BaseModel):
    REPLY: ClassVar[bool] = True
    reply: str
    def spoken(self):
        return [("", self.reply)]
import config
from engine import budget
logs = WORK / "direct"
logs.mkdir()
was_log, was_turns = config.LOG_PATH, config.TURN_LOG_PATH
config.LOG_PATH, config.TURN_LOG_PATH = str(logs / "llm_calls.jsonl"), str(logs / "turns_game.jsonl")
stiff = next(iter(hygiene.H["speech"]["uncontracted"]))
class Resp:
    def __init__(self, text):
        self.message = type("M", (), {"content": text})()
        self.done_reason = "stop"
def direct(texts, **kw):
    answers = iter(texts)
    held = simlib.stand_in(chat=lambda **k: Resp(next(answers)), embed=None, name="f820_direct")
    mk = turn_counts.mark()
    lost = False
    try:
        budget.open()
        gateway.generate("hire_chat", "You speak as a companion.", "PLAYER SAID: is it done?", Said, retries=2, validation_context={}, **kw)
    except gateway.LLMError:
        lost = True
    finally:
        held()
    return turn_counts.evidence(mk), lost
STIFFY = json.dumps({"reply": f"Well, {stiff} what you asked of me, and {stiff} all there is to say on it, friend."})
try:
    evd, lost = direct([STIFFY, json.dumps({"reply": "It's done, and that's all there is to it."})])
    check("a spoken reply sent back as stiff and then passing: the gateway's own count, and the ending a retry that passed",
          not lost and pair(turn_counts.events({"sent_back": evd})) == [("stiff", "retry_passed")] and evd["checked"].get("spoken") == 1, evd)
    evd, lost = direct([STIFFY] + [JUNK] * 12)
    check("...every try after it refused and the call gave up (the gateway's own FALLBACKS), no stand-in told, no rollback: a written fallback",
          lost and pair(turn_counts.events({"sent_back": evd})) == [("stiff", "written_fallback")] and evd["gave_up"] == ["hire_chat"], evd)
    check("...the same turn, rolled back by the model failing, with that call the only one to give up: rolled back (the row's `hesitated` is set by hand, the evidence is the real call's)",
          pair(turn_counts.events({"sent_back": evd, "hesitated": True})) == [("stiff", "rolled_back")])
    check("...and a stand-in told for another telling is not this call's ending",
          pair(turn_counts.events({"sent_back": evd, "stand_ins": ["passage"]})) == [("stiff", "not_joined")])
    evd, lost = direct([STIFFY] + [JUNK] * 12, _quiet=True)
    check("a call that gave up quietly (a rewrite's, which is no written fallback) is not in FALLBACKS and its ending is not joined", lost and evd["gave_up"] == []
          and pair(turn_counts.events({"sent_back": evd})) == [("stiff", "not_joined")], evd)
    # a draft kept as it stood (the rewrite lost a blow's marker): the narrator's real rewrite, its row written by the turn log's own writer
    marker = '[h1]'
    answers = iter([json.dumps({"text": f"He lands the blow {marker}. The air hangs heavy here."}), json.dumps({"text": "He lands the blow. The room is quiet."})])
    held = simlib.stand_in(chat=lambda **k: resp(next(answers)), embed=None, name="f820_marker")
    mk = turn_counts.mark()
    try:
        turnlog.begin()
        voice.fresh("narrate", "You are the narrator.", "GAME STATE\nPLACE: the hall", Passage, [], said="")
        turnlog.record(1, "I strike", "interpret")
        turnlog.end()
    finally:
        held()
    evd = turn_counts.evidence(mk)
    check("a rewrite that lost a blow's marker is thrown away and the draft stands: draft kept, from the turn log's own row", pair(turn_counts.events({"sent_back": evd})) == [("stale phrasing", "draft_kept")], evd)
finally:
    config.LOG_PATH, config.TURN_LOG_PATH = was_log, was_turns
check("every ending the table names was reached by a real call here: a retry that passed, a stand-in, a written fallback, a rewrite shown, a draft kept, a draft kept after a failed rewrite, not joined; "
      "the turn rolled back only with the row's `hesitated` set by hand (a model failure that rolls back a narrator's passage cannot be made on the stand-in)",
      set(turn_counts.ENDINGS) == {"retry_passed", "stand_in", "rolled_back", "written_fallback", "rewrite_shown", "draft_kept", "draft_kept_rewrite_failed", "not_joined"})

# windows are contiguous: what is logged between two turns (here a real send-back made as the run decides its next line) counts in the turn after
orig_done = hour_run.nightrun.Run.done
BETWEEN = []
def done_with_a_call(self):
    if not BETWEEN and self.rows:                       # after the first line's turn has closed, before the second is typed
        BETWEEN.append(1)
        held = simlib.stand_in(chat=lambda **k: resp(STIFFY if len(BETWEEN) == 1 else json.dumps({"reply": "Aye."})), embed=None, name="f820_between")
        try:
            budget.open()
            gateway.generate("hire_chat", "You speak as a companion.", "PLAYER SAID: is it done?", Said, retries=2, validation_context={})
        except gateway.LLMError:
            pass
        finally:
            held()
        lines = iter([JUNK, json.dumps({"line": "I look around."})])             # the night bot's own call (tools/nightbot.py model_line), refused once
        held = simlib.stand_in(chat=lambda **k: resp(next(lines)), embed=None, name="f820_bot")
        try:
            gateway.generate("player_line", "You play a game.", "NOW: look", PlayerLine, retries=1, validation_context={"must_name": []}, max_tokens=90, _quiet=True)
        finally:
            held()
    return orig_done(self)
hour_run.nightrun.Run.done = done_with_a_call
try:
    two_lines = dict(SEG, id="two", lines=SEG["lines"] + [{"say": "I scout the treeline for anything hostile", "expect": {"handled_by": "interpret", "kinds": ["search"]}}])
    stub.a_ActionPlan = lambda u, k: {"actions": [{"kind": "search"}] if re.search(r'^PLAYER TYPED: ".*scout the treeline', u, re.M) else [{"kind": "look"}]}
    QUEUE[:] = []
    res = quiet(hour_run.run_script, hour_run.normalized(script(two_lines), KEPT, check_saves=False), WORK / "between", KEPT, pairs=0, stub=stub, keep=False)
    rows = [json.loads(l) for l in Path(res["runs"][0]["record"]).read_text(encoding="utf-8").splitlines() if '"row": "line"' in l]
finally:
    hour_run.nightrun.Run.done = orig_done
    stub.a_ActionPlan = lambda u, k: {"actions": stub.plan or [{"kind": "look"}]}
check("what was logged between the first turn and the second is counted in the second, and in no turn's window twice",
      len(rows) == 2 and not (rows[0]["sent_back"]["checked"].get("stiff")) and rows[1]["sent_back"]["checked"].get("stiff") == 1, [r["sent_back"] for r in rows])
check("...but the harness's own call (the night bot's next line, refused once) is in no turn's count: no call of its task, no call no check names",
      all(c["task"] != "player_line" for r in rows for c in r["sent_back"]["calls"]) and turn_counts.count(rows)["other_calls"] == 0
      and "player_line" in "\n".join(turn_counts.send_back_table(rows)) and "left out" in "\n".join(turn_counts.send_back_table(rows)), [r["sent_back"] for r in rows])

# the gateway's count is the authority: never more events under a check than it counted, and the disagreement is printed with both numbers
_, one_bat, _ = play("one_bat", [BAT, CLEAN])
twice = json.loads(json.dumps(one_bat))
twice["sent_back"]["calls"] = twice["sent_back"]["calls"] * 2             # (the call log made to name it in two calls: by hand; the gateway counted one)
check("when the call log names a check in more calls than the gateway counted, the table shows the gateway's number, never the higher",
      pair(turn_counts.events(twice)) == [("phantom", "retry_passed")] and turn_counts.count([twice])["by_reason"]["phantom"]["total"] == 1, turn_counts.events(twice))
tw = "\n".join(turn_counts.send_back_table([twice]))
check("...and says so, with both numbers; and where the log names fewer, the rest are not joined and it says so too",
      "phantom: in the turns where they differ, the call log names it in 2 calls and the gateway counted 1; the gateway's count stands." in tw, tw[-900:])
fewer = json.loads(json.dumps(one_bat))
fewer["sent_back"]["calls"] = []
fw = "\n".join(turn_counts.send_back_table([fewer]))
check("...", pair(turn_counts.events(fewer)) == [("phantom", "not_joined")] and "names it in 0 calls and the gateway counted 1; the gateway's count stands, the rest not joined." in fw, fw[-900:])

# ---------------------------------------------------------------- the time beside the percentiles
slow_res, slow_line, slow_night = play("slow", [slow])
check("a turn over the bar (the injected clock moved on) is counted over it, from the turn's own seconds",
      slow_line["seconds"] > limit and turn_counts.over_bar([slow_line["seconds"]]) == 1 and slow_night[0]["seconds"] > limit, (slow_line["seconds"], limit))
CLK.offset = 0.0
quick = [dict(r, seconds=s) for r, s in zip(night0 * 4, (5.0, 9.0, 14.0, slow_night[0]["seconds"]))]
text = "\n".join(latency.turns_table(quick))
head = text.splitlines()[0]
check("tools/latency.py's turn table ends its header on the turns over the bar, beside the p50 and p90, and counts them",
      head.endswith(f"| Failed turns | Over {limit:g} s |") and "p50 | p90" in head and re.search(r"\| 0 \| 1 \|\n", text + "\n") is not None, text[:400])
t = live_gate.timing([dict(r, seconds=s) for r, s in zip([{"kind": "talk"}, {"kind": "talk"}, {"kind": "walk"}], (10, limit + 1, limit + 2))], limit)
check("the live gate's time by shape carries the turns over the bar of each shape, beside the median and 95th percentile it had",
      t["over_by_shape"] == {"talk": 1, "walk": 1} and t["by_shape"]["walk"] == {"n": 1, "median": round(limit + 2, 1), "p95": round(limit + 2, 1)}, (t["over_by_shape"], t["by_shape"]))
rep = hour_run.report(res0)
check("the hour's runner reports, by the turn's shape and by segment, per arm, the turns, the median, the 90th percentile and the turns over the bar",
      "by shape, control arms" in rep and "by segment, control arms" in rep and "over %g s" % limit in rep and "median" in rep and "p90" in rep, rep)
tm = res0["time"]["control"]
check("...and the summary holds them by shape (the line's kind) and by segment", tm["look"]["n"] == 1 and tm["look"]["limit"] == limit
      and res0["time_by_segment"]["control"]["fields"]["n"] == 1, (tm, res0["time_by_segment"]))

# ---------------------------------------------------------------- an answer to a question is a turn
from scenes import world as scene_world
real_take = scene_world.WorldScene.take_line
asks = {"n": 1}
QUESTION = "Old key is a key item. Discard it for good? (y/n)"
OPEN = "I turn the old key over in my hand"
def asking(self, text, *a, **k):
    if text == OPEN and asks["n"]:
        asks["n"] -= 1
        self.ask_next("discard", QUESTION, item="old key", text=text)         # a question the game really answers (inventory_actions on_answer_discard)
        self.took(text, "party")
        return True
    return real_take(self, text, *a, **k)
scene_world.WorldScene.take_line = asking
try:
    ASKS = dict(SEG, id="asks", lines=[{"say": OPEN, "expect": {"handled_by": "party"}, "answers": ["yes"]}, {"say": L1, "expect": {"handled_by": "interpret", "kinds": ["look"]}}])
    ares, aline, _ = play("answer", [], scr=script(ASKS))
finally:
    scene_world.WorldScene.take_line = real_take
arows = [json.loads(l) for l in Path(ares["runs"][0]["record"]).read_text(encoding="utf-8").splitlines()]
answers_ = [r for r in arows if r["row"] == "answer"]
check("a line that asks a question the game really answers (answer:discard) is answered, and the arm counts: the answer has a row of its own, keyed to its line, with its seconds, its send-backs and its words",
      ares["runs"][0]["thrown_out"] is None and ares["runs"][0]["counted"] and len(answers_) == 1 and answers_[0]["n"] == 1 and answers_[0]["answer"] == "yes"
      and isinstance(answers_[0]["seconds"], (int, float)) and "sent_back" in answers_[0] and "shown" in answers_[0], (ares["runs"][0]["thrown_out"], [(r["row"], r.get("n"), r.get("answer")) for r in arows]))
check("...it is a turn in the time table as shape 'answer', with its seconds, and in the send-back count, every turn of the one in the other",
      ares["time"]["control"]["answer"]["n"] == 1 and ares["send_backs"]["control"]["turns"] == sum(v["n"] for v in ares["time"]["control"].values()) == len(ares["runs"][0]["turns"]) == 3, ares["time"])
asheet = judge_sheet.rows_of(ares)
want = sum(1 for r in answers_ if judge_sheet.words_of(r))
check("...and is a row of the sheet, keyed to its line, with the game's own result line as its fact; this answer shows no words, so it has no card (a turn with none is left out)",
      want == 0 and len(asheet) == 3 and sum(1 for r in asheet if r["answer"]) == 1 and next(r for r in asheet if r["answer"])["facts"] == ["You don't have it anymore."], asheet)
ASHEET = WORK / "answer_sheet"
spoken = [dict(r, words=["The old key is gone. Nobody will miss it."]) if r["answer"] else r for r in asheet]       # (words added by hand to the played answer row: this answer shows none)
judge_sheet.write(ASHEET, spoken, seed=3)
akey = json.loads((ASHEET / "key.json").read_text(encoding="utf-8"))
check("...and when an answer does have words its card is keyed to its line and says it is an answer, in the key only", sum(1 for c in akey["cards"].values() if c["answer"]) == 1
      and "answer" not in (ASHEET / "pack" / "pack_1.md").read_text(encoding="utf-8").split("## Card 1")[1].lower().replace("answer:", ""), akey)

# ---------------------------------------------------------------- the table over many turns, from the records
rows = []
for name, q in (("a", [BAT, CLEAN]), ("b", [PLAYER, CLEAN]), ("c", [STALE, CLEAN]), ("d", [BAT, PLAYER, CLEAN]), ("e", [])):
    rows.append(play("tbl_" + name, q)[1])
counts = turn_counts.count(rows)
check("the table counts each check by how it ended over the turns, the denominators beside, and a check that sent nothing back reads nought (it was counted: the record is there)",
      counts["by_reason"]["phantom"]["retry_passed"] == 2 and counts["by_reason"]["hygiene"]["retry_passed"] == 2 and counts["by_reason"]["stale phrasing"]["rewrite_shown"] == 1
      and counts["by_reason"]["purse"]["total"] == 0 and counts["checked"]["told"] >= 5 and counts["unrecognised"] == 0 and counts["no_record"] == 0, counts)
table = "\n".join(turn_counts.send_back_table(rows))
check("the table is read by a person: the checks by name and group, the endings in words, what is listed and not counted, the window, and the line that the results pass is not built",
      "| phantom |" in table and "the world's state" in table and "the wording" in table and "Retry passed" in table and "Not joined" in table
      and "| guard |" in table and "not counted here by reason" in table and "calls had a refused try that no check here names" in table
      and "A turn's window begins where the one before it ended" in table and "not built" in table and "docs/design/42" in table
      and chr(0x2014) not in table and chr(0x2013) not in table, table)
check("...and it has no row for the results pass's endings (a row that can only read nought is a facade)", "no room" not in table and "result alone" not in table.lower(), table)
odd = dict(rows[0], sent_back={"checked": {"phantom": 0, "novelty": 1}, "rewrites": [{"task": "narrate", "why": ["a new reason"], "shown": "draft", "cause": ""}], "calls": [], "gave_up": []})
c2 = turn_counts.count([odd])
check("a send-back by a check the tool does not know is counted and said, never dropped", c2["unrecognised"] == 2 and "not known to this tool" in "\n".join(turn_counts.send_back_table([odd])), c2)

# ---------------------------------------------------------------- the night run's own records go through the same
import subprocess
nout = WORK / "night"
r = subprocess.run([sys.executable, "tools/nightrun.py", "--stub", "--turns", "6", "--seed", "3", "--hours", "1", "--out", str(nout), "--save", "turn_counts_820_game"],
                   capture_output=True, text=True, timeout=900, env=dict(os.environ))
nrows = [json.loads(l) for l in (nout / "turns.jsonl").read_text(encoding="utf-8").splitlines()] if (nout / "turns.jsonl").exists() else []
check("the night run's turn rows carry the same evidence, one to a turn", r.returncode == 0 and len(nrows) == 6 and all("sent_back" in x for x in nrows), (r.returncode, r.stdout[-400:], r.stderr[-400:]))
summary = (nout / "summary.md").read_text(encoding="utf-8") if (nout / "summary.md").exists() else ""
check("...and its summary has the send-back table beside the turn table, whose header counts the turns over the bar",
      "## Send-backs" in summary and f"| Failed turns | Over {limit:g} s |" in summary and "| phantom |" in summary, summary[:600])
shutil.rmtree(Path(os.environ["MERAVIA_SAVES"]) / "turn_counts_820_game", ignore_errors=True)

# ---------------------------------------------------------------- the sheet a judge fills
BUY = {"id": "inn", "start": {"seed": 719, "cls": "warrior", "tutorial": False, "facts": {"level": 1, "place": "south_fields", "party": []}},
       "lines": [{"say": "Let's go to the market first", "expect": {"kinds": ["move"]}}, {"say": "I go into the Tilted Plough", "expect": {"kinds": ["move"]}},
                 {"say": "I buy an ale from the server", "expect": {"kinds": ["buy"]}}]}
PLANS = {"Let's go to the market first": [{"kind": "move", "destination": "trading_square"}], "I go into the Tilted Plough": [{"kind": "move", "destination": "tilted_plough"}],
         "I buy an ale from the server": [{"kind": "buy", "target": "winsa_morster", "ware": "ale", "item": "ale"}]}
def buy_reading(request, _):
    typed = re.search(r'^PLAYER TYPED: "(.*)"$', request, re.M)
    return {"actions": PLANS.get(typed.group(1) if typed else "", [{"kind": "look"}])}

stub.a_ActionPlan = buy_reading
bres, _, _ = play("buy", [], scr=script(BUY))
stub.a_ActionPlan = lambda u, k: {"actions": stub.plan or [{"kind": "look"}]}
brows = judge_sheet.rows_of(bres)
buy = brows[-1]
check("a turn that settles something, played: a buy with coin leaves its outcome and its result line as the card's facts, in their own words, and the story as its words",
      any("has paid the server for a mug of ale" in f for f in buy["facts"]) and any(f.startswith("Paid ") for f in buy["facts"]) and buy["words"], buy)
BSHEET = WORK / "buy_sheet"
judge_sheet.write(BSHEET, brows, seed=5)
bpack = (BSHEET / "pack" / "pack_1.md").read_text(encoding="utf-8")
card = next(c for c in bpack.split("## Card ")[1:] if "has paid the server" in c)
print("\n## Card " + card, file=sys.__stderr__)
check("...printed on the card, one fact to a line", "* The player has paid the server for a mug of ale; it is settled." in card and re.search(r"^\* Paid .* for a mug of ale", card, re.M), card)

pair_res = quiet(hour_run.run_script, hour_run.normalized(script(dict(SEG, pair="zones")), KEPT, check_saves=False), WORK / "pair", KEPT, pairs=1, stub=stub, keep=False)
recs = judge_sheet.rows_of(pair_res)
check("the sheet's rows are the counted arms' turns, each with the facts of its turn and the words the player was shown", len(recs) == 2 and {r["arm"] for r in recs} == {"off", "on"}
      and all(r["words"] for r in recs), recs)
shaped = {"outcomes": [{"kind": "paid", "say": "You pay 5 silver for the rope.", "op": "x1"}, {"kind": "gained", "facts": {"what": "a coil of rope", "amount": "1"}},
                       {"kind": "moved", "to": "market", "op": "x2"}, {"kind": "ended"}, {"kind": "told", "say": "x" * 160}],
          "shown": [{"kind": "ledger", "text": "You pay 5 silver for the rope."}, {"kind": "narration", "text": "The rope is stiff. You tie it off."}, {"kind": "note", "text": "The pack is full."}]}
fs = judge_sheet.facts_of(shaped)
check("a card's facts are the turn's outcomes in their own words, then the result lines shown, none twice; a row with no words is given in plain form, never a code word alone; "
      "a fact as long as the row keeps is marked cut", fs[:4] == ["You pay 5 silver for the rope.", "gained (what a coil of rope; amount 1)", "moved (to market)", "ended (no further detail kept)"]
      and fs[4].endswith(" [cut]") and fs[5] == "The pack is full." and judge_sheet.words_of(shaped) == ["The rope is stiff. You tie it off."], fs)
check("a card with no fact says so in the sheet's words", judge_sheet.NO_FACT in judge_sheet.card_text(1, [], ["One. Two."]) and judge_sheet.NO_FACT == "(the record holds no fact for this turn)")
SHEET = WORK / "sheet"
many = recs * 3 + [dict(recs[0], n=9, words=[], facts=[])]
made = judge_sheet.write(SHEET, many, seed=820)
pack = (SHEET / "pack" / "pack_1.md").read_text(encoding="utf-8")
key = json.loads((SHEET / "key.json").read_text(encoding="utf-8"))
check("a card for each turn that had words (a turn with none is left out and counted), in the key's order", made == 6 and key["left_out"] == 1 and len(key["cards"]) == 6 and key["seed"] == 820, (made, key.get("left_out"), key.get("seed")))
check("the cards are in an order the key's seed makes: the same seed the same order, another seed another",
      judge_sheet.order(6, 820) == judge_sheet.order(6, 820) and judge_sheet.order(6, 820) != judge_sheet.order(6, 821) and sorted(judge_sheet.order(6, 820)) == list(range(6)))
check("no arm, segment or key name is on a card or in the pack's file names",
      not re.search(r"\b(off|on|control)\b arm|\barm\b|segment|zones|fields|move_names_zone", pack) and all(p.name == "pack_1.md" for p in (SHEET / "pack").iterdir()), pack[:600])
check("the arms are mixed in the cards' order (the key keeps which is which)", {c["arm"] for c in key["cards"].values()} == {"off", "on"})
SENTENCES = ["# Contradictions that reached the page, read by hand",
             "Each card is one turn as the player saw it. First come the facts the game settled in that turn, then the words the player was shown, a sentence to a line. "
             "Mark each sentence only against the facts printed on its card, never against what you know of the game or the world. For each sentence, write one line "
             "in your reads file: the card's number, the sentence's number, and one mark:",
             "C  says something the facts above rule out", "K  the facts above bear it out", "U  the facts above say nothing of it",
             "For example `3 1 K`. A line that begins with # is a note.", "What the game settled this turn:", "What the player was shown, a sentence to a line:"]
check("the sheet says what it says, word for word", all(s in pack for s in SENTENCES), [s for s in SENTENCES if s not in pack])
frame = pack.split("## Card 1")[0]
check("(no dash character in the sheet's own words)", chr(0x2014) not in frame and chr(0x2013) not in frame and " - " not in frame and not re.search(r"^- ", pack, re.M), frame)

def sentences_of(card):
    return int(key["cards"][card]["sentences"])
def fill(path, mark_for):
    out = []
    for card in sorted(key["cards"], key=int):
        for s in range(1, sentences_of(card) + 1):
            m = mark_for(card, s)
            if m:
                out.append(f"{card} {s} {m}")
    Path(path).write_text("# a reader\n" + "\n".join(out) + "\n", encoding="utf-8")
fill(WORK / "reader_a.txt", lambda c, s: "C" if (c, s) == ("1", 1) else "K")
fill(WORK / "reader_b.txt", lambda c, s: "K" if int(c) <= 3 else None)
fill(WORK / "reader_c.txt", lambda c, s: "U" if (c, s) == ("1", 1) else "K" if int(c) <= 2 else None)
sc = judge_sheet.score(SHEET, [WORK / "reader_a.txt", WORK / "reader_b.txt"])
total = sum(sentences_of(c) for c in key["cards"])
first3 = sum(sentences_of(c) for c in ("1", "2", "3"))
arm1 = key["cards"]["1"]["arm"]
a, b = sc["readers"]["reader_a"], sc["readers"]["reader_b"]
check("read back, per reader and arm: the sentences marked C, K and U, and those left unmarked",
      sum(v["C"] for v in a.values()) == 1 and sum(v["K"] for v in a.values()) == total - 1 and sum(v["unmarked"] for v in a.values()) == 0
      and a[arm1]["C"] == 1 and sum(v["K"] + v["U"] + v["C"] for v in b.values()) == first3 and sum(v["unmarked"] for v in b.values()) == total - first3, (a, b))
check("an unfinished sheet is said to be, never scored as clean", all(v["finished"] for v in a.values()) and sc["unfinished"] == ["reader_b"]
      and any(v["finished"] is False for v in b.values()), (sc.get("unfinished"), b))
check("where two readers marked the same sentence: how often they agreed, and the list where they differ",
      sc["agreement"]["shared"] == first3 and sc["agreement"]["agreed"] == first3 - 1 and [(d["card"], d["sentence"]) for d in sc["differ"]] == [("1", 1)], sc["agreement"])
md = (SHEET / "scores.md").read_text(encoding="utf-8")
SCORES = ["# Marks by reader and arm", "Marks: C says something the facts above rule out; K the facts above bear it out; U the facts above say nothing of it",
          "| reader | arm | C | K | U | sentences | unmarked | finished |", "reader_b: the sheet is not finished,", "its counts are not a clean sheet's.",
          "Sentences marked by two or more readers: ", "Sentences the readers marked differently: 1", "* card 1 sentence 1: reader_a C, reader_b K"]
check("the scores are written for a person too, in these words", all(s in md for s in SCORES) and chr(0x2014) not in md and chr(0x2013) not in md, md)
sc3 = judge_sheet.score(SHEET, [WORK / "reader_a.txt", WORK / "reader_b.txt", WORK / "reader_c.txt"])
two_cards = sum(sentences_of(c) for c in ("1", "2"))
check("with three readers the agreement is of all who marked a sentence (no 'two readers' wording)", sc3["agreement"]["shared"] == first3 and sc3["agreement"]["agreed"] == first3 - 1
      and "two readers" not in (SHEET / "scores.md").read_text(encoding="utf-8") and [(d["card"], d["sentence"]) for d in sc3["differ"]] == [("1", 1)], sc3["agreement"])
Path(WORK / "bad.txt").write_text("1 1 Z\n", encoding="utf-8")
try:
    judge_sheet.score(SHEET, [WORK / "bad.txt"])
    refused = False
except SystemExit as e:
    refused = "Z" in str(e)
check("a mark the sheet does not have is refused, naming the file and line", refused)
alone = judge_sheet.score(SHEET, [WORK / "reader_c.txt"])
check("one reader alone has no agreement to report", alone["agreement"]["shared"] == 0 and alone["differ"] == [])

# the command line: a pack from a run's folder, and the scoring of reads files
CLI = WORK / "cli"
with contextlib.redirect_stdout(io.StringIO()) as out:
    rc1 = judge_sheet.main(["pack", str(WORK / "pair"), "--out", str(CLI), "--seed", "7"])
check("a pack is made from a run's folder on the command line, its seed kept in the key", rc1 == 0 and (CLI / "pack" / "pack_1.md").is_file()
      and json.loads((CLI / "key.json").read_text(encoding="utf-8"))["seed"] == 7 and "cards in" in out.getvalue(), out.getvalue())
(WORK / "cli_reads.txt").write_text("1 1 K\n", encoding="utf-8")
with contextlib.redirect_stdout(io.StringIO()) as out:
    rc2 = judge_sheet.main(["score", str(CLI), str(WORK / "cli_reads.txt")])
check("...and the reads files are scored on the command line (a sheet left unfinished exits 1 and says so)", rc2 == 1 and "not finished" in out.getvalue(), out.getvalue())
with contextlib.redirect_stdout(io.StringIO()) as out:
    rc3 = judge_sheet.main(["pack", str(WORK / "pair"), "--out", str(ROOT / "logs" / "nowhere")])
check("...and a pack is never written inside the repository's saves/, logs/ or data/measured", rc3 == 2 and not (ROOT / "logs" / "nowhere").exists())

from storage import campaign
from core import paths as game_paths
ELSEWHERE = [(f"the repository's {sub}/", ROOT / sub / "nowhere") for sub in judge_sheet.OWNER] + [                   # the tool's own list of them
             ("the folder MERAVIA_LOGS names", game_paths.logs() / "nowhere"), ("the folder MERAVIA_SAVES names", Path(campaign.SAVES_DIR) / "nowhere")]
for what, folder in ELSEWHERE:
    try:
        judge_sheet.write(folder, recs, 1)
        w_ok = False
    except judge_sheet.Refused:
        w_ok = True
    try:
        judge_sheet.score(folder, [WORK / "reader_c.txt"])
        s_ok = False
    except judge_sheet.Refused:
        s_ok = True
    except FileNotFoundError:
        s_ok = False
    with contextlib.redirect_stdout(io.StringIO()):
        rcs = (judge_sheet.main(["pack", str(WORK / "pair"), "--out", str(folder)]), judge_sheet.main(["score", str(folder), str(WORK / "reader_c.txt")]))
    check(f"the pack and the scores both refuse {what}, in the library and on the command line, and write nothing there", w_ok and s_ok and rcs == (2, 2) and not folder.exists(), (w_ok, s_ok, rcs))

residue = simlib.residue()
check("nothing a campaign owns is left in the process after the runs", residue == {}, residue)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
