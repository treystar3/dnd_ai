"""Bind an actor's declaration to the rule and later control that can deliver its effect (c200)."""
from dataclasses import asdict, dataclass, field
import re

from core import paths, yamlio
from engine import actor, declaration_binding, declaration_effect, ferry_order, folio_seal, objects, operation
from llm import declaration_graph
from llm.contracts import ActionIntent
from ui import console

RULES = yamlio.safe_load((paths.BUNDLE / "data" / "rules" / "declaration_actions.yaml").read_text(encoding="utf-8"))
OWNERS = RULES["owners"]
WORDING = RULES["wording"]
CONTROL = {"folio": ("open", "close", "inspect"), "ferry": ("board", "leave", "launch", "moor", "inspect")}
MATERIAL_ALIASES = {"wax": ["wax"], "hair": ["hair", "strand of hair"]}


def problems():
    expected = {"folio": folio_seal.PROPERTIES, "ferry": {k: v.property for k, v in ferry_order.OFFERS.items()}}
    issues = []
    if OWNERS.keys() != expected.keys():
        issues.append("unknown or missing declaration owner")
    for domain, properties in expected.items():
        actions = OWNERS.get(domain, {}).get("actions", {})
        if actions.keys() != properties.keys():
            issues.append(f"missing or unknown declaration action in {domain}")
        for act, row in actions.items():
            if (not isinstance(row, list) or len(row) != 3 or row[0] != properties.get(act)
                    or not all(isinstance(v, str) and v.strip() for v in row)):
                issues.append(f"unwitnessed declaration property in {domain}.{act}")
    return issues


def enroll(ws):
    folio_seal.enroll_fixture(ws, ws.acting)
    ferry_order.enroll(ws.store)


@dataclass
class View:
    public: dict = field(default_factory=lambda: dict(subjects=[], means=[], offers=[]))
    subjects: dict = field(default_factory=dict)
    lots: dict = field(default_factory=dict)
    seats: dict = field(default_factory=dict)

    def add(self, domain, key, name, ref, aliases):
        owner = OWNERS[domain]
        self.subjects[key] = (domain, ref)
        self.public["subjects"].append(dict(key=key, name=name, aliases=aliases))
        for act, (prop, description, witness) in owner["actions"].items():
            self.public["offers"].append(dict(owner=domain, subject=key, act=act, property=prop, description=description))


def view(ws):
    who = ws.acting
    result = View()
    for i, item in enumerate(folio_seal.public(ws, who)):
        aliases = OWNERS["folio"]["aliases"] if item["name"] == folio_seal.RULES["fixture_name"] else []
        result.add("folio", "folio" if i == 0 else f"folio{i+1}", item["name"], item["ref"], aliases)
    for item in folio_seal.materials(ws, who):
        role = item["role"]
        key = role
        while key in result.lots:
            key += "_other"
        result.lots[key] = (role, item["uid"])
        result.public["means"].append(dict(key=key, name=item["name"], aliases=MATERIAL_ALIASES[role]))
    ferry = ferry_order.at(ws.store, ws.player_of(who).location)
    if ferry and ferry_order.view(ws.store, who, ferry.ref):
        result.add("ferry", "ferry", ferry.name, ferry.ref, OWNERS["ferry"]["aliases"])
        for i, (face, name) in enumerate(sorted(ferry_order.participants(ws.store, who, ferry.ref).items())):
            key = f"seat{i+1}"
            result.seats[key] = face
            result.public["subjects"].append(dict(key=key, name=name, aliases=[]))
    return result


def visible(ws):
    v = view(ws)
    names = [row["name"] for row in v.public["subjects"] if row["key"] in v.subjects]
    return WORDING["visible"].format(subjects=", ".join(names)) if names else ""


@dataclass(frozen=True)
class Bound:
    actor: str
    domain: str
    offer: object


@dataclass
class Decision:
    plan: list
    trace: dict
    choices: list = field(default_factory=list)


def step(who, words, domain, offer):
    intent = ActionIntent(kind="look" if getattr(offer, "action", "") == "inspect" else "other", summary=words)
    intent._declaration_choice = Bound(who, domain, offer)
    intent._source_clause = words
    return intent


def requested_control(source, v):
    deed = " ".join(source.casefold().split()).removesuffix(".")
    matches = []
    for row in v.public["subjects"]:
        if row["key"] not in v.subjects:
            continue
        domain, ref = v.subjects[row["key"]]
        if domain == "folio" and deed == _options_command(row["name"]).casefold():
            matches.append((domain, ref, "options"))
        nouns = (row["name"], *row["aliases"]) if domain == "folio" else (row["name"],)
        for act in CONTROL[domain]:
            if any(deed == f"{act} {article}{name.casefold()}" for name in nouns
                   for article in ("", "the ")):
                matches.append((domain, ref, act))
        if domain == "ferry" and (act := RULES["ferry_controls"].get(deed)):
            matches.append((domain, ref, act))
    return matches[0] if len(matches) == 1 else None


def _control(ws, source, v):
    match = requested_control(source, v)
    if not match:
        return None
    domain, ref, act = match
    if act == "options":
        lots = {role: [uid for kind, uid in v.lots.values() if kind == role] for role in ("wax", "hair")}
        if any(len(items) != 1 for items in lots.values()):
            return _held(ws, source, "options_materials", dict(route="control", action=act))
        choices = _fittings(ws, ref, lots["wax"][0], lots["hair"][0], include_unready=True)
        return Decision([], dict(route="control", action=act), choices) if choices else _held(ws, source, "changed", {})
    owner = folio_seal if domain == "folio" else ferry_order
    offer = owner.prepare(ws, ws.acting, ref, act)
    if offer:
        return Decision([step(ws.acting, source, domain, offer)], dict(route="control", action=act))
    return None


def _terms(ws, v, node, condition):
    if not declaration_binding.supports(node, condition, v.public):
        return None
    domain, ref = v.subjects.get(node.subject, ("", ""))
    actions = OWNERS.get(domain, {}).get("actions", {})
    if node.act not in actions or actions[node.act][0] != node.property:
        return None
    if domain == "folio":
        if condition.kind != "none":
            return None
        lots = {v.lots[key][0]: v.lots[key][1] for key in node.means if key in v.lots}
        required = {"wax", "hair"} if node.act in folio_seal.WORK else set()
        if lots.keys() != required or len(node.means) != len(required):
            return None
        offer = folio_seal.prepare(ws, ws.acting, ref, node.act, wax_uid=lots.get("wax", ""), hair_uid=lots.get("hair", ""))
    else:
        if node.means or condition.kind not in ("none", *ferry_order.CONDITIONS):
            return None
        kind = "" if condition.kind == "none" else condition.kind
        target = v.seats.get(condition.subject, "")
        if kind and (not target or condition.viewer != ("self" if kind == "observe_board" else "none")):
            return None
        offer = ferry_order.prepare(ws, ws.acting, ref, node.act, condition=kind, target=target)
    return (domain, offer) if offer else None


def _fold_release(nodes):
    if len(nodes) != 2:
        return None
    hold, release = nodes
    if (hold.act == "hold" and release.act == "release" and hold.subject == release.subject
            and release.property == ferry_order.OFFERS["release"].property and release.parent == 0
            and hold.authority == "now" and release.relation == "sequence" and release.actor == "self"
            and release.authority == "conditional" and release.condition.kind in ferry_order.CONDITIONS
            and not (release.means or release.rival or release.limits)
            and hold.condition.kind in {"none", release.condition.kind}
            and (hold.condition.kind == "none" or hold.condition == release.condition)):
        return release.condition
    return None


def _held(ws, source, reason, trace):
    return Decision([step(ws.acting, source, "hold", reason)], dict(trace, reason=reason))


def _options_command(name):
    return WORDING["options_control"].format(object=objects.name_of(name))


def _fittings(ws, ref, wax, hair, *, include_unready=False):
    choices = []
    for act in ("seal", "decorate"):
        offer = folio_seal.prepare(ws, ws.acting, ref, act, wax_uid=wax, hair_uid=hair)
        if not offer:
            continue
        if offer.ready:
            _, desc, consumer = OWNERS["folio"]["actions"][act]
            cost = WORDING["time"].format(minutes=offer.minutes)
            label = f"{offer.name}. {desc} {consumer} {WORDING['costs']} {cost}"
        elif include_unready:
            # (c200) Keep the choice number and show the blocking condition in place of a price.
            reason = folio_seal.render(dict(reason=offer.reason, name=offer.name))
            label = f"{offer.name}. {reason}"
        else:
            continue
        choices.append((label, "folio", offer))
    return choices


def _options(ws, node, bound):
    domain, offer = bound
    rival = {folio_seal.PROPERTIES[act] for act in folio_seal.WORK if act != node.act}
    if domain != "folio" or node.act not in folio_seal.WORK or (node.rival and node.rival not in rival) or not offer.ready:
        return []
    return _fittings(ws, offer.subject, offer.wax_uid, offer.hair_uid)


def prepare(ws, source, arm):
    v = view(ws)
    if not v.subjects:
        return None
    if direct := _control(ws, source, v):
        return direct
    ordinary = source.strip().casefold().rstrip(".")
    if ordinary in ("look", "look around", "look about") and ferry_order.offshore(ws.store, ws.acting, ws.player_of(ws.acting).location):
        decision = _control(ws, "Inspect the ferry.", v)
        if decision:
            decision.plan[0].summary = decision.plan[0]._source_clause = source
            return decision
    if ordinary in ("look", "look around", "look about", "wait", "inventory"):
        return None
    history = ws.store.recent_inputs(ws.acting, ws.input_count[0] if ws.input_count else None)
    v.public["last_results"] = [row["text"] for turn in history for row in turn["shown"]
                                if row["kind"] == "declaration"][-2:]
    reading = declaration_graph.read(source, v.public, arm=arm)
    trace = dict(route=arm, reading=reading.model_dump(exclude_defaults=True) if reading else None)
    if reading and reading.scope == "elsewhere":
        if ferry_order.offshore(ws.store, ws.acting, ws.player_of(ws.acting).location):
            return _held(ws, source, "unavailable", trace)
        from scenes import material_declaration
        named = declaration_graph.mentioned(source, v.public["subjects"])
        if named.intersection(v.subjects) or (named.intersection(v.seats) and material_declaration.conditional(source)):
            return _held(ws, source, "unsupported", trace)
        return None
    if not reading or reading.scope != "enrolled":
        return _held(ws, source, "unavailable", trace)
    nodes = reading.nodes
    folded = _fold_release(nodes)
    if folded and not declaration_binding.supports(nodes[1], nodes[1].condition, v.public):
        return _held(ws, source, "limits", trace)
    plan = []
    for i, node in enumerate(nodes[:1] if folded else nodes):
        condition = folded or node.condition
        if node.authority == "question" and node.subject in v.subjects:
            return _held(ws, source, "unsupported", trace)
        if node.actor != "self" or node.authority != "now":
            return _held(ws, source, "withheld", trace)
        if node.limits or (condition.kind != "none" and re.search(
                r"\b(and|or|unless|except|but|only if|provided)\b", condition.words, re.I)):
            return _held(ws, source, "limits", trace)
        if node.act == "hold" and not folded and condition.kind not in {"none", "until_aboard"}:
            return _held(ws, source, "limits", trace)
        if i and node.relation != "independent":
            return _held(ws, source, "limits", trace)
        bound = _terms(ws, v, node, condition)
        if not bound:
            return _held(ws, source, "unsupported", trace)
        review = "supported"
        if bound[0] == "folio" and node.act in folio_seal.WORK:
            review = declaration_effect.assess(node, {folio_seal.PROPERTIES[key] for key in folio_seal.WORK})
            if review == "unrepresented":
                return _held(ws, source, "limits", trace)
        if node.rival or review == "disputed":
            options = _options(ws, node, bound) if len(nodes) == 1 else []
            if options:
                return Decision([], dict(trace, reason="material_rival"), options)
            return _held(ws, source, "limits", trace)
        plan.append(step(ws.acting, node.words, *bound))
    # (c200) No independent debit authorizes spending over the same instance or lot twice.
    offers = [s._declaration_choice.offer for s in plan]
    lots = [uid for offer in offers if isinstance(offer, folio_seal.Offer)
            for uid in (offer.wax_uid, offer.hair_uid) if uid]
    if len({o.subject for o in offers}) != len(offers) or len(set(lots)) != len(lots) or not plan:
        return _held(ws, source, "limits", trace)
    return Decision(plan, trace)


def record_note(ws, text):
    op = operation.current()
    if op and op.actor == ws.acting:
        op.result_note = op.declaration_note = console.as_shown("note", text)


def execute(ws, intent):
    choice = intent._declaration_choice
    op = operation.current()
    if not op or ws.acting != choice.actor or op.actor != choice.actor:
        ws.refuse_for(ws.acting, WORDING["changed"], private=True)
        return
    if choice.domain == "folio":
        result = folio_seal.execute(ws, choice.offer)
    elif choice.domain == "ferry":
        settled = ferry_order.execute(ws, ws.acting, choice.offer)
        result = asdict(settled)
        result.pop("actor")
        result["text"] = ferry_order.render(settled)
    else:
        result = dict(action="withhold", status="unresolved", reason=choice.offer, spent=[], minutes=0, text=WORDING[choice.offer])
        if choice.offer in {"unavailable", "unsupported", "limits"}:
            v = view(ws)
            named = declaration_graph.mentioned(intent._source_clause, v.public["subjects"])
            targets = [r for r in v.public["subjects"] if r["key"] in named
                       and v.subjects.get(r["key"], ("",))[0] == "folio"]
            if len(targets) == 1:
                command = _options_command(targets[0]["name"])
                result["text"] += " " + WORDING["options_hint"].format(command=command)
    if result.get("spent"):
        materials = ", ".join(f"{lot['quantity']} {lot['name']}" for lot in result["spent"])
        result["text"] += " " + WORDING["spent"].format(materials=materials, minutes=result["minutes"])
    op.result_facts.setdefault("declaration", []).append(result)
    if result["status"] in {"refused", "unresolved"}:
        ws.refuse_for(ws.acting, result["text"], private=True)
    else:
        actor.turn_of(ws).add("ran", intent.kind)
        console.note(result["text"])
    record_note(ws, result["text"])

