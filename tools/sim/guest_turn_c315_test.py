"""(c315) A fight input can belong to a guest of the scene that holds the fight."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import combat, inventory
from scenes import combat_scene


class GuestTurn(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.report = Path(folder.name) / "findings"
        env = patch.dict(os.environ, MERAVIA_CHECK_TURNS=str(self.report))
        env.start()
        self.addCleanup(env.stop)
        game = simlib.campaign("guest_turn_c315", seed=24, location="guild_house")
        self.addCleanup(game.close)
        ws = self.ws = game.scene
        self.guest = simlib.stood_beside(ws, "second")
        self.guest.character.equipment = {}
        self.guest.character.inventory = []
        ws.store.save_player(self.guest, "second")
        real_service = combat_scene.service_of

        def two_fighters(scene, dice=None):
            service = real_service(scene, dice)
            service.characters = [scene.player_of(scene.acting).character, self.guest.character]
            return service

        service = patch.object(combat_scene, "service_of", two_fighters)
        service.start()
        self.addCleanup(service.stop)
        wolf = ws.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(wolf, 2, "normal", "e1", "wolf", "near")
        ws.combat = combat_scene.CombatScene.begin(ws, wolf, [foe], "A wolf approaches.")

    def test_a_guests_fight_input_is_not_blamed_on_the_host(self):
        ws = self.ws
        self.assertIn("second", ws.combat.fight.players)
        item = inventory.make_good("torch")
        self.guest.stash.extend([item, item.model_copy(deep=True)])
        ws.store.save_player(self.guest, "second")
        ws.combat.turn("I guard.", who="second")
        ws.combat.turn("I guard.")
        lines = self.report.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("actor second:", lines[0])
        self.assertIn("actor player:", lines[1])
        self.assertEqual(ws.acting, "player")

    def test_an_unsaved_guest_fault_cannot_escape_the_fight_check(self):
        item = inventory.make_good("rope")

        def act(intent, text, who):
            self.assertEqual(who, "second")
            self.ws.player_of(who).character.inventory.extend([item, item.model_copy(deep=True)])

        with patch.object(self.ws.combat, "act", act):
            self.ws.combat.turn("I guard.", forced=object(), who="second")
        self.assertTrue(self.report.exists(), "the checker missed the guest's live pack")
        message = self.report.read_text(encoding="utf-8")
        self.assertIn("actor second: first seen after input", message)
        self.assertIn("second pack", message)

    def test_a_stale_guest_cannot_hide_a_new_fault_saved_from_another_record(self):
        item = inventory.make_good("rope")
        coins = self.guest.character.coins

        def act(intent, text, who):
            saved = self.ws.store.load_player(who)
            saved.stash.extend([item, item.model_copy(deep=True)])
            saved.character.coins -= 3
            self.ws.store.save_player(saved, who)

        self.check_guest_faults(act)
        self.assertNotIn("live purse 'second'", self.report.read_text(encoding="utf-8"))
        self.assertEqual(self.guest.stash, [])
        self.assertEqual(self.guest.character.coins, coins)

    def test_a_departing_guest_cannot_take_the_live_evidence_with_them(self):
        item = inventory.make_good("torch")

        def act(intent, text, who):
            self.guest.stash.extend([item, item.model_copy(deep=True)])
            self.guest.character.coins -= 3
            del self.ws.player_of

        self.check_guest_faults(act)

    def test_a_separate_purse_write_cannot_mask_a_pending_guest_stash_change(self):
        item = inventory.make_good("torch")

        def act(intent, text, who):
            self.guest.stash.extend([item, item.model_copy(deep=True)])
            saved = self.ws.store.load_player(who)
            saved.character.coins -= 3
            self.ws.store.save_player(saved, who)

        self.check_guest_faults(act)
        self.assertEqual(self.ws.store.load_player("second").stash, [])

    def check_guest_faults(self, act):
        with patch.object(self.ws.combat, "act", act):
            self.ws.combat.turn("I guard.", forced=object(), who="second")
        self.assertTrue(self.report.exists(), "missing guest findings")
        message = self.report.read_text(encoding="utf-8")
        self.assertEqual(message.count("actor second: first seen after input"), 2, message)
        self.assertIn("second stash", message)
        self.assertIn("purse 'second'", message)
        self.assertIn("(-3)", message)


if __name__ == "__main__":
    stub = simlib.Stub("warrior", 24)
    stub.a_CombatIntent = lambda user, kwargs: {"kind": "defend"}
    simlib.install(stub)
    simlib.quiet_console()
    unittest.main()
