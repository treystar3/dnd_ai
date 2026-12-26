"""(f1043) A game closed while the narrator was writing opens on a scene, not on a bare line. The open said "this was not shown before the
game closed" and then showed nothing, whenever what stood had no words of its own: a look, a walk to a street.
Held here, the window closed inside the passage of each line:
1. a look, a walk (nothing to tell): no such line, and the scene is told once as it now is, where the character now stands;
2. a deed that left its roll alone: the line, the roll, then the scene, each once;
3. words stood too: the line, then those words, once, and no scene over them;
4. a fight had begun: the open goes back to the fight, with no calm scene told over it.
Run: python tools/sim/recovered_scene_1043_test.py"""
import io
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
ASKED, CLOSING = [], [False]
from core.interrupts import Interrupt
from engine import failures, operation


def chat(**k):
    now = operation.current()
    if CLOSING[0] and now is not None and now.kind == "passage":
        CLOSING[0] = False
        raise Interrupt("the window closed")
    ASKED.append("\n".join(str(m.get("content", "")) for m in k["messages"]))
    return simlib.Stub.chat(stub, **k)


stub.chat = chat
simlib.install(stub)
SHOWN = simlib.quiet_console()
sys.stdout = io.StringIO()                                   # the pane and the header: the checks print apart
from engine import combat
from scenes.combat_scene import CombatScene
from ui import console
PICKUP = "picking up where they left off"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def closed_in_passage(plan: list, line: str, words: str = "", fight: bool = False):
    """The game opened after its window closed inside the passage of `line`: (its scene, what the open showed)."""
    g = simlib.campaign("recovered_scene_1043", seed=4, minutes=600, turn=3, location="parth", char_seed=2)
    ws = g.scene
    ws.opening()
    if fight:
        look, wolf = ws.on_look, ws.world.bestiary["wolf"]
        def meet(*a, **k):
            look(*a, **k)
            ws.combat = CombatScene.begin(ws, wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf")], "A wolf comes at you.")
        ws.on_look = meet
    if words:
        look = ws.on_look
        ws.on_look = lambda *a, **k: (console.narrate(words), look(*a, **k))[1]
    stub.plan, CLOSING[0] = plan, True
    try:
        ws.play(line)
    except Interrupt:
        pass
    stub.plan = None
    waiting = len(g.store.unshown())
    check(f"({line} the game closed in its passage, something waiting to be told)", not CLOSING[0] and waiting > 0, (CLOSING[0], waiting))
    ASKED.clear(), SHOWN.clear()
    ws = g.reopen()
    shown = [t for _, t in SHOWN]
    place = ws.player.location
    g.close()
    return place, shown


late = lambda shown: sum(t in failures.F["shown_later"] for t in shown)
scenes = lambda: sum(PICKUP in t for t in ASKED)
for line, plan, where in (("I look around.", {"kind": "look"}, "parth"),
                          ("I walk to the trading square.", {"kind": "move", "destination": "trading_square"}, "trading_square")):
    place, shown = closed_in_passage([plan], line)
    check(f"1. {line} no line over nothing, the scene told once", late(shown) == 0 and scenes() == 1 and place == where, (late(shown), scenes(), place, shown[:4]))
_, shown = closed_in_passage([{"kind": "other", "summary": "hum a tune"}], "I hum a tune.")
check("2. a roll alone stood: the line first, then the roll, then the scene", late(shown) == 1 and "Attempt: success" in shown[1:] and scenes() == 1, (shown[:5], scenes()))
_, shown = closed_in_passage([{"kind": "look"}], "I look around.", words="A bell tolls twice.")
check("3. words stood too: the line first, then the words, once, and no scene over them",
      late(shown) == 1 and shown.count("A bell tolls twice.") == 1 and shown.index("A bell tolls twice.") > 0 and scenes() == 0, (shown[:5], scenes()))
_, shown = closed_in_passage([{"kind": "look"}], "I look around.", fight=True)
check("4. a fight had begun: back in the fight, no calm scene", "You are still in the middle of a fight!" in shown and scenes() == 0, (shown[:5], scenes()))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
