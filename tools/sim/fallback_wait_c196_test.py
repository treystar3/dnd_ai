"""A fallback's bare wait cannot drop the condition attached to time by the primary reader."""
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from llm import outcome_reader
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


def play(name, words, timing, condition, expected):
    with closing(simlib.campaign("guarded_clock_" + name, location="trading_square", minutes=120, seed=88)) as game:
        scene = game.scene
        scene.enter("trading_square")
        request = AcceptedInput(words, "clock", words)
        actor = scene.acting
        reading = outcome_reader.OutcomeReading(deeds=[dict(words=words, effect="wait", who="self", timing=timing,
                    condition=condition, target="", listener="", price_words="", amount=9)])
        traces = []
        with patch.object(outcome_reader, "generate", return_value=reading), \
             patch.object(stub, "plan", [dict(kind="wait", wait_minutes=9)]), \
             outcome_adapter.installed(scene, words, traces, "outcomes"):
            assert game.store.input_outcomes.reserve(actor, request.request_id, words) == "accepted"
            scene.play(request)
        receipt = game.store.input_outcomes.get(actor, request.request_id)
        scene = game.reopen(opening=False)
        assert scene.minutes == expected, (name, scene.minutes, traces)
        assert receipt and receipt == game.store.input_outcomes.get(actor, request.request_id)
        assert game.store.input_outcomes.reserve(actor, request.request_id, words) == "duplicate"
        scene.play(request)
        assert scene.minutes == expected
        if expected == 120:
            assert game.store.load_question(actor) and traces[0]["withheld_condition"] == condition
            assert not any(op["kind"] == "action:wait" and op["stood"] for op in receipt["operations"])
        else:
            assert "withheld_condition" not in traces[0]


stub = simlib.Stub("warrior", 88)
simlib.install(stub)
simlib.quiet_console()
play("gate", "I'll wait nine minutes if the mason gives me the key.", "conditional", "if the mason gives me the key", 120)
play("start", "When the watch changes, I wait nine minutes.", "conditional", "When the watch changes", 120)
play("now", "I wait nine minutes.", "now", "", 129)
play("invented", "I wait nine minutes.", "conditional", "when the mill opens", 129)
play("duration", "I wait nine minutes.", "conditional", "nine minutes", 129)
play("purpose", "I wait nine minutes for the wind to drop.", "conditional", "for the wind to drop", 129)
play("independent", "I wait nine minutes now. If the mason comes, I'll wait another nine minutes.",
     "conditional", "If the mason comes", 129)
play("event", "I wait nine minutes after the pot boils.", "conditional", "the pot boils", 120)
assert outcome_adapter.guarded_wait_duration("When the cart comes, I wait nine minutes.", "the cart", 120) is None
print("PASS bound wait conditions survive a fallback and an input retry")

