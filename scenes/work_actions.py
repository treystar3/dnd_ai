"""Odd jobs for NPCs, and skinning or butchering what you kill."""

import random
import re

from engine import obligations, public_identity, regard
from engine import addressing, clock, crafting, inventory as inv, items, loot, money, pools, purse
from engine import wages
from engine.wages import DECLINES_PAY, PAY_WORDS, PLACEHOLDER_TASKS, TASK_WORDS, W, task_named
from llm.contracts import WorkOffer
from scenes import plan_repairs
from llm.gateway import LLMError, generate
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

TAKE_WORK = re.compile(r"(?:(?:accept|take|do|start|finish) (?:the|that|this|your|my) (?:job|work|task|offer)|"
                       r"(?:accept|take|do) it|accept|get to work|work for you)(?: you (?:mentioned|offered)| now| right away)?")


def _work_chosen(text: str, job) -> str:
    """(c101) The character's own undertaking, checked before spending their time or settling an employer's offer."""
    for sentence, quoted in addressing.parts(text.lower()):
        if sentence.endswith("?") or plan_repairs.TELLS.search(sentence):
            continue
        for clause in re.split(r"\bbut\b|[;]", sentence):
            if re.search(r"\b(?:if|unless|not|never|cannot)\b|n't\b", clause):
                continue
            free = bool(DECLINES_PAY.search(clause))
            for piece in re.split(r"\b(?:and(?: then)?|then)\b", clause):
                deed = re.sub(r"^(?:i(?:'ll| will| am going to)?\s+|let me\s+)", "", piece.strip(" .,!"))
                if job and not free and TAKE_WORK.fullmatch(deed) and (not quoted or text.lstrip().startswith(tuple(addressing.QUOTES))):
                    return "paid"
                if quoted or not deed:
                    continue
                action = re.sub(r"^(?:help(?: (?:you|them))?|(?:start|begin)(?: to)?)\s+", "", deed)
                if job and wages.undertakes(job["task"], action):
                    return "help" if free else "paid"
                helps = re.match(r"help\b(?!\s+myself\b)", deed) or re.match(r"work(?:ing)?\s+(?:the|with|alongside|beside)\b", action)
                labor = TASK_WORDS.match(deed) and (free or re.search(r"\b(?:for you|with you|beside|alongside)\b", deed))
                if helps or labor:
                    return "help"
    return ""


def offer_open(store, npc, who: str, face: str = "") -> dict | None:
    """The work this person has offered the character `who`, if the offer stands: its terms {task, pay, minutes}. (f481) An offer no longer
    stands for a reason, never by the clock: the working day is over, the character left town, other work was offered in its place
    (engine/obligations.py; f395's six hours are gone)."""
    e = obligations.presented(store, "work", npc, who, face)
    return dict(e.data.get("terms") or {}) if e is not None else None


def settled(offer, said: str = "") -> WorkOffer | None:
    """(f726) An offer of work held to honest wages, or None when it names no real task (empty, 'none', a template echo). The one
    rule, for an offer recorded and for one a person is about to speak of (engine/reply.py take). (f844) Its length is the reader's
    only when `said`, the person's own line, states one (clock.backs); else the job's default, whatever the reader made up."""
    task = offer.task.strip()
    if not task or task.lower() in PLACEHOLDER_TASKS or "with the work described" in task.lower():
        return None
    stated = offer.minutes if clock.backs(said) == "length" and offer.minutes > 0 else W["default_minutes"]
    minutes = max(W["min_minutes"], min(W["max_minutes"], stated))      # (f844) a stated length past the job's bounds: no one to refuse
    low, high = wages.pay_range(minutes)
    pay = round(max(low, min(high, offer.pay or W["wage_per_hour"] * minutes / 60)))
    return WorkOffer(task=task, pay=max(1, pay), minutes=minutes)


class WorkActions:
    REPAIRS = (plan_repairs.Repair("carcass_part", 168, "carcass_part",
                                   "a part a fresh kill here yields, named in an improvised step or a pick-up of nothing lying here, is the harvest (f690)"),)

    def handle_lodging(self, intent, decision):
        """Apply a prepared agreement clause. False lets the existing physical-action writer attempt the job."""
        from engine import operation
        from scenes import lodging_agreement as agreement
        actor = self.acting
        op = operation.current()
        npc = next((n for n in self.present if n.id == decision.issuer and not n.gone), None)
        if (op is None or op.actor != actor or decision.actor != actor or op.text != decision.raw
                or self.player_of(actor).location != decision.place):
            self.ask_back("unclear", decision.raw, "The situation changed before the terms could be acted on.", lodging=True)
            return True
        purpose = decision.purpose
        if purpose == "rest_in_room":
            self.on_wait(intent, decision.clause, room_at=decision.place)
            return True
        if purpose == "rest_elsewhere":
            self.on_wait(intent, decision.clause, other_site=decision.rest_site)
            return True
        if purpose == "enter_room":
            if self.may_use_room(actor, decision.place):
                console.note(agreement.booking_line(self, actor))
            return True
        if decision.topic == "object_unavailable" and npc:
            from engine import object_work
            from scenes import work_barter
            visible = next((o for o in object_work.candidates(self, actor) if o["ref"] == decision.object_ref), None)
            same = visible and visible["incarnation"] == decision.incarnation and (decision.incarnation or decision.revision == op.revision_seen)
            condition = (visible["name"][:1].upper() + visible["name"][1:] + " is intact. ") if same and visible["state"] == "here" else ""
            receipt = work_barter.RECEIPTS["no_agreement"].format(seller=cap_first(npc.label(actor)), reward=" under those terms")
            work_barter.show(self, npc, "", "unsettled", condition + receipt)
            return True
        if purpose in {"offer", "counter"}:
            row = agreement.quote(self, actor, decision.issuer, decision.task, target_ref=decision.object_ref,
                                  start_now=decision.start_now, previous_ref=decision.offer_ref,
                                  previous_version=decision.version, observed_revision=decision.revision,
                                  observed_incarnation=decision.incarnation)
            if row and npc:
                if self.partner and self.partner.id != npc.id:
                    self.end_conversation()
                self.partner, self.last_spoken = npc, npc.id
            return True
        if purpose in {"inspect", "question"}:
            if agreement.answer_status(self, actor, decision.issuer, terms=purpose == "question",
                                       ref=decision.offer_ref, version=decision.version):
                return True
            self.ask_back("unclear", decision.clause, "No local lodging provider was identified for this record.", lodging=True)
            return True
        if purpose in {"accept", "perform", "accept_perform", "decline"}:
            physical = decision.performance == "mend" and purpose in {"perform", "accept_perform"}
            command = "accept" if physical and purpose == "accept_perform" else purpose
            applied = agreement.decide(self, actor, decision.issuer, decision.offer_ref, decision.version, command)
            return not (physical and applied)
        if npc and purpose != "unclear":
            intent.target, intent.speech = npc.id, decision.clause
            self.pending_check = "These words are conversation only. They do not change the standing terms, perform work or make a payment."
            self.on_talk(intent, decision.clause, answer_only=True)
        else:
            self.ask_back("unclear", decision.clause, "No unique current lodging agreement or intended employer was identified.", lodging=True)
        return True

    def booking_evidence(self, npc, actor_id):
        """(c154) Only the lodging provider can speak from this guest's booking at this place."""
        from scenes.trade_narration import room_deadline
        guest = self.player_of(actor_id)
        if npc.location != guest.location:
            return ""
        if any(w.kind == "room" for w in self.wares_of(npc)):
            from scenes import lodging_agreement
            status = (f"booked until {room_deadline(guest.room_until, self.minutes)}"
                      if guest.room == npc.location and guest.room_until > self.minutes else "no current booking and no checkout time")
            terms = []
            for job in lodging_agreement.candidates(self, actor_id):
                if job["issuer"] == npc.id:
                    length = f" ({clock.describe_duration(job['duration'])})" if job["duration"] else ""
                    terms.append(f"{job['state']}: {job['task']}{length} for {job['reward_name']}")
            return f"Your lodging record for this guest here: {status}. Your outstanding lodging agreements with them: {', '.join(terms) or 'none'}."
        if any(w.kind == "room" for other in self.present for w in self.wares_of(other)):
            return "Another person keeps the lodging records here. You do not know a guest's booking or checkout."
        return ""

    @staticmethod
    def stems(words: str) -> list[str]:
        return [inv._stem(w) for w in re.findall(r"[a-z]+", words.lower()) if w != "s"]

    def fresh_carcasses(self, state):
        return [k for k in state.carcasses if self.minutes - k["minute"] < W["carcass_hours"] * 60]

    def carcass_parts(self, place: str) -> list[str]:
        """What the fresh carcasses at a place yield, each name as its stemmed words: their materials and goods (f690)."""
        state = self.store.load_place(place)
        fresh = {k["creature"] for k in self.fresh_carcasses(state)}
        names = [m.name for m in items.MATERIALS.values() if fresh & set(m.drops_from)]
        names += [g.name for g in inv.GOODS.values() if fresh & set(g.drops_from)]
        return [" ".join(self.stems(n)) for n in names]

    def carcass_part(self, text: str, plan: list) -> list | None:
        """(f690) Plucking a griffon's down, read as an improvisation, is the harvest; a harvest already read keeps it one."""
        if not any(a.kind in ("other", "pick_up") for a in plan):
            return None
        place = self.player_of(self.acting).location
        parts = self.carcass_parts(place)
        if not parts:
            return None
        def names_part(words: str) -> bool:                  # the part's own name, in order: "hides behind the wolf" is no wolf hide
            said = f" {' '.join(self.stems(words))} "
            return any(f" {p} " in said for p in parts)
        ground, made = None, []
        for a in plan:
            own = f"{a.summary} {a.item}" if (a.summary or a.item) else (text if len(plan) == 1 else "")
            if a.kind == "pick_up" and names_part(own):
                if ground is None:
                    ground = inv.ground_items(self.store.load_place(place), self.minutes)
                if not inv.find(ground, a.item or text):
                    a.kind = "harvest"
                    made.append(a)
            elif a.kind == "other" and names_part(own):
                a.kind = "harvest"
                made.append(a)
        return [a for k, a in enumerate(plan) if not (any(a is m for m in made) and any(b.kind == "harvest" for b in plan[:k]))] or plan

    promises_pay = staticmethod(wages.promises_pay)

    def spoken_offer(self, offer, speech: str, asked: str) -> WorkOffer | None:
        """(c101) A proposed job needs an undertaking in the speaker's words and compatible terms."""
        line = speech.lower().replace("’", "'")
        if not task_named(offer.task, line) or DECLINES_PAY.search(line):
            return None
        implicit = not PAY_WORDS.search(line) and TASK_WORDS.search(asked) and wages.asks_worker(offer.task, line)
        if not wages.promises_pay(line, offer.task) and not implicit:
            return None
        try:
            stated_pay, stated_time = wages.terms(line, self.minutes)
        except ValueError:
            return None
        values = offer.model_copy(update={"pay": stated_pay if stated_pay is not None else offer.pay,
                                         "minutes": stated_time if stated_time is not None else offer.minutes})
        agreed = settled(values, speech)
        if agreed is None or (stated_pay is not None and stated_pay != agreed.pay) or (stated_time is not None and stated_time != agreed.minutes):
            return None
        return agreed

    def inferred_offer(self, npc, speech: str) -> WorkOffer | None:
        """The NPC promised pay without making a formal offer: read the task off what they said, at honest wages. (f420) A reading with
        no real task ('', 'none', '0') is no offer: before, it became 'odd jobs at a fair wage', half the night's offers were made up so,
        and people then spoke of work they never offered."""
        try:
            got = generate("work_offer_read",
                           "Read the villager's line. If they are offering the stranger paid work, give the task as a short phrase "
                           "(like 'load the grain onto the wagon'), how many minutes it should take, and the pay in copper "
                           "(0 if no amount was named). Respond only with JSON.",
                           f"{npc.label(self.acting)} says: {speech}", WorkOffer, temperature=0.1, max_tokens=120)
        except LLMError:                              # (f459) only the model's failure: a replay's parting (an Interrupt) passes through
            return None
        task = got.task.strip().strip(".").lower()
        if not task or task.isdigit() or task in ("none", "no", "n/a", "nothing", "no task", "not an offer") or task in PLACEHOLDER_TASKS:
            return None
        return got

    def record_work_offer(self, offer, npc, said: str | None = None) -> None:
        """Keep an NPC's job offer, held to honest wages. An offer with no real task (empty, 'none', a template echo) is not an offer.
        (f844) `said`: the line the offer was read from; by default the person's last line in the conversation."""
        if said is None:
            said = next((line for who, line in reversed(self.convo) if who == npc.name), "")
        got = settled(offer, said)
        if got is None:
            console.debug(f"work offer thrown out: task '{offer.task.strip()}' is not a real job")
            return
        face = public_identity.face_of(self, self.acting)
        obligations.close(self.store, obligations.presented(self.store, "work", npc, self.acting, face), "withdrawn", "other_work", self.minutes, npc=npc)
        obligations.open_(self.store, "work", npc.id, self.acting, got.task, self.minutes,
                          terms={"task": got.task, "pay": got.pay, "minutes": got.minutes}, face=face)
        self.store.save_npc(npc)
        console.debug(f"Work offered: {got.task} - {money.words(got.pay)}, about "
                     f"{clock.describe_duration(got.minutes)}.")

    def worker_for(self, intent):
        if intent.target:
            return next((n for n in self.present if n.id == intent.target), None)
        for nid in (self.partner.id if self.partner else "", self.last_spoken or ""):
            npc = next((n for n in self.present if n.id == nid), None)
            if npc:
                return npc
        employers = [n for n in self.present if obligations.addressed(self, "work", n)]
        return employers[0] if len(employers) == 1 else None

    def on_work(self, intent, text: str) -> None:
        npc = self.worker_for(intent)
        entry = obligations.addressed(self, "work", npc) if npc else None
        job = entry.data["terms"] if entry else None
        if inv.RULES["bind_typed_trades"]:
            from scenes import work_barter
            work_barter.unresolved(self, npc)
            return
        if job and job.get("reward"):
            from scenes import work_barter
            steps = work_barter.prepare(self, self.acting, text, [intent])
            if deal := getattr(steps[0], "_work_bargain", None):
                work_barter.handle(self, self.acting, deal, text)
            else:
                self.on_other(steps[0], text)
            return
        choice = _work_chosen(text, job)
        if not choice or (intent.target and npc is None):
            from engine import failures, streams
            rng = streams.keyed("work_refusal", self.acting, intent.target or "", self.store.meta.turn)
            line = failures.stood_lines([{"kind": "not_done", "facts": {"what": job["task"] if job else "the work"}}], rng)[0]
            self.refuse_for(self.acting, line, needed_by_rest=False)
        elif choice == "paid":
            self.finish_wage_work(self.acting, npc, entry, text)
        else:
            self.unpaid_work(self.acting, npc, text)

    def finish_wage_work(self, actor_id, npc, entry, text):
        job = dict(entry.data["terms"])
        face = public_identity.face_of(self, actor_id)
        player = self.player_of(actor_id)
        c = player.character
        tending = self.owns("tireless_tending")
        self.advance(job["minutes"] // 2 if tending else job["minutes"], exert=True)
        spend = 0 if tending else pools.maximum(c, "stamina") * W["stamina_per_hour"] / 100 * job["minutes"] / 60
        c.stamina = max(0, pools.current(c, "stamina") - spend)
        job["pay"] = round(job["pay"] * (1 + (pools.mechanic(c, "good_employer") or 0) / 100))
        purse.move(c, job["pay"], "wage", by=npc.id,               # (f803) one purse: the work's passage names no amount
                   say=f"{cap_first(npc.label(actor_id))} has paid the player {money.words(job['pay'])} for the work ({job['task']}); "
                       "it is settled.")
        regard.step(npc, face, W["trust_on_finish"], cause="work done", minute=self.minutes)   # (f480)
        obligations.close(self.store, entry, "taken", "done", self.minutes, npc=npc)   # (f481)
        from engine.domain_events import Worked
        self.notice(Worked(minute=self.minutes, place=player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(actor_id),
                           task=job["task"], paid=job["pay"]), npc)
        self.store.save_player(player, actor_id)
        console.note(f"Work done: {job['task']}. {cap_first(npc.label(actor_id))} pays you {money.fmt(job['pay'])}. "
                     f"Purse: {money.fmt(c.coins)}")
        self.narrate(f"The player spends {clock.describe_duration(job['minutes'])} working: {job['task']}. When "
                     f"it's done, {npc.label(actor_id)} pays them as agreed. Tell it as a short "
                     "passage of honest work and its end. Exactly ONE job was done, over that time: do not describe it as instant, "
                     "and do not mention any other jobs or any further payment.", text)

    def unpaid_work(self, actor_id, npc, text):
        player = self.player_of(actor_id)
        c = player.character
        tending = self.owns("tireless_tending")
        minutes = 30 if tending else 60
        self.advance(minutes, exert=True)
        if not tending:
            c.stamina = max(0, pools.current(c, "stamina") - pools.maximum(c, "stamina") * W["stamina_per_hour"] / 100)
        if npc:
            times = 2 if self.owns("helping_hand") else 1
            regard.step(npc, public_identity.face_of(self, actor_id), W["unpaid_trust"] * times, cause="unpaid", minute=self.minutes)   # (f480)
            if times > 1:
                self.reputation_change("work_done")            # Helping Hand: counts twice; the deed below counts once
            self.mercy_spreads()
            from engine.domain_events import Worked
            self.notice(Worked(minute=self.minutes, place=player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(actor_id), unasked=True), npc)
        self.store.save_player(player, actor_id)
        who = f" alongside {npc.label(actor_id)}" if npc else ""
        self.narrate(f"The player spends an hour working{who}. No pay was agreed, so none changes hands - but the "
                     "help is noticed.", text)

    def on_harvest(self, intent, text: str) -> None:
        state = self.store.load_place(self.player.location)
        state.carcasses = self.fresh_carcasses(state)
        if not state.carcasses:
            self.store.save_place(state)
            self.no_record(intent, text, "There's nothing here to skin or butcher.")      # (f1006) "I skin the bark off the birch"
            return
        c = self.player.character
        chance = W["skin_chance"] + min(0.3, c.crafting_skill / 333)
        bonus = ((pools.mechanic(c, "scavenger") or 0) + (pools.mechanic(c, "butcher") or 0)) / 100
        found, bodies = [], len(state.carcasses)
        tries = {}                                           # (f288) what each kind of part came to: name -> [clean, tried], told plainly
        for k in state.carcasses:
            creature = self.world.bestiary.get(k["creature"])
            rounds = 2 if (self.owns("trophy_hunter") and creature and creature.size in ("Large", "Huge", "Gargantuan")) else 1
            for _ in range(rounds):
                for m in items.MATERIALS.values():
                    if k["creature"] in m.drops_from:
                        t = tries.setdefault(m.name, [0, 0, chance + bonus])
                        t[1] += 1
                        if self.rng.random() < chance + bonus:
                            t[0] += 1
                            found.append(items.make_raw(m.id))
                for g in inv.GOODS.values():
                    if k["creature"] in g.drops_from:
                        t = tries.setdefault(g.name, [0, 0, chance + 0.2])
                        t[1] += 1
                    if k["creature"] in g.drops_from and self.rng.random() < chance + 0.2:
                        t[0] += 1
                        meat = inv.make_good(g.id, 1)                                    # one cut per animal (f305)
                        meat.origin = creature.family if creature else ""        # your own hunt: a meal of it carries the beast's gift (Symbiosis)
                        found.append(meat)
            if creature:
                found += loot.found_materials(creature.category, k.get("level", 1), self.rng, bonus)
            if self.owns("bone_collector") and self.rng.random() < 0.6:
                found.append(items.make_raw("bone"))
        state.carcasses = []
        self.store.save_place(state)
        self.advance(W["skin_minutes"] * bodies, exert=True)
        crafting.raise_skill(c, 0.3 * bodies)
        for item in found:
            self.to_pack(item)
        self.store.save_player(self.player)
        tally: dict[str, int] = {}
        for i in found:                                      # one line per kind: "wolf meat x4", not "wolf meat x2, wolf meat x2"
            tally[items.display_name(i)] = tally.get(items.display_name(i), 0) + max(1, i.quantity)
        got = ", ".join(f"{n} x{q}" if q > 1 else n for n, q in tally.items()) or "nothing usable"
        rolls = ", ".join(f"{name} {ok}/{n}" for name, (ok, n, p) in tries.items())
        console.ledger(f"Harvested: {got}." + (f" (Clean: {rolls}.)" if rolls else ""))
        spoiled = [f"{name} from {n - ok} of them" for name, (ok, n, p) in tries.items() if n - ok > 0]
        self.narrate(f"The player spends {clock.describe_duration(W['skin_minutes'] * bodies)} skinning and butchering "
                     f"the fallen ({bodies}), and takes {got}."
                     + (f" Through their own clumsiness with the knife they ruin the {' and the '.join(spoiled)}: torn, scored or spoiled "
                        "past use. Show how it goes wrong." if spoiled else ""), text)
        from engine.domain_events import Harvested
        self.notice(Harvested(minute=self.minutes, place=self.player.location, creature=", ".join(tally) if tally else ""))
        self.mentor_skinned()
