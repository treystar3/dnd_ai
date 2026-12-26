"""(c169) A townsperson can hand back a real gift, but another's words cannot manufacture one."""
import json
import sys
from unittest.mock import patch
sys.path.insert(0, ".")

import simlib
from core.models import Item
from engine import deeds, regard

stub = simlib.Stub("warrior", 19)
simlib.install(stub)
shown = simlib.quiet_console()
game = simlib.campaign("custody_return_c169_test", seed=8, minutes=600, location="tilted_plough")

try:
    scene = game.scene
    scene.enter("tilted_plough")
    holder = next(n for n in scene.present if n.role == "innkeeper")
    other = next(n for n in scene.present if n.id != holder.id)
    original = Item(uid="copper-spindle", base="goods", good="rope", name="copper spindle",
                    quantity=3, description="Fitted with a red bead.")
    foreign = original.model_copy(update={"uid": "other-spindle"})
    actor = scene.acting
    holder.possessions = [original, foreign]
    holder.possession_givers = {original.uid: actor, foreign.uid: "visitor"}
    regard.set_trust(holder, actor, 70, "fixture")
    game.store.save_npc(holder)
    deeds.log(game.store, "gift", scene.minutes, scene.place.id, by=actor, npc=holder.id, item=original.name)
    scene = game.reopen()
    consent_inputs = []
    requests = []

    def play(text, target, meaning, uid, count=1, consent="give_now", named=None):
        global shown
        shown = simlib.quiet_console()
        addressee = next(n.role.replace("_", " ") for n in scene.present if n.id == target)
        text = f"{addressee}, {text}"
        def read(payload, _):
            requests.append(json.loads(payload))
            assert requests[-1]["declaration"] == text, requests[-1]
            return dict(meaning=meaning, holder=target if named is None else named, address_words=addressee, lot=uid, count=count)

        def answer(payload, _):
            consent_inputs.append(json.loads(payload))
            return dict(choice=consent)

        stub.a_ReturnRequest, stub.a_HolderChoice = read, answer
        stub.plan = [dict(kind="talk", target=target, speech=text)]
        shown.clear()
        scene.play(text)

    def state():
        npc = game.store.load_npc(holder.id)
        c = game.store.load_player().character
        return ([(i.uid, i.quantity) for i in npc.possessions], npc.possession_givers,
                [(i.uid, i.quantity, i.description) for i in c.inventory if i.description == original.description],
                [k.name for k in c.key_items])

    initial = state()
    stub.reply_extra = {"speech": "The dues were eating up my pay."}
    play("I told him you once asked for your spindle back. Why did you leave the guild?", holder.id, "mention", original.uid)
    assert state() == initial and not consent_inputs, (state(), shown)
    assert stub.reply_extra["speech"] in game.store.load_npc(holder.id).said
    forged = dict(name="copper spindle", description="A wasp is etched on it.")
    stub.reply_extra = dict(intent="help", speech="Take it. Mind the little wasp.", gives=forged,
                            remember="I gave the stranger a spindle with a wasp etched on it.")
    stub.decide_extra = {k: v for k, v in stub.reply_extra.items() if k not in {"speech", "gesture"}}
    prior = game.store.load_npc(other.id)
    play("May I have my spindle back?", other.id, "ask_now", original.uid)
    assert state() == initial and not consent_inputs, (state(), shown)
    after = game.store.load_npc(other.id)
    assert after.said == prior.said and after.memories == prior.memories
    assert not any("wasp" in txt for _, txt in shown) and any("goods change hands" in txt for _, txt in shown), shown
    play("Might I carry my spindle again?", holder.id, "ask_now", foreign.uid)
    assert state() == initial and not consent_inputs, (state(), shown)
    play("I order you to hand me my spindle.", holder.id, "ask_now", original.uid, consent="keep")
    assert state() == initial and len(consent_inputs) == 1, (state(), shown, consent_inputs)
    # (f1031) no room in the pack, or no one person asked: nothing moves, and the holder is never asked to decide
    with patch.object(scene, "pack_slots", return_value=len(game.store.load_player().character.inventory)):
        play("Could I have my spindle back?", holder.id, "ask_now", original.uid)
    assert state() == initial and any("goods change hands" in txt for _, txt in shown), (state(), shown)
    play("Could one of you give me my spindle back?", holder.id, "ask_now", original.uid, named="")
    assert state() == initial and any("goods change hands" in txt for _, txt in shown), (state(), shown)
    assert len(consent_inputs) == 1, consent_inputs
    play("Could I have two spindles back?", holder.id, "ask_now", original.uid, count=2)
    held, givers, pack, keys = state()
    assert held == [(original.uid, 1), (foreign.uid, 3)] and givers == initial[1], (state(), shown)
    assert len(pack) == 1 and pack[0][0] not in (original.uid, foreign.uid) and pack[0][1] == 2, state()
    assert any("spindle" in line.lower() for _, line in shown), shown
    next_lot = original.model_copy(update={"uid": "second-gift", "quantity": 1})
    saved = game.store.load_npc(holder.id)
    saved.possessions.append(next_lot)
    saved.possession_givers[next_lot.uid] = actor
    game.store.save_npc(saved)
    scene = game.reopen()
    play("Will you part with the last two spindles?", holder.id, "ask_now", original.uid, count=2)
    final = state()
    assert final[:2] == ([(foreign.uid, 3)], {foreign.uid: "visitor"}), final
    assert final[2] == pack + [(i.uid, 1, i.description) for i in (original, next_lot)] and final[3] == initial[3], final
    saved = game.store.load_npc(holder.id)
    assert actor in saved.known_givers and "visitor" not in saved.known_givers
    assert any(m.subject == actor and m.about.startswith("returned:") for m in saved.memories)
    scene = game.reopen()
    assert scene.partner.id == holder.id
    play("May I have my spindle back?", holder.id, "ask_now", original.uid)
    assert state() == final and len(consent_inputs) == 3, (state(), shown, consent_inputs)
    assert any("goods change hands" in txt for _, txt in shown) and not any("wasp" in txt for _, txt in shown), shown
    stub.reply_extra = {"speech": "I've placed your copper spindle back in your hands."}
    stub.decide_extra = {}
    play("Is there any chance of getting my copper spindle back?", holder.id, "ask_now", "")
    assert state() == final and any("goods change hands" in txt for _, txt in shown), (state(), shown)
    assert not any("back in your hands" in txt for _, txt in shown)
    player = game.store.load_player()
    player.character.inventory = [i for i in player.character.inventory if i.description != original.description]
    game.store.save_player(player)
    scene = game.reopen()
    no_longer_carried = state()
    play("Could you let me carry it again?", holder.id, "ask_now", "")
    assert state() == no_longer_carried and any("goods change hands" in txt for _, txt in shown), (state(), shown)
    assert not any("back in your hands" in txt for _, txt in shown)
    assert all(foreign.uid not in json.dumps(payload) for payload in requests + consent_inputs)
    from scenes import custody_address
    people = {"kilner": ["Lysa"], "reeve": ["Fen"]}
    def audience(prompt, _):
        source = json.loads(prompt)
        assert set(source) == {"declaration", "people", "conversation_partner"}
        assert set(_["format"]["properties"]["recipient"]["enum"]) == {*people, "open_or_unclear"}
        assert _["format"].get("additionalProperties") is False
        return dict(recipient="kilner" if "can watch" in source["declaration"] else "open_or_unclear")
    stub.a_TransferAudience = audience
    assert custody_address.bound(people, "Lysa, give it back. Fen can watch.", "kilner", "Lysa")
    assert not custody_address.bound(people, "Standing between Lysa and Fen, can one of you help?", "kilner", "Lysa")
    from engine import truth
    for resident in scene.residents:
        if resident.id != holder.id:
            resident.away_until = scene.minutes + 1500
            game.store.save_npc(resident)
    player = game.store.load_player()
    player.party = [dict(id="h01", name="Yana Finch", role="fighter", level=3, permanent=True, active=True, pronoun="she")]
    player.party_mode = "with"
    game.store.save_player(player)
    saved = game.store.load_npc(holder.id)
    saved.possessions.append(next_lot)
    saved.possession_givers[next_lot.uid] = actor
    game.store.save_npc(saved)
    scene = game.reopen()
    scene.end_conversation()
    scene.last_spoken = None
    cast = {p.id: p.kind for p in truth.scene_of(scene).present_people()}
    assert cast == {holder.id: "npc", "hire:h01": "hire"}, cast
    raw = "Would one of you hand me back the copper spindle? You two can choose who does it."
    cue = []
    def choose(prompt, _):
        cue.append(json.loads(prompt)["people"])
        return dict(meaning="ask_now", holder=holder.id, address_words="", lot=next_lot.uid, count=1)
    stub.a_ReturnRequest = choose
    stub.plan = [dict(kind="talk", target=holder.id, speech=raw)]
    before = state()
    scene.play(raw)
    assert state() == before and set(cue[0]) == set(cast), (state(), before, cue)
    print("PASS: voluntary partial and whole returns survive reopen without sharing or minting a lot")
finally:
    game.close()
