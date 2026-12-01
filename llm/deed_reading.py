"""Read the player's chosen deed before exposing any rules that can execute it (c204)."""
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict

from llm import gateway


class Deed(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Literal["do", "observe", "ask", "say", "other", "unclear"]
    act: str
    form: str = ""
    form_words: str = ""
    support: str = ""
    support_name: str = ""
    material: str = ""
    orientation: Literal["", "named", "return", "other"] = ""
    orientation_words: str = ""
    orientation_name: str = ""
    level: Literal["", "waterline", "high_dry", "low_dry", "dry", "other"] = ""
    level_words: str = ""
    recipient: str = ""
    recipient_name: str = ""
    goods: str = ""
    count: int = 0
    convey: str = ""
    claim: str = ""
    work: str = ""
    comparison: str = ""
    travel: str = ""
    guide: str = ""
    purpose: str = ""
    condition: str = ""
    extra: str = ""

    def anchored(self, words):
        fields = ("act", "form_words", "support", "material", "orientation_words", "level_words",
                  "recipient", "goods", "convey", "claim", "work", "comparison", "travel", "guide", "purpose", "condition", "extra")
        return (bool(self.act.strip()) and all(_normal(getattr(self, key)) in _normal(words) for key in fields)
                and bool(self.form) == bool(self.form_words)
                and bool(self.orientation) == bool(self.orientation_words)
                and bool(self.level) == bool(self.level_words)
                and (not self.support_name or self.support) and (not self.orientation_name or self.orientation_words)
                and (not self.recipient_name or self.recipient))


class Binding(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["inscribe", "inspect", "compare", "observe", "follow", "handover", "ordinary", "unsupported", "ambiguous"]
    shape: str = ""
    placement: str = ""
    direction_ref: str = ""
    surface_ref: str = ""
    material_ref: str = ""
    job: str = ""


def _normal(value):
    return " ".join(value.casefold().replace("’", "'").split())


def scene_words(station, people, carried=()):
    # (c204) The first reading can resolve a visible name, but cannot see capabilities or unexamined evidence.
    return {"surface": station["surface"]["name"] if station else "",
            "surface_names": station["surface"].get("aliases", []) if station else [],
            "carried": list(carried),
            "visible_ways": [d["name"] for d in station["directions"] if d["open"]] if station else [],
            "people": list(dict.fromkeys(people))}


READ = """Read the declaration as a GM before deciding what the world can do. Read only what the actor chooses
now. Extract the shortest exact text spans from their words. Omit absent fields. act is the immediate deed.
For a shape use form as a plain singular noun and quote form_words. support is the destination surface actually
marked (distinguish an original from a copy); support_name may resolve it to an exact visible name. material
quotes the means actually used. orientation describes which way a physical thing points (return is the actual way
the actor came). Supply orientation_words and, for named destinations, orientation_name using visible names.
level describes the physical position relative to a height or present water surface; quote level_words.
A hoped-for use does not establish geometry. An aligned stroke exactly at the present level has level waterline.
convey quotes an authorization to actually surrender goods now, never an offer, a question, an instruction,
or showing them. recipient and goods quote the parties/object; recipient_name may resolve a role to the exact
visible person's name. count is only the quantity actually authorized. claim quotes a present decision to collect
an earned reward for completed work, work quotes the named assignment. guide quotes a physical indication
the actor chooses to follow to somewhere else.
comparison quotes a requested comparison with earlier evidence. travel quotes an actual choice by this actor
to go. purpose is a hoped-for result. condition is a binding prerequisite, exception or prohibition. extra quotes
another materially distinct deed that must also be honored. For speech/asking another person use say/ask. Use
observe for the actor looking or measuring, do for a present physical act, other for other play. If truly
undecidable use unclear. Omit empty fields. Do not invent any words."""


def _call(system, payload, schema, tokens):
    return gateway.generate("interpret_action", system, json.dumps(payload, ensure_ascii=False),
                            schema, temperature=0, retries=0, max_tokens=tokens)


def read(words, public):
    return _call(READ, {"actor_sees": public, "declaration": words}, Deed, 750)


def ground(words, deed, station, jobs):
    rules = {}
    if station:
        rules["inscribe"] = "Spend one named carried material to leave one shape on this surface, with its chosen placement and actual direction."
        rules["inspect"] = "Inspect this surface for an existing mark, including absence and visible direction."
        rules["observe"] = "Observe only the water's present band at this surface."
        rules["compare"] = "Compare an existing aligned mark with the present water at this surface. No history between visits."
        rules["follow"] = "Walk along the currently visible directional mark to its adjacent destination."
    if jobs:
        rules["handover"] = "Settle this specific contract now: surrender its exact goods or claim its completed work for the posted reward."
    rules.update(ordinary="An ordinary action outside these rules, including talking, questions to people, travel to a named place.",
                 unsupported="A related deed whose chosen method or intended object cannot be represented.",
                 ambiguous="Two materially different readings of a relevant action remain.")
    site = ({k:v for k,v in station.items() if k not in ("mark","band")} | {"tidal": bool(station["band"])}) if station else None
    payload = {"declaration":words, "available_rules":rules, "at_site":site,
               "offered_contracts":{str(i):j.public() for i,j in enumerate(jobs)}}
    if deed is not None:
        payload["prior_reading"] = deed.model_dump(exclude_defaults=True)
    system = """Choose the rule for the actor's present action, preserving chosen method, object, terms and constraints.
Return only the relevant fields. Use exact refs for surface, material and direction, exact key for job.
shape: arrow, line or dot. placement: surface (unspecified), an exact authored placement or waterline (aligned with the present water).
A purpose alone never establishes a fact. Inspection can find nothing. Ordinary dialogue never delivers goods.
Choose unsupported when a required effect, object, binding condition or method is unavailable. For a distinct ordinary
deed use ordinary. An arrow needs an actual direction; return uses came_from. A plain level stroke has shape line."""
    return _call(system, payload, Binding, 300)


def check(deed, proposal, station, jobs, *, words=""):
    """Compare independently read commitments with the concrete consequences of this offer."""
    action = proposal.action
    if action in ("unsupported", "ambiguous"):
        return action
    if action == "ordinary":
        if station and (deed.form_words or deed.comparison or deed.level_words) and deed.mode in ("do", "observe"):
            return "unsupported"
        if jobs and (deed.convey or deed.claim):
            return "unsupported"
        return None
    if deed.condition or deed.extra or deed.mode == "unclear":
        return "ambiguous"
    if action == "handover":
        job = next((j for i,j in enumerate(jobs) if str(i) == proposal.job), None)
        if not job or deed.mode != "do":
            return "unsupported"
        pub = job.public()
        if pub.get("transfer_kind") == "claim_completed_work":
            return None if deed.claim and _mentions(deed.work, pub["title"]) else "unsupported"
        if not (deed.convey and deed.goods and deed.recipient):
            return "unsupported"
        if not _mentions(deed.goods, pub["item"]) or deed.count != pub["count"]:
            return "ambiguous"
        if not _mentions(deed.recipient_name or deed.recipient, pub["recipient"]):
            return "ambiguous"
        if sum(1 for j in jobs if all(j.public()[k] == pub[k] for k in ("recipient","item","count"))) != 1:
            return "ambiguous"
        return None
    if not station or proposal.surface_ref != station["surface"]["ref"]:
        return "unsupported"
    if deed.support and not _surface_ref(deed, station):
        return "unsupported"
    if action in ("inspect","compare","observe"):
        if deed.mode not in ("ask","observe") or deed.recipient or deed.convey or deed.travel:
            return "unsupported"
        if (action == "compare") != bool(deed.comparison):
            return "unsupported"
        return None
    if action == "follow":
        if deed.mode != "do" or not deed.travel or not deed.guide:
            return "unsupported"
        mark = station.get("mark")
        if not _named_guide(deed, station):
            return "unsupported"
        named = _directions_in(words or deed.travel, station["directions"])
        if named and (not mark or named != {mark["direction_ref"]}):
            return "ambiguous"
        return None
    if deed.mode != "do" or not proposal.material_ref or proposal.material_ref != _material_ref(deed, station):
        return "unsupported"
    if not deed.support:
        return "unsupported"
    form = _normal(deed.form)
    if not form and deed.level == "waterline":
        form = "line"
    named_shapes = {"arrow", "dot", "line"}.intersection(_name(deed.form_words).split())
    if (named_shapes and named_shapes != {form} or form != proposal.shape
            or (deed.level or "surface") != proposal.placement or not _verified_level(deed.level, deed.level_words)):
        return "unsupported"
    target = _direction_ref(deed, station)
    if bool(deed.orientation) != bool(target) or proposal.direction_ref != target:
        return "unsupported"
    return None


def complete_physical(deed, proposal, station):
    # (c204) Fill a missing identifier from independently grounded evidence; conflicting proposals remain visible to the check.
    if not station or not deed or proposal.action not in ("inscribe", "inspect", "compare", "observe", "follow"):
        return proposal
    surface = _surface_ref(deed, station)
    if not deed.support and proposal.action == "follow" and station.get("mark") and _named_guide(deed, station):
        surface = station["surface"]["ref"]
    refs = {"surface_ref": surface}
    if proposal.action == "inscribe":
        refs.update(material_ref=_material_ref(deed, station), direction_ref=_direction_ref(deed, station))
    return proposal.model_copy(update={key: value for key, value in refs.items() if value and not getattr(proposal, key)})


def _surface_ref(deed, station):
    surface = station["surface"]
    labels = [surface["name"], *surface.get("aliases", [])]
    return surface["ref"] if _named_object(deed.support, deed.support_name, labels) else ""


def _material_ref(deed, station):
    materials = station["materials"]
    named = [m for m in materials if _mentions(_name(deed.material), _name(m["name"]))]
    matches = named or [m for m in materials if _mentions(_name(deed.material), _name(m.get("medium", "")))]
    return matches[0]["ref"] if len(matches) == 1 else ""


def _direction_ref(deed, station):
    named = _directions_in(deed.orientation_words, station["directions"])
    if deed.orientation == "return":
        target = station["came_from"]
        if named and named != {target}:
            return ""
    elif deed.orientation == "named" and len(named) == 1:
        target, = named
    else:
        return ""
    if deed.orientation_name and not any(d["ref"] == target and _name(d["name"]) == _name(deed.orientation_name)
                                         for d in station["directions"]):
        return ""
    return target


def _verified_level(level, quote):
    if not level:
        return not quote
    tokens = set(_name(quote).split())
    high = bool(tokens & {"high", "higher", "upper", "top", "above"})
    low = bool(tokens & {"low", "lower", "bottom", "below"})
    water = bool(tokens & {"waterline", "water", "tide", "sea", "wet"})
    if level == "waterline":
        return water and not (high or low or "dry" in tokens)
    if level == "high_dry":
        return high and not (low or water)
    if level == "low_dry":
        return low and not (high or water)
    return level == "dry" and "dry" in tokens and not (high or low or water)


def _named_guide(deed, station):
    mark = station.get("mark")
    shape = mark["shape"] if mark else "arrow"
    return _named_object(deed.guide, "", ("mark", "chalk mark", shape, "chalk " + shape))


def _name(value):
    import re
    words = re.findall(r"[^\W_]+", _normal(value))
    if len(words) > 1 and words[0] in ("a", "an", "the", "this", "that", "these", "those"):
        words = words[1:]
    return " ".join(words)


def _named_object(quote, normalized, labels):
    # (c204) A suggested canonical name can veto an identification but cannot supply its missing source.
    names = {_name(label) for label in labels if label}
    return _name(quote) in names and (not normalized or _name(normalized) in names)


def _directions_in(quote, directions):
    phrase = " " + _name(quote) + " "
    return {d["ref"] for d in directions if " " + _name(d["name"]) + " " in phrase}


def _mentions(words, label):
    words, label = _normal(words), _normal(label)
    return bool(words and label) and (" " + label + " ") in (" " + words + " ")
