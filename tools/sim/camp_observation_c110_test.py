"""(c110) What a scout tries from cover survives the reading, the clock and a reopened camp."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, arcs, features, ledger, quests
from ui import console

stub = simlib.Stub("ranger", 110)
simlib.install(stub)
shown = simlib.quiet_console()
console.put("npc_says", lambda speaker, speech, *args: shown.append(("say", speech)))
game = simlib.campaign("camp_observation_c110", cls="ranger", seed=61, location="greywood")
w = game.scene
w.opening()
quest = quests._quest("missing", "F", "Find the smuggler's camp", w.minutes, hall="guild_house", template="smuggling_ring")
quest["id"] = "observation"
arc = arcs.build(w.world, w.store, quest,
                 "guild_house", 1, "arc", "fixture", w.minutes, 61)
arc["story"] = w.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
quest["arc"] = arc["id"]
w.player_of(w.acting).quests.append(quest)
w.store.save_player(w.player_of(w.acting), w.acting)
node = next(n for n in arc["nodes"] if n["kind"] in ("lair", "boss"))
for step in arc["nodes"]:
    if step == node:
        break
    arcs.complete_node(arc, step["id"])
data = w.arc_data()
data["arcs"].append(arc)
w.store.save_arcs(data)
w.enter(node["place"])
w.arc_arrival()
group = f"{arc['id']}/{node['id']}"

def act(line, reading):
    shown.clear()
    with patch.object(stub, "a_CampIntent", return_value=reading), patch.object(w, "camp_roll", return_value="success") as roll:
        w.play(line)
    return roll

# The live camp read a tactical survey from cover, then misread movement timed to a quiet moment as waiting for sleep.
scout = {"kind": "scout", "method": ["cover", "patience"], "attention": "layout", "movement": "hold"}
assert act("I listen to their footfalls to find a gap in the picket.", scout).called
camp = w.camp_ctx()[2]["camp"]
assert camp["scouted"] and camp["edge"]
before = w.minutes
assert not act("I patiently count the same guards again.", scout).called
assert w.minutes == before, "a declined observation spent two hours before deciding the camp was already scouted"

with w.operation("test", "known camp approach"):
    post = features.register(w, node["place"], "the timber platform", "ruin", "A platform by the edge of the camp.",
                             "known", "authored", extra={"holds": "none"})
move = {"kind": "await_rest", "method": ["patience"], "movement": "closer", "attention": "activity", "target": post.ref}
roll = act("When the footsteps fade, I slip through the gap to the timber platform and stay out of sight.", move)
assert roll.called and roll.call_args.args[2] == "close_in"
assert w.player_of(w.acting).spot == post.ref and w.approach_to(w.acting, group)["close"]
with actor.bind(actor.actor_of(w)):
    observation = next(row for row in ledger.last() if row.get("observation") == "close_in")
assert observation.get("spot") == post.ref, "the observed relative distance must be tied to the actual endpoint"
w = game.reopen()
assert w.approach_to(w.acting, group)["close"] and w.player_of(w.acting).spot == post.ref

# A new sound near a watched group is not the tactical survey that was already resolved.
listen = {"kind": "scout", "method": ["darkness", "patience"], "movement": "hold", "attention": "speech"}
before = w.minutes
stub.remark_extra = {"speech": "I'm keeping watch."}
stub.canon = lambda _: {"verdict": "same", "which": 1}
roll = act("What can I hear the sentries saying? I stay where I am.", listen)
assert roll.called and roll.call_args.args[2] == "shadow"
assert w.approach_to(w.acting, group)["close"] and w.minutes - before < 120
assert not w.combat and w.camp_ctx()[2]["camp"]["alert"] == 0
assert not any("learned what you can" in str(entry) for entry in shown)
assert ("say", "I'm keeping watch.") in shown, "a close listener heard no actual incidental words from an awake human guard"
assert w.store.load_story()[1].get("speech") == "I'm keeping watch.", "the overheard line was missing from the game's last displayed passage"
stub.remark_extra = {"speech": "The wagons leave at dawn."}
stub.canon = lambda _: {"verdict": "new", "which": 0}
act("Can I make out the guard's words?", listen)
assert ("say", "The wagons leave at dawn.") not in shown, "the speaker invented a time and plan"
calls = stub.calls.get("NPCRemark", 0)
act("I listen for words from someone asleep.", {**listen, "target": "sleepers"})
assert stub.calls.get("NPCRemark", 0) == calls and not any(k == "say" for k, _ in shown)

# At a distance the same request for speech does not bring the character closer or start a fight.
act("I back away from the picket.", {"kind": "withdraw"})
roll = act("I listen from my hiding place to the voices further in.", listen)
assert roll.called and not w.approach_to(w.acting, group)["close"] and not w.combat
assert stub.calls.get("NPCRemark", 0) == calls and not any(k == "say" for k, _ in shown)
empty_watch = {**camp, "guards": [{**guard, "state": "down"} for guard in camp["guards"]]}
assert w.camp_voice(empty_watch, "", asleep=True) is None
assert w.camp_voice(empty_watch, "leader", asleep=False)[0] == camp["leader"]["name"]
animal = {**camp, "leader": {**camp["leader"], "creature": "wolf"}, "guards": [{"creature": "wolf", "name": "wolf", "state": "up"}]}
assert w.camp_voice(animal, "", asleep=False) is None
game.close()
print("ok   camp observation from cover", file=sys.__stdout__)
