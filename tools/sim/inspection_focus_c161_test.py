"""(c161) Only a character's last grounded inspection with a delivered result supplies a referent."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine.operation import Operation
from storage import saves
from storage.campaign import CampaignStore


def check(label, value):
    assert value, label
    print("PASS", label)


saves.scratch("inspection_focus_c161")
store = CampaignStore.open_or_create("inspection_focus_c161")
post = "feature:gate-post"
wheel = "feature:cart-wheel"


def inspected(steps, ref="", *, who="ada", kind="action:look", words="I examine the post.", result="The timber has split.", deliver=True):
    revision = store.revision()
    op = Operation(f"op-{revision + 1}", kind, steps, 0, revision, words, actor=who)
    op.inspection_ref = ref
    if result:
        op.held.append(("ledger", (result,), {}))
    with store.transaction():
        store.commit_operation(op)
    if deliver:
        if result:
            store.remember_publication(who, steps, op.id, [("ledger", result)])
        store.mark_shown(op.id)
    return op.id


try:
    inspected(1, post)
    check("the acknowledged result of the previous character submission identifies its target", store.inspection_focus("ada", 2) == post)
    check("a current submission cannot supply its own referent", not store.inspection_focus("ada", 1))
    check("raw stable IDs stay out of the ordinary reader history", post not in str(store.recent_inputs("ada", 2)))

    inspected(2, wheel, who="ben", words="I examine the wheel.")
    check("another character's intervening submission has its own focus", store.inspection_focus("ada", 3) == post and store.inspection_focus("ben", 3) == wheel)
    store.close()
    store = CampaignStore.open_or_create("inspection_focus_c161")
    check("both references survive reopening under their original character", store.inspection_focus("ada", 3) == post and store.inspection_focus("ben", 3) == wheel)

    pending = inspected(3, wheel, deliver=False)
    store.remember_publication("ben", 3, pending, [("ledger", "Seen by someone else.")])
    check("an unshown result cannot reuse an older inspection", not store.inspection_focus("ada", 4))
    store.remember_publication("ada", 3, pending, [("ledger", "Only part of a pending result.")])
    check("a partially shown presentation cannot authorize the next reference", not store.inspection_focus("ada", 4))
    store.mark_shown(pending, recovered_excerpts=[("ledger", "One of the spokes is loose.")])
    check("acknowledged recovery restores the same target", store.inspection_focus("ada", 4) == wheel)

    inspected(4, post, result="", deliver=True)
    store.remember_publication("ada", 4, "world-passage", [("narration", "The wheelwright returned.")])
    check("an operation acknowledged without a shown inspection has no focus", not store.inspection_focus("ada", 5))
    inspected(5, post)
    inspected(5, wheel, kind="action:search", words="I examine the post and the wheel.")
    check("two inspected targets in one submission stay ambiguous", not store.inspection_focus("ada", 6))
    inspected(6, post)
    inspected(6, kind="clarify", words="I check the post, then look at that.")
    check("an intervening clarification on the same submission interrupts focus", not store.inspection_focus("ada", 7))
    inspected(7, wheel)
    inspected(7, kind="action:wait", words="I wait.")
    check("a separate deed on the same submission interrupts focus", not store.inspection_focus("ada", 8))
    inspected(8, post)
    plain = inspected(9, kind="action:wait", words="I wait.")
    check("a later submission without an inspection expires the earlier one", not store.inspection_focus("ada", 10))
    check("ordinary operations retain their existing recording fields", "inspection_ref" not in store.find_operation(plain))

    try:
        with store.transaction():
            inspected(10, wheel)
            raise RuntimeError("roll back the inspection")
    except RuntimeError as error:
        assert str(error) == "roll back the inspection"
    check("a rolled-back result cannot become the last inspection", not store.inspection_focus("ada", 11))

    inspected(11, wheel)
    record = store.load_operations()
    record.pop("recent_inputs", None)
    for entry in record["ops"]:
        entry.pop("inspection_ref", None)
    store._put("operations", json.dumps(record))
    check("older saves supply no guessed referent from the action text or the ledger", not store.inspection_focus("ada", 12))
finally:
    store.close()

import simlib
from core.interrupts import Interrupt
from engine import actor, passage_facts
from llm.gateway import LLMError
from ui import console

simlib.install(simlib.Stub("warrior", 11))
page = simlib.quiet_console()
game = simlib.campaign("inspection_passage_c161", seed=11, minutes=640, location="tilted_plough")
try:
    scene = game.scene
    who = scene.acting
    words = "I study the painted rail."

    def queued(writer):
        with actor.bind(scene.actor), scene.input(words, "line"):
            with scene.operation("action:look", words) as inspecting:
                inspecting.inspection_ref = post
                scene.mark_passage("passage", writer, lambda rng: ["The moment passes."])
            scene.run_passages()

    def painted():
        console.narrate("Red paint flakes away at the joint.")

    queued(painted)
    check("the released passage belongs to the inspection that requested it", game.store.inspection_focus(who, None) == post)
    scene.crash_after_commit = "passage"
    try:
        queued(painted)
    except Interrupt:
        pass
    else:
        raise AssertionError("the passage should still be waiting for delivery")
    check("an interrupted passage supplies no subject until its publication", not game.store.inspection_focus(who, None))
    scene = game.reopen(opening=False)
    assert scene.recover_unshown()
    check("recovery attributes the displayed passage to its committed inspection", game.store.inspection_focus(who, None) == post)

    scene.crash_after_commit = "action:look"
    try:
        queued(painted)
    except Interrupt:
        pass
    else:
        raise AssertionError("the writer should not yet have run")
    scene = game.reopen(opening=False)
    assert scene.recover_unshown()
    check("recovering an unwritten passage with no receipt leaves the subject unresolved", not game.store.inspection_focus(who, None))

    def rejected():
        console.narrate("Snow covers every joint.")
        raise LLMError("controlled rejection")

    queued(rejected)
    check("a rolled-back passage and its generic stand-in cannot authorize the inspection", not game.store.inspection_focus(who, None))
    check("the rejected draft was never published", "Snow covers" not in str(game.store.recent_inputs(who, None)))

    fact = "Two red strokes cross the rail."
    prose = "Two strokes of red paint cross the weathered rail."

    def observation():
        with actor.bind(scene.actor), scene.input(words, "line"):
            with scene.operation("action:look", words) as inspecting:
                inspecting.inspection_ref = post
                scene.narrate(passage_facts.observation("the rail", "Pine.", fact), words)
            scene.run_passages()

    from itertools import product
    from types import SimpleNamespace
    for trial, (stop, owed) in product((False, True), (("action:look", [fact]), ("passage", [prose]), ("acknowledged", []))):
        with patch("config.OBSERVATION_PAGE_TRIAL", trial), patch("scenes.world.fresh", return_value=SimpleNamespace(text=prose)), \
                patch("scenes.witness_publication.observed_page", return_value=prose):
            try:
                if stop == "acknowledged":
                    with patch.object(scene, "show_after", side_effect=Interrupt("after the passage was acknowledged")):
                        observation()
                else:
                    scene.crash_after_commit = stop
                    observation()
            except Interrupt:
                pass
            else:
                raise AssertionError(f"the interruption at {stop} was missed")
        scene = game.reopen(opening=False)
        page.clear()
        assert scene.recover_unshown()
        delivered = [text for kind, text in page if kind == "narrate" and text in (prose, fact)]
        check(f"reopening at {stop} delivers exactly the outstanding observation", delivered == owed)
        check(f"the observation delivered at {stop} belongs to its original action", game.store.inspection_focus(who, None) == post)

    page.clear()
    with patch.object(scene, "remember_narration", side_effect=LLMError("controlled failed publication")):
        observation()
    check("an approved observation receipt substitutes for the failed passage once", [text for _, text in page] == [fact])
    check("the factual stand-in lends its subject to a follow-up", game.store.inspection_focus(who, None) == post)
    with patch.object(scene, "remember_narration", side_effect=LLMError("controlled failed publication")), \
            patch.object(scene, "show_after", side_effect=Interrupt("the observation stand-in was acknowledged")):
        try:
            observation()
        except Interrupt:
            pass
        else:
            raise AssertionError("the interruption after the stand-in was missed")
    scene = game.reopen(opening=False)
    page.clear()
    assert scene.recover_unshown()
    check("an acknowledged factual stand-in is not replayed while clearing its parent's marker",
          all(text != fact for _, text in page) and game.store.inspection_focus(who, None) == post)
finally:
    game.close()

print("ALL PASS")
