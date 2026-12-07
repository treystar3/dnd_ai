"""(c209) A player hears another player's words only at their shared station."""
import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import config
import simlib
from core.models import PublicPersona
from engine import actor, items
from engine.action_contracts import BoundGoal
from engine.actions import TIME_COST
from scenes import seat_speech
from storage import contract_pages


def guest(scene, uid, name, *, spot="", masked=False):
    state = scene.player_of(scene.acting).model_copy(deep=True)
    state.character.id, state.character.name, state.spot = uid, name, spot
    if masked:
        hood = items.make("warded_hood", "common", 1)
        state.character.equipment["head"] = hood
        state.public_persona = PublicPersona(name="Winter Coin", disguise=hood.base)
    scene.store.save_player(state, uid)
    return scene.store.load_player(uid)


def heard_after_reopen():
    name = "seat_speech_c209"
    uid, witness, away = "hidden_seat_id", "nearby_seat", "other_room_seat"
    words = "The blue bead is on the floor."
    with closing(simlib.campaign(name, seed=14, location="tilted_plough", minutes=120)) as game:
        scene = game.scene
        scene.opening()
        with actor.bind(scene.actor):
            target = guest(scene, uid, "Lysa", masked=True)
            guest(scene, witness, "Dev")
            guest(scene, away, "Odin", spot="a separate station")
            by_id = {person.id: person for person in seat_speech.visible_people(scene, scene.acting)}
            assert set(by_id) == {uid, witness} and by_id[uid].label == "a masked traveler", by_id
            assert "Lysa" not in by_id[uid].forms
            goal = BoundGoal("Said", scene.acting, uid, f'I tell the masked traveler "{words}"', words=words)
            prepared = seat_speech.terms(scene, goal)
            assert prepared and prepared["name"] == by_id[uid].label
            minutes = scene.minutes
            with scene.operation("test", "seat dialogue") as op:
                result = seat_speech.perform(scene, goal, prepared, op)
            assert op.state == "committed" and result and scene.minutes == minutes + TIME_COST["talk"]
            goal.check_result(result["effect"], result["actor"], result["recipient"], words=result["words"])
            assert result["method"] == "Speak" and not result["reply"]
            assert {f["kind"] for f in result["facts"]} == {"Said", "Heard"}
            assert all(f["words"] == words and f["minute"] == minutes for f in result["facts"])
            assert {uid, witness} <= {f["observer"] for f in result["facts"] if f["kind"] == "Heard"}
            assert away not in result["listeners"] and not contract_pages.pending(game.store, away)
            for viewer in (uid, witness):
                page, = contract_pages.pending(game.store, viewer)
                assert words in page["lines"][0] and uid not in str(page) and "Lysa" not in str(page)
            assert not contract_pages.pending(game.store, goal.actor)
            assert all("Lysa" not in json.dumps(f) for f in result["facts"])

            question = "Was there a bell?"
            ask = BoundGoal("Asked", scene.acting, uid, "I ask the traveler " + question, words=question)
            terms = seat_speech.terms(scene, ask)
            assert terms
            target.spot = "another room"
            game.store.save_player(target, uid)
            before = scene.minutes
            with scene.operation("test", "stale audience") as op:
                result = seat_speech.perform(scene, ask, terms, op)
            assert op.state == "committed" and result is None and scene.minutes == before
            assert len(contract_pages.pending(game.store, uid)) == 1 and not seat_speech.terms(scene, ask)
            target.spot = ""
            game.store.save_player(target, uid)
            terms = seat_speech.terms(scene, ask)
            with scene.operation("test", "no invented answer") as op:
                result = seat_speech.perform(scene, ask, terms, op)
            assert result["effect"] == "Asked" and not result["reply"]
            assert [f["kind"] for f in result["facts"]].count("Asked") == 1
            assert all(f["speaker"] == goal.actor for f in result["facts"])
            with patch.object(contract_pages, "has_room", return_value=False):
                before = scene.minutes
                with scene.operation("test", "full witness queue") as op:
                    assert seat_speech.perform(scene, ask, terms, op) is None
                assert op.state == "committed" and scene.minutes == before
    with closing(simlib.campaign(name, fresh=False)) as game:
        owed = contract_pages.pending(game.store, uid)
        assert len(owed) == 2 and words in str(owed[0]) and question in str(owed[1])
        assert len(contract_pages.pending(game.store, witness)) == 2 and not contract_pages.pending(game.store, away)


if __name__ == "__main__":
    with simlib.install(simlib.Stub("warrior", 14)), patch.object(config, "ACTION_CONTRACT_PILOT", True, create=True):
        simlib.quiet_console()
        heard_after_reopen()
    print("c209 player speech: station, masked identity, stale audience, heard evidence and durable pages passed")
