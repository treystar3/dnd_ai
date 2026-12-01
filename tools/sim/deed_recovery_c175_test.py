"""(c175) A clarified handover keeps its actual recipient if the host stops before the turn's tail."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from core.models import Item
from scenes.world import Interrupt


def run():
    stub = simlib.Stub("warrior", 29)
    with simlib.install(stub), patch.object(config, "COMPOUND_ROUTING", True):
        simlib.quiet_console()
        game = simlib.campaign("deed_recovery_c175", seed=8, minutes=600, location="tilted_plough")
        try:
            scene = game.scene
            scene.enter("tilted_plough")
            who = scene.acting
            owner = scene.player_of(who)
            owner.mentor["never"] = True
            owner.party = [dict(id="nella", name="Nella Reed", role="fighter", level=3, permanent=True,
                                temper=["dry"], blurb="a carter", active=True)]
            owner.party_mode = "with"
            charm = Item(uid="green-glass-charm", base="ring", name="glass charm")
            spoon = Item(uid="bronze-teaspoon", base="ring", name="bronze spoon")
            owner.character.inventory = [charm, spoon]
            game.store.save_player(owner, who)
            keeper = next(n for n in scene.present if n.role == "innkeeper")
            first, second = "Innkeeper, take my glass charm.", "I give my bronze spoon to one of them."
            stub.a_CompoundPlan = lambda *_: dict(parts=[
                dict(source=first, mode="act", kind="give", to=[keeper.id], item=charm.name),
                dict(source=second, mode="act", kind="give", to=[], item=spoon.name)])
            stub.a_CustodyReading = lambda *_: dict(matches=True, prior_hearing_claims=[])
            stub.gift_addressee = "Innkeeper"
            stub.a_ScopedGiftInstruction = lambda req, kw: {**stub.a_GiftInstruction(req, kw), "count": 1}

            scene.play(first + " " + second)
            original = scene.pending_clarify["compound"]["submission"]
            before = game.store.deeds_for(who, original)
            assert len(before) == 2 and before[0]["fate"] == "committed" and before[1]["reason"] == "asked back", before
            scene = game.reopen()
            scene.crash_after_commit = "action:give"
            try:
                scene.play("Innkeeper")
            except Interrupt:
                pass
            else:
                raise AssertionError("Expected the host to stop after the resumed handover committed")

            scene = game.reopen(opening=False)
            assert not scene.store.load_player(who).character.inventory
            received = [i.uid for i in scene.store.load_npc(keeper.id).possessions]
            assert received.count(charm.uid) == received.count(spoon.uid) == 1, received
            prefix, resumed = scene.store.deeds_for(who, original)
            assert prefix == before[0], prefix
            assert resumed["occurrence"] == 2 and resumed["actor"] == who and resumed["submission"] == original
            assert resumed["operations"][:1] == before[1]["operations"] and len(set(resumed["operations"])) == 2
            assert resumed["intent"].get("target") == keeper.id and resumed["intent"]["item"] == spoon.name, resumed
            assert resumed["fate"] == "committed" and resumed.get("effect") != "clarification" and not resumed.get("reason"), resumed
            assert scene.store.deeds_for("an_uninvolved_character", original) == []
            print("PASS resumed handover keeps its resolved person, fate and operations across an interrupted turn",
                  file=sys.__stdout__)
        finally:
            game.close()


if __name__ == "__main__":
    run()
