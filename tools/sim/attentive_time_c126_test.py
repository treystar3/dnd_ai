"""(c126) A stationary watch spends active time only until its actual stopping point."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, clock, combat, encounters

simlib.install(simlib.Stub("ranger", 126))
simlib.quiet_console()


def check(ok, message, details=None):
    if not ok:
        raise AssertionError(f"{message}: {details}")
    print("ok   " + message)


def play(case, duration, *, stage="", age=0, concealed=False, until_rest=False, risk=(), at=540, degree="success"):
    game = simlib.campaign("attentive_time_c126_" + case, location="greywood", minutes=at, seed=126)
    try:
        scene = game.scene
        scene.opening()
        who = scene.acting
        me = scene.player_of(who)
        me.character.health = 2
        me.character.fatigue = 42
        spot = me.spot
        deer = scene.world.bestiary["deer"]
        pack = [combat.fighter_from_creature(deer, 1, "normal", "e1", deer.name)]
        if stage:
            lead = scene.keep_quarry(who, stage, deer, pack)
            lead["minutes"] -= age
            if scene.wildlife:
                scene.wildlife_at = lead["minutes"]
        scene.store.save_player(me)
        callbacks = []
        def encounter(store, world, place, chance, rng):
            i = len(callbacks)
            callbacks.append((scene.minutes, chance))
            if i < len(risk) and risk[i]:
                creature = world.bestiary[risk[i]]
                return creature, [combat.fighter_from_creature(creature, 1, "normal", "visitor", creature.name)]

        with actor.bind(scene.actor), patch.object(encounters, "roll", side_effect=encounter), \
                patch.object(scene, "resolve", return_value=degree) as stealth, patch.object(scene, "narrate"):
            method = scene.attentive_watch
            with scene.operation("action:look", "A stationary watch") as op:
                method(who, "A stationary watch", duration, quarry=bool(stage), concealed=concealed, until_rest=until_rest)
        check(op.state == "committed", case + " committed", op.failure)
        halted = scene.halted
        restored = game.reopen()
        saved = restored.player_of(who)
        check(saved.location == "greywood" and saved.spot == spot, case + " stayed at the same position")
        row = next(r for r in op.rows if "wait_line" in r)
        check(row["elapsed_minutes"] == restored.minutes - at and row["of"] == who, case + " elapsed and reopened clock agree", row)
        return dict(minutes=restored.minutes - at, health=saved.character.health, fatigue=saved.character.fatigue,
                    hunt=saved.hunt, approach=saved.field.get("approach"), interrupted=row["interrupted"],
                    halted=halted, rolls=stealth.call_count, risks=callbacks, stop=row["stop"], rows=op.rows,
                    enemies=[e.creature for e in restored.combat.fight.enemies()] if restored.combat else [])
    finally:
        game.close()


quiet = play("quiet", 90, risk=("deer", None))
check(quiet["minutes"] == 90 and quiet["rolls"] == 0 and not quiet["approach"] and not quiet["enemies"],
      "a stationary watch without quarry grants no concealment and continues through a passive encounter", quiet)
check(quiet["health"] == 2 and quiet["fatigue"] >= 42, "active time earns no rest recovery", quiet)
check(quiet["risks"] == [(600, encounters.E["chance_per_hour"]), (630, encounters.E["chance_per_hour"] / 2)],
      "one risk roll for the first hour and one for the remaining half hour", quiet)

brief = play("brief", 5, stage="sight")
check(brief["minutes"] == 5 and brief["hunt"]["minutes"] == 540 and brief["rolls"] == 0 and not brief["approach"],
      "a plain five-minute watch keeps the same sighting without following or hiding", brief)
hidden = play("hidden", 5, stage="sight", concealed=True)
check(hidden["rolls"] == 1 and hidden["approach"] and not hidden["approach"]["close"] and hidden["hunt"]["minutes"] == 540,
      "chosen concealment checks stealth once and keeps the stationary quarry timestamp and range", hidden)
lost = play("loss", 90, stage="sight", age=encounters.E["in_view_minutes"] - 4)
check(lost["minutes"] == 5 and not lost["hunt"] and lost["halted"] and not lost["approach"],
      "loss of visual contact stops at the first expired minute", lost)
faded = play("faded", 15, stage="tracks", age=encounters.E["trail"]["fresh_minutes"] - 2)
check(faded["minutes"] == 3 and not faded["hunt"] and faded["halted"],
      "a watched trail can expire without an extra hour passing", faded)
shelter = play("detected", 15, stage="sight", concealed=True, degree="failure")
check(not shelter["hunt"] and shelter["halted"] and not shelter["approach"] and not shelter["enemies"],
      "a passive group can detect the observer and escape", shelter)

ambush = play("ambush", 90, risk=(None, "wolf"))
check(ambush["minutes"] == 90 and ambush["interrupted"] and ambush["enemies"] == ["wolf"] and ambush["halted"],
      "a hostile final tick opens combat with the actual interrupter", ambush)
bedtime = clock.minutes_until(540, "night") + 540
rested = play("natural_rest", None, stage="sight", at=bedtime - 3, until_rest=True)
check(rested["minutes"] == 3 and not rested["halted"] and rested["stop"] == "observed_rest" and rested["hunt"],
      "stationary observer stops when an observable rest period begins", rested)
tie = play("loss_on_rest", None, stage="sight", at=bedtime - 3, age=encounters.E["in_view_minutes"] - 2, until_rest=True)
check(tie["minutes"] == 3 and tie["halted"] and tie["stop"] == "lost_contact" and not tie["hunt"],
      "contact loss on the rest boundary denies a dependent opportunity", tie)
already = play("already_resting", None, stage="sight", at=bedtime, until_rest=True)
check(already["minutes"] == 0 and already["stop"] == "observed_rest" and not already["risks"],
      "an already satisfied stopping condition costs no time or encounter roll", already)
