"""(c125) A wait tells the same elapsed time the acting character will find on reopening, including at a fight opening."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from core.interrupts import Interrupt
from engine import clock, combat, encounters, observation_answers, pools

stub = simlib.Stub("ranger", 12)
simlib.install(stub)
shown = simlib.quiet_console()
errors = []


def check(label, ok, detail):
    print(("ok   " if ok else "FAIL ") + label, "" if ok else detail)
    if not ok:
        errors.append(label)


def play(case, arm, text, source, planned, expected, duration, foe=""):
    game = simlib.campaign("observation_wait_c125_" + case, location="greywood", seed=12, minutes=40)
    try:
        scene = game.scene
        scene.opening()
        start = scene.minutes
        hit = None
        if foe:
            creature = scene.world.bestiary[foe]
            hit = creature, [combat.fighter_from_creature(creature, 1, "normal", "e1", creature.name)]
        stub.plan = [dict(kind="wait", wait_minutes=planned, wait_source=source)]
        shown.clear()
        with patch.object(observation_answers, "mode", return_value=arm), patch.object(encounters, "roll", return_value=hit):
            scene.play(text)
        ended = scene.minutes - start
        passages = [text for kind, text in shown if kind == "narrate"]
        ops = scene.store.load_operations()["ops"]
        waits = [r for op in ops for r in op["rows"] if "elapsed_minutes" in r]
        check(case + " committed duration", ended == expected, ended)
        if arm in ("engine", "composed"):
            check(case + " one actor-owned elapsed record", len(waits) == 1 and waits[0]["elapsed_minutes"] == expected
                  and waits[0]["of"] == scene.acting and waits[0]["interrupted"] == bool(foe), waits)
            check(case + " tells the committed interval once", len(passages) == 1 and passages[0].count(duration) == 1, passages)
            if foe:
                check(case + " reveals the actual interruption after elapsed time", foe in passages[0].lower()
                      and passages[0].index(duration) < passages[0].lower().index(foe), passages)
        else:
            check(case + " control keeps its existing operation rows", not waits, waits)
        reopened = game.reopen()
        check(case + " reopened clock and encounter", reopened.minutes == start + expected and
              ((reopened.combat.fight.enemies()[0].creature == foe) if foe else not reopened.combat), reopened.minutes)
    finally:
        game.close()


play("quiet", "engine", "I take four quiet minutes here.", "four quiet minutes", 4, 4, "4 minutes")
play("different", "engine", "I linger for nine uneventful minutes.", "nine uneventful minutes", 9, 9, "9 minutes")
play("context", "engine", "I would like four quiet minutes right here.", "four quiet minutes right here", 4, 4, "4 minutes")
play("dropped_modifier", "engine", "I stay here for eleven silent minutes.", "eleven minutes", 11, 11, "11 minutes")
play("unseen_speaker", "engine", "They said six hours. I wait three slow minutes here.", "three slow minutes", 3, 3, "3 minutes")
play("ambush", "engine", "I wait for two hours.", "two hours", 120, 60, "1 hour", foe="wolf")
play("outlaws", "composed", "I wait for two hours.", "two hours", 120, 60, "1 hour", foe="bandit")
play("control", "off", "I take four quiet minutes here.", "", 4, 30, "")
play("shadow_count", "count", "I take four quiet minutes here.", "", 4, 30, "")

for original, source in [("They counted eight lanterns before I waited.", "eight minutes"),
                         ("I said four quiet minutes; she answered four long minutes.", "four minutes"),
                         ("The price was two coppers an hour.", "an hour"),
                         ("I take fourteen quiet minutes here.", "four minutes"),
                         ("I wait by four posts. Minutes go by.", "four minutes")]:
    check("an unsupported duration cannot borrow these words: " + original, clock.wait_source(original, source) == "", source)

original = "At two coppers AN HOUR, I wait for an\tHour."
check("copies original spacing and case from the interval outside the quoted rate",
      clock.wait_source(original, "an hour") == "an\tHour", clock.wait_source(original, "an hour"))

for text, expected in [("I wait for nine deer for five slow minutes here.", 5),
                       ("three quiet minutes or five minutes", None),
                       ("two and a half hours", 150)]:
    check("engine finds a single valued interval in " + text, clock.sourced_wait(text, text, 0) == expected, expected)


def peaceful_sleep():
    game = simlib.campaign("observation_wait_c125_sleep", location="willowmead", seed=12, minutes=1240)
    try:
        scene = game.scene
        scene.opening()
        me = scene.player_of(scene.acting)
        me.character.health = pools.maximum(me.character, "health") * 0.2
        scene.store.save_player(me)
        before = {person.id for person in scene.present}
        stub.plan = [dict(kind="wait", wait_minutes=360, wait_source="six hours")]
        shown.clear()
        with patch.object(observation_answers, "mode", return_value="engine"):
            scene.play("I sleep for six hours.")
        page = " ".join(text for kind, text in shown if kind == "narrate")
        arrived = [n for n in scene.present if n.id not in before]
        check("sleep preserves the wounds that healed and the change of light",
              "6 hours" in page and "wounds" in page and clock.period(scene.minutes) in page, page)
        check("the sleeper can see a newly present resident by a name they know",
              any(n.label(scene.acting) in page for n in arrived) and all(n.name not in page for n in arrived), page)
        reopened = game.reopen()
        rested = reopened.player_of(reopened.acting).character
        check("the recovered health and resting place survived reopening",
              pools.current(rested, "health") >= 0.8 * pools.maximum(rested, "health") and rested.last_rest == "willowmead",
              (rested.health, rested.last_rest))
    finally:
        game.close()


peaceful_sleep()


def deferred_wait():
    game = simlib.campaign("observation_wait_c125_deferred", location="greywood", seed=12, minutes=40)
    try:
        scene = game.scene
        scene.opening()
        stub.plan = [dict(kind="look")]
        shown.clear()
        with patch.object(observation_answers, "mode", return_value="engine"):
            scene.play("Five quiet minutes can wait. For now, I look at the trees.")
        rows = [r for op in scene.store.load_operations()["ops"] for r in op["rows"]]
        pages = [p for k, p in shown if k == "narrate"]
        check("a deferred wait cannot claim a receipt on the action the player actually takes",
              pages and not any(r.get("wait_line") for r in rows) and scene.minutes - 40 != 5, (rows, pages, scene.minutes))
    finally:
        game.close()


deferred_wait()


def recover(kind):
    game = simlib.campaign("observation_wait_c125_recovery_" + kind.replace(":", "_"), location="greywood", seed=12, minutes=40)
    try:
        scene = game.scene
        scene.opening()
        start = scene.minutes
        creature = scene.world.bestiary["wolf"]
        hit = creature, [combat.fighter_from_creature(creature, 1, "normal", "e1", creature.name)]
        stub.plan = [dict(kind="wait", wait_minutes=120, wait_source="two hours")]
        game.crash_after_commit(kind)
        crashed = False
        with patch.object(observation_answers, "mode", return_value="engine"), patch.object(encounters, "roll", return_value=hit):
            try:
                scene.play("I wait for two hours.")
            except Interrupt:
                crashed = True
            shown.clear()
            scene = game.reopen()
        pages = [t for k, t in shown if k == "narrate" and "1 hour" in t]
        check(kind + " recovers exactly one wait and opening", crashed and len(pages) == 1 and "wolf" in pages[0].lower()
              and scene.minutes - start == 60 and scene.combat.fight.enemies()[0].creature == "wolf", shown)
        shown.clear()
        reloaded = game.reopen(opening=False)
        check(kind + " leaves no undelivered wait on the next reopen", not reloaded.recover_unshown() and not shown, shown)
    finally:
        game.close()


recover("action:wait")
recover("opening")
sys.exit(1 if errors else 0)
