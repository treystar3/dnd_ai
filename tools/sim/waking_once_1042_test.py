"""(f1042) A new game played from its panes does not wake the character twice. Only a typed line counts a turn, so a game walked by the
map or rested from its button was still at turn 0, and the next open told the first waking again, in another place.
Held here: a walk by the map, a rest and a change of gear, each the only thing done: the next open wakes nobody and shows the passage
told last; closed with nothing done at all, it wakes again (the owner's ruling on that is still to come, opening_once_949).
Run: python tools/sim/waking_once_1042_test.py"""
import io
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
ASKED = []


def chat(**k):
    ASKED.append("\n".join(str(m.get("content", "")) for m in k["messages"]))
    return simlib.Stub.chat(stub, **k)


stub.chat = chat
simlib.install(stub)
simlib.quiet_console()
sys.stdout = io.StringIO()                                   # the pane and the header: the checks print apart
WAKING = "has just woken here"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


for line, wakings in (("#goto trading_square", 0), ("#rest", 0), ("#gearunequip weapon", 0), ("", 1)):
    g = simlib.campaign("waking_once_1042", seed=4, minutes=600, turn=0, location="parth", char_seed=2)
    g.scene.opening()
    if line:
        g.scene.play(line)
    turn = g.store.meta.turn
    ASKED.clear()
    g.reopen()
    again = sum(WAKING in words for words in ASKED)
    check(f"{line or 'nothing done'}: turn {turn}, opened again: {wakings} more waking", turn == 0 and again == wakings, (turn, again))
    g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
