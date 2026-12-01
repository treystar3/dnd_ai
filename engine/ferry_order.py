"""A maintained shore rope and its conditional release, on one enrolled ferry."""
from dataclasses import dataclass
from string import Formatter

from pydantic import BaseModel, ConfigDict, PositiveInt, ValidationError

from core import paths, yamlio
from core.models import Entity
from engine import actor, clock, features, objects, operation, public_identity


RULES = yamlio.safe_load((paths.BUNDLE / "data" / "rules" / "ferry_order.yaml").read_text(encoding="utf-8"))
CONDITIONS = ("until_aboard", "aboard_now", "next_board", "observe_board")


class _Rules(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_min_length=1)
    place: str
    ref: str
    name: str
    lit_after_dark: bool
    hold_minutes: PositiveInt
    passenger_slots: PositiveInt
    hands: PositiveInt
    rope_hands: PositiveInt
    tackle_hands: PositiveInt
    notes: dict[str, str]


def problems(raw=None):
    try:
        data = yamlio.row(_Rules, RULES if raw is None else raw)
    except ValidationError as exc:
        return [f"ferry_order.yaml {error['loc']}: {error['msg']}" for error in exc.errors()]
    issues = []
    if not max(data.rope_hands, data.tackle_hands) <= data.hands < data.rope_hands + data.tackle_hands:
        issues.append("rope and tackle must each be usable alone and compete for the same hands")
    expected = set("""held armed amended cancelled released released_on_admission condition_false boarded left launched moored
                      tackle_raised already_raised hands_occupied hand_unavailable tethered wrong_actor out_of_reach unavailable
                      order_changed no_order not_holding already_holding held_elsewhere target_changed already_aboard ashore
                      away_from_berth already_berthed aboard_holding aboard_cannot_hold ferry_full other_hold observed berthed
                      away rope_held rope_free aboard_self raised lowered deadline order_until_aboard order_next_board observation_unavailable
                      order_observe_board fulfilled expired interrupted""".split())
    if set(data.notes) != expected:
        issues.append("missing or unknown result text")
    for key, note in data.notes.items():
        fields = {"name"} if key.startswith("order_") and key != "order_changed" else {"minute"} if key == "deadline" else set()
        try:
            slots = [(f, s, c) for _, f, s, c in Formatter().parse(note) if f is not None]
            if {f for f, _, _ in slots} != fields or any(s or c for _, s, c in slots):
                issues.append(f"unexpected fields in {key}")
        except ValueError:
            issues.append(f"invalid template in {key}")
    return [f"ferry_order.yaml: {issue}" for issue in issues]


@dataclass(frozen=True)
class FerryOffer:
    property: str
    witnesses: tuple[str, ...]
    hands: int = 0
    minutes: int = 0


OFFERS = {
    "hold": FerryOffer("tethered", ("launch", "hoist"), RULES["rope_hands"]),
    "release": FerryOffer("rope_released", ("launch", "hoist")),
    "cancel": FerryOffer("order_cancelled", ("board", "inspect")),
    "amend": FerryOffer("order_amended", ("board", "inspect")),
    "board": FerryOffer("aboard", ("leave", "launch")),
    "leave": FerryOffer("ashore", ("board",)),
    "launch": FerryOffer("away_from_berth", ("board", "leave", "moor")),
    "moor": FerryOffer("berthed", ("board", "leave")),
    "hoist": FerryOffer("tackle_raised", ("inspect",), RULES["tackle_hands"]),
    "inspect": FerryOffer("ferry_observed", ("inspect",)),
}


@dataclass(frozen=True)
class FerryChoice:
    actor: str
    subject: str
    incarnation: int
    action: str
    version: int
    condition: str = ""
    target: str = ""
    target_face: str = ""
    target_name: str = ""


@dataclass(frozen=True)
class FerryResult:
    actor: str
    subject: str
    action: str
    status: str
    reason: str
    effects: tuple[str, ...] = ()
    witnesses: tuple[str, ...] = ()
    position: str = ""
    aboard: bool = False
    holding: bool = False
    tethered: bool = False
    tackle_raised: bool = False
    order_state: str = ""
    condition: str = ""
    target_name: str = ""
    deadline: int = 0
    event: int = 0
    minutes: int = 0
    occupied_hands: int = 0


def enroll(store, place=RULES["place"], *, ref=RULES["ref"]):
    with store.transaction():
        ferry = store.load_entity(ref)
        if ferry:
            if ferry.kind != "ferry" or ferry.place != place:
                raise ValueError("ferry identity already in use")
            return ferry
        if not place or not ref or at(store, place):
            raise ValueError("each berth needs a distinct ferry")
        ferry = Entity(ref=ref, kind="ferry", name=RULES["name"], place=place, state="berthed", pronoun="it",
                       data=dict(incarnation=store.next_object_incarnation(), passengers=[], holder="", sequence=0, raised=False))
        store.save_entity(ferry)
        return ferry


def at(store, place):
    rows = store.find_entities(kind="ferry", place=place) if place else []
    return rows[0] if len(rows) == 1 else None


def offshore(store, actor_id, place):
    ferry = at(store, place)
    return bool(ferry and ferry.state == "away" and actor_id in ferry.data["passengers"])


def _seat(store, cid):
    if cid:
        with store.character_rows(cid) as exists:
            if exists:
                return store.load_player()
    return None


def _at_quay(store, seat, ferry):
    return bool(seat and ferry and seat.location == ferry.place and features.at_entry(store, ferry.place, seat.spot))


def _visible(store, viewer, ferry):
    if not _at_quay(store, viewer, ferry):
        return {}
    cid = viewer.character.id
    result = {}
    for seat in store.characters():
        other = seat.character.id
        if not _at_quay(store, seat, ferry):
            continue
        if other != cid and not RULES["lit_after_dark"] and clock.is_dark(store.meta.minutes):
            continue
        if ferry.state == "away" and (cid in ferry.data["passengers"]) != (other in ferry.data["passengers"]):
            continue
        face = public_identity.visible_ref(seat, other)
        result[face] = (other, public_identity.display_name(seat, other, face))
    return result


def participants(store, viewer_id, ref):
    ferry = store.load_entity(ref)
    if not ferry or ferry.kind != "ferry":
        return {}
    return {face: name for face, (_, name) in _visible(store, _seat(store, viewer_id), ferry).items()}


def _order(store, cid):
    return store.load_entity(f"ferry_order:{cid}")


def _ends(store, ferry, order):
    if not order or ferry.data["holder"] != order.owner or order.links.get("ferry") != ferry.ref:
        return ""
    if store.meta.minutes >= order.deadline:
        return "expired"
    if not _at_quay(store, _seat(store, order.owner), ferry):
        return "interrupted"
    return ""


def _finish(store, ferry, order, state, event=0):
    order.state = state
    order.data["version"] += 1
    order.data["event"] = event
    order.deadline = 0
    ferry.data["holder"] = ""
    store.save_entity(order)
    store.save_entity(ferry)


def _reconcile(store, ferry):
    holder = ferry.data["holder"]
    if holder:
        order = _order(store, holder)
        if end := _ends(store, ferry, order):
            _finish(store, ferry, order, end)


def depart(store, actor_id, origin, destination, *, spot=""):
    """The same travel commit that removes a seat from the landing ends its physical attendance."""
    if origin == destination and features.at_entry(store, origin, spot):
        return
    if not (ferry := at(store, origin)):
        return
    if ferry.data["holder"] == actor_id:
        _finish(store, ferry, _order(store, actor_id), "interrupted")
    if actor_id in ferry.data["passengers"]:
        ferry.data["passengers"].remove(actor_id)
        store.save_entity(ferry)


def view(store, viewer_id, ref):
    ferry = store.load_entity(ref)
    if not ferry or ferry.kind != "ferry" or not _at_quay(store, _seat(store, viewer_id), ferry):
        return {}
    holder = ferry.data["holder"]
    current = _order(store, holder) if holder else None
    inactive = _ends(store, ferry, current)
    own = current if viewer_id == holder else _order(store, viewer_id)
    holding = bool(holder == viewer_id and not inactive)
    result = dict(position=ferry.state, holding=holding, tethered=bool(holder and not inactive),
                  aboard=viewer_id in ferry.data["passengers"], tackle_raised=ferry.data["raised"],
                  occupied_hands=RULES["rope_hands"] if holding else 0)
    if own and own.links["ferry"] == ref and own.data["incarnation"] == ferry.data["incarnation"]:
        state = inactive if viewer_id == holder and inactive else own.state
        result["order"] = dict(state=state, condition=own.data["condition"], target_name=own.data["target_name"],
                               version=own.data["version"], cursor=own.data["cursor"], event=own.data["event"],
                               deadline=own.deadline if holding else 0)
    return result


def prepare(ws, actor_id, ref, action, *, target="", condition=""):
    if actor.participant(ws, actor_id) is None or action not in OFFERS:
        return None
    ferry = ws.store.load_entity(ref)
    if not ferry or ferry.kind != "ferry" or not _at_quay(ws.store, _seat(ws.store, actor_id), ferry):
        return None
    if condition and (action not in {"hold", "amend"} or condition not in CONDITIONS or not target):
        return None
    if (target and not condition) or (action == "amend" and not condition):
        return None
    seat_id, name = "", ""
    if target:
        person = _visible(ws.store, _seat(ws.store, actor_id), ferry).get(target)
        if not person or person[0] == actor_id:
            return None
        seat_id, name = person
    order = _order(ws.store, actor_id)
    version = order.data["version"] if order else 0
    if order and (previous := ws.store.load_entity(order.links["ferry"])) and _ends(ws.store, previous, order):
        version += 1
    return FerryChoice(actor_id, ref, ferry.data["incarnation"], action, version,
                       condition, seat_id, target, name)


def _free_hands(store, cid, ferry):
    used = len(objects.carried(store, cid))
    if ferry.data["holder"] == cid:
        used += RULES["rope_hands"]
    return RULES["hands"] - used


def _hold(store, ferry, choice, order):
    who = choice.actor
    if choice.condition == "observe_board":
        return "unresolved", "observation_unavailable", ()
    if choice.action == "hold":
        if who in ferry.data["passengers"]:
            return "refused", "aboard_cannot_hold", ()
        if ferry.state != "berthed":
            return "refused", "away_from_berth", ()
        if ferry.data["holder"]:
            return "refused", "already_holding" if ferry.data["holder"] == who else "held_elsewhere", ()
        if order and order.links["ferry"] != ferry.ref:
            previous = store.load_entity(order.links["ferry"])
            if previous and previous.data["holder"] == who:
                return "refused", "other_hold", ()
        if _free_hands(store, who, ferry) < RULES["rope_hands"]:
            return "refused", "hand_unavailable", ()
    elif ferry.data["holder"] != who:
        return "refused", "not_holding", ()
    if choice.condition:
        visible = _visible(store, _seat(store, who), ferry).get(choice.target_face)
        if not visible or visible[0] != choice.target:
            return "refused", "target_changed", ()
    if order is None:
        order = Entity(ref=f"ferry_order:{who}", kind="ferry_order", owner=who, name=ferry.name,
                       data=dict(version=0))
    order.links["ferry"] = ferry.ref
    order.place = ferry.place
    # (c200) Admission and its event watermark share the same transaction as the occupied hand.
    order.data.update(incarnation=ferry.data["incarnation"], condition=choice.condition, target=choice.target,
                      target_name=choice.target_name, cursor=ferry.data["sequence"], event=0)
    order.data["version"] += 1
    if choice.action == "hold":
        order.deadline = store.meta.minutes + RULES["hold_minutes"]
    ferry.data["holder"] = who
    prop = OFFERS[choice.action].property
    if choice.condition in {"until_aboard", "aboard_now"} and choice.target in ferry.data["passengers"]:
        _finish(store, ferry, order, "fulfilled")
        return "achieved", "released_on_admission", (prop, "rope_released")
    order.state = "armed" if choice.condition else "held"
    reason = "amended" if choice.action == "amend" else order.state
    if choice.condition == "aboard_now":
        order.state = reason = "condition_false"
    store.save_entity(ferry)
    store.save_entity(order)
    effects = (prop, "release_armed") if order.state == "armed" else (prop,)
    return "achieved", reason, effects


@dataclass(frozen=True)
class _Boarding:
    sequence: int
    target: str
    holder: str
    version: int


def _consume_board(store, ferry, event):
    if not event.holder or ferry.data["holder"] != event.holder or ferry.data["sequence"] != event.sequence:
        return
    order = _order(store, event.holder)
    if (not order or order.state != "armed" or order.links["ferry"] != ferry.ref
            or order.data["incarnation"] != ferry.data["incarnation"] or order.data["version"] != event.version
            or event.sequence <= order.data["cursor"] or order.data["target"] != event.target):
        return
    # (c200) Co-location is not delivery of an observation to the waiting seat.
    if order.data["condition"] not in {"next_board", "until_aboard"}:
        return
    _finish(store, ferry, order, "fulfilled", event.sequence)


def _board(store, ferry, who):
    if who in ferry.data["passengers"]:
        return "no_change", "already_aboard", ()
    if ferry.state != "berthed":
        return "refused", "away_from_berth", ()
    if who == ferry.data["holder"]:
        return "refused", "aboard_holding", ()
    if len(ferry.data["passengers"]) >= RULES["passenger_slots"]:
        return "refused", "ferry_full", ()
    holder = ferry.data["holder"]
    order = _order(store, holder) if holder else None
    ferry.data["sequence"] += 1
    event = _Boarding(ferry.data["sequence"], who, holder, order.data["version"] if order else 0)
    ferry.data["passengers"].append(who)
    store.save_entity(ferry)
    # (c200) A crash before release also rolls back boarding, so no committed event can strand its order.
    _consume_board(store, ferry, event)
    return "achieved", "boarded", ("aboard",)


def _apply(store, ferry, choice):
    action, who = choice.action, choice.actor
    order = _order(store, who)
    if action in {"hold", "release", "amend", "cancel"}:
        if order and order.links["ferry"] != ferry.ref and (other := store.load_entity(order.links["ferry"])):
            _reconcile(store, other)
            order = _order(store, who)
        if choice.version != (order.data["version"] if order else 0):
            return "refused", "order_changed", ()
        if action in {"hold", "amend"}:
            return _hold(store, ferry, choice, order)
        if ferry.data["holder"] != who:
            return "refused", "not_holding", ()
        if action == "release":
            _finish(store, ferry, order, "released")
            return "achieved", "released", ("rope_released",)
        if order.state != "armed":
            return "refused", "no_order", ()
        order.state = "cancelled"
        order.data["version"] += 1
        store.save_entity(order)
        return "achieved", "cancelled", ("order_cancelled",)
    if action == "inspect":
        return "achieved", "observed", ("ferry_observed",)
    if action == "board":
        return _board(store, ferry, who)
    if action == "hoist":
        if ferry.state != "berthed" and who not in ferry.data["passengers"]:
            return "refused", "away_from_berth", ()
        if _free_hands(store, who, ferry) < RULES["tackle_hands"]:
            return "refused", "hands_occupied", ()
        if ferry.data["raised"]:
            return "no_change", "already_raised", ()
        ferry.data["raised"] = True
        reason = "tackle_raised"
    else:
        if who not in ferry.data["passengers"]:
            return "refused", "ashore", ()
        if action == "moor":
            if ferry.state == "berthed":
                return "no_change", "already_berthed", ()
            ferry.state, reason = "berthed", "moored"
        elif ferry.state != "berthed":
            return "refused", "away_from_berth", ()
        elif action == "launch":
            if ferry.data["holder"]:
                return "refused", "tethered", ()
            ferry.state, reason = "away", "launched"
        else:
            ferry.data["passengers"].remove(who)
            reason = "left"
    store.save_entity(ferry)
    return "achieved", reason, (OFFERS[action].property,)


def execute(ws, actor_id, choice):
    op = operation.current()
    action, ref = choice.action, choice.subject
    if not op or actor.current() is not ws.actor or op.actor != actor_id or choice.actor != actor_id:
        return FerryResult(actor_id, ref, action, "refused", "wrong_actor")
    ferry = ws.store.load_entity(ref)
    if (not ferry or ferry.kind != "ferry" or ferry.data["incarnation"] != choice.incarnation
            or not _at_quay(ws.store, _seat(ws.store, actor_id), ferry)):
        return FerryResult(actor_id, ref, action, "refused", "out_of_reach")
    if (action not in OFFERS or (choice.condition and (action not in {"hold", "amend"} or choice.condition not in CONDITIONS
                                                       or not choice.target or choice.target == actor_id))
            or (not choice.condition and (choice.target or action == "amend"))):
        return FerryResult(actor_id, ref, action, "refused", "unavailable")
    _reconcile(ws.store, ferry)
    status, reason, effects = _apply(ws.store, ferry, choice)
    visible = view(ws.store, actor_id, ref)
    order = visible.pop("order", {})
    return FerryResult(actor_id, ref, action, status, reason, effects, OFFERS[action].witnesses if effects else (),
                       **visible, order_state=order.get("state", ""), condition=order.get("condition", ""),
                       target_name=order.get("target_name", ""), deadline=order.get("deadline", 0), event=order.get("event", 0))


def render(result):
    notes = RULES["notes"]
    lines = [notes[result.reason]]
    if result.action == "inspect" and result.status == "achieved":
        lines.extend((notes[result.position], notes["rope_held" if result.tethered else "rope_free"],
                      notes["raised" if result.tackle_raised else "lowered"]))
        if result.aboard:
            lines.append(notes["aboard_self"])
        if result.order_state in {"fulfilled", "expired", "interrupted"}:
            lines.append(notes[result.order_state])
    if result.holding and (result.action == "inspect" or result.status == "achieved"):
        if result.order_state == "armed":
            lines.append(notes["order_" + result.condition].format(name=result.target_name))
        lines.append(notes["deadline"].format(minute=result.deadline))
    return " ".join(lines)
