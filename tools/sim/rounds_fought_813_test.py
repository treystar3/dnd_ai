"""(f813) The rounds fought, counted by the engine and carried by the pane. The fight keeps the round it ended in (Combat.rounds_fought),
set at the one way a fight is set over (Combat.set_over), before finish_round adds its one; the pane carries it and the window prints it
with no sum of its own. Held here: a fight won in its first round, one of several rounds, one ended by flight, one decided as a trial,
one ended by a blow mid-round, and the two that end inside finish_round (the foes all down, the player down) which show N, not N+1; the
pane's data; the figure absent from a saved row while unset and an old row reads; and that no code outside the engine assigns a fight's
`.over` or does a sum of rounds for the window.
Run: python tools/sim/rounds_fought_813_test.py"""
import json
import os
import random
import re
import shutil
import sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from engine import combat, damage, streams
from ui import console
from game_files import game_files
from scenes import combat_scene as cs
from services.fight import FightService, RoundIntent

ROOT = Path(__file__).resolve().parent.parent.parent
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NAME = f"rounds_fought_813_{os.getpid()}"
shutil.rmtree(simlib.saves_path(NAME), ignore_errors=True)
game = simlib.campaign(NAME, cls="warrior", seed=813, location="parth")
ws = game.scene
store = game.store
wolf = ws.world.bestiary["wolf"]


def begin(n: int = 2):
    ws.combat = None
    foes = [combat.fighter_from_creature(wolf, 3, "normal", f"e{i + 1}", name=f"Wolf {i + 1}") for i in range(n)]
    sc = cs.CombatScene.begin(ws, wolf, foes, "It is on you:")
    ws.combat = sc
    return sc


def fig(f):
    return getattr(f, "rounds_fought", None)


stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": (ws.combat.fight.enemies() or [None])[0].id if ws.combat and ws.combat.fight.enemies() else ""}
n_turn = [0]


def turn(sc):
    n_turn[0] += 1
    streams.begin(store.meta.seed, 800 + n_turn[0], f"line:{n_turn[0]}")
    f = sc.fight
    tgt = f.enemies()[0].id
    sc.service.round(f, RoundIntent(kind="attack", target=tgt, words="I attack the wolf"))


# a fight won in its first round, by the player's blow
sc = begin(1)
f = sc.fight
check("a fight not over has no figure", not f.over and fig(f) == 0, fig(f))
f.enemies()[0].hp = 1
f.player.hp = f.player.max_hp
turn(sc)
check("won by the first blow of round 1: 1", f.over == "victory" and fig(f) == 1, (f.over, fig(f), f.round))
last = cs.CombatScene.pane_data(sc)
check("the pane's data carries it beside round", last.get("rounds_fought") == 1 and "round" in last, last.get("rounds_fought"))

# a fight of several rounds, the last blow in round 3
sc = begin(2)
f = sc.fight
f.player.hp = f.player.max_hp = 9999
for e in f.enemies():
    e.hp = e.max_hp = 9999
turn(sc)
turn(sc)
check("a fight still going has no figure", not f.over and f.round == 3 and fig(f) == 0, (f.over, f.round, fig(f)))
for e in f.enemies():
    e.hp = 1
turn(sc)
check("a first blow in round 3 that ends it: 3", f.over == "victory" and fig(f) == 3, (f.over, f.round, fig(f)))

# the endings by the engine's own calls, with the round at 4
class Dice(random.Random):
    def uniform(self, a, b):
        return a


def bare(round_=4):
    c = begin(1).fight
    ws.combat = None
    c.round = round_
    return c


c = bare()
check("flight in round 4: 4", combat.act_flee(c, Dice(), c.player) and c.over == "fled" and fig(c) == 4, (c.over, fig(c)))
c = bare()
d = c.player
d.side = "player"
c.duel = True
damage.duel_decided(c, d)
check("a trial decided in round 4: 4", c.over == "defeat" and fig(c) == 4, (c.over, fig(c)))
c = bare()
for e in c.enemies():
    e.hp = 0
combat.finish_round(c, random.Random(1))
check("the foes all down inside finish_round in round 4: 4, not 5", c.over == "victory" and fig(c) == 4 and c.round == 5, (c.over, fig(c), c.round))
c = bare()
c.player.hp = 0
combat.finish_round(c, random.Random(1))
check("the player down inside finish_round in round 4: 4, not 5", c.over == "defeat" and fig(c) == 4 and c.round == 5, (c.over, fig(c), c.round))
# the endings through the scene's own path: what the window is sent when the fight is over, never 0
from engine import parley
sent = []
console.put("combat_state", lambda data: sent.append(data) or True)


class Rigged(random.Random):
    """uniform() answers its top (the flight's roll fails) or its bottom (it succeeds); everything else is the seeded stream."""
    def __init__(self, succeed):
        super().__init__(5)
        self.succeed = succeed

    def uniform(self, a, b):
        return a if self.succeed else b


def ended(sc, want, why):
    sent.clear()
    sc.finish()
    panes = [d for d in sent if d is not None]
    last = panes[-1] if panes else {}
    check(f"{why}: the window is sent the figure with the fight's end, {want}", sent and sent[-1] is None and last.get("rounds_fought") == want
          and want > 0 and last.get("over"), (want, last.get("rounds_fought"), last.get("over"), len(sent)))


sc = begin(2)
f = sc.fight
f.player.hp = f.player.max_hp = 9999
sc.rng = Rigged(False)
sc.service.round(f, RoundIntent(kind="flee", words="I run"))
check("a flight that is cut off ends nothing and the round goes on", not f.over and f.rounds_fought == 0 and f.round == 2, (f.over, f.round))
sc.rng = Rigged(True)
sc.service.round(f, RoundIntent(kind="flee", words="I run"))
check("...and one that succeeds on a later round is set over in it: 2", f.over == "fled" and f.rounds_fought == 2, (f.over, f.rounds_fought))
ended(sc, 2, "a flight")

sc = begin(2)
f = sc.fight
f.player.hp = f.player.max_hp = 9999
sc.service.round(f, RoundIntent(kind="defend", words="I hold"))
real_attempt = parley.attempt


def won_words(combat_, target, approach, character, rng, who=None):
    for e in combat_.enemies():
        e.hp = 0
    return None


parley.attempt = won_words
try:
    sc.service.round(f, RoundIntent(kind="talk", approach="persuade", target="e1", words="Easy"))
finally:
    parley.attempt = real_attempt
check("a parley won in round 2 is set over in it: 2", f.over == "victory" and f.rounds_fought == 2, (f.over, f.rounds_fought))
ended(sc, 2, "a parley won")

sc = begin(1)
f = sc.fight
f.player.hp = f.player.max_hp = 9999
f.enemies()[0].hp = 1
turn(sc)
check("a win by a blow in round 1 is set over in it: 1", f.over == "victory" and f.rounds_fought == 1, (f.over, f.rounds_fought))
ended(sc, 1, "a win by a blow")

c = bare(3)
out = combat.simulate(c, random.Random(2))
check("an estimate's copy sets the figure at the round it ended in or the one before it (the round counter moved on after it)",
      out.over and out.rounds_fought in (out.round, out.round - 1) and out.rounds_fought >= 1, (out.over, out.rounds_fought, out.round))

# the figure in the saved row: absent while unset, kept when set, an old row reads
c = bare(3)
row = json.loads(FightService.row(c, "wolf"))["fight"]
check("a fight not over writes the row it always wrote: no figure", "rounds_fought" not in row, sorted(row)[:5])
c.set_over("fled")
back, _, why = FightService.resume(FightService.row(c, "wolf"))
check("a row written with the fight over keeps the figure", back is not None and fig(back) == 3, (why, fig(back)))
old = json.loads(FightService.row(bare(3), "wolf"))
aged, _, why = FightService.resume(json.dumps(old))
check("an old row without it reads, the figure at nothing", aged is not None and fig(aged) == 0, why)

# no code outside the engine's one home assigns a fight's over, or sums the rounds for the player
SETTER = "engine/combat.py"
ASSIGN = [re.compile(p) for p in (
    r"\.over\s*=[^=]",                                   # x.over = ...
    r"^\s*[^=()]*\.over\b[^=()]*,[^=()]*=[^=]|^\s*[^=()]*,[^=()]*\.over\s*=[^=]",   # a tuple that holds an .over
    r"setattr\([^)]*[\"']over[\"']",                    # setattr(x, "over", ...)
    r"Combat\([^)]*\bover\s*=",                         # a fight built over
    r"model_copy\([^)]*\bover\b|replace\([^)]*\bover\b",   # a copy with over changed
)]
RESULT_FILE = "engine/situation_parts.py"      # its `r.over` is a result object's flag, not a fight's: it never names a fight
found, ones = [], 0
for path in game_files(ROOT):
    rel = path.as_posix()
    for i, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
        if not any(a.search(line) for a in ASSIGN):
            continue
        if rel == SETTER and "self.over = how" in line:
            ones += 1
        elif rel == RESULT_FILE and re.search(r"\br\.over\b", line) and not re.search(r"combat\.over|fight\.over|\bf\.over", line):
            pass
        elif rel != "tools/sim/rounds_fought_813_test.py":
            found.append(f"{rel}:{i}")
check("no assignment of a fight's .over outside Combat.set_over", not found, found)
check("...and Combat.set_over is the one in engine/combat.py", ones == 1, ones)
SUM = re.compile(r"(?:d|data|x)\.round\s*[-+]|rounds\s*[-+]=|round\s*-\s*1")
sums = []
for rel in ("ui/gui/web/app.js", "ui/console.py", "ui/gui/bridge.py", "ui/gui/server.py"):
    for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
        if SUM.search(line):
            sums.append(f"{rel}:{i}")
check("the window and the terminal do no sum of rounds", not sums, sums)
app = (ROOT / "ui/gui/web/app.js").read_text(encoding="utf-8")
check("the window's end line prints the figure the pane carries", "d.rounds_fought" in app and "in ${d.round} round" not in app)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
shutil.rmtree(simlib.saves_path(NAME), ignore_errors=True)
sys.exit(1 if bad else 0)
