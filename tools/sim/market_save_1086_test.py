"""(f1086) A save from the market trials opens as an ordinary game: the seller's question about a price is let go, a quote left open
binds nobody and ends with its seller, a refused bargain for work is forgotten, a room paid for but not yet told is told, and the shop sells at the price its row shows."""
import json
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import obligations, pulse

SQUARE = "trading_square"
ROOM = "You pay the innkeeper fifty copper for a room for the night."


def trial_rows(ws, seller, ware):
    """What the trials saved, copied from their writers: a quote half the ware's price, its question, and a job refused for goods."""
    store, who = ws.store, ws.acting
    quote = dict(actor=who, place=SQUARE, seller=seller["id"], kind="ware", key=ware["key"], count=1, unit_price=ware["price"] // 2)
    with store.transaction():
        obligations.open_(store, "shop_quote", seller["id"], who, ware["name"], ws.minutes,
                          dict(listing=quote, offered=None, shift=0, expires=ws.minutes + 600, speech_hash="d"))
        store.save_question(dict(kind="clarify", question="Buy it?", speaker="", turn=store.meta.turn,
                                 data=dict(question="Buy it?", purchase_choice=quote, payment_focus="bare")), who)
        store._put("presentation", json.dumps({"op1086": dict(
            lines=["Paid for a room."], steps=1, kind="action:buy", actor=who, gated=True, reader_input=True, local_only=False,
            calls=[["marker", [], {"receipts": [{"receipt": ROOM, "room_until": 1560}]}]])}))
        row = json.loads(store._db.execute("SELECT json FROM npcs WHERE id = ?", (seller["id"],)).fetchone()[0])
        row["regard"][who]["declined_work"] = "sweep the floor|bread"
        store._db.execute("UPDATE npcs SET json = ? WHERE id = ?", (json.dumps(row), seller["id"]))


stub = simlib.Stub("warrior", 1086)
with simlib.install(stub), closing(simlib.campaign("market_save_1086", location=SQUARE, minutes=120)) as game:
    shown = simlib.quiet_console()
    ws = game.scene
    ws.enter(SQUARE)
    buyer = ws.player_of(ws.acting)
    buyer.character.coins = 100_000
    with ws.store.transaction():
        ws.store.save_player(buyer)
        for npc in ws.present:
            simlib.view(npc).met = True
            ws.store.save_npc(npc)

    def priced(scene):
        return next((s, w) for s in scene.shop_data()["sellers"] for w in s["wares"] if w["kind"] == "ware" and w["price"] > 1)

    seller, ware = priced(ws)
    trial_rows(ws, seller, ware)
    ws = game.reopen(opening=True)
    assert [t for kind, t in shown if t == ROOM] == [ROOM] and not ws.store.unshown(), shown[-4:]
    assert not ws.last_crash and len(obligations.open_ones(ws.store, "shop_quote", holder=seller["id"])) == 1

    stub.plan = [dict(kind="look")]
    ws.play("I look around.")
    assert not ws.last_crash and ws.stood, ws.last_failure
    assert ws.store.load_question(ws.acting) is None

    # the pane shows one price, the shop's own, and the half price of the quote buys nothing
    prices = [w["price"] for s in ws.shop_data()["sellers"] if s["id"] == seller["id"] for w in s["wares"] if w["key"] == ware["key"]]
    assert prices == [ware["price"]], (prices, ware["price"])
    coins = lambda: ws.store.load_player().character.coins
    before = coins()
    ws.play(f"#shopbuy ware {seller['id']} {ware['key']} {ware['price'] // 2}")
    assert coins() == before
    ws.play(f"#shopbuy ware {seller['id']} {ware['key']} {ware['price']}")
    assert not ws.last_crash and coins() == before - ware["price"], (before, coins(), ware["price"])
    with ws.store.exempt(), ws.store.transaction():
        npc = ws.store.load_npc(seller["id"])
        ws.store.save_npc(npc)
        assert "declined_work" not in ws.store._db.execute("SELECT json FROM npcs WHERE id = ?", (seller["id"],)).fetchone()[0]
        pulse.remove_npc(ws.store, ws.world, npc, "moved away", ws.minutes, dead=False, live=())
    assert not obligations.open_ones(ws.store, holder=seller["id"])
print("PASS a market trial's save opens and plays: its question is let go, its quote binds nobody, and the shop sells at its own price")
