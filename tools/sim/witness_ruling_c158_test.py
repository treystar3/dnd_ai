"""(c158) A witness can act on an attributable account without disclosing the contents of their record."""
import json
import sys
from copy import deepcopy
from types import SimpleNamespace as NS
from unittest.mock import patch

sys.path.insert(0, ".")
import config
from engine import features
from llm.contracts import ActionPlan
from llm.errors import LLMError
from scenes import investigation, witness_confidence


class Store:
    def __init__(self, *entities):
        self.entities = {e.ref: deepcopy(e) for e in entities}

    def interview_features(self, contacts):
        return [deepcopy(e) for e in self.entities.values() if e.data.get("interview_contact") in contacts]

    def load_entity(self, ref):
        return deepcopy(self.entities.get(ref))

    def save_entity(self, entity):
        self.entities[entity.ref] = deepcopy(entity)


def person(who, trust):
    return NS(id=who, name=who.title(), label=lambda _: f"the {who}", gone=False,
              regard={"visitor": NS(trust=trust), "friend": NS(trust=90)})


def fixture():
    config.INVESTIGATION_EVIDENCE = True
    hearer = person("bellkeeper", 51)
    source = NS(ref="feature:yard:hoist", kind="feature", state="known", name="a pulley", data={
        "interview_contact": hearer.id,
        "confidence": {"record_ref": "feature:loft:roll", "motive": "Keep the bell crew safe.",
                       "requires": "A specific firsthand sign that the hoist may be failing.",
                       "risk": "An accusation against a crew member without evidence could cost them their post."},
        "observations": {a: {"minute": 35, "text": "Two strands of the counterweight rope are frayed."}
                         for a in ("visitor", "friend")}})
    private = NS(ref="feature:loft:roll", kind="feature", state="known", name="the repair roll",
                 data={"confidence_source": source.ref, "private_account": "The chime was cast under a banished name.",
                       "account_by": hearer.id})
    return NS(store=Store(source, private), acting="visitor", minutes=48, present=[hearer]), source, private, hearer


def prepare(ws, source, hearer, words, meaning="present"):
    offered = investigation.sources(ws, ws.acting)
    plan = investigation.contract(ActionPlan, offered).model_validate({
        "actions": [{"kind": "talk", "target": hearer.id, "speech": words}],
        "evidence": [{"source": source.ref, "to": hearer.id, "spoken": words, "meaning": meaning}]})
    raw = f'*I show how a rope would part* "{words}"'
    investigation.bind(plan.actions, plan.evidence, offered, raw, ws.acting, hearer.id)
    return plan.actions[0]


def observation(ws, source, actor=None):
    return features.observation(ws.store.load_entity(source.ref), actor or ws.acting)


def decision(ws, hearer, step, words):
    outcomes = []
    brief = investigation.address(ws, ws.acting, hearer, step, words, outcomes=outcomes)
    assert secret not in brief + json.dumps(outcomes), "private text reached an interview"
    return brief, outcomes


reads = []
fields = {"account": "faithful_firsthand", "relevance": "meets", "risk": "respected"}


def classify(task, system, request, schema, **kw):
    assert task == "audit_compare" and schema.__name__ == "WitnessReading"
    assert secret not in request + system and "I show how a rope would part" not in request
    reads.append(request)
    return schema.model_validate(fields)


words = "I counted a pair of worn strands. I cannot tell who last touched the hoist."
ws, source, private, keeper = fixture()
secret = private.data["private_account"]
with patch("llm.gateway.generate", side_effect=classify):
    step = prepare(ws, source, keeper, words)
    assert reads, "the witness would act on a bare source reference without comparing the words and the duty"
    request = json.loads(reads[-1])
    assert request["inspected"] == source.data["observations"]["visitor"]["text"]
    assert request["heard"] == words.rstrip(".")
    assert all(request[k] == source.data["confidence"][k] for k in ("motive", "requires", "risk"))
    assert observation(ws, source).get("record_access") is None
    with patch("llm.gateway.generate", side_effect=AssertionError("a ruling ran inside the talk operation")):
        brief, outcomes = decision(ws, keeper, step, words)
    right = {"contact": keeper.id, "record_ref": private.ref, "minute": 48}
    assert observation(ws, source)["record_access"] == right
    assert not observation(ws, source, "friend").get("record_access")
    assert len(outcomes) == 1 and all(outcomes[0][k] == v for k, v in
        {"actor": ws.acting, "source_ref": source.ref, "contact": keeper.id, "outcome": "open",
         "record_ref": private.ref, "record": private.name}.items())
    assert private.name in brief and "Witness decision:" in brief
    witness_confidence.unchanged(ws, ws.acting, keeper, outcomes)
    assert len(outcomes) == 1, "the ruling was counted twice"
    standing = []
    witness_confidence.unchanged(ws, ws.acting, keeper, standing)
    assert standing[0]["authorized"] and standing[0]["outcome"] == "unchanged"
    reads.clear()
    config.INVESTIGATION_EVIDENCE = False
    ws.minutes += 22
    keeper.regard[ws.acting].trust = 0
    again = "May I still look at your records?"
    for meaning in ("revisit", "present"):
        brief, outcomes = decision(ws, keeper, prepare(ws, source, keeper, again, meaning), again)
        assert outcomes[0]["outcome"] == "unchanged" and outcomes[0]["authorized"]
        assert "Witness decision:" not in brief
    assert not reads and observation(ws, source)["record_access"] == right

for said, account, relevance, risk, trust, expected in [
    (words, "faithful_firsthand", "meets", "respected", 10, "withhold"),
    ("I saw a rope on the hoist.", "faithful_firsthand", "partial", "respected", 80, "counter"),
    ("I saw two frayed strands. I'll have the rigger dismissed for that.", "faithful_firsthand", "meets", "compromised", 80, "withhold"),
    ("I found every strand sound.", "unsupported", "meets", "respected", 80, "withhold"),
    ("The deputy says the hoist rope is fraying.", "hearsay", "meets", "respected", 80, "withhold"),
    ("If I told you what I found, would you let me read it?", "unclear", "unclear", "unclear", 80, "withhold"),
]:
    fields.update(account=account, relevance=relevance, risk=risk)
    ws, source, private, keeper = fixture()
    keeper.regard["visitor"].trust = trust
    with patch("llm.gateway.generate", side_effect=classify):
        step = prepare(ws, source, keeper, said)
        brief, outcomes = decision(ws, keeper, step, said)
    assert observation(ws, source)["interview"]["said"] == said
    assert not observation(ws, source).get("record_access") and private.name not in brief
    assert outcomes[0]["outcome"] == expected and "record_ref" not in outcomes[0]
    assert keeper.regard["visitor"].trust == trust
    if expected == "withhold":
        config.INVESTIGATION_EVIDENCE = False
        revisit = "What did you make of what I said?"
        brief, outcomes = decision(ws, keeper, prepare(ws, source, keeper, revisit, "revisit"), revisit)
        assert outcomes[0]["outcome"] == "unchanged" and not outcomes[0]["authorized"] and said in brief

ws, source, private, keeper = fixture()
with patch("llm.gateway.generate", side_effect=LLMError("controlled reading outage")):
    step = prepare(ws, source, keeper, words)
    brief, outcomes = decision(ws, keeper, step, words)
assert outcomes[0]["outcome"] == "withhold" and "unresolved" in brief and not observation(ws, source).get("record_access")

fields.update(account="faithful_firsthand", relevance="meets", risk="respected")
for changed in ("record gone", "record unseen", "record kind", "record source", "record author", "removed author", "emptied record",
                "ordinary clue", "source duty", "wrong listener", "changed words", "different observer",
                "changed observation", "enrollment off"):
    ws, source, private, keeper = fixture()
    with patch("llm.gateway.generate", side_effect=classify):
        step = prepare(ws, source, keeper, words)
    utterance = words
    if changed == "record gone":
        private.state = "gone"
    if changed == "record unseen":
        private.state = "unseen"
    if changed == "record kind":
        private.kind = "item"
    if changed == "record source":
        private.data["confidence_source"] = "feature:bog:cauldron"
    if changed == "record author":
        private.data["account_by"] = "foreman"
    if changed == "removed author":
        del private.data["account_by"]
    if changed == "emptied record":
        del private.data["private_account"]
    if changed == "ordinary clue":
        private.data["clue"] = "scratched into the outside"
    if changed == "source duty":
        source.data["confidence"]["requires"] = "A signed inspection report."
    if changed == "wrong listener":
        keeper = person("deputy", 100)
        ws.present = [keeper]
    if changed == "changed words":
        utterance = "Someone says the rope was tampered with."
    if changed == "different observer":
        ws.acting = "friend"
    if changed == "changed observation":
        source.data["observations"][ws.acting]["text"] = "The hoist rope was recently replaced."
    if changed == "enrollment off":
        config.INVESTIGATION_EVIDENCE = False
    ws.store.save_entity(private)
    ws.store.save_entity(source)
    brief, outcomes = decision(ws, keeper, step, utterance)
    assert all(o["outcome"] != "open" for o in outcomes), changed
    assert not any(row.get("record_access") for row in ws.store.load_entity(source.ref).data["observations"].values()), changed
    assert private.name not in brief, changed

ws, source, private, keeper = fixture()
ws.present.append(person("deputy", 90))
offered = investigation.sources(ws, ws.acting)
with patch("llm.gateway.generate", side_effect=classify):
    plan = investigation.contract(ActionPlan, offered).model_validate({
        "actions": [{"kind": "talk", "target": keeper.id, "speech": words}],
        "evidence": [{"source": source.ref, "to": keeper.id, "spoken": words, "meaning": "present"}]})
    investigation.bind(plan.actions, plan.evidence, offered, f'I tell the deputy, "{words}"', ws.acting, keeper.id,
                       confirm=lambda *_: True)
    brief, outcomes = decision(ws, keeper, plan.actions[0], words)
assert not outcomes and not observation(ws, source).get("interview"), "the reader substituted the record holder for the person addressed"

private.data.update(interview_contact=keeper.id, observations={"visitor": {"minute": 50, "text": secret}})
private.data["confidence_source"] = ""
ws.store.save_entity(private)
assert private.ref not in investigation.sources(ws, ws.acting)
assert secret not in investigation.instructions(investigation.sources(ws, ws.acting))

ws, source, private, keeper = fixture()
del source.data["observations"]["visitor"]
ws.store.save_entity(source)
assert investigation.sources(ws, ws.acting) == {}
standing = []
witness_confidence.unchanged(ws, ws.acting, keeper, standing)
assert len(standing) == 1 and not standing[0]["authorized"] and standing[0]["record"] == private.name
assert standing[0]["outcome"] == "unchanged" and standing[0]["contact"] == keeper.id
prompt = witness_confidence.standing_brief(standing)
assert private.name in prompt and secret not in prompt and private.ref not in prompt
other = person("miller", 90)
ws.present.append(other)
standing = []
witness_confidence.unchanged(ws, ws.acting, other, standing)
assert not standing

for when in (None, True, -1, ws.minutes + 1, ws.minutes):
    row = {"minute": 23, "text": "old grooves", "record_access": {
        "record_ref": private.ref, "contact": keeper.id, "minute": when}}
    source.data["observations"][ws.acting] = row
    ws.store.save_entity(source)
    standing = []
    witness_confidence.unchanged(ws, ws.acting, keeper, standing)
    assert standing[0]["authorized"] is (type(when) is int and when == ws.minutes)
    assert standing[0]["previously_read"] is False
private.data["readings"] = {ws.acting: {"contact": keeper.id, "minute": ws.minutes, "text": secret}}
ws.store.save_entity(private)
standing = []
witness_confidence.unchanged(ws, ws.acting, keeper, standing)
assert standing[0]["previously_read"] and secret not in str(standing)
assert "previously_read" not in witness_confidence.standing_brief(standing)
ws, source, private, keeper = fixture()
fields.update(account="faithful_firsthand", relevance="meets", risk="respected", record_choice="declines")
for choice, alternative in (
        ("declines", "I saw the worn strands myself. Keep the roll to yourself. When did the hoist last work?"),
        ("another_reader_only", "I saw the worn strands myself. Could my sister consult your roll?"),
        ("conditional_only", "I saw the worn strands myself. If my sister gets here tomorrow, could we consult the roll then?")):
    fields["record_choice"] = choice
    with patch("llm.gateway.generate", side_effect=classify):
        brief, outcomes = decision(ws, keeper, prepare(ws, source, keeper, alternative), alternative)
    assert outcomes[0]["outcome"] == "unchanged" and not outcomes[0]["authorized"] and alternative in brief
    assert not observation(ws, source).get("record_access")
print("PASS accountable testimony, witness duty and risk, independent regard, continued access and stale authorities")
