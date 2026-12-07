"""Keep a question to a listener separate from the speaker committing to work or a game."""
import re
from copy import deepcopy
from dataclasses import dataclass

from engine import addressing, inventory, obligations, questions
from llm.contracts import ActionIntent
from scenes import material_declaration, plan_repairs, work_actions


@dataclass(frozen=True)
class OfferedWork:
    actor: str
    place: str
    employer: str
    ref: str
    terms: dict

    @classmethod
    def capture(cls, scene, employer):
        actor = scene.acting
        job = obligations.addressed(scene, "work", employer, actor)
        return cls(actor, scene.player_of(actor).location, employer.id, job.ref if job else "",
                   deepcopy(job.data["terms"]) if job else {})

    def holds(self, scene):
        if scene.acting != self.actor or scene.player_of(self.actor).location != self.place:
            return False
        employer = next((n for n in scene.present if not n.gone and n.id == self.employer), None)
        return employer is not None and self == self.capture(scene, employer)


def choice(source):
    words = " ".join(source.casefold().replace(addressing.APOS, "'").split()).strip()
    asking = words.endswith("?")
    body = words.rstrip("!.?").removesuffix(", please").removesuffix(" please").removeprefix("please ")
    body = body.removeprefix("and then ").removeprefix("then ")
    # (c191) A request that the listener seat this character is an undertaking; asking the listener to roll is not.
    invitation = re.fullmatch(r"(?:would|could|will|can) you (?:please )?(deal me in)", body)
    if invitation:
        return "gamble"
    if asking:
        return ""
    own = re.sub(r"^(?:i(?:'ll| will)?|let's|let us) ", "", body)
    if work_actions.TAKE_WORK.fullmatch(own):
        return "work"
    action, sep, stake = own.partition(" for ")
    if sep and stake != "small stakes":
        from scenes import trade_narration
        if not trade_narration.quoted_amount(stake):
            return ""
    if (action.startswith(("play ", "deal ", "throw ", "roll ", "place ")) and
            plan_repairs.GAMBLE.fullmatch(action.removesuffix(" with me"))):
        return "gamble"
    return ""


def prepare(scene, text, plan):
    if (not plan or any(s.kind not in {"talk", "work", "gamble"} or s.force or s.mark or s.checks or
                        s.ability or s.seek or s.ware or s.item and s.kind != "gamble" for s in plan)):
        return None
    if not (plan_repairs.GAMBLE.search(text.casefold()) or plan_repairs.JOB.search(text.casefold())):
        return None
    requested = {s.target for s in plan if s.target}
    listener = next((n for n in scene.present if not n.gone and requested == {n.id}), None) if requested else scene.partner
    if not listener or listener not in scene.present or listener.gone:
        return [] if any(s.kind in {"work", "gamble"} for s in plan) else None
    names = {n.id: addressing.forms_of(n, scene.acting) for n in scene.present if not n.gone}
    named = {person for call in addressing.addressed(text, names) for person in call.who}
    if named and named != {listener.id}:
        return []
    candidate = [s for s in plan if s.kind == "talk"]
    pieces = addressing.parts(text)
    declarations = [p.text for p in pieces]
    literal = text.replace(addressing.APOS, "'")
    complete = material_declaration.complete_spans(literal, declarations)
    kinds = [choice(p.text) if not p.quoted else "" for p in pieces]
    chosen = [kind for kind in kinds if kind]
    if not complete or any(p.quoted for p in pieces) or not chosen:
        # (c191) A purported deed in somebody else's quotation or in a question can stay with its original addressee.
        if not (candidate or questions.asks(text)):
            return []
        result = [("talk", text)]
    elif len(chosen) == 1 and len(pieces) == 1:
        result = [(chosen[0], text)]
    elif (len(chosen) == 1 and len(pieces) == 2 and all(kind or questions.asks(p.text) for p, kind in zip(pieces, kinds))
          and len({s.kind for s in plan} - {"talk", chosen[0]}) == 0):
        result = [(kind or "talk", p.text) for p, kind in zip(pieces, kinds)]
    else:
        return [] if any(s.kind in {"work", "gamble"} for s in plan) else None

    steps = []
    actor = scene.acting
    here = scene.player_of(actor).location
    for kind, words in result:
        step = ActionIntent(kind=kind, target=listener.id, speech=words if kind == "talk" else "", summary=words)
        if kind == "gamble":
            from scenes import trade_narration
            _, _, amount = words.casefold().rstrip(".!").partition(" for ")
            if amount and (copper := trade_narration.quoted_amount(amount)):
                step.item = f"{copper} copper"
        if kind == "work" and inventory.RULES.get("bind_typed_trades"):
            from scenes import work_barter
            prepared = work_barter.prepare(scene, actor, words, [step])
            if len(prepared) != 1:
                return []
            step = prepared[0]
        if kind == "work":
            # (c191) A reply may replace the job between actions. Only the offer the worker accepted can pay.
            step._spoken_job = OfferedWork.capture(scene, listener)
        step._source_clause = words
        condition = material_declaration.Condition(words=words, relation="present", ref=listener.id)
        step._material_guard = material_declaration.BoundCondition(condition, actor, here)
        steps.append(step)
    return steps

