"""(c121) A Hunter can choose the tracking perk at the Threshold or leave it behind."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from character import creation
from core.rules import FAMILIES, MECHANICS
from engine import stats, world_perks
from llm.contracts import ClassInterpretation
from scenes.goddess import Step, ThresholdScene


KEY = "know_your_quarry"
CARD = ("When you see a creature or its tracks, you can make it your quarry. "
        "While it’s your quarry, you always know which direction it’s in.")


def run():
    simlib.install(simlib.Stub("ranger", 21))
    simlib.quiet_console()
    assert KEY in MECHANICS, "Know Your Quarry is missing from the creation pool"
    assert MECHANICS[KEY].where == "creation" and MECHANICS[KEY].kind == "world"
    assert MECHANICS["quarry"].kind == "combat"
    families = {name for name, family in FAMILIES.items() if any(o.mechanic == KEY for o in family.options)}
    assert families == {"ranger"}, families
    calling = ClassInterpretation(archetype="rogue", custom_class="Hunter Ranger", summary="A hunter of beasts and fugitives.",
                                  combat_identity="archer", themes=["ranger", "hunter", "tracking"], families=["ranger"],
                                  primary_attributes=["dexterity", "wisdom"])
    trainer_options = set()
    for seed in range(32):
        drawn = creation.draw_mechanics(calling, random.Random(seed), where="taught")
        trainer_options.update(o.mechanic for o in drawn.values())
    assert trainer_options and KEY not in trainer_options
    for seed in range(32):
        offers = creation.generate_passives(calling, [], random.Random(seed))
        if any(o.mechanic == KEY for o in offers):
            break
    else:
        raise AssertionError("No selectable Ranger menu offered Know Your Quarry")

    for take_it in (True, False):
        scene = ThresholdScene()
        scene.interp = calling
        scene.name = "Tern"
        scene.step = Step.PASSIVES
        scene.passive_options = offers
        cards = scene.page()["cards"]
        assert len(cards) == 15
        matching = [card for card in cards if card["text"] == CARD]
        assert len(matching) == 1 and matching[0]["group"] == "world"
        pick = matching[0]["n"]
        others = [card["n"] for card in cards if card["n"] != pick]
        picks = [pick, *others[:2]] if take_it else others[:3]
        scene.on_passives(scene.structured("create:picks " + " ".join(map(str, picks))))
        assert scene.step == Step.STATS
        character = scene.probe(stats.from_priorities(calling.primary_attributes))
        assert len(character.passives) == 3 and world_perks.owns(character, KEY) == take_it
    print("PASS the tagged Threshold card is selectable, can be declined, and stays out of trainer lessons")


if __name__ == "__main__":
    run()
