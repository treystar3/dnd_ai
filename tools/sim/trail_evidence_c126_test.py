"""(c126) A hunter remembers finding their own sign and can act on it after reopening."""
import sys
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, ".")
import simlib
from engine import actor, combat, encounters, ledger, observation_answers as answers
from llm.contracts import ActionIntent


def question(source, prop, subject="these tracks", scope="current_group"):
    return SimpleNamespace(source=source, subject=subject, referent="trail", property=prop,
                           sense="sight", time="current", scope=scope)


usable = question("Can I still follow these tracks?", "tracks")
found_when = question("How long ago did I find these tracks?", "time_since_finding")
age = question("When did the animal make these tracks?", "event")
stub = simlib.Stub("ranger", 126)
simlib.install(stub)
shown = simlib.quiet_console()
settings = answers.voice_rules.V["observation_answers"]


def find(game):
    world = game.scene
    world.opening()
    stub.plan = [dict(kind="search", method="actively_search", action_source="I search for animal tracks")]
    with patch.object(world, "maybe_encounter", return_value=False):
        world.play("I search for animal tracks.")
    lead = world.player_of(world.acting).hunt
    assert lead and lead["stage"] == "tracks", (lead, shown)
    assert "follow the tracks" in game.store.load_story()[0][-1], game.store.load_story()
    return lead


def capture(world, questions):
    with actor.bind(world.actor):
        ledger.begin()
        return answers.capture(world, world.acting, questions, step_kind="look")


def advance(world, minutes):
    with actor.bind(world.actor), world.operation("test:time"):
        world.advance(minutes)


results = []
with patch.dict(settings, mode="engine"):
    for lag in (5, encounters.E["trail"]["fresh_minutes"] - 1):
        game = simlib.campaign(f"trail_evidence_c126_{lag}", cls="ranger", seed=126, location="greywood", minutes=540)
        try:
            with patch.dict(settings, mode="composed"), patch("engine.trail_writer.render", side_effect=lambda facts, fallback: fallback) as writer:
                lead = find(game)
                discovery = writer.call_args.args[0]
                assert discovery.get("found_tracks") and "follow_minutes" not in discovery, discovery
                assert "minutes_since_witnessed_find" not in discovery, "finding a trail is not asking how much time has passed"
                with actor.bind(game.scene.actor), game.scene.operation("test:immediate_inspection"):
                    glance = answers.capture(game.scene, game.scene.acting, [usable], step_kind="look")
                    answers.publish(game.scene, glance)
                inspected = writer.call_args.args[0]
                assert "found_tracks" not in inspected and "follow_minutes" not in inspected, inspected
            who = game.scene.acting
            advance(game.scene, lag)
            world = game.reopen()
            beat = capture(world, [found_when, usable])
            assert beat.questions[0]["answered"], "a displayed finding must survive reopening and answer when this hunter found it"
            assert beat.trail["minutes_since_witnessed_find"] == lag and beat.trail["trail_status"] == "usable", beat.trail
            assert not capture(world, [age]).questions[0]["answered"], "an observation time cannot date the animal's passage"
            assert not capture(world, [question("How long since I saw another trail?", "time_since_finding",
                                               scope="another_group")]).questions[0]["answered"]
            named = world.world.bestiary[lead["creature"]].name
            claim = question(f"Are the {named} tracks still usable?", "tracks", subject=f"the {named} tracks")
            assert not capture(world, [claim]).questions[0]["answered"], "the hidden animal's ID is not an observed track identification"
            assert answers.last_trail_find(world, "other_viewer", lead["place"], "") == (None, False)
            assert answers.last_trail_find(world, who, "other_place", "") == (None, False)
            if lag == 5:
                # (c126) Delivery and its factual fallback must report which time answer actually reached the player.
                renderer = Mock(return_value="Five minutes have passed since you found the still legible sign. Its maker remains unseen.")
                with patch.dict(sys.modules, {"engine.trail_writer": SimpleNamespace(render=renderer)}), patch.dict(settings, mode="composed"):
                    with actor.bind(world.actor), world.operation("test:accepted_telling"):
                        answers.publish(world, beat)
                    assert game.store.load_story()[0][-1] == renderer.return_value
                    facts = renderer.call_args.args[0]
                    assert facts == dict(trail_status="usable", quarry_unseen=True, minutes_since_witnessed_find=5,
                                         questions=["time_since_finding", "tracks"]), facts
                    renderer.side_effect = lambda facts, fallback: fallback
                    failed = capture(world, [found_when, usable])
                    with actor.bind(world.actor), world.operation("test:fallback"), patch.object(answers, "trace") as display:
                        answers.publish(world, failed)
                    assert game.store.load_story()[0][-1] == renderer.call_args.args[1]
                    delivered = display.call_args.kwargs["questions"]
                    assert not delivered[0]["answered"] and delivered[1]["answered"]
                    assert failed.questions[0]["answered"], "retrying this passage needs the original available facts"
            with actor.bind(world.actor), world.operation("test:glance"):
                glance = answers.capture(world, who, [usable], step_kind="look")
                answers.publish(world, glance)
            world = game.reopen()
            assert capture(world, [found_when]).trail["minutes_since_witnessed_find"] == lag
            follow = ActionIntent(kind="search", seek=lead["creature"])
            with patch.dict(settings, mode="composed"), patch("engine.trail_writer.render", side_effect=lambda facts, fallback: fallback) as writer:
                with actor.bind(world.actor), world.operation("test:follow"), patch.object(world, "maybe_encounter", return_value=False) as roll:
                    world.step = follow
                    started = world.minutes
                    world.on_search(follow, "I follow their trail.")
                    world.step = None
                facts = writer.call_args.args[0]
                assert facts["trail_status"] == ("usable" if lag == 5 else "lost"), facts
                assert facts.get("follow_minutes") == world.minutes - started, facts
                assert "found_tracks" not in facts and "minutes_since_witnessed_find" not in facts, facts
            after = game.reopen()
            active = after.player_of(who).hunt
            if lag == 5:
                assert active and active["foes"] == lead["foes"] and active["minutes"] == lead["minutes"]
                expected = encounters.E["chance_on_search"] + encounters.E["trail"]["bonus"]
                if after.has("tracker") is not None:
                    expected += encounters.E["tracker_bonus"]
                expected += (after.mech("patient_watch") + (after.mech("sniffer") if after.companion_here() else 0)) / 100
                assert roll.call_args.args[0] == min(0.95, expected), roll.call_args
                results.append("same trail and real search bonus")
            else:
                assert active is None and not roll.called, "sign expired during the approach before any search roll"
                lost = capture(after, [usable, found_when])
                assert lost.trail["trail_status"] == "lost" and lost.questions[0]["answered"], lost
                assert lost.trail["minutes_since_witnessed_find"] == lag + encounters.E["search_minutes"], lost.trail
                traceable = capture(after, [question("Can I still follow these tracks?", "visibility")])
                assert traceable.questions[0]["answered"] and "unresolved" not in answers.compose(traceable.clauses, "engine"), traceable
                results.append("sign lost during approach and the hunter remembers finding it")
                unknown = after.world.bestiary["wolf"]
                group = [combat.fighter_from_creature(unknown, 1, "normal", "e1")]
                with actor.bind(after.actor), after.operation("test:unshown_discovery"):
                    after.keep_quarry(who, "tracks", unknown, group)
                legacy = capture(game.reopen(), [found_when, usable])
                assert legacy.questions[1]["answered"] and not legacy.questions[0]["answered"], legacy.questions
                assert "minutes_since_witnessed_find" not in legacy.trail
        finally:
            game.close()

print("OK c126", *results, sep="\n")
