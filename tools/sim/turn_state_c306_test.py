"""(c306) The suite and strict replays check committed state at the end of each player input."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from textwrap import dedent
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, combat, inventory
from scenes.combat_scene import CombatScene


class TurnBoundaries(unittest.TestCase):
    def setUp(self):
        self.report = tempfile.TemporaryDirectory()
        self.addCleanup(self.report.cleanup)
        self.failures = Path(self.report.name) / "faults.txt"
        env = patch.dict(os.environ, MERAVIA_CHECK_TURNS=str(self.failures))
        env.start()
        self.addCleanup(env.stop)
        self.game = simlib.campaign("state_check_c306", seed=24, location="guild_house")
        self.addCleanup(self.game.close)
        self.store, self.ws = self.game.store, self.game.scene

    def duplicate(self):
        me = self.ws.player_of(self.ws.acting)
        item = inventory.make_good("torch", 1).model_copy(update={"uid": "duplicate-c306"})
        me.character.inventory.append(item)
        self.store.save_player(me)
        place = self.store.load_place(me.location)
        inventory.leave_on_ground(place, item, self.ws.minutes)
        self.store.save_place(place)

    def test_typed_pane_and_direct_turn_report_corrupt_holdings(self):
        self.duplicate()
        for entry in (lambda: self.ws.play("I look around."), lambda: self.ws.play("#gear"),
                      lambda: self.ws.turn("I look around."), lambda: self.ws.command_input("#gear")):
            with self.subTest(entry=entry):
                self.failures.unlink(missing_ok=True)
                entry()
                report = self.failures.read_text(encoding="utf-8")
                self.assertIn("duplicate-c306", report)
                self.assertIn("present before input", report)

    def test_standalone_fight_turn_and_nested_turn(self):
        wolf = self.ws.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(wolf, 2, "normal", "e1", "wolf", "near")
        self.ws.combat = CombatScene.begin(self.ws, wolf, [foe], "A wolf approaches.")
        self.duplicate()
        self.ws.combat.turn("I guard.")
        self.assertIn("duplicate-c306", self.failures.read_text(encoding="utf-8"))
        self.failures.unlink(missing_ok=True)
        self.ws.play("I guard.")
        self.assertEqual(1, len(self.failures.read_text(encoding="utf-8").splitlines()))

    def test_standalone_fight_observes_a_live_pack_before_the_caller_saves(self):
        wolf = self.ws.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(wolf, 2, "normal", "e1", "wolf", "near")
        fight = CombatScene.begin(self.ws, wolf, [foe], "A wolf approaches.")
        me = self.ws.player_of(self.ws.acting)
        item = inventory.make_good("torch", 1).model_copy(update={"uid": "fight-live-c306"})
        with patch.object(fight, "act", side_effect=lambda *_: me.character.inventory.extend([item, item])):
            fight.turn("I use my torch.", forced=object())
        self.assertTrue(self.failures.exists(), "direct combat missed an unsaved duplicate")
        self.assertIn("first seen after input: item 'fight-live-c306'", self.failures.read_text(encoding="utf-8"))

    def test_legacy_line_and_pane_check_the_actors_current_holdings(self):
        me = self.ws.player_of(self.ws.acting)
        item = inventory.make_good("torch", 1).model_copy(update={"uid": "live-c306"})
        me.character.inventory.extend([item, item.model_copy(deep=True)])
        for entry in (lambda: self.ws.command("#gear"), lambda: self.ws.handle("I look around.")):
            self.failures.unlink(missing_ok=True)
            entry()
            self.assertTrue(self.failures.exists(), "raw input missed a duplicate in the live pack")
            self.assertIn("live-c306", self.failures.read_text(encoding="utf-8"))

    def test_explicit_input_and_interruption_keep_the_original_error(self):
        with self.assertRaisesRegex(RuntimeError, "interrupted") as caught:
            with self.ws.input("#gear", "command"):
                with self.ws.operation("command:gear"):
                    self.duplicate()
                raise RuntimeError("interrupted")
        self.assertTrue(self.failures.exists(), "interrupted input lost the saved state fault")
        self.assertIn("first seen after input", self.failures.read_text(encoding="utf-8"))
        self.assertIn("duplicate-c306", "\n".join(caught.exception.__notes__))
        self.failures.unlink()
        with self.ws.input("#gear", "command"):
            pass
        self.assertIn("present before input", self.failures.read_text(encoding="utf-8"))

    def test_explicit_test_input_can_leave_a_receipted_payment_for_its_caller_to_save(self):
        from engine import ledger, purse

        character = self.ws.player_of(self.ws.acting).character
        opening = character.coins
        with self.ws.input("#buy loaf", "command"):
            ledger.begin()
            purse.move(character, -5, "price", say="")
        self.assertEqual(character.coins, opening - 5)
        self.assertEqual(self.store.load_player().character.coins, opening)
        self.assertFalse(self.failures.exists(), "the standalone input correctly debited its live actor")

    def test_new_corruption_raises_immediately_in_a_standalone_test(self):
        with patch.dict(os.environ, MERAVIA_CHECK_TURNS="1"):
            with self.assertRaisesRegex(AssertionError, "first seen after input.*duplicate-c306"):
                with actor.check_turn(self.ws):
                    self.duplicate()

    def test_reordering_a_pack_preserves_fault_age_and_an_extra_copy_is_new(self):
        me = self.ws.player_of(self.ws.acting)
        item = inventory.make_good("torch", 1).model_copy(update={"uid": "reorder-c306"})
        me.character.inventory = [inventory.make_good("torch", 1), item, item.model_copy(deep=True)]
        self.store.save_player(me)
        with actor.check_turn(self.ws):
            me.character.inventory.pop(0)
            self.store.save_player(me)
        one = self.failures.read_text(encoding="utf-8")
        self.assertIn("present before input", one)
        self.assertNotIn("first seen after input", one)
        self.failures.unlink()
        with actor.check_turn(self.ws):
            me.character.inventory.append(item.model_copy(deep=True))
            self.store.save_player(me)
        extra = self.failures.read_text(encoding="utf-8")
        self.assertEqual(extra.count("present before input"), 1)
        self.assertEqual(extra.count("first seen after input"), 1)

    def test_game_starts_with_checks_disabled_outside_testing(self):
        with patch.dict(os.environ, MERAVIA_CHECK_TURNS=""):
            other = simlib.campaign("state_check_off_c306", seed=9)
            try:
                self.assertIsNone(getattr(other.store, "turn_check", None))
                self.assertIsNotNone(getattr(self.store, "turn_check", None))
            finally:
                other.close()

    def test_unreadable_purses_do_not_hide_items_or_replace_a_game_error(self):
        from tools import turn_purse

        with patch.object(turn_purse, "start", side_effect=ValueError("unreadable")):
            with self.assertRaisesRegex(RuntimeError, "original error") as caught:
                with actor.check_turn(self.ws):
                    self.duplicate()
                    raise RuntimeError("original error")
        report = self.failures.read_text(encoding="utf-8")
        self.assertIn("opening purses", report)
        self.assertIn("duplicate-c306", report)
        self.assertIn("opening purses", "\n".join(caught.exception.__notes__))


class RunnerChecks(unittest.TestCase):
    def test_suite_keeps_a_fault_when_the_child_catches_it(self):
        from tools import run_suite

        with tempfile.TemporaryDirectory() as tmp:
            here = Path(tmp)
            child = here / "swallowed_test.py"
            child.write_text(dedent("""\
                import simlib
                from engine import actor, inventory
                simlib.install(simlib.Stub("warrior", 2))
                simlib.quiet_console()
                game = simlib.campaign("c306_swallowed", seed=2)
                try:
                    ws = game.scene
                    player = ws.player_of(ws.acting)
                    item = inventory.make_good("torch", 1).model_copy(update={"uid": "caught-c306"})
                    try:
                        with actor.check_turn(ws):
                            player.character.inventory.extend([item, item.model_copy(deep=True)])
                            game.store.save_player(player)
                            ws.command_input("#gear")
                    except AssertionError:
                        pass
                finally:
                    game.close()
                """), encoding="utf-8")
            _, status, _ = run_suite.run_one(child, here, 60)
            self.assertNotEqual(0, status)
            output = (here / f"{child.name}.out").read_text(encoding="utf-8")
            self.assertIn("caught-c306", output)
            self.assertIn("Script status before state findings: 0", output)

    def test_strict_replay_checks_every_recorded_input_with_no_suite_switch(self):
        from tools import rerun, turn_items

        with patch.dict(os.environ, MERAVIA_CHECK_TURNS=""), \
                patch.object(turn_items, "item_problems", wraps=turn_items.item_problems) as checked:
            result = rerun.replay(rerun.golden("stub_party"))
        self.assertIsNone(result["parted"], result)
        self.assertEqual(result["of"], result["matched"])
        self.assertEqual(2 * result["of"], checked.call_count)

    def test_strict_replay_parts_on_new_invalid_state(self):
        from tools import rerun, turn_items

        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "faults.txt"
            with patch.dict(os.environ, MERAVIA_CHECK_TURNS=str(report)), \
                    patch.object(turn_items, "item_problems", side_effect=[[], ["impossible replay lot"]]):
                result = rerun.replay(rerun.golden("stub_party"))
            self.assertEqual(0, result["matched"])
            self.assertIn("impossible replay lot", result["parted"]["why"])
            self.assertIn("impossible replay lot", report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    stub = simlib.Stub("warrior", 24)
    stub.a_CombatIntent = lambda u, k: {"kind": "defend"}
    simlib.install(stub)
    simlib.quiet_console()
    unittest.main()
