"""A portable object's position relative to a moving face or a stationary support (c201)."""
from dataclasses import dataclass
from string import Formatter
from typing import Literal

from pydantic import BaseModel, ConfigDict

from core import paths, yamlio
from core.models import Entity
from engine import actor, features, ferry_order, folio_seal, ledger, objects, operation, registered_opening


RULES = yamlio.safe_load((paths.BUNDLE / "data/rules/physical_placement.yaml").read_text(encoding="utf-8"))
REGISTRY = "placement_pilot:subjects"


@dataclass(frozen=True)
class MotionRule:
    before: str
    after: str
    settings: tuple[str, ...]
    words: str
    effect: str
    result: str
    description: str
    version: int = 1


MOTION_RULES = (
    MotionRule(before="pinched", after="floor", settings=("open",), words="fell", effect="FallsOnOpening", result="FallsToFloor",
               description="If the object stays in that position until the closure opens, it falls to the floor below."),
    MotionRule(before="moving", after="moving", settings=("open", "closed"), words="traveled",
               effect="TravelsOnOpening", result="MovesWithSupport",
               description="If the object stays in that position until the closure opens, it travels with the moving face."),
)


def motion_rule(relation, setting):
    return next((rule for rule in MOTION_RULES if relation == rule.before and setting in rule.settings), None)


def opening_cards():
    return {rule.effect: dict(description=rule.description, event="OpenTransition", result=rule.result,
                              roles={"subject": "item", "support": "support"})
            for rule in MOTION_RULES if "open" in rule.settings}


def problems():
    expected = {
        "position": dict(floor="source", pinched="source", fixed="source", moving="source", hand=""),
        "source": dict(floor="support", plain_floor="", pinched="moving frame", moving="moving support", fixed="support", hand=""),
        "words": dict(closure="name setting motion moving frame", surface="name", observed="name position", taken="name source",
                      fell="name source", traveled="name support", apart="", wrong_source=""),
    }
    try:
        for group, fields in expected.items():
            if RULES[group].keys() != fields.keys():
                raise ValueError(group)
            for key, names in fields.items():
                template = RULES[group][key]
                actual = {field for _, field, _, _ in Formatter().parse(template) if field is not None}
                if not template or actual != set(names.split()):
                    raise ValueError(key)
        if set(RULES["motion_words"]) != {"lift", "slide", "swing"} or not all(RULES["motion_words"].values()):
            raise ValueError("motion_words")
        if type(RULES["max_subjects"]) is not int or RULES["max_subjects"] < 3:
            raise ValueError("max_subjects")
        for group in RULES["interior_closures"].values():
            if not group or any(set(row) != {"name", "motion", "moving", "frame"} or
                                row["motion"] not in RULES["motion_words"] or not all(row.values()) for row in group):
                raise ValueError("interior_closures")
        if set(RULES["native_faces"]) != {"moving", "frame"} or not all(RULES["native_faces"].values()):
            raise ValueError("native_faces")
        for station, rows in RULES["station_offcuts"].items():
            if (not station or not rows or any(set(r) != {"name", "what"} or not all(r.values())
                    or "heavy" in objects.tags_for(r["name"], r["what"]) for r in rows)):
                raise ValueError("station_offcuts")
    except (ValueError, KeyError, TypeError) as error:
        return [f"physical_placement.yaml: {error}"]
    return []


class Fixture(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_min_length=1)
    closure_ref: str
    closure_name: str
    moving_name: str
    frame_name: str
    support_ref: str
    support_name: str
    item_ref: str
    item_name: str
    motion: Literal["slide", "swing", "lift"] = "slide"


def _identity(store, entity):
    if not entity.data.get("incarnation"):
        entity.data["incarnation"] = store.next_object_incarnation()


def initialize_item(store, entity):
    if "physical_item" not in entity.data and entity.state in {"here", "carried"} and "heavy" not in entity.data.get("tags", ()):
        entity.data["physical_item"] = dict(revision=0, relation="hand" if entity.state == "carried" else "floor",
                                            support="", support_incarnation=0)
        _identity(store, entity)


def initialize_support(store, entity, site, *, moving="", frame=""):
    if "physical_support" not in entity.data:
        profile = entity.data["physical_support"] = dict(site=site, revision=0)
        if moving and frame:
            profile.update(moving_name=moving, frame_name=frame)
        _identity(store, entity)


def enroll_fixture(store, place, *, holder="", spot="", **spec):
    """Attach public surfaces to real named features and a position to a unique portable object."""
    f = Fixture(**spec)
    if len({f.closure_ref, f.support_ref, f.item_ref}) != 3:
        raise ValueError("each fixture role requires a distinct entity")
    with store.transaction():
        index = store.load_entity(REGISTRY) or Entity(ref=REGISTRY, kind="placement_pilot", name="", data={"names": {}})
        rows = [(f.closure_ref, f.closure_name, "feature"), (f.support_ref, f.support_name, "feature"),
                (f.item_ref, f.item_name, "object")]
        if len(set(index.data["names"]) | {ref for ref, _, _ in rows}) > RULES["max_subjects"]:
            raise ValueError("physical pilot subject cap reached")
        for ref, name, kind in rows:
            obj = store.load_entity(ref)
            if obj is not None and (obj.kind != kind or obj.name != name):
                raise ValueError("fixture identity is already occupied")
            if obj is None:
                obj = Entity(ref=ref, kind=kind, name=name, pronoun="it", place=place,
                             state="known" if kind == "feature" else "carried" if holder else "here",
                             owner=holder if kind == "object" else "", data={"made_by": "authored", "part": spot})
            names = [name]
            if kind == "feature":
                if "physical_support" not in obj.data:
                    if obj.place != place or obj.state in {"gone", "unseen"}:
                        raise ValueError("surface is absent")
                    for key, value in dict(kind="overlook", origin="authored", holds="none", depth=1, links=[]).items():
                        obj.data.setdefault(key, value)
                    if ref == f.closure_ref:
                        obj.data.setdefault("operable", dict(position="closed", motion=f.motion))
                        if not features.operable(obj) or obj.data["operable"]["motion"] != f.motion:
                            raise ValueError("incompatible registered motion")
                        initialize_support(store, obj, spot, moving=f.moving_name, frame=f.frame_name)
                    elif features.operable(obj):
                        raise ValueError("a stationary support has a moving closure")
                    else:
                        initialize_support(store, obj, spot)
                profile = obj.data["physical_support"]
                if ref == f.closure_ref:
                    names.extend((profile["moving_name"], profile["frame_name"]))
            elif "physical_item" not in obj.data:
                if obj.state not in ("here", "carried") or obj.owner not in ("", holder) or "heavy" in obj.data.get("tags", []):
                    raise ValueError("expected an accessible loose object")
                if holder and obj.state != "carried":
                    if objects.take(store, obj, holder, store.meta.minutes):
                        raise ValueError("cannot carry fixture")
                initialize_item(store, obj)
            if kind == "object":
                obj.data["physical_item"].pop("birth", None)
            store.save_entity(obj)
            index.data["names"][ref] = names
        store.save_entity(index)
    return store.load_entity(f.item_ref)


def at_site(store, me, place, spot):
    if me.location != place:
        return False
    if me.spot == spot or not spot and features.at_entry(store, place, me.spot):
        return True
    footing = store.load_entity(me.spot) if me.spot else None
    return bool(footing and footing.place == place and footing.state not in {"gone", "unseen"}
                and (footing.data.get("physical_support") or {}).get("site") == spot)


def support_here(ws, who, support):
    me = actor.participant(ws, who)
    if (not me or not support or "physical_support" not in support.data or support.state in {"gone", "unseen"}
            or me.location != support.place or ferry_order.offshore(ws.store, who, me.location)):
        return False
    if support.data["physical_support"]["site"] == support.ref:
        return me.spot == support.ref or (me.spot in support.data.get("links", ())
                                          and me.spot in support.data.get("operable", {}).get("from", ()))
    return at_site(ws.store, me, support.place, support.data["physical_support"]["site"])


def item_here(ws, who, item):
    me = actor.participant(ws, who)
    if not me or not item or "physical_item" not in item.data:
        return False
    if item.state == "carried":
        return item.owner == who
    native_broken = item.state == "broken" and item.data["physical_item"].get("birth") == "native"
    if item.state != "here" and not native_broken or item.owner or ferry_order.offshore(ws.store, who, me.location):
        return False
    pos = item.data["physical_item"]
    if not pos["support"]:
        return at_site(ws.store, me, item.place, item.data.get("part", ""))
    anchored = ws.store.load_entity(pos["support"])
    return bool(anchored and item.place == anchored.place and support_here(ws, who, anchored)
                and item.data.get("part", "") == anchored.data["physical_support"]["site"]
                and anchored.data.get("incarnation") == pos["support_incarnation"])


def named_support(support):
    p = support.data["physical_support"]
    motion = support.data.get("operable", {})
    return dict(name=support.name, motion=motion.get("motion", "fixed"), position=motion.get("position", ""),
                moving_name=p.get("moving_name", ""), frame_name=p.get("frame_name", ""))


def source_for(relation, support):
    p = named_support(support) if support else {}
    source_key = "plain_floor" if relation == "floor" and not support else relation
    name = p.get("frame_name") if relation == "fixed" and p.get("frame_name") else p.get("name", "")
    return RULES["source"][source_key].format(support=objects.name_of(name), moving=objects.name_of(p.get("moving_name", "")),
                                             frame=objects.name_of(p.get("frame_name", "")))


def whereabouts(store, item):
    p = item.data["physical_item"]
    relation = "hand" if item.state == "carried" else p["relation"]
    anchor = store.load_entity(p["support"]) if p["support"] and relation != "hand" else None
    source = source_for(relation, anchor)
    return dict(relation=relation, support=anchor.ref if anchor else "", source=source,
                position=RULES["position"][relation].format(source=source))


def accessible(ws, who):
    me = actor.participant(ws, who)
    if me is None:
        return [], []
    items = objects.here(ws.store, me.location, ws.minutes) + objects.carried(ws.store, who)
    return ([e for e in items if item_here(ws, who, e)],
            [e for e in features.here(ws.store, me.location) if support_here(ws, who, e)])


def label(name):
    name = objects.name_of(name)
    return name[:1].upper() + name[1:]


def observed(store, item):
    position = whereabouts(store, item)["position"]
    if item.state == "broken" and item.data["physical_item"].get("birth") == "native":
        position = "broken " + position
    return RULES["words"]["observed"].format(name=label(item.name), position=position)


def surface_description(support):
    p = named_support(support)
    if p["motion"] == "fixed":
        return RULES["words"]["surface"].format(name=label(support.name))
    return RULES["words"]["closure"].format(name=label(support.name), setting=p["position"],
                motion=RULES["motion_words"][p["motion"]], moving=objects.name_of(p["moving_name"]),
                frame=objects.name_of(p["frame_name"]))


def inspect_site(ws, who, support=None):
    items, supports = accessible(ws, who)
    if support:
        supports = [support]
        items = [e for e in items if e.data["physical_item"]["support"] == support.ref and e.state == "here"]
    return " ".join([surface_description(s) for s in supports] + [observed(ws.store, i) for i in items])


def _set(item, relation, support=None):
    pos = item.data["physical_item"]
    pos.update(revision=pos["revision"] + 1, relation=relation, support=support.ref if support else "",
               support_incarnation=support.data["incarnation"] if support else 0)


def displaced(item):
    if "physical_item" in item.data:
        _set(item, "floor")


def motion(ws, support, setting):
    """Called by the registered motion writer inside the same operation as the changing feature."""
    p = support.data["physical_support"]
    p["revision"] += 1
    moved, said = [], []
    for item in objects.here(ws.store, support.place, ws.minutes):
        pos = item.data.get("physical_item", {})
        if (item.state != "here" or pos.get("support") != support.ref
                or pos.get("support_incarnation") != support.data["incarnation"]):
            continue
        law = motion_rule(pos["relation"], setting)
        if law is None:
            continue
        _set(item, law.after, support)
        ws.store.save_entity(item)
        moved.append(item.ref)
        said.append(RULES["words"][law.words].format(name=label(item.name), source=source_for(law.after, support),
                                                     support=objects.name_of(p["moving_name"])))
    facts = dict(support=support.ref, setting=setting, moved=moved, text=" ".join(said))
    operation.current().result_facts.setdefault("physical_motion", []).append(facts)
    return facts


@dataclass(frozen=True)
class Offer:
    actor: str
    action: str
    item: str
    support: str
    relation: str
    versions: tuple


def prepare(ws, who, action, item_ref="", support_ref="", relation="none"):
    item = ws.store.load_entity(item_ref) if item_ref else None
    support = ws.store.load_entity(support_ref) if support_ref else None
    if item_ref and not item_here(ws, who, item) or support_ref and not support_here(ws, who, support):
        return None
    if action == "look" and not (item or support):
        return Offer(who, action, "", "", "none", ())
    if action == "inspect" and bool(item) != bool(support):
        pass
    elif action in ("open", "close") and support and not item and features.operable(support):
        pass
    elif action in ("place", "take") and item and relation in {"pinched", "moving", "fixed", "floor"}:
        if item.state not in ("here", "carried") or action == "place" and item.data.get("condition") == "broken":
            return None
        if support is None and relation != "floor":
            return None
        if relation in {"pinched", "moving"} and not features.operable(support):
            return None
    else:
        return None
    iv = (item.data["incarnation"], item.data["physical_item"]["revision"], item.state, item.owner) if item else ()
    sv = (support.data["incarnation"], support.data["physical_support"]["revision"],
          named_support(support)["position"]) if support else ()
    return Offer(who, action, item_ref, support_ref, relation, (iv, sv))


def refusal(action="withhold", reason="unavailable"):
    text = RULES["words"].get(reason) or folio_seal.RULES["notes"][reason]
    return dict(action=action, status="unresolved", reason=reason, item="", support="", relation="", source="", position="",
                text=text, moved=[])


def execute(ws, offer):
    op = operation.current()
    if not op or not offer or actor.current() is not ws.actor or not op.actor == ws.acting == offer.actor:
        return refusal()
    who = offer.actor
    ws.store.refresh_player(ws.player_of(who))
    current = prepare(ws, who, offer.action, offer.item, offer.support, offer.relation)
    if current != offer:
        return refusal(offer.action, "changed")
    item = ws.store.load_entity(offer.item) if offer.item else None
    support = ws.store.load_entity(offer.support) if offer.support else None
    base = dict(action=offer.action, status="achieved", item=offer.item, support=offer.support, relation="", position="", source="", moved=[])
    if offer.action == "look":
        return dict(base, text=inspect_site(ws, who))
    if offer.action == "inspect":
        if item:
            return base | whereabouts(ws.store, item) | dict(text=observed(ws.store, item))
        return dict(base, text=inspect_site(ws, who, support))
    if offer.action in ("open", "close"):
        setting = "open" if offer.action == "open" else "closed"
        notes = folio_seal.RULES["notes"]
        if named_support(support)["position"] == setting:
            return dict(base, status="no_change", text=notes["already_" + setting].format(label=label(support.name)))
        permit = registered_opening.Opening(support.ref, True, who, op.text, op.revision_seen)
        changed = features.change(ws, support, "opened" if setting == "open" else "closed", opening=permit)
        if not changed:
            return refusal(offer.action)
        event = op.result_facts["physical_motion"][-1]
        line = notes["opened" if setting == "open" else "closed"].format(object=objects.name_of(support.name))
        return dict(base, setting=setting, moved=event["moved"], text=" ".join(filter(None, (line, event["text"]))))
    previous = whereabouts(ws.store, item)
    if offer.action == "take":
        if item.state != "here" or (offer.relation, offer.support) != (previous["relation"], previous["support"]):
            return refusal("take", "wrong_source")
        if objects.take(ws.store, item, who, ws.minutes):
            return refusal("take")
        line = RULES["words"]["taken"].format(name=objects.name_of(item.name), source=previous["source"])
        row = ledger.add("carried", {"what": item.name}, ref=item.ref, say=line)
        operation.transfer(who, "in", item.name, row)
    else:
        if offer.relation == "pinched" and named_support(support)["position"] != "closed":
            return refusal("place", "apart")
        if (previous["relation"], previous["support"]) == (offer.relation, offer.support):
            return base | previous | dict(status="no_change", text=observed(ws.store, item))
        if item.state == "carried":
            objects.drop(ws.store, item, ws.player_of(who).location, ws.minutes)
            operation.transfer(who, "out", item.name)
        else:
            objects.displace(ws.store, item)
        objects._unmark(ws.store, item)
        item.data["part"] = support.data["physical_support"]["site"] if support else ws.player_of(who).spot
        _set(item, offer.relation, support)
        ws.store.save_entity(item)
        line = objects.O["marker_text"]["placed"].format(name=objects.name_of(item.name),
                                                       position=whereabouts(ws.store, item)["position"])
        ledger.add("left", {"what": item.name}, ref=item.ref, target=offer.support, say=line)
    return base | whereabouts(ws.store, item) | dict(text=line)
