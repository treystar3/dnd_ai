"""A purchase refresh can show only the purse and stock its command committed."""
from contextlib import redirect_stdout
from io import StringIO
import sys
sys.path.insert(0, ".")

import simlib
from engine import inventory, money, operation
from ui import console
from ui.gui.bridge import Bridge

simlib.install(simlib.Stub("warrior", 3))
inventory.RULES["bind_shop_clicks"] = True
game = simlib.campaign("market_refresh_c131_test", seed=7, minutes=0, location="parth")
scene = game.scene
scene.enter("parth")
buyer = scene.player_of(scene.acting)
buyer.character.coins = money.to_smallest(gold=500)
for person in scene.present:
    simlib.view(person, scene.acting).met = True
    game.store.save_npc(person)
game.store.save_player(buyer)
bridge = Bridge()
panels = []


def panel(name, data):
    if name == "shop":
        panels.append((data, game.store._db.in_transaction, operation.current() is not None))
    return bridge.panel(name, data)


def listing(data):
    return next(row for seller in data["sellers"] for row in seller["wares"] if row["kind"] == "stock")


bridge.page.set("panel", panel)
bridge.install()
try:
    scene.play("#shop")
    selected = listing(panels[-1][0])
    before = game.store.load_player().character.coins
    begin = len(bridge.log)
    commit = game.store.commit_operation

    def fail_after_settlement(op):
        commit(op)
        raise RuntimeError("injected after settlement, before COMMIT")

    game.store.commit_operation = fail_after_settlement
    scene.play(selected["buy_command"])
    game.store.commit_operation = commit
    assert scene.stood is False and game.store.load_player().character.coins == before
    assert not any(e["k"] in ("side_begin", "panel", "side_end") for _, e in bridge.log[begin:]), (
        "the shop published its uncommitted refresh", [(d["purse"], tx) for d, tx, _ in panels])

    count = len(panels)
    scene.play(selected["buy_command"])
    assert scene.stood is True and len(panels) == count + 1
    data, in_transaction, in_operation = panels[-1]
    paid = game.store.load_player().character.coins
    assert not in_transaction and not in_operation, "the refresh reached the GUI before commit"
    assert paid == before - selected["price"] and data["purse"] == money.fmt(paid)
    assert all(row["key"] != selected["key"] for seller in data["sellers"] for row in seller["wares"])

    for view in ("#shop", "#store", "#wares", "#buy", "#shopsell"):
        previous = listing(data)
        before = game.store.load_player().character
        cmd = view
        if view == "#shopsell":
            sale = data["sell"][0]
            cmd = f"#shopsell {sale['buyer']} {sale['uid']} {sale['qty']} {sale['total']}"
        begin = len(bridge.log)
        game.store.commit_operation = fail_after_settlement
        try:
            scene.play(cmd)
        finally:
            game.store.commit_operation = commit
        assert scene.stood is False
        after = game.store.load_player().character
        assert (after.coins, after.inventory) == (before.coins, before.inventory), cmd
        output = [e for _, e in bridge.log[begin:] if e["k"] in ("side_begin", "panel", "side_end") or e.get("pane") == "side"]
        assert not output, (cmd, "replaced the visible shop during rollback", [e["k"] for e in output])
        scene.play(previous["buy_command"])
        data, in_transaction, in_operation = panels[-1]
        paid = game.store.load_player().character.coins
        assert scene.stood and paid == before.coins - previous["price"], (cmd, "lost the visible Buy button")
        assert not in_transaction and not in_operation and data["purse"] == money.fmt(paid)
        begin = len(bridge.log)
        scene.play(cmd)
        data, in_transaction, in_operation = panels[-1]
        stream = [e["k"] for _, e in bridge.log[begin:] if e["k"] in ("side_begin", "panel", "side_end")]
        assert scene.stood and stream == ["side_begin", "panel", "side_end"] and not in_transaction and not in_operation, cmd
        if view == "#shopsell":
            paid += sale["total"]
            assert paid == game.store.load_player().character.coins
            assert all(row["uid"] != sale["uid"] for row in data["sell"])
finally:
    bridge.uninstall()

try:
    selected = listing(data)
    terminal = StringIO()
    with console.use(console.Stdout()), redirect_stdout(terminal):
        game.store.commit_operation = fail_after_settlement
        scene.play(selected["buy_command"])
        game.store.commit_operation = commit
    assert scene.stood is False and "Your purse:" not in terminal.getvalue()
    assert game.store.load_player().character.coins == paid
    selected = listing(scene.shop_data())
    with console.use(console.Stdout()), redirect_stdout(terminal):
        scene.play(selected["buy_command"])
    assert scene.stood is True and f"Your purse: {money.fmt(paid - selected['price'])}" in terminal.getvalue()
finally:
    game.close()
print("PASS the window and terminal refresh only committed purchases and show their saved purse and stock.")
