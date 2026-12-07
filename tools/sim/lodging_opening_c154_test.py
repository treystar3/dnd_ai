"""A worker's next opening shows the lodging receipt they actually read."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from core.interrupts import Interrupt
from engine import objects
from scenes import lodging_agreement


config.LODGING_AGREEMENTS = True
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
events = simlib.quiet_console()
failed = []


def check(label, condition, detail=None):
    print(("PASS " if condition else "FAIL ") + label)
    if not condition:
        failed.append(label)
        print(detail)


def play(scene, host, words, purpose, **fields):
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="talk", source=words, issuer=host.id,
                                                        purpose=purpose, stance="own", **fields)]}
    events.clear()
    scene.play(words)


for performance, task in (("shift", "fold the linen"), ("mend", "mend the cedar shutter")):
    game = simlib.campaign("lodging_opening_" + performance + "_c154_test", seed=8, minutes=600,
                           location="tilted_plough")
    try:
        scene = game.scene
        scene.enter("tilted_plough")
        worker = scene.acting
        host = next(n for n in scene.present if n.role == "innkeeper")
        visitor = scene.player_of(worker).model_copy(deep=True)
        visitor.character.id, visitor.character.name = "visitor", "Quill"
        game.store.save_player(visitor, "visitor")
        terms = dict(task=task, performance=performance, reward="lodging", suitable=True)
        if performance == "mend":
            shutter = objects.make(game.store, "tilted_plough", "a cedar shutter", minute=scene.minutes)
            objects.change(game.store, shutter, "broken", scene.minutes)
            terms.update(object_ref=shutter.ref, object_words="cedar shutter")
        play(scene, host, f"I could {task} in exchange for a bed.", "offer", **terms)
        offer, = lodging_agreement.candidates(scene, worker)
        quote = next(event for event in events if task in event[1])
        events.clear()
        scene = game.reopen()
        check(performance + " offer reopens in its original channel", quote in events, events)
        if performance == "mend":
            game.crash_after_commit("action:other")
        try:
            play(scene, host, "I accept.", "accept", offer_ref=offer["ref"], version=offer["version"])
        except Interrupt:
            assert performance == "mend"
            scene = game.reopen(opening=False)
            scene.player = game.store.load_player("visitor")
            events.clear()
            scene.opening()
            check("another guest cannot see or consume a pending acceptance",
                  all(task not in line for _, line in events) and bool(game.store.unshown()), events)
            scene = game.reopen(opening=False)
            events.clear()
            scene.opening()
        active, = lodging_agreement.candidates(scene, worker)
        assert active["state"] == "active", active
        receipt, = [event for event in events if event[0] == "note" and "Request taken" in event[1]]
        check(performance + " acceptance reaches the player once and has awarded no room",
              task in receipt[1] and not game.store.load_player().room and not game.store.unshown(), events)
        scene.play("#quests")
        events.clear()
        scene = game.reopen()
        check(performance + " worker reopens on the accepted request after reading the quest pane",
              events.count(receipt) == 1 and quote not in events, events)
        if performance == "shift":
            game.crash_after_commit("action:other")
            try:
                play(scene, host, "I start folding the linen now.", "perform",
                     offer_ref=active["ref"], version=active["version"])
            except Interrupt:
                events.clear()
                scene = game.reopen()
            payment, = [event for event in events if "finish 2 hours" in event[1]]
            events.clear()
            scene = game.reopen()
            check("a recovered payment supersedes the previous acceptance on the following opening",
                  payment in events and receipt not in events and game.store.load_player().room == "tilted_plough", events)
        scene.player = game.store.load_player("visitor")
        events.clear()
        scene.opening()
        check(performance + " bystander opening reveals no work or accepted terms",
              all(task not in line for _, line in events), events)
    finally:
        game.close()

game = simlib.campaign("lodging_compound_opening_c154_test", seed=8, minutes=600, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    host = next(n for n in scene.present if n.role == "innkeeper")
    play(scene, host, "I could fold the linen in exchange for a bed.", "offer",
         task="fold the linen", performance="shift", reward="lodging", suitable=True)
    offer, = lodging_agreement.candidates(scene, scene.acting)
    stub.a_AgreementPlan = lambda *_: {"actions": [
        dict(kind="look", purpose="ordinary", source="I look around."),
        dict(kind="talk", purpose="accept", source="I accept.", issuer=host.id, stance="own",
             offer_ref=offer["ref"], version=offer["version"])]}
    events.clear()
    scene.play("I look around. I accept.")
    receipt, = [event for event in events if event[0] == "note" and "Request taken" in event[1]]
    assert any(kind == "narrate" for kind, _ in events[:events.index(receipt)]), events
    events.clear()
    scene = game.reopen()
    check("a receipt displayed after a buffered look is still the last page", receipt in events, events)
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="look", purpose="ordinary", source="I look around.")]}
    events.clear()
    scene.play("I look around.")
    later = next(event for event in events if event[0] == "narrate")
    events.clear()
    game.reopen()
    check("a later passage supersedes the material note", later in events and receipt not in events, events)
finally:
    game.close()

sys.exit(bool(failed))
