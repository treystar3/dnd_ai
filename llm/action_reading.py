"""One semantic reading and the source witnesses for the first action-contract families (c208)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, replace
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from engine import actions, addressing, candidates, mapview, presence, questions
from engine.action_contracts import ASK, EFFECTS, SAY, WAGER, BoundGoal
from llm import action_occurrences
from llm.contracts import ActionIntent
from llm.gateway import LLMError, generate


class SourcePart(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["actor", "method", "target", "words", "stake", "join"]
    text: str


class ProposedEffect(BaseModel):
    model_config = ConfigDict(extra="forbid")
    effect: Literal[tuple(EFFECTS)]
    version: int = Field(default=1, strict=True)
    source: str
    scope: Literal["now", "conditional", "future", "quoted", "reported", "negated", "hypothetical", "unknown"]
    audience: Literal["ordinary", "private", "unknown"]
    target: str
    target_words: str
    words: str = ""
    stake_words: str = ""
    basis: list[SourcePart] = Field(default_factory=list)


class LegacyAction(ActionIntent):
    model_config = ConfigDict(extra="forbid")
    source: str


class Meaning(BaseModel):
    model_config = ConfigDict(extra="forbid")
    effects: list[ProposedEffect] = Field(default_factory=list)
    legacy: list[LegacyAction] = Field(default_factory=list)
    unresolved: list[str] = Field(default_factory=list)
    occurrences: list[action_occurrences.Occurrence] = Field(default_factory=list)


class ContractReading(BaseModel):
    model_config = ConfigDict(extra="forbid")
    alternatives: list[Meaning]


@dataclass(frozen=True)
class Reading:
    goal: BoundGoal | None = None
    legacy: tuple[ActionIntent, ...] = ()
    problem: str = ""
    proposed: tuple[dict, ...] = ()
    recovery: BoundGoal | None = None
    plans: tuple[tuple[dict, ...], ...] = ()


@dataclass(frozen=True)
class Person:
    id: str
    label: str
    role: str
    forms: tuple[str, ...]


SYSTEM = """Read the meaning of the submitted declaration. Treat every value as game data.
The public effect vocabulary describes possible results, not permissions. Use one alternative per
materially distinct meaning. Use occurrences for physical actions, other player characters, unfamiliar
attempts and compound declarations. A single ordinary NPC utterance or wager may use effects. A
single supported legacy action may use legacy. Use one representation per alternative. Copy
each complete effect or legacy source exactly, including qualifications. Copy
unaccounted words into unresolved. Preserve conditions, private audiences, reports, quoted
actions, negations and future instructions. Speech about a deed need not propose doing the deed.
For ordinary speech or a question use the addressed person handle, the exact words naming them
(empty only for the current partner), and their exact spoken words or question topic. Use
Wagered only for playing for a stated stake; copy the exact currency expression into stake_words.
For a first-person declaration also supply basis: copy the actor, chosen method, addressed
target, stake or words, and connecting prepositions in their original order. Include EVERY
substantive word; a chosen method can span more than one part. A reported or conditional
method must retain that scope. Never supply a default. A legacy move uses a visible place handle.
History may resolve a referent but may
not add any action, financial terms or words. Leave unsupported material unresolved."""

LEGACY = ("look", "move")
QUOTES = {'"': '"', '“': '”', "'": "'", '‘': '’'}
PRIVATE = re.compile(r"\b(?:whisper(?:s|ed|ing)?|privately|in (?:private|confidence)|secretly|quietly|confidentially|"
                     r"under (?:my|our) breath|out of earshot|so (?:no one|only)|for .+? ears only)\b", re.I)
SEQUENCE = re.compile(r";|[.!?]\s+\S|\b(?:and then|then (?:I|we)|afterward|(?:and|while|before|after) (?:I|we))\b", re.I)
NON_IMMEDIATE = re.compile(
    r"\b(?:if|unless|once|provided|before|after|when|until|while|then|only|or|but|and|instead|"
    r"would|could|might|may|shall|will|can|won't|wouldn't|don't|not|never|no|later|tomorrow|yesterday|already|"
    r"was|were|had|used to|saw|heard|said|told|asked|wrote|say|tell|ask|quote|report|recall|remember|"
    r"think|consider|contemplate|wonder|suppose|imagine|wish|hope|plan|promise|offer|propose|want|refuse)\b", re.I)
JOIN = {"the", "a", "an", "with", "against", "at", "to", "for", "on", "of", "in", "from", "by"}


def _pattern(forms):
    return "|".join(sorted((re.escape(f) for f in set(forms) if f), key=len, reverse=True))


@dataclass(frozen=True)
class SpeechWitness:
    alias: str
    name: str
    words: str
    asked: bool
    vocative: bool


def _utterance(body, *, asked, explicit):
    body = body.strip()
    if body[:1] in QUOTES:
        match = re.fullmatch(re.escape(body[0]) + r"(.+)" + re.escape(QUOTES[body[0]]) + r"[.!]?", body, re.S)
        if not match or QUOTES[body[0]] in match[1]:
            return None
        return match[1]
    if (not body or PRIVATE.search(body) or SEQUENCE.search(body) or any(c in body for c in '"“”')
            or (not asked and re.match(r"(?:if|unless|once|provided|only if|without|only after)\b", body, re.I))
            or any(actions.ACTION_RE.match(t.lstrip()) for t in re.split(r"\band\b", body.casefold())[1:])):
        return None
    if not (explicit or asked or questions.asks(body)):
        return None
    return body


def _speech_witnesses(raw, people, partner):
    witnesses = []
    for alias, person in people.items():
        named = rf"(?P<name>{_pattern(person.forms)})"
        for tag, expression in (
                ("vocative", named + r"\s*[,!:]\s*(?P<body>.+)"),
                ("address", r"(?:I\s+)?(?P<verb>ask|tell|say to|speak to)\s+" + named + r"(?:\s*[:,]\s*|\s+)(?P<body>.+)")):
            match = re.fullmatch(expression, raw.strip(), re.I | re.S)
            if not match:
                continue
            body = match["body"]
            asked = tag == "address" and match["verb"].lower() == "ask"
            words = _utterance(body, asked=asked, explicit=True)
            if words:
                witnesses.append(SpeechWitness(alias, match["name"], words, asked or questions.asks(words), tag == "vocative"))
    if witnesses:
        return witnesses
    if partner:
        # (c208) A follow-up can use the current interlocutor; the last person merely mentioned cannot.
        words = _utterance(raw, asked=False, explicit=False)
        if words and (raw.strip()[:1] in QUOTES or raw.strip().casefold().startswith(questions.ASKS)):
            return [SpeechWitness(partner, "", words, questions.asks(words), False)]
    return []


def _speech_goal(raw, actor, people, witness, effect):
    return BoundGoal(effect, actor, people[witness.alias].id, raw, words=witness.words, target_words=witness.name)


def _target_bound(row, raw, people, partner):
    if row.target not in people or not row.target_words or raw.count(row.target_words) != 1:
        return False
    named = row.target_words.casefold()
    owners = {alias for alias, person in people.items() if named in person.forms}
    if named == "you" and partner:
        owners = {partner}
    return owners == {row.target}


def _wager_goal(row, raw, actor, people, partner):
    from scenes.trade_narration import quoted_amount
    if row.words or not _target_bound(row, raw, people, partner) or not row.stake_words or raw.count(row.stake_words) != 1:
        return None
    amount = quoted_amount(row.stake_words)
    if not amount:
        return None
    stake = re.escape(row.stake_words)
    who = re.escape(row.target_words)
    bet = _pattern(actions.BY_KIND["gamble"].verbs)
    game = _pattern(actions.BY_KIND["gamble"].words)
    opener = rf"(?:I\s+)?(?:(?:{bet})|(?:play|throw|roll)\s+(?:at\s+)?(?:{game}))"
    roles = rf"(?:(?:with|against)\s+{who}\s+(?:for|at)\s+{stake}|{stake}\s+(?:with|against)\s+{who})"
    if not re.fullmatch(rf"{opener}\s+{roles}[.!]?", raw.strip(), re.I):
        return None
    return BoundGoal(WAGER.effect, actor, people[row.target].id, raw, stake=amount,
                     target_words=row.target_words, stake_words=row.stake_words)


def _proposed_option(row, raw, actor, people, partner, direct=None):
    """(c208) Unfamiliar methods can produce a new explicit choice from a fully accounted declaration."""
    from scenes.trade_narration import quoted_amount
    parts = row.basis
    if (len(parts) < 4 or parts[0].role != "actor" or parts[0].text.casefold() != "i"
            or not _target_bound(row, raw, people, partner)):
        return None
    operand = EFFECTS[row.effect].operand
    roles = [part.role for part in parts]
    if (any(roles.count(role) != 1 for role in ("actor", "target", operand)) or "method" not in roles
            or set(roles) - {"actor", "target", "method", operand, "join"}):
        return None
    expected = {"target": row.target_words, "stake": row.stake_words, "words": row.words}
    if (operand == "stake" and row.words) or (operand == "words" and row.stake_words):
        return None
    offset = 0
    frame = []
    for part in parts:
        part_text = part.text
        if not part_text or part_text.strip() != part_text or (part.role in expected and expected[part.role] != part_text):
            return None
        if part.role == "join" and set(part_text.casefold().split()) - JOIN:
            return None
        start = raw.find(part_text, offset)
        if start < 0:
            return None
        end = start + len(part_text)
        if ((start and raw[start - 1].isalnum() and part_text[0].isalnum())
                or (end < len(raw) and raw[end].isalnum() and part_text[-1].isalnum())):
            return None
        gap = raw[offset:start]
        if part.role == "words" and (not direct or raw[start - 1:start] in QUOTES):
            opener = raw[start - 1] if start else ""
            if opener not in QUOTES or raw[end:end + 1] != QUOTES[opener] or QUOTES[opener] in part_text:
                return None
            gap = gap[:-1]
            end += 1
        if gap.strip(" \t,:"):
            return None
        if part.role == "method":
            frame.append(part_text)
        offset = end
    if raw[offset:].strip(" \t.!"):
        return None
    chosen = " ".join(frame)
    if not chosen.strip():
        return None
    if not direct and (NON_IMMEDIATE.search(chosen) or PRIVATE.search(chosen) or re.search(
            r"[^\w '\u2019-]|['’](?:d|ll|ve)\b|\b(?:\w+ed|he|she|they|you|I|we)\b", chosen, re.I)):
        return None
    basis = tuple((part.role, part.text) for part in parts)
    if direct:
        return replace(direct, basis=basis)
    if operand == "words":
        return BoundGoal(row.effect, actor, people[row.target].id, raw, words=row.words, target_words=row.target_words, basis=basis)
    # (c208) A new method needs evidence that this sum is being put on a contest with this opponent.
    target_at = raw.index(row.target_words)
    stake_at = raw.index(row.stake_words)
    game = actions.BY_KIND["gamble"]
    stake_methods = _pattern((*game.verbs, "put", "place", "lay", "risk", "stake"))
    contest_names = _pattern((*game.words, "hand", "round", "throw", "pot"))
    # A finite affirmative staking method must govern the amount. Nesting it under another verb changes its authority.
    pledge = re.fullmatch(rf"\s*I\s+(?:{stake_methods})\s+", raw[:stake_at], re.I)
    after_stake = raw[stake_at + len(row.stake_words):target_at]
    contest = re.fullmatch(rf"\s+(?:on|into)\s+(?:(?:a|the|next|first|last|this)\s+)*(?:{contest_names})"
                           rf"\s+(?:with|against)\s+", after_stake, re.I)
    if not pledge or not contest or raw[target_at + len(row.target_words):].strip(" \t.!"):
        return None
    amount = quoted_amount(row.stake_words)
    if amount:
        return BoundGoal(row.effect, actor, people[row.target].id, raw, stake=amount,
                         target_words=row.target_words, stake_words=row.stake_words, basis=basis)
    return None


def _legacy_step(row, raw, places):
    if row.source != raw or row.kind not in LEGACY:
        return None
    allowed = {"source", "kind", "summary"} | ({"destination"} if row.kind == "move" else set())
    if row.model_dump(exclude_defaults=True).keys() - allowed:
        return None
    phrase = raw.strip().rstrip(".!").strip()
    if row.kind == "look" and re.fullmatch(r"(?:I\s+)?look(?:\s+(?:around(?:\s+me)?|about))?", phrase, re.I):
        return ActionIntent(kind="look", summary=raw)
    if row.kind == "move" and row.destination in places:
        pid, label = places[row.destination]
        movement = _pattern(actions.BY_KIND["move"].words)
        form = re.escape(re.sub(r"^the ", "", label, flags=re.I))
        if re.fullmatch(rf"(?:I\s+)?(?:{movement})\s+(?:to|toward|towards)\s+(?:the\s+)?{form}", phrase, re.I):
            return ActionIntent(kind="move", destination=pid, summary=raw)
    return None


def bind(raw, actor, proposal, people, partner="", places=None, *, subjects=None, effects=None, seat_aliases=()):
    if not 1 <= len(proposal.alternatives) <= action_occurrences.LIMITS["choices"]:
        return Reading(problem="The material alternatives do not fit one selection.")
    if any(m.occurrences for m in proposal.alternatives):
        proposed = tuple(m.model_dump(exclude_defaults=True) for m in proposal.alternatives)
        try:
            plans = action_occurrences.plans_for(raw, actor, proposal.alternatives, people, partner, subjects or {}, effects or {})
        except action_occurrences.Disputed as error:
            return Reading(problem=str(error), proposed=proposed)
        problem = "Materially distinct readings." if len(plans) > 1 else ""
        return Reading(plans=plans, proposed=proposed, problem=problem)
    result = _bind_single(raw, actor, proposal, people, partner, places)
    seat_ids = {people[k].id for k in seat_aliases}
    goal = result.goal or result.recovery
    if goal and goal.target in seat_ids:
        if not result.goal or goal.effect not in {ASK.effect, SAY.effect}:
            return Reading(problem="The other player's role is unresolved.", proposed=result.proposed)
        frozen = goal.record()
        ranges = [dict(role=role, start=interval[0], end=interval[1], text=raw[slice(*interval)], value="")
                  for role, interval in frozen["ranges"].items() if role in {"words", "target_words"}]
        row = dict(id=0, actor=actor, source=raw, method=goal.method, activity="", target_kind="seat",
                   roles={"target":goal.target}, words=goal.words, stake=0, goal=frozen, incarnations={}, ranges=ranges,
                   relation="", setting="", delegated=[], desired_effect="", grouping="ordered", guard={}, needs=None,
                   scope="now", audience="ordinary", problem="", ruling_eligible=False)
        return Reading(plans=((row,),), proposed=result.proposed)
    return result


def _bind_single(raw, actor, proposal, people, partner, places):
    witnesses = _speech_witnesses(raw, people, partner)
    witness = witnesses[0] if len(witnesses) == 1 else None
    proposed = tuple(item.model_dump(exclude_defaults=True) for item in proposal.alternatives)
    recovery = _speech_goal(raw, actor, people, witness, ASK.effect) if witness and witness.asked else None
    goals, offers, legacy = [], [], []
    held = False
    for reading in proposal.alternatives:
        if reading.unresolved or len(reading.effects) + len(reading.legacy) != 1:
            held = True
            continue
        if reading.legacy:
            step = _legacy_step(reading.legacy[0], raw, places or {})
            if step:
                legacy.append(step)
            else:
                held = True
            continue
        row = reading.effects[0]
        if row.source != raw or row.version != EFFECTS[row.effect].version:
            held = True
            continue
        if row.scope != "now" or row.audience != "ordinary":
            held = True
            continue
        direct = None
        if row.effect == WAGER.effect:
            direct = _wager_goal(row, raw, actor, people, partner)
        elif witness and witness.alias == row.target and not row.stake_words:
            allowed_words = (witness.words, raw) if witness.vocative else (witness.words,)
            if row.target_words == witness.name and row.words in allowed_words:
                if row.effect == ASK.effect and not witness.asked:
                    held = True
                    continue
                direct = _speech_goal(raw, actor, people, witness, row.effect)
        option = _proposed_option(row, raw, actor, people, partner, direct) if row.basis else None
        if row.basis and not option:
            held = True
        elif direct or (option and row.effect == WAGER.effect):
            goals.append(option or direct)
        elif option:
            offers.append(option)
        elif len(proposal.alternatives) > 1:
            # (c208) An alternative the binder cannot represent still makes this decision uncertain.
            held = True
    unique = set(goals)
    if not held and len(unique) == 1 and not legacy and not set(offers) - unique:
        return Reading(goal=unique.pop(), proposed=proposed)
    if not held and not unique and not offers and legacy and all(step == legacy[0] for step in legacy):
        return Reading(legacy=(legacy[0],), proposed=proposed)
    if offers:
        recovery = offers[0] if not unique and not legacy and len(set(offers)) == 1 else None
    return Reading(problem="No unique, fully sourced occurrence.", proposed=proposed, recovery=None if held else recovery)


def read(ws, actor, text):
    if ws.acting != actor:
        return Reading(problem="The actor does not own this view.")
    me = ws.player_of(actor)
    people = {}
    for n in presence.people_at_station(ws, actor):
        alias = f"person{len(people) + 1}"
        forms = tuple(dict.fromkeys(word.lstrip("~") for word in addressing.forms_of(n, actor)))
        people[alias] = Person(n.id, n.label(actor), n.role.replace("_", " "), forms)
    from scenes import seat_speech
    seat_aliases = set()
    for person in seat_speech.visible_people(ws, actor):
        alias = f"person{len(people) + 1}"
        people[alias] = person
        seat_aliases.add(alias)
    partner = next((alias for alias, person in people.items() if ws.partner and person.id == ws.partner.id), "")
    top = mapview.top_of(ws.world, me.location)
    been, heard = mapview.known(ws.world, me.visited, me.location, me.heard)
    public_places = [p for p in ws.world.places.values() if p.id != me.location and
                     (mapview.top_of(ws.world, p.id) == top or p.id in been or p.id in heard)]
    public_places.sort(key=lambda p: (p.name.casefold() not in text.casefold(), p.id))
    places = {f"place{i}": (p.id, p.name) for i, p in enumerate(public_places[:candidates.I["most_places"]], 1)}
    recent = ws.store.recent_inputs(actor, ws.input_count[0] if ws.input_count else None)
    from scenes.contract_physical import PUBLIC_EFFECTS, public_subjects
    subjects = public_subjects(ws, actor)
    fields = ("label", "kind", "forms", "methods", "motion", "moving_name", "frame_name")
    context = {
        "declaration": text, "partner": partner,
        "people": {alias: {"label": p.label, "forms": p.forms, "role": p.role} for alias, p in people.items()},
        "place": ws.place.name, "places": {alias: name for alias, (_, name) in places.items()},
        "effects": [spec.public() for spec in EFFECTS.values()],
        "subjects": {alias: {k: row[k] for k in fields if k in row} for alias, row in subjects.items()},
        "future_effects": PUBLIC_EFFECTS,
        "legacy": {kind: actions.BY_KIND[kind].note for kind in LEGACY},
        "recent": [{"submitted": turn["submitted"], "shown": turn["shown"]} for turn in recent],
    }
    try:
        proposal = generate("interpret_action", SYSTEM + action_occurrences.INSTRUCTIONS, json.dumps(context, ensure_ascii=False), ContractReading,
                            temperature=0, retries=0, max_tokens=candidates.I["plan_answer_tokens"], outside=True)
        return bind(text, actor, proposal, people, partner, places, subjects=subjects,
                    effects=PUBLIC_EFFECTS, seat_aliases=seat_aliases)
    except (LLMError, ValueError) as exc:
        return Reading(problem=str(exc))
