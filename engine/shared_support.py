"""An enrolled support owns its capacity. Travelers and workers consult the same saved instance."""
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from string import Formatter

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, ValidationError

import config
from core import yamlio
from core.models import Entity, Item
from engine import inventory, operation


ROOT = Path(__file__).resolve().parent.parent
RULES = yamlio.safe_load((ROOT / "data" / "rules" / "shared_support.yaml").read_text(encoding="utf-8"))
CAPACITIES = ("closed", "light", "laden")
Capacity = Literal["closed", "light", "laden"]


class _Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_min_length=1)


class _Site(_Profile):
    ref: str
    name: str
    aliases: list[str] = Field(min_length=1)
    road: str
    fraction: float = Field(gt=0, lt=1)
    near: str
    far: str
    near_name: str
    far_name: str
    blocked: str


class _Recipe(_Profile):
    units: PositiveInt
    partial: Capacity
    success: Capacity


class _Travel(_Profile):
    crossed: str
    stayed: str
    loaded_cart: str
    empty_cart: str
    pack: str


class _Rules(_Profile):
    site: _Site
    travel: _Travel
    initial: Capacity
    heavy_goods: list[str] = Field(min_length=1)
    carrier_name: str
    carrier_slots: PositiveInt
    inspect_minutes: PositiveInt
    work_minutes: PositiveInt
    check: str
    material_tags: dict[str, str] = Field(min_length=1)
    recipes: dict[str, _Recipe]


def problems(raw, roads, places):
    from engine import checks, ruling
    try:
        data = yamlio.row(_Rules, raw)
    except ValidationError as exc:
        return [f"shared_support.yaml {'.'.join(map(str, error['loc']))}: {error['msg']}" for error in exc.errors()]
    issues = []
    slots = {"crossed": {"origin", "destination"}, "stayed": {"place"}, "loaded_cart": {"carrier", "place", "cargo"},
             "empty_cart": {"carrier", "place"}, "pack": {"cargo"}}
    for key, template in data.travel.model_dump().items():
        try:
            fields = [(field, spec, convert) for _, field, spec, convert in Formatter().parse(template) if field is not None]
            if {field for field, _, _ in fields} != slots[key] or any(spec or convert for _, spec, convert in fields):
                issues.append(f"unexpected fields in travel.{key}")
        except ValueError:
            issues.append(f"invalid template in travel.{key}")
    if data.site.road not in roads:
        issues.append("unknown road")
    banks = {data.site.near, data.site.far}
    if len(banks) != 2 or banks.intersection(places):
        issues.append("banks need two distinct, unused map IDs")
    if set(data.material_tags.values()) != set(data.recipes):
        issues.append("material tags must have matching recipes")
    if (set(data.material_tags) | set(data.heavy_goods)) - inventory.GOODS.keys():
        issues.append("unknown material or cargo good")
    if data.check not in checks.CHECKS + ruling.ATTRS:
        issues.append("unknown work check")
    if any(CAPACITIES.index(row.partial) > CAPACITIES.index(row.success) for row in data.recipes.values()):
        issues.append("partial work cannot achieve more than successful work")
    if any(row.units > inventory.GOODS[good].stack for good, tag in data.material_tags.items()
           if good in inventory.GOODS and (row := data.recipes.get(tag))):
        issues.append("recipe needs more than its bound lot can hold")
    return [f"shared_support.yaml: {issue}" for issue in issues]


def enroll(store, site_ref, near, far, *, name=None):
    """Assign one durable support to its two distinct bank locations."""
    if not config.SHARED_CONSEQUENCES:
        return None
    if not site_ref or not near or not far or near == far:
        raise ValueError("support requires distinct banks and a stable identity")
    with store.transaction():
        site = store.load_entity(site_ref)
        if site:
            if site.kind != "shared_support" or (site.data["near"], site.data["far"]) != (near, far):
                raise ValueError("support identity is already in use")
            return site
        for bank in (near, far):
            if store.load_entity(f"support_bank:{bank}"):
                raise ValueError("a bank already has a support")
        authored = RULES["site"]
        site = Entity(ref=site_ref, kind="shared_support", name=name or authored["name"], pronoun="it", place=near,
                      data=dict(near=near, far=far, aliases=list(authored["aliases"]), capacity=RULES["initial"],
                                incarnation=store.next_object_incarnation()))
        store.save_entity(site)
        for bank in (near, far):
            store.save_entity(Entity(ref=f"support_bank:{bank}", kind="support_bank", name=site.name, pronoun="it", place=bank,
                                     links={"support": site_ref}))
        return site


def site_at(store, place):
    bank = store.load_entity(f"support_bank:{place}")
    if bank and bank.kind == "support_bank" and bank.place == place:
        return store.load_entity(bank.links["support"])
    return None


def carrier_for(store, actor_id, place):
    if not actor_id or not place:
        return None
    rows = store.find_entities(kind="support_carrier", owner=actor_id, place=place)
    return rows[0] if len(rows) == 1 else None


def _participant(ws, actor_id):
    try:
        return ws.player_of(actor_id)
    except ValueError:
        return None


def bind_carrier(ws, actor_id, ref, lot_uid, count):
    """Enroll the driver's cart with a real selected pack lot in the same save transaction."""
    me = _participant(ws, actor_id)
    if me is None or not ws.store.versioned_actor_rows or not ref:
        return None
    with ws.store.transaction(), ws.store.character_rows(actor_id) as bound:
        if not bound:
            return None
        ws.store.refresh_player(me)
        existing = ws.store.load_entity(ref)
        if existing:
            if (existing.kind == "support_carrier" and existing.owner == actor_id
                    and existing.data["initial_load"] == [lot_uid, count]):
                return existing
            return None
        if ws.store.find_entities(kind="support_carrier", owner=actor_id):
            return None
        # (c198) A failed enrollment must preserve both the actor's live pack and its saved row.
        pack = [item.model_copy(deep=True) for item in me.character.inventory]
        moved = inventory.move_lots(pack, [], lot_uid, count, RULES["carrier_slots"], eligible_uids={lot_uid})
        if not moved:
            return None
        cart = Entity(ref=ref, kind="support_carrier", name=RULES["carrier_name"], pronoun="it", owner=actor_id, place=me.location,
                      data=dict(cargo=[lot.model_dump() for lot in moved], initial_load=[lot_uid, count],
                                incarnation=ws.store.next_object_incarnation()))
        ws.store.save_entity(cart)
        prior = me.character.inventory
        me.character.inventory = pack
        try:
            ws.store.save_player(me)
        except BaseException:
            me.character.inventory = prior
            raise
    return cart


@dataclass(frozen=True)
class Passage:
    admitted: bool
    reason: str
    subject: str
    incarnation: int
    origin: str
    destination: str
    required: str
    capacity: str
    carrier_ref: str
    heavy_lots: tuple[tuple[str, str, int], ...]


def crossing(ws, actor_id, site_ref, origin, destination):
    """Assess a planned leg. Load comes from the character and cart at their actual starting position."""
    site = ws.store.load_entity(site_ref) if site_ref else None
    refused = Passage(False, "wrong_route", site_ref, 0, origin, destination, "", "", "", ())
    me = _participant(ws, actor_id)
    if me is None:
        return replace(refused, reason="wrong_actor")
    if (not site or site.kind != "shared_support" or origin == destination
            or {origin, destination} != {site.data["near"], site.data["far"]}):
        return refused
    cart = carrier_for(ws.store, actor_id, me.location)
    heavy = [(actor_id, lot.uid, lot.quantity) for lot in me.character.inventory
             if lot.good in RULES["heavy_goods"] and lot.quantity > 0]
    if cart:
        for row in cart.data["cargo"]:
            lot = Item.model_validate(row)
            if lot.good in RULES["heavy_goods"] and lot.quantity > 0:
                heavy.append((cart.ref, lot.uid, lot.quantity))
    required = "laden" if heavy else "light"
    capacity = site.data["capacity"]
    admitted = CAPACITIES.index(required) <= CAPACITIES.index(capacity)
    return Passage(admitted, "supported" if admitted else "insufficient_support", site.ref, site.data["incarnation"],
                   origin, destination, required, capacity, cart.ref if cart else "", tuple(heavy))


def _record(actor_id, action, result):
    op = operation.current()
    if op and op.actor == actor_id:
        op.result_facts.setdefault("shared_support", []).append(dict(action=action, actor=actor_id, **asdict(result)))


def record_crossing(ws, actor_id, assessment):
    if _participant(ws, actor_id) is not None:
        _record(actor_id, "traverse", assessment)


def move_carrier(store, actor_id, origin, destination):
    """The travel writer calls this only for the displacement it actually committed."""
    if origin != destination:
        cart = carrier_for(store, actor_id, origin)
        if cart:
            cart.place = destination
            store.save_entity(cart)


def work_means(ws, actor_id):
    me = _participant(ws, actor_id)
    if me is None:
        return []
    return [dict(uid=lot.uid, name=lot.name, good=lot.good, quantity=lot.quantity, tag=RULES["material_tags"][lot.good])
            for lot in me.character.inventory if lot.good in RULES["material_tags"] and lot.quantity > 0]


@dataclass(frozen=True)
class WorkResult:
    mode: str
    subject: str
    status: str = "refused"
    reason: str = "out_of_reach"
    incarnation: int = 0
    capacity_before: str = ""
    capacity_after: str = ""
    minutes: int = 0
    lot_uid: str = ""
    material_name: str = ""
    quantity_before: int = 0
    quantity_after: int = 0
    quantity_spent: int = 0
    degree: str = ""


def apply_work(ws, actor_id, site_ref, mode, lot_uid="", *, incarnation, capacity_seen, material_seen=None):
    """Apply one read-bound physical act under the acting seat's existing operation transaction."""
    result = WorkResult(mode=mode, subject=site_ref)
    op = operation.current()
    me = _participant(ws, actor_id)
    if me is None or not op or op.actor != actor_id:
        return replace(result, reason="wrong_actor")
    site = site_at(ws.store, me.location)
    if site and site.ref == site_ref and site.kind == "shared_support":
        result = replace(result, incarnation=site.data["incarnation"])
        if mode in {"withhold", "unsupported", "unavailable", "inquiry", "recall"}:
            result = replace(result, status="answered" if mode == "recall" else "unresolved",
                             reason="recalled" if mode == "recall" else mode)
        elif incarnation != result.incarnation or capacity_seen != site.data["capacity"]:
            result = replace(result, status="unresolved", reason="site_changed")
        else:
            result = replace(result, capacity_before=capacity_seen, capacity_after=capacity_seen)
            if mode == "observe":
                result = replace(result, status="achieved", reason="observed", minutes=RULES["inspect_minutes"])
            elif mode == "observe_detail":
                result = replace(result, status="unresolved", reason="no_observation")
            elif mode == "reinforce":
                result = _reinforce(ws, actor_id, me.character, site, result, lot_uid, material_seen)
            else:
                result = replace(result, reason="unknown_method")
    if result.status in {"unresolved", "refused"}:
        # (c198) A withheld act has no observation of the footing to publish on its receipt.
        result = replace(result, capacity_before="", capacity_after="")
    if result.minutes:
        start = ws.minutes
        ws.advance(result.minutes, exert=mode == "reinforce")
        result = replace(result, minutes=ws.minutes - start)
    _record(actor_id, mode, result)
    return result


def _reinforce(ws, actor_id, character, site, result, lot_uid, material_seen):
    from engine import checks, ruling
    lot = next((item for item in character.inventory if item.uid == lot_uid), None)
    if not lot:
        return replace(result, status="unresolved", reason="missing_material")
    if (lot.good, lot.quantity) != material_seen:
        return replace(result, status="unresolved", reason="material_changed")
    tag = RULES["material_tags"].get(lot.good) if lot else None
    recipe = RULES["recipes"].get(tag)
    if not recipe or lot.quantity < recipe["units"]:
        return replace(result, reason="missing_material")
    result = replace(result, lot_uid=lot.uid, material_name=lot.name, quantity_before=lot.quantity, quantity_after=lot.quantity)
    if CAPACITIES.index(recipe["success"]) <= CAPACITIES.index(result.capacity_before):
        return replace(result, status="no_change", reason="at_material_limit")
    odds = ruling.odds(ws, actor_id, "attempt", {"check": RULES["check"]})
    degree, _ = checks.roll(odds, ws.rng, c=character)
    result = replace(result, degree=degree, minutes=RULES["work_minutes"])
    if degree == "failure":
        return replace(result, status="no_change", reason="check_failed")
    attainable = recipe["partial" if degree == "partial" else "success"]
    if CAPACITIES.index(attainable) <= CAPACITIES.index(result.capacity_before):
        return replace(result, status="no_change", reason="limited_support")
    spent = inventory.take_item(character.inventory, lot, recipe["units"], exact=True)
    if not spent:
        raise RuntimeError("selected work material changed inside its transaction")
    site.data["capacity"] = attainable
    ws.store.save_entity(site)
    quantity_after = next((item.quantity for item in character.inventory if item.uid == lot_uid), 0)
    if result.quantity_before - quantity_after != spent.quantity:
        raise RuntimeError("work cost disagrees with the selected lot")
    limited = attainable != CAPACITIES[-1]
    return replace(result, status="partial" if limited else "achieved", reason="limited_support" if limited else "reinforced",
                   capacity_after=site.data["capacity"], quantity_spent=spent.quantity, quantity_after=quantity_after)
