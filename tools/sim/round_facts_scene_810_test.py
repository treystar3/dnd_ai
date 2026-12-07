"""(f810) Through the fight's scene (scenes/combat_scene.py), a draught, a tame and a bind each name in their fact the fighter of the
character whose line is played (the scene's acting id, through FightService.fighter_of), with a second character's fighter in the
same fight, so the one acting is not the only one there. And when the fight holds no fighter for the acting character, the fact
names no one and that is not silent: the game records it as a fault of its own (engine/crashlog.py), and play goes on.
Run: python tools/sim/round_facts_scene_810_test.py"""
import random
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from engine import battlefield_builder as bb, combat, crashlog, inventory, taming
from engine import field as field_rules
from scenes import combat_scene as cs
from services.fight import FightSpec

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


game = simlib.campaign("round_facts_scene_810", cls="warrior", seed=810, location="south_fields")
ws = game.scene
ws.enter("south_fields")
c1 = ws.player.character
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = cs.service_of(ws, random.Random(11))
svc.characters = [c1, c2]
wolf = ws.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(wolf, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
fight, _ = svc.begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(), place="the test ground"))
sc = cs.CombatScene(ws, fight, wolf.name)
ws.combat = sc
check("(the fight holds two characters' fighters: the acting character's and a second)",
      [f.id for f in fight.player_fighters()] == ["player", "p2"] and ws.acting == "player", [f.id for f in fight.player_fighters()])


def new_facts(n0, kind):
    return [x for x in fight.facts if x.n > n0 and x.kind == kind]


# ---- a draught, through the scene's use_item
c1.inventory = [i for i in c1.inventory if i.good != "healing_draught"] + [inventory.make_good("healing_draught", 3)]
fight.player.hp = fight.player.max_hp / 2
n0 = fight.fact_seq
problem = sc.use_item("healing draught")
got = new_facts(n0, "item")
check("a draught used through the scene names the acting character's fighter", problem is None and len(got) == 1 and got[0].by == "player",
      (problem, [(x.by, x.on) for x in got]))

# ---- a tame and a bind, through the scene, each refused so their own facts are written
held = (taming.check, taming.chance, taming.bind_check, taming.bind_chance, combat.can_use, field_rules.ready_in, field_rules.start_cooldown)
taming.check = lambda *a, **k: ""
taming.chance = lambda *a, **k: 0.0
taming.bind_check = lambda *a, **k: ""
taming.bind_chance = lambda *a, **k: 0.0
combat.can_use = lambda *a, **k: None
field_rules.ready_in = lambda *a, **k: 0
field_rules.start_cooldown = lambda *a, **k: None
try:
    e = fight.get("e1")
    n0 = fight.fact_seq
    sc.try_tame(e)
    got = new_facts(n0, "ability")
    check("a tame tried through the scene names the acting character's fighter", got and got[-1].by == "player" and got[-1].why == "tame",
          [(x.by, x.why) for x in got])
    move = fight.player.moves[0]
    n0 = fight.fact_seq
    sc.try_bind(move, NS(id="bind", name="Bind a Beast", tier="light"), e)
    got = new_facts(n0, "ability")
    check("a bind tried through the scene names the acting character's fighter", got and got[-1].by == "player" and got[-1].why == "bind",
          [(x.by, x.why) for x in got])

    # ---- no fighter for the acting character: recorded, never silent, and play goes on
    fight.players = ["p2"]
    faults = len(crashlog.SESSION)
    n0 = fight.fact_seq
    sc.try_tame(e)
    got = new_facts(n0, "ability")
    new = crashlog.SESSION[faults:]
    check("with no fighter for the acting character, the fact names no one and the game records why (crashlog), and goes on",
          got and got[-1].by == "" and any(x.get("where") == "fight acting fighter" and "player" in x.get("error", "") for x in new),
          (got and got[-1].by, new))
finally:
    (taming.check, taming.chance, taming.bind_check, taming.bind_chance, combat.can_use, field_rules.ready_in, field_rules.start_cooldown) = held
    fight.players = ["player", "p2"]

game.store.save_combat(None)
ws.combat = None
game.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
