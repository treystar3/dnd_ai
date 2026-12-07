"""(c122) A witness still knows both faces after unrelated people displace old social contacts."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def run():
    import simlib
    from core.models import Passive
    from engine import equipment, items, public_identity, regard
    from npc.models import NPC

    simlib.install(simlib.Stub("ranger", 122))
    game = simlib.campaign("recognition", cls="ranger", seed=122, location="trading_square")
    try:
        scene = game.scene
        who = scene.acting
        state = scene.player_of(who)
        char = state.character
        char.passives.append(Passive(id="mask", name="Cavalier", description="",
                                     tier="light", mechanic=public_identity.KEY))
        hood = items.make("warded_hood", "common", 1)
        char.inventory.append(hood)
        equipment.equip(char, hood)
        assert public_identity.bind(state, who, hood, "Grey Heron")

        def guard(name):
            return NPC(id=name, name=name.title(), role="guard", people="human", location=state.location)

        ada, bran, legacy = guard("ada"), guard("bran"), guard("legacy")
        assert public_identity.observe_change(state, who, who, [ada]) == [ada]
        assert public_identity.observe_change(state, who, who, [ada]) == []
        for person in (ada, bran, legacy):
            game.store.save_npc(person)
        body = legacy.model_dump(mode="json")
        body["regard"] = {who: {"public_identity_link": True, "trust": 63},
                          "other_character": {"public_identity_link": False, "trust": 41}}
        with game.store.transaction():
            game.store._db.execute("UPDATE npcs SET json=? WHERE id=?", (json.dumps(body), legacy.id))
        scene = game.reopen(opening=False)
        witnesses = [game.store.load_npc(name) for name in ("ada", "legacy")]
        for witness in witnesses:
            assert public_identity.linked(witness, who)
            assert not public_identity.linked(witness, "other_character")
            if witness.id == "legacy":
                assert regard.of(witness, who).trust == 63 and regard.of(witness, "other_character").trust == 41
            for i in range(regard.rules()["characters"] + 3):
                regard.meet(witness, f"stranger_{i}", 1000 + i)
            assert who not in witness.regard
            assert public_identity.linked(witness, who), "knowing a disguise cannot expire with the witness's least recent contact"
            game.store.save_npc(witness)
        scene = game.reopen(opening=False)
        state = scene.player_of(scene.acting)
        for name in ("ada", "legacy"):
            person = game.store.load_npc(name)
            assert public_identity.linked(person, who)
            assert not public_identity.linked(person, "other_character")
            assert "public_identity_link" not in person.model_dump_json()
        assert not public_identity.linked(game.store.load_npc("bran"), who)
        print("PASS a firsthand link and a pre-upgrade link both survive contact eviction and a second database reopen.")
        print("PASS recognition remains private to its observer and character, with no extra entry for repeated sightings.")
    finally:
        game.close()


if __name__ == "__main__":
    with TemporaryDirectory(prefix="meravia_c122_recognition_") as scratch:
        os.environ["MERAVIA_SAVES"] = str(Path(scratch, "campaigns"))
        os.environ["MERAVIA_LOGS"] = str(Path(scratch, "logs"))
        run()
