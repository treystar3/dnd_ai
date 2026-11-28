"""(c114) Two gifts can be named, offered and chosen through the normal Threshold."""
import random
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from character import creation
from core.rules import FAMILIES, MECHANICS
from engine import field, stats
from llm.contracts import ClassInterpretation
from scenes.goddess import Step, ThresholdScene
from starting_active_forms_c114_test import writer


def run():
    simlib.install(simlib.Stub("mage", 107))
    simlib.quiet_console()
    mercy = "hunters_mercy"
    guest = "expected_guest"
    assert mercy in MECHANICS and guest in field.FUNCTIONS, "Both gifts must reach the engine's offer pools"
    assert MECHANICS[mercy].where == "creation"
    families = {key for key, fam in FAMILIES.items() if any(opt.mechanic == mercy for opt in fam.options)}
    assert families == {"ranger"}
    hunter = ClassInterpretation(archetype="rogue", custom_class="Hunter Ranger", combat_identity="archer",
                                 summary="A hunter who takes fugitives alive.", families=["ranger"], themes=["hunter", "quarry", "capture"])
    fey = ClassInterpretation(archetype="mage", custom_class="Archfey Warlock", combat_identity="caster",
                              summary="A guest of the faerie court.", families=["warlock"], themes=["archfey", "illusion", "invitation"])
    for seed in range(12):
        taught = creation.draw_mechanics(hunter, random.Random(seed), where="taught")
        assert all(o.mechanic != mercy for o in taught.values())
        assert guest not in field.draw(hunter, random.Random(seed), count=100)
    for calling, active in ((hunter, False), (fey, True)):
        scene = ThresholdScene()
        scene.interp, scene.name = calling, "Finch"
        for seed in range(100):
            rng = random.Random(seed)
            if active:
                with patch.object(creation, "generate", writer):
                    options = creation.generate_actives(calling, rng)
                target = next((p for p in options if p.field_use == guest), None)
            else:
                options = creation.generate_passives(calling, [], rng)
                target = next((p for p in options if p.mechanic == mercy), None)
            if target:
                break
        assert target, f"No suitable offer for {calling.custom_class}"
        if active:
            scene.step, scene.active_options = Step.ACTIVES, options
            assert target.name.startswith("Form ") and target.resource.value == "mana"
            assert field.cooldown_minutes(target) == 1440
        else:
            scene.step, scene.passive_options = Step.PASSIVES, options
        i = options.index(target)
        card = scene.page()["cards"][i]
        assert card["text"] == (field.blurb(guest) if active else MECHANICS[mercy].text)
        picks = [i + 1, *[n + 1 for n in range(len(options)) if n != i][:2]]
        choice = scene.structured("create:picks " + " ".join(map(str, picks)))
        with patch.object(creation, "generate_passives", return_value=[]), patch.object(scene, "speak"):
            (scene.on_actives if active else scene.on_passives)(choice)
        sheet = scene.probe(stats.from_priorities(calling.primary_attributes))
        assert target.id in [p.id for p in (sheet.actives if active else sheet.passives)]
    print("PASS both gifts are offered, named and chosen, with the daily cooldown and creation perk enforced")


if __name__ == "__main__":
    run()
