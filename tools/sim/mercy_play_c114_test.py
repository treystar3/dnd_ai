"""(c114) A Hunter selects a living quarry and chooses its fate through either normal input."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability, Passive
from engine import arcs, combat, items, mercy, quarry, quarry_evidence, quests
from scenes.combat_scene import CombatScene
from ui import console


class Reader(simlib.Stub):
    def a_CombatIntent(self, request, schema):
        self.request = request
        return self.selection


def camp(ws, state, name):
    tpl = next(iter(arcs.TEMPLATES.values()))
    quest = quests._quest("missing", "F", "Find the missing courier", ws.minutes, victim="a courier", template=tpl["id"])
    arc = arcs.build(ws.world, ws.store, quest, "guild_house", 1, "chain", "test", ws.minutes, 114)
    node = arcs.current(arc)
    node.update(kind="lair", place=state.location, camp={"leader": name}, status="active")
    arc["story"] = ws.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
    ws.store.save_arcs({"arcs": [arc]})
    quest["arc"] = arc["id"]
    state.quests.append(quest)
    ws.store.save_player(state, ws.acting)
    return combat.Purpose(kind="camp", data={"leader": name, "people": True, "arc": arc["id"], "node": node["id"]})


def play(typed):
    one_strike = typed in ("attack", "technique")
    stub = Reader("ranger", 114)
    simlib.install(stub)
    notes = simlib.quiet_console()
    panels = []
    console.put("panel", lambda name, data: panels.append((name, data)) or True)
    with closing(simlib.campaign(f"mercy_play_{typed}", cls="ranger", seed=114, location="south_fields")) as game:
        scene = game.scene
        scene.enter("south_fields")
        who = scene.acting
        state = scene.player_of(who)
        ch = state.character
        ch.passives = [Passive(id="gift", mechanic=quarry.MERCY, name="A Hunter's Mercy", tier="light", description="")]
        ch.actives = [Ability(id="bow_cut", name="Bow Cut", description="", tier="light", reach="ranged",
                              resource="stamina", effect="damage", context="combat", cost=0, cooldown=0),
                      Ability(id="flare", name="Flare", description="", tier="light", reach="ranged",
                              resource="mana", effect="damage", context="combat", cost=0, cooldown=0)]
        ch.prepared = [a.id for a in ch.actives]
        ch.equipment = {"main_hand": items.make("shortbow", "common")}
        game.store.save_player(state, who)
        species = game.world.bestiary["bandit" if typed else "wolf"]
        foe = combat.fighter_from_creature(species, 1, "normal", "e1", "the outlaw" if typed else "the wolf")
        foe.hp = 1
        foe.behaviors = {"fearless": 1}
        quarry_evidence.encountered(scene, who, [foe])
        p = combat.fighter_from_character(ch)
        job = camp(scene, state, foe.name) if typed == "technique" else None
        scene.combat = CombatScene(scene, combat.Combat(fighters=[p, foe], record=True, purpose=job), species.name)
        game.store.save_combat(scene.combat.to_json())
        if typed is True:
            stub.selection = {"kind": "ability", "ability": quarry.MERCY, "seek": "mercy", "item": foe.name}
            scene.play("I want to take the outlaw alive.")
            assert quarry.MERCY in stub.request
        else:
            scene.play("#character")
            card = [data for key, data in panels if key == "character"][-1]
            choice = next(opt for opt in card["quarry"]["choices"] if foe.name == opt["label"])
            scene.play(dict(pane="character", action="mark_quarry", choice=choice["token"]))
            if not one_strike:
                scene.play("#character")
                card = [data for key, data in panels if key == "character"][-1]
                choice = next(opt for opt in card["actions"] if opt["label"] == "Take this quarry alive")
                scene.play(dict(pane="character", action="use_ability", choice=choice["token"]))
        assert scene.player_of(who).quarry_ref == foe.quarry_ref
        assert bool(scene.player_of(who).mercy_ref) != one_strike
        assert scene.combat.fight.round == 1 and foe.alive
        scene = game.reopen()
        assert scene.combat and scene.combat.fight.get(foe.id).alive
        xp = scene.player_of(who).character.xp
        stub.selection = {"kind": "attack", "target": foe.id}
        if one_strike:
            for attempt in (dict(kind="attack", target="stale"), dict(kind="ability", ability="unknown", target=foe.id),
                            dict(kind="ability", ability="flare", target=foe.id)):
                stub.selection = {**attempt, "seek": "mercy"}
                scene.play("I try to knock my quarry out.")
                assert scene.combat and scene.combat.fight.round == 1 and scene.combat.fight.get(foe.id).alive
            stub.selection = {"kind": "attack", "seek": "mercy"}
            if typed == "technique":
                stub.selection.update(kind="ability", ability="bow_cut", target=foe.id)
        with patch.object(combat, "roll_attack", return_value=("hit", 95)):
            scene.play("I use Bow Cut to knock my quarry out." if typed == "technique" else
                       "I shoot my marked quarry to knock it out." if typed == "attack" else f"I shoot {foe.name} with my bow.")
        assert scene.stood and not scene.combat, scene.last_failure
        here = mercy.here(scene, who)
        assert foe.quarry_ref in here, (game.store.load_quarry_evidence(), scene.minutes, notes[-16:])
        row = here[foe.quarry_ref]
        assert scene.minutes < row["until"] <= scene.minutes + 60
        assert game.store.load_quarry_evidence()["animals"][foe.quarry_ref].get("dead") is not True
        assert not scene.player_of(who).prisoners and scene.player_of(who).character.xp == xp
        assert bool(scene.player_of(who).mercy_ref) != one_strike
        assert not game.store.load_place("south_fields").bodies
        assert not any("got away" in msg.lower() for _, msg in notes)
        scene = game.reopen(opening=False)
        assert mercy.here(scene, who)[foe.quarry_ref] == row
        if job:
            _, arc = scene.my_arc()
            node = arcs.current(arc)
            assert node["spared_leader"] == foe.quarry_ref and not node["clue_given"]
            assert scene.camp_ctx() is None and not scene.arc_arrival()
            assert not scene.search_spared_camp("wolf tracks")
            assert scene.search_spared_camp("the camp") and not scene.search_spared_camp("the camp")
            assert arcs.node(scene.my_arc()[1], node["id"])["clue_given"]


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        play(False)
        play(True)
        play("attack")
        play("technique")
    print("PASS pane and typed choice, one-shot attack or weapon technique, refused spell, saved fight and living aftermath")
