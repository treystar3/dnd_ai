"""(c160) A follow-up can refer to this character's recent words and page after a reload."""
import contextlib
import io
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.interrupts import Interrupt
from engine import actor, candidates, features, ledger, operation
from llm.gateway import LLMError
from ui import console

simlib.install(simlib.Stub("warrior", 7))
simlib.quiet_console(("narrate", "say", "npc_says", "dialogue", "note", "ledger"))


def read(scene, words):
    requests = []

    def capture(task, system, request, schema, **sampling):
        assert task == "interpret_action"
        requests.append(request)
        return schema.model_validate({"actions": [{"kind": "look"}]})

    with actor.bind(scene.actor), patch("scenes.world.generate", side_effect=capture):
        scene.interpret(words)
    return requests[0]


def entries(prompt):
    assert "RECENT SUBMISSIONS" in prompt, "ordinary interpreter has no previous-submission context"
    header, data = prompt.split("RECENT SUBMISSIONS", 1)[1].split("\n", 1)
    assert "current" in header.lower() and "authoriz" in header.lower()
    return json.loads(data.splitlines()[0])


def remember(scene, words, narration="", speech="", reason="", hidden="", receipt=""):
    with actor.bind(scene.actor), scene.input(words, "line"), scene.operation("action:look", words):
        if reason:
            ledger.add("refused", of=scene.acting, why=reason, say=reason)
        if hidden:
            ledger.add("found", of=scene.acting, visible_to=["npc:smith"], say=hidden)
        if narration:
            console.narrate(narration)
        if speech:
            console.npc_says("The ferrier", speech, "taps her oar")
        if receipt:
            console.ledger(receipt)


def exercise(game):
    scene = game.scene
    scene.enter("tilted_plough")
    who = scene.acting
    first = "I tie my cloak at the neck."
    sound = "I press my ear to the gate."
    refused = "I try to lift the iron latch."
    offer = "I ask the ferrier what a crossing costs."
    page = "A thistle-shaped rivet catches the light."
    quote = "One brass ring buys you passage at dawn."
    reason = "The latch stays bolted."
    remember(scene, first)
    remember(scene, sound, narration=page)
    remember(scene, refused, reason=reason, hidden="NPC ONLY WHISPER")
    receipt = "The toll collector returned your brass ring."
    remember(scene, offer, speech=quote, receipt=receipt)
    with actor.bind(scene.actor), scene.input("#journal", "command"), scene.operation("command:journal", "#journal"):
        console.narrate("PRIVATE PANE")
    current = "I examine that rivet and ask what she meant by that offer."
    prompt = read(scene, current)
    history = entries(prompt)
    assert [row["submitted"] for row in history] == [sound, refused, offer]
    assert page in str(history[0]["shown"]) and reason in str(history[1]["outcomes"])
    assert quote in str(history[2]["shown"]) and "ferrier" in str(history[2]["shown"]).lower()
    assert history[2]["shown"] == [{"kind": "narration", "text": "The ferrier taps her oar"},
                                   {"kind": "speech", "text": f"The ferrier: {quote}"}, {"kind": "ledger", "text": receipt}]
    assert all(word not in prompt for word in [first, "PRIVATE PANE", "NPC ONLY WHISPER"])
    assert current not in str(history) and prompt.count(current) == 1
    print("PASS current words, earlier attempt, refusal, narration-only landmark and spoken terms stay distinct", file=sys.__stdout__)

    other = scene.player_of(who).model_copy(deep=True)
    other.character.id = "seren"
    game.store.save_player(other, "seren")
    with game.store.character_rows("seren"), patch.dict(operation.RETENTION, operations=2):
        scene.player = game.store.load_player()
        assert not entries(read(scene, "I look around."))
        for n in range(5):
            remember(scene, f"I inspect my braid {n}.", speech="SEREN'S PRIVATE OFFER")
        assert not any(op["actor"] == who for op in game.store.load_operations()["ops"])
    scene = game.reopen(opening=False)
    scene.enter("tilted_plough")
    assert entries(read(scene, current)) == history
    assert "SEREN'S PRIVATE OFFER" not in read(scene, current)
    print("PASS another character and reopening preserve the original three submissions", file=sys.__stdout__)

    with actor.bind(scene.actor), scene.input("I open the hatch.", "line"), scene.operation("action:look", "I open the hatch."):
        console.narrate("REJECTED PAGE")
        raise LLMError("forced rollback")
    assert entries(read(scene, current)) == history
    scene.crash_after_commit = "action:look"
    try:
        remember(scene, "I look over the rail.", narration="A tin vane hangs from the rail.")
    except Interrupt:
        pass
    else:
        raise AssertionError("test did not interrupt before publication")
    prompt = read(scene, current)
    assert "REJECTED PAGE" not in prompt and "A tin vane" not in prompt
    scene = game.reopen(opening=False)
    scene.enter("tilted_plough")
    assert scene.recover_unshown()
    assert str(entries(read(scene, current))).count("A tin vane") == 1
    print("PASS only published words enter context, including recovery exactly once", file=sys.__stdout__)

    place = scene.player_of(who).location
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    source = features.register(scene, place, "the flint step", "ledge", "A chipped step.", "known", "authored",
                               extra={"holds": "clue", "clue": "Salt fills the chip.", "interview_contact": keeper.id})
    record = features.register(scene, place, "the toll book", "ledge", "A bound book.", "known", "authored",
                               extra={"holds": "none", "confidence_source": source.ref,
                                      "private_account": "UNREAD PRIVATE CONTENT", "account_by": keeper.id})
    source.data["confidence"] = dict(record_ref=record.ref, motive="HIDDEN MOTIVE", requires="PRIVATE REQUIREMENT", risk="SECRET RISK")
    grant = dict(contact=keeper.id, record_ref=record.ref, minute=scene.minutes)
    source.data["observations"] = {who: dict(text="Salt fills the chip.", minute=scene.minutes, record_access=grant)}
    game.store.save_entity(source)
    scene.player_of(who).spot = source.ref
    prompt = read(scene, current)
    assert "CURRENT SPOT: the flint step" in prompt
    assert "PERSONAL PERMISSION HERE" in prompt and record.name in prompt.split("PERSONAL PERMISSION HERE", 1)[1].splitlines()[0]
    assert not any(s in prompt for s in ("UNREAD PRIVATE CONTENT", "HIDDEN MOTIVE", "PRIVATE REQUIREMENT", "SECRET RISK"))
    grant["minute"] = scene.minutes + 1
    game.store.save_entity(source)
    assert "PERSONAL PERMISSION HERE (to inspect in place): none recorded" in read(scene, current)
    print("PASS current standing and valid local permission exclude past or private knowledge", file=sys.__stdout__)

    long = "buy the boat " * 120
    for _ in range(2):
        remember(scene, long, narration="Under the plank " * 100, speech="Bring a hammer " * 100)
    history = entries(read(scene, current))
    assert len(history) == 3 and history[-2]["submitted"] == history[-1]["submitted"]
    rules = candidates.I["recent_inputs"]
    assert len(history[-1]["submitted"]) <= rules["input_chars"]
    assert all(len(entry["text"]) <= rules["excerpt_chars"] for entry in history[-1]["shown"])
    print("PASS long and repeated submissions have distinct bounded entries", file=sys.__stdout__)

    raw = "Both of them?"
    with actor.bind(scene.actor), scene.input(raw, "line"):
        scene.last_text = raw
        with scene.operation("clarify", "Reconstructed earlier input " + raw):
            console.narrate("Do you mean both crossings?")
        reread = entries(read(scene, current))
        assert reread == history
    question = entries(read(scene, current))[-1]
    assert question["submitted"] == raw and "both crossings" in str(question["shown"])
    print("PASS a clarification keeps the actual submission and current operations stay out of a reread", file=sys.__stdout__)

    def obtain(intent, words):
        ledger.add("gained", of=who, facts={"what": "a red spindle"}, say="The spindle is yours.")
        scene.narrate("The spindle comes loose.", words)

    def failed_draft(*args, **kwargs):
        console.narrate("REJECTED SPINDLE DRAFT")
        raise LLMError("controlled narration failure")

    rendered = []
    console.put("narrate", rendered.append)
    with patch.object(scene, "on_look", side_effect=obtain), patch.object(scene, "_narrate_now", side_effect=failed_draft):
        scene.play("I examine the carving above the door.")
    followup = read(scene, "What color was it?")
    fallback = [line for line in rendered if "red spindle" in line]
    assert fallback and {"kind": "narration", "text": fallback[-1]} in entries(followup)[-1]["shown"]
    assert "REJECTED SPINDLE DRAFT" not in followup
    print("PASS the real turn publishes its stand-in as the previously shown passage", file=sys.__stdout__)

    unfolding = "The awning unfurls above the baskets."
    folding = "Rain folds the awning back."
    from llm.contracts import ActionIntent
    steps = [ActionIntent(kind="look", item=item, summary="inspect the " + item) for item in ("hook", "cloth")]

    def examine(intent, text):
        if intent.item == "hook":
            scene.narrate("The awning opens.", text)
        else:
            console.narrate(folding)

    with patch.object(scene, "understood", return_value=steps), patch.object(scene, "on_look", side_effect=examine), \
            patch.object(scene, "_narrate_now", side_effect=lambda *_: console.narrate(unfolding)):
        scene.turn("I inspect the hook, then inspect the cloth.")
    assert [p["text"] for p in entries(read(scene, current))[-1]["shown"] if p["kind"] == "narration"] == [unfolding, folding]
    print("PASS delayed output follows its passage in the order displayed, across operations", file=sys.__stdout__)

    rec = game.store.load_operations()
    rec.pop("recent_inputs")
    rec["ops"].insert(0, {"id": "legacy-line", "actor": "", "kind": "line", "text": "UNATTRIBUTED WORDS", "steps": 0, "rows": []})
    game.store._put("operations", json.dumps(rec))
    legacy = entries(read(scene, current))
    assert legacy[-1]["submitted"] == "I inspect the hook, then inspect the cloth." and legacy[-2]["outcomes"]
    assert not any(row["shown"] for row in legacy) and "UNATTRIBUTED WORDS" not in str(legacy)
    print("PASS older attributed operations can restore requests and outcomes without inventing displayed words", file=sys.__stdout__)

    scene.crash_after_commit = "action:look"
    try:
        remember(scene, "I check the rim.", narration="A brass staple bridges the split.")
    except Interrupt:
        pass
    pending = game.store.unshown()
    assert pending, "the old save must have a committed page waiting"
    for receipt in pending.values():
        receipt.pop("reader_input", None)
        receipt.pop("gated", None)
    rec = game.store.load_operations()
    rec.pop("recent_inputs")
    game.store._put("operations", json.dumps(rec))
    game.store._put("presentation", json.dumps(pending))
    scene = game.reopen(opening=False)
    assert "brass staple" not in str(entries(read(scene, current)))
    assert scene.recover_unshown()
    assert str(entries(read(scene, current))).count("brass staple") == 1
    print("PASS an older save contributes its formerly pending page when this character actually sees it", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("interpreter_context_c160", seed=7, minutes=640, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
    separate = simlib.campaign("interpreter_context_other_c160", seed=7, minutes=640, location="tilted_plough")
    try:
        assert not entries(read(separate.scene, "I look around."))
    finally:
        separate.close()
print("ALL PASS")
