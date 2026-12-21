"""(f927) Saying you can't, would rather not, or go on without doing a step binds nothing (owner's pick 2, 2026-12-13); can't wait to still does."""
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import holding, inventory


def good(kind, uid, **fields):
    return inventory.make_good(kind).model_copy(update={"uid": uid, **fields})


FISH = dict(kind="move", destination="river")


class Denials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        simlib.quiet_console()

    def play(self, line, plan, *, kind="drop", pack=None, who=None, other=None):
        """Read the step at dispatch as c307's test does, then let the turn run; returns what was read, bound and left in the pack."""
        with closing(simlib.campaign("binder_denials_f927", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [lot.model_copy(deep=True) for lot in (pack or [good("rope", "coil"), good("torch", "light")])]
            ws.store.save_player(player)
            holder = player
            if other is not None:
                holder = simlib.stood_beside(ws, who)
                holder.character.inventory = [lot.model_copy(deep=True) for lot in other]
                player.character.inventory = []
                ws.store.save_player(player)
            self.stub.plan = plan
            seen = []
            run_checks = ws.run_checks

            def observe(intent, text):
                if intent.kind == kind:
                    stock = [*holder.character.inventory, *holder.stash]
                    said = ws.step_words(intent, text, stock=stock)
                    seen.append((ws.lot_clause(intent, text, stock=stock), said,
                                 holding.bind(ws, who or ws.acting, kind, intent.item, said, ("pack",))))
                return run_checks(intent, text)

            with patch.object(ws, "run_checks", observe):
                ws.turn(line)
            self.assertFalse(ws.last_crash, ws.last_failure)
            self.assertEqual(len(seen), 1, (line, plan, ws.last_interpret))
            return (*seen[0], [lot.uid for lot in ws.player_of(who or ws.acting).character.inventory])

    def withheld(self, line, plan, kind="drop", **kwargs):
        legacy, said, bound, _ = self.play(line, plan, kind=kind, **kwargs)
        self.assertEqual(said.how, "withheld", (line, said))
        self.assertIsNone(bound.ref, line)
        self.assertEqual((bound.how, bound.refusal), ("nothing", ""), line)
        return legacy

    def binds(self, line, plan, uid, kind="drop", **kwargs):
        legacy, said, bound, left = self.play(line, plan, kind=kind, **kwargs)
        self.assertEqual(said.how, "own", (line, said))
        self.assertEqual(said.text, legacy)
        self.assertEqual(bound.ref.id if bound.ref else None, uid, line)
        return bound, left

    def test_cant_cannot_rather_not_and_without_withhold_a_drop_and_keep_the_rope(self):
        drop = dict(kind="drop", item="rope")
        for line in ("I can't drop the rope here.", "I can’t drop the rope here.", "I cannot drop the rope.",
                     "We can not drop the rope yet.", "I would rather not drop the rope.", "I'd rather not drop the rope.",
                     "I’d rather not drop the rope.", "Without dropping the rope, I climb the wall.",
                     "I climb the wall without dropping the rope."):
            with self.subTest(line=line):
                self.assertEqual(self.withheld(line, [drop]), "", "the handler was still handed words to act on")
                self.assertIn("coil", self.play(line, [drop])[3], "the rope left the pack")

    def test_a_repaired_denial_still_carries_its_object_to_the_binder(self):
        drop = dict(kind="drop", item="rope")
        for clause in ("I can't drop the rope", "I cannot drop it", "I'd rather not drop the rope",
                       "I would rather not set the rope down", "I climb the wall without dropping the rope",
                       "without dropping the rope or the torch"):
            line = "I fish; " + clause + "."
            with self.subTest(line=line):
                legacy, said, bound, _ = self.play(line, [FISH, drop])
                self.assertEqual(said.how, "none")
                self.assertTrue(said.negated, "the denial's object was lost")
                self.assertIsNone(bound.ref)

    def test_cant_wait_to_is_eager_and_still_binds(self):
        drop = dict(kind="drop", item="rope")
        for line in ("I can't wait to drop the rope.", "I can’t wait to drop the rope.", "I cannot wait to drop the rope."):
            with self.subTest(line=line):
                bound, left = self.binds(line, [drop], "coil")
                self.assertNotIn("coil", left, "the eager drop did not happen")
        legacy, said, bound, _ = self.play("I fish; I can't wait to drop the rope.", [FISH, drop])
        self.assertEqual((said.how, said.negated, bound.ref.id if bound.ref else None), ("none", (), "coil"))

    def test_a_second_kind_and_item_sell_and_give_are_withheld_the_same_way(self):
        for kind, deny, eager, control in (
                ("sell", ("I can't sell the torch.", "I'd rather not sell the torch.", "I haggle a while without selling the torch."),
                 "I cannot wait to sell the torch.", "I sell the torch."),
                ("give", ("I cannot give the torch away.", "I would rather not give the torch away.",
                          "I walk off without giving the torch away."),
                 "I can't wait to give the torch away.", "I give the torch away.")):
            step = dict(kind=kind, item="torch")
            for line in deny:
                with self.subTest(line=line):
                    self.withheld(line, [step], kind=kind)
            for line in (eager, control):
                with self.subTest(line=line):
                    self.binds(line, [step], "light", kind=kind)

    def test_a_denial_of_another_step_does_not_withhold_this_one(self):
        drop = dict(kind="drop", item="rope")
        for line in ("I can't carry the lamp, so I drop the rope.", "I'd rather not wait, so I drop the rope.",
                     "Without looking back, I drop the rope.", "I drop the rope without breaking stride.",
                     "I drop the rope without dropping the torch."):
            with self.subTest(line=line):
                bound, left = self.binds(line, [drop], "coil")
                self.assertNotIn("coil", left)
        legacy, said, bound, _ = self.play("I drop the rope without dropping the torch.", [dict(kind="drop", item="torch")])
        self.assertEqual(said.how, "own")
        self.assertIsNone(bound.ref, "the torch the player kept was bound")

    def test_without_reaches_a_coordinated_object_but_not_a_coordinated_deed(self):
        torch = dict(kind="drop", item="torch")
        self.withheld("I climb the wall without dropping the rope and the torch.", [torch])
        bound, left = self.binds("I climb the wall without dropping the rope and drop the torch.", [torch], "light")
        self.assertEqual(left, ["coil"])

    def test_an_inability_about_another_deed_withholds_nothing(self):
        # (f927) "Can't" refuses the step only when the step's own verb follows it; it never carries to a coordinated deed.
        for line, item, uid in (("I can't hold on and drop the rope.", "rope", "coil"),
                                ("I can't stay awake and set the torch down.", "torch", "light"),
                                ("I cannot keep my grip and let the rope fall.", "rope", "coil"),
                                ("I cannot help but drop the rope.", "rope", "coil"),
                                ("We can't help but set the torch down.", "torch", "light"),
                                ("I can't believe I'm dropping this rope.", "rope", "coil"),
                                ("Can't hurt to drop the torch here.", "torch", "light"),
                                ("I can't not drop the rope.", "rope", "coil"),
                                ("I would rather not keep the torch and drop it.", "torch", "light"),
                                ("I can't resist and drop the rope.", "rope", "coil")):
            with self.subTest(line=line):
                legacy, said, bound, left = self.play(line, [dict(kind="drop", item=item)])
                self.assertNotEqual(said.how, "withheld", (line, said))
                self.assertEqual(bound.ref.id if bound.ref else None, uid, line)
                self.assertNotIn(uid, left, "the drop the player made did not happen")
        legacy, said, bound, left = self.play("I can't keep the torch and sell it.", [dict(kind="sell", item="torch")], kind="sell")
        self.assertEqual((said.how, bound.ref.id if bound.ref else None), ("own", "light"))

    def test_an_adverb_before_the_denial_still_denies_the_step(self):
        for line, item, uid in (("I really can't drop the rope.", "rope", "coil"), ("I truly don't set the torch down.", "torch", "light"),
                                ("I simply refuse to drop the rope.", "rope", "coil")):
            with self.subTest(line=line):
                legacy, said, bound, left = self.play(line, [dict(kind="drop", item=item)])
                self.assertEqual((said.how, bound.ref), ("withheld", None), line)
                self.assertIn(uid, left, "the item the player kept left the pack")
        self.withheld("I honestly cannot sell the torch.", [dict(kind="sell", item="torch")], kind="sell")

    def test_without_dropping_a_thing_that_is_no_item_still_drops(self):
        bound, left = self.binds("I drop the rope without dropping my guard.", [dict(kind="drop", item="rope")], "coil")
        self.assertNotIn("coil", left)

    def test_words_that_only_contain_the_letters_are_untouched(self):
        pack = [good("rope", "coil"), good("torch", "light"), good("cloth", "canteen", name="canteen")]
        for line, item, uid in (("I decant the oil and drop the rope.", "rope", "coil"), ("I drop the canteen.", "canteen", "canteen"),
                                ("Cannotation aside, I drop the rope.", "rope", "coil"),
                                ("At Cantwell's gate I drop the rope.", "rope", "coil")):
            with self.subTest(line=line):
                legacy, said, bound, left = self.play(line, [dict(kind="drop", item=item)], pack=pack)
                self.assertNotEqual(said.how, "withheld", line)
                self.assertEqual(bound.ref.id if bound.ref else None, uid, line)

    def test_a_second_character_is_bound_by_their_own_id_and_their_own_denial(self):
        drop = dict(kind="drop", item="rope")
        theirs = [good("rope", "their-coil"), good("torch", "their-light")]
        legacy, said, bound, left = self.play("I can't drop the rope.", [drop], who="second", other=theirs)
        self.assertEqual((said.how, bound.ref), ("withheld", None))
        legacy, said, bound, left = self.play("I can't wait to drop the rope.", [drop], who="second", other=theirs)
        self.assertEqual((said.how, bound.ref.id, bound.ref.owner), ("own", "their-coil", "second"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
