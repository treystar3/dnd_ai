"""Offline evidence checks for the road-rescue live report (c210). A run is scored bound by the binder's rule (a run of the line's
words, fix 1); the verbatim rates R1 reported are kept beside it."""
from copy import deepcopy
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
    controls()
    print("Road rescue evidence and timing checks passed.")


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
