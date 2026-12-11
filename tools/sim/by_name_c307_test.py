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
        self.shapes([items.make_raw("griffon_down")], "I set down the lamp", "")
        self.shapes([staff("ash")], "I take the quarterstaff", "", kind="pick_up")
        self.shapes([staff("ash")], "I drop the ash quarterstaff", "  ", own="ash")
        self.shapes([good("torch", "light", title="Ember")], "I drop Ember", "")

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
                    player = ws.player_of(ws.acting)
                    player.character.inventory = [good("torch", "light")]
                    ws.store.save_player(player)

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
                player = ws.player_of(ws.acting)
                player.character.inventory = [good("torch", "light")]
                ws.store.save_player(player)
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
