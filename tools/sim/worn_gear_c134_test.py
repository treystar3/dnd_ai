"""Worn stat rolls, armor set thresholds, escape and recovery (c134)."""
import math
import random
import sys

sys.path.insert(0, ".")
import simlib

simlib.install(simlib.Stub("warrior", 3))
from core.models import ItemProperty, Passive
from engine import checks, combat, crafting, items, pools, sets

failed = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        failed.append(name)


char, _ = simlib.make_character("warrior", random.Random(134))
char.passives = []
char.equipment = {}


def piece(base, material, level=1):
    return items.make(base, item_level=level, material=material)


helmet = piece("iron_helm", "iron", 110)
orb = piece("scrying_orb", "iron", 90)
shield = piece("buckler", "iron", 90)
check("an off-hand focus cannot complete an iron armor set", not sets.active({"head": helmet, "off_hand": orb}))
armor = {"head": helmet, "off_hand": shield}
check("the same material on a shield does complete the set", [(s, n) for s, n, _ in sets.active(armor)] == [("iron", 2)])
actual = sets.effects(armor)[0]
check("set inspection shows the flat amount used in combat", actual.flat and items._describe_effect(actual) in " ".join(sets.summary(armor)))

for material, bases, stat, trigger in [
    ("wolf_hide", ("leather_cap", "leather"), "stealth", "in_wilderness"),
    ("courtiers_velvet", ("seers_cowl", "robe"), "persuasion", "in_conversation"),
]:
    char.equipment = {slot: piece(base, material) for slot, base in zip(("head", "body"), bases)}
    triggers = {"always", trigger}
    item_points = sum(e.magnitude for i in char.equipment.values() for e in items.effects(i)
                      if e.modifies == stat and e.trigger in triggers)
    set_points = sum(e.magnitude for e in sets.effects(char.equipment) if e.modifies == stat and e.trigger in triggers)
    got = checks.gear_points(char, stat, triggers)
    check(f"{material} supplies each piece and its earned threshold once", set_points > 0 and got == item_points + set_points)
    outside = sum(e.magnitude for i in char.equipment.values() for e in items.effects(i) if e.modifies == stat and e.trigger == "always")
    check(f"{material} keeps its condition", checks.gear_points(char, stat, {"always"}) == outside)
    char.equipment.pop("body")
    single = sum(e.magnitude for e in items.effects(char.equipment["head"]) if e.modifies == stat and e.trigger in triggers)
    check(f"{material} loses the threshold when a piece is removed", checks.gear_points(char, stat, triggers) == single)

gloves = piece("leather_gloves", "rawhide")
gloves.properties = [ItemProperty(modifies="crafting", magnitude=6)]
char.equipment = {"hands": gloves}
check("work gloves contribute to the maker's skill", crafting.effective_skill(char) == char.crafting_skill + 6)
gloves.properties[0].trigger = "in_settlements"
try:
    in_town = crafting.effective_skill(char, {"in_settlements"})
    in_wild = crafting.effective_skill(char, {"in_wilderness"})
    check("conditional crafting gear follows the actual workshop location", in_town - in_wild == 6)
except TypeError:
    check("crafting accepts the workshop conditions", False)

boots = piece("boots", "rawhide")
char.equipment = {"feet": boots}


def flight(night=False):
    wearer = combat.fighter_from_character(char, "runner")
    enemy = combat.fighter_from_character(char, "pursuer")
    enemy.side = "enemy"
    fight = combat.Combat(fighters=[wearer, enemy], player_acted=True, round=2, conditions=["at_night"] if night else [])
    return combat.flee_chance(fight, wearer)


plain = flight()
boots.properties = [ItemProperty(modifies="movement", magnitude=6, trigger="at_night")]
check("escape odds use the mover's active movement points", flight(True) == plain + 6 and flight(False) == plain)
boots.properties[0].magnitude = 100
check("movement cannot exceed the established flight ceiling", flight(True) == 95)

def recover(equipment):
    char.equipment = equipment
    char.stamina = char.health = char.mana = 0
    pools.recover(char, 5)
    return {pool: getattr(char, pool) / pools.maximum(char, pool) for pool in pools.POOLS}


plain = recover({})
heavy = piece("plate", "iron")
medium = piece("wooden_shield", "pine")
for gear, category in [({"off_hand": medium}, "medium"), ({"body": heavy, "off_hand": medium}, "heavy")]:
    gains = recover(gear)
    ratio = gains["stamina"] / plain["stamina"]
    check(f"{category} armor applies its stamina recovery rate once", math.isclose(ratio, items.RULES["weight_classes"][category]["stamina_recovery"]))
    check(f"{category} armor preserves health and mana recovery", all(math.isclose(gains[p], plain[p]) for p in ("health", "mana")))

heavy.source = "your own work"
char.passives = [Passive(id="fitted", name="Shaped to You", description="Fitted armor", tier="light", mechanic="shaped_to_you")]
gains = recover({"body": heavy, "off_hand": medium})
check("fitted armor leaves the next heaviest penalty in force",
      math.isclose(gains["stamina"] / plain["stamina"], items.RULES["weight_classes"]["medium"]["stamina_recovery"]))
print("FAILED" if failed else "ALL PASS", failed)
sys.exit(bool(failed))
