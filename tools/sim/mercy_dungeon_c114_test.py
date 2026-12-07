"""(c114) Clearing a chamber and killing its named master are separate facts."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import bosses, combat, mercy, quarry, quarry_evidence, quests


def dungeon(spare_boss, retreat=False):
    stub = simlib.Stub("ranger", 114)
    simlib.install(stub)
    simlib.quiet_console()
    with closing(simlib.campaign("mercy_dungeon_" + str(spare_boss), cls="ranger", seed=114)) as game:
        ws = game.reopen()
        ws.ensure_dungeons()
        d = next(d for d in game.store.load_dungeons() if not d.get("fixed"))
        d["floors"] = [{"letter": "F", "level": 1, "chambers": [
            {"kind": "fight", "creature": "wolf", "level": 1, "count": 1, "boss": True}]}]
        d["cleared"] = [-1, -1]
        ws.save_dungeon(d)
        state = ws.player_of(ws.acting)
        state.location = d["entrance"]
        state.character.passives = [Passive(id="gift", name="Hunter's Mercy", mechanic=quarry.MERCY,
                                            description="", tier="light")]
        state.quests.extend([quests._quest("dungeon_boss", "F", "Slay the master", ws.minutes, dungeon=d["id"]),
                             quests._quest("delve", "F", "Clear the floor", ws.minutes, dungeon=d["id"], floor=0)])
        game.store.save_player(state, ws.acting)
        ws.enter(d["entrance"])
        ws.on_delve(None, "I descend to the master.")
        fight = ws.combat.fight
        boss = next(f for f in fight.fighters if f.rank == "boss")
        boss.boss = bosses.make(bosses.kit_for(boss.category), "captain", boss.name)
        bosses._guards(fight, boss, 1)
        guard = fight.fighters[-1]
        assert guard.quarry_ref != boss.quarry_ref
        quarry_evidence.encountered(ws, ws.acting, [guard])
        spared, dead = (boss, guard) if spare_boss else (guard, boss)
        assert spared.quarry_ref
        spared.hp = 1
        spared.unconscious_round = fight.round
        if not retreat:
            dead.hp = 0
        fight.over = "fled" if retreat else "victory"
        ws.combat.finish()
        if retreat:
            assert ws.dungeon_here()["cleared"] == [-1, -1]
            ws = game.reopen()
            ws.on_delve(None, "I return before the master wakes.")
            assert ws.combat
            guards = ws.combat.fight.enemies()
            assert [e.quarry_ref for e in guards] == [guard.quarry_ref]
            guards[0].hp = 0
            ws.combat.fight.over = "victory"
            ws.combat.finish()

        def progress(scene, kind):
            return next(q["progress"] for q in scene.player_of(scene.acting).quests if q["kind"] == kind)

        def kill_news():
            return [row for row in game.store.load_world_state()["news"] if "killed " + d["boss_name"] in row["text"]]

        assert ws.dungeon_here()["cleared"] == [0, 0] and progress(ws, "delve") == 1
        assert progress(ws, "dungeon_boss") == int(not spare_boss), (spare_boss, progress(ws, "dungeon_boss"))
        assert len(kill_news()) == int(not spare_boss)
        if not spare_boss:
            ws.on_delve(None, "I return to the master.")
            assert not ws.combat
            return
        ws.on_leave_dungeon(None, "I climb out.")
        ws = game.reopen()
        ws.on_delve(None, "I return to the master's chamber.")
        assert not ws.combat and boss.quarry_ref in mercy.here(ws, ws.acting)
        ws.advance_quiet(60)
        quarry_evidence.keep_owner(ws.store, ws.acting, boss.quarry_ref)
        assert not quarry_evidence.sought_kind(ws, ws.acting, "wolf"), "the local hunt must not offer the dungeon boss as fresh wildlife"
        ws.on_delve(None, "I return for the surviving master.")
        assert ws.combat
        actual = ws.combat.fight.enemies()
        assert len(actual) == 1 and actual[0].quarry_ref == boss.quarry_ref and actual[0].hp == 1
        actual[0].hp = 0
        ws.combat.fight.over = "victory"
        ws.combat.finish()
        assert len(kill_news()) == 1 and progress(ws, "dungeon_boss") == 1
        assert game.store.load_quarry_evidence()["animals"][boss.quarry_ref]["dead"]
        ws.on_delve(None, "I descend again.")
        assert not ws.combat


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        dungeon(True)
        dungeon(False)
        dungeon(True, retreat=True)
    print("PASS dungeon boss and guard outcomes, clear vs slay, and return after wake")
