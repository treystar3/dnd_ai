"""A market transaction can retain its own telling while rejecting unrelated writes before and after it."""
import sys
from contextlib import ExitStack, closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, inventory, purchase_writes, regard, telling, typed_trade


def exercise(case, purchase=False, fault=""):
    with closing(simlib.campaign("market_telling_" + case, seed=8, minutes=120, location="tilted_plough")) as game:
        ws, store = game.scene, game.store
        ws.enter("tilted_plough")
        who = ws.acting
        seller = next(n for n in ws.present if n.role == "innkeeper")
        regard.meet(seller, who, ws.minutes)
        store.save_npc(seller)
        buyer = ws.player_of(who)
        buyer.character.coins = 550
        store.save_player(buyer, who)
        ware = next(w for w in ws.wares_of(seller) if w.id == "wine")
        price = ws.quote_ware(seller, ware).price
        with ws.operation("test:setup", "Earlier telling."):
            ws.__dict__["_after_starts"] = ["Earlier opening."]
            telling.noted(ws)
        baseline = store.load_telling()
        with ExitStack() as scope:
            save = store.save_telling
            if fault in {"bad_telling", "extra_write"}:
                def corrupt(record):
                    save(dict(record, _after_starts=["Wrong opening."]) if fault == "bad_telling" else record)
                    if fault == "extra_write":
                        store._put("unrelated_on_save", "true")
                scope.enter_context(patch.object(store, "save_telling", side_effect=corrupt))
            if fault == "receipt":
                record_op = store.commit_operation
                def corrupt_receipt(op):
                    result = record_op(op)
                    save({"_after_starts": ["Later overwrite."]})
                    return result
                scope.enter_context(patch.object(store, "commit_operation", side_effect=corrupt_receipt))
            if fault == "bad_clear":
                scope.enter_context(patch.object(store, "clear_telling", side_effect=lambda: store._put(telling.ROW, '["corrupt"]')))
            with actor.bind(ws.actor), ws.operation("action:buy", "At the wine counter.") as op:
                quote = typed_trade.Quote(who, buyer.location, seller.id, "ware", ware.id, 1, price)
                purchase_writes.expect(ws, quote, transfer=purchase)
                if fault == "early":
                    save({"_after_starts": ["Early overwrite."]})
                ws.__dict__["_after_starts"] = ["The next opening."]
                if fault == "bad_clear":
                    for key in telling.names():
                        ws.__dict__.pop(key, None)
                telling.noted(ws)
                if purchase:
                    ws.buy_ware(seller, ware, count=1, quiet=True)
        ws = game.reopen(opening=False)
        store = ws.store
        assert op.state == ("rolled_back" if fault else "committed"), (case, op.state, op.failure)
        state = store.load_player(who).character
        assert state.coins == 550 - (price if purchase and not fault else 0), case
        assert sum(i.quantity for i in state.inventory if i.good == "wine") == int(purchase and not fault), case
        current = store.load_telling()
        assert current == baseline if fault else current["_after_starts"] == ["The next opening."], (case, current)
        assert store._kv("unrelated_on_save") is None


simlib.install(simlib.Stub("warrior", 8))
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
for purchase in (False, True):
    for fault in ("", "early", "bad_telling", "extra_write", "receipt", "bad_clear"):
        exercise(("sale" if purchase else "quote") + "_" + fault, purchase, fault)
print("PASS price and sale survive their telling, with early, extra, altered and post-receipt writes rejected")
