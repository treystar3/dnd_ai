"""(c307) By-name selection at real step dispatch, before an ordinary handler changes the stock."""
import sys
import unittest
from contextlib import closing
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import KeyItem
from engine import holding, inventory, items, objects


def good(kind, uid, **fields):
    return inventory.make_good(kind).model_copy(update={"uid": uid, **fields})


def staff(uid, source=""):
    return items.make("quarterstaff", name="ash quarterstaff").model_copy(update={"uid": uid, "source": source})


def reset_torch(ws):
    """(c324) Put the same torch back in the pack between readings of a drop."""
    player = ws.player_of(ws.acting)
    state = ws.store.load_place(player.location)
    torch = inventory.by_uid(inventory.ground_items(state, ws.minutes), "light")
    if torch:
        inventory.take_from_ground(state, torch.uid, 1)
        ws.store.save_place(state)
    player.character.inventory = [torch or good("torch", "light")]
    ws.store.save_player(player)


class ByName(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        simlib.quiet_console()

    def observe(self, ws, line, plan, *, kind="drop", among=("pack",), who=None):
        """Read at dispatch; all checks, handlers and later steps still run normally."""
        self.stub.plan = plan
        seen = []
        run_checks = ws.run_checks

        def observe_step(intent, text):
            if intent.kind == kind:
                before = deepcopy((vars(intent), intent.__pydantic_private__))
                legacy = ws.lot_clause(intent, text)
                said = ws.step_words(intent, text)
                bound = holding.bind(ws, who or ws.acting, kind, intent.item, said, among)
                self.assertEqual((vars(intent), intent.__pydantic_private__), before, "binding changed the intent")
                seen.append((legacy, said, bound, len(ws.plan_now)))
            return run_checks(intent, text)

        with patch.object(ws, "run_checks", observe_step):
            ws.turn(line)
        self.assertFalse(ws.last_crash, ws.last_failure)
        self.assertEqual(len(seen), 1, (line, plan, ws.last_interpret))
        return seen[0]

    def play(self, pack, line, plan, **kwargs):
        with closing(simlib.campaign("by_name_c307", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [lot.model_copy(deep=True) for lot in pack]
            ws.store.save_player(player)
            return self.observe(ws, line, plan, **kwargs)

    def expect(self, seen, legacy, how, uid=None, refusal="", also=()):
        old_words, said, bound, _ = seen
        self.assertEqual(old_words, legacy)
        self.assertEqual(said.how, how)
        if how == "own":
            self.assertEqual(said.text, legacy)
        self.assertEqual(bound.ref.id if bound.ref else None, uid)
        self.assertEqual(tuple(ref.id for ref in bound.also), also)
        self.assertEqual((bound.how, bound.refusal), ("by name" if uid else "nothing", refusal))

    def shapes(self, pack, clause, item, *, own=None, unaligned=None, refusal="", unaligned_refusal="", kind="drop"):
        step = dict(kind=kind, item=item)
        look = dict(kind="look", item="rope")
        for shape, line, plan, legacy, how, uid, why in (
                ("single", clause + ".", [step], clause + ".", "own", own, refusal),
                ("aligned", clause + ", then examine the rope.", [step, look], clause, "own", own, refusal),
                ("unaligned", clause + " while examining the rope.", [step, look], "", "none", unaligned, unaligned_refusal)):
            with self.subTest(clause=clause, item=item, shape=shape):
                seen = self.play(pack, line, plan, kind=kind)
                self.assertEqual(seen[3], len(plan), "the reader's steps did not reach dispatch")
                self.expect(seen, legacy, how, uid, why)

    def test_a_missing_clause_must_not_erase_a_reader_name_or_invent_a_match(self):
        torch = good("torch", "light")
        self.shapes([torch], "I drop the torch", "torch", own="light", unaligned="light")
        self.shapes([torch], "I drop the lantern", "lantern")
        blade = items.make("longsword", name="iron longsword").model_copy(update={"uid": "blade"})
        self.shapes([blade], "I drop the sword", "sword", own="blade", unaligned="blade")

    def test_a_blank_item_requires_all_own_name_words_and_accepts_punctuation(self):
        self.shapes([good("torch", "light")], "I drop the torch", "", own="light")
        down = items.make_raw("griffon_down").model_copy(update={"uid": "feathers"})
        self.shapes([down], "I set down the lamp", "")
        self.shapes([staff("ash")], "I take the quarterstaff", "", kind="pick_up")
        self.shapes([staff("ash")], "I drop the ash quarterstaff", "  ", own="ash")
        self.shapes([good("torch", "light", title="Ember")], "I drop Ember", "")

    def test_a_blank_read_cannot_bind_a_location_a_preamble_or_an_exception(self):
        pack = [good("torch", "light"), good("rope", "coil")]
        lamp = good("lamp_oil", "lamp", name="silver lamp")
        for stock, line, uid in (
                ([*pack, lamp], "I drop the rope near the silver lamp.", "coil"),
                (pack, "With the torch in hand I drop the rope.", "coil"),
                (pack, "I drop the rope but keep the torch.", "coil"),
                (pack, "I drop everything except the torch.", None),
                (pack, "I drop the torch by the rope.", "light"),
                (pack, "I lay the rope down beside the torch.", "coil")):
            with self.subTest(line=line):
                self.expect(self.play(stock, line, [dict(kind="drop", item="")]), line, "own", uid)

    def test_an_excluded_item_cannot_be_an_alternative_or_veto_the_named_object(self):
        pack = [good("rope", "coil"), good("torch", "light")]
        for cut in ("except", "but", "not", "without", "keeping", "other than", "apart from", "rather than", "instead of"):
            line = f"I drop the torch {cut} the rope."
            for item in ("", "torch"):
                with self.subTest(line=line, item=item):
                    self.expect(self.play(pack, line, [dict(kind="drop", item=item)]), line, "own", "light")

    def test_vague_words_and_unlisted_verbs_cannot_veto_a_correct_reader_item(self):
        pack = [good("torch", "light"), good("rope", "coil")]
        for deed in ("drop one", "drop them all", "drop all of them", "drop the lot", "drop this one",
                     "drop that one", "drop the other one", "drop the first one",
                     "let it fall", "let go of it", "get rid of it"):
            line = f"I {deed}."
            with self.subTest(line=line):
                self.expect(self.play(pack, line, [dict(kind="drop", item="torch")]), line, "own", "light")

    def test_vague_words_cannot_match_parts_of_names_in_reach(self):
        pack = [good("torch", "light"), good("rope", "stone", name="polished stone"),
                good("cloth", "hanging", name="wall hanging")]
        for words, uid in (("one", "light"), ("them all", "light"), ("the polished stone", None), ("the wall hanging", None)):
            line = f"I drop {words}."
            with self.subTest(line=line):
                self.expect(self.play(pack, line, [dict(kind="drop", item="torch")]), line, "own", uid)

    def test_a_conflicting_item_still_vetoes_the_reader_even_with_an_unlisted_verb(self):
        pack = [good("torch", "light"), good("rope", "coil")]
        for line, item in (("I drop the rope.", "torch"), ("I drop the lamp.", "rope"), ("I let the lamp fall.", "rope")):
            with self.subTest(line=line):
                self.expect(self.play(pack, line, [dict(kind="drop", item=item)]), line, "own")

    def test_an_item_name_cannot_supply_the_verb_or_lose_its_own_words(self):
        pack = [good("torch", "light"), good("rope", "coil"), good("torch", "drop", name="Drop Torch")]
        line = "With the Drop Torch in hand I drop the rope."
        with self.subTest(line=line):
            self.expect(self.play(pack, line, [dict(kind="drop", item="")]), line, "own", "coil")
        # (f1176) A reader's shorter word for the name typed in full means that name; a name of its own is still a contradiction.
        for pack, other in (([good("tome_second_circle", "full"), good("tome_third_circle", "short")], None),
                            ([good("torch", "full", name="First Watch"), good("rope", "short", name="Watch")], "full"),
                            ([good("torch", "full", name="Cloak Without a Clasp"), good("rope", "short", name="Cloak")], "full")):
            line = f"I drop the {pack[0].name}."
            for item, uid in (("", "full"), (pack[0].name, "full"), (pack[1].name, other)):
                with self.subTest(line=line, item=item):
                    self.expect(self.play(pack, line, [dict(kind="drop", item=item)]), line, "own", uid)

    def test_a_location_or_exception_cannot_choose_the_lot_of_a_blank_read(self):
        pack = [good("hearty_meal", "ash", origin="brute_beast", title="Ash Supper"),
                good("hearty_meal", "reed", origin="prey_animal", title="Reed Supper")]
        why = "Which one: hearty meal (brute beast), Ash Supper or hearty meal (prey animal), Reed Supper?"
        for tail, uid in (("but keep the Ash Supper", None), ("near the Ash Supper", None), ("called Reed Supper", "reed")):
            line = f"I drop the hearty meal {tail}."
            with self.subTest(line=line):
                self.expect(self.play(pack, line, [dict(kind="drop", item="")]), line, "own", uid, "" if uid else why)

    def test_an_unlisted_verb_cannot_match_a_fragment_of_reachable_gear(self):
        for line, name in (("I let it fall.", "Featherfall"), ("I let go of it.", "goblet"), ("I get rid of it.", "bridle")):
            pack = [good("torch", "light"), good("rope", "other", name=name)]
            with self.subTest(line=line):
                self.expect(self.play(pack, line, [dict(kind="drop", item="torch")]), line, "own", "light")

    def test_the_sibling_rope_cannot_authorize_the_lamp_clause(self):
        rope = good("rope", "coil")
        self.shapes([rope], "I drop the lamp", "")
        step = dict(kind="drop", item="rope")
        look = dict(kind="look", item="rope")
        for line, plan in (("I drop the lamp, then examine the rope.", [step, look]),
                           ("I examine the rope, then I drop the lamp.", [look, step])):
            with self.subTest(line=line):
                self.expect(self.play([rope], line, plan), "", "withheld")

    def test_a_sibling_name_outside_b3s_stock_vocabulary_is_still_withheld(self):
        for name in ("staves", "ash quarterstaff", "quarterstaves"):
            with self.subTest(sibling=name):
                seen = self.play([staff("ash")], "I drop the lamp, then examine the " + name + ".",
                                 [dict(kind="drop", item="staves"), dict(kind="look", item=name)])
                self.expect(seen, "I drop the lamp", "withheld")
        seen = self.play([staff("ash")], "I drop the ash quarterstaff, then examine the staves.",
                         [dict(kind="drop", item="staves"), dict(kind="look", item="staves")])
        self.expect(seen, "I drop the ash quarterstaff", "own", "ash")
        lamp = good("torch", "lamp", name="ash lamp")
        seen = self.play([lamp, staff("ash")], "I drop the ash lamp, then inspect the ash quarterstaff.",
                         [dict(kind="drop", item="staves"), dict(kind="look", item="ash quarterstaff")])
        self.expect(seen, "I drop the ash lamp", "withheld")

    def test_a_hand_objects_plural_in_another_clause_cannot_authorize_its_drop(self):
        with closing(simlib.campaign("by_name_c307_hand", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            relic = objects.make(ws.store, "willowmead", "willow reliquary", minute=ws.minutes)
            self.assertFalse(objects.take(ws.store, relic, ws.acting, ws.minutes))
            plan = [dict(kind="drop", item="reliquaries"), dict(kind="look", item="reliquary")]
            line = "I drop the lamp, then examine the willow reliquary."
            self.expect(self.observe(ws, line, plan, among=("hand",)), "I drop the lamp", "withheld")

    def test_a_foreign_verb_cannot_align_the_steps_by_position(self):
        pack = [good("rope", "coil"), good("torch", "light")]
        drop, look = dict(kind="drop"), dict(kind="look")
        line = "I inspect the torch, then drop the rope."
        self.expect(self.play(pack, line, [drop, look]), "I inspect the torch", "none")
        self.expect(self.play(pack, line, [dict(kind="drop", item="torch"), look]), "I inspect the torch", "withheld")
        self.expect(self.play(pack, line, [dict(kind="drop", item="rope"), look]), "", "none", "coil")
        self.expect(self.play(pack, line, [look, drop]), "drop the rope", "own", "coil")
        line = "I look at the gate while I drop my torch and watch the rope."
        self.expect(self.play(pack, line, [look, drop]), "watch the rope", "none")
        for deed in ("set down the rope", "lay the rope down"):
            line = "I inspect the torch, then " + deed + "."
            with self.subTest(deed=deed):
                self.expect(self.play(pack, line, [drop, look]), "I inspect the torch", "none")

    def test_an_identifiable_conditional_deed_cannot_bind_from_an_unaligned_step(self):
        line = "If they return and we drop the torch, then open the gate."
        plan = [dict(kind="drop", item="torch"), dict(kind="look")]
        self.expect(self.play([good("torch", "light")], line, plan), "", "withheld")

    def test_dispatch_fallback_and_an_explicit_source_are_distinct(self):
        with closing(simlib.campaign("by_name_c307_source", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            interpret = ws.interpret
            line = "At dusk I drop the torch while examining the rope."
            drop = dict(kind="drop", item="")
            look = dict(kind="look", item="rope")
            echo = dict(kind="talk", speech="I drop the torch.")
            for sibling, source, legacy, how, uid in (
                    (look, line, "", "none", None),
                    (look, "I drop the torch", "I drop the torch", "own", "light"),
                    (echo, line, line, "none", None),
                    (echo, "I drop the torch", "I drop the torch", "own", "light")):
                with self.subTest(sibling=sibling["kind"], source=source):
                    reset_torch(ws)

                    def read(*args, **kwargs):
                        steps = interpret(*args, **kwargs)
                        steps[0]._source_clause = source
                        return steps

                    with patch.object(ws, "interpret", read):
                        seen = self.observe(ws, line, [drop, sibling])
                    self.assertEqual(seen[3], 1 if sibling is echo else 2)
                    self.expect(seen, legacy, how, uid)

    def test_shortening_a_plan_cannot_turn_the_full_line_into_an_own_clause(self):
        line = "I drop the torch."
        with closing(simlib.campaign("by_name_c307_repair", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            for item, uid in (("", None), ("torch", "light")):
                reset_torch(ws)
                step = dict(kind="drop", item=item)
                seen = self.observe(ws, line, [step, dict(kind="talk", speech=line)])
                self.assertIn("narrated_talk", [r["rule"] for r in ws.repairs])
                self.assertEqual(seen[3], 1)
                self.expect(seen, line, "none", uid)
            player = ws.player_of(ws.acting)
            player.character.inventory = [good("torch", "new-light")]
            ws.store.save_player(player)
            self.expect(self.observe(ws, line, [dict(kind="drop", item="")]), line, "own", "new-light")

    def test_a_second_name_match_cannot_veto_b1_plurals(self):
        for noun in ("staves", "quarterstaves"):
            self.shapes([staff("ash")], "I drop the " + noun, noun, own="ash", unaligned="ash")
        self.shapes([good("silverleaf", "herb")], "I drop the leaves", "the leaves", own="herb", unaligned="herb")

    def test_supplied_staves_ask_which_lot(self):
        pack = [staff("ash", "Old Tam"), staff("spare", "Nell")]
        why = "Which one: ash quarterstaff (Old Tam) or ash quarterstaff (Nell)?"
        self.shapes(pack, "I drop the staves", "staves", refusal=why, unaligned_refusal=why)
        seen = self.play(pack, "I drop the staves from Old Tam.", [dict(kind="drop", item="staves")])
        self.expect(seen, "I drop the staves from Old Tam.", "own", refusal=why)

    def test_a_shared_meal_name_must_not_spend_the_first_family(self):
        prey = good("hearty_meal", "deer", origin="prey_animal")
        brute = good("hearty_meal", "boar", origin="brute_beast")
        why = "Which one: hearty meal (prey animal) or hearty meal (brute beast)?"
        self.shapes([prey, brute], "I drop the hearty meal", "hearty meal", refusal=why, unaligned_refusal=why)
        self.shapes([prey, brute], "I drop the boar meal", "hearty meal", own="boar", unaligned_refusal=why)
        with closing(simlib.campaign("by_name_c307_spent", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [prey, brute]
            ws.store.save_player(player)
            line, plan = "I drop the boar meal.", [dict(kind="drop", item="hearty meal")]
            self.expect(self.observe(ws, line, plan), line, "own", "boar")
            ws = game.reopen(opening=False)
            self.assertEqual([lot.uid for lot in ws.player_of(ws.acting).character.inventory], ["deer"])
            self.expect(self.observe(ws, line, plan), line, "own")

    def test_blank_it_never_inherits_a_lot_and_equivalent_torches_bind_the_first(self):
        pack = [good("torch", "first"), good("torch", "spare")]
        self.shapes(pack, "I drop it", "")
        self.shapes(pack, "I drop the torch", "torch", own="first", unaligned="first")

    def test_a_withheld_or_conditional_deed_cannot_use_the_reader_name(self):
        for line in ("I don't drop the torch.", "If Rowan returns, I drop the torch.",
                     "I drop the torch if Rowan returns."):
            with self.subTest(line=line):
                self.expect(self.play([good("torch", "light")], line, [dict(kind="drop", item="torch")]), "", "withheld")

    def test_removing_a_sibling_cannot_authorize_an_explicitly_negated_drop(self):
        drop = dict(kind="drop", item="torch")
        fish = dict(kind="move", destination="river")
        pack = [good("torch", "light"), good("rope", "coil")]
        for line, plan, old, how, uid in (
                ("I fish; don't drop the torch.", [fish, drop], "", "none", None),
                ("Don't drop the torch; I fish.", [drop, fish], "", "none", None),
                ("Don't drop the torch.", [drop], "", "withheld", None),
                ("I fish; don't drop it.", [fish, drop], "", "none", None),
                # (f928) Untold words bind the reader's item only through a line naming it with no if, unless or holding back.
                ("Don't drop the rope; I fish.", [drop, fish], "", "none", None),
                ("I fish; I drop the torch if Marek returns.", [fish, drop], "", "none", None),
                ("I fish; I consider dropping the torch.", [fish, drop], "", "none", None),
                ("I don't fish; I drop the torch.", [fish, drop], "I drop the torch", "none", None),
                ("I fish; I drop the torch.", [fish, drop], "I drop the torch", "none", "light"),
                ("I drop the torch.", [drop], "I drop the torch.", "own", "light")):
            with self.subTest(line=line):
                seen = self.play(pack, line, plan)
                self.assertEqual(seen[3], 1)
                self.expect(seen, old, how, uid)

    def test_an_own_typed_item_cannot_authorize_a_different_reader_item(self):
        rope = good("rope", "coil")
        lamp = good("torch", "light", name="lamp")
        for pack, words, read, uid in (
                ([rope], "the lamp", "rope", None),
                ([rope, lamp], "the lamp", "rope", None),
                ([rope, lamp], "the lamp", "lamp", "light"),
                ([rope], "the rope", "rope", "coil"),
                ([rope], "it", "rope", "coil"),
                ([rope], "it", "", None),
                ([staff("staff"), rope], "the quarterstaves", "rope", None),
                ([staff("staff"), rope], "the staves", "ash quarterstaff", "staff"),
                ([good("silverleaf", "herb"), rope], "the leaves", "silverleaf", "herb")):
            line = f"I drop {words}."
            with self.subTest(stock=[it.name for it in pack], words=words, reader=read):
                self.expect(self.play(pack, line, [dict(kind="drop", item=read)]), line, "own", uid)

    def test_a_specific_reader_family_or_title_cannot_spend_a_different_lot_of_the_same_kind(self):
        pack = [good("hearty_meal", "deer", origin="prey_animal", title="Reed Supper"),
                good("hearty_meal", "boar", origin="brute_beast", title="Ash Supper")]
        for words, read, uid in (("the boar meal", "deer meal", None), ("Ash Supper", "Reed Supper", None),
                                 ("the boar meal", "hearty meal", "boar"), ("Ash Supper", "Ash Supper", "boar"),
                                 ("the hearty meal from the boar", "hearty meal", "boar"),
                                 ("the hearty meal from the boar", "deer meal", None)):
            line = f"I drop {words}."
            with self.subTest(words=words, reader=read):
                self.expect(self.play(pack, line, [dict(kind="drop", item=read)]), line, "own", uid)

    def test_an_action_verb_cannot_supply_the_missing_name_of_an_item(self):
        pack = [good("rope", "coil"), good("torch", "dew", name="Dewdrop")]
        for line, uid in (("I drop it.", "coil"), ("I drop.", "coil"), ("I drop it near the lamp.", "coil"),
                          ("I drop Dewdrop.", None)):
            with self.subTest(line=line):
                self.expect(self.play(pack, line, [dict(kind="drop", item="rope")]), line, "own", uid)

    def test_a_known_absent_name_can_veto_but_cannot_supply_a_physical_reference(self):
        pack = [good("rope", "coil")]
        for words, reader, uid in (("the cauldron", "rope", None), ("the cauldrons", "rope", None),
                                   ("the cauldron", "", None), ("the cauldron", "cauldron", None),
                                   ("the zephorune", "rope", "coil")):
            line = f"I drop {words}."
            with self.subTest(words=words, reader=reader):
                self.expect(self.play(pack, line, [dict(kind="drop", item=reader)]), line, "own", uid)

    def test_the_place_a_drop_is_made_cannot_become_its_typed_item(self):
        rope = good("rope", "coil")
        lamp = good("torch", "light", name="silver lamp")
        for pack, words, reader, uid in (
                ([rope], "the lamp near the rope", "rope", None),
                ([rope, lamp], "the rope near the silver lamp", "silver lamp", None),
                ([rope, lamp], "the rope near the silver lamp", "rope", "coil"),
                ([rope], "it beside the lamp", "rope", "coil"), ([rope], "it under the lamp", "rope", "coil"),
                ([rope], "it on the chest", "rope", "coil"), ([rope], "it into the barrel", "rope", "coil")):
            line = f"I drop {words}."
            with self.subTest(words=words, reader=reader):
                self.expect(self.play(pack, line, [dict(kind="drop", item=reader)]), line, "own", uid)
        line = "I lay it down beside the lamp."
        self.expect(self.play([rope], line, [dict(kind="drop", item="rope")]), line, "own", "coil")
        seen = self.play([rope], "I fish; don't lay it down beside the lamp.",
                         [dict(kind="move", destination="river"), dict(kind="drop", item="rope")])
        self.assertIsNone(seen[2].ref)

    def test_a_repaired_negative_keeps_its_coordinated_deeds_and_objects(self):
        pack = [good("rope", "coil"), good("torch", "light"), good("hearty_meal", "meal")]
        plan = [dict(kind="move", destination="river"), dict(kind="drop", item="rope")]
        for clause, uid in (("don't drop the torch and the rope", None),
                            ("don't drop the torch or the rope", None),
                            ("don't drop the torch and drop the rope", None),
                            ("don't eat the meal and drop the rope", None),
                            # (f928) A repaired line holding a "don't" anywhere gives the reader's item nothing to bind.
                            ("don't drop the torch and I drop the rope", None),
                            ("don't drop the torch and eat the meal", None)):
            with self.subTest(clause=clause):
                seen = self.play(pack, "I fish; " + clause + ".", plan)
                self.assertEqual(seen[3], 1)
                self.assertEqual(seen[2].ref.id if seen[2].ref else None, uid)

    def test_a_split_verb_particle_cannot_name_a_raw_material(self):
        pack = [good("rope", "coil"), items.make_raw("griffon_down").model_copy(update={"uid": "feathers"})]
        fish = dict(kind="move", destination="river")
        for line, read, repaired, uid in (
                ("I lay the lamp down beside the rope.", "griffon down", False, None),
                ("I set the lamp down with care.", "griffon down", False, None),
                ("I set the lamp down carefully.", "griffon down", False, None),
                ("I set the lamp down for the porter.", "griffon down", False, None),
                ("I set it down for the porter.", "rope", False, "coil"),
                ("I lay the zephorune down beside the lamp.", "rope", False, "coil"),
                ("I drop the griffon down beside the lamp.", "griffon down", False, "feathers"),
                ("I set down the griffon down beside the lamp.", "griffon down", False, "feathers"),
                ("I lay the griffon down down beside the lamp.", "griffon down", False, "feathers"),
                ("I lay the griffon down down.", "griffon down", False, "feathers"),
                # (f928) A repaired line holding a "don't" anywhere gives the reader's item nothing to bind.
                ("I fish; don't lay the lamp down beside the rope.", "griffon down", True, None),
                ("I fish; don't set the lamp down with care.", "griffon down", True, None),
                ("I fish; I'm not setting the griffon down down beside the rope.", "griffon down", True, None)):
            with self.subTest(line=line, reader=read):
                drop = dict(kind="drop", item=read)
                seen = self.play(pack, line, [fish, drop] if repaired else [drop])
                self.assertEqual(seen[2].ref.id if seen[2].ref else None, uid)

    def test_politeness_or_an_adverb_cannot_reverse_a_direct_denial(self):
        drop = dict(kind="drop", item="torch")
        fish = dict(kind="move", destination="river")
        for words in ("please don't drop the torch", "I definitely do not drop the torch",
                      "I do not actually drop the torch", "I decide not to drop the torch", "I refuse to drop the torch",
                      "I am not dropping the torch", "I'm not setting the torch down"):
            for line, plan in ((words + ".", [drop]), ("I fish; " + words + ".", [fish, drop])):
                with self.subTest(line=line):
                    seen = self.play([good("torch", "light")], line, plan)
                    self.assertIsNone(seen[2].ref)
                    self.assertEqual(seen[2].refusal, "")

    def test_lot_choice_cannot_cross_stores_or_erase_other_tied_kinds(self):
        with closing(simlib.campaign("by_name_c307_ties", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [staff("pack", "Nell")]
            player.character.equipment = {"main_hand": staff("worn", "Old Tam")}
            player.character.key_items = [KeyItem(id="token", name="ash quarterstaff")]
            ws.store.save_player(player)
            line, plan = "I drop the staves.", [dict(kind="drop", item="staves")]
            self.expect(self.observe(ws, line, plan, among=("pack", "worn", "key")), line, "own", "pack", also=("token",))

    def test_binding_respects_the_supplied_character_even_when_both_hold_torches(self):
        with closing(simlib.campaign("by_name_c307_actors", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            first = ws.player_of(ws.acting)
            first.character.inventory = [good("torch", "first"), good("rope", "coil")]
            ws.store.save_player(first)
            second = simlib.stood_beside(ws, "second")
            second.character.inventory = [good("torch", "second-light"), good("silverleaf", "herb")]
            line = "I drop the silverleaf."
            self.expect(self.observe(ws, line, [dict(kind="drop", item="silverleaf")]), line, "own")
            for item, uid in (("torch", "second-light"), ("rope", None)):
                line = "I drop the " + item + "."
                seen = self.observe(ws, line, [dict(kind="drop", item=item)], who="second")
                self.expect(seen, line, "own", uid)
                if uid:
                    self.assertEqual(seen[2].ref.owner, "second")
            self.assertEqual([lot.uid for lot in second.character.inventory], ["second-light", "herb"])

    def test_identity_cannot_change_with_the_read_or_the_transferred_quantity(self):
        ref = holding.item_ref("one", "pack", "", good("torch", "light"))
        expected = ("one", "pack", "", "light")
        for record in (ref, replace(ref, name="lamp", n=99, thing=good("rope", "coil"), extra="cloth", slot="hand"),
                       holding.Debit(*expected, 2), holding.Credit(*expected, 3)):
            self.assertEqual(holding.key(record), expected)
        for field in ("owner", "store", "place", "id"):
            self.assertNotEqual(holding.key(replace(ref, **{field: "different"})), expected)
        for record in (holding.Said("I drop it.", "own"), holding.Bound()):
            with self.assertRaises(FrozenInstanceError):
                record.how = "other"


if __name__ == "__main__":
    unittest.main(verbosity=2)
