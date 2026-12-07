"""Bind a follow-up journey to the last place personally named to this character."""
import re
from dataclasses import dataclass

from engine import addressing, interpreter_context
from llm.contracts import ActionIntent
from scenes import journey_motion


REFERENCE = re.compile(r"\b(?:there|the place (?:that )?you (?:just )?(?:named|mentioned|described))\b", re.I)
THANKS = re.compile(r"(?:thanks|thank you)(?: for (?:(?:the|your) [a-z]+|[a-z]+ing (?:it|that|me|us|the way)(?: out)?))?[.!]?", re.I)


def aliases_of(ws, place, neighbors):
    name = " ".join(place.name.casefold().split())
    aliases = {name}
    if place.id in neighbors and place.parent:
        town = ws.world.places[place.parent].name.casefold().removeprefix("the ")
        if name.removeprefix("the ").startswith(town + " "):
            aliases.add(name.replace(town + " ", "", 1))
    return aliases


def named_places(ws, line, origin):
    words = " ".join(line.casefold().split())
    neighbors = ws.world.neighbors(origin)
    matches = []
    for place in ws.world.places.values():
        aliases = aliases_of(ws, place, neighbors)
        if words.rstrip(".!?") == place.name.casefold().removeprefix("the "):
            aliases.add(words.rstrip(".!?"))
        for alias in aliases:
            if alias:
                matches.extend((m.start(), m.end(), place.id) for m in
                               re.finditer(r"(?<![\w'])" + re.escape(alias) + r"(?![\w'])", words))
    # (c183) A town qualifier inside a complete place name does not introduce a second destination.
    spans = [(a, b, pid) for a, b, pid in matches
             if not any(x <= a and b <= y and (x, y) != (a, b) for x, y, _ in matches)]
    if spans and re.search(r"\b(?:or|between)\b", words):
        return None
    for start, end, _ in spans:
        if re.match(r"\s+(?:of|and|or)\b", words[end:]) or re.search(r"\b(?:and|or) (?:the )?$", words[:start]):
            return None
    return {pid for _, _, pid in spans}


def identifies_destination(ws, speech, place, origin):
    parts = addressing.parts(speech)
    if len(parts) != 1 or parts[0].quoted:
        return False
    # (c183) A landmark beside an unknown destination can be the only map name in a perfectly clear direction.
    words = " ".join(speech.casefold().split()).rstrip(".!")
    aliases = aliases_of(ws, place, ws.world.neighbors(origin))
    if journey_motion.chosen_destination(words, {place.id: aliases}) == place.id:
        return True
    for alias in aliases:
        prefix, found, suffix = words.partition(alias)
        if not found:
            continue
        subject = not prefix and (not suffix or re.fullmatch(r" (?:is|lies|stands|sits) (?:on|in|along|by|near|off) [\w' -]+", suffix))
        identification = re.fullmatch(r"(?:(?:you (?:will|can) )?find|try|visit|(?:they|we) (?:gather|meet) at|meet (?:me|us) at) ", prefix)
        purpose = re.fullmatch(r" for (?:a|an|some) [a-z]+(?: [a-z]+)*", suffix)
        if purpose and re.search(r"\b(?:and|to|if|when|until|before|after|unless|instead|at|near|beyond|beside)\b", suffix):
            purpose = None
        if subject or identification and (not suffix or purpose or re.fullmatch(r" (?:by|on|in|along|near|off) [\w' -]+", suffix)):
            return True
    return False


def last_destination(ws, partner, origin):
    if (getattr(ws, "_conversation_origin", ()) != (ws.acting, origin, partner.id) or len(ws.convo) < 2
            or ws.convo[-2][0] != "Stranger" or ws.convo[-1][0] != partner.name):
        return None
    with ws.store.transaction():
        record = ws.store.load_operations()
        pending = ws.store.unshown()
    turns = [t for t in interpreter_context.previous(record, ws.acting) if t["steps"] < ws.input_count[0]]
    if not turns:
        return None
    turn = turns[-1]
    shown = [(op, words) for op, kind, words in turn.get("page", ()) if kind == "speech"]
    if not shown or any(op in pending for op, _ in shown):
        return None
    reply = next((op for op in record["ops"] if op["id"] == shown[-1][0]), {})
    if ((reply.get("kind"), reply.get("actor"), reply.get("steps")) != ("action:talk", ws.acting, turn["steps"])
            or reply.get("deed", {}).get("fate") != "committed"):
        return None
    speech = [line.partition(": ") for _, line in shown]
    label = {partner.name.casefold(), partner.label(ws.acting).casefold()}
    if (not speech or any(who.casefold() not in label or not sep for who, sep, _ in speech)
            or speech[-1][2] != " ".join(ws.convo[-1][1].split())):
        return None
    last = named_places(ws, speech[-1][2], origin)
    if not last or len(last) != 1:
        return None
    earlier = [named_places(ws, words, origin) for _, _, words in speech[:-1]]
    if any(refs is None or refs - last for refs in earlier):
        return None
    destination, = last
    if destination in ws.world.neighbors(origin) and identifies_destination(ws, speech[-1][2], ws.world.places[destination], origin):
        return destination
    return None


@dataclass(frozen=True)
class SpokenRoute:
    actor: str
    origin: str
    destination: str

    def holds(self, ws):
        return (ws.acting == self.actor and ws.player_of(self.actor).location == self.origin
                and self.destination in ws.world.neighbors(self.origin))


def prepare(ws, declaration, plan):
    moves = [s for s in plan if s.kind == "move"]
    if not moves:
        return None
    pieces = journey_motion._pieces(declaration)
    if not pieces:
        return [] if any(p.quoted and REFERENCE.search(p.text) for p in addressing.parts(declaration)) else None
    motion = pieces[-1]
    ref = REFERENCE.search(motion)
    if not ref:
        return None
    # (c183) Capture the speaker's delivered answer before an earlier thanks in this input changes the conversation.
    partner = ws.partner
    if not partner or partner not in ws.present or partner.gone:
        return []
    if len(moves) != 1 or [s.kind for s in plan] not in (["move"], ["talk", "move"]):
        return []
    if len(pieces) != len(plan) or any(s.force or s.mark or s.ability or s.checks or s.seek for s in plan):
        return []
    origin = ws.player_of(ws.acting).location
    destination = last_destination(ws, partner, origin)
    own_motion = re.sub(r"^(?:and )?then[,\s]+", "", journey_motion._words(motion))
    if (not destination or moves[0].destination != destination or not re.match(r"^i(?: |'m )", own_motion)
            or journey_motion.chosen_destination(motion, {destination: (ref[0],)}) != destination):
        return []
    steps = []
    if len(pieces) == 2:
        thanks = pieces[0]
        talk = plan[0]
        if (talk.target not in ("", partner.id) or talk.destination not in ("", partner.id)
                or talk.speech != thanks or not (THANKS.fullmatch(thanks)
                or journey_motion.closed_address(thanks, partner.label(ws.acting)))):
            return []
        said = ActionIntent(kind="talk", target=partner.id, speech=thanks)
        said._source_clause = thanks
        steps.append(said)
    walk = ActionIntent(kind="move", destination=destination)
    walk._source_clause = motion
    walk._local_route_authority = (ws.acting, origin, destination, declaration)
    walk._route_guard = SpokenRoute(ws.acting, origin, destination)
    return [*steps, walk]
