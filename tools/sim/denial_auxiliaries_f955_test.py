"""(f955) A denial of a step's own verb holds the step off even when an auxiliary or a verb of wanting stands between them ("I'm not
going to drop the rope", "I really don't want to", "I'd rather not be dropping"): the owner's follow-up to f927, 2026-12-21. The
lines f927 protected, a denial of another verb, "not only", a question, a double negative and quoted speech play as before."""
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, inventory, ledger, pools
from ui import console
from ui.gui.handoff import AcceptedInput

HOLD = "You hold off for now."
FISH = dict(kind="move", destination="river")


def good(kind, uid):
    return inventory.make_good(kind).model_copy(update={"uid": uid})


PACK = (good("rope", "coil"), good("torch", "light"), good("bandage", "wrap"), good("lamp_oil", "oil"))
ROPE = [dict(kind="drop", item="rope")]
BOTH = [dict(kind="drop", item="rope"), dict(kind="drop", item="torch")]


def held_state(ws, who):
    """What a held-back step could change, as saved: the clock, the character's things and coin, their place's ground, and what
    everyone present holds."""
    player = ws.store.load_player(who)
    c = player.character
    place = ws.store.load_place(player.location)
    return (ws.minutes, player.location, c.coins, [i.model_dump_json() for i in (*c.inventory, *player.stash, *c.key_items)],
            sorted(str(v) for v in c.equipment.values()), place.model_dump_json(),
            {n.id: [i.uid for i in n.possessions] for n in ws.present})


class DenialAuxiliaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        cls.shown = simlib.quiet_console()

    def play(self, line, plan, *, town="willowmead", to_first=False):
        """Plays the line as the game does; returns what the page showed, what was read at each item step, and what changed."""
        with closing(simlib.campaign("denial_auxiliaries_f936", seed=7, minutes=1500 if town == "parth" else 600,
                                     location=town)) as game:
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
            notes = [text for kind, text in self.shown if kind == "note"]
            pack = sorted(lot.uid for lot in ws.store.load_player().character.inventory if lot.uid in {"coil", "light", "wrap", "oil"})
            return dict(notes=notes, pack=pack, said=seen, unchanged=before == held_state(ws, ws.acting),
                        rows=list(ledger.last()), line=line)

    def held_off(self, line, plan, kept, **kwargs):
        """The step is held off: the thing stays, the owner's line shows once, no time passes and nothing in the world changes."""
        got = self.play(line, plan, **kwargs)
        self.assertEqual(got["notes"].count(HOLD), 1, (got["line"], got["notes"]))
        self.assertIn(kept, got["pack"], (got["line"], "the thing the player kept left the pack"))
        self.assertTrue(got["unchanged"], (got["line"], "time passed or the world changed for a held-back step"))
        self.assertEqual([(row["kind"], row["why"]) for row in got["rows"]], [("refused", HOLD.rstrip("."))], got["line"])
        return got

    def test_every_auxiliary_between_a_denial_and_drop_holds_the_rope(self):
        for line in ("I'm not going to drop the rope.", "I'm not gonna drop the rope.", "I'm not about to drop the rope.",
                     "I'm not planning to drop the rope.", "I'm not planning on dropping the rope.",
                     "I really don't want to drop the rope.", "I'm not wanting to drop the rope.",
                     "I honestly don't wish to drop the rope.", "I truly don't intend to drop the rope.",
                     "I'm not intending to drop the rope.", "I really don't mean to drop the rope.",
                     "I really don't care to drop the rope.", "I'm not willing to drop the rope.", "I'm not ready to drop the rope.",
                     "I'm not prepared to drop the rope.", "I'm not able to drop the rope.", "I'm not allowed to drop the rope.",
                     "I'm not supposed to drop the rope.", "I really don't have to drop the rope.",
                     "I really don't need to drop the rope.", "I really won't be dropping the rope.",
                     "I'd rather not be dropping the rope.", "I'm not going to be able to drop the rope.",
                     "I'm not going to set the rope down.", "We're not going to drop the rope."):
            with self.subTest(line=line):
                self.held_off(line, ROPE, "coil")

    def test_each_auxiliary_holds_in_its_plain_and_ing_forms(self):
        # (f955) The list's words in the other form each reads naturally in; each line played on the base dropped the rope.
        for line in ("I'm not planning to drop the rope.", "I'm not meaning to drop the rope.", "I'm not wishing to drop the rope.",
                     "I'm not having to drop the rope.", "I'm not needing to drop the rope.", "I'm not trying to drop the rope.",
                     "I'm not looking to drop the rope.", "I'm not hoping to drop the rope.", "I'm not aiming to drop the rope.",
                     "I can't try to drop the rope.", "I'd rather not look to drop the rope.",
                     "I refuse to plan on dropping the rope."):
            with self.subTest(line=line):
                self.held_off(line, ROPE, "coil")

    def test_an_adverb_or_even_around_the_denial_still_denies(self):
        # (f955) The base dropped the rope for each but the last, which "don't" already held.
        for line in ("I'm really not going to drop the rope.", "I'm simply not going to drop the rope.",
                     "I am definitely not going to drop the rope.", "I'm not even going to drop the rope.",
                     "I'm not even dropping the rope.", "I don't even want to drop the rope."):
            with self.subTest(line=line):
                self.held_off(line, ROPE, "coil")

    def test_be_takes_only_an_ing_form_after_it(self):
        # (f955) "Be put off" is a passive, no deed: the drop after it is done, as on the base.
        for line in ("I'm not going to be put off, I drop the rope.", "I'm not going to be put down, I drop the rope."):
            with self.subTest(line=line):
                got = self.play(line, ROPE)
                self.assertEqual(("coil" in got["pack"], got["notes"].count(HOLD)), (False, 0), line)
        self.held_off("I won't be dropping the rope.", ROPE, "coil")

    # (f955) (line, plan, base: rope kept and held, now: rope kept and held, why a careful reader takes it so).
    NOT_ONLY = (
        ("I'm not simply dropping the rope.", ROPE, (True, 1), (False, 0), "not simply dropping: dropped, and more besides"),
        ("I'm not solely dropping the rope.", ROPE, (True, 1), (False, 0), "not solely dropping: dropped, and more besides"),
        ("I'm not merely dropping the rope.", ROPE, (True, 1), (False, 0), "not merely dropping: dropped, and more besides"),
        ("I'm not only dropping the rope, I'm dropping the torch too.", BOTH, (True, 1), (False, 0), "both are dropped"),
        ("I'm not just dropping the rope, I'm throwing it.", ROPE, (False, 0), (False, 0), "thrown is let go: never a denial"),
        ("I won't simply drop the rope and run.", ROPE, (True, 1), (True, 1), "won't refuses the deed, as WITHHELD reads it"),
        ("I really won't simply drop the rope and run.", ROPE, (True, 1), (True, 1), "the same line with an adverb, the same answer"),
    )

    def test_not_only_merely_simply_solely_after_not_do_the_deed(self):
        for line, plan, base, now, why in self.NOT_ONLY:
            with self.subTest(line=line, why=why):
                got = self.play(line, plan)
                self.assertEqual(("coil" in got["pack"], got["notes"].count(HOLD)), now, (line, why, "base gave", base))

    def test_the_auxiliary_reading_matches_the_plain_denial(self):
        # (f955) Each pair: the base held the "won't" line and played the "not going to" one; now they agree.
        for going, plain, plan, kwargs in (
                ("I'm not going to drop the rope unless she asks.", "I won't drop the rope unless she asks.", ROPE, {}),
                ("I'm not going to sell the torch for less than ten.", "I won't sell the torch for less than ten.",
                 [dict(kind="sell", item="torch")], dict(town="parth")),
                ("I'm not going to drop the rope and drop the torch instead.",
                 "I won't drop the rope and drop the torch instead.", BOTH, {})):
            with self.subTest(line=going):
                got, want = self.play(going, plan, **kwargs), self.play(plain, plan, **kwargs)
                self.assertEqual((got["pack"], got["notes"].count(HOLD)), (want["pack"], want["notes"].count(HOLD)), going)
                self.assertEqual(got["notes"].count(HOLD), 1, going)

    def test_the_plain_progressive_and_a_plain_dont_still_hold_as_before(self):
        # (f955) f927 already read these; the auxiliaries must not unsettle them.
        for line in ("I'm not dropping the rope.", "I won't be dropping the rope.", "I don't want to drop the rope.",
                     "I don't have to drop the rope.", "I don't need to drop the rope."):
            with self.subTest(line=line):
                self.held_off(line, ROPE, "coil")

    def test_curly_apostrophes_hold_the_same_as_straight(self):
        for line in ("I’m not going to drop the rope.", "I really don’t want to drop the rope.", "I’d rather not be dropping the rope.",
                     "We’re not about to drop the rope."):
            with self.subTest(line=line):
                self.held_off(line, ROPE, "coil")

    def test_a_second_kind_and_item_hold_off_through_an_auxiliary(self):
        for line, plan, kept, kwargs in (
                ("I'm not going to sell the torch.", [dict(kind="sell", item="torch")], "light", {}),
                ("I'm not about to sell the torch.", [dict(kind="sell", item="torch")], "light", dict(town="parth")),
                ("I'm not going to give NPC the lamp oil.", [dict(kind="give", item="lamp oil")], "oil",
                 dict(town="parth", to_first=True)),
                ("I'm not going to use the bandage yet.", [dict(kind="use", item="bandage")], "wrap", {}),
                ("I'm not going to discard the rope.", [dict(kind="discard", item="rope")], "coil", {}),
                ("I'm not going to stow the rope.", [dict(kind="store", item="rope")], "coil", {}),
                ("I'm not going to retrieve the rope.", [dict(kind="retrieve", item="rope")], "coil", {})):
            with self.subTest(line=line):
                self.held_off(line, plan, kept, **kwargs)

    def test_one_step_denied_through_an_auxiliary_does_not_stop_the_other(self):
        for line, plan, gone, kept in (
                ("I'm not going to drop the rope, but I drop the torch.", BOTH, "light", "coil"),
                ("I drop the torch, but I'm not about to drop the rope.", BOTH[::-1], "light", "coil"),
                ("I'm not going to drop the rope, and I use the bandage.", [ROPE[0], dict(kind="use", item="bandage")], "wrap", "coil")):
            with self.subTest(line=line):
                got = self.play(line, plan)
                self.assertEqual(got["notes"].count(HOLD), 1, (line, got["notes"]))
                self.assertNotIn(gone, got["pack"], (line, "the step not held back was not done"))
                self.assertIn(kept, got["pack"], line)

    def test_a_second_character_holds_their_own_step_by_their_id(self):
        line = "I'm not going to drop the rope."
        with closing(simlib.campaign("denial_auxiliaries_f936_two", seed=7, location="willowmead")) as game:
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
            self.stub.plan = ROPE
            del self.shown[:]
            assert other.store.input_outcomes.reserve(other.acting, "f955", line) == "accepted"
            other.play(AcceptedInput(line, "f955", line))
            self.assertFalse(other.last_crash, other.last_failure)
            notes = [text for kind, text in self.shown if kind == "note"]
            self.assertEqual(notes.count(HOLD), 1, notes)
            self.assertEqual(held_state(other, "second"), before, "the second character's things changed")
            self.assertIn("their-coil", [lot.uid for lot in game.store.load_player("second").character.inventory])
            self.assertIn("coil", [lot.uid for lot in game.store.load_player().character.inventory])
            with actor.bind(actor.actor_of(other)):
                rows = list(ledger.last())
            self.assertEqual([(row["kind"], row["of"], row["why"]) for row in rows], [("refused", "second", HOLD.rstrip("."))], rows)

    # (f955) Lines that play as the branch's base played them (recorded on a copy of b653ca8f): (line, plan, rope kept, held).
    AS_BEFORE = (
        ("I can't wait to drop the rope.", ROPE, False, 0),
        ("I can't believe I'm dropping the rope.", ROPE, False, 0),
        ("I can't help but drop the rope.", ROPE, False, 0),
        ("I can't resist dropping the rope.", ROPE, False, 0),
        ("It can't hurt to drop the rope.", ROPE, False, 0),
        ("I'm not going to wait any longer, I drop the rope.", ROPE, False, 0),
        ("I don't want to carry it, so I drop the rope.", ROPE, False, 0),
        ("Can't hurt to drop the rope.", ROPE, False, 0),
        ("I'm not going to stand here and drop the rope.", ROPE, True, 1),          # (f1176) the denial reaches the coordinated deed
        ("Am I not going to drop the rope?", ROPE, False, 0),
        ("I'm not going to not drop the rope.", ROPE, False, 0),
        ('I shout "I\'m not going to drop the rope!" and drop the rope.', ROPE, False, 0),
        ("I cant drop the rope.", ROPE, False, 0),
        ("I cant wait to drop the rope.", ROPE, False, 0),
        ("I'm not afraid to drop the rope.", ROPE, False, 0),
        ("I'm not going to keep the rope, I drop it.", ROPE, False, 0),
    )

    def test_protected_lines_play_as_before(self):
        for line, plan, kept, held in self.AS_BEFORE:
            with self.subTest(line=line):
                got = self.play(line, plan)
                self.assertEqual(("coil" in got["pack"], got["notes"].count(HOLD)), (kept, held), line)

    def test_a_name_holding_the_words_is_no_denial(self):
        global PACK
        kept = PACK
        PACK = (*kept, inventory.make_good("cloth").model_copy(update={"uid": "flag", "name": "I'm Not Going To Sell"}))
        try:
            got = self.play("I'm Not Going To Sell hangs on my stall as I sell the torch.", [dict(kind="sell", item="torch")],
                            town="parth")
        finally:
            PACK = kept
        # (f955) As the base played it: the sale is not settled from this line, but nothing in the name holds it off.
        self.assertEqual(("light" in got["pack"], got["notes"].count(HOLD)), (True, 0), got["notes"])
        self.assertTrue(got["said"] and not any(said.held_back or said.how == "withheld" for said in got["said"]), got["said"])

    def test_not_only_still_does_both_steps(self):
        for line in ("I'm not only going to drop the rope, I'll drop the torch too.",
                     "I'm not simply going to drop the rope, I'm going to drop the torch as well."):
            with self.subTest(line=line):
                got = self.play(line, BOTH)
                self.assertNotIn(HOLD, got["notes"], line)
                self.assertFalse({"coil", "light"} & set(got["pack"]), (line, got["pack"]))

    def test_not_only_or_merely_doing_it_is_no_denial(self):
        # (f955) Before f955 "only" and "merely" were read as adverbs of the denial and these held the rope.
        for line, plan, gone in (("I'm not only dropping the rope, I'm dropping the torch too.", BOTH, {"coil", "light"}),
                                 ("I'm not merely dropping the rope.", ROPE, {"coil"})):
            with self.subTest(line=line):
                got = self.play(line, plan)
                self.assertNotIn(HOLD, got["notes"], line)
                self.assertFalse(gone & set(got["pack"]), (line, got["pack"]))

    def test_without_wanting_to_is_reluctance_and_plays_as_before(self):
        # (f955) "Without <verb>ing" is f927's alone: these drop the rope as the base did, the deed done or untold.
        for line in ("I let go of the rope without wanting to drop it.", "I let the rope fall, without wanting to drop it.",
                     "Without wanting to drop the rope, I let go of it.", "I toss the rope aside without wanting to drop the torch.",
                     "Without wanting to drop the rope, I climb.", "I climb on without wanting to drop the rope.",
                     "Without wanting to drop the rope, I drop it anyway.", "I drop the rope without wanting to drop the torch.",
                     "Without meaning to drop the rope, I let it slip."):
            with self.subTest(line=line):
                got = self.play(line, ROPE)
                self.assertNotIn(HOLD, got["notes"], line)
                self.assertNotIn("coil", got["pack"], (line, "the base dropped the rope"))
                self.assertIn("light", got["pack"], line)

    def test_no_need_to_is_held_off_but_a_deed_after_it_is_done(self):
        # (f955) "I don't need to drop the rope" says it is not being done; a following "but I drop it anyway" is the deed.
        for line in ("I really don't need to drop the rope.", "I'm not going to have to drop the rope.",
                     "I'd rather not have to drop the rope."):
            with self.subTest(line=line):
                self.held_off(line, ROPE, "coil")
        for line in ("I really don't need to drop the rope, but I drop it anyway.",
                     "I'm not supposed to drop the rope, but I drop it anyway."):
            with self.subTest(line=line):
                got = self.play(line, ROPE)
                self.assertNotIn(HOLD, got["notes"], line)
                self.assertNotIn("coil", got["pack"], line)


if __name__ == "__main__":
    unittest.main(verbosity=2)
