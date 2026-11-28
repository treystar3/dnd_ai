"""(c126) An attentive interval reaches dispatch with only the costs and subject its actor chose."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, combat, observation_answers
from llm import observation_reading as reading


def check(label, ok):
    assert ok, label


stub = simlib.Stub("ranger", 126)
simlib.install(stub)
simlib.quiet_console()
game = simlib.campaign("deed_c126", cls="ranger", seed=126, location="greywood")
w = game.scene
w.opening()
source = "I stay where I am and watch the deer for five minutes."
question = "Are they getting closer?"
query = dict(source=question, subject="they", referent="quarry", property="range", time="change", sense="sight")
watch = dict(kind="observe_the_group_from_here", stop="after_the_stated_time", method="observe_from_here",
             action_source=source, wait_source="five minutes", questions=[query])

try:
    with actor.bind(actor.actor_of(w)), patch.object(observation_answers, "mode", return_value="engine"):
        deer = w.world.bestiary["deer"]
        foe = combat.fighter_from_creature(deer, 1, "normal", "e1", deer.name, "far")
        w.keep_quarry(w.acting, "sight", deer, [foe])
        line = source + " " + question
        stub.plan = [watch]
        step, = w.understand(line)
        check("the reconstructed live watch retains its stop", getattr(step, "approach", "") == "attentive_watch")
        check("the question survives repair and audit", reading.questions_for(step, w.acting)[0].property == "range")
        with patch.object(w, "attentive_watch") as run:
            w.run_step(0, [step], line)
            run.assert_called_once_with(w.acting, line, 5, quarry=True, concealed=False, until_rest=False)

        w.keep_quarry(w.acting, "tracks", deer, [foe])
        step, = w.interpret(line)
        check("a trail never redirects staying put into a pursuit", step.approach == "attentive_watch")
        w.forget_quarry(w.acting)
        ordinary = "I stay behind the wall and listen for seven minutes."
        stub.plan = [dict(kind="look", action_source=ordinary, method="observe_from_here", wait_source="seven minutes")]
        step, = w.understand(ordinary)
        with patch.object(w, "attentive_watch") as run:
            w.run_step(0, [step], ordinary)
            run.assert_called_once_with(w.acting, ordinary, 7, quarry=False, concealed=False, until_rest=False)

        first = "I listen here for five minutes."
        second = 'I whisper "Easy" to myself.'
        voice = dict(audience="self", delivery="quiet", form="direct", source=second, words="Easy")
        stub.plan = [dict(kind="look", action_source=first, method="observe_from_here", wait_source="five minutes"),
                     dict(kind="talk", action_source=second, method="speak", utterance=voice)]
        kept = w.understand(first + " " + second)
        check("a second deed retains its audience and order",
              len(kept) == 2 and kept[0].approach == "attentive_watch" and reading.utterance_for(kept[1], w.acting).audience == "self")

        stub.plan = [dict(kind="look", action_source="I listen here.", method="observe_from_here", wait_source="two hours")]
        check("time in a quotation cannot fund another deed",
              all(getattr(s, "approach", "") != "attentive_watch" for s in w.interpret('I listen here. They said "two hours".')))

        distinct = "I watch here for four minutes to see if anything changes."
        stub.plan = [dict(kind="look", action_source=distinct, method="observe_from_here", wait_source="four minutes")]
        check("an observational if-clause is not a hypothetical watch", w.interpret(distinct)[0].approach == "attentive_watch")
        for frame in ('On the post I read "I listen here for five minutes."', "I might listen here for five minutes.",
                      "I do not listen here for five minutes.", "Could I listen here for five minutes?"):
            stub.plan = [dict(kind="look", action_source="listen here for five minutes", method="observe_from_here", wait_source="five minutes")]
            check("only a chosen deed is authorized: " + frame, not w.interpret(frame))
        for frame, selection in (
            ("I look around, but I do not watch here for five minutes.", "I do not watch here for five minutes"),
            ("I listen first, then I might watch here for five minutes.", "watch here for five minutes"),
            ("I watch here for five minutes only if they return.", "I watch here for five minutes"),
            ("I look around, and if they return I watch here for five minutes.", "I watch here for five minutes"),
            ("If they return, then I watch here for five minutes.", "I watch here for five minutes"),
            ("I didn't watch here for five minutes.", "watch here for five minutes"),
            ("I watch here ten minutes, then I walk for five minutes.", "I watch here ten minutes, then I walk for five minutes"),
        ):
            stub.plan = [dict(kind="look", action_source=selection, method="observe_from_here", wait_source="five minutes")]
            check("a dependent or declined clause spends no time: " + frame, not w.interpret(frame))
        chosen = "I might follow later, but I listen here for five minutes."
        stub.plan = [dict(kind="look", action_source="I listen here for five minutes", method="observe_from_here", wait_source="five minutes")]
        check("an earlier hypothetical leaves an independent watch available", w.interpret(chosen)[0].approach == "attentive_watch")
        next_watch = "Then I listen here for five minutes."
        stub.plan = [dict(kind="look", action_source=next_watch, method="observe_from_here", wait_source="five minutes")]
        check("a watch can begin with its sequence word", w.interpret(next_watch)[0].approach == "attentive_watch")

        w.keep_quarry(w.acting, "sight", deer, [foe])
        hidden = "Keeping out of sight, I watch from here until the deer lie down."
        stub.plan = [{**watch, "stop": "when_the_group_rests", "wait_source": "", "action_source": hidden,
                      "event_source": "until the deer lie down", "concealment_source": "Keeping out of sight", "questions": []}]
        step, = w.understand(hidden)
        with patch.object(w, "attentive_watch") as run:
            w.run_step(0, [step], hidden)
            run.assert_called_once_with(w.acting, hidden, None, quarry=True, concealed=True, until_rest=True)
        stub.plan = [{**watch, "stop": "when_the_group_rests", "action_source": "I watch the deer.",
                      "wait_source": "", "event_source": "when they sleep", "questions": []}]
        check("a model-invented stop condition cannot spend time", not w.interpret("I watch the deer."))
        for ending in ("until the deer cross the stream", "until the deer wake from sleep", "until I fall asleep",
                       "until the wolves go to sleep", "until the deer approach a sleeping fox"):
            vigil = f"I watch from here {ending}."
            stub.plan = [{**watch, "stop": "when_the_group_rests", "action_source": vigil, "wait_source": "",
                          "event_source": ending, "questions": []}]
            check("a different stopping event cannot grant resting quarry: " + ending, not w.interpret(vigil))
        for manner, selected in (("standing in the open", "standing in the open"), ("without hiding", "hiding"),
                                 ("while the deer are hiding", "hiding")):
            vigil = f"I watch the deer for five minutes {manner}."
            stub.plan = [{**watch, "action_source": vigil, "concealment_source": selected, "questions": []}]
            check("the reader cannot roll stealth for a watch in the open: " + manner, not w.interpret(vigil))

        with w.operation("clarify", source):
            w.pending_clarify = {"text": source, "question": "Which animal?"}
        restored = game.reopen()
        stub.plan = [watch]
        clarified, = restored.understand("The deer.")
        check("clarification after reload preserves time from the earlier turn", clarified.choice.input_index == 0
              and clarified.choice.duration_source == "five minutes" and clarified.choice.source == source)
        stub.plan = [{**watch, "wait_source": "three minutes"}]
        amended, = restored.understand("Three minutes.")
        check("a direct duration correction uses its own occurrence",
              amended.choice.duration_input == 1 and amended.choice.duration_source == "Three minutes")
        stub.plan = [watch]
        check("a superseded duration cannot be charged", not restored.interpret("Three minutes.", inputs=(source, "Three minutes.")))
        restored.forget_quarry(restored.acting)
        for animal in ("wolves", "boars"):
            searching = f"I search the Greywood for signs of {animal}."
            goal = dict(source=f"signs of {animal}", subject=animal, referent="quarry", property="visibility", sense="sight", time="current")
            stub.plan = [dict(kind="search", action_source=searching, method="actively_search", questions=[goal])]
            seeking, = restored.interpret(searching)
            check("the search handler receives its source-backed subject: " + animal, seeking.kind == "search" and seeking.seek == animal)
            stub.plan = [dict(kind="search", action_source=searching, method="observe_from_here", questions=[goal])]
            looking, = restored.interpret(searching)
            check("reading evidence already here remains an inspection", looking.kind == "look" and not looking.seek)
        for subject, purpose in (("wolf tracks", "locate the pack"), ("deer prints", "reach the herd")):
            search = f"I search for {subject} to {purpose}."
            q = dict(source=purpose, subject=subject, referent="trail", property="visibility", sense="sight", time="current")
            stub.plan = [dict(kind="search", method="actively_search", action_source=search, questions=[q, {**q, "property": "identity"}])]
            step, = restored.interpret(search)
            check("the search target survives a separate purpose", step.seek == subject)
            check("a desired outcome creates no unanswered question", not reading.questions_for(step, restored.acting))
            for inquiry in ("determine whether the herd is still here", "find out which way they went", "estimate their age"):
                search = f"I search for {subject} to {inquiry}."
                stub.plan = [dict(kind="search", method="actively_search", action_source=search, seek=subject,
                                 questions=[{**q, "source": inquiry, "property": "other"}])]
                step, = restored.interpret(search)
                check("an indirect question remains attached", reading.questions_for(step, restored.acting)[0].source == inquiry)
            search = f"I search for {subject} to {purpose}. Are they fresh?"
            stub.plan = [dict(kind="search", method="actively_search", action_source=search.split(".")[0] + ".", seek=subject,
                              questions=[{**q, "source": "Are they fresh?", "property": "tracks"}])]
            step, = restored.interpret(search)
            check("a separate direct question remains attached", reading.questions_for(step, restored.acting)[0].source == "Are they fresh?")
finally:
    game.close()
print("c126 attentive deed and dispatch checks passed")
