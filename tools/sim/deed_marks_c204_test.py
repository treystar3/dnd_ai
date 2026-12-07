"""(c204) A made mark carries its physical details to another seat after a real return."""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, deed_marks, features, objects
from tools import declaration_trial as bench
from ui.gui.handoff import AcceptedInput

CAVE = "tidepool_caves"
STATION = features.ref_of(CAVE, "first_chamber")
BEACH = features.ref_of(CAVE, "second_beach")
DRY = features.ref_of(CAVE, "dry_chamber")


def seed_station(game, screens, minute=600):
    bench.prepare_fixture(game, {"seats": {who: {"place": CAVE, "kit": False} for who in bench.SEATS}}, screens)
    game.reopen(opening=False)
    game.scene.enter(CAVE)
    store = game.store
    with store.transaction():
        store.meta.minutes = minute
        store.save_meta()
        for who in bench.SEATS:
            player = store.load_player(who)
            player.spot = STATION if who in ("player", "nera") else DRY
            store.save_player(player, who)
        surface = store.load_entity(STATION)
        surface.data["deed_surface"] = {"name": "the rock wall", "aliases": ["rock", "wall", "stone", "stone wall", "rock face"],
                                        "waterline": True, "placements": ["high_dry", "low_dry", "dry"]}
        surface.data["incarnation"] = store.next_object_incarnation()
        store.save_entity(surface)
        return stock(game, "player")


def stock(game, who):
    store = game.store
    with store.transaction():
        piece = objects.make(store, CAVE, "a chalk fragment", "Enough chalk for one mark.", "authored", store.meta.minutes, STATION)
        assert objects.take(store, piece, who, store.meta.minutes) == ""
        piece = store.load_entity(piece.ref)
        piece.data["deed_medium"] = "chalk"
        piece.data["incarnation"] = store.next_object_incarnation()
        store.save_entity(piece)
        return piece.ref


def snapshot(game):
    store = game.store
    return {"minute": store.meta.minutes, "mark": store.load_entity(STATION).data.get("deed_mark"),
            "positions": {who: [store.load_player(who).location, store.load_player(who).spot] for who in bench.SEATS},
            "materials": {who: [e.ref for e in objects.carried(store, who) if e.data.get("deed_medium")] for who in bench.SEATS}}


def perform(scene, offer):
    with scene.store.character_rows(scene.acting), actor.bind(scene.actor), scene.input("fixture", "opening"):
        with scene.operation("command:fixture", "fixture") as op:
            result = deed_marks.execute(scene, offer)
        assert op.state == "committed", op.failure
    return result


def submit(scene, stub, key, words, step):
    stub.plan = [step]
    assert scene.store.input_outcomes.reserve(scene.acting, key, words) == "accepted"
    scene.play(AcceptedInput(words, key, words))
    assert not scene.last_crash, scene.last_failure


def walk(scene, stub, ref, key):
    name = scene.store.load_entity(ref).name
    submit(scene, stub, key, "I walk to " + name + ".", dict(kind="move", destination=ref))
    return scene.store.load_player(scene.acting).spot


def marks():
    stub = simlib.Stub("warrior", 204)
    for shape, placement, destination in [("arrow", "high_dry", DRY), ("arrow", "waterline", BEACH),
                                           ("line", "waterline", ""), ("dot", "surface", "")]:
        screens = bench.make_screens()
        with simlib.install(stub), closing(simlib.campaign("deed_marks_c204_" + shape + placement, location=CAVE)) as game:
            chalk = seed_station(game, screens, minute=873 if placement == "waterline" else 600)
            maker = bench.scene_for(game, "player", screens)
            other = bench.scene_for(game, "nera", screens)
            remote = bench.scene_for(game, "corin", screens)
            def grant(scene, action, **kwargs):
                return deed_marks.prepare(scene, scene.acting, action, surface_ref=STATION, **kwargs)
            def draw(**kwargs):
                return grant(maker, "inscribe", material_ref=chalk, **kwargs)
            assert deed_marks.view(remote, remote.acting) is None
            assert grant(other, "inscribe", material_ref=chalk, shape="line", placement="surface") is None
            assert perform(other, grant(other, "inspect"))["status"] == "no_mark"
            initial = deed_marks.view(maker, maker.acting)
            assert initial["surface"] == {"ref": STATION, "name": "the rock wall", "station_name": "the first chamber",
                                          "aliases": ["rock", "wall", "stone", "stone wall", "rock face"]}
            assert initial["materials"] == [dict(ref=chalk, name="the chalk fragment", medium="chalk")]
            assert perform(other, grant(other, "observe")) == dict(status="observed", surface_ref=STATION, current_band="low")
            assert initial["came_from"] == "" and {d["ref"] for d in initial["directions"]} == {BEACH, DRY}
            assert "high_dry" in initial["placements"] and draw(shape="dot", placement="roof") is None
            assert draw(shape="line", placement="surface", direction_ref=DRY) is None
            assert draw(shape="arrow", placement="surface", direction_ref=STATION) is None
            assert draw(shape="spiral", placement="waterline") is None
            def offer():
                return draw(shape=shape, placement=placement, direction_ref=destination)
            assert perform(other, offer())["status"] == "unavailable"
            original = snapshot(game)
            stale = offer()
            with game.store.transaction():
                swapped = game.store.load_entity(chalk)
                swapped.data["incarnation"] = game.store.next_object_incarnation()
                game.store.save_entity(swapped)
            assert perform(maker, stale)["status"] == "stale" and snapshot(game) == original
            pending = offer()
            save = game.store.save_entity
            def fault(entity):
                if entity.ref == STATION and entity.data.get("deed_mark"):
                    raise RuntimeError("interrupted mark")
                save(entity)
            with patch.object(game.store, "save_entity", side_effect=fault):
                with maker.store.character_rows(maker.acting), actor.bind(maker.actor), maker.input("fixture", "opening"):
                    with maker.operation("command:fixture", "fixture") as op:
                        deed_marks.execute(maker, pending)
                    assert op.state == "rolled_back", op.state
            assert snapshot(game) == original
            accepted = perform(maker, offer())
            assert accepted["status"] == "marked" and not snapshot(game)["materials"]["player"]
            mark = dict(shape=shape, placement=placement, direction_ref=destination,
                        band=initial["band"] if placement == "waterline" else "")
            assert accepted["mark"] == mark and snapshot(game)["mark"] == mark
            assert perform(maker, pending)["status"] == "stale"
            spare = stock(game, "player")
            assert grant(maker, "inscribe", material_ref=spare, shape="line", placement="surface") is None
            before = snapshot(game)
            game.reopen(opening=False)
            assert snapshot(game) == before
            other = bench.scene_for(game, "nera", screens)
            assert perform(other, grant(other, "inspect"))["mark"] == mark
            comparison = perform(other, grant(other, "compare"))
            if placement == "waterline":
                assert comparison["endpoint_bands"] == "same"
                submit(other, stub, "wait_until_high", "I wait here for twenty minutes.", dict(kind="wait", wait_minutes=20))
                assert game.store.meta.minutes == 893
                again = perform(other, grant(other, "compare"))
                assert again["endpoint_bands"] == "different" and again["current_band"] == "high"
            else:
                assert comparison["status"] == "no_reference"
            if destination:
                seen = perform(other, grant(other, "inspect"))
                reached = walk(other, stub, seen["direction"]["ref"], "follow_visible_arrow")
                assert reached == (destination if seen["direction"]["open"] else STATION)
            assert game.store.load_player("player").spot == STATION and game.store.load_player("corin").spot == DRY


def crossings():
    stub, screens = simlib.Stub("warrior", 204), bench.make_screens()
    with simlib.install(stub), closing(simlib.campaign("deed_marks_c204_crossings", location=CAVE)) as game:
        chalk = seed_station(game, screens)
        maker = bench.scene_for(game, "player", screens)
        assert walk(maker, stub, DRY, "leave_chamber") == DRY
        assert walk(maker, stub, STATION, "return_from_dry") == STATION
        assert deed_marks.view(maker, "player")["came_from"] == DRY
        other = bench.scene_for(game, "nera", screens)
        assert deed_marks.view(other, "nera")["came_from"] == ""
        assert walk(other, stub, BEACH, "other_goes_to_beach") == BEACH
        assert walk(other, stub, STATION, "other_returns") == STATION
        game.reopen(opening=False)
        maker = bench.scene_for(game, "player", screens)
        other = bench.scene_for(game, "nera", screens)
        assert deed_marks.view(maker, "player")["came_from"] == DRY
        assert deed_marks.view(other, "nera")["came_from"] == BEACH
        assert walk(maker, stub, STATION, "stand_here_again") == STATION
        assert deed_marks.view(maker, "player")["came_from"] == DRY
        station = game.store.load_entity(STATION)
        station.data["deed_surface"]["waterline"] = False
        game.store.save_entity(station)
        assert deed_marks.prepare(maker, "player", "observe", surface_ref=STATION) is None
        assert deed_marks.prepare(maker, "player", "inscribe", surface_ref=STATION, material_ref=chalk,
                                  shape="arrow", placement="waterline", direction_ref=DRY) is None
        assert snapshot(game)["materials"]["player"] == [chalk] and not snapshot(game)["mark"]
        blocked = game.store.load_entity(DRY)
        blocked.state = "gone"
        game.store.save_entity(blocked)
        assert deed_marks.view(maker, "player")["came_from"] == ""
        assert deed_marks.view(other, "nera")["came_from"] == BEACH


if __name__ == "__main__":
    marks()
    crossings()
    print("deed_marks_c204 ok")
