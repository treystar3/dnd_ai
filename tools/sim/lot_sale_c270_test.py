"""(c270) A typed sale charges, records and removes the family the seller actually offered."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import simlib
from engine import inventory, obligations


class SaleTests(unittest.TestCase):
    def setUp(self):
        self.stub = simlib.Stub("warrior", 7)
        simlib.install(self.stub)
        self.page = simlib.quiet_console()
        self.game = simlib.campaign("lot_sale", seed=7, minutes=1500, location="parth")
        self.addCleanup(self.game.close)
        self.ws = self.game.scene
        self.ws.enter("parth")
        simlib.notes_seen(self.ws)
        self.actor = self.ws.acting
        me = self.ws.player_of(self.actor)
        me.character.inventory = [inventory.make_good("hearty_meal", n).model_copy(update={"uid": uid, "origin": origin})
                                  for uid, origin, n in (("first", "prey_animal", 2), ("second", "brute_beast", 1))]
        self.coins = me.character.coins
        self.buyer = next(n for n in self.ws.present if self.ws.buys(n, "food"))
        simlib.view(self.buyer, self.actor).met = True
        self.game.store.save_npc(self.buyer)
        self.game.store.save_player(me)
        self.price = self.ws.sell_total(me.character.inventory[1], self.buyer, 1)

    def play_sale(self, item):
        self.stub.plan = [{"kind": "sell", "item": "hearty meal", "target": self.buyer.id, "count": 1}]
        self.ws.play(f"I sell the {item} to the {self.buyer.role}.")

    def reopened(self):
        ws = self.game.reopen(opening=False)
        c = ws.store.load_player(self.actor).character
        self.assertEqual([], inventory.ground_items(ws.store.load_place("parth"), ws.minutes))
        return [(it.uid, it.origin, it.quantity) for it in c.inventory], c.coins

    def test_named_sale_spends_and_reports_second_family(self):
        self.play_sale("boar meal")
        sold = [op.result_facts for op in self.ws.line_ops if (op.result_facts or {}).get("sold")]
        stock, coins = self.reopened()
        self.assertEqual([("first", "prey_animal", 2)], stock)
        self.assertEqual(self.coins + self.price, coins)
        self.assertEqual([("second", 1, self.price)], [(fact["sold"], fact["quantity"], fact["paid"]) for fact in sold])

    def test_offer_and_settle_keep_the_named_family(self):
        self.stub.plan = [{"kind": "sell", "item": "hearty meal", "target": self.buyer.id, "count": 1}]
        self.ws.play(f"I sell the boar meal to the {self.buyer.role} for nine copper.")
        offer, = obligations.open_ones(self.game.store, "deal", who=self.actor)
        terms = offer.data["terms"]
        self.assertEqual([("second", 1)], [(lot["uid"], lot["qty"]) for lot in terms["lots"]])
        self.ws = self.game.reopen()
        self.ws.play(f"#deal settle {offer.ref} second:1 {terms['total']}")
        settled = self.game.store.load_entity(offer.ref)
        self.assertEqual("settled", settled.data.get("cause"), (settled.state, self.page[-6:]))
        self.assertEqual(([("first", "prey_animal", 2)], self.coins + terms["total"]), self.reopened())

    def test_unqualified_sale_lists_families_and_spends_nothing(self):
        self.play_sale("hearty meal")
        self.assertTrue(any("prey animal" in str(row) and "brute beast" in str(row) for row in self.page))
        self.assertEqual(([("first", "prey_animal", 2), ("second", "brute_beast", 1)], self.coins), self.reopened())
        self.assertFalse(obligations.open_ones(self.game.store, "deal", who=self.actor))


if __name__ == "__main__":
    unittest.main()
