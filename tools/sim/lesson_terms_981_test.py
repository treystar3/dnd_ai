"""(f981) An ability's lesson is shown at the price and time it is charged. With Spell Scholar the menu quoted the full price, and the
menu, the offer and the narrator the full hours, while half of them passed (f952 mended the same for tutoring).
Held here: menu, offer, coin, clock and narrator agree, with the perk and without, for an ability and for a trait; with no perk every
line reads as it did.
Run: python tools/sim/lesson_terms_981_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
import random
from engine import clock, lessons, money
from llm.contracts import ActionIntent as A, LessonNames
from npc.models import NPC
from scenes import lesson_ask
from scenes.training_actions import T
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("lesson_terms_981_test", seed=8, location="trading_square", minutes=240)
ws = g.scene
c = ws.player.character
ws.player.guild_rank = "F"
teacher = NPC(id="teacher_981", name="Hallam Vey", people="human", role="guild_instructor", location=ws.player.location)
ws.instructor_here = lambda: teacher
ws.ability_slots = ws.passive_slots = lambda: 99
PERKS = {}
console.put("show_lessons", lambda *a, **k: None)
ws.has = PERKS.get
TOLD = []
ws.narrate = lambda event, text="", **k: TOLD.append(str(event))
rule = T["abilities"]
FULL = ws.fee(rule["base_fee"] + rule["fee_per_level"] * c.level)
HOURS = f"{rule['hours']} hours"
c.coins = 10 ** 6


def notes(fn):
    shown.clear()
    fn()
    return [t for k, t in shown if k == "note"]


def lesson(passive):
    want = lessons.Want("passive" if passive else "ability", "", "", "x")
    slot = lessons.plan(c, want, random.Random(9), can_active=not passive, can_passive=passive)[:1]
    ws.learn_options = lesson_ask.write(c, "x", slot)
    pick, coins, then = ws.learn_options[0], c.coins, ws.minutes
    TOLD.clear()
    ws.on_learn_ability(A(kind="learn_ability", item="1"), "I learn 1.")
    held = c.passives if passive else c.actives
    assert pick in held, (pick.name, shown[-3:])
    held.remove(pick)
    return coins - c.coins, ws.minutes - then, " ".join(TOLD)


def offer(kinds):
    """The offer's last line when these kinds of lesson are on it."""
    made = []
    for passive in kinds:
        want = lessons.Want("passive" if passive else "ability", "", "", "x")
        made += lesson_ask.write(c, "x", lessons.plan(c, want, random.Random(9), can_active=not passive, can_passive=passive)[:1])
    real, lesson_ask.write = lesson_ask.write, lambda *a, **k: made
    try:
        return notes(lambda: ws.offer_abilities(teacher, "teach me"))[-1]
    finally:
        lesson_ask.write = real


menu = lambda: next(n for n in notes(ws.show_training) if "a new ability" in n)
line = menu()
check("no perk: the menu reads as it did", line.startswith(f"  a new ability or passive trait: {money.words(FULL)}, {HOURS} (you hold"), line)
line = offer((False, True))
check("no perk: the offer reads as it did", line == f"Learning one costs {money.words(FULL)} and {HOURS}. Say which you'll learn.", line)
for passive in (False, True):
    paid, passed, told = lesson(passive)
    check(f"no perk: {'a trait' if passive else 'an ability'} takes what is shown", (paid, passed) == (FULL, rule["hours"] * 60) and f"spends {HOURS} learning" in told,
          (paid, passed, told))

PERKS["spell_scholar"] = 25
paid, passed, told = lesson(False)
cost, time = money.words(paid), clock.describe_duration(passed)
check("the perk: an ability costs less and takes half", paid < FULL and passed == rule["hours"] * 30, (paid, passed))
check("...the narrator is told the time that passed", f"spends {time} learning" in told, told)
line = menu()
check("...the menu shows both prices and times", f"a new ability: {cost}, {time}; a passive trait: {money.words(FULL)}, {HOURS} (you" in line, line)
line = offer((False, False))
check("...an offer of abilities shows theirs", line.startswith(f"Learning one costs {cost} and {time}."), line)
line = offer((False, True))
check("...a mixed offer shows both", line.startswith(f"An ability costs {cost} and {time}, a trait {money.words(FULL)} and {HOURS}."), line)
line = offer((True,))
check("...an offer of traits shows the full terms", line.startswith(f"Learning one costs {money.words(FULL)} and {HOURS}."), line)
paid, passed, told = lesson(True)
check("...and a trait is charged them", (paid, passed) == (FULL, rule["hours"] * 60) and f"spends {HOURS} learning" in told, (paid, passed, told))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
