"""Reading a free proposal or a reply against the work and people this actor can actually see."""
from __future__ import annotations

import json
import copy
from dataclasses import dataclass, replace
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from engine import clock, objects, questions, regard
from llm.contracts import ActionIntent, ActionPlan


class SourcedAction(ActionIntent):
    source: str
    topic: Literal["ordinary", "booking", "agreement_status"] = "ordinary"
    addressee_words: str = ""


class OrdinaryAction(SourcedAction):
    purpose: Literal["ordinary"]


class AgreementAction(SourcedAction):
    purpose: Literal["question", "reported", "conditional", "inspect", "unclear"]
    stance: Literal["own", "question", "conditional", "reported", "unclear"] = "unclear"
    issuer: str = ""
    offer_ref: str = ""
    version: int = 0
    reference_words: str = ""
    performance: Literal["", "shift", "mend"] = ""
    object_ref: str = ""
    object_words: str = ""
    task: str = ""
    reward: Literal["", "lodging", "other"] = ""
    suitable: bool = False
    start_now: bool = False
    method: str = ""
    assent_words: str = ""


class ProposalAction(AgreementAction):
    purpose: Literal["offer", "counter"]
    issuer: str
    stance: Literal["own", "question", "conditional", "reported", "unclear"]
    task: str
    performance: Literal["shift", "mend"]
    reward: Literal["lodging", "other"]
    suitable: bool
    relationship: Literal["unknown", "independent", "replacement"] = "unknown"


class ReplyAction(AgreementAction):
    purpose: Literal["accept", "perform", "accept_perform", "decline"]
    issuer: str
    stance: Literal["own", "question", "conditional", "reported", "unclear"]
    offer_ref: str
    version: int


class AgreementConsent(BaseModel):
    terms: Literal["accepts_shown", "declines_shown", "changes_or_queries", "no_assent"]
    governing_words: str
    qualification: Literal["none", "start_only", "other_or_unclear"] = "none"


class PhysicalAttempt(BaseModel):
    reading: Literal["player_attempts_now", "report_or_recollection", "conditional_or_future", "other_or_unclear"]
    subject_words: str
    governing_words: str


class ShiftStart(BaseModel):
    reading: Literal["begins_agreed_work_now", "later_or_conditional", "report_or_question", "different_or_unclear"]
    governing_words: str


def confirm(ctx, decision, source):
    from llm.gateway import LLMError, generate
    job = next((j for j in ctx.jobs if (j["issuer"], j["ref"], j["version"])
                == (decision.issuer, decision.offer_ref, decision.version)), None)
    if job is None or decision.purpose not in {"accept", "decline", "perform"}:
        return None
    if decision.purpose == "perform" and job["performance"] == "shift":
        contract = ShiftStart
        frame = {"whole_input": decision.raw, "focus": source, "job": job}
        system = """Does the guest personally start or undertake this exact paid shift now?
Read the whole input, including anything said about timing, conditions, another worker, or different terms.
Distinguish time spent doing the work now from a delay before starting. A description of how the guest
does the agreed task can express a present start. A report, question, future intention, different task or
changed price cannot. Copy the governing words of the focus verbatim from its beginning through the verb."""
    elif decision.purpose == "perform":
        contract = PhysicalAttempt
        frame = {"whole_input": decision.raw, "focus": decision.clause}
        system = """Read a role-playing player's declaration at the moment BEFORE their action is resolved.
Whose physical attempt is being declared in the focus? Use the whole input to identify the actor and any qualification.
Choose player_attempts_now when the player narrates their character making a movement, manipulating something or trying
a physical action in the present. A declarative sequence of movements is an attempt now. Whether it will succeed is unknown.
Choose report_or_recollection when the player attributes an action to someone else, recounts past events, or just observes.
Choose conditional_or_future for a plan, question or condition instead of acting now. Use other_or_unclear when neither is established.
Copy subject_words verbatim for the person making the proposed physical movement, or leave empty if absent.
Copy governing_words verbatim from the beginning of the focus through its main verb. Return only JSON."""
    else:
        contract = AgreementConsent
        frame = {"guest": ctx.actor, "job": job, "whole_input": decision.raw, "clause_in_question": source}
        system = """Check only what the guest decides about the exact shown offer, reading the whole clause in context.
terms is accepts_shown only if the guest personally commits to the exact shown undertaking for the agreed reward.
Use declines_shown only if the guest personally turns down the standing offer.
Agreeing that a statement is true, agreeing with a person about the job, attributing assent to a speaker, asking,
or making it depend on a different reward does not do that. Keeping the choice of when to begin is compatible
with acceptance of an offer whose start is separate. Reject a new condition on an immediate-start offer.
Use qualification=start_only only when the guest commits unconditionally and simply schedules their own start.
Use other_or_unclear for any other condition, term or unresolved qualification. Use none for plain assent or refusal.
Copy governing_words from the beginning of the clause through its main verb, including the subject. Return only JSON."""
    try:
        return generate("audit_compare", system, json.dumps(frame, ensure_ascii=False), contract,
                        temperature=0.0, max_tokens=180, retries=0)
    except LLMError:
        return None


class AgreementPlan(ActionPlan):
    actions: list[Annotated[OrdinaryAction | ProposalAction | ReplyAction | AgreementAction, Field(discriminator="purpose")]]

    def distinct_actions(self, player_line=""):
        # (c156) The same words said to distinct people can accept different terms.
        return self.actions


@dataclass(frozen=True)
class ReadingScene:
    actor: str
    place: str
    revision: int
    partner: str
    people: tuple
    jobs: tuple
    objects: tuple
    room_services: tuple = ()
    minute: int = 0


def schema_for(ctx):
    schema = AgreementPlan.model_json_schema()
    defs = schema["$defs"]
    arms = [{"$ref": "#/$defs/OrdinaryAction"}, {"$ref": "#/$defs/AgreementAction"}]

    def variant(base, name, choices, required=()):
        arm = copy.deepcopy(defs[base])
        for field, values in choices.items():
            arm["properties"][field] = {"enum": list(values)}
        arm["required"] += [field for field in required if field not in arm["required"]]
        defs[name] = arm
        arms.append({"$ref": "#/$defs/" + name})

    possible_targets = ["", *(o["ref"] for o in ctx.objects)]
    for index, person in enumerate(p for p in ctx.people if p["eligible"]):
        for mode in ("shift", "mend"):
            choices = {"issuer": [person["id"]], "purpose": ["offer"], "performance": [mode], "relationship": ["independent"]}
            required = ["relationship"] if any(j["issuer"] == person["id"] for j in ctx.jobs) else []
            if mode == "mend":
                choices["object_ref"] = possible_targets
                required += ["object_ref", "object_words"]
            variant("ProposalAction", f"New{index}{mode}", choices, required)
    for index, j in enumerate(ctx.jobs):
        bound = {"issuer": [j["issuer"]], "offer_ref": [j["ref"]], "version": [j["version"]]}
        if j["state"] == "offered":
            for mode in ("shift", "mend"):
                change = {**bound, "purpose": ["counter"], "relationship": ["replacement"], "performance": [mode]}
                required = ["offer_ref", "version", "relationship"]
                if mode == "mend":
                    change["object_ref"] = possible_targets
                    required += ["object_ref", "object_words"]
                variant("ProposalAction", f"Counter{index}" + ("" if mode == j["performance"] else mode), change, required)
        purposes = ["accept", "perform", "decline"] if j["state"] == "offered" else ["perform"]
        variant("ReplyAction", f"Existing{index}", {**bound, "purpose": purposes})
        if j["state"] == "offered":
            variant("ReplyAction", f"AcceptAndStart{index}", {**bound, "purpose": ["accept_perform"]}, ["assent_words", "method"])
    schema["properties"]["actions"]["items"] = {"anyOf": arms}

    class Shaped(AgreementPlan):
        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            return copy.deepcopy(schema)

    Shaped.__name__ = Shaped.__qualname__ = "AgreementPlan"
    return Shaped


@dataclass(frozen=True)
class Prepared:
    actor: str
    place: str
    raw: str
    clause: str
    revision: int
    purpose: str = "unclear"
    issuer: str = ""
    task: str = ""
    offer_ref: str = ""
    version: int = 0
    performance: str = ""
    object_ref: str = ""
    incarnation: int = 0
    start_now: bool = False
    topic: str = "ordinary"
    rest_site: str = ""


def scene(ws, actor):
    from engine import object_work
    from scenes import lodging_agreement
    player = ws.player_of(actor)
    place = player.location
    people = []
    for npc in ws.present:
        if npc.gone or npc.location != place:
            continue
        opportunity = lodging_agreement.opportunity(ws, actor, npc.id)
        person = {"id": npc.id, "name": npc.label(actor), "role": npc.role.replace("_", " "), "eligible": opportunity is not None}
        if opportunity is not None:
            person.update(opportunity, trust=regard.of(npc, actor).trust)
        people.append(person)
    rooms = {p["room"] for p in people if p["eligible"]}
    if ws.place.type == "inn":
        rooms.update(ware.id for role in ws.place.residents if role in ws.world.roles
                     for ware in ws.world.roles[role].sells if ware.kind == "room")
    if not rooms and not (player.room == place and player.room_until > ws.minutes):
        return None
    partner = ws.partner.id if ws.partner else ws.last_spoken or ""
    return ReadingScene(actor, place, ws.store.revision(), partner, tuple(people), tuple(lodging_agreement.candidates(ws, actor)),
                        tuple(object_work.candidates(ws, actor)), tuple(sorted(rooms)), ws.minutes)


def system(base):
    return base + """

This scene also reads the purpose of every action. A proposed exchange is negotiation, even when politely worded
as a question. A person offering labor in return for lodging starts a NEW offer; that requires an eligible employer,
not an existing job. The ordinary action kind does not decide whether the player is agreeing or actually working.
Read ONLY the current player input at the end of the user message. Choose the applicable form of the output schema."""


def instructions(ctx, raw=""):
    # (c156) Choices and their source words travel through the existing reading before the action operation.
    shown = {"actor": ctx.actor, "addressed": ctx.partner, "people": list(ctx.people), "jobs": list(ctx.jobs),
             "visible_objects": list(ctx.objects), "private_room_destinations": list(ctx.room_services)}
    return """
WORK FOR LODGING. Use the same actions array. For each action copy its exact, complete contiguous source from CURRENT INPUT.
Together the sources cover the entire current input in order; keep conjunctions, conditions, quotations and punctuation.
Keep independently addressed speech and separately undertaken deeds as their own actions. Ordinary commerce, exploration,
unpaid help and unrelated speech use purpose ordinary. Identify a question about this guest's booking or checkout
with topic booking; questions about an offer, work, settlement or remaining debt have topic agreement_status.
This applies even to an ordinary talk action. An already booked room or its checkout is inspect.
For entering or resting in the guest's private accommodation here, use an ordinary move or wait with the local
private room service ID as destination, whether or not the player believes the room is theirs. A wait has its own
destination when the player specifies another place. An ordinary rest in a shared area has no private room destination.
For work exchanged for lodging, distinguish offer of labor, counter proposing different terms, question about terms, reported
words of another person, unresolved condition, accept of a standing offer, perform of an accepted undertaking, explicit
accept_perform, or decline. Keep asking, reporting and offering distinct from doing, even when the main action kind says work.
A cash or unrelated reward is never lodging. A request to do the work later may receive a counter to start now; select start_now
on an offer or counter only for those definite alternative terms. Other future contingencies are conditional, with no settlement.
Stance records whose intention this actually is: own, question, conditional, reported, unclear. A genuine proposal, even
one phrased politely as a question, may be own. For an independent action on a contracted object use perform only when
the player actually attempts the job; give their physical method verbatim. Mere assent does not start work.
For accept_perform, copy two distinct pieces of the player's line: assent_words (their direct assent) and method
(the deed they undertake now). Keep each speaker and any qualification attached. Without both meanings, choose accept,
perform, reported or conditional as appropriate.
For a new offer the people list supplies the issuer. With previous work on offer, choose relationship independent only
if this is additional work the player wants to offer separately. Substituting different labor or other terms for existing
terms is counter and relationship replacement; copy the existing job ref and version. Choose unclear for unresolved scope.
An empty jobs list means there is no prior agreement. A player can
still offer a useful shift or the repair of a visible broken object. No reference or version exists for that first offer.
For a response to an existing job use its issuer, offer_ref and version. Copy addressee_words if explicitly addressed. Use reference_words quoted from
the input when distinguishing multiple agreements. Do not pick one from a tie. For a proposal, task is the player's verbatim
task phrase, reward lodging or other. Performance describes what the player proposes regardless of availability.
Shift proposes useful labor. Mend proposes restoring a particular object's working condition, including when it
is already intact or absent. Copy the target noun phrase into object_words and use its visible ref, or an empty
ref when absent. Set suitable only if the addressed person could
use this labor at this place, it is plausible, and would willingly pay this reward from the opportunity shown. Decline harmful,
impossible, trivial or unrelated tasks. Never turn an impossible or unspecified object change into a paid shift.
Copy only a repair method actually undertaken into method. If the subject truly cannot be identified, choose unclear.
Work and visible parties: """ + json.dumps(shown, ensure_ascii=False, separators=(",", ":")) + "\n\nCURRENT INPUT\n" + raw


def protected(plan):
    return any(getattr(st, "_agreement", None) is not None for st in plan)


def clause(intent, fallback):
    return getattr(intent, "_source_clause", "") or fallback


def _words(text):
    return " ".join("".join(c if c.isalnum() else " " for c in text.casefold()).split())


def _contains(text, fragment):
    words = _words(fragment)
    return bool(words and f" {words} " in f" {_words(text)} ")


def _named_people(ctx, st):
    if not _contains(st.source, st.addressee_words):
        return []
    wanted = _words(st.addressee_words).removeprefix("the ")
    return [p for p in ctx.people if wanted == _words(p["role"]) or _contains(p["name"], wanted)]


def _issuer(ctx, st):
    eligible = [p for p in ctx.people if p["eligible"] or any(j["issuer"] == p["id"] for j in ctx.jobs)]
    if st.addressee_words:
        matches = _named_people(ctx, st)
    elif ctx.partner:
        matches = [p for p in ctx.people if p["id"] == ctx.partner]
    else:
        matches = eligible
    if len(matches) != 1 or matches[0] not in eligible:
        return ""
    exact = matches[0]["id"]
    if st.issuer and st.issuer != exact:
        return ""
    if st.target and st.target not in {exact, st.object_ref}:
        return ""
    return exact


def _job(ctx, st, issuer):
    jobs = [j for j in ctx.jobs if j["issuer"] == issuer]
    if st.purpose in {"accept", "accept_perform", "counter", "decline"}:
        jobs = [j for j in jobs if j["state"] == "offered"]
    if st.purpose == "perform":
        jobs = [j for j in jobs if j["state"] == "active"]
    if st.reference_words:
        if not _contains(st.source, st.reference_words):
            return None
        named = {obj["ref"] for obj in ctx.objects if _describes(obj, st.reference_words)}
        jobs = [j for j in jobs if _contains(j["task"], st.reference_words) or j.get("object_ref") in named]
    if len(jobs) != 1:
        return None
    j = jobs[0]
    # (c156) A grounded slot never repairs a made-up version or redirects a stale choice.
    return j if (st.offer_ref, st.version) == (j["ref"], j["version"]) else None


def _describes(obj, phrase):
    # (c156) Every qualifier must be true of the same visible thing, including its current state.
    named = objects._words(objects._own_words(obj["name"]))
    wanted = objects._words(objects._own_words(phrase))
    return bool(wanted and objects._head(obj["name"]) == objects._head(phrase) and wanted <= named | {obj["state"]})


def _proposal(ctx, st, d):
    if not (st.reward == "lodging" and st.performance and st.stance == "own"):
        return d
    if _qualified(st.source):
        return replace(d, purpose="conditional")
    job = None
    if st.purpose == "counter":
        job = _job(ctx, st, d.issuer)
        if job is None or job["state"] != "offered":
            return d
    elif st.offer_ref or st.version or (any(j["issuer"] == d.issuer for j in ctx.jobs) and st.relationship != "independent"):
        return d
    task = st.task.strip()
    if task and task not in st.source:
        return d
    if not task and job:
        task = job["task"]
    if not task:
        return d
    ref, instance = "", 0
    if st.performance == "mend":
        if st.object_words:
            if not _contains(st.source, st.object_words):
                return d
            targets = [obj for obj in ctx.objects if _describes(obj, st.object_words)]
        else:
            targets = [obj for obj in ctx.objects if _contains(task, obj["name"]) or _contains(task, "the " + objects._head(obj["name"]))]
        if len(targets) != 1:
            if not targets and not st.object_ref and st.object_words:
                return replace(d, topic="object_unavailable")
            return d
        target = targets[0]
        if st.object_ref not in {"", target["ref"]}:
            return d
        ref, instance = target["ref"], target["incarnation"]
        if target["state"] != "broken":
            return replace(d, topic="object_unavailable", object_ref=ref, incarnation=instance)
    if not st.suitable:
        return d
    return replace(d, purpose=st.purpose, task=task, performance=st.performance, object_ref=ref, incarnation=instance,
                   start_now=st.start_now, offer_ref=job["ref"] if job else "", version=job["version"] if job else 0)


class WorkBasis(BaseModel):
    basis: Literal["labor", "object_result", "unclear"]
    object_words: str = ""
    reward_words: str = ""


def confirm_shift(ctx, st, decision, unavailable=None):
    """(c155) An unavailable result must never appear payable as a shift just because time is measurable."""
    from llm.gateway import LLMError, generate
    prompt = ("What does the guest propose giving in exchange? Choose labor for helping with an activity that an employer "
              "could pay by time worked, even without a stated duration. Equipment or objects worked on can be mentioned. "
              "Choose object_result when the promised consideration is a particular changed condition of a thing, "
              "such that doing the work without achieving that result would fail the proposal. For that choice copy its "
              "target noun phrase verbatim into object_words. Choose unclear for ambiguity, another basis of payment, "
              "or an exchange the guest did not actually propose. Copy the words naming what the guest wants in return "
              "into reward_words, leaving it empty when no return is expressed. Interpret the guest's wording alone.")
    try:
        answer = generate("audit_compare", prompt, json.dumps({"player_input": decision.raw, "clause": st.source},
                          ensure_ascii=False), WorkBasis, temperature=0.0, retries=0, max_tokens=160)
    except LLMError:
        answer = None
    if answer and answer.basis == "labor":
        if (unavailable is not None and not decision.offer_ref and
                (not _contains(st.source, answer.reward_words) or _contains(decision.task, answer.reward_words))):
            return unavailable
        return decision
    if unavailable is not None:
        return unavailable
    declined = replace(decision, purpose="unclear", object_ref="", incarnation=0, performance="", start_now=False)
    if not answer or answer.basis != "object_result" or not _contains(st.source, answer.object_words):
        return declined
    targets = [o for o in ctx.objects if _describes(o, answer.object_words)]
    if not targets:
        return replace(declined, topic="object_unavailable")
    if len(targets) == 1 and targets[0]["state"] != "broken":
        return replace(declined, topic="object_unavailable", object_ref=targets[0]["ref"], incarnation=targets[0]["incarnation"])
    return declined


def _bare_assent(source):
    from engine import typed_trade
    from scenes import work_barter
    words = " ".join("the" if w in {"that", "this", "these", "those"} else w for w in work_barter.words(source).split())
    return bool(typed_trade._ASSENT.fullmatch(words) or words in work_barter._ACCEPT or words in questions.Q["yes"])


def _opens_with_assent(source):
    from engine import addressing
    parts = addressing.parts(source)
    if len(parts) > 1 and any(p.quoted for p in parts):
        return False
    words = _words(source).split()
    if _bare_assent(source) or len(words) == 3 and words[1] in {"me", "us"} and words[2] == "in":
        return True
    if words and words[0] in questions.Q["yes"]:
        words = words[1:]
    return bool(words and words[0] in {"i", "we"} and (
        any(_bare_assent(" ".join(words[:end])) for end in range(2, len(words) + 1))
        or words[:2] == ["i", "agree"]))


def _addressed_to_issuer(ctx, st, issuer):
    from engine import addressing
    people = {p["id"]: addressing.called(p["name"], "" if p["name"].startswith(("a ", "an ", "the ")) else p["name"],
                                          p["role"]) for p in ctx.people}
    said = addressing.as_typed(st.source, people)
    return not said or all(line.who == (issuer,) for line in said)


def _qualified(source):
    from engine import inventory, typed_trade
    return inventory.negated(source) or typed_trade._CONDITION.search(" " + source.casefold() + " ")


def _does_work(source, job):
    from engine import actions, addressing
    from engine.relevance import stem
    from scenes import work_barter
    if _qualified(source) or not actions.first_person_action(source) or any(p.quoted for p in addressing.parts(source)):
        return False
    if job["performance"] == "mend":
        return True
    if work_barter.words(source).startswith(("i will ", "i'll ")):
        return False
    doing = work_barter.performance(source)
    if not doing or doing.condition or doing.consideration or doing.claim:
        return False
    if doing.starts and (doing.task == "now" or _describes({"name": job["performance"], "state": "agreed"}, doing.task)):
        return True
    wanted = [stem(w) for w in _words(job["task"]).split()]
    task = doing.task.removesuffix(" right") if _words(source).endswith(" right now") else doing.task
    said = [stem(w) for w in _words(task).split()]
    return bool(wanted and said == wanted)


def _combined(st, job):
    from scenes import work_barter
    words = work_barter.words(st.source)
    if _qualified(st.source):
        return "accept" if not job.get("start_now") and _opens_with_assent(st.source) else "unclear"
    if getattr(st, "_joined_shift", False):
        return "accept_perform"
    if _bare_assent(st.source):
        return "accept"
    # (c156) Both meanings need their own words before a combined reading can spend a worker's shift.
    if st.assent_words and st.method and st.source.startswith(st.assent_words) and st.method in st.source[len(st.assent_words):]:
        between, _, after = st.source[len(st.assent_words):].partition(st.method)
        if not _words(between + after) and _bare_assent(st.assent_words) and _does_work(st.method, job):
            return "accept_perform"
        if (not job.get("start_now") and _bare_assent(st.assent_words) and _words(between) == "but"
                and not _words(after)):
            return "accept"
    if work_barter._BEGIN_JOB.fullmatch(words):
        doing = work_barter.performance(st.source)
        target = job["task"] if job["performance"] == "shift" else st.method
        if doing and doing.starts and not doing.condition and target and work_barter.matches_task(doing.task, target):
            return "accept_perform"
    if (job["performance"] == "mend" or not job.get("start_now")) and _opens_with_assent(st.source):
        return "accept"
    return "unclear"


def _decision(ctx, raw, st):
    d = Prepared(ctx.actor, ctx.place, raw, st.source, ctx.revision, issuer=_issuer(ctx, st))
    if st.purpose == "inspect":
        return replace(d, purpose="inspect")
    if st.purpose in {"question", "reported", "conditional", "unclear"}:
        purpose = st.purpose
    elif st.stance != "own":
        purpose = st.stance
    elif st.purpose in {"offer", "counter"}:
        return _proposal(ctx, st, d) if d.issuer else d
    elif questions.asks(st.source):
        purpose = "question"
    else:
        purpose = st.purpose
    if not d.issuer:
        return replace(d, purpose=purpose) if purpose in {"question", "reported", "conditional"} else d
    job = _job(ctx, st, d.issuer)
    if st.purpose == "unclear" and st.stance == "question" and st.reward == "lodging" and st.task:
        matched = [j for j in ctx.jobs if j["issuer"] == d.issuer and _words(j["task"]) == _words(st.task)
                   and (not st.offer_ref or st.offer_ref == j["ref"]) and (not st.version or st.version == j["version"])]
        if len(matched) == 1:
            job, purpose = matched[0], "question"
    if job is None:
        return replace(d, purpose=purpose) if purpose in {"question", "reported", "conditional"} else d
    if purpose in {"accept", "accept_perform", "decline"} and job["state"] != "offered":
        return d
    if purpose == "perform" and job["state"] != "active":
        return d
    if purpose == "accept" and (not _addressed_to_issuer(ctx, st, d.issuer)
                                or job.get("start_now") and not _bare_assent(st.source)):
        return d
    if purpose == "perform" and job["performance"] == "mend" and not _does_work(st.source, job):
        return d
    if purpose == "accept_perform":
        purpose = _combined(st, job)
    ref = job.get("object_ref", "")
    if st.object_ref and st.object_ref != ref or st.performance and st.performance != job["performance"]:
        return d
    source = st.source
    instance = job.get("incarnation", 0)
    if ref and purpose in {"perform", "accept_perform"}:
        target = next((o for o in ctx.objects if o["ref"] == ref and o["incarnation"] == instance and o["state"] == "broken"), None)
        if not target:
            return d
        if purpose == "accept_perform":
            if not st.method or st.method not in source:
                return d
            source = st.method
    return replace(d, purpose=purpose, clause=source, task=job["task"], offer_ref=job["ref"], version=job["version"],
                   performance=job["performance"], object_ref=ref, incarnation=instance)


def _unread(ctx, raw):
    st = ActionIntent(kind="other")
    st._agreement = Prepared(ctx.actor, ctx.place, raw, raw, ctx.revision)
    return [st]


def _nested_performance(ctx, parent, child):
    if (parent.purpose != "accept_perform" or child.purpose != "perform" or child.stance != "own"
            or not child.source or parent.source == child.source or child.source not in parent.source
            or (parent.issuer, parent.offer_ref, parent.version) != (child.issuer, child.offer_ref, child.version)):
        return False
    if _qualified(parent.source):
        return False
    d = _decision(ctx, parent.source, parent)
    if (_issuer(ctx, child) != d.issuer or child.performance not in {"", d.performance}
            or child.object_ref not in {"", d.object_ref} or child.task not in {"", d.task}
            or child.method and not _contains(child.source, child.method)):
        return False
    if d.purpose == "accept" and d.performance == "mend" and child.source == "to " + child.method:
        obj = next((obj for obj in ctx.objects if obj["ref"] == d.object_ref and obj["incarnation"] == d.incarnation), None)
        return bool(obj and _contains(child.method, objects._head(obj["name"])))
    # (c156) Only an unconditional already-bound start can absorb the identical deed a second time.
    prefix = parent.source.removesuffix(child.source)
    if (d.purpose != "accept_perform" or not parent.source.endswith(child.source)
            or not (questions.own_deed(prefix) or questions.yes_no(prefix) is True)):
        return False
    return _contains(child.source, d.task if d.performance == "shift" else parent.method)


def _combine_ordered(ctx, raw, steps):
    out = []
    offset = previous = 0
    for st in steps:
        start = raw.index(st.source, offset)
        offset = start + len(st.source)
        first = out[-1] if out else None
        if (first and first.purpose == "accept" and st.purpose == "conditional" and st.issuer in {"", first.issuer}
                and st.offer_ref in {"", first.offer_ref} and st.version in {0, first.version}
                and (offer := _job(ctx, first, _issuer(ctx, first))) and not offer.get("start_now")):
            # (c156) Judge a proposed start date with its assent, preserving independently ordered actions.
            joined = first.model_copy(update={"source": raw[previous:offset]})
            joined._deferred_only = True
            out[-1] = joined
            continue
        if (first and first.purpose in {"accept", "accept_perform"} and st.purpose == "perform" and first.stance == st.stance == "own"
                and (first.issuer, first.offer_ref, first.version) == (st.issuer, st.offer_ref, st.version)
                and _issuer(ctx, first) == _issuer(ctx, st) and not questions.asks(st.source)):
            joined = first.model_copy(update={"purpose": "accept_perform", "source": raw[previous:offset],
                                              "assent_words": first.source, "method": st.source})
            d = _decision(ctx, raw, joined)
            if (d.purpose != "accept_perform" and _bare_assent(first.source) and _neutral(raw[previous + len(first.source):start])
                    and (job := _job(ctx, first, first.issuer)) and job["performance"] == "shift"
                    and _does_work("I " + st.source, job)):
                joined = joined.model_copy(update={"method": st.source, "assent_words": first.source})
                joined._joined_shift = True
                d = _decision(ctx, raw, joined)
            if (d.purpose == "accept_perform" and st.object_ref in {"", d.object_ref} and st.performance in {"", d.performance}
                    and st.task in {"", d.task}):
                out[-1] = joined
                continue
        out.append(st)
        previous = start
    return out


def _status(ctx, raw, st):
    party = ctx.partner or st.target or getattr(st, "issuer", "")
    people = _named_people(ctx, st) if st.addressee_words else [
        p for p in ctx.people if (p["id"] == party if party else p["eligible"])]
    issuer = people[0]["id"] if len(people) == 1 else ""
    purpose = "inspect" if st.topic == "booking" else "question"
    return Prepared(ctx.actor, ctx.place, raw, st.source, ctx.revision, purpose, issuer, topic=st.topic)


def source_occurrence(raw, source, offset, neutral):
    """(c170) A copied occurrence may follow only an accepted join, never omitted substantive words."""
    index = raw.find(source, offset) if source else -1
    return index if index >= 0 and neutral(raw[offset:index]) else -1


def _neutral(gap):
    cleaned = gap.strip(" \t\r\n,;.")
    return cleaned.casefold() in {"", "and", "then", "and then"}


def _anchored(governing_words, source):
    evidence, whole = _words(governing_words), _words(source)
    return bool(evidence and (len(evidence.split()) >= 2 or evidence == whole) and
                (" " + whole + " ").startswith(" " + evidence + " "))


def _checked(ctx, st, d, verifier):
    if d.performance == "shift" and d.purpose == "perform":
        job = next(j for j in ctx.jobs if (j["ref"], j["version"]) == (d.offer_ref, d.version))
        if not _does_work(st.source, job):
            start = verifier(ctx, d, st.source) if verifier else None
            if not isinstance(start, ShiftStart) or start.reading != "begins_agreed_work_now" or not _anchored(start.governing_words, st.source):
                return replace(d, purpose="unclear")
    physical = d.performance == "mend" and d.purpose in {"perform", "accept_perform"}
    choosing = d.purpose == "decline" or d.purpose == "accept" and not _bare_assent(st.source) or physical and d.purpose == "accept_perform"
    if choosing:
        purpose = "decline" if d.purpose == "decline" else "accept"
        consent = verifier(ctx, replace(d, purpose=purpose), st.source) if verifier else None
        wanted = "declines_shown" if purpose == "decline" else "accepts_shown"
        if not isinstance(consent, AgreementConsent) or consent.terms != wanted or not _anchored(consent.governing_words, st.source):
            return replace(d, purpose="unclear")
        if purpose == "accept" and (consent.qualification == "other_or_unclear"
                                    or _qualified(st.source) and consent.qualification != "start_only"):
            return replace(d, purpose="unclear")
        if getattr(st, "_deferred_only", False) and consent.qualification != "start_only":
            return replace(d, purpose="unclear")
    if physical:
        attempt = verifier(ctx, replace(d, purpose="perform"), st.source) if verifier else None
        if (not isinstance(attempt, PhysicalAttempt) or attempt.reading != "player_attempts_now"
                or _words(attempt.subject_words) not in {"i", "we"} or not _contains(st.source, attempt.subject_words)
                or not _anchored(attempt.governing_words, d.clause)):
            return replace(d, purpose="unclear")
    return d


def prepare(ctx, raw, read, *, confirm=None):
    if not isinstance(read, AgreementPlan):
        return _unread(ctx, raw)
    # (c156) Cropping a condition, a reported speaker or an intervening negative can reverse the authority of the same words.
    offset = 0
    grounded, withheld = [], []
    for index, st in enumerate([*read.actions, *read.dropped]):
        source = st.source.strip()
        while offset < len(raw) and raw[offset].isspace():
            offset += 1
        if not raw.startswith(source, offset) and len(source) > 2 and source.startswith('"') and source.endswith('"'):
            source = source[1:-1]
        st = st.model_copy(update={"source": source})
        if not raw.startswith(source, offset) and grounded and _nested_performance(ctx, grounded[-1], st):
            continue
        if not source:
            return _unread(ctx, raw)
        if not raw.startswith(source, offset):
            next_pos = source_occurrence(raw, source, offset, _neutral)
            if not grounded or next_pos < 0:
                return _unread(ctx, raw)
            offset = next_pos
        (grounded if index < len(read.actions) else withheld).append(st)
        offset += len(source)
    if raw[offset:].strip():
        return _unread(ctx, raw)
    grounded = _combine_ordered(ctx, raw, grounded)
    plan = []
    for st in grounded:
        # (c156) A record can inform speech or inspection without taking the place of a separate material act.
        lookup = st.topic != "ordinary" and (st.purpose in {"inspect", "question", "reported", "conditional"}
                 or st.purpose == "ordinary" and st.kind in {"talk", "look"})
        if st.purpose == "ordinary" and not lookup:
            intent = ActionIntent.model_validate(st.model_dump(include=set(ActionIntent.model_fields)))
            intent._source_clause = st.source
            if st.topic != "ordinary" and questions.asks(st.source):
                intent._record_question = _status(ctx, raw, st)
        else:
            decision = _status(ctx, raw, st) if lookup else _decision(ctx, raw, st)
            if (confirm is not None and decision.topic == "object_unavailable" and not decision.object_ref
                    and not st.object_ref and st.suitable and st.purpose in {"offer", "counter"}):
                # (c155) Equipment mentioned in ordinary labor need not exist as a repairable workpiece.
                shift = st.model_copy(update={"performance": "shift", "object_words": ""})
                offer = _proposal(ctx, shift, replace(decision, topic="ordinary"))
                if offer.purpose in {"offer", "counter"}:
                    decision = confirm_shift(ctx, st, offer, unavailable=decision)
            elif confirm is not None and decision.purpose in {"offer", "counter"} and decision.performance == "shift":
                decision = confirm_shift(ctx, st, decision)
            if decision.purpose in {"accept", "accept_perform", "perform", "offer", "counter", "decline"}:
                if any(other.purpose in {"conditional", "reported", "unclear"} and other.issuer in {"", decision.issuer}
                       and other.offer_ref in {"", decision.offer_ref} for other in (*grounded, *withheld)):
                    decision = replace(decision, purpose="unclear")
            decision = _checked(ctx, st, decision, confirm)
            intent = ActionIntent(kind="other", target=decision.issuer, summary=decision.clause)
            intent._agreement = decision
            intent._source_clause = decision.clause
        plan.append(intent)
    return _room_destinations(ctx, raw, plan)


def check_transfers(ws, raw, plan):
    from engine import intent_audit
    from llm.gateway import LLMError
    from scenes.audit_actions import UNSURE_WHY
    transfers = intent_audit.TAKES | {"pick_up", "give", "drop", "sell", "discard", "store", "retrieve"}
    kept, checks = [], []
    for step in plan:
        if getattr(step, "_agreement", None) or step.kind not in transfers:
            kept.append(step)
            continue
        focus = step._source_clause
        # (c156) The whole line resolves references; an adjacent agreement cannot authorize this transfer.
        scope = f"Whole player input for context: {raw}\nJudge only this clause and its qualifications: {focus}"
        sit = ws.situation()
        sit.lines = [*sit.lines, scope]
        ask = ws.audit_asker()
        meaning = ""
        try:
            meaning = ask.meaning(focus, sit)
            matches, reason = ask.compare(focus, meaning, intent_audit.describe([step], sit, whole=True), [scope])
        except LLMError:
            matches, reason = False, UNSURE_WHY
        checks.append({"clause": focus, "kind": step.kind, "meaning": meaning, "matches": matches, "reason": reason})
        if matches:
            kept.append(step)
        elif question := getattr(step, "_record_question", None):
            answer = ActionIntent(kind="other", target=question.issuer, summary=focus)
            answer._source_clause, answer._agreement = focus, question
            kept.append(answer)
        else:
            ws.ask_back("audit_unsure", focus, UNSURE_WHY, meaning, lodging=True)
    return kept, checks


class RestSite(BaseModel):
    site: Literal["unclear", "private", "elsewhere", "unspecified"]
    place_words: str


def _rest_site(raw, source):
    from llm.gateway import LLMError, generate
    frame = {"whole_input": raw, "focus": source}
    system = """Where does the player choose to spend the wait in the focus? Resolve references using the whole input.
Private means using this inn's private guest accommodation, even when the guest only assumes they have it.
Elsewhere means choosing a different physical spot, including a shared part of the inn or outdoors.
Unspecified means the player undertakes a wait without choosing a spot. A request to acquire lodging
without saying it is already theirs leaves buying the room to the ordinary trade action.
Unclear means the wait or its site is hypothetical, reported or ambiguous. For private or elsewhere,
copy the exact words from the focus identifying or referring to the chosen spot. For unspecified leave place_words empty."""
    try:
        read = generate("audit_compare", system, json.dumps(frame, ensure_ascii=False), RestSite,
                        temperature=0.0, max_tokens=130, retries=0)
    except LLMError:
        return "unclear", ""
    if read.site in {"private", "elsewhere"} and read.place_words.strip() and read.place_words in source:
        return read.site, read.place_words
    if read.site == "unspecified" and not read.place_words.strip():
        return read.site, ""
    return "unclear", ""


def _room_destinations(ctx, raw, plan):
    if not ctx.room_services:
        return plan
    out = []
    for step in plan:
        prior = getattr(out[-1], "_agreement", None) if out else None
        private = step.destination in ctx.room_services
        if not getattr(step, "_agreement", None) and step.kind in {"move", "wait"}:
            # (c154) A bare length belongs to the previous destination. A separate wait keeps its own place.
            source = step._source_clause
            if step.kind == "wait":
                entered = prior and prior.purpose == "enter_room"
                if entered and not step.destination and clock.said_hours(source, ctx.minute) is not None:
                    private = True
                else:
                    site, words = _rest_site(raw, source)
                    private = site == "private"
                    if site in {"elsewhere", "unclear"}:
                        purpose = "rest_elsewhere" if site == "elsewhere" else "unclear"
                        step._agreement = Prepared(ctx.actor, ctx.place, raw, source, ctx.revision, purpose, rest_site=words)
                if private and entered:
                    out.pop()
            if private:
                purpose = "rest_in_room" if step.kind == "wait" else "enter_room"
                step._agreement = Prepared(ctx.actor, ctx.place, raw, source, ctx.revision, purpose)
        out.append(step)
    return out
