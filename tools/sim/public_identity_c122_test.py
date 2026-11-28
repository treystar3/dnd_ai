"""(c122) A creation perk binds a public face to one character and the witnesses who see the change."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from character import creation
from core.rules import FAMILIES, MECHANICS
from engine import equipment, items, regard
from llm.contracts import ClassInterpretation
from npc.models import NPC
from storage.campaign import PlayerState

KEY = "set-rogue-swashbuckler.02"


def run():
    simlib.install(simlib.Stub("ranger", 17))
    assert KEY in MECHANICS, "Masked Cavalier is missing from the creation mechanics."
    from engine import public_identity as identity
    assert identity.KEY == KEY
    assert {f for f, opts in FAMILIES.items() if any(o.mechanic == KEY for o in opts.options)} == {"rogue", "warrior"}
    call = ClassInterpretation(archetype="rogue", custom_class="Masked Swashbuckler", combat_identity="duelist",
                               themes=["disguise", "reputation", "bounty"], summary="A masked duelist.", families=["rogue"])
    for seed in range(64):
        assert all(o.mechanic != KEY for o in creation.draw_mechanics(call, random.Random(seed), where="taught").values())
    for seed in range(64):
        options = creation.generate_passives(call, [], random.Random(seed))
        if any(p.mechanic == KEY for p in options):
            break
    else:
        raise AssertionError("No creation menu gave a selectable Masked Cavalier.")
    gift = next(p for p in options if p.mechanic == KEY)
    chosen = [options.index(gift)+1, *[n for n,p in enumerate(options,1) if p.mechanic != KEY][:2]]
    state = PlayerState(character=simlib.make_character("ranger", random.Random(17))[0], location="trading_square")
    state.character.name = "Mira Fen"
    actor = state.character.id
    assert "public_persona" not in state.model_dump()
    hood = items.make("warded_hood", "common", 1)
    state.character.inventory.append(hood)
    equipment.equip(state.character, hood)
    assert not identity.bind(state, actor, hood, "Grey Heron")
    assert creation.check_passive_picks(options, chosen) is None
    state.character.passives = [options[n - 1] for n in chosen]
    assert any(p.mechanic == KEY for p in state.character.passives)
    assert not identity.bind(state, actor, hood, "  mira Fen  ")
    assert not identity.bind(state, actor, hood, "Grey\nHeron")
    assert not identity.bind(state, actor, hood, "   ")
    assert not identity.bind(state, "someone_else", hood, "Grey Heron")
    before = identity.visible_ref(state, actor)
    assert identity.bind(state, actor, hood, "Grey Heron")
    assert not identity.bind(state, actor, hood, "Silver Vixen")
    masked = identity.visible_ref(state, actor)
    assert masked == identity.alias_ref(actor) and masked != actor
    assert identity.display_name(state, actor, masked) == "Grey Heron"
    assert identity.display_name(state, actor, actor) == "Mira Fen"
    ada = NPC(id="ada", name="Ada", role="guard", people="human", location=state.location)
    gone = ada.model_copy(deep=True, update={"id":"gone", "gone":"left"})
    away = ada.model_copy(deep=True, update={"id":"away", "location":"river_quay"})
    assert identity.observe_change(state, actor, before, [ada, gone, away]) == [ada]
    assert identity.observe_change(state, actor, before, [ada]) == []
    assert identity.linked(ada, actor) and not identity.linked(gone, actor) and not identity.linked(away, actor)
    assert "public_identity_link" not in regard.of(gone, actor).model_dump()
    equipment.unequip(state.character, "head")
    assert identity.visible_ref(state, actor) == actor
    assert identity.observe_change(state, actor, masked, []) == []
    assert identity.linked(NPC.model_validate_json(ada.model_dump_json()), actor)
    state = PlayerState.model_validate_json(state.model_dump_json())
    second = state.model_copy(deep=True)
    second.character.id = "fellow_duelist"
    second.public_persona = None
    equipment.equip(second.character, next(it for it in second.character.inventory if it.base == hood.base))
    assert identity.bind(second, second.character.id, second.character.equipment["head"], "Grey Heron")
    assert identity.visible_ref(second, second.character.id) != masked and not identity.linked(ada, second.character.id)
    twin = items.make("warded_hood", "common", 1)
    state.character.inventory.append(twin)
    equipment.equip(state.character, twin)
    assert identity.visible_ref(state, actor) == masked
    print(f"PASS creation and selection (seed {seed}), trainer exclusion, save compatibility, costume and independent witnesses")


if __name__ == "__main__":
    run()
