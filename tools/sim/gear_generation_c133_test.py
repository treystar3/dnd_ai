"""Caches, fresh reforge rolls, and enchanter offers use what the actual item can carry."""
import random
import sys
from types import SimpleNamespace

sys.path.insert(0, ".")
import simlib

simlib.install(simlib.Stub("warrior", 3))
from core.models import Enchantment, Item, ItemProperty
from engine import enchanting, forge, items, loot
from scenes.dungeon_actions import DungeonActions
from scenes.world import WorldScene

failures = []


def check(label, passed):
    print(("PASS " if passed else "FAIL ") + label)
    if not passed:
        failures.append(label)


class PickFirst(random.Random):
    def __init__(self, stat, element=None):
        super().__init__(42)
        self.stat = stat
        self.element = element

    def shuffle(self, choices):
        choices.sort(key=lambda s: s.id != self.stat)

    def choice(self, choices):
        if self.element in choices:
            return self.element
        return choices[0]

    def randint(self, lo, hi):
        return hi


wrong = []
for seed in range(256):
    item = DungeonActions.cache_item(SimpleNamespace(rng=random.Random(seed)), 50)
    allowed = enchanting.fits(item)
    if any(p.modifies not in allowed for p in item.properties):
        wrong.append(seed)
check("all 256 level-50 cache pieces draw from their own base's pool", not wrong)


class RobeCache(PickFirst):
    def choice(self, choices):
        if isinstance(choices[0], items.BaseItem):
            return items.CATALOG["robe"]
        return super().choice(choices)

    def choices(self, population, weights):
        if "legendary" in population:
            return ["legendary"]
        return [population[0]]


robe = DungeonActions.cache_item(SimpleNamespace(rng=RobeCache("spell_power")), 50)
normal = robe.model_copy(deep=True)
loot.roll_gear(normal, PickFirst("spell_power"))
check("the cache retains its epic ceiling and grants ordinary cloth spell power",
      robe.rarity == "epic" and robe.properties[0] == normal.properties[0] and robe.properties[0].modifies == "spell_power")

legacy = items.make("robe", "rare", 50)
legacy.properties = [ItemProperty(modifies="ignite_chance", magnitude=7),
                     ItemProperty(modifies="spell_power", magnitude=4)]
old = Item.model_validate_json(legacy.model_dump_json())
for base in ("robe", "scrying_orb"):
    current = items.make(base, "rare", 50)
    current.properties = list(old.properties)
    expected = items.make(base, "rare", 50)
    loot.roll_gear(expected, PickFirst("spell_power"))
    result = forge.reroll(current, 0, PickFirst("spell_power"))
    check(f"fresh spell power on {base} agrees with normal loot", result[1] == expected.properties[0])
    check(f"the kept legacy roll and the original item survive the {base} reforge preview",
          result[0] == old.properties[0] and current.properties == old.properties)

for base, token, element in (("longsword", "elemental_damage", "fire"), ("plate", "elemental_resistance", "cold")):
    rolled = items.make(base, "rare", 50)
    suffix = token.removeprefix("elemental_")
    kept = ItemProperty(modifies=f"{element}_{suffix}", magnitude=7)
    rolled.properties = [kept, ItemProperty(modifies="max_health", magnitude=3)]
    result = forge.reroll(rolled, 0, PickFirst(token, element))
    check(f"{base} keeps the chosen element even when every die favors rolling it again",
          result[0] == kept and len(result) == 2 and result[1].modifies != kept.modifies)

hero, _ = simlib.make_character("warrior", random.Random(1))
hero.coins = 10**7
pure = enchanting.OPTIONS["dragon_scale_armor"]
mixed = enchanting.OPTIONS["deepsilver_armor"]
hero.inventory.extend([items.make_raw(pure.reagent), items.make_raw(mixed.reagent)])
for base in ("robe", "scrying_orb", "ring", "buckler"):
    piece = items.make(base, "rare", 50, material="deepsilver")
    loot.roll_gear(piece, random.Random(5))
    wanted = base == "buckler"
    check(f"{base} only shows armor-derived ward when it contributes armor",
          ("ward_fraction" in items.flags(piece)) == wanted)
    offers = {o.id for o in enchanting.available(hero, piece)}
    check(f"the enchanter only offers pure armor-derived ward when it works on {base}", (pure.id in offers) == wanted)
    check(f"payment checks the same pure ward eligibility for {base}", (enchanting.check(hero, piece, pure) is None) == wanted)

focus = items.make("scrying_orb", "rare", 50)
hero.equipment = {"off_hand": focus}
scene = SimpleNamespace(player=SimpleNamespace(character=hero), present=[SimpleNamespace(role="enchanter")],
                        has=lambda ability: 0, owns=lambda ability: False)
scene.acting = hero.id
scene.player_of = lambda actor_id: scene.player
scene.store = SimpleNamespace(save_player=lambda p: None)
scene.rng = random.Random(1)
scene.enchant_command = lambda *args, **kwargs: WorldScene.enchant_command(scene, *args, **kwargs)
shown = simlib.quiet_console()
WorldScene.enchant_command(scene, "1")
mixed_lines = [line for _, line in shown if mixed.name in line]
check("the actual orb menu previews the usable Resolve and omits armor-derived ward",
      len(mixed_lines) == 1 and "resolve" in mixed_lines[0] and "its armor" not in mixed_lines[0])
check("the actual orb menu omits the empty essence", not any(pure.name in line for _, line in shown))

questions = []
scene.ask_next = lambda kind, text, **kwargs: questions.append({"data": kwargs})
pick = 1 + [o.id for o in enchanting.available(hero, focus)].index("precision")
command = f"1 {pick}"
scene.enchant_command(command)
other = items.make("scrying_orb", "rare", 50)
hero.equipment["off_hand"] = other
balance = hero.coins
WorldScene.on_answer_enchant(scene, questions.pop(), "yes")
check("a confirmation cannot charge for a different orb in the same menu position",
      hero.coins == balance and not other.enchantments)
WorldScene.on_answer_enchant(scene, {"data": {"args": command}}, "yes")
check("an older confirmation without the original item ID displays the menu before a new purchase",
      hero.coins == balance and not other.enchantments)
hero.equipment["off_hand"] = focus
before = hero.model_dump_json()
result, _ = enchanting.enchant(hero, focus, pure, random.Random(2))
check("a refused ward binding spends no fee, slot or material", not result and hero.model_dump_json() == before and not focus.enchantments)

focus = items.make("scrying_orb", "rare", 50)
result, _ = enchanting.enchant(hero, focus, mixed, random.Random(1))
check("a mixed essence keeps Resolve on an orb and binds only its working components", result and
      [e.modifies for e in focus.enchantments[0].effects] == ["resolve"] and not focus.enchantments[0].flags)

saved = items.make("scrying_orb", "rare", 50, material="adamantine")
saved.enchantments = [Enchantment(id=pure.id, name=pure.name, flags={"ward_fraction": 75})]
reopened = Item.model_validate_json(saved.model_dump_json())
check("old inert flags stay saved without advertising ward, and a working crit defense survives",
      reopened.enchantments[0].flags == {"ward_fraction": 75} and "ward_fraction" not in items.flags(reopened)
      and items.flags(reopened).get("crit_resist", 0) > 0)

if failures:
    raise SystemExit(1)
