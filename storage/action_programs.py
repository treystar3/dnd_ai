"""Native results of an authorized declaration, addressed by seat, original request and occurrence."""
import hashlib
import json

from engine.operation import RETENTION


def digest(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def entity_stamps(store, terms):
    if not terms or terms.get("method") not in {"Place", "Take", "MoveClosure"}:
        return {}
    return {ref: digest(entity.model_dump(mode="json"))
            for ref in (terms.get("item"), terms.get("site")) if ref and (entity := store.load_entity(ref))}


def entity_changes(writes):
    def stamp(row):
        return digest(json.loads(row["json"])) if row else None
    return {key[1]: [stamp(before), stamp(after)] for key, before, after in writes.changes() if key[0] == "entities"}


def install(store):
    store.execute("""CREATE TABLE IF NOT EXISTS action_steps (
        actor TEXT NOT NULL, plan TEXT NOT NULL, ordinal INTEGER NOT NULL, revision INTEGER NOT NULL,
        native_op TEXT NOT NULL, outcome TEXT NOT NULL, PRIMARY KEY(actor, plan, ordinal),
        UNIQUE(native_op))""")
    store.execute("CREATE INDEX IF NOT EXISTS action_steps_history ON action_steps(actor, revision DESC)")


def steps(store, actor, plan):
    with store._lock:
        rows = store._db.execute("SELECT outcome FROM action_steps WHERE actor=? AND plan=? ORDER BY revision",
                                 (actor, plan)).fetchall()
    return [json.loads(row[0]) for row in rows]


def record(store, op, plan, ordinal, result):
    if not store._depth or not store._in_operation:
        raise RuntimeError("A step and its native writes must commit together")
    if result.get("terms") and result["terms"].get("method") in {"Place", "Take", "MoveClosure", "Ruling"}:
        result["entity_changes"] = entity_changes(store._material_observer)
    store.execute("INSERT INTO action_steps(actor,plan,ordinal,revision,native_op,outcome) VALUES (?,?,?,?,?,?)",
                  (op.actor, plan, ordinal, op.revision_seen + 1, op.id, json.dumps(result, ensure_ascii=False)))
    op.contract_step = (op.actor, plan, ordinal)


def prune(store, op):
    # (c209) A seat can have one resumable plan; prune only when a newly issued program replaces it.
    inactive = """actor=? AND plan IN (
        SELECT plan FROM action_steps WHERE actor=? GROUP BY plan ORDER BY MAX(revision) DESC LIMIT -1 OFFSET ?)"""
    args = (op.actor, op.actor, RETENTION["input_outcomes"])
    with store._lock:
        rows = store._db.execute("SELECT plan, ordinal FROM action_steps WHERE " + inactive, args)
        op.pruned_steps = {(op.actor, plan, ordinal) for plan, ordinal in rows}
        if op.pruned_steps:
            store.execute("DELETE FROM action_steps WHERE " + inactive, args)


def verify(op, receipt, writes):
    if "entity_changes" in receipt and receipt["entity_changes"] != entity_changes(writes):
        raise ValueError("A recorded entity changed after its authorized occurrence")
    expected = getattr(op, "contract_step", None)
    pending_deletes = set(getattr(op, "pruned_steps", ()))
    for key, before, after in writes.changes():
        if key[0] != "action_steps":
            continue
        identity = key[1:]
        if before and not after and identity in pending_deletes:
            pending_deletes.remove(identity)
        elif (not before and after and identity == expected and after["native_op"] == op.id
                and after["revision"] == op.revision_seen + 1 and json.loads(after["outcome"]) == receipt):
            expected = None
        else:
            raise ValueError("Saved step does not belong to the authorized occurrence")
    if expected is not None or pending_deletes:
        raise ValueError("Saved step history differs from the native operation")
