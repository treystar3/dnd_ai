"""(c329) A scene cannot commit a guest's operation through another character's row."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, asked
from storage.campaign import StalePlayer


class GuestOperation(unittest.TestCase):
    def setUp(self):
        game = self.game = simlib.campaign("guest_operation_c329", seed=43, location="trading_square")
        self.addCleanup(game.close)
        host = self.host = game.scene
        self.store = game.store
        guest = simlib.stood_beside(host, "erlen")
        del host.player_of
        self.store.save_player(guest, "erlen")
        self.guest = game.session.scene(game.catalog, self.store.load_player("erlen"))
        self.before = self.rows()

    def rows(self):
        return self.game.store.player_text("player"), self.game.store.player_text("erlen")

    def check_refusal(self, op):
        self.assertEqual(self.game.store.load_player("player").character.id, "player", "operation replaced the host")
        self.assertEqual(self.rows(), self.before)
        self.assertEqual(op.state, "rolled_back")
        self.assertIn("row", op.failure)
        self.assertIsNone(self.game.store.find_operation(op.id))
        self.assertEqual(self.guest.acting, "erlen")

    def test_direct_guest_operation_cannot_overwrite_the_host(self):
        with self.guest.operation("fixture", "Change the guest's record") as op:
            self.guest.player_of("erlen").character.name = "Erlen"
        self.check_refusal(op)
        self.game.reopen(opening=False)
        self.assertEqual(self.rows(), self.before)

    def test_binding_the_actor_alone_cannot_commit_an_early_save_to_the_host(self):
        with actor.bind(self.guest.actor), self.guest.operation("fixture") as op:
            record = self.guest.player_of("erlen")
            record.character.name = "Changed in the body"
            self.store.save_player(record)
        self.check_refusal(op)

    def test_a_host_operation_cannot_overwrite_a_bound_guest(self):
        with self.store.character_rows("erlen") as present:
            self.assertTrue(present)
            with self.host.operation("fixture") as op:
                self.host.player_of(self.host.acting).character.name = "Changed in the body"
            self.assertEqual(self.store.active_player_slot, "erlen")
        self.assertEqual(self.host.acting, "player")
        self.check_refusal(op)

    def test_a_retry_cannot_resume_the_guest_operation_as_the_host(self):
        with self.guest.operation("fixture") as attempt:
            raise asked.NeedAnswer("fixture", lambda: None)
        self.assertEqual(attempt.state, "rolled_back")
        self.assertEqual(self.guest.acting, "erlen")
        with self.guest.operation("fixture") as retry:
            self.guest.player_of(self.guest.acting).character.name = "Retry"
        self.check_refusal(retry)

    def test_changing_the_id_in_the_body_cannot_redirect_rollback_to_the_host(self):
        with self.store.character_rows("erlen") as present:
            self.assertTrue(present)
            with self.guest.operation("fixture") as op:
                self.guest.player_of("erlen").character.id = "player"
        self.check_refusal(op)
        with self.guest.operation("fixture") as retry:
            self.guest.player_of(self.guest.acting).character.name = "Retry"
        self.check_refusal(retry)

    def test_an_unresolvable_guest_cannot_fall_back_to_the_host(self):
        changed = self.store.load_player("erlen")
        changed.character.id = "someone_else"
        self.store.save_player(changed, "erlen")
        before = self.rows()
        with self.assertRaises(StalePlayer):
            with self.guest.operation("fixture"):
                self.guest.player_of("erlen").character.id = "player"
        self.assertEqual(self.guest.acting, "erlen")
        self.assertEqual(self.rows(), before)

    def test_a_stale_binding_cannot_overwrite_the_replacement_character(self):
        with self.store.character_rows("erlen") as present:
            self.assertTrue(present)
            changed = self.store.load_player()
            changed.character.id = "someone_else"
            self.store.save_player(changed, "erlen")
            before = self.rows()
            with self.assertRaises(StalePlayer):
                with self.guest.operation("fixture"):
                    self.fail("the operation ran with a stale binding")
            self.assertEqual(self.rows(), before)

    def test_bound_guest_commits_only_its_own_record_and_survives_reopen(self):
        with self.store.character_rows("erlen") as present:
            self.assertTrue(present)
            with self.guest.operation("fixture") as op:
                self.guest.player_of("erlen").character.name = "Erlen"
        self.assertEqual(op.state, "committed", op.failure)
        self.game.reopen(opening=False)
        self.assertEqual(self.rows()[0], self.before[0])
        self.assertEqual(self.game.store.load_player("erlen").character.name, "Erlen")

    def test_renamed_primary_still_owns_the_first_slot(self):
        player = self.host.player_of(self.host.acting)
        player.character.id = "renamed"
        self.store.save_player(player)
        with self.host.operation("fixture") as op:
            player.character.name = "First"
        self.assertEqual(op.state, "committed", op.failure)
        self.assertEqual(self.store.load_player().character.name, "First")
        self.assertIsNone(self.store.player_text("renamed"))
        self.assertEqual(self.rows()[1], self.before[1])


if __name__ == "__main__":
    simlib.install(simlib.Stub("warrior", 43))
    simlib.quiet_console()
    unittest.main()
