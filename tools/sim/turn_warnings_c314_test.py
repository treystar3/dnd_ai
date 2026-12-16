"""(c314) A checked input answers for new faults while keeping earlier ones visible."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, inventory, purse
from tools import run_suite, turn_items, turn_purse
from tools.turn_state import TurnStateError, check_world


class Warnings(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.report = Path(folder.name) / "findings"
        env = patch.dict(os.environ, MERAVIA_CHECK_TURNS=str(self.report))
        env.start()
        self.addCleanup(env.stop)
        game = simlib.campaign("warnings_c314", seed=7, location="willowmead")
        self.addCleanup(game.close)
        self.ws, self.store = game.scene, game.store
        self.me = self.ws.player_of(self.ws.acting)

    def test_moving_a_duplicate_cannot_turn_it_into_a_new_fault(self):
        item = inventory.make_good("torch")
        self.me.character.inventory.append(item)
        self.me.stash.append(item.model_copy(deep=True))
        self.store.save_player(self.me)
        with check_world(self.ws):
            self.me.stash.append(self.me.character.inventory.pop())
            self.store.save_player(self.me)
        message = self.report.read_text(encoding="utf-8")
        self.assertIn("WARN ", message)
        self.assertIn("present before input", message)
        self.assertIn("twice in player stash", message)
        self.assertNotIn("FAIL ", message)

    def test_an_old_copy_cannot_excuse_an_extra_copy_or_a_different_duplicate(self):
        old, new = inventory.make_good("wine"), inventory.make_good("rope")
        self.me.stash = [old, old.model_copy(deep=True)]
        self.store.save_player(self.me)
        with check_world(self.ws):
            self.me.stash.extend([old.model_copy(deep=True), new, new.model_copy(deep=True)])
            self.store.save_player(self.me)
        lines = self.report.read_text(encoding="utf-8").splitlines()
        self.assertEqual([s.startswith("WARN ") for s in lines].count(True), 1)
        self.assertCountEqual([uid for s in lines if s.startswith("FAIL ") for uid in (old.uid, new.uid) if uid in s],
                              [old.uid, new.uid])

    def test_an_opening_gap_explained_by_the_live_purse_only_warns(self):
        self.me.character.coins += 40
        with actor.bind(self.ws.actor), check_world(self.ws):
            with self.ws.operation("test:c314", "A receipted gain"):
                purse.move(self.me.character, 5, "find", say="")
                self.store.save_player(self.me)
        message = self.report.read_text(encoding="utf-8")
        self.assertIn("during this input is +0 copper", message)
        self.assertIn("WARN ", message)
        self.assertNotIn("FAIL ", message)

    def test_a_staged_purse_cannot_hide_an_additional_unreceipted_change(self):
        self.me.character.coins -= 12
        with check_world(self.ws):
            self.me.character.coins += 8
            self.store.save_player(self.me)
        message = self.report.read_text(encoding="utf-8")
        self.assertIn("FAIL ", message)
        self.assertIn("first seen after input", message)
        self.assertIn("during this input is +8 copper", message)

    def test_unreadable_checks_cannot_be_downgraded_to_warnings(self):
        with patch.object(turn_purse, "start", side_effect=ValueError("unreadable")), \
                patch.object(turn_items, "item_problems", side_effect=[ValueError("unreadable"), ["bad closing lot"]]):
            with self.assertRaisesRegex(TurnStateError, "opening purses"):
                with check_world(self.ws, strict=True):
                    pass
        lines = self.report.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(s.startswith("FAIL ") for s in lines))

    def test_standalone_warning_cannot_abort_a_turn_or_mask_a_later_error(self):
        old = inventory.make_good("torch")
        self.me.stash = [old, old.model_copy(deep=True)]
        self.store.save_player(self.me)
        output = io.StringIO()
        with patch.dict(os.environ, MERAVIA_CHECK_TURNS="1"), redirect_stderr(output):
            with check_world(self.ws):
                pass
            self.assertIn("WARN ", output.getvalue())
            with self.assertRaisesRegex(TurnStateError, "first seen after input"):
                with check_world(self.ws):
                    self.me.stash.append(old.model_copy(deep=True))
                    self.store.save_player(self.me)

    def test_strict_replay_does_not_part_on_an_inherited_fault(self):
        from tools import rerun
        with patch.object(turn_items, "item_problems", return_value=["old lot"]):
            result = rerun.replay(rerun.golden("stub_party"))
        self.assertIsNone(result["parted"])
        self.assertEqual(result["matched"], result["of"])
        warnings = self.report.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(warnings), result["of"])
        self.assertTrue(all(row.startswith("WARN ") for row in warnings))


class SuiteReports(unittest.TestCase):
    def test_only_new_findings_fail_and_warning_totals_include_failed_scripts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests = root / "tools" / "sim"
            tests.mkdir(parents=True)
            out = root / "out"
            for name, rows in (("prior", ["WARN", "WARN"]), ("mixed", ["WARN", "FAIL"])):
                path = tests / f"{name}_test.py"
                reports = "".join(f"{kind} (c306) {name}, input 1, actor player: test lot\n" for kind in rows)
                path.write_text("import os, pathlib\npathlib.Path(os.environ['MERAVIA_CHECK_TURNS']).write_text("
                                + repr(reports) + ", encoding='utf-8')\n", encoding="utf-8")
            capture = io.StringIO()
            with redirect_stdout(capture):
                status = run_suite.main(["--outdir", str(out), "--only", "_test", "--no-record", "-j", "2"], root)
            text = capture.getvalue()
            self.assertEqual(status, 1)
            self.assertRegex(text, r"ok\s+prior_test\.py .*2 warnings")
            self.assertRegex(text, r"FAIL mixed_test\.py .*1 warning")
            self.assertIn("1/2 passed", text)
            self.assertIn("3 warnings", text)
            self.assertEqual((out / "prior_test.py.out").read_text(encoding="utf-8").count("WARN "), 2)
            self.assertIn("FAIL (c306)", (out / "mixed_test.py.out").read_text(encoding="utf-8"))


if __name__ == "__main__":
    simlib.install(simlib.Stub("warrior", 7))
    simlib.quiet_console()
    unittest.main()
