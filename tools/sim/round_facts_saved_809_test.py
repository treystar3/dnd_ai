"""(f809) The round's record, held: the one writer (engine/facts.py write) and the fight's facts as a store.
The writer: a kind or a result outside the closed list is refused; the line goes into the fight's log word for word, at the end or at
the place a mark names, and the fact with it at its own place; fighters are named by id; with blows not recorded (an estimate's copy)
the line is written and no fact is kept. A status turned aside is a fact with the stage that refused it and the stage's own line.
The store: a fight saved in the middle and read back has its facts; a row from before f809, without them, reads; a fight with no fact
writes the row it always wrote; at a turn's start the facts are held to combat.yaml facts_keep, every fall, leaving and flight kept;
the odds estimate leaves no fact on the live fight; a line whose operation fails leaves the fight's facts as they were.
Run: python tools/sim/round_facts_saved_809_test.py"""
import json
import os
import shutil
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from engine import combat, facts, streams
from scenes import combat_scene as cs
from services.fight import FightService

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NAME = f"round_facts_saved_809_{os.getpid()}"                 # a save of this run's own, removed at the end
shutil.rmtree(simlib.saves_path(NAME), ignore_errors=True)
game = simlib.campaign(NAME, cls="warrior", seed=809, location="parth")
ws = game.scene
store = game.store
wolf = ws.world.bestiary["wolf"]


def begin(n: int = 2):
    ws.combat = None
    foes = [combat.fighter_from_creature(wolf, 3, "normal", f"e{i + 1}", name=f"Wolf {i + 1}") for i in range(n)]
    sc = cs.CombatScene.begin(ws, wolf, foes, "It is on you:")
    ws.combat = sc
    return sc


stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": (ws.combat.fight.enemies() or [None])[0].id if ws.combat and ws.combat.fight.enemies() else ""}

# ---- the writer
sc = begin()
f = sc.fight
me, w1 = f.player, f.enemies()[0]
for kind, result in (("blows", "hit"), ("blow", "slain")):
    try:
        facts.write(f, kind, me, w1, result)
        check(f"the writer refuses {kind}/{result}", False)
    except ValueError:
        check(f"the writer refuses {kind}/{result}", True)
log0, n0 = list(f.log), f.fact_seq
x = facts.write(f, "blow", me, w1, "hit", what="attacks", figures={"hp": -3, "damage": 3}, line="a line for the test")
check("a fact names its fighters by id, its numbers as floats, and its line goes into the log at the end",
      x is not None and (x.by, x.on, x.figures, x.round) == (me.id, w1.id, {"hp": -3.0, "damage": 3.0}, f.round)
      and f.log == log0 + ["a line for the test"] and f.facts[-1] is x and f.fact_seq == n0 + 1, (x, f.log[-2:]))
at = facts.mark(f)
facts.write(f, "harm", None, w1, "dealt", line="second")
y = facts.write(f, "blow", me, w1, "miss", line="first", at=at)
check("...and with a mark, at the place the mark names, in the log and among the facts",
      f.log[-2:] == ["first", "second"] and f.facts[-2] is y, (f.log[-3:], [z.kind for z in f.facts[-3:]]))
f.record = False
z = facts.write(f, "blow", me, w1, "miss", line="not recorded")
f.record = True
check("with blows not recorded, the line alone: no fact, the count not moved", z is None and f.log[-1] == "not recorded"
      and f.fact_seq == n0 + 3, (z, f.fact_seq))
me.legendary["iron_will"] = 1
me.mech_names.setdefault("iron_will", "Iron Will")
logn = len(f.log)
took = combat.add_status(f, me, "stunned", 1, source=w1)
r = f.facts[-1]
check("a status turned aside is a fact: refused, by the stage that refused it, with the stage's own line, once",
      took is False and (r.kind, r.result, r.why, r.what, r.on, r.by) == ("status", "refused", "iron_will", "stunned", me.id, w1.id)
      and f.log[logn:] == [f"{me.name} shrugs it off (Iron Will)"] and r.line == f.log[-1], (took, r, f.log[logn:]))
me.legendary.pop("iron_will")
took = combat.add_status(f, w1, "slowed", 2, source=me)
r = f.facts[-1]
check("a status that lands is a fact: gained, its rounds", took and (r.kind, r.result, r.what, r.on, r.figures.get("rounds"))
      == ("status", "gained", "slowed", w1.id, 2.0), r)

# ---- the store: saved in the middle, read back
store.save_combat(sc.to_json())
for i in range(3):
    streams.begin(store.meta.seed, 900 + i, f"line:{i}")
    ws.turn("I attack the wolf")
f = ws.combat.fight if ws.combat else f
row = ws.combat.to_json()
back, creature, why = FightService.resume(row)
check("a fight saved in the middle keeps its facts: the same facts, the same count", back is not None and
      [a.model_dump() for a in back.facts] == [a.model_dump() for a in f.facts] and back.fact_seq == f.fact_seq and f.fact_seq > 5,
      (why, f.fact_seq, len(f.facts)))
check("...and the same row again once read back", FightService.row(back, creature) == row)
old = json.loads(row)
old["fight"].pop("facts")
old["fight"].pop("fact_seq")
aged, _, why = FightService.resume(json.dumps(old))
check("a row from before f809, without facts, reads: no facts, the count at nothing", aged is not None and aged.facts == []
      and aged.fact_seq == 0, why)
plain = json.loads(FightService.row(aged, "wolf"))["fight"]
check("a fight with no fact writes the row it always wrote: no facts, no count", "facts" not in plain and "fact_seq" not in plain,
      sorted(plain)[:6])

# ---- the cap, at a turn's start; falls, leavings and flights kept
held = combat.RULES.get("facts_keep")
check("the cap lives in data (combat.yaml facts_keep), a whole number", isinstance(held, int) and held > 0, held)
sc = begin(1)
f = sc.fight
w1 = f.enemies()[0]
for i in range(10):
    facts.write(f, "harm", None, w1, "dealt", figures={"hp": -1})
    if i == 2:
        facts.write(f, "fall", None, w1, "fell")
    if i == 4:
        facts.write(f, "leave", None, f.player, "fled")
combat.RULES["facts_keep"] = 5
try:
    facts.trim(f)
    kinds = [a.kind for a in f.facts]
    check("held to the cap, the oldest go first, every fall and leaving kept", len(f.facts) == 5 and "fall" in kinds and "leave" in kinds
          and f.facts[-1].n == f.fact_seq, kinds)
    for i in range(4):
        facts.write(f, "fall", None, w1, "fell")
        facts.write(f, "flight", f.player, None, "cut_off")
    combat.RULES["facts_keep"] = 3
    exits = [a.n for a in f.facts if a.kind in facts.EXITS]
    facts.trim(f)
    check("falls, leavings and flights are never let go, even past the cap; the rest go first", [a.n for a in f.facts] == exits
          and len(f.facts) > 3, ([a.kind for a in f.facts], len(exits)))
    combat.RULES["facts_keep"] = 5
    for i in range(12):
        facts.write(f, "harm", None, w1, "dealt", figures={"hp": -1})
    seq = f.fact_seq
    store.save_combat(sc.to_json())
    streams.begin(store.meta.seed, 950, "line:cap")
    ws.turn("I attack the wolf")
    f2 = ws.combat.fight if ws.combat else f
    olds = [a for a in f2.facts if a.n <= seq]
    check("a turn's start holds the facts to the cap before the turn writes its own: only the falls, leavings and flights stay",
          olds and all(a.kind in facts.EXITS for a in olds) and len(olds) == len(exits), (len(olds), [a.kind for a in olds]))
finally:
    combat.RULES["facts_keep"] = held

# ---- the estimate leaves no fact
sc = begin(2)
f = sc.fight
before = ([a.model_dump() for a in f.facts], f.fact_seq)
combat.danger(f)
check("the odds estimate leaves the live fight's facts as they were", ([a.model_dump() for a in f.facts], f.fact_seq) == before)
import random
sim = combat.simulate(f, random.Random(3))
check("...and its copy takes no facts and writes none", sim.facts == [] and sim.fact_seq == f.fact_seq and len(f.facts) == len(before[0]),
      (len(sim.facts), sim.fact_seq, f.fact_seq))

# ---- a line whose operation fails leaves the facts as they were
store.save_combat(sc.to_json())
fr = combat.finish_round


def boom(c, rng):
    fr(c, rng)
    raise RuntimeError("f809: the round fails after its facts were written")


combat.finish_round = boom
try:
    before = ([a.model_dump() for a in f.facts], f.fact_seq)
    streams.begin(store.meta.seed, 970, "line:boom")
    ws.turn("I attack the wolf")
finally:
    combat.finish_round = fr
f3 = ws.combat.fight if ws.combat else None
check("a line rolled back takes its facts with it: the fight read back has the facts it had", f3 is not None and
      ([a.model_dump() for a in f3.facts], f3.fact_seq) == before, (f3 and f3.fact_seq, before[1]))

game.close()
shutil.rmtree(simlib.saves_path(NAME), ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
