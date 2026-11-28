"""(c121) A typed request can mark only the individual the Ranger could pick when the line was read."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import quarry, quarry_evidence
from npc.models import NPC


class Reader(simlib.Stub):
    def a_ActionPlan(self, request, schema):
        self.request = request
        return {"actions": [dict(kind="ability", ability=quarry.KEY, **self.choice)]}

    def a_CombatIntent(self, request, schema):
        self.fight_request = request
        self.fight_fields = schema["format"]["properties"]
        return self.fight_choice


def fight_inputs():
    from contextlib import closing
    from engine import combat
    from scenes.combat_scene import CombatScene

    stub = Reader("ranger", 3)
    simlib.install(stub)
    messages = simlib.quiet_console()
    with closing(simlib.campaign("quarry_language_fight", cls="ranger", seed=3, location="greywood")) as game:
        scene = game.scene
        who = scene.acting
        state = scene.player_of(who)
        me = combat.fighter_from_character(state.character)
        bandit = game.world.bestiary["bandit"]
        guard, scout = [combat.fighter_from_creature(bandit, 1, "normal", key, name)
                        for key, name in (("e1", "the guard"), ("e2", "the scout"))]
        fight = combat.Combat(fighters=[me, guard, scout], round=1)
        scene.combat = CombatScene(scene, fight, bandit.name)
        stub.fight_choice = {"kind": "defend"}
        scene.combat.interpret("I brace myself.")
        assert quarry.KEY not in stub.fight_request and "seek" not in stub.fight_fields

        state.character.passives.append(Passive(id="hunt", name="Trail Sense", description="", mechanic=quarry.KEY, tier="light"))
        game.store.save_player(state, who)
        quarry_evidence.encountered(scene, who, [guard, scout])
        game.store.save_combat(scene.combat.to_json())
        reads = stub.calls["CombatIntent"]
        stub.fight_choice = {"kind": "ability", "ability": quarry.KEY, "item": "the guard"}
        scene.play("Mark the guard as my quarry.")
        assert quarry.KEY in stub.fight_request and "Trail Sense" in stub.fight_request, stub.fight_request
        assert scene.combat.fight.round == 1 and game.store.load_player().quarry_ref == guard.quarry_ref
        assert stub.calls["CombatIntent"] == reads + 1

        messages.clear()
        stub.fight_choice.update(seek="bearing", item="the scout")
        scene.play("Which way is my quarry?")
        assert any("here" in line.lower() for _, line in messages), messages
        assert scene.combat.fight.round == 1 and game.store.load_player().quarry_ref == guard.quarry_ref

        stub.fight_choice = {"kind": "ability", "ability": quarry.KEY, "item": "the scout"}
        replacement = combat.fighter_from_creature(bandit, 1, "normal", "new_scout", scout.name)
        quarry_evidence.encountered(scene, who, [replacement])

        def replace_scout(request, schema):
            scene.combat.fight.get(scout.id).quarry_ref = replacement.quarry_ref
            return stub.fight_choice

        with patch.object(stub, "a_CombatIntent", side_effect=replace_scout):
            scene.play("Mark the scout.")
        assert scene.combat.fight.get(scout.id).quarry_ref == replacement.quarry_ref
        assert game.store.load_player().quarry_ref == guard.quarry_ref and scene.combat.fight.round == 1
        scout = scene.combat.fight.get(scout.id)
        scout.name = guard.name
        game.store.save_combat(scene.combat.to_json())
        stub.fight_choice["item"] = guard.name
        messages.clear()
        scene.play("Mark the guard.")
        assert any("guard" in line.lower() and "mark" in line.lower() for _, line in messages), messages
        assert all("#quarry" not in line for _, line in messages)
        assert game.store.load_player().quarry_ref == guard.quarry_ref and scene.combat.fight.round == 1

        stub.fight_choice = {"kind": "attack", "target": guard.id}
        scene.play("I strike the guard.")
        assert scene.combat.fight.round == 2, "An ordinary attack must still take its round."


def run():
    stub = Reader("ranger", 13)
    simlib.install(stub)
    messages = simlib.quiet_console()
    game = simlib.campaign("_sim_quarry_language", cls="ranger", seed=13, location="trading_square")
    try:
        scene = game.scene
        actor = scene.acting
        state = scene.player_of(actor)
        guard = NPC(id="hidden_one", name="Elin", epithet="the watchwoman", people="human", role="guard", location=state.location)
        other = guard.model_copy(update={"id": "hidden_two", "name": "Rena"})
        for npc in (guard, other):
            game.store.save_npc(npc)
        scene.visitors = [(guard.id, scene.minutes + 120, state.location)]
        scene.residents = scene.present = [guard]
        stub.choice = {"item": "the watchwoman"}
        scene.interpret("I mark the watchwoman as my quarry.")
        assert quarry.KEY not in stub.request and quarry.KEY not in scene.situation().abilities
        state.character.passives.append(Passive(id="trail_sense", name="Trail Sense", description="", mechanic=quarry.KEY, tier="moderate"))
        game.store.save_player(state, actor)

        scene.play("I mark the watchwoman as my quarry.")
        assert quarry.KEY in stub.request and "Trail Sense" in stub.request, "The reader never saw the rolled starting perk."
        assert quarry.KEY in scene.situation().abilities
        assert game.store.load_player().quarry_ref == "npc:hidden_one"
        stub.choice = {"seek": "bearing"}
        messages.clear()
        scene.play("Which way is my quarry?")
        assert any("Quarry" in message and "here" in message.lower() for _, message in messages), messages
        assert game.store.load_player().quarry_ref == "npc:hidden_one"

        scene.residents = scene.present = [guard]
        with patch.object(quarry_evidence, "tracks", return_value={"npc:hidden_two": "boot prints"}):
            stub.choice = {"item": "boot prints (tracks)"}
            scene.play("Make whoever left those boot prints my quarry.")
            assert "boot prints (tracks)" in stub.request
            assert game.store.load_player().quarry_ref == "npc:hidden_two"

        scene.residents = scene.present = [guard]
        stub.choice = {"seek": "bearing", "item": "the watchwoman"}
        scene.play("Which way is my quarry?")
        assert game.store.load_player().quarry_ref == "npc:hidden_two", "Asking for direction cannot replace the mark."

        for people, choice in (([guard], "unseen dragon"), ([guard, other], "the watchwoman")):
            scene.residents = scene.present = people
            stub.choice = {"item": choice}
            scene.play("Mark them as my quarry.")
            assert game.store.load_player().quarry_ref == "npc:hidden_two", "An invented or ambiguous reading replaced the mark."

        scene.residents = scene.present = [guard]
        stub.choice = {"item": "the watchwoman"}
        late = scene.interpret("Mark the watchwoman.")[0]
        scene.residents = scene.present = [other]
        state.quarry_ref = ""
        game.store.save_player(state, actor)
        scene.on_ability(late, "Mark the watchwoman.")
        assert not game.store.load_player().quarry_ref, "A different watchwoman stepped into the same offer."

        crowd = [guard.model_copy(update={"id": f"folk{i}", "epithet": f"traveler {i}"}) for i in range(12)]
        crowd[-1].epithet = "the bellringer"
        for npc in crowd:
            game.store.save_npc(npc)
        scene.visitors = [(npc.id, scene.minutes + 120, state.location) for npc in crowd]
        scene.residents = scene.present = crowd
        stub.choice = {"item": "the bellringer"}
        scene.play("I make the bellringer my quarry.")
        offers = stub.request.split("YOUR ABILITIES:", 1)[1].split("YOUR PACK:", 1)[0]
        assert "the bellringer" in offers and sum(n.epithet in offers for n in crowd) < len(crowd)
        assert game.store.load_player().quarry_ref == "npc:folk11", "A named person at the back of the crowd was never offered."
        print("PASS: normal typed marks, tracks and directions, as well as hidden, invented, ambiguous and stale choices.")
    finally:
        game.close()


if __name__ == "__main__":
    run()
    fight_inputs()
