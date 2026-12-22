"""(f1001) What a standing fact says is a sentence a player could read, or it is not written (engine/lasting.py): no dash, none of the
engine's ids or codes, never empty and never a page. And the caps' file is held to its shape at startup, each fault named.
Run: python tools/sim/lasting_text_1001_test.py"""
import copy
import sys

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 7))
simlib.quiet_console()
from engine import actor, data_check, holding, lasting
from storage import statehash

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("lasting_text_1001", seed=7, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
me = ws.acting


def leave(**kw):
    """The reason it was refused, '' when it stood; and whether the store is as it was."""
    before, why = statehash.dump(store)["entities"], ""
    with actor.bind(ws.actor), store.character_rows(me), ws.operation("test:f1001", "leave") as op:
        try:
            lasting.leave(ws, me, **{"on": "place:trading_square", "at": "", "what": "A chalk cross is drawn here.", **kw})
        except lasting.Refused as e:
            why = e.reason
        same = statehash.dump(store)["entities"] == before
    assert op.state == "committed", op.failure
    return why, same


BAD = {
    "an em dash": "The gate is wedged \u2014 it will not move.", "an en dash": "The gate is wedged \u2013 it will not move.",
    "a doubled hyphen": "The gate is wedged -- it will not move.", "a part's ref": "The staff bars feature:parth:gate for good.",
    "an id": "The staff bars the iron_gate_east for good.", "a code of the list": "The staff bars f1 for good.",
    "a situation's code": "The staff settles s1.2 for good.", "a placeholder": "The staff bars {part} for good.",
    "JSON": 'The gate is shut"}', "nothing": "   ", "a page": "The gate is shut. " * 20, "no words": None,
}
for name, what in BAD.items():
    got = leave(what=what)
    check(f"{name} in the sentence is refused before anything is written", got[0] in lasting.REASONS and got[1], got)
check("...and so in the words for where, and in a given name", leave(at="by f1")[0] and leave(called="Old \u2014 Tom")[0])
for good in ("A quarterstaff is slid through both handles, holding the doors shut.", "The third-floor shutter hangs by one hinge.",
             "Two torches x3 deep stand in the well-kept rack.", "\u201cT.S.\u201d is cut in the 2nd step."):
    check(f"a plain sentence stands: {good[:40]}", leave(what=good) == ("", False), leave(what=good))

# ---- the data
D = lasting.L
check("the file as shipped has no fault, and ships switched off", lasting.problems() == [] and lasting.enabled() is False, lasting.problems())


def spoiled(path, value):
    d = copy.deepcopy(D)
    at = d
    for k in path[:-1]:
        at = at[k]
    if value is KeyError:
        del at[path[-1]]
    else:
        at[path[-1]] = value
    return lasting.problems(d)


for path, value in ((("enabled",), "no"), (("per_place",), 0), (("per_place",), True), (("per_person",), -1), (("holding_most",), "16"),
                    (("ended_kept",), KeyError), (("fade_days",), 1.5), (("what_most",), None), (("shown", "ruling"), 0),
                    (("shown", "narrator"), KeyError), (("receipts", "coin_left"), "Put by {sum}."), (("receipts", "coin_back"), ""),
                    (("receipts", "folded"), "Left \u2014 {what}."), (("words", "holds"), "holds it"), (("heap", "open"), ""), (("named_most",), 0)):
    got = spoiled(path, value)
    check(f"{'.'.join(path)} as {value!r} is named at startup", any(path[-1] in p for p in got), got)
check("an unknown key is named too", any("pre_place" in p for p in lasting.problems({**D, "pre_place": 3})))
from unittest.mock import patch
with patch.dict(lasting.L, {"per_place": 0}):
    check("...and the game's own startup check asks", any("lasting.yaml per_place" in p for p in data_check.check()))
ways = [dict(r) for r in holding.MOVES.values()]
gone = [r for r in ways if (r["from"], r["to"]) != ("worn", "kept")]
check("a route into a fact missing its line is named", any("worn" in p for p in holding.problems(gone)), holding.problems(gone))
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
