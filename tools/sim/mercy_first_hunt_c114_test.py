"""(c114) Maren teaches from the wolves actually killed and remembers how the troll fight ended."""
from contextlib import closing
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import mentor


def end_fight(scene, spared):
    encounter = scene.combat
    foes = encounter.fight.enemies()
    for i, foe in enumerate(foes):
        if i < spared:
            foe.hp, foe.unconscious_round = 1, encounter.fight.round
        else:
            foe.hp = 0
    encounter.fight.set_over("victory")
    encounter.finish()


def run():
    simlib.install(simlib.Stub("ranger", 114))
    simlib.quiet_console()
    with closing(simlib.campaign("mercy_maren_hunt", cls="ranger", seed=114, location="greywood")) as game:
        scene = game.scene
        state = scene.player_of(scene.acting)
        state.mentor.update(stage="hunt", found=False, briefed=True)
        state.quests.append(mentor.make_contract(scene.minutes))
        scene.store.save_player(state, scene.acting)
        with patch.object(scene, "mentor_speak", return_value=False) as speak, patch.object(scene, "mentor_say") as say:
            for spared, progress in ((3, 0), (1, 2), (2, 3)):
                assert scene.mentor_search()
                assert len(scene.combat.fight.enemies()) == 3
                with scene.operation("test", "the hunt ends"):
                    end_fight(scene, spared)
                state = scene.player_of(scene.acting)
                assert next(q for q in state.quests if q.get("mentor"))["progress"] == progress
                fresh = [c for c in scene.store.load_place("greywood").carcasses if c["creature"] == "wolf"]
                assert len(fresh) == 3 - spared
                if progress < 3:
                    assert mentor.stage(state) == "hunt" and not state.mentor["found"]
                    if fresh:
                        with scene.operation("test", "skin the first two"):
                            scene.on_harvest(None, "skin the wolves")
                        assert scene.combat is None
                else:
                    assert mentor.stage(state) == "harvest" and "all three" not in str(say.call_args)
                    assert "three wolves are dead" not in str(speak.call_args).lower()
            with scene.operation("test", "skin the last one"):
                scene.on_harvest(None, "skin the wolves")
            assert scene.combat and scene.combat.fight.mentor_troll
            end_fight(scene, 1)
            assert state.mentor["troll_done"] and "troll is dead" not in str(speak.call_args).lower()
            assert "troll are dead" not in mentor.facts(state, "greywood")
    with closing(simlib.campaign("mercy_maren_old_contract", cls="ranger", seed=5, location="greywood")) as game:
        scene = game.scene
        state = scene.player_of(scene.acting)
        state.mentor.update(stage="hunt", briefed=True)
        contract = mentor.make_contract(scene.minutes)
        contract["progress"] = contract["count"]
        state.quests.append(contract)
        scene.store.save_player(state, scene.acting)
        with patch.object(scene, "mentor_speak", return_value=False), patch.object(scene, "mentor_say"):
            for fresh in (False, True):
                place = scene.store.load_place("greywood")
                place.carcasses = [{"creature": "wolf", "minute": scene.minutes - (0 if fresh else 2 * 1440), "level": 1}]
                scene.store.save_place(place)
                assert scene.mentor_search()
                with scene.operation("test", "the new pack lives"):
                    end_fight(scene, 3)
                assert mentor.stage(state) == ("harvest" if fresh else "hunt")
    print("PASS Maren counts real kills across hunts, teaches skinning the dead and remembers a spared troll")


if __name__ == "__main__":
    run()
