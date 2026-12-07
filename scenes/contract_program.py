"""Freeze recognized acts and execute the exact selected branch, one native transaction per occurrence."""
from __future__ import annotations

from uuid import uuid4

from engine import actor, operation
from engine.action_contracts import BoundGoal
from engine.contract_limits import LIMITS
from scenes import contract_dialogue, offer_controls
from storage import action_programs
from storage.action_programs import digest
from ui import console


def saved(question):
    return (question or {}).get("data", {}).get("action_program")


def selected(ws, text, previous):
    from scenes.contract_turn import Decision
    payload = saved(previous)
    if not payload:
        return None
    words = offer_controls._words(text)
    if words in {"yes", "no"}:
        return Decision("repeat" if words == "yes" else "decline", text, previous)
    if not offer_controls.PICK.fullmatch(words):
        return None
    if (not isinstance(payload, dict) or payload.get("version") != 1 or payload.get("actor") != ws.acting
            or not isinstance(payload.get("plan"), str) or not isinstance(payload.get("source"), str)
            or type(payload.get("expires")) is not int or ws.minutes >= payload["expires"]
            or type(payload.get("cursor")) is not int or payload["cursor"] < 0
            or not isinstance(payload.get("options"), list) or not 1 <= len(payload["options"]) <= LIMITS["choices"]
            or not all(isinstance(o, dict) and isinstance(o.get("selection"), str) for o in payload["options"])):
        return Decision("stale", text, previous)
    picks = [option for option in payload["options"] if offer_controls._words(option["selection"]) == words]
    if len(picks) != 1:
        return Decision("unavailable", text, previous)
    option, = picks
    steps = option.get("steps")
    if (not isinstance(steps, list) or not payload["cursor"] < len(steps) <= LIMITS["occurrences"]
            or option.get("digest") != digest([payload["actor"], payload["plan"], payload["source"], steps, payload["cursor"]])):
        return Decision("stale", text, previous)
    return Decision("program_run", payload["source"], previous, selection=option["selection"],
                    program=dict(plan=payload["plan"], source=payload["source"], cursor=payload["cursor"], steps=option["steps"]))


def _candidates(ws, occurrence, budget, discovery, rulings, pending_rulings):
    from scenes import contract_turn
    method = occurrence["method"]
    if (occurrence.get("actor") != ws.acting or occurrence.get("problem")
            or occurrence.get("scope") not in {"now", "attempt", "conditional"}):
        return [], occurrence.get("problem") or "unsupported_scope"
    if occurrence.get("ruling_eligible") and method == "Unknown":
        from scenes import contract_ruling
        key = digest(occurrence)
        if key not in rulings:
            if rulings:
                return [], "ruling_budget"
            rulings[key] = contract_ruling.candidates(ws, occurrence, remember=pending_rulings)
        status, choices = rulings[key]
        return [(terms, terms["label"]) for terms in choices], status
    if occurrence.get("goal"):
        goal = BoundGoal.restore(occurrence["goal"])
        if (method != goal.method or goal.actor != ws.acting or goal.source not in occurrence["source"]
                or occurrence.get("audience") != "ordinary"):
            return [], "unsupported_scope"
        if method == "Wager":
            terms = None if occurrence.get("target_kind") == "seat" else ws.wager_terms(goal)
        elif occurrence.get("target_kind") == "seat":
            from scenes import seat_speech
            terms = seat_speech.terms(ws, goal)
        else:
            terms = contract_turn.speech_terms(ws, goal)
        if not terms:
            return [], "unavailable"
        return [(terms, contract_turn.offer_label(goal, terms))], "ready"
    if method in {"", "Place", "MoveClosure", "Inspect", "Take"}:
        from scenes import contract_physical
        outcome = contract_physical.compile_result(ws, ws.acting, occurrence, budget=budget, discovery=discovery)
        if outcome["status"] not in {"ready", "choice"}:
            return [], outcome["status"]
        return [(terms, terms["label"]) for terms in outcome["terms"]], outcome["status"]
    return [], "unresolved"


def prepare(ws, source, readings, previous, *, discovery=True):
    from engine.action_planner import SearchBudget
    from scenes.contract_turn import Decision
    budget = SearchBudget(LIMITS["bindings"])
    rulings = {}
    pending_rulings = []
    options = []
    seen = set()
    def hold(reason):
        return Decision("hold", source, previous, proposed=tuple(readings.proposed), reason=reason)
    for meaning in readings.plans:
        if not 0 < len(meaning) <= LIMITS["occurrences"]:
            return hold("occurrence_limit")
        variants = [[]]
        for occurrence in meaning:
            choices, status = _candidates(ws, occurrence, budget, discovery, rulings, pending_rulings)
            if status == "incomplete":
                return hold("incomplete_search")
            branches = [dict(occurrence=occurrence, terms=terms, label=label,
                             reads=action_programs.entity_stamps(ws.store, terms)) for terms, label in choices]
            if not branches:
                branches = [dict(occurrence=occurrence, terms=None, label=occurrence["source"], blocked=status)]
            if len(variants) * len(branches) > LIMITS["choices"]:
                return hold("material_choice_limit")
            variants = [prefix + [branch] for prefix in variants for branch in branches]
        for variant in variants:
            if len(variant) > 1 and any(s["occurrence"]["grouping"] == "atomic" for s in variant):
                for step in variant:
                    step["blocked"] = "atomic"
            if any(s.get("blocked") and s["occurrence"]["grouping"] != "independent" for s in variant):
                for step in variant:
                    if step["occurrence"]["grouping"] != "independent":
                        step.setdefault("blocked", "group_held")
            signature = digest([({key: value for key, value in s["occurrence"].items()
                                  if key not in {"ranges", "effect_basis"}}, s["terms"], s.get("blocked"))
                                for s in variant])
            if signature not in seen:
                seen.add(signature)
                options.append(variant)
            if len(options) > LIMITS["choices"]:
                return hold("material_choice_limit")
    plan = actor.actor_of(ws).input_request or uuid4().hex
    return Decision("program_offer", source, previous, proposed=tuple(readings.proposed), ruling_cache=tuple(pending_rulings),
                    program=dict(plan=plan, source=source, options=options))


def _step_label(step):
    occ = step["occurrence"]
    if step.get("blocked"):
        return "Unresolved · " + occ["source"]
    label = step["label"]
    if occ.get("guard"):
        condition = " ".join(p["text"] for p in occ["ranges"] if p["role"].startswith("guard"))
        label += " · " + condition
    if occ.get("grouping") == "independent":
        label += " · independently"
    if occ.get("needs") is not None:
        label += f" · requires completion of act {occ['needs'] + 1}"
    return label


def _publish(ws, op, plan, source, options, cursor=0, *, resume=False):
    revision = ws.store.revision() + 1
    rows, lines = [], []
    displayed = set()
    for steps in options:
        available = any(not s.get("blocked") for s in steps[cursor:])
        numbered = len(steps) > 1
        label = " → ".join((f"({s['occurrence']['id'] + 1}) " if numbered else "") + _step_label(s)
                           for s in steps[cursor:])
        if not available and not resume:
            lines.append(label)
            continue
        if label in displayed:
            op.declaration_note = "What do you want to do now, and to which person or object?"
            console.note(op.declaration_note)
            return False
        displayed.add(label)
        pick = f"Choose {len(rows) + 1} from list {revision}"
        rows.append(dict(selection=pick, steps=steps, digest=digest([ws.acting, plan, source, steps, cursor])))
        lines.append(f"{pick} · {label}")
    if not rows:
        op.declaration_note = "\n".join(lines) or "What do you want to do now, and to which person or object?"
        console.note(op.declaration_note)
        return False
    prompt = ("Continue · " if resume else "") + "\n".join(lines) + "\nType the choice shown, or 'No' to decline."
    payload = dict(version=1, actor=ws.acting, plan=plan, source=source, cursor=cursor, options=rows,
                   submission=(op.deed or {}).get("submission", op.steps),
                   expires=ws.minutes + operation.RETENTION["contract_offer_minutes"])
    ws.ask_next("clarify", prompt, show=not resume, data={"action_program": payload})
    if not resume:
        op.declaration_note = prompt
    return True


def _guard(ws, occurrence, prior):
    guard = occurrence.get("guard") or {}
    def completed(entry):
        return entry["status"] == "committed" and entry.get("evidence", {}).get("source_status") != "unresolved"
    if occurrence.get("needs") is not None and not any(r["ordinal"] == occurrence["needs"] and
            completed(r) for r in prior):
        return False
    if occurrence["grouping"] != "independent" and any(not completed(r) and
            r["occurrence"]["grouping"] != "independent" for r in prior):
        return False
    if not guard:
        return occurrence["scope"] != "conditional"
    wanted = next((entry for entry in prior if entry["ordinal"] == guard["previous"]), None)
    if (not wanted or wanted["status"] != "committed" or guard.get("kind") != "Observed"
            or guard.get("actor") != ws.acting):
        return False
    fields = ("item", "site", "relation")
    incarnations = occurrence.get("incarnations", {})
    for fact in wanted["evidence"].get("facts", []):
        if (fact.get("kind") != "Observed" or fact.get("viewer") != ws.acting or
                fact.get("occurrence") != str(wanted["ordinal"])):
            continue
        if any(not guard.get(k) or fact.get(k) != guard[k] for k in fields):
            continue
        if any(fact.get(k + "_incarnation") != guard.get(k + "_incarnation", incarnations.get(k))
               for k in ("item", "site")):
            continue
        from scenes import contract_physical
        return contract_physical.observation_current(ws, ws.acting, fact)
    return False


def _current_terms(ws, step, prior):
    terms = step["terms"]
    reads = step.get("reads") or {}
    if not reads:
        return terms
    expected = dict(reads)
    for record in prior:
        for ref, (before, after) in record.get("entity_changes", {}).items():
            if ref in expected:
                if expected[ref] != before:
                    return None
                expected[ref] = after
    current = action_programs.entity_stamps(ws.store, terms)
    if current != expected:
        return None
    if expected == reads:
        return terms
    from scenes import contract_physical
    return contract_physical.rebind(ws, terms, step["occurrence"])


def _note(ws, decision, op, status, line):
    op.result_facts["action_contract"] = dict(actor=ws.acting, source=decision.source, effect="", status=status, evidence={})
    op.declaration_note = line
    op.undone = "clarification"
    console.note(line)


def offer(ws, decision, op):
    if ws.store.load_question(ws.acting) != decision.previous:
        _note(ws, decision, op, "stale", "That choice is no longer available.")
        return False
    if decision.previous:
        ws.store.clear_question(ws.acting)
    graph = decision.program
    if decision.ruling_cache:
        from scenes import contract_ruling
        for prepared in decision.ruling_cache:
            contract_ruling.keep(ws, prepared)
    action_programs.prune(ws.store, op)
    issued = _publish(ws, op, graph["plan"], decision.source, graph["options"])
    op.result_facts["action_contract"] = dict(actor=ws.acting, source=decision.source, effect="", evidence={},
        status="offer" if issued else "unresolved", plan=graph["plan"], proposed=list(decision.proposed),
        alternatives=graph["options"])
    op.undone = "clarification"
    return False


def execute(ws, decision, text):
    from scenes import contract_turn
    graph = decision.program
    plan, steps = graph["plan"], graph["steps"]
    any_played = False
    previous = decision.previous
    for index in range(graph["cursor"], len(steps)):
        step = steps[index]
        occ = step["occurrence"]
        terms = step.get("terms")
        goal = BoundGoal.restore(occ["goal"]) if occ.get("goal") else None
        prior = action_programs.steps(ws.store, ws.acting, plan)
        permitted = not step.get("blocked") and _guard(ws, occ, prior)
        child = contract_turn.Decision("perform", occ["source"], previous, goal=goal, terms=terms, ordinal=occ["id"])
        is_physical = goal is None and permitted
        if is_physical:
            child.physical = True
        seat = permitted and goal and goal.method in {"AskPerson", "Speak"} and terms.get("seat") is not None
        if permitted and goal and goal.method in {"AskPerson", "Speak"} and not seat:
            child.reply = contract_dialogue.prepare(ws, ws.acting, goal.target, goal.words, method=goal.method)
        kind = ("gamble" if goal.method == "Wager" else "talk") if goal else (occ["method"] or occ["activity"] or "unresolved").lower()
        stale = False
        with ws.operation(f"action:{kind}", text, contract=child) as op:
            current = ws.store.load_question(ws.acting)
            if (not previous or current != previous or not saved(current)
                    or ws.minutes >= saved(current)["expires"] or len(prior) != index):
                _note(ws, decision, op, "stale", "The circumstances of that action have changed.")
                stale = True
            elif permitted and not _guard(ws, occ, prior):
                _note(ws, child, op, "condition_unmet", f"Left undone · {occ['source']}")
            elif seat:
                from scenes import seat_speech
                result = seat_speech.perform(ws, goal, terms, op)
                if result is None:
                    _note(ws, child, op, "stale", "The circumstances of that action have changed.")
                else:
                    goal.check_result(result["effect"], result["actor"], result["recipient"], words=result["words"])
                    op.result_facts["action_contract"] = dict(actor=ws.acting, source=occ["source"], effect=goal.effect,
                                                             status="committed", evidence=result)
            elif permitted and goal:
                contract_turn.resolve(ws, child, op)
            elif is_physical:
                if terms["method"] == "Ruling":
                    from scenes import contract_ruling
                    outcome = contract_ruling.apply(ws, terms, occurrence=str(occ["id"]), authority=decision.previous)
                else:
                    from scenes import contract_physical
                    refreshed = _current_terms(ws, step, prior)
                    if refreshed is None:
                        outcome = dict(status="stale", text="The circumstances of that action have changed.", facts=[])
                    else:
                        child.terms = refreshed
                        outcome = contract_physical.apply(ws, refreshed, occurrence=str(occ["id"]))
                occurred = outcome["status"] == "committed"
                evidence = dict(outcome, page=outcome.get("text", ""))
                op.result_facts["action_contract"] = dict(actor=ws.acting, source=occ["source"], effect=terms["method"],
                        status=outcome["status"], evidence=evidence)
                if evidence["page"]:
                    console.narrate(evidence["page"])
                if not occurred:
                    op.undone = "clarification"
            else:
                status = "unresolved" if step.get("blocked") else "condition_unmet"
                _note(ws, child, op, status, f"Left undone · {occ['source']}")
            record = op.result_facts["action_contract"]
            record.update(plan=plan, ordinal=occ["id"], occurrence=occ, source=decision.source,
                          selected=decision.selection, terms=child.terms)
            if not stale:
                action_programs.record(ws.store, op, plan, occ["id"], record)
                ws.store.clear_question(ws.acting)
                if index + 1 < len(steps):
                    _publish(ws, op, plan, decision.source, [steps], index + 1, resume=True)
                    ws.halted = False
                previous = ws.store.load_question(ws.acting)
        if op.state != "committed":
            return False, any_played
        if stale:
            break
        any_played |= record["status"] == "committed"
        if ws.combat:
            break
    return True, any_played
