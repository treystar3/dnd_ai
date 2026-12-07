"""(c172) Consequential encounter actions use this input's authority through normal play and reload."""
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import combat, encounters, observation_answers

stub = simlib.Stub("ranger", 61)
simlib.install(stub)
simlib.quiet_console()
failures = []


def check(label, actual, expected):
    if actual != expected:
        failures.append(f"{label}: got {actual!r}, expected {expected!r}")


def sight(scene, species):
    creature = scene.world.bestiary[species]
    foe = combat.fighter_from_creature(creature, 1, "normal", "e1", creature.name, "far")
    scene.keep_quarry(scene.acting, "sight", creature, [foe])
    scene.store.save_player(scene.player_of(scene.acting))


def play(scene, words, contextual, current=None, repeat=False):
    reads = []

    def reading(request, wire):
        independent = "repeat_clause" in wire["format"]["properties"]
        reads.append(independent)
        row = current if independent and current else contextual
        return {"actions": [row], "repeat_clause": words if independent and repeat else "", "references": []}

    before = scene.minutes
    with patch.object(stub, "a_EncounterPlan", side_effect=reading), patch.object(encounters, "roll", return_value=None), \
            patch.object(scene, "resolve", return_value="success") as roll:
        scene.play(words)
    return scene.minutes - before, reads, roll.call_count


look = dict(kind="observe_the_group_from_here", subject="current_quarry", stop="check_now", summary="inspect")
another = dict(kind="other", subject="wider_world", summary="repeat")
wait = dict(kind="wait", subject="wider_world", wait_minutes=9, purpose="deliberately_pass_time", summary="linger")
shadow = dict(kind="shadow_the_group", subject="current_quarry", stop="after_the_stated_time",
              wait_minutes=11, summary="watch from concealment")
with closing(simlib.campaign("encounter_history_c172", cls="ranger", seed=61, minutes=60, location="greywood")) as game:
    scene = game.scene
    scene.opening()
    sight(scene, "deer")
    check("timed wait", play(scene, "I wait for nine minutes.", wait)[0], 9)
    scene = game.reopen()
    check("verified ordinary repeat in an encounter", play(scene, "Do that again.", wait, another, True)[:2], (9, [False, True]))
    check("timed vigil", play(scene, "I keep hidden and watch them for eleven minutes.", shadow)[0], 11)
    scene = game.reopen()
    check("verified timed vigil", play(scene, "Once more, please.", shadow, another, True), (11, [False, True], 1))
    check("a fresh question does not repeat a paraphrased vigil",
          play(scene, "Which way are they facing?", {**shadow, "summary": "stay low through a short vigil"}, look),
          (0, [False, True], 0))
    sight(scene, "badger")
    approach = dict(kind="approach_the_group", subject="current_quarry", summary="advance carefully")
    check("approach a distinct group", play(scene, "I creep closer to the badger.", approach)[2], 1)
    sight(scene, "deer")
    check("verified repeat cannot substitute new quarry",
          play(scene, "Again.", approach, another, True), (0, [False, True], 0))
    check("the unavailable approach asks for clarification", bool(scene.pending_clarify), True)

with closing(simlib.campaign("observed_history_c172", cls="ranger", seed=135, minutes=60, location="greywood")) as game, \
        patch.dict(observation_answers.voice_rules.V["observation_answers"], mode="engine"):
    scene = game.scene
    scene.opening()
    sight(scene, "deer")
    words = "I stay where I am and watch the deer for five minutes."
    watch = dict(kind="observe_the_group_from_here", subject="current_quarry", stop="after_the_stated_time",
                 method="observe_from_here", action_source=words, wait_source="five minutes", summary=words)
    check("stationary watch", play(scene, words, watch)[0], 5)
    scene = game.reopen()
    for line in ("Do that again.", "Once more."):
        check("verified stationary repeat " + line, play(scene, line, watch, another, True), (5, [False, True], 0))
    question = "Are they awake?"
    glance = dict(look, action_source=question, method="observe_from_here", questions=[
        dict(source=question, subject="they", referent="quarry", property="rest", sense="sight", time="current")])
    check("fresh question after stationary watch", play(scene, question, watch, glance), (0, [False, True], 0))
    check("stationary watch before quarry changes", play(scene, words, watch)[0], 5)
    sight(scene, "badger")
    check("stationary repeat cannot substitute a different group",
          play(scene, "Do that again.", watch, another, True), (0, [False, True], 0))
    check("the unavailable watch asks for clarification", bool(scene.pending_clarify), True)

assert not failures, "\n".join(failures)
print("PASS verified waits, watches and approaches remain attached to the current action and quarry")
