"""(c114) A starting kit covers every chosen weapon requirement and keeps the promised weapon in hand."""
from contextlib import closing
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from character import kit
from core.models import Ability, Character
from engine import combat, equipment, items


RAIN = Ability(id="rain", name="Summer Rain", description="Loose a volley.", martial_form="volley",
               resource="stamina", effect="damage", tier="moderate", reach="ranged", context="combat", cost=0, cooldown=0)
CHANNEL = Ability(id="touch", name="Frost Touch", description="Channel cold through the weapon.", channel=True,
                  resource="mana", effect="damage", tier="light", reach="melee", context="combat", cost=0, cooldown=0)


def run():
    simlib.install(simlib.Stub("warrior", 41))
    with closing(simlib.campaign("starting_weapons", cls="warrior", seed=41)) as game:
        check_kits(game.player.character, game.world)


def check_kits(model, world):
    for chosen, skills, carried, count in [
        ("", [RAIN, CHANNEL], [], 1),
        ("shortbow", [RAIN, CHANNEL], [], 1),
        ("spear", [RAIN, CHANNEL], [], 1),
        ("wand", [RAIN, CHANNEL], [], 2),
        ("spear", [RAIN], [], 1),
        ("longbow", [RAIN], [], 0),
        ("spear", [CHANNEL], [], 0),
        ("shortbow", [RAIN, CHANNEL], ["dagger"], 0),
        ("spear", [], [], 0),
    ]:
        c = model.model_copy(deep=True)
        c.start_weapon, c.inventory, c.equipment = chosen, [kit.starting_weapon(i) for i in carried], {}
        c.actives, c.prepared, c.passives, c.kit_given = skills, [a.id for a in skills], [], False
        c.concept, c.custom_class, c.combat_identity = "a spearman", "Spearman", "spears"
        carried_ids = [i.uid for i in c.inventory]
        description = kit.give_starting_kit(c, c.concept, False, world, random.Random(41))
        c = Character.model_validate_json(c.model_dump_json())
        main = c.equipment["main_hand"]
        if chosen:
            assert main.base == chosen, (chosen, main)
        else:
            assert "bow" in items.base_of(main).tags, main
        assert len(c.inventory) == len(carried) + count, (chosen, [a.id for a in skills], c.inventory)
        assert [i.uid for i in c.inventory[:len(carried)]] == carried_ids
        for spare in c.inventory[len(carried):]:
            assert spare.rarity == items.RULES["starting_rarity"] and equipment.check(c, spare) is None
            assert spare.name in description
        ready = set()
        for item in [c.equipment["main_hand"], *c.inventory]:
            if c.equipment["main_hand"].uid != item.uid:
                equipment.equip(c, item)
            fighter = combat.fighter_from_character(c)
            ready.update(m.id for m in fighter.moves if combat.can_use(fighter, m) is None)
        assert ready == {a.id for a in skills}, (chosen, ready)
    print("PASS hybrid weapon swaps, the saved starting weapon, ordinary picks and packing only missing gear")


if __name__ == "__main__":
    run()
