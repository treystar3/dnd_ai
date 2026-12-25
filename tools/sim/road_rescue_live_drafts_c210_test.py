"""Replay the live R1 model drafts offline: the game asked the same questions, rolled the same dice and showed the same faults (c210)."""
import io
import json
import re
import shutil
import sys
import tempfile
from collections import deque
from contextlib import ExitStack, closing, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
import simlib  # noqa: E402
from engine import checks, roads  # noqa: E402
from llm import backend  # noqa: E402
from scenes import road_reading  # noqa: E402
from storage.campaign import DB_NAME  # noqa: E402
from tools import road_rescue_live as live  # noqa: E402
from ui.gui.handoff import AcceptedInput  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "road_rescue_r1_live.json"
UNSETTLED = "Your action could not be settled. Nothing was spent or moved."
ARRIVAL = "A fallen beam pins a traveler beside a broken wagon."      # the controlled stop's arrival scene, as its road event wrote it
FAILS = []

# Fix 1 (c210, Claude): a copy that is a run of the input's own words binds; native c1_push gave no copy (speech) and stays refused.
REFUSED = [("native", "c1_push")]
BOUND = [("native", "c1_shoulder"), ("conditions", "c1_shoulder"), ("native", "board_and_wheel"), ("conditions", "c1_push"),
         ("native", "plain_lift"), ("conditions", "plain_lift"), ("conditions", "board_and_wheel")]

# Each live fault, in one place. `fix` names the later change that flips the row; `now` is what this replay must show: what live R1
# did, for a fix not yet built, and the fixed behaviour once it is.
EXPECT = {
    # Read from what the binder returned for the attempt's option step, never from the page: a bound attempt runs past the recording.
    "refused":      dict(fix="fix1", now=sorted(REFUSED), what="attempts the binder refused"),
    "bound":        dict(fix="fix1", now=sorted(BOUND), what="attempts the binder bound"),
    # Fix 2a (c210, Claude): rows below now show the fixed behaviour.
    "second_person": dict(fix="fix2a", now=["the merchant"], what="native c1_shoulder: one person at the stop, none named with the raw id"),
    "holder_raw":   dict(fix="fix2a", now="Holder: {code} (the merchant).", what="native c1_shoulder: the ruling names the holder by code and label"),
    "plan_line":    dict(fix="fix2a", now="1. attempt to relieve the merchant's need", what="audit_compare PLAN line: holder, need and method"),
    # Fix 3 (c210, Claude): the ruling is offered the pending need whatever the reader chose; the recorded draft, written without
    # the offer, proposes no relief, so the need stays.
    "no_condition": dict(fix="fix3", now=False, what="conditions c1_shoulder retry: the ruling is offered the condition, the recorded "
                                                     "draft does not relieve it, need stays"),
    # Fix 4 (c210, Claude): the brief states no road status for a pending need; the holder's doing and the arrival scene say it.
    "road_status":  dict(fix="fix4", now=("CURRENT ROAD STATE", "The traveler still needs help"),
                         what="conditions c1_shoulder retry: narrate brief has no road status tail, the holder's doing and the "
                              "arrival scenery stand"),
    "grateful_both": dict(fix="fix3", now=("is grateful now",),
                          what="conditions c1_shoulder retry: narrate event says the second person is grateful, lists the traveler "
                               "(the recorded draft's doing: written without the offer, it cannot flip offline)"),
    # Fix 2b (c210): the holder's stored doing is the need while it is pending, in the people list and the ruling's TARGETS row.
    "holder_doing": dict(fix="fix2b", now=True, what="every narrate prompt at the stop, both arms: the holder's doing is the pending need"),
    "targets_doing": dict(fix="fix2b", now=True, what="conditions c1_shoulder retry: the ruling's TARGETS row for the holder carries the need"),
    # Dropped with fix 2a: "grateful_native" (native c1_shoulder retry) and "stood_any_look" (its Look). Both read turns that no
    # longer replay (see FAITHFUL); the live drafts in the fixture stay the failing cases for fix 4.
}

# The turns still expected to replay faithfully after fix 2a. Native c1_shoulder made no second person on its attempt, so its retry
# (recorded aimed at that second person, oto_hobkin) and the Look after it are no longer a replay: they run, and nothing is checked.
FAITHFUL = {("native", "c1_shoulder", "attempt"), ("conditions", "c1_shoulder", "attempt"), ("conditions", "c1_shoulder", "retry"),
            ("conditions", "c1_shoulder", "look"), ("native", "c1_push", "attempt"), ("native", "c1_push", "look"),
            ("native", "board_and_wheel", "attempt"), ("native", "board_and_wheel", "look")}
# Fix 1: the attempts live refused for a shortened copy now bind and run past the recording. Up to the binder (the readings and the
# audit) they are still a replay: their model tasks to that point and their plan lines are checked; what follows binding (dice,
# narration) and their Looks are not.
NOW_BOUND = {("conditions", "c1_push"), ("native", "plain_lift"), ("conditions", "plain_lift"), ("conditions", "board_and_wheel")}
TO_THE_BINDER = {(arm, wording, "attempt") for arm, wording in NOW_BOUND}

# The audited first readings that selected no option (method words on a plain other): rendered as before, "other aimed at".
NO_OPTION = {("native", "c1_shoulder", "attempt")}
# The one first reading that is not method-free live: native c1_push, the genuine misread (the sentence went into speech).
PLAN_LINE_MISREAD = {("native", "c1_push", "attempt")}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class Replay:
    """Answers each model call with the recorded reply for its task, in recorded order; notes any call the recording lacks."""
    def __init__(self):
        self.queues = {}
        self.exchanges = []
        self.missing = []
        self.defaulted = set()                           # the step operations that rolled the stop's default check this turn

    def load(self, replies):
        self.queues = {}
        for r in replies:
            self.queues.setdefault(r["task"], deque()).append(r["raw"])
        self.exchanges.clear()
        self.missing.clear()

    def chat(self, **kwargs):
        task = backend.current_task()
        request = kwargs["messages"][-1]["content"]
        if task == "narrate" and self.defaulted and "METHOD ATTEMPTED (the player's words): " in request:
            # SUBSTITUTED, NOT RECORDED: live R1's default checks told the narrator nothing (c210 step S3b tells their outcome).
            raw = json.dumps({"text": "You set your hands to it and heave."})
            self.exchanges.append(dict(task=task, messages=[dict(m) for m in kwargs["messages"]], answer=raw, substituted=True))
            return SimpleNamespace(done_reason="stop", message=SimpleNamespace(content=raw))
        if task == "relief_check" and task not in self.queues:
            # SUBSTITUTED, NOT RECORDED: live R1 ran before the relief check existed (c210 steps S2, S3); a yes quoting the typed line.
            line = kwargs["messages"][-1]["content"].rpartition("Player typed: ")[2]
            raw = json.dumps({"quote": line, "relieves": "yes"})
            self.exchanges.append(dict(task=task, messages=[dict(m) for m in kwargs["messages"]], answer=raw, substituted=True))
            return SimpleNamespace(done_reason="stop", message=SimpleNamespace(content=raw))
        queue = self.queues.get(task)
        raw = queue.popleft() if queue else "{}"
        if not queue and raw == "{}":
            self.missing.append(task)
        self.exchanges.append(dict(task=task, messages=[dict(m) for m in kwargs["messages"]], answer=raw))
        return SimpleNamespace(done_reason="stop", message=SimpleNamespace(content=raw))


def text_of(call):
    return "\n".join(m["content"] for m in call["messages"])


def calls(turn, task):
    return [text_of(c) for c in turn["exchanges"] if c["task"] == task]


def replay_run(rec, prepared, start):
    who = start["initial"]["aid"]["who"]
    slug = f"c210_replay_{rec['wording_id']}_{rec['arm']}"
    db = simlib.saves_path(slug, DB_NAME)
    shutil.rmtree(db.parent, ignore_errors=True)
    db.parent.mkdir()
    shutil.copyfile(prepared / "starts" / (rec["arm"] + ".db"), db)
    stub = Replay()
    out = []
    with ExitStack() as stack:
        stack.enter_context(patch.dict(roads.R, condition_needs=(rec["arm"] == "conditions")))
        stack.enter_context(simlib.install(stub))
        game = stack.enter_context(closing(simlib.campaign(slug, fresh=False)))
        page = live.page_recorder()
        rolls = []
        real = checks.roll

        def roll(odds, *args, **kw):
            degree, die = real(odds, *args, **kw)
            rolls.append(dict(odds=odds, degree=degree, die=die))
            return degree, die
        stack.enter_context(patch.object(checks, "roll", roll))
        bindings = []
        real_fits = road_reading.fits

        def fits(*args, **kw):
            ok = real_fits(*args, **kw)
            bindings.append((ok, len(stub.exchanges)))   # the decision, and how many model calls came before it
            return ok
        stack.enter_context(patch.object(road_reading, "fits", fits))
        from engine import act as engine_act, operation, road_rescue
        routed = set()                                   # the step operations that asked the check: act shown a need with a condition, or plain help
        real_act = engine_act.act

        def act_spy(ws_, actor_id, words, text, **kw):
            step = ws_.step
            need = road_rescue.option(ws_, actor_id) if getattr(step, "road_option", "") else engine_act.present_need(ws_, actor_id)
            if need and need["condition"]:
                op = operation.current()
                routed.add(op.id if op else id(step))
            return real_act(ws_, actor_id, words, text, **kw)
        stack.enter_context(patch.object(engine_act, "act", act_spy))
        from engine import road_relief
        real_allowed = road_relief.allowed

        def allowed_spy(ws_, actor_id, option, text):
            if sys._getframe(1).f_code.co_name == "perform_road_aid":     # (c210) plain help asks the check too (step S3)
                op = operation.current()
                routed.add(op.id if op else id(ws_.step))
            return real_allowed(ws_, actor_id, option, text)
        stack.enter_context(patch.object(road_relief, "allowed", allowed_spy))
        real_default = road_rescue.default_attempt

        def default_spy(ws_, actor_id, option, text):
            op = operation.current()
            stub.defaulted.add(op.id if op else id(ws_.step))
            return real_default(ws_, actor_id, option, text)
        stack.enter_context(patch.object(road_rescue, "default_attempt", default_spy))
        game.scene.opening()
        for want in rec["turns"]:
            if want["phase"] == "look":
                game.reopen()
            stub.load(want["replies"])
            page.clear()
            rolls.clear()
            bindings.clear()
            routed.clear()
            stub.defaulted.clear()
            ws = game.scene
            key = f"c210_{rec['wording_id']}_{want['phase']}"
            assert ws.store.input_outcomes.reserve(ws.acting, key, want["input"]) == "accepted"
            ws.play(AcceptedInput(want["input"], key, want["input"]))
            after = live.state(game, who)
            out.append(dict(phase=want["phase"], want=want, exchanges=list(stub.exchanges), missing=list(stub.missing),
                            rolls=list(rolls), bindings=list(bindings), page=list(page), aid=after["aid"], coins=after["coins"], people=after["entities"],
                            crash=str(ws.last_crash or ""), ruling_routes=len(routed), defaulted=len(stub.defaulted)))
    return out


def fidelity(rec, turns):
    for t in turns:
        where = f"{rec['arm']} {rec['wording_id']} {t['phase']}"
        # Every turn, replayed or not: one substituted relief check per step that went down a ruling route or plain help in the conditions arm,
        # none in native and none on a turn the binder refused, so a double ask fails.
        subs = [c["task"] for c in t["exchanges"] if c.get("substituted") and c["task"] == "relief_check"]
        want_subs = 0 if rec["arm"] == "native" or refused(t) else t["ruling_routes"]
        told = [c["task"] for c in t["exchanges"] if c.get("substituted") and c["task"] != "relief_check"]
        check(told == ["narrate"] * (0 if rec["arm"] == "native" or refused(t) else t["defaulted"])
              and (rec["arm"] == "conditions" or not t["defaulted"]),
              f"fidelity {where}: one substituted narration per default check rolled in the conditions arm, none in native ({told}, "
              f"{t['defaulted']} default check(s))")
        check(subs == ["relief_check"] * want_subs and (rec["arm"] == "conditions" or not t["ruling_routes"]),
              f"fidelity {where}: {len(subs)} substituted relief checks for {t['ruling_routes']} ruling-route or plain-help step(s) "
              f"({'binder refused' if refused(t) else rec['arm']}, {subs})")
        if (rec["arm"], rec["wording_id"], t["phase"]) in TO_THE_BINDER:
            before = [c["task"] for c in t["exchanges"][:t["bindings"][0][1]]] if t["bindings"] else None
            check(before == t["want"]["tasks"], f"fidelity {where}: model tasks up to the binder equal the recording "
                                                f"({before} against {t['want']['tasks']})")
            continue
        if (rec["arm"], rec["wording_id"], t["phase"]) not in FAITHFUL:
            continue
        got =[c["task"] for c in t["exchanges"] if not c.get("substituted")]
        want = t["want"]["tasks"]
        at = next((i for i in range(max(len(got), len(want))) if i >= len(got) or i >= len(want) or got[i] != want[i]), None)
        why = "" if at is None else (f"; call {at} asked {got[at] if at < len(got) else 'nothing'}, "
                                     f"recorded {want[at] if at < len(want) else 'nothing'}")
        check(at is None and not t["missing"], f"fidelity {where}: model tasks equal the recording ({len(want)} calls){why}")
        dice = [(r["die"], r["degree"]) for r in t["rolls"]]
        wdice = [(r["die"], r["degree"]) for r in t["want"]["rolls"]]
        check(dice == wdice, f"fidelity {where}: dice {dice} equal recorded {wdice}")


def refused(turn):
    """The binder was asked about the turn's option step and refused it every time."""
    return bool(turn["bindings"]) and not any(ok for ok, _ in turn["bindings"])


def main():
    runs = json.loads(FIXTURE.read_text(encoding="utf-8"))["runs"]
    every = {(r["arm"], r["wording_id"], t["phase"]) for r in runs for t in r["turns"]}
    gone = {("native", "c1_shoulder", "retry"), ("native", "c1_shoulder", "look")}
    gone |= {(arm, wording, phase) for arm, wording in NOW_BOUND for phase in ("attempt", "look")}
    check(FAITHFUL <= every and every - FAITHFUL == gone,
          f"fix2a, fix1: only native c1_shoulder's retry and look and the newly bound turns are no longer a replay ({sorted(every - FAITHFUL)})")
    scratch = Path(tempfile.mkdtemp(prefix="c210_drafts_"))
    try:
        controlled.verify_profile()
        with redirect_stdout(io.StringIO()):
            live.prepare(scratch)
        manifest = live.read_json(scratch / "prepared.json")
        done = {}
        for rec in runs:
            with redirect_stdout(io.StringIO()):       # the game prints its status panel
                turns = replay_run(rec, scratch, manifest["starts"][rec["arm"]])
            done[(rec["arm"], rec["wording_id"])] = {t["phase"]: t for t in turns}
            fidelity(rec, turns)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    verify(done)
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


def first_plan_line(prompt):
    plan = prompt.rpartition("PLAN:\n")[2]
    return plan.splitlines()[0] if plan else ""


def block(prompt, head, stop):
    return prompt.rpartition(head)[2].partition(stop)[0]


def verify(done):
    got = lambda arm, wording, phase: done[(arm, wording)][phase]
    refusals = sorted(k for k, ph in done.items() if refused(ph["attempt"]))
    bound = sorted(k for k, ph in done.items() if any(ok for ok, _ in ph["attempt"]["bindings"]))
    check(refusals == EXPECT["refused"]["now"], f"{EXPECT['refused']['fix']}: refused {refusals}")
    check(bound == EXPECT["bound"]["now"], f"{EXPECT['bound']['fix']}: bound {bound}")
    # The refused attempt still shows the unsettled page and spends nothing, as live R1 did.
    for key in EXPECT["refused"]["now"]:
        turn = done[key]["attempt"]
        check(any(line["text"] == UNSETTLED for line in turn["page"]) and not turn["rolls"],
              f"{EXPECT['refused']['fix']}: {key} refused: the unsettled page and no die")

    first = got("native", "c1_shoulder", "attempt")
    narrated = calls(first, "narrate")[0]
    people = [line[4:].partition(":")[0] for line in block(narrated, "PEOPLE HERE:\n", "\nWHO IS WHO").splitlines()
              if line.startswith("  - ")]
    check(people == EXPECT["second_person"]["now"] and "the nenn_locke" not in narrated,
          f"{EXPECT['second_person']['fix']}: native c1_shoulder attempt leaves one person at the stop: {people}")
    ruling_prompt = calls(first, "act_ruling")[0]
    code = re.search(r"^  (p\d+) the merchant, here(?:; right now: .*)?$", ruling_prompt, re.M)
    check(bool(code) and EXPECT["holder_raw"]["now"].format(code=code and code[1]) in ruling_prompt
          and "Holder: nenn_locke" not in ruling_prompt,
          f"{EXPECT['holder_raw']['fix']}: the ruling names the holder by code and label, never the raw id")
    for (arm, wording), ph in sorted(done.items()):
        for phase in ("attempt", "retry"):
            if phase not in ph or (arm, wording, phase) not in FAITHFUL | TO_THE_BINDER:
                continue
            first_read = next(r for r in ph[phase]["want"]["replies"] if r["task"] == "interpret_action")
            method = json.loads(first_read["raw"])["actions"][0].get("method_source", "")
            need = ph[phase]["aid"]["need"]
            for prompt in calls(ph[phase], "audit_compare"):
                line = first_plan_line(prompt)
                where = f"{arm} {wording} {phase} plan line {line!r}"
                if (arm, wording, phase) in NO_OPTION:
                    # A plain other with method words selected no option: it renders as before (c210 fix 2a's rule).
                    check(line == "1. other aimed at the merchant", f"{EXPECT['plan_line']['fix']}: no option selected, unchanged: {where}")
                    continue
                named = (line.startswith(EXPECT["plan_line"]["now"]) and f'("{need}")' in line and f'by: "{method}"' in line
                         and bool(method) and "nenn_locke" not in line)
                if (arm, wording, phase) in PLAN_LINE_MISREAD:
                    # The reader also put the whole sentence in speech: the line says so beside the option.
                    named = named and ' saying "' in line
                check(named, f"{EXPECT['plan_line']['fix']}: holder, need and method: {where}")

    retry = got("conditions", "c1_shoulder", "retry")
    degrees = [r["degree"] for r in retry["rolls"]]
    condition = retry["aid"].get("condition", {})
    asked = calls(retry, "act_ruling")
    unoffered = all("Reachable condition" not in p and "ROAD NEED HERE" not in p for p in asked)
    check(unoffered == EXPECT["no_condition"]["now"] and all(f"Reachable condition: {condition.get('id')} " in p for p in asked)
          == (not EXPECT["no_condition"]["now"]) and len(asked) == 1
          and degrees and "success" in degrees[0] and "removed" not in condition and not retry["aid"].get("helped")
          and retry["coins"] == 1000 and condition, f"{EXPECT['no_condition']['fix']}: {EXPECT['no_condition']['what']} "
          f"(rolled {degrees})")

    both = calls(retry, "narrate")
    held = roads.R["aid_doing"]
    people = block(both[0], "PEOPLE HERE:\n", "\nWHO IS WHO") if both else ""
    seen = block(both[0], "VISIBLE:\n", "\nPEOPLE HERE") if both else ""
    doing = f"  - {retry['aid']['name']}:"
    check(both and not any(w in both[0] for w in EXPECT["road_status"]["now"])
          and any(line.startswith(doing) and line.endswith(f"Right now: {held.format(need=retry['aid']['need'])}")
                  for line in people.splitlines())
          and f"  - {ARRIVAL}" in seen.splitlines(),
          f"{EXPECT['road_status']['fix']}: {EXPECT['road_status']['what']}")
    event = block(both[0], "GAME EVENT: ", "\nRECENT NARRATION") if both else ""
    check(both and all(w in event for w in EXPECT["grateful_both"]["now"]) and "  - the traveler:" in people,
          f"{EXPECT['grateful_both']['fix']}: {EXPECT['grateful_both']['what']}")

    for (arm, wording), ph in sorted(done.items()):
        for phase, turn in ph.items():
            if (arm, wording, phase) not in FAITHFUL:
                continue
            aid = turn["aid"]
            doing = f"Right now: {held.format(need=aid['need'])}"
            for i, prompt in enumerate(calls(turn, "narrate")):
                people = block(prompt, "PEOPLE HERE:\n", "\nWHO IS WHO").splitlines()
                line = next((x for x in people if x.startswith(f"  - {aid['name']}:")), "")
                if aid.get("helped"):
                    shows = bool(line) and doing not in line
                    what = "given back an ordinary doing once helped"
                else:
                    shows = line.endswith(doing) and "writing in a small book" not in line
                    what = "shows the pending need as the holder's doing"
                check(EXPECT["holder_doing"]["now"] == shows,
                      f"{EXPECT['holder_doing']['fix']}: {arm} {wording} {phase} narrate {i}: {what}: {line.strip()!r}")
    rows = [line for p in calls(retry, "act_ruling") for line in p.splitlines()
            if re.fullmatch(r"  p\d+ the merchant, here; right now: .*", line)]
    check(EXPECT["targets_doing"]["now"] == (len(rows) == 1 and rows[0].endswith(held.format(need=retry["aid"]["need"]))),
          f"{EXPECT['targets_doing']['fix']}: conditions c1_shoulder retry: the ruling's TARGETS row for the holder carries the need: {rows}")


if __name__ == "__main__":
    main()
