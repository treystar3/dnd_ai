"""(f985) A save from the deed-first trial opens as an ordinary game: its marked wall is a part like any other and its chalk a thing."""
import json
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import features, objects
from storage.playerstable import TABLE

CAVE = "tidepool_caves"
WALL, DRY = features.ref_of(CAVE, "first_chamber"), features.ref_of(CAVE, "dry_chamber")


def trial_rows(store, who):
    """What the trial saved: the surface and its arrow, a stick of chalk in hand, and the way the character came in."""
    with store.transaction():
        wall = store.load_entity(WALL)
        wall.data.update(incarnation=1, deed_surface=dict(name="the rock wall", waterline=True, placements=["dry"]),
                         deed_mark=dict(shape="arrow", placement="dry", direction_ref=DRY, band="", medium="chalk"))
        store.save_entity(wall)
        chalk = objects.make(store, CAVE, "chalk fragment", "Enough chalk for one mark.", "authored", store.meta.minutes, WALL)
        assert objects.take(store, chalk, who, store.meta.minutes) == ""
        chalk = store.load_entity(chalk.ref)
        chalk.data.update(deed_medium="chalk", incarnation=2)
        store.save_entity(chalk)
        body, = store._db.execute(f'SELECT json FROM "{TABLE}"').fetchone()
        store._db.execute(f'UPDATE "{TABLE}" SET json = ?', (json.dumps(dict(json.loads(body), spot=WALL, deed_arrival=[WALL, DRY])),))
    return chalk.ref


stub = simlib.Stub("warrior", 985)
with simlib.install(stub), closing(simlib.campaign("deed_save_985", location=CAVE, minutes=600)) as game:
    simlib.quiet_console()
    game.scene.enter(CAVE)
    chalk = trial_rows(game.store, game.scene.acting)
    ws = game.reopen(opening=True)
    assert features.spot_of(ws).ref == WALL, features.spot_of(ws)

    def play(words, **step):
        stub.plan = [step]
        ws.play(words)
        assert not ws.last_crash, (words, ws.last_failure)
        return ws.store.load_entity(chalk)

    play("I look around.", kind="look")
    play("I walk to the dry chamber.", kind="move", destination=DRY)
    assert ws.player_of(ws.acting).spot == DRY
    play("I walk back to the first chamber.", kind="move", destination=WALL)
    assert ws.player_of(ws.acting).spot == WALL
    piece = play("I drop the chalk fragment.", kind="drop", item="chalk fragment")
    assert (piece.state, piece.owner, piece.place) == ("here", "", CAVE), piece
    piece = play("I pick up the chalk fragment.", kind="pick_up", item="chalk fragment")
    assert (piece.state, piece.owner) == ("carried", ws.acting), piece
    body, = ws.store._db.execute(f'SELECT json FROM "{TABLE}"').fetchone()
    assert "deed_arrival" not in json.loads(body), "the next save drops the trial's note"
print("PASS a deed-first save opens, and its wall and chalk are ordinary")
