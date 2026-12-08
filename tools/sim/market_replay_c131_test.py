"""A recorded Buy button replays in another slot with the recorded arm and leaves the caller's arm alone."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import simlib
from engine import inventory
from tools import rerun
from ui import console

simlib.install(simlib.Stub("warrior", 3))


def record(folder, enabled):
    inventory.RULES["bind_shop_clicks"] = enabled
    game = simlib.campaign("market_replay_c131_test", seed=7, minutes=0, location="parth")
    ws = game.scene
    ws.enter("parth")
    buyer = ws.player_of(ws.acting)
    buyer.character.coins = 10000
    for person in ws.present:
        simlib.view(person, ws.acting).met = True
        game.store.save_npc(person)
    game.store.save_player(buyer)
    game.close()
    game = simlib.campaign("market_replay_c131_test", fresh=False)
    pages = []

    def panel(name, data):
        if name == "shop":
            pages.append(data)
        return False

    def inputs():
        yield "#shop"
        seller, row = next((s, w) for s in pages[-1]["sellers"] for w in s["wares"] if w["kind"] == "ware" and w["price"])
        yield row.get("buy_command", f"#shopbuy ware {seller['id']} {row['key']} {row['price']}")
        yield "quit"

    controls = inputs()
    console.put("ask", lambda *a, main=False, **k: next(controls) if main else "yes")
    console.put("panel", panel)
    game.session.record(folder=folder)
    game.scene.run()
    assert game.store.load_player().character.coins < 10000
    game.close()


with tempfile.TemporaryDirectory(prefix="market_replay_c131_") as root:
    for enabled in (True, False):
        folder = Path(root) / f"market_{int(enabled)}"
        record(folder, enabled)
        inventory.RULES["bind_shop_clicks"] = not enabled
        result = rerun.replay(folder)
        assert result["matched"] == result["of"] == 3 and result["parted"] is None, result
        assert inventory.RULES["bind_shop_clicks"] is (not enabled)
        print(f"PASS all three inputs replayed with recorded arm {enabled} and the caller's setting was restored")
