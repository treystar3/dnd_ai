"""The same chosen act must survive a change of motive or offered rules (c204)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm.deed_reading import Deed, Binding, check, scene_words

station = {"surface": {"ref": "slab", "name": "stone slab"},
           "materials": [{"ref": "chalk", "name": "chalk"}],
           "directions": [{"ref": "gate", "name": "Old Gate", "open": True}],
           "came_from": "gate", "band": "high", "mark": None}
words = "Draw an arrow on the stone slab pointing back with chalk so I can judge the water."
read = Deed(mode="do", act="Draw", form="arrow", form_words="arrow", support="stone slab",
            material="chalk", orientation="return", orientation_words="pointing back",
            purpose="so I can judge the water")
binding = Binding(action="inscribe", shape="arrow", placement="surface", direction_ref="gate",
                  surface_ref="slab", material_ref="chalk")
assert read.anchored(words)
assert check(read, binding, station, []) is None
assert check(read, binding.model_copy(update={"placement":"waterline"}), station, [])
assert check(read, binding.model_copy(update={"shape":"dot"}), station, [])
assert check(read, binding.model_copy(update={"direction_ref":""}), station, [])
assert check(read.model_copy(update={"condition":"only if"}), binding, station, [])
assert check(read.model_copy(update={"support":"my notebook"}), binding, station, [])
assert not read.model_copy(update={"act":"transfer"}).anchored(words)
assert "leave_reference" not in str(scene_words(station, []))
assert "slab" != scene_words(station, [])["surface"]
assert "band" not in scene_words(station, [])
assert "mark" not in scene_words(station, [])
print("deed grounding independently retains the authorized method, condition and referent")
