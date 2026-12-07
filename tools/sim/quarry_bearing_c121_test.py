"""(c121) A Ranger keeps one living individual by sight or track, across places, routines and reloads."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import battlefield, clock, combat, effects, exits, features, pulse, roads, routines
from npc.models import NPC
from scenes.combat_scene import service_of
from world.loader import Place


def check_fight(ws, who):
    from engine import quarry, quarry_evidence
    state = ws.player_of(who)
    me = combat.fighter_from_character(state.character)
    wolf = combat.fighter_from_creature(ws.world.bestiary["wolf"], 1, "normal", "enemy")
    quarry_evidence.encountered(ws, who, [wolf])
    zones = {key: battlefield.BattleZone(id=key, name=name) for key, name in
             (("start", "the ford"), ("middle", "the rise"), ("back", "the reeds"))}
    ground = battlefield.Battlefield(zones=zones, start="start", edges=[
        battlefield.BattleEdge(a="start", b="middle"), battlefield.BattleEdge(a="middle", b="back")])
    fight = combat.Combat(fighters=[me, wolf], battlefield=ground)
    battlefield.place_fighters(fight)
    ws.combat = SimpleNamespace(fight=fight, service=service_of(ws))
    key = "sight:" + wolf.quarry_ref
    assert quarry.mark(ws, who, key)
    assert quarry.bearing(ws, who) == "here"
    effects.put_status(me, "blinded", 1)
    assert not quarry.choices(ws, who) and quarry.bearing(ws, who) == "here"
    effects.end_status(me, "blinded")
    battlefield.enter_zone(fight, wolf, "back")
    ground.zones["back"].tags = ["concealed"]
    assert key not in dict(quarry.choices(ws, who))
    assert quarry.bearing(ws, who) == "toward the rise"
    battlefield.enter_zone(fight, me, "middle")
    assert quarry.bearing(ws, who) == "toward the reeds"
    ws.combat = None


def check_travel(ws, who):
    from engine import quarry
    state = ws.player_of(who)
    other = state.model_copy(deep=True)
    other.character.id = "other_ranger"
    other.character.name = "Kell"
    other.quarry_ref = ""
    ws.store.save_player(other, other.character.id)
    key = "sight:character:" + other.character.id
    assert dict(quarry.choices(ws, who))[key] == "Kell"
    assert quarry.mark(ws, who, key)
    ahead = exits.sector_of(exits._heading(ws.world, "parth", "willowmead"))
    stops = []
    for fraction in (0.25, 0.75):
        stop = roads.make_stop(ws.world, "parth", "willowmead", fraction, 120, "", "", "")
        ws.world.add_place(Place.model_validate(stop["place"]))
        stops.append(stop["id"])
    state.location, other.location = stops
    ws.store.save_player(other, other.character.id)
    assert key not in dict(quarry.choices(ws, who)) and quarry.bearing(ws, who) == ahead
    state.location, other.location = reversed(stops)
    ws.store.save_player(other, other.character.id)
    assert quarry.bearing(ws, who) == exits.sector_of(exits._heading(ws.world, "willowmead", "parth"))
    state.location = other.location = "parth"
    state.delve = {"dungeon": "lair", "floor": 0, "chamber": 2}
    other.delve = {"dungeon": "lair", "floor": 1, "chamber": 0}
    ws.store.save_player(other, other.character.id)
    assert quarry.bearing(ws, who) == "below" and key not in dict(quarry.choices(ws, who))
    assert not ws.store.characters()[-1].quarry_ref
    state.delve = other.delve = None
    state.location = other.location = "tidepool_caves"
    features.ensure(ws, state.location)
    state.spot = features.ref_of(state.location, "second_beach")
    other.spot = features.ref_of(state.location, "dry_chamber")
    ws.store.save_player(other, other.character.id)
    assert quarry.bearing(ws, who) == "toward the first chamber"
    assert key not in dict(quarry.choices(ws, who))


def check_routine(ws, who):
    from engine import quarry
    state = ws.player_of(who)
    state.location, state.spot = "parth", ""
    for i in range(100):
        smith = NPC(id=f"smith{i}", name="Ren", role="smith", people="human", location=state.location)
        routine = routines.routine_for(ws.world, ws.store.meta.seed, smith)
        if routine:
            break
    assert routine
    away = next(m for m in range(0, 1440, 60) if clock.period(m) == routine["when"])
    ws.store.meta.minutes = (away + 720) % 1440
    ws.store.save_npc(smith)
    ws.present = [smith]
    assert quarry.mark(ws, who, "sight:npc:" + smith.id)
    ws.store.meta.minutes = away
    assert not quarry.mark(ws, who, "sight:npc:" + smith.id)
    assert quarry.bearing(ws, who) == quarry.direction(ws.world, "parth", routine["place"]) != "here"


def run():
    simlib.install(simlib.Stub("ranger", 121))
    simlib.quiet_console()
    game = simlib.campaign("quarry_bearings", cls="ranger", seed=3, location="parth")
    try:
        from engine import quarry
        ws = game.scene
        who = ws.acting
        state = ws.player_of(who)
        one, two = [NPC(id=key, name=name, people="human", role="guard", location="parth")
                    for key, name in (("first_warder", "Aran"), ("second_warder", "Tali"))]
        for n in [one, two]:
            game.store.save_npc(n)
        ws.present = [one, two]
        key, other = "sight:npc:" + one.id, "sight:npc:" + two.id
        assert not quarry.choices(ws, who) and not quarry.mark(ws, who, key)
        assert "quarry_ref" not in state.model_dump()
        state.character.passives.append(Passive(id="q", name="Q", description="", tier="light", mechanic=quarry.KEY))
        game.store.save_player(state, who)
        offered = dict(quarry.choices(ws, who))
        assert set((key, other)).issubset(offered) and "Aran" not in offered[key], offered
        assert quarry.mark(ws, who, key)
        assert quarry.bearing(ws, who) == "here"
        assert not quarry.mark(ws, who, "sight:npc:unknown") and state.quarry_ref == "npc:" + one.id
        ws.present = []
        assert not quarry.mark(ws, who, other)
        assert state.quarry_ref == "npc:" + one.id
        pulse.move_npc(game.store, one, "willowmead")
        ws = game.reopen(opening=False)
        assert ws.player_of(who).quarry_ref == "npc:" + one.id
        assert quarry.bearing(ws, who) == exits.sector_of(exits._heading(ws.world, "parth", "willowmead"))
        pulse.move_npc(game.store, one, "trading_square")
        assert quarry.bearing(ws, who) != exits.sector_of(exits._heading(ws.world, "parth", "willowmead"))
        ws.present = [two]
        assert quarry.mark(ws, who, other)
        ws = game.reopen(opening=False)
        assert ws.player_of(who).quarry_ref == "npc:" + two.id
        assert quarry.direction(ws.world, "trading_square", "parth") == "outside"
        assert quarry.direction(ws.world, "parth", "trading_square") == "toward the trading square"
        assert quarry.direction(ws.world, "parth", "unknown") == ""
        assert quarry.direction(ws.world, "parth", "parth") == "here"
        two.gone = "departed"
        game.store.save_npc(two)
        assert not quarry.bearing(ws, who) and ws.player_of(who).quarry_ref == "npc:" + two.id
        check_fight(ws, who)
        check_travel(ws, who)
        check_routine(ws, who)
        print("PASS witnessed selection, persistence, battlefield zones, road travel, different characters and depths")
    finally:
        game.close()


if __name__ == "__main__":
    run()
