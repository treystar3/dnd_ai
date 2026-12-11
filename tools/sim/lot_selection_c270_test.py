"""(c270) A named stock, its provenance and the units actually removed agree."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
from core.models import Item
from engine import holding, inventory as inv, items
from world.loader import authored


def stock(uid, count=1, good="hearty_meal", **fields):
    return Item(uid=uid, base="goods", name=inv.GOODS[good].name, good=good, quantity=count, **fields)


class Selection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = authored()

    def setUp(self):
        self.prey = stock("p", 2, origin="prey_animal")
        self.brute = stock("b", 2, origin="brute_beast")
        self.pack = [self.prey, self.brute]

    def pick(self, name, clause=None):
        return inv.select_lot(self.pack, name, clause=clause, world=self.world)

    def test_choice_lists_different_results_once_in_pack_order(self):
        self.pack.insert(1, stock("twin", origin="prey_animal"))
        result = self.pick("hearty meals", "I drop my hearty meals.")
        self.assertIsNone(result.item)
        self.assertEqual(result.choices, ("hearty meal (prey animal)", "hearty meal (brute beast)"))
        self.assertEqual(result.refusal, "Which one: hearty meal (prey animal) or hearty meal (brute beast)?")
        self.assertIsNone(inv.find(self.pack, "hearty meal"))

    def test_one_word_cannot_match_part_of_a_saved_title(self):
        self.brute.title = "First Light"
        self.assertIsNone(self.pick("hearty meal", "I use the first hearty meal.").item)
        self.assertIs(self.pick("hearty meal", "I use First Light.").item, self.brute)

    def test_family_is_named_in_this_action(self):
        for name, clause in (("hearty meal", "I store the boar meal."), ("one", "Give the brute beast one."),
                             ("meal", "Drop the giant boar meal."), ("boar meal", None)):
            with self.subTest(name=name, clause=clause):
                self.assertIs(self.pick(name, clause).item, self.brute)
        self.assertIs(inv.find(self.pack, "boar meal"), self.brute)
        self.assertIsNone(self.pick("hearty meal (brute beast)", "I use the hearty meal.").item)
        self.assertIsNone(self.pick("hearty meal (brute beast)", "").item)

    def test_mentioning_an_animal_in_the_clause_does_not_name_the_item(self):
        self.assertIsNone(self.pick("hearty meal", "I give a hearty meal to Boar.").item)
        self.assertIsNone(self.pick("hearty meal", "I eat the hearty meal beside the deer.").item)
        self.assertIs(self.pick("meal", "I give the boar meal to Deer.").item, self.brute)

    def test_a_spent_family_is_not_replaced_by_the_last_family(self):
        self.pack = [self.prey]
        self.assertIsNone(self.pick("hearty meal", "I drop the boar meal.").item)
        self.assertIsNone(self.pick("hearty meal", "I eat the brute beast one.").item)
        self.assertIs(self.pick("hearty meal", "I eat the hearty meal for dinner.").item, self.prey)

    def test_clause_only_handin_marks_an_unavailable_family_without_another_choice(self):
        salt = stock("salt", good="salt")
        for others in ([self.prey], [self.prey, stock("wolf", origin="pack_hunter")]):
            self.pack = [salt, *others]
            for read in ("", "hearty meal"):
                for words in ("I turn in the boar meal.", "I turn in two hearty meals from the boar."):
                    with self.subTest(read=read, words=words, surviving=len(others)):
                        sel = self.pick(read, words)
                        self.assertIsNone(sel.item)
                        self.assertEqual((sel.unavailable, sel.choices, sel.refusal), (True, (), ""))
        for words in ("I talk to Boar.", "I speak to the boar keeper.", "I go to the inn for dinner."):
            with self.subTest(words=words):
                sel = self.pick("", words)
                self.assertEqual((sel.item, sel.unavailable, sel.choices), (None, False, ()))
        self.assertIs(self.pick("", "I turn in salt to Boar.").item, salt)

    def test_quantity_belongs_to_a_complete_reference_to_the_selected_lot(self):
        for clause, count in (("I turn in one boar meal.", 1), ("I turn in two boar meals.", 2),
                              ("I hand over 3 hearty meals from the boar.", 3),
                              ("I turn in the hearty meal at two bells.", None),
                              ("I turn in two torches and the boar meal.", None),
                              ("I turn in two deer meals.", None)):
            with self.subTest(clause=clause):
                self.assertEqual(inv.lot_quantity(self.brute, clause, self.world), count)

    def test_plural_stock_nouns_bind_the_same_origin_on_either_side(self):
        for clause in ("I drop my boar meals.", "I store the hearty meals from the boar.",
                       "I give two hearty meals (brute beast).", "I retrieve the brute beast ones."):
            with self.subTest(clause=clause):
                self.assertIs(self.pick("hearty meal", clause).item, self.brute)
        self.assertIsNone(self.pick("hearty meal", "I give the hearty meals to Boar.").item)
        self.assertIsNone(self.pick("hearty meal", "I store the hearty meals beside the boar.").item)
        self.pack = [self.prey]
        self.assertIsNone(self.pick("hearty meal", "I give the hearty meals from the boar.").item)

    def test_the_materials_catalogue_name_is_its_own_name(self):
        self.pack = [items.make_raw("boar_hide")]
        for name in ("boar hide", "boar hides", "raw boar hide", "raw boar hides"):
            with self.subTest(name=name):
                self.assertIs(self.pick(name, f"I drop the {name}.").item, self.pack[0])

    def test_a_broad_reader_tie_uses_the_full_name_in_its_clause(self):
        river = stock("river", good="tome_second_circle")
        winter = stock("winter", good="tome_third_circle")
        river.name, winter.name = "River codex", "Winter codex"
        self.pack = [river, winter]
        self.assertIs(self.pick("codex", "I sell the Winter codex.").item, winter)
        self.assertIs(self.pick("codex", "I sell the codex.").item, river)

    def test_disagreeing_title_and_family_spends_nothing(self):
        self.brute.title = "Fire and Ash"
        self.assertIs(self.pick("meal", "I store Fire and Ash.").item, self.brute)
        self.assertIsNone(self.pick("meal", "I store the prey animal meal called Fire and Ash.").item)

    def test_qualified_meal_is_not_the_raw_ingredient_or_an_unrelated_read(self):
        raw = stock("raw", good="venison", origin="prey_animal")
        draught = stock("draught", good="healing_draught")
        self.pack = [raw, draught, *self.pack]
        self.assertIs(self.pick("venison meal", "I eat my venison meal.").item, self.prey)
        self.assertIs(self.pick("venison", "I eat venison.").item, raw)
        self.assertIsNone(self.pick("healing draught", "I eat the boar meal.").item)

    def test_an_ingredients_own_name_does_not_claim_it_was_hunted(self):
        self.pack = [stock("bought", good="venison"), stock("hunted", good="venison", origin="prey_animal")]
        self.assertIsNone(self.pick("venison", "I hand over the venison.").item)
        self.assertIs(self.pick("venison", "I hand over venison (prey animal).").item, self.pack[1])

    def test_nonfood_lots_offer_their_saved_sources_and_titles(self):
        north = stock("n", good="rope", source="North Mill")
        south = stock("s", good="rope", source="South Mill")
        self.pack = [north, south]
        result = self.pick("rope")
        self.assertIsNone(result.item)
        self.assertEqual(result.choices, ("rope (North Mill)", "rope (South Mill)"))
        self.assertIs(self.pick("rope", "I retrieve the rope from South Mill.").item, south)
        south.title = "Tide and Foam"
        self.assertIs(self.pick("rope", "I sell Tide and Foam.").item, south)

    def test_a_relative_clause_keeps_the_named_supplier_when_stock_runs_out(self):
        north = stock("n", good="rope", source="North Mill")
        south = stock("s", good="rope", source="Salt Quay")
        self.pack = [north, south]
        for clause in ("I store the rope I got from Salt Quay.", "I store the rope that I brought from Salt Quay."):
            self.assertIs(self.pick("rope", clause).item, south)
        self.pack = [north]
        self.assertTrue(self.pick("rope", "I store the rope I got from Salt Quay.").unavailable)

    def test_an_absent_named_title_or_supplier_cannot_spend_the_last_lot(self):
        rope = stock("n", good="rope", source="North Mill", title="First Light")
        self.pack = [rope]
        for request in ('rope called "Last Light"', "rope named Ember", "rope from South Mill",
                        "rope (South Mill)", "rope from North Mill Annex", "rope called First Light Keeper"):
            for read in ("rope", request):
                with self.subTest(request=request, read=read):
                    choice = self.pick(read, "I drop the " + request + ".")
                    self.assertIsNone(choice.item)
                    self.assertTrue(choice.unavailable)
        for request in ("rope called First Light", "rope from North Mill", "rope (North Mill)"):
            self.assertIs(self.pick("rope", "I sell the " + request + " for two copper.").item, rope)

    def test_renamed_lots_of_one_good_still_need_their_own_name_or_origin(self):
        pale = stock("pale", good="torch", origin="north_mill")
        dark = stock("dark", good="torch", origin="south_mill")
        pale.name, dark.name = "Pale wick", "Night wick"
        self.pack = [pale, dark]
        result = self.pick("torch", "I drop the torch.")
        self.assertIsNone(result.item)
        self.assertEqual(result.choices, ("Pale wick (north mill)", "Night wick (south mill)"))
        self.assertIs(self.pick("torch", "I drop Night wick.").item, dark)
        self.assertIsNone(self.pick("Night wick", "I drop the torch.").item)

    def test_known_names_are_available_to_the_holding_and_gift_readers(self):
        self.assertIn("boar meal", inv.lot_names(self.brute, self.world))
        self.assertIn("brute beast one", inv.lot_names(self.brute, self.world))
        self.assertNotIn("deer meal", inv.lot_names(self.brute, self.world))
        refs = [holding.item_ref("me", "pack", "", it, world=self.world) for it in self.pack]
        match = holding.resolve(refs, "boar meal")
        self.assertEqual((match.ref, match.also), (refs[1], ()))

    def test_indistinguishable_lots_and_unrelated_names_keep_the_first(self):
        twin = self.prey.model_copy(update={"uid": "twin", "quantity": 1})
        self.assertIs(inv.find([self.prey, twin], "hearty meal", unambiguous=True), self.prey)
        iron = Item(uid="iron", base="longsword", name="iron longsword")
        elm = Item(uid="elm", base="shortsword", name="elm shortsword")
        self.assertIs(inv.find([elm, iron], "sword"), elm)
        self.assertIsNone(inv.find([elm, iron], "sword", unambiguous=True))
        self.assertIsNone(inv.find([], "sword"))

    def test_an_ordinary_unrelated_tie_still_uses_pack_order(self):
        ladder = Item(uid="ladder", base="goods", name="rope ladder")
        rope = stock("plain", good="rope")
        self.pack = [ladder, rope]
        self.assertIs(inv.find(self.pack, "rope"), ladder)
        self.assertIs(self.pick("rope", "I drop my rope.").item, ladder)

    def test_material_catalogue_name_alone_does_not_break_a_tie_with_gear(self):
        dagger = items.make("dagger", "common", 2).model_copy(update={"uid": "daggerA001"})
        ore = items.make_raw("copper").model_copy(update={"uid": "copper0001", "quantity": 3})
        for order in ([dagger, ore], [ore, dagger]):
            self.pack = order
            with self.subTest(first=order[0].uid):
                self.assertIs(inv.find(order, "the copper"), order[0])
                self.assertIs(self.pick("copper", "I sell the copper.").item, order[0])
                self.assertIs(self.pick("copper", "I sell the raw copper.").item, ore)
                self.assertIs(self.pick("copper", "I sell the copper dagger.").item, dagger)

    def test_empty_named_fallback_requires_an_own_name_in_the_clause(self):
        self.pack = [stock("rope", good="rope")]
        self.assertIsNone(self.pick("", "I drop the lamp.").item)
        self.assertIs(self.pick("", "I drop the rope.").item, self.pack[0])


class Debit(unittest.TestCase):
    def test_selected_lot_is_removed_first_even_for_interchangeable_goods(self):
        first, second = stock("A", 2), stock("B", 2)
        bag = [first, second]
        piece = inv.take_item(bag, second, 1)
        self.assertEqual([(it.uid, it.quantity) for it in bag], [("A", 2), ("B", 1)])
        self.assertEqual(piece.quantity, 1)
        self.assertNotIn(piece.uid, {"A", "B"})

    def test_only_compatible_extra_units_can_leave(self):
        other = stock("other", 2, origin="prey_animal")
        spare = stock("spare", 2, origin="brute_beast")
        first = stock("first", 2, origin="brute_beast")
        bag = [other, spare, first]
        self.assertEqual(inv.stacked_count(bag, first), 4)
        piece = inv.take_item(bag, first, 8)
        self.assertEqual((piece.uid, piece.quantity, piece.origin), ("first", 4, "brute_beast"))
        self.assertEqual([(it.uid, it.quantity, it.origin) for it in bag], [("other", 2, "prey_animal")])

    def test_a_missing_or_duplicate_uid_never_substitutes_a_matching_item(self):
        first = stock("held", 2)
        self.assertIsNone(inv.take_item([first], stock("gone"), 1))
        duplicate = stock("held", 1)
        self.assertIsNone(inv.take_item([first, duplicate], first, 1))
        self.assertEqual((first.quantity, duplicate.quantity), (2, 1))

    def test_partial_debit_is_independent_and_keeps_other_id_draws_stable(self):
        first = stock("source", 2, trait={"notes": []})
        inv.streams.begin(4, 3, "I drop my meal.")
        ordinary_id = inv.streams.new_id(10)
        inv.streams.begin(4, 3, "I drop my meal.")
        piece = inv.take_item([first], first, 1)
        self.assertNotEqual(piece.uid, first.uid)
        self.assertEqual(inv.streams.new_id(10), ordinary_id)
        piece.trait["notes"].append("moved")
        self.assertEqual(first.trait, {"notes": []})

    def test_whole_lot_keeps_uid_and_exact_never_spills(self):
        a, b = stock("a"), stock("b")
        bag = [a, b]
        with patch.object(inv.streams, "new_id", side_effect=AssertionError("unneeded id")):
            self.assertIsNone(inv.take_item(bag, a, 2, exact=True))
            self.assertEqual(bag, [a, b])
            piece = inv.take_item(bag, b)
            self.assertEqual((piece.uid, piece.quantity), ("b", 1))
            self.assertEqual(bag, [a])


if __name__ == "__main__":
    unittest.main()
