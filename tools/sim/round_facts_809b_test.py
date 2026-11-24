"""(f809) The inventory of a fight's facts, shard 2 of 2 (tools/sim/round_facts.py): fights of the fixtures' grid played through
the scene under the stub with every kind of action, and every change of a fighter's state between two lines (health, mana, zone,
statuses, a guard, a wind-up, down, fled or yielded, gone, arrived; and the player's own line) answered by a fact, or counted in the
allowance for the sweep (f810), a count that may only fall. Unanswered changes are printed by case, line, fighter and change.
Run: python tools/sim/round_facts_809b_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "tools/sim")
import round_facts

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


round_facts.shard_test(1, check)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
