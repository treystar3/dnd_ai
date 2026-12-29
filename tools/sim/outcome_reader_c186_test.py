"""The experimental reader must keep the actor's source, scene handles and unanswered conditions intact."""
import sys
import json
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import outcome_reader as trial


frame = {"actor": "alder_private_id", "place": {"name": "The arcade", "id": "arcade"},
         "balance_copper": 75, "people": [{"id": "merchant_secret_name", "name": "the potter", "role": "potter"}],
         "exits": [{"id": "east_gate", "name": "The east gate", "type": "gate"}], "features": [],
         "counters": [{"seller": "merchant_secret_name", "stock": [
             {"id": "beaker", "kind": "ware", "name": "a clay cup", "unit_copper": 4, "available": 7}]}],
         "offers": [], "question": None}
menu, refs = trial.menu(frame)
assert refs["g0"]["seller"] == "merchant_secret_name"
assert "merchant_secret_name" not in str(menu) and "alder_private_id" not in str(menu)
assert "clay cup" in str(menu) and "The east gate" in str(menu)


def choice(words, effect, target, **values):
    return dict(words=words, effect=effect, timing="now", who="self", target=target, listener="", amount=0,
                condition="", price_words="") | values


ask = "Tell me the price of two cups."
go = "If the gate is open, I'll walk to it."
line = ask + " " + go
read = [choice(ask, "price", "g0", amount=2, listener="p0"), choice(go, "walk", "r0", timing="conditional",
        condition="If the gate is open")]
def run(source, deeds):
    with patch.object(trial, "generate", return_value=trial.OutcomeReading(deeds=deeds)):
        return trial.read(source, frame)[0]


assert [d.effect for d in run(line, read).deeds] == ["price", "walk"]
with patch.object(trial, "generate", return_value=trial.OutcomeReading(deeds=read)) as send:
    trial.read(line, frame, disclose_schema=True)
    body = json.loads(send.call_args.args[2])
    assert body["response_schema"] == send.call_args.args[3].model_json_schema()
    assert "merchant_secret_name" not in json.dumps(body["response_schema"])
for source, deeds in (
        (line, read[:1]), (line, read[::-1]), (ask, [read[0], read[0]]),
        (ask, [dict(read[0], target="r0")]), (ask, [dict(read[0], target="missing")]),
        (ask, [dict(read[0], listener="g0")]), (line, [read[0], dict(read[1], condition="once the watch agrees")]),
        (ask, [dict(read[0], price_words="eight copper")])):
    try:
        run(source, deeds)
    except ValueError:
        continue
    raise AssertionError((source, deeds))
# (f963) the answer's own format: its fields in order, their words and their limits
shape = trial.OutcomeReading.model_json_schema()
fields = shape["$defs"]["OutcomeDeed"]["properties"]
assert {k: v.get("enum", v["type"]) for k, v in fields.items()} == {
    "words": "string", "effect": ["acquire", "price", "bid", "service", "walk", "directions", "address", "operate", "inspect", "wait", "other"],
    "timing": ["now", "conditional", "later", "reported", "declined", "unclear"], "who": ["self", "listener", "other", "unknown"],
    "target": "string", "listener": "string", "amount": "integer", "condition": "string", "price_words": "string"}, fields
assert list(fields) == shape["$defs"]["OutcomeDeed"]["required"] and fields["amount"]["minimum"] == 0
deeds = shape["properties"]["deeds"]
assert (deeds["minItems"], deeds["maxItems"], trial.MAX_OUTPUT_TOKENS) == (1, 15, 1800), deeds
print("PASS public scene handles, exact occurrence coverage and source-owned constraints")
