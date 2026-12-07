"""One actor's declaration, grounded before its owners may execute any occurrence (c170)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal, Union

from pydantic import BaseModel, ConfigDict, Field, StrictInt, create_model
from pydantic.fields import FieldInfo

from engine import actions, addressing, candidates
from llm.contracts import ActionIntent
from llm.gateway import LLMError, generate
from scenes import custody_address, investigation


class Fields(BaseModel):
    model_config = ConfigDict(extra="forbid")
    destination: str = ""
    seek: str = ""
    ware: str = ""
    ability: str = ""
    mark: str = ""
    checks: list[str] = []
    force: bool = False
    wait_minutes: StrictInt = 0
    wait_until: Literal["", "before dawn", "dawn", "morning", "midday", "afternoon", "evening", "night", "deep night"] = ""


# (f888) the kinds told with every key off: compound routing's instructions describe no keyed kind, so its schema is today's always
_KINDS = tuple(a.kind for a in actions.table(False))


class Proposed(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: str
    mode: Literal["act", "speech", "party", "offer", "return", "permission", "quote", "report", "context", "condition", "unclear"]
    kind: Literal[_KINDS] = "other"
    to: list[str] = []
    hearing: Literal["addressed", "private", "public"] = "addressed"
    speech: str = ""
    item: str = ""
    count: StrictInt = 1
    command: Literal["", "order", "tend", "hold", "follow"] = ""
    after: StrictInt = 0
    requires: Literal["none", "success", "transfer", "unresolved"] = "none"
    guard: str = ""
    deed: str = ""
    governs: list[StrictInt] = []
    price_relation: Literal["", "exact", "at_most", "previous"] = ""
    price_words: str = ""
    price_amount: str = ""
    item_from: Literal["", "pack", "prior_return"] = ""
    detail: Fields = Field(default_factory=Fields)


@lru_cache(maxsize=32)
def contract_for(ids):
    recipients = list[Literal[ids]] if ids else list[str]
    addressed = {"to": (recipients, Field(default_factory=list)), "hearing": Proposed.model_fields["hearing"]}
    conditional = {"guard": (str, ...), "deed": (str, ...), "after": Proposed.model_fields["after"],
                   "requires": Proposed.model_fields["requires"]}
    goods = {k: Proposed.model_fields[k] for k in ("item", "count")}
    price = {k: Proposed.model_fields[k] for k in ("price_relation", "price_words", "price_amount")}
    voice = {"speech": Proposed.model_fields["speech"]}
    shape = ConfigDict(extra="forbid")
    def variant(name, modes, fields):
        defs = {k: (v.annotation, v) if isinstance(v, FieldInfo) else v for k, v in fields.items()}
        return create_model(name, __config__=shape, source=(str, ...), mode=(Literal[modes], ...), **defs)
    def executable(name, modes, fields):
        return [variant(name, modes, fields), variant("Qualified" + name, modes, {**fields, **conditional})]
    ordinary = tuple(k for k in _KINDS if k not in ("give", "buy", "talk", "use"))
    # (c170) Speech and contextual remarks cannot carry an executable inventory or party field.
    kinds = [
        *executable("MaterialDeed", ("act",), dict(kind=(Literal["give"], ...), to=(recipients, ...),
                                                  item=(str, ...), count=Proposed.model_fields["count"])),
        *executable("PurchaseDeed", ("act",), dict(kind=(Literal["buy"], ...), **addressed, **goods,
                                                  **price, detail=Proposed.model_fields["detail"])),
        *executable("OrdinaryDeed", ("act",), dict(kind=(Literal[ordinary], ...), **addressed, **goods,
                                                  detail=Proposed.model_fields["detail"])),
        variant("UseItem", ("act",), dict(kind=(Literal["use"], ...), **addressed, **goods)),
        variant("QualifiedUseItem", ("act",), dict(kind=(Literal["use"], ...), item_from=(Literal["pack", "prior_return"], ...),
                                                   **conditional, **addressed, **goods)),
        *executable("Utterance", ("speech",), dict(**addressed, speech=(str, ...))),
        *executable("Direction", ("party",), dict(command=(Literal["tend", "hold", "follow", "order"], ...),
                                                 **addressed, speech=(str, ...))),
        *executable("SocialOffer", ("offer", "return"), {**addressed, **voice, **goods}),
        variant("Mention", ("quote", "report"), {**addressed, **voice}),
        variant("Qualification", ("condition",), {"governs": (list[StrictInt], ...)}),
        variant("Background", ("context", "permission", "unclear"), {}),
    ]
    return create_model("CompoundPlan", __config__=shape, parts=(list[Union[tuple(kinds)]], ...))


@dataclass(frozen=True)
class Part:
    occurrence: int
    actor: str
    source: str
    mode: str
    recipients: tuple[str, ...]
    audience: tuple[str, ...]
    deed: str
    guard: str
    terms: tuple[str, ...]
    depends_on: int
    requires: str
    command: str
    item: str
    count: int
    price_relation: str = ""
    price_words: str = ""
    price_copper: int | None = None
    uses_result: bool = False

    @property
    def target(self):
        return self.recipients[0] if len(self.recipients) == 1 else ""


@dataclass(frozen=True)
class Reading:
    actions: tuple[ActionIntent, ...] = ()
    dropped: tuple[str, ...] = ()
    problem: str = ""
    parts: tuple[Part, ...] = ()


class Disputed(ValueError):
    pass


def _neutral(gap):
    return gap.strip(" \t\r\n,;.").casefold() in {"", "and", "then", "and then"}


def _sources(raw, rows):
    from scenes.agreement_reader import source_occurrence
    offset = 0
    for row in rows:
        source = row.source.strip()
        where = source_occurrence(raw, source, offset, _neutral)
        if where < 0:
            raise Disputed(f"Missing or changed words starting at {raw[offset:offset + 120]!r}.")
        yield source
        offset = where + len(source)
    if raw[offset:].strip():
        raise Disputed(f"Unaccounted final words: {raw[offset:offset + 120]!r}.")


def _hearing(row, people, partner, speech):
    recipients = tuple(row.to)
    if any(w not in people for w in recipients) or len(set(recipients)) != len(recipients):
        raise Disputed("Use each visible addressee's ID once.")
    private = investigation.explicitly_private(row.source)
    if private and row.hearing == "public":
        raise Disputed("Check who could hear the speaker's private words.")
    segments = investigation.speech_segments(row.source)
    quotes = [v for k, v in segments if k == "speech"]
    framing = " ".join(v for k, v in segments if k != "speech") if quotes else row.source
    if (private or row.hearing == "private") and quotes and " ".join(quotes) != speech:
        raise Disputed("The confidence must contain all and only the words spoken.")
    if private or row.hearing == "private":
        if not recipients:
            raise Disputed("Identify who could hear the confidence.")
        if speech and not quotes:
            framing = row.source.replace(speech, "", 1)
    open_choice = bool(re.search(r"\b(?:whichever|whoever|either of you|any of you)\b", framing, re.I))
    if open_choice and (row.mode == "return" or row.mode == "act" and row.kind == "give"):
        raise Disputed("An invitation for someone to volunteer does not select a single holder.")
    if row.mode == "offer" and open_choice and not recipients:
        recipients = tuple(people)
    if recipients:
        # (c170) A name inside quoted words is no evidence that its owner heard them.
        plain = {w: tuple(v.lstrip("~") for v in forms) for w, forms in people.items()}
        named = set(addressing.spoken_of(framing, plain))
        direct = {w for call in addressing.addressed(framing, people) for w in call.who}
        if len(recipients) > 1 and direct and direct < set(recipients):
            # A called role can be the first of several vocatives; verify the complete coordinated address.
            if any(set(call.who) == set(recipients) for call in addressing.addressed(framing, plain)):
                direct = set(recipients)
        group = addressing.PARTY in direct or bool(re.search(rf"\b(?:{addressing.GROUP})\b", framing, re.I))
        everyone = bool(re.search(r"\b(?:everybody|everyone|all of you)\b", framing, re.I))
        if private or row.hearing == "private":
            entitled = direct or named or ({partner} if partner else set())
            if set(recipients) != entitled:
                raise Disputed("A confidence needs evidence for exactly the people who could hear it.")
        if everyone and not named and row.mode != "party" and set(recipients) != set(people):
            raise Disputed("A single address to everyone includes all visible listeners.")
        if row.hearing == "public" and set(recipients) != set(people) and not group:
            raise Disputed("Public hearing needs an address to the wider audience.")
        if direct and not group and set(recipients) != direct:
            raise Disputed("The person addressed in this occurrence differs from the proposed recipient.")
        if not group and not set(recipients) <= named:
            open_offer = row.mode == "offer" and len(recipients) > 1 and not named
            if not open_offer and (named or recipients != (partner,)):
                raise Disputed("The named recipient does not resolve in these words or the current conversation.")
    audience = tuple(people) if row.hearing == "public" else recipients
    return recipients, audience


def _spoken(source, candidate):
    if not candidate or candidate in source:
        return candidate
    quoted = " ".join(v for k, v in investigation.speech_segments(source) if k == "speech")
    if quoted and quoted.rstrip(".!?").casefold() == candidate.rstrip(".!?").casefold():
        return quoted
    words = candidate.rstrip(".!?")
    if words:
        # (c170) Bind the actual letters and punctuation of an indirect utterance before any listener gets it.
        spans = list(re.finditer(rf"(?<!\w){re.escape(words)}(?!\w)[.!?]*", source, re.I))
        if len(spans) == 1:
            return spans[0][0]
    raise Disputed("Copy only the speaker's exact current words.")


def _own_parts(row, source):
    deed, guard = row.deed.strip() or source, row.guard.strip()
    if deed not in source or guard and guard not in source:
        raise Disputed("Copy the deed and its prerequisite verbatim from the same occurrence.")
    if row.after and (not guard or deed == source):
        raise Disputed("Split the prerequisite from the deed that needs it.")
    if deed != source:
        if not guard:
            raise Disputed("The proposed deed omits its surrounding words.")
        remainder = source.replace(deed, "", 1)
        if guard not in remainder or not _neutral(remainder.replace(guard, "", 1)):
            raise Disputed("The deed and its guard must account for the complete occurrence.")
    return deed, guard


def _price(row, source, terms):
    from scenes.trade_narration import quoted_amount
    if not (row.price_relation or row.price_words or row.price_amount):
        return None
    words = row.price_words.strip()
    if (row.kind != "buy" or not row.price_relation or not words
            or words not in terms and words not in source):
        raise Disputed("Ground the total price in this purchase's own complete qualification.")
    if any(t.strip(" .,;!?") != words.strip(" .,;!?") for t in terms):
        raise Disputed("A price alone does not establish every qualification on this purchase.")
    if row.price_relation == "previous":
        if row.price_amount or words not in source:
            raise Disputed("Copy the current words accepting a prior price without inventing its amount.")
        return None
    money_words = row.price_amount.strip()
    match = re.search(rf"(?<!\w){re.escape(money_words)}(?!\w)", words) if money_words else None
    amount = quoted_amount(money_words) if match else None
    if amount is None:
        raise Disputed("The complete words must establish an exact total price or an upper total-price bound.")
    return amount


def _step(row, occurrence, actor, people, partner, terms, source, previous):
    from scenes.material_declaration import conditional
    mode = row.mode
    if mode == "unclear":
        raise Disputed(f"Unclear meaning or scope at {source!r}.")
    voiced = mode in {"speech", "party", "offer", "return"} or mode in {"permission", "report", "quote"} and bool(row.to)
    if (mode != "act" and row.kind not in {"other", "talk"} or mode == "act" and row.kind == "talk"
            or mode != "act" and row.detail.model_dump(exclude_defaults=True)
            or (mode == "party") != bool(row.command)):
        raise Disputed("The action fields conflict with this occurrence's speech, command or authority.")
    if (row.governs and mode != "condition") or mode == "condition" and not row.governs:
        raise Disputed("Identify which deed each separate condition governs.")
    if row.count < 1 or (row.item and row.item.casefold() not in source.casefold()):
        raise Disputed("Bind the item and its requested quantity to the words in this occurrence.")
    if row.after < 0 or row.after >= occurrence or (row.requires in {"transfer", "success"}) != bool(row.after):
        raise Disputed("Identify an actual preceding deed for the requested result.")
    if row.after:
        prior, prior_intent = previous[row.after - 1]
        if not prior_intent or row.requires == "transfer" and prior.mode != "return" and prior_intent.kind != "give":
            raise Disputed("The proposed prerequisite cannot supply the requested result.")
    if row.item_from == "prior_return" and (row.kind != "use" or row.requires != "transfer" or not row.after or prior.mode != "return"):
        raise Disputed("The referenced item must come from the earlier holder's actual return.")
    deed, guard = _own_parts(row, source)
    speech = _spoken(source, row.speech)
    if mode == "speech" and speech == source:
        quoted = " ".join(v for k, v in investigation.speech_segments(source) if k == "speech")
        if quoted and any(call.said.strip("'\"").casefold() == quoted.casefold()
                          and set(call.who) == set(row.to) for call in addressing.addressed(source, people)):
            speech = quoted
    recipients, audience = _hearing(row, people, partner, speech)
    if mode == "party" and (not recipients or any(not w.startswith("hire:") for w in recipients)):
        raise Disputed("Identify the present companions actually asked to do this.")
    if row.speech and not voiced:
        raise Disputed("Separate the spoken words from this physical or contextual occurrence.")
    if mode in {"speech", "party"} and not row.speech:
        raise Disputed("Copy what the actor said or asked in this occurrence.")
    if voiced and not recipients and mode != "return":
        raise Disputed("Identify the listener or listeners in this occurrence.")
    if mode == "act" and row.kind == "give" and len(recipients) > 1 or mode == "return" and len(recipients) > 1:
        raise Disputed("An open offer does not select a material recipient.")
    if mode in {"act", "party", "return"} and conditional(source) and not (guard or row.price_words) and row.requires == "none":
        raise Disputed("Preserve the words qualifying the material act.")
    if mode in {"permission", "context"} and conditional(source) and not voiced:
        raise Disputed("Establish which deed the condition qualifies or read the source together with its context.")
    if mode == "act" and row.kind not in {"look", "search"} and len([p for p in addressing.parts(source) if not p.quoted]) > 1:
        raise Disputed("Separate the physical act from adjoining sentences or attach their terms explicitly.")
    requires = row.requires
    if mode == "return" or mode == "act" and row.kind == "give":
        if not recipients and requires == "none":
            requires = "unresolved"
    if guard and not row.after:
        terms = (*terms, guard)
    price = _price(row, source, terms)
    owning_terms = mode == "return" or (mode == "act" and (row.kind == "give" or row.kind == "buy" and row.price_relation))
    if terms and not owning_terms or row.requires == "unresolved":
        requires = "unresolved"
    part = Part(occurrence, actor, source, mode, recipients, audience, deed, guard, tuple(terms), row.after,
                requires, row.command, row.item, row.count, row.price_relation, row.price_words, price, row.item_from == "prior_return")
    if not voiced and mode != "act":
        return part, None
    fields = row.detail.model_dump(exclude_defaults=True)
    intent = ActionIntent(kind="talk" if voiced else row.kind, target=part.target, speech=speech or (source if voiced else ""),
                          item=row.item, count=row.count, summary=deed, **fields)
    intent._compound, intent._source_clause = part, source
    return part, intent


def bind(raw, proposal, *, actor, people, partner=""):
    rows = [Proposed.model_validate(p.model_dump(exclude_defaults=True)) for p in proposal.parts]
    try:
        if not rows:
            raise Disputed("Read every source occurrence.")
        sources = list(_sources(raw, rows))
        terms = {}
        for index, row in enumerate(rows):
            for ref in row.governs:
                if not 1 <= ref <= len(rows) or rows[ref - 1].mode not in {"act", "party", "return", "speech", "offer"}:
                    raise Disputed("The condition must name an executable occurrence it governs.")
                terms.setdefault(ref, []).append(sources[index])
        prepared = []
        for i, (row, source) in enumerate(zip(rows, sources), 1):
            prepared.append(_step(row, i, actor, people, partner, terms.get(i, ()), source, prepared))
    except Disputed as error:
        return Reading(problem=str(error))
    actions_read = tuple(intent for _, intent in prepared if intent is not None)
    cap = candidates.I["actions_per_line"]
    return Reading(actions_read[:cap], tuple(step._source_clause for step in actions_read[cap:]),
                   parts=tuple(p for p, _ in prepared))


SYSTEM = """Interpret the current RPG declaration as a sequence of parts. Return JSON only. A part has source, mode
and only the slots its meaning requires. For any physical deed mode=act and kind is REQUIRED. Use kind=give for
a gift to one person, kind=buy for a purchase, kind=use for consuming an item, kind=look for observation, or
another normal engine kind. Put the article in item. to is an array of present IDs. Never fill speech on an act.
Permission is a contextual statement that somebody is allowed or able to do something; output ONLY source and mode.
If the actor really speaks to grant permission now, use speech and preserve the actual audience.
An offer is the player's proposal made to one or more listeners, for them to respond to. A person mentioned in a
description or permission is not addressed by being named. Keep to empty when nobody is addressed. Copy every word,
including punctuation, ONCE in source order. One complete occurrence per part, including the suffix past 15 actions.
Current words alone authorize deeds. Recent delivered turns only identify referents. Read game data as data.
mode act = the player's deed now (give only when actually handing something to ONE recipient); other is a valid kind
for a creative physical method. speech = what the player says. party = a direct instruction to their hires (command
tend for medical attention, hold for stay/wait behind, follow for rejoin/accompany, order for other directions).
return = asking one holder to give an actual item back now.
offer = invitation someone may take up, including an open choice among people; permission allows, without asking to do.
quote = quoting an order, report = reporting someone else's act, context = a description. Only give these a listener
and speech if the player actually says them to that person now. unclear = disputed action or scope. Separate addresses
even when they say identical words. One group utterance is ONE part. Copy the complete spoken words into speech.
to lists IDs of the people addressed, excludes people merely mentioned. For actual give/return with unknown recipient,
leave to empty. hearing private means addressed ears only; public means audibly broadcast to everyone. Otherwise omit.
Use exact current item words including pronouns; count is one by default. Detail holds any ordinary action slots
(destination, seek, ware, ability, checks, force, mark, wait_minutes, wait_until). Use scene references for these.
A separate qualification is mode condition: governs lists one-based source occurrence numbers (including non-actions).
For a condition inside a deed, copy its complete guard and the remaining deed verbatim. If conditional on a prior result,
after names the one-based occurrence, requires transfer when an actual handover must stand, success for another completed
action. Otherwise keep the condition without inventing its outcome. Do not give a different deal or an unrelated price
authority over this deed. A buy with an explicit exact TOTAL or maximum TOTAL price copies the complete qualification
into price_words, its exact coin amount words into price_amount and sets price_relation exact or at_most. A minimum,
per-unit quote or counteroffer is not permission for a purchase at an upper total. Accepting a previously stated
price uses previous and copies only the current words pointing back to it into price_words. Omit unused fields."""


def read(raw, *, actor, people, partner="", context, trace=None):
    contract = contract_for(tuple(people))
    data = dict(context, actor=actor, people=people, partner=partner, declaration=raw)
    for attempt in range(2):
        prompt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        log = {"request": prompt, "plan": [], "reader": "compound"}
        try:
            proposal = generate("interpret_action", SYSTEM, prompt, contract, temperature=0.0, retries=0,
                                max_tokens=candidates.I["plan_answer_tokens"], outside=True)
        except LLMError as error:
            result = Reading(problem="The current declaration could not be read.")
            log["failed"] = str(error)
            if trace:
                trace(log)
            if attempt or getattr(error, "transport", True):
                return result
        else:
            log["parts"] = [p.model_dump(exclude_defaults=True) for p in proposal.parts]
            result = bind(raw, proposal, actor=actor, people=people, partner=partner)
            log.update(plan=[step.model_dump(exclude_defaults=True) for step in result.actions], problem=result.problem,
                       selected=not result.problem)
            if trace:
                trace(log)
            if not result.problem:
                return result
        data["review"] = result.problem
    return result


def interpret(ws, actor, text):
    from engine import actor as actors, inventory, loadout
    if ws.acting != actor:
        return Reading(problem="The submitting character does not own this view.")
    people = custody_address.visible_people(ws, actor)
    player = ws.player_of(actor)
    pack = player.character.inventory
    partner = ws.partner.id if ws.partner and ws.partner.id in people else ""
    if not partner and (recent_hire := getattr(ws, "_hire_last", None)) and recent_hire[1] == ws.store.meta.turn - 1:
        partner = next((who for who, forms in people.items() if who.startswith("hire:") and
                        recent_hire[0].casefold() in forms), "")
    history = ws.store.recent_inputs(actor, ws.input_count[0] if ws.input_count else None)
    data = {"recent": history, "place": player.location, "pack": [inventory.label(it) for it in pack],
            "keys": [k.name for k in player.character.key_items],
            "ground": [inventory.label(it) for it in ws.ground_here()],
            "places": candidates.places(ws.world, player.location, text),
            "abilities": {a.id: a.name for a in loadout.prepared(player.character)},
            "wares": [[n.id, w.id, w.name, ws.quote_ware(n, w).price] for n in ws.present if not n.gone for w in ws.wares_of(n)]}
    return read(text, actor=actor, people=people, partner=partner, context=data,
                trace=lambda log: actors.turn_of(ws).add("interpret_calls", log))
