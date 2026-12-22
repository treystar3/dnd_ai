"""The owning rules prepare the voluntary change before the turn is allowed to spend anything."""
from dataclasses import dataclass

import config
from engine import deed_marks, items, operation, passage_facts
from llm import deed_reading
from llm.contracts import ActionIntent
from llm.gateway import LLMError
from scenes import quest_handover


@dataclass(frozen=True)
class Decision:
    actor: str
    status: str
    offer: object = None
    question: str = ""


def _step(ws, words, status, offer=None, question=""):
    intent = ActionIntent(kind="look")
    intent._deed_first = Decision(ws.acting, status, offer, question)
    intent._source_clause = words
    return intent


def displaced_question(pending, text):
    data = (pending or {}).get("data") or {}
    return bool(data.get("deed_first") or (config.PREPARED_OFFER_TRIAL and data.get("prepared_offers")) or
                (data.get("quest_handover") and not quest_handover.is_answer(text)))


def prepare(ws, text, *, reader=None, grounder=None, direct=False):
    if ws.combat:
        return None
    pending = ws.store.load_question(ws.acting)
    prior = (pending or {}).get("data", {}).get("deed_first")
    if pending and not displaced_question(pending, text):
        return None
    if quest_handover.selection(text):
        return _step(ws, text, "unavailable")
    if config.PREPARED_OFFER_TRIAL:
        return _prepared_choice(ws, text, pending)
    station = deed_marks.view(ws, ws.acting)
    jobs = quest_handover.choices(ws, ws.acting)
    if not station and not jobs:
        return None
    public = _public_scene(ws, station)
    if prior:
        public["previous_question"] = pending["question"]
    try:
        deed = None if direct else (reader or deed_reading.read)(text, public)
        if deed is not None and jobs and not station and deed.mode in ("say", "ask"):
            # (c204) The ordinary interpreter can handle speech; the payer independently gates every settlement.
            return None
        if deed is not None and not deed.anchored(text):
            return _step(ws, text, "unread")
        proposal = (grounder or deed_reading.ground)(text, deed, station, jobs)
    except LLMError:
        return _step(ws, text, "unread")
    proposal = deed_reading.complete_physical(deed, proposal, station)
    status = deed_reading.check(deed, proposal, station, jobs, words=text) if deed is not None else None
    if status or proposal.action in ("unsupported", "ambiguous"):
        status = status or proposal.action
        question = ""
        if status == "ambiguous":
            if proposal.action == "handover":
                question = "Which contract do you want to settle, with which goods or completed work?"
            elif deed and deed.condition:
                question = "What change would you authorize here if that condition cannot be established?"
            else:
                question = "What do you want to do now, and to which person or object?"
        return _step(ws, text, status, question=question)
    if proposal.action == "ordinary":
        return None
    if proposal.action == "handover":
        choice = next((j for i,j in enumerate(jobs) if str(i) == proposal.job), None)
        if choice:
            return _step(ws, text, "quest_offer", choice)
        return _step(ws, text, "unavailable")
    if not station or proposal.surface_ref != station["surface"]["ref"]:
        return _step(ws, text, "unavailable")
    action = proposal.action
    offer = deed_marks.prepare(ws, ws.acting, "inspect" if action == "follow" else action,
                               surface_ref=proposal.surface_ref, material_ref=proposal.material_ref,
                               shape=proposal.shape, placement=proposal.placement, direction_ref=proposal.direction_ref)
    if offer is None:
        return _step(ws, text, "unavailable")
    return _step(ws, text, action, offer)


def _public_scene(ws, station):
    pack = ws.player_of(ws.acting).character.inventory
    public = deed_reading.scene_words(station, [person.label(ws.acting) for person in ws.present if not person.gone],
                                      [items.display_name(good) for good in pack] + [obj.name for obj in ws.carried_things()])
    public["location"] = ws.place.name
    # (c204) Only pages previously delivered to this seat can resolve a player's reference.
    public["recent_page"] = ws.store.load_story()[0][-1:]
    return public


def _offer_scene(ws):
    station = deed_marks.view(ws, ws.acting)
    public = _public_scene(ws, station)
    if station and station["came_from"]:
        public["arrived_from"] = next((way["name"] for way in station["directions"]
                                       if way["ref"] == station["came_from"]), "")
    return public


def _prepared_choice(ws, text, pending):
    from llm import offer_selection, offer_verification
    from scenes import offer_controls, rule_offers

    control = offer_controls.prepare(ws, text, pending)
    if control is not None:
        return control
    cards = rule_offers.options(ws)
    if not cards:
        return None
    public = _offer_scene(ws)
    try:
        pick = offer_selection.choose(text, public, cards)
    except LLMError:
        return _step(ws, text, "offer_unread")

    def reread(feedback):
        return offer_selection.choose(text, _offer_scene(ws), rule_offers.options(ws), review=feedback)

    pick = offer_verification.review_pick(text, public, pick, reread)
    if pick.outcome == "ordinary":
        return None
    if pick.outcome == "clarify":
        return _step(ws, text, "present_offers", pick.alternatives)
    if pick.outcome == "browse":
        return _step(ws, text, "browse_offers", 0)
    if pick.outcome != "matched":
        return _step(ws, text, "offer_unsupported")
    card = pick.card
    if card.requires_selection and card.action != "quest_offer":
        step = _step(ws, text, "present_offers", (card,))
    else:
        step = _step(ws, text, card.action, card.offer)
    step._prepared_label = card.label
    return step


def _access_words(access):
    path = f"The way to {access['name']} is open." if access["open"] else access["reason"]
    return path + (f" The water is {access['band']} now." if access.get("band") else "")


def _finding(result, surface):
    status = result["status"]
    if status in ("route_open", "route_closed"):
        return f"You remain by {surface}. " + _access_words(result["access"])
    if status == "observed":
        return f"The water at {surface} is {result['current_band']}."
    measured = f" The water is {result['current_band']} now." if result.get("current_band") else ""
    if status == "no_mark":
        return f"You find no mark on {surface}." + measured
    mark = result.get("mark")
    if not mark:
        return ""
    direction = result.get("direction")
    mark_name = " ".join(v for v in (mark.get("medium"), mark["shape"]) if v)
    article = "an" if mark_name[0].lower() in "aeiou" else "a"
    description = f"{article} {mark_name} {deed_marks.PLACEMENTS[mark['placement']]}"
    if direction:
        description += f" pointing toward {direction['name']}"
    finding = (f"You use up the chalk and leave {description}." if status == "marked"
               else f"You see {description}.")
    if mark["band"]:
        finding += f" The mark records {mark['band']} water."
    if status == "no_reference":
        finding += " Its position gives you no earlier water level to compare."
    return finding + measured


def visible_mark(ws, *, arriving=False):
    site = deed_marks.view(ws, ws.acting, arriving=arriving)
    if not site or not site["mark"]:
        return ""
    direction = next((d for d in site["directions"] if d["ref"] == site["mark"]["direction_ref"]), None)
    return _finding({"status":"inspected", "mark":site["mark"], "direction":direction}, site["surface"]["name"])


def _publish(ws, event, text, step, access=None):
    event.observation["deed_evidence"] = True
    if "visible_to" in (access or {}):
        event.observation["visible_to"] = access["visible_to"]       # (f1003) a secret in the way's reason
    if label := getattr(step, "_selected_offer", ""):
        event.observation["selected_offer"] = label
        text = getattr(step, "_offer_declaration", "") or label
    ws.narrate(event, text)


def arrival(ws, origin_ref, destination, text):
    seen = visible_mark(ws, arriving=True)
    following = getattr(getattr(ws, "step", None), "_deed_first", None)
    source = ws.store.load_entity(origin_ref) if origin_ref else None
    if not seen and not (source and source.data.get("deed_mark")):
        return False
    reached = f"You arrive at {destination.name}."
    guided = following and following.status == "follow" and source and source.ref == following.offer.surface_ref
    if guided:
        medium = (source.data.get("deed_mark") or {}).get("medium", "")
        guide = f"{medium} arrow" if medium else "arrow"
        reached = f"You follow the {guide} from {source.name} to {destination.name}."
    access = deed_marks.route_access(ws, ws.acting, destination) if config.PREPARED_OFFER_TRIAL else None
    appearance = _access_words(access) if access else destination.data.get("what", "")
    page = passage_facts.observation(destination.name, appearance, " ".join(x for x in (reached, seen) if x))
    op = operation.current()
    if op:
        op.result_facts["deed_arrival"] = {"from":origin_ref, "to":destination.ref, "visible_mark":seen}
        if access:
            op.result_facts["deed_arrival"]["access"] = access
    _publish(ws, page, text, ws.step if guided else None, access)
    return True


def execute(ws, step, text):
    decision = step._deed_first
    op = operation.current()
    if not op or op.actor != ws.acting or decision.actor != ws.acting or step._source_clause != text:
        ws.refuse("The action could not be verified.")
        return
    if config.PREPARED_OFFER_TRIAL:
        from scenes import offer_controls
        if label := getattr(step, "_prepared_label", ""):
            op.result_facts["proposed_offer"] = label
        if offer_controls.execute(ws, step, text):
            return
    if decision.question:
        op.undone = "clarification"
        ws.ask_next("clarify", decision.question, data={"deed_first": True})
        return
    if decision.status == "quest_offer":
        op.undone = "clarification"
        quest_handover.preview(ws, decision.offer)
        return
    if not decision.offer:
        ws.refuse({"offer_unsupported":"That method cannot be carried out here as described. Type Options to see what is possible here.",
                   "offer_unread":"The intended action is unclear. Type Options to see what is possible here.",
                   "unsupported":"That method cannot be carried out here as described.",
                   "unavailable":"The materials, terms or location needed for that action are unavailable.",
                   "unread":"The intended action is unclear."}.get(decision.status, "The action could not be verified."))
        return
    result = deed_marks.execute(ws, decision.offer, keep_medium=config.PREPARED_OFFER_TRIAL)
    op.result_facts["deed_surface"] = result
    op.deed_effect = result["status"]
    if result["status"] in ("unavailable", "stale"):
        ws.refuse("The circumstances of that action have changed.")
        return
    if decision.status == "follow" and result.get("direction"):
        ws.part_by_id(result["direction"]["ref"], text)
        return
    surface = deed_marks.view(ws, ws.acting)["surface"]["name"]
    finding = _finding(result, surface)
    if decision.status == "follow" and result.get("mark"):
        finding += " You cannot identify a way to follow from it."
    event = passage_facts.observation(surface, surface, finding)
    _publish(ws, event, text, step, result.get("access"))
