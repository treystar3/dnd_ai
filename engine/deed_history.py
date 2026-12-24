"""(c175) Join an actor's accepted steps to the operations that actually ran for each one."""


def accept(plan, actor_id, submission):
    entries = []
    for index, step in enumerate(plan, 1):
        part = getattr(step, "_compound", None)
        occurrence = part.occurrence if part else index
        key = (getattr(step, "_resumed_submission", submission), occurrence)
        step._deed_key = key
        intent = step.model_dump(mode="json", exclude_defaults=True)
        intent["kind"] = step.kind
        source = getattr(step, "_source_clause", "")
        entries.append(dict(actor=actor_id, submission=key[0], occurrence=key[1], kind=step.kind, intent=intent,
                            **({"source": source} if source else {})))
    return entries


def receipt(op):
    refused = next((r for r in op.rows if r.get("kind") == "refused"), None)
    if op.state == "rolled_back":
        fate, reason = "rolled_back", op.failure
    elif refused:
        fate, reason = "refused", refused.get("why") or refused.get("say", "")
    elif op.undone:
        fate, reason = "unperformed", op.undone
    else:
        fate, reason = "committed", ""
    return {**op.deed, "operation_kind": op.kind, "fate": fate, **({"reason": reason} if reason else {}),
            **({"effect": op.deed_effect} if op.deed_effect else {})}


def outcomes(plan, records, *, finished):
    result = []
    for entry in plan:
        receipts = [(op_id, r) for op_id, r in records if r["submission"] == entry["submission"]
                    and r["occurrence"] == entry["occurrence"] and r["actor"] == entry["actor"]]
        fate, reason = ("not_started" if finished else "unconfirmed"), ""
        actual = {}
        if receipts:
            last = receipts[-1][1]
            fate, reason = last["fate"], last.get("reason", "")
            if last["role"] == "resolve":
                kind = last["operation_kind"].removeprefix("action:")
                actual["resolved_kind"] = kind
                if effect := last.get("effect"):
                    actual["effect"] = effect
                if effect == "clarification" and fate in {"unperformed", "committed"}:
                    fate = "awaiting_choice"
                elif fate == "committed":
                    if effect == "unsettled":
                        fate = "unperformed"
                    elif kind != entry["kind"] or (entry["kind"] == "buy" and effect in {"quote", "offer", "lodging_inquiry"}):
                        fate = "resolved_differently"
            prepared = any(r["role"] == "prepare" and r["fate"] == "committed" for _, r in receipts)
            if prepared and (last["role"] != "resolve" or fate != "committed"):
                fate = "partial"
        result.append({**entry, **actual, "fate": fate, "operations": [op_id for op_id, _ in receipts],
                       **({"reason": reason} if reason else {})})
    return result


def recent(ops, actor_id, submission):
    """An interrupted input has only its confirmed prefix. A resumed occurrence extends its earlier receipts."""
    plans, summaries, pending = {}, {}, {}
    for op in ops:
        if op.get("actor") != actor_id:
            continue
        for entry in op.get("deed_plan", []):
            if entry["submission"] == submission:
                plans[entry["occurrence"]] = entry
        r = op.get("deed")
        if r and r["submission"] == submission:
            pending.setdefault(r["occurrence"], []).append((op["id"], r))
        for row in op.get("deed_outcomes", []):
            if row["submission"] == submission:
                number = row["occurrence"]
                previous = summaries.get(number, {}).get("operations", [])
                summaries[number] = {**row, "operations": list(dict.fromkeys([*previous, *row["operations"]]))}
                pending.pop(number, None)
    result = []
    for number in sorted(plans.keys() | summaries.keys()):
        previous = summaries.get(number)
        if previous and not pending.get(number):
            result.append(previous)
        else:
            fresh = outcomes([plans[number]], pending.get(number, []), finished=False)[0]
            if previous:
                fresh["operations"] = [*previous["operations"], *fresh["operations"]]
            result.append(fresh)
    return result
