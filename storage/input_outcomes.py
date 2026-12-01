"""(c138) A character's recent input receipts, committed on the host's game connection."""

import hashlib
import json
import time
from contextlib import contextmanager
from datetime import timedelta


SCHEMA = (
    """CREATE TABLE IF NOT EXISTS input_outcomes (
           character_id TEXT NOT NULL, request_id TEXT NOT NULL, digest TEXT NOT NULL,
           state TEXT NOT NULL, updated REAL NOT NULL, operations TEXT NOT NULL DEFAULT '[]',
           PRIMARY KEY (character_id, request_id))""",
    """CREATE UNIQUE INDEX IF NOT EXISTS input_outcomes_pending ON input_outcomes(character_id)
           WHERE state IN ('reserved', 'running')""",
    """CREATE INDEX IF NOT EXISTS input_outcomes_history ON input_outcomes(character_id, updated)""",
)


def install(store) -> None:
    for statement in SCHEMA:
        store.execute(statement)


def _limits():
    from engine.operation import RETENTION
    return RETENTION["input_outcomes"], timedelta(days=RETENTION["input_outcome_days"]).total_seconds()


def _digest(payload: str | dict) -> str:
    if isinstance(payload, dict):
        # (c138) A structured pane choice and the same characters typed as dialogue have distinct receipts.
        return hashlib.sha256(b"\xff" + json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return hashlib.sha256(payload.encode("utf-8", "surrogatepass")).hexdigest()


def _receipt(row) -> dict:
    character, request, state, operations = row
    operations = json.loads(operations)
    private = bool(operations and operations[0] == {"local_only": True})
    return {"character_id": character, "request_id": request, "state": state,
            "operations": operations[1:] if private else operations, "local_only": private}


class InputOutcomes:
    def __init__(self, store):
        self.store = store
        self._listener = None

    @contextmanager
    def observe(self, receive):
        previous, self._listener = self._listener, receive
        try:
            yield
        finally:
            self._listener = previous

    def published(self, character_id: str, request_id: str) -> None:
        receive = self._listener
        if receive is None:
            return
        from engine import crashlog
        # (c139) Only the game owner reads back a commit, releasing the store before updating the screen.
        with crashlog.carried("publishing an input receipt"):
            row = self.get(character_id, request_id)
            if row is not None:
                receive(row, _limits()[0])

    @contextmanager
    def _separate_write(self):
        with self.store._lock:
            if self.store._depth:
                raise RuntimeError("an input receipt needs its own transaction")
            with self.store.transaction(), self.store.exempt():
                yield self.store._db

    def _prune(self, db, actor: str, now: float) -> None:
        keep, age = _limits()
        db.execute("""DELETE FROM input_outcomes WHERE character_id = ? AND state NOT IN ('reserved', 'running')
                      AND updated < ?""", (actor, now - age))
        db.execute("""DELETE FROM input_outcomes WHERE rowid IN (
                          SELECT rowid FROM input_outcomes WHERE character_id = ? AND state NOT IN ('reserved', 'running')
                          ORDER BY updated DESC, rowid DESC LIMIT -1 OFFSET ?)""", (actor, keep))

    def reserve(self, character_id: str, request_id: str, payload: str | dict, *, local_only: bool = False) -> str:
        digest = _digest(payload)
        now = time.time()
        with self._separate_write() as db:
            self._prune(db, character_id, now)
            found = db.execute("SELECT digest FROM input_outcomes WHERE character_id = ? AND request_id = ?",
                               (character_id, request_id)).fetchone()
            if found:
                return "duplicate" if found[0] == digest else "conflict"
            # (c139) Remember a host-only command's audience even if no operation commits before a crash.
            content = '[{"local_only":true}]' if local_only else '[]'
            written = db.execute("""INSERT INTO input_outcomes (character_id, request_id, digest, state, updated, operations)
                                    VALUES (?, ?, ?, 'reserved', ?, ?) ON CONFLICT DO NOTHING""",
                                 (character_id, request_id, digest, now, content))
            return "accepted" if written.rowcount else "busy"

    def start(self, character_id: str, request_id: str, payload: str | dict) -> bool:
        with self._separate_write() as db:
            started = bool(db.execute("""UPDATE input_outcomes SET state = 'running' WHERE character_id = ? AND request_id = ?
                                         AND digest = ? AND state = 'reserved'""", (character_id, request_id, _digest(payload))).rowcount)
        if started:
            self.published(character_id, request_id)
        return started

    def progress(self, character_id: str, request_id: str, op, *, world: bool) -> None:
        from engine import operation
        with self.store._lock:
            if not self.store._depth or not self.store._in_operation:
                raise RuntimeError("an input's effects belong in its game operation's transaction")
            stood = operation.stood(op)
            own = not world and op.actor == character_id
            effect = {"id": op.id, "kind": op.kind, "world": world, "rows": op.rows, "stood": stood,
                      "undone": op.undone, "did": op.did if stood else [], "result": op.result_note if own else "",
                      "result_facts": op.result_facts if own else {}}
            if own and op.purchase:
                effect["purchase"] = op.purchase
            if own and op.purchase_authority:
                effect["purchase_authority"] = op.purchase_authority
            written = self.store._db.execute("""UPDATE input_outcomes SET operations = json_insert(operations, '$[#]', json(?))
                                                 WHERE character_id = ? AND request_id = ? AND state = 'running'""",
                                             (json.dumps(effect, ensure_ascii=False), character_id, request_id))
            if not written.rowcount:
                raise RuntimeError("no running input owns this operation")

    def finish(self, character_id: str, request_id: str, state: str) -> bool:
        if state not in ("complete", "partial", "failed", "interrupted"):
            raise ValueError("unknown input outcome")
        now = time.time()
        with self._separate_write() as db:
            written = db.execute("""UPDATE input_outcomes SET state = ?, updated = ? WHERE character_id = ? AND request_id = ?
                                    AND state IN ('reserved', 'running')""", (state, now, character_id, request_id))
            if written.rowcount:
                self._prune(db, character_id, now)
        if written.rowcount:
            self.published(character_id, request_id)
        return bool(written.rowcount)

    def reconcile(self) -> None:
        """An exclusive game host has opened the campaign; an unfinished input is never played again."""
        now = time.time()
        with self._separate_write() as db:
            actors = db.execute("SELECT DISTINCT character_id FROM input_outcomes").fetchall()
            db.execute("UPDATE input_outcomes SET state = 'interrupted', updated = ? WHERE state IN ('reserved', 'running')", (now,))
            for actor, in actors:
                self._prune(db, actor, now)

    def get(self, character_id: str, request_id: str) -> dict | None:
        _, age = _limits()
        with self.store._lock:
            row = self.store._db.execute("""SELECT character_id, request_id, state, operations FROM input_outcomes
                                            WHERE character_id = ? AND request_id = ? AND
                                            (state IN ('reserved', 'running') OR updated >= ?)""",
                                         (character_id, request_id, time.time() - age)).fetchone()
            return _receipt(row) if row else None

    def recent(self, character_id: str) -> list[dict]:
        keep, age = _limits()
        with self.store._lock:
            rows = self.store._db.execute("""SELECT character_id, request_id, state, operations FROM input_outcomes
                                             WHERE character_id = ? AND (state IN ('reserved', 'running') OR updated >= ?)
                                             ORDER BY rowid DESC LIMIT ?""", (character_id, time.time() - age, keep + 1))
            return [_receipt(row) for row in rows]

    def recent_characters(self) -> list[str]:
        _, age = _limits()
        with self.store._lock:
            rows = self.store._db.execute("""SELECT DISTINCT character_id FROM input_outcomes WHERE
                                             state IN ('reserved', 'running') OR updated >= ?""", (time.time() - age,))
            return [row[0] for row in rows]
