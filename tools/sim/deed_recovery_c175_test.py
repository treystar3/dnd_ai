"""(c175) If the host stops right after a handover, the save still says which deed of the line was done and which is unconfirmed."""
import sys

sys.path.insert(0, ".")
import simlib
from core.models import Item
from scenes.world import Interrupt


def run():
    stub = simlib.Stub("warrior", 29)
    with simlib.install(stub):
        simlib.quiet_console()
        game = simlib.campaign("deed_recovery_c175", seed=8, minutes=600, location="tilted_plough")
        try:
            scene = game.scene
            scene.enter("tilted_plough")
            who = scene.acting
            owner = scene.player_of(who)
            charm = Item(uid="green-glass-charm", base="ring", name="glass charm")
            spoon = Item(uid="bronze-teaspoon", base="ring", name="bronze spoon")
            owner.character.inventory = [charm, spoon]
            game.store.save_player(owner, who)
            keeper = next(n for n in scene.present if n.role == "innkeeper")
            stub.gift_addressee = "innkeeper"
            stub.plan = [dict(kind="give", target=keeper.id, item=charm.name), dict(kind="drop", item=spoon.name)]
            scene.crash_after_commit = "action:give"
            try:
                scene.play("I give the innkeeper my glass charm, then I drop my bronze spoon.")
            except Interrupt:
                pass
            else:
                raise AssertionError("Expected the host to stop after the handover committed")

            submission = next(op["deed"]["submission"] for op in reversed(game.store.load_operations()["ops"]) if op.get("deed"))
            scene = game.reopen(opening=False)
            assert [i.uid for i in scene.store.load_player(who).character.inventory] == [spoon.uid]
            assert [i.uid for i in scene.store.load_npc(keeper.id).possessions].count(charm.uid) == 1
            given, dropped = scene.store.deeds_for(who, submission)
            assert (given["kind"], given["actor"], given["occurrence"], given["fate"]) == ("give", who, 1, "committed"), given
            assert given["intent"]["target"] == keeper.id and len(given["operations"]) == 1, given
            assert (dropped["kind"], dropped["occurrence"], dropped["fate"], dropped["operations"]) == ("drop", 2, "unconfirmed", []), dropped
            assert scene.store.deeds_for("an_uninvolved_character", submission) == []
            print("PASS an interrupted line keeps its finished handover, and the rest stays unconfirmed", file=sys.__stdout__)
        finally:
            game.close()


if __name__ == "__main__":
    run()
