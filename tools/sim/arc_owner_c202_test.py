"""An uninvolved traveler cannot present another character's quest evidence or collect their reward (c202)."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import arcs, checks, quests
from ui import console


def run():
    stub = simlib.Stub("warrior", 206)
    with simlib.install(stub), closing(simlib.campaign("arc_owner_c202", seed=206, location="guild_house")) as game:
        page = simlib.quiet_console()
        scene = game.scene
        owner = scene.player_of(scene.acting)
        traveler = owner.model_copy(deep=True)
        traveler.character.id = "quill"
        traveler.character.name = "Quill"
        game.store.save_player(traveler, "quill")

        job = quests._quest("missing", "F", "Trace the forged record", scene.minutes,
                            hall="guild_house", template="archive_forgery", count=1)
        arc = arcs.build(scene.world, game.store, job, "guild_house", 1, "simple", "fixture", scene.minutes, 206)
        contact, finale = arc["nodes"]
        finale["place"] = "parth"
        arc["story"] = scene.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
        arcs.complete_node(arc, contact["id"])
        job["arc"] = arc["id"]
        owner.quests.append(job)
        game.store.save_player(owner, scene.acting)
        game.store.save_arcs({"arcs": [arc], "last_end": -1000000})

        def walk(who):
            with game.store.character_rows(who):
                seat = game.session.scene(game.catalog, game.store.load_player(), out=console.channel())
            page.clear()
            stub.plan = [dict(kind="move", destination="parth")]
            with patch.object(checks, "roll", return_value=("success", 1)):
                seat.play("I walk to Parth.")
            return seat.stood

        coins = traveler.character.coins
        assert walk("quill") and game.store.load_player("quill").location == "parth"
        assert game.store.load_arcs()["arcs"][0]["state"] == "active", "a stranger's walk completed someone else's contract"
        assert game.store.load_player("quill").character.coins == coins and "Faced with your proof" not in str(page)
        game.reopen(opening=False)
        assert walk(scene.acting)
        assert game.store.load_arcs()["arcs"][0]["state"] == "done"
        assert game.store.load_player(scene.acting).quests[0]["progress"] == 1
        assert game.store.load_player("quill").character.coins == coins
    print("PASS only the quest holder can submit evidence at the confrontation")


if __name__ == "__main__":
    run()
