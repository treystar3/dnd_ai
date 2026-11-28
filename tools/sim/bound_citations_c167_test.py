"""(c167) A checker can cite only this viewer's evidence, including on a later call."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import page_helper as helper
from llm.gbnf import grammar
from pydantic import ValidationError


def finding(kind, refs):
    return {"verdict": kind, "findings": [{"kind": kind, "evidence": refs, "quote": "the latch gave",
            "reason": "The secured latch contradicts the reported opening."}]}


def rejects(schema, answer):
    try:
        schema.model_validate(answer)
    except ValidationError:
        return True
    return False


def card(viewer, facts):
    return helper.Card(id="gate/" + viewer, actor_id="miller", recipient_id=viewer,
                       facts=facts, page="You heard the latch give, then the latch gave under Mara's hand.")


cards = [card("porter", {"latch.state": "The latch stayed secured.", "bell.at.quay": "A bell rang."}),
         card("ferrier", {'eyelet:"é"': "From here the gate is hidden."})]
answers = [finding("conflict", ["latch.state"]), finding("insufficient", [])]
schemas = []


def model(task, system, payload, schema, **opts):
    index = len(schemas)
    schemas.append(schema)
    assert json.loads(payload) == cards[index].model_dump(exclude={"id"})
    assert task == "canon_check" and opts["retries"] == 0 and opts["outside"]
    return schema.model_validate(answers[index])


with patch.object(helper, "generate", side_effect=model):
    first, second = [helper.review(row, {"model": "stub"}, bound_citations=True) for row in cards]
assert first["status"] == "conflict" and first["findings"] == answers[0]["findings"]
assert second["status"] == "insufficient" and second["findings"] == answers[1]["findings"]
assert first["citation_mode"] == second["citation_mode"] == "bound"
for schema in schemas:
    assert rejects(schema, finding("conflict", []))
    assert rejects(schema, finding("conflict", ["absent"]))
    assert rejects(schema, finding("insufficient", ["absent"]))
    schema.model_validate({"verdict": "clear", "findings": []})
assert rejects(schemas[1], finding("conflict", ["latch.state"]))
assert rejects(schemas[0], finding("conflict", ['eyelet:"é"']))
schemas[1].model_validate(finding("conflict", ['eyelet:"é"']))
first_grammar, second_grammar = [grammar(schema.model_json_schema()) for schema in schemas]
assert "latch.state" in first_grammar and "bell.at.quay" in first_grammar
assert "latch.state" not in second_grammar and "eyelet" in second_grammar
for group in ("Conflict", "Insufficient"):
    rule = f"ref-defs-{group}-evidence-item ::= "
    choices = next(line.removeprefix(rule) for line in first_grammar.splitlines() if line.startswith(rule))
    expected = " | ".join(json.dumps(json.dumps(key)) for key in cards[0].facts)
    assert choices == "(" + expected + ")"
print("PASS: native grammar and validator bind citations to the current viewer; uncertainty may have no citation")
