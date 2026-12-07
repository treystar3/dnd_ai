"""(c171) A returning screen can read its character's gift choices and refusals after a restart."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from core.typed import gameplay
from engine import items, public_identity, quarry
from npc.models import NPC
from scenes import character_controls
from ui.gui.bridge import Bridge
from ui.gui.projection import public_receipts


def play(bridge, scene, payload):
    seat = bridge.seat(scene.acting)

    def submit():
        with bridge.cv:
            assert bridge.cv.wait_for(lambda: seat.state().prompt is not None, timeout=5)
            ticket = seat.state()
        assert bridge.submit(payload, control=asdict(ticket), request_id=ticket.request_id)
        return ticket.request_id

    with ThreadPoolExecutor(max_workers=1) as pool:
        submitted = pool.submit(submit)
        scene.play(bridge.ask(main=True, character_id=scene.acting))
        return submitted.result(timeout=5)


simlib.install(simlib.Stub("ranger", 17))
simlib.quiet_console()
with closing(simlib.campaign("gift_receipts", cls="ranger", seed=17, location="trading_square")) as game:
    scene = game.scene
    who = scene.acting
    state = scene.player_of(who)
    for key, name in ((public_identity.KEY, "Second Face"), (quarry.KEY, "Sure Trail"), (quarry.MERCY, "Stay the Blow")):
        state.character.passives.append(Passive(id=f"gift_{key}", mechanic=key, name=name, description="", tier="light"))
    hood = items.make("warded_hood", "common", 1)
    state.character.inventory.append(hood)
    scene.play("#equip " + hood.name)
    assert any(row.get("can_disguise") for row in scene.gear_data()["slots"])
    guide = NPC(id="private_guide_key", name="Ava", role="guard", people="human", location=state.location)
    game.store.save_npc(guide)
    scene.present = [guide]
    scene.visitors = [(guide.id, scene.minutes + 120, state.location)]
    mark = {"pane": "character", "action": "mark_quarry", "choice": scene.quarry_choices(who)[0]["token"]}
    disguise = "#disguise head as Blue Rook"
    with closing(Bridge()) as bridge, bridge.campaign(game.name, who, outcomes=game.store.input_outcomes):
        bridge.pinned = None
        bound = play(bridge, scene, disguise)
        refused = play(bridge, scene, "#disguise head as Red Rook")
        marked = play(bridge, scene, mark)
        missed = play(bridge, scene, dict(mark, choice="0" * 24))
        mercy = next(pick for pick, (_, intent) in character_controls.choices(scene, who).items() if intent.seek == "mercy")
        toggle = dict(mark, action="use_ability", choice=mercy)
        spared = play(bridge, scene, toggle)
        stale = play(bridge, scene, toggle)
    scene = game.reopen(opening=False)
    state = scene.player_of(who)
    assert state.public_persona.name == "Blue Rook" and state.mercy_ref == state.quarry_ref == "npc:" + guide.id
    rows = game.store.input_outcomes.recent(who)
    visible = public_receipts(rows, who)
    assert not public_receipts(rows, "other") and not gameplay("#audit") and not gameplay(disguise, phone=True)

    def operation(request, fact, value):
        matches = [row for row in visible if row["request_id"] == request]
        assert len(matches) == 1 and matches[0]["state"] == "complete", ("missing public receipt", request)
        ops = [op for op in matches[0]["operations"] if op["result_facts"].get(fact) is value]
        assert len(ops) == 1 and ops[0]["result"], (fact, value, matches)
        assert guide.id not in str(ops[0]["result_facts"]) and guide.id not in ops[0]["result"]
        return ops[0]["result"]

    assert "Blue Rook" in operation(bound, "disguise_bound", True)
    assert "Blue Rook" in operation(refused, "disguise_bound", False)
    assert "Quarry" in operation(marked, "quarry_marked", True)
    assert "no longer" in operation(missed, "quarry_marked", False)
    assert "alive" in operation(spared, "take_alive", True)
    choice_key = scene.quarry_token(who, state.quarry_ref)
    mercy_receipt = next(row for row in visible if row["request_id"] == spared)
    assert choice_key not in str(mercy_receipt) and "used Stay the Blow" in str(mercy_receipt)
    assert "no longer" in operation(stale, "available", False)
print("PASS gift results, stale choices and character privacy survive reopening", file=sys.__stdout__)
