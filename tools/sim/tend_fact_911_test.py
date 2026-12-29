"""(f911) Every outcome of a heal asked of a companion reaches their line: what came of it is in what they speak from, as
this turn's doing, whichever way the line came in; and when no line can be written, no stock one denies it."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import pools
from llm.contracts import ActionIntent
from llm.gateway import LLMError

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


reader = simlib.Stub("warrior", 8)
reader.prompts = []
simlib.install(reader)
shown = simlib.quiet_console()

calls = []
LINES = ["Hold still while I look.", "The salve is in my pack somewhere.", "Rain again by dusk, I would say.", "Mind the step behind you.",
         "Bread first, then talk of wounds.", "Hand me that cloth.", "Quiet now, the road is long.", "Lanterns need trimming before dark.",
         "Give it a day.", "I keep my own counsel on that.", "Chew slowly, it helps.", "North wind tonight."]
def speak(prompt):
    reader.prompts.append(prompt)
    calls.append(1)
    if reader.fail:
        raise LLMError("model down")
    return dict(speech=LINES[len(calls) % len(LINES)], gesture="", remember="", impression="")
reader.companion, reader.fail = speak, False

game = simlib.campaign("tend_fact_911", seed=8, minutes=600, location="tilted_plough")
scene = game.scene
scene.enter("tilted_plough")
player = scene.player_of(scene.acting)
healer = dict(id="h01", name="Mara Quill", role="priest", level=4, permanent=True, active=True, pronoun="she")
fighter = dict(id="h02", name="Tobe Ash", role="fighter", level=4, permanent=True, active=True, pronoun="he")
player.party = [healer, fighter]
player.party_mode = "with"
game.store.save_player(player)
top = pools.maximum(player.character, "health")
LINE = "Mara, can you heal me back to full health?"
now = lambda: pools.current(player.character, "health")


def run(say, health, how=None, fail=False):
    """Ask once; return health before, the clock before and how many lines were spoken."""
    player.character.health = float(health)
    reader.prompts.clear(); shown.clear()
    reader.fail = fail
    before, clock = now(), scene.minutes
    with patch.object(scene, "companion_show") as show:
        (how or (lambda: scene.hire_turn(say)))()
    reader.fail = False
    return before, clock, show.call_count


def facts(label, expect, restored, say=LINE, health=None, **kw):
    before, clock, spoken = run(say, top if health is None else health, **kw)
    check(f"{label}: the fact is in what she speaks from", bool(reader.prompts) and expect in reader.prompts[0], reader.prompts[:1])
    check(f"{label}: told once, as what is so now, never as a past visit's", reader.prompts[0].count(expect) == 1
          and expect in reader.prompts[0].split("RIGHT NOW")[1].split("YOU ARE TALKING WITH")[0] and "reviously" not in reader.prompts[0], reader.prompts[:1])
    check(f"{label}: health {'rose' if restored else 'did not rise'}", (now() > before) == restored)
    return before, clock, spoken


facts("full health", "needed no treatment", False)
healer.pop("tended_at", None)
_, clock, _ = facts("a real treatment", "restored", True, health=top / 2)
check("a real treatment: tended once, the clock moved once", healer.get("tended_at") is not None and 10 <= scene.minutes - clock < 20,
      (scene.minutes - clock, healer.get("tended_at")))
tended = healer["tended_at"]
facts("too soon", "too soon", False, health=top / 2)
check("too soon: no second treatment", healer["tended_at"] == tended)

facts("a fighter asked to heal", "could not provide", False, health=top / 2, say="Tobe, heal me.")

healer.pop("tended_at", None)
before, clock, spoken = run(LINE, top / 2, fail=True)
check("model failure: the heal stands", now() > before and healer.get("tended_at") is not None)
check("model failure: its note shows", any("sees to your wounds" in t for k, t in shown if k == "note"), shown)
check("model failure: no line is spoken", spoken == 0)
check("model failure: the turn is not rolled back", scene.minutes > clock and scene.hire_by_id("hire:h01") is not None)

healer.pop("tended_at", None)
step = ActionIntent(kind="talk", target="hire:h01")
before, clock, spoken = run("", top / 2, how=lambda: scene.on_talk(step, "Could you see to my wounds please?"))
check("talk step: tended once, its fact reaches the line",
      now() > before and 10 <= scene.minutes - clock < 20 and bool(reader.prompts) and "restored" in reader.prompts[0],
      (scene.minutes - clock, reader.prompts[:1]))

healer.pop("tended_at", None)
for words in ("Mara, fix me up.", "Mara, could you see to me?", "When you have a moment, heal me, Mara."):       # (f1064) asked of the player whole
    healer.pop("tended_at", None)
    before, _, _ = run(words, top / 2)
    check(f"a heal ask: {words!r} is tended, and she is told", now() > before and "restored" in reader.prompts[0], reader.prompts[:1])
healer.pop("tended_at", None)
for words in ("Mara, look at my map.", "Mara, can you see to the horses?", "Mara, where did you learn your prayers?",
              "Mara, who taught you to treat burns?", "Mara, how do you mend a broken leg?"):                       # (f1064) asked about healing, not for it
    before, _, _ = run(words, top / 2)
    check(f"not a heal ask: {words!r} tends nothing", now() == before and not healer.get("tended_at")
          and "treatment took place" not in " ".join(reader.prompts), reader.prompts)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
