"""(c175) Join an actor's accepted steps to the operations that actually ran for each one."""
import re


def accept(plan, actor_id, submission):
    entries = []
    for index, step in enumerate(plan, 1):
        key = (submission, index)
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


def done_here(ops, actor_id, rules, person, forms=(), now=None):
    """(f1162) What a character has lately done where they still are, for somebody who stood by, in the words it was typed in, the oldest first
    (reply.yaml done_here): the last few lines of which every step was done and was open to see, each with `person` there when it was (the deed's
    `before`), by the clock `now` not long ago. `forms`: what the character may call them by."""
    lines, plans = [], {}
    for op in reversed(ops):
        if op.get("actor") != actor_id:
            continue
        for e in op.get("deed_plan") or ():
            plans.setdefault(e["submission"], {})[e["occurrence"]] = e
        r, kind = op.get("deed") or {}, op.get("kind", "").removeprefix("action:")
        if kind in rules["ends"]:
            break
        if r.get("role") != "resolve":
            continue
        if not lines or lines[-1]["n"] != r["submission"]:
            if len(lines) == rules["inputs"]:
                break
            lines.append({"n": r["submission"], "text": " ".join(op.get("text", "").split()), "steps": []})
        lines[-1]["steps"].append((kind, r))
    who = "|".join(map(re.escape, sorted({f.lower() for f in forms if f}, key=len, reverse=True))) or "(?!)"
    unseen = re.compile(rf"\b(?:{'|'.join(rules['unseen']).replace('{them}', who)})\b")
    open_to = lambda x: (len(x["text"]) <= rules["chars"] and not unseen.search(x["text"].lower().replace("\u2019", "'"))
                         and len({r["occurrence"] for _, r in x["steps"]}) == len(plans.get(x["n"]) or {0: 0})
                         and not any(set(e["intent"].get("checks") or ()) & set(rules["hidden_checks"]) for e in (plans.get(x["n"]) or {}).values())
                         and all(k in rules["kinds"] and r["fate"] == "committed" and r.get("effect") != "unsettled" and person in (r.get("before") or ())
                                 and (now is None or now - r.get("minute", now) <= rules["minutes"]) for k, r in x["steps"]))
    return list(dict.fromkeys([x["text"] for x in lines if open_to(x)][:rules["last"]]))[::-1]


def just_done(ops, actor_id, rules, person, forms=(), now=None) -> str:
    """(f1185) The last of those lines (done_here), when the character has said nothing, shown nothing and gone nowhere since: what is said next is most likely about it."""
    since = []
    for op in reversed(ops):
        if op.get("actor") == actor_id and (op.get("deed") or {}).get("role") == "resolve" and op.get("kind", "").removeprefix("action:") not in rules["kinds"]:
            break
        since.append(op)
    return (done_here(since[::-1], actor_id, rules, person, forms, now) or [""])[-1]


def problems(rules) -> list[str]:
    """(f1162) What is wrong with reply.yaml done_here."""
    from engine import actions
    D, bad = rules if isinstance(rules, dict) else {}, []
    words = lambda k: isinstance(D.get(k), list) and D[k] and all(isinstance(w, str) and w for w in D[k])
    bad += [f"reply.yaml done_here.{k}: a number above 0" for k in ("last", "inputs", "chars", "minutes") if not isinstance(D.get(k), int) or D[k] < 1]
    bad += [f"reply.yaml done_here.{k}: needs its words" for k in ("kinds", "ends", "unseen", "hidden_checks") if not words(k)]
    bad += [f"reply.yaml done_here.kinds: {k} is no kind of action" for k in D.get("kinds") or () if k not in actions.KINDS]
    bad += [f"reply.yaml done_here.{k}: its words, with a place for {{lines}}" for k in ("told", "voiced") if "{lines}" not in str(D.get(k))]
    bad += [f"reply.yaml done_here.{k}: its words, with a place for {{line}}" for k in ("just_told", "just_voiced") if "{line}" not in str(D.get(k))]
    return bad
