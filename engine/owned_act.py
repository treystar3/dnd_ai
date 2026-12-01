"""Resolve a ruling's requirement for an existing possession against the acting character (c187)."""
from __future__ import annotations

import re

from engine import markers, objects, told


_CONTAINER = r"(?:backpack|pack|pouch|pocket|satchel|inventory)\b"
_INSIDE = r"\b(?:in|inside|from|out of)\s+"
_OWN_PACK = re.compile(_INSIDE + r"my\s+" + _CONTAINER)
_PACK = re.compile(_INSIDE + r"(?:(?:the|my|your|their|his|her|(?:the )?(?:player|character|traveler)'s)\s+)?" + _CONTAINER)
_BOUNDARY = re.compile(r"[,.;:!?\"()]|\s+(?:and|but|then|while|with|using|from|in|into|on|onto|at|to|against|by|for|beside|under|before|after|without|is|was|has|now)\b")


def _normal(text):
    return " ".join(text.casefold().replace("’", "'").split())


def _possessions(source):
    for match in re.finditer(r"\bmy\s+", source):
        phrase = _BOUNDARY.split(source[match.end():], maxsplit=1)[0].strip()
        if phrase:
            yield phrase, bool(re.search(r"\b(?:with|using)\s*$", source[:match.start()]))


def _answers(asked, name):
    return objects.same_thing(asked, name) and objects._words(asked) <= objects._words(name)


def check(ws, actor_id, targets, ruling, text):
    """Return a supported ruling or the existing reason to decline, before either facts or prose are kept."""
    source = _normal(text)
    needs = [n for n in ruling.needs if n.kind == "thing"]
    possessions = list(_possessions(source))
    if not possessions and not any(_PACK.search(_normal(n.where)) for n in needs):
        return ruling, "", ""
    me = ws.player_of(actor_id)
    saved = ws.store.load_player(actor_id)
    held = objects.carried(ws.store, actor_id)
    names = [e.name for e in held]
    for item in [*saved.character.inventory, *saved.character.equipment.values(), *saved.character.key_items]:
        if item is not None and getattr(item, "quantity", 1) > 0:
            names.append(item.name)

    ground = objects.here(ws.store, me.location, ws.minutes)
    named = [*names, *(e.name for e in ground), *(n.name for n in needs)]
    claims = {}
    for phrase, instrument in possessions:
        if any(objects.same_thing(phrase, name) for name in named):
            claims[phrase] = claims.get(phrase, True) and instrument
    for match in _OWN_PACK.finditer(source):
        for name in named:
            bare = objects.name_of(_normal(name)).removeprefix("the ")
            if re.search(rf"\b{re.escape(bare)}\s*$", source[:match.start()]):
                claims[bare] = False
    for n in needs:
        if _PACK.search(_normal(n.where)) and not any(objects.same_thing(phrase, n.name) for phrase in claims):
            claims[objects.name_of(n.name).removeprefix("the ")] = False
    if not claims:
        return ruling, "", ""
    if me.location != saved.location:
        return ruling, markers.words("absent_item"), ""

    for phrase, instrument in claims.items():
        matches = [name for name in names if _answers(phrase, name)]
        if not matches:
            if any(objects.same_thing(phrase, n.name) for n in needs) and phrase in source:
                return ruling, told.say("lacks_good", ws.store.meta.turn, thing=phrase), ""
            return ruling, markers.words("absent_item"), ""
        if len(matches) > 1:
            return ruling, markers.words("ambiguous"), ""
        # (c187) Generic success prose is no writer for a change to a carried item.
        if not instrument:
            return ruling, "That won't work, not this way. Do something else.", ""

    carried_refs = {e.ref for e in held}
    for code in {*ruling.uses, *(ch.target for ch in ruling.changes)}:
        t = targets.get(code)
        e = ws.store.load_entity(t.ref) if t and t.kind == "object" else None
        if e and any(objects.same_thing(phrase, e.name) for phrase in claims):
            if e.ref not in carried_refs or any(ch.target == code for ch in ruling.changes):
                return ruling, markers.words("ambiguous"), ""
    remaining = [n for n in ruling.needs if n.kind != "thing"
                 or not any(objects.same_thing(phrase, n.name) for phrase in claims)]
    # (c201) The checked possession establishes only the use of that instrument.
    used = [next(name for name in names if _answers(phrase, name)) for phrase in claims]
    return ruling.model_copy(update={"needs": remaining, "works": ""}), "", "use " + " and ".join(used)
