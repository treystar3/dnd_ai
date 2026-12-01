"""Only a delivered physical assessment supplies that actor's next reader with the printed result (c199)."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib

stub = simlib.Stub("warrior", 199)
simlib.install(stub)
shown = simlib.quiet_console()

from core.interrupts import Interrupt
from engine import inventory, shared_support
from ui import console


def known(store, who):
    return [line["text"] for turn in store.recent_inputs(who, None) for line in turn["shown"]]


def run():
    with patch.object(config, "SHARED_CONSEQUENCES", True), patch.object(config, "SUPPORT_READING", ""), closing(
            simlib.campaign("support_publication_c199", location="parth", seed=199)) as game:
        worker = game.scene
        worker.open_world()
        worker.enter(shared_support.RULES["site"]["near"])
        who = worker.acting
        me = worker.player_of(who)
        me.character.inventory.append(inventory.make_good("sawn_planks", 2))
        game.store.save_player(me)
        observer = me.model_copy(deep=True)
        observer.character.id = "traveler"
        game.store.save_player(observer, observer.character.id)
        with game.store.character_rows(observer.character.id):
            peer = game.session.scene(game.catalog, game.store.load_player(observer.character.id), out=console.channel())
        shown.clear()
        stub.plan = [{"kind": "other"}]
        worker.play("I inspect the crossing.")
        observed = next(words for kind, words in shown if kind == "note" and "damaged crossing" in words)
        assert observed in known(game.store, who), "an actually delivered inspection is missing from the actor's page"
        assert observed not in known(game.store, peer.acting)
        shown.clear()
        game.crash_after_commit("action:other")
        try:
            with patch("engine.checks.roll", return_value=("success", 1)):
                worker.play("I reinforce the crossing with sawn planks.")
        except Interrupt:
            pass
        pending = game.store.unshown()
        entry = next(v for v in pending.values() if v["kind"] == "action:other")
        withheld = next(args[0] for name, args, _ in entry["calls"] if name == "note" and "damaged crossing" in args[0])
        assert withheld not in known(game.store, who) and withheld not in known(game.store, peer.acting)
        assert all(text != withheld for _, text in shown)
        assert game.store.load_entity(shared_support.RULES["site"]["ref"]).data["capacity"] == "laden"
        assert not peer.recover_unshown()
        worker = game.reopen(opening=False)
        assert observed in known(game.store, who) and withheld not in known(game.store, who)
        shown.clear()
        assert worker.recover_unshown() and ("note", withheld) in shown
        assert known(game.store, who).count(withheld) == 1
        assert not worker.recover_unshown()
        game.reopen(opening=False)
        assert observed in known(game.store, who) and withheld in known(game.store, who)
        assert not set((observed, withheld)).intersection(known(game.store, observer.character.id))


if __name__ == "__main__":
    run()
    print("support publication: actor, delivered note, withheld commit, recovered note and reopen passed")
