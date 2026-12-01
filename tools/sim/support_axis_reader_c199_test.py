"""A source-indexed support reading and its separate authority check use only the actor's public facts (c199)."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import support_axis
from llm.errors import LLMError

scene = {"name": "slate shelf", "aliases": ["shelf"], "materials": [{"name": "rope", "good": "rope", "uid": "PRIVATE"}],
         "capacity": "PRIVATE", "history": ["PRIVATE"]}
source = "I bind the shelf with my rope, but keep the cover intact.  "
parts = support_axis.spans(source)
units = support_axis.units(source)
assert len(units) == 2 and "".join(words for _, words in units) == source
assert "".join(word for _, word in parts) == source and [i for i, _ in parts] == list(range(len(parts)))
quoted = "  ‘I’d wait,’ she says.\nUnless you agree? "
assert "".join(word for _, word in support_axis.spans(quoted)) == quoted
axes = {"mechanism": "tension_binding", "actor": "self", "commitment": "act_now", "means": "rope",
        "required_load": "unspecified", "intended_consequence": "support the shelf", "authority": [0], "method": [1, 3, 6], "guard": []}
projection = {"actor": "your character", "site": "slate shelf", "material": "rope", "quantity": 1,
              "minutes": 10, "effects": ["The binding can support a pedestrian."],
              "risk": "The knot may fail to hold.", "first_read": "PRIVATE", "receipt": "PRIVATE"}
approval = {"verdict": "authorize", "actor": "self", "rival": "ruled_out", "expense": "licensed",
            "coverage": ["chosen", "compatible"]}


def run(fn, args, answer):
    requests = []

    def generate(task, system, user, schema, **kwargs):
        payload = json.loads(user)
        requests.append(payload)
        assert task == "interpret_action" and kwargs["temperature"] == 0 and kwargs["retries"] == 0
        assert kwargs["outside"] and kwargs["max_tokens"] == 512 and "PRIVATE" not in user
        assert payload["source"] == args[0]
        if fn is support_axis.read:
            assert set(payload) == {"scene", "source", "spans"} and payload["spans"] == support_axis.spans(args[0])
            assert payload["scene"] == {"visible_subject": "slate shelf", "also_called": ["shelf"], "materials_in_your_pack": ["rope"]}
        else:
            assert set(payload) == {"source", "units", "projection"} and payload["units"] == support_axis.units(args[0])
            assert set(payload["projection"]) == set(args[2]) - {"first_read", "receipt"}
            native = schema.model_json_schema()["properties"]["coverage"]
            assert native["minItems"] == native["maxItems"] == len(payload["units"])
        return schema.model_validate(answer, context=kwargs["validation_context"])
    with patch.object(support_axis, "generate", side_effect=generate):
        value = fn(*args)
    assert len(requests) == 1
    return value


read = lambda answer: run(support_axis.read, (source, scene), answer)
authorize = lambda answer: run(support_axis.authorize, (source, scene, projection), answer)
assert read(axes).consequence == axes["intended_consequence"]
assert read({k: v for k, v in axes.items() if k != "required_load"}) is None
for line, goal in (("I secure the shelf to carry someone on foot.", "light"),
                   ("I secure the shelf to bear heavy freight.", "laden"),
                   ("I secure the shelf to strengthen it.", "unspecified")):
    result = run(support_axis.read, (line, scene), dict(axes, required_load=goal))
    assert result.required_load == goal and result.mechanism == "tension_binding"
assert read(dict(axes, required_load="rope")) is None
for unsafe in (dict(axes, authority=[]), dict(axes, method=[True]), dict(axes, method=[len(parts) - 1]),
               dict(axes, guard=[2, 2]), dict(axes, authority=[-1]), dict(axes, extra=1)):
    assert read(unsafe) is None
assert authorize(approval) is True
one = "I lash my rope around the shelf to make it bear weight."
assert len(support_axis.units(one)) == 1
single = dict(approval, coverage=["chosen"])
assert run(support_axis.authorize, (one, scene, projection), single) is True
for invalid in (dict(single, coverage=["chosen", "compatible"]), dict(single, actor="other"),
                dict(single, expense="unlicensed"), dict(single, expense="no_spend")):
    assert run(support_axis.authorize, (one, scene, projection), invalid) is not True
free = dict(projection, material="", quantity=0, minutes=0)
assert run(support_axis.authorize, (one, scene, free), dict(single, expense="no_spend")) is True
assert run(support_axis.authorize, (one, scene, free), single) is not True
for verdict, expected in (("withhold", False), ("unsupported", False), ("unclear", None)):
    assert authorize(dict(approval, verdict=verdict)) is expected
for unsafe in (dict(approval, coverage=["chosen"]), dict(approval, coverage=["compatible", "compatible"]),
               dict(approval, coverage=["chosen", "other_deed"]), dict(approval, coverage=["chosen", "unmet"]),
               dict(approval, coverage=["chosen", "disputed"]), dict(approval, rival="plausible")):
    assert authorize(unsafe) is not True
with patch.object(support_axis, "generate", side_effect=LLMError("outside budget")) as failed:
    assert support_axis.read(source, scene) is None and failed.call_count == 1
    assert support_axis.authorize(source, scene, projection) is None and failed.call_count == 2
    for bad in (dict(projection, quantity=True), dict(projection, risk={"secret": "PRIVATE"}),
                dict(projection, material="invisible"), dict(projection, site="elsewhere")):
        assert support_axis.authorize(source, scene, bad) is None
    assert support_axis.read(source, dict(scene, aliases=[{"secret": "PRIVATE"}])) is None
    assert failed.call_count == 2
print("support axes and independent authority: exact spans, privacy, coverage, rivals, budget and refusals passed")
