"""(c104) A scout who sees a roadside threat first can act, leave, or be discovered by the same group."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 104)
simlib.install(stub)
simlib.quiet_console()

from core.models import Passive
from engine import combat, encounters, roads

bad = []


def check(label, ok):
    print(("ok   " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        bad.append(label)


def turn(w, text, **action):
    stub.plan = [action]
    try:
        w.turn(text)
    finally:
        stub.plan = None


def walk(g, scout):
    w = g.scene
    r = next(r for r in g.world.roads.values() if r.from_ != r.to and roads.nearby_wilds(g.world, r.from_, r.to)
             and g.world.travel_minutes(r.from_, r.to) >= 180)
    w.enter(r.from_)
    if scout:
        w.player.character.passives.append(Passive(id="c104_scout", name="Scout Ahead", description="test",
                                                  tier="light", mechanic="scout_ahead"))
    g.store.save_player(w.player)
    name = g.world.places[r.to].name
    creature = g.world.bestiary["goblin"]
    def encounter(*args, **kwargs):
        return creature, [combat.fighter_from_creature(creature, 1, "normal", "e1")]
    with patch.dict(roads.R, {"hostile": 100.0, "hostile_max": 1.0, "chance_per_leg": 1.0}), patch.object(encounters, "roll", side_effect=encounter):
        turn(w, f"I walk to {name}.", kind="move", destination=r.to)
    return w, r


for choice in ("ambushed", "attack", "detected", "onward", "back"):
    g = simlib.campaign(f"scout_{choice}_c104", seed=18)
    w, r = walk(g, choice != "ambushed")
    road = w.player.road or {}
    check(f"{choice}: the road event stops at a real place", bool(road) and road["id"] == w.player.location)
    if choice == "ambushed":
        check("without Scout Ahead the ambush immediately enters combat", w.combat and not w.wildlife)
    else:
        check("Scout Ahead stops with the group in sight before any combat", w.wildlife and not w.combat)
        if w.wildlife and not w.combat:
            first = w.wildlife[1][0].story_id
            w = g.reopen()
            check("the same scouted enemies and both real ends reopen", w.wildlife and first == w.wildlife[1][0].story_id
                  and w.player.road["from"] in g.world.places and w.player.road["to"] in g.world.places and not w.walk_due())
            if choice == "attack":
                turn(w, "I fall on them from hiding.", kind="attack", target="wildlife")
            elif choice == "detected":
                with patch.object(w, "resolve", return_value="failure"):
                    turn(w, "I sneak up close to them.", kind="other", approach="close_in")
            else:
                destination = road["from"] if choice == "back" else road["to"]
                with patch.dict(roads.R, {"chance_per_leg": 0.0}), patch.object(encounters, "roll", return_value=None):
                    turn(w, f"I walk to {g.world.places[destination].name}.", kind="move", destination=destination)
                check(f"a scout can walk {choice} without a fight and the old group goes with the stop",
                      w.player.location == destination and not w.combat and not w.wildlife and not w.player.hunt)
            if choice in ("attack", "detected"):
                fight = w.combat.fight if w.combat else None
                check(f"{choice}: the actual scouted group enters combat", fight and any(e.story_id == first for e in fight.enemies()))
                if fight:
                    surprise = "unaware" in fight.enemies()[0].statuses
                    concealed = "concealed" in fight.player.position_tags
                    check(f"{choice}: the Scout Ahead opening belongs only to an undiscovered scout",
                          surprise == (choice == "attack") and concealed == (choice == "attack"))
    g.close()
sys.exit(1 if bad else 0)
