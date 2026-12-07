"""Legendary gear promises, eligibility and ownership (c135)."""
import random
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 17))
from core.models import Item
from engine import accessories, combat, effects, items, party, sets


failures = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


def fighter(fid, side, **mechanics):
    f = party.fighter({"id": fid, "name": fid, "role": "fighter", "level": 20})
    f.side, f.legendary = side, mechanics
    f.hp = f.max_hp = 8000
    f.mana = f.max_mana = 100
    return f


def hit(fight, a, d):
    combat.apply_damage(fight, a, d, 1, "hits", random.Random(2), reliable=True)
    return dict(fight.hits[-1]["steps"])


for key, words in {"phantom": ["first", "fight"], "riposte": ["miss", "round", "reach"],
                   "echoing": ["first", "mana", "stamina"], "stormcaller": ["third", "lightning"]}.items():
    item = items.make("plate" if key in ("phantom", "riposte") else "longsword", "legendary", 20)
    item.legendary_effect = key
    text = items.LEGENDARY[key].text()
    check(key + " legendary describes the real trigger", all(word in text.lower() for word in words)
          and "chance" not in text.lower() and text in items.summary(item))
    if key in ("phantom", "riposte"):
        check(key + " set bonuses describe the same reaction", sets.describe({"fight": {key: 6}}) == text)

for base in (b for b in items.CATALOG.values() if b.is_weapon):
    options = {e.id for e in items.legendary_options(base, companions=True)}
    check(base.id + " only rolls reach effects it can use", ("cleave" in options) == (base.reach in ("melee", "extended"))
          and ("longreach" in options) == (base.reach == "melee"))

a = fighter("player", "player", stormcaller=1)
d = fighter("guard", "enemy")
fight = combat.Combat(fighters=[a, d], record=True)
for count in range(1, 7):
    before = len(fight.log)
    hit(fight, a, d)
    check(f"lightning on hit {count}", any("stormcaller" in line.lower() for line in fight.log[before:]) == (count % 3 == 0))

d.legendary = {"phantom": 1, "riposte": 1}
hit(fight, a, d)
check("phantom intercepts the very first hostile strike", fight.hits[-1]["outcome"] == "phase")
hit(fight, a, d)
check("a second strike lands and does not draw a riposte", fight.hits[-1]["outcome"] == "hit" and "riposte_round" not in d.counters)
with patch.object(combat, "roll_attack", return_value=("miss", 10)):
    for attempt in (1, 2):
        before = len(fight.hits)
        combat.apply_damage(fight, a, d, 1, "swings", random.Random(1))
        check(f"melee miss {attempt} in this round", len(fight.hits) - before == (2 if attempt == 1 else 1))

a = fighter("player", "player", hex=12)
b = fighter("friend", "ally", hex=24)
d = fighter("guard", "enemy")
fight = combat.Combat(fighters=[a, b, d], record=True)
check("each hexer lays their own curse before exploiting it", "Hex" not in hit(fight, a, d) and "Hex" not in hit(fight, b, d))
fight = combat.Combat.model_validate_json(fight.model_dump_json())
a, b, d = fight.fighters
check("two hexers retain distinct bonuses across a reload", hit(fight, a, d).get("Hex") == 1.12 and hit(fight, b, d).get("Hex") == 1.24)
effects.end_status(d, "hexed")
check("cleansing drops every caster's claim", "Hex" not in hit(fight, b, d) and "Hex" not in hit(fight, a, d))
check("the legendary's actual magnitude is declared", items.LEGENDARY["hex"].value == 1)

a = fighter("player", "player", echoing=1, overchannel=1)
d = fighter("guard", "enemy")
fight = combat.Combat(fighters=[a, d])
m = combat.Move(id="art", name="Art", effect="damage", tier="moderate", reach="ranged", resource="mana", cooldown=3)
a.mana = 2
hp = a.hp
combat.act_ability(fight, a, m, d, random.Random(1))
check("Echoing returns only the mana actually spent through Overchannel", a.mana == 2 and a.hp < hp and a.cooldowns.get("art", 0) > 0)

ring = Item(base="ring", uid="old", name="Old ring", rarity="legendary",
            trait={"lane": "trickster", "fight": {"phantom": 10, "hex": 0, "riposte": 30},
                   "signature": "duelist", "kit": "person", "text": ["10% chance to slip through an attack untouched.",
                   "When struck in melee you may strike back at once, and your first hit on an enemy lays a curse on it."]},
            relic=accessories.make_power("vanish", 1, 2))
ring.relic["text"] = "For 2 rounds, 55% of attacks against you pass through you like smoke."
lines = accessories.lines(ring)
check("a saved lane trait and signature both use current descriptions", len(lines) == 3 and "first" in lines[0].lower()
      and "miss" in lines[1] and "curse" in lines[1] and "55%" in lines[2])
check("jewelry retains its saved roll, charges and authored properties", ring.trait["fight"]["phantom"] == 10 and ring.relic["uses"] == 2)

a = fighter("player", "player")
d = fighter("guard", "enemy", phantom=15)
fight = combat.Combat(fighters=[a, d], record=True)
hit(fight, a, d)
effects.put_buff(d, "relic_ring_1", {"rounds": 2, "mech": {"phantom": 55}, "name": "slipping the blow"})
fight = combat.Combat.model_validate_json(fight.model_dump_json())
a, d = fight.fighters
for seed, outcome in ((1, "phase"), (2, "hit"), (1, "phase")):
    combat.apply_damage(fight, a, d, 1, "hits", random.Random(seed), reliable=True)
    check("Vanish independently rolls its saved chance " + str(seed), fight.hits[-1]["outcome"] == outcome)
effects.end_buff(d, "relic_ring_1")
hit(fight, a, d)
check("the temporary chance ends when its buff expires", fight.hits[-1]["outcome"] == "hit")

a = fighter("player", "player")
d = fighter("guard", "enemy")
fight = combat.Combat(fighters=[a, d], record=True)
combat.add_status(fight, d, "hexed", 99, a)
check("a relic mark increases its user's next blow even without a Hex passive", hit(fight, a, d).get("Hex") == 1.01)
effects.tick_status(d, "hexed", -99)
check("a fight-long curse survives 99 turns", d.statuses["hexed"] > 0)

print("FAILED" if failures else "ALL PASS", failures)
raise SystemExit(bool(failures))
