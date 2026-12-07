"""Equipment effects use the attack, opposed action and companion keeper that earned them."""
import random
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 3))
from core.models import Companion, ItemProperty
from engine import combat as C, damage, items
from services.fight import FightService

failures = []
def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failures.append(label)

def fighter(fid, side, **extra):
    fields = dict(id=fid, name=fid, side=side, level=10, attrs={a: 10 for a in C.ATTRIBUTES},
                  hp=1000, max_hp=1000, armor=0, ward=0, weapon_damage=30)
    return C.Fighter(**(fields | extra))

def gear_user(base, material="", prop=""):
    c, _ = simlib.make_character("warrior", random.Random(4))
    i = items.make(base, "rare", 10, material=material)
    if prop:
        i.properties = [ItemProperty(modifies=prop, trigger="always", magnitude=100)]
    c.equipment = {items.base_of(i).slot: i}
    c.passives = []
    return c

def strike(c, kind, *, relic=False, charging=False):
    p = C.fighter_from_character(c)
    e = fighter("enemy", "enemy")
    if charging:
        e.charging = {"move": {"id": "star", "resource": "mana"}, "left": 1}
    p.spell_kind = kind
    f = C.Combat(fighters=[p, e])
    C.apply_damage(f, p, e, 1, "strikes", random.Random(0), reliable=True, weapon=not relic)
    return e

for base in ("dagger", "wand"):
    c = gear_user(base, prop="ignite_chance")
    for kind, relic, expected in [("", False, True), ("channel", False, True), ("spell", False, False), ("", True, False)]:
        check(f"{base} {kind or ('relic' if relic else 'basic')} Ignite", ("burning" in strike(c, kind, relic=relic).statuses) == expected)
old_armor = gear_user("studded", prop="ignite_chance")
check("saved cache armor keeps its wearer effect on a spell", "burning" in strike(old_armor, "spell").statuses)

ghost = gear_user("longbow", "ghostwood")
check("ghostwood hits an enemy preparing magic harder", strike(ghost, "", charging=True).hp < strike(ghost, "").hp)

def controls(hp):
    p = C.fighter_from_character(gear_user("plate", "jadesteel"))
    p.hp = p.max_hp * hp
    e = fighter("mage", "enemy")
    fight = C.Combat(fighters=[p, e])
    return ([C.contest(e, p, ["wisdom"], random.Random(i), fight) for i in range(160)],
            [C.resist(e, p, ["wisdom"], random.Random(i), fight) for i in range(160)])
healthy, low = controls(1), controls(.20)
check("low-health gear helps both graded and binary Resolve", low[0].count("full") < healthy[0].count("full") and sum(low[1]) > sum(healthy[1]))

def party():
    a = fighter("first", "player")
    b = fighter("second", "player", legendary={"lifeline": 1, "lifebinder": 50, "guardian": 30},
                bonuses=[C.Bonus(modifies="companion_durability", trigger="always", magnitude=100)])
    left = fighter("wolf", "ally", hp=100, summon_form="bound", summon_owner=a.id)
    right = fighter("hound", "ally", hp=100, summon_form="bound", summon_owner=b.id)
    hire = fighter("hire", "ally", hp=100, ally_role="fighter")
    e = fighter("enemy", "enemy")
    return C.Combat(fighters=[a, b, left, right, hire, e], players=[a.id, b.id]), a, b, left, right, hire, e
f, a, b, left, right, hire, e = party()
for pet, expected in [(left, 100), (right, 35), (hire, 100)]:
    blow = damage.Blow(f, pet, 100, e, random.Random(0))
    damage.guardian(blow)
    damage.companion_durability(blow)
    check(f"keeper defense for {pet.id}", blow.amount == expected)
C.apply_damage(f, b, e, 1, "hits", random.Random(0), reliable=True)
check("lifebinder heals only its own companion", right.hp > 100 and left.hp == hire.hp == 100)
for pet, saved in [(left, False), (right, True), (hire, False)]:
    blow = damage.Blow(f, pet, 500, e, random.Random(0))
    check(f"lifeline for {pet.id}", (not damage.lifeline(blow)) == saved)

c = gear_user("dagger", prop="ignite_chance")
c.equipment.update(old_armor.equipment)
p = C.fighter_from_character(c)
def ignite_chances(f):
    return [C.contact_bonus(f, "ignite_chance", {"always"}, source) for source in (f.weapon_uid, "", "other blade")]

check("a different weapon gets only the historic armor chance", ignite_chances(p) == [200, 100, 100])
p = C.Fighter.model_validate_json(p.model_dump_json())
check("equipment sources survive a fight reload", ignite_chances(p) == [200, 100, 100])
p.weapon_uid = ""
for b in p.bonuses:
    b.weapon_uid = None
p.hp -= 1
hp = p.hp
C.recover_contact_sources(p, c)
C.recover_contact_sources(p, c)
check("an older fight recovers both sources exactly once and keeps its wounds", p.hp == hp and ignite_chances(p) == [200, 100, 100])

armor_roll = c.equipment["body"].properties[0]
armor_roll.magnitude = 35
old_fighter = C.fighter_from_character(c)
for saved in old_fighter.bonuses:
    saved.weapon_uid = None
old_fighter.weapon_uid = ""
c.equipment = dict(reversed(list(c.equipment.items())))
C.recover_contact_sources(old_fighter, c)
check("old slots saved in a different order recover the right spell chance",
      old_fighter.weapon_uid == c.equipment["main_hand"].uid
      and C.contact_bonus(old_fighter, "ignite_chance", {"always"}, "") == 35)

c.id = "second"
c.companions = [Companion(id="tame", name="Fenn")]
lead = gear_user("wand")
lead.id = "leader"
first = C.fighter_from_character(lead)
second = C.fighter_from_character(c, c.id)
tame = fighter("ally_tame", "ally")
fight = C.Combat(fighters=[first, second, tame], players=[first.id, second.id])
service = FightService(None, None, None, random.Random(0), None, None, lambda: 0, characters=[lead, c])
service.bind_keepers(fight)
loaded = C.Combat.model_validate_json(fight.model_dump_json())
check("a second player's tamed animal keeps its owner across reload", C.keeper_of(loaded, loaded.get("ally_tame")).id == "second")
check("Packbond describes an independent chance for each companion", "each of your companions" in items.LEGENDARY["packbond"].description.lower())
f, a, b, left, right, hire, e = party()
b.legendary["bulwark"] = 1
picks = {C.enemy_target(f, [a, b, left, right, hire], random.Random(i)).id for i in range(250)}
check("Bulwark draws attacks from its own companion", picks == {a.id, b.id, left.id, hire.id})
check("an unreachable keeper cannot draw the attack", C.enemy_target(f, [right], random.Random(0)) is right)
b.legendary["taunt"] = 1
check("a reachable second player's taunt draws the attack",
      all(C.enemy_target(f, [a, b, right], random.Random(i)) is b for i in range(40)))
check("an unreachable taunter has no priority", C.enemy_target(f, [left], random.Random(0)) is left)
print(f"{len(failures)} failures")
sys.exit(bool(failures))
