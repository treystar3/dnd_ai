"""(c125) The actual observer's answer, including a missing property, survives writing and a reload."""
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, combat, ledger, observation_answers as answers


def question(source, prop, ref="quarry", when="current", scope="current_group", subject="the deer"):
    return SimpleNamespace(source=source, property=prop, referent=ref, time=when,
                           scope=scope, subject=subject, sense="sight")


stub = simlib.Stub("ranger", 125)
simlib.install(stub)
shown = simlib.quiet_console()
game = simlib.campaign("answers_c125", cls="ranger", seed=125, location="greywood", minutes=540)
try:
    world = game.scene
    world.opening()
    who = world.acting
    deer = world.world.bestiary["deer"]
    group = [combat.fighter_from_creature(deer, 1, "normal", f"e{i}", deer.name) for i in range(2)]
    ledger.begin()
    world.keep_quarry(who, "sight", deer, group)
    visible = question("Are the deer in sight?", "visibility")
    awake = question("Are they asleep?", "rest")
    scar = question("Can I see the old scar?", "appearance", scope="individual")
    with patch.object(answers, "mode", return_value="engine"):
        with patch("llm.observation_reading.questions_for", return_value=(visible, awake, scar)):
            world.narrate("The player examines the deer.")
        passage = shown[-1][1]
        assert "two deer" in passage.lower() and "awake" in passage.lower(), passage
        assert "old scar" in passage and "hurt" not in passage, passage
        assert world.recent_narration[-1] == passage and game.store.load_story()[1]["text"] == passage
        assert answers.capture(world, "nobody_here", (awake,)) is None
        unrelated = question("Is the badger asleep?", "rest", scope="another_group", subject="the badger")
        beat = answers.capture(world, who, (unrelated,))
        assert "awake" not in answers.compose(beat.clauses, "engine").lower()
        different = question("Are the wolves awake?", "rest", scope="unspecified", subject="the wolves")
        assert not answers.capture(world, who, (different,)).questions[0]["answered"]
        number = question("How large is that herd?", "group_size")
        counted = answers.capture(world, who, (number,))
        assert counted.questions[0]["answered"] and "unresolved" not in answers.compose(counted.clauses, "engine")
        mine = world.player_of(who)
        second = simlib.stood_beside(world, "other_observer", hunt=None)
        world.store.save_player(second, second.character.id)  # (c338) Give the second observer an independent record.
        del world.player_of
        world.actor.player = second
        try:
            separate = answers.capture(world, second.character.id, (awake,))
            assert not separate.questions[0]["answered"] and not separate.sighting
        finally:
            world.actor.player = mine
        history = dict(of=who, place=mine.location, seen_subjects=sorted(f.story_id for f in group),
                       seen_minute=400, seen_close=True)
        with actor.bind(world.actor), world.operation("test:previous_sighting") as op:
            ledger.add("happened", **history)
        assert op.state != "rolled_back"
        comparison = question("Are they any nearer than before?", "range", when="change")
        prior = answers.capture(world, who, (comparison,))
        assert "close by here earlier" in answers.compose(prior.clauses, "engine"), (prior, op.record())
        assert not answers.last_sighting(world, "other_observer", mine.location, history["seen_subjects"])
        assert not answers.last_sighting(world, who, mine.location, ["other_herd"])
        with actor.bind(world.actor), world.operation("test:lost_contact"):
            ledger.add("happened", of=who, place=mine.location, quarry_stage="lost")
        assert not answers.last_sighting(world, who, mine.location, history["seen_subjects"])
        ledger.begin()
        world.keep_quarry(who, "tracks", deer, group)
        ground = question("Can I follow these tracks?", "tracks", ref="trail", subject="these tracks")
        beat = answers.capture(world, who, (ground, awake))
        track_text = answers.compose(beat.clauses, "engine")
        assert "follow" in track_text and "awake" not in track_text, track_text
        hidden_count = answers.capture(world, who, (number,))
        assert not hidden_count.questions[0]["answered"] and "two" not in answers.compose(hidden_count.clauses, "engine")
        from llm.contracts import ActionIntent
        ledger.begin()
        original = world.player_of(who).hunt.copy()
        follow = ActionIntent(kind="search", seek="deer")
        world.step = follow
        with patch.object(world, "maybe_encounter", return_value=False):
            world.on_search(follow, "I follow the tracks.")
        page = shown[-1][1]
        assert "follow the tracks" in page and "out of sight" in page and world.player_of(who).hunt == original, page
        world.step = None
    game.reopen(opening=False)
    assert game.store.load_story()[1]["text"] == page
finally:
    game.close()
def traced_turn(mode):
    game = simlib.campaign("trace_c125", cls="ranger", seed=125, location="greywood", minutes=540)
    try:
        simlib.NARR_COUNTER[0] = 0
        stub.plan = [{"kind": "look", "summary": "watch from here"}]
        with patch.object(answers, "mode", return_value=mode):
            scene = game.scene
            scene.opening()
            shown.clear()
            scene.play("I watch from here.")
            player = game.store.load_player()
            return shown.copy(), game.store.meta.minutes, player.location, player.hunt, bool(scene.combat)
    finally:
        game.close()


off, counted = traced_turn("off"), traced_turn("count")
assert off == counted, (off, counted)
clauses = [("First.", "Other."), ("Second.",)]
with patch("llm.gateway.generate", return_value=answers.Phrasing(selections=[1, 0])):
    assert answers.compose(clauses, "composed") == "Other. Second."
with patch("llm.gateway.generate", return_value=answers.Phrasing(selections=[1, 2])):
    assert answers.compose(clauses, "composed") == "First. Second."
print("OK c125 observer, missing property, track identity, actual page and reload")
