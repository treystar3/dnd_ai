"""A shop click spends once at the price on that buyer's pane, or refreshes the offer."""
import shutil
import sys
sys.path.insert(0, ".")
import simlib
from engine import inventory, money
from storage import saves
from ui import console

simlib.install(simlib.Stub("warrior", 3))
failed = []


def check(label, passed):
    print(("PASS " if passed else "FAIL ") + label)
    if not passed:
        failed.append(label)


def select(data, kind, seller_id=None, key=None):
    for seller in data["sellers"]:
        for row in seller["wares"]:
            if row["kind"] == kind and seller_id in (None, seller["id"]) and key in (None, row["key"]):
                return seller["id"], row
    return None


def command(seller_id, row):
    return row.get("buy_command", f"#shopbuy {row['kind']} {seller_id} {row['key']} {row['price']}")


def market(name, enabled, *, fresh=True):
    game = simlib.campaign(name, seed=7, minutes=0, location="parth", fresh=fresh)
    ws = game.scene
    ws.enter("parth")
    character = ws.player_of(ws.acting).character
    character.coins = money.to_smallest(gold=500)
    for person in ws.present:
        simlib.view(person, ws.acting).met = True
        ws.store.save_npc(person)
    ws.store.save_player(ws.player_of(ws.acting))
    pages = []

    def panel(name, data):
        if name == "shop":
            pages.append(data)
        return True

    console.put("panel", panel)
    inventory.RULES["bind_shop_clicks"] = enabled
    ws.play("#shop")
    return game, character, pages


def exercise(kind, enabled):
    game, character, pages = market(f"market_click_{kind}_{int(enabled)}_c131_test", enabled)
    ws = game.scene
    seller, ware = select(pages[-1], kind)
    click = command(seller, ware)
    before = character.coins
    pack_before = [item.model_dump_json() for item in character.inventory]
    ws.haggle_factor = 2
    ws.play(click)
    label = f"{kind} {'candidate' if enabled else 'stock'}"
    check(label + " displayed representation", ("buy_command" in ware) == enabled)
    check(label + " rejects changed price without spending", character.coins == before)     # (f874) with the trial off too
    check(label + " delivers no item on stale click", pack_before == [i.model_dump_json() for i in character.inventory])
    if not enabled:
        game.close()
        return
    refreshed = select(pages[-1], kind, seller, ware["key"])
    check(label + " offers the same good at today's price", refreshed is not None and refreshed[1]["price"] > ware["price"])
    if refreshed:
        fresh = command(*refreshed)
        ws.play(fresh)
        check(label + " fresh click pays the displayed amount", before - character.coins == refreshed[1]["price"])
        paid = character.coins
        ws.play(fresh)
        check(label + " repeated click cannot debit again", character.coins == paid)
        if kind == "stock":
            check(label + " exactly one piece of gear delivered", len(character.inventory) == len(pack_before) + 1
                  and select(pages[-1], kind, seller, ware["key"]) is None)
    paid = character.coins
    ws.play(f"#shopbuy {kind} {seller} {ware['key']} {refreshed[1]['price'] if refreshed else ware['price']}")     # (f874) today's price: only c131 refuses it
    check(label + " legacy selection with trial on cannot debit", character.coins == paid)
    game.close()


check("the trial ships off", inventory.RULES.get("bind_shop_clicks") is False)
for mode in (False, True):
    for goods in ("ware", "stock"):
        exercise(goods, mode)

first, _, pages = market("market_click_first_c131_test", True)
old = command(*select(pages[-1], "ware"))
first.close()
second, buyer, pages = market("market_click_second_c131_test", True)
before = buyer.coins
second.scene.play(old)
check("the same row in a different campaign cannot redeem an old click", buyer.coins == before)
round_trip = command(*select(pages[-1], "ware"))
second.scene.enter("south_fields")
second.scene.enter("parth")
second.scene.play(round_trip)
check("leaving and returning ends the offer", buyer.coins == before)
second.close()


def bought_gear(name):
    game, character, pages = market(name, True)
    game.scene.play(command(*select(pages[-1], "stock")))
    result = ([item.uid for item in character.inventory], game.store.load_operations()["ops"][-1]["id"])
    game.close()
    return result


check("campaign-specific buttons preserve the seeded purchase and operation IDs",
      bought_gear("market_click_seed_a_c131_test") == bought_gear("market_click_seed_b_c131_test"))

template, _, _ = market("market_click_template_c131_test", True)
source = template.store.root / "campaign.db"
template.close()
for slot in ("market_click_clone_a_c131_test", "market_click_clone_b_c131_test"):
    shutil.copy2(source, saves.scratch(slot) / "campaign.db")
a, _, pages = market("market_click_clone_a_c131_test", True, fresh=False)
copied_click = command(*select(pages[-1], "stock"))
a.close()
b, buyer, pages = market("market_click_clone_b_c131_test", True, fresh=False)
before = buyer.coins
b.scene.play(copied_click)
check("a sibling copy of the same save cannot spend the first slot's offer", buyer.coins == before)
b.close()

game, buyer, pages = market("market_click_viewers_c131_test", True)
ws = game.scene
first_viewer = ws.player_of(ws.acting)
seller, row = select(pages[-1], "ware")
own_click = command(seller, row)
other = simlib.stood_beside(ws, "second")
other.character.coins = money.to_smallest(gold=20)
game.store.save_player(other, other.character.id)
for npc in ws.present:
    simlib.view(npc, "second").met = True
ws.player = other
ws.show_shop()
second_seller, second_row = select(pages[-1], "ware")
second_click = command(second_seller, second_row)
check("a second viewer receives different buttons", second_click != own_click)
ws.player = first_viewer
before = buyer.coins
other_before = other.character.coins
wrong_viewer = ws.buy_selection("second", second_click.split(), {npc.id: npc for npc in ws.present})
check("a mismatched acting buyer cannot spend either purse", not wrong_viewer
      and buyer.coins == before and other.character.coins == other_before)
ws.play(own_click)
check("another character opening the shop leaves the first character's offer usable", before - buyer.coins == row["price"])
ws.player = other
ws.play(second_click)
check("the rightful viewer can still redeem their own offer exactly once",
      other_before - other.character.coins == second_row["price"] and before - buyer.coins == row["price"])
game.close()
sys.exit(bool(failed))
