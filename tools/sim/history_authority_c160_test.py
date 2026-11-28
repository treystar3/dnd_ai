"""(c160) Last turn's command can supply a reference, but a new deed must come from this turn."""
import contextlib
import io
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor
from engine import objects
from engine import inventory
from llm.gateway import LLMError
from ui import console

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()


def exercise(game):
    scene = game.scene
    scene.enter("tilted_plough")

    def attempt(raw, first, independent, repeat="", fail=False):
        requests = []
        scene.interpret_calls = []

        def generate(task, system, req, schema, **kwargs):
            requests.append(req)
            if len(requests) == 1:
                return schema.model_validate({"actions": first})
            if fail:
                raise LLMError("controlled verification outage")
            assert "RECENT SUBMISSIONS" not in req and "EARLIER REVIEW" not in req
            return schema.model_validate({"actions": independent, "repeat_clause": repeat})

        with actor.bind(scene.actor), patch("scenes.world.generate", side_effect=generate):
            result = scene.interpret(raw, "EARLIER REVIEW")
        return result, requests

    wait = {"kind": "wait", "wait_minutes": 6, "summary": "wait for six minutes"}
    look = {"kind": "look", "summary": "notice the scarf"}
    stub.plan = [wait]
    original = "I wait for six minutes."
    scene.turn(original)
    now = scene.minutes
    raw = "Was her scarf blue?"
    guessed = dict(wait, wait_minutes=29, summary="stay longer")
    for question in (raw, "If I wait for 29 minutes, will she come back?", "I wait for 29 minutes only if she returns."):
        result, requests = attempt(question, [guessed], [look])
        assert result[0].kind == "look" and len(requests) == 2, (question, len(requests))
    def infer(request, wire):
        return {"actions": [wait if "RECENT SUBMISSIONS" in request else look], "repeat_clause": ""}
    with patch.object(stub, "a_ActionPlan", side_effect=infer), patch.object(scene, "on_wait", wraps=scene.on_wait) as waited:
        scene.turn(raw)
        assert not waited.called, "the earlier six-minute wait ran again on a question about a scarf"
    assert scene.minutes < now + 6
    assert any(c["plan"][0]["kind"] == "wait" for c in scene.interpret_calls)
    assert any(c["plan"][0]["kind"] == "look" for c in scene.interpret_calls)
    print("PASS an unrelated question never spends the preceding six-minute wait", file=sys.__stdout__)

    drop = {"kind": "drop", "item": "knot", "summary": "drop the knotted cord"}
    line = "I drop the knotted cord."
    with actor.bind(scene.actor), scene.input(line, "line"), scene.operation("action:drop", line):
        pass
    talk = {"kind": "talk", "speech": "Who owns it?", "summary": "ask the clerk who owns it"}
    result, requests = attempt("Who owns it?", [drop], [talk])
    assert [s.kind for s in result] == ["talk"] and len(requests) == 2
    assert [c["plan"][0]["kind"] for c in scene.interpret_calls] == ["drop", "talk"]
    mixed = "Who owns it? Then I study its color."
    result, requests = attempt(mixed, [drop, look], [talk, look], repeat="Who owns it?")
    assert [s.kind for s in result] == ["talk", "look"]
    result, requests = attempt("I ask the clerk who owns it.", [talk], [], "")
    assert result[0].kind == "talk" and len(requests) == 1
    print("PASS independent current words govern a different deed, mixed input, and ordinary pronouns", file=sys.__stdout__)

    repeat = "Do exactly that again."
    result, requests = attempt(repeat, [drop], [{"kind": "other"}], repeat=repeat)
    assert result[0].kind == "drop" and len(requests) == 2
    result, requests = attempt(repeat, [drop, wait], [look], repeat=repeat)
    assert [s.kind for s in result] == ["look"]
    try:
        attempt("Who owns it?", [drop], [look], fail=True)
    except LLMError:
        pass
    else:
        raise AssertionError("a failed current-only reading authorized an old command")
    print("PASS a verified single repeat can use its referent and failed corroboration authorizes nothing", file=sys.__stdout__)

    tools = [objects.make(game.store, scene.place.id, name, "A small tool.", made_by="authored", minute=scene.minutes)
             for name in ("brass plummet", "tin wedge")]
    prior = "May I take the brass plummet?"
    with actor.bind(scene.actor), scene.input(prior, "line"), scene.operation("action:talk", prior):
        console.npc_says("The clerk", "You may take the brass plummet.")

    def pickup(prompt, wire):
        if "RECENT SUBMISSIONS" in prompt:
            return {"actions": [{"kind": "pick_up", "item": "brass plummet", "count": 9, "force": True,
                                 "summary": "take the brass plummet"}]}
        return {"actions": [{"kind": "pick_up", "item": "it", "summary": "take it"}], "repeat_clause": "",
                "references": [{"step": 1, "slot": "item", "words": "it"}]}

    with patch.object(stub, "a_ActionPlan", side_effect=pickup), patch.object(scene, "on_pick_up", wraps=scene.on_pick_up) as take:
        scene.turn("I take it.")
    action = take.call_args.args[0]
    assert action.item == "brass plummet" and action.count == 1 and not action.force
    assert [e.ref for e in objects.carried(game.store, scene.acting)] == [tools[0].ref]
    assert game.store.load_entity(tools[1].ref).state == "here"
    print("PASS independent pickup carries the referenced object while keeping current count and force", file=sys.__stdout__)


def repeated_mechanics(game):
    scene = game.scene
    scene.enter("tilted_plough")
    prior = "I stay under the eaves for seven minutes."
    look = {"kind": "look", "summary": "inspect the eaves"}
    wait = {"kind": "wait", "wait_minutes": 7}

    def submit(words, contextual, current, repeat=""):
        reads = []
        def read(prompt, wire):
            history = "RECENT SUBMISSIONS" in prompt
            reads.append(history)
            return {"actions": [contextual if history else current], "repeat_clause": "" if history else repeat, "references": []}
        with patch.object(stub, "a_ActionPlan", side_effect=read):
            scene.turn(words)
        return reads

    stop = {"kind": "wait", "wait_until": "midday"}
    submit("I wait until midday.", stop, stop)
    before = scene.minutes
    reads = submit("I'll wait for seven minutes.", wait, wait)
    assert reads == [True] and scene.minutes - before == 7, (reads, scene.minutes - before)
    print("PASS a new fixed wait after waiting to a named time takes one reading", file=sys.__stdout__)

    for words, guessed in (("What color is the gutter?", wait),
                          ("If I wait for seven minutes, could the eaves keep me dry?", dict(wait, summary="linger for a short spell"))):
        submit(prior, wait, wait)
        before = scene.minutes
        reads = submit(words, guessed, look)
        assert reads[:2] == [True, False] and scene.minutes < before + 7, (words, reads, scene.minutes - before)
    submit(prior, wait, wait)
    scene = game.reopen(opening=False)
    scene.enter("tilted_plough")
    before = scene.minutes
    again = "Do exactly that again."
    reads = submit(again, wait, {"kind": "other", "summary": "repeat the last action"}, repeat=again)
    assert reads[:2] == [True, False] and scene.minutes - before == 7, (reads, scene.minutes - before)
    print("PASS paraphrased and sparse plans cannot replay a wait; a verified repeat spends its actual duration after a reload", file=sys.__stdout__)

    scene.pack.clear()
    scene.pack.extend(inventory.make_good(key, 6) for key in ("wine", "trail_ration"))
    game.store.save_player(scene.player_of(scene.acting))
    drop = {"kind": "drop", "item": "wine", "count": 2}
    submit("I set down two jars of wine.", drop, drop)
    reads = submit("I leave just one trail ration here.", dict(drop, summary="put down supplies"),
                   {"kind": "drop", "item": "trail ration", "count": 1})
    counts = {item.good: item.quantity for item in game.store.load_player().character.inventory}
    assert reads[:2] == [True, False] and counts == {"wine": 4, "trail_ration": 5}, (reads, counts)
    print("PASS a repeated inventory decision cannot apply its old quantity to a new item", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("history_authority_c160", seed=7, minutes=640, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
    mechanics_game = simlib.campaign("history_mechanics_c160", seed=17, minutes=640, location="tilted_plough")
    try:
        repeated_mechanics(mechanics_game)
    finally:
        mechanics_game.close()
print("ALL PASS")
