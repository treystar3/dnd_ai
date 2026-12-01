"""(c178) Five actors in one session keep their runtime state and their selected screens."""
import gc
import sys
import weakref
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, streams, telling
from engine.session import CampaignSession
from ui import console


class Page(console.Channel):
    def __init__(self):
        self.lines = []

    def write(self, text, end="\n"):
        self.lines.append(text)


def run():
    with simlib.install(simlib.Stub("warrior", 54)):
        simlib.quiet_console()
        game = simlib.campaign("character_context_c178", seed=54, minutes=150, location="trading_square")
        try:
            primary = game.scene
            primary.play("#numbers")
            assert primary.actor.prefs.numbers is False
            roster = [primary]
            pages = []
            saved = []
            for i, name in enumerate(("Benedict", "Cora", "Dara", "Elin"), 1):
                key = name.lower()
                state = primary.player_of(primary.acting).model_copy(deep=True)
                state.character.id, state.character.name = key, name
                game.store.save_player(state, key)
                page = Page()
                with console.use(page):
                    scene = game.session.scene(game.catalog, state)
                assert scene.actor.prefs.numbers is True, "An arriving character inherited the host's #numbers setting"
                assert scene.actor.dice is not primary.actor.dice and scene.rng is scene.actor.dice.get("scene")
                with actor.bind(scene.actor):
                    assert actor.caches().ids.get(name) == key
                    assert console.channel() is page
                    actor.caches().discount = 10 * i
                    actor.registers().shown = i
                saved_dice = [(s.actor.dice, s.actor.dice.snapshot()) for s in roster]
                page_sizes = [len(p.lines) for p in pages]
                scene.play("#numbers")
                assert not scene.actor.prefs.numbers and any("Combat numbers hidden" in string for string in page.lines)
                assert [len(p.lines) for p in pages] == page_sizes
                assert all(dice.snapshot() == old for dice, old in saved_dice)
                roster.append(scene)
                pages.append(page)
                saved.append(state)
            for field in ("turn", "registers", "caches", "prefs", "dice"):
                assert len({id(getattr(s.actor, field)) for s in roster}) == 5, field
            assert primary.actor.dice is streams.DEFAULT and primary.actor.out is None
            assert "Benedict" not in primary.actor.caches.ids
            for i, scene in enumerate(roster[1:], 1):
                assert scene.actor.caches.discount == 10 * i
                assert scene.actor.registers.shown >= i

            old = roster[1]
            fresh_record = game.store.load_player(old.acting)
            replacement = game.session.scene(game.catalog, fresh_record)
            assert replacement.actor.player is fresh_record and replacement.actor.player is not old.actor.player
            assert replacement.actor.prefs.numbers is False and replacement.actor.out is pages[0]
            assert replacement.actor.caches is not old.actor.caches and replacement.actor.turn is not old.actor.turn
            replacement.play("#numbers")
            assert replacement.actor.prefs.numbers and primary.actor.prefs.numbers is False

            visitor = saved[-1].model_copy(deep=True)
            visitor.character.id, visitor.character.name = "finn", "Finn"
            game.store.save_player(visitor, "finn")
            unattended = game.session.scene(game.catalog, visitor)
            temporary_page = Page()
            with console.use(temporary_page):
                unattended.play("#numbers")
            assert any("Combat numbers hidden" in line for line in temporary_page.lines)
            with actor.bind(unattended.actor), patch("builtins.input", side_effect=AssertionError("read the host keyboard")):
                assert console.channel() is not console.STDOUT
                try:
                    console.ask()
                except EOFError:
                    pass
                else:
                    raise AssertionError("an unattached character unexpectedly produced input")
            released = weakref.ref(roster.pop(2).actor)
            gc.collect()
            assert released() is None, "Closing a guest scene must release its runtime"
            with actor.bind(replacement.actor):
                guest_names = dict(actor.caches().ids)
                guest_numbers = actor.prefs().numbers
                seen = list(pages[0].lines)
                rebuilt = game.session.scene(game.catalog, game.store.load_player(primary.acting))
                assert rebuilt.rng is streams.DEFAULT.get("scene") and actor.caches().ids == guest_names
                assert console.channel() is pages[0]
                rebuilt.play("#numbers")
                assert pages[0].lines == seen, "The primary character wrote onto the guest's current page"
                assert actor.prefs().numbers == guest_numbers and console.channel() is pages[0]
            for who in (primary.acting, replacement.acting):
                with game.store.character_rows(who):
                    game.store.save_story([who + " private passage"], {})
            game.close()
            views = []
            restore = telling.restore
            def check_scope(scene):
                views.append((scene.acting, scene.store.load_story()[0]))
                restore(scene)
            with closing(CampaignSession.open(game.name)) as reopened, patch.object(telling, "restore", check_scope):
                guest_first = reopened.scene(game.catalog, reopened.store.load_player(replacement.acting))
                with actor.bind(guest_first.actor), reopened.store.character_rows(guest_first.acting):
                    reopened.scene(game.catalog, reopened.store.load_player(primary.acting))
                    assert reopened.store.load_story()[0] == [guest_first.acting + " private passage"]
            assert views == [(who, [who + " private passage"]) for who in (replacement.acting, primary.acting)], views
            print("PASS five actors, private state and output, recreation and an unattached character", file=sys.__stdout__)
        finally:
            game.close()


if __name__ == "__main__":
    run()
