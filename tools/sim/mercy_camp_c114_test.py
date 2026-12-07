"""(c114) Returning to a guarded hideout after a retreat keeps the fate of each person."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import arcs, mercy, quarry, quests


def return_to_camp(which, recovery):
    stub = simlib.Stub("ranger", 114)
    simlib.install(stub)
    notes = simlib.quiet_console()
    with closing(simlib.campaign(f"mercy_camp_{which}_{recovery}", cls="ranger", seed=114, location="south_fields")) as game:
        scene = game.scene
        scene.enter("south_fields")
        who = scene.acting
        state = scene.player_of(who)
        state.character.passives = [Passive(id="gift", name="Hunter's Mercy", mechanic=quarry.MERCY, description="", tier="light")]
        tpl = next(iter(arcs.TEMPLATES.values()))
        quest = quests._quest("missing", "F", "Find the courier", scene.minutes, victim="a courier", template=tpl["id"])
        arc = arcs.build(scene.world, game.store, quest, "guild_house", 1, "chain", "test", scene.minutes, 114)
        node = arcs.current(arc)
        if recovery.startswith("finale"):
            while node["kind"] != "boss":
                arcs.complete_node(arc, node["id"])
                node = arcs.current(arc)
        else:
            node["kind"] = "lair"
        node.update(place=state.location, status="active")
        arc["story"] = scene.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
        camp = scene.camp_build(arc, node, tpl)
        camp["leader"] = dict(creature="bandit", level=1, name="Hearth")
        camp["guards"] = [dict(creature="bandit", level=1, name=f"Warden {i}", state="up") for i in range(5)]
        node["camp"] = camp
        data = {"arcs": [arc]}
        game.store.save_arcs(data)
        quest["arc"] = arc["id"]
        state.quests.append(quest)
        game.store.save_player(state, who)
        assert scene.camp_battle(data, arc, node, tpl)
        fight = scene.combat.fight
        members = {f.id: f for f in fight.fighters + fight.reserves if f.side == "enemy"}
        spared, dead = members[which], members["e2"]
        spared.hp, spared.unconscious_round = 1, fight.round
        if recovery.startswith("finale"):
            fight.fighters.extend(fight.reserves)
            fight.reserves = []
            for f in members.values():
                if f is not spared:
                    f.hp = 0
            leader = members["e0"]
            if recovery == "finale_yield":
                leader.hp, leader.surrendered = 1, True
            fight.over = "victory"
            scene.combat.finish()
            state = scene.player_of(who)
            assert next(q["progress"] for q in state.quests if q.get("arc") == arc["id"]) == 1
            assert "fallen:" + spared.quarry_ref in mercy.custody_choices(scene, who)
            assert len(state.prisoners) == int(leader.alive), state.prisoners
            if leader.alive:
                row = game.store.load_quarry_evidence()["animals"][leader.quarry_ref]
                assert row["npc"] in state.prisoners
            return
        dead.hp = 0
        members["e1" if which == "e0" else "e0"].hp = 3
        wanted = {fid: (f.quarry_ref, f.hp) for fid, f in members.items() if f is not dead and f is not spared}
        fight.over = "fled"
        scene.combat.finish()
        scene = game.reopen(opening=False)
        assert spared.quarry_ref in mercy.here(scene, who)
        assert not scene.search_spared_camp("the camp")
        if recovery == "abandon":
            scene.arc_quest_gone(quest, "given up")
            evidence = game.store.load_quarry_evidence()
            assert not any(row.get("in_encounter") for row in evidence["animals"].values())
            assert spared.quarry_ref in mercy.here(scene, who)
            return
        if recovery == "bound":
            assert mercy.take_into_custody(scene, who, "fallen:" + spared.quarry_ref)
            scene.advance_quiet(60)
        if recovery == "heal":
            assert mercy.heal(scene, who, "fallen:" + spared.quarry_ref, 25)
            hp = game.store.load_quarry_evidence()["animals"][spared.quarry_ref]["fighter"]["resources"]["hp"]
            wanted[spared.id] = (spared.quarry_ref, hp)
        assert scene.arc_arrival()
        fight = scene.combat.fight
        there = [f for f in fight.fighters + fight.reserves if f.side == "enemy"]
        assert {f.id: (f.quarry_ref, f.hp) for f in there} == wanted, ([(f.id, f.quarry_ref, f.hp) for f in there], wanted)
        assert fight.purpose.data["leader"] == "Hearth"
        fight.fighters.extend(fight.reserves)
        fight.reserves = []
        for f in there:
            f.hp = 0
        fight.over = "victory"
        scene.combat.finish()
        step = arcs.node(scene.my_arc()[1], node["id"])
        if recovery == "heal" or which != "e0":
            assert step["clue_given"]
        else:
            assert not step["clue_given"] and step["spared_leader"] == spared.quarry_ref
            assert scene.search_spared_camp("the camp")
            assert not any("on the body" in s.lower() for _, s in notes)
        assert not any(row.get("in_encounter") for row in game.store.load_quarry_evidence()["animals"].values())


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        return_to_camp("e1", "finale")
        return_to_camp("e1", "finale_yield")
        return_to_camp("e0", "sleep")
        return_to_camp("e0", "heal")
        return_to_camp("e0", "bound")
        return_to_camp("e1", "sleep")
        return_to_camp("e1", "abandon")
    print("PASS camp retreat with sleeping, healed, or bound leader and with a sleeping guard")
