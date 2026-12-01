"""A funded purchase commits exactly the goods and price that its shop rule enrolled."""
import sys
from contextlib import ExitStack
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, domain_events, inventory, operation, purchase_writes, purse, regard, typed_trade
from scenes.inventory_actions import Stowed
from ui import console


def authorize(ws, seller, key, count, price, kind="ware"):
    purchase_writes.expect(ws, typed_trade.Quote(ws.acting, ws.player_of(ws.acting).location, seller.id, kind,
                                                key, count, price // count), transfer=True)


def exercise(fault):
    game = simlib.campaign("purchase_writes_c182_" + fault, seed=8, minutes=120, location="tilted_plough")
    ws, store = game.scene, game.store
    ws.enter("tilted_plough")
    who = ws.acting
    seller = next(npc for npc in ws.present if npc.role == "innkeeper")
    regard.meet(seller, who, ws.minutes)
    store.save_npc(seller)
    buyer = ws.player_of(who)
    buyer.character.coins = 550
    with ws.operation("test:earlier", "I put away my salt.") as earlier:
        ws.to_pack(inventory.make_good("salt"))
    before = store.load_player(who).character
    events = list(game.session.bus.recent)
    ware = next(w for w in ws.wares_of(seller) if w.item == "wine")
    total = ws.quote_ware(seller, ware).price * 2
    shown = []
    console.put("note", shown.append)
    console.put("ledger", shown.append)

    def interfere(event):
        if fault == "substitute":
            # A real synchronous subscriber swaps an unrelated lot without changing the row key or bag length.
            buyer.character.inventory[0] = inventory.make_good("wine")
            store.save_player(buyer, who)
        elif fault == "queued_grant":
            ws.defer("grant", {"actor": who, "item": "salt", "count": 9})
        elif fault == "queued_npc":
            changed = store.load_npc(seller.id)
            changed.looks_away_until += 1000
            store.save_npc_later(changed)
        elif fault == "wrong_actor":
            store.execute("UPDATE players SET json=json_set(json, '$.character.coins', 0) WHERE character_id=?",
                          ("neighbour",))
        elif fault == "wrong_lot_receipt":
            gained, = (row for row in operation.current().rows if row["kind"] == "gained")
            gained["item"] = before.inventory[0].uid
        console.note("subscriber saw trade")

    other = buyer.model_copy(deep=True)
    other.character.id = "neighbour"
    store.save_player(other, "neighbour")
    off = game.session.bus.subscribe(domain_events.Traded, interfere)
    with ExitStack() as injected:
        if fault == "no_delivery":
            injected.enter_context(patch.object(ws, "to_pack", side_effect=lambda item: Stowed(item, None)))
        elif fault == "packer_omits_delivery":
            injected.enter_context(patch.object(inventory, "add", return_value=None))
        elif fault == "no_event":
            injected.enter_context(patch.object(ws, "notice"))
        elif fault == "no_journal":
            injected.enter_context(patch.object(store, "journal"))
        elif fault == "no_memory":
            injected.enter_context(patch.object(game.session.reactions, "remember"))
        elif fault == "false_delivery_report":
            deliver = ws.to_pack

            def misreport(item):
                deliver(item)
                return Stowed(None, item)

            injected.enter_context(patch.object(ws, "to_pack", side_effect=misreport))
        elif fault == "receipt_grant":
            commit_record = store.commit_operation

            def grant_after_receipt(op):
                result = commit_record(op)
                store.execute("UPDATE players SET json=json_set(json, '$.character.coins', 4) WHERE character_id=?", ("neighbour",))
                return result

            injected.enter_context(patch.object(store, "commit_operation", side_effect=grant_after_receipt))
        elif fault == "no_debit":
            injected.enter_context(patch.object(purse, "move", side_effect=lambda c, amount, *a, **kw: amount))
        with actor.bind(ws.actor), ws.operation("action:buy", "I buy two jars of wine.") as op:
            authorize(ws, seller, ware.id, 2, total)
            if fault == "before_enrollment":
                buyer.character.inventory.clear()
            elif fault == "unrelated_clock":
                store.meta.minutes += 60
            ws.buy_ware(seller, ware, count=2, quiet=True)
    off()
    assert op.state == ("committed" if fault == "sound" else "rolled_back"), (fault, op.state, op.failure)
    if fault != "sound":
        assert ws.player_of(who).character.model_dump() == before.model_dump(), fault
        assert "subscriber saw trade" not in shown and not any("Paid " in line for line in shown), fault
        assert store.load_deferred() == [] and store._later == [] and list(game.session.bus.recent) == events, fault
    else:
        assert "subscriber saw trade" in shown
    ws = game.reopen(opening=False)
    store = ws.store
    assert store.find_operation(earlier.id)
    after = store.load_player(who).character
    assert store.load_player("neighbour").character.coins == 550
    if fault == "sound":
        assert after.coins == before.coins - total
        assert [(i.good, i.quantity) for i in after.inventory] == [("salt", 1), ("wine", 2)]
        assert store.find_operation(op.id)["purchase"]["observed"]["debit"] == total
        gained, = (row for row in store.find_operation(op.id)["rows"] if row["kind"] == "gained")
        assert gained["item"] == after.inventory[-1].uid, (gained, after.inventory[-1].uid)
    else:
        assert store.find_operation(op.id) is None and after.model_dump() == before.model_dump()
        assert store.load_deferred() == []
    game.close()


simlib.install(simlib.Stub("warrior", 8))
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
for fault in ("substitute", "queued_grant", "no_delivery", "packer_omits_delivery", "no_debit", "wrong_actor", "wrong_lot_receipt", "queued_npc",
              "before_enrollment", "unrelated_clock", "false_delivery_report", "no_event", "no_journal", "no_memory", "receipt_grant", "sound"):
    exercise(fault)
    print("PASS", fault, file=sys.__stdout__)
def finite_delivery(fault):
    from engine import crafting
    game = simlib.campaign("purchase_writes_c182_finite_" + fault, seed=7, minutes=0, location="parth")
    ws, store = game.scene, game.store
    ws.enter("parth")
    who = ws.acting
    buyer = ws.player_of(who)
    buyer.character.coins = 100000
    seller, gear, price = next((n, i, p) for n, i, p in ws.stock_here() if not i.uid.startswith("relic_"))
    buyer.character.inventory = [inventory.make_good("salt", inventory.GOODS["salt"].stack) for _ in range(ws.pack_slots())]
    store.save_player(buyer, who)
    shelf = [i.uid for i in crafting.stock_items(store.load_npc(seller.id))]
    with actor.bind(ws.actor), ws.operation("action:buy", "I buy this piece.") as op:
        authorize(ws, seller, gear.uid, 1, price, "stock")
        assert ws.buy_stock_item(seller, gear, price, quiet=True)
        if fault == "displace_shelf":
            rest = next(i for i in crafting.stock_items(seller) if i.uid != gear.uid)
            store.take_merchant_stock(seller, rest.uid)
    assert op.state == ("rolled_back" if fault == "displace_shelf" else "committed"), (op.state, op.failure)
    ws = game.reopen(opening=False)
    store = ws.store
    sold = fault != "displace_shelf"
    assert [i.uid for i in crafting.stock_items(store.load_npc(seller.id))] == [uid for uid in shelf if not sold or uid != gear.uid]
    assert store.load_player(who).character.coins == 100000 - (price if sold else 0)
    assert [(i.uid, i.name) for i in inventory.ground_items(store.load_place("parth"), ws.minutes)] == ([(gear.uid, gear.name)] if sold else [])
    if sold:
        assert op.purchase["observed"]["ground"] == 1 and op.purchase["observed"]["inventory"] == 0
    game.close()


def held_lots():
    from engine import situation_parts
    game = simlib.campaign("purchase_writes_c182_held", seed=8, minutes=120, location="tilted_plough")
    ws, store = game.scene, game.store
    ws.enter("tilted_plough")
    seller = next(n for n in ws.present if n.role == "innkeeper")
    buyer = ws.player_of(ws.acting)
    buyer.character.coins = 550
    buyer.character.inventory = [inventory.make_good("wine", inventory.GOODS["wine"].stack - 1)]
    buyer.character.inventory += [inventory.make_good("salt", inventory.GOODS["salt"].stack) for _ in range(ws.pack_slots() - 1)]
    store.save_player(buyer, ws.acting)
    lot = situation_parts.give_stock(store, seller, "wine", 2, "on_the_road", ws.minutes)
    ware = next(w for w in ws.wares_of(seller) if w.id == "stock:wine")
    price = ws.quote_ware(seller, ware).price * 2
    with actor.bind(ws.actor), ws.operation("action:buy", "I buy both jars.") as op:
        authorize(ws, seller, ware.id, 2, price)
        ws.buy_ware(seller, ware, count=2, quiet=True)
    assert op.state == "committed", op.failure
    ws = game.reopen(opening=False)
    held = ws.store.load_entity(lot.ref)
    assert held.state == "sold_out" and held.data["count"] == 0
    assert ws.store.load_player(ws.acting).character.coins == 550 - price
    assert op.purchase["observed"]["inventory"] == op.purchase["observed"]["ground"] == 1
    game.close()


for fault in ("displace_shelf", "sound"):
    finite_delivery(fault)
    print("PASS finite gear shelf and full pack", fault, file=sys.__stdout__)
held_lots()
print("PASS held commodity stock, delivery split between existing stack and ground", file=sys.__stdout__)


def aged_history():
    from engine import memory
    from storage.campaign import JOURNAL_CHECK, JOURNAL_KEEP
    game = simlib.campaign("purchase_writes_c182_aged", seed=8, minutes=120, location="tilted_plough")
    ws, store = game.scene, game.store
    ws.enter("tilted_plough")
    seller = next(n for n in ws.present if n.role == "innkeeper")
    buyer = ws.player_of(ws.acting)
    buyer.character.coins = 550
    store.save_player(buyer, ws.acting)
    ware = next(w for w in ws.wares_of(seller) if w.item == "wine")
    price = ws.quote_ware(seller, ware).price
    rows = JOURNAL_KEEP + JOURNAL_CHECK - 1
    previous = "other-customer"
    with store.transaction():
        store.execute("WITH RECURSIVE seed(seq) AS (SELECT 1 UNION ALL SELECT seq+1 FROM seed WHERE seq<?) "
                      "INSERT INTO event_log(seq,minute,kind) SELECT seq,0,'test' FROM seed", (rows,))
        cap = memory.cap(seller.id, "experienced")
        for i in range(cap - 1):
            memory.keep(seller, f"Prior memory {i}", day=1, turn=1, minute=i, about=f"earlier:{i}", subject=previous)
        trade = domain_events.Traded(item=ware.name, coins=price, bought=True)
        memory.keep(seller, trade.victim_line(), day=1, turn=1, minute=ws.minutes,
                    about=f"deed:trade:{ware.name}", subject=previous)
        store.save_npc(seller)
    for _ in range(2):
        with actor.bind(ws.actor), ws.operation("action:buy", "I buy a jar of wine.") as op:
            authorize(ws, seller, ware.id, 1, price)
            ws.buy_ware(seller, ware, quiet=True)
        assert op.state == "committed", op.failure
        gained, = (row for row in store.find_operation(op.id)["rows"] if row["kind"] == "gained")
        assert gained["item"] in {i.uid for i in store.load_player(ws.acting).character.inventory if i.good == "wine"}
    ws = game.reopen(opening=False)
    old = simlib.remembered(ws.store, seller.id, subject=previous)
    new = simlib.remembered(ws.store, seller.id, subject=ws.acting)
    assert len(old) + len(new) == cap
    assert not any(r["text"] == "Prior memory 0" for r in old)
    assert len(new) == 1
    assert dict(ws.store._db.execute("SELECT subject,times FROM npc_memory WHERE npc_id=? AND about=?",
                                     (seller.id, f"deed:trade:{ware.name}"))) == {previous: 1, ws.acting: 2}
    assert ws.store._db.execute("SELECT count(*), min(seq), max(seq) FROM event_log").fetchone() == (
        JOURNAL_KEEP + 1, JOURNAL_CHECK + 1, rows + 2)
    game.close()


aged_history()
print("PASS aged journal and merchant trim only due entries, repeated purchases remember the actual buyer", file=sys.__stdout__)
