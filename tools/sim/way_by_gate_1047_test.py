"""(f1047) A way out the reader names by its gate or its side leaves by it, and a line that only mentions one goes nowhere. The exit
shortcut takes any line with a compass word and a leaving word: "The west gate is lovely" and "I won't take the Salt Road" walked the
player out of town. With interpret.yaml exit_shortcut_aside on the reader reads such lines; its move to "the north gate" then has to leave.
Held here, with the key on, the reader's answer the test's:
1. a move to a gate, a side or a short name of a way out leaves by it, as the shortcut did;
2. a line that names a way and is read as a look or as words stays in town;
3. a move to a place that is no way out is not made one: a street of the town, a gate where none leads that way is refused with the roads.
Run: python tools/sim/way_by_gate_1047_test.py"""
import io
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
sys.stdout = io.StringIO()                                   # the pane and the header: the checks print apart
from engine import candidates
import scenes.road_actions as road_actions

road_actions.R["chance_per_leg"] = 0                         # nothing met on the road: where it leads is under test
candidates.I.update(exit_shortcut_aside=True, ways_out_shown=True)
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def after(line: str, plan: dict, town: str = "trading_square") -> tuple[str, str]:
    """Where the line leaves the player, and what the game asks: "fork" where the way out divides."""
    g = simlib.campaign("way_by_gate_1047", seed=5, minutes=600, location=town)
    ws = g.scene
    ws.enter(town)
    shown.clear()
    stub.plan = [plan]
    ws.play(line)
    stub.plan = None
    got = ws.player.location, (g.store.load_question() or {}).get("kind", "")
    g.close()
    return got


move = lambda to: {"kind": "move", "destination": to}
for line, to, want in (("I leave by the south gate.", "the south gate", ("south_fields", "")), ("I take the southeast gate.", "southeast gate", ("kelpmoor", "")),
                       ("I head out the north gate.", "the north gate", (None, "fork"))):
    at, asked = after(line, move(to))
    check(f"1. a move to {to!r} leaves by it", asked == want[1] and (want[0] is None or at == want[0]), (at, asked, shown[:3]))
for line in ("The west gate is lovely.", "I won't take the Salt Road.", "Someone left a cart by the north gate.", "I'm not leaving by the north gate."):
    for plan in ({"kind": "look"}, {"kind": "talk", "speech": line}):
        got = after(line, plan)
        check(f"2. {line} read as a {plan['kind']}: still in town", got == ("trading_square", ""), got)
got = after("I walk to the guild house.", move("guild_house"))
check("3. a street of the town is that street", got[0] == "guild_house", got)
got = after("I go to the old mill.", move("the old mill"))
check("...a place that is no way out leaves town by none", got == ("trading_square", ""), (got, shown[:3]))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
