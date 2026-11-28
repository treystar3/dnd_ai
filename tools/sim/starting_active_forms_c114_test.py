"""(c114) All four recipes can be offered, named, picked and kept at the Threshold."""
from pathlib import Path
import random
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from character import creation
from engine import field, martial, stats
from llm.contracts import ClassInterpretation, SlotNames
from scenes.goddess import Step, ThresholdScene


def writer(task, system, request, schema, **kw):
    assert schema is SlotNames
    slots = kw["validation_context"]["slots"]
    rows = [{"slot": s["n"], "name": f"Form {s['n']}", "description": "A learned technique."} for s in slots]
    try:
        return schema.model_validate({"skills": rows}, context=kw["validation_context"])
    except ValueError as exc:
        raise creation.LLMError(str(exc))


def run():
    simlib.install(simlib.Stub("ranger", 114))
    simlib.quiet_console()
    seen = set()
    for arch, family, identity in (("rogue", "ranger", "archer"), ("warrior", "warrior", "tactician"), ("mage", "mage", "wizard")):
        calling = ClassInterpretation(archetype=arch, custom_class=identity, combat_identity=identity,
                                      summary=identity, families=[family], themes=[identity])
        scene = ThresholdScene()
        scene.interp, scene.name = calling, "Tern"
        for seed in range(80):
            with patch.object(creation, "generate", writer):
                menu = creation.generate_actives(calling, random.Random(seed))
            assert len(menu) == 15
            for i, ability in enumerate(menu):
                key = ability.field_use or ability.martial_form
                if key not in {"volley", "defer", "detect_magic", "chalk_door"} or key in seen:
                    continue
                assert ability.name.startswith("Form ")
                scene.step, scene.active_options = Step.ACTIVES, menu
                card = scene.page()["cards"][i]
                if key in ("volley", "defer"):
                    assert ability.resource.value == "stamina" and family != "mage"
                    assert card["text"] == martial.form_text(key)
                else:
                    assert ability.resource.value == "mana" and ability.context.value == "out_of_combat"
                    assert card["text"] == field.blurb(key)
                picks = [i + 1] + [j + 1 for j in range(15) if j != i][:2]
                assert creation.check_active_picks(menu, picks) is None
                with patch.object(creation, "generate_passives", return_value=[]), patch.object(scene, "speak"):
                    scene.on_actives(scene.structured("create:picks " + " ".join(map(str, picks))))
                c = scene.probe(stats.from_priorities(calling.primary_attributes))
                assert any(a.id == ability.id and (a.field_use or a.martial_form) == key for a in c.actives)
                seen.add(key)
    assert seen == {"volley", "defer", "detect_magic", "chalk_door"}, seen
    print("PASS four selectable, independently named starting abilities survive their choice at the Threshold")


if __name__ == "__main__":
    run()
