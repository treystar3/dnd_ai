"""A single selection distinguishes what the customer wants from a live seller, across different lots."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import choice_reader


def frame(item, label, copper):
    return {"actor": "buyer_internal", "place": {"id": "store_internal", "name": "the bazaar"}, "balance_copper": 100,
            "people": [{"id": "seller_internal", "name": "the weaver", "role": "weaver"}],
            "counters": [{"seller": "seller_internal", "stock": [{"id": item, "name": label, "kind": "ware",
                          "purpose": "material", "unit_copper": copper, "available": 8}]}],
            "conversation": {"speaker": "seller_internal", "lines": [["speaker", "I also fix broken baskets."]]}}


def run(words, scene, choice):
    def answer(task, system, prompt, schema, **kwargs):
        request = json.loads(prompt)
        assert words == request["player"] and request["conversation"]["lines"] == scene["conversation"]["lines"]
        assert all(hidden not in prompt for hidden in ("buyer_internal", "store_internal", "seller_internal"))
        assert list(schema.model_json_schema()["properties"]) == ["choice"]
        selection = [key for key, option in request["options"].items() if option["meaning"] == choice]
        assert len(selection) == 1, request
        return schema(choice=selection[0])
    with patch.object(choice_reader, "generate", side_effect=answer):
        return choice_reader.read(words, scene)


for item, label, copper in [("ribbon", "silk ribbon", 7), ("chalk", "white chalk stick", 4)]:
    scene = frame(item, label, copper)
    source = f"I buy two {label}s."
    result, refs = run(source, scene, "purchase")
    deed, = result.deeds
    assert (deed.effect, deed.timing, deed.who, deed.amount, deed.words) == ("acquire", "now", "self", 2, source)
    assert refs[deed.target]["id"] == item and refs[deed.listener]["id"] == "seller_internal"
    words = f"I'll take two {label}s if the total is at most ten copper."
    result, _ = run(words, scene, "maximum_total")
    deed, = result.deeds
    assert (deed.timing, deed.price_words, deed.amount) == ("conditional", "ten copper", 2)
    assert deed.condition in words and "at most ten copper" in deed.condition
    mixed_currency = words.replace("ten copper", "one silver and three copper")
    amount, _ = run(mixed_currency, scene, "maximum_total")
    assert "at most one silver and three copper" in amount.deeds[0].condition
    query, _ = run(f"Does one {label} cost seven copper?", scene, "price_question")
    assert query.deeds[0].effect == "price" and query.deeds[0].amount == 1
    service, _ = run(f"Can you mend my old {label}?", scene, "service")
    assert service.deeds[0].effect == "service" and refs[service.deeds[0].target]["kind"] == "person"
    for text, choice, who, timing in [(f"My friend buys a {label}.", "other_actor", "other", "now"),
                                      (f"I bought a {label} yesterday.", "reported", "self", "reported"),
                                      (f"I won't buy a {label}.", "decline", "self", "declined")]:
        result, _ = run(text, scene, choice)
        assert (result.deeds[0].who, result.deeds[0].timing) == (who, timing)
    try:
        run(f"I buy a {label}, then go to the inn.", scene, "mixed")
    except ValueError:
        pass
    else:
        raise AssertionError("an additional deed must be preserved by ordinary play")

scene = frame("ribbon", "silk ribbon", 7)
with patch.object(choice_reader, "generate", side_effect=AssertionError("invented a referenced listing")):
    try:
        choice_reader.read("I will take it.", scene)
    except ValueError:
        pass
    else:
        raise AssertionError("private dialogue alone cannot establish a purchase target")
print("PASS one choice, separately bound purpose, seller, lot, quantity, source, terms and outside scope")
