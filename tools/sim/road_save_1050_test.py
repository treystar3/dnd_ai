"""(f1050) A save from the shared road trial opens as an ordinary game: a character left on a bank of the crossing wakes where the
off-map rule sends them and nobody else moves, a stop on the road leads to its two towns alone, the crossing and the cart wait
unread, and the road is walked as any other."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from core.models import Entity
from engine import inventory, roads

HOME, FAR, WORK = "parth", "willowmead", "trading_square"
NEAR, OPPOSITE, SITE = "support_kings_road_parth_bank", "support_kings_road_willowmead_bank", "support:kings_road_crossing"


def trial_rows(store, who):
    """What the trial saved, copied from its writers: the crossing, its two banks and a driver's cart with grain in it."""
    grain = inventory.make_good("grain", 2)
    with store.transaction():
        for ref, kind, name, more in (
                (SITE, "shared_support", "damaged crossing", dict(place=NEAR, data=dict(
                    near=NEAR, far=OPPOSITE, aliases=["crossing", "support"], capacity="closed", incarnation=1))),
                (f"support_bank:{NEAR}", "support_bank", "damaged crossing", dict(place=NEAR, links={"support": SITE})),
                (f"support_bank:{OPPOSITE}", "support_bank", "damaged crossing", dict(place=OPPOSITE, links={"support": SITE})),
                ("carrier:farm", "support_carrier", "handcart", dict(owner=who, place=NEAR, data=dict(
                    cargo=[grain.model_dump()], initial_load=[grain.uid, 2], incarnation=2)))):
            store.save_entity(Entity(ref=ref, kind=kind, name=name, **more))


def opened(tag, **player):
    """A trial save whose first character's record holds `player`, with a second character elsewhere, opened again."""
    game = simlib.campaign(f"road_save_1050_{tag}", location=HOME, minutes=660)
    store = game.store
    trial_rows(store, "player")
    other = store.load_player()
    other.character.id, other.location = "guest", WORK
    other.character.equipment, other.character.inventory = {}, []      # the first character's own things
    store.save_player(other, "guest")
    me = store.load_player()
    for key, value in player.items():
        setattr(me, key, value)
    store.save_player(me)
    return game, game.reopen(opening=True)


stub = simlib.Stub("warrior", 1050)
with simlib.install(stub), patch.dict(roads.R, chance_per_leg=0):
    simlib.quiet_console()

    def play(ws, words, **step):
        stub.plan = [step]
        ws.play(words)
        assert not ws.last_crash, (words, ws.last_failure)

    # ---- left on a bank: awake where the off-map rule sends them, the other character where they were, then down the road and across it
    game, ws = opened("bank", location=NEAR)
    with closing(game):
        assert NEAR not in ws.world.places and ws.player_of(ws.acting).location == ws.waking_place(ws.acting)
        assert ws.store.load_player().location == ws.waking_place(ws.acting) and ws.store.load_player("guest").location == WORK
        rows = [ws.store.load_entity(ref).model_dump() for ref in (SITE, "carrier:farm")]
        play(ws, "I walk to Willowmead.", kind="move", destination=FAR)
        assert ws.store.load_player().location == FAR, ws.store.load_player().location
        assert rows == [ws.store.load_entity(ref).model_dump() for ref in (SITE, "carrier:farm")]
        assert ws.store.load_player().road is None

    # ---- standing at a stop on the road, which the trial joined to its banks on the map: it leads to the two towns alone
    probe = simlib.campaign("road_save_1050_probe", location=HOME)
    with closing(probe):
        stop = roads.make_stop(probe.scene.world, HOME, FAR, 0.25, 120, "a cart stands in the road", "", "A cart", "A cart stands here.", "")
    stop.update(log=[], text="", resume="", bound=FAR, kind="event", tier="normal")
    game, ws = opened("stop", location=stop["id"], road=stop)
    with closing(game):
        assert ws.player_of(ws.acting).location == stop["id"]
        ways = ws.world.places[stop["id"]].connects
        assert {HOME, FAR} == set(ways), ways
        play(ws, "I walk on to Willowmead.", kind="move", destination=FAR)
        assert ws.store.load_player().location == FAR
print("PASS a shared road trial's save opens and plays: nobody stands at a bank, and the road is an ordinary road")
