"""A second guest's normal input, last page and crash recovery belong to their own save slot."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from engine import inventory
from scenes import lodging_agreement

config.LODGING_AGREEMENTS = True
inventory.RULES.update(bind_typed_trades=False, bind_shop_clicks=False)
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
events = simlib.quiet_console()
game = simlib.campaign("lodging_guest_c154_test", seed=8, minutes=600, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    first = scene.acting
    original = game.store.player_text(first)
    guest = scene.player_of(first).model_copy(deep=True)
    guest.character.id, guest.character.name = "second", "Quill"
    game.store.save_player(guest, "second")
    scene.player = guest
    host = next(n for n in scene.present if n.role == "innkeeper")
    words = "I could fold the linen in exchange for a bed."
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="talk", purpose="offer", source=words,
        issuer=host.id, stance="own", task="fold the linen", performance="shift", reward="lodging", suitable=True)]}
    scene.play(words)
    assert game.store.player_text(first) == original, "a second guest's offer overwrote the original character"
    assert len(lodging_agreement.candidates(scene, "second")) == 1
    assert not lodging_agreement.candidates(scene, first)
    words = "I accept the offer."
    job, = lodging_agreement.candidates(scene, "second")
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="talk", purpose="accept", source=words,
        issuer=host.id, offer_ref=job["ref"], version=job["version"], stance="own")]}
    scene.play(words)
    job, = lodging_agreement.candidates(scene, "second")
    assert job["state"] == "active", job
    words = "I start folding the linen now."
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="other", purpose="perform", source=words,
        issuer=host.id, offer_ref=job["ref"], version=job["version"], stance="own")]}
    from core.interrupts import Interrupt
    game.crash_after_commit("action:other")
    try:
        scene.play(words)
    except Interrupt:
        pass
    unpaid = game.store.load_player(first)
    assert not unpaid.room and game.store.load_player("second").room == "tilted_plough"
    pending = game.store.unshown()
    assert any(entry.get("actor") == "second" for entry in pending.values())
    scene = game.reopen(opening=False)
    config.LODGING_AGREEMENTS = False
    events.clear()
    scene.opening()
    assert not any("fold the linen" in str(event) or "finish 2 hours" in str(event) for event in events), events
    assert set(pending) <= set(game.store.unshown()), "a bystander consumed the worker's receipt"
    config.LODGING_AGREEMENTS = True
    scene.player = game.store.load_player("second")
    events.clear()
    scene.opening()
    assert any("finish 2 hours" in str(event) for event in events), events
    assert not set(pending).intersection(game.store.unshown())
    scene = game.reopen(opening=False)
    events.clear()
    scene.opening()
    assert not any("fold the linen" in str(event) or "finish 2 hours" in str(event) for event in events), events
    assert game.store.load_player(first).character.id == first and not game.store.load_player(first).room
    print("PASS two guests keep their characters, bargains, last pages and unshown receipts through reopening")
finally:
    game.close()

game = simlib.campaign("lodging_renamed_guest_c154_test", seed=8, minutes=600, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    worker = scene.player_of(scene.acting)
    worker.character.id = "wren"
    game.store.save_player(worker)
    host = next(n for n in scene.present if n.role == "innkeeper")
    words = "I could fold the linen in exchange for a bed."
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="talk", purpose="offer", source=words,
        issuer=host.id, stance="own", task="fold the linen", performance="shift", reward="lodging", suitable=True)]}
    scene.play(words)
    for purpose, words in (("accept", "I accept the offer."), ("perform", "I start folding the linen now.")):
        job, = lodging_agreement.candidates(scene, "wren")
        stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="other", purpose=purpose, source=words,
            issuer=host.id, offer_ref=job["ref"], version=job["version"], stance="own")]}
        scene.play(words)
    assert game.store.load_player().room == "tilted_plough"
    assert game.store.player_text("wren") is None, "settling created a duplicate of the renamed original character"
    print("PASS a renamed founding guest earns the room in the original save slot")
finally:
    game.close()
