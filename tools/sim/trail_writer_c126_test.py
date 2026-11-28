"""A writer can choose its own words, while missing evidence and added claims cost the draft."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from engine import trail_writer
from llm.contracts import Narration


def audit(*, unsupported=(), quarry="unseen", watched="Five minutes", finding="", immediate=False):
    visible = "out_of_sight" if quarry == "unseen" else "not_mentioned"
    return trail_writer.Review(trail_status="usable", animals_visible=visible, species="", other_claims=list(unsupported),
                               watch_time=watched, discovery_time=finding, discovery_immediate=immediate)


facts = {"watch_minutes": 5, "trail_status": "usable", "quarry_unseen": True}
fallback = "Existing factual stand-in."
good = "Five minutes pass at your post. The tracks still lead on, their makers out of sight."
invented = good + " A second trail runs north."
missing = "The trail is still there."


def trial(outputs, expected, evidence=facts):
    with patch("engine.observation_answers.mode", return_value="composed"), patch(
        "llm.gateway.generate", side_effect=outputs
    ) as generation:
        assert trail_writer.render(evidence, fallback) == expected
        assert len(outputs) == generation.call_count
        assert all(fallback not in str(call.args[1:3]) for call in generation.call_args_list)
        return json.loads(generation.call_args_list[0].args[2])


request = trial([Narration(text=good), audit()], good)
assert "watch_minutes" in request["actions_taken"] and "trail_status" in request["opportunities"]
assert "memory" not in request
for added_action in ("Because no animals are currently within your line of sight, you begin following the trail.",
                     "You set out after its makers."):
    trial([Narration(text=good + " " + added_action), audit(), Narration(text=good), audit()], good)
permitted = good + " You can follow the trail from here."
trial([Narration(text=permitted), audit()], permitted)
for optional in ("If you follow the tracks, you can pick up the trail.", "Will you follow the tracks?"):
    trial([Narration(text=good + " " + optional), audit()], good + " " + optional)
invented_find = audit().model_copy(update={"finding_action": "You find new tracks"})
trial([Narration(text=good + " You find new tracks."), invented_find, Narration(text=good), audit()], good)
pursued = "You follow the tracks for twenty minutes. They remain usable, their makers out of sight."
followed = audit(watched="").model_copy(update={"follow_time": "twenty minutes", "pursuit_action": "You follow the tracks"})
trial([Narration(text=pursued), followed], pursued, {"trail_status": "usable", "quarry_unseen": True, "follow_minutes": 20})
trial([Narration(text=good), audit(unsupported=["the animals are out of sight"]), Narration(text=good), audit()], good)
trial([Narration(text=invented), audit(unsupported=["second trail running north"]), Narration(text=good), audit()], good)
terrain = good + " Broken branches and pressed grass mark the path."
trial([Narration(text=terrain), audit(unsupported=["broken branches and pressed grass"]),
       Narration(text=terrain), audit(unsupported=["grass marks the path"])], fallback)
trial([Narration(text=missing), audit(quarry="unstated", watched=""),
       Narration(text=invented), audit(unsupported=["second trail running north"])], fallback)
wrong = good.replace("Five minutes", "Six minutes")
trial([Narration(text=wrong), audit(watched="Six minutes"), Narration(text=good), audit()], good)
lost_view = good.replace("their makers out of sight", "their makers having disappeared from your view")
trial([Narration(text=lost_view), audit(), Narration(text=good), audit()], good)
longer = good.replace("Five minutes", "15 minutes")
trial([Narration(text=longer), audit(watched="5 minutes"), Narration(text=good), audit()], good)
discovery = {"trail_status": "usable", "quarry_unseen": True, "minutes_since_witnessed_find": 0}
later = "The tracks can still be followed. Their maker is out of sight."
immediate = "You have just spotted tracks that you can follow. Their maker is out of sight."
lie = audit(watched="", finding="just_now", immediate=True)
quote = audit(watched="", finding="You have just spotted tracks", immediate=True)
trial([Narration(text=later), lie, Narration(text=later), quote], fallback, discovery)
trial([Narration(text=immediate), quote], immediate, discovery)
new_sign = {"trail_status": "usable", "quarry_unseen": True, "found_tracks": True}
assertion = audit(watched="", immediate=True)
trial([Narration(text=immediate), assertion], immediate, new_sign)
simple_find = "You find a trail of tracks you can follow. The animals are out of sight."
trial([Narration(text=simple_find), audit(watched="")], simple_find, new_sign)
tentative = "You might find tracks, but the animals are out of sight."
trial([Narration(text=tentative), assertion, Narration(text=later), assertion], fallback, new_sign)
with patch("engine.observation_answers.mode", return_value="engine"), patch("llm.gateway.generate") as generation:
    assert trail_writer.render(facts, fallback) == fallback
    generation.assert_not_called()
print("c126 free writing, complete-page review, one rewrite, fallback and control passed")
