"""(c112) The elapsed wait and the encounter interrupting it reach the player in one telling."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import clock, combat, encounters
from scenes import world

stub = simlib.Stub("ranger", 12)
simlib.install(stub)
shown = simlib.quiet_console()
bad = []


def check(label, ok, detail):
    print(("ok   " if ok else "FAIL ") + label, "" if ok else detail)
    if not ok:
        bad.append(label)


def wait(case, foe=""):
    game = simlib.campaign("interrupted_wait_c112_" + case, location="greywood", seed=12, minutes=40)
    try:
        scene = game.scene
        scene.opening()
        hit = None
        if foe:
            creature = scene.world.bestiary[foe]
            hit = creature, [combat.fighter_from_creature(creature, 1, "normal", "e1", creature.name)]
        stub.plan = [{"kind": "wait", "wait_minutes": 120}]
        text = "I rest here for two hours."
        shown.clear()
        start = scene.minutes
        with patch.object(encounters, "roll", return_value=hit), patch.object(world, "fresh", wraps=world.fresh) as writer:
            scene.play(text)
        passages = list(dict.fromkeys((args[0], args[2].split("GAME EVENT: ", 1)[-1].splitlines()[0])
                                      for args, kw in writer.call_args_list if args[0] in ("narrate", "combat_opening")))
        expected = 60 if hit else 120
        check(case + " advances to the actual stopping time", scene.minutes == start + expected, scene.minutes)
        check(case + " has a single telling with the elapsed time",
              len(passages) == 1 and clock.describe_duration(expected) in passages[0][1]
              and sum(kind == "narrate" for kind, _ in shown) == 1, [p[0] for p in passages])
        if hit:
            check(case + " shows and saves the actual foe", any(task == "combat_opening" and foe in event.lower() for task, event in passages)
                  and scene.combat and game.reopen().combat.fight.enemies()[0].creature == foe, passages)
        else:
            check("a peaceful rest keeps its ordinary narration", passages[0][0] == "narrate" and not scene.combat, passages)
    finally:
        game.close()


wait("animal", "wolf")
wait("people", "bandit")
wait("quiet")

game = simlib.campaign("attack_search_c112", location="greywood", seed=12)
try:
    scene = game.scene
    scene.opening()
    creature_id = encounters.ensure_roster(scene.store, scene.world, "greywood")[0]
    creature = scene.world.bestiary[creature_id]
    foe = combat.fighter_from_creature(creature, 1, "normal", "e1", creature.name)
    stub.plan = [{"kind": "attack", "target": creature.name}]
    shown.clear()
    with patch.object(encounters, "roll", return_value=(creature, [foe])):
        scene.play(f"I attack the {creature.name} with my bow.")
    check("finding a target to attack tells its approach and opening once",
          sum(kind == "narrate" for kind, _ in shown) == 1 and scene.combat
          and game.reopen().combat.fight.enemies()[0].creature == creature_id, shown)
finally:
    game.close()

game = simlib.campaign("attack_trail_c112", location="greywood", seed=42)
try:
    scene = game.scene
    scene.opening()
    creature_id = encounters.ensure_roster(scene.store, scene.world, "greywood")[0]
    creature = scene.world.bestiary[creature_id]
    stub.plan = [{"kind": "attack", "target": creature.name}]
    attempt = f"I shoot the {creature.name} with my bow."
    with patch.object(encounters, "roll", return_value=None), patch.object(world, "fresh", wraps=world.fresh) as writer:
        scene.play(attempt)
    searches = [call.args[2] for call in writer.call_args_list if call.args[0] == "narrate"]
    check("an attack with no target describes the search the hunter actually performed",
          scene.fresh_trail() and not scene.combat and searches and all(attempt not in request for request in searches), searches[:1])
finally:
    game.close()
sys.exit(1 if bad else 0)
