"""(c170) Run each grounded part under its own authority in the normal world action loop."""
from dataclasses import asdict, replace
import json
from typing import Literal

from pydantic import BaseModel

import config
from engine import actor, ledger, operation
from engine.actions import TIME_COST
from llm.contracts import ActionIntent
from scenes import custody_address


class ResultCondition(BaseModel):
    relation: Literal["occurred", "did_not_occur", "voluntarily_declined", "unknown"]
    source_words: str


def enrolled(ws, asked):
    if asked or not config.COMPOUND_ROUTING or ws.combat:
        return False
    player = ws.player_of(ws.acting)
    return (not player.road and bool(ws.present) and bool(ws.hire_people())
            and not ws.mentor_person() and not ws.mentor_in_party() and not ws.camp_ctx()
            and not any(n.id == "maren" for n in ws.present))


def pending(asked):
    data = (asked or {}).get("data", {})
    return data.get("compound") or data.get("compound_restate")


def receipt(ws, step):
    """A conditional transfer needs the actual inventory row in the preceding committed operation."""
    part = step._compound
    if not part.depends_on:
        return None
    for prior in reversed(ws.line_ops):
        if (prior.actor == ws.acting and getattr(prior, "compound_occurrence", 0) == part.depends_on
                and prior.state == "committed"):
            return receipt_of(prior)
    return getattr(step, "_compound_receipts", {}).get(str(part.depends_on))


def receipt_of(op):
    moved = any(row["kind"] in {"given", "gained"} and row.get("count", 0) > 0 for row in op.rows)
    refused = op.undone or any(row["kind"] in {"not_done", "refused", "failed"} for row in op.rows)
    effect = getattr(op, "compound_effect", "")
    success = None
    if effect == "tend":
        success = any(r["kind"] == "tended" and r.get("of") == op.actor for r in op.rows)
    elif effect in {"give", "return", "handin"}:
        success = moved
    elif effect in {"buy", "hold", "follow"}:
        success = bool(op.did)
    lots = [uid for row in op.rows if effect == "return" and row["kind"] == "gained" and row.get("of") == op.actor
            for uid in row.get("lots", [])]
    status = next((r["custody_status"] for r in op.rows if r.get("custody_status")), "")
    declined = status == "keep" if moved or status in {"keep", "give_now"} else None
    result = dict(operation=op.id, actor=op.actor, effect=effect, target=getattr(op, "compound_target", ""),
                  source=getattr(op, "compound_source", ""),
                  item=getattr(op, "compound_item", ""), count=getattr(op, "compound_count", 0),
                  transfer=moved, success=False if refused else success, declined=declined, returned_lots=lots,
                  returned_name=getattr(op, "compound_item", "") if lots else "")
    if effect == "handin":
        result["contract"] = next((r["contract"] for r in op.rows if r["kind"] == "given" and r.get("contract")), "")
        result["reward_copper"] = sum(r["amount"] for r in op.rows if r["kind"] == "received" and r.get("why") == "reward"
                                     and r.get("by") == result["target"])
    return result


def required_result(step, proof):
    """The second reading sees the original guard and the producer's actual receipt before it can authorize a deed."""
    from llm.gateway import generate, LLMError
    part = step._compound
    if proof == getattr(step, "_compound_result", None):
        return step._compound_gate
    gate = "question"
    if part.guard and part.guard in part.source:
        brief = dict(declaration=part.source, guard=part.guard, prerequisite=part.requires, preceding_result=proof)
        try:
            read = generate("audit_compare", "Interpret the entire guard independently against this one recorded operation. "
                            "Select occurred if it requires that exact deed to have succeeded, did_not_occur if it requires its absence, "
                            "voluntarily_declined if it requires an actual refusal by its recipient. Check subject, item, quantity and "
                            "every qualification. Return unknown for a different deed, unsupported condition, or mixed requirements. "
                            "A completed conversation proves no agreement. Copy the entire guard verbatim into source_words.",
                            json.dumps(brief, ensure_ascii=False), ResultCondition, retries=0, temperature=0.0,
                            max_tokens=180, outside=True)
        except LLMError:
            read = None
        if read and read.source_words == part.guard and read.relation != "unknown":
            actual = proof.get("declined") if read.relation == "voluntarily_declined" else proof.get(part.requires)
            if actual is not None:
                wanted = read.relation != "did_not_occur"
                gate = "ready" if actual is wanted else "unperformed"
    step._compound_result, step._compound_gate = proof, gate
    return gate


def condition(ws, step):
    part = step._compound
    if part.depends_on:
        proof = receipt(ws, step)
        if part.requires not in {"transfer", "success"} or proof is None:
            return "question"
        gate = required_result(step, proof)
        if gate != "ready":
            return gate
        step._compound_prerequisite_met = True
        if part.uses_result and not proof.get("returned_lots"):
            return "unperformed"
        if step.kind == "use" and part.requires == "transfer" and proof.get("returned_lots"):
            from engine import inventory
            lots = proof["returned_lots"]
            pack = ws.player_of(ws.acting).character.inventory
            returned = [item for item in pack if item.uid in lots]
            if part.uses_result or step.item == proof.get("returned_name") or inventory.find(returned, step.item, unambiguous=True):
                step._compound_returned_lots = tuple(lots)
                if not returned:
                    return "unperformed"
    if part.requires == "unresolved" or (step.kind == "give" or part.mode == "return") and not part.target:
        return "question"
    return "ready"


def restored(ws, text, saved):
    from scenes.compound_routing import Part
    if saved["actor"] != ws.acting or saved["place"] != ws.player_of(ws.acting).location:
        return None
    people = custody_address.visible_people(ws, ws.acting)
    # A named menu choice can fill only the empty slot. Every other declaration is read afresh.
    choice = custody_address.public_id(people, text.strip().rstrip(".!?").strip())
    if choice not in saved["choices"]:
        return None
    plan = []
    for index, row in enumerate(saved["outstanding"]):
        attrs = dict(row["part"])
        for key in ("recipients", "audience", "terms"):
            attrs[key] = tuple(attrs[key])
        p = Part(**attrs)
        action = ActionIntent.model_validate(row["action"])
        if index == 0:
            p = replace(p, recipients=(choice,), audience=(choice,), requires="none" if not p.depends_on else p.requires)
            action.target = choice
            action._compound_answer = text
        action._compound, action._source_clause = p, p.source
        if saved.get("submission") is not None:
            action._resumed_submission = saved["submission"]
        action._compound_receipts = saved["receipts"]
        plan.append(action)
    return plan


def understand(ws, text):
    from scenes import compound_routing
    ws.pending, ws.halted, ws._asked_place = [], False, ""
    ws.line_text = text
    ws.sneaking, ws.queued_buffs, ws.fight_text = False, [], text
    saved = (ws.pending_clarify or {}).get("compound")
    plan = restored(ws, text, saved) if saved else None
    if plan is None:
        reading = compound_routing.interpret(ws, ws.acting, text)
        from engine import inventory
        if inventory.RULES.get("verify_purchase_authority"):
            for step in reading.actions:
                if step.kind == "buy":
                    step._compound_context = tuple(part for part in reading.parts if part.mode == "permission")
        ws.dropped_steps = list(reading.dropped)
        plan = list(reading.actions)
        if reading.problem or not plan:
            ws._question_let_go = bool(ws.pending_clarify)
            ws.handled(text, "interpret", audit="compound_unresolved", reason=reading.problem)
            ws.ask_back("material_scope", text, reading.problem or "Ask what the character chooses to do or say.",
                        compound_restate=True)
            return None
    ws.buffering = len(plan) > 1
    ws.handled(text, "interpret", audit="compound", final=[s.model_dump(exclude_defaults=True) for s in plan],
               parts=[asdict(s._compound) for s in plan], interpreter=list(ws.interpret_calls))
    if ws.dropped_steps:
        ledger.add("not_done", steps=ws.dropped_steps, visible_to=[f"character:{ws.acting}"],
                   say="NOT DONE this turn: " + "; ".join(ws.dropped_steps))
    return plan


def withhold(ws, step, reason="The condition for this deed was not satisfied."):
    operation.not_done(reason)
    fact = reason + " This requested step was left undone: " + step._source_clause
    ledger.add("not_done", steps=[step._source_clause], visible_to=[f"character:{ws.acting}"], say=fact)
    ws.narrate(fact, step._source_clause)


def record_hearing(ws, part, words):
    op = operation.current()
    if op is None or not words:
        return
    people = custody_address.visible_people(ws, ws.acting)
    op.heard_utterance = dict(speaker=ws.acting, mode=part.mode, recipients=[w for w in part.recipients if w in people],
                              audience=[w for w in part.audience if w in people], words=words)


def heard(ws, part, principal, words, reply=""):
    """Keep an utterance once with each other listener to whom it actually carried."""
    from engine import brief, clock, memory, presence
    witnesses = set(part.audience) - {principal}
    for npc in ws.present:
        if npc.id in witnesses and not npc.gone:
            memory.keep(npc, words, kind="heard", day=clock.day(ws.minutes), turn=ws.store.meta.turn,
                        subject=part.actor, source=part.actor, minute=ws.minutes)
            ws.store.save_npc(npc)
    if principal.startswith("hire:"):
        return  # The companion's own talk already delivered the same utterance to the allowed hires.
    for hire in presence.hires(ws):
        if f"hire:{hire['id']}" in witnesses:
            log = hire.setdefault("talk", [])
            addressed = f"hire:{hire['id']}" in part.recipients
            log.append(["Player" if addressed else "Player (overheard)", words])
            if reply:
                label = next(n.label(part.actor) for n in ws.present if n.id == principal)
                log.append([label, reply])
            brief.page(log)
            ws.store.save_player(ws.player_of(part.actor))


def question(ws, plan, i):
    step = plan[i]
    part = step._compound
    choices = custody_address.visible_people(ws, ws.acting)
    missing_person = ((step.kind == "give" or part.mode == "return") and not part.target
                      and not part.terms and (not part.guard or getattr(step, "_compound_prerequisite_met", False)))
    if missing_person:
        names = [n.label(ws.acting) for n in ws.present if n.id in choices]
        names += [name for who, name, _, _ in ws.hire_people() if who in choices]
        question_why = (f"Ask which person the player means for {part.item}. The visible choices are {', '.join(names)}. "
                        "Ask only about this unresolved recipient.")
    else:
        question_why = "Ask about the unresolved requirement for this deed: " + part.source
    ws.ask_back("material_scope", step._source_clause, question_why, compound_restate=True)
    existing = ws.pending_clarify
    if existing and operation.current():
        operation.current().deed_effect = "clarification"
    if existing and missing_person:
        receipts = dict(getattr(step, "_compound_receipts", {}))
        receipts.update({str(op.compound_occurrence): receipt_of(op) for op in ws.line_ops
                         if getattr(op, "compound_occurrence", 0) and op.actor == ws.acting})
        submission = step._deed_key[0] if step._deed_key else operation.current().steps
        saved = dict(actor=ws.acting, place=ws.player_of(ws.acting).location, submission=submission,
                     choices=list(choices), receipts=receipts,
                     outstanding=[dict(action=s.model_dump(exclude_defaults=True), part=asdict(s._compound))
                                  for s in plan[i:]])
        ws.pending_clarify = {**existing, "compound": saved}
    ws.halted = True


def execute(ws, i, plan, text):
    step = plan[i]
    part = step._compound
    op = operation.current()
    if op:
        op.compound_occurrence = part.occurrence
        op.compound_effect = part.command or (part.mode if part.mode == "return" else step.kind)
        op.compound_item = part.item
        op.compound_target = part.target
        op.compound_count = part.count
        op.compound_source = part.source
    gate = condition(ws, step)
    if gate == "unperformed":
        withhold(ws, step)
        return True
    if gate == "question":
        question(ws, plan, i)
        return True
    if step.kind == "buy":
        from scenes import purchase_declaration, typed_market
        if getattr(step, "_purchase_declaration", None):
            purchase_declaration.resolve(ws, step)
            bought = op.deed_effect == "purchase"
        else:
            bought = typed_market.scoped_purchase(ws, step, text)
        if bought:
            actor.turn_of(ws).add("ran", step.kind)
            if step.kind in TIME_COST:
                ws.advance(TIME_COST[step.kind])
            operation.did(ws.done_of(step))
        return True
    if step.kind not in {"talk", "give"}:
        return False
    from engine import streams
    listener = part.recipients[0] if part.recipients else ""
    with streams.hearing(ws.store.meta.seed, ws.store.meta.story_steps, ws.acting, listener, step.speech or text):
        return social(ws, step, text, op)


def social(ws, step, text, op):
    part = step._compound
    from engine import inventory
    from scenes import custody_return
    if request := getattr(step, "_custody_return", None):
        if request.status in {"give_now", "keep"}:
            record_hearing(ws, part, step.speech)
        custody_return.execute(ws, request)
        return True
    if part.mode == "return":
        withhold(ws, step, "The return could not be established. Nothing changed hands.")
        return True
    if step.kind == "give":
        if inventory.RULES["bind_typed_trades"] and ws.market_transfer_blocked(step, text):
            return True
        ws.on_give(step, text)
    else:
        if part.mode == "party" and part.command in {"hold", "follow"}:
            if not ws.party_scoped_order(part.command, part.recipients, part.audience, step.speech):
                withhold(ws, step, "The addressed companions could not take that position.")
                return True
            record_hearing(ws, part, step.speech)
            if len(part.audience) > 1:
                heard(ws, part, part.recipients[0], step.speech)
        else:
            people = custody_address.visible_people(ws, ws.acting)
            if not part.recipients or any(who not in people for who in part.recipients):
                withhold(ws, step, "The intended audience is no longer present.")
                return True
            step.target = part.recipients[0]
            record_hearing(ws, part, step.speech)
            ws.on_talk(step, text, answer_only=True)
    actor.turn_of(ws).add("ran", step.kind)
    if step.kind in TIME_COST:
        ws.advance(TIME_COST[step.kind])
    if op and not op.undone and not any(r["kind"] == "refused" for r in op.rows):
        operation.did(ws.done_of(step))
    return True
