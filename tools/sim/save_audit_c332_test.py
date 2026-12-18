"""(c332) Exercise the offline audit only on databases built here."""
import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine import items, money
from storage import campaign, playerstable

PRIVATE = "private-canary"
KIT = money.to_smallest(**items.RULES["starting_coins"])


class SaveAudit(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / f"{PRIVATE} #1"
        self.path.mkdir()
        self.file = self.path / campaign.DB_NAME
        self.db = sqlite3.connect(self.file, isolation_level=None)
        self.addCleanup(self.db.close)
        self.db.executescript(campaign.SCHEMA_V1)
        self.put("campaign", {"minutes": 100000, "name": PRIVATE})

    def put(self, key, row):
        self.db.execute("INSERT INTO kv VALUES (?, ?)", (key, json.dumps(row)))

    def run_audit(self, expected=0):
        def hashes():
            return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.path.iterdir()}
        before = hashes()
        cmd = [sys.executable, "-B", str(ROOT / "tools/save_audit.py"), str(self.path)]
        run = subprocess.run(cmd, text=True, capture_output=True)
        self.assertNotIn(PRIVATE, run.stdout + run.stderr)
        self.assertEqual(run.returncode, expected, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(before, hashes())
        self.assertEqual(result["sha256_before"], before)
        self.assertEqual(result["sha256_after"], before)
        return result

    def test_wal_multiplayer_placements_quest_scope_and_receipt_owners(self):
        self.db.executescript(campaign.SCHEMA_V3 + playerstable.DDL)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA wal_autocheckpoint=0")
        key = dict(id=PRIVATE, kind="quest")
        char = dict(id="a", kit_given=True, coins=KIT-7, key_items=[key, key],
                    inventory=[dict(uid=u) for u in ("x", "x", "x", "expired", PRIVATE)])
        other = dict(id="b", kit_given=True, coins=KIT+6, key_items=[key], equipment={"hand": dict(uid=PRIVATE)})
        for slot, body in [("player", char), ("b", other)]:
            self.db.execute("INSERT INTO players VALUES (?, '', ?)", (slot, json.dumps(dict(character=body))))
        piles = [dict(minute=0, item=dict(uid="expired")), dict(minute=100000, item=dict(uid=PRIVATE))]
        self.db.execute("INSERT INTO places VALUES ('hill', ?)", (json.dumps(dict(ground=piles)),))
        self.db.execute("INSERT INTO npcs (id,json) VALUES ('npc','{}')")
        for owner, pos in [("npc", {}), ("a", {}), (PRIVATE, {"relation": "fixed", "support": "pin"})]:
            self.db.execute("INSERT INTO entities (ref, kind, state, owner, place, json) VALUES "
                            "(?, 'object', 'carried', ?, 'hill', ?)", (owner, owner, json.dumps(dict(data=dict(physical_item=pos)))))
        rows = [dict(of="a", kind="paid", why="price", amount=7), dict(of="b", kind="received", why="sale", amount=7),
                dict(of="b", kind="received", why="price", amount=99)]
        self.put("operations", dict(revision=1, ops=[dict(revision=1, id="op", rows=rows, text=PRIVATE)]))
        self.assertGreater((self.path / "campaign.db-wal").stat().st_size, 0)
        counts = self.run_audit()["counts"]
        self.assertEqual(counts["duplicate_item_ids"], 2)
        self.assertEqual(counts["extra_item_rows"], 4)
        self.assertEqual(counts["multiple_locations"], 2)
        self.assertEqual(counts["conflicting_placements"], 1)
        self.assertEqual(counts["duplicate_quest_keys"], 1)
        self.assertEqual(counts["missing_holders"], 1)
        self.assertEqual(counts["unexplained_purses"], 1)
        self.assertEqual(counts["uncheckable_purses"], 0)

    def test_pre_entities_save_and_truncated_history(self):
        self.db.execute("PRAGMA user_version=5")
        self.put("player", dict(character=dict(id="a", coins=KIT, kit_given=True, inventory=[dict(uid="one")])))
        self.put("operations", dict(revision=50, ops=[dict(id="last", revision=50, rows=[])]))
        counts = self.run_audit()["counts"]
        self.assertEqual(counts["uncheckable_purses"], 1)
        self.assertFalse(any(counts[k] for k in ("duplicate_item_ids", "multiple_locations", "duplicate_quest_keys",
                                                "missing_holders", "unexplained_purses")))

    def test_distinct_makers_and_old_unattributed_payments(self):
        self.db.execute("PRAGMA user_version=16")
        self.db.executescript(campaign.SCHEMA_V3 + playerstable.DDL)
        self.db.execute("INSERT INTO npcs (id,json) VALUES ('maker','{}')")
        orders = [dict(npc=npc, item=dict(uid="shared")) for npc in ("maker", "missing")]
        self.put("player", dict(character=dict(kit_given=True, coins=KIT-50), commissions=orders))
        self.put("operations", dict(revision=1, ops=[dict(id="old", revision=1, rows=[dict(kind="paid", amount=50)])]))
        counts = self.run_audit()["counts"]
        self.assertEqual((counts["multiple_locations"], counts["missing_holders"]), (1, 1))
        self.assertEqual((counts["unexplained_purses"], counts["uncheckable_purses"]), (0, 1))

    def test_bad_purse_cannot_hide_a_duplicate(self):
        self.put("player", dict(character=dict(id="a", coins=PRIVATE, inventory=[dict(uid="x")]*2)))
        self.put("operations", dict(revision=0, ops=[]))
        counts = self.run_audit()["counts"]
        self.assertEqual((counts["duplicate_item_ids"], counts["invalid_purses"], counts["uncheckable_purses"]), (1, 1, 1))

    def test_broken_ledger_cannot_hide_quest_keys(self):
        key = dict(id="token", kind="quest")
        self.put("player", dict(character=dict(key_items=[key, key])))
        self.put("operations", dict(revision=1, ops=[dict(revision=1, id="bad")]))
        counts = self.run_audit()["counts"]
        self.assertEqual((counts["duplicate_quest_keys"], counts["uncheckable_purses"]), (1, 1))

    def test_unreadable_does_not_mean_clean(self):
        self.db.execute("UPDATE kv SET json=?", (PRIVATE,))
        report = self.run_audit(expected=2)
        self.assertIsNone(report["counts"])


if __name__ == "__main__":
    unittest.main()
