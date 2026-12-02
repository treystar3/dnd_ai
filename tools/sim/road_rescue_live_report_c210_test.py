"""Offline evidence checks for the road-rescue live report (c210). A run is scored bound by the binder's rule (a run of the line's
words, fix 1); the verbatim rates R1 reported are kept beside it."""
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, ".")
from tools.road_rescue_live_report import cost, evaluate, summarize


def failed_attempt():
    words = "I move the timber."
    step = dict(kind="other", road_option="attempt_aid", target="traveler", method_source=words)
    state = dict(actor="seat2", place="stop", minute=10,
                 aid=dict(who="traveler", condition=dict(id="need:1", holder="traveler", incarnation="stop")))
    return dict(input=words, before=state, after=deepcopy(state), reads=[dict(plan=[step])], final_plan=[step],
                calls=[dict(task="interpret_action", op="chat", response={"actions": [step]})],
                decisions=[dict(site="fits", step=step, result=True, operation_id="a1"),
                           dict(site="decide", road_holder="traveler", condition="need:1", fresh=False,
                                refused=False, result="failure", operation_id="a1")],
                receipt=dict(state="complete", character_id="seat2", operations=[
                    dict(kind="action:other", id="a1", rows=[], stood=True)]))


def main():
    turn = failed_attempt()
    miss = evaluate(turn)
    assert miss["recognized_and_committed"] and miss["submitted_to_engine"]["outcome"] == "attempt_failure"
    assert miss["route"] == "cached_open_ruling" and not miss["raw_ruling_attempts"]

    turn["decisions"][1].update(refused=True, result="")
    turn["receipt"]["operations"][0].update(stood=False, rows=[dict(kind="refused", why="wrong subject")])
    hold = evaluate(turn)
    assert hold["validator_refusal_observed"] and not hold["recognized_and_committed"]

    turn = failed_attempt()
    chosen = dict(turn["final_plan"][0], method_source="a paraphrase")
    other = dict(turn["final_plan"][0], target="another traveler")
    turn["reads"] = [dict(plan=[chosen, other])]
    split = evaluate(turn)
    assert split["reader"]["selected_aid"] and split["reader"]["copied_method"]
    assert not split["reader"]["selected_and_copied"] and not split["recognized_and_committed"]
    assert not split["reader"]["quoted_method"], "A paraphrase is not a run of the player's words"

    # (fix 1) The verbatim keys R1 reported still ask for the whole line; quoted_method asks what the binder asks: a run of the line's words.
    turn = failed_attempt()
    short = dict(turn["final_plan"][0], method_source="move the timber")
    turn["reads"], turn["final_plan"] = [dict(plan=[short])], [short]
    read = evaluate(turn)["reader"]
    assert not read["copied_method"] and not read["selected_and_copied"] and read["quoted_method"]
    assert evaluate(failed_attempt())["reader"]["quoted_method"]

    # (fix 1) "Bound" follows the binder's rule: a shortened copy the binder accepted is recognized and committed.
    turn["decisions"][0]["step"] = short
    score = evaluate(turn)
    assert score["recognized_and_bound"] and score["recognized_and_committed"], "A shortened copy the binder bound counts"
    summary = summarize([dict(arm="native", wording_id="short", turns=[dict(turn, phase="attempt", elapsed_seconds=1)])])
    assert summary.get("bound_rule") == "quoted", "The summary says which rule scored the run"
    rates = summary["recognition_primary"]["native"]
    assert rates["reader_copied_method"] == 0 and rates["reader_quoted_method"] == 1 and rates["selected_copied_and_committed"] == 1
    turn = failed_attempt()
    para = dict(turn["final_plan"][0], method_source="shift the wood")
    turn["reads"], turn["final_plan"], turn["decisions"][0]["step"] = [dict(plan=[para])], [para], para
    score = evaluate(turn)
    assert not score["recognized_and_bound"] and not score["recognized_and_committed"], "A paraphrase is never bound"
    score = evaluate(failed_attempt())
    assert score["recognized_and_bound"] and score["recognized_and_committed"], "A verbatim copy still counts"

    for raw in ('{"actions":"wait"}', '{"actions":[null,42]}'):
        turn = failed_attempt()
        turn["calls"][0]["response"] = raw
        turn["reads"] = [dict(failed="invalid actions")]
        score = evaluate(turn)
        draft, = score["reader_raw_drafts"]
        assert draft["selected_aid"] is None and draft["unusable_response"] == raw
        assert score["reader"]["selected_and_copied"] is None and not score["recognized_and_committed"]
        assert score["reader"]["quoted_method"] is None

    turn = failed_attempt()
    turn["receipt"]["operations"].append(dict(kind="action:other", id="a2", rows=[], stood=True))
    turn["decisions"][1]["operation_id"] = "a2"
    assert not evaluate(turn)["recognized_and_committed"], "The binding and the fair roll belong to different operations"
    turn["decisions"][1]["operation_id"] = "a1"
    turn["receipt"]["character_id"] = "seat3"
    assert not evaluate(turn)["recognized_and_committed"], "Another character owns the receipt"

    turn = failed_attempt()
    turn["after"]["aid"]["helped"] = True
    turn["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor="seat2", operation="a1")
    assert evaluate(turn)["recognized_and_committed"] and evaluate(turn)["submitted_to_engine"]["physical_release"]
    turn["after"]["aid"]["condition"]["removed"]["actor"] = "seat3"
    wrong = evaluate(turn)
    assert not wrong["submitted_to_engine"]["physical_release"] and not wrong["recognized_and_committed"]
    del turn["before"]["aid"]["condition"], turn["after"]["aid"]["condition"]
    turn["decisions"].append(dict(site="settle", actor="seat2", holder="traveler", operation_id="a1"))
    assert evaluate(turn)["recognized_and_committed"]
    turn["decisions"][-1]["holder"] = "someone else"
    assert not evaluate(turn)["recognized_and_committed"]

    call = dict(op="chat", task="interpret_action", seconds=.5, usage={}, started=0, ended=.5)
    timing = dict(calls=[call], elapsed_seconds=1)
    assert cost(timing, "RTX 4070 Ti Super 16GB", True)["estimate_3060_seconds"] is None
    call["usage"] = dict(read_ms=100, write_ms=200)
    assert abs(cost(timing, "RTX 4070 Ti Super 16GB", True)["estimate_3060_seconds"] - 1.421) < .0011
    assert cost(timing, "RTX 4070 Ti Super 16GB", False)["estimate_3060_seconds"] is None
    round_three()
    controls()
    old_records()
    relief_rows()
    relief_summary()
    per_operation()
    round_four()
    print("Road rescue evidence and timing checks passed.")


# ---------------------------------------------------------------- the relief check, the route and the plan per attempt (c210 S5a)

WORDS = "I move the timber."
FIXTURE = Path(__file__).parent / "fixtures" / "road_rescue_r1d_turns.json.gz"
FIXTURE_SHA256 = "290148601ffa9bd3a9e4ea90de5ce178c030276172998acef33d3a0bddd4d62e"


def contains(old, new, where="root"):
    """Every key the old output had is in the new one with the same value (the new may add keys)."""
    if isinstance(old, dict):
        assert isinstance(new, dict), where
        for k, v in old.items():
            assert k in new, f"{where}: the key {k} is gone"
            contains(v, new[k], f"{where}.{k}")
    elif isinstance(old, list):
        assert isinstance(new, list) and len(old) == len(new), where
        for i, (a, b) in enumerate(zip(old, new)):
            contains(a, b, f"{where}[{i}]")
    else:
        assert old == new, f"{where}: {old!r} is now {new!r}"


def old_records():
    """The newest real R1 record (before the relief check existed), trimmed: the report says what it said, and nothing new about the check."""
    # The file's stored output is what the report at commit 05a52ef makes of those turns; a rebuilt file must be pinned again on purpose.
    assert hashlib.sha256(FIXTURE.read_bytes()).hexdigest() == FIXTURE_SHA256, "The fixture file is not the one this test was written against"
    with gzip.open(FIXTURE, "rt", encoding="utf-8") as stream:
        doc = json.load(stream)
    turns = [t for run in doc["runs"] for t in run["turns"]]
    assert len(turns) == 7 and sum(len(r) for r in doc["evaluate"]) == 7
    for turn, old in zip(turns, [e for r in doc["evaluate"] for e in r]):
        new = evaluate(turn)
        contains(old, new)
        assert new["relief"] is None, "An old record holds no relief check: not recorded"
        assert new["route"] == old["route"]
        if new["plan"] is not None:
            assert new["plan"]["fate_source"] is None and all(i["fate"] is None for i in new["plan"]["items"])
    assert sum(evaluate(t)["plan"] is not None for t in turns) >= 5
    summary = summarize(doc["runs"], measured_on=None, source="unverified")
    contains(doc["summary"], summary)
    assert summary["relief_primary"]["native"]["verdict_counts"] == {"not_recorded": 3}
    # a record with no relief rows and no budget keeps its old label for a line left waiting; the new labels are for the new record
    wait = failed_attempt()
    wait["decisions"] = [d for d in wait["decisions"] if d["site"] != "decide"] + [dict(site="wait", deferred=True)]
    assert evaluate(wait)["route"] == "no_ruling_observed" and evaluate(wait)["submitted_to_engine"]["outcome"] == "waiting_for_ruling"
    wait["budget"] = {}
    assert evaluate(wait)["route"] == "waiting_for_ruling", "The same turn recorded by the new tool is a line left waiting"
    two = next(t for t in turns if t["reads"] and len(t["reads"][0]["plan"]) == 2)
    assert evaluate(two)["plan"]["steps"] == 2, "A plan of two steps is counted from the record's reads"


def settled_turn(result, *, degree=None, rows=()):
    """A synthetic new-style attempt: the plain help step, the check's row, and what the stop's default check or the 'told' left."""
    turn = failed_attempt()
    turn["decisions"] = [d for d in turn["decisions"] if d["site"] != "decide"]
    turn["rolls"] = []
    turn["receipt"]["operations"][0]["rows"] = list(rows)
    turn["budget"] = dict(estimated=8, required=5.0, deferred=[], dropped=[], refused=[], calls=7, stand_ins=[])
    turn["decisions"].append(dict(site="relief", condition="need:1", words=WORDS, result=result, kept=False, operation_open=True,
                                  operation_id="a1", operation_kind="action:other", actor="seat2", calls_before=0, calls_after=99))
    if degree:
        turn["receipt"]["operations"][0]["rows"] = [dict(kind="happened", activity="need_check", condition="need:1", holder="traveler",
                                                         of="seat2", check="strength", hard="fair", degree=degree, minutes=5,
                                                         removed=degree == "success")]
        turn["rolls"] = [dict(odds=0.5, degree=degree, die=7, operation_id="a1")]
        turn["decisions"].append(dict(site="default", operation_id="a1", actor="seat2"))
    return turn


def call_of(response=None, *, error=None, kind=None, seconds=.5):
    c = dict(op="chat", task="relief_check", seconds=seconds, usage=dict(prompt=300, out=12))
    if response is not None:
        c["response"] = json.dumps(response)
    if error:
        c.update(error=error, error_kind=kind)
    return c


def relief_rows():
    yes = dict(quote=WORDS, relieves="yes")
    # yes, a success die: the check was asked, the default check rolled
    turn = settled_turn("yes", degree="success")
    turn["calls"].append(call_of(yes))
    score = evaluate(turn)
    r = score["relief"]
    assert r["asked"] is True and r["calls"] == 1 and r["verdict"] == "yes" and r["relieves"] == "yes" and r["quote"] == WORDS
    assert r["seconds"] == .5 and r["tokens"] == dict(prompt=300, out=12) and r["not_asked_why"] is None and r["error_kind"] is None
    assert score["route"] == "default_overcome" and score["submitted_to_engine"]["outcome"] == "attempt_success"
    # yes, a failure die
    turn = settled_turn("yes", degree="failure")
    turn["calls"].append(call_of(yes))
    score = evaluate(turn)
    assert score["relief"]["verdict"] == "yes" and score["route"] == "default_overcome"
    assert score["submitted_to_engine"]["outcome"] == "attempt_failure"
    # the game's verdict, not the model's relieves: a yes whose quote is not the player's words was no
    turn = settled_turn("no")
    turn["decisions"].append(dict(site="unrelieved", operation_id="a1"))
    turn["calls"].append(call_of(dict(quote="I conjure the obstacle away", relieves="yes")))
    r = evaluate(turn)["relief"]
    assert r["verdict"] == "no" and r["relieves"] == "yes" and r["quote"] == "I conjure the obstacle away"
    # no: told unrelieved, and never when a die was drawn
    turn = settled_turn("no")
    turn["decisions"].append(dict(site="unrelieved", operation_id="a1"))
    turn["calls"].append(call_of(dict(quote="", relieves="no")))
    score = evaluate(turn)
    assert score["route"] == "told_unrelieved" and score["submitted_to_engine"]["outcome"] == "other_action"
    assert score["relief"]["verdict"] == "no" and score["relief"]["relieves"] == "no"
    drawn = deepcopy(turn)
    drawn["rolls"] = [dict(odds=.5, degree="success", die=3, operation_id="a1")]
    assert evaluate(drawn)["route"] != "told_unrelieved", "A turn that drew a die was not told unrelieved"
    elsewhere = deepcopy(turn)
    elsewhere["rolls"] = [dict(odds=.5, degree="success", die=3, operation_id="a9")]
    assert evaluate(elsewhere)["route"] == "told_unrelieved", "A die in another operation is not this operation's die"
    # an old record's marker: the narrator was handed the fact and no row says so
    marked = settled_turn("no")
    marked["decisions"] = [d for d in marked["decisions"] if d["site"] == "fits"]
    marked["calls"].append(dict(op="chat", task="narrate", messages=[dict(role="user", content="GAME EVENT: THE GAME HAS DECIDED: "
                                "the player attempts this (move the timber). It does nothing for the need here (x), which remains as it was.")]))
    assert evaluate(marked)["route"] == "told_unrelieved" and evaluate(marked)["relief"] is None

    # could not be asked, three ways, and what was left waiting
    def waiting(calls, budget=()):
        t = settled_turn("could_not_be_asked")
        t["decisions"].append(dict(site="wait", deferred=True, operation_id="a1"))
        t["calls"].extend(calls)
        t["budget"]["refused"] = list(budget)
        return evaluate(t)
    down = waiting([call_of(error="Failure: down", kind="unreachable"), call_of(error="Failure: down", kind="unreachable")])
    assert down["route"] == "waiting_check_not_asked" and down["submitted_to_engine"]["outcome"] == "waiting_for_ruling"
    assert down["relief"]["verdict"] == "could_not_be_asked" and down["relief"]["not_asked_why"] == "model_failed"
    assert down["relief"]["error_kind"] == "unreachable" and down["relief"]["calls"] == 2
    assert down["relief"]["seconds"] == 1.0 and down["relief"]["tokens"] == dict(prompt=600, out=24), "Both calls' seconds and tokens"
    spent = waiting([], budget=["relief_check"])
    assert spent["relief"]["not_asked_why"] == "budget_spent" and spent["relief"]["calls"] == 0 and spent["relief"]["asked"] is False
    assert spent["relief"]["seconds"] is None and spent["route"] == "waiting_check_not_asked"
    both = waiting([call_of(error="Failure: down", kind="deadline")], budget=["relief_check"])
    assert both["relief"]["not_asked_why"] == "model_failed", "A call row with an error is not a spent budget"
    refused = waiting([call_of(dict(quote="", relieves="maybe")), call_of(dict(quote="", relieves="maybe"))])
    assert refused["relief"]["not_asked_why"] == "answer_rejected" and refused["relief"]["error_kind"] is None
    other = settled_turn("yes")
    other["decisions"].append(dict(site="wait", deferred=True, operation_id="a1"))
    other["calls"].append(call_of(yes))
    assert evaluate(other)["route"] == "waiting_for_ruling" and evaluate(other)["relief"]["not_asked_why"] is None

    # a ruling: relief offered or withheld
    for condition, offered, verdict in (("need:1", "offered", "yes"), ("", "withheld", "no")):
        turn = settled_turn(verdict)
        turn["decisions"].append(dict(site="decide", road_holder="traveler", condition=condition, shown="road", shown_condition=condition,
                                      taken=bool(condition), fresh=True, refused=False, result="success" if condition else "", operation_id="a1"))
        turn["calls"].append(call_of(dict(quote=WORDS, relieves=verdict)))
        score = evaluate(turn)
        assert score["route"] == "fresh_open_ruling" and score["ruling_relief"] == offered, (score["route"], score["ruling_relief"])
        assert score["ruling_taken"] is bool(condition)
        assert [c["then"] for c in score["checks"]] == ["ruling_offered" if condition else "ruling_withheld"]
    # (A2) a need offered rather than selected (road absent, offered shown): `condition` from road is empty, the shown one is not
    turn = settled_turn("yes")
    turn["decisions"].append(dict(site="decide", road_holder=None, condition="", shown="offered", shown_condition="need:1", taken=True,
                                  fresh=True, refused=False, result="success", operation_id="a1"))
    turn["calls"].append(call_of(dict(quote=WORDS, relieves="yes")))
    score = evaluate(turn)
    assert score["ruling_relief"] == "offered" and score["ruling_taken"] is True and score["route"] == "fresh_open_ruling"
    turn["decisions"][-1].update(shown_condition="", taken=False)
    assert evaluate(turn)["ruling_relief"] == "withheld" and evaluate(turn)["ruling_taken"] is False
    turn["decisions"][-1].update(shown_condition="need:1", taken=False)
    assert evaluate(turn)["ruling_relief"] == "offered" and evaluate(turn)["ruling_taken"] is False, "Offered and not taken is not withheld"
    turn = failed_attempt()
    turn["calls"].append(dict(task="act_ruling", op="chat", response="{}", messages=[dict(role="user", content="x")]))
    turn["decisions"] = [d for d in turn["decisions"] if d["site"] != "decide"]
    assert evaluate(turn)["ruling_relief"] == "withheld", "An old record's ruling request with no Reachable condition sentence"
    turn["calls"][-1]["messages"][0]["content"] = "Reachable condition: need:1 (a beam). Propose remove_condition with that id"
    assert evaluate(turn)["ruling_relief"] == "offered"
    assert evaluate(settled_turn("yes", degree="success"))["ruling_relief"] is None, "No ruling was made"

    # a line read as two steps whose first is refused: the need's step is the second, and the first stopped the rest
    turn = settled_turn("could_not_be_asked")
    rope = dict(kind="pick_up", item="rope", summary="take the rope")
    aid = dict(kind="other", target="traveler", road_option="attempt_aid", road_method="plain", method_source=WORDS)
    turn["final_plan"] = turn["reads"][0]["plan"] = [rope, aid]
    turn["deeds"] = [dict(occurrence=1, kind="pick_up", fate="refused", reason="There is no rope here for the taking", operations=["x"]),
                     dict(occurrence=2, kind="other", fate="not_started", operations=[])]
    plan = evaluate(turn)["plan"]
    assert plan["steps"] == 2 and [i["kind"] for i in plan["items"]] == ["pick_up", "other"] and plan["need_step"] == 1
    assert [i["fate"] for i in plan["items"]] == ["refused", "not_started"] and plan["stopped_by"] == 0 and plan["fate_source"] == "deeds"
    assert plan["items"][0]["target"] is None and plan["items"][1]["target"] == "traveler" and plan["items"][0]["reason"].startswith("There is no")
    # the need's step: attempt_aid wins; else the one aimed at the holder; else none; a last refused step stopped nothing
    plain_aimed = dict(kind="other", target="traveler", summary="help")
    elsewhere = dict(kind="give", target="someone else", item="coin")
    for steps, want in (([aid, rope], 0), ([rope, plain_aimed], 1), ([plain_aimed, aid], 1), ([rope, dict(kind="look")], None),
                        ([elsewhere, plain_aimed], 1), ([elsewhere, dict(kind="look")], None)):
        turn["final_plan"] = steps
        turn["deeds"] = [dict(fate="committed", operations=[]) for _ in steps]
        assert evaluate(turn)["plan"]["need_step"] == want, (steps, want)
    turn["final_plan"] = [aid, rope]
    turn["deeds"] = [dict(fate="committed", operations=["x"]), dict(fate="refused", reason="no", operations=["y"])]
    assert evaluate(turn)["plan"]["stopped_by"] is None
    turn["deeds"] = [dict(fate="committed", operations=["x"])]
    assert evaluate(turn)["plan"]["fate_source"] is None, "Fates that do not line up with the steps are not guessed"
    # the reader failed: no plan to show
    turn = settled_turn("yes", degree="success")
    turn["reads"], turn["final_plan"] = [dict(failed="invalid actions")], None
    assert evaluate(turn)["plan"] is None

    # narrations of an outcome, split by what told them
    told = "GAME EVENT: THE GAME HAS DECIDED: the player attempts this (move the timber). It does nothing for the need here (x), which remains as it was."
    rolled = "GAME EVENT: METHOD ATTEMPTED (the player's words): I move the timber.\nOUTCOME OF THIS ATTEMPT: success. The attempt relieved the need."
    def narration(text):
        return dict(op="chat", task="narrate", seconds=.1, messages=[dict(role="user", content=text)])
    turn = settled_turn("yes", degree="success")
    turn["calls"] = [narration(rolled)]
    turn["elapsed_seconds"] = 1
    spend = cost(turn, None, False)
    assert spend["narrations_given_release"] == 1 and spend["narrations_by_route"] == dict(default_check=1, ruling=0, told_unrelieved=0, unattributed=0)
    turn = settled_turn("no")
    turn["decisions"].append(dict(site="unrelieved", operation_id="a1"))
    turn["calls"], turn["elapsed_seconds"] = [narration(told)], 1
    assert cost(turn, None, False)["narrations_by_route"] == dict(default_check=0, ruling=0, told_unrelieved=1, unattributed=0)
    assert cost(turn, None, False)["narrations_given_release"] == 0
    turn = failed_attempt()
    turn["calls"], turn["elapsed_seconds"] = [narration(rolled)], 1
    assert cost(turn, None, False)["narrations_by_route"] == dict(default_check=0, ruling=1, told_unrelieved=0, unattributed=0)


def relief_summary():
    """Per arm: the verdicts and routes, the check's seconds and their share of the attempt, and a group of wordings shown apart too."""
    yes = dict(quote=WORDS, relieves="yes")
    def attempt(result, seconds, wall, degree=None):
        t = settled_turn(result, degree=degree)
        if result == "no":
            t["decisions"].append(dict(site="unrelieved", operation_id="a1"))
        t["calls"] = [call_of(yes, seconds=seconds)]
        t["elapsed_seconds"] = wall
        return t
    runs = [run_of("conditions", "w1", attempt("yes", .5, 10, "success")), run_of("conditions", "w2", attempt("no", 1.0, 5), group="unqualified_help"),
            run_of("conditions", "w3", attempt("no", 1.5, 5), group="unqualified_help"), run_of("native", "w1", failed_attempt())]
    for run, wall in zip(runs, (10, 5, 5, 1)):
        next(t for t in run["turns"] if t["phase"] == "attempt")["elapsed_seconds"] = wall     # run_of sets every turn to one second
    summary = summarize(runs)
    mine = summary["relief_primary"]["conditions"]
    assert mine["attempts"] == 3 and mine["verdict_counts"] == dict(yes=1, no=2)
    assert mine["route_counts"] == dict(default_overcome=1, told_unrelieved=2)
    assert mine["check_seconds"]["median"] == 1.0 and mine["check_seconds"]["available"] == 3 and mine["check_seconds"]["p95_nearest_rank"] == 1.5
    shares = mine["share_of_wall"]
    assert shares["available"] == 3 and abs(shares["median"] - .2) < 1e-9, shares
    group = mine["by_group"]["unqualified_help"]
    assert group["attempts"] == 2 and group["verdict_counts"] == dict(no=2) and group["check_seconds"]["median"] == 1.25
    assert group["timing"]["wall_seconds"]["median"] == 5 and mine["timing"]["wall_seconds"]["median"] == 5
    assert set(mine["by_group"]) == {"unqualified_help"}, "A wording with no group is in no group"
    assert summary["timing_primary"]["conditions"]["all_primary"]["wall_seconds"]["of"] == 3, "The group's attempts stay inside the totals"
    assert summary["relief_primary"]["native"]["verdict_counts"] == {"not_recorded": 1}, "A record with none of the new rows or the budget"
    recorded = failed_attempt()
    recorded["decisions"] = [d for d in recorded["decisions"] if d["site"] != "decide"]
    recorded["budget"] = {}
    del recorded["before"]["aid"]["condition"], recorded["after"]["aid"]["condition"]
    asked_not = summarize([run_of("native", "w1", recorded)])
    assert asked_not["relief_primary"]["native"]["verdict_counts"] == {"not_asked": 1}, "The tool's own record of the native arm: not asked"
    assert evaluate(recorded)["relief"] is None and evaluate(recorded)["recorded"] is True and evaluate(recorded)["relief_without_yes"] is None
    assert summary["relief_primary"]["native"]["by_group"] == {}
    assert [p.get("group") for p in summary["phases"] if p["phase"] == "attempt"] == [None, "unqualified_help", "unqualified_help", None]



def two_operations():
    """A line read as two steps, each reaching the check: step 0 plain help (yes, the default check, a failure die), step 1 aimed at
    the holder (no, told as unrelieved). The check of each belongs to its own operation."""
    yes, no = dict(quote=WORDS, relieves="yes"), dict(quote="x", relieves="no")
    turn = settled_turn("yes", degree="failure")
    aid = dict(kind="other", target="traveler", road_option="attempt_aid", road_method="plain", method_source=WORDS)
    aimed = dict(kind="other", target="traveler", summary="splint his leg")
    turn["final_plan"] = turn["reads"][0]["plan"] = [aid, aimed]
    turn["calls"] += [call_of(yes, seconds=.5), call_of(no, seconds=1.0)]
    turn["decisions"][-2].update(calls_before=1, calls_after=2)                     # the relief row of a1
    turn["decisions"] += [dict(site="relief", condition="need:1", words="I splint his leg.", result="no", kept=False, operation_open=True,
                               operation_id="a2", operation_kind="action:other", actor="seat2", calls_before=2, calls_after=3),
                          dict(site="unrelieved", operation_id="a2", actor="seat2")]
    turn["receipt"]["operations"].append(dict(kind="action:other", id="a2", rows=[], stood=True))
    turn["deeds"] = [dict(fate="committed", operations=["a1"]), dict(fate="committed", operations=["a2"])]
    return turn


def per_operation():
    """(c210 S5a round two) The check is reported per operation: never one operation's verdict beside another's die."""
    turn = two_operations()
    score = evaluate(turn)
    first, second = score["checks"]
    assert [c["operation_id"] for c in score["checks"]] == ["a1", "a2"] and first["kind"] == "action:other" and first["actor"] == "seat2"
    assert first["verdict"] == "yes" and first["relieves"] == "yes" and first["calls"] == 1 and first["seconds"] == .5 and first["stood"]
    assert first["step"] == 0 and first["then"] == "default" and first["die"] == "failure" and first["removed"] is False
    assert second["verdict"] == "no" and second["relieves"] == "no" and second["quote"] == "x" and second["calls"] == 1 and second["seconds"] == 1.0
    assert second["step"] == 1 and second["then"] == "unrelieved" and second["die"] is None and second["words"] == "I splint his leg."
    assert score["relief"]["verdict"] == "yes" and score["relief"]["others"] == 1 and score["relief"]["seconds"] == .5, "From the need step's own check"
    assert score["relief_without_yes"] == [] and score["route"] == "default_overcome"
    # the need's step is the second one: the turn's check is that step's, not the first row's or the last row's
    turn["final_plan"] = turn["reads"][0]["plan"] = [dict(kind="other", target="traveler", summary="splint"), dict(kind="other", target="traveler", road_option="attempt_aid", road_method="plain", method_source=WORDS)]
    assert evaluate(turn)["relief"]["verdict"] == "no" and evaluate(turn)["relief"]["quote"] == "x"
    # a check whose operation did not stand is listed and never supplies the verdict
    turn = two_operations()
    turn["receipt"]["operations"][0].update(stood=False)
    score = evaluate(turn)
    assert [c["stood"] for c in score["checks"]] == [False, True] and score["relief"]["verdict"] in ("no", None)
    assert score["relief"]["verdict"] != "yes", "A given-back attempt's yes is not the turn's"
    turn = settled_turn("yes", degree="success")
    turn["receipt"]["operations"][0].update(stood=False)
    assert evaluate(turn)["relief"]["verdict"] is None and evaluate(turn)["relief"]["asked"] is False
    # an operation run again: the last clean row is the one that stood; reads from the kept verdict are counted
    turn = settled_turn("yes", degree="success")
    first = turn["decisions"][-2]
    first.update(result="could_not_be_asked")
    turn["decisions"].insert(-1, dict(first, result="could_not_be_asked", exception="NeedAnswer"))
    turn["decisions"].insert(-1, dict(first, result="yes", kept=True))
    turn["decisions"].insert(-1, dict(first, result="yes", kept=True))
    turn["calls"].append(call_of(dict(quote=WORDS, relieves="yes")))
    r = evaluate(turn)["relief"]
    assert r["verdict"] == "yes" and r["kept_reads"] == 2 and r["calls"] == 1 and "kept" not in r
    # B6/B1: with two clean rows the later one counts, and a kept read is the verdict read from the operation with no call made
    # the count: a check that could not be asked and a count of nothing to count
    assert evaluate(settled_turn("no"))["relief"]["kept_reads"] == 0

    # relief_without_yes: a default row, or a removal, in an operation whose verdict is not yes. Empty on the honest cases above.
    turn = settled_turn("no", degree="success")
    turn["decisions"].append(dict(site="unrelieved", operation_id="a1"))
    score = evaluate(turn)
    assert score["relief_without_yes"] == ["a1"], "A default roll beside a no is the fault the gate forbids; the count shows it"
    turn = settled_turn("could_not_be_asked")
    turn["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor="seat2", operation="a1")
    assert evaluate(turn)["relief_without_yes"] == ["a1"], "A removal beside a check that was not a yes"
    turn = settled_turn("no")
    turn["decisions"].append(dict(site="decide", road_holder=None, condition="", shown="offered", shown_condition="need:1", taken=False,
                                  fresh=True, refused=False, result="", operation_id="a1"))
    assert evaluate(turn)["relief_without_yes"] == ["a1"], "A ruling shown the relief beside a no"
    assert evaluate(settled_turn("yes", degree="success"))["relief_without_yes"] == []
    assert evaluate(failed_attempt())["relief_without_yes"] is None, "An old record: not known"
    bad = settled_turn("no", degree="success")
    bad["decisions"].append(dict(site="unrelieved", operation_id="a1"))
    wrong = summarize([run_of("conditions", "w1", bad), run_of("conditions", "w2", settled_turn("yes", degree="success"))])
    assert wrong["relief_primary"]["conditions"]["relief_without_yes_turns"] == 1

    # the nearest-rank p95 is not the maximum
    def timed(seconds):
        t = settled_turn("yes", degree="success")
        t["calls"] = [call_of(dict(quote=WORDS, relieves="yes"), seconds=seconds)]
        t["elapsed_seconds"] = 100
        return t
    runs = [run_of("conditions", f"w{i}", timed(float(i))) for i in range(1, 21)]
    for run in runs:
        next(x for x in run["turns"] if x["phase"] == "attempt")["elapsed_seconds"] = 100
    stat = summarize(runs)["relief_primary"]["conditions"]["check_seconds"]
    assert stat["p95_nearest_rank"] == 19.0 and stat["median"] == 10.5 and stat["available"] == 20, stat

    # a line left waiting at the attempt is taken up at the next input: the look turn shows the take-up's check, die and removal
    wait = settled_turn("could_not_be_asked")
    wait["decisions"].append(dict(site="wait", deferred=True, operation_id="a1"))
    wait["calls"] = [call_of(error="Failure: down", kind="server")]
    take = settled_turn("yes", degree="success")
    take["input"] = "I look around."
    take["calls"] = [call_of(dict(quote=WORDS, relieves="yes"))]
    take["receipt"]["operations"][0].update(kind="act:waiting")
    for d in take["decisions"]:
        if d.get("operation_kind"):
            d["operation_kind"] = "act:waiting"
    take["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor="seat2", operation="a1")
    take["after"]["aid"]["helped"] = True
    run = run_of("conditions", "w1", wait, look=take)
    look = evaluate(next(x for x in run["turns"] if x["phase"] == "look"))
    assert look["checks"][0]["kind"] == "act:waiting" and look["checks"][0]["die"] == "success" and look["checks"][0]["removed"] is True
    section = summarize([run])["relief_primary"]["conditions"]
    assert section["left_waiting"] == 1 and section["tried_again"] == 1 and section["removed_after_take_up"] == 1, section
    assert section["attempts"] == 1, "The per-arm counts stay counts of attempt turns"
    never = summarize([run_of("conditions", "w1", wait)])["relief_primary"]["conditions"]
    assert never["left_waiting"] == 1 and never["tried_again"] == 0 and never["removed_after_take_up"] == 0


def taken_turn(result, degree=None, removed=False, kind="act:waiting"):
    """A later turn's check on a stood operation of `kind`: the take-up of a line left waiting (or, for another kind, a new line)."""
    turn = settled_turn(result, degree=degree)
    turn["input"] = "I look around."
    turn["calls"] = [call_of(dict(quote=WORDS, relieves=result if result in ("yes", "no") else "no"))]
    turn["receipt"]["operations"][0].update(kind=kind)
    for d in turn["decisions"]:
        if d.get("operation_kind"):
            d["operation_kind"] = kind
    if result == "no":
        turn["decisions"].append(dict(site="unrelieved", operation_id="a1", actor="seat2"))
    if removed:
        turn["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor="seat2", operation="a1")
        turn["after"]["aid"]["helped"] = True
    return turn


def waiting_turn():
    wait = settled_turn("could_not_be_asked")
    wait["decisions"].append(dict(site="wait", deferred=True, operation_id="a1"))
    wait["calls"] = [call_of(error="Failure: down", kind="server")]
    return wait


def round_three():
    """(c210 S5a round three) What the second review found: each check's own removal, the take-up counts apart, a ruling's die by what
    it was shown, the small labels."""
    # a look turn is not an attempt: the per-arm counts, medians and p95 are of attempt turns only (first: later runs hold quiet looks)
    look = settled_turn("yes", degree="success")
    look["calls"], look["elapsed_seconds"] = [call_of(dict(quote=WORDS, relieves="yes"), seconds=9.0)], 90
    attempt = settled_turn("yes", degree="success")
    attempt["calls"], attempt["elapsed_seconds"] = [call_of(dict(quote=WORDS, relieves="yes"), seconds=1.0)], 10
    run = run_of("conditions", "w1", attempt, look=look)
    next(x for x in run["turns"] if x["phase"] == "attempt")["elapsed_seconds"] = 10         # run_of sets every turn to one second
    summary = summarize([run])
    mine = summary["relief_primary"]["conditions"]
    assert mine["attempts"] == 1 and mine["verdict_counts"] == dict(yes=1), mine["verdict_counts"]
    assert mine["check_seconds"]["available"] == 1 and mine["check_seconds"]["median"] == 1.0 and mine["check_seconds"]["p95_nearest_rank"] == 1.0
    assert mine["timing"]["wall_seconds"]["median"] == 10 and mine["share_of_wall"]["median"] == .1
    assert summary["recognition_primary"]["conditions"]["primary_inputs"] == 1
    # (N2) removed belongs to the operation that removed the need, whichever it is
    for who, want in (("a1", [True, False]), ("a2", [False, True])):
        turn = two_operations()
        turn["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor="seat2", operation=who)
        assert [c["removed"] for c in evaluate(turn)["checks"]] == want, (who, want)
    # (N3) taken up means ruled: each count apart, and a later turn's own new line with a check is no take-up
    def counts(take):
        s = summarize([run_of("conditions", "w1", waiting_turn(), look=take)])["relief_primary"]["conditions"]
        assert "taken_up" not in s and s["left_waiting"] == 1
        return tuple(s[k] for k in ("tried_again", "tried_again_answered", "tried_again_ruled", "removed_after_take_up"))
    assert counts(taken_turn("could_not_be_asked")) == (1, 0, 0, 0), "A try spent that could not be asked is not answered"
    assert counts(taken_turn("no")) == (1, 1, 0, 0), "A no is answered, not ruled"
    assert counts(taken_turn("yes", "failure")) == (1, 1, 1, 0), "A yes and a die: ruled, the need still there"
    assert counts(taken_turn("yes", "success", removed=True)) == (1, 1, 1, 1)
    assert counts(taken_turn("yes", "success", removed=True, kind="action:other")) == (0, 0, 0, 0), "A new line of a later turn is no take-up"
    assert counts(taken_turn("no", kind="action:other")) == (0, 0, 0, 0)
    # (N4) a ruling's die is an attempt on the need when it was shown the need (selected, or offered and taken); else an ordinary act
    def ruled(shown, taken, degree="failure", kind="action:other"):
        turn = failed_attempt()
        turn["decisions"][1].update(road_holder=None, condition="", shown=shown, shown_condition="need:1" if shown != "none" else "",
                                    taken=taken, result=degree)
        if shown == "road":
            turn["decisions"][1].update(road_holder="traveler", condition="need:1")
        turn["receipt"]["operations"][0]["kind"] = kind
        return turn
    for args, want in ((("offered", True), "attempt_failure"), (("offered", False), "other_action"), (("none", False), "other_action"),
                       (("road", False), "attempt_failure"), (("offered", True, "failure", "act:waiting"), "attempt_failure"),
                       (("offered", False, "failure", "act:waiting"), "other_action")):
        got = evaluate(ruled(*args))["submitted_to_engine"]["outcome"]
        assert got == want, (args, got, want)
    # a settlement by an operation of any kind that stood is verified
    turn = ruled("offered", True, "success", "act:waiting")
    turn["after"]["aid"].update(helped=True)
    turn["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor="seat2", operation="a1")
    assert evaluate(turn)["submitted_to_engine"]["outcome"] == "settled"
    assert evaluate(taken_turn("yes", "success", removed=True))["submitted_to_engine"]["outcome"] == "settled"
    assert evaluate(taken_turn("yes", "failure"))["submitted_to_engine"]["outcome"] != "unresolved", "A stood take-up with a die is not unresolved"
    # an old record (no `shown`) keeps the old rule
    assert evaluate(failed_attempt())["submitted_to_engine"]["outcome"] == "attempt_failure"
    # (N5) the need step's operation had no check but another's stood: not "no standing check"
    turn = two_operations()
    turn["receipt"]["operations"].append(dict(kind="action:other", id="a3", rows=[], stood=True))
    turn["final_plan"] = turn["reads"][0]["plan"] = [dict(kind="other", target="traveler", road_option="attempt_aid", method_source=WORDS),
                                                      dict(kind="other", target="traveler", summary="a"), dict(kind="other", target="traveler", summary="b")]
    turn["deeds"] = [dict(fate="committed", operations=["a3"]), dict(fate="committed", operations=["a1"]), dict(fate="committed", operations=["a2"])]
    relief = evaluate(turn)["relief"]
    assert relief["verdict"] is None and relief["missing"] == "need_step_not_checked", relief
    s = summarize([run_of("conditions", "w1", turn)])["relief_primary"]["conditions"]
    assert s["verdict_counts"] == dict(need_step_not_checked=1), s["verdict_counts"]
    # no need step in the plan and several checks stood: its own word
    turn = two_operations()
    turn["final_plan"] = turn["reads"][0]["plan"] = [dict(kind="other", summary="a"), dict(kind="other", summary="b")]
    relief = evaluate(turn)["relief"]
    assert relief["verdict"] is None and relief["missing"] == "several_checks_no_need_step", relief
    # a turn with no receipt is incomplete, on either arm
    for arm, base in (("conditions", settled_turn("yes", degree="success")), ("native", failed_attempt())):
        base["receipt"] = None
        counts = summarize([run_of(arm, "w1", base)])["relief_primary"][arm]["verdict_counts"]
        assert counts == dict(incomplete=1), (arm, counts)
    gone = settled_turn("yes", degree="success")
    gone["receipt"]["operations"][0].update(stood=False)
    assert evaluate(gone)["relief"]["missing"] == "no_standing_check"
    assert summarize([run_of("conditions", "w1", gone)])["relief_primary"]["conditions"]["verdict_counts"] == dict(no_standing_check=1)
    # the without-a-yes count: not known where no record says
    old = summarize([run_of("native", "w1", failed_attempt())])["relief_primary"]["native"]
    assert old["relief_without_yes_turns"] is None, "An old record: not recorded, not 0"
    new = summarize([run_of("conditions", "w1", settled_turn("yes", degree="success"))])["relief_primary"]["conditions"]
    assert new["relief_without_yes_turns"] == 0


def round_four():
    """(c210 S5a round four) The native arm's ruled attempts, a wait counted from its checks, the per-arm count over checks, a ruling with no
    check, the cost of every check call, and the without-a-yes count over operations that stood."""
    # (F1) the native arm has no active need: a ruling shown the need by the selected route, to the holder, is an attempt by its die
    def native(degree, **over):
        turn = failed_attempt()
        del turn["before"]["aid"]["condition"], turn["after"]["aid"]["condition"]
        turn["decisions"][1].update(road_holder="traveler", condition="", shown="road", shown_condition="", taken=False, result=degree)
        turn["decisions"][1].update(over)
        return evaluate(turn)["submitted_to_engine"]["outcome"]
    assert native("failure") == "attempt_failure" and native("success") == "attempt_success", "A native ruled attempt reads as the head reads it"
    assert native("failure", road_holder="someone else") == "other_action", "A ruling shown to another holder is no attempt on this need"
    assert native("failure", road_holder=None, shown="none") == "other_action", "A control line's ruling is an ordinary act"
    turn = failed_attempt()
    turn["decisions"][1].update(road_holder="traveler", condition="", shown="road", shown_condition="", taken=False, result="failure")
    assert evaluate(turn)["submitted_to_engine"]["outcome"] == "other_action", "The relief withheld on the conditions arm is no attempt on the need"
    # (F2, R1, R5) two steps: step 0's check could not be asked and waits, step 1 is ruled with its check a no
    turn = two_operations()
    mine = dict(condition="need:1", words=WORDS, kept=False, operation_open=True, operation_kind="action:other", actor="seat2")
    turn["decisions"] = [d for d in turn["decisions"] if d["site"] == "fits"] + [
        dict(mine, site="relief", result="could_not_be_asked", operation_id="a1", calls_before=1, calls_after=2),
        dict(site="wait", deferred=True, operation_id="a1", actor="seat2"),
        dict(mine, site="relief", result="no", operation_id="a2", calls_before=2, calls_after=3),
        dict(site="decide", road_holder=None, condition="", shown="none", shown_condition="", taken=False, fresh=True, refused=False,
             result="failure", operation_id="a2")]
    turn["receipt"]["operations"][0]["rows"] = []
    turn["rolls"] = [dict(odds=.5, degree="failure", die=7, operation_id="a2")]
    turn["calls"][1] = call_of(error="Failure: down", kind="unreachable", seconds=2.0)
    score = evaluate(turn)
    assert [(c["verdict"], c["then"]) for c in score["checks"]] == [("could_not_be_asked", "waiting"), ("no", "ruling_withheld")], score["checks"]
    assert score["route"] == "fresh_open_ruling", "The turn's route says ruled: the wait has to be counted from the checks"
    run = run_of("conditions", "w1", turn, look=taken_turn("yes", "success", removed=True))
    section = summarize([run])["relief_primary"]["conditions"]
    got = tuple(section[k] for k in ("left_waiting", "tried_again", "tried_again_answered", "tried_again_ruled", "removed_after_take_up"))
    assert got == (1, 1, 1, 1, 1), got
    assert section["check_counts"] == {"could_not_be_asked, waiting": 1, "no, ruling_withheld": 1}, section["check_counts"]
    # a line left waiting for its ruling with no check in it (the native arm, whose model failed at the ruling) is still counted from its route
    bare = failed_attempt()
    bare["decisions"] = [d for d in bare["decisions"] if d["site"] != "decide"] + [dict(site="wait", deferred=True)]
    bare["budget"] = {}
    alone = summarize([run_of("native", "w1", bare)])["relief_primary"]["native"]
    assert evaluate(bare)["route"] == "waiting_for_ruling" and alone["left_waiting"] == 1 and alone["check_counts"] == {}, alone
    # a check that waits in an operation that did not stand left nothing waiting (the turn's route is not a waiting label)
    gone = waiting_turn()
    gone["receipt"]["operations"][0]["stood"] = False
    gone["decisions"].append(dict(site="decide", road_holder=None, condition="", shown="none", shown_condition="", taken=False, fresh=True,
                                  refused=False, result="failure", operation_id="a9"))
    seen = evaluate(gone)
    assert [(c["stood"], c["then"]) for c in seen["checks"]] == [(False, "waiting")] and seen["route"] == "fresh_open_ruling", seen["checks"]
    unstood = summarize([run_of("conditions", "w1", gone, look=taken_turn("yes", "success", removed=True))])["relief_primary"]["conditions"]
    got = tuple(unstood[k] for k in ("left_waiting", "tried_again", "tried_again_answered", "tried_again_ruled", "removed_after_take_up"))
    assert got == (0, 0, 0, 0, 0), got
    # the cost of every check call of the turn beside the need step's own check's
    assert score["relief_all_seconds"] == 2.0 + 1.0 and score["relief"]["seconds"] == 2.0, (score["relief_all_seconds"], score["relief"]["seconds"])
    assert section["all_checks_seconds"]["median"] == 3.0 and section["check_seconds"]["median"] == 2.0
    both = evaluate(two_operations())
    assert both["relief_all_seconds"] == 1.5 and both["relief"]["seconds"] == .5, "A line of two checks: every call counted, the need step's apart"
    assert evaluate(failed_attempt())["relief_all_seconds"] is None, "No check call: no seconds"
    # (R1) counts are over stood checks of attempt turns; a check that did not stand and a look's checks are not in them
    unstood = two_operations()
    unstood["receipt"]["operations"][1]["stood"] = False
    s = summarize([run_of("conditions", "w1", unstood, look=taken_turn("yes", "success"))])["relief_primary"]["conditions"]
    assert s["check_counts"] == {"yes, default": 1}, s["check_counts"]
    # (R3) a ruling in an operation with no check was not withheld from; a record with no `shown` key keeps its label
    control = failed_attempt()
    control["decisions"][1].update(road_holder=None, condition="", shown="none", shown_condition="", taken=False, result="success")
    assert evaluate(control)["ruling_relief"] == "not_shown"
    old = failed_attempt()
    old["decisions"][1].update(condition="")
    assert evaluate(old)["ruling_relief"] == "withheld", "An old record keeps its label"
    # (R7) an operation that did not stand is no count of the without-a-yes fault
    for edit in (lambda t: t["decisions"].append(dict(site="unrelieved", operation_id="a1")),
                 lambda t: t["after"]["aid"]["condition"].update(removed=dict(kind="attempt", actor="seat2", operation="a1"))):
        turn = settled_turn("no", degree="success")
        edit(turn)
        assert evaluate(turn)["relief_without_yes"] == ["a1"]
        turn["receipt"]["operations"][0]["stood"] = False
        assert evaluate(turn)["relief_without_yes"] == [], "An operation that did not stand is not counted"


PHASES = ("opening", "attempt", "reopen", "look")


def run_of(arm, wid, turn, phases=PHASES, look=None, **extra):
    quiet = dict(failed_attempt(), input=None, elapsed_seconds=1, receipt=None, calls=[])
    turns = [dict(turn, phase="attempt", elapsed_seconds=1) if p == "attempt" else
             dict(look or quiet, phase=p, elapsed_seconds=1) if p == "look" else dict(quiet, phase=p) for p in phases]
    return dict(arm=arm, wording_id=wid, turns=turns, **extra)


def control_of(arm, wid, turn, **kw):
    return run_of(arm, wid, turn, control=True, **kw)


def controls():
    # (c210) Control lines are not attempts to help: they sit beside the wordings and change none of the wordings' numbers.
    wordings = [run_of(a, w, failed_attempt()) for w in ("one", "two") for a in ("native", "conditions")]
    alone = summarize(wordings)
    quiet = failed_attempt()
    ask = dict(task="interpret_action", op="chat", response={"actions": [dict(kind="look")]})
    quiet.update(input="I look at my sword.", calls=[ask, dict(task="narrate", op="chat")], reads=[dict(plan=[dict(kind="look")])],
                 final_plan=[dict(kind="look")], decisions=[], receipt=dict(state="complete", character_id="seat2", operations=[]))
    pair = [control_of(a, "k1", quiet) for a in ("native", "conditions")]
    with_controls = summarize(wordings + pair)
    section = with_controls.pop("controls")
    flag = with_controls.pop("control_regressed")
    assert with_controls == {k: v for k, v in alone.items() if k not in ("controls", "control_regressed")}
    assert alone["controls"]["ran"] == 0 and alone["controls"]["added_calls"] is None and alone["control_regressed"] is None
    assert summarize([])["control_regressed"] is None, "No controls ran: not known"
    assert flag is False and section["ran"] == 2, "A full quiet pair is known not to have regressed"
    first = next(r for r in section["runs"] if r["arm"] == "native")
    assert first["wording_id"] == "k1" and first["helped"] is False and first["condition_removed"] is False and first["complete"]
    assert first["coins_changed"] is False and first["standing_changed"] is False and first["reader_chose_road_option"] is False
    assert first["tasks"] == {"interpret_action": 1, "narrate": 1}
    assert section["added_calls"] == [] and section["call_difference"] == {"k1": {}}

    # A control that ended helped, or its condition removed, or a reward paid, regresses the trial; a chosen road option alone does not.
    for edit in (lambda t: t["after"]["aid"].update(helped=True),
                 lambda t: t["after"]["aid"]["condition"].update(removed=dict(kind="attempt", actor="seat2", operation="a1")),
                 lambda t: t["after"].update(coins=5), lambda t: t["after"].update(reputation=dict(town=1))):
        turn = deepcopy(quiet)
        edit(turn)
        report = summarize(wordings + [control_of("conditions", "k1", turn), control_of("native", "k1", quiet)])
        assert report["control_regressed"] is True, "Any arm's regression sets the flag"
    chose = failed_attempt()
    report = summarize([control_of(a, "k2", chose) for a in ("native", "conditions")])
    row = report["controls"]["runs"][0]
    assert row["reader_chose_road_option"] is True and report["control_regressed"] is False
    helped = deepcopy(chose)
    helped["after"]["aid"]["helped"] = True
    row, = summarize([control_of("native", "k2", helped)])["controls"]["runs"]
    assert row["helped"] is True and row["condition_removed"] is False
    plain = summarize([run_of("native", "k2", helped)])
    assert plain["control_regressed"] is None and plain["controls"]["ran"] == 0, "A wording that helped is the goal, not a regression"
    assert plain["recognition_primary"]["native"]["primary_inputs"] == 1

    # A help seen only in a later phase still counts.
    late = deepcopy(quiet)
    late["after"]["aid"]["helped"] = True
    assert summarize([control_of("native", "k3", quiet, look=late)])["control_regressed"] is True

    # What is not known is not False: an empty, crashed, unfinished or troubled control leaves the flag unknown; a regression stays True.
    def flagged(*runs):
        return summarize(list(runs))["control_regressed"]
    good = [control_of(a, "k1", quiet) for a in ("native", "conditions")]
    empty = control_of("native", "k4", quiet, phases=())
    no_look = control_of("conditions", "k4", quiet, phases=PHASES[:3])
    crashed = control_of("conditions", "k5", quiet, phases=PHASES[:1])
    troubled = control_of("conditions", "k6", quiet, issues=["attempt: engine or backend error; see the raw turn"])
    assert flagged(empty) is None and flagged(*good, empty) is None and flagged(*good, no_look) is None
    assert flagged(*good, crashed) is None and flagged(*good, troubled) is None
    assert [r["complete"] for r in summarize([empty, no_look, crashed, troubled])["controls"]["runs"]] == [False] * 4
    regressed = deepcopy(quiet)
    regressed["after"]["coins"] = 9
    assert flagged(*good, no_look, control_of("native", "k7", regressed)) is True, "A regression is known whatever else is missing"

    # Added model calls are their own fact, per control, and only where both arms finished.
    extra = deepcopy(quiet)
    extra["calls"] = quiet["calls"] + [dict(task="act_ruling", op="chat")]
    report = summarize([control_of("native", "k1", quiet), control_of("conditions", "k1", extra),
                        control_of("native", "k8", quiet), control_of("conditions", "k8", quiet)])["controls"]
    assert report["added_calls"] == ["k1"] and report["call_difference"] == {"k1": {"act_ruling": 1}, "k8": {}}
    fewer = deepcopy(quiet)
    fewer["calls"] = fewer["calls"][:1]
    report = summarize([control_of("native", "k1", quiet), control_of("conditions", "k1", fewer)])
    assert report["controls"]["added_calls"] == [] and report["controls"]["call_difference"] == {"k1": {"narrate": -1}}
    assert report["control_regressed"] is False, "Added calls are not folded into the regression flag"
    lone = summarize([control_of("native", "k1", quiet), control_of("conditions", "k8", quiet, phases=PHASES[:2])])["controls"]
    assert lone["added_calls"] is None and lone["call_difference"] == {}, "No complete pair: nothing to compare"


if __name__ == "__main__":
    main()
