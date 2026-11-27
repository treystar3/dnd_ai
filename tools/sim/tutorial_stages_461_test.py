"""(f461) No question is read inside a turn: the fence (engine/questions.py) makes any console.ask inside a turn a fault the turn
survives, it stands over every input, and the ratchet is zero. (f859) Maren's meeting, which this test once held to a fixture as six
questions, is one approach that holds none (tools/sim/approach_859_test.py); the fixture file is row M7b's to delete."""
import json
import re
import shutil
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
import ui.console as uc
SAID = []
uc.put("say", lambda t, s="": SAID.append(["say", s, t]))
uc.put("dialogue", lambda b, s, t, a: SAID.append(["dialogue", s, t]))
uc.put("npc_says", lambda s, t, g="": SAID.append(["npc_says", s, t]))
uc.put("narrate", lambda t: SAID.append(["narrate", "", t]))
uc.put("note", lambda m, *a, **k: None)
uc.put("ledger", lambda *a, **k: None)


def no_ask(*a, **k):
    raise AssertionError("the world asked in the middle of a turn (f461: a question ends the turn; the next line answers it)")


uc.put("ask", no_ask)
from engine import mentor, questions
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


M = mentor.M
U, N = M["unnamed"], mentor.NAME
GAMES = []


def fresh(save):
    """The campaign the fixture was recorded on: seed 5, a warrior of the second seed, Parth at the eighteen-hundredth minute, Maren due."""
    g = simlib.campaign(save, cls="warrior", seed=5, minutes=1800, turn=1, location="parth", never_mentor=False, char_seed=2)
    GAMES.append(g)
    st, w = g.store, g.scene
    config.TURN_LOG_PATH = f"saves/{save}/turns.jsonl"
    w.narrate = lambda e, t="": None
    w.narrate_with = lambda *a, **k: None
    w.show_exits = lambda *a, **k: None
    w.mentor_escort = lambda: SAID.append(["escort", "", ""])
    return st, w


def done(save):
    """Close the campaign opened by fresh(save), the way main.py closes one, and remove its folder."""
    g = next((x for x in GAMES if x.name == save), None)
    if g is not None:
        g.close()
        GAMES.remove(g)
    shutil.rmtree(f"saves/{save}", ignore_errors=True)


# ---- the fence: a question read inside a turn is a fault the turn survives
uc.put("ask", lambda *a, **k: "typed")
with questions.fence():
    passes = uc.ask(main=True) == "typed"
    try:
        uc.ask()
        raised = False
    except questions.AskedInsideTurn:
        raised = True
check("inside the fence the loop's own ask passes and any other raises", passes and raised)
check("the fence is lifted after", uc.ask() == "typed")
st, w = fresh("stages461_fence")
w.errand_intercept = lambda t: (uc.ask(), True)[1]          # a site slipping back to reading an answer inside the turn (f859: one that runs)
stood = w.turn("I look around")
check("a turn that reads an answer inside itself is not taken, and says why in the log", stood is False and w.last_crash and "AskedInsideTurn" in w.last_failure, (stood, w.last_failure))
check("...and console.ask is put back afterwards", uc.ask() == "typed")
uc.put("ask", no_ask)
done("stages461_fence")
src = Path("scenes/world.py").read_text(encoding="utf-8")
import inspect
from scenes.world import WorldScene as _WS
check("the fence stands over every input (f721: a turn, a #command and the game's opening are opened in one place) and the arrival after a command (f463)",
      src.count("questions.fence()") == 2 and all("questions.fence()" in inspect.getsource(getattr(_WS, k)) for k in ("input", "pane_arrival"))
      and all(f'self.input({a}' in inspect.getsource(getattr(_WS, k)) for k, a in (("turn", 'text, "line"'), ("command_input", 'text, "command"'), ("open_world", '"#start", "opening"'))),
      src.count("questions.fence()"))

# ---- the ratchet: no console.ask() inside a turn anywhere under scenes/ or engine/
left = {}
for f in sorted(list(Path("scenes").glob("*.py")) + list(Path("engine").glob("*.py")) + list(Path("services").glob("*.py"))):   # (f503) services too
    if f.name == "home.py":                                  # the save menu: a menu, not a turn
        continue
    n = len(re.findall(r"console\.ask\(\s*\)", f.read_text(encoding="utf-8")))
    if n:
        left[f.as_posix()] = n
check("no question is read inside a turn anywhere: the ratchet is zero", left == {}, left)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
