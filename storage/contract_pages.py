"""Durable speech owed to a character other than the acting seat."""
import json

from engine.operation import RETENTION


def install(store):
    store.execute("""CREATE TABLE contract_pages (
        viewer TEXT NOT NULL, revision INTEGER NOT NULL, op_id TEXT NOT NULL,
        lines TEXT NOT NULL, PRIMARY KEY(viewer, revision), UNIQUE(viewer, op_id))""")


def has_room(store, viewers):
    for viewer in viewers:
        with store._lock:
            row = store._db.execute("SELECT COUNT(*) FROM contract_pages WHERE viewer=?", (viewer,)).fetchone()
        if row[0] >= RETENTION["contract_pages"]:
            return False
    return True


def save(store, op, pages):
    if not store._depth:
        raise RuntimeError("Witness pages belong to the writer's transaction")
    for viewer, lines in pages.items():
        if viewer != op.actor and lines:
            store.execute("INSERT INTO contract_pages(viewer,revision,op_id,lines) VALUES (?,?,?,?)",
                          (viewer, op.revision_seen + 1, op.id, json.dumps(lines, ensure_ascii=False)))


def pending(store, viewer):
    with store._lock:
        rows = store._db.execute("SELECT op_id,lines FROM contract_pages WHERE viewer=? ORDER BY revision", (viewer,)).fetchall()
    return [{"op_id": op_id, "lines": json.loads(lines)} for op_id, lines in rows]


def acknowledge(store, viewer, op_id):
    with store.transaction(), store.exempt():
        store.execute("DELETE FROM contract_pages WHERE viewer=? AND op_id=?", (viewer, op_id))
