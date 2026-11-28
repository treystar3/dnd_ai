"""One period of observation can answer several questions without a second watch or look."""
import sys

sys.path.insert(0, ".")
from llm import observation_reading as reader

deed = "I watch these tracks from here for five minutes."
q1 = "How long ago did I find these tracks?"
q2 = "Can I still follow these tracks?"
line = " ".join((deed, q1, q2))


def question(source, prop):
    return dict(source=source, subject="trail", referent="trail", property=prop,
                sense="sight", time="current", scope="current_group")


queries = [question(q1, "time_since_finding"), question(q2, "tracks")]
watch = dict(kind="observe_the_group_from_here", stop="after_the_stated_time", method="observe_from_here",
             subject="current_quarry", summary=deed, action_source=deed, wait_source="five minutes", questions=queries)
look = {**watch, "stop": "check_now", "wait_source": "", "action_source": q2, "questions": queries[1:]}
for duplicate in (look, {**watch, "questions": queries[1:]}):
    read = reader.ObservedEncounterPlan.model_validate({"actions": [watch, duplicate]})
    steps = reader.authorized_steps(read, line)
    assert len(steps) == 1, steps
    step = reader.bind(steps[0], "viewer", line, quarry="Wolf")
    assert [(q.referent, q.property) for q in step.questions] == [
        ("trail", "time_since_finding"), ("trail", "tracks")], step

repeated = reader.ObservedEncounterPlan.model_validate({"actions": [watch, watch]})
assert len(reader.authorized_steps(repeated, f"{line} {line}")) == 2
action = reader.ObservedAction(kind="search", method="actively_search", summary="search",
                               action_source="look for fresh tracks nearby", questions=[
                                   {**question("look for fresh tracks", "identity"), "subject": "tracks"}])
reader.bind(action, "viewer", action.action_source)
assert not action.questions
seek = "I search the Greywood for signs of wolves."
read = reader.ObservedActionPlan.model_validate({"actions": [
    dict(kind="search", method="actively_search", action_source=seek, summary=seek, seek="wolves"),
    dict(kind="look", method="observe_from_here", action_source=seek, summary=seek,
         questions=[dict(source="signs of wolves", subject="wolves", referent="quarry", property="tracks",
                         scope="current_group", sense="sight", time="current")])]})
physical, = reader.authorized_steps(read, seek)
reader.bind(physical, "viewer", seek)
assert physical.kind == "search" and not physical.questions
print("OK c126 one observation per actual occurrence, both trail questions bound")
