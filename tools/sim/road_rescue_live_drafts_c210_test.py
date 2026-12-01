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
from core import yamlio  # noqa: E402
from engine import checks, roads  # noqa: E402
from llm import backend  # noqa: E402
from storage.campaign import DB_NAME  # noqa: E402
from tools import road_rescue_live as live  # noqa: E402
from ui.gui.handoff import AcceptedInput  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "road_rescue_r1_live.json"
UNSETTLED = "Your action could not be settled. Nothing was spent or moved."
FAILS = []

REFUSED = [("conditions", "c1_push"), ("native", "c1_push"), ("native", "plain_lift"), ("conditions", "plain_lift"),
           ("conditions", "board_and_wheel")]
BOUND = [("native", "c1_shoulder"), ("conditions", "c1_shoulder"), ("native", "board_and_wheel")]

# Each live fault, in one place. `fix` names the later change that flips the row; `now` is what live R1 did and this replay must show.
# A row marked NOT_REPRODUCED says what the replay showed instead.
NOT_REPRODUCED = "not reproduced"
EXPECT = {
    "refused":      dict(fix="fix1", now=sorted(REFUSED), what="attempts refused with the unsettled page"),
    "bound":        dict(fix="fix1", now=sorted(BOUND), what="attempts bound and settled"),
    "second_person": dict(fix="fix2", now="the nenn_locke", what="native c1_shoulder: a second person at the stop, named with the raw id"),
    "holder_raw":   dict(fix="fix2", now="Holder: nenn_locke", what="native c1_shoulder: the ruling prompt names the holder by raw id"),
    "plan_line":    dict(fix="fix2", now="1. other aimed at ", what="audit_compare PLAN line carries no method words and no road option"),
    "no_condition": dict(fix="fix3", now=True, what="conditions c1_shoulder retry: ruling offered no condition, need stays"),
    "grateful_native": dict(fix="fix4", now="is grateful now", what="native c1_shoulder retry: narrate brief says grateful while aid pending"),
    "grateful_both": dict(fix="fix4", now=("The traveler still needs help", "is grateful now"),
                          what="conditions c1_shoulder retry: narrate brief says both, lists the traveler as a second person"),
    "stood_any_look": dict(fix="fix4", now=True, what="native c1_shoulder Look: a stood_any failure line after three rejected drafts"),
}


# The one first plan line that is not method-free live: native c1_push, the genuine misread (the sentence went into speech).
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

    def load(self, replies):
        self.queues = {}
        for r in replies:
            self.queues.setdefault(r["task"], deque()).append(r["raw"])
        self.exchanges.clear()
        self.missing.clear()

    def chat(self, **kwargs):
        task = backend.current_task()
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
        game.scene.opening()
        for want in rec["turns"]:
            if want["phase"] == "look":
                game.reopen()
            stub.load(want["replies"])
            page.clear()
            rolls.clear()
            ws = game.scene
            key = f"c210_{rec['wording_id']}_{want['phase']}"
            assert ws.store.input_outcomes.reserve(ws.acting, key, want["input"]) == "accepted"
            ws.play(AcceptedInput(want["input"], key, want["input"]))
            after = live.state(game, who)
            out.append(dict(phase=want["phase"], want=want, exchanges=list(stub.exchanges), missing=list(stub.missing),
                            rolls=list(rolls), page=list(page), aid=after["aid"], coins=after["coins"], people=after["entities"],
                            crash=str(ws.last_crash or "")))
    return out


def fidelity(rec, turns):
    for t in turns:
        where = f"{rec['arm']} {rec['wording_id']} {t['phase']}"
        got = [c["task"] for c in t["exchanges"]]
        want = t["want"]["tasks"]
        at = next((i for i in range(max(len(got), len(want))) if i >= len(got) or i >= len(want) or got[i] != want[i]), None)
        why = "" if at is None else (f"; call {at} asked {got[at] if at < len(got) else 'nothing'}, "
                                     f"recorded {want[at] if at < len(want) else 'nothing'}")
        check(at is None and not t["missing"], f"fidelity {where}: model tasks equal the recording ({len(want)} calls){why}")
        dice = [(r["die"], r["degree"]) for r in t["rolls"]]
        wdice = [(r["die"], r["degree"]) for r in t["want"]["rolls"]]
        check(dice == wdice, f"fidelity {where}: dice {dice} equal recorded {wdice}")


def refused(turn):
    return any(line["text"] == UNSETTLED for line in turn["page"])


def main():
    runs = json.loads(FIXTURE.read_text(encoding="utf-8"))["runs"]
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
    bound = sorted(k for k, ph in done.items() if not refused(ph["attempt"]))
    check(refusals == EXPECT["refused"]["now"], f"{EXPECT['refused']['fix']}: refused {refusals}")
    check(bound == EXPECT["bound"]["now"], f"{EXPECT['bound']['fix']}: bound {bound}")

    first = got("native", "c1_shoulder", "attempt")
    people = block(calls(first, "narrate")[0], "PEOPLE HERE:\n", "\nWHO IS WHO")
    check(f"  - {EXPECT['second_person']['now']}:" in people and "  - the merchant:" in people,
          f"{EXPECT['second_person']['fix']}: native c1_shoulder shows a second person '{EXPECT['second_person']['now']}'")
    check(EXPECT["holder_raw"]["now"] in calls(first, "act_ruling")[0],
          f"{EXPECT['holder_raw']['fix']}: the ruling names the holder by raw id")
    for (arm, wording), ph in sorted(done.items()):
        for phase in ("attempt", "retry"):
            if phase not in ph:
                continue
            # The method's own words: every word of four letters or more in what the player typed, and the road option's name.
            method_words = {w for w in re.findall(r"[a-z]+", ph[phase]["want"]["input"].lower()) if len(w) >= 4} | {"attempt_aid", "road"}
            for prompt in calls(ph[phase], "audit_compare"):
                line = first_plan_line(prompt)
                clean = line.startswith(EXPECT["plan_line"]["now"]) and not any(w in line.lower() for w in method_words)
                if (arm, wording, phase) in PLAN_LINE_MISREAD:
                    # The reader put the whole sentence in speech: the plan line repeats the method (not reproduced as the brief said).
                    check(line.startswith(EXPECT["plan_line"]["now"]) and ' saying "' in line and not clean,
                          f"{NOT_REPRODUCED}: {arm} {wording} {phase} plan line carries the method as speech: {line!r}")
                else:
                    check(clean, f"{EXPECT['plan_line']['fix']}: {arm} {wording} {phase} plan line {line!r}")

    retry = got("conditions", "c1_shoulder", "retry")
    degrees = [r["degree"] for r in retry["rolls"]]
    condition = retry["aid"].get("condition", {})
    check(all("Reachable condition" not in p for p in calls(retry, "act_ruling")) and len(calls(retry, "act_ruling")) == 1
          and degrees and "success" in degrees[0] and "removed" not in condition and not retry["aid"].get("helped")
          and retry["coins"] == 1000 and condition, f"{EXPECT['no_condition']['fix']}: conditions retry ruled with no condition, "
          f"rolled {degrees}, the need stays")

    native = calls(got("native", "c1_shoulder", "retry"), "narrate")
    check(native and all(EXPECT["grateful_native"]["now"] in p for p in native) and not got("native", "c1_shoulder", "retry")["aid"].get("helped"),
          f"{EXPECT['grateful_native']['fix']}: native retry narrate brief says grateful while the aid is pending")
    both = calls(retry, "narrate")
    check(both and all(w in both[0] for w in EXPECT["grateful_both"]["now"])
          and "  - the traveler:" in block(both[0], "PEOPLE HERE:\n", "\nWHO IS WHO"),
          f"{EXPECT['grateful_both']['fix']}: conditions retry narrate brief says both and lists the traveler")
    look = got("native", "c1_shoulder", "look")
    stood_any = yamlio.safe_load(Path("data/rules/failures.yaml").read_text(encoding="utf-8"))["stood_any"]
    drafts = [r for r in look["want"]["replies"] if r["task"] == "narrate"]
    texts = [line["text"] for line in look["page"] if line["kind"] == "narrate"]
    check(len(drafts) == 3 and all(r["error"] for r in drafts) and len(texts) == 1 and texts[0] in stood_any,
          f"{EXPECT['stood_any_look']['fix']}: native Look after three rejected drafts reads {texts}")


if __name__ == "__main__":
    main()
