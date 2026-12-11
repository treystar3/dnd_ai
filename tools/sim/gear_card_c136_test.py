"""The equipment pane, comparison and forge agree on whose damaging hit rolls Ignite (c136)."""
import sys
from types import SimpleNamespace

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
from core.models import Item, ItemProperty
from engine import forge, items
from scenes.gear_actions import GearActions

failures = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        failures.append(name)


def with_ignite(base, chance):
    item = items.make(base, "rare", 30)
    item.properties = [ItemProperty(modifies="ignite_chance", magnitude=chance)]
    return Item.model_validate_json(item.model_dump_json())


for base in ("dagger", "crossbow", "wand", "studded", "scrying_orb"):
    item = with_ignite(base, 11)
    text = forge.prop_text(item, item.properties[0])
    check(base + " supplies the source on its item and reforge cards", text in items.summary(item)
          and "hits and deals damage" in text and "an 11% chance to set the target burning" in text)
    check(base + " describes the correct source", ("this weapon" in text) == items.base_of(item).is_weapon
          and (items.base_of(item).is_weapon or "your" in text))
    worn = with_ignite(base, 7)
    character = SimpleNamespace(equipment={items.base_of(item).slot: worn})
    members = {"wearer": SimpleNamespace(character=character)}
    pane = SimpleNamespace(acting="wearer", player_of=members.__getitem__)
    comparison = " ".join(line for _, line in GearActions.gear_compare(pane, item))
    check(base + " comparison uses both items' actual eligibility and chances", text in comparison
          and forge.prop_text(worn, worn.properties[0]) in comparison and "a 7% chance" in comparison)

check("formatting a stat without an item still works", "5%" in items._describe_effect(items.Effect(modifies="ignite_chance", magnitude=5)))
print("FAILED" if failures else "ALL PASS", failures)
raise SystemExit(bool(failures))
