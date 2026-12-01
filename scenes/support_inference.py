"""Ground novel declarations in the same physical rules in the direct and comparison trials."""
from dataclasses import asdict, dataclass, field
import re

from engine import budget, shared_support
from llm import support_reader
from llm.contracts import ActionIntent
from scenes import investigation, shared_road, support_actions, support_terms


@dataclass(frozen=True)
class Projection:
    mode: str
    reason: str
    lot: str = ""
    good: str = ""
    quantity: int = 0
    units: int = 0
    minutes: int = 0
    outcome: str = ""

    def commitment(self):
        if self.mode not in {"reinforce", "observe"}:
            return ("no_physical_change",)
        return self.mode, self.lot, self.units, self.minutes, self.outcome


@dataclass
class Decision:
    plan: list
    trace: dict
    choices: list = field(default_factory=list)
    check_legacy_target: bool = False


def _project(source, declaration, proposal, site, means):
    clauses = declaration.clauses
    if set(proposal.evidence) != set(range(len(clauses))):
        return Projection("withhold", "unaccounted_clause")
    if proposal.mode in {"unsupported", "withhold", "unrelated"}:
        return Projection(proposal.mode, proposal.mode)
    if proposal.site != site.name:
        return Projection("withhold", "unbound_site")
    primary = [c for c in clauses if c.stance not in {"purpose", "condition", "prohibit"}]
    if len(primary) != 1 or primary[0].stance not in {"attempt", "inquiry"}:
        return Projection("withhold", "dependent_or_unowned")
    deed = primary[0]
    if deed.site != site.name or not deed.target or deed.target != proposal.target:
        return Projection("withhold", "different_subject")
    if any(manner == "speech" for manner, _ in investigation.speech_segments(source)):
        return Projection("withhold", "quoted_act")
    if deed.stance == "inquiry":
        if proposal.mode == "observe" and proposal.goal == "current_capacity" and len(clauses) == 1 and not deed.means:
            return Projection("inquiry", "request_for_known_capacity")
        return Projection("withhold", "no_permission_to_inspect")
    if not support_reader.owns_attempt(deed):
        return Projection("withhold", "different_or_unbound_actor")
    if not deed.method or proposal.goal == "other":
        return Projection("unsupported", "unrepresented_purpose_or_method")
    if proposal.mode == "observe":
        if deed.means or proposal.means or not support_terms.permits(source, declaration, proposal, mode="observe"):
            return Projection("unsupported", "unrepresented_inspection_method")
        if proposal.mechanism != "test_capacity" or proposal.goal not in {"current_capacity", "unspecified"}:
            return Projection("unsupported", "different_observation")
        return Projection("observe", "licensed_observation", minutes=shared_support.RULES["inspect_minutes"])
    if proposal.mode != "reinforce" or proposal.goal == "current_capacity" or "?" in source:
        return Projection("withhold", "no_permission_for_work")
    if not deed.means or deed.means != proposal.means or not deed.good or deed.good != proposal.good:
        return Projection("unsupported", "unbound_means")
    materials = [row for row in means if row["good"] == deed.good]
    if len(materials) != 1:
        return Projection("withhold" if materials else "unsupported", "ambiguous_lot" if materials else "missing_means")
    row = materials[0]
    recipe = shared_support.RULES["recipes"][row["tag"]]
    if not support_terms.permits(source, declaration, proposal, mode="reinforce", good=row["good"],
                                quantity=row["quantity"], units=recipe["units"]):
        return Projection("withhold", "unsettled_terms")
    mechanism_tag = {"structural_brace": "brace", "tension_binding": "binding"}.get(proposal.mechanism)
    if mechanism_tag != row["tag"]:
        return Projection("unsupported", "different_mechanism")
    if proposal.goal in shared_support.CAPACITIES and (
            shared_support.CAPACITIES.index(recipe["success"]) < shared_support.CAPACITIES.index(proposal.goal)):
        return Projection("unsupported", "intended_load_out_of_reach")
    if row["quantity"] < recipe["units"]:
        return Projection("unsupported", "insufficient_means")
    return Projection("reinforce", "licensed_work", row["uid"], row["good"], row["quantity"],
                      recipe["units"], shared_support.RULES["work_minutes"], recipe["success"])


def _mentions_site(text, site):
    return any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.IGNORECASE)
               for name in (site.name, *site.data["aliases"]))


def _last_observation(ws, who, site_ref):
    from engine import interpreter_context
    record = ws.store.load_operations()
    pending = ws.store.unshown()
    delivered = {op: text for turn in interpreter_context.previous(record, who)
                 for op, kind, text in turn.get("page", ()) if kind == "support_result" and op not in pending}
    for op in reversed(record["ops"]):
        if op["actor"] != who or op["id"] not in delivered:
            continue
        if any(row.get("subject") == site_ref and row.get("capacity_after") for row in op.get("shared_support", [])):
            return op["steps"], delivered[op["id"]]
    return None


def prepare(ws, source, arm):
    if not shared_road.active(ws):
        return None
    who = ws.acting
    place = ws.player_of(who).location
    site = shared_support.site_at(ws.store, place)
    if not site:
        return None
    trace = {"arm": arm, "clauses": [], "proposals": [], "projections": []}

    def finish(mode, reason, projection=None):
        trace["decision"], trace["reason"] = mode, reason
        if mode == "unrelated":
            return None
        memory = _last_observation(ws, who, site.ref) if mode == "inquiry" else None
        bound_mode = "recall" if memory else mode
        material = (projection.good, projection.quantity) if projection and projection.lot else None
        plan = support_actions.bind(who, place, site, source, bound_mode, projection.lot if material else "", material, memory)
        return Decision(plan, trace)

    def other_owner(mode, reason, licensed=""):
        decision = finish(mode, reason)
        decision.trace["independent_deed"] = licensed
        decision.check_legacy_target = True
        return decision

    # (c199) An explicit supported declaration needs neither semantic call in either arm.
    exact = support_actions.prepare(ws, source, [ActionIntent(kind="other")])
    if exact and exact[0]._support_choice.mode in {"observe", "reinforce"}:
        trace.update(decision=exact[0]._support_choice.mode, reason="complete_direct_declaration")
        return Decision(exact, trace)
    means = shared_support.work_means(ws, who)
    # (c199) The first reading sees the pack, including items the physical rule cannot use.
    materials = {(lot.good or lot.name, lot.name) for lot in ws.player_of(who).character.inventory if lot.quantity > 0}
    turns = ws.store.recent_inputs(who, ws.input_count[0] if ws.input_count else None)
    history = [line for turn in turns for line in [turn["submitted"], *(entry["text"] for entry in turn["shown"])]]
    view = dict(name=site.name, aliases=site.data["aliases"], history=history,
                materials=[dict(name=name, good=good) for good, name in sorted(materials)])
    if arm == "grounded":
        from scenes import support_axis
        return support_axis.prepare(ws, source, site, means, view, trace)
    declaration = support_reader.read(source, view)
    if declaration is None:
        return other_owner("unavailable", "unavailable_read")
    trace["clauses"] = [c.model_dump() for c in declaration.clauses]
    independent = [c for c in declaration.clauses if c.stance != "report"]
    licensed = (independent[0].words if len(independent) == 1 and support_reader.owns_attempt(independent[0])
                and not any(c.limitations for c in declaration.clauses) else "")
    if not any(c.site == site.name for c in declaration.clauses):
        return other_owner("unsupported", "no_bound_physical_owner", licensed)
    if all(c.stance in {"report", "prohibit", "condition", "purpose"} for c in declaration.clauses):
        return finish("withhold", "no_present_deed")
    if not budget.room_for_passage():
        return finish("unavailable", "insufficient_turn_budget")
    proposals = support_reader.options(source, view, declaration, compare=arm == "compare")
    if not proposals:
        return finish("unavailable", "unavailable_proposals")
    trace["proposals"] = [p.model_dump() for p in proposals]
    projections = [_project(source, declaration, p, site, means) for p in proposals]
    trace["projections"] = [dict(mode=p.mode, reason=p.reason, units=p.units, minutes=p.minutes,
                                 attainable=p.outcome) for p in projections]
    primary = projections[0]
    unique = {p.commitment(): p for p in reversed(projections)}
    if len(unique) > 1:
        choices = []
        for p in projections:
            if p.commitment() not in unique:
                continue
            del unique[p.commitment()]
            if p.mode not in {"observe", "reinforce"}:
                choices.append({"label": "Cancel", "choice": None})
                continue
            row = next((m for m in means if m["uid"] == p.lot), None)
            verb = support_actions.RULES["methods"][p.mode][0]
            costs = ([f'{row["name"]} ×{p.units}'] if row else []) + [f"{p.minutes} min"]
            label = f"{verb.capitalize()} {site.name} ({', '.join(costs)})"
            selected = finish(p.mode, p.reason, p).plan[0]._support_choice
            choices.append({"label": label, "choice": asdict(selected)})
        trace.update(decision="clarify", reason="materially_different_readings")
        return Decision([], trace, choices)
    if primary.mode == "unrelated":
        if any(c.stance == "attempt" and not c.site for c in declaration.clauses) and not any(
                c.stance == "attempt" and c.site for c in declaration.clauses):
            return other_owner("withhold", "independent_other_subject", licensed)
        return finish("withhold", "subject_disagreement")
    return finish(primary.mode, primary.reason, primary)


def clearly_elsewhere(ws, text, plan, trace):
    from engine import actions, clock
    site = shared_support.site_at(ws.store, ws.player_of(ws.acting).location)
    if not site or len(plan) != 1:
        return False
    step = plan[0]
    if step.kind == "other":
        return False
    if "ordinary_command" in trace:
        from scenes import support_axis
        return support_axis.ordinary_owner(ws, site, step, trace["ordinary_command"])
    if step.kind not in {"wait", "drop", "look", "search", "move", "use", "equip"}:
        return False
    names = "|".join(map(re.escape, (site.name, *site.data["aliases"])))
    action = actions.BY_KIND[step.kind]
    verbs = "|".join(map(re.escape, (*action.verbs, *action.words)))
    # (c199) On reader failure only a complete independent command may treat the site as its location.
    location = rf" (?:at|near|beside|by|alongside|next to) (?:the |this )?(?:{names})"
    if step.kind not in {"look", "search"}:
        location = rf"(?:{location})?"
    deed = trace.get("independent_deed") or text
    match = re.fullmatch(rf"(?:I )?(?:{verbs}) (.+?){location}[.!]?", deed.strip(), re.I)
    if not match:
        return False
    argument = match[1].casefold()
    if step.kind == "wait":
        return bool(re.fullmatch(r"\w+ \w+", argument) and step.wait_minutes > 0
                    and clock.sourced_wait(argument, argument, step.wait_minutes) == step.wait_minutes)
    subject = (step.target or step.seek or step.item or step.destination).strip().casefold()
    if step.kind in {"use", "equip"} and not any(
            subject in {lot.name.casefold(), (lot.good or "").replace("_", " ")}
            for lot in ws.player_of(ws.acting).character.inventory):
        return False
    if step.kind == "move" and step.destination in ws.world.places:
        subject = ws.world.places[step.destination].name.casefold()
    if not subject or _mentions_site(subject, site):
        return False
    return bool(re.fullmatch(r"(?:for |at |to )?(?:my |the |a |an )?" + re.escape(subject), argument))


def ask(ws, source, decision):
    labels = [f"{i}. {row['label']}" for i, row in enumerate(decision.choices, 1)]
    question = "\n".join(labels)
    data = dict(text=source, question=question, support_actor=ws.acting, choices=decision.choices)
    ws.clarify_commit(source, lambda: ws.ask_next("clarify", question, data=data))


def answer(ws, source, asked):
    from engine import questions
    from scenes.camp_actions import ORDINALS
    words = source.casefold().strip(" .!?").removeprefix("the ").removesuffix(" one")
    rows = asked["choices"]
    if words in questions.Q["no"] or words == "cancel":
        return False
    index = next((i for i, row in enumerate(rows, 1) if row["label"].casefold() == words), None)
    if index is None:
        index = int(words) if words in {"1", "2", "3"} else ORDINALS.get(words)
    if index is None or not 1 <= index <= len(rows):
        return None
    selected = rows[index - 1]["choice"]
    if not selected:
        return False
    values = dict(selected)
    if values["material_seen"] is not None:
        values["material_seen"] = tuple(values["material_seen"])
    step = ActionIntent(kind="look" if values["mode"] == "observe" else "other", summary=asked["text"])
    step._support_choice = support_actions.Choice(**values)
    step._source_clause = asked["text"]
    return Decision([step], {"arm": "selection", "decision": values["mode"], "reason": "selected_shown_commitment"})

