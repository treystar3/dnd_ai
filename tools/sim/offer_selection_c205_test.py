"""The reader selects complete prepared consequences in the scope of this call (c205)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm import offer_selection as selector


def card(label, action="inscribe", facets=()):
    return SimpleNamespace(label=label, action=action, facets=facets, private="never_visible")


cards = [card("Use charcoal on the slate to leave a dot."), card("Use clay to leave a dot on the slate.")]
words = "Press clay onto the slate. The charcoal is for later."
seen = []
def second(task, system, user, schema, **kwargs):
    request = json.loads(user)
    assert request["declaration"] == words and "never_visible" not in user
    assert set(schema.model_fields) == {"choice"}
    seen.append(request)
    return schema(choice=next(key for key, value in request["offers"].items() if "clay" in value))

with patch.object(selector.gateway, "generate", side_effect=second):
    for order in (cards, cards[::-1]):
        selected = selector.choose(words, {"location": "pottery"}, order)
        assert selected.outcome == "matched" and selected.card is cards[1]
assert len(seen) == 2
try:
    selector.contract(2)(choice="some_other_offer")
except ValidationError:
    pass
else:
    raise AssertionError("an arbitrary rule reference was accepted")

for expected in ("ordinary", "unsupported"):
    with patch.object(selector.gateway, "generate", side_effect=lambda t,s,u,shape,**k: shape(choice=expected)):
        assert selector.choose(words, {}, cards).outcome == expected
def uncertain(t,s,u,shape,**k):
    return shape(choices=["1","2"]) if shape.__name__ == "PreparedOfferAlternatives" else shape(choice="clarify")
with patch.object(selector.gateway, "generate", side_effect=uncertain):
    honest = selector.choose(words, {}, cards + [card("Look inside the kiln.")])
    assert honest.outcome == "clarify" and honest.alternatives == tuple(cards)
def no_two(t,s,u,shape,**k):
    return shape(choices=[]) if shape.__name__ == "PreparedOfferAlternatives" else shape(choice="clarify")
with patch.object(selector.gateway, "generate", side_effect=no_two):
    assert selector.choose(words, {}, cards).outcome == "unspecified"
with patch.object(selector.gateway, "generate", side_effect=second):
    same_label = selector.choose(words, {}, [cards[1], card(cards[1].label)])
    assert same_label.outcome == "clarify" and same_label.card is None
large = [card(f"Inspect rack {i}.", facets=("Inspect",)) for i in range(22)]
large.extend(card(f"Mark board {i}.", facets=("Mark",)) for i in range(22))
def narrow(task, system, user, schema, **kwargs):
    request = json.loads(user)
    desired = "Mark" if request["groups"] else "Mark board 21."
    return schema(choice=next(key for key, label in request["offers"].items() if label == desired))
with patch.object(selector.gateway, "generate", side_effect=narrow) as calls:
    assert selector.choose("mark the last board", {}, large).card is large[-1]
    assert calls.call_count == 2
print("PASS bounded offer references, order changes, abstention and indistinguishable terms")
