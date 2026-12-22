"""(f952) A lesson's price and time are shown as they will be charged: the training menu's tutoring line, the coin taken, the minutes
the clock moves and the hours the narrator is told all read one function (scenes/training_actions.py tuition). Before this, the menu
quoted the base price and the full hours whatever the character held, and the narrator was told the full hours after meditative_study
halved the time that passed.
Held: with meditative_study the menu's time, the clock and the narrator agree; with arcane_tutor the menu's "from" price is the first
lesson's charge; with neither every number is as it was; a later lesson charges the base plus the per-session steps.
Run: python tools/sim/tuition_shown_952_test.py"""
import os
import sys
import tempfile
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
_scratch = tempfile.mkdtemp(prefix="tuition952_")
os.environ.setdefault("MERAVIA_SAVES", _scratch)
os.environ.setdefault("MERAVIA_LOGS", _scratch)
import simlib
stub = simlib.Stub("warrior", 2)
simlib.install(stub)
import ui.console as uc
NOTES, TOLD = [], []
uc.put("note", lambda m, *a, **k: NOTES.append(str(m)))
from engine import money
from llm.contracts import ActionIntent as A
from npc.models import NPC
from scenes.training_actions import T

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("tuition_shown_952_test", seed=8, location="trading_square", minutes=4 * 60)
ws = g.scene
c = ws.player.character
ws.player.guild_rank = "member"
teacher = NPC(id="teacher_952", name="Hallam Vey", people="human", role="guild_instructor", location=ws.player.location)
ws.instructor_here = lambda: teacher
ws.narrate = lambda event, text="": TOLD.append(str(event))
t = T["tutoring"]
SKILL = t["skills"][0]
PERKS = {}
ws.has = lambda mid: PERKS.get(mid)


def menu_line():
    NOTES.clear()
    ws.show_training()
    return next(n for n in NOTES if "tutoring in" in n)


def lesson():
    """One lesson in SKILL: (coins taken, minutes that passed, the menu line before it, what the narrator was told)."""
    line = menu_line()
    NOTES.clear(); TOLD.clear()
    coins, then = c.coins, ws.minutes
    ws.tutor(teacher, SKILL, f"I ask for a lesson in {SKILL}.")
    return coins - c.coins, ws.minutes - then, line, " ".join(TOLD)


c.coins = 10 ** 6
base = ws.fee(t["base_fee"])

# ---- neither perk: every number as it was
c.trained.pop(SKILL, None)
paid, mins, line, told = lesson()
check("no perk: the first lesson costs the base fee", paid == base, (paid, base))
check("no perk: the clock moves the full hours", mins == t["hours"] * 60, mins)
check("no perk: the menu line reads as it did", f"from {money.words(base)}, {t['hours']} hours, +{t['bonus']}% each time up to +{t['cap']}%" in line, line)
check("no perk: the narrator is told the whole hours", f"spends {t['hours']} hours learning" in told, told)

# ---- a later lesson: the base plus the per-session steps
c.trained[SKILL] = t["bonus"] * 3
paid, mins, line, told = lesson()
check("a later lesson charges the base plus the steps", paid == ws.fee(t["base_fee"] + t["fee_per_session"] * 3), (paid,))
check("...and the menu still says 'from' the first lesson's price", f"from {money.words(base)}," in line, line)

# ---- meditative_study: the time shown, passed and told agree
c.trained.pop(SKILL, None)
PERKS.clear(); PERKS["meditative_study"] = 0
paid, mins, line, told = lesson()
from engine import clock
words = clock.describe_duration(mins)
check("meditative_study: the time halves", mins == t["hours"] * 60 // 2, mins)
check("meditative_study: the menu names the time that will pass", f", {words}, +" in line, (words, line))
check("meditative_study: the narrator is told the time that passed", f"spends {words} learning" in told, (words, told))
check("meditative_study: the price is untouched", paid == base, (paid, base))

# ---- arcane_tutor: the "from" price is what the first lesson charges
c.trained.pop(SKILL, None)
PERKS.clear(); PERKS["arcane_tutor"] = 40
paid, mins, line, told = lesson()
check("arcane_tutor: the first lesson is cheaper than the base", paid < base, (paid, base))
check("arcane_tutor: the menu's 'from' price is what was charged", f"from {money.words(paid)}," in line, (paid, line))
check("arcane_tutor: the time is as it was", mins == t["hours"] * 60 and f", {t['hours']} hours, +" in line, (mins, line))

# ---- both together
c.trained.pop(SKILL, None)
PERKS["meditative_study"] = 0
paid, mins, line, told = lesson()
check("both: price and time shown are the ones charged", f"from {money.words(paid)}, {clock.describe_duration(mins)}, +" in line, (paid, mins, line))

sys.exit(1 if bad else 0)
