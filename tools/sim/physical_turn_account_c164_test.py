"""(c164) An answer about an examined thing keeps to what was observed and leaves the rest open."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from scenes import witness_publication


simlib.install(simlib.Stub("warrior", 75))
simlib.quiet_console()
config.INVESTIGATION_EVIDENCE = True
game = simlib.campaign("physical_turn_account_c164", seed=75, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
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
print("PASS bounded answers and shared publication facts")
