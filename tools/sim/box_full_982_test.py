"""(f982) What a full item box cannot take stays in the pack, whatever the pack's limit. on_store put it back into a pack over its limit,
where it was dropped without a word: one dagger before f980, a pair with it.
Held here: a pair of daggers, stacks of candles, and a store the box can take only a part of.
Run: python tools/sim/box_full_982_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import inventory as inv, items
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


ws = simlib.campaign("box_full_982_test", seed=7, minutes=900).scene
me = ws.player
ws.can_store = lambda: True
ws.pack_slots = lambda: 2


def stored(name, stock, room):
    """How many of the stock are in the pack and in the box, after storing all of it with room for so many lots in the box."""
    ws.stash_cap = lambda: 1 + room
    me.stash[:] = [items.make("mace", "common", 1, name="iron mace")]
    me.character.inventory[:] = [items.make("spear", "common", 1, name=f"spear {n}") for n in range(5)] + stock
    with ws.operation("test", "store"):
        ws.on_store(A(kind="store", item=name, count=99), f"I store all my {name}.")
    count = lambda bag: sum(i.quantity for i in bag if not i.name.startswith(("spear", "iron mace")))
    return count(me.character.inventory), count(me.stash)


pair = lambda: [items.make("dagger", "common", 1, name="copper dagger") for _ in range(2)]
STACK = inv.GOODS["candles"].stack
got = stored("copper dagger", pair(), 0)
check("a full box: both daggers are still in the pack", got == (2, 0), (got, shown[-2:]))
got = stored("candles", [inv.make_good("candles", STACK) for _ in range(3)], 0)
check("a full box: every candle is still in the pack", got == (3 * STACK, 0), (got, shown[-2:]))
got = stored("copper dagger", pair(), 1)
check("room for one: one in the box, one in the pack", got == (1, 1), (got, shown[-2:]))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
