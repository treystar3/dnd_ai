"""Observe actual SQLite row transitions during one enrolled operation (c182)."""
from contextlib import contextmanager

from storage.campaign import JOURNAL_CHECK


class WriteSet:
    def __init__(self, db):
        self.columns = {}
        self.rows = {}
        self.active = False
        self.overflow = False
        db.create_function("watch_material", 0, lambda: self.active)
        db.create_function("material_row", -1, self._write)
        tables = db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
        for (table,) in tables:
            definition = db.execute(f'PRAGMA table_info("{table}")').fetchall()
            columns = [r[1] for r in definition]
            keys = [columns.index(r[1]) for r in sorted(definition, key=lambda r: r[5]) if r[5]]
            if not keys:
                raise ValueError(f"material record needs a stable key: {table}")
            self.columns[table] = columns, keys
            for verb, versions in (("insert", ("NEW",)), ("update", ("OLD", "NEW")), ("delete", ("OLD",))):
                args = ", ".join(f'{v}."{c}"' for v in versions for c in columns)
                db.execute(f"""CREATE TEMP TRIGGER "material_{table}_{verb}" AFTER {verb} ON main."{table}"
                               WHEN watch_material() BEGIN SELECT material_row('{table}', '{verb}', {args}); END""")

    def _write(self, table, verb, *values):
        if len(self.rows) > JOURNAL_CHECK * 2:
            self.overflow = True
            return
        columns, keys = self.columns[table]
        old = values[:len(columns)] if verb != "insert" else None
        new = values[-len(columns):] if verb != "delete" else None
        if old == new:
            return
        if old:
            self._set(table, tuple(old[i] for i in keys), old, None)
        if new:
            self._set(table, tuple(new[i] for i in keys), None, new)

    def _set(self, table, key, before, after):
        subject = (table, *key)
        original = self.rows.get(subject, (before,))[0]
        if original == after:
            self.rows.pop(subject, None)
        else:
            self.rows[subject] = (original, after)

    def changes(self):
        for subject, (old, new) in self.rows.items():
            columns, _ = self.columns[subject[0]]
            yield subject, (dict(zip(columns, old)) if old else None), (dict(zip(columns, new)) if new else None)


@contextmanager
def observe(store, enabled):
    if not enabled:
        yield None
        return
    # (c182) Connection-local triggers see subscribers and raw SQL without retaining campaign history.
    with store._lock:
        if getattr(store, "_material_observer", None) is None:
            store._material_observer = WriteSet(store._db)
        observer = store._material_observer
        recursive = store._db.execute("PRAGMA recursive_triggers").fetchone()[0]
        if not recursive:
            store._db.execute("PRAGMA recursive_triggers=ON")
        observer.active = True
        observer.overflow = False
        try:
            yield observer
        finally:
            observer.active = False
            observer.rows.clear()
            if not recursive:
                store._db.execute("PRAGMA recursive_triggers=OFF")
