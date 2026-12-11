"""(c273) Speaking to a payer surrenders only the stock the player means."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import simlib
from engine import inventory, quests


class SpokenHandin(unittest.TestCase):
    def setUp(self):
        self.stub = simlib.Stub("warrior", 7)
        simlib.install(self.stub)
        self.page = simlib.quiet_console()
        self.game = simlib.campaign("spoken_lot", seed=7, location="tilted_plough")
        self.addCleanup(self.game.close)
        self.scene = self.game.scene
        self.scene.enter("tilted_plough")
        simlib.notes_seen(self.scene)
        self.actor = self.scene.acting
        self.payer = next(n for n in self.scene.present if n.role == "innkeeper")
        simlib.view(self.payer, self.actor).name_known = True
        self.game.store.save_npc(self.payer)
        self.player = self.scene.player_of(self.actor)
        self.player.character.inventory = [
            inventory.make_good("hearty_meal", n).model_copy(update={"uid": uid, "origin": origin})
            for uid, n, origin in (("a", 2, "prey_animal"), ("b", 1, "brute_beast"))
        ]
        self.coins = self.player.character.coins

    def job(self, good, count):
        job = quests._quest("gather", "F", f"Bring {count} {good}", self.scene.minutes, good=good, count=count)
        job.update(guild=False, issuer=self.payer.id, issuer_name=self.payer.name)
        self.player.quests.append(job)
        return job

    def turn_in(self, thing, recipient=""):
        words = f"I turn in {thing} to {recipient or self.payer.name.split()[0]}."
        self.stub.plan = [{"kind": "talk", "target": self.payer.id, "speech": words, "summary": words}]
        self.game.store.save_player(self.player, self.actor)
        self.scene.play(words)
        player = self.game.reopen(opening=False).store.load_player(self.actor)
        return player.character.coins, [(i.uid, i.quantity) for i in player.character.inventory], [q["id"] for q in player.quests]

    def test_named_family_pays_for_the_named_lot_and_only_its_request(self):
        meal = self.job("hearty_meal", 1)
        salt = self.job("salt", 1)
        self.player.character.inventory.append(inventory.make_good("salt").model_copy(update={"uid": "salt"}))
        price, _ = self.scene.handin_reward(meal)
        self.assertEqual(self.turn_in("the boar meal"), (self.coins + price, [("a", 2), ("salt", 1)], [salt["id"]]))
        rows = [r for op in self.scene.line_ops for r in op.rows if r.get("kind") == "given"]
        self.assertEqual([(r.get("to"), r.get("lots")) for r in rows], [(self.payer.id, ["b"])])

    def test_ambiguous_family_has_one_choice_line_no_debit_and_no_reward(self):
        job = self.job("hearty_meal", 1)
        self.assertEqual(self.turn_in("the hearty meal"), (self.coins, [("a", 2), ("b", 1)], [job["id"]]))
        choices = [row for row in self.page if row[0] == "note" and "Which one:" in row[1]]
        self.assertEqual(len(choices), 1)

    def test_insufficient_named_family_cannot_spend_another_family(self):
        job = self.job("hearty_meal", 2)
        self.assertEqual(self.turn_in("the boar meals"), (self.coins, [("a", 2), ("b", 1)], [job["id"]]))

    def test_one_named_unit_cannot_pay_a_second_job(self):
        first, second = self.job("hearty_meal", 1), self.job("hearty_meal", 2)
        self.player.character.inventory[1].quantity = 3
        price, _ = self.scene.handin_reward(first)
        self.assertEqual(self.turn_in("one boar meal"), (self.coins + price, [("a", 2), ("b", 2)], [second["id"]]))

    def test_absent_named_stock_cannot_pay_a_different_job(self):
        meal, salt = self.job("hearty_meal", 1), self.job("salt", 1)
        self.player.character.inventory[1] = inventory.make_good("salt").model_copy(update={"uid": "salt"})
        self.assertEqual(self.turn_in("the boar meal"), (self.coins, [("a", 2), ("salt", 1)], [meal["id"], salt["id"]]))

    def test_an_empty_meal_supply_cannot_settle_a_salt_request(self):
        meal, salt = self.job("hearty_meal", 1), self.job("salt", 1)
        self.player.character.inventory = [inventory.make_good("salt").model_copy(update={"uid": "salt"})]
        self.assertEqual(self.turn_in("the boar meal"), (self.coins, [("salt", 1)], [meal["id"], salt["id"]]))

    def test_spoken_recipient_cannot_be_replaced_by_the_reader(self):
        job = self.job("hearty_meal", 1)
        other = next(npc for npc in self.scene.present if npc.id != self.payer.id)
        self.assertEqual(self.turn_in("the boar meal", other.name.split()[0]), (self.coins, [("a", 2), ("b", 1)], [job["id"]]))

    def test_absent_spoken_recipient_cannot_be_replaced_by_the_payer(self):
        job = self.job("hearty_meal", 1)
        self.assertEqual(self.turn_in("the boar meal", "a traveler who is away"),
                         (self.coins, [("a", 2), ("b", 1)], [job["id"]]))

    def test_giving_proof_of_work_cannot_surrender_goods_for_another_request(self):
        hunt = quests._quest("hunt", "F", "Hunt two boars", self.scene.minutes, creature="boar", count=2)
        hunt.update(guild=False, issuer=self.payer.id, issuer_name=self.payer.name, progress=2)
        self.player.quests.append(hunt)
        salt = self.job("salt", 1)
        self.player.character.inventory.append(inventory.make_good("salt").model_copy(update={"uid": "salt"}))
        self.game.store.save_player(self.player, self.actor)
        self.stub.plan = [{"kind": "give", "target": self.payer.id, "item": "the contract slip"}]
        self.scene.play(f"I hand the slip to {self.payer.name.split()[0]}.")
        player = self.game.reopen(opening=False).store.load_player(self.actor)
        self.assertEqual([q["id"] for q in player.quests], [salt["id"]])
        self.assertIn("salt", [i.uid for i in player.character.inventory])


if __name__ == "__main__":
    unittest.main()
