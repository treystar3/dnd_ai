"""(f1149) A name said last with no comma before it, as most people type: "kill the troll maren", "cover me bram". What is asked is whole before the name,
so it is called and not a part of it; "kill maren", "attack it with maren" and what the character does themself name nobody they speak to.
Run: python tools/sim/name_said_last_1149_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from engine import addressing                                                                                # noqa: E402
from scenes.combat_scene import CombatScene                                                                  # noqa: E402

BAD = []
PEOPLE = {"m": ["Maren Holt", "Maren"], "b": ["Bram"]}
order = CombatScene.__new__(CombatScene)
said = lambda text: [(x.who, x.said) for x in addressing.addressed(text, PEOPLE, others=["troll", "the troll", "wolf 1"], asks=lambda s: bool(order.order_kind(f" {s} ")))]


def check(what, ok, got=""):
    print(("ok   " if ok else "FAIL ") + what, "" if ok else got)
    BAD.extend([] if ok else [what])


for text, who in (("kill the troll maren", "m"), ("kill it maren", "m"), ("hit it now maren!", "m"), ("cover me bram", "b"), ("attack wolf 1 bram", "b"), ("guard him maren holt", "m")):
    check(f"said to them: {text}", [w for w, _ in said(text)] == [(who,)], said(text))
for text in ("kill maren", "heal maren", "guard me with bram", "attack it with maren", "cover him and maren", "i kill the troll maren", "I hit it maren", "protect the troll's bram", "is the troll near maren"):
    check(f"...and not: {text}", said(text) == [], said(text))
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}")
sys.exit(1 if BAD else 0)
