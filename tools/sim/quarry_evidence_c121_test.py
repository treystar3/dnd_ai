"""(c121) Individual beasts and people leave evidence of their own, kept through encounters and reload."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import combat, encounters, pulse, taming
from llm.contracts import ActionIntent
from npc.models import NPC


def run():
    simlib.install(simlib.Stub("ranger", 121))
    simlib.quiet_console()
    game = simlib.campaign("quarry_evidence", cls="ranger", seed=121, location="greywood")
    try:
        from engine import quarry_evidence as evidence
        scene = game.scene
        actor = scene.acting
        state = scene.player_of(actor)
        assert game.store.load_quarry_evidence() is None
        state.character.passives.append(Passive(name="Know Your Quarry", description="", tier="light",
                                                id="hunt", mechanic="know_your_quarry"))
        game.store.save_player(state, actor)
        roster = encounters.ensure_roster(game.store, game.world, state.location)
        species = roster[0]
        kind = game.world.bestiary[species]
        with patch.object(encounters, "roll", return_value=None):
            scene.on_search(ActionIntent(kind="search", seek=kind.name), "I look for tracks.")
        found = evidence.tracks(scene, actor)
        assert len(found) == 1 and not evidence.sightings(scene, actor), found
        tracked = next(iter(found))
        assert evidence.locate(scene, actor, tracked) == state.location
        scene = game.reopen(opening=False)
        assert tracked in evidence.tracks(scene, actor)
        assert scene.fresh_trail()["creature"] == species
        evidence.found_tracks(scene, actor, species)
        assert len(set(evidence.tracks(scene, actor).values())) == 2
        state = scene.player_of(actor)
        state.quarry_ref = tracked
        game.store.save_player(state, actor)
        pack = [combat.fighter_from_creature(kind, 1, "normal", f"e{i}", kind.name) for i in (1, 2)]
        with patch.object(encounters, "roll", return_value=(kind, pack)), patch.object(scene, "temperament", return_value="passive"):
            scene.on_move(ActionIntent(kind="move", destination="the tracks"), "I follow the tracks.")
        members = evidence.sightings(scene, actor)
        assert len(members) == 2 and tracked in members
        other = next(k for k in members if k != tracked)
        assert pack[0].quarry_ref == tracked and pack[1].quarry_ref == other
        scene = game.reopen(opening=False)
        assert evidence.sightings(scene, actor) == members
        state = scene.player_of(actor)
        scene.wildlife = None
        from scenes.combat_scene import CombatScene
        observer = combat.fighter_from_character(state.character)
        scene.combat = CombatScene(scene, combat.Combat(fighters=[observer, *pack], place=state.location), kind.id)
        assert evidence.sightings(scene, actor) == members
        pack[1].side = "ally"
        assert evidence.sightings(scene, actor) == members
        pack[1].side = "enemy"
        pack[1].position_tags = ["concealed"]
        assert other not in evidence.sightings(scene, actor)
        pack[1].position_tags = []
        fight = scene.combat.fight
        fight.serial = "escape"
        assert combat.leave(fight, fight.get(pack[1].id), "fled")
        evidence.fight_departures(scene, fight)
        destination = evidence.locate(scene, actor, other)
        neighbors = [p for p in scene.world.neighbors(state.location) if scene.world.places[p].danger]
        assert destination in (neighbors or [state.location]), (state.location, destination, neighbors)
        pack[0].hp = 0
        evidence.after_fight(scene, actor, pack, fight)
        assert evidence.locate(scene, actor, tracked) is None
        assert evidence.locate(scene, actor, other) == destination
        scene.combat = None
        scene.finish_yielded([pack[0]], kind.name, True, "finish it")
        assert evidence.locate(scene, actor, tracked) == state.location
        from engine import field
        scene.actor.clock.advance(field.F["speak_corpse"]["keep_days"] * 1440 + 1)
        assert evidence.locate(scene, actor, tracked) is None
        there = game.world.neighbors(state.location)[0]
        stranger = NPC(id="foxx", name="Una", role="guard", people="human", location=state.location)
        game.store.save_npc(stranger)
        pulse.move_npc(game.store, stranger, there)
        found = evidence.tracks(scene, actor)
        assert "npc:foxx" in found and "Una" not in found["npc:foxx"]
        state.delve = {"dungeon": "test", "floor": 1, "chamber": 2}
        f = combat.fighter_from_creature(kind, 1, "normal", "underground", kind.name)
        evidence.encountered(scene, actor, [f])
        assert evidence.locate_depth(scene, actor, f.quarry_ref) == state.delve
        assert not evidence.tracks(scene, actor)
        state.delve = None
        bandit = combat.fighter_from_creature(game.world.bestiary["bandit"], 1, "normal", "bandit")
        evidence.encountered(scene, actor, [bandit])
        from scenes.combat_scene import service_of
        service = service_of(scene)
        cap, = service.captives(fight, [bandit], state.location)
        captive = scene.make_prisoner(cap.name, "", fighter=cap)
        assert evidence.locate(scene, actor, bandit.quarry_ref) == captive.location
        target = combat.fighter_from_creature(game.world.bestiary["wolf"], 1, "normal", "wolf")
        evidence.encountered(scene, actor, [target])
        fight = combat.Combat(fighters=[observer, target])
        with patch.object(taming, "check", return_value=""), patch.object(taming, "chance", return_value=1):
            service.try_tame(fight, target, [])
        assert fight.get(target.id) is None and state.character.companions[-1].quarry_ref == target.quarry_ref
        state.location = there
        assert evidence.locate(scene, actor, target.quarry_ref) == there
        scene.on_release(ActionIntent(kind="release", target="wolf"), "let the wolf go")
        assert evidence.locate(scene, actor, target.quarry_ref) in [there, *game.world.neighbors(there)]
        state = scene.player_of(actor)
        state.location = next(p for p in scene.world.places if scene.world.places[p].danger
                              and any(scene.world.places[n].danger for n in scene.world.neighbors(p)))
        runner = combat.fighter_from_creature(kind, 1, "normal", "runner")
        evidence.encountered(scene, actor, [runner])
        race = combat.Combat(fighters=[observer, runner], serial="escape_two")
        assert combat.leave(race, race.get(runner.id), "fled")
        evidence.fight_departures(scene, race)
        assert evidence.locate(scene, actor, runner.quarry_ref) in scene.world.neighbors(state.location), (
            state.location, scene.world.neighbors(state.location), race.serial, race.get(runner.id).fled,
            game.store.load_quarry_evidence()["animals"][runner.quarry_ref]["place"])
        print("PASS search, tracks, caught animals, sight, fleeing, bodies, prisoners, taming, and reload")
    finally:
        game.close()


if __name__ == "__main__":
    run()
