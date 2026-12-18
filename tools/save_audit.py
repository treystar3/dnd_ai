"""(c332) python tools/save_audit.py COPY

Read a closed campaign copy (directory or database, with any SQLite sidecars).
Emit counts and SHA-256 digests only. Exit 2 if inspection or verification
failed. A purse difference assumes the normal kit and complete receipts.
"""
import hashlib
import json
import shutil
import sqlite3
import sys
import tempfile
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine import actor, items, money, quests
from storage import campaign, migrations, playerstable
from tools import turn_items, turn_purse


def _digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def _hashes(path):
    if path.is_dir():
        # (c332) A legacy directory's filenames may themselves contain player text.
        manifest = [(p.relative_to(path).as_posix(), _digest(p)) for p in sorted(path.rglob("*")) if p.is_file()]
        return {"directory": hashlib.sha256(json.dumps(manifest).encode()).hexdigest()}
    return {campaign.DB_NAME + ext: _digest(p) for ext in ("", "-wal", "-shm", "-journal")
            if (p := Path(str(path) + ext)).is_file()}


def _legacy_files(path, db):
    """Read the pre-SQLite layout into a private in-memory view of the relevant rows."""
    db.executescript(campaign.SCHEMA_V1 + campaign.SCHEMA_V3)
    for key in ("campaign", "player", "operations"):
        file = path / (key + ".json")
        if file.is_file():
            raw = file.read_text("utf-8")
            if key == "campaign":
                # (c332) Early directory saves omit the campaign clock's default value.
                raw = json.dumps({"minutes": 0, **json.loads(raw)})
            db.execute("INSERT INTO kv VALUES (?, ?)", (key, raw))
    for table in ("places", "npcs"):
        for file in (path / table).glob("*.json"):
            raw = file.read_text("utf-8")
            db.execute(f"INSERT INTO {table} (id, json) VALUES (?, ?)", (json.loads(raw)["id"], raw))


@contextmanager
def _reader(path):
    with ExitStack() as stack:
        def connect(uri):
            return stack.enter_context(closing(sqlite3.connect(uri, uri=True, isolation_level=None)))

        if path.is_dir():
            db = connect(":memory:")
            _legacy_files(path, db)
        else:
            journal = Path(str(path) + "-journal")
            if journal.exists() and journal.stat().st_size:
                raise ValueError("rollback journal")
            wal = Path(str(path) + "-wal")
            if wal.exists() and wal.stat().st_size:
                # (c332) Immutable SQLite ignores WAL. Let SQLite rebuild its shared index only in disposable space.
                copy = Path(stack.enter_context(tempfile.TemporaryDirectory())) / campaign.DB_NAME
                shutil.copyfile(path, copy)
                shutil.copyfile(wal, str(copy) + "-wal")
                db = connect(copy.as_uri() + "?mode=ro")
            else:
                db = connect(path.as_uri() + "?mode=ro&immutable=1")
            db.execute("PRAGMA query_only=ON")
            tables = {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if not {"kv", "places", "npcs"} <= tables or (version >= migrations.TABLED and "players" not in tables):
                raise ValueError("incomplete schema")
            if version < 9 and "entities" not in tables:
                # (c332) These saves predate entities. Supply the empty relation only in memory.
                memory = connect(":memory:")
                db.backup(memory)
                memory.executescript(campaign.SCHEMA_V3)
                db = memory
        db.execute("PRAGMA query_only=ON")
        meta = campaign.CampaignMeta(name="", seed=0, created="")
        store = campaign.CampaignStore(path.parent, meta, db)
        # (c332) The old row remains authoritative until the table migration completes.
        if store.version < migrations.TABLED and (store._kv_text(playerstable.KEY) is not None or
                                                 not db.execute("SELECT 1 FROM sqlite_master WHERE name='players'").fetchone()):
            store._players = playerstable.RowPlayers(store)
        yield store


def _items(store, players):
    quest_keys = set()
    actors = set()
    makers = {}
    missing = 0
    for who, player in players:
        actors.add(who)
        quest_keys.update((who, key.get("id")) for key in player["character"].get("key_items", []) if key.get("kind") == "quest")
        quest_keys.update((who, quests.parcel_id(q)) for q in player.get("quests", []) if q.get("kind") == "deliver")
        # (c332) Each commissioned lot waits at its own maker, even within one character's orders.
        for order in player.get("commissions", []):
            maker = order.get("npc")
            if not maker or not store.npc_exists(maker):
                missing += 1
            if maker and order.get("item"):
                makers.setdefault(order["item"].get("uid"), set()).add(maker)

    identities = {}
    problems = turn_items.item_problems(store, duplicate_ids=identities)
    repeated = set()
    several = set()
    keys = set()
    conflicts = set()
    extra = other = 0
    for problem in problems:
        if problem in identities:
            owner, uid = identities[problem]
            if owner is not None:
                keys.add((owner, uid))
            else:
                repeated.add(uid)
                extra += 1
                if problem.startswith(f"item {uid!r} occurs in both ") or len(makers.get(uid, ())) > 1:
                    several.add(uid)
        elif " is carried by missing holder " in problem or problem.endswith(" is carried without a holder"):
            missing += 1
        elif " is carried by " in problem and " and placed at " in problem:
            conflicts.add(problem.partition(" is carried by ")[0])
        elif problem.endswith(" and is marked in hand"):
            conflicts.add(problem.partition(" lies at ")[0])
        elif " is placed at both " in problem:
            conflicts.add(problem.partition(" is placed at both ")[0])
        else:
            other += 1

    # (c332) Cart owners and held stock's NPC links also identify physical custodians.
    for kind, owner, npc in store._db.execute(
            "SELECT kind, owner, json_extract(json, '$.links.npc') FROM entities "
            "WHERE kind='support_carrier' OR (kind='stock' AND state='held')"):
        if kind == "support_carrier":
            missing += owner not in actors
        else:
            missing += not npc or not store.npc_exists(npc)
    return dict(duplicate_item_ids=len(repeated), extra_item_rows=extra, multiple_locations=len(several) + len(conflicts),
                conflicting_placements=len(conflicts), duplicate_quest_keys=len(keys & quest_keys),
                other_duplicate_keys=len(keys - quest_keys), missing_holders=missing, other_item_issues=other)


def _purses(store, players):
    """Use the turn checker with the saved commits as one interval starting before revision 1."""
    coins = [player["character"].get("coins", 0) for _, player in players]
    invalid = sum(type(value) is not int or value < 0 for value in coins)
    counts = dict(unexplained_purses=0, uncheckable_purses=len(players), invalid_purses=invalid, invalid_receipts=0)
    if not players:
        return counts, "no characters"
    if invalid:
        return counts, "invalid balance"
    try:
        history = store._kv("operations")
    except json.JSONDecodeError:
        return counts, "invalid ledger"
    if history is None:
        return counts, "no ledger"
    if not isinstance(history, dict) or not isinstance(history.get("ops"), list) or type(history.get("revision")) is not int:
        return counts, "invalid ledger"
    ops = history["ops"]
    if any(not isinstance(op, dict) or not op.get("id") or type(op.get("revision")) is not int
           or not isinstance(op.get("rows"), list) or any(not isinstance(row, dict) for row in op["rows"]) for op in ops):
        return counts, "invalid ledger"
    if len(ops) != history["revision"] or any(op["revision"] != n for n, op in enumerate(ops, 1)):
        return counts, "incomplete history"
    # (c332) The one-purse rule postdates v16. Migrated saves can retain older payments without attribution.
    if 0 < store.version < migrations.TABLED or any(
            "amount" in row and row.get("kind") in ("paid", "received", "given") and "why" not in row and "of" not in row
            for op in ops for row in op["rows"]):
        return counts, "legacy receipts"
    kit = money.to_smallest(**items.RULES["starting_coins"])
    opening = {who: kit if player["character"].get("kit_given") else 0 for who, player in players}
    before = turn_purse.start(store, registers=actor.Registers())
    if len(opening) != len(players) or opening.keys() != before.balances.keys():
        return counts, "ambiguous character"
    before.balances = opening
    before.revision = 0
    commits = [SimpleNamespace(id=op["id"], state="committed", revision_seen=i) for i, op in enumerate(ops)]
    issues = turn_purse.purse_problems(store, before, line_ops=commits)
    gaps = sum(problem.startswith(f"purse {who!r} went from ") for problem in issues for who in opening)
    counts.update(unexplained_purses=gaps, uncheckable_purses=0, invalid_receipts=len(issues) - gaps)
    return counts, "standard opening assumed"


def audit(path):
    """Return one redacted report. Failure, including a changing snapshot, never means zero faults."""
    report = dict(counts=None, sha256_before=None, sha256_after=None)
    try:
        path = Path(path).resolve()
        if path.is_dir() and (path / campaign.DB_NAME).is_file():
            path /= campaign.DB_NAME
        if path.is_dir() and not (path / "campaign.json").is_file():
            raise FileNotFoundError
        report["sha256_before"] = _hashes(path)
        try:
            with _reader(path) as store:
                players = list(turn_items._characters(store, None))
                counts = _items(store, players)
                purses, history = _purses(store, players)
                report.update(schema=store.version, purse_history=history, counts=dict(
                    characters=len(players), **counts, **purses))
        finally:
            report["sha256_after"] = _hashes(path)
    except Exception as error:
        report.update(counts=None, error=type(error).__name__)
    if report["sha256_before"] != report["sha256_after"]:
        report.update(counts=None, error="changed")
    return report


if __name__ == "__main__":
    if sys.argv[1:] in (["-h"], ["--help"]):
        print(__doc__)
        sys.exit(0)
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/save_audit.py COPY")
    result = audit(sys.argv[1])
    print(json.dumps(result, sort_keys=True))
    sys.exit(2 if "error" in result else 0)
