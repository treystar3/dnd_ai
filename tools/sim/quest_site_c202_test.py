"""A journey, one investigation, and extended legwork are separate player decisions (c202)."""
from contextlib import closing
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import arcs, checks, quests


def start(game):
    scene = game.scene
    scene.enter("parth")
    player = scene.player_of(scene.acting)
    q = quests._quest("missing", "F", "Trace the missing expedition", scene.minutes,
                      victim="an expedition", hall="guild_house", count=1)
    q["template"] = "lost_expedition"
    arc = arcs.build(scene.world, game.store, q, "guild_house", 1, "chain", "fixture", scene.minutes, 202)
    node = arc["nodes"][1]
    arcs.complete_node(arc, arc["nodes"][0]["id"])
    node.update(kind="site", place="guild_house", check=["lore", "perception"])
    arc["story"] = scene.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
    scene.story_node(arc, node["id"])["clue"] = "The courier brought the compass to the coast."
    arc["log"].append("A guard saw the expedition go through the guild door.")
    q["arc"] = arc["id"]
    player.quests.append(q)
    game.store.save_player(player, scene.acting)
    game.store.save_arcs({"arcs": [arc], "last_end": -100000})
    return arc["id"], node["id"]


def run():
    stub = simlib.Stub("warrior", 202)
    simlib.install(stub)
    page = simlib.quiet_console()
    with closing(simlib.campaign("quest_site_agency", seed=202, location="parth")) as game:
        arc_id, node_id = start(game)
        scene = game.scene
        def saved():
            return arcs.node(game.store.load_arcs()["arcs"][0], node_id)

        def play(line, *steps):
            page.clear()
            stub.plan = list(steps)
            scene.play(line)
            return str(page)

        with patch.object(checks, "roll", return_value=("failure", 99)):
            t0 = scene.minutes
            arrival = play("I walk to the guild house.", {"kind": "move", "destination": "guild_house"})
            assert saved()["attempts"] == 0 and not saved()["clue_given"], "travel searched an unexamined site"
            assert 0 < scene.minutes - t0 < 60 and "compass to the coast" not in arrival
            assert "abandoned campsite" in arrival and "A guard saw" in arrival
            assert "Lore / Perception" in arrival and "failure: 5 hours" in arrival
            scene = game.reopen(opening=False)
            assert "abandoned campsite" in play("#story")
            play("I look for silverleaf.", {"kind": "search", "seek": "silverleaf"})
            assert saved()["attempts"] == 0
            before = scene.minutes
            suggested = {"kind": "search", "seek": f"quest-site:{arc_id}:{node_id}", "checks": ["lore"]}
            for words in ("How long would a search take?", "I search the site only if I can finish before noon.",
                          "I ask the clerk who last searched the campsite.", "I search the kitchen for my missing knife."):
                terms = play(words, suggested)
                assert saved()["attempts"] == 0 and scene.minutes == before, (words, terms)
                play("No.")
            terms = play("I read the abandoned campsite for clues about the expedition.", suggested)
            assert saved()["attempts"] == 0 and "5 hours" in terms and "Lore" in terms, terms
            scene = game.reopen(opening=False)
            failure = play("Yes.")
            assert saved()["attempts"] == 1 and not saved()["clue_given"], failure
            assert scene.minutes - before == 60 * arcs.A["site"]["hours_per_try"]
            assert "compass to the coast" not in failure and "keep looking" not in failure.lower()
            scene = game.reopen(opening=False)
            play("I head back to Parth.", {"kind": "move", "destination": "parth"})
            assert saved()["attempts"] == 1
            before = scene.minutes
            play("#arc search")
            assert saved()["attempts"] == 1 and scene.minutes == before
            play("I go back to the guild house and search the site again.",
                 {"kind": "move", "destination": "guild_house"},
                 {"kind": "search", "seek": f"quest-site:{arc_id}:{node_id}"})
            if game.store.load_question(scene.acting):
                play("Yes.")
            assert saved()["attempts"] == 2
            before = scene.minutes
            play("#arc search")
            assert saved()["attempts"] == arcs.A["max_attempts"] and not saved()["clue_given"]
            assert scene.minutes - before == 60 * arcs.A["site"]["hours_per_try"]
            before = scene.minutes
            play("#arc legwork")
            assert scene.minutes == before and game.store.load_question(scene.acting)
            scene = game.reopen(opening=False)
            play("No.")
            assert not saved()["clue_given"] and scene.minutes == before
            play("#arc legwork")
            accepted = play("Yes.")
            assert saved()["partial"] and saved()["clue_given"] and "compass to the coast" in accepted, accepted
            assert scene.minutes - before == arcs.A["partial_cost_days"] * 1440
            scene = game.reopen(opening=False)
            before = (scene.minutes, scene.player_of(scene.acting).character.coins)
            play("#arc legwork")
            assert before == (scene.minutes, scene.player_of(scene.acting).character.coins)
    print("PASS arriving, unrelated searches, leaving, returning, one-at-a-time retries, and separately accepted legwork")


if __name__ == "__main__":
    run()
