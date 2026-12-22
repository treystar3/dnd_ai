"""(f928) When a step's own words cannot be told, the reader's item binds only for a line that names it and holds no if, unless
or holding-back word (owner's pick 3, 2026-12-13)."""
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
LOOK = dict(kind="look")
PACK = (good("rope", "coil"), good("torch", "light"), good("lamp_oil", "lamp", name="lamp"))


def step(kind="drop", item="rope"):
    return dict(kind=kind, item=item)


def echo(line, item):
    """A narrated talk echo of the line, which repair removes."""
    return [step(item=item), dict(kind="talk", speech=line)]


class WordsNotTold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        simlib.quiet_console()

    def play(self, line, plan, *, kind="drop", pack=PACK, who=None, other=None):
        """Read the step at dispatch as c307's test does; returns what was read and bound."""
        with closing(simlib.campaign("binder_none_f928", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [lot.model_copy(deep=True) for lot in pack]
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
                    seen.append((said, holding.bind(ws, who or ws.acting, kind, intent.item, said, ("pack",))))
                return run_checks(intent, text)

            with patch.object(ws, "run_checks", observe):
                ws.turn(line)
            self.assertFalse(ws.last_crash, ws.last_failure)
            self.assertEqual(len(seen), 1, (line, plan, ws.last_interpret))
            return seen[0]

    def bound(self, line, plan, uid, how="none", **kwargs):
        said, bound = self.play(line, plan, **kwargs)
        self.assertEqual(said.how, how, (line, said))
        self.assertEqual(bound.ref.id if bound.ref else None, uid, (line, said))
        if uid is None:
            self.assertEqual((bound.how, bound.refusal), ("nothing", ""), line)
        return said, bound

    def test_a_condition_or_holding_back_word_lets_no_untold_step_use_the_reader_item(self):
        for line in ("I fish; I consider dropping the rope.", "I fish; if Marek returns, drop the rope.",
                     "I fish; unless the tide turns, I drop the rope.", "I fish; I'll drop the rope if the bridge holds.",
                     "I fish, and if the boat comes back I set the rope down."):
            with self.subTest(line=line):
                self.bound(line, [FISH, step()], None)
        self.bound("Drop the torch if Marek returns.", echo("Drop the torch if Marek returns.", "torch"), None)

    def test_a_plain_untold_line_that_names_the_reader_item_still_binds_it(self):
        for line, plan in (("I fish; I drop the rope.", [FISH, step()]),
                           ("I fish, then I set the rope down by the bank.", [FISH, step()]),
                           ("I drop the rope.", echo("I drop the rope.", "rope")),
                           ("I drop the rope while watching the river.", [step(), LOOK])):
            with self.subTest(line=line):
                self.bound(line, plan, "coil")

    def test_a_line_naming_a_different_item_than_the_reader_binds_nothing(self):
        for line, plan in (("I fish; I drop the torch.", [FISH, step()]),
                           ("I drop the torch while watching the river.", [step(), LOOK]),
                           ("I fish; I drop the lantern.", [FISH, step()]),
                           ("I drop the lantern.", echo("I drop the lantern.", "rope"))):
            with self.subTest(line=line):
                self.bound(line, plan, None)

    def test_a_deed_word_inside_the_item_name_does_not_name_it(self):
        # (f928) Only object words name the item: "fish" in "I fish" is no "fishing rope", "look" no "lookout glass".
        pack = (good("rope", "coil", name="fishing rope"), good("torch", "light"), good("lamp_oil", "glass", name="lookout glass"))
        for line, plan in (("I fish; I drop the torch.", [FISH, step(item="fishing rope")]),
                           ("I fish; I let the torch fall.", [FISH, step(item="fishing rope")]),
                           ("I look around, then drop the torch.", echo("I look around, then drop the torch.", "lookout glass"))):
            with self.subTest(line=line):
                self.bound(line, plan, None, pack=pack)
        for line, plan, uid in (("I fish; I drop the fishing rope.", [FISH, step(item="fishing rope")], "coil"),
                                ("I fish; I let the rope fall.", [FISH, step(item="fishing rope")], "coil"),
                                ("I look around, then set the lookout glass down.",
                                 echo("I look around, then set the lookout glass down.", "lookout glass"), "glass")):
            with self.subTest(line=line):
                self.bound(line, plan, uid, pack=pack)

    def test_an_if_in_a_line_that_names_the_item_binds_nothing(self):
        for line in ("I fish; I drop the rope if the boat leaves.", "I fish; if it gets dark I drop the rope."):
            with self.subTest(line=line):
                self.bound(line, [FISH, step()], None)

    def test_a_second_kind_and_item_sell_and_give(self):
        for kind, plain, held, other in (
                ("sell", "I fish; I sell the torch.", "I fish; I sell the torch if the price is fair.",
                 ("I sell the rope while watching the river.", [step("sell", "torch"), LOOK])),
                ("give", "I fish; I give the torch to Marek.", "I fish; I'd give the torch to Marek unless he lies.",
                 ("I give the rope away while watching the river.", [step("give", "torch"), LOOK]))):
            read = step(kind, "torch")
            with self.subTest(kind=kind, line=plain):
                self.bound(plain, [FISH, read], "light", kind=kind)
            with self.subTest(kind=kind, line=held):
                self.bound(held, [FISH, read], None, kind=kind)
            with self.subTest(kind=kind, line=other[0]):
                self.bound(*other, None, kind=kind)

    def test_a_second_character_is_bound_by_their_own_id_and_their_own_line(self):
        theirs = [good("rope", "their-coil"), good("torch", "their-light")]
        said, bound = self.bound("I fish; I drop the rope.", [FISH, step()], "their-coil", who="second", other=theirs)
        self.assertEqual(bound.ref.owner, "second")
        self.bound("I fish; I consider dropping the rope.", [FISH, step()], None, who="second", other=theirs)
        self.bound("I fish; I drop the torch.", [FISH, step()], None, who="second", other=theirs)

    def test_an_own_clause_is_judged_as_before_and_carries_no_line(self):
        for line, plan, uid in (("I drop the torch.", [step(item="torch")], "light"),
                                ("I drop the torch, then examine the rope.", [step(item="torch"), LOOK], "light"),
                                ("I drop the lamp.", [step()], None),
                                ("I inspect the torch, then drop the rope.", [LOOK, step(item="")], "coil")):
            with self.subTest(line=line):
                said, _ = self.bound(line, plan, uid, how="own")
                self.assertEqual(said.line, "")

    def test_the_b4_review_boundaries_are_what_the_rule_makes_them(self):
        # (a) A repaired negative: ruling A's veto already held; now the denial word alone withholds the reader's item.
        self.bound("I fish; don't drop the torch.", [FISH, step(item="torch")], None)
        self.bound("Don't drop the torch.", echo("Don't drop the torch.", "torch"), None)
        self.bound("I fish; don't drop the torch and I drop the rope.", [FISH, step()], None)
        # (c) No own clause, and the line names a different thing than the reader's: nothing; the lamp itself still binds.
        self.bound("I set the lamp down so I can rest.", [step()], None)
        self.bound("I set the lamp down so I can rest.", [step(item="lamp")], "lamp", how="own")
        # (b) A spoken saved title read as a drop is an own clause; pick 3 does not reach it, so the meal still binds.
        meal = [good("hearty_meal", "deer", origin="prey_animal", title="Reed Supper"), good("torch", "light")]
        self.bound("I say \u201cReed Supper\u201d.", [step(item="hearty meal")], "deer", how="own", pack=meal)


if __name__ == "__main__":
    unittest.main(verbosity=2)
