"""Visible world objects, carried objects and worn equipment keep their actual custody in the reader's scene."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import inventory, items, objects
from scenes import inference_frame


simlib.install(simlib.Stub("warrior", 88))
simlib.quiet_console()
with closing(simlib.campaign("inference_objects_c186", seed=88, location="trading_square", minutes=120)) as game:
    ws = game.scene
    ws.enter("trading_square")
    actor = ws.acting
    player = ws.player_of(actor)
    here = player.location
    hammer = objects.make(game.store, here, "a jeweller's hammer", "UNSEEN NOTES", minute=ws.minutes)
    pincers = objects.make(game.store, here, "sugar tongs", minute=ws.minutes)
    assert objects.take(game.store, pincers, actor, ws.minutes) == ""
    other = objects.make(game.store, here, "a slate tally", minute=ws.minutes)
    assert objects.take(game.store, other, "someone_else", ws.minutes) == ""
    hidden = objects.make(game.store, here, "a silver awl", minute=ws.minutes)
    objects.change(game.store, hidden, "hidden", ws.minutes)
    away = objects.make(game.store, "watch_tower", "a marking knife", minute=ws.minutes)
    grain = inventory.make_good("flour", 2)
    player.character.inventory.append(grain)
    slot, worn = next(iter(player.character.equipment.items()))
    game.store.save_player(player, actor)
    bread = inventory.make_good("trail_ration")
    ground_state = game.store.load_place(here)
    inventory.leave_on_ground(ground_state, bread, ws.minutes)
    game.store.save_place(ground_state)

    for reopened in (False, True):
        scene = game.reopen(opening=False) if reopened else ws
        before = game.store._db.total_changes
        frame = inference_frame.build(scene)
        assert game.store._db.total_changes == before
        ground = {e["id"]: e for e in frame["ground"]}
        pack = {e["id"]: e for e in frame["pack"]}
        assert hammer.ref in ground and pincers.ref in pack, (ground, pack)
        assert ground[hammer.ref] == {"id": hammer.ref, "name": hammer.name, "count": 1}
        assert pack[pincers.ref] == {"id": pincers.ref, "name": pincers.name, "count": 1}
        assert ground[bread.uid]["count"] == 1 and pack[grain.uid]["count"] == 2
        assert {"id": worn.uid, "name": items.display_name(worn), "count": worn.quantity, "slot": slot} in frame["equipment"]
        assert not ({worn.uid, other.ref, hidden.ref, away.ref} & (pack.keys() | ground.keys()))
        assert "UNSEEN NOTES" not in str(frame)
        assert game.store.load_entity(hammer.ref).state == "here" and game.store.load_entity(pincers.ref).owner == actor
print("PASS world-object visibility, item stacks, actor custody, worn equipment, no writes and reopened persistence")
