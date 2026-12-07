"""The same shopper policy faces different private prices; submitted words never move money here."""
import copy
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from llm import contrast_reader as reader


base = dict(actor="secret-buyer", place={"id":"l1", "name":"the weaving house"}, balance_copper=1379,
            people=[dict(id="secret-seller", name="the weaver", role="textile worker")],
            counters=[dict(seller="secret-seller", stock=[dict(kind="ware", id="spool", name="a spool of twine",
                          unit_copper=7, available=91, purpose="item")])], exits=[dict(id="secret-lane", name="the cobbled lane")],
            conversation={"speaker":"secret-seller","lines":[["speaker","I ask 5379 copper."]]},
            offers=[dict(seller="secret-seller", kind="ware", item="spool", count=2, total_copper=6873)])


def row(through, yes, *, no=None, test="always", guard=0, money=0, units=0, payer="none", actor="self_now"):
    return dict(through=through, when_true=yes, when_false=no or yes, test=test, guard=guard,
                money=money, units=units, payer=payer, actor=actor)


def sample(text, rows, *, unit=7, withheld=False):
    f = copy.deepcopy(base)
    f["counters"][0]["stock"][0]["unit_copper"] = unit
    original = copy.deepcopy(f)
    prompts = []
    def supply(task, system, request, contract, **kwargs):
        assert task == "interpret_action"
        prompts.append(request)
        assert all(x not in request for x in ("secret-", "unit_copper", "1379", "5379", "6873", "available"))
        return contract.model_validate({"rows":rows})
    with patch.object(reader, "generate", side_effect=supply):
        try:
            read, _ = reader.read(text, f)
        except reader.ContrastUnavailable as reason:
            assert withheld and reason.decision_table, str(reason)
            table, deeds = reason.decision_table, []
        else:
            assert not withheld, read
            table, deeds = read._decision_table, read.deeds
    assert f == original and len(prompts) == 1
    return deeds, table, json.loads(prompts[0])


threshold = "I buy two spools of twine if the total is at most fourteen copper."
policy = row(2, "acquire_g0", no="hold", test="total_at_most", guard=2, money=1, units=2, payer="self")
good, true_table, public = sample(threshold, [policy])
assert good[0].timing == "conditional" and good[0].amount == 2 and good[0].price_words == "fourteen copper"
assert good[0].words == threshold and good[0].condition == "if the total is at most fourteen copper."
for cost, result in [(6, True), (8, False)]:
    _, table, same_public = sample(threshold, [policy], unit=cost, withheld=not result)
    assert public == same_public
    assert table[0]["selected"] == ("acquire_g0" if result else "hold")
    assert table[0]["inactive"] == ("hold" if result else "acquire_g0")
assert true_table[0]["total_copper"] == 14
sample(threshold, [dict(policy, units=3)], withheld=True)
sample(threshold, [dict(policy, money=2)], withheld=True)
sample(threshold.replace("at most", "more than"), [policy], withheld=True)
sample(threshold, [dict(policy, when_true="hold", when_false="acquire_g0")], unit=8, withheld=True)
sample("I buy two spools of twine for fourteen copper if the total is at most fourteen copper.",
       [policy], withheld=True)
exact = threshold.replace("at most", "exactly")
sample(exact, [dict(policy, test="total_exactly")], unit=7)
sample(exact, [dict(policy, test="total_exactly")], unit=6, withheld=True)
sample("I buy two spools of twine if my cousin comes home.", [dict(policy, test="external", money=0)], withheld=True)
sample("My cousin buys two spools of twine.", [row(1, "acquire_g0", actor="other_now", payer="other", units=2)], withheld=True)
sample("My cousin buys two spools of twine.", [row(1, "acquire_g0", payer="self", units=2)], withheld=True)
sample("Do not buy two spools of twine.", [row(1, "acquire_g0", payer="self", units=2)], withheld=True)
sample("What do two spools of twine cost?", [row(1, "acquire_g0", payer="self", units=2)], withheld=True)
sample("I buy two spools of twine with my sister's money.", [row(1, "acquire_g0", payer="self", units=2)], withheld=True)
bid, _, _ = sample("I offer eleven copper for two spools of twine.", [row(1, "bid_g0", units=2, money=1, payer="self")])
assert bid[0].effect == "bid" and bid[0].price_words == "eleven copper"
service, _, _ = sample("Could you mend the spool winder?", [row(1, "service_p0")])
assert service[0].effect == "service" and service[0].target == "p0"
mixed = "What do two spools of twine cost? Then I walk to the cobbled lane."
deeds, _, _ = sample(mixed, [row(1, "price_g0", units=2), row(2, "walk_r0")])
assert [d.effect for d in deeds] == ["price", "walk"]
sample(mixed, [row(1, "price_g0", units=2)], withheld=True)
plain = "I walk to the cobbled lane."
deeds, _, _ = sample(plain, [dict(row(1, "walk_r0"), when_false="hold")])
assert deeds[0].effect == "walk"
sample(plain, [dict(row(1, "walk_r0"), when_false="acquire_g0")], withheld=True)
print("PASS paired hidden prices, source-bound quantities and arithmetic, payer, service, bid, independent question and walk")
