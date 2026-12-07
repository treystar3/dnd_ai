"""A binding cannot override the physical referent quoted from the declaration (c204)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm.deed_reading import Binding, Deed, check, complete_physical


site = {"surface": {"ref": "platform", "name": "the slate plaque", "aliases": ["slate", "plaque"]},
        "materials": [{"ref": "pencil", "name": "the chalk pencil", "medium": "chalk"}],
        "directions": [{"ref": "landing", "name": "the upper landing", "open": True},
                       {"ref": "stairs", "name": "the spiral stair", "open": True}],
        "came_from": "landing", "band": "", "mark": None}
mark = Binding(action="inscribe", shape="arrow", placement="surface", material_ref="pencil", surface_ref="platform",
               direction_ref="stairs")
read = Deed(mode="do", act="draw", form="arrow", form_words="arrow", support="slate", material="chalk",
            orientation="named", orientation_words="toward the spiral stair", orientation_name="the spiral stair")
assert check(read, mark, site, []) is None
partial = mark.model_copy(update={"surface_ref":"", "direction_ref":"", "material_ref":""})
assert complete_physical(read, partial, site) == mark
wrong = partial.model_copy(update={"direction_ref":"landing", "material_ref":"other", "surface_ref":"paper"})
assert complete_physical(read, wrong, site) == wrong and check(read, wrong, site, [])
paper = read.model_copy(update={"support":"paper", "support_name":"the slate plaque"})
assert not complete_physical(paper, partial, site).surface_ref
both = dict(site, materials=site["materials"] + [{"ref":"second", "name":"the chalk chip", "medium":"chalk"}])
assert not complete_physical(read, partial, both).material_ref
assert check(read.model_copy(update={"form_words":"dot"}), mark, site, [])
assert check(read.model_copy(update={"orientation":"return","orientation_words":"toward the spiral stair"}),
             mark.model_copy(update={"direction_ref":"landing"}), site, [])
wrong_height = read.model_copy(update={"level":"waterline","level_words":"high and dry"})
assert check(wrong_height, mark.model_copy(update={"placement":"waterline"}), site, [])
wrong_height = read.model_copy(update={"level":"high_dry","level_words":"at the waterline"})
assert check(wrong_height, mark.model_copy(update={"placement":"high_dry"}), site, [])
assert check(read.model_copy(update={"orientation_words": "the upper landing"}), mark, site, [])
assert check(read.model_copy(update={"orientation_words": "the lost crypt"}), mark, site, [])
assert check(read.model_copy(update={"support": "my map", "support_name": "the slate plaque"}), mark, site, [])
assert check(read.model_copy(update={"support": "plaque", "support_name": "my map"}), mark, site, [])
assert check(read.model_copy(update={"orientation_words": "the upper landing or the spiral stair"}), mark, site, [])
assert check(read.model_copy(update={"orientation_name": "", "orientation_words": "spiral stair"}), mark, site, []) is None
inspect = Binding(action="inspect", surface_ref="platform")
assert check(Deed(mode="observe", act="inspect", support="my map", support_name="the slate plaque"), inspect, site, [])
follow = Binding(action="follow", surface_ref="platform")
site["mark"] = {"shape":"arrow", "direction_ref":"stairs", "placement":"surface", "band":""}
movement = Deed(mode="do", act="follow", travel="follow", guide="the arrow")
assert check(movement, follow, site, []) is None
assert check(movement.model_copy(update={"guide":"that mark"}), follow, site, []) is None
assert check(movement.model_copy(update={"guide":"the braided cord"}), follow, site, [])
assert check(movement, follow, site, [], words="I follow the arrow toward the upper landing.")
assert check(movement, follow, site, [], words="I follow the arrow toward the spiral stair.") is None
assert check(movement.model_copy(update={"guide":"the cord by the arrow"}), follow, site, [])
assert check(movement.model_copy(update={"guide":"it"}), follow, site, [])
assert check(Deed(mode="do", act="walk", travel="walk to the upper landing"), Binding(action="ordinary"), site, []) is None
assert check(Deed(mode="observe", act="look around"), Binding(action="ordinary"), site, []) is None
print("physical referents survive a feasible conflicting binding")
