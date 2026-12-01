"""The first opt-in action contracts, before native preparation can move or charge a character."""
from dataclasses import dataclass

from engine import action_contracts, money, operation, presence
from llm import action_reading
from llm.contracts import ActionIntent
from scenes import contract_dialogue, offer_controls
from storage import contract_pages
from ui import console


@dataclass
class Decision:
    mode: str
    source: str
    previous: dict | None
    goal: action_contracts.BoundGoal | None = None
    terms: dict | None = None
    reply: object = None
    legacy: tuple = ()
    proposed: tuple = ()
    selection: str = ""
    program: dict | None = None
    physical: bool = False
    ordinal: int | None = None
    reason: str = ""
    ruling_cache: tuple = ()

    def step(self):
        kind = action_contracts.deed_kind(self.goal.method) if self.goal else "other"
        step = ActionIntent(kind=kind, target=self.goal.target if self.goal else "")
        step._contract_turn = self
        step._source_clause = self.source
        return step

    def deeds(self, who, submission):
        if self.mode == "program_run":
            program = self.program
            original = self.previous["data"]["action_program"].get("submission", submission)
            entries = []
            for step in program["steps"][program["cursor"]:]:
                occurrence = step["occurrence"]
                method = occurrence["method"] or occurrence["activity"]
                kind = action_contracts.deed_kind(method)
                intent = dict(kind=kind, method=method, roles=occurrence["roles"])
                if goal := occurrence.get("goal"):
                    intent["target"] = goal["target"]
                    operand = "stake" if method == "Wager" else "words"
                    intent[operand] = goal[operand]
                ordinal = occurrence["id"]
                entries.append(dict(actor=who, submission=original, occurrence=ordinal + 1, ordinal=ordinal,
                                    plan=program["plan"], selection=self.selection, source=occurrence["source"],
                                    kind=kind, intent=intent))
            return entries
        if self.mode == "perform" and self.goal:
            goal = self.goal
            kind = action_contracts.deed_kind(goal.method)
            intent = dict(kind=kind, method=goal.method, target=goal.target)
            operand = "stake" if goal.method == "Wager" else "words"
            intent[operand] = getattr(goal, operand)
            offered = (self.previous or {}).get("data", {}).get("action_contract", {}) if self.selection else {}
            return [dict(actor=who, submission=offered.get("submission", submission), occurrence=1, ordinal=0,
                         source=goal.source, kind=kind, intent=intent,
                         **({"selection": self.selection} if self.selection else {}))]
        kind = "unresolved" if self.mode == "hold" else "choice"
        return [dict(actor=who, submission=submission, occurrence=0, source=self.source, kind=kind,
                     intent=dict(kind=kind, mode=self.mode))]


def prepare(ws, text):
    from scenes import contract_program
    who = ws.acting
    previous = ws.store.load_question(who)
    if decision := contract_program.selected(ws, text, previous):
        return decision
    program = contract_program.saved(previous)
    offered = (previous or {}).get("data", {}).get("action_contract")
    words = offer_controls._words(text)
    if offer_controls.PICK.fullmatch(words) and (offered or not previous):
        if not offered or offered.get("actor") != who or words != offer_controls._words(offered.get("selection", "")):
            return Decision("unavailable", text, previous)
        try:
            goal = action_contracts.BoundGoal.restore(offered["goal"])
        except (KeyError, TypeError, ValueError):
            return Decision("stale", text, previous)
        if not isinstance(offered.get("terms"), dict) or type(offered.get("expires")) is not int:
            return Decision("stale", text, previous)
        decision = Decision("perform", goal.source, previous, goal, offered["terms"], selection=offered["selection"])
        if goal.actor != who or ws.minutes >= offered["expires"]:
            decision.mode = "stale"
        elif goal.effect != "Wagered":
            decision.reply = contract_dialogue.prepare(ws, who, goal.target, goal.words, method=goal.method)
        return decision
    if ws.combat or (previous and not offered and not program):
        return None
    if offered and words in ("yes", "no"):
        return Decision("repeat" if words == "yes" else "decline", text, previous)
    reading = action_reading.read(ws, who, text)
    if getattr(reading, "plans", ()):
        return contract_program.prepare(ws, text, reading, previous, discovery=ws.store.contract_discovery)
    if reading.legacy and not offered and not program:
        return Decision("legacy", text, previous, legacy=tuple(reading.legacy))
    goal = reading.goal or reading.recovery
    decision = Decision("hold", text, previous, goal, proposed=tuple(reading.proposed),
                        reason=getattr(reading, "problem", "") if not goal else "")
    if not goal:
        return decision
    if goal.effect == "Wagered":
        decision.terms = ws.wager_terms(goal)
        decision.mode = "offer" if decision.terms else "unavailable"
    elif reading.goal is None:
        decision.mode = "offer"
        decision.terms = speech_terms(ws, goal)
        if decision.terms is None:
            decision.mode = "unavailable"
    else:
        decision.mode = "perform"
        decision.terms = speech_terms(ws, goal)
        if decision.terms:
            decision.reply = contract_dialogue.prepare(ws, who, goal.target, goal.words, method=goal.method)
    return decision


def speech_terms(ws, goal):
    npc = next((n for n in presence.people_at_station(ws, goal.actor) if n.id == goal.target), None)
    if npc:
        me = ws.player_of(goal.actor)
        return dict(actor=goal.actor, target=npc.id, name=npc.label(goal.actor), place=me.location, spot=me.spot)


def offer_label(goal, terms):
    if goal.effect == "Wagered":
        amounts = sorted(set(terms["payouts"].values()))
        branches = [f"win {money.words(n)}" if n > 0 else f"lose {money.words(-n)}" if n < 0 else "break even"
                    for n in amounts]
        return (f"Wager {money.words(goal.stake)} with {terms['name']} · {terms['minutes']} minutes · "
                + ", ".join(branches))
    verb = "Ask" if goal.effect == "Asked" else "Speak to"
    return f"{verb} {terms['name']} within ordinary hearing · {goal.words}"


def resolve(ws, decision, op):
    from scenes import contract_program
    if decision.mode == "program_offer":
        return contract_program.offer(ws, decision, op)
    goal = decision.goal
    op.submitted = decision.source
    record = dict(actor=ws.acting, source=decision.source, effect=goal.effect if goal else "", status=decision.mode,
                  evidence={}, proposed=list(decision.proposed))
    if decision.reason:
        record["reason"] = decision.reason
    if goal:
        record["occurrence"] = goal.record()
    if decision.selection:
        offer = decision.previous["data"]["action_contract"]
        record["authority"] = {"selection": decision.selection, "expires": offer["expires"], "terms": offer["terms"]}
    op.result_facts["action_contract"] = record
    pending = ws.store.load_question(ws.acting)
    mode = decision.mode
    if pending != decision.previous:
        mode = "unavailable"
    elif mode == "repeat":
        op.undone = "clarification"
        op.declaration_note = pending["question"]
        console.note(op.declaration_note)
        return False
    elif pending and (pending.get("data", {}).get("action_contract") or contract_program.saved(pending)) and mode != "unavailable":
        ws.store.clear_question(ws.acting)
    if mode == "perform":
        current = ws.wager_terms(goal) if goal.effect == "Wagered" else speech_terms(ws, goal)
        if current is None or current != decision.terms:
            mode = "stale"
        elif goal.effect == "Wagered":
            opponent = ws.wager_opponent(goal)
            out = ws.settle_wager(goal.actor, opponent, goal.stake, goal.source, goal.source, contract=True)
            goal.check_result("Wagered", out["actor"], out["target"], stake=out["stake"])
            if (out["payout"] != current["payouts"][out["branch"]] or out["payout"] != out["change"]
                    or out["minutes"] != current["minutes"]):
                raise ValueError("Native wager exceeded its frozen terms")
            record.update(status="committed", evidence=out)
            return True
        elif decision.reply and decision.reply.state(ws) == "ready" and contract_pages.has_room(
                ws.store, (viewer for viewer in decision.reply.audience.characters if viewer != ws.acting)):
            result = contract_dialogue.apply(ws, decision.reply)
            if result is not None:
                if result["method"] != goal.method:
                    raise ValueError("Native speech performed a different method")
                goal.check_result(result["effect"], result["actor"], result["recipient"], words=result["words"])
                pages = result.pop("pages")
                op.contract_witness_pages = {viewer: lines for viewer, lines in pages.items() if viewer != op.actor and lines}
                contract_pages.save(ws.store, op, pages)
                for line in pages.get(ws.acting, ()):
                    console.narrate(line)
                record.update(status="committed", evidence=result)
                return True
            mode = "stale"
        else:
            mode = "stale"
    if mode == "offer":
        selection = f"Choose 1 from list {ws.store.revision() + 1}"
        offered = dict(actor=ws.acting, selection=selection, goal=goal.record(), terms=decision.terms,
                       submission=op.steps,
                       expires=ws.minutes + operation.RETENTION["contract_offer_minutes"])
        label = offer_label(goal, decision.terms)
        op.declaration_note = f"{selection} · {label}\nType the choice shown, or 'No' to decline."
        ws.ask_next("clarify", op.declaration_note, data={"action_contract": offered})
        op.undone = "clarification"
    else:
        message = {"stale": "The circumstances of that action have changed.", "unavailable": "That choice is no longer available.",
                   "hold": "What do you want to do now, and to which person or object?", "decline": "Kept."}[mode]
        op.declaration_note = message
        console.note(message)
        op.undone = "clarification"
    record["status"] = mode
    return False


def deliver_witness_pages(ws):
    pages = contract_pages.pending(ws.store, ws.acting)
    for page in pages:
        for line in page["lines"]:
            console.narrate(line)
        contract_pages.acknowledge(ws.store, ws.acting, page["op_id"])
    return bool(pages)
