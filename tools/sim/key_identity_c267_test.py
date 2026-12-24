"""(c267) Physical key items keep distinct references across receipt, reopen and named discard."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.models import KeyItem
from engine import clock, holding, obligations, orenna, pulse, quests, reply
from llm.contracts import GiftProposal
from npc.models import NPC


class KeyIdentity(unittest.TestCase):
    def setUp(self):
        self.stub = simlib.Stub("warrior", 7)
        simlib.install(self.stub)
        self.page = simlib.quiet_console()
        self.game = simlib.campaign("key_identity_c267", seed=7, minutes=120, location="willowmead")
        self.addCleanup(self.game.close)
        self.ws = self.game.scene
        simlib.notes_seen(self.ws)
        self.who = self.ws.acting

    def gift(self, name, source, description):
        giver = NPC(id=source.lower(), name=source, people="human", role="guard", location="willowmead")
        gift = GiftProposal(name=name, description=description)
        self.assertIs(reply.gift(gift, "small_talk", self.ws.story_object), gift)
        with self.ws.operation("talk", f"I accept the {name}."):
            self.ws.receive_key_item(gift, giver)

    def reopen(self):
        self.ws = self.game.reopen(opening=False)
        return self.ws.player_of(self.who).character.key_items

    def theft(self, name, opens):
        records, save = self.ws.holder_record(None)
        records.append(dict(name=name, description="An iron token.", worth="little", opens=opens))
        with self.ws.operation("steal", f"I take the {name}."):
            save()
            loot = self.ws.find_loot(None, name, name)
            self.assertEqual((loot["mode"], loot["label"]), ("hidden", name))
            self.assertTrue(self.ws.take_loot(loot, None, self.ws.place.name))
            self.ws.store.save_player(self.ws.player_of(self.who))

    def discard(self, name, read=None):
        self.stub.plan = [{"kind": "discard", "item": read or name}]
        self.ws.play(f"I discard the {name}.")
        self.ws.play("yes")
        return [k.name for k in self.reopen()]

    def test_gifts_survive_and_resolve_as_separate_references(self):
        names = ["harbor seal", "harbor-seal"]
        sources = ["Rowan", "Mara"]
        descriptions = ["Admits passage at the gate.", "Admits passage at the quay."]
        for name, source, description in zip(names, sources, descriptions):
            self.gift(name, source, description)
            self.assertIn(("note", f"Key item received: {name}. {description}"), self.page)
        keys = self.reopen()
        self.assertEqual([(k.name, k.source, k.description) for k in keys], list(zip(names, sources, descriptions)))
        ids = [k.id for k in keys]
        found = holding.resolve(holding.reach(self.ws, self.who, ("key",)), "the harbor seal")
        self.assertEqual([found.ref.name, *(r.name for r in found.also)], names)
        with self.subTest("IDs after reopening"):
            self.assertEqual(ids[0], "harbor_seal")
            self.assertEqual(len(set(ids)), 2, ids)
        with self.subTest("refs after reopening"):
            self.assertNotEqual(found.ref, found.also[0])
        self.assertEqual(self.discard("harbor-seal"), ["harbor seal"])
        remaining, = self.ws.player_of(self.who).character.key_items
        self.assertEqual((remaining.id, remaining.source, remaining.description), (ids[0], sources[0], descriptions[0]))

    def test_exact_discard_in_reverse_order(self):
        self.gift("harbor-seal", "Mara", "The quay seal.")
        self.gift("harbor seal", "Rowan", "The gate seal.")
        self.assertEqual(self.discard("harbor seal"), ["harbor-seal"])

    def test_an_article_in_the_read_preserves_the_exact_discard(self):
        self.gift("harbor-seal", "Mara", "The quay seal.")
        self.gift("harbor seal", "Rowan", "The gate seal.")
        self.assertEqual(self.discard("harbor seal", read="the harbor seal"), ["harbor-seal"])

    def test_stolen_keys_share_the_allocator_with_gifts(self):
        self.gift("east latch", "Rowan", "A pass for the east door.")
        self.theft("east-latch", "east-door")
        keys = self.reopen()
        self.assertEqual([(k.name, k.opens) for k in keys], [("east latch", ""), ("east-latch", "east-door")])
        self.assertEqual(len({k.id for k in keys}), 2, [k.id for k in keys])

    def test_fixed_awards_preserve_the_earlier_named_tokens(self):
        self.gift("guild badge", "Rowan", "A badge from a former member.")
        self.gift("order_coin", "Mara", "A stamped token.")
        self.gift("quest deadbeef", "Rowan", "A marked envelope.")
        with self.ws.operation("test", "The guild and the order issue their tokens."):
            self.ws.give_badge("F")
            self.ws.give_badge("E")
            self.ws.give_order_coin()
            self.ws.give_order_coin()
            self.ws.store.save_player(self.ws.player_of(self.who))
        keys = self.reopen()
        self.assertEqual([k.name for k in keys], ["guild badge", "order_coin", "quest deadbeef",
                                                  "guild badge (rank E)", orenna.O["coin"]["name"]])
        self.assertEqual([k.id for k in keys[:3]], ["guild_badge", orenna.O["coin"]["id"], "quest_deadbeef"])
        self.assertEqual([k.source for k in keys[-2:]], ["the adventurers' guild", orenna.O["contact_name"]])
        self.assertEqual(len({k.id for k in keys}), len(keys))

    def test_promoting_a_badge_preserves_a_legacy_namesake(self):
        player = self.ws.player_of(self.who)
        old_badge = KeyItem(id="guild_badge", name="guild badge (rank F)", source="the adventurers' guild")
        souvenir = KeyItem(id="guild_badge", name="guild badge", source="Mara", description="A souvenir.")
        player.character.key_items = [old_badge, souvenir]
        self.ws.store.save_player(player)
        self.assertEqual(self.reopen(), [old_badge, souvenir])
        with self.ws.operation("test", "The guild promotes the character."):
            self.ws.give_badge("E")
        keys = self.reopen()
        self.assertEqual(keys[0], souvenir)
        self.assertEqual(keys[1].name, "guild badge (rank E)")
        self.assertNotEqual(keys[0].id, keys[1].id)

    def collision_job(self, personal=False, occupied=True):
        self.ws.enter("guild_house")
        player = self.ws.player_of(self.who)
        player.guild_rank = "F"
        issuer = self.ws.clerk_here()
        job = quests.delivery(self.ws.world, {"to_role": "guard", "item": "a sealed packet",
                              "description": "Papers for the watch."}, "willowmead", self.ws.minutes, guild=not personal)
        self.job_id = job["id"]
        original = KeyItem(id=f"quest_{self.job_id}", name="old token", source="Mara", description="A souvenir.")
        if occupied:
            player.character.key_items.append(original)
        self.ws.store.save_player(player)
        if personal:
            job.update(issuer=issuer.id, issuer_name=issuer.name)
            obligations.open_(self.game.store, "request", issuer.id, self.who, job["title"], self.ws.minutes, terms=job)
            self.ws.play(f"#boardrequest {issuer.id}")
        else:
            hall = self.ws.hall_here()
            state = self.game.store.load_place(hall)
            state.board, state.board_day = [job], clock.day(self.ws.minutes)
            self.game.store.save_place(state)
            self.ws.play(f"#boardaccept {self.job_id}")
        keys = self.reopen()
        if not occupied:
            self.assertEqual([(k.name, k.id) for k in keys], [("a sealed packet", original.id)])
            return original, issuer
        self.assertEqual([k.name for k in keys], ["old token", "a sealed packet"])
        self.assertEqual(keys[0], original)
        with self.subTest("unique parcel"):
            self.assertNotEqual(keys[0].id, keys[1].id)
        with self.subTest("custody"):
            self.assertIsNone(self.ws.delivery_for(keys[0], self.who))
            delivery = self.ws.delivery_for(keys[1], self.who)
            self.assertEqual(delivery["id"], self.job_id)
            self.assertEqual(delivery.get("parcel_id"), keys[1].id)
        return original, issuer

    def test_abandon_board_delivery_keeps_an_older_token(self):
        original, _ = self.collision_job()
        self.ws.play(f"#questabandon {self.job_id}")
        self.assertEqual(self.reopen(), [original])

    def test_issuer_loss_takes_only_the_personal_parcel(self):
        original, issuer = self.collision_job(personal=True)
        def issuer_leaves(store, world, catalog, now):
            pulse.remove_npc(store, world, store.load_npc(issuer.id), "left town", now, dead=False, live=())
        with patch.object(pulse, "catch_up", side_effect=issuer_leaves):
            self.stub.plan = [{"kind": "look"}]
            self.ws.turn("I look around.")
        self.assertEqual(self.reopen(), [original])

    def test_ending_a_legacy_job_does_not_delete_two_keys_sharing_its_id(self):
        job = quests.delivery(self.ws.world, {"to_role": "guard", "item": "sealed letter",
                              "description": "For the watch."}, "willowmead", self.ws.minutes)
        old_id = f"quest_{job['id']}"
        records = [KeyItem(id=old_id, name=name, kind="quest", source=issuer)
                   for name, issuer in [("sealed letter", "Rowan"), ("quest tag", "Mara")]]
        player = self.ws.player_of(self.who)
        player.character.key_items = records
        player.quests.append(job)
        self.ws.store.save_player(player)
        self.assertEqual(self.reopen(), records)
        self.ws.play(f"#questabandon {job['id']}")
        self.assertEqual(self.reopen(), records)
        self.assertFalse(any(q["id"] == job["id"] for q in self.ws.player_of(self.who).quests))

    def test_abandoning_a_hunt_keeps_a_token_named_like_its_id(self):
        job = quests._quest("hunt", "F", "Hunt the wolves", self.ws.minutes, creature="wolf")
        token = KeyItem(id=f"quest_{job['id']}", name="old tag", source="Rowan")
        player = self.ws.player_of(self.who)
        player.character.key_items.append(token)
        player.quests.append(job)
        self.ws.store.save_player(player)
        self.ws.play(f"#questabandon {job['id']}")
        self.assertEqual(self.reopen(), [token])

    def check_discarded_parcel(self, occupied):
        self.collision_job(occupied=occupied)
        parcel_id = self.ws.player_of(self.who).character.key_items[-1].id
        self.discard("a sealed packet")
        self.assertTrue(any(q["id"] == self.job_id for q in self.ws.player_of(self.who).quests))
        self.gift(f"quest {self.job_id}", "Pike", "A tin souvenir.")
        kept = self.reopen()
        self.assertNotEqual(kept[-1].id, parcel_id)
        self.ws.play(f"#questabandon {self.job_id}")
        self.assertEqual(self.reopen(), kept)

    def test_a_discarded_parcel_id_stays_with_its_active_contract(self):
        self.check_discarded_parcel(False)

    def test_a_discarded_suffixed_id_stays_with_its_active_contract(self):
        self.check_discarded_parcel(True)

    def test_personal_delivery_adopts_a_suffixed_gift(self):
        self.ws.enter("guild_house")
        issuer = self.ws.clerk_here()
        self.gift("Quest", "Rowan", "A playbill.")
        gift = GiftProposal(name="Quest!", description="A second playbill.", kind="quest", for_whom="guard")
        with self.ws.operation("talk", "The clerk hands over a playbill."):
            self.ws.receive_key_item(gift, issuer)
        job = quests.delivery(self.ws.world, {"to_role": "guard", "item": gift.name, "description": gift.description},
                              "willowmead", self.ws.minutes, guild=False, issuer=issuer.id, issuer_name=issuer.name)
        obligations.open_(self.ws.store, "request", issuer.id, self.who, job["title"], self.ws.minutes, terms=job)
        self.ws.play(f"#boardrequest {issuer.id}")
        keys = self.reopen()
        self.assertEqual([k.name for k in keys], ["Quest", "Quest!"])
        self.assertEqual(keys[1].id, f"quest_{job['id']}")
        self.assertNotIn("parcel_id", self.ws.delivery_for(keys[1], self.who))

    def test_preexisting_duplicate_ids_are_preserved_on_reopen_and_next_gift(self):
        player = self.ws.player_of(self.who)
        old = [KeyItem(id="harbor_seal", name=name, source=source, description=source)
               for name, source in [("harbor seal", "Rowan"), ("harbor-seal", "Mara")]]
        player.character.key_items = old
        self.ws.store.save_player(player)
        self.assertEqual(self.reopen(), old)
        self.gift("harbor.seal", "Cora", "A permit for the ferry.")
        keys = self.reopen()
        self.assertEqual(keys[:2], old)
        self.assertNotEqual(keys[2].id, old[0].id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
