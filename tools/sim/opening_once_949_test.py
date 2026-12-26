"""(f949) A first line recovered at the open is not buried under a fresh waking. The open decided "just woken" from the turn alone
(turn 0), after recover_unshown had already told what stood: a save whose first line committed and died before its telling (the
turn is counted in the line's tail, so it is still 0) was told the recovered outcome and then had a new waking written over it, the
first waking in the save replaced. The waking is now asked for at turn 0 only when nothing was recovered. Held here:
1. pinned as today, not judged right (the owner's ruling is pending): a new game's waking shown, closed with nothing typed, opened
   again, wakes again, as main does; telling_memory_761 is the test that expects it;
2. the case that found it: a first look commits and the game dies before its telling: the next open writes no waking over it, the
   saved story still holding the first waking; (f1043) a look or a walk has no words of its own to tell, so no line says that something
   is told late, and the scene is told as it now is;
3. a second case of the kind: a first move to another place, dying at the same point, is recovered the same way;
4. a truly new game wakes once, its starting kit in the waking; a save past turn 0 opens as before.
Run: python tools/sim/opening_once_949_test.py"""
import io
import sys
from pathlib import Path

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 7)
ASKED = []                                                   # every model call: (title, all its messages as one text)


def chat(**k):
    ASKED.append((k["format"].get("title", "?"), "\n".join(str(m.get("content", "")) for m in k["messages"])))
    return simlib.Stub.chat(stub, **k)


stub.chat = chat
simlib.install(stub)
SHOWN = simlib.quiet_console()
sys.stdout = io.StringIO()                                   # the pane and the header: the checks print apart
import config
from core.interrupts import Interrupt
from engine import failures
from storage import saves

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NAME = Path(__file__).stem
LOGS = simlib.saves_path(f"{NAME}_logs")
LOGS.mkdir(parents=True, exist_ok=True)
config.CRASH_LOG_PATH, config.TURN_LOG_PATH = str(LOGS / "crash.log"), str(LOGS / "turns.jsonl")
WAKING, PICKUP = "has just woken here", "picking up where they left off"


def asked(words: str) -> int:
    return sum(1 for _, text in ASKED if words in text)


def new_game(name: str, turn: int = 0):
    g = simlib.campaign(name, seed=4, minutes=600, turn=turn, location="parth", char_seed=2)
    c = g.player.character
    c.kit_given, c.equipment, c.coins = False, {}, 0         # a character as creation leaves it: the kit is the opening's to give
    g.store.save_player(g.player)
    return g


# ---- 4. a truly new game wakes once, its kit in the waking
g = new_game(f"{NAME}_new")
ASKED.clear()
g.scene.opening()
c = g.store.load_player().character
held = [i.name for i in [*c.equipment.values(), *c.inventory]]
waking = [text for _, text in ASKED if WAKING in text]
check("4. a new game's first open asks for the waking once", len(waking) == 1 and asked(PICKUP) == 0, (len(waking), asked(PICKUP)))
check("...the starting kit given at this open, and told in the waking", c.kit_given and held and waking and any(n in waking[0] for n in held),
      (c.kit_given, held))

# ---- 1. pinned unchanged (owner's ruling pending; telling_memory_761 expects it): closed untouched at turn 0, it wakes again
check("(the save is still at turn 0)", g.store.meta.turn == 0, g.store.meta.turn)
ASKED.clear()
g.reopen()
check("1. [pinned as today] a new game closed with nothing typed and opened again wakes again", asked(WAKING) == 1, asked(WAKING))
g.close()
saves.drop(f"{NAME}_new")


# ---- 2 and 3. the first line committed and the game died before its telling, still turn 0
def died_first_line(name: str, plan: list, kind: str, line: str, case: str) -> None:
    g = new_game(name)
    g.scene.opening()
    first = g.store.load_story()[1].get("text")
    stub.plan = plan
    g.crash_after_commit(kind)
    try:
        g.scene.turn(line)
        stopped = False
    except Interrupt:
        stopped = True
    pending = g.store.unshown()
    check(f"({case} the first line committed and the game stopped before its telling: turn 0, one entry waiting)",
          stopped and g.store.meta.turn == 0 and len(pending) == 1, (stopped, g.store.meta.turn, len(pending)))
    ASKED.clear()
    SHOWN.clear()
    ws = g.reopen()
    texts = [t for _, t in SHOWN]
    check(f"{case} the next open leaves nothing waiting, and says nothing is told late where nothing is",
          not any(t in failures.F["shown_later"] for t in texts) and g.store.unshown() == {} and ws.recovered_at_load == 1, (texts[:6], g.store.unshown()))
    check("...and writes no waking over it: the scene is picked up once", asked(WAKING) == 0 and asked(PICKUP) == 1, (asked(WAKING), asked(PICKUP)))
    check("...the saved story still holding the first waking", bool(first) and first in g.store.load_story()[0], g.store.load_story()[0][-2:])
    g.close()
    saves.drop(name)


died_first_line(f"{NAME}_look", [{"kind": "look"}], "action:look", "I look around.", "2. a first look:")
died_first_line(f"{NAME}_move", [{"kind": "move", "destination": "greywood"}], "action:move", "I walk to the Greywood.", "3. a first move:")

# ---- 4. a save past turn 0 opens as before
g = new_game(f"{NAME}_on", turn=3)
ASKED.clear()
g.scene.opening()
check("4. a save past turn 0 with nothing shown picks up where they left off, no waking", asked(PICKUP) == 1 and asked(WAKING) == 0, (asked(PICKUP), asked(WAKING)))
story0, shown0 = g.store.load_story()
ASKED.clear()
SHOWN.clear()
g.reopen()
check("...opened again, its passage is shown back and nothing is asked for", asked(PICKUP) == 0 and asked(WAKING) == 0
      and ("narrate", shown0.get("text")) in SHOWN and g.store.load_story() == (story0, shown0), (asked(PICKUP), SHOWN[:4]))
g.close()
saves.drop(f"{NAME}_on")

check("nothing of it stays in the process at the end", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
