"""(f978) "I execute the prisoner" with a creature in view strikes the prisoner. on_attack began the fight with the creature before it
read whom the blow was for.
Held here: the target is the captive, by id and by name through a turn: put to death, no fight, the creature still in view; no target,
the creature, or a townsperson: the fight with the creature as before; an ability named as the first blow: the creature, as before.
Run: python tools/sim/named_prisoner_978_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import combat, routines
from llm.contracts import ActionIntent as A
from npc.models import NPC
import scenes.world as world_scene

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


PLACE = "tilted_plough"
g = simlib.campaign("named_prisoner_978_test", seed=9, location=PLACE, minutes=60)
ws, store = g.scene, g.store
ws.enter(PLACE)
routines.away = lambda *a, **k: False                   # who is here is the test's to say
FOUGHT = []
world_scene.CombatScene.begin = classmethod(lambda cls, scene, creature, *a, **k: FOUGHT.append(creature.id))
wolf = next(c for c in ws.world.bestiary.values() if "wolf" in c.id)


def case(target, text, opener="", through_turn=False):
    """A captive called Marek beside the character, a wolf in view: (what became of the captive, what was fought)."""
    with ws.operation("test", "a captive taken"):
        for pid in list(ws.player.prisoners):
            ws.drop_prisoner(store.load_npc(pid), "let go between cases")
        cap = ws.make_prisoner("Marek", "", kind="bandit")
    ws.combat = None
    ws.wildlife = (wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")])
    FOUGHT.clear()
    target = {"captive": cap.id}.get(target, target)
    if through_turn:
        stub.plan = [{"kind": "attack", "target": target, "summary": text}]
        ws.turn(text)
        stub.plan = None
    else:
        ws.on_attack(A(kind="attack", target=target), text, opener=opener)
    return "dead" if cap.id not in ws.player.prisoners and store.load_entity(f"captive:{cap.id}").state == "executed" else "held", list(FOUGHT)


struck, fought = ("dead", []), ("held", [wolf.id])
got = case("captive", "I execute the prisoner.")
check("the captive named, by id: put to death, and no fight", got == struck, got)
check("...and the creature is still in view", ws.wildlife is not None)
got = case("Marek", "I execute Marek.", through_turn=True)
check("the captive named by name, through a turn: put to death, and no fight", got == struck, got)
for target, what in (("", "no target"), ("wildlife", "the creature")):
    got = case(target, "I attack.")
    check(f"{what}: the fight with the creature, as before", got == fought, got)
bo = NPC(id="bo978", name="Bo Reed", people="human", role="farmer", location=PLACE)
store.save_npc(bo)
got = case(bo.id, "I attack Bo.")
check("a townsperson: the fight with the creature, as before", got == fought, got)
got = case("captive", "Firebolt at the prisoner.", opener="firebolt")
check("an ability named as the first blow: the creature, as before", got == fought, got)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
