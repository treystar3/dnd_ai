"""Enchanting: binding a creature material's essence, or a general enchantment, into an item.

Rules in data/rules/enchanting.yaml. Material enchantments are built from materials.yaml automatically.
"""

import math
import random
from pathlib import Path

import yaml
from core import yamlio
from pydantic import BaseModel

from core.models import Character, Enchantment, Item, ItemProperty
from engine import actor, items

RULES = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "enchanting.yaml").read_text(encoding="utf-8"))


class Option(BaseModel):
    id: str
    name: str
    suffix: str
    applies: str                     # weapon | armor | any
    effects: list[ItemProperty] = []
    flags: dict[str, float] = {}
    reagent: str = ""                # raw material id, if one is consumed
    fee_multiplier: float = 1.0


def _material_options() -> dict[str, Option]:
    from world.loader import authored
    bestiary = authored().bestiary                                    # (f434) the written world, parsed once a run
    out = {}
    for m in items.MATERIALS.values():
        if not m.drops_from or not (m.any or m.weapon or m.armor or m.weapon_flags or m.armor_flags):
            continue
        first = bestiary.get(m.drops_from[0])
        suffix = RULES["names"].get(m.id) or f"of the {first.name if first else m.name.title()}"
        for kind, effects, flags in (("weapon", m.any + m.weapon, m.weapon_flags), ("armor", m.any + m.armor, m.armor_flags)):
            if effects or flags:
                oid = f"{m.id}_{kind}"
                out[oid] = Option(id=oid, name=f"{m.name} essence", suffix=suffix, applies=kind, reagent=m.id, fee_multiplier=RULES["material_fee"][m.rarity],
                                  effects=[ItemProperty(**e.model_dump()) for e in effects], flags=dict(flags))
    return out


def _general_options() -> dict[str, Option]:
    out = {}
    for g in RULES["general"]:
        out[g["id"]] = yamlio.row(Option, g, "enchanting.yaml general")      # (f622) the row whole: built field by field, a misspelt key was dropped
    return out


OPTIONS: dict[str, Option] = {**_general_options(), **_material_options()}


def slots(item: Item) -> int:
    return RULES["slots"].get(item.rarity, 0)


def set_discount(percent: float) -> None:
    """What comes off the enchanter's fee, set from the character's passives (arcane appraiser) before a fee is shown or paid."""
    actor.caches().discount = percent


def discount() -> float:
    return actor.caches().discount


def fee(item: Item, option: Option) -> int:
    used = len(item.enchantments)
    from engine import quests
    return math.ceil(quests.contract_reward(item.item_level) * RULES["fee_share"] * option.fee_multiplier
                     * (1 + RULES["extra_per_used"] * used) * (1 - discount() / 100))


def success_chance(item: Item) -> int:
    return max(5, RULES["success"] - RULES["penalty_per_used"] * len(item.enchantments))


def fits(item: Item) -> set[str]:
    """Every concrete stat this piece of gear could roll: the roll list for its kind, or the lane of a ring or amulet."""
    from engine import accessories, elements, loot
    if accessories.is_accessory(item):
        names = list(accessories.A["lanes"][(item.trait or {}).get("lane", "")]["stats"]) if item.trait else []
    else:
        names = loot.gear_stats(item)
    out = set()
    for n in names:
        if n in loot.TOKENS:
            out |= {f"{e}_{'resistance' if loot.TOKENS[n] == 'resistance' else 'damage'}" for e in elements.ELEMENTS}
        else:
            out.add(n)
    return out


def usable_effects(c: Character | None, item: Item, option: Option) -> list[ItemProperty]:
    """The part of an option that makes sense on this item: stats it can roll, not already enchanted onto it, companion stats only for companion keepers."""
    from engine import loot
    allowed = fits(item)
    taken = {e.modifies for en in item.enchantments for e in en.effects}      # a stat can add to a roll, but not be enchanted twice
    keep = loot.keeps_companions(c) if c is not None else True
    return [e for e in option.effects if e.modifies in allowed and e.modifies not in taken
            and (keep or not e.modifies.startswith("companion_"))]


def usable_flags(item: Item, option: Option) -> dict[str, float]:
    from engine import accessories
    return {} if accessories.is_accessory(item) else items.applicable_flags(item, option.flags)


def can_bind(c: Character, item: Item, option: Option) -> bool:
    b = items.base_of(item)
    kind = "weapon" if b.is_weapon else "armor"
    return (b.slot != "none" and option.applies in (kind, "any") and not any(e.id == option.id for e in item.enchantments)
            and bool(usable_effects(c, item, option) or usable_flags(item, option)))


def available(c: Character, item: Item) -> list[Option]:
    have = {i.material for i in c.inventory if i.base == "raw_material"}
    return [o for o in OPTIONS.values() if (not o.reagent or o.reagent in have) and can_bind(c, item, o)]


def check(c: Character, item: Item, option: Option) -> str | None:
    if items.base_of(item).slot == "none":
        return "Raw materials can't be enchanted."
    if len(item.enchantments) >= slots(item):
        return f"The {items.display_name(item)} can't hold any more enchantments ({slots(item)} for {item.rarity} items)."
    if c.coins < fee(item, option):
        return "You can't afford the enchanter's fee."
    if option.reagent and not any(i.base == "raw_material" and i.material == option.reagent for i in c.inventory):
        return f"You need a raw {items.MATERIALS[option.reagent].name}."
    if not can_bind(c, item, option):
        return "Choose an enchantment by number."
    return None


def enchant(c: Character, item: Item, option: Option, rng: random.Random) -> tuple[bool, str]:
    """Pay, consume the reagent, and roll. Returns (succeeded, message)."""
    problem = check(c, item, option)
    if problem:
        return False, problem
    cost = fee(item, option)
    chance = success_chance(item)
    from engine import money, purse                                  # (f804) one purse: the answer has no passage, so no narrator reads it yet
    purse.move(c, -cost, "fee", say=f"The player has paid the enchanter's fee, {money.words(cost)}, to try binding {option.name} into "
                                    f"{items.display_name(item)}; it is settled, whether the binding takes or not.")
    if option.reagent:
        from engine import crafting
        crafting.use_material(c.inventory, option.reagent, 1)          # (f740) one off the stack, as the question says, not the whole Item
    if rng.uniform(0, 100) >= chance:
        return False, "The binding fails. The reagent is spent and the fee is gone."
    item.enchantments.append(Enchantment(id=option.id, name=option.name, suffix=option.suffix,
                                         effects=usable_effects(c, item, option), flags=usable_flags(item, option)))
    if len(item.enchantments) == 1 and not item.title and option.suffix and option.suffix not in item.name:
        item.name = f"{item.name} {option.suffix}"
    if item.title:
        return True, f"The enchantment takes. {items.display_name(item)} now carries {option.name}."
    return True, f"The enchantment takes. Your item is now the {items.display_name(item)}."


actor.moved(__name__, {"DISCOUNT": "enchanting.set_discount(percent) or enchanting.discount()"})
