"""(c164) The permitted examination and its conditional next deed have different outcomes."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import clock, objects
from llm.contracts import ActionIntent
from scenes import object_inspection, physical_request, witness_publication


INSPECT = "I feel the catch on the chart frame"
GUARD = "if the pointer on the chart frame moves freely"
DEED = "shift the pointer to the right"
LEFT = "The pointer rests on the left."
FREE = "The pointer moves freely in the guide."
FIXED = "The pointer is fixed in the guide."
OPEN = "The guide is covered."


class Reader(simlib.Stub):
    def a_ConfigurationProposal(self, prompt, request):
        source = json.loads(prompt)["declaration"]
        return dict(kind="adjust", object_words="chart frame", inspection=INSPECT if INSPECT in source else "",
                    prerequisite=GUARD, deed=DEED, alternative="", old_value="left", new_value="right")

    def a_ConfigurationAuthority(self, prompt, request):
        return dict(effect="setting", complete=True)

    def a_ConfigurationReview(self, prompt, request):
        return dict(supported_delta=self.supported, condition=self.guard,
                    evidence="" if self.guard == "unknown" else self.observation)

    def a_Narration(self, prompt, request):
        if '"followup_question":' in prompt:
            self.followup_writer = prompt
            return {"text": "You can see the frame, but you cannot tell who made it."}
        if '"performed":' in prompt:
            self.writer = json.JSONDecoder().raw_decode(prompt[prompt.index("{"):])[0]
            finding = self.writer["observed"] or "You cannot tell whether the pointer is free"
            setting = "The pointer rests on the right." if self.writer["performed"] else LEFT
            return {"text": finding + ". " + setting}
        return super().a_Narration(prompt, request)

    def a_ConfigurationPage(self, prompt, request):
        self.checker = json.loads(prompt)
        return dict(conveys_result=True, depicts_withheld_attempt=False, unsupported_claims=[])

    def a_InspectedConfigurationPage(self, prompt, request):
        result = self.a_ConfigurationPage(prompt, request)
        evidence = self.checker["observed"]
        return dict(**result, covers_questions=True, answers=[
            dict(question_words=INSPECT, status="established" if evidence else "open",
                 page_words=evidence or "You cannot tell whether the pointer is free", source_quote=evidence)])

    def a_ObjectFollowup(self, prompt, request):
        return dict(same_object_only=True, subject_words="the chart frame", method_words="look under the frame",
                    question_words="who made it", parts=[dict(number=1, role="inspection"), dict(number=2, role="question")])

    def a_ScopedFollowupObservationPage(self, prompt, request):
        self.followup_check = json.loads(prompt)
        return dict(conveys_observation=True, adds_or_contradicts=False, respects_method=True, unsupported_details=[], answer="open",
                    answer_words="you cannot tell who made it", source_quote="")


reader = Reader("warrior", 75)
simlib.install(reader)
simlib.quiet_console()
config.INVESTIGATION_EVIDENCE = True
game = simlib.campaign("physical_turn_account_c164", seed=75, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    place = scene.player_of(scene.acting).location
    frame = objects.make(game.store, place, "chart frame", LEFT, made_by="authored")
    frame.data["keepers_note"] = "The spring was replaced last winter."
    for guard, evidence, performs, inspect, supported in (
            ("unmet", FIXED, False, True, True), ("met", FREE, True, True, True),
            ("unknown", OPEN, False, True, True), ("met", FREE, False, True, False),
            ("unmet", FIXED, False, False, True)):
        frame.data["what"] = evidence + " " + LEFT
        game.store.save_entity(frame)
        reader.guard, reader.observation, reader.supported = guard, evidence, supported
        reader.writer = reader.checker = None
        reader.plan = [dict(kind="other", summary=DEED)]
        prefix = INSPECT + ". " if inspect else ""
        source = prefix + GUARD + ", " + DEED + "."
        start = scene.minutes
        scene.play(source)
        assert reader.writer and reader.checker, "the conditional physical publisher was not exercised"
        assert "turn_account" in reader.writer, "no turn account reached the physical writer"
        account = reader.writer["turn_account"]
        assert account == reader.checker["turn_account"] and account["declaration"] == source
        assert any(INSPECT in x for x in account["authorized"]) == inspect
        assert any(GUARD in x and DEED in x for x in account["authorized"])
        assert (evidence.rstrip(".") in account["observed"]) == (guard != "unknown")
        assert bool(account["changed"]) == performs
        assert (not performs) == any(DEED in x for x in account["limits"])
        assert "replaced last winter" not in json.dumps(reader.writer)
        assert scene.minutes == start + (clock.OTHER_MINUTES if performs else 0)
        assert ("right" in game.store.load_entity(frame.ref).data["what"]) == performs
        if guard == "unmet" and inspect:
            scene = game.reopen()
            assert game.store.inspection_focus(scene.acting, None) == frame.ref, "reopening lost the inspected subject"
            line = "I look under the frame. Can I tell who made it?"
            for wrong in (dict(kind="search", seek="a separate chest"), dict(kind="other", ability="mend"),
                          dict(kind="look", checks=["persuasion"]), dict(kind="look", speech="Ask the clerk who made it.")):
                assert not object_inspection._followup(scene, line, [ActionIntent(**wrong)]), wrong
            assert not object_inspection._followup(scene, line + " I also pocket the compass.", [ActionIntent(kind="look")])
            reader.plan = [dict(kind="look", speech="Can I tell who made it?", summary=line)]
            reader.followup_writer = reader.followup_check = None
            scene.play(line)
            assert reader.followup_check and reader.followup_writer, "the next question bypassed the inspection writer"
            assert reader.followup_check["turn_account"]["declaration"] == line
            assert "you cannot tell who made it" in str(game.store.load_story()).casefold(), game.store.load_story()
            assert game.store.load_entity(frame.ref).data["what"] == evidence + " " + LEFT
    page = "The cloth bears no initial."
    question = "I examine the cloth for an embroidered initial"
    facts = {"inspection_request": question, "before": "Folded cloth.", "observed": "Folded cloth.",
             "physical_condition": "", "performed": False}
    def mistaken_review(task, system, user, schema, **kwargs):
        assert schema is physical_request.InspectedConfigurationPage
        return schema(conveys_result=True, depicts_withheld_attempt=False, unsupported_claims=[], covers_questions=True,
                      answers=[dict(question_words="embroidered initial", status="established", page_words=page,
                                    source_quote=page)])
    with patch.object(physical_request, "generate", side_effect=mistaken_review):
        assert not physical_request._review_page(facts, page).accepts, "missing evidence became proof of absence"
    answer = "you cannot see whether it bears a signature."
    revision = "You lift the cover, but " + answer
    observation = {"observed": "The cover is closed.", "appearance": "A closed cover.",
                   "unestablished": "signature", "followup_question": "Can I see the signature?",
                   "turn_account": {"declaration": "I look through the glass without touching it."}}
    def corrected_answer(task, system, user, schema, **kwargs):
        if task == "narrate":
            return schema(text=revision)
        if schema is witness_publication.ScopedObservationLimit:
            return schema(uncertainty_words=extracted, only_uncertainty=True)
        return schema(unsupported_details=["lift the cover"], conveys_observation=False,
                      adds_or_contradicts=True, leaves_question_open=True)
    with patch.object(witness_publication, "generate", side_effect=corrected_answer):
        for extracted, expected in ((answer, "The cover is closed. You cannot see whether it bears a signature."),
                                    ("there is no signature", "The cover is closed.")):
            assert witness_publication.observed_page(scene, observation, "I look through the glass.") == expected
    known = "The blue line leads north."
    visible = {"observed": known, "appearance": known, "followup_question": "Where does the blue line lead?",
               "turn_account": {"declaration": "I look without moving the chart."}}
    def checked_direction(task, system, user, schema, **kwargs):
        if task == "narrate":
            return schema(text="You lift the glass. " + known)
        assert schema is witness_publication.ScopedFollowupObservationPage, "a known answer was sent for uncertain revision"
        return schema(unsupported_details=["You lift the glass."], conveys_observation=True, adds_or_contradicts=True,
                      respects_method=False, answer=status, answer_words=quoted, source_quote=source)
    with patch.object(witness_publication, "generate", side_effect=checked_direction):
        for status, quoted, source in (("established", known, known), ("open", "open", ""),
                                       ("established", known, "The arrow leads east.")):
            assert witness_publication.observed_page(scene, visible, visible["turn_account"]["declaration"]) == known
finally:
    game.close()
print("PASS conditional inspection account, bounded evidence, actual changes and shared publication facts")
