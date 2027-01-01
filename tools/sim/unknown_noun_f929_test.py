"""(f929) A typed noun no item name knows lets the reader's item stand, as built, and each case is logged for testers to settle
(owner's pick 4, 2026-12-13): one row in the refusals log, by character id, with the step, the reader's item and the noun."""
import json
import os
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from core import paths
from engine import actor, holding, inventory, refusals
from ui import console
from ui.gui.handoff import AcceptedInput

ROOT = Path(__file__).resolve().parents[2]
KIND = "unknown_noun"


def good(kind, uid, **fields):
    return inventory.make_good(kind).model_copy(update={"uid": uid, **fields})


PACK = (good("rope", "coil"), good("torch", "light"), good("lamp_oil", "lamp", name="lamp"))


def rows_since(mark):
    return [r for r in refusals.SESSION[mark:] if r["kind"] == KIND]


def filed():
    p = refusals.path()
    if not p.is_file():
        return []
    return [r for r in map(json.loads, p.read_text(encoding="utf-8").splitlines()) if r["kind"] == KIND]


def seat(game, who):
    guest = simlib.copy_for_guest(game.store.load_player(), who)
    guest.character.name = who.capitalize()
    guest.character.inventory = [lot.model_copy(update={"uid": "their-" + lot.uid}, deep=True) for lot in PACK]
    game.store.save_player(guest, who)
    return game.session.scene(game.catalog, game.store.load_player(who), out=console.channel())


class UnknownNoun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub = simlib.Stub("warrior", 7)
        simlib.install(cls.stub)
        simlib.quiet_console()

    def setUp(self):
        self.logging = patch.object(config, "REFUSALS_LOG", True)
        self.logging.start()
        self.addCleanup(self.logging.stop)
        refusals.path().unlink(missing_ok=True)

    def play(self, line, item, kind="drop", *, binder=True):
        """Plays the line as today's game does and binds the step at dispatch as c307's test does; returns (bound, pack left, rows)."""
        mark = len(refusals.SESSION)
        with closing(simlib.campaign("unknown_noun_f929", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.notes_seen(ws)
            player = ws.player_of(ws.acting)
            player.character.inventory = [lot.model_copy(deep=True) for lot in PACK]
            ws.store.save_player(player)
            self.stub.plan = [dict(kind=kind, item=item)]
            seen = []
            run_checks = ws.run_checks

            def observe(intent, text):
                if binder and intent.kind == kind:
                    said = ws.step_words(intent, text, stock=list(player.character.inventory))
                    seen.append(holding.bind(ws, ws.acting, kind, intent.item, said, ("pack",)))
                return run_checks(intent, text)

            with patch.object(ws, "run_checks", observe):
                ws.turn(line)
            self.assertFalse(ws.last_crash, ws.last_failure)
            left = [lot.uid for lot in ws.player_of(ws.acting).character.inventory]
            bound = seen[0].ref.id if seen and seen[0].ref else None
            return bound, left, rows_since(mark)

    def test_an_unknown_noun_binds_the_reader_item_and_logs_one_row_by_character_id(self):
        for line, item, kind, uid in (("I drop the letter.", "rope", "drop", "coil"),
                                      ("I drop my old coil by the well.", "rope", "drop", "coil"),
                                      ("I set the bundle down.", "rope", "drop", "coil"),
                                      ("I let the parcel fall.", "rope", "drop", "coil"),
                                      ("I sell the stick.", "torch", "sell", "light")):
            bound, left, rows = self.play(line, item, kind)
            self.assertEqual(bound, uid, line)
            if kind == "drop":
                self.assertNotIn(uid, left, (line, "the reader's item stands in play, as built"))
            self.assertEqual(len(rows), 1, (line, rows))
            row = rows[0]
            self.assertEqual((row["actor"], row["step"], row["item"]), ("player", kind, item), row)
            self.assertTrue(row["noun"] and row["noun"] not in item, row)
            self.assertIn(row["noun"].split()[-1], line.lower(), row)
            self.assertEqual([r["text"] for r in filed()][-1], row["text"], line)

    def test_todays_lot_choice_logs_the_case_in_play_without_the_binder(self):
        """A handler that does not bind yet (sell) must log the same decision itself; drop's own bind (f1176) logs it once."""
        for line, item, kind in (("I drop the shawl.", "rope", "drop"), ("I sell the old stick.", "torch", "sell")):
            _, left, rows = self.play(line, item, kind, binder=False)
            if kind == "drop":
                self.assertNotIn("coil", left, line)
            self.assertEqual([(r["actor"], r["step"], r["item"]) for r in rows], [("player", kind, item)], line)

    def test_the_binder_logs_its_own_case_without_the_lot_choice(self):
        """B5's caller reaches bind alone: its own row must not lean on today's lot choice writing one."""
        with patch.object(holding, "missing_lot_name", lambda *a, **k: False):
            bound, _, rows = self.play("I drop the envelope.", "rope")
        self.assertEqual(bound, "coil")
        self.assertEqual([(r["actor"], r["step"], r["item"], r["noun"]) for r in rows], [("player", "drop", "rope", "envelope")])

    def test_a_known_name_equal_to_the_reader_item_or_no_noun_logs_nothing(self):
        for line, item, kind, uid in (("I drop the rope.", "rope", "drop", "coil"), ("I drop it.", "rope", "drop", "coil"),
                                      ("I drop everything.", "rope", "drop", "coil"), ("I sell the torch.", "torch", "sell", "light"),
                                      ("Down goes the rope.", "rope", "drop", "coil")):
            bound, _, rows = self.play(line, item, kind)
            self.assertEqual(bound, uid, line)
            self.assertEqual(rows, [], line)

    def test_a_known_different_item_is_refused_as_today_and_not_logged_as_unknown(self):
        for line, item in (("I drop the blade.", "rope"), ("I drop the torch.", "rope"), ("I drop the lantern.", "rope")):
            bound, left, rows = self.play(line, item)
            self.assertIsNone(bound, line)
            self.assertIn("coil", left, line)
            self.assertEqual(rows, [], line)

    def test_a_second_character_line_logs_under_the_second_id(self):
        mark = len(refusals.SESSION)
        with closing(simlib.campaign("unknown_noun_f929_two", seed=7, location="willowmead")) as game:
            simlib.notes_seen(game.scene)
            first = game.scene.player_of(game.scene.acting)
            first.character.inventory = [lot.model_copy(deep=True) for lot in PACK]
            game.store.save_player(first)
            other = seat(game, "second")
            simlib.notes_seen(other)
            self.stub.plan = [dict(kind="drop", item="rope")]
            assert other.store.input_outcomes.reserve(other.acting, "f929", "I drop the satchel.") == "accepted"
            other.play(AcceptedInput("I drop the satchel.", "f929", "I drop the satchel."))
            self.assertFalse(other.last_crash, other.last_failure)
            self.assertNotIn("their-coil", [lot.uid for lot in game.store.load_player("second").character.inventory])
            self.assertIn("coil", [lot.uid for lot in game.store.load_player().character.inventory])
        rows = rows_since(mark)
        self.assertEqual([(r["actor"], r["noun"]) for r in rows], [("second", "satchel")], rows)

    def test_the_binder_names_the_id_it_was_handed_not_the_scene_player(self):
        mark = len(refusals.SESSION)
        with closing(simlib.campaign("unknown_noun_f929_bind", seed=7, location="willowmead")) as game:
            ws = game.scene
            simlib.stood_beside(ws, "second").character.inventory = [good("rope", "their-coil")]
            said = holding.Said("I drop the satchel.", "own")
            with patch.object(holding, "missing_lot_name", lambda *a, **k: False):
                bound = holding.bind(ws, "second", "drop", "rope", said, ("pack",))
        self.assertEqual((bound.ref.id, bound.ref.owner), ("their-coil", "second"))
        self.assertEqual([(r["actor"], r["noun"]) for r in rows_since(mark)], [("second", "satchel")])

    def test_the_log_cap_holds_after_many_cases(self):
        with patch.object(config, "KEEP_FULL_LOGS", False), patch.object(config, "LOG_MAX_MB", 0.002), \
                patch.object(config, "LOG_KEEP_ENTRIES", 5):
            for i in range(60):
                refusals.unknown_noun(f"p{i}", "drop", "rope", f"letter {i}", f"I drop letter {i}.")
            lines = refusals.path().read_text(encoding="utf-8").splitlines()
        self.assertLess(len(lines), 20, "60 cases past a 2 KB cap that keeps 5 rows")
        self.assertEqual(json.loads(lines[-1])["actor"], "p59")

    def test_the_row_goes_to_the_scratch_logs_folder_only_and_never_to_the_page(self):
        scratch = Path(os.environ["MERAVIA_LOGS"]).resolve()
        self.assertTrue(refusals.path().resolve().is_relative_to(scratch), refusals.path())
        self.assertFalse(refusals.path().resolve().is_relative_to((ROOT / "logs").resolve()))
        self.assertFalse(scratch.is_relative_to(ROOT.resolve()), scratch)
        mark = len(refusals.SESSION)
        with patch.object(actor.prefs(), "debug", True), patch("builtins.print") as printed:
            refusals.unknown_noun("player", "drop", "rope", "letter", "I drop the letter.")
        self.assertFalse(any("letter" in str(c) for c in printed.call_args_list), printed.call_args_list)
        self.assertEqual(len(rows_since(mark)), 1)
        self.assertNotIn("letter", refusals.summary())


if __name__ == "__main__":
    unittest.main()
