"""A deliberately left sign is observed, carried away and forgotten in normal play."""
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, ".")
import simlib
from engine import objects

reader = simlib.Stub("warrior", 7)
simlib.install(reader)
shown = simlib.quiet_console()
game = simlib.campaign("placed_marker_c151_test", seed=7, location="south_fields")
ws = game.scene
ws.enter("south_fields")
objects.O["marker_relations"] = True
with ws.operation("test", "a potter left a shard"):
    obj = objects.make(ws.store, "south_fields", "blue shard", "a fragment of glaze", minute=ws.minutes)
reader.plan = [{"kind": "drop", "item":"blue shard", "summary": "discard the shard", "mark":"a tile lies flat here"}]
reader.act_ruling = {"sense": "yes", "works": "the shard marks the way", "needs": [], "changes": []}
place = "I set the blue shard upright beside the low stone wall, so I can find the spot again."
ws.play(place)
saved = ws.store.load_entity(obj.ref)
relation = saved.data.get("placement")
assert relation and relation["actor"] == ws.acting and relation["posture"] == "upright" and relation["relation"] == "beside", (saved, shown)
assert "a tile lies flat here" not in ws.store.load_place("south_fields").marks
page = ["> " + place, *[line for _, line in shown]]
game.close()
game = simlib.campaign("placed_marker_c151_test", fresh=False)
ws = game.scene
ws.restore("south_fields")
shown.clear()
reader.plan = [{"kind": "look"}]
inspect = "I look along the wall for any sign that I was here before. What did I leave here?"
ws.play(inspect)
answer = " ".join(s for _, s in shown)
assert all(w in answer.lower() for w in ("shard", "rests", "upright", "beside", "wall")), shown
page += ["> " + inspect, *[line for _, line in shown]]
reader.plan = [{"kind": "pick_up", "item": "blue shard"}]
pick = "I pick up the blue shard beside the low stone wall."
shown.clear()
ws.play(pick)
page += ["> " + pick, *[line for _, line in shown]]
assert not ws.store.load_entity(obj.ref).data.get("placement")
assert ws.store.load_entity(obj.ref).owner == ws.acting
reader.plan = [{"kind":"look"}]
shown.clear()
ws.play(inspect)
assert not any("upright" in line for _, line in shown), shown
page += ["> " + inspect, *[line for _, line in shown]]
if root := os.environ.get("MERAVIA_SCENE_EVIDENCE"):
    path = Path(root)
    (path / "c151-player.txt").write_text("\n\n".join(page), encoding="utf-8")
    (path / "c151-state.json").write_text(json.dumps({"source":"stub","object":obj.ref,"placement":relation,"after_pickup":"carried"},indent=2),encoding="utf-8")
from engine import checks, markers
from unittest.mock import patch

def play(line, kind="other"):
    reader.plan = [{"kind":kind,"summary":line}]
    shown.clear()
    ws.play(line)
    assert not ws.last_crash
    return " ".join(s for _, s in shown)

def needs(name):
    return {"sense":"yes","works":"it holds","needs":[{"kind":"thing","name":name,"what":"a loose piece on the path","where":"the ground"}]}

with ws.operation("test", "the field as seen"):
    ws.note_shown("A vole disappears into a narrow fissure within the stones of the wall.")
reader.act_ruling = needs("flat stone")
original = "I set a flat stone on edge beside the fissure the weasel went into, so I can find it again."
reply = play(original)
stone = objects.find(objects.here(ws.store, "south_fields"), "flat stone")
assert stone and stone.data["placement"]["anchor"] == "sight:south_fields:fissure", (reply, stone)
assert stone.data["placement"]["posture"] == "on edge" and "weasel" not in reply
assert "flat stone" in play("I inspect the stone I set upright. Is it still marking the spot?", "look")
assert "on edge" in markers.inspection(ws, ws.acting, "What did I leave here?")
simlib.stood_beside(ws, "second")
assert markers.inspection(ws, "second", "What did I leave here?") == "You find no such marker here."

reader.act_ruling = needs("iron wedge")
with ws.operation("test", "an unsighted anchor"):
    ws.note_shown("There is no sign of a rabbit diving into a burrow.")
missing = play("I stand an iron wedge upright beside the burrow, to mark the spot.")
assert not objects.find(objects.here(ws.store,"south_fields"), "the iron wedge") and "landmark" in missing, missing

with ws.operation("test", "two anchors and a heavy object"):
    log = objects.make(ws.store,"south_fields","oak log", minute=ws.minutes)
    crate = objects.make(ws.store,"south_fields","red basket", minute=ws.minutes)
    chip = objects.make(ws.store,"south_fields","yellow tile", minute=ws.minutes)
reader.act_ruling={"sense":"yes","works":"it holds"}
heavy_line="I stand the oak log upright against the red basket."
heavy=play(heavy_line)
assert "cannot move" in heavy and not ws.store.load_entity(log.ref).data.get("placement"), heavy
with ws.operation("test", "hidden tile"):
    objects.change(ws.store,chip,"hidden",ws.minutes)
reader.act_ruling=needs("yellow tile")
hidden=play("I place the yellow tile flat against the red basket, to mark the spot.")
assert ws.store.load_entity(chip.ref).state == "hidden" and not objects.find(objects.here(ws.store,"south_fields"), "yellow tile"), hidden
with ws.operation("test", "the tile was subsequently uncovered"):
    objects.change(ws.store,chip,"here",ws.minutes)
reader.act_ruling={"sense":"cost","works":"it holds","stakes":{"check":"athletics","hard":"fair"}}
with patch.object(checks, "roll", return_value=("failure", 0)):
    failure=play("I prop the yellow tile upright against the red basket.")
assert not ws.store.load_entity(chip.ref).data.get("placement") and "does not stay" in failure, failure
reader.act_ruling={"sense":"yes","works":"it holds"}
play("I position the yellow tile upright beside the red basket.")
assert ws.store.load_entity(chip.ref).data["placement"]["anchor"] == crate.ref
with ws.operation("test", "someone takes and returns the basket"):
    assert not objects.take(ws.store,crate,ws.acting,ws.minutes)
    objects.drop(ws.store,crate,"south_fields",ws.minutes)
assert not ws.store.load_entity(chip.ref).data.get("placement")
later = ws.minutes + (objects.O["fade_days"] + 1) * 1440
assert not any(e.ref == stone.ref for e in objects.here(ws.store, "south_fields", later))
with ws.operation("test", "away from the landmark"):
    ws.enter("parth")
assert markers.inspection(ws, ws.acting, "What did I leave here?") == "You find no such marker here."
if root := os.environ.get("MERAVIA_SCENE_EVIDENCE"):
    (Path(root) / "c151-controls.txt").write_text("\n\n".join(["> "+original,reply,"> "+heavy_line,heavy]),encoding="utf-8")
game.close()
print("PASS normal placement, observation after reopening, and removal")
