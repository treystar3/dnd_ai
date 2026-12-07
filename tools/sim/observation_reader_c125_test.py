"""(c125) The actor's actual examination reaches its step without granting a later intended deed."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, combat, ledger, observation_answers
from llm import observation_reading as reading
from llm.contracts import ActionPlan, CampIntent, EncounterPlan

stub = simlib.Stub("ranger", 125)
simlib.install(stub)
shown = simlib.quiet_console()
game = simlib.campaign("questions_c125", cls="ranger", seed=125, location="greywood")
w = game.scene
w.opening()

def ask(source, subject, prop, referent="quarry", time="current"):
    return dict(source=source, subject=subject, property=prop, referent=referent, time=time, sense="sight")

q1 = ask("can I see the makers", "the makers", "visibility")
q2 = ask("an older mark on this print", "this print", "other", referent="trail", time="earlier")
line = "From where I stand, can I see the makers? I also check for an older mark on this print."

try:
    for branch in (reading.ObservedQuarryWatch, reading.ObservedOtherAction,
                   reading.ObservedIndependentWait, reading.ObservedAction, reading.ObservedCampIntent):
        properties = list(branch.model_json_schema()["properties"])
        assert properties.index("kind") < properties.index("questions"), branch.__name__
    repeated = reading.ObservedCampIntent(kind="scout", questions=[q1, q1, q2])
    reading.bind(repeated, w.acting, line)
    assert [q.source for q in reading.questions_for(repeated, w.acting)] == [q1["source"], q2["source"]]
    with actor.bind(actor.actor_of(w)):
        for mode in ("off", "count"):
            stub.plan = [dict(kind="look", questions=[q1], summary="Inspect the ground")]
            with patch.object(observation_answers, "mode", return_value=mode):
                step, = w.interpret(line)
            assert type(step) is ActionPlan.model_fields["actions"].annotation.__args__[0]
            assert reading.questions_for(step, w.acting) == ()
        assert stub.calls["ActionPlan"] >= 2 and not stub.calls.get("ObservedActionPlan")

        with patch.object(observation_answers, "mode", return_value="engine"):
            stub.plan = [dict(kind="look", summary="Look from here", questions=[q1, q2])]
            step, = w.interpret(line)
            assert [q.source for q in reading.questions_for(step, w.acting)] == [q1["source"], q2["source"]]
            assert reading.questions_for(step, "another traveller") == ()
            assert step.kind == "look" and not step.speech

            creature = w.world.bestiary["deer"]
            foe = combat.fighter_from_creature(creature, 1, "normal", "e1", creature.name, "far")
            w.keep_quarry(w.acting, "tracks", creature, [foe])
            stub.plan = [dict(kind="observe_the_group_from_here", questions=[q1, q2])]
            observed, = w.interpret(line + " I might follow them later.")
            assert observed.kind == "look" and observed.approach == "inspect_quarry"
            assert [q.property for q in reading.questions_for(observed, w.acting)] == ["visibility", "other"]
            assert observed.wait_minutes == 0 and not observed.speech

            stub.plan = [dict(kind="wait", wait_minutes=4, wait_source="four quiet minutes")]
            wait, = w.interpret("I stay here by the prints for four quiet minutes.")
            assert wait.kind == "wait" and wait.wait_source == "four quiet minutes"
            assert reading.questions_for(wait, w.acting) == ()
            stub.plan = [dict(kind="wait", wait_minutes=10, wait_source="ten days")]
            wait, = w.interpret("I wait without keeping count.")
            assert not wait.wait_source

            stub.plan = [dict(kind="follow_the_groups_tracks", stop="when_the_group_rests", questions=[q1])]
            first, end = w.interpret("I follow until they rest. When they settle, can I see the makers?")
            assert first.kind == "search" and end.approach == "await_rest"
            assert not reading.questions_for(first, w.acting)
            assert [q.source for q in reading.questions_for(end, w.acting)] == [q1["source"]]

            stub.plan = [dict(kind="observe_the_group_from_here", questions=[q1]),
                         dict(kind="follow_the_groups_tracks", stop="on_first_sight")]
            before, after = w.interpret("First, can I see the makers? Then I follow their prints.")
            assert before.approach == "inspect_quarry" and after.kind == "search"
            assert not reading.questions_for(after, w.acting)
            stub.plan = [dict(kind="follow_the_groups_tracks", stop="on_first_sight", questions=[q1],
                              method="observe_from_here", action_source="can I see the makers"),
                         dict(kind="wait", purpose="deliberately_pass_time", wait_minutes=20,
                              method="mentioned_only", action_source="I might wait later")]
            check, = w.interpret("Without moving, can I see the makers? I might wait later.")
            assert check.kind == "look" and check.approach == "inspect_quarry" and check.wait_minutes == 0

            query = {**ask("Can I identify what left this mark", "current_quarry", "identity"), "scope": "current_group"}
            inspect = dict(kind="follow_the_groups_tracks", stop="check_now", questions=[query], method="move_or_follow",
                           action_source="I kneel beside this mark to examine it")
            stub.plan = [inspect]
            check, = w.interpret("I kneel beside this mark to examine it. Can I identify what left this mark?")
            assert check.approach == "inspect_quarry" and check.kind == "look"
            assert reading.questions_for(check, w.acting)[0].referent == "quarry"
            stub.plan = [{**inspect, "action_source":"I watch the wolves", "questions":[
                {**query, "source":"Are the wolves asleep", "property":"rest"}]}]
            check, = w.interpret("I watch the wolves. Are the wolves asleep?")
            assert reading.questions_for(check, w.acting)[0].referent == "other"

            stub.plan = [dict(kind="wait", wait_minutes=8, wait_source="eight minutes"),
                         dict(kind="talk", method="speak", action_source="I am unsure where to go",
                              utterance=dict(audience="self", delivery="quiet", form="reported",
                                             source="I am unsure where to go", words="I am unsure where to go"))]
            only, = w.interpret("I wait eight minutes. I am unsure where to go.")
            assert only.kind == "wait"

            stub.plan = [dict(kind="talk", speech="Stay here", target="self", method="speak",
                              utterance=dict(audience="self", delivery="quiet", form="reported",
                                             source="I murmur to myself", words="Stay here"))]
            quiet, = w.interpret("I murmur to myself, 'Stay here'.")
            utterance = reading.utterance_for(quiet, w.acting)
            assert utterance and utterance.words == "Stay here" and utterance.form == "direct"

        invalid = reading.ObservedCampIntent(kind="scout", questions=[q1, {**q2, "source": "a second unseen camp"}])
        reading.bind(invalid, w.acting, line)
        questions = reading.questions_for(invalid, w.acting)
        assert [q.source for q in questions] == [q1["source"]]
        assert isinstance(invalid, CampIntent) and "questions" not in CampIntent.model_fields
        other = ask("Is the opening in sight", "the camp", "visibility", referent="camp")
        reading.bind(camp := reading.ObservedCampIntent(kind="scout", questions=[other]), w.acting,
                     "I listen to the camp. Is the opening in sight?")
        assert reading.questions_for(camp, w.acting)[0].referent == "other"
        assert "questions" not in EncounterPlan.model_json_schema()["$defs"]["QuarryWatch"]["properties"]

        with patch.object(observation_answers, "mode", return_value="engine"):
            whisper = dict(audience="self", delivery="quiet", form="direct", source="I whisper 'Steady' to myself", words="Steady")
            call = dict(audience="public", delivery="loud", form="direct", source="I call 'Steady' to everyone", words="Steady")
            query = ask("are the makers in sight", "the makers", "visibility")
            stub.plan = [dict(kind="talk", speech="Steady", utterance=whisper), dict(kind="talk", speech="Steady", utterance=call),
                         dict(kind="observe_the_group_from_here", questions=[query])]
            mixed = "I whisper 'Steady' to myself. Then I call 'Steady' to everyone. From here, are the makers in sight?"
            rows = w.interpret(mixed)
            assert [r.kind for r in rows] == ["talk", "talk", "look"]
            assert [reading.utterance_for(r, w.acting).audience for r in rows[:2]] == ["self", "public"]
            assert reading.utterance_for(rows[0], "another traveller") is None
            shown.clear()
            w.play(mixed)
            said = [r for r in ledger.last() if r.get("utterance")]
            assert [(r["utterance"], r["recipient"], r["delivery"]) for r in said] == [
                ("Steady", "self", "quiet"), ("Steady", "public", "loud")]
            assert not w.partner
            assert len([entry for entry in shown if "Steady" in str(entry)]) == 2

            stub.plan = [dict(kind="talk", speech=query["source"], utterance={**call, "source":"I call", "words":query["source"]}),
                         dict(kind="observe_the_group_from_here", questions=[query])]
            silent = 'I read the word "Stay" on a scrap and look silently: are the makers in sight?'
            only, = w.interpret(silent)
            assert only.kind == "look" and reading.questions_for(only, w.acting)
            bare = only.model_copy(update={"seek":"", "summary":"attend to the quarry"})
            # (f887) drop_restatements is gone: nothing drops the look that carries the player's questions
finally:
    game.close()
print("observation_reader_c125 OK")
