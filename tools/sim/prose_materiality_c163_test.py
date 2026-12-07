"""(c163) An incidental addition can reach the page alongside the authorized physical result."""
import json
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from scenes import physical_request


SOFT = "A soft rasp follows the shutter down. It covers the lamp."
HARD = "A soft rasp follows the shutter down. The watchman hears it and bolts the door."
FALLBACK = "The lamp is covered."
facts = dict(object="lamp shutter", intended_deed="lower the shutter", performed=True, now=FALLBACK)


def publish(drafts, readings, can_retry=True, performed=True, partition=None, additional=()):
    scene = Mock()
    scene.unnamed.side_effect = lambda s: s
    scene.exemplars.return_value = ""
    prompts = []
    reviews = []
    turn_facts = {**facts, "performed": performed}

    def model(task, system, user, schema, **kw):
        if task == "narrate":
            prompts.append(user)
            return schema(text=drafts[len(prompts) - 1])
        payload = json.loads(user)
        if schema is physical_request.ConfigurationPage:
            page = payload.pop("page")
            assert payload == turn_facts
            return schema(conveys_result=page != "Only shadows.", depicts_withheld_attempt=page == "You force the shutter.",
                          unsupported_claims=[detail for detail, material in readings[page]])
        assert schema is physical_request.ObjectionImpact and payload["engine_facts"] == turn_facts
        page = payload["draft"]
        reviews.append(page)
        findings = list(enumerate(readings[page], start=1))
        assert payload["objections"] == {str(i): detail for i, (detail, _) in findings}
        if isinstance(partition, Exception):
            raise partition
        included, excluded = partition if partition is not None else (
            [i for i, (_, material) in findings if material], [i for i, (_, material) in findings if not material])
        return schema(actual_conflict="A closed exit changes subsequent play." if included else "none",
                      material=included, incidental=excluded, additional_material_claims=list(additional))

    shown = simlib.quiet_console()
    row = {}
    with patch.object(physical_request, "generate", side_effect=model), patch.object(physical_request.budget, "room_for_passage", return_value=can_retry):
        physical_request.publish(scene, turn_facts, FALLBACK, "saved_appearance", row)
    receipt = scene.remember_receipt.call_args.args[0]
    assert ("narrate", receipt["text"]) in shown and receipt["physical_publication"] == row["physical_publication"]
    return receipt, prompts, reviews


rasp = ("The engine never specified a rasp.", False)
bolt = ("The watchman closing the exit changes the scene.", True)
receipt, prompts, reviews = publish([SOFT], {SOFT: [rasp]})
assert receipt["text"] == SOFT and receipt["physical_publication"] == "model" and len(prompts) == 1 and reviews == [SOFT]
receipt, prompts, _ = publish([HARD, SOFT], {HARD: [rasp, bolt], SOFT: [rasp]})
assert receipt["text"] == SOFT and len(prompts) == 2 and bolt[0] in prompts[1] and rasp[0] not in prompts[1]
receipt, _, reviews = publish([SOFT], {SOFT: []})
assert receipt["text"] == SOFT and not reviews
for page, findings, performed in ((HARD, [bolt], True), ("Only shadows.", [rasp], True), ("You force the shutter.", [rasp], False)):
    receipt, _, reviews = publish([page], {page: findings}, can_retry=False, performed=performed)
    assert receipt["text"] == FALLBACK and receipt["physical_publication"] == "saved_appearance"
    assert reviews == ([page] if page == HARD else [])
for malformed in (([], [1]), ([], [1, 1]), ([], [1, 3])):
    receipt, _, _ = publish([HARD], {HARD: [rasp, bolt]}, can_retry=False, partition=malformed)
    assert receipt["physical_publication"] == "saved_appearance", "a missing, repeated or unknown objection cleared the page"
receipt, _, _ = publish([HARD], {HARD: [rasp]}, can_retry=False, additional=[bolt[0]])
assert receipt["physical_publication"] == "saved_appearance"
receipt, prompts, _ = publish([HARD, SOFT], {HARD: [rasp, bolt], SOFT: []}, partition=physical_request.LLMError("unavailable"))
assert receipt["text"] == SOFT and len(prompts) == 2
print("PASS harmless staging, selective revision and material safeguards")
