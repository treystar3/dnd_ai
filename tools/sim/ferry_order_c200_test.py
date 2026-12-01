"""(c200) Other seats control their boarding. Holding and releasing have ordinary consumers."""
from contextlib import closing
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
import config

simlib.install(simlib.Stub("warrior", 200))
simlib.quiet_console()
from engine import actor, ferry_order
from core.models import Entity
from ui import console

REF = "ferry:parth"
WHO = "player"


def fixture(name, *, fresh=True):
    game = simlib.campaign("ferry_order_c200_" + name, location="parth", fresh=fresh)
    if fresh:
        for cid, label, place in (("nera", "Nera", "parth"), ("sela", "Sela", "parth"), ("rem", "Rem", "willowmead")):
            row = game.store.load_player().model_copy(deep=True)
            row.character.id, row.character.name, row.location = cid, label, place
            game.store.save_player(row, cid)
        ferry_order.enroll(game.store)
    return game


def scene(game, cid):
    with game.store.character_rows(cid) as valid:
        assert valid
        return game.session.scene(game.catalog, game.store.load_player(), out=console.channel())


def run(game, cid, action, *, condition="", target="", choice=None, crash=False):
    ws = scene(game, cid)
    with game.store.character_rows(cid), actor.bind(ws.actor):
        if choice is None:
            choice = ferry_order.prepare(ws, cid, REF, action, condition=condition, target=target)
        assert choice, (action, cid, target, condition)
        result = None
        with ws.operation("command:ferry", action) as op:
            result = ferry_order.execute(ws, cid, choice)
        assert op.state == ("rolled_back" if crash else "committed"), (op.state, ws.last_crash)
        return result


def see(game, cid=WHO):
    return ferry_order.view(game.store, cid, REF)


def hold(game, condition="until_aboard", target="nera"):
    return run(game, WHO, "hold", condition=condition, target=target)


def course():
    with closing(fixture("course")) as game:
        assert see(game, "rem") == {}
        assert ferry_order.participants(game.store, WHO, REF)["nera"] == "Nera"
        assert "rem" not in ferry_order.participants(game.store, WHO, REF)
        assert hold(game).status == "achieved"
        assert see(game)["order"]["state"] == "armed" and see(game)["holding"]
        assert "order" not in see(game, "nera")
        assert run(game, WHO, "hoist").reason == "hands_occupied"
        assert run(game, "sela", "board").status == "achieved"
        assert run(game, "sela", "launch").reason == "tethered"
        assert see(game)["order"]["state"] == "armed"
        with patch.object(ferry_order, "_consume_board", side_effect=RuntimeError("power loss before consuming boarding")):
            run(game, "nera", "board", crash=True)
    with closing(fixture("course", fresh=False)) as game:
        assert not see(game, "nera")["aboard"] and see(game)["holding"]
        assert run(game, "nera", "board").status == "achieved"
        released = see(game)["order"]
        assert released["state"] == "fulfilled" and not see(game)["holding"]
        assert run(game, "nera", "board").reason == "already_aboard"
        assert see(game)["order"] == released
        assert run(game, WHO, "hoist").status == "achieved"
        assert run(game, "sela", "launch").status == "achieved"
        assert see(game, "nera")["position"] == "away"
        assert run(game, "nera", "leave").reason == "away_from_berth"


def host_order():
    with closing(fixture("order")) as game:
        ws = scene(game, WHO)
        choice = ferry_order.prepare(ws, WHO, REF, "hold", condition="until_aboard", target="nera")
        run(game, "nera", "board")
        assert run(game, WHO, "hold", choice=choice).status == "achieved"
        assert not see(game)["holding"] and see(game)["order"]["state"] == "fulfilled"
        hold(game, "next_board")
        assert see(game)["holding"] and see(game)["order"]["state"] == "armed"
        old = ferry_order.prepare(ws, WHO, REF, "cancel")
        run(game, WHO, "amend", target="sela", condition="next_board")
        assert run(game, WHO, "cancel", choice=old).reason == "order_changed"
        run(game, "nera", "leave")
        run(game, "nera", "board")
        assert see(game)["holding"]
        run(game, WHO, "cancel")
        run(game, "sela", "board")
        assert see(game)["holding"] and see(game)["order"]["state"] == "cancelled"
        assert run(game, "sela", "release").status == "refused"
        assert run(game, WHO, "release").status == "achieved"
        run(game, "nera", "leave")
        hold(game, "aboard_now")
        assert see(game)["holding"] and see(game)["order"]["state"] == "condition_false"
        run(game, "nera", "board")
        assert see(game)["holding"]
        run(game, WHO, "amend", condition="next_board", target="nera")
        old = ferry_order.prepare(ws, WHO, REF, "cancel")
        run(game, "nera", "leave")
        original = ferry_order._consume_board
        with patch.object(ferry_order, "_consume_board", wraps=original) as delivery:
            run(game, "nera", "board")
        assert not see(game)["holding"]
        assert run(game, WHO, "cancel", choice=old).reason == "order_changed"
        assert see(game)["order"]["state"] == "fulfilled"
        hold(game, "next_board")
        with game.store.transaction():
            original(game.store, game.store.load_entity(REF), delivery.call_args.args[-1])
        assert see(game)["holding"] and see(game)["order"]["state"] == "armed"


def disconnected_observer():
    with closing(fixture("offline")) as game:
        assert hold(game, "observe_board").reason == "observation_unavailable"
        run(game, WHO, "hold")
        # (c200) Even an old armed observation order cannot fire from the presence of an offline character.
        order = game.store.load_entity("ferry_order:" + WHO)
        order.state = "armed"
        order.data.update(condition="observe_board", target="nera", target_name="Nera")
        game.store.save_entity(order)
    with closing(fixture("offline", fresh=False)) as game:
        run(game, "nera", "board")
        assert see(game)["order"]["state"] == "armed" and see(game)["holding"]


def evidence():
    with closing(fixture("evidence")) as game:
        store = game.store
        store.meta.minutes = 715
        store.save_meta()
        assert hold(game, "observe_board").reason == "observation_unavailable"
        assert not see(game)["holding"] and "order" not in see(game)
        run(game, WHO, "hold")
        assert run(game, WHO, "amend", target="nera", condition="observe_board").reason == "observation_unavailable"
        store.meta.minutes = 725
        store.save_meta()
        run(game, "nera", "board")
        assert see(game)["holding"] and see(game)["order"]["state"] == "held"
        assert "nera" not in ferry_order.participants(store, WHO, REF)
        store.meta.minutes = 750
        store.save_meta()
        assert not see(game)["tethered"] and see(game)["order"]["state"] == "expired"
        assert run(game, WHO, "hold").reason == "held"
        store.save_entity(Entity(ref="feature:parth:inner", kind="feature", name="inner room",
                                 state="known", place="parth", data={"depth": 1}))
        ws = scene(game, WHO)
        with actor.bind(ws.actor), ws.operation("action:move", "Enter the room."):
            ws.player_of(WHO).spot = "feature:parth:inner"
        assert not see(game) and store.load_entity(REF).data["holder"] == ""
        with actor.bind(ws.actor), ws.operation("action:move", "Return to the quay."):
            ws.player_of(WHO).spot = ""
        assert see(game)["order"]["state"] == "interrupted"
        assert run(game, WHO, "hold").status == "achieved"
        ws.play("#goto trading_square")
        assert store.load_player().location == "trading_square"
        assert not see(game) and store.load_entity(REF).data["holder"] == ""


if __name__ == "__main__":
    with patch.object(config, "DECLARATION_READING", "graph"):
        course()
        host_order()
        disconnected_observer()
        evidence()
    print("ok durable ferry holds, event order and consumers")
