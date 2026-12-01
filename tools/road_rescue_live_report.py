"""Recognition, committed outcomes and turn cost for the paired road-rescue wordings, and what the control lines left behind."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
import math
from statistics import median

from tools import card_profile


def reading(steps, words, holder):
    if not isinstance(steps, list) or any(not isinstance(s, dict) for s in steps):
        return {"chose_aid_option": None, "selected_aid": None, "copied_method": None, "selected_and_copied": None,
                "quoted_method": None}
    from scenes.road_reading import quoted
    options = [s for s in steps if s.get("road_option") == "attempt_aid"]
    aid = [s for s in options if s.get("target") == holder and holder and s.get("kind") == "other"]
    return {"chose_aid_option": bool(options), "selected_aid": bool(aid),
            "copied_method": any(s.get("method_source") == words for s in steps),
            "selected_and_copied": any(s.get("method_source") == words for s in aid),
            # (c210) Beside R1's frozen verbatim measure: the selected aid's method as the binder reads it, a run of the line's words.
            "quoted_method": any(isinstance(s.get("method_source"), str) and quoted(s["method_source"], words) for s in aid),
            "aid_method_classifications": [s.get("road_method") or "omitted" for s in aid]}


def as_dict(raw):
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return None
    return raw if isinstance(raw, dict) else None


def evaluate(turn):
    before, after = turn["before"], turn["after"]
    aid = before.get("aid") or {}
    condition = aid.get("condition") or {}
    active_id = None if condition.get("removed") else condition.get("id")
    decisions = turn.get("decisions", [])
    reads = turn.get("reads", [])
    surviving_reads = [r for r in reads if r.get("selected", True)]
    audit = next((r.get("audit") for r in reversed(turn.get("routes", [])) if "final" in r), turn.get("audit"))
    if audit == "failed":
        selected = {}
    elif len(surviving_reads) == 1 or (surviving_reads and audit in ("skipped", "unchanged", "repeated", "answered")):
        selected = surviving_reads[0]
    elif surviving_reads and audit == "changed":
        selected = surviving_reads[-1]
    else:
        selected = {}
    selected_steps = None if selected.get("failed") else selected.get("plan")
    reader_calls = [c for c in turn["calls"] if c.get("task") == "interpret_action" and c.get("op") == "chat"]
    if not any("response" in c for c in reader_calls):
        selected_steps = None
    speech = reading(selected_steps, turn["input"], aid.get("who"))
    final = reading(turn.get("final_plan"), turn["input"], aid.get("who"))
    rulings = []
    for c in turn["calls"]:
        if c.get("task") != "act_ruling":
            continue
        proposal = as_dict(c.get("response"))
        removal = proposal.get("remove_condition") if proposal else None
        offered = bool(active_id and any("Reachable condition: " + active_id + " (" in m["content"]
                                         for m in c.get("messages", []) if m.get("role") == "user"))
        rulings.append({"error": c.get("error"), "active_id_offered": offered,
                        "parsed_object": proposal is not None, "removal": removal,
                        "exact_active_id": bool(active_id and removal == active_id)})
    receipt = turn.get("receipt") or {}
    actor, holder = before.get("actor"), aid.get("who")
    owned = bool(actor and after.get("actor") == actor and receipt.get("character_id") == actor)
    actions = [op for op in receipt.get("operations", []) if op["kind"].startswith("action:")]
    rows = [row for op in actions for row in op.get("rows", [])]
    committed_ids = {op["id"] for op in actions if op.get("stood")}
    default_checks = [(op["id"], row) for op in actions if op.get("stood") for row in op.get("rows", [])
                      if active_id and row.get("activity") == "need_check" and row.get("condition") == active_id
                      and row.get("holder") == holder and row.get("of") == actor]
    defaults = [row for _, row in default_checks]
    fits = [d for d in decisions if d["site"] == "fits"]
    fit = [d.get("result") for d in fits]
    decided = [d for d in decisions if d["site"] == "decide"]
    semantic = [{key: d.get(key) for key in ("fresh", "road_holder", "condition", "proposal", "result", "refused", "validator")}
                for d in decided]
    final_aid = after.get("aid") or {}
    final_condition = final_aid.get("condition") or {}
    cause = final_condition.get("removed") or {}
    new_credit = bool(final_aid.get("helped") and not aid.get("helped"))
    physical = bool(new_credit and owned and holder and final_aid.get("who") == holder and active_id
                    and final_condition.get("holder") == holder and final_condition.get("id") == active_id
                    and final_condition.get("incarnation") == before.get("place") and final_condition.get("incarnation")
                    and cause.get("kind") == "attempt" and cause.get("actor") == actor and cause.get("operation") in committed_ids)
    settlement_ops = {cause["operation"]} if physical else set()
    if not active_id and owned and new_credit and final_aid.get("who") == holder:
        settlement_ops = {d["operation_id"] for d in decisions if d["site"] == "settle" and d.get("actor") == actor
                          and d.get("holder") == holder and d.get("operation_id") in committed_ids}
    stood = any(op.get("stood") for op in actions)
    refused = [r.get("why") or r.get("say") or "" for r in rows if r.get("kind") == "refused"]
    checks = [(op_id, row["degree"]) for op_id, row in default_checks]
    checks += [(d["operation_id"], d["result"]) for d in decided if d.get("result") and d.get("road_holder") == holder
               and holder and d.get("operation_id") in committed_ids and d.get("condition", "") == (active_id or "")]
    if turn.get("crash") or receipt.get("state") != "complete":
        outcome = "incomplete"
    elif not owned or (new_credit and not settlement_ops):
        outcome = "unverified_receipt_or_credit"
    elif new_credit:
        outcome = "settled"
    elif refused and not stood:
        outcome = "refused"
    elif stood and checks:
        outcome = "attempt_" + checks[-1][1]
    elif any(d["site"] == "wait" for d in decisions):
        outcome = "waiting_for_ruling"
    elif stood:
        outcome = "other_action"
    else:
        outcome = "unresolved"
    if defaults:
        route = "default_overcome"
    elif any(d.get("fresh") is True for d in decided):
        route = "fresh_open_ruling"
    elif any(d.get("fresh") is False for d in decided):
        route = "cached_open_ruling"
    elif rulings:
        route = "ruling_requested_without_decision"
    elif settlement_ops and not active_id:
        route = "native_settlement"
    elif False in fit:
        route = "binding_refused"
    else:
        route = "no_ruling_observed"
    # (c210) Bound means what the game's binder accepts: a run of the line's words, no longer only the whole line.
    bound_ops = [d.get("operation_id") for d in fits if d.get("result")
                 and reading([d["step"]], turn["input"], aid.get("who"))["quoted_method"]]
    bound = bool(speech["quoted_method"] and final["quoted_method"] and bound_ops)
    outcome_ops = settlement_ops if outcome == "settled" else {op_id for op_id, degree in checks if outcome == "attempt_" + degree}
    gateway = [g for g in turn.get("gateway_attempts", []) if g.get("task") == "act_ruling"]
    reader_drafts = []
    for call in reader_calls:
        raw = call.get("response")
        draft = reading((as_dict(raw) or {}).get("actions"), turn["input"], holder)
        if draft["selected_aid"] is None:
            draft["unusable_response"] = raw
        reader_drafts.append(draft)
    return {"reader": speech, "reader_calls": len(reader_calls),
            "reader_raw_drafts": reader_drafts,
            "interpreter_candidates": [reading(r.get("plan"), turn["input"], aid.get("who"))
                                                          for r in reads if not r.get("failed")],
            "audit": audit, "dispatch_plan": final, "binding_checks": fit, "route": route,
            "repeat_or_copied_second_read": any(r.get("corroboration") for r in reads),
            "recognized_and_bound": bound,
            "recognized_and_committed": bound and bool(outcome_ops.intersection(bound_ops)),
            "had_active_need": bool(active_id), "raw_ruling_attempts": rulings, "rulings_at_engine": semantic,
            "gateway_ruling_verdicts": [{"attempt": g["attempt"], "error": g.get("error")} for g in gateway],
            "validator_refusal_observed": any(d.get("refused") is True for d in decided),
            "validator_dropped_parts": [d["validator"]["dropped"] for d in decided if (d.get("validator") or {}).get("dropped")],
            "binding_refusal_observed": False in fit, "refusal_receipts": refused, "committed_default_checks": defaults,
            "submitted_to_engine": {"completed_receipt": receipt.get("state") == "complete", "outcome": outcome,
                                    "settled": new_credit, "physical_release": physical,
                                    "game_minutes": after["minute"] - before["minute"]}}


@lru_cache(maxsize=4)
def scale_factors(card):
    cards = card_profile.cards()
    if card not in cards:
        return None
    src, dst = cards[card], cards["RTX 3060 12GB"]
    return src["tflops"] / dst["tflops"], src["bandwidth_gbs"] / dst["bandwidth_gbs"]


def cost(turn, measured_on, live):
    calls = turn["calls"]
    wall = turn["elapsed_seconds"]
    factors = scale_factors(measured_on) if live else None
    estimate = wall if factors else None
    reason = None if factors else ("unknown_source_card" if live else "no_live_timings")
    intervals = sorted((c["started"], c["ended"]) for c in calls if c.get("started") is not None and c.get("ended") is not None)
    if factors and len(calls) > 1 and len(intervals) != len(calls):
        estimate, reason = None, "missing_call_intervals"
    elif factors and any(later[0] < earlier[1] for earlier, later in zip(intervals, intervals[1:])):
        estimate, reason = None, "overlapping_calls"
    if estimate is not None:
        for c in calls:
            if c.get("error"):
                estimate, reason = None, "failed_backend_call"
                break
            if c.get("op") == "embed":
                continue
            u = card_profile.usage_of(c)
            if not all(isinstance(u.get(k), (int, float)) for k in ("read_ms", "write_ms")) or not (u["read_ms"] or u["write_ms"]):
                estimate, reason = None, "missing_model_timings"
                break
            estimate += card_profile.scaled(c, *factors)["seconds"] - c["seconds"]
    return {"calls": len(calls), "calls_by_task": dict(Counter(c.get("task") or c["op"] for c in calls)),
            "chat_prompt_characters": sum(len(m["content"]) for c in calls if c["op"] == "chat" for m in c.get("messages", [])),
            "narrations_given_release": sum(c.get("task") == "narrate" and any(
                any(line.startswith("OUTCOME OF THIS ATTEMPT:") and "The attempt relieved the need." in line
                    for line in m["content"].splitlines()) for m in c.get("messages", []) if m.get("role") == "user")
                for c in calls),
            "wall_seconds": wall, "estimate_3060_seconds": None if estimate is None else round(estimate, 3),
            "estimate_unavailable_reason": reason,
            "embedding_calls_at_measured_cost": sum(c.get("op") == "embed" for c in calls)}


def distribution(values):
    xs = sorted(x for x in values if x is not None)
    return {"available": len(xs), "of": len(values), "median": median(xs) if xs else None,
            "p95_nearest_rank": xs[math.ceil(.95 * len(xs)) - 1] if xs else None}


def compare(native, conditions):
    left = native["recognition"]["submitted_to_engine"]
    right = conditions["recognition"]["submitted_to_engine"]
    same = (native["input"] == conditions["input"] and left["outcome"] == right["outcome"]
            and left["outcome"] in {"settled", "refused", "attempt_partial", "attempt_failure"})
    tasks = set(native["calls_by_task"]) | set(conditions["calls_by_task"])
    difference = {t: conditions["calls_by_task"].get(t, 0) - native["calls_by_task"].get(t, 0) for t in sorted(tasks)}
    # (c210) A companion reacting to a different settlement is an inherited cost; matched settlements retain every call.
    reaction = {}
    outcome_narration = 0
    if left["outcome"] == "settled" and right["outcome"] not in {"settled", "incomplete", "unverified_receipt_or_credit"}:
        sign = -1
    elif right["outcome"] == "settled" and left["outcome"] not in {"settled", "incomplete", "unverified_receipt_or_credit"}:
        sign = 1
    else:
        sign = 0
    if sign:
        reaction = {t: difference[t] for t in ("persona_details", "hire_chat", "dialogue_frame")
                    if difference.get(t, 0) * sign > 0}
        if (right if sign == 1 else left)["physical_release"]:
            narration_delta = conditions["narrations_given_release"] - native["narrations_given_release"]
            outcome_narration = sign * min(max(0, sign * difference.get("narrate", 0)), max(0, sign * narration_delta))
    return {"wording_id": native["wording_id"], "matched": same, "native_outcome": left["outcome"],
            "conditions_outcome": right["outcome"], "call_difference_conditions_minus_native": sum(difference.values()),
            "per_task_difference": {k: v for k, v in difference.items() if v},
            "companion_call_difference_on_different_settlements": reaction, "release_narration_difference_on_different_settlements": outcome_narration}


def control_row(run):
    """One control in one arm: what its turns left of the aid, the purse and standing, read by the same facts evaluate() uses."""
    turns = run["turns"]
    attempts = [t for t in turns if t["phase"] in ("attempt", "retry")]
    checked = [evaluate(t) for t in attempts]
    ends = [t["after"] for t in turns]
    first = turns[0]["before"] if turns else {}
    aids = [e.get("aid") or {} for e in ends]
    chose = [c["reader"]["chose_aid_option"] for c in checked]
    return {"wording_id": run["wording_id"], "arm": run["arm"],
            "helped": any(a.get("helped") for a in aids) or any(c["submitted_to_engine"]["settled"] for c in checked),
            "condition_removed": any((a.get("condition") or {}).get("removed") for a in aids),
            "coins_changed": any(e.get("coins") != first.get("coins") for e in ends),
            "standing_changed": any(e.get("reputation") != first.get("reputation") for e in ends),
            "reader_chose_road_option": None if all(c is None for c in chose) else any(c is True for c in chose),
            "complete": {t["phase"] for t in turns} >= {"opening", "attempt", "reopen", "look"} and not run.get("issues"),
            "tasks": dict(Counter(c.get("task") or c["op"] for t in turns for c in t["calls"])),
            "outcomes": [c["submitted_to_engine"]["outcome"] for c in checked]}


def controls_section(runs):
    rows = [control_row(r) for r in runs]
    # (c210) True when a control helped, removed the need or paid out; False only when every control present finished cleanly; else unknown.
    broke = any(r["helped"] or r["condition_removed"] or r["coins_changed"] or r["standing_changed"] for r in rows)
    regressed = True if broke else (False if rows and all(r["complete"] for r in rows) else None)
    by = defaultdict(dict)
    for r in rows:
        by[r["wording_id"]][r["arm"]] = r
    difference = {}
    for wid, arms in by.items():
        if set(arms) == {"native", "conditions"} and all(r["complete"] for r in arms.values()):
            native, conditions = arms["native"]["tasks"], arms["conditions"]["tasks"]
            diff = {t: conditions.get(t, 0) - native.get(t, 0) for t in sorted(set(native) | set(conditions))}
            difference[wid] = {t: n for t, n in diff.items() if n}
    added = [wid for wid, diff in difference.items() if any(n > 0 for n in diff.values())] if difference else None
    return dict(ran=len(rows), runs=rows, call_difference=difference, added_calls=added), regressed


def summarize(runs, measured_on=None, *, source="unverified"):
    """Retain every trial phase. Matched timing pairs require identical wording, attempt index and outcome class."""
    # (c210) Control lines are reported on their own and join none of the numbers below.
    controls, regressed = controls_section([r for r in runs if r.get("control")])
    runs = [r for r in runs if not r.get("control")]
    rows, lookup = [], {}
    for run in runs:
        arm, wid = run["arm"], run["wording_id"]
        indices = Counter()
        for turn in run["turns"]:
            phase = turn["phase"]
            index = indices[phase]
            indices[phase] += 1
            row = {"arm": arm, "wording_id": wid, "phase": phase, "index": index, "input": turn.get("input"),
                   **cost(turn, measured_on, source == "live")}
            if phase in ("attempt", "retry"):
                row["recognition"] = evaluate(turn)
            key = wid, phase, index, arm
            if key in lookup:
                raise ValueError(f"Duplicate measured phase {key}")
            lookup[key] = row
            rows.append(row)
    pairs = []
    retry_pairs = []
    grouped = defaultdict(list)
    for row in rows:
        primary = row["phase"] == "attempt" and row["index"] == 0
        if row["phase"] == "retry" and row["arm"] == "native":
            other = lookup.get((row["wording_id"], "retry", row["index"], "conditions"))
            if other:
                retry_pairs.append(compare(row, other))
        if not primary:
            continue
        rec = row["recognition"]
        grouped[row["arm"]].append(rec)
        other = lookup.get((row["wording_id"], "attempt", 0, "conditions"))
        if row["arm"] != "native" or not other:
            continue
        pairs.append(compare(row, other))
    matched = {p["wording_id"] for p in pairs if p["matched"]}
    timing, recognition = {}, {}
    calls_by_phase = {}
    for arm in ("native", "conditions"):
        primary = [r for r in rows if r["arm"] == arm and r["phase"] == "attempt" and r["index"] == 0]
        timing[arm] = {}
        for name, subset in (("all_primary", primary), ("matched_primary", [r for r in primary if r["wording_id"] in matched])):
            timing[arm][name] = {k: distribution([r[k] for r in subset]) for k in ("wall_seconds", "estimate_3060_seconds")}
        per_phase = {}
        for r in rows:
            if r["arm"] == arm:
                per_phase[r["phase"]] = per_phase.get(r["phase"], 0) + r["calls"]
        calls_by_phase[arm] = per_phase
        rates = grouped[arm]
        recognition[arm] = {"primary_inputs": len(rates),
                            "reader_made_no_call": sum(r["reader_calls"] == 0 for r in rates),
                            "repeat_or_copied_second_read": sum(r["repeat_or_copied_second_read"] for r in rates),
                            "reader_selected_aid": sum(r["reader"]["selected_aid"] is True for r in rates),
                            "reader_copied_method": sum(r["reader"]["copied_method"] is True for r in rates),
                            "reader_quoted_method": sum(r["reader"]["quoted_method"] is True for r in rates),
                            "reader_evidence_missing": sum(r["reader"]["selected_aid"] is None for r in rates),
                            "selected_copied_and_bound": sum(r["recognized_and_bound"] for r in rates),
                            "selected_copied_and_committed": sum(r["recognized_and_committed"] for r in rates),
                            "route_counts": dict(Counter(r["route"] for r in rates)),
                            "fresh_ruling_offered_active_id": sum(any(p["active_id_offered"] for p in r["raw_ruling_attempts"]) for r in rates),
                            "proposed_exact_offered_id": sum(any(p["active_id_offered"] and p["exact_active_id"]
                                                                 for p in r["raw_ruling_attempts"]) for r in rates),
                            "engine_validator_refused": sum(r["validator_refusal_observed"] for r in rates),
                            "gateway_rejected_a_ruling_draft": sum(any(g["error"] for g in r["gateway_ruling_verdicts"]) for r in rates),
                            "binding_refused": sum(r["binding_refusal_observed"] for r in rates)}
    ratios = {}
    for metric in ("wall_seconds", "estimate_3060_seconds"):
        native = timing["native"]["matched_primary"][metric]
        conditions = timing["conditions"]["matched_primary"][metric]
        both_complete = native["available"] == conditions["available"] == len(matched)
        ratios[metric] = conditions["median"] / native["median"] if native["median"] and both_complete else None
    # (c210) Which binder rule scored "bound": "quoted" (a run of the line's words); R1 was scored verbatim.
    return {"source": source, "measured_on": measured_on, "bound_rule": "quoted", "recognition_primary": recognition,
            "timing_primary": timing, "matched_conditions_over_native_median": ratios,
            "cost_assumption": "3060 estimates require measured sequential chat timings and a model fitting in 12 GB. "
                               "Compute scales prompt reads, bandwidth scales decoding. Embeddings and other overhead keep their measured time.",
            "raw_calls_by_phase": calls_by_phase, "pairs_primary": pairs, "pairs_retry": retry_pairs, "phases": rows,
            "controls": controls, "control_regressed": regressed}
