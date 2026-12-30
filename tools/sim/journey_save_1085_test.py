"""(f1085) A save from the journey trials opens as an ordinary game: a hatch the trial opened is still open, a grille it left shut is
opened by no ruling, and a wait and a walk in one line are done in their order, by the ordinary reader."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import features

SQUARE, TOWER = "trading_square", "watch_tower"


def trial_rows(ws, store):
    """What the trials saved, copied from their writers: two passages, one of them opened."""
    for name, position, motion in (("the loading hatch", "open", "slide"), ("the iron grille", "closed", "lift")):
        part = features.register(ws, SQUARE, name, "tunnel", f"{name} is shut.", "known", "authored",
                                 extra=dict(operable=dict(position=position, motion=motion), holds="none"))
        if position == "open":
            part.data["operable"]["initial_description"] = part.data["what"]
            part.data.update(what="the loading hatch is opened now.", now={"opened": 0})
            store.save_entity(part)
        yield part.ref


stub = simlib.Stub("warrior", 1085)
with simlib.install(stub), closing(simlib.campaign("journey_save_1085", location=SQUARE, minutes=660)) as game:
    simlib.quiet_console()
    hatch, grille = trial_rows(game.scene, game.store)
    ws = game.reopen(opening=True)

    def way(ref):
        return features.open_now(ws.store.load_entity(ref), ws.minutes)[0]

    assert way(hatch) and not way(grille)
    before = ws.store.load_entity(grille).model_dump()
    with ws.store.transaction():
        assert features.change(ws, ws.store.load_entity(grille), "opened") == ""
    assert ws.store.load_entity(grille).model_dump() == before and not way(grille)

    start = ws.minutes
    stub.plan = [dict(kind="wait", wait_minutes=20), dict(kind="move", destination=TOWER)]
    ws.play("I wait twenty minutes, then walk to the watch tower.")
    assert not ws.last_crash, ws.last_failure
    assert ws.store.load_player().location == TOWER and ws.minutes >= start + 20 + ws.world.travel_minutes(SQUARE, TOWER)
    ws = game.reopen(opening=True)
    assert way(hatch) and not way(grille)
print("PASS a journey trial's save opens and plays: its passages stay as they were left, and a wait and a walk are done in order")
