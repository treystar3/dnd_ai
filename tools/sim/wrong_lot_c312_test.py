"""(c312) A reader's substitution must not move a different possession when the named one is absent."""
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import inventory as inv, items


class WrongLot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        cls.shown = simlib.quiet_console()

    def play(self, kind, carried, line, *, moved=False):
        with closing(simlib.campaign("wrong_lot_c312", seed=7, location="tilted_plough")) as game:
            scene = game.scene
            scene.enter("tilted_plough")
            simlib.notes_seen(scene)
            actor = scene.player_of(scene.acting)
            lot = inv.make_good(carried)
            actor.character.inventory = [lot]
            actor.stash = []
            game.store.save_player(actor, scene.acting)
            self.stub.plan = [dict(kind=kind, item=lot.name, count=1)]
            start = len(self.shown)
            with patch.object(scene, "narrate", wraps=scene.narrate) as narrate:
                scene.play(line)
            self.assertFalse(scene.last_crash, scene.last_failure)
            output = self.shown[start:]
            event = [call.args[0] for call in narrate.call_args_list if call.args]
            reopened = game.reopen(opening=False)
            actor = reopened.player_of(reopened.acting)
            ground = inv.ground_items(game.store.load_place(actor.location), reopened.minutes)
            locations = (actor.character.inventory, actor.stash, ground)
            saved = [[(it.good, it.quantity) for it in stock] for stock in locations]
            destination = {"store": 1, "drop": 2}[kind] if moved else 0
            expected = [[], [], []]
            expected[destination].append((carried, 1))
            print(line, self.stub.plan, "pack, box, ground", saved, "narration", event, "shown", output)
            self.assertEqual(saved, expected)
            if not moved:
                self.assertEqual(actor.character.inventory[0].uid, lot.uid)
                self.assertIn(("note", "You aren't carrying that."), output)
                self.assertFalse(event)

    def test_missing_lamp_does_not_drop_read_rope(self):
        self.play("drop", "rope", "I drop the lamp.")

    def test_missing_bandage_does_not_store_read_torch(self):
        self.play("store", "torch", "I store the bandage.")

    def test_lamp_is_not_the_lamp_oil(self):
        self.play("drop", "lamp_oil", "I drop the lamp.")
        oil = inv.make_good("lamp_oil")
        self.assertIs(inv.select_lot([oil], oil.name, clause="I drop the oil.").item, oil)
        self.assertIs(inv.select_lot([oil], oil.name, clause="I drop the lamp oil.").item, oil)

    def test_adjectives_and_adverbs_cannot_hide_a_complete_missing_name(self):
        for good, missing in (("lamp_oil", "lamp"), ("tome_second_circle", "tome of the third circle")):
            owned = inv.make_good(good)
            for form in ("I drop the heavy {}.", "I drop the {} carefully."):
                with self.subTest(form=form, good=good):
                    self.assertTrue(inv.select_lot([owned], owned.name, clause=form.format(missing)).unavailable)
                    self.assertIs(inv.select_lot([owned], owned.name, clause=form.format(owned.name)).item, owned)

    def test_owned_object_still_moves_even_beside_a_missing_one(self):
        self.play("drop", "rope", "I drop the rope by the lamp.", moved=True)
        self.play("store", "torch", "I store the torch.", moved=True)

    def test_a_lamp_in_a_later_clause_cannot_veto_a_correct_read(self):
        self.play("drop", "rope", "I drop it as the lamp flickers.", moved=True)
        self.play("store", "rope", "I store it while the lamp flickers.", moved=True)
        rope = inv.make_good("rope")
        for link in ("when", "once", "before", "after"):
            with self.subTest(link=link):
                self.assertIs(inv.select_lot([rope], "rope", clause=f"I drop one {link} the lamp dims.").item, rope)
                self.assertTrue(inv.select_lot([rope], "rope", clause=f"I drop the lamp {link} I see the rope.").unavailable)

    def test_missing_public_name_returns_unavailable(self):
        for name, text in (("rope", "I drop the lamp."), ("rope", "I drop the lamp by the rope."),
                           ("rope", "With the rope in hand I drop the lamp."), ("rope", "I let the lamp fall."),
                           ("torch", "I store the bandages."), ("torch", "I drop the healing draught.")):
            with self.subTest(text=text):
                result = inv.select_lot([inv.make_good(name)], name, clause=text)
                self.assertEqual(result, inv.LotSelection(unavailable=True))

    def test_missing_specific_good_cannot_spend_a_different_meat(self):
        meat = inv.make_good("boar_meat")
        self.assertTrue(inv.select_lot([meat], "boar meat", clause="I sell the wolf meat.").unavailable)
        self.assertIs(inv.select_lot([meat], "boar meat", clause="I sell the meat.").item, meat)

    def test_complete_missing_name_beats_words_shared_with_a_different_tome(self):
        second = inv.make_good("tome_second_circle")
        third = inv.make_good("tome_third_circle")
        for owned, missing in ((second, third), (third, second)):
            with self.subTest(owned=owned.name):
                self.assertTrue(inv.select_lot([owned], owned.name, clause=f"I drop the {missing.name}.").unavailable)
                self.assertIs(inv.select_lot([owned], owned.name, clause=f"I drop the {owned.name}.").item, owned)

    def test_different_boots_cannot_supply_a_missing_catalogue_name(self):
        boots = items.make("boots")
        self.assertTrue(inv.select_lot([boots], boots.name, clause="I drop the iron boots.").unavailable)
        self.assertIs(inv.select_lot([boots], boots.name, clause="I drop the leather boots.").item, boots)

    def test_vague_words_and_locations_do_not_veto_the_reader(self):
        rope = inv.make_good("rope")
        for text in ("I drop one.", "I drop it by the lamp.", "I drop them all.", "I drop everything except the torch.",
                     "I hand it to the guard.", "With the lamp in hand I drop it.", "I set it down beside the lamp.",
                     "I drop the zephorune."):
            with self.subTest(text=text):
                self.assertIs(inv.select_lot([rope], "rope", clause=text).item, rope)

    def test_short_and_irregular_names_still_identify_the_read_kind(self):
        staff = items.make("quarterstaff", name="ash quarterstaff")
        for lot, text in ((staff, "I drop the staves."), (staff, "I drop the quarterstaves."),
                          (inv.make_good("healing_draught"), "I drink the draught.")):
            with self.subTest(text=text):
                self.assertIs(inv.select_lot([lot], lot.name, clause=text).item, lot)


if __name__ == "__main__":
    unittest.main()
