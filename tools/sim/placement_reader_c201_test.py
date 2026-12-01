"""A physical reading binds the actor's words to distinct public supports and the item they chose (c201)."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
from scenes import placement_reading as reader


view = dict(items=[dict(key="item1", name="birch tally", custody="carried", position="in your hand", owner="PRIVATE")],
            supports=[dict(key="support1", name="lift gate", motion="lift", moving_name="lift panel", frame_name="fixed surround", position="closed"),
                      dict(key="support2", name="stone plinth", motion="fixed", moving_name="", frame_name="", position="")],
            witnesses=["PRIVATE"])


def proposal(action, method, item="", support="", frame="", position="", relation="none"):
    return reader.PlacementReading(action=action, authority="self", method_words=method, item_words=item,
                                   support_words=support, frame_words=frame, position_words=position, relation=relation)


line = "I tuck my birch tally between the lift panel and its fixed surround."
pinch = proposal("place", "tuck", "birch tally", "lift panel", "fixed surround", "between", "pinched")
fixed = proposal("place", "Rest", "tally", "stone plinth", position="on", relation="fixed")
for words, wire, expected in [
        (line, pinch, ("place", "item1", "support1", "pinched")),
        (line[:-1] + " so it falls when the gate opens.", pinch, ("place", "item1", "support1", "pinched")),
        (line[:-1] + " so it drops if anybody opens the gate.", pinch.model_copy(update={
            "consequence": "falls_on_open", "purpose_words": "so it drops if anybody opens the gate"}),
         ("place", "item1", "support1", "pinched")),
        ("Rest the tally flat on the stone plinth beside the gate.", fixed, ("place", "item1", "support2", "fixed")),
        ("Rest the tally on its fixed surround.", fixed.model_copy(update={"support_words": "fixed surround"}),
         ("place", "item1", "support1", "fixed")),
        ("I pick up the tally from the ground below the gate.", proposal("take", "pick up", "tally", "gate", position="ground below", relation="floor"), ("take", "item1", "support1", "floor")),
        ("Inspect my tally.", proposal("inspect", "Inspect", "tally"), ("inspect", "item1", "", "none")),
        ("I ease the lift gate open.", proposal("open", "ease", support="lift gate", position="open"), ("open", "", "support1", "none"))]:
    assert reader.validate(words, view, wire) == dict(zip(("action", "item", "support", "relation"), expected)), words

open_gate = proposal("open", "open", support="lift gate")
assert reader.validate("I gently open the lift gate.", view, open_gate)["action"] == "open"
for qualifier in ("supposedly", "merely hypothetically", "allegedly"):
    assert reader.validate(f"I {qualifier} open the lift gate.", view, open_gate) is None, qualifier

for words, wire in [
        ("Please tell Mira to tuck my birch tally between the lift panel and its fixed surround.", pinch),
        ("If nobody is looking, I tuck my birch tally between the lift panel and its fixed surround.", pinch),
        (line + " Then lock the lift gate.", pinch),
        (line[:-1] + " so it will unlock the gate when the gate opens.", pinch),
        (line[:-1] + " so it can fall when the unrelated case opens.", pinch),
        (line[:-1] + " so it falls when the gate opens and burns the surround.", pinch),
        (line[:-1] + " so it falls when the gate opens?", pinch),
        (line[:-1] + " so it falls when the gate opens.", pinch.model_copy(update={"consequence": "stays_on_open"})),
        (line.replace("tuck", "do not tuck"), pinch),
        (line.replace("birch tally", "receipt under the birch tally"), pinch),
        (line.replace("between", "next to"), pinch.model_copy(update={"position_words":"next to"})),
        (line.replace("its fixed surround", "my tin beside its fixed surround"), pinch),
        (line, pinch.model_copy(update={"relation":"moving"})),
        ("Rest the tally flat on the stone plinth beside the gate.", fixed.model_copy(update={"support_words":"gate", "relation":"moving"})),
        ("Rest the tally on the frame of the lift gate.", fixed.model_copy(update={"support_words":"gate", "relation":"moving"})),
        ("Rest the tally on the stone plinth beside the red buoy.", fixed),
        ("Rest the tally on the stone plinth after you lift the gate.", fixed),
        ("Take the tally from inside the gate.", proposal("take", "Take", "tally", "gate", position="inside", relation="floor")),
        ("Take the tally from the floor beside the gate.", proposal("take", "Take", "tally", "gate", position="floor", relation="floor")),
        ("Taking the tally from the plinth might be wise.", proposal("take", "Taking", "tally", "plinth", position="from", relation="fixed")),
        ("My ally will inspect the tally.", proposal("inspect", "inspect", "tally")),
        ("Open the small box next to the gate.", proposal("open", "Open", support="gate")),
        ("Close the lift gate.", proposal("open", "Close", support="lift gate"))]:
    assert reader.validate(words, view, wire) is None, (words, wire)

rival = dict(view, items=view["items"] + [dict(key="item2", name="clay tally", custody="here", position="on the floor")])
assert reader.validate(line.replace("birch tally", "tally"), rival, pinch.model_copy(update={"item_words":"tally"})) is None
assert reader.validate(line, dict(view, items=[]), pinch) is None


def native(task, system, user, schema, **kwargs):
    assert task == "interpret_action" and kwargs["temperature"] == 0 and kwargs["retries"] == 0 and kwargs["outside"]
    assert "PRIVATE" not in user and json.loads(user)["source"] == line
    assert schema.model_json_schema()["properties"]["relation"]["enum"]
    doc = schema.model_json_schema()
    assert set(doc["required"]) == set(doc["properties"]), "the native model could omit its relation or evidence"
    return schema.model_validate(pinch.model_dump())


with patch.object(reader, "generate", side_effect=native) as gen:
    assert reader.read(line, view) == pinch and gen.call_count == 1
print("PASS source-witnessed physical reading and exact site bindings")
