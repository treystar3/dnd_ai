"""A particular person offered on arrival can be addressed by what they are doing (c150)."""
from dataclasses import dataclass
import random
import re

from engine import clock, first_sight, moments, routines


LEGACY = "Give the place and one person doing one thing; the rest waits until they look."


@dataclass(frozen=True)
class Arrival:
    directive: str
    label: str = ""
    doing: str = ""
    individuals: tuple[str, ...] = ()
    available: tuple[str, ...] = ()

    def check(self, candidate):
        mode = routines.R["arrival_visits"]["check_mode"]
        for sentence in re.split(r"[.!?;]", candidate.text.casefold()):
            for individual in self.individuals:
                m = re.search(rf"\b(another pair of|a pair of|pair of|a|an|the|one|another|two|three)\s+(?:[\w'-]+\s+)?{re.escape(individual)}s?\s+"
                              r"(?:is|are|stands?|stand|walks?|walk|sweeps?|sweep|watches|watch|works?|work|waits?|wait|"
                              r"leans?|lean|sits?|sit|pauses?|pause|kneels?|kneel|carries|carry|turns?|turn|crosses|cross|looks?|look)\b", sentence)
                if not m:
                    continue
                if re.match(r"\s+(?:not|nowhere|absent)\b", sentence[m.end():]):
                    continue
                count = {"another pair of": 3, "another": 2, "two": 2, "three": 3, "pair of": 2, "a pair of": 2}.get(m[1], 1)
                if self.available.count(individual) < count:
                    return mode, f"The arriving character sees no such individual here: {m[0].strip()}."
        return mode, ""


def resolve(ws, actor_id: str, *, allow_visit=True) -> Arrival:
    rules = routines.R["arrival_visits"]
    if not rules["enabled"]:
        return Arrival(first_sight.directive(ws, actor_id) or LEGACY)      # (f1035) a place new to them is told whole
    place = ws.world.places[ws.player_of(actor_id).location]
    visitors = [n for n in ws.present if n.activity]
    key = f"arrival:{place.id}"
    if (allow_visit and not visitors and not ws.present and place.type in rules["places"] and not place.danger
            and clock.period(ws.minutes) in rules["periods"] and not ws.store.npc_exists(key)):
        rng = random.Random(f"{ws.store.meta.seed}:{key}")
        npc = moments.visitor_identity(ws, actor_id, {"role": rules["role"]}, rng, key)
        ws.visit(npc, ws.minutes + rules["minutes"])
        visitors = [n for n in ws.present if n.id == key and n.activity]
    roles = {r.replace("_", " ") for r in ws.world.roles}
    common = {"local", "person", "people", "worker", "passerby", "stranger"}
    individuals = tuple(sorted(roles | common | {"man", "woman", "men", "women", "watchman", "watchmen"}))
    known = []
    for n in ws.present:
        names = common | {n.role.replace("_", " "), n.label(actor_id).removeprefix("the ").casefold()}
        names.update({"male": {"man", "men"}, "female": {"woman", "women"}}.get(n.gender, set()))
        if n.role in {"guard", "watch_captain"}:
            names.update(("watchman", "watchmen"))
        known.extend(names)
    if not visitors:
        return Arrival("The arrival has no particular local person in view.", individuals=individuals, available=tuple(known))
    npc = min(visitors, key=lambda n: n.id)
    label = npc.label(actor_id)
    directive = f"Their attention falls on this person who is here.\nADDRESSABLE ARRIVAL: {label} | {npc.activity}\n"
    return Arrival(directive, label, npc.activity, individuals, tuple(known))


def bind(event, arrival: Arrival):
    if not arrival.individuals:                                            # (f1035) nobody to check for, whatever the words
        return event
    from engine import passage_facts
    return passage_facts.bind(event, arrival.check)


def for_look(ws, actor_id, brief):
    return bind(brief, resolve(ws, actor_id, allow_visit=False))


def addressed(ws, text: str) -> str:
    """Only words describing the addressee may bind a step; never the quoted question."""
    if not routines.R["arrival_visits"]["enabled"]:
        return ""
    head = re.split(r"""["“:]""", text, maxsplit=1)[0].strip()
    addressed = re.match(r"^(?:I\s+)?(?:ask|tell|greet|address|speak to|talk to|call to|say to)\s+(.*)", head, re.I)
    if not addressed:
        return ""
    phrase = re.split(r"\b(?:whether|what|why|when|where|if|about)\b|[,;.!?]", addressed[1], maxsplit=1, flags=re.I)[0]
    words = set(re.findall(r"[a-z]+", phrase.lower()))
    matches = []
    for n in ws.present:
        if ("woman" in words and n.gender != "female") or ("man" in words and n.gender != "male"):
            continue
        activity = set(re.findall(r"[a-z]+", n.activity.lower())) - {
            "a", "the", "an", "with", "on", "of", "at", "their", "out", "up", "over", "off", "in", "by"}
        if activity and activity <= words:
            matches.append(n.id)
    return matches[0] if len(matches) == 1 else ""


def question_focus(ws, npc, text, said):
    """A question's pronoun can point at the thing in the player's description of this listener."""
    if not said or not re.fullmatch(
            r"(?:what|was|were|is|are|did|do|does|has|have|can)\s+"
            r"(?:(?!a\b|an\b|the\b|my\b|your\b|this\b|that\b)[\w'-]+\s+)*"
            r"(?:inside|in|on|under|from|within)\s+it\s*[?!.]?", said.strip(), re.I):
        return ""
    if addressed(ws, text) != npc.id:
        return ""
    thing = re.fullmatch(r"[a-z]+ing\s+(?:(?:out|off|up|over)\s+)?(?:a|an|the)\s+([a-z]+(?:\s+[a-z]+)?)",
                         npc.activity.casefold())
    if not thing:
        return ""
    return f"THE THING THEY ARE ASKING ABOUT: the {thing[1]}. You are {npc.activity}."


def current_visitors(ws, assign: bool):
    """Until their stay ends a passing local remains in their own place, including while the character is away."""
    at = ws.player_of(ws.acting).location
    keep = []
    for ref, until, place in getattr(ws, "visitors", []):
        if ref.startswith("arrival:") and until <= ws.minutes and assign and ws.store.npc_exists(ref):
            npc = ws.store.load_npc(ref)
            if not npc.gone:
                from engine import pulse
                pulse.remove_npc(ws.store, ws.world, npc, "continued their journey", ws.minutes, dead=False, live=ws.live_rows())
        elif until > ws.minutes and (place == at or ref.startswith("arrival:")) and ws.store.npc_exists(ref):
            keep.append((ref, until, place))
        elif ref.startswith("arrival:") and not assign:
            keep.append((ref, until, place))
    return keep
