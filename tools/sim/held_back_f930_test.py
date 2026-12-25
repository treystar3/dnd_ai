"""(f930) A step the player says they are not doing is answered "You hold off for now." (owner's pick 5, 2026-12-13), for those
lines only: a thing truly not carried keeps today's line, nothing moves and no time passes, and the line shows once."""
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, holding, inventory, ledger, pools
from ui import console
from ui.gui.handoff import AcceptedInput

HOLD = "You hold off for now."
NOT_CARRIED = "You aren't carrying that."
FISH = dict(kind="move", destination="river")


def good(kind, uid, **fields):
    return inventory.make_good(kind).model_copy(update={"uid": uid, **fields})


PACK = (good("rope", "coil"), good("torch", "light"), good("bandage", "wrap"))


def step(kind, item, **more):
    return dict(kind=kind, item=item, **more)


def held_state(ws, who):
    """What a held-back step could change, as saved: the clock, the character's things and coin, their place's ground, and every
    person's possessions there (a gift)."""
    player = ws.store.load_player(who)
    c = player.character
    place = ws.store.load_place(player.location)
    return (ws.minutes, player.location, c.coins, [i.model_dump_json() for i in (*c.inventory, *player.stash, *c.key_items)],
            sorted(str(v) for v in c.equipment.values()), place.model_dump_json(),
            {n.id: [i.uid for i in n.possessions] for n in ws.present})


class HeldBack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        cls.shown = simlib.quiet_console()

    def play(self, line, plan, *, town="willowmead", to_first=False):
        """Plays the line as the game does; returns what the page showed, what was read at each item step, and what changed."""
        minutes = 1500 if town == "parth" else 600
        with closing(simlib.campaign("held_back_f930", seed=7, minutes=minutes, location=town)) as game:
            ws = game.scene
            if town == "parth":
                ws.enter("parth")
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [lot.model_copy(deep=True) for lot in PACK]
            player.character.health = pools.maximum(player.character, "health") / 2      # (f890) hurt: a use that would mend nothing is refused
            ws.store.save_player(player)
            if to_first:
                first = ws.present[0]
                line = line.replace("NPC", first.name.split()[0])
                plan = [{**p, "target": first.id} if p.get("kind") == "give" else p for p in plan]
            self.stub.plan = plan
            seen = []
            run_checks = ws.run_checks

            def observe(intent, text):
                if intent.item:
                    seen.append(ws.step_words(intent, text, stock=list(player.character.inventory)))
                return run_checks(intent, text)

            before = held_state(ws, ws.acting)
            del self.shown[:]
            with patch.object(ws, "run_checks", observe):
                ws.turn(line)
            self.assertFalse(ws.last_crash, ws.last_failure)
            after = held_state(ws, ws.acting)
            notes = [text for kind, text in self.shown if kind == "note"]
            pack = [lot.uid for lot in ws.store.load_player().character.inventory]
            return dict(notes=notes, pack=pack, said=seen, unchanged=before == after, rows=list(ledger.last()), line=line)

    def held(self, line, plan, **kwargs):
        got = self.play(line, plan, **kwargs)
        self.assertEqual(got["notes"].count(HOLD), 1, (got["line"], got["notes"]))
        self.assertFalse(set(got["notes"]) & {NOT_CARRIED, "You don't have that.", "You have nothing like that you can use."},
                         (got["line"], got["notes"]))
        return got

    def nothing_happened(self, got):
        self.assertTrue(got["unchanged"], (got["line"], "time passed or the world changed for a held-back step"))
        self.assertEqual({row["kind"] for row in got["rows"]}, {"refused"}, (got["line"], got["rows"]))
        self.assertEqual([row["why"] for row in got["rows"]], [HOLD.rstrip(".")], got["line"])

    def test_a_held_back_drop_says_hold_off_instead_of_not_carrying(self):
        for line in ("I don't drop the rope.", "I won't set the rope down here.", "I never drop my rope.",
                     "I do not leave the rope behind."):
            with self.subTest(line=line):
                got = self.held(line, [step("drop", "rope")])
                self.assertIn("coil", got["pack"], line)
                self.nothing_happened(got)

    def test_every_handler_reading_the_step_holds_off_instead_of_its_missing_line(self):
        for line, plan in (("I don't throw the rope away.", [step("discard", "rope")]),
                           ("I won't use the bandage yet.", [step("use", "bandage")]),
                           ("I don't sell the torch.", [step("sell", "torch")]),
                           ("I won't pick up the stone.", [step("pick_up", "stone")]),
                           ("I don't put the rope in the box.", [step("store", "rope")]),
                           ("I don't take the rope out of the box.", [step("retrieve", "rope")])):
            with self.subTest(line=line):
                got = self.held(line, plan)
                self.assertEqual(sorted(got["pack"]), ["coil", "light", "wrap"], line)
                self.nothing_happened(got)

    def test_a_held_back_gift_is_not_handed_over_or_weighed(self):
        for line in ("I don't give the torch to NPC.", "I can't give NPC the torch.", "I won't hand NPC my torch."):
            with self.subTest(line=line):
                got = self.held(line, [step("give", "torch")], town="parth", to_first=True)
                self.assertIn("light", got["pack"], got["line"])
                self.assertNotIn("Kept.", got["notes"], got["line"])
                self.nothing_happened(got)

    def test_a_conditional_gift_is_still_weighed_by_the_give_handler(self):
        got = self.play("I give NPC the torch if she helps me.", [step("give", "torch")], town="parth", to_first=True)
        self.assertNotIn(HOLD, got["notes"], got["line"])

    def test_a_thing_truly_not_carried_keeps_todays_line(self):
        for line, plan, today in (("I drop the lantern.", [step("drop", "lantern")], NOT_CARRIED),
                                  ("I throw the lantern away.", [step("discard", "lantern")], "You don't have that."),
                                  ("I use the salve.", [step("use", "salve")], "You have nothing like that you can use."),
                                  ("I sell the lantern.", [step("sell", "lantern")], NOT_CARRIED)):
            with self.subTest(line=line):
                got = self.play(line, plan)
                self.assertIn(today, got["notes"], (line, got["notes"]))
                self.assertNotIn(HOLD, got["notes"], line)

    def test_a_deed_only_inside_quoted_speech_is_not_counted_as_held_back(self):
        got = self.play('I say "drop the rope" to nobody.', [step("drop", "rope")])
        self.assertNotIn(HOLD, got["notes"], got["notes"])
        self.assertTrue(all(not said.held_back for said in got["said"]), got["said"])

    def test_unable_rather_not_and_without_forms_hold_off(self):
        for line in ("I can't drop the rope.", "I cannot drop the rope here.", "I would rather not drop the rope.",
                     "I’d rather not set the rope down.", "I climb the wall without dropping the rope."):
            with self.subTest(line=line):
                got = self.held(line, [step("drop", "rope")])
                self.assertIn("coil", got["pack"], line)
                self.nothing_happened(got)

    def test_a_condition_is_not_a_denial_and_keeps_todays_line(self):
        # (f930) Pick 5 is for lines that say the step is not done; a condition keeps today's refusal.
        for line, plan, kept in (("If Marek returns, I drop the rope.", [step("drop", "rope")], "coil"),
                                 ("I drop the rope unless the tide turns.", [step("drop", "rope")], "coil"),
                                 ("I'll drop the torch if the bridge holds.", [step("drop", "torch")], "light"),
                                 ("I fish; I drop the torch, if that's alright.", [FISH, step("drop", "torch")], "light"),
                                 ("If I'm hurt, I use the bandage.", [step("use", "bandage")], "wrap")):
            with self.subTest(line=line):
                got = self.play(line, plan)
                self.assertNotIn(HOLD, got["notes"], line)
                self.assertIn(kept, got["pack"], line)
                self.assertTrue(all(not said.held_back for said in got["said"]), got["said"])

    def test_cant_about_another_deed_does_not_hold_off_any_kind(self):
        for line, plan, gone in (("I can't believe I'm throwing the rope away.", [step("discard", "rope")], "coil"),
                                 ("I can't hold on and drop the rope.", [step("drop", "rope")], "coil"),
                                 ("I fish; I can't believe I'm dropping the torch.", [FISH, step("drop", "torch")], None),
                                 ("I can't help but use the bandage.", [step("use", "bandage")], None)):
            with self.subTest(line=line):
                got = self.play(line, plan)
                self.assertNotIn(HOLD, got["notes"], line)
                self.assertTrue(all(not said.held_back for said in got["said"]), got["said"])
                if gone:
                    self.assertNotIn(gone, got["pack"], line)
        got = self.play("I cannot help but give NPC the torch.", [step("give", "torch")], town="parth", to_first=True)
        self.assertNotIn(HOLD, got["notes"], got["line"])

    def test_an_adverb_before_the_denial_holds_off(self):
        for line, plan, kept in (("I really can't drop the rope.", [step("drop", "rope")], "coil"),
                                 ("I honestly won't sell the torch.", [step("sell", "torch")], "light")):
            with self.subTest(line=line):
                got = self.held(line, plan)
                self.assertIn(kept, got["pack"], line)
                self.nothing_happened(got)

    def test_cant_wait_to_is_eager_and_drops(self):
        for line in ("I can't wait to drop the rope.", "I cannot wait to set the rope down."):
            with self.subTest(line=line):
                got = self.play(line, [step("drop", "rope")])
                self.assertNotIn("coil", got["pack"], line)
                self.assertNotIn(HOLD, got["notes"], line)

    def test_one_step_held_back_does_not_stop_the_other_and_shows_once(self):
        for line, plan, gone, kept in (
                ("I don't drop the rope, but I drop the torch.", [step("drop", "rope"), step("drop", "torch")], "light", "coil"),
                ("I drop the torch but I won't drop the rope.", [step("drop", "torch"), step("drop", "rope")], "light", "coil"),
                ("I won't drop the rope, and I use the bandage.", [step("drop", "rope"), step("use", "bandage")], "wrap", "coil"),
                ("I won't pick up the stone, and I drop the torch.", [step("pick_up", "stone"), step("drop", "torch")], "light", "coil")):
            with self.subTest(line=line):
                got = self.held(line, plan)
                self.assertNotIn(gone, got["pack"], (line, "the step not held back was not done"))
                self.assertIn(kept, got["pack"], line)

    def test_two_held_back_steps_show_the_line_once(self):
        got = self.held("I won't drop the rope or the torch.", [step("drop", "rope"), step("drop", "torch")])
        self.assertEqual(sorted(got["pack"]), ["coil", "light", "wrap"])
        self.assertTrue(got["unchanged"])

    def test_a_repaired_step_still_holds_off(self):
        got = self.held("I fish; I can't drop the rope.", [FISH, step("drop", "rope")])
        self.assertIn("coil", got["pack"])
        self.assertTrue(any(said.held_back for said in got["said"]), got["said"])

    def test_the_binder_tells_held_back_from_not_carried(self):
        got = self.play("I don't drop the rope.", [step("drop", "rope")])
        said = got["said"][0]
        self.assertTrue(said.held_back, said)
        got = self.play("I drop the lantern.", [step("drop", "lantern")])
        self.assertFalse(got["said"][0].held_back, got["said"][0])
        self.assertEqual(holding.Said("I drop it.", "own").held_back, False)

    def test_a_second_character_holds_off_with_their_own_pack(self):
        with closing(simlib.campaign("held_back_f930_two", seed=7, location="willowmead")) as game:
            simlib.notes_seen(game.scene)
            first = game.scene.player_of(game.scene.acting)
            first.character.inventory = [lot.model_copy(deep=True) for lot in PACK]
            game.store.save_player(first)
            guest = simlib.copy_for_guest(game.store.load_player(), "second")
            guest.character.name = "Second"
            guest.character.inventory = [lot.model_copy(update={"uid": "their-" + lot.uid}, deep=True) for lot in PACK]
            game.store.save_player(guest, "second")
            other = game.session.scene(game.catalog, game.store.load_player("second"), out=console.channel())
            simlib.notes_seen(other)
            before = held_state(other, "second")
            self.stub.plan = [step("drop", "rope")]
            del self.shown[:]
            assert other.store.input_outcomes.reserve(other.acting, "f930", "I don't drop the rope.") == "accepted"
            other.play(AcceptedInput("I don't drop the rope.", "f930", "I don't drop the rope."))
            self.assertFalse(other.last_crash, other.last_failure)
            notes = [text for kind, text in self.shown if kind == "note"]
            self.assertEqual(notes.count(HOLD), 1, notes)
            self.assertNotIn(NOT_CARRIED, notes)
            self.assertEqual(held_state(other, "second"), before, "the second character's things changed")
            self.assertIn("coil", [lot.uid for lot in game.store.load_player().character.inventory])
            with actor.bind(actor.actor_of(other)):
                rows = list(ledger.last())
            self.assertEqual([(row["kind"], row["of"], row["why"]) for row in rows], [("refused", "second", HOLD.rstrip("."))], rows)


if __name__ == "__main__":
    unittest.main(verbosity=2)
