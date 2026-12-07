"""Consequence previews bind their referents before sampling and retain every source occurrence."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import preview_reader as reader


frame = {"place": {"name": "market"}, "balance_copper": 62,
         "people": [{"id": "seller-hidden", "name": "the cordwainer", "role": "craftsperson"}],
         "exits": [{"id": "wharf", "name": "the wharf", "type": "dock"}],
         "counters": [{"seller": "seller-hidden", "stock": [
             {"kind": "ware", "id": "boots", "name": "boots", "unit_copper": 9, "available": 3}]}]}
line = "How much for two pairs? Then I go to the wharf."
def pick(option, through, **kw):
    return {"pick": option, "through": through, "mode": "now", "who": "self", "n": 0, "to": "", "guard": 0, "terms": 0} | kw


def run(text, picks):
    with patch.object(reader, "generate", return_value=reader.PreviewReading(picks=picks)):
        return reader.read(text, frame)


chosen, refs = run(line, [pick("price_g0", 1, n=2), pick("walk_r0", 2)])
assert [d.words for d in chosen.deeds] == ["How much for two pairs?", "Then I go to the wharf."]
assert [d.effect for d in chosen.deeds] == ["price", "walk"] and refs[chosen.deeds[0].target]["seller"] == "seller-hidden"
condition = "If the tide recedes, I'll walk to the wharf."
chosen, _ = run(condition, [pick("walk_r0", 2, mode="conditional", guard=1)])
assert chosen.deeds[0].condition == "If the tide recedes," and chosen.deeds[0].words == condition
for subject, who in (("I", "self"), ("My sister", "other")):
    past, _ = run(f"{subject} waited at the wharf yesterday.", [pick("wait", 1, mode="reported", who=who)])
    assert (past.deeds[0].timing, past.deeds[0].who) == ("reported", who)
for picks in ([pick("price_g0", 1)], [pick("walk_g0", 2)], [pick("price_g0", 1), pick("walk_r0", 1)],
              [pick("price_g0", 1), pick("walk_r0", 2, guard=1)], [pick("price_g0", 2, to="g0")]):
    try:
        run(line, picks)
    except ValueError:
        continue
    raise AssertionError(picks)
print("PASS complete source groups, enrolled consequences, actor-local targets and owned terms")

from llm import outcome_reader
from copy import deepcopy
counter = deepcopy(frame)
counter["pack"] = [{"id": "my_own_boots", "name": "patched boots", "count": 1}]
counter["counters"][0]["stock"].append({"id": "bunk", "kind": "ware", "purpose": "room",
                                        "name": "a bunk", "unit_copper": 20, "available": None})
view, refs = outcome_reader.menu(counter)
options, _ = reader.previews(refs, view["options"])
assert "acquire_g1" not in options and "service_g1" in options, options
assert "service_o0" in options and "acquire_o0" not in options
assert refs["o0"]["kind"] == "possession" and refs["o0"]["id"] == "my_own_boots"
print("PASS lodging, services on owned goods and buying another item have different consequences")
