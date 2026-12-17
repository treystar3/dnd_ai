"""(c306) Compare typed and pane transfers with independently named lots after a reopen."""
import sys
import unittest
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.models import Item
from engine import inventory, items


class Lot(NamedTuple):
    uid: str
    kind: str
    quantity: int
    origin: str = ""
    source: str = ""
    title: str = ""

    def item(self):
        item = (inventory.make_good(self.kind, self.quantity) if self.kind in inventory.GOODS
                else items.make(self.kind, "common", 1))
        return item.model_copy(update={"uid": self.uid, "origin": self.origin, "source": self.source, "title": self.title})


PREY = Lot("prey_1", "hearty_meal", 2, origin="prey_animal")
BRUTE = Lot("brute_2", "hearty_meal", 1, origin="brute_beast")
HARBOR = Lot("harbor", "torch", 4, source="dock workshop", title="Harbor Wick")
HILL = Lot("hill", "torch", 5, source="hill workshop", title="Beacon Wick")
NEW = "<new lot>"


def holdings(store, who):
    actor = store.load_player(who)
    ground = store.load_place(actor.location).ground
    holders = {"pack": actor.character.inventory, "stash": actor.stash,
               "ground": [Item.model_validate(row["item"]) for row in ground]}
    holders.update({slot: [item] for slot, item in actor.character.equipment.items()})
    return {holder: sorted(Lot(i.uid, i.good or i.base, i.quantity, i.origin, i.source, i.title) for i in stock)
            for holder, stock in holders.items() if stock}


class Transfers(unittest.TestCase):
    maxDiff = None

    def stage(self, place, pack, *, stash=(), worn=None):
        self.stub = simlib.Stub("warrior", 7)
        self.addCleanup(simlib.install(self.stub))
        self.shown = simlib.quiet_console()
        self.game = simlib.campaign("turn_lots_c306_" + self._testMethodName, seed=7, location=place)
        self.addCleanup(self.game.close)
        self.scene = self.game.scene
        self.scene.enter(place)
        simlib.notes_seen(self.scene)
        self.who = self.scene.acting
        actor = self.scene.player_of(self.who)
        actor.character.inventory = [lot.item() for lot in pack]
        actor.stash = [lot.item() for lot in stash]
        actor.character.equipment = {slot: lot.item() for slot, lot in (worn or {}).items()}
        self.game.store.save_player(actor, self.who)
        initial = {"pack": pack, "stash": stash, **{slot: [lot] for slot, lot in (worn or {}).items()}}
        self.assertEqual(holdings(self.game.store, self.who), {h: sorted(stock) for h, stock in initial.items() if stock})
        self.start_ids = {lot.uid for stock in initial.values() for lot in stock}

    def typed(self, words, kind, item, quantity):
        self.stub.plan = [dict(kind=kind, item=item, count=quantity)]
        handler = "on_" + kind
        with patch.object(self.scene, handler, wraps=getattr(self.scene, handler)) as called:
            self.scene.play(words)
        self.assertFalse(self.scene.last_crash, self.scene.last_failure)
        called.assert_called_once()
        read = called.call_args.args[0]
        self.assertEqual((read.kind, read.item, read.count), (kind, item, quantity))

    def expect(self, **expected):
        committed = holdings(self.game.store, self.who)
        self.game.reopen(opening=False)
        saved = holdings(self.game.store, self.who)
        self.assertEqual(saved, committed, "custody changed on reopening the campaign")
        ids = [lot.uid for stock in saved.values() for lot in stock]
        self.assertTrue(all(ids), saved)
        # (c306) A split can mint an ID; a source, remainder or unrelated lot must keep its own.
        actual = {holder: sorted(lot if lot.uid in self.start_ids else lot._replace(uid=NEW) for lot in stock)
                  for holder, stock in saved.items()}
        self.assertEqual(actual, {holder: sorted(stock) for holder, stock in expected.items()})
        self.assertCountEqual(ids, set(ids), "one physical ID was left in more than one lot")

    def test_named_meal_drop(self):
        self.stage("guild_house", [PREY, BRUTE])
        self.typed("I drop the hearty meal (brute beast).", "drop", "hearty meal (brute beast)", 1)
        self.expect(pack=[PREY], ground=[BRUTE])

    def test_mixed_family_plural_drop(self):
        self.stage("guild_house", [PREY, BRUTE])
        self.typed("I drop my hearty meals.", "drop", "hearty meal", 3)
        refusals = [row["why"] for op in self.scene.line_ops for row in op.rows if row["kind"] == "refused"]
        self.expect(pack=[PREY, BRUTE])
        self.assertEqual(len(refusals), 1)
        self.assertIn(("note", refusals[0]), self.shown)
        for family in ("prey animal", "brute beast"):
            self.assertIn(family, refusals[0])

    def test_split_titled_torches_into_stash(self):
        spare = HARBOR._replace(uid="spare", quantity=1)
        self.stage("tilted_plough", [HARBOR, HILL], stash=[spare])
        self.typed("I store two torches called Beacon Wick.", "store", "torch", 2)
        self.expect(pack=[HARBOR, HILL._replace(quantity=3)], stash=[spare, HILL._replace(uid=NEW, quantity=2)])

    def test_split_titled_torches_into_matching_stack(self):
        spare = HILL._replace(uid="spare", quantity=1)
        self.stage("tilted_plough", [HARBOR, HILL], stash=[spare])
        self.typed("I store two torches called Beacon Wick.", "store", "Beacon Wick", 2)
        self.expect(pack=[HARBOR, HILL._replace(quantity=3)], stash=[spare._replace(quantity=3)])

    def test_gear_pane_exchanges_the_selected_blade(self):
        worn = Lot("worn", "shortsword", 1, source="guild forge", title="Guard Blade")
        west = Lot("west", "shortsword", 1, source="west forge", title="West Blade")
        east = Lot("east", "shortsword", 1, source="east forge", title="East Blade")
        self.stage("tilted_plough", [west, east], worn={"main_hand": worn})
        row = next(r for r in self.scene.gear_data()["carried"] if r["uid"] == east.uid)
        self.assertTrue(row["ok"], row)
        self.scene.play(row.get("equip_command") or f"#gearequip {row['uid']}")
        self.expect(pack=[west, worn], main_hand=[east])


if __name__ == "__main__":
    unittest.main()
