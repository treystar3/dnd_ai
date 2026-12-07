"""(c107) Time, detection and distance belong to an encounter before either side chooses to fight."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 107)
simlib.install(stub)
simlib.quiet_console()

from engine import arcs, clock, combat, features


def play(ws, words, **intent):
    stub.plan = [intent]
    ws.turn(words)


def sight(ws, cid):
    cr = ws.world.bestiary[cid]
    f = combat.fighter_from_creature(cr, 1, "normal", "e1", cr.name, "far")
    ws.keep_quarry(ws.acting, "sight", cr, [f])
    return f.story_id


g = simlib.campaign("watch_c107", cls="warrior", seed=29, minutes=60, location="greywood")
w = g.scene
w.opening()
identity = sight(w, "wolf")
with patch.object(w, "resolve", return_value="success") as rolls:
    play(w, "I shadow the pack until they settle down to sleep.", kind="wait", approach="await_rest")
assert w.wildlife and not w.combat and w.wildlife[1][0].story_id == identity and rolls.called, "watch lost the pack or never checked concealment"
assert clock.period(w.minutes) == "midday", "watching should advance the clock to the group's rest"
w = g.reopen()
assert any("asleep" in label for label in w.in_view())
with patch.object(w, "resolve", return_value="success") as rolls:
    play(w, "I creep closer while they are asleep.", kind="other", approach="close_in")
assert w.wildlife and not w.combat and rolls.call_count == 1 and rolls.call_args.kwargs.get("extra"), "quiet movement uses the group's actual condition"
with patch.object(w, "resolve", return_value="success") as rolls:
    play(w, "I strike from my hiding place.", kind="attack", target="wildlife", checks=["stealth"])
assert w.combat and w.combat.fight.enemies()[0].story_id == identity and rolls.called, "the same group faces the existing surprise roll"
assert "unaware" in w.combat.fight.enemies()[0].statuses
g.close()

g = simlib.campaign("watch_people_c107", cls="warrior", seed=32, minutes=30, location="greywood")
w = g.scene
w.opening()
identity = sight(w, "bandit")
with patch.object(w, "resolve", return_value="failure"):
    play(w, "I follow them from cover.", kind="other", approach="shadow")
assert w.combat and w.combat.fight.enemies()[0].story_id == identity, "a hostile group that discovers the observer can initiate combat"
g.close()

g = simlib.campaign("watch_passive_c107", cls="warrior", seed=25, minutes=40, location="greywood")
w = g.scene
w.opening()
sight(w, "deer")
with patch.object(w, "resolve", return_value="failure"):
    play(w, "I edge closer.", kind="other", approach="close_in")
assert not w.combat and not w.wildlife, "a passive animal that detects the observer should escape"
sight(w, "skeleton")
start = w.minutes
with patch.object(w, "resolve", return_value="success"):
    play(w, "I watch until they fall asleep.", kind="wait", approach="await_rest")
assert w.wildlife and w.minutes - start <= 60, "a sleepless group cannot be made to sleep"
play(w, "I leave them alone.", kind="other", approach="withdraw")
assert not w.wildlife and not w.combat
g.close()

g = simlib.campaign("watch_camp_c107", cls="warrior", seed=27, location="greywood")
w = g.scene
w.opening()
with w.operation("test", "known lookout"):
    platform = features.register(w, "greywood", "the timber platform", "ruin", "A platform above the path.", "known", "authored",
                                 extra={"holds": "none"})
arc = {"id": "c107", "template": "smuggling_ring", "nodes": []}
node = {"id": "watch", "kind": "lair"}
tpl = arcs.TEMPLATES[arc["template"]]
with patch.object(w, "story_node", return_value={}):
    camp = node["camp"] = w.camp_build(arc, node, tpl)
    guards = [dict(guard) for guard in camp["guards"]]
    xp = w.player_of(w.acting).character.xp
    with patch.object(w, "camp_ctx", return_value=({}, arc, node)), patch.object(w, "camp_roll", return_value="success"):
        with patch.object(stub, "a_CampIntent", return_value={"kind": "close_in", "target": platform.ref}):
            w.turn("I creep past the guards to the timber platform.")
        assert w.player_of(w.acting).spot == platform.ref, "quiet movement reaches the named local feature"
        assert not w.combat and camp["guards"] == guards and xp == w.player_of(w.acting).character.xp, "quiet travel must leave the guards and rewards alone"
        w.turn("I watch from cover until they fall asleep.")
        assert clock.is_dark(w.minutes) and camp["guards"] == guards and not w.combat
        w.turn("I quietly knock out a guard.")
        assert camp["removed"] == 1, "an explicitly requested takedown still uses the camp's rules"
g.close()
print("ok   encounter watch", file=sys.__stdout__)
