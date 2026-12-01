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
    print("Road rescue evidence and timing checks passed.")


if __name__ == "__main__":
    main()
