"""(f1080) Relic dealers have relics to sell. The shelves were filed under the dealer's shop and every reader asked for its town, so a
dealer said "relics" and the pane, the dealer and the reader all found none; the far lands' own relics and their larger shelves, which name
towns too, were never used. Each dealer's shop is walked into and its shelf read where a player meets it: the pane, what the dealer
says they sell, and a purchase by click and by a typed line, kept over a reload.
A relic is worth what its dealer asks: valued by its parts, 34 of the 52 sold on for more than they cost.
Run: python tools/sim/relic_shelves_1080_test.py"""
import sys
from collections import Counter

sys.path.insert(0, ".")
import simlib
from llm.contracts import ActionIntent
from engine import data_check, inventory as inv, items, money, property as P, regard

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


simlib.install(simlib.Stub("warrior", 8))
simlib.quiet_console()
g = simlib.campaign("relic_shelves_1080", seed=8, minutes=240)
ws, world = g.scene, g.world
room = P.P["relic_shelves"]
shops = {P.town_of(world, p.id): p.id for p in world.places.values() if "relic_dealer" in (p.residents or {})}


def at_dealer(ws, town):
    """The town's dealer, met, in their shop in opening hours, and the pane's rows of relics they sell."""
    ws.store.meta.minutes = 240
    ws.player.location = shops[town]
    ws.enter(shops[town])
    dealer = next(n for n in ws.present if n.role == "relic_dealer")
    regard.meet(dealer, ws.acting, ws.minutes)
    ws.store.save_npc(dealer)
    return dealer, next(s for s in ws.shop_data()["sellers"] if s["id"] == dealer.id)["wares"]


# ---- the data's towns and the world's dealers are the same towns
check("every town a relic or a shelf count names has a dealer", not data_check.relic_problems(), data_check.relic_problems())
check("a shop named for its town, a town with no dealer or a missing price is caught when the game starts",
      len(data_check.relic_problems([{"id": "a", "price": 5, "home": ["amaranth_curios"]}, {"id": "b", "price": 0}], {"parth": 2})) == 3)

# ---- every dealer's shelf, where a player meets it
for town in sorted(shops):
    dealer, rows = at_dealer(ws, town)
    said = ws.wares_said(dealer)
    check(f"{town}: the pane shows as many relics as the dealer keeps", len(rows) == room.get(town, 1), rows)
    check(f"{town}: the dealer is told the same relics at the pane's prices",
          rows and all(any(s.startswith(P.RELICS[r["key"].removeprefix("relic_")]["name"]) and s.endswith(money.words(r["price"])) for s in said) for r in rows), (rows, said))

for seed in range(20):
    shelf = P.stock(world, seed)
    if (Counter(shelf.values()) != Counter({t: room.get(t, 1) for t in shops})
            or any(t in room and t not in P.RELICS[r].get("home", []) or t not in P.RELICS[r].get("home", [t]) for r, t in shelf.items())):
        check(f"seed {seed}: every shelf is full, the far lands' with relics of their own", False, shelf)
        break
else:
    check("over twenty campaigns every shelf is full, the far lands' with relics of their own", True)

# ---- asked what they cost, a dealer answers
dealer, _ = at_dealer(ws, "lethoria")
asked, refused = [], []
on_talk, refuse = ws.on_talk, ws.refuse
ws.on_talk = lambda intent, text, *a, **k: asked.append(intent.target)
ws.refuse = lambda why, *a, **k: refused.append(why)
ws.on_haggle(ActionIntent(kind="haggle", target=dealer.id), "How much do you want for your relics?")
ws.on_talk, ws.refuse = on_talk, refuse
check("a question about the price of relics is put to the dealer, not refused", asked == [dealer.id] and not refused, (asked, refused))

# ---- one bought by a click, one by a typed line; carried off, neither is a way to make money
best = max(r.buy_rate or inv.RULES["sell_rate"] for r in world.roles.values() if r.buys)

def bought(how, town, buy):
    global ws
    dealer, rows = at_dealer(ws, town)
    row, rest = rows[0], [r["key"] for r in rows[1:]]
    ws.player.character.coins = row["price"] + 7
    ws.store.save_player(ws.player)
    buy(dealer, row)
    check(f"{how}: paid the row's price", ws.player.character.coins == 7, (ws.player.character.coins, row["price"]))
    ws = g.reopen(opening=False)
    mine = [i for i in ws.player.character.inventory if f"relic_{i.relic_id}" == row["key"]]
    check(f"{how}: carried, and still carried when the save is opened again", len(mine) == 1, ws.player.character.inventory)
    check(f"{how}: gone from the shelf for good, and only it", [r["key"] for r in at_dealer(ws, town)[1]] == rest)
    check(f"{how}: what is carried sells on for less than it cost", mine and inv.unit_value(mine[0]) * best < row["price"], mine)

name = lambda row: P.RELICS[row["key"].removeprefix("relic_")]["name"]
bought("a click", "brinewatch", lambda dealer, row: ws.shop_click(f"#shopbuy stock {dealer.id} {row['key']} {row['price']}"))
bought("a typed line", "riverhaven", lambda dealer, row: ws.on_buy(ActionIntent(kind="buy", ware=name(row), target=dealer.id), f"I buy {name(row)}"))

gains = {rid: r["price"] for rid, r in P.RELICS.items() if inv.unit_value(P.relic_item(rid)) * best >= r["price"]}
check("no relic sells on for what it cost, at the best plain rate any trade pays (no perks, no haggling)", not gains, gains)
check("a legendary that is no dealer's relic is still valued by its parts",
      items.price(P.relic_item("kingsfall").model_copy(update={"relic_id": ""})) != P.RELICS["kingsfall"]["price"])

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
