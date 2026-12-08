"""A buyer's open shop distinguishes today's shelf from an offer made to that buyer."""
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, money, regard, typed_trade
from scenes import typed_market
from scenes.world import Interrupt
from tools import rerun
from ui import console
from ui.gui.handoff import AcceptedInput


def own(outcome):
    """The input's own last operation: (f875) a world operation, the carry of its coin, may follow it."""
    return [op for op in outcome["operations"] if not op["world"]][-1]


def prepare(slot):
    game = simlib.campaign(slot, seed=8, minutes=600, location="tilted_plough")
    scene = game.scene
    scene.enter("tilted_plough")
    buyer = scene.player_of(scene.acting)
    buyer.character.coins = 550
    for npc in scene.present:
        regard.meet(npc, scene.acting, scene.minutes)
        game.store.save_npc(npc)
    game.store.save_player(buyer, scene.acting)
    return game


def pages_for_shop(*, window=True):
    pages = []

    def panel(name, data):
        if name == "shop":
            pages.append(data)
        return window and name == "shop"

    console.put("panel", panel)
    return pages


def test_pane():
    game = prepare("purchase_pane_c182")
    try:
        scene = game.scene
        rows, goods = typed_market.catalog(scene, scene.acting)
        row = next(r for r in rows if r.kind == "ware" and r.unit_price > 0
                   and goods[r.seller, r.kind, r.key][1].kind == "item")
        key = row.seller, row.kind, row.key
        lot = goods[key][1]
        pages = pages_for_shop()
        scene.play("#shop")

        def shelf():
            return next(w for s in pages[-1]["sellers"] if s["id"] == row.seller for w in s["wares"]
                        if w["key"] == row.key and not w.get("quote_ref"))

        first = shelf()
        command = first.get("buy_command", f"#shopbuy ware {row.seller} {row.key}")
        scene.haggle_factor = 2
        receipts = game.store.input_outcomes
        assert receipts.reserve(scene.acting, "stale-shelf", command) == "accepted"
        scene.play(AcceptedInput(command, "stale-shelf", command))
        assert game.store.load_player(scene.acting).character.coins == 550, "a stale shelf button charged the new price"
        refused = own(receipts.get(scene.acting, "stale-shelf"))
        assert not refused["stood"] and refused["result"] == scene.STALE_OFFER, refused
        assert refused["purchase_authority"]["selection"]["price"] == first["price"]
        assert shelf()["price"] == 2 * row.unit_price

        terms = typed_trade.Quote(scene.acting, row.place, row.seller, row.kind, row.key, 2, row.unit_price)
        with scene.operation("test:offer", "the seller makes a specific offer"):
            offer = typed_market.offer(scene, terms, lot.name, binding=True)
        scene = game.reopen()
        scene.haggle_factor = 3
        scene.play("#shop")
        quoted = next(w for s in pages[-1]["sellers"] if s["id"] == row.seller for w in s["wares"]
                      if w.get("quote_ref") == offer.ref)
        assert quoted["name"] == scene.ware_several(lot, 2) and quoted["price"] == terms.total
        assert quoted["price_short"] == money.short(terms.total) and quoted["afford"]
        assert shelf()["price"] == 3 * row.unit_price
        # (c182) A changed offer with the same identifier cannot enlarge the lot a button authorized.
        with scene.operation("test:changed_offer", "the seller revises the lot"):
            revised = game.store.load_entity(offer.ref)
            revised.data["terms"]["listing"].update(count=1, unit_price=terms.total)
            game.store.save_entity(revised)
        scene.play(quoted["buy_command"])
        assert game.store.load_player(scene.acting).character.coins == 550, "a changed bundle redeemed an old selection"
        with scene.operation("test:renew_offer", "the seller offers the original bundle again"):
            renewed = typed_market.offer(scene, terms, lot.name, binding=True)
        scene.play("#shop")
        quoted = next(w for s in pages[-1]["sellers"] for w in s["wares"] if w.get("quote_ref") == renewed.ref)
        selected = quoted["buy_command"]
        receipts = game.store.input_outcomes
        request = "accept-displayed-bundle"
        assert receipts.reserve(scene.acting, request, selected) == "accepted"
        scene.play(AcceptedInput(selected, request, selected))
        paid = receipts.get(scene.acting, request)
        assert paid["state"] == "complete" and own(paid)["stood"], paid
        assert own(paid)["purchase"], "the buyer's receipt lost the verified changes"
        authority = own(paid)["purchase_authority"]
        assert authority["selection"]["quote_ref"] == renewed.ref and authority["selection"]["price"] == terms.total
        assert game.store.find_operation(own(paid)["id"])["purchase_authority"] == authority
        saved_page = game.store.load_story()[1]
        assert saved_page["type"] == "ledger" and money.fmt(terms.total) in saved_page["text"], saved_page
        shown = simlib.quiet_console()
        scene = game.reopen()
        assert ("ledger", saved_page["text"]) in shown, shown
        receipts = game.store.input_outcomes
        assert receipts.reserve(scene.acting, request, selected) == "duplicate"
        scene.play(AcceptedInput(selected, request, selected))
        buyer = game.store.load_player(scene.acting).character
        assert buyer.coins == 550 - terms.total and sum(i.quantity for i in buyer.inventory if i.good == lot.item) == 2
        assert receipts.get(scene.acting, request) == paid
        print("PASS displayed shelf and saved offer retain their own quantities and totals across retry and reopen")
    finally:
        game.close()


def test_pane_dispatch():
    game = prepare("purchase_pane_dispatch_c182")
    try:
        scene = game.scene
        pages = pages_for_shop()
        scene.play("#shop")
        row = next(w for s in pages[-1]["sellers"] for w in s["wares"] if w["key"] == "wine")
        checkout = scene.buy_ware

        def wrong_bundle(seller, ware, *, quiet, displayed_price):
            return checkout(seller, ware, quiet=quiet, count=2)

        with patch.object(scene, "buy_ware", side_effect=wrong_bundle):
            scene.play(row["buy_command"])
        buyer = game.store.load_player(scene.acting).character
        assert buyer.coins == 550 and not any(i.good == "wine" for i in buyer.inventory), "a redirected pane checkout committed"
        scene.play("#shop")
        row = next(w for s in pages[-1]["sellers"] for w in s["wares"] if w["key"] == "wine")

        def debit_without_checkout(buyer_id, parts, present):
            customer = scene.player_of(buyer_id)
            customer.character.coins -= row["price"]
            game.store.save_player(customer, buyer_id)
            return True

        with patch.object(scene, "buy_selection", side_effect=debit_without_checkout):
            scene.play(row["buy_command"])
        buyer = game.store.load_player(scene.acting).character
        assert buyer.coins == 550, "replacing the selection handler bypassed the authorized lot"
        print("PASS a downstream checkout cannot enlarge a buyer's displayed selection")
    finally:
        game.close()


def test_interrupted_checkout():
    game = prepare("purchase_pane_interrupted_c182")
    try:
        scene = game.scene
        pages = pages_for_shop()
        scene.play("#shop")
        row = next(w for s in pages[-1]["sellers"] for w in s["wares"] if w["key"] == "wine")
        command = row["buy_command"]
        request = AcceptedInput(command, "interrupted-purchase", command)
        receipts = game.store.input_outcomes
        assert receipts.reserve(scene.acting, request.request_id, command) == "accepted"
        scene.crash_after_commit = "command:shopbuy"
        try:
            scene.play(request)
        except Interrupt:
            pass
        else:
            raise AssertionError("expected interruption before the purchase reached the page")
        saved = game.store.load_story()[1]
        shown = simlib.quiet_console()
        scene = game.reopen()
        assert shown.count(("ledger", saved["text"])) == 1
        assert game.store.input_outcomes.reserve(scene.acting, request.request_id, command) == "duplicate"
        scene.play(request)
        buyer = game.store.load_player().character
        assert buyer.coins == 550 - row["price"] and sum(i.quantity for i in buyer.inventory if i.good == "wine") == 1
        print("PASS an interruption before display recovers the paid receipt once without settling twice")
    finally:
        game.close()


def test_renamed_buyer():
    game = prepare("purchase_pane_renamed_c182")
    try:
        store = game.store
        primary = store.load_player()
        primary.character.id = "ada"
        store.save_player(primary)
        guest = primary.model_copy(deep=True)
        guest.character.id = "ben"
        store.save_player(guest, "ben")
        for person in game.scene.present:
            for who in ("ada", "ben"):
                regard.meet(person, who, game.scene.minutes)
            store.save_npc(person)
        host = game.reopen()
        store = game.store
        for who in ("ada", "ben"):
            with store.character_rows(who):
                scene = host if who == host.acting else game.session.scene(game.catalog, store.load_player(), out=console.channel())
                scene.enter("tilted_plough")
                pages = pages_for_shop()
                scene.play("#shop")
                row = next(w for s in pages[-1]["sellers"] for w in s["wares"] if w["key"] == "wine")
                cmd = row["buy_command"]
                request = "purchase-1"
                assert store.input_outcomes.reserve(who, request, cmd) == "accepted"
                scene.play(AcceptedInput(cmd, request, cmd))
                result = store.input_outcomes.get(who, request)
                assert result["state"] == "complete" and own(result)["purchase"]["terms"]["buyer"] == who, result
                assert store.load_player().character.coins == 550 - row["price"]
            if who == "ada":
                assert store.load_player("ben").character.coins == 550 and store.player_text("ada") is None
        game.reopen()
        assert game.store.load_player().character.coins == game.store.load_player("ben").character.coins == 550 - row["price"]
        print("PASS a renamed primary and a guest can both buy against their own slot and private receipt")
    finally:
        game.close()


def test_replay():
    slot = "purchase_pane_replay_c182"
    game = prepare(slot)
    game.close()
    game = simlib.campaign(slot, fresh=False)
    pages = pages_for_shop(window=False)

    def choices():
        yield "#shop"
        yield next(w["buy_command"] for s in pages[-1]["sellers"] for w in s["wares"] if w["key"] == "wine")
        yield "quit"

    inputs = choices()
    console.put("ask", lambda *a, main=False, **k: next(inputs) if main else "yes")
    with tempfile.TemporaryDirectory(prefix="purchase_pane_c182_") as folder:
        try:
            game.session.record(folder=Path(folder))
            game.scene.run()
        finally:
            game.close()
        inventory.RULES["verify_purchase_authority"] = False
        result = rerun.replay(Path(folder))
        assert result["matched"] == result["of"] == 3 and result["parted"] is None, result
        assert inventory.RULES["verify_purchase_authority"] is False
        print("PASS recorded trial purchase replays with its original rules and restores the caller's setting")


if __name__ == "__main__":
    simlib.install(simlib.Stub("warrior", 3))
    simlib.quiet_console()
    inventory.RULES.update(verify_purchase_authority=True, bind_shop_clicks=False, bind_typed_trades=False)
    test_pane()
    test_pane_dispatch()
    test_interrupted_checkout()
    test_renamed_buyer()
    test_replay()
