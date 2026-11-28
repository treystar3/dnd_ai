"""(c114) A bow technique aimed at ground pays once and rolls against each occupant."""
import random
import sys

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 114)
simlib.install(stub)
from character import kit
from core.models import Ability
from engine import battlefield as bf, combat as C, items
from scenes.combat_scene import CombatScene, service_of
from services.fight import RoundIntent

bad = []


def check(label, ok, detail=None):
    print(("PASS " if ok else "FAIL ") + label, "" if ok else detail)
    if not ok:
        bad.append(label)


g = simlib.campaign("volley", seed=114, location="south_fields")
character = g.player.character
ability = Ability(id="summer_rain", name="Summer Rain", description="Choose an area within bowshot.",
                  resource="stamina", tier="moderate", reach="ranged", effect="damage", cost=0, cooldown=0,
                  context="combat", martial_form="volley")
character.actives = [ability]
character.passives = []
character.concept = character.combat_identity = "a spearman from the coast"
check("a bow technique supplies a usable starting weapon even when the concept names a spear",
      "bow" in items.CATALOG[kit.choose_weapon(character, character.concept)].tags)
character.equipment = {"main_hand": items.make("shortbow", "common")}
field = bf.Battlefield(
    zones={z: bf.BattleZone(id=z, name=z.title(), tags=tags) for z, tags in
           (("yard", []), ("gate", []), ("wagon", []), ("fog", ["concealed"]), ("vault", []), ("ford", []))},
    edges=[bf.BattleEdge(a="yard", b=z) for z in ("gate", "wagon", "fog", "ford")], start="yard")


def fighter(fid, side, zone, **stats):
    return C.Fighter(id=fid, name=fid.title(), side=side, zone_id=zone, hp=500, max_hp=500, level=1,
                     attrs={"dexterity": 10, "strength": 10}, **stats)


def setup():
    archer = C.fighter_from_character(character, "ranger")
    archer.zone_id = "yard"
    fighters = [fighter("leader", "player", "wagon"), archer, fighter("friend", "ally", "gate", armor=20),
                fighter("ash", "enemy", "gate", position_tags=["covered"]), fighter("brin", "enemy", "gate"),
                fighter("scout", "enemy", "wagon"), fighter("gone", "enemy", "gate", fled=True)]
    return C.Combat(players=["leader", archer.id], fighters=fighters, battlefield=field, record=True)


def intent(zone):
    return RoundIntent(kind="ability", ability=ability.id, actor="ranger", target="scout", zone=zone)


service = service_of(g.scene, dice=random.Random(21))
fight = setup()
me = fight.get("ranger")
move = me.moves[0]
cost = C.cost_of(me, move, fight)
out = service.round(fight, intent("gate"))
arrows = [a for a in fight.facts if a.by == me.id and a.kind == "blow"]
check("the round fires once at the ally and both bandits, leaving the scout and departed bandit clear",
      out.kind == "round" and [a.on for a in arrows] == ["friend", "ash", "brin"], [a.on for a in arrows])
uses = [a for a in fight.facts if a.kind == "ability" and a.by == me.id and a.what == move.id]
check("one named ground and one stamina payment are recorded for the acting character",
      len(uses) == 1 and uses[0].figures.get("zone") == "gate" and uses[0].figures.get("paid_stamina") == -cost, uses)

fight = setup()
me, move = fight.get("ranger"), fight.get("ranger").moves[0]
reference = fight.model_copy(deep=True)
plain = reference.get("ranger")
rng = random.Random(0)
for victim in ("friend", "ash", "brin"):
    C.apply_damage(reference, plain, reference.get(victim), C.RULES["damage"]["multiplier"][move.tier] * .70,
                   f"uses {move.name} on", rng, how=f"with {move.name}")
before = me.stamina
C.act_ability(fight, me, move, fight.get("scout"), random.Random(0), zone="gate")
def measurements(f):
    return [(h["dfn"], h["roll"], h["chance"], h["outcome"], h.get("base"), h.get("defence"), h.get("final")) for h in f.hits]
check("independent bow rolls, personal cover, armor, pre-mitigation multiplier and HP match three regular bow hits",
      measurements(fight) == measurements(reference) and [p.hp for p in fight.fighters] == [p.hp for p in reference.fighters]
      and all(fight.get(who).hp < 500 for who in ("friend", "ash", "brin")) and fight.get("scout").hp == 500
      and len({h["roll"] for h in fight.hits}) == 3 and fight.hits[1]["chance"] < fight.hits[2]["chance"]
      and before - me.stamina == cost, measurements(fight))
tip = CombatScene(g.scene, fight, "bandit").move_tip(move, me)
check("the fight card names shootable areas and tells the archer that allies are at risk",
      ["dim", "Yard, Gate, Wagon, Ford"] in tip and any("including allies" in text for _, text in tip), tip)

for zone in ("", "bogus", "vault", "fog"):
    fight = setup()
    before = fight.model_dump()
    rng_before = service.dice.getstate()
    out = service.round(fight, intent(zone))
    check(f"invalid aim {zone!r} spends no turn or die and never attacks the named scout",
          out.kind == "refused" and before == fight.model_dump() and rng_before == service.dice.getstate())

fight = setup()
me = fight.get("ranger")
before = me.stamina
C.act_ability(fight, me, me.moves[0], fight.get("scout"), random.Random(2), zone="ford")
check("an explicit empty area receives the volley and nobody elsewhere is hit",
      not fight.hits and before - me.stamina == cost and fight.facts[0].figures.get("zone") == "ford")
fight = setup()
me = fight.get("ranger")
C.act_ability(fight, me, me.moves[0], None, random.Random(5), zone="yard")
check("the archer is an occupant when they target their own position",
      [f.on for f in fight.facts if f.kind == "blow"] == [me.id])

fight = setup()
me = fight.get("ranger")
character.equipment = {"main_hand": items.make("sling", "common")}
C.rebuild(me, character)
out = service.round(fight, intent("gate"))
check("switching to another physical ranged weapon refuses the volley without a replacement attack",
      out.kind == "refused" and not fight.facts)
character.equipment = {"main_hand": items.make("longbow", "common")}
character.equipment["main_hand"].name = "Tidecaller"
C.rebuild(me, character)
fight = C.Combat.model_validate_json(fight.model_dump_json())
me = fight.get("ranger")
check("a renamed longbow permits the move after gear refresh and save/reload",
      C.act_ability(fight, me, me.moves[0], None, random.Random(8), zone="gate") is None and len(fight.hits) == 3)

fight = setup()
me = fight.get("ranger")
me.legendary = {"flurry": 100, "many_heads": 100}
C.act_ability(fight, me, me.moves[0], None, random.Random(47), zone="gate")
check("extra weapon swings cannot turn a three-arrow volley into repeat strikes or hit another area",
      [a.on for a in fight.facts if a.kind == "blow"] == ["friend", "ash", "brin"])
fight = setup()
me = fight.get("ranger")
barrage = me.moves[0].model_copy(update={"martial_form": "", "shape": "barrage", "name": "Barrage", "id": "barrage"})
C.act_ability(fight, me, barrage, fight.get("scout"), random.Random(5), zone="gate")
check("the existing Barrage still fires five times at its single named target",
      [a.on for a in fight.facts if a.kind == "blow"] == ["scout"] * 5)
g.close()
sys.exit(bool(bad))
