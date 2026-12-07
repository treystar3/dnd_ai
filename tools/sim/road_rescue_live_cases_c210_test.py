"""The live tool prepares and plays a named case on its own stop, in both arms, offline (c210 step S6).

Each of the three case files (docs/measure/62_trial/l4-t0*-inputs.json) is prepared by the tool's own prepare with the shared stub as
the model: both arms' starts must be equal but for the saved condition, on the case's road, with the stranger the case names (role,
gender, need, scenery), alone, in daylight and inside the role's hours. One wording is then played through the tool's own run_case in
each arm with a success and a failure die. The beam's own run must be as it was, retry included.

Run: python tools/sim/road_rescue_live_cases_c210_test.py"""
from contextlib import closing, contextmanager, redirect_stdout
from copy import deepcopy
import importlib.util
import inspect
import io
import json
from pathlib import Path
import random
import re
import shutil
import sqlite3
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools import road_rescue_live as live  # noqa: E402
from tools.road_rescue_live_report import summarize  # noqa: E402
import simlib  # noqa: E402
from tools.nightrun import hire_party  # noqa: E402
from engine import checks, clock, roads  # noqa: E402
from llm import backend  # noqa: E402

FAILS = []
AGAIN = ("18:00 start", "the conditions arm made without the need's condition")     # refusals that then take a second prepare
NEW_DEPARTURES = (
    "The reputation gained is the game's own for the stop's tier; the case asks for one point.",
    "The case's things (the skiff, its line and the post; the sack, the tray and the needle; the hedge, the cloak, the parcel and "
    "the stone) are words in the need and the scenery, not objects the game holds.",
    "The narrator is also told the road's ordinary lines about people at work and the watch; the case asks for the stranger alone.",
    "No idle copy of the start is run to the same game time for comparison.",
)
CASES = ("t01", "t02", "t03")
FOLDER = Path("docs/measure/62_trial")
TMP = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def script(name):
    spec = importlib.util.spec_from_file_location(name, FOLDER / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inputs_of(cid):
    return live.ROOT / FOLDER / f"l4-{cid}-inputs.json"


def folder():
    path = Path(tempfile.mkdtemp(prefix="c210_cases_"))
    TMP.append(path)
    return path


def prepared(inputs, **kw):
    """The tool's own prepare into a new folder; (folder, manifest)."""
    parent = folder()
    out = parent / "p"
    out.mkdir()
    with redirect_stdout(io.StringIO()):
        live.prepare(out, inputs, **kw)
    return parent, live.read_json(out / "prepared.json")


def refused_with(inputs):
    """The prepare's refusal (None if it was not refused): its message, whether the folder was left with no prepared.json and no
    starts (so a second prepare can use it), and the folder."""
    out = folder() / "p"
    out.mkdir()
    try:
        with redirect_stdout(io.StringIO()):
            live.prepare(out, inputs)
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}", not (out / "prepared.json").exists() and not (out / "starts").exists(), out
    return None, False, out


class CaseRun(controlled.RescueModel):
    """The stub for the tool's own run_case: it reads the line typed from the request and answers the plan for it."""
    lines = ()
    who = ""

    def a_ActionPlan(self, request, args):
        if controlled.LOOK in request:
            self.audit_words = controlled.LOOK
            return {"actions": [dict(kind="look", summary=controlled.LOOK)]}
        words = next((t for t in self.lines if t in request), "")
        self.audit_words = words
        return {"actions": [dict(kind="other", target=self.who, road_option="attempt_aid", road_method="plain", summary=words,
                                 method_source=words)]}


def play_run(out, manifest, arm, wording, degree):
    """One wording through the tool's own run_case in one arm, the die fixed; the run, as the tool records it."""
    stub = CaseRun()
    stub.lines = tuple(w["text"] for w in manifest["wordings"])
    start = manifest["starts"][arm]["initial"]
    stub.who = start["aid"]["who"]
    stub.condition = (start["aid"].get("condition") or {}).get("id", "")
    real_roll = checks.roll
    wording = dict(wording, id=wording["id"] + "_" + degree)

    def roll(odds, rng=None, c=None):
        return real_roll(odds, random.Random(2 if degree == "success" else 23), c)
    runs = []
    with simlib.install(stub), patch.object(checks, "roll", roll):
        live.run_case(manifest, out / "p", out, arm, wording, backend.source(), runs)
    live.write_json(out / "runs.json", runs)
    run, = runs
    return run


def turn_of(run, phase):
    return next(t for t in run["turns"] if t["phase"] == phase)


def start_checks(cid):
    case = live.read_inputs(inputs_of(cid))[2]
    out, manifest = prepared(inputs_of(cid))
    pair = manifest["starts"]
    native, conditions = pair["native"], pair["conditions"]
    same = deepcopy(conditions["initial"])
    condition = same["aid"].pop("condition")
    check(native["initial"] == same and "condition" not in native["initial"]["aid"],
          f"{cid}: the two starts are equal but for the saved condition")
    check(condition["text"] == case["need"] and condition["holder"] == native["initial"]["aid"]["who"] and condition["weight"] == "need",
          f"{cid}: the conditions arm's start carries the need's condition, held by the stranger; the native arm's carries none")
    for arm, start in pair.items():
        npc, aid, stop = start["initial"]["npc"], start["initial"]["aid"], start["stop"]
        road = live.read_world().roads[case["road"]]
        check(stop["ends"] == sorted([road.from_, road.to]) and road.name in stop["name"], f"{cid} {arm}: the stop is on {road.name} ({stop['name']})")
        check(npc["role"] == case["role"] and npc["id"] == aid["who"] and stop["residents"] == {case["role"]: 1},
              f"{cid} {arm}: the stranger is the one {case['role']}, the need's holder ({npc['name']}, {npc['gender']})")
        check(npc["gender"] == case["gender"], f"{cid} {arm}: the stranger is {case['gender']} as the frozen lines say")
        check(aid["need"] == case["need"] and stop["visible"] == [case["scenery"]] and stop["title"] == case["title"],
              f"{cid} {arm}: the need, the scenery and the title are the case's")
        role = live.read_world().roles[case["role"]]
        minute = start["initial"]["minute"]
        check(minute == case["start_minute"] and clock.period(minute) in live.DAYLIGHT and clock.in_hours(minute, tuple(role.hours)),
              f"{cid} {arm}: the start is {clock.period(minute)} at minute {minute}, in daylight and inside the {case['role']}'s hours")
        check(start["initial"]["party"] == [] and stop["party"] == 0, f"{cid} {arm}: the character is alone")
    check(manifest["case"] == case and manifest["departures"] == live.DEPARTURES,
          f"{cid}: prepared.json holds the case and the departures")
    check(live.manifest_inputs(manifest)[0] == manifest["wordings"] and len(manifest["wordings"]) == 3, f"{cid}: the folder holds three wordings")
    return out, manifest


def look_brief(cid, arm):
    """The brief the narrator gets for `I look around.` at the case's stop, as controlled.play records it."""
    case = live.read_inputs(inputs_of(cid))[2]
    controlled.prepare(case)
    with controlled.open_stop(arm, "look", case) as (game, stub, shown):
        turn = controlled.play(game, stub, shown, "case_look", controlled.LOOK, dict(kind="look", summary=controlled.LOOK))
        npc = turn["before"]["npc"]
        return case, npc, controlled.messages(turn, "narrate")


def brief_checks(cid):
    for arm in (False, True):
        case, npc, facts = look_brief(cid, arm)
        seen, people = controlled.section(facts, "VISIBLE"), controlled.section(facts, "PEOPLE HERE")
        where = f"{cid} {'conditions' if arm else 'native'}"
        check(case["scenery"] in seen, f"{where}: the look brief's VISIBLE shows the case's scenery")
        pronoun = {"male": "(he, ", "female": "(she, "}[case["gender"]]
        check(any(case["need"] in line and pronoun in line for line in people.splitlines()),
              f"{where}: the look brief's PEOPLE HERE shows the {case['role']} with the need, as {pronoun[1:-2]}")
        if arm:
            print("     brief:", [ln for ln in (seen + "\n" + people).splitlines() if ln.strip()])


def need_condition_checks(manifest):
    pair = deepcopy(manifest["starts"])
    live.need_condition_arms(pair)
    gone = deepcopy(pair)
    del gone["conditions"]["initial"]["aid"]["condition"]
    for broken, word in ((gone, "conditions arm's start carries no saved condition"),
                         (dict(pair, native=dict(pair["native"], initial=dict(pair["native"]["initial"], aid=deepcopy(
                             pair["conditions"]["initial"]["aid"])))), "native arm's start carries a saved condition")):
        try:
            live.need_condition_arms(broken)
            check(False, f"the condition check refused: {word}")
        except ValueError as exc:
            check(word in str(exc), f"the condition check refuses and says: {exc}")
    wrong = deepcopy(pair)
    wrong["conditions"]["initial"]["aid"]["condition"]["holder"] = "somebody_else"
    try:
        live.need_condition_arms(wrong)
        check(False, "a condition held by someone else is refused")
    except ValueError as exc:
        check("stranger who holds it" in str(exc), f"a condition that names someone else is refused: {exc}")
    # (c210) The condition must be the one the game made for this stop: not removed, this stop's, every field as the game wrote it.
    shapes = (("already marked removed", lambda c: c.update(removed=dict(kind="attempt", actor="player", operation="x"))),
              ("belongs to another stop", lambda c: c.update(incarnation="road_elsewhere")),
              ("differs from the one the game made: perceptible, lasts", lambda c: c.update(perceptible="absent", lasts="minutes:1")))
    for word, change in shapes:
        shaped = deepcopy(pair)
        change(shaped["conditions"]["initial"]["aid"]["condition"])
        try:
            live.need_condition_arms(shaped)
            check(False, f"a condition that {word} is refused by the condition check (it was accepted)")
        except ValueError as exc:
            check(word in str(exc), f"a condition that {word} is refused by the condition check, in its own words: {exc}")


def wrong_versions():
    """Each way a case start could go wrong is refused by prepare, naming it, and leaves no prepared.json."""
    t01 = inputs_of("t01")
    real_case = live.read_inputs(t01)[2]
    words, controls, _ = live.read_inputs(t01)

    @contextmanager
    def changed_case(**fields):
        with patch.object(live, "read_inputs", lambda path=None: (words, controls, dict(real_case, **fields))):
            yield

    real_open, real_prepare = controlled.open_stop, controlled.prepare

    def plain(case, **fields):
        return dict(case, **fields) if case else case

    def stop_of(**fields):
        return lambda arm, name, case=None: real_open(arm, name, plain(case, **fields))

    def plain_prepare(case, **fields):
        return real_prepare(plain(case, **fields))

    @contextmanager
    def no_gender(case):
        yield

    base_event = controlled.RescueModel.a_RoadEvent

    def arms_differ(self, request, args):
        reply = base_event(self, request, args)
        if roads.R["condition_needs"]:
            reply["scene"] += " A stray goat grazes."
        return reply
    def arm_as(flag):
        return lambda arm, name, case=None: real_open(flag, name, case)
    def with_companion(case):
        # (c210) the fixture hires nobody for a case; here a test hires one into the source save
        digest = real_prepare(case)
        where = live.read_world().roads[case["road"]].from_
        with simlib.install(controlled.RescueModel()), closing(simlib.campaign(controlled.source_of(case), fresh=False)) as game:
            controlled.capture_page()
            game.scene.enter(where)
            hire_party(game.scene, 1)
        return controlled.digest(simlib.saves_path(controlled.source_of(case), controlled.DB_NAME))

    def seed_moved(arm, name, case=None):
        @contextmanager
        def opened():
            with real_open(arm, name, case) as (game, stub, shown):
                if arm:
                    game.store.meta.seed += 7
                    game.store.save_meta()
                yield game, stub, shown
        return opened()
    tries = [
        ("18:00 start", dict(case=dict(start_minute=600)), "not in daylight"),
        ("a companion hired", dict(prepare=with_companion), "has a companion"),
        ("another campaign seed in one arm", dict(stop_fn=seed_moved), "table kv, key ('campaign',)"),
        ("the first long road", dict(stop=dict(road="kings_road")), "not on the case's road"),
        ("the role left as the merchant", dict(stop=dict(role="merchant")), "does not hold the stranger as the one ferryman"),
        ("the gender left to the roll", dict(gender=True), "gender"),
        ("the scenery in one arm only", dict(scene=arms_differ), "scenery"),
        ("the conditions arm made without the need's condition", dict(stop_arm=False), "conditions arm's start carries no saved condition"),
        ("the native arm made with the need's condition", dict(stop_arm=True), "native arm's start carries a saved condition"),
        ("the beam: the conditions arm made without the need's condition", dict(stop_arm=False, beam=True),
         "conditions arm's start carries no saved condition"),
        ("the beam: the native arm made with the need's condition", dict(stop_arm=True, beam=True),
         "native arm's start carries a saved condition"),
    ]
    for label, how, word in tries:
        with ExitStackLite() as stack:
            if "stop_fn" in how:
                stack.add(patch.object(controlled, "open_stop", how["stop_fn"]))
            if "stop_arm" in how:
                stack.add(patch.object(controlled, "open_stop", arm_as(how["stop_arm"])))
            if "case" in how:
                stack.add(changed_case(**how["case"]))
            if "prepare" in how:
                stack.add(patch.object(controlled, "prepare", how["prepare"]))
            if "stop" in how:
                stack.add(patch.object(controlled, "open_stop", stop_of(**how["stop"])))
            if how.get("gender"):
                stack.add(patch.object(controlled, "gender_set", no_gender))
            if "scene" in how:
                stack.add(patch.object(controlled.RescueModel, "a_RoadEvent", how["scene"]))
            said, clean, where = refused_with(live.WORDS if how.get("beam") else t01)
        check(said is not None and word in said and clean, f"wrong version, {label}: prepare refuses and leaves the folder as it was ({said})")
        if label in AGAIN:
            # (c210) a refusal leaves nothing behind, so the same folder takes the next prepare
            try:
                with redirect_stdout(io.StringIO()):
                    live.prepare(where, t01)
                check((where / "prepared.json").exists(), f"after '{label}' the same folder takes a second prepare")
            except Exception as exc:
                check(False, f"after '{label}' the same folder takes a second prepare ({type(exc).__name__}: {exc})")


class ExitStackLite:
    def __init__(self):
        from contextlib import ExitStack
        self.stack = ExitStack()

    def __enter__(self):
        self.stack.__enter__()
        return self

    def add(self, manager):
        return self.stack.enter_context(manager)

    def __exit__(self, *exc):
        return self.stack.__exit__(*exc)


def run_checks(cid, out, manifest):
    wording = manifest["wordings"][0]
    results = {}
    for arm in live.ARMS:
        for degree in ("success", "failure"):
            results[arm, degree] = run = play_run(out, manifest, arm, wording, degree)
            check([t["phase"] for t in run["turns"]] == ["opening", "attempt", "reopen", "look"] and not run["issues"],
                  f"{cid} {arm} {degree}: the phases are opening, attempt, reopen, look: the attempt is typed once, no retry ({run['issues']})")
            check(run["case"] == cid and cid in run["save"], f"{cid} {arm} {degree}: the case id is on the run and in its save's name")
            typed = [t["input"] for t in run["turns"] if t.get("input")]
            check(typed == [wording["text"], live.LOOK], f"{cid} {arm} {degree}: the inputs typed are the wording once, then the look ({typed})")
    for degree in ("success", "failure"):
        for arm in live.ARMS:
            turn = turn_of(results[arm, degree], "attempt")
            before, after = turn["before"], turn["after"]
            paid = after["coins"] - before["coins"]
            helped = bool((after["aid"] or {}).get("helped"))
            removed = bool(((after["aid"] or {}).get("condition") or {}).get("removed"))
            rewards = [r for op in turn["receipt"]["operations"] for r in op["rows"] if r.get("why") == "reward"]
            if arm == "conditions" and degree == "success":
                check(helped and removed and paid > 0 and len(rewards) == 1,
                      f"{cid} conditions success: the need is over, removed, paid once ({paid})")
            elif arm == "conditions":
                check(not helped and not removed and paid == 0 and not rewards, f"{cid} conditions failure: the need stays and nothing is paid")
            else:
                tasks = [c["task"] for c in turn["calls"]]
                check(not helped and paid == 0 and not rewards and "act_ruling" in tasks and "relief_check" not in tasks,
                      f"{cid} native {degree}: an ordinary ruling, nothing settled, nothing paid")
    return results


def tool_outputs(cid, out, manifest, results):
    runs = [results[key] for key in sorted(results)]
    report = summarize(runs, measured_on=None, source="offline")
    stops = {arm: manifest["starts"][arm]["stop"] for arm in live.ARMS}
    try:
        live.complete_report(report, manifest, runs, manifest["wordings"], [], failed=False)
        check(report["case"] == manifest["case"] and report["departures"] == manifest["departures"] and report["stops"] == stops
              and report["default_check"] is True and isinstance(report["not_run"], list) and report["complete"] is False,
              f"{cid}: complete_report puts the case, the departures and the stop facts on the report (and a partial run is not complete)")
    except Exception as exc:
        check(False, f"{cid}: complete_report puts the case and the departures on the report ({type(exc).__name__}: {exc})")
        report["case"], report["departures"], report["stops"] = manifest["case"], manifest["departures"], stops
    source = inspect.getsource(live.live)
    check(source.count("complete_report(") == 1 and not re.search(r'report\["[a-z_]+"\]\s*=', source),
          "live() calls complete_report once and sets no key of the report itself")
    live.write_json(out / "runs.json", runs)
    live.write_json(out / "report.json", report)
    check(all(r.get("case") == cid for r in report["phases"]), f"{cid}: every row of the report carries the case id")
    table, sheet = script("relief_table").render(out), script("case_sheet").render(out)
    check(cid in table and "has a rule that owns part of it" in table if cid == "t02" else cid in table, f"{cid}: the table shows the case id")
    check(cid in sheet and sheet.count("unverified (not staged)") == len(runs), f"{cid}: the sheet shows the case id and the later event as unverified for each run")
    flat = " ".join(sheet.split())
    top = " ".join(sheet.split("\n## ")[0].split())
    check(all(d in top for d in manifest["departures"]), f"{cid}: the sheet prints every departure at its top")
    for arm, stop in stops.items():
        lo, hi = stop["settled_coins"] if "settled_coins" in stop else (0, 0)
        check(f"tier {stop.get('tier')}" in top and f"{lo} to {hi} copper" in top and f"{stop.get('settled_reputation')} reputation" in top,
              f"{cid} {arm}: the sheet's top shows the tier the game rolled and what a settled stop of it gives")
    check(all(" ".join(p["text"].split()) in flat for r in runs for name in ("attempt", "look") for p in turn_of(r, name)["page"]
              if p.get("text")), f"{cid}: the sheet holds the attempt's passage and the look's page in full")


def refuses(label, call, word):
    try:
        call()
        check(False, f"{label}: refused (it was accepted)")
    except Exception as exc:
        check(isinstance(exc, ValueError) and word in str(exc), f"{label}: refused, saying: {type(exc).__name__}: {exc}")


def departure_checks(manifest):
    for sentence in NEW_DEPARTURES:
        check(sentence in live.DEPARTURES, f"the departures hold: {sentence[:60]}")
    check(len(live.DEPARTURES) == 9 and manifest["departures"] == live.DEPARTURES, "prepared.json holds the nine departures")
    for arm, start in manifest["starts"].items():
        stop, tier = start["stop"], start["initial"]["aid"]["tier"]
        check(stop.get("tier") == tier and stop.get("settled_coins") == list(roads.R["aid"]["coins"][tier])
              and stop.get("settled_reputation") == roads.R["aid"]["reputation"][tier],
              f"{arm}: the stop facts hold the tier ({tier}) and what the game's data gives a settled stop of it")


def save_checks(parent):
    """(c210) The two start saves are compared whole: every table, row by row, the need's condition the one allowed difference."""
    starts = parent / "p" / "starts"
    native, conditions = starts / "native.db", starts / "conditions.db"
    try:
        live.compare_saves(native, conditions)
        check(True, "today's two starts differ only by the need's condition")
    except Exception as exc:
        check(False, f"today's two starts differ only by the need's condition ({type(exc).__name__}: {exc})")
    with closing(sqlite3.connect(conditions)) as db:
        tables = [t for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
                  if db.execute(f"SELECT COUNT(*) FROM '{t}'").fetchone()[0]]
    work = folder()

    def copies(name):
        a, b = work / (name + "_n.db"), work / (name + "_c.db")
        shutil.copyfile(native, a)
        shutil.copyfile(conditions, b)
        return a, b
    for table in tables:
        for side in (0, 1):
            pair = copies(f"{table}{side}")
            with closing(sqlite3.connect(pair[side])) as db:
                db.execute(f"DELETE FROM '{table}' WHERE rowid = (SELECT MIN(rowid) FROM '{table}')")
                db.commit()
            refuses(f"a row of {table} missing from the {('native', 'conditions')[side]} arm", lambda p=pair: live.compare_saves(*p),
                    f"table {table},")
    for side in (0, 1):
        pair = copies(f"extra{side}")
        with closing(sqlite3.connect(pair[side])) as db:
            db.execute("INSERT INTO kv (key, json) VALUES ('extra_row', '{}')")
            db.commit()
        refuses("an extra row in kv", lambda p=pair: live.compare_saves(*p), "table kv, key ('extra_row',)")
    pair = copies("seed")
    with closing(sqlite3.connect(pair[1])) as db:
        meta = json.loads(db.execute("SELECT json FROM kv WHERE key='campaign'").fetchone()[0])
        meta["seed"] += 7
        db.execute("UPDATE kv SET json=? WHERE key='campaign'", (json.dumps(meta),))
        db.commit()
    refuses("another campaign seed in one arm", lambda: live.compare_saves(*pair), "table kv, key ('campaign',)")


def start_unit_checks(manifest):
    """(c210) Each way a start can fail the case, on a copy of the real start, so the check cannot be passed by accident."""
    case, pair = manifest["case"], deepcopy(manifest["starts"])
    live.check_case_start(pair, case)

    def changed(arm, edit):
        copy = deepcopy(pair)
        edit(copy[arm])
        return lambda: live.check_case_start(copy, case)
    refuses("a stop met in the evening (the start minute still midday)", changed("conditions", lambda s: s["initial"].update(minute=600)),
            "not in daylight")
    refuses("a second resident at the stop", changed("native", lambda s: s["stop"]["residents"].update(pilgrim=1)),
            "does not hold the stranger as the one")
    refuses("a title that is not the case's", changed("conditions", lambda s: s["stop"].update(title="Some other title")),
            "scenery and title")


def table_checks(cid, runs, report, blocks):
    """(c210) A T02 record prints the 'reported apart' line, the others do not; a record mixing cases or runs with none is refused."""
    table = script("relief_table")
    for other, block in blocks.items():
        folder_ = folder()
        shown = deepcopy(runs)
        for run in shown:
            run["case"] = other
        live.write_json(folder_ / "runs.json", shown)
        live.write_json(folder_ / "report.json", dict(report, case=block))
        text = table.render(folder_)
        line = "has a rule that owns part of it; reported apart."
        check((line in text) == (other == "t02") and f"## Case {other}" in text,
              f"{other}: the table {'prints' if other == 't02' else 'does not print'} the reported apart line, under its own heading")
        if other == "t02":
            print("     table for a T02 record:\n" + "\n".join("     " + ln for ln in text.splitlines()[:8]))
    for label, edit, word in (("a record mixing a case and runs with none", lambda rs: rs[0].pop("case"), "no case"),
                              ("a record of two cases", lambda rs: rs[0].update(case="t02"), "more than one case")):
        folder_ = folder()
        shown = deepcopy(runs)
        for run in shown:
            run["case"] = cid
        edit(shown)
        live.write_json(folder_ / "runs.json", shown)
        live.write_json(folder_ / "report.json", dict(report, case=blocks[cid]))
        refuses(label + " stops the table", lambda: table.render(folder_), word)


def beam_checks():
    """The beam's own run is as it was: no case, one companion, 18:00, and a failed attempt is typed again."""
    out, manifest = prepared(live.WORDS)
    check("case" not in manifest and "departures" not in manifest, "beam: prepared.json holds no case")
    start = manifest["starts"]["conditions"]["initial"]
    check(start["minute"] == 600 and len(start["party"]) == 1 and "stop" not in manifest["starts"]["conditions"],
          f"beam: the start is minute {start['minute']} with one companion")
    wording = next(w for w in manifest["wordings"] if w["id"] == "plain_lift")
    run = play_run(out, manifest, "conditions", wording, "failure")
    phases = [t["phase"] for t in run["turns"]]
    check(phases == ["opening", "attempt", "retry", "reopen", "look"] and "case" not in run and "road_rescue_c210_plain_lift_failure_conditions" == run["save"],
          f"beam: a failed attempt is typed again, as before ({phases})")


def main():
    controlled.verify_profile()
    done = {}
    for cid in CASES:
        done[cid] = start_checks(cid)
        brief_checks(cid)
    need_condition_checks(done["t01"][1])
    for cid in CASES:
        departure_checks(done[cid][1])
        save_checks(done[cid][0])
        start_unit_checks(done[cid][1])
        if cid == "t01":
            results = run_checks(cid, *done[cid])
            tool_outputs(cid, *done[cid], results)
            report = live.read_json(done[cid][0] / "report.json")
            table_checks(cid, [results[key] for key in sorted(results)], report, {c: done[c][1]["case"] for c in CASES})
    wrong_versions()
    beam_checks()
    import shutil
    for path in TMP:
        shutil.rmtree(path, ignore_errors=True)
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
