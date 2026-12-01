"""Bind a read mechanism to an owned support operation and check the proposed consequences (c199)."""
import re

from engine import actions, budget, clock, shared_support
from llm import support_axis as reader
from scenes import support_actions, support_inference


def _ordinary_command(source, reading):
    if reading.actor != "self" or reading.commitment != "act_now" or reading.guard or reading.means != "none":
        return None
    tokens = [words.strip().casefold() for _, words in reader.spans(source)]
    while tokens and tokens[-1] in {"", ".", "!"}:
        tokens.pop()
    if not tokens:
        return None
    head = 1 if tokens[0] == "i" else 0
    if head < len(tokens) and tokens[head] == "please":
        head += 1
    # (c199) Cite the subject of an explicit declaration or the acting verb of a bare command.
    actor = 0 if tokens[0] == "i" else head
    if head not in reading.method or actor not in reading.authority:
        return None
    return tokens[head:]


def ordinary_owner(ws, site, step, command):
    action = actions.BY_KIND.get(step.kind)
    if not action or step.kind == "other":
        return False
    forms = (step.kind.replace("_", " "), *action.verbs, *action.words)
    width = max((len(form.split()) for form in forms if command[:len(form.split())] == form.split()), default=0)
    if not width:
        return False
    argument = " ".join(command[width:])
    sites = "|".join(re.escape(label.casefold()) for label in (site.name, *site.data["aliases"]))
    local = re.fullmatch(rf"(.+) (?:at|near|beside|by|alongside|next to) (?:the |this )?(?:{sites})", argument)
    if local:
        argument = local[1]
    if step.kind == "wait":
        span = argument.removeprefix("for ")
        amount = clock._length(span, clock.time_words()["reading"], clock.time_words())
        return (bool(amount and amount[0] == span) and step.wait_minutes > 0 and not step.wait_until
                and clock.sourced_wait(span, span, ws.minutes) == step.wait_minutes)
    if step.kind in {"use", "equip", "drop"}:
        if not step.item or step.target or step.seek or step.destination or step.count > 1:
            return False
        wanted = step.item.casefold().replace("_", " ")
        lots = [lot for lot in ws.player_of(ws.acting).character.inventory if lot.quantity > 0 and
                wanted in {lot.name.casefold(), (lot.good or "").replace("_", " ").casefold()}]
        if len(lots) != 1:
            return False
        noun = re.escape(lots[0].name.casefold())
        return bool(re.fullmatch(rf"(?:an? |the |my |one )?{noun}(?: (?:from|out of) my (?:pack|bag|inventory))?",
                                 argument))
    if step.kind == "move":
        place = ws.world.places.get(step.destination)
        return bool(place and not step.target and argument.removeprefix("to ") == place.name.casefold())
    if step.kind in {"look", "search"} and local:
        subject = (step.target or step.seek).casefold()
        if subject and subject.split()[0] not in {"it", "its", "this", "that", "them", "their"}:
            return (not support_inference._mentions_site(subject, site)
                    and bool(re.fullmatch(r"(?:for |at )?(?:a |an |the |my )?" + re.escape(subject), argument)))
    if step.target or step.seek or step.item or step.destination:
        return False
    if step.kind == "look":
        return argument in {"around", "about", "around here", "about here"}
    # (c199) An unpriced deed without object slots can take an ordinary manner but never a second clause.
    return (not action.takes and not action.targeted and not action.fills
            and (not argument or bool(re.fullmatch(r"[a-z]+ly", argument))))


def _work_projection(site, lot, recipe, mechanism):
    units = recipe["units"]
    minutes = shared_support.RULES["work_minutes"]
    capacity = support_actions.RULES["capacity"]
    method = ("Install the chosen material as a rigid load-bearing brace" if mechanism == "rigid_load_path" else
              "Leave the chosen material in tension securing the load-bearing parts together")
    return dict(actor="your character", site=site.name, material=lot["name"], quantity=units,
                available=lot["quantity"], minutes=minutes, effects=[
                    f"{method} on {site.name}. The character, cargo and carrier stay in place.",
                    f"Full success can raise the site's carrying capacity to this limit: {capacity[recipe['success']]}",
                    f"Partial success can raise it only to this limit: {capacity[recipe['partial']]}",
                    f"An improvement consumes exactly {units} inventory unit(s) of {lot['name']}. "
                    "If the roll cannot improve the present capacity, no material is consumed.",
                ], risk=f"A work attempt takes {minutes} minutes and may fail without improvement. "
                        "If this material already cannot improve the site, no work time or material is spent.")


def _observation_projection(site, recalling):
    return dict(actor="your character", site=site.name, material="", quantity=0,
                minutes=0 if recalling else shared_support.RULES["inspect_minutes"], effects=[
                    ("Recall only this character's earlier delivered assessment of this site's ability to bear a load. "
                     "There is no fresh examination or evidence of intervening changes." if recalling else
                     "Examine the site in place to learn only its present load category for a traveler or "
                     "laden carrier. No measuring device, material, alteration or actual crossing is involved.")
                ], risk="No material or movement. No other property of the site or cargo is determined.")


def prepare(ws, source, site, means, view, trace):
    who = ws.acting
    place = ws.player_of(who).location

    def finish(mode, reason, *, lot=None, memory=None, ordinary=False):
        trace.update(decision=mode, reason=reason)
        selected = support_actions.bind(who, place, site, source, mode, lot["uid"] if lot else "",
                                        (lot["good"], lot["quantity"]) if lot else None, memory)
        return support_inference.Decision(selected, trace, check_legacy_target=ordinary)

    reading = reader.read(source, view)
    if reading is None:
        return finish("unavailable", "unavailable_axes", ordinary=True)
    trace["axes"] = {key: getattr(reading, key) for key in
                     ("mechanism", "actor", "commitment", "means", "consequence", "required_load",
                      "authority", "method", "guard")}
    if reading.mechanism == "none" and reading.commitment == "act_now":
        command = _ordinary_command(source, reading)
        if command:
            trace["ordinary_command"] = command
        return finish("unsupported", "independent_command" if command else "uncertified_independent_actor_or_method",
                      ordinary=bool(command))
    lot, memory = None, None
    separate_action = reading.mechanism in {"other", "none"}
    if reading.commitment == "ask":
        if reading.mechanism not in {"load_probe", "none"} or reading.means != "none" or reading.guard:
            return finish("unsupported", "question_without_known_capacity_subject", ordinary=separate_action)
        memory = support_inference._last_observation(ws, who, site.ref)
        if not memory:
            return finish("inquiry", "no_delivered_observation", ordinary=separate_action)
        mode = "recall"
        proposal = _observation_projection(site, recalling=True)
    else:
        if reading.commitment != "act_now" or reading.actor != "self" or not reading.authority:
            return finish("withhold", "no_present_personal_action", ordinary=separate_action)
        if reading.guard:
            return finish("withhold", "unresolved_source_guard")
        if not reading.method or not reading.consequence.strip():
            return finish("unsupported", "insufficient_method_or_purpose", ordinary=separate_action)
        mode = "observe" if reading.mechanism == "load_probe" else "reinforce"
        if mode == "observe":
            if reading.means != "none":
                return finish("unsupported", "inspection_requires_other_means")
            proposal = _observation_projection(site, recalling=False)
        else:
            binding = {"rigid_load_path": ("planks", "sawn_planks", "brace"),
                       "tension_binding": ("rope", "rope", "binding")}.get(reading.mechanism)
            if not binding or reading.means != binding[0]:
                return finish("unsupported", "unrepresented_mechanism_or_means", ordinary=separate_action)
            lots = [row for row in means if row["good"] == binding[1] and row["tag"] == binding[2]]
            if len(lots) != 1:
                return finish("unsupported", "ambiguous_or_absent_owned_lot")
            lot = lots[0]
            recipe = shared_support.RULES["recipes"][lot["tag"]]
            if (reading.required_load != "unspecified" and shared_support.CAPACITIES.index(reading.required_load)
                    > shared_support.CAPACITIES.index(recipe["success"])):
                return finish("unsupported", "requested_load_exceeds_material_limit")
            if lot["quantity"] < recipe["units"]:
                return finish("unsupported", "insufficient_owned_quantity")
            proposal = _work_projection(site, lot, recipe, reading.mechanism)
    trace["projections"] = [dict(proposal, mode=mode)]
    if lot:
        trace["projections"][0].update(units=recipe["units"], attainable=recipe["success"],
                                       partial=recipe["partial"], failure_units=0)
    if not budget.room_for_passage():
        return finish("unavailable", "insufficient_turn_budget")
    approved = reader.authorize(source, view, proposal)
    trace["source_check"] = approved
    if approved is not True:
        return finish("unavailable" if approved is None else "withhold", "unavailable_check" if approved is None
                      else "projection_not_authorized")
    return finish(mode, "source_authorized_projection", lot=lot, memory=memory)
