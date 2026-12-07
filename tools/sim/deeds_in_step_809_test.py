"""(f809) The deeds published at a fight's end and the fight's own facts, held in step (docs/design/42 step 2). CreatureKilled
(scenes/guild_actions.py record_kills) and the count of foes taken alive (tally_foes) are deeds for the guild, the contract and the
chronicle, published after the fight; the facts (engine/facts.py) are the record of who fell or left in which round. Every foe a won
fight counts as killed has a fall among the fight's facts, every foe it counts as taken alive has a yielding, and a flight the deed
Fled is published for has the player's own flight, escaped. Fights of the fixtures' grid (tools/sim/round_facts.py), blows alone so
that many are won, some ending in flight. A foe counted that neither fell nor yielded would be a fault of the deeds, not of the facts.
Run: python tools/sim/deeds_in_step_809_test.py"""
import os
import shutil
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "tools/sim")
import round_facts
import simlib

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


stub = simlib.Stub("warrior", 1)
simlib.install(stub)
simlib.quiet_console()
from engine.domain_events import Fled
from scenes import combat_scene as cs

LAST = {}
KILLED, TAKEN, FLED = [], [], []
real_finish = cs.CombatScene.finish


def finish(self):
    LAST["fight"] = self.fight
    return real_finish(self)


cs.CombatScene.finish = finish
name = f"deeds_in_step_809_{os.getpid()}"
shutil.rmtree(simlib.saves_path(name), ignore_errors=True)
game = simlib.campaign(name, cls="warrior", seed=809, location="parth")
ws = game.scene
W = type(ws)
real_kills, real_tally, real_notice = W.record_kills, W.tally_foes, W.notice


def record_kills(self, dead):
    KILLED.append((LAST.get("fight"), [e.id for e in dead]))
    return real_kills(self, dead)


def tally_foes(self, beaten):
    TAKEN.append((LAST.get("fight"), [e.id for e in beaten if e.alive]))
    return real_tally(self, beaten)


def notice(self, event, *a, **k):
    if isinstance(event, Fled):
        FLED.append(LAST.get("fight"))
    return real_notice(self, event, *a, **k)


W.record_kills, W.tally_foes, W.notice = record_kills, tally_foes, notice
sink: dict = {}
try:
    game.scene.enter("parth")
    for case in round_facts.cases():
        if case["n"] % 3 == 0 or case["flee_at"]:
            case["plain"] = True
            round_facts.play_case(game, stub, case, sink)
finally:
    W.record_kills, W.tally_foes, W.notice = real_kills, real_tally, real_notice
    cs.CombatScene.finish = real_finish
    game.close()
    shutil.rmtree(simlib.saves_path(name), ignore_errors=True)


def of(f, fid, kinds):
    return [x for x in (f.facts if f is not None else []) if x.on == fid and (x.kind, x.result) in kinds]


killed = [(f, fid) for f, ids in KILLED for fid in ids]
taken = [(f, fid) for f, ids in TAKEN for fid in ids]
check("won fights counted foes killed, and some taken alive (the test reaches its cases)", len(killed) >= 10 and len(taken) >= 5,
      (len(killed), len(KILLED), len(taken)))
lost = [(fid, [x.kind for x in (f.facts if f else []) if x.on == fid]) for f, fid in killed if not of(f, fid, {("fall", "fell")})]
check("every foe a won fight counts as killed (CreatureKilled) has a fall among the fight's facts", not lost, lost[:5])
lost = [fid for f, fid in taken if not of(f, fid, {("leave", "yielded")})]
check("every foe it counts as taken alive has a yielding among the fight's facts", not lost, lost[:5])
check("some fights ended in the player's flight", len(FLED) >= 2, len(FLED))
lost = [f is not None and f.serial for f in FLED
        if not any(x.kind == "flight" and x.result == "escaped" and x.by in [p.id for p in f.player_fighters()] for x in f.facts)]
check("every flight Fled is published for has the player's own flight, escaped, among the facts", not lost, lost[:5])
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
