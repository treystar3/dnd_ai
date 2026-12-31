"""(c1122) Check the tasks with their own sampling settings independently of old recordings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import config
from llm import sampling

expected = {
    "hire_chat", "exchange", "npc_conversation", "npc_voice", "npc_letter",
    "narrate", "dialogue_frame", "combat_narrate", "combat_opening", "moment",
    "player_line", "pair_dynamic", "persona_details", "live_judge", "canon_check", "relief_check", "npc_choose",
}
actual = set(config.SAMPLING)
assert actual == expected, {"missing": sorted(expected - actual), "unexpected": sorted(actual - expected)}

voice = sampling.resolve("npc_voice", 0.4).at(0).resolved()
letter = sampling.resolve("npc_letter", 0.6).at(0).resolved()
assert voice == letter and voice["repeat_last_n"] == 0, (voice, letter)
print("PASS The expected tasks are tuned. Speech and letters share settings with no repetition window.")
