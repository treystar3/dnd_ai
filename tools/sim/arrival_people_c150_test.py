"""An arrival gives a real person to the player who follows their activity."""
import json
import os
from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, ".")
import simlib
from engine import regard, routines


class Reader(simlib.Stub):
    def chat(self, **kwargs):
        if kwargs["format"].get("title") in ("NPCReply", "NPCSpeech"):
            self.last_speaker = kwargs["messages"][-1]["content"]
        return super().chat(**kwargs)

    def a_Narration(self, request, kwargs):
        if getattr(self, "invent_first", False) and ("looks closely" in request or "was rejected" in request):
            if "another pair" not in request.lower() and not getattr(self, "tried_group", False):
                self.tried_group = True
                return {"text":"Along the road, another pair of locals carry bundles of wood toward a door."}
            return {"text":"The wanderer turns the boot over and gives it a shake."}
        if "ADDRESSABLE ARRIVAL" in request:
            fact = request.split("ADDRESSABLE ARRIVAL: ", 1)[1].split("\n")[0].split(" | ")
            if len(fact) == 2:
                return {"text": f"Across the wet street, {fact[0]} is {fact[1]}."}
        return super().a_Narration(request, kwargs)


reader = Reader("warrior", 8)
routines.R["arrival_visits"]["enabled"] = True
simlib.install(reader)
shown = simlib.quiet_console()
from ui import console
console.put("npc_says", lambda speaker, speech, gesture="": shown.append(("speech", f'{speaker}: "{speech}"')))
console.put("dialogue", lambda before, speaker, speech, after: shown.append(
    ("speech", " ".join(x for x in (before, f'{speaker}: "{speech}"', after) if x))))
game = simlib.campaign("arrival_people_c150_test", seed=8, minutes=634, location="south_fields")
ws = game.scene
ws.enter("south_fields")
reader.plan = [{"kind": "move", "destination": "parth"}]
walk = "I take the track to Parth."
ws.play(walk)
from engine import truth
locals_here = [p for p in truth.scene_of(ws).present_people() if p.kind == "npc"]
assert locals_here and any(p.doing in line for p in locals_here for kind, line in shown if kind == "narrate"), (locals_here, shown)
person = next(p for p in locals_here if any(p.doing in line for kind, line in shown if kind == "narrate"))
travel_page = [line for kind, line in shown if kind == "narrate"]
recipient_id = person.id
game.close()
game = simlib.campaign("arrival_people_c150_test", fresh=False)
ws = game.scene
ws.restore("parth")
reader.plan = [{"kind": "talk", "target": "an_unknown_bystander", "speech": "Were you in the fields this morning?"}]
ask = f'I ask the person {person.doing}, "Were you in the fields this morning?"'
shown.clear()
ws.play(ask)
assert regard.of(ws.store.load_npc(recipient_id), ws.acting).met, (person, shown)
assert not ws.pending_clarify
if root := os.environ.get("MERAVIA_SCENE_EVIDENCE"):
    path = Path(root)
    (path / "c150-player.txt").write_text("\n\n".join(["> " + walk, *travel_page, "> " + ask,
                                           *[line for _, line in shown]]), encoding="utf-8")
    (path / "c150-state.json").write_text(json.dumps({"source":"stub", "person":recipient_id, "activity":person.doing,
        "met":True,"place":ws.player_of(ws.acting).location}, indent=2), encoding="utf-8")
from engine import arrival_people
here = arrival_people.resolve(ws, ws.acting)
reader.plan = [{"kind":"talk", "target":person.id,"speech":"What did you find inside it?"}]
ws.play('I ask the person shaking their boot, "What did you find inside it?"')
assert 'THEY SAY: "What did you find inside it?"' in reader.last_speaker
assert "THE THING THEY ARE ASKING ABOUT: the boot" in reader.last_speaker
assert ws.convo[-2][1] == "What did you find inside it?"
netter = SimpleNamespace(id="fisher", gender="female", activity="mending a net")
crew = SimpleNamespace(present=[netter])
address = 'I ask the woman mending her net, "Was anything caught in it?"'
assert "the net." in arrival_people.question_focus(crew, netter, address, "Was anything caught in it?")
assert not arrival_people.question_focus(crew, netter, address, "I brought a bag. What was inside it?")
assert not arrival_people.question_focus(crew, netter, address, "Is the basket inside it?")
other = SimpleNamespace(id="another", gender="male", activity="mending a net")
crew.present.append(other)
assert not arrival_people.question_focus(crew, other, address, "Was anything caught in it?")
assert not arrival_people.question_focus(crew, netter, address.replace("woman", "person"), "Was anything caught in it?")
netter.activity = "playing dice by the hearth"
assert not arrival_people.question_focus(crew, netter, "I ask the woman playing dice by the hearth,", "What is in it?")
reader.invent_first = True
routines.R["arrival_visits"]["check_mode"] = "retry"
reader.plan = [{"kind":"look"}]
shown.clear()
ws.play("I notice the person shaking out a boot.")
assert reader.tried_group and any("gives it a shake" in line for kind, line in shown if kind == "narrate"), shown
assert all("another pair" not in line for kind, line in shown if kind == "narrate")
assert here.check(SimpleNamespace(text="Two watchmen stand in the doorway."))[1]
assert not here.check(SimpleNamespace(text="A watchman's old coat hangs by the door."))[1]
assert not arrival_people.addressed(ws, f'I ask the innkeeper, "Do you remember the person {person.doing}?"')
until = next(until for who, until, place in ws.visitors if who == person.id)
with ws.operation("test", "passing through a neighbouring place"):
    ws.enter("trading_square")
    assert not any(n.id == person.id for n in ws.present)
    ws.enter("parth")
    assert any(n.id == person.id for n in ws.present)
    ws.advance(until - ws.minutes)
assert all(n.id != person.id for n in ws.present) and ws.store.load_npc(person.id).gone
with ws.operation("test", "return after the visit"):
    arrival_people.resolve(ws, ws.acting)
assert not any(n.id == person.id for n in ws.present)
with ws.operation("test", "an occupied inn"):
    ws.enter("tilted_plough")
    actual = {n.label(ws.acting) for n in ws.present}
    chosen = arrival_people.resolve(ws, ws.acting)
assert chosen.label in actual and not ws.store.npc_exists("arrival:tilted_plough")
with ws.operation("test", "no people in the wild"):
    ws.enter("south_fields")
    empty = arrival_people.resolve(ws, ws.acting)
assert not empty.label and not ws.store.npc_exists("arrival:south_fields")
game.close()
print("PASS a shown activity addresses the same saved person after reopening")
