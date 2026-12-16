"""Closure and visible tamper evidence on an enrolled world object."""
from dataclasses import dataclass
from string import Formatter

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, ValidationError

from core import paths, yamlio
from core.models import Entity, Item
from engine import actor, features, ferry_order, inventory, items, objects, operation


RULES = yamlio.safe_load((paths.BUNDLE / "data" / "rules" / "folio_seal.yaml").read_text(encoding="utf-8"))
PROPERTIES = {"seal": "tamper_evidence", "decorate": "decoration", "open": "open", "close": "closed", "inspect": "seal_condition"}
WORK = {"seal", "decorate"}


class _Rules(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_min_length=1)
    fixture_name: str
    fixture_slug: str = Field(pattern=r"^[a-z0-9_]+$")
    work_minutes: PositiveInt
    units: dict[str, PositiveInt]
    material_names: dict[str, str]
    notes: dict[str, str]


def problems(raw=None):
    try:
        rule = yamlio.row(_Rules, RULES if raw is None else raw)
    except ValidationError as exc:
        return [f"folio_seal.yaml {error['loc']}: {error['msg']}" for error in exc.errors()]
    issues = []
    if rule.units != {"wax": 1, "hair": 1} or rule.material_names.keys() != rule.units.keys():
        issues.append("the two bound single items each supply one unit")
    with_object = {"sealed", "decorated", "opened", "opened_seal", "closed", "already_sealed", "already_decorated"}
    with_label = {"inspect_open", "inspect_closed", "already_open", "already_closed"}
    bare = {"none", "intact", "broken", "decoration", "needs_closing", "missing_material", "changed", "unavailable"}
    if rule.notes.keys() != with_object | with_label | bare:
        issues.append("missing or unknown result note")
    for key, template in rule.notes.items():
        fields = {"object"} if key in with_object else {"label"} if key in with_label else set()
        try:
            slots = [(field, spec, conv) for _, field, spec, conv in Formatter().parse(template) if field is not None]
            if {field for field, _, _ in slots} != fields or any(spec or conv for _, spec, conv in slots):
                issues.append(f"invalid fields in {key}")
        except ValueError:
            issues.append(f"invalid template in {key}")
    return [f"folio_seal.yaml: {issue}" for issue in issues]


def enroll(store, place, *, ref=None, name=None):
    """Attach a single durable closure to an existing instance, or create the named fixture."""
    ref = ref or f"object:{place}:{RULES['fixture_slug']}"
    with store.transaction():
        thing = store.load_entity(ref)
        if thing is None:
            thing = Entity(kind="object", state="here", pronoun="it", ref=ref, name=name or RULES["fixture_name"],
                           place=place, data={"made_by": "authored"})
        if thing.kind != "object":
            raise ValueError("closure requires a world object")
        if "closure" not in thing.data:
            if not thing.data.get("incarnation"):
                thing.data["incarnation"] = store.next_object_incarnation()
            thing.data["closure"] = dict(revision=0, position="closed", indicator="none", decorated=False)
            store.save_entity(thing)
        return thing


def _kit(actor_id):
    return f"folio_kit:{actor_id}"


def stock(ws, actor_id):
    """Grant the prototype's two real pack items at most once for this seat."""
    me = actor.participant(ws, actor_id)
    if me is None:
        return False
    store = ws.store
    with store.transaction(), store.character_rows(actor_id) as bound:
        if not bound or store.load_entity(_kit(actor_id)):
            return False
        store.refresh_player(me)
        if len(me.character.inventory) + len(RULES["units"]) > ws.pack_slots():
            return False
        pack = list(me.character.inventory)
        roles = {}
        for role, name in RULES["material_names"].items():
            item = Item(uid=items.new_uid(16, reserved=roles.values()), base="goods", name=name, quantity=RULES["units"][role])
            if store.load_entity(f"folio_material:{item.uid}"):
                raise ValueError("a material lot already has that identity")
            pack.append(item)
            roles[role] = item.uid
            store.save_entity(Entity(ref=f"folio_material:{item.uid}", kind="folio_material", name="", data={"role": role}))
        store.save_entity(Entity(ref=_kit(actor_id), kind="folio_kit", name="", owner=actor_id, data={"lots": roles}))
        prior = me.character.inventory
        me.character.inventory = pack
        try:
            store.save_player(me)
        except BaseException:
            me.character.inventory = prior
            raise
        return True


def enroll_fixture(ws, actor_id, place="parth"):
    """Opening a pilot campaign again preserves a moved or destroyed fixture and every spent lot."""
    if actor.participant(ws, actor_id) is None:
        return None
    store = ws.store
    with store.transaction():
        ref = f"object:{place}:{RULES['fixture_slug']}"
        marker = f"closure_fixture:{ref}"
        if not store.load_entity(marker):
            enroll(store, place, ref=ref)
            store.save_entity(Entity(ref=marker, kind="closure_fixture", name="", links={"subject": ref}))
        stock(ws, actor_id)
        return store.load_entity(ref)


def _ground(ws, actor_id, me):
    at_entry = features.at_entry(ws.store, me.location, me.spot)
    return [thing for thing in objects.here(ws.store, me.location, ws.minutes)
            if "closure" in thing.data and thing.state == "here" and thing.owner in ("", actor_id)
            and (thing.data["part"] == me.spot if thing.data.get("part") else at_entry)]


def _reachable(ws, actor_id):
    me = actor.participant(ws, actor_id)
    if me is None:
        return []
    carried = [thing for thing in objects.carried(ws.store, actor_id) if "closure" in thing.data]
    if ferry_order.offshore(ws.store, actor_id, me.location):
        return carried
    return _ground(ws, actor_id, me) + carried


def public(ws, actor_id):
    return [{"ref": e.ref, "name": e.name} for e in _reachable(ws, actor_id)]


def materials(ws, actor_id):
    me = actor.participant(ws, actor_id)
    if me is None:
        return []
    result = []
    for lot in me.character.inventory:
        if lot.good or lot.base != "goods" or lot.quantity != 1:
            continue
        # (c200) A legitimately transferred unit retains its role without exposing its previous holder.
        tag = ws.store.load_entity(f"folio_material:{lot.uid}")
        if tag and tag.kind == "folio_material":
            result.append(dict(uid=lot.uid, role=tag.data["role"], name=lot.name, quantity=lot.quantity))
    return result


@dataclass(frozen=True)
class Offer:
    actor: str
    subject: str
    action: str
    name: str
    incarnation: int
    revision: int
    place: str
    custody: str
    wax_uid: str
    hair_uid: str
    reason: str
    minutes: int

    @property
    def ready(self):
        return self.reason == "ready"


def _terms(ws, actor_id, thing, action, wax_uid, hair_uid):
    physical = thing.data["closure"]
    if action == "open" and physical["position"] == "open":
        return "already_open"
    if action == "close" and physical["position"] == "closed":
        return "already_closed"
    if action == "seal":
        if physical["position"] != "closed":
            return "needs_closing"
        if physical["indicator"] == "intact":
            return "already_sealed"
    if action == "decorate" and physical["decorated"]:
        return "already_decorated"
    if action in WORK:
        available = {(row["role"], row["uid"]) for row in materials(ws, actor_id)}
        if not {("wax", wax_uid), ("hair", hair_uid)} <= available:
            return "missing_material"
    return "ready"


def prepare(ws, actor_id, subject_ref, action, *, wax_uid="", hair_uid=""):
    if action not in PROPERTIES:
        return None
    thing = next((e for e in _reachable(ws, actor_id) if e.ref == subject_ref), None)
    if thing is None:
        return None
    reason = _terms(ws, actor_id, thing, action, wax_uid, hair_uid)
    minutes = RULES["work_minutes"] if action in WORK and reason == "ready" else 0
    return Offer(actor_id, thing.ref, action, thing.name, thing.data["incarnation"], thing.data["closure"]["revision"],
                 ws.player_of(actor_id).location, thing.state, wax_uid, hair_uid, reason, minutes)


def render(result):
    notes = RULES["notes"]
    reason = result["reason"]
    name = objects.name_of(result["name"])
    if reason == "inspected":
        pieces = [notes["inspect_" + result["closure"]], notes[result["indicator"]]]
        if result["decorated"]:
            pieces.append(notes["decoration"])
        template = " ".join(pieces)
    else:
        template = notes[reason]
    return template.format(object=name, label=name[:1].upper() + name[1:])


def _result(offer, reason, *, status="unresolved", state=None, spent=(), minutes=0):
    state = state or {}
    result = dict(status=status, reason=reason, action=offer.action, subject=offer.subject,
                  effects=[PROPERTIES[offer.action]] if status == "achieved" else [],
                  name=offer.name if state else "", closure=state.get("position"), indicator=state.get("indicator"),
                  decorated=state.get("decorated"), minutes=minutes, spent=list(spent))
    result["text"] = render(result)
    return result


def execute(ws, offer):
    """Revalidate a prior choice inside the spending actor's operation, even when the maker is gone."""
    op = operation.current()
    if not op or actor.current() is not ws.actor or ws.acting != offer.actor or op.actor != offer.actor:
        return _result(offer, "unavailable")
    me = ws.player_of(offer.actor)
    with ws.store.character_rows(offer.actor) as bound:
        if not bound:
            return _result(offer, "unavailable")
        ws.store.refresh_player(me)
        current = prepare(ws, offer.actor, offer.subject, offer.action, wax_uid=offer.wax_uid, hair_uid=offer.hair_uid)
        if current is None:
            return _result(offer, "unavailable")
        if current != offer:
            return _result(offer, "changed")
        thing = ws.store.load_entity(offer.subject)
        state = thing.data["closure"]
        if not offer.ready:
            if offer.reason.startswith("already_"):
                return _result(offer, offer.reason, status="no_change", state=state)
            return _result(offer, offer.reason)
        if offer.action == "inspect":
            return _result(offer, "inspected", status="achieved", state=state)
        spent = []
        if offer.action in WORK:
            for role, uid in (("wax", offer.wax_uid), ("hair", offer.hair_uid)):
                lot = next(item for item in me.character.inventory if item.uid == uid)
                paid = inventory.take_item(me.character.inventory, lot, RULES["units"][role], exact=True)
                if paid is None:
                    raise RuntimeError("a bound material changed within the operation")
                spent.append(dict(role=role, uid=uid, name=lot.name, quantity=paid.quantity))
        if offer.action == "seal":
            state["indicator"] = "intact"
            reason = "sealed"
        elif offer.action == "decorate":
            state["decorated"] = True
            reason = "decorated"
        elif offer.action == "open":
            state["position"] = "open"
            reason = "opened"
            if state["indicator"] == "intact":
                state["indicator"] = "broken"
                reason = "opened_seal"
        else:
            state["position"] = "closed"
            reason = "closed"
        # (c200) Reclosing cannot revive the authority of an offer made before the opening.
        state["revision"] += 1
        ws.store.save_entity(thing)
        before = ws.minutes
        if offer.minutes:
            ws.advance(offer.minutes)
        return _result(offer, reason, status="achieved", state=state, spent=spent, minutes=ws.minutes - before)
