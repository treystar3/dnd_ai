"""(c125) A listening turn answers each question from what its viewer actually heard or observed."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from core.interrupts import Interrupt
from engine import actor, arcs, ledger, observation_answers, quests
from llm.gateway import LLMError
from llm.observation_reading import ObservedCampIntent
from ui import console

stub = simlib.Stub("ranger", 125)
simlib.install(stub)
shown = simlib.quiet_console()
console.put("npc_says", lambda name, line, *args: shown.append(("speech", (name, line))))
game = simlib.campaign("observation_camp_c125", cls="ranger", seed=61, location="greywood")
w = game.scene
w.opening()
quest = quests._quest("missing", "F", "Find the smuggler's camp", w.minutes, hall="guild_house", template="smuggling_ring")
quest["id"] = "listen"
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
sound = "What are the guards saying?"
gap = "Is the gap beside the wagon clear?"
questions = [
    dict(source=sound, subject="the guards", referent="camp", property="speech", sense="hearing", time="current"),
    dict(source=gap, subject="the gap beside the wagon", referent="other", property="other", sense="sight", time="current"),
]
observe = dict(kind="shadow", method=[], attention="speech", movement="hold", questions=questions)


def play(line, reading, degree="success"):
    shown.clear()
    with (patch.object(observation_answers, "mode", return_value="engine"), patch.object(stub, "a_CampIntent", return_value=reading),
          patch.object(stub, "a_ObservedCampIntent", return_value=reading, create=True),
          patch.object(w, "camp_roll", return_value=degree)):
        w.play(line)
    with actor.bind(actor.actor_of(w)):
        return list(ledger.last())


def narrations():
    return " ".join(text for kind, text in shown if kind == "narrate").lower()


play("I creep closer and stay out of sight.", dict(kind="close_in", movement="closer", attention="activity"))
assert w.approach_to(w.acting, group)["close"]
w = game.reopen()
stub.remark_extra = {"speech": "I'm keeping watch."}
stub.canon = lambda _: {"verdict": "same", "which": 1}
rows = play(sound + " " + gap, observe)
assert "wagon" in narrations(), "the real camp turn lost the second observation when a guard spoke"
heard = [r for r in rows if r.get("overheard")]
assert len(heard) == 1 and heard[0]["overheard"] == "I'm keeping watch." and heard[0]["of"] == w.acting
assert [value for kind, value in shown if kind == "speech"] == [(heard[0]["speaker"], heard[0]["overheard"])]
assert "keeping watch" not in narrations(), "the narrator repeated a guard's separate utterance"
assert not w.combat and w.approach_to(w.acting, group)["close"]
rows = play(sound + " " + gap, {**observe, "target": "smuggler 1, smuggler 2, the wagon opening"})
assert len([r for r in rows if r.get("overheard")]) == 1, "a suggested list of targets disabled an authorized group observation"
record = next(op for op in w.store.load_operations()["ops"] if op["id"] == heard[0]["op"])
assert record["kind"] == "remark" and record["actor"] == w.acting
w = game.reopen()
assert w.approach_to(w.acting, group)["close"] and any("keeping watch" in page for page in w.store.load_story()[0])

other = "What is the ferryman saying?"
two = [questions[0], dict(source=other, subject="the ferryman", referent="camp", scope="individual",
                          property="speech", sense="hearing", time="current")]
rows = play(f"{sound} {other}", {**observe, "questions": two})
assert "ferryman" in narrations(), "one anonymous guard's words were credited to a different listener's subject"
assert len([r for r in rows if r.get("overheard")]) == 1

game.crash_after_commit("remark")
try:
    play(sound + " " + gap, observe)
    raise AssertionError("the committed but undisplayed remark was not interrupted")
except Interrupt:
    pass
shown.clear()
w = game.reopen()
assert len([value for kind, value in shown if kind == "speech"]) == 1 and "wagon" in narrations()
assert not w.store.unshown() and w.approach_to(w.acting, group)["close"]

before = list(shown)
with patch.object(w, "camp_words", side_effect=AssertionError("the wrong viewer was offered a private utterance")):
    w.camp_answer("another-viewer", group, (), None, None)
assert shown == before

stub.remark_extra = {"speech": "I am on watch. The boat is here."}
stub.canon = lambda _: {"verdict": "same", "which": 0}
rows = play(sound + " " + gap, observe)
assert not any(k == "speech" for k, _ in shown) and not any(r.get("overheard") for r in rows)
assert "boat" not in str(w.store.load_story()) and "words" in narrations()

stub.remark_extra = {"speech": "The wagons leave at dawn."}
stub.canon = lambda _: {"verdict": "new", "which": 0}
rows = play(sound + " " + gap, observe)
assert not any(k == "speech" for k, _ in shown) and not any(r.get("overheard") for r in rows)
assert "words" in narrations() and "wagon" in narrations()
assert "at dawn" not in str(w.store.load_story()) and not w.combat
with patch("scenes.camp_actions.generate", side_effect=[ObservedCampIntent(**observe), LLMError("private failure")]):
    rows = play(sound + " " + gap, observe)
assert not any(k == "speech" for k, _ in shown) and not any(r.get("overheard") for r in rows)
assert "words" in narrations() and "wagon" in narrations() and "private failure" not in narrations()
data, arc, node = w.camp_ctx()
guards = node["camp"]["guards"]
for guard in guards:
    guard["state"] = "down"
w.store.save_arcs(data)
with (patch("engine.encounters.resting", return_value=False),
      patch.object(w, "camp_words", side_effect=AssertionError("the leader must not speak for the missing guards"))):
    rows = play(sound + " " + gap, observe)
assert "words" in narrations() and "wagon" in narrations() and not any(r.get("overheard") for r in rows)
calls = stub.calls.get("NPCRemark", 0)
play("I back away quietly.", dict(kind="withdraw", movement="away"))
assert not w.approach_to(w.acting, group).get("close")
rows = play(sound + " " + gap, observe)
assert stub.calls.get("NPCRemark", 0) == calls and not any(r.get("overheard") for r in rows)
assert "words" in narrations() and "wagon" in narrations()
before = w.camp_ctx()[2]["camp"]["alert"]
with patch.object(w, "narrate", side_effect=AssertionError("an unprotected second narrator can invent answers after detection")):
    rows = play(sound + " " + gap, observe, degree="partial")
assert w.camp_ctx()[2]["camp"]["alert"] > before and not any(r.get("overheard") for r in rows)
assert "wary" in narrations() and "wagon" in narrations()
with patch.object(w, "narrate", side_effect=AssertionError("a tactical survey must not guess at the wagon")):
    rows = play(gap, dict(kind="scout", movement="hold", attention="layout", questions=[questions[1]]))
assert w.camp_ctx()[2]["camp"]["scouted"] and "wagon" in narrations() and not any(r.get("overheard") for r in rows)
rows = play(gap, dict(kind="scout", movement="hold", attention="layout", questions=[questions[1]]))
assert "wagon" in narrations(), "the already completed survey must answer the question still at issue"
with patch.object(w, "narrate", side_effect=AssertionError("withdrawing cannot grant new knowledge about guards")):
    rows = play("I back away quietly. " + sound, dict(kind="withdraw", movement="away", questions=[questions[0]]))
assert "words" in narrations() and "withdraw" in narrations() and not any(r.get("overheard") for r in rows)
game.close()
print("ok   an overheard voice and a second question from camp cover", file=sys.__stdout__)
