"""(c313) A saved item and the next item made after a reopen must keep distinct IDs."""
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, asked, folio_seal, holding, inventory, items, streams


def custody(game):
    by_id = defaultdict(list)
    for actor in game.store.characters():
        char = actor.character
        for where, stock in (("pack", char.inventory), ("worn", char.equipment.values()), ("box", actor.stash)):
            for it in stock:
                by_id[it.uid].append((char.id, where, it.name))
    for place in game.store.list_places():
        for it in inventory.ground_items(game.store.load_place(place), game.store.meta.minutes):
            by_id[it.uid].append((place, "ground", it.name))
    return by_id


class ReopenedItemIds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = simlib.Stub("warrior", 7)
        simlib.install(cls.reader)
        simlib.quiet_console()

    def setUp(self):
        self.game = simlib.campaign("reopened_item_ids_c313", seed=7, location="willowmead")
        self.addCleanup(self.game.close)

    def test_new_campaign_keeps_its_original_stream(self):
        self.assertEqual(self.game.store.meta.steps, 0)
        self.assertEqual(streams.key(), streams.UNSEEDED)
        self.game.reopen(opening=False)
        self.assertEqual(streams.key(), streams.UNSEEDED)

    def look(self):
        scene = self.game.scene
        steps = self.game.store.meta.steps
        self.reader.plan = [dict(kind="look")]
        scene.play("I look around.")
        self.assertFalse(scene.last_crash, scene.last_failure)
        self.assertEqual(self.game.store.meta.steps, steps + 1)

    def mint(self, base, opening):
        scene = self.game.reopen(opening=opening)
        actor = scene.player_of(scene.acting)
        step = self.game.store.meta.steps
        item = items.make(base)
        actor.character.inventory.append(item)
        self.game.store.save_player(actor, scene.acting)
        print("saved", base, item.uid, "key", streams.key(), "input count", step, "->", self.game.store.meta.steps)
        return item.uid

    def two_opens(self, *, advance=False, opening=False):
        self.game.scene.opening()
        simlib.notes_seen(self.game.scene)
        self.look()
        initial = custody(self.game)
        self.assertTrue(all(len(rows) == 1 for rows in initial.values()), initial)
        first = self.mint("boots", opening)
        if advance:
            self.look()
        second = self.mint("ring", opening)
        self.game.reopen(opening=False)
        final = custody(self.game)
        collisions = {uid: rows for uid, rows in final.items() if len(rows) > 1}
        print("reopened", "distinct IDs", len(final), "conflicts", collisions)
        self.assertEqual(sum(map(len, final.values())), sum(map(len, initial.values())) + 2)
        self.assertIn(first, final)
        self.assertIn(second, final)
        self.assertNotEqual(first, second, collisions)
        self.assertFalse(collisions)

    def test_another_input_must_not_restart_the_same_item_ids(self):
        self.two_opens(advance=True)

    def test_saving_between_opens_must_not_reuse_an_id_without_another_input(self):
        self.two_opens()

    def test_world_opening_must_not_reissue_an_id_already_in_the_pack(self):
        self.two_opens(opening=True)

    def test_retried_operation_redraws_past_the_same_collision_and_reuses_its_rolled_back_id(self):
        scene = self.game.scene
        attempts = []

        def attempt(op):
            player = scene.player_of(scene.acting)
            boots = items.make("boots")
            attempts.append(boots.uid)
            player.character.inventory.append(boots)
            scene.store.save_player(player, scene.acting)
            return asked.call("c313", "retry", lambda: True, outside=True)

        with actor.bind(scene.actor):
            player = scene.player_of(scene.acting)
            saved = inventory.make_good("rope")
            snap = streams.snapshot()
            saved.uid, free, following = (streams.new_id(10) for _ in range(3))
            streams.restore(snap)
            player.stash.append(saved)
            scene.store.save_player(player, scene.acting)
            op, done = scene.asked_operation("test:c313", "Retry the same operation", attempt)
            self.assertEqual((op.state, done), ("committed", True))
            self.assertEqual(attempts, [free, free])
            self.assertEqual(streams.new_id(10), following)
        self.game.reopen(opening=False)
        self.assertEqual(len(custody(self.game)[free]), 1)
        self.assertEqual(len(custody(self.game)[saved.uid]), 1)

    def test_goods_skip_every_other_saved_characters_pack_equipment_and_stash(self):
        guest = self.game.store.load_player().model_copy(deep=True)
        guest.character.id = "visitor"
        guest.character.inventory = [inventory.make_good("wine")]
        guest.stash = [inventory.make_good("torch")]
        worn = next(iter(guest.character.equipment.values()))
        worn.uid = "guest-worn"
        self.game.store.save_player(guest, guest.character.id)
        self.game.reopen(opening=False)
        ids = [guest.character.inventory[0].uid, worn.uid, guest.stash[0].uid, "free"]
        with patch.object(streams, "new_id", side_effect=ids) as draw:
            self.assertEqual(inventory.make_good("rope").uid, "free")
            self.assertEqual(draw.call_count, 4)

    def test_a_remote_ground_lot_blocks_raw_material_but_expired_ground_does_not(self):
        game = self.game
        state = game.store.load_place("parth")
        now = game.store.meta.minutes
        lost, kept = inventory.make_good("rope"), inventory.make_good("torch")
        inventory.leave_on_ground(state, kept, now)
        state.ground.append(dict(item=lost.model_dump(), minute=now - 1440 * inventory.RULES["ground_days"]))
        game.store.save_place(state)
        game.reopen(opening=False)
        self.assertNotIn("parth", {p.location for p in game.store.characters()})
        with patch.object(streams, "new_id", side_effect=[kept.uid, lost.uid]):
            self.assertEqual(items.make_raw("copper").uid, lost.uid)
        self.assertEqual(game.store.load_place("parth").ground, state.ground)

    def two_seats(self):
        game = self.game
        host = game.reopen(opening=False)
        visitor = game.store.load_player()
        visitor.character.id = "visitor"
        visitor.character.equipment = {}
        game.store.save_player(visitor, "visitor")
        return host, game.session.scene(game.catalog, visitor)

    def test_each_live_scene_sees_the_other_characters_unsaved_items(self):
        host, guest = self.two_seats()
        first, second = inventory.make_good("torch"), inventory.make_good("wine")
        host.player_of(host.acting).stash.append(first)
        guest.player_of(guest.acting).character.inventory.append(second)
        with actor.bind(guest.actor), patch.object(streams, "new_id", side_effect=[first.uid, "free"]):
            self.assertEqual(items.make("ring").uid, "free")
        with actor.bind(host.actor), patch.object(streams, "new_id", side_effect=[second.uid, "free"]):
            self.assertEqual(items.make("boots").uid, "free")

    def give_guest_boots(self, guest):
        visitor = guest.player_of(guest.acting)
        with actor.bind(guest.actor):
            boots = items.make("boots")
            visitor.character.inventory.append(boots)
            guest.store.save_player(visitor, guest.acting)
        return boots

    def check_both_kept(self, rope, boots):
        self.game.reopen(opening=False)
        saved = custody(self.game)
        self.assertEqual(saved[rope.uid], [("player", "box", rope.name)])
        self.assertEqual(saved[boots.uid], [("visitor", "pack", boots.name)])

    def test_an_unsaved_removal_cannot_release_a_saved_id_to_another_character(self):
        host, guest = self.two_seats()
        player = host.player_of(host.acting)
        with actor.bind(host.actor):
            rope = inventory.make_good("rope")
            player.stash.append(rope)
            host.store.save_player(player, host.acting)
            player.stash.remove(rope)
        boots = self.give_guest_boots(guest)
        self.check_both_kept(rope, boots)

    def test_an_unrelated_save_cannot_hide_a_pending_item_that_survives_refresh(self):
        host, guest = self.two_seats()
        player = host.player_of(host.acting)
        with actor.bind(host.actor):
            rope = inventory.make_good("rope")
            player.stash.append(rope)
        other = host.store.load_player(host.acting)
        other.character.coins += 1
        host.store.save_player(other, host.acting)
        boots = self.give_guest_boots(guest)
        host.store.refresh_player(player)
        host.store.save_player(player, host.acting)
        self.check_both_kept(rope, boots)

    def test_an_older_scene_cannot_hide_a_newly_saved_lot_or_reserve_a_name_as_an_id(self):
        scene = self.game.scene
        newer = scene.store.load_player()
        lot = inventory.make_good("wine")
        lot.name = "123456789a"
        newer.stash.append(lot)
        scene.store.save_player(newer)
        with patch.object(streams, "new_id", side_effect=[lot.uid, lot.name]):
            self.assertEqual(inventory.make_good("torch").uid, lot.name)

    def test_held_now_includes_the_live_pack_but_does_not_remember_a_removed_lot(self):
        scene = self.game.scene
        player = scene.player_of(scene.acting)
        pack = player.character.inventory
        original = inventory.make_good("torch")
        pack.append(original)
        with patch.object(streams, "new_id", side_effect=[original.uid, "free", original.uid]):
            self.assertEqual(items.make("ring").uid, "free")
            pack.remove(original)
            self.assertEqual(inventory.make_good("wine").uid, original.uid)
        pack.append(original)
        scene.store.save_player(player)
        pack.remove(original)
        scene.store.save_player(player)
        with patch.object(streams, "new_id", side_effect=[original.uid]):
            self.assertEqual(items.make("boots").uid, original.uid)

    def test_a_closed_campaign_does_not_block_another_campaigns_first_draw(self):
        game = self.game
        old = inventory.make_good("wine")
        game.player.stash.append(old)
        game.store.save_player(game.player)
        game.close()
        self.assertEqual(simlib.residue(), {})
        other = simlib.campaign("reopened_item_ids_c313_other", seed=7)
        self.addCleanup(other.close)
        with patch.object(streams, "new_id", side_effect=[old.uid]):
            self.assertEqual(items.make("boots").uid, old.uid)

    def test_folio_material_cannot_reuse_a_sixteen_digit_id_in_the_box(self):
        scene = self.game.scene
        player = scene.player_of(scene.acting)
        held = inventory.make_good("torch").model_copy(update={"uid": "a" * 16})
        player.stash.append(held)
        scene.store.save_player(player, scene.acting)
        with patch.object(streams, "new_id", side_effect=[held.uid, "b" * 16, "c" * 16]) as draw:
            self.assertTrue(folio_seal.stock(scene, scene.acting))
        self.assertEqual([it.uid for it in player.character.inventory[-2:]], ["b" * 16, "c" * 16])
        self.assertEqual([call.args[0] for call in draw.call_args_list], [16] * 3)

    def test_new_stack_and_both_split_paths_skip_ids_outside_their_source_and_destination(self):
        game = self.game
        held = inventory.make_good("wine")
        game.player.stash.append(held)
        game.store.save_player(game.player)
        for path in ("add", "take", "move"):
            lot = inventory.make_good("torch", 3)
            with self.subTest(path=path), patch.object(streams, "new_id", side_effect=[held.uid, lot.uid, "free"]):
                if path == "add":
                    bag = []
                    inventory.add(bag, lot, 1)
                    new = bag[0]
                elif path == "take":
                    new = inventory.take_item([lot], lot, 1)
                else:
                    new, = inventory.move_lots([lot], [], lot.uid, 1, 1)
                self.assertEqual(new.uid, "free")

    def test_drop_replacing_a_duplicate_ground_id_cannot_reuse_a_stashed_id(self):
        scene = self.game.scene
        player = scene.player_of(scene.acting)
        lot, held = inventory.make_good("torch"), inventory.make_good("wine")
        player.character.inventory = [lot]
        player.stash = [held]
        scene.store.save_player(player)
        place = scene.store.load_place(player.location)
        inventory.leave_on_ground(place, lot, scene.minutes)
        scene.store.save_place(place)
        with actor.bind(scene.actor), scene.store.character_rows(scene.acting):
            ref, = holding.reach(scene, scene.acting, ("pack",))
            with scene.operation("test:c313", "Drop a lot") as op:
                with patch.object(streams, "new_id", side_effect=[held.uid, "free"]):
                    transfer = holding.move(scene, scene.acting, ref, "ground")
            self.assertEqual(op.state, "committed", op.failure)
            self.assertEqual(transfer.credits[0].id, "free")

    def test_free_draw_and_following_dice_are_unchanged(self):
        snap = streams.snapshot()
        expected = streams.new_id(10), streams.new_id(10), streams.new_id(10, stream="lot_splits")
        streams.restore(snap)
        lot = inventory.make_good("rope", 2)
        cut = inventory.take_item([lot], lot, 1)
        self.assertEqual((lot.uid, streams.new_id(10), cut.uid), expected)


if __name__ == "__main__":
    unittest.main()
