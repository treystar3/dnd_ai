"""(c121) A creature whose tracks are actually shown on arrival or at its den can be marked."""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import combat, encounters, features, quarry, quarry_evidence
from llm.contracts import ActionIntent


def run():
    simlib.install(simlib.Stub("ranger", 121))
    simlib.quiet_console()
    with closing(simlib.campaign("quarry_track_sources", cls="ranger", seed=121, location="parth")) as game:
        scene = game.scene
        who = scene.acting
        state = scene.player_of(who)
        for mechanic in (quarry.KEY, "tracker"):
            state.character.passives.append(Passive(id=mechanic, name=mechanic, description="", tier="light", mechanic=mechanic))
        game.store.save_player(state, who)
        road = ["parth", "greywood"]
        with patch.object(encounters, "roll", return_value=None):
            scene.finish_journey(road, 35, "I walk to the wood.", [])
            roster = encounters.ensure_roster(game.store, game.world, road[-1])
            tracks = quarry_evidence.tracks(scene, who)
            assert len(tracks) == len(roster) > 0, (tracks, roster)
            scene.finish_journey(road, 35, "I follow the road again.", [])
            assert quarry_evidence.tracks(scene, who) == tracks
        wolf = game.world.bestiary["wolf"]
        den = features.register(scene, state.location, "the wolf den", "cave", "A burrow under a fallen tree.",
                                "known", "authored", extra={"holds": "lair", "creature": wolf.id})
        scene.go_to_part(den, "I walk to the den.")
        seen = quarry_evidence.tracks(scene, who)
        assert len(seen) == 1 and next(iter(seen.values())) == wolf.name, seen
        ref = next(iter(seen))
        assert quarry.mark(scene, who, "tracks:" + ref)
        scene.go_to_part(den, "I look at the den again.")
        assert quarry_evidence.tracks(scene, who) == seen
        pack = [combat.fighter_from_creature(wolf, 1, "normal", "e1")]
        with patch.object(encounters, "roll", return_value=(wolf, pack)), patch.object(scene, "temperament", return_value="passive"):
            scene.search_part(ActionIntent(kind="search", seek=wolf.name), "I search the den for wolves.")
        assert pack[0].quarry_ref == state.quarry_ref == ref
        assert ref in quarry_evidence.sightings(scene, who)
        print("PASS Tracker arrival and den prints identify a real quarry without duplicate tracks")


if __name__ == "__main__":
    run()
