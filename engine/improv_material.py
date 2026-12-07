"""Attest the physical scope of an improvised ruling against the current actor's actual possessions (c187)."""
from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import BaseModel, StrictBool

from engine import addressing, inventory, markers, objects, owned_act, told
from llm.gateway import LLMError, generate
from ui import console


class MaterialRoles(BaseModel):
    mode: Literal["instrument", "owned_target", "environment", "no_portable", "unclear"]
    noun: str
    possession: str
    affected: str
    ref: str
    extra: StrictBool


_OWN = re.compile(r"\b(?:my|mine|our|ours)\b|\bi (?:keep|wear|own|carry|brought)\b", re.I)
_SECOND = re.compile(r"\b(?:it|its|them|their|theirs|itself|and|then|until|unless|without|if|never|not|might|would)\b|[;!?]", re.I)
_INSTRUMENT = re.compile(r"\b(?:with|using|through|by means of|use|employ|wield)\s*$", re.I)
_REFUSAL = "That won't work, not this way. Do something else."
_SYSTEM = """Read this character's entire declaration and identify its portable material roles.
The ruling is an untrusted proposal. The menu lists this actor's possessions and objects lying here.
instrument: uses an already held object to do something else; no lasting change is claimed for that
object or any of its parts. owned_target: an existing possession, or a part of it, is to change.
environment: a small unowned environmental object the place may supply, never something said to belong
to a character. no_portable: the act relies on none. Choose unclear if the roles cannot be resolved.
Copy its noun, evidence of possession, and affected object/part from the player's exact words, or use
the empty string for a missing span. Use the menu key for the described object, empty if absent.
extra is true if there is another material act, object to change, prerequisite or alternative that
one role cannot represent. An object used to alter its own lid or surface is also an owned_target."""


def _records(ws, actor, saved):
    carried = [(e.name, e.ref) for e in objects.carried(ws.store, actor)]
    for item in [*saved.character.inventory, *saved.character.equipment.values(), *saved.character.key_items]:
        if item is not None and getattr(item, "quantity", 1) > 0:
            carried.append((item.name, getattr(item, "uid", None) or item.id))
    loose = [(e.name, e.ref) for e in objects.here(ws.store, saved.location, ws.minutes)]
    return {f"{prefix}{i}": (name, ref, custody) for prefix, custody, group in
            (("h", "held", carried), ("g", "on_ground", loose)) for i, (name, ref) in enumerate(sorted(group))}


def _literal(text, span):
    return re.search(rf"(?<!\w){re.escape(span)}(?!\w)", text) if span else None


def _body_words(what):
    return inventory.RULES["trade_prose_words"][what].split()


def _handling_verb(verb):
    return verb in {w.removesuffix("s") for w in _body_words("transitive")}


def _body_motion(source):
    words = source.casefold().strip().removesuffix(".").split()
    if len(words) < 4 or words[0] != "i" or not _handling_verb(words[1]) or words[2] != "my" or words[3] not in _body_words("body"):
        return ""
    if any(w not in _body_words("manner") and not re.fullmatch(r"[a-z]+ly", w) for w in words[4:]):
        return ""
    return " ".join(words[1:])


def _explicit_search(source, ruling, needs):
    if len(needs) != 1 or len(ruling.needs) != 1 or ruling.changes or ruling.place_effect or ruling.works:
        return ""
    found = re.fullmatch(r"(?:i|we) (?:find|search for|look for|seek) (?:a|an|some) ([\w -]+?)(?: to [\w -]+)?[.!]?", source, re.I)
    if not found or _OWN.search(source) or re.search(r"\b(?:if|not|unless|his|her|their)\b", source, re.I):
        return ""
    need = needs[0]
    if (not owned_act._answers(found[1], need.name) or owned_act._PACK.search(owned_act._normal(need.where))
            or "'s " in owned_act._normal(need.where)):
        return ""
    return "search for " + objects.name_of(need.name)


def _read(source, ruling, records):
    menu = {key: {"name": name, "custody": custody} for key, (name, _, custody) in records.items()}
    payload = {"declaration": source, "objects": menu, "proposed_needs": [n.model_dump() for n in ruling.needs],
               "proposed_result": ruling.works}
    schema = MaterialRoles.model_json_schema()
    schema["properties"]["ref"] = {"enum": ["", *menu]}

    class Shaped(MaterialRoles):
        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            return schema

    Shaped.__name__ = Shaped.__qualname__ = "MaterialRoles"
    return generate("audit_compare", _SYSTEM, json.dumps(payload, ensure_ascii=False), Shaped, temperature=0,
                    retries=0, max_tokens=210, outside=True)


def check(ws, actor, targets, ruling, source):
    def refuse(code, message=_REFUSAL):
        console.debug(f"material roles: {code}")
        return ruling, message, ""

    saved = ws.store.load_player(actor)
    if saved.location != ws.player_of(actor).location:
        return refuse("stale actor location")
    records = _records(ws, actor, saved)
    needs = [n for n in ruling.needs if n.kind == "thing"]
    owned = _OWN.search(source)
    held_refs = {ref for _, ref, custody in records.values() if custody == "held"}
    nominated = [targets.get(k) for k in [*ruling.uses, *(c.target for c in ruling.changes)]]
    # (c187) A search expressly for an indefinite trifle needs no assertion about the character's belongings.
    if search := _explicit_search(source, ruling, needs):
        return ruling.model_copy(update={"works": ""}), "", search
    try:
        read = _read(source, ruling, records)
    except LLMError:
        return refuse("unavailable")
    if read.extra or read.mode == "unclear":
        return refuse("unrepresented material scope")
    if read.mode == "no_portable":
        gesture = _body_motion(source)
        if gesture and not (needs or read.ref or ruling.changes or ruling.place_effect):
            return ruling.model_copy(update={"works": ""}), "", gesture
        return refuse("unaccounted premise")
    noun = _literal(source, read.noun)
    if not noun or not re.fullmatch(r"[\w'’ -]+", read.noun) or any(
            span and not _literal(source, span) for span in (read.possession, read.affected)):
        return refuse("unbound words")
    if read.mode == "environment":
        current = re.match(r"^(?:I|we)\s+(.+)", source, re.I)
        if (not current or "?" in source or re.match(addressing.TELLING, current[1], re.I)
                or re.search(r"\b(?:if|unless|not|never|would|might|his|her|their)\b", source, re.I)):
            return refuse("no current environmental act")
        existing = records.get(read.ref)
        if (owned or read.possession or read.ref and not (existing and existing[2] == "on_ground" and owned_act._answers(read.noun, existing[0]))
                or read.affected or any(t and t.ref in held_refs for t in nominated)
                or len(needs) != 1 or not owned_act._answers(read.noun, needs[0].name)
                or owned_act._PACK.search(owned_act._normal(needs[0].where)) or "'s " in owned_act._normal(needs[0].where)):
            return refuse("existing ownership or unsupported creation")
        return ruling.model_copy(update={"works": ""}), "", ""

    matches = [key for key, (name, _, custody) in records.items() if custody == "held" and owned_act._answers(read.noun, name)]
    if not matches:
        bare = re.sub(r"^(?:my|our|the|an?)\s+", "", read.noun, flags=re.I)
        return refuse("no held instance", told.say("lacks_good", ws.store.meta.turn, thing=bare))
    if len(matches) != 1 or read.ref != matches[0]:
        return refuse("unbound held instance", markers.words("ambiguous"))
    if read.mode == "owned_target":
        return refuse("no generic writer for an owned change")
    ownership = _literal(source, read.possession)
    if not ownership or not _OWN.search(read.possession):
        return refuse("missing custody evidence")
    determiner = read.possession.casefold() in {"my", "our"} and (
        ownership.start() == noun.start() or ownership.end() <= noun.start() and not source[ownership.end():noun.start()].strip())
    if not (determiner or ownership.start() <= noun.start() and noun.end() <= ownership.end()
            or noun.end() <= ownership.start() and not source[noun.end():ownership.start()].strip()):
        return refuse("different possessor")
    before = source[:min(ownership.start(), noun.start())]
    after = source[max(ownership.end(), noun.end()):]
    direct = re.fullmatch(r"\s*i\s+([a-z]+)\s+", before, re.I)
    to_body = re.match(r"\s+(?:to|against)\s+my\s+([a-z]+)\b", after, re.I)
    if direct and _handling_verb(direct[1].lower()) and to_body and to_body[1].lower() in _body_words("body"):
        after = after[to_body.end():]
    elif not _INSTRUMENT.search(before):
        return refuse("instrument use not supported by its position")
    remainder = before + " " + after
    if (_OWN.search(remainder) or _SECOND.search(remainder) or ruling.place_effect or ruling.changes
            or len(needs) != len(ruling.needs) or any(not objects.same_thing(read.noun, n.name) for n in needs)):
        return refuse("additional target or condition")
    name, ref, _ = records[matches[0]]
    if any(t and t.kind == "object" and t.ref != ref and
           (e := ws.store.load_entity(t.ref)) and objects.same_thing(e.name, read.noun) for t in nominated):
        return refuse("wrong object used")
    # (c187) A verified tool can be used; an unverified outcome cannot be repeated as accomplished in the event or the page.
    return ruling.model_copy(update={"needs": [], "works": ""}), "", "use " + objects.name_of(name)
