"""(c198) A prepared physical act and an unrelated operation must respect the persisted acting character."""
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import shared_consequence_c198_test as checkpoint
import simlib
import config
from engine import inventory, roads, shared_support
from scenes import shared_road, support_actions
from storage.campaign import StalePlayer


def amount(player, uid):
    return sum(item.quantity for item in player.character.inventory if item.uid == uid)


def missing_on_host(store, uid):
    latest = store.load_player()
    latest.character.inventory = [lot for lot in latest.character.inventory if lot.uid != uid]
    store.save_player(latest)


def trial(arm):
    with closing(simlib.campaign("c198_actor_" + arm, location=checkpoint.NEAR, seed=198)) as game:
        ws, store = game.scene, game.store
        ws.enter(checkpoint.NEAR)
        shared_road.enroll(ws)
        checkpoint.go(ws, checkpoint.NEAR_BANK)
        player = ws.player_of(ws.acting)
        if arm in {"travel", "unrelated"}:
            site = store.load_entity(checkpoint.SITE)
            site.data["capacity"] = "light"
            store.save_entity(site)
            lot = inventory.make_good("grain", 3)
            latest = store.load_player()
            latest.character.inventory.append(lot)
            store.save_player(latest)
            player.character.coins += 7
            coins = player.character.coins
            if arm == "travel":
                checkpoint.go(ws, checkpoint.FAR, "laden")
            else:
                ws.play("#places")
            actual = store.load_player()
            assert amount(actual, lot.uid) == 3 and actual.location == checkpoint.NEAR_BANK, (arm, actual.location)
            assert ws.player_of(ws.acting).character.coins == coins, "refresh lost an independent unsaved change"
        else:
            lot = inventory.make_good("sawn_planks", 3)
            player.character.inventory.append(lot)
            store.save_player(player)
            if arm == "carrier":
                missing_on_host(store, lot.uid)
                cart = shared_support.bind_carrier(ws, ws.acting, "test:stale_cart", lot.uid, 3)
                assert not cart and not store.load_entity("test:stale_cart")
            else:
                original = support_actions.prepare

                def competing_write(scene, text, plan):
                    accepted = original(scene, text, plan)
                    assert accepted and accepted[0]._support_choice.lot_uid == lot.uid
                    with closing(type(store).open_or_create(store.root.name, store.root.parent)) as other:
                        missing_on_host(other, lot.uid)
                    return accepted

                with patch.object(support_actions, "prepare", competing_write), patch("engine.checks.roll", return_value=("success", 1)):
                    checkpoint.act(ws, "I reinforce the crossing with sawn planks.", "work")
                assert checkpoint.capacity(store) == "closed"
                assert not ws.last_crash and not amount(ws.player_of(ws.acting), lot.uid)
            assert amount(store.load_player(), lot.uid) == 0, arm
        print("ok", arm)


def reopen():
    with patch.object(config, "SHARED_CONSEQUENCES", False), closing(simlib.campaign("c198_actor_travel", fresh=False)) as game:
        store, ws = game.store, game.scene
        assert store.versioned_actor_rows
        first = store.load_player()
        first.character.id = "renamed"
        store.save_player(first)
        guest = first.model_copy(deep=True)
        guest.character.id = "guest"
        store.save_player(guest, "guest")
        for who in ("renamed", "guest"):
            with store.character_rows(who) as bound:
                assert bound
                stale = store.load_player()
                latest = store.load_player()
                latest.character.coins += 5
                store.save_player(latest)
                try:
                    store.save_player(stale)
                except StalePlayer:
                    pass
                else:
                    raise AssertionError(f"flag-off reopened actor {who} accepted a stale save")
                scene = game.session.scene(game.catalog, stale, out=checkpoint.console.channel())
                scene.play("#places")
                assert scene.player_of(who).character.coins == latest.character.coins
                active = scene.player_of(who)
                try:
                    with store.transaction():
                        active.character.coins += 1
                        store.save_player(active)
                        raise RuntimeError("force rollback")
                except RuntimeError:
                    pass
                active.character.coins -= 1
                store.save_player(active)
                assert store.load_player().character.coins == latest.character.coins
        print("ok flag-off reopen, renamed primary and guest, rollback")


with patch.object(config, "SHARED_CONSEQUENCES", True), patch.dict(roads.R, chance_per_leg=0):
    for scenario in ("travel", "unrelated", "carrier", "work"):
        trial(scenario)
    reopen()
