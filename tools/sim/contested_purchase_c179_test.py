"""All admitted customers can see one finite lot. One request can acquire it."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import clock, crafting, inventory, regard
from ui import console
from ui.gui.handoff import AcceptedInput


def open_shops(game, guests):
    host = game.scene
    host.enter("parth")
    primary = host.player_of(host.acting)
    primary.character.coins = 100000
    game.store.save_player(primary)
    customers = [primary]
    for name in guests:
        customer = primary.model_copy(deep=True)
        customer.character.id = name
        game.store.save_player(customer, name)
        customers.append(customer)
    for person in host.present:
        for customer in customers:
            regard.meet(person, customer.character.id, host.minutes)
        game.store.save_npc(person)

    scenes, pages, notes = {}, {}, {}
    for customer in customers:
        who = customer.character.id
        notes[who] = []

        def panel(name, data, owner=who):
            if name == "shop":
                pages[owner] = data
                return True
            return False

        if who == host.acting:
            scene = host
            console.put("note", notes[who].append)
            console.put("panel", panel)
        else:
            channel = console.Stdout()
            channel.set("note", notes[who].append)
            channel.set("panel", panel)
            with game.store.character_rows(who):
                scene = game.session.scene(game.catalog, customer, out=channel)
                scene.enter("parth")
        scenes[who] = scene
        scene.play("#shop")
    return scenes, pages, notes


def own(outcome):
    """The input's own last operation: (f875) a world operation, the carry of its coin, may follow it."""
    return [op for op in outcome["operations"] if not op["world"]][-1]


def select(page, wanted=None):
    return next((npc["id"], item) for npc in page["sellers"] for item in npc["wares"]
                if item["kind"] == "stock" and (wanted is None or item["key"] == wanted))


def contest(bound, guests, guest_wins):
    game = simlib.campaign("contested_purchase_c179_" + str(bound), seed=7, minutes=0, location="parth")
    inventory.RULES["bind_shop_clicks"] = bound
    scenes, pages, notes = open_shops(game, guests)
    store, host = game.store, game.scene
    seller, item = select(pages[host.acting])
    key, price = item["key"], item["price"]
    stale_merchant = store.load_npc(seller)
    commands, receipts = {}, store.input_outcomes
    for who, page in pages.items():
        other_seller, row = select(page, key)
        assert (other_seller, row["price"]) == (seller, price)
        commands[who] = row.get("buy_command", f"#shopbuy stock {seller} {key} {row['price']}")
        assert receipts.reserve(who, "purchase-1", commands[who]) == "accepted"
    assert len(commands) == len(guests) + 1

    def attempt(who, request):
        cmd = commands[who]
        audiences = {other: len(lines) for other, lines in notes.items() if other != who}
        scenes[who].play(AcceptedInput(cmd, request, cmd))
        assert all(len(notes[other]) == count for other, count in audiences.items())
        return receipts.get(who, request)

    winner = guests[-1] if guest_wins else host.acting
    outcomes = {winner: attempt(winner, "purchase-1")}
    paid = own(outcomes[winner])
    assert outcomes[winner]["state"] == "complete" and paid["stood"]
    assert paid["result_facts"]["bought"] == key and paid["result_facts"]["paid"] == price
    if inventory.RULES.get("verify_purchase_authority"):
        assert paid["purchase"]["terms"]["buyer"] == winner and paid["purchase"]["observed"]["debit"] == price
    assert paid["result"] in notes[winner]
    with host.operation("test:merchant", "an independent change to the merchant"):
        stale_merchant.looks_away_until += 3
        store.save_npc(stale_merchant)
    assert store.load_npc(seller).looks_away_until == stale_merchant.looks_away_until
    assert key not in {i.uid for i in crafting.stock_items(store.load_npc(seller))}

    assert receipts.reserve(winner, "purchase-2", commands[winner]) == "accepted"
    assert not own(attempt(winner, "purchase-2"))["stood"]
    for who in scenes:
        if who != winner:
            outcomes[who] = attempt(who, "purchase-1")
            rejected = own(outcomes[who])
            assert not rejected["stood"] and not rejected["result_facts"]
            assert rejected["result"] == scenes[who].STALE_OFFER and rejected["result"] in notes[who]
        assert outcomes[who]["character_id"] == who and outcomes[who]["request_id"] == "purchase-1"
        before_retry = len(notes[who])
        assert receipts.reserve(who, "purchase-1", commands[who]) == "duplicate"
        assert attempt(who, "purchase-1") == outcomes[who] and len(notes[who]) == before_retry

    reopened = game.reopen(opening=False)
    after = reopened.store
    for who, command in commands.items():
        customer = after.load_player(who)
        scene = reopened if who == reopened.acting else game.session.scene(game.catalog, customer)
        assert after.input_outcomes.reserve(who, "purchase-1", command) == "duplicate"
        scene.play(AcceptedInput(command, "purchase-1", command))
    for who in scenes:
        character = after.load_player(who).character
        expected = (100000 - price, 1) if who == winner else (100000, 0)
        assert (character.coins, len(character.inventory)) == expected, who
        assert after.input_outcomes.get(who, "purchase-1") == outcomes[who]
    assert key not in {i.uid for i in crafting.stock_items(after.load_npc(seller))}
    live = game.scene
    old_shelf = after.load_npc(seller)
    npc = after.load_npc(seller)
    with live.operation("test:restock", "the next scheduled restock"):
        old_shelf.looks_away_until += 7
        after.save_npc(old_shelf)
        period = game.world.roles[npc.role].stock.get("restock_days", 3)
        after.meta.minutes += period * clock.MINUTES_PER_DAY
        live.ensure_stock(npc)
        assert after.load_npc(seller).looks_away_until == old_shelf.looks_away_until
        after.save_npc(old_shelf)
    fresh = after.load_npc(seller)
    assert fresh.stock_day > stale_merchant.stock_day and fresh.stock and key not in {i.uid for i in crafting.stock_items(fresh)}
    game.close()


simlib.install(simlib.Stub("warrior", 3))
simlib.quiet_console()
contest(False, ["daria"], guest_wins=False)
print("PASS default shop, two customers, host receives the lot", file=sys.__stdout__)
contest(False, ["daria", "fenn", "ysel", "bram"], guest_wins=True)
contest(True, ["daria", "fenn", "ysel", "bram"], guest_wins=True)
print("PASS both shop controls: fifth customer receives the lot, four private refusals, one charge after reopen and retry", file=sys.__stdout__)
with patch.dict(inventory.RULES, verify_purchase_authority=True):
    contest(False, ["daria", "fenn", "ysel", "bram"], guest_wins=True)
print("PASS verified checkout binds the last lot and debit to the fifth customer", file=sys.__stdout__)


def abandoned_restock():
    game = simlib.campaign("contested_purchase_c179_aborted", seed=7, minutes=0, location="parth")
    store, ws = game.store, game.scene
    ws.enter("parth")
    merchant = next(n for n in ws.present if ws.world.roles[n.role].stock)
    with store.exempt():
        store.execute("UPDATE npcs SET json = json_remove(json, '$.stock_day', '$.stock') WHERE id = ?", (merchant.id,))
    merchant = store.load_npc(merchant.id)
    assert merchant.stock_day == -1 and not merchant.stock
    ws.ensure_stock(merchant)
    previous_day, previous_lots = merchant.stock_day, list(merchant.stock)
    rule = ws.world.roles[merchant.role].stock
    due = previous_day + rule.get("restock_days", 3)

    class InterruptedFill(Exception):
        pass

    try:
        with store.in_operation(), store.transaction():
            crafting.lay_out_stock(merchant, rule, ws.place.trade_level, due, store.meta.seed)
            store.save_merchant_restock(merchant)
            assert store.load_npc(merchant.id).stock_day == due
            raise InterruptedFill()
    except InterruptedFill:
        pass
    assert store.load_npc(merchant.id).stock == previous_lots
    merchant.looks_away_until += 1
    with store.in_operation():
        store.save_npc(merchant)
    saved = store.load_npc(merchant.id)
    assert saved.looks_away_until == merchant.looks_away_until
    assert (saved.stock_day, saved.stock) == (previous_day, previous_lots)

    store.arm()
    store.save_merchant_restock(merchant)
    with store.in_operation(), store.transaction():
        store.save_npc(merchant)
        assert store.load_npc(merchant.id).stock == previous_lots and merchant.stock_day == due
        store.flush_later()
    saved = store.load_npc(merchant.id)
    assert saved.stock_day == due and saved.stock == merchant.stock and saved.stock != previous_lots
    game.close()


abandoned_restock()
print("PASS only an explicitly authorized restock can publish a previously abandoned shelf", file=sys.__stdout__)
