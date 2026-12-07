"""An inspected feature can ground what one character tells a particular witness."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, replace
from functools import cache
from typing import Literal

from pydantic import BaseModel

import config
from engine import addressing, entities, features, quirks
from scenes import markup, witness_confidence


class Reference(BaseModel):
    source: str
    to: str
    spoken: str
    meaning: Literal["present", "revisit"]


class SpeechFrame(BaseModel):
    delivery: Literal["personally_says_now", "reported_or_qualified", "unclear"]
    circumstances: str


class InterviewVoice(BaseModel):
    delivery: Literal["unclear", "speaks", "reports", "only_listens"]
    called: str


class PrivateVoice(InterviewVoice):
    private: bool
    recipients: list[str] = []
    audience_link: Literal["named", "current_partner", "someone_else", "unclear"] = "unclear"


@dataclass(frozen=True)
class PrivateDelivery:
    actor: str
    listener: str
    source: str
    speech: str
    recipient: str
    audience: tuple[tuple[str, str], ...] = ()
    conversation: bool = False


_SINGLE_QUOTE = re.compile(r"(?<!\w)'([^'\n]*(?:'(?=\w)[^'\n]*)*)'(?!\w)|(?<!\w)‘(.+?)’(?!\w)")


def speech_segments(text):
    """Keep single-quoted dialogue apart from apostrophes and from the attribution around it."""
    out = []
    for kind, part in markup.segments(text):
        if kind != "plain":
            out.append((kind, part))
            continue
        pos = 0
        for quote in _SINGLE_QUOTE.finditer(part):
            before = part[pos:quote.start()].strip(" .,;")
            if before:
                out.append(("plain", before))
            out.append(("speech", (quote[1] or quote[2] or "").strip()))
            pos = quote.end()
        if rest := part[pos:].strip(" .,;"):
            out.append(("plain", rest))
    return out


def _visible_listeners(ws, actor):
    return {n.id: addressing.forms_of(n, actor) for n in ws.present if not n.gone} if actor == ws.acting else {}


def _partner(ws, actor):
    person = ws.partner
    if actor != ws.acting or not person:
        return None
    origin = getattr(ws, "_conversation_origin", None)
    if origin != (actor, ws.player_of(actor).location, person.id):
        return None
    if not ws.convo:
        saved = ws.store.load_story()[1].get("keeper_reply") or {}
        if (saved.get("reader"), saved.get("holder")) != (actor, person.id):
            return None
    return next((n for n in ws.present if n.id == person.id and not n.gone), None)


def partner_label(ws, actor):
    person = _partner(ws, actor)
    return person.label(actor) if person else ""


_PERSONAL = {word for forms in quirks.PRONOUNS.values() for word in forms[:3]}


def _frame_pronouns(frames):
    return {word for frame in frames for word in re.findall(r"\w+", frame.casefold()) if word in _PERSONAL}


def _called_ids(people, words):
    return {who for who, forms in people.items() if any(words.casefold() == f.lstrip("~").casefold() for f in forms)}


def private_sequence_candidate(ws, text, plan):
    """Check the original addresses even if the ordinary reader kept just one copy of the words."""
    if not config.INVESTIGATION_EVIDENCE:
        return False
    if len(plan) == 1 and getattr(plan[0], "_witness_listening", False):
        return False
    if explicitly_private(text):
        return True
    people = _visible_listeners(ws, ws.acting)
    segments = speech_segments(text)
    frames = [part for kind, words in segments if kind != "speech" for part, _ in addressing.parts(words)]
    mentioned = [set(addressing.spoken_of(part, people)) for part in frames]
    addressed = {who for part in frames for call in addressing.addressed(part, people) for who in call.who}
    quoted = sum(kind == "speech" for kind, _ in segments)
    if quoted and frames and not any(mentioned):
        audible = " ".join(s for k, s in segments if k == "speech")
        if _partner(ws, ws.acting) or (_frame_pronouns(frames) and any(
                st.kind == "talk" and (not st.speech or st.speech.strip(" .,;") == audible.strip(" .,;")) for st in plan)):
            return True
    if quoted == 1 and any(mentioned):
        simple = tuple(f.lstrip("~") for forms in people.values() for f in forms)
        if not (len(frames) == 1 and _names_listener(frames[0].strip(" ,;:."), simple)):
            return True
    if not quoted:
        for step in plan:
            words = (step.speech or "").strip() if step.kind == "talk" else ""
            if words and words != text.strip() and words in text:
                framing = text.replace(words, "", 1).strip(" ,;:.")
                forms = tuple(f.lstrip("~") for names in people.values() for f in names)
                if (any(mentioned) or _partner(ws, ws.acting) or _frame_pronouns([framing])) and not _names_listener(framing, forms):
                    return True
    if len(addressed) > 1 or len(set().union(*mentioned)) > 1 and sum(bool(m) for m in mentioned) > 1:
        return True
    # (c162) An unbound second address still requires an account before either private message can go out.
    directed = [ids for part, ids in zip(frames, mentioned)
                if re.match(rf"{addressing.LEAD}{addressing.TELLING}\S", part, re.I)]
    return len(directed) > 1 and any(not ids for ids in directed)


def explicitly_private(text):
    return any(re.match(rf"{addressing.LEAD}(?:I\s+)?whisper\s+", frame, re.I)
               for kind, frame in speech_segments(text) if kind != "speech")


def private_required(ws, text, plan):
    """An all-ordinary reading may fall back to public conversation only with a public delivery."""
    if not private_sequence_candidate(ws, text, plan):
        return False
    if explicitly_private(text):
        return True
    people = _visible_listeners(ws, ws.acting)
    labels = tuple(v.lstrip("~") for forms in people.values() for v in forms)
    frames = [s.strip(" ,;:.") for kind, s in speech_segments(text) if kind != "speech"]
    if frames and all(_names_listener(f, labels) for f in frames):
        return False
    voice = _voice(text, people, private=True, partner=partner_label(ws, ws.acting))
    return not voice or voice.delivery != "speaks" or voice.private


def _audience(people, called):
    labels = [called] if isinstance(called, str) else called
    audience = {}
    for label in labels:
        parts = [label] if _called_ids(people, label) else re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+", label, flags=re.I)
        for part in parts:
            ids = _called_ids(people, part.strip())
            if len(ids) != 1:
                return {}
            audience[ids.pop()] = part.strip()
    return audience


def private_delivery(ws, actor, source, recipient, speech):
    """Match the complete audible words and the independently addressed person in this one source span."""
    people = _visible_listeners(ws, actor)
    audience = _audience(people, recipient)
    if not speech.strip():
        return None
    segments = speech_segments(source)
    quotes = [s for kind, s in segments if kind == "speech"]
    if quotes:
        if " ".join(quotes) != speech:
            return None
        frames = [s.strip(" ,;:.") for kind, s in segments if kind != "speech"]
    else:
        if source.count(speech) != 1:
            return None
        before, _, after = source.partition(speech)
        frames = [s.strip(" ,;:.") for s in (before, after) if s.strip(" ,;:.")]
    # (c162) The recipient's visible name must occur in the framing, never just in the message.
    def in_frame(label):
        return any(re.search(rf"(?<![\w']){re.escape(label)}(?![\w'])", frame, re.I) for frame in frames)

    if not audience or not all(in_frame(label) for label in audience.values()):
        person = _partner(ws, actor)
        if not person or not frames or any(who != person.id and any(in_frame(form.lstrip("~")) for form in forms)
                                          for who, forms in people.items()):
            return None
        pronouns = _frame_pronouns(frames)
        person_forms = set(quirks.PRONOUNS[entities.GENDER.get(person.gender, "they")][:3])
        if pronouns - person_forms - set(quirks.PRONOUNS["they"][:3]):
            return None
        allowed = {f.lstrip("~").casefold() for f in people[person.id]} | pronouns

        def compatible(labels):
            return all(label.strip().casefold() in allowed for label in labels if label.strip())

        if not compatible([recipient] if isinstance(recipient, str) else recipient):
            return None
        label = person.label(actor)
        voice = _voice(source, people, private=True, partner=label)
        if (not voice or voice.delivery != "speaks" or not voice.private or voice.audience_link != "current_partner"
                or not compatible(voice.recipients or [voice.called])):
            return None
        return PrivateDelivery(actor, person.id, source, speech, label, conversation=True)
    frame = re.sub(rf"^{addressing.LEAD}", "", frames[0], flags=re.I) if len(frames) == 1 else ""
    direct = re.fullmatch(r"(?:I\s+)?whisper\s+(?:to\s+)?(.+)", frame, re.I)
    if direct and (bound := _audience(people, direct[1])):
        if bound.keys() != audience.keys():
            return None
        audience = bound
    else:
        if _names_listener(frame, tuple(audience.values())) or (direct and not _audience(people, direct[1]) and " and " in direct[1].casefold()):
            return None
        voice = _voice(source, people, private=True)
        if (not voice or voice.delivery != "speaks" or not voice.private
                or _audience(people, voice.recipients or voice.called).keys() != audience.keys()):
            return None
    first, *others = audience.items()
    return PrivateDelivery(actor, first[0], source, speech, first[1], tuple(others))


def private_here(ws, actor, delivery):
    if delivery.conversation:
        current = _partner(ws, actor)
        return bool(delivery.actor == actor and current and current.id == delivery.listener)
    people = _visible_listeners(ws, actor)
    return delivery.actor == actor and all(_called_ids(people, label) == {who}
                                          for who, label in ((delivery.listener, delivery.recipient), *delivery.audience))


def _voice(raw, people, *, private=False, partner=""):
    from llm.gateway import LLMError, generate
    forms = sorted({s.lstrip("~") for names in people.values() for s in names})
    try:
        return generate("audit_compare", "Read the whole roleplaying declaration, including who speaks, who hears, "
                        "negations and qualifications. speaks means the player actually says the quoted words. reports "
                        "means the player personally communicates somebody else's statement or disputes it. only_listens "
                        "means someone else is speaking and the player merely hears them or expressly stays silent. "
                        "Choose unclear if the player's delivery cannot be determined. Copy the person explicitly "
                        "addressed by the player verbatim into called, even if the name is unfamiliar. Leave called "
                        "empty for no explicit addressee. A manner of speaking or the source of a report is not an addressee."
                        + (" Mark private only when the player expressly keeps this delivery among the stated listeners. "
                           "In recipients copy each addressee separately, using their exact words from the framing. Exclude bystanders, "
                           "people whose actions are a prerequisite, and people mentioned inside the message. "
                           "Use audience_link=current_partner only if the player continues speaking to the verified ongoing "
                           "interlocutor. For an implicit addressee leave recipients empty; for a pronoun copy it verbatim. "
                           "A competing referent, another speaker, or a possible switch is unclear."
                           if private else ""),
                        json.dumps({"declaration": raw, "visible_forms": forms, **({"ongoing_interlocutor": partner} if partner else {})},
                                   ensure_ascii=False),
                        PrivateVoice if private else InterviewVoice, temperature=0.0, retries=0, max_tokens=120)
    except LLMError:
        return None


def confirm_frame(raw, spoken, frame, listener=()):
    """Ask about the player's framing alone when its creative manner leaves the speaker uncertain."""
    from llm.gateway import LLMError, generate
    try:
        audience = (" If the frame directs the words to somebody other than the proposed listener, choose unclear."
                    if listener else "")
        request = {"whole_input": raw, "quote": spoken}
        if listener:
            request["proposed_listener"] = listener
        result = generate("audit_compare",
                          "Read this declaration in a role playing game. Does the player actually speak the quoted words now? "
                          "A manner of speaking can accompany genuine speech. Quoting another, denying a statement, speculation, "
                          "or instructions about future speech do not assert it now. Consider text before and after every "
                          "quoted part. Copy the surrounding attribution verbatim into circumstances, excluding its "
                          "separating punctuation and spaces. Choose unclear if in doubt." + audience,
                          json.dumps(request, ensure_ascii=False), SpeechFrame,
                          temperature=0.0, retries=0, max_tokens=260)
    except LLMError:
        return False
    return result.delivery == "personally_says_now" and result.circumstances.strip(" ,:") == frame


@dataclass(frozen=True)
class Source:
    contact: str
    name: str
    text: str
    minute: int
    discussed: bool
    address_names: tuple[str, ...]
    terms: witness_confidence.Terms | None = None
    has_access: bool = False
    addressees: dict | None = None
    unintroduced: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Presentation:
    actor: str
    reference: Reference
    source: Source
    audible: str
    reading: witness_confidence.WitnessReading | None = None


def sources(ws, actor, elsewhere=()):
    """Only listeners already offered to this reader and this character's own observations can enter the reading."""
    if actor != ws.acting:
        return {}
    contacts = {npc.id: npc for npc in (*ws.present, *elsewhere) if not npc.gone}
    out = {}
    addressees = None
    unintroduced = frozenset()
    for entity in ws.store.interview_features(contacts):
        observation = features.observation(entity, actor)
        if not observation or "confidence_source" in entity.data or "private_account" in entity.data:
            continue
        contact = entity.data["interview_contact"]
        discussed = (observation.get("interview") or {}).get("contact") == contact
        if discussed or (config.INVESTIGATION_EVIDENCE and entity.state != "gone"):
            person = contacts[contact]
            role = getattr(person, "role", "").replace("_", " ")
            names = (person.name, person.label(actor), person.name.partition(" ")[0], role, f"the {role}")
            terms = witness_confidence.Terms.of(entity)
            if terms and addressees is None:
                addressees = {n.id: addressing.called(n.label(actor), n.name, getattr(n, "role", "").replace("_", " "))
                              for n in ws.present if not n.gone}
                known = {s.lstrip("~").casefold() for forms in addressees.values() for s in forms}
                unintroduced = frozenset(s.casefold() for n in ws.present if not n.gone and n.name
                                         for s in (n.name, n.name.split()[0]) if s.casefold() not in known)
            if terms:
                names = tuple(s.lstrip("~") for s in addressing.called(person.label(actor), person.name, role))
            out[entity.ref] = Source(contact, entity.name, observation["text"], observation["minute"], discussed,
                                     tuple(filter(None, names)), terms, features.has_record_access(observation, contact, terms.record_ref, ws.minutes) if terms else False,
                                     addressees if terms else None, unintroduced if terms else frozenset())
    return out


def instructions(sources):
    return ("\nFor evidence, include a reference only for a talk where the player actually communicates a finding "
            "from one of their observations to the person addressed. Use present for their own substantive account in "
            "their own words, including a question that actually conveys the finding. A guess, another person's rumor, "
            "a conditional offer, denying someone else's words or mentioning an object alone does not present the finding. "
            "Use present also when they correct or retract their own earlier account to this listener. Use revisit "
            "when the player follows up on an observation previously discussed with this person. Copy the whole "
            "spoken part of that talk verbatim, including qualifications. Use [] when none apply. Observations: "
            + json.dumps([{"source": ref, "name": row.name, "observation": row.text, "contact": row.contact,
                           "previously_discussed": row.discussed} for ref, row in sources.items()], ensure_ascii=False))


def contract(base, sources):
    # (c157) Keep the existing interpreter, including another trial's narrower action schema.
    class WithEvidence(base):
        evidence: list[Reference] = []

        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            shape = base.model_json_schema(*args, **kwargs)
            reference = Reference.model_json_schema()
            reference["properties"]["source"]["enum"] = list(sources)
            reference["properties"]["to"]["enum"] = sorted({row.contact for row in sources.values()})
            shape["properties"]["evidence"] = {"type": "array", "items": reference}
            shape.setdefault("required", []).append("evidence")
            return shape

    WithEvidence.__name__ = base.__name__
    return WithEvidence


def _names_listener(frame, names):
    audience = "|".join(re.escape(name) for name in names)
    return bool(names and re.fullmatch(rf"(?:{addressing.TELLING})?(?:{audience})", frame.strip(), re.I))


def _addressed_words(raw, names):
    frame = re.split(r"[:,]", raw, maxsplit=1)
    return frame[1].strip() if len(frame) == 2 and _names_listener(frame[0], names) else ""


def _whole_speech(raw, spoken, segments, names, confirm, listener, verified=False):
    quotes = [part for kind, part in segments if kind == "speech"]
    if quotes:
        if " ".join(quotes).strip(" .,;") != spoken.strip(" .,;"):
            return False
        frames = [part.strip(" ,:") for kind, part in segments if kind == "plain"]
        if verified or all(_names_listener(frame, names) or frame.casefold() in {"i say", "i ask"} for frame in frames):
            return True
        return len(frames) == 1 and confirm(raw, spoken, frames[0], listener)
    return raw.strip() == spoken or _addressed_words(raw, names) == spoken


def _listeners(raw, segments, people):
    if people:
        for kind in ("plain", "action"):
            phrases = [part for k, part in segments if k == kind] if segments else [raw]
            found = {who for phrase in phrases for call in addressing.addressed(phrase, people) for who in call.who}
            if found:
                return found
            if not segments:
                break
        # (c158) A person mentioned inside a quotation is only its addressee when actually called.
        for kind, part in segments:
            if kind == "speech" and (calling := re.match(r"^([^,:!?]+)\s*[,!:]", part)):
                called = calling[1].strip().casefold()
                found = {who for who, forms in people.items() if any(called == n.lstrip("~").casefold() for n in forms)}
                if found:
                    return found
    return set()


def _voice_frames(raw, segments):
    frames = [part.strip(" ,:") for kind, part in segments if kind == "plain"]
    if frames and any(kind == "speech" for kind, _ in segments):
        return frames
    lines = [part for kind, part in segments if kind == "speech"] if segments else [raw]
    leads = [m[1].strip() for line in lines if (m := re.match(r"^([^,!:?.]+)\s*[,!:]", line))]
    return [lead for lead in leads if re.fullmatch(r"[\w'’\-]+(?:\s+[A-Z][\w'’\-]*)*", lead)
            or re.match(addressing.TELLING, lead, re.I)]


def answered_recipient(ws, actor, answer, question):
    words = question.get("witness_words")
    if question.get("witness_actor") != actor:
        return None
    visible = {n.id: tuple(s.lstrip("~").casefold() for s in addressing.forms_of(n, actor)) for n in ws.present if not n.gone}
    # (c158) A newly addressed question supersedes the pending one without reviving its private words.
    if sum(bool(_addressed_words(answer, forms)) for forms in visible.values()) == 1:
        return answer
    called = answer.strip(" .!?").casefold()
    matches = [n for n in ws.present if n.id in visible and called in visible[n.id]]
    if len(matches) == 1:
        return f'{matches[0].label(actor)}, "{words}"' if words else ""
    return None


def bind(actions, references, offered, raw, actor, partner, *, confirm=None):
    segments = markup.segments(raw) if markup.has_markup(raw) else []
    check_frame = cache(confirm_frame if confirm is None else lambda raw, spoken, frame, listener: confirm(raw, spoken, frame))
    people = next((r.addressees for r in offered.values() if r.addressees), None)
    holders = {r.contact for r in offered.values() if r.terms}
    addressed = _listeners(raw, segments, people)
    quotes = " ".join(part for kind, part in segments if kind == "speech")
    talks = [step for step in actions if step.kind == "talk"]
    for step in actions:
        if step.kind != "talk" or getattr(step, "_agreement", None):
            continue
        listener = step.target or partner
        voice = None
        if len(actions) == 1 and people and not step.force:
            frames = _voice_frames(raw, segments)
            public_names = tuple(s.lstrip("~") for forms in people.values() for s in forms)
            if (not segments and not frames and references and step.speech and step.speech != raw.strip()
                    and not _addressed_words(raw, public_names)):
                frames = [raw]
            unknown = next(s.unintroduced for s in offered.values() if s.terms and s.addressees)
            if any(_names_listener(frame, unknown) for frame in frames):
                step._witness_question = (quotes or _addressed_words(raw, unknown)) if len(frames) == 1 else ""
                continue
            if frames and not all(_names_listener(f, public_names) or f.casefold() in {"i say", "i ask"} for f in frames):
                voice = _voice(raw, people)
                called = voice.called.strip() if voice else ""
                matches = {who for who, forms in people.items() if called.casefold() in {s.lstrip("~").casefold() for s in forms}}
                if not voice or voice.delivery == "unclear" or called and (called not in raw or len(matches) != 1):
                    step._witness_question = ((quotes or _addressed_words(raw, (called,))) if
                                              voice and voice.delivery == "speaks" and called and called in raw else "")
                    continue
                if voice.delivery == "only_listens":
                    # (c158) Observe the real scene without turning attributed or imagined words into an NPC event.
                    from llm.contracts import ActionIntent
                    look = ActionIntent(kind="look")
                    look._source_clause = "I listen quietly to the people here."
                    look._witness_listening = True
                    actions[0] = look
                    continue
                if called:
                    addressed = matches
                if voice.delivery == "reports":
                    step.speech = " ".join(f'"{p}"' if k == "speech" else p for k, p in segments if k != "action") if segments else raw
                    if len(addressed) == 1 and addressed <= people.keys():
                        step.target = next(iter(addressed))
                    continue
        verified = bool(voice and voice.delivery == "speaks")
        if (len(talks) == 1 and people and (listener in holders or holders & addressed)
                and (references or addressed and addressed != {listener})):
            # (c158) The actual addressee and the complete words must reach the ordinary speaker as well.
            if len(addressed) == 1 and addressed <= people.keys():
                step.target = next(iter(addressed))
            to = step.target or partner
            source = next((s for s in offered.values() if s.terms and s.contact == to), None)
            names = source.address_names if source else tuple(people.get(to, ()))
            if quotes and _whole_speech(raw, quotes, segments, names, check_frame, names, verified):
                step.speech = quotes
            elif quotes and step.speech.strip(" .,;") in quotes:
                step.speech = " ".join(f'"{part}"' if kind == "speech" else part for kind, part in segments if kind != "action")
            elif not segments and (said := _addressed_words(raw, names)):
                step.speech = said
        matches = [ref for ref in references if ref.source in offered and ref.to == offered[ref.source].contact
                   and ref.to == (step.target or partner) and ref.spoken.strip() and ref.spoken.strip(" .,;") == step.speech.strip(" .,;")
                   and (not offered[ref.source].terms or not addressed or addressed == {ref.to})
                   and _whole_speech(raw, ref.spoken, segments, offered[ref.source].address_names, check_frame,
                                     offered[ref.source].address_names if offered[ref.source].terms else (), verified)
                   and not any(part in ref.spoken for kind, part in segments if kind == "action")]
        proposals = []
        for key in dict.fromkeys(ref.source for ref in matches):
            one = [ref for ref in matches if ref.source == key]
            if len({ref.meaning for ref in one}) == 1:
                ref = one[0]
                audible = markup.scrub_speech(ref.spoken, raw) if segments else ref.spoken
                proposals.append(Presentation(actor, ref, offered[key], audible))
        candidates = [p for p in proposals if p.reference.meaning == "present" and p.source.terms and not p.source.has_access]
        if config.INVESTIGATION_EVIDENCE and len(candidates) == 1:
            # (c158) Compare the whole audible account to one unambiguous duty before the talk operation.
            p = candidates[0]
            reading = witness_confidence.read(p.audible, p.source.text, p.source.name, p.source.contact, p.source.terms)
            proposals[proposals.index(p)] = replace(p, reading=reading)
        step._presented_observation = proposals


def address(ws, actor, npc, step, said, *, outcomes: list[witness_confidence.Outcome | witness_confidence.Standing] | None = None):
    """Remember who actually spoke. A configured witness can also decide access to their own record."""
    if actor != ws.acting or not any(p.id == npc.id and not p.gone for p in ws.present):
        return ""
    private = bool(getattr(step, "_private_delivery", None))
    lines = [_account(ws, actor, npc, proposal, said, outcomes, private=private)
             for proposal in getattr(step, "_presented_observation", ()) or ()]
    return "\n".join(dict.fromkeys(line for line in lines if line))


def _account(ws, actor, npc, proposal, said, outcomes, *, private=False):
    ref = proposal.reference
    if actor != proposal.actor or ref.to != npc.id or said not in (ref.spoken, proposal.audible):
        return ""
    if private and proposal.source.terms:
        said = proposal.audible  # (c162) Store private testimony in the same form the record holder's ruling uses.
    entity = ws.store.load_entity(ref.source)
    if (not entity or entity.kind != "feature" or "confidence_source" in entity.data or "private_account" in entity.data
            or entity.data.get("interview_contact") != npc.id):
        return ""
    record = features.observation(entity, actor)
    if not record or (record["text"], record["minute"]) != (proposal.source.text, proposal.source.minute):
        return ""
    earlier = record.get("interview") or {}
    if earlier and earlier.get("contact") != npc.id:
        return ""
    enrolled = config.INVESTIGATION_EVIDENCE and entity.state != "gone" and ref.meaning == "present"
    changed = False
    heard = ""
    if ref.meaning == "revisit":
        if not earlier:
            return ""
        heard = ("In an earlier conversation this speaker personally told you the following. It is their account, "
                "and you may question it. Earlier words: " + json.dumps(earlier["said"], ensure_ascii=False)
                + (" Their most recent account, which can correct the first: " + json.dumps(earlier["latest"], ensure_ascii=False)
                   if "latest" in earlier else ""))
    elif enrolled:
        heard = ("The speaker addressed these words to you about an observation. You heard their account. "
                 "Its claims remain theirs to substantiate. Their words: " + json.dumps(said, ensure_ascii=False))
        if not earlier:
            record["interview"] = {"contact": npc.id, "minute": ws.minutes, "said": said}
            changed = True
        elif said != earlier.get("latest", earlier["said"]):
            earlier.update(latest=said, latest_minute=ws.minutes)
            changed = True
    before = record.get("record_access")
    result = witness_confidence.decide(ws, actor, npc, entity, record, proposal, enrolled=enrolled)
    if changed or before != record.get("record_access"):
        ws.store.save_entity(entity)
    if result:
        if outcomes is not None:
            outcomes.append(result)
        if result["outcome"] == "unchanged":
            return heard
        return "\n".join(filter(None, (heard, witness_confidence.brief(result))))
    return heard
