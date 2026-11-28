"""(c114) Only the Hunter's chosen lethal weapon blow can leave this individual alive."""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine import battlefield, combat as C


def fight_with(category="beast"):
    def fighter(fid, side, **kw):
        return C.Fighter(id=fid, name=fid, side=side, hp=3, max_hp=100, level=1,
                         attrs={"strength": 15, "dexterity": 15}, **kw)
    hunter = fighter("ranger", "player", weapon_damage=100, reach="ranged", legendary={"thrall": 1})
    target = fighter("marked", "enemy", category=category, quarry_ref="beast:1")
    rivals = [fighter("rival", "enemy", category=category, quarry_ref="beast:2")]
    return C.Combat(fighters=[hunter, target, *rivals], players=[hunter.id], record=True)


def hit(fight, who="marked"):
    C.apply_damage(fight, fight.player, fight.get(who), 1., "strikes", random.Random(15), reliable=True)


def run():
    fight = fight_with()
    hunter, quarry = fight.player, fight.get("marked")
    hunter.mercy_ref = quarry.quarry_ref
    battlefield.engage(fight, hunter, quarry)
    hit(fight)
    assert 0 < quarry.hp < 3 and quarry.unconscious_round == fight.round
    assert not quarry.fled and not quarry.surrendered and not quarry.engaged_with
    assert quarry not in battlefield.standing(fight) and not C.takes_turn(fight, quarry)
    assert fight.enemies() == [fight.get("rival")] and not C.won(fight)
    assert not fight.thrall_used and quarry.id not in fight.felled_by
    assert not any(f.kind == "fall" and f.on == quarry.id for f in fight.facts)
    assert any(f.kind == "held" and f.what == "hunters_mercy" and f.on == quarry.id for f in fight.facts)
    assert C.side_damage(fight, quarry, 300, hunter, random.Random(1)) == 0
    fight = C.Combat.model_validate_json(fight.model_dump_json())
    quarry = fight.get("marked")
    assert not C.in_fight(fight, quarry) and fight.player.mercy_ref == quarry.quarry_ref
    assert C.restore(fight, quarry, 0, fight.player) == 0 and not C.in_fight(fight, quarry)
    assert C.restore(fight, quarry, 7, fight.player) == 7 and C.in_fight(fight, quarry)
    hit(fight)
    hit(fight, "rival")
    assert quarry.alive and not fight.get("rival").alive and fight.thrall_used

    for category, intent, spell in (("humanoid", True, False), ("beast", False, False),
                                   ("undead", True, False), ("construct", True, False), ("beast", True, True)):
        fight = fight_with(category)
        hunter, quarry = fight.player, fight.get("marked")
        hunter.mercy_ref = quarry.quarry_ref if intent else ""
        hunter.spell_kind = "spell" if spell else ""
        hit(fight)
        spared = category == "humanoid" and intent and not spell
        assert bool(quarry.unconscious_round) == spared and quarry.alive == spared, (category, intent, spell)

    fight = fight_with()
    hunter, quarry = fight.player, fight.get("marked")
    hunter.mercy_ref = quarry.quarry_ref
    C.side_damage(fight, quarry, 500, hunter, random.Random(2), harm="thorns")
    assert not quarry.alive and not quarry.unconscious_round

    fight = fight_with()
    hunter, quarry = fight.player, fight.get("marked")
    hunter.mercy_ref = quarry.quarry_ref
    C.apply_damage(fight, hunter, quarry, 1., "unleashes a relic on", random.Random(1), reliable=True, weapon=False)
    assert not quarry.alive and not quarry.unconscious_round

    fight = fight_with()
    hunter, quarry = fight.player, fight.get("marked")
    hunter.mercy_ref = quarry.quarry_ref
    hunter.counters["last_hit"] = 500
    C.add_status(fight, quarry, "bleeding", 3, hunter)
    quarry.hp = 90
    hunter.weapon_damage = 1
    hit(fight)
    assert quarry.alive and quarry.unconscious_round and not fight.thrall_used
    until = quarry.unconscious_round + C.RULES["hunters_mercy"]["minutes"] * 60 // C.RULES["round_seconds"]
    fight.get("rival").always_miss = True
    fight.round = until - 2
    C.finish_round(fight, random.Random(1))
    assert fight.round == until - 1 and not C.in_fight(fight, quarry)
    C.finish_round(fight, random.Random(1))
    assert fight.round == until and C.in_fight(fight, quarry)


if __name__ == "__main__":
    run()
    print("PASS merciful weapon hits, other creatures and damage sources, recovery, and fight reload")
