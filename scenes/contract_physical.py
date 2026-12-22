"""Native placement, closure motion and perception in the enrolled campaign (c209)."""
from collections import Counter
from dataclasses import asdict
import json

from core.models import Entity
from engine import actor, entities, features, ferry_order, inventory, objects, operation
from engine import physical_placement as physical
from engine.action_planner import Authority, Registry, Rule, Value, Var, pred
from engine.contract_limits import LIMITS


PUBLIC_EFFECTS = physical.opening_cards()


def placement_rules():
    person, item, site, relation = (Var(kind, kind) for kind in ("actor", "item", "site", "relation"))
    roles = (("actor", person), ("item", item), ("support", site), ("relation", relation))
    yield Rule("Place", 1, pred("Placed", person, item, relation, site),
               (pred("PortableWithinReach", person, item), pred("SiteWithinReach", person, site),
                pred("SupportsRelation", site, relation)), family="position", roles=roles,
               consumer="engine.physical_placement.execute")
    for law in physical.MOTION_RULES:
        if "open" in law.settings:
            yield Rule(law.effect, law.version, pred(law.effect, person, item, site),
                       (pred("ClosedOperable", site), pred("Placed", person, item, Value("relation", law.before), site)),
                       consumer="engine.physical_placement.motion")


REGISTRY = Registry(placement_rules())


def _area(ws, who):
    me = actor.participant(ws, who)
    if not me or ferry_order.offshore(ws.store, who, me.location):
        return None
    part = ws.store.load_entity(me.spot) if me.spot else None
    place = ws.world.places.get(me.location)
    if not place:
        return None
    label = part.name if part and part.place == place.id and part.state not in ("gone", "unseen") else place.name
    return dict(id=f"area:{me.location}:{me.spot}", incarnation=part.data.get("incarnation", 0) if part else 0,
                label=label, kind="site", forms=(label, "here", "the area"), methods=("Inspect",))


def public_subjects(ws, who):
    """The seat's current handles and capabilities. Positions are learned by inspecting."""
    if not getattr(ws.store, "contract_pilot", False) or who != ws.acting:
        return {}
    items, supports = physical.accessible(ws, who)
    rows = {}
    if area := _area(ws, who):
        rows["area"] = area
    counts = Counter(e.name for e in items)
    shown = Counter()
    for n, e in enumerate(sorted(items, key=lambda obj: obj.data["incarnation"]), 1):
        shown[e.name] += 1
        label = f"{e.name} ({shown[e.name]} of {counts[e.name]})" if counts[e.name] > 1 else e.name
        methods = ("Inspect",) if e.state == "broken" or e.data.get("condition") == "broken" else ("Place", "Inspect")
        if (e.state == "here" and not e.owner and "Place" in methods and e.data["physical_item"].get("birth") == "native"
                and "heavy" not in e.data.get("tags", ()) and inventory.is_good(e.name) not in inventory.GOODS):
            methods += ("Take",)
        rows[f"item{n}"] = dict(id=e.ref, incarnation=e.data["incarnation"], label=label, kind="item",
                                forms=(e.name,), methods=methods, state=e.state)
    for n, e in enumerate(sorted(supports, key=lambda obj: obj.ref), 1):
        profile = physical.named_support(e)
        faces = (profile["moving_name"], profile["frame_name"])
        methods = ("Place", "Inspect", "MoveClosure") if features.operable(e) else ("Place", "Inspect")
        rows[f"site{n}"] = dict(id=e.ref, incarnation=e.data["incarnation"], label=e.name, kind="site", methods=methods,
                                forms=tuple(s for s in (e.name, *faces) if s), motion=profile["motion"],
                                moving_name=faces[0], frame_name=faces[1], setting=profile["position"])
    return rows


def _result(status, terms=(), examined=0):
    return dict(status=status, terms=list(terms), examined=examined)


def compile_result(ws, who, occurrence, *, discovery=True, budget=None):
    if occurrence.get("problem") or who != ws.acting or who != occurrence.get("actor"):
        return _result("unresolved")
    roles = occurrence.get("roles", {})
    known = {row["id"]: row for row in public_subjects(ws, who).values()}
    for role, ref in roles.items():
        public = known.get(ref)
        if not public or public["incarnation"] != occurrence.get("incarnations", {}).get(role):
            return _result("stale")
    item = roles.get("item", "")
    site = roles.get("support", roles.get("site", ""))
    method = occurrence.get("method", "")
    relation, setting = occurrence.get("relation", ""), occurrence.get("setting", "")
    goal = occurrence.get("desired_effect", "")
    if method and not goal:
        if occurrence.get("delegated"):
            return _result("unresolved")
        terms = prepare(ws, who, method, item=item, site=site, relation=relation, setting=setting)
        return _result("ready", [terms]) if terms else _result("unresolved")
    exact = method == "Place" and bool(relation) and not occurrence.get("delegated")
    delegated = (not method and not relation and occurrence.get("activity") == "position"
                 and occurrence.get("delegated") == ["relation"])
    if goal not in PUBLIC_EFFECTS or not (exact or delegated) or set(roles) != {"item", "support"} or setting:
        return _result("unresolved")
    if (known[item]["kind"] != "item" or known[site]["kind"] != "site"
            or any("Place" not in known[ref]["methods"] for ref in (item, site))):
        return _result("unresolved")
    a = Value("actor", who)
    i = Value("item", f"{item}#{known[item]['incarnation']}")
    s = Value("site", f"{site}#{known[site]['incarnation']}")
    slots = {"actor": a, "item": i, "support": s}
    facts = [pred("PortableWithinReach", a, i), pred("SiteWithinReach", a, s)]
    support = ws.store.load_entity(site)
    if features.operable(support) and features.obstruction(support, ws.minutes, ws.store)[0] and known[site]["setting"] == "closed":
        facts.append(pred("ClosedOperable", s))
    for kind in ((relation,) if exact else ("fixed", "floor", "moving", "pinched")):
        if physical.prepare(ws, who, "place", item, site, kind):
            facts.append(pred("SupportsRelation", s, Value("relation", kind)))
    desired = pred(goal, a, i, s)
    if exact:
        allowed = Authority("position", dict(slots, relation=Value("relation", relation)))
        result = REGISTRY.verify(desired, facts, allowed, writer_id=method, consequence_id=goal)
    else:
        allowed = Authority("position", slots, frozenset({"relation"}))
        result = REGISTRY.solve(desired, facts, allowed, indexed=discovery,
                                max_depth=LIMITS["search_depth"], max_bindings=LIMITS["bindings"], budget=budget)
    terms = []
    if result.status in {"ready", "choice"}:
        for offer in result.offers:
            chosen = dict(offer.writer.roles)["relation"].ref
            bound = prepare(ws, who, offer.writer.rule_id, item=item, site=site, relation=chosen)
            if bound:
                bound.update(derivation=[asdict(link) for link in offer.links], desired_effect=goal)
                bound["label"] += " · " + PUBLIC_EFFECTS[goal]["description"]
                terms.append(bound)
    return _result(result.status, terms, result.examined)


def compile(ws, who, occurrence, *, discovery=True, budget=None):
    return compile_result(ws, who, occurrence, discovery=discovery, budget=budget)["terms"]


def rebind(ws, terms, occurrence):
    """After the caller proves whose writes intervened, revalidate every term the player chose."""
    if not isinstance(terms, dict) or not isinstance(occurrence, dict) or "versions" not in terms:
        return None
    selected = occurrence
    if not occurrence.get("method"):
        if (terms.get("method") != "Place" or occurrence.get("activity") != "position" or occurrence.get("relation")
                or occurrence.get("delegated") != ["relation"] or not occurrence.get("desired_effect")):
            return None
        # (c209) Check the chosen placement proof again without searching for an alternative.
        selected = dict(occurrence, method="Place", relation=terms.get("relation"), delegated=[])
    options = compile(ws, ws.acting, selected, discovery=False)
    if len(options) == 1:
        current = options[0]
        frozen = dict(current, versions=terms["versions"])
        if json.dumps(frozen, sort_keys=True) == json.dumps(terms, sort_keys=True):
            return current
    return None


def prepare(ws, who, method, *, item="", site="", relation="", setting=""):
    rows = {r["id"]: r for r in public_subjects(ws, who).values()}
    subject, support = rows.get(item), rows.get(site)
    if item and (not subject or subject["kind"] != "item") or site and (not support or support["kind"] != "site"):
        return None
    versions = []
    source = None
    if method == "Inspect" and (item or site) and not (relation or setting):
        label = "Inspect " + " at ".join(r["label"] for r in (subject, support) if r)
    elif method == "Take" and subject and "Take" in subject["methods"] and not (site or relation or setting):
        obj = ws.store.load_entity(item)
        where = physical.whereabouts(ws.store, obj)
        offer = physical.prepare(ws, who, "take", item, where["support"], where["relation"])
        if not offer or len(objects.carried(ws.store, who)) >= objects.O["carried_most"]:
            return None
        versions = [list(version) for version in offer.versions]
        source = dict(site=where["support"], incarnation=obj.data["physical_item"]["support_incarnation"],
                      relation=where["relation"], place=obj.place, spot=obj.data.get("part", ""))
        label = f"Take {subject['label']} from {where['source']}"
    else:
        if not support or method not in support["methods"]:
            return None
        face = ws.store.load_entity(site)
        if (method == "Place" and subject and "Place" in subject["methods"] and
                relation in {"floor", "fixed", "moving", "pinched"} and not setting):
            if relation == "pinched" and support["setting"] != "closed":
                return None
            offer = physical.prepare(ws, who, "place", item, site, relation)
            source = physical.source_for(relation, face)
            label = "Place " + subject["label"] + " " + physical.RULES["position"][relation].format(source=source)
        elif method == "MoveClosure" and setting in {"open", "closed"} and not (item or relation):
            if not features.obstruction(face, ws.minutes, ws.store)[0]:
                return None
            action = "open" if setting == "open" else "close"
            offer = physical.prepare(ws, who, action, support_ref=site)
            label = action.capitalize() + " " + support["label"]
        else:
            return None
        if not offer:
            return None
        versions = [list(version) for version in offer.versions]
    return dict(method=method, actor=who, item=item, site=site, relation=relation, setting=setting, versions=versions,
                item_incarnation=subject["incarnation"] if subject else 0, site_incarnation=support["incarnation"] if support else 0,
                label=label, rule_version=1, minutes=0, derivation=[], **({"source": source} if source else {}))


def _fact(ws, who, kind, occurrence, *, item=None, site="", incarnation=0, relation="", setting=""):
    return dict(kind=kind, effect=kind, actor=who, viewer=who if kind == "Observed" else "", item=item.ref if item else "",
                item_incarnation=item.data["incarnation"] if item else 0, site=site, site_incarnation=incarnation,
                relation=relation, setting=setting, minute=ws.minutes, occurrence=occurrence, rule_version=1)


def _inspect(ws, terms, occurrence):
    who, wanted, site = terms["actor"], terms["item"], terms["site"]
    items, supports = physical.accessible(ws, who)
    area = _area(ws, who)
    at_area = bool(area and area["id"] == site)
    anchor = next((e for e in supports if e.ref == site), None)
    if wanted and not any(e.ref == wanted and e.data["incarnation"] == terms["item_incarnation"] for e in items):
        return _out("stale", physical.refusal(reason="changed")["text"])
    if site and (area["incarnation"] if at_area else anchor.data["incarnation"] if anchor else None) != terms["site_incarnation"]:
        return _out("stale", physical.refusal(reason="changed")["text"])
    descriptions = [physical.surface_description(anchor)] if anchor else []
    if at_area and not wanted:
        descriptions += [physical.surface_description(e) for e in supports]
    facts = []
    for item in items:
        if wanted and (item.ref != wanted or item.data["incarnation"] != terms["item_incarnation"]):
            continue
        pos = item.data["physical_item"]
        if anchor and (pos["support"] != site or pos["support_incarnation"] != terms["site_incarnation"]):
            continue
        where, generation = (site, terms["site_incarnation"]) if site else (pos["support"], pos["support_incarnation"])
        if not where and area:
            where, generation = area["id"], area["incarnation"]
        facts.append(dict(_fact(ws, who, "Observed", occurrence, item=item, site=where, incarnation=generation,
                                relation="hand" if item.state == "carried" else pos["relation"]), state=item.state))
        descriptions.append(physical.observed(ws.store, item))
    return _out("committed", " ".join(descriptions) or physical.RULES["words"]["wrong_source"], facts)


def observation_current(ws, who, fact):
    if fact.get("kind") != "Observed" or fact.get("viewer") != who or fact.get("actor") != who:
        return False
    terms = prepare(ws, who, "Inspect", item=fact["item"], site=fact["site"])
    if not terms or (terms["item_incarnation"], terms["site_incarnation"]) != (fact["item_incarnation"], fact["site_incarnation"]):
        return False
    observed = _inspect(ws, terms, fact["occurrence"])["facts"]
    return any(row["relation"] == fact["relation"] for row in observed)


def _out(status, text, facts=()):
    return dict(status=status, text=text, facts=list(facts))


def apply(ws, terms, occurrence=""):
    who = ws.acting
    op = operation.current()
    if (not terms or not op or actor.current() is not ws.actor or op.actor != who or terms.get("actor") != who
            or terms.get("rule_version") != 1 or not getattr(ws.store, "contract_pilot", False)):
        return _out("refused", physical.refusal()["text"])
    ws.store.refresh_player(ws.player_of(who))
    method, item, site = terms["method"], terms["item"], terms["site"]
    if method == "Inspect":
        return _inspect(ws, terms, occurrence)
    opts = dict(item=item, site=site, relation=terms["relation"], setting=terms["setting"])
    current = prepare(ws, who, method, **opts)
    if current and terms.get("desired_effect"):
        occurrence_shape = dict(actor=who, method="Place", roles=dict(item=item, support=site),
                                incarnations=dict(item=terms["item_incarnation"], support=terms["site_incarnation"]),
                                relation=terms["relation"], desired_effect=terms["desired_effect"])
        matches = compile(ws, who, occurrence_shape, discovery=False)
        current = matches[0] if len(matches) == 1 else None
    if not current or json.dumps(current, sort_keys=True) != json.dumps(terms, sort_keys=True):
        return _out("stale", physical.refusal(reason="changed")["text"])
    if method == "Take":
        source = terms["source"]
        offer = physical.prepare(ws, who, "take", item, source["site"], source["relation"])
    else:
        action = "place" if method == "Place" else "open" if terms["setting"] == "open" else "close"
        offer = physical.prepare(ws, who, action, item, site, terms["relation"] or "none")
    result = physical.execute(ws, offer)
    if result["status"] != "achieved":
        return _out("no_change" if result["status"] == "no_change" else "refused", result["text"])
    place = dict(site=site, incarnation=terms["site_incarnation"])
    if method == "Take":
        taken = ws.store.load_entity(item)
        if taken.owner != who or taken.state != "carried" or result["relation"] != "hand":
            raise ValueError("Native pickup did not transfer this object to the acting character.")
        facts = [_fact(ws, who, "Taken", occurrence, item=taken, site=source["site"],
                       incarnation=source["incarnation"], relation=result["relation"])]
    elif method == "Place":
        facts = [_fact(ws, who, "Placed", occurrence, item=ws.store.load_entity(item), relation=result["relation"], **place)]
    else:
        facts = [_fact(ws, who, "ClosureMoved", occurrence, setting=terms["setting"], **place)]
        for ref in result["moved"]:
            subject = ws.store.load_entity(ref)
            facts.append(_fact(ws, who, "Displaced", occurrence, item=subject, relation=subject.data["physical_item"]["relation"],
                               **place))
    return _out("committed", result["text"], facts)


def _project_write(ws, terms, before, fact):
    """Project a single already observed row without writing or invoking subscribers."""
    entity = Entity.model_validate_json(before["json"])
    data, method = entity.data, terms["method"]
    if fact is None:
        placement = data.get("placement") or {}
        if method not in {"Place", "Take"} or placement.get("anchor") != terms["item"]:
            raise ValueError("Unexpected entity mutation during a physical operation")
        del data["placement"]
        return entity
    if fact["kind"] == "Taken":
        pos, source = data["physical_item"], terms["source"]
        if (method != "Take" or entity.state != "here" or entity.owner or entity.ref != terms["item"]
                or entity.ref != fact["item"] or data["incarnation"] != terms["item_incarnation"]
                or data["incarnation"] != fact["item_incarnation"] or fact["relation"] != "hand"
                or fact["actor"] != terms["actor"] or (fact["site"], fact["site_incarnation"]) != (source["site"], source["incarnation"])
                or (pos["support"], pos["support_incarnation"], pos["relation"]) !=
                   (source["site"], source["incarnation"], source["relation"])):
            raise ValueError("Pickup differs from the chosen object, source or holder.")
        data.pop("placement", None)
        physical.displaced(entity)
        data["mark"] = ""
        data["touched"] = ws.minutes
        entity.owner = terms["actor"]
        physical._set(entity, "hand")
        entities.transition(entity, "carried", ws.minutes, "picked up")
        return entity
    site = ws.store.load_entity(terms["site"])
    if site is None or site.data["incarnation"] != terms["site_incarnation"]:
        raise ValueError("Physical site instance differs from its receipt")
    if fact["kind"] == "ClosureMoved":
        setting = terms["setting"]
        if (method != "MoveClosure" or entity.ref != site.ref or entity.data["incarnation"] != terms["site_incarnation"]
                or data["operable"]["position"] == setting):
            raise ValueError("Closure transition differs from the chosen setting")
        data["operable"] = {"initial_description": data.get("what", ""), **data["operable"], "position": setting}
        data["physical_support"]["revision"] += 1
        data["now"] = dict(data.get("now") or {})
        transition = "opened" if setting == "open" else "closed"
        data["what"] = features.change_description(entity, transition) + "."
        return entity
    if fact["item_incarnation"] != data["incarnation"] or entity.ref != fact["item"]:
        raise ValueError("Physical item instance differs from its receipt")
    pos = data["physical_item"]
    if fact["kind"] == "Displaced":
        law = physical.motion_rule(pos["relation"], terms["setting"])
        if (method != "MoveClosure" or law is None or fact["relation"] != law.after or entity.state != "here" or pos["support"] != site.ref or
                pos["support_incarnation"] != terms["site_incarnation"]):
            raise ValueError("Closure moved an unrelated object")
    elif fact["kind"] == "Placed":
        if (method != "Place" or entity.ref != terms["item"] or fact["relation"] != terms["relation"] or
                data["incarnation"] != terms["item_incarnation"]):
            raise ValueError("Placement targeted an unrelated object")
        if entity.state == "carried" and entity.owner == terms["actor"]:
            entity.place, entity.owner = site.place, ""
            data["touched"] = ws.minutes
            entities.transition(entity, "here", ws.minutes, "set down")
        elif entity.state != "here" or entity.owner:
            raise ValueError("Placed item was not under the actor's control")
        physical.displaced(entity)
        data.pop("placement", None)
        data["mark"] = ""
        data["part"] = site.data["physical_support"]["site"]
    physical._set(entity, fact["relation"], site)
    return entity


def verify_writes(ws, terms, result, writes):
    """Check actual physical rows, their complete content, and the mandatory effects."""
    if writes is None or writes.overflow:
        raise ValueError("Missing physical write window")
    facts = result["facts"]
    if result["status"] == "committed":
        required = {"Place": "Placed", "MoveClosure": "ClosureMoved", "Take": "Taken"}.get(terms["method"])
        if required and sum(f["kind"] == required for f in facts) != 1:
            raise ValueError("Physical method lacks its required effect")
    elif facts:
        raise ValueError("Unperformed physical method returned effects")
    expected = {f["item"] or f["site"]: f for f in facts if f["kind"] in {"Placed", "Displaced", "ClosureMoved", "Taken"}}
    actual = set()
    for key, before, after in writes.changes():
        if key[0] != "entities":
            continue
        ref = key[1]
        if not before or not after or result["status"] != "committed":
            raise ValueError("Unexpected entity mutation during a physical operation")
        projection = _project_write(ws, terms, before, expected.get(ref))
        if (projection.model_dump(mode="json") != json.loads(after["json"]) or
                any(getattr(projection, field) != after[field] for field in ("ref", "kind", "state", "place", "owner", "deadline"))):
            raise ValueError("Saved entity differs from the native physical transition")
        if ref in expected:
            actual.add(ref)
    if actual != set(expected):
        raise ValueError("Physical evidence has no corresponding entity write")
