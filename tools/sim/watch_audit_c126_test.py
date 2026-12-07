"""(c126) An audit reread can quote the same watch differently without changing what the player chose."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, combat, intent_audit, observation_answers
from llm import observation_reading as reading

stub = simlib.Stub("ranger", 126)
simlib.install(stub)
shown = simlib.quiet_console()
game = simlib.campaign("watch_audit_c126", cls="ranger", seed=126, location="greywood")
w = game.scene
w.opening()
watch = "I watch these tracks from here for five minutes."
questions = ["How long ago did I find these tracks?", "Can I still follow these tracks?"]
line = " ".join([watch, *questions])
queries = [dict(source=q, subject="current_quarry", referent="trail", property=prop, time="current",
                scope="current_group", sense="sight") for q, prop in zip(questions, ("time_since_finding", "tracks"))]
short = dict(kind="follow_the_groups_tracks", stop="after_the_stated_time", method="observe_from_here",
             action_source=watch[2:-1], wait_source="five minutes", questions=queries)
full = {**short, "kind": "observe_the_group_from_here", "action_source": watch, "wait_source": "for five minutes"}
glance = {**full, "stop": "check_now", "wait_source": ""}

try:
    with actor.bind(w.actor), patch.object(observation_answers, "mode", return_value="engine"):
        deer = w.world.bestiary["deer"]
        w.keep_quarry(w.acting, "tracks", deer, [combat.fighter_from_creature(deer, 1, "normal", "e1")])
        stub.plan = [short]
        first, = w.interpret(line)
        description = intent_audit.describe([first], w.situation())
        assert all(q in description for q in questions), description

        stub.plan = [short, glance]
        assert len(w.interpret(line)) == 1, "an immediate rereading of the same watch cannot add a physical step"
        stub.plan = [short, {**glance, "method": "speak", "action_source": " ".join(questions), "questions": []}]
        assert len(w.interpret(line)) == 1, "two attached questions cannot become an extra look or utterance"

        stub.plan = [{**short, "questions": [{**queries[0], "referent": "self"}]}]
        step, = w.interpret(line)
        assert reading.questions_for(step, w.acting)[0].referent == "trail", "the observer found these tracks"

        stub.plan = [short]
        asker = w.audit_asker()
        def compare(text, meaning, described, risk):
            assert all(q in described for q in questions)
            stub.plan = [full, {**glance, "wait_source": "for five minutes", "questions": queries[1:]}]
            return False, "Review the quoted interval and questions."
        with patch.object(w, "audit_asker", return_value=asker), patch.object(asker, "compare", side_effect=compare) as compared, \
                patch.object(intent_audit, "risk_flags", return_value=["multi_intent"]):
            checked, = w.understand(line)
        assert compared.called and [q.source for q in reading.questions_for(checked, w.acting)] == questions
        with patch.object(w, "attentive_watch") as run:
            w.run_step(0, [checked], line)
            run.assert_called_once_with(w.acting, line, 5, quarry=True, concealed=False, until_rest=False)

        stub.plan = [short, short]
        repeated = w.interpret(watch + " " + watch)
        assert len(intent_audit.fix(repeated)) == 2 and repeated[0].choice.start != repeated[1].choice.start
        for changes in ({"start": first.choice.start + len(watch) + 1}, {"duration_source": "six minutes"},
                        {"quarry": False}, {"until_rest": True}, {"concealment_source": "hiding"},
                        {"input_index": 1}, {"duration_input": 1}):
            replacement = first.model_copy(update={"choice": first.choice.model_copy(update=changes)})
            stub.plan = [short]
            with patch.object(w, "audit_plan", return_value=[replacement]), patch.object(w, "ask_back") as clarify:
                assert w.understand(line) is None and clarify.called, changes

        for still, inquiry in (
            ("I keep still beside the prints for five minutes.", "Can I still pick up the trail?"),
            ("I watch these tracks from here for five minutes.", "Can I still follow these tracks?"),
            ("We hold our position beside the spoor for five minutes.", "Is it possible to follow the spoor?"),
        ):
            question = {**queries[1], "source": inquiry}
            wrong_pursuit = {**short, "action_source": still, "method": "move_or_follow", "questions": []}
            only_asking = {**short, "action_source": inquiry, "method": "move_or_follow", "stop": "on_first_sight",
                           "wait_source": "", "questions": [question]}
            stub.plan = [wrong_pursuit, only_asking]
            typed = " ".join((still, inquiry))
            physical = w.understand(typed)
            assert physical and [s.approach for s in physical] == ["attentive_watch"], (typed, physical)
            assert [q.source for q in reading.questions_for(physical[0], w.acting)] == [inquiry]
            before = w.minutes
            old = w.player_of(w.acting).hunt
            old["minutes"] = before - 105
            shown.clear()
            with patch.object(w, "waiting_hazard", return_value=None), patch.object(w, "on_search", wraps=w.on_search) as search:
                w.play(typed)
            assert not search.called
            pages = [page for channel, page in shown if channel == "narrate"]
            assert len(pages) == 1 and "follow the tracks" in pages[0] and "5 minutes" in pages[0], pages
            w = game.reopen()
            assert w.minutes == before + 5 and w.player_of(w.acting).hunt == old and not w.wildlife

        follow = "I follow the prints from here for five minutes."
        stub.plan = [{**short, "action_source": follow, "method": "move_or_follow", "questions": []}]
        assert [s.kind for s in w.interpret(follow)] == ["search", "look"], "an actual pursuit keeps its own route"
        inquiry = "Could I still follow the spoor from this point?"
        stub.plan = [{**short, "method": "move_or_follow", "action_source": "follow the spoor", "wait_source": "",
                      "stop": "on_first_sight", "questions": [{**queries[1], "source": inquiry}]}]
        possible, = w.interpret(inquiry)
        assert possible.approach == "inspect_quarry", "a question stays a question when the reader copies only its verb phrase"
        independent = inquiry + " I follow the spoor."
        stub.plan = [{**short, "method": "move_or_follow", "action_source": "I follow the spoor.",
                      "wait_source": "", "stop": "on_first_sight", "questions": []}]
        chosen, = w.interpret(independent)
        assert chosen.kind == "search", "a subsequent affirmative choice authorizes its own pursuit"
finally:
    game.close()
print("c126 source-backed watch audit, equivalent reread and distinct occurrences passed")
