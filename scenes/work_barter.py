"""Shop goods or services earned by completing an employer's standing offer of work."""
from dataclasses import dataclass, replace
from hashlib import sha256
import re

from engine import clock, money, obligations, pools, public_identity, questions, regard
from engine.domain_events import Worked
from engine.names import cap_first
from engine.relevance import stem
from engine.typed_trade import coin_amount
from llm.gateway import LLMError, generate
from llm.contracts import BarterWorkDecision
from scenes import trade_narration
from scenes.work_actions import W


RECEIPTS = W["barter_receipts"]


@dataclass(frozen=True)
class Bargain:
    kind: str
    task: str = ""
    reward: str = ""
    condition: str = ""
    employer: str = ""
    worker_id: str = ""
    employer_id: str = ""
    offer_id: str = ""


_EARN = re.compile(r"(?:(?:could|can|may) i|i would like to|i want to) (?:earn|get|have) (.+?) by (.+)")
_EXCHANGE = re.compile(r"(?:(?:could|can|may) i|i offer to|i(?:'ll| will)) (.+?) (?:in (?:exchange|return) for|in trade for) (.+)")
_CONDITION = re.compile(r"\s+(?:when|once|after|before|if|provided|unless|until|as long as|at|during|only|tomorrow|tonight)\b.*")
_TIMING = re.compile(r"(?:(?:only )?(?:when|once|after|before|at|during|tomorrow|tonight))\b")
_ACCEPT = {"i accept the work", "i accept the work now", "i take the job", "i'll do the work", "i'll do the work now",
           "i accept the job", "i agree to the work", "i'll take the job", "i accept the job now"}
_DECLINE = {"i decline the work", "i turn down the work", "i decline the job", "i turn down the job", "no thanks to the work"}
_PAYMENT = re.compile(r"\b(?:in (?:exchange|return) for|paid (?:in|with)|(?:ask|asking) for|(?:pay|payment|reward|owe|owed|promised))\b")
_VOLUNTEER = re.compile(r"(?:i(?:'ll| will)? )?(?:volunteer|help|work|pitch in)(?: [a-z ']+)? (?:for free|unpaid|without (?:payment|pay)|as a volunteer)")
_NEGATED = re.compile(r"\b(?:no|not|never|cannot|\w+n't)\b")
_BEGIN_JOB = re.compile(r"i (?:accept|agree to) (?:the|your) (?:work|job|offer|terms) and (?:i )?(?:start|begin) (.+)")
_WORK_STEPS = {"work", "talk", "other", "haggle", "buy", "pick_up"}


def words(text):
    return " ".join(text.casefold().replace("’", "'").split()).rstrip(".!?")


def volunteering(text):
    line = words(text)
    return (_VOLUNTEER.fullmatch(line) is not None and not text.strip().endswith("?")
            and not _NEGATED.search(line) and not _CONDITION.search(line))


def timing_clause(clause):
    return _TIMING.match(clause) and not re.search(r"\b(?:if|unless|provided|and|or|but)\b", clause)


def read(text, plan):
    line = words(text)
    kinds = {step.kind for step in plan}
    if not kinds or not kinds <= _WORK_STEPS:
        return None
    speaker = ""
    addressed = re.fullmatch(r"([a-z ']+), ((?:could|can|may) i .+)", line)
    if addressed:
        speaker, line = addressed.groups()
    match = _EARN.fullmatch(line)
    other = _EXCHANGE.fullmatch(line)
    if match or other:
        reward, task = match.groups() if match else reversed(other.groups())
        condition = _CONDITION.search(task)
        if condition:
            task = task[:condition.start()]
        if (re.fullmatch(r"[a-z][a-z ']*", task) and re.fullmatch(r"[a-z][a-z ']*", reward)
                and not re.search(r"\b(?:and|or|but|then|not|never)\b", task + " " + reward)):
            reward, _, source = reward.partition(" from ")
            if speaker and source and source != speaker:
                return Bargain("unsettled")
            clause = condition[0].strip() if condition else ""
            kind = "conditional" if clause and not timing_clause(clause) else "offer"
            return Bargain(kind, task.strip(), reward.strip(), clause, speaker or source)
        return Bargain("unsettled")
    if line in _ACCEPT and not text.strip().endswith("?"):
        return Bargain("accept")
    base, prep, addressee = line.partition(" from ")
    if prep and base in _ACCEPT and not text.strip().endswith("?"):
        return Bargain("accept", employer=addressee)
    possessive = re.fullmatch(r"i (?:accept|take) (.+)'s (?:job|work)(?: now)?", line)
    if possessive and not text.strip().endswith("?"):
        return Bargain("accept", employer=possessive[1])
    if line in _DECLINE and not text.strip().endswith("?"):
        return Bargain("decline")
    if "work" in kinds and not volunteering(text) and _PAYMENT.search(line):
        return Bargain("perform")
    return None


def employer_names(npc, actor):
    label = npc.label(actor).casefold()
    return {label.removeprefix("the "), label.split()[-1], npc.role.replace("_", " ")}


def addressed(ws, actor, deal):
    people = [n for n in ws.present if not n.gone and n.location == ws.player_of(actor).location]
    if deal and deal.employer_id:
        return [n for n in people if n.id == deal.employer_id]
    if deal and deal.employer:
        target = deal.employer.removeprefix("the ")
        return [n for n in people if target in employer_names(n, actor)]
    return [ws.partner] if ws.partner and ws.partner in people else people


def candidates(ws, actor, people, wanted):
    bare = re.sub(r"^(?:another|a|an|the|some) ", "", wanted)
    matches = []
    for npc in people:
        if not clock.in_hours(ws.minutes, ws.world.roles[npc.role].hours):
            continue
        for ware in ws.wares_of(npc):
            if ware.kind not in {"item", "material", "room", "meal", "drink"}:
                continue
            name = re.sub(r"^(?:a|an|the|some) ", "", ware.name.casefold())
            aliases = {name, ware.id, ware.item, name.split(" of ")[0], name.split(" for ")[0]}
            if bare in aliases:
                matches.append((npc, ware))
    return matches


@dataclass(frozen=True)
class Performance:
    task: str
    starts: bool
    condition: str
    consideration: str
    claim: str


def performance(text):
    if text.strip().endswith("?"):
        return None
    line = words(text)
    first, sep, rest = line.partition(". ")
    claim = ""
    if sep:
        follow = re.fullmatch(r"(?:when|once|after) i finish,? i (?:ask for|collect|claim) (.+?)(?: we (?:talked about|agreed on))?", rest)
        if not follow:
            return None
        claim = follow[1]
    joined = _BEGIN_JOB.fullmatch(first)
    match = joined or re.fullmatch(r"(?:i will |i'll |i )(.+)", first)
    if not match:
        return None
    action = match[1]
    onset = re.match(r"(?:start|begin) (?:to )?", action)
    if onset:
        action = action[onset.end():]
    condition = _CONDITION.search(action)
    if condition:
        action = action[:condition.start()]
    task, _, consideration = action.partition(" for ")
    now = task.endswith(" now") or consideration.endswith(" now")
    return Performance(task.removesuffix(" now"), bool(joined or onset or now), condition[0] if condition else "",
                       consideration.removesuffix(" now"), claim)


def matches_task(first, second):
    return [stem(w) for w in first.split()] == [stem(w) for w in second.split()]


def reward_matches(ws, actor, npc, job, wanted):
    if job.get("reward"):
        return any(ware.id == job["reward"] for _, ware in candidates(ws, actor, [npc], wanted))
    return coin_amount(wanted) == job["pay"]


def immediate_start(terms):
    return terms.get("start", "now" if terms.get("counter") else "during_shift") == "now"


def matches_terms(ws, actor, performance, npc, entry):
    terms = entry.data["terms"]
    offered = performance.consideration
    if offered and offered.removeprefix("the ") not in employer_names(npc, actor):
        if not reward_matches(ws, actor, npc, terms, offered):
            return False
    return not performance.claim or reward_matches(ws, actor, npc, terms, performance.claim)


def bind_work(ws, actor, deal, jobs, performance):
    if performance and (not deal or deal.kind == "perform"):
        matching = [(npc, entry) for npc, entry in jobs if matches_task(performance.task, entry.data["terms"]["task"])]
        if matching:
            eligible = [(npc, e) for npc, e in matching if matches_terms(ws, actor, performance, npc, e)]
            jobs = eligible or matching
            accepts = (len(eligible) == 1 and not performance.condition
                       and (performance.starts or not immediate_start(eligible[0][1].data["terms"])))
            deal = Bargain("accept" if accepts else "remind")
    if deal and deal.kind in {"accept", "decline", "perform", "cash", "remind"}:
        if deal.kind == "cash":
            jobs = [(npc, e) for npc, e in jobs if cash_terms(e.data["terms"], deal)]
        if len(jobs) == 1:
            npc, entry = jobs[0]
            return replace(deal, worker_id=actor, employer_id=npc.id, offer_id=entry.ref)
        return Bargain("ambiguous" if jobs else "unsettled")
    return deal


def mentions_reward(ws, people, text):
    if re.search(r"\b(?:in (?:exchange|return) for|payment|pay|reward|owe|owed|promised)\b", words(text)):
        return True
    tokens = set(re.findall(r"[a-z]+", words(text)))
    return any(tokens.intersection(w for w in re.findall(r"[a-z]+", ware.name.casefold()) if w not in {"a", "an", "the", "for", "of"})
               for n in people for ware in ws.wares_of(n))


def independent(plan):
    # (c130) An unrelated chore is still an attempted act, even when somebody here has offered employment.
    return [st.model_copy(update={"kind": "other", "target": ""}) if st.kind == "work" else st for st in plan]


def prepare(ws, actor, text, plan):
    deal = read(text, plan)
    work_step = any(st.kind == "work" for st in plan)
    if not plan or (not deal and not work_step and not re.match(r"i(?:'ll| will)? ", words(text))):
        return plan
    performed = performance(text) if deal is None or deal.kind == "perform" else None
    if performed and performed.consideration:
        named = addressed(ws, actor, Bargain("perform", employer=performed.consideration))
        if named:
            deal = Bargain("perform", employer=performed.consideration)
    people = addressed(ws, actor, deal)
    jobs = [(npc, e) for npc in people if (e := obligations.addressed(ws, "work", npc, actor))]
    in_kind = any(e.data["terms"].get("reward") for _, e in jobs)
    line = words(text)
    if deal and deal.kind == "perform" and not mentions_reward(ws, people, text):
        deal = None
    if deal and deal.kind == "offer" and coin_amount(deal.reward) is not None:
        if (not deal.condition and re.match(r"i(?:'ll| will) ", line) and not text.strip().endswith("?")
                and any(cash_terms(e.data["terms"], deal) for _, e in jobs)):
            deal = Bargain("cash", deal.task, deal.reward)
        else:
            deal = Bargain("unsettled")
    if not deal and work_step and (_NEGATED.search(line) or (" for " in line or mentions_reward(ws, people, text))
                                  and (text.strip().endswith("?") or _CONDITION.search(" " + line))):
        deal = Bargain("unsettled")
    if (not deal or deal.kind == "perform") and jobs and re.fullmatch(
            r"(?:i )?(?:do|complete|finish) the (?:work|job)(?: and (?:take|collect) (?:the|my) pay)?", line):
        deal = Bargain("accept")
    if jobs and _BEGIN_JOB.fullmatch(line) and not deal:
        deal = Bargain("perform")
    # (c147) Reading a question as an action never gives it authority over the worker's shift.
    if deal and deal.kind in {"accept", "decline", "cash", "perform"} and questions.asks(text):
        deal = Bargain("remind", employer=deal.employer)
        performed = None
    deal = bind_work(ws, actor, deal, jobs, performed)
    if not deal and (not work_step or not {st.kind for st in plan} <= _WORK_STEPS):
        return plan
    if not deal and not volunteering(text) and not in_kind:
        task, sep, reward = words(text).partition(" for ")
        if sep and candidates(ws, actor, people, reward):
            source = re.fullmatch(r"(?:i'll |i will |i )([a-z][a-z ']*)", task)
            if source and not _CONDITION.search(task) and not re.search(r"\b(?:not|and|or|never|then)\b", task):
                deal = Bargain("offer", source[1], reward)
            else:
                deal = Bargain("unsettled")
        elif sep and not any(reward in {npc.label(actor).casefold(), npc.role, "the " + npc.role} for npc in people):
            deal = Bargain("unsettled")
    if not deal:
        if not volunteering(text):
            return independent(plan)
        deal = Bargain("volunteer")
    # (c130) The work and the request for its pay are one exchange and cannot commit separately.
    principal = next((st for st in plan if st.kind == "work"), plan[0])
    principal._work_bargain = replace(deal, worker_id=actor)
    consumed = line.partition(" and ")[0] if _BEGIN_JOB.fullmatch(line) else ""
    return [st for st in plan if st is principal or st.kind not in _WORK_STEPS
            or st.kind == "talk" and st.speech and words(st.speech) not in {consumed, line} and not mentions_reward(ws, people, st.speech)
            and not re.search(r"\b(?:job|work|wage)\b", words(st.speech))]


def show(ws, npc, item, kind, public, stock_ids=(), *, room_until=None, keep_receipt=False):
    seller = npc.label(ws.acting) if npc else ""
    prefix = public
    if room_until is not None:
        public += " " + trade_narration.room_receipt(room_until, ws.minutes)
    outcome = trade_narration.ActionOutcome(public, public=public, kind=kind, seller=seller, item=item, stock_ids=stock_ids,
                                           room_until=room_until, shown_at=ws.minutes, before_room=prefix)
    if keep_receipt:
        # (c154) A crash before the passage leaves the same receipt the outstanding operation will show.
        ws.store.save_story(ws.recent_narration, {"type": "receipt", "receipt": trade_narration.recovery_receipt(outcome)})
    ws.narrate(outcome)


def unresolved(ws, npc=None, item=""):
    seller = cap_first(npc.label(ws.acting)) if npc else RECEIPTS["no_employer"]
    what = f" for {item}" if item else ""
    show(ws, npc, item, "unsettled",
         RECEIPTS["no_agreement"].format(seller=seller, reward=what))


def duration(ws, minutes):
    return minutes // 2 if ws.owns("tireless_tending") else minutes


def perform_shift(ws, actor, minutes):
    """(c154) A paid shift costs the same time and exertion under either kind of agreement."""
    elapsed = duration(ws, minutes)
    ws.advance(elapsed, exert=True)
    if not ws.owns("tireless_tending"):
        c = ws.player_of(actor).character
        spend = pools.maximum(c, "stamina") * W["stamina_per_hour"] / 100 * minutes / 60
        c.stamina = max(0, pools.current(c, "stamina") - spend)
    return elapsed


def can_finish(ws, npc, minutes):
    hours = ws.world.roles[npc.role].hours
    left = clock.minutes_until_hour(ws.minutes, hours[1] % 24)
    return clock.in_hours(ws.minutes, hours) and duration(ws, minutes) <= left


def terms_line(ws, npc, terms):
    how_long = clock.describe_duration(terms["duration"] if "duration" in terms else duration(ws, terms["minutes"]))
    seller = cap_first(npc.label(ws.acting))
    template = RECEIPTS["counter" if immediate_start(terms) else "offer"]
    return template.format(seller=seller, reward=terms.get("reward_name") or money.words(terms["pay"]),
                           duration=how_long, task=terms["task"])


def cash_terms(job, deal):
    return not job.get("reward") and job["pay"] == coin_amount(deal.reward) and matches_task(deal.task, job["task"])


def offer(ws, actor, deal, people):
    matches = candidates(ws, actor, people, deal.reward)
    if len(matches) != 1:
        unresolved(ws, people[0] if len(people) == 1 else None)
        return
    npc, ware = matches[0]
    price = ws.quote_ware(npc, ware).price
    minutes = max(W["min_minutes"], round(price * 60 / W["wage_per_hour"]))
    face = public_identity.face_of(ws, actor)
    previous = obligations.presented(ws.store, "work", npc, actor, face)
    prior = previous.data["terms"] if previous else {}
    if (not can_finish(ws, npc, minutes) or minutes > W["max_minutes"]
            or ware.kind == "room" and ws.player_of(actor).room == npc.location and ws.player_of(actor).room_until > ws.minutes):
        unresolved(ws, npc, ware.name)
        return
    shift_end = ws.minutes + clock.minutes_until_hour(ws.minutes, ws.world.roles[npc.role].hours[1] % 24)
    if (prior.get("reward") == ware.id and prior["task"] == deal.task and prior.get("condition") == deal.condition
            and prior.get("shift_end") == shift_end):
        show(ws, npc, ware.name, "work_offer", terms_line(ws, npc, prior))
        return
    role = ws.world.roles[npc.role]
    prompt = (f"Employer: {npc.label(actor)}, {role.description}\nPlace: {ws.place.name}. "
              f"Disposition toward worker: {regard.of(npc, face).trust}/100.\n"
              f"Proposed labor: {deal.task}. Reward from their own wares: {ware.name}. "
              f"Time at a fair wage: {clock.describe_duration(minutes)}.")
    signature = sha256((prompt + deal.condition).encode()).hexdigest()
    if regard.of(npc, face).declined_work == signature:
        unresolved(ws, npc, ware.name)
        return
    try:
        willing = generate("work_barter_decide",
                           "Decide whether this employer could use this ordinary task here, is willing to pay the stated "
                           "reward and could have one worker carry it out in the stated time during their shift. "
                           "A harmful, impossible, trivial or unrelated task is grounds to decline. Return a boolean.",
                           prompt, BarterWorkDecision, temperature=0.1).willing
    except LLMError:
        unresolved(ws, npc, ware.name)
        return
    if not willing:
        regard.own(npc, face).declined_work = signature
        ws.store.save_npc(npc)
        unresolved(ws, npc, ware.name)
        return
    terms = {"task": deal.task, "pay": 0, "minutes": minutes, "reward": ware.id, "reward_name": ware.name,
             "place": npc.location, "condition": deal.condition, "start": "now" if deal.condition else "during_shift",
             "shift_end": shift_end}
    obligations.close(ws.store, previous, "withdrawn", "other_work", ws.minutes, npc=npc)
    obligations.open_(ws.store, "work", npc.id, actor, deal.task, ws.minutes, terms, face=face)
    ws.store.save_npc(npc)
    show(ws, npc, ware.name, "work_offer", terms_line(ws, npc, terms))


def take(ws, actor, npc, entry):
    terms = entry.data["terms"]
    if terms.get("condition") and not timing_clause(terms["condition"]):
        obligations.close(ws.store, entry, "withdrawn", "terms_changed", ws.minutes, remember=False)
        show(ws, npc, terms["reward_name"], "unsettled", RECEIPTS["conditional"].format(reward=terms["reward_name"]))
        return
    player = ws.player_of(actor)
    ware = next((w for w in ws.wares_of(npc) if w.id == terms["reward"]), None)
    if (not ware or terms["place"] != player.location or ws.minutes >= terms["shift_end"] or not can_finish(ws, npc, terms["minutes"])
            or ware.kind == "room" and player.room == player.location and player.room_until > ws.minutes):
        obligations.close(ws.store, entry, "withdrawn", "day_over" if not can_finish(ws, npc, terms["minutes"]) else "terms_changed",
                          ws.minutes, remember=False)
        unresolved(ws, npc, terms["reward_name"])
        return
    minutes = perform_shift(ws, actor, terms["minutes"])
    _, stowed = ws.fulfill_ware(actor, npc, ware, 1, 1)
    regard.step(npc, public_identity.face_of(ws, actor), W["trust_on_finish"], cause="work done", minute=ws.minutes)
    obligations.close(ws.store, entry, "taken", "done", ws.minutes, npc=npc)
    ws.notice(WorkPaidInKind(minute=ws.minutes, place=player.location, witnesses=(npc.id,), npc=npc.id,
                             name=npc.label(actor), task=terms["task"], reward=ware.name), npc)
    ws.store.save_npc(npc)
    ws.store.save_player(player, actor)
    receipt = RECEIPTS["completed"].format(duration=clock.describe_duration(minutes), seller=npc.label(actor),
                                           task=terms["task"], reward=ware.name)
    if ware.kind in {"item", "material"}:
        receipt += " " + RECEIPTS["ground" if stowed.left is not None else "pack"]
    elif ware.kind in {"meal", "drink"}:
        receipt += " " + RECEIPTS[ware.kind]
    show(ws, npc, ware.name, "work_done", receipt, stock_ids=stowed.stock_ids if stowed else (),
         room_until=player.room_until if ware.kind == "room" else None)


@dataclass(frozen=True)
class WorkPaidInKind(Worked):
    reward: str = ""

    def victim_line(self):
        return f"{{them}} did the work I asked, {self.task}, and received {self.reward}."


def handle(ws, actor, deal, text):
    if deal.worker_id != actor or ws.acting != actor:
        unresolved(ws)
        return
    people = addressed(ws, actor, deal)
    if deal.kind == "ambiguous":
        show(ws, None, "", "unsettled", RECEIPTS["ambiguous"])
        return
    if deal.kind == "conditional":
        matches = candidates(ws, actor, people, deal.reward)
        if len(matches) == 1:
            npc, ware = matches[0]
            show(ws, npc, ware.name, "unsettled", RECEIPTS["conditional"].format(reward=ware.name))
        else:
            unresolved(ws, people[0] if len(people) == 1 else None)
        return
    if deal.kind == "offer":
        offer(ws, actor, deal, people)
        return
    if deal.kind == "volunteer":
        npc = people[0] if len(people) == 1 else None
        ws.unpaid_work(actor, npc, text)
        return
    # (c147) A later offer from the same person cannot spend an earlier agreement.
    npc = next((n for n in people if n.id == deal.employer_id), None)
    entry = obligations.addressed(ws, "work", npc, actor) if npc else None
    if not entry or entry.ref != deal.offer_id:
        unresolved(ws, people[0] if len(people) == 1 else None)
        return
    terms = entry.data["terms"]
    if deal.kind == "decline":
        obligations.close(ws.store, entry, "released", "refused", ws.minutes, remember=False)
        reward = terms.get("reward_name") or money.words(terms["pay"])
        statement = RECEIPTS["declined"].format(seller=npc.label(actor), reward=reward)
        show(ws, npc, reward, "unsettled", statement)
        return
    if deal.kind in {"accept", "cash"}:
        if terms.get("reward"):
            take(ws, actor, npc, entry)
        else:
            ws.finish_wage_work(actor, npc, entry, text)
        return
    show(ws, npc, terms.get("reward_name", ""), "work_offer", terms_line(ws, npc, terms))
