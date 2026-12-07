"""(c126) The animal that made a trail can be identified only on ending that trail at its actual maker."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, combat, observation_answers as answers


stub = simlib.Stub("ranger", 126)
simlib.install(stub)
simlib.quiet_console()
cases = ((True, "what animals made them", "other", True), (False, "what animals made them", "other", False),
         (True, "which creatures left these signs", "quarry", True), (True, "who made the bridge", "other", False))
for index, (match, goal, referent, answered) in enumerate(cases):
    game = simlib.campaign(f"trail_maker_c126_{index}", cls="ranger", seed=126, location="greywood", minutes=540)
    try:
        with patch.dict(answers.voice_rules.V["observation_answers"], mode="engine"):
            w = game.scene
            w.opening()
            stub.plan = [dict(kind="search", method="actively_search", action_source="I search for animal tracks")]
            with patch.object(w, "maybe_encounter", return_value=False):
                w.play("I search for animal tracks.")
            w = game.reopen()
            who = w.acting
            original = w.player_of(who).hunt
            creature = w.world.bestiary[original["creature"]]
            makers = [f["identity"]["story_id"] for f in original["foes"]]
            line = "I follow the tracks quietly until I can see " + goal + ", keeping my distance."
            question = dict(source=goal, subject="current_quarry", referent=referent, property="identity",
                            sense="sight", time="current", scope="current_group")
            stub.plan = [dict(kind="follow_the_groups_tracks", method="move_or_follow", subject="current_quarry",
                              action_source=line, stop="on_first_sight", questions=[question])]
            if match:
                with patch.object(w.rng, "random", return_value=0.0):
                    w.play(line)
            else:
                bystander = combat.fighter_from_creature(creature, 1, "normal", "e1")
                bystander.story_id = "distinct-bystander"
                with actor.bind(w.actor):
                    step, = w.understand(line)
                    w.step = step
                    with w.operation("test:unrelated_sighting"):
                        w.sight_quarry(who, creature, [bystander], "The hunter spots a bystander.")
                    w.step = None
            history, _ = game.store.load_story()
            page = history[-1].casefold()
            assert creature.name.casefold() in page, (match, page)
            assert ("unresolved" not in page) == answered, (match, page)
            after = game.reopen().player_of(who).hunt
            visible = [f["identity"]["story_id"] for f in after["foes"]]
            assert (visible == makers) == match and all(identity not in page for identity in visible)
    finally:
        game.close()

print("OK c126 tracked maker identified, unrelated same-species sighting withheld, both identities reopened")
