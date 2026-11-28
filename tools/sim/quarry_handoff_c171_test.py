"""(c171) Marking and following a trail retains both the tracked individual and its original story after reloading."""
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from core.models import Passive
from engine import observation_answers, quarry, quarry_evidence


stub = simlib.Stub("ranger", 126)
simlib.install(stub)
simlib.quiet_console()
with closing(simlib.campaign("quarry_handoff_c171", cls="ranger", seed=126, location="greywood", minutes=540)) as game, \
        patch.dict(observation_answers.voice_rules.V["observation_answers"], mode="engine"):
    scene = game.scene
    scene.opening()
    actor = scene.acting
    player = scene.player_of(actor)
    player.character.passives.append(Passive(id=quarry.KEY, name="Know Your Quarry", description="", tier="light", mechanic=quarry.KEY))
    game.store.save_player(player, actor)
    line = "I search for animal tracks."
    stub.plan = [dict(kind="search", method="actively_search", action_source=line)]
    with patch.object(scene, "maybe_encounter", return_value=False):
        scene.play(line)

    scene = game.reopen()
    lead = scene.player_of(actor).hunt
    makers = [row["identity"]["story_id"] for row in lead["foes"]]
    tracks = quarry_evidence.tracks(scene, actor)
    assert len(tracks) == 1, ("the discovered tracks cannot be selected", tracks)
    reference = next(iter(tracks))
    token = scene.quarry_token(actor, "tracks:" + reference)
    assert token in {choice["token"] for choice in scene.quarry_choices(actor)}
    scene.play(dict(pane="character", action="mark_quarry", choice=token))
    assert scene.player_of(actor).quarry_ref == reference

    scene = game.reopen()
    line = "I follow the tracks quietly until I can see what animals made them, keeping my distance."
    question = dict(source="what animals made them", subject="current_quarry", referent="quarry", property="identity",
                    sense="sight", time="current", scope="current_group")
    stub.plan = [dict(kind="follow_the_groups_tracks", method="move_or_follow", subject="current_quarry",
                      action_source=line, stop="on_first_sight", questions=[question])]
    with patch.object(scene.rng, "random", return_value=0.0):
        scene.play(line)

    scene = game.reopen()
    sight = scene.player_of(actor).hunt
    assert sight and sight["stage"] == "sight"
    assert reference == scene.player_of(actor).quarry_ref and reference in quarry_evidence.sightings(scene, actor)
    seen_makers = [row["identity"]["story_id"] for row in sight["foes"]]
    assert seen_makers == makers, ("the sighting substituted new animals for the trail makers", makers, seen_makers)
    page = game.store.load_story()[0][-1].casefold()
    assert scene.world.bestiary[sight["creature"]].name.casefold() in page and "unresolved" not in page, page
    print("PASS the marked tracks, their makers, and the reported sighting agree after reload", file=sys.__stdout__)

