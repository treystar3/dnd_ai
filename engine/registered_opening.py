"""Check a character's desired change against the visible mechanics of an operable passage."""
from dataclasses import dataclass
import json
import re
from typing import Literal

from pydantic import BaseModel

from engine import actor, features, operation


class OpeningIntent(BaseModel):
    mode: Literal["open_now", "observe", "other"]
    source: str
    ref: str = ""
    verb_words: str = ""
    subject_words: str = ""
    result_words: str = ""
    footing_words: str = ""


@dataclass(frozen=True)
class Opening:
    ref: str
    authorized: bool
    actor: str = ""
    source: str = ""
    revision: int = -1


def reachable(ws, actor_id, entity):
    me = ws.player_of(actor_id)
    if not entity or not features.operable(entity) or entity.state in {"unseen", "gone"} or entity.place != me.location:
        return False
    if "physical_support" in entity.data:
        from engine import physical_placement
        return physical_placement.support_here(ws, actor_id, entity)
    return (me.spot == entity.ref or me.spot in entity.data.get("links", []) and
            me.spot in entity.data["operable"].get("from", []))


def words(text):
    return " ".join(text.casefold().replace("\u2019", "'").split())


def preserves_footing(suffix, subject):
    if not suffix:
        return True
    # (c183) A direction to hold one's present footing has no travel effect. All other continuations remain unsettled.
    name = rf"(?:it|{re.escape(subject)})"
    staying = (rf"(?:stop|stay|remain|stand) (?:put|here|where i (?:am|stand)|"
               rf"on (?:this|my) side(?: of {name})?)")
    crossing = rf"(?:step|walk|go|pass) through(?: {name})?|cross(?: {name})?"
    return bool(re.fullmatch(rf"(?:,\s*|\s+)(?:(?:and|but) (?:i )?(?:{staying}|(?:do not|don't) (?:{crossing}))"
                             rf"|without (?:(?:stepping|walking|going|passing) through(?: {name})?|crossing(?: {name})?))", suffix))


def selection(ws, actor_id, targets, ruling, text):
    from llm.gateway import LLMError, generate
    op = operation.current()
    me = ws.player_of(actor_id)
    parts = {e.ref: e for e in features.offered(ws, me.location) if features.operable(e)}
    if not parts:
        return None
    proposed = {target.ref for c in ruling.changes if (target := targets.get(c.target)) and target.ref in parts
                and c.state in {"opened", "open"} and c.becomes in {"access", "state"}}
    # (c183) Existing world lookup nominates a subject; authority requires the literal subject below.
    hint = features.find(ws, text, me.location)
    relevant = proposed | ({hint.ref} if hint is not None and hint.ref in parts else set())
    if not relevant and me.spot in parts:
        relevant.add(me.spot)
    if not relevant:
        return None
    candidates = [dict(ref=e.ref, name=e.name, motion=e.data["operable"]["motion"], position=e.data["operable"]["position"],
                       at=e.ref == me.spot, within_reach=reachable(ws, actor_id, e)) for e in parts.values()]
    try:
        read = generate("audit_compare", "Read the original player's complete act independently. Is the character trying to "
                        "open one registered physical passage now, only observing one, or doing something else? Any "
                        "negation, future condition, quoted words or someone else's act cannot authorize opening. "
                        "Use the supplied actor identity. Choose the matching ref. Copy the entire source. Copy its actual "
                        "verb, affected subject, and separately stated result from the physical deed alone. If they also "
                        "say where they remain, copy that qualifier into footing_words. Never supply missing words.",
                        json.dumps(dict(player=text, actor=actor_id, passages=candidates), ensure_ascii=False),
                        OpeningIntent, temperature=0, retries=0, outside=True)
    except LLMError:
        return Opening(next(iter(relevant)) if len(relevant) == 1 else "", False)
    if read.mode == "other" and not proposed:
        return None
    subject = words(read.subject_words)
    matches = [e for e in parts.values() if subject in {words(e.name), words(e.name).removeprefix("the ")}
               or subject == "it" and e.ref == me.spot]
    entity = parts.get(read.ref) if read.ref else (matches[0] if len(matches) == 1 else None)
    if not entity:
        return Opening("", False)
    verb, result = words(read.verb_words), words(read.result_words)
    motion = entity.data["operable"]["motion"]
    action = verb == "open" and not result or verb == motion and result in {"open", "wide", "wide open"}
    deed = " ".join(w for w in (verb, subject, result) if w)
    whole = words(text).rstrip(".!").strip()
    body = re.sub(r"^(?:i'll|i will|i) ", "", whole)
    suffix = body[len(deed):] if body.startswith(deed) else None
    # (c183) A copied verb and noun cannot hide a condition, another actor or an observational governing verb.
    target = next(t for t in targets.rows if t.ref == entity.ref)
    supported = all(n.kind in {"part", "way"} and target.code in ruling.uses and n.where == f"part of {target.code}"
                    for n in ruling.needs)
    authorized = (read.mode == "open_now" and read.source == text and action and matches == [entity]
                  and suffix is not None and preserves_footing(suffix, subject)
                  and (not read.footing_words or words(read.footing_words).rstrip(".!") in suffix)
                  and actor.actor_of(ws).character_id == actor_id and op and op.actor == actor_id and op.text == text
                  and not (set(proposed) - {entity.ref}) and len(ruling.changes) == len(proposed)
                  and supported and not ruling.place_effect and len(ws.plan_now or ()) == 1)
    return Opening(entity.ref, bool(authorized), actor_id, text, op.revision_seen if op else -1)


def check(ws, actor_id, opening):
    """(the panel, why it cannot be opened now or "", whether that is for this character alone)."""
    entity = ws.store.load_entity(opening.ref) if opening.ref else None
    if not reachable(ws, actor_id, entity):
        return entity, "That doorway is out of reach." if entity else features.F["refused"]["unknown"], False
    if not features.obstruction(entity, ws.minutes, ws.store)[0]:
        _, why, eyes = features.try_way(ws, actor_id, entity)
        return entity, why, bool(eyes)
    position = entity.data["operable"]["position"]
    if not opening.authorized or position != "closed":
        return entity, f"The way to {entity.name} is {position}.", False
    return entity, "", False


def finish(ws, actor_id, opening, degree, minutes):
    from engine.domain_events import Acted
    from ui import console
    entity, why, private = check(ws, actor_id, opening)
    if why:
        ws.refuse_for(actor_id, why, private=private)
        return ""
    if degree not in {"success", "strong success"}:
        ws.notice(Acted(minute=ws.minutes, place=entity.place, what=operation.current().text, degree=degree, by=actor_id))
        ws.advance(minutes)
        ws.refuse_for(actor_id, features.open_now(entity, ws.minutes, ws.store)[1])
        return degree
    fact = features.change(ws, entity, "opened", opening=opening)
    if not fact:
        return ""
    ws.notice(Acted(minute=ws.minutes, place=entity.place, what=fact, degree=degree, by=actor_id, changes=("opened",)))
    ws.advance(minutes)
    console.narrate(fact)
    ws.remember_narration(fact)
    return degree
