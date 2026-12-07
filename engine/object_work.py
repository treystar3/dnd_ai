"""Physical work binds a visible object once and uses the act writer's applied change as its proof (c155)."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import config
from engine import ledger, objects, operation


@dataclass(frozen=True)
class ObjectEffect:
    actor: str
    operation: str
    target_ref: str
    incarnation: int
    place: str
    before: str
    effect: str
    after: str


def candidates(ws, actor_id: str) -> list[dict]:
    if not config.LODGING_AGREEMENTS:
        return []
    place = ws.player_of(actor_id).location
    return [{"ref": e.ref, "name": e.name, "state": e.state, "place": place,
             "incarnation": e.data.get("incarnation", 0)}
            for e in objects.here(ws.store, place, ws.minutes)[:objects.O["per_place"]]]


def _broken_here(ws, actor_id, ref):
    if not config.LODGING_AGREEMENTS or not ref:
        return None
    e = ws.store.load_entity(ref)
    if (e and e.kind == "object" and e.place == ws.player_of(actor_id).location and e.state == "broken"
            and not objects._faded(e, ws.minutes)):
        return e
    return None


def bind(ws, actor_id: str, ref: str, *, observed_revision: int | None = None,
         observed_incarnation: int | None = None) -> dict | None:
    """Pin the instance in the offer's own operation. An unbound ref alone cannot survive an intervening write."""
    op = operation.current()
    if not op or (op.actor and op.actor != actor_id):
        return None
    e = _broken_here(ws, actor_id, ref)
    if e is None:
        return None
    incarnation = e.data.get("incarnation", 0)
    if observed_incarnation is not None and incarnation != observed_incarnation:
        return None
    if not incarnation:
        if observed_revision is not None and observed_revision != op.revision_seen:
            return None
        incarnation = e.data["incarnation"] = ws.store.next_object_incarnation()
        ws.store.save_entity(e)
    return {"kind": "change_object", "target_ref": ref, "incarnation": incarnation, "place": e.place,
            "name": e.name, "required_before": "broken", "required_effect": "mended", "required_after": "here",
            "qualifying_actor": actor_id}


def eligible(ws, actor_id: str, performance: dict) -> bool:
    e = _broken_here(ws, actor_id, performance.get("target_ref"))
    return bool(e and performance.get("qualifying_actor") == actor_id and performance.get("place") == e.place
                and e.data.get("incarnation") and e.data["incarnation"] == performance.get("incarnation")
                and (performance.get("required_before"), performance.get("required_effect"), performance.get("required_after"))
                == ("broken", "mended", "here"))


def _record(actor_id: str, e, before: str, effect: str) -> ObjectEffect | None:
    """Called by the writer after the lifecycle transition, before its operation can commit."""
    op = operation.current()
    incarnation = e.data.get("incarnation", 0)
    if not (config.LODGING_AGREEMENTS and op and incarnation and (not op.actor or op.actor == actor_id)):
        return None
    proof = ObjectEffect(actor_id, op.id, e.ref, incarnation, e.place, before, effect, e.state)
    ledger.add("changed", facts={"what": e.name}, ref=e.ref, object_effect=asdict(proof))
    return proof


def applied(evidence: ObjectEffect) -> bool:
    """Only an applied change in this operation can settle a promise."""
    op = operation.current()
    if not isinstance(evidence, ObjectEffect) or not op or evidence.operation != op.id:
        return False
    fields = asdict(evidence)
    return any(row.get("object_effect") == fields and row.get("op") == op.id for row in op.rows)
