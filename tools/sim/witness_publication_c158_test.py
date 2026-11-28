"""(c158) Read the meaning of the proposed public page before a witness's words enter memory."""
import json
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
from llm.errors import LLMError
from scenes.witness_publication import WitnessPage, WitnessPageReading


rulings = [{"outcome": "open", "record": "the port book", "contact": "n1", "record_ref": "secret_id"}]
review = WitnessPage(rulings, lambda gift, intent: gift, lambda reply: reply.gesture)
asked = []
def read(task, system, prompt, schema, **kwargs):
    asked.append(json.loads(prompt))
    p = asked[-1]
    assert task == "canon_check" and schema is WitnessPageReading and "secret_id" not in prompt
    grants = "look in the port book" in p["speech"]
    phantom = "puts a key in your palm" in (p["gesture"] + p["after"])
    return schema(consistent=grants and (not phantom or p["new_item"] == "brass key"))


def line(gesture=""):
    return SimpleNamespace(speech="You can look in the port book.", gesture=gesture, intent="share", gives=None)


with patch("scenes.witness_publication.generate", read):
    approved = line()
    drafts = [line("puts a key in your palm"), approved]
    reasons = []
    def draft(reason):
        reasons.append(reason)
        return drafts.pop(0)
    assert review.choose(draft) is approved and len(reasons) == 2 and reasons[1]
    assert review.accepts(approved.speech, gesture="might give you a key tomorrow")
    assert review.accepts(approved.speech, gesture="puts a key in your palm", new_item="brass key")
    assert not review.accepts(approved.speech, after="puts a key in your palm")
    assert not review.accepts("Who else saw it?")
    try:
        review.choose(lambda _: line("puts a key in your palm"))
        raise AssertionError("a rejected draft escaped")
    except LLMError:
        pass
    try:
        with patch("scenes.witness_publication.generate", side_effect=LLMError("offline")):
            review.choose(lambda _: approved)
        raise AssertionError("an unavailable reader certified a draft")
    except LLMError:
        pass
print("PASS witness publication compares the words and gesture with the actual ruling and delivery")
