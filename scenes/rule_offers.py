"""Complete actor-local rule offers, shared by the language selector and the player's ordinary controls."""
import json
from collections import Counter
from dataclasses import dataclass

from engine import deed_marks, money
from scenes import quest_handover


@dataclass(frozen=True)
class Card:
    action: str
    label: str
    offer: deed_marks.Offer | quest_handover.Choice
    facets: tuple[str, ...]
    requires_selection: bool
    _terms: str

    def terms(self):
        # (c205) Both the selector and the player choose immutable terms; callers receive a fresh JSON value.
        return json.loads(self._terms)


def _card(action, label, native, facets, terms, *, requires_selection):
    label = " ".join(label.split())
    identity = {**terms, "action": action, "label": label}
    return Card(action, label, native, tuple(" ".join(f.split()) for f in facets), requires_selection,
                json.dumps(identity, sort_keys=True, ensure_ascii=False))


def _physical_card(here, action, label, native, facets, direction_ref="", *, requires_selection):
    target = here.destinations.get(direction_ref)
    terms = {"actor": here.actor, "place": here.place, "surface": native.surface_ref,
             "surface_incarnation": here.incarnation, "material": native.material_ref,
             "material_incarnation": native.versions[2], "shape": native.shape, "placement": native.placement,
             "band": native.versions[3], "mark": here.facts["mark"], "destination": direction_ref,
             "destination_incarnation": target.data.get("incarnation") if target is not None else None}
    if action in ("follow", "route_status"):
        terms["route_open"] = action == "follow"
    return _card(action, label, native, facets, terms, requires_selection=requires_selection)


def _mark_options(here):
    facts = here.facts
    surface = facts["surface"]["name"]
    surface_ref = facts["surface"]["ref"]
    inspect = here.prepare("inspect", surface_ref=surface_ref)
    yield _physical_card(here, "inspect", f"Examine {surface} for a mark and its visible details.",
                         inspect, ("Examine", surface), requires_selection=False)
    if facts["band"]:
        observe = here.prepare("observe", surface_ref=surface_ref)
        yield _physical_card(here, "observe", f"Observe the current water level at {surface}.", observe,
                             ("Observe the water", surface), requires_selection=False)
        compare = here.prepare("compare", surface_ref=surface_ref)
        yield _physical_card(here, "compare", f"Compare the current water level with any waterline mark on {surface}.",
                             compare, ("Compare water levels", surface), requires_selection=False)
    mark = facts["mark"]
    directions = {d["ref"]: d for d in facts["directions"]}
    if mark:
        direction = directions.get(mark["direction_ref"])
        if mark["shape"] == "arrow" and direction:
            if direction["open"]:
                yield _physical_card(here, "follow", f"Follow the arrow on {surface} to {direction['name']}.", inspect,
                                     ("Follow the mark", direction["name"]), direction["ref"], requires_selection=True)
            else:
                read = here.prepare("route_status", surface_ref=surface_ref, direction_ref=direction["ref"])
                yield _physical_card(here, "route_status", f"Check the blocked way the arrow points to, toward "
                                     f"{direction['name']}, from here.", read, ("Check the marked route", direction["name"]),
                                     direction["ref"], requires_selection=False)
        return
    names = Counter(m["name"] for m in facts["materials"])
    for material in facts["materials"]:
        medium = material["name"]
        detail = here.materials[material["ref"]].data.get("what")
        if names[medium] > 1 and detail:
            medium = f"{medium} ({detail.rstrip('.')})"
        for position in dict.fromkeys(facts["placements"]):
            if position not in deed_marks.PLACEMENTS:
                continue
            placement = deed_marks.PLACEMENTS[position]
            for shape in deed_marks.SHAPES:
                for ref in (directions if shape == "arrow" else ("",)):
                    native = here.prepare("inscribe", surface_ref=surface_ref, material_ref=material["ref"],
                                          shape=shape, placement=position, direction_ref=ref)
                    if native is None:
                        continue
                    article = "an" if shape == "arrow" else "a"
                    label = f"Use up {medium} to draw {article} {shape} on {surface}"
                    facets = ("Inscribe", shape, placement, medium)
                    if position != "surface":
                        label += f", {placement}"
                    if ref:
                        destination = directions[ref]["name"]
                        label += f", pointing toward {destination}"
                        facets += (destination,)
                        if ref == facts["came_from"]:
                            label += " (the way you came in)"
                    if position == "waterline":
                        label += ", recording the current water level"
                    yield _physical_card(here, "inscribe", label + ".", native, facets, ref, requires_selection=True)


def _contract(choice):
    deed = (f"Hand over {choice.count} {choice.item} to {choice.recipient_label}" if choice.uid
            else f"Claim payment from {choice.recipient_label}")
    label = f"{deed} to complete '{choice.title}' for {money.words(choice.coins)} and {choice.xp} XP."
    return _card("quest_offer", label, choice, ("Settle a contract", choice.recipient_label, choice.title),
                 choice.terms(), requires_selection=True)


def options(ws):
    if ws.combat:
        return []
    # (c205) Only this seat's surface, carried media, visible exits and ready local contracts enter the catalog.
    with ws.store.transaction():
        here = deed_marks.station(ws, ws.acting)
        cards = list(_mark_options(here)) if here else []
        cards.extend(_contract(job) for job in quest_handover.choices(ws, ws.acting))
    return cards

