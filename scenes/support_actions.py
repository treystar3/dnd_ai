"""Bind a single physical declaration at a registered support to the actor and means that can settle it."""
from dataclasses import dataclass
from pathlib import Path
from string import Formatter

from core import yamlio
from engine import actions, actor, inventory, operation, shared_support
from llm.contracts import ActionIntent
from ui import console


RULES = yamlio.safe_load((Path(__file__).resolve().parents[1] / "data" / "rules" / "support_actions.yaml").read_text(encoding="utf-8"))


def problems(raw=None):
    rules = RULES if raw is None else raw
    expected = {
        "methods": {"observe", "reinforce"},
        "capacity": set(shared_support.CAPACITIES),
        "result": {"observed", "no_observation", "reinforced", "limited_support", "check_failed", "at_material_limit",
                   "missing_material", "material_changed", "site_changed", "out_of_reach", "wrong_actor", "unknown_method"},
        "cost": {"material", "materials", "time"},
    }
    if not isinstance(rules, dict) or rules.keys() != expected.keys():
        return ["support_actions.yaml must specify methods, capacity, result and cost"]
    errors = []
    for section, keys in expected.items():
        entries = rules[section]
        if not isinstance(entries, dict) or entries.keys() != keys:
            errors.append(f"support_actions.yaml has missing or unknown entries in {section}")
            continue
        for key, entry in entries.items():
            if section == "methods":
                if not isinstance(entry, list) or not entry or not all(isinstance(v, str) and v.strip() for v in entry):
                    errors.append(f"support_actions.yaml needs method verbs for {key}")
                continue
            values = {"name": "site", "capacity": "footing"} if section == "result" else {}
            if section == "cost":
                values = {"minutes": 2} if key == "time" else {"material": "material", "quantity": 1}
            try:
                entry.format(**values)
                if not entry.strip() or any(field not in {None, *values} for _, field, _, _ in Formatter().parse(entry)):
                    raise ValueError
            except (KeyError, IndexError, AttributeError, ValueError):
                errors.append(f"invalid support_actions.yaml text in {section}.{key}")
    return errors


@dataclass(frozen=True)
class Choice:
    actor: str
    place: str
    site: str
    name: str
    incarnation: int
    capacity: str
    mode: str
    lot_uid: str
    material_seen: tuple[str, int] | None
    recollection: tuple[int, str] | None = None


def instructions(site):
    return (f"\nThe visible {site.name} is a physical subject. For a single physical act, use target for the thing "
            "acted on; a nearby landmark is only a location. Copy the subject's words into target, any chosen "
            "material into item, and any particular part or detail sought into seek. Use look for observation. "
            "Questions, conditions and someone else's proposed work do not commit the player to that work.")


def _named(name, articles):
    return [article + name.casefold() for article in articles]


def _explicit(deed, subjects, materials):
    """These complete declarations bind the player's own present act; partial coverage grants nothing."""
    for subject in subjects:
        for verb in RULES["methods"]["observe"]:
            view = f"{verb} {subject}"
            if deed in (view, f"{view} without changing it"):
                return "observe", ""
        for verb in RULES["methods"]["reinforce"]:
            work = f"{verb} {subject}"
            for material in materials:
                for means in _named(material, ("", "my ", "the ")):
                    if deed in (f"{work} with {means}", f"{work} using {means}", f"use {means} to {work}",
                                f"using {means}, i {work}", f"using {means} i {work}"):
                        return "reinforce", material
    return "", ""


def _requested_view(deed, read, subjects):
    detail = " ".join(read.seek.casefold().split()).removeprefix("the ")
    if detail and read.kind in {"look", "search"}:
        for subject in subjects:
            for part in _named(detail, ("", "the ")):
                if any(deed == f"{verb} {part} of {subject}" for verb in RULES["methods"]["observe"]):
                    return "observe_detail"
    # (c198) An unsupported direct act can be acknowledged without claiming any work or observation.
    head, _, complement = deed.partition(" ")
    if head.isalpha() and complement in subjects:
        return "unknown"
    return ""


def prepare(ws, source, plan):
    """(c198) Check the entire declaration before the owning rule may spend the selected lot."""
    actor_id = ws.acting
    place = ws.player_of(actor_id).location
    site = shared_support.site_at(ws.store, place)
    if not site or not plan:
        return None
    subjects = [phrase for name in (site.name, *site.data["aliases"]) for phrase in _named(name, ("", "the ", "this "))]
    if len(plan) != 1:
        return [] if any(step.target.casefold().strip() in subjects or (step.kind == "other" and not step.target)
                         for step in plan) else None
    read = plan[0]
    if read.kind not in {"other", "look", "search", "use"}:
        return None
    materials = {inventory.GOODS[key].name.casefold() for key in shared_support.RULES["material_tags"]}
    deed = " ".join(source.casefold().split()).rstrip(".!").removeprefix("i ")
    mode, material = _explicit(deed, subjects, materials)
    nominated = read.target.casefold().strip()
    if not mode:
        if not nominated and read.kind in {"other", "look", "search"}:
            if read.kind != "other" and not read.seek and not read.item:
                verbs = actions.BY_KIND[read.kind].words + actions.BY_KIND[read.kind].verbs
                if any(deed == verb + scope for verb in verbs for scope in ("", " around", " about", " around here")):
                    return None
            return []
        if nominated not in subjects:
            return None
        mode = _requested_view(deed, read, subjects)
        if not mode:
            return []
    lot_uid = ""
    material_seen = None
    if mode == "reinforce":
        if ((nominated and nominated not in subjects) or read.kind in {"look", "search"}
                or (read.item and read.item.casefold().strip() not in _named(material, ("", "the ", "my ")))):
            return []
        matches = [row for row in shared_support.work_means(ws, actor_id) if row["name"].casefold() == material]
        if len(matches) > 1:
            return []
        if matches:
            lot_uid = matches[0]["uid"]
            material_seen = (matches[0]["good"], matches[0]["quantity"])
    return bind(actor_id, place, site, source, mode, lot_uid, material_seen)


def bind(actor_id, place, site, source, mode, lot_uid="", material_seen=None, recollection=None):
    step = ActionIntent(kind="look" if mode in {"observe", "observe_detail"} else "other", summary=source)
    step._support_choice = Choice(actor_id, place, site.ref, site.name, site.data["incarnation"],
                                  site.data["capacity"], mode, lot_uid, material_seen, recollection)
    step._source_clause = source
    return [step]


def execute(ws, intent):
    choice = intent._support_choice
    if choice.actor != ws.acting or ws.player_of(ws.acting).location != choice.place:
        ws.refuse_for(ws.acting, RULES["result"]["out_of_reach"], private=True)
        return
    result = shared_support.apply_work(ws, ws.acting, choice.site, choice.mode, choice.lot_uid,
                                       incarnation=choice.incarnation, capacity_seen=choice.capacity,
                                       material_seen=choice.material_seen)
    if result.reason == "recalled" and choice.recollection:
        turn, earlier = choice.recollection
        console.note(f"Turn {turn}: {earlier}")
        return
    wording = {"withhold": "unknown_method", "unsupported": "unknown_method", "unavailable": "unknown_method",
               "inquiry": "no_observation"}.get(result.reason, result.reason)
    text = RULES["result"][wording].format(name=choice.name, capacity=RULES["capacity"].get(result.capacity_after, ""))
    if result.status in {"unresolved", "refused"}:
        ws.refuse_for(ws.acting, text, private=True)
        return
    actor.turn_of(ws).add("ran", intent.kind)
    if result.quantity_spent:
        label = "material" if result.quantity_spent == 1 else "materials"
        text += " " + RULES["cost"][label].format(quantity=result.quantity_spent, material=result.material_name)
    if result.minutes:
        text += " " + RULES["cost"]["time"].format(minutes=result.minutes)
    op = operation.current()
    if op and op.actor == ws.acting:
        op.support_note = console.as_shown("note", text)
    console.note(text)
