"""A position can only be changed by a current instruction to change it."""
import sys
sys.path.insert(0, ".")
import simlib
from engine import objects

class Reader(simlib.Stub):
    def a_Narration(self, request, kwargs):
        typed = next((line for line in request.splitlines() if line.startswith("PLAYER'S WORDS")), "")
        if "if the rain starts" in typed.lower():
            return {"text":"You plant the tile upright in the earth."}
        if "clouds" in typed.lower():
            return {"text":"The clouds hang low over the field."}
        return super().a_Narration(request, kwargs)


reader = Reader("warrior", 9)
simlib.install(reader)
shown = simlib.quiet_console()
game = simlib.campaign("marker_authority_c151_test", location="south_fields")
ws = game.scene
ws.enter("south_fields")
objects.O["marker_relations"] = True
with ws.operation("test", "a potter's shard"):
    shard = objects.make(ws.store, "south_fields", "blue shard", minute=ws.minutes)
reader.act_ruling = {"sense":"yes", "works":"the shard marks the spot"}
failed = []
base = "set the blue shard upright beside the low stone wall"
for line in (
        "I " + base + ", but only after the rain stops.",
        "I " + base + "?",
        "Should I " + base + "?",
        "I do not " + base + ".",
        "If the watchman leaves, I " + base + ".",
        "I might " + base + " tomorrow.",
        "The potter will " + base + ".",
        "The potter sets the blue shard upright beside the low stone wall.",
        "She placed the blue shard upright beside the low stone wall.",
        "I remember laying the blue shard upright beside the low stone wall.",
        "Before the sun sets, I put the blue shard beside the low stone wall to find it again.",
        'I read the inscription, "' + base.capitalize() + '."',
        "I " + base + ", provided my guide agrees.",
        "I " + base + " after nightfall.",
        "I " + base + ", unless the river rises.",
):
    reader.plan = [{"kind":"other","summary":"place shard", "mark":"the shard was set beside the wall"}]
    shown.clear()
    ws.play(line)
    if (ws.store.load_entity(shard.ref).data.get("placement") or ws.store.load_place("south_fields").marks
            or any("marks the spot" in line for _, line in shown) or ws.last_crash):
        failed.append((line, list(shown)))
    with ws.operation("test", "reset the independent case"):
        obj = ws.store.load_entity(shard.ref)
        obj.data.pop("placement",None)
        ws.store.save_entity(obj)
        st = ws.store.load_place("south_fields")
        st.marks = []
        ws.store.save_place(st)
promise = "If the rain starts, I will set the green tile upright beside the low stone wall."
reader.plan = [{"kind":"look"}]
shown.clear()
ws.play(promise)
if not any("no such marker" in line.lower() for _, line in shown) or any("plant the tile" in line for _, line in shown):
    failed.append(("uncommitted look", list(shown)))
reader.plan = [{"kind":"other","summary":"set the tile"}, {"kind":"look","seek":"clouds"}]
shown.clear()
ws.play(promise + " I look at the clouds.")
if not any("clouds hang low" in line.lower() for _, line in shown) or any("plant the tile" in line for _, line in shown):
    failed.append(("independent observation", list(shown)))
reader.plan = [{"kind":"other","summary":"place shard"}]
ws.play("I " + base + ".")
assert ws.store.load_entity(shard.ref).data.get("placement")
reader.plan = [{"kind":"look"}]
shown.clear()
ws.play('I read, "If the rain starts, I will set the blue shard flat beside the wall."')
if not any("blue shard rests upright" in line.lower() for _, line in shown):
    failed.append(("existing placement before a quoted proposal", list(shown)))
reader.plan = [{"kind":"search","seek":"marker"}]
shown.clear()
ws.play("I look for the marker.")
if not any("blue shard rests upright" in line.lower() for _, line in shown):
    failed.append(("bare lookup",list(shown)))
shown.clear()
ws.play("I look for markers.")
if not any("blue shard rests upright" in line.lower() for _, line in shown):
    failed.append(("plural lookup", list(shown)))
shown.clear()
reader.plan = [{"kind":"pick_up","item":"blue shard"}]
ws.play("I pick up the blue shard I set upright beside the wall.")
if ws.store.load_entity(shard.ref).owner != ws.acting:
    failed.append(("pickup by earlier placement", list(shown)))
game.close()
assert not failed, failed
print("PASS a bare marker is seen and only a current instruction changes the world")
