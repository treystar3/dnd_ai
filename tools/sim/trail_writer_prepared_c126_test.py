"""(c126) Real trail telling calls are served outside a write and only the accepted page is committed."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import observation_answers, operation, trail_writer


stub = simlib.Stub("ranger", 126)
simlib.install(stub)
simlib.quiet_console()
game = simlib.campaign("trail_writer_prepared_c126", cls="ranger", seed=126, location="greywood", minutes=540)
calls = []
accepted = "You have just found tracks you can follow. Their makers remain out of sight."
watched = "You spend five minutes watching. You can still follow the tracks. Their makers remain out of sight."


def write(request, k):
    if trail_writer.WRITE not in k["messages"][0]["content"]:
        return {"text": "The path lies ahead."}
    calls.append(("write", operation.current(), game.store._depth))
    return {"text": watched if trail_writer.MEANINGS["watch_minutes"] in request else accepted}


def review(request, k):
    calls.append(("check", operation.current(), game.store._depth))
    watching = request == watched
    return {"trail_status": "usable", "animals_visible": "out_of_sight", "species": "", "follow_time": "",
            "watch_time": "five minutes" if watching else "",
            "discovery_time": "" if watching else "You have just found tracks", "discovery_immediate": not watching, "other_claims": []}


try:
    scene = game.scene
    scene.opening()
    stub.a_Narration = write
    stub.a_Review = review
    stub.plan = [dict(kind="search", method="actively_search", action_source="I search for animal tracks")]
    with patch.dict(observation_answers.voice_rules.V["observation_answers"], mode="composed"), patch.object(
        scene, "maybe_encounter", return_value=False
    ):
        scene.play("I search for animal tracks.")
    assert calls == [("write", None, 0), ("check", None, 0)], [(task, op.kind if op else None, depth) for task, op, depth in calls]
    assert game.store.load_story()[0].count(accepted) == 1, game.store.load_story()
    assert game.reopen().player_of(scene.acting).hunt["stage"] == "tracks"
finally:
    game.close()

calls.clear()
game = simlib.campaign("trail_writer_buffered_c126", cls="ranger", seed=126, location="greywood", minutes=540)
try:
    from engine import encounters
    scene = game.scene
    scene.opening()
    start = scene.minutes
    search = "I search for animal tracks."
    watch = "Then I watch the sign here for five minutes."
    stub.plan = [dict(kind="search", method="actively_search", action_source=search),
                 dict(kind="look", method="observe_from_here", action_source=watch, wait_source="five minutes")]
    with patch.dict(observation_answers.voice_rules.V["observation_answers"], mode="composed"), patch.object(
        scene, "maybe_encounter", return_value=False
    ), patch.object(encounters, "roll", return_value=None):
        scene.play(search + " " + watch)
    assert calls == [("write", None, 0), ("check", None, 0)] * 2, calls
    records = game.store.load_operations()["ops"]
    assert sum(r.get("activity") == "attentive_watch" for o in records for r in o["rows"]) == 1
    assert scene.minutes == start + encounters.E["search_minutes"] + 5
    scene = game.reopen()
    pages = game.store.load_story()[0]
    assert pages.count(accepted) == pages.count(watched) == 1 and pages.index(accepted) < pages.index(watched), pages
    assert scene.minutes == start + encounters.E["search_minutes"] + 5
    assert sum(o["kind"] == "passage" and o.get("text") == search + " " + watch for o in records) == 1
finally:
    game.close()

print("OK c126 write and validation outside the transaction, one accepted trail page, reopened save")
