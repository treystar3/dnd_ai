"""(f974) A named relic is valued for a sale the way a bar is: at the lower of its worth and its dealer's price, and then the buyer's
usual rate (the owner's ruling, 2026-12-25). f970 held a relic only to its dealer's price, so one bought with a won haggle (a quarter
off one purchase) sold straight back for that whole price: 20,000,000 for a relic just had for 15,000,000. f970's floor stays on top.
Each check is marked [red] (fails on the code before f974) or [pinned] (the same before and after).
Run: python tools/sim/relic_value_974_test.py"""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
simlib.install(simlib.Stub("warrior", 7))
shown = simlib.quiet_console()
from core.models import Passive, PowerTier
from engine import inventory as inv, items, ledger, money, property as prop, pulse
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


g = simlib.campaign("relic_value_974", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
role_of = lambda role: next(n for n in ws.present if n.role == role)
smith = role_of("smith")
merchant, dealer, store_master = [n for n in ws.present if n.role == "farmer"][:3]      # villagers given the trades Parth lacks
merchant.role, dealer.role, store_master.role = "merchant", "relic_dealer", "quartermaster"
for n in ws.present:
    simlib.view(n, ws.acting).met = True
    store.save_npc(n)
simlib.notes_seen(ws)
me = ws.player_of(ws.acting)
c = me.character
BARE = list(c.passives)
check("(Parth's prices are the list's: no town rise, no heat)", pulse.price_factor(store, ws.world, me.location, ws.minutes) == 1 and ws.heat_price() == 1)
check("(a merchant pays 0.4 of a thing's worth and a quartermaster 0.3, and both buy anything)",
      [(ws.world.roles[r].buy_rate, ws.world.roles[r].buys) for r in ("merchant", "quartermaster")] == [(0.4, ["any"]), (0.3, ["any"])])


def standing(rank="", barter=0, **perks):
    """What the acting character holds: a guild rank, a barter running, and perks by their mechanic."""
    me.guild_rank = rank
    c.passives[:] = BARE + [Passive(id=f"f974_{k}", name=k, description="d", tier=PowerTier.LIGHT, mechanic=k, value=v) for k, v in perks.items()]
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}


def before(item, buyer, n=1):
    """What this sale paid on the commit before f974: the thing's whole worth at the buyer's rate, held to f970's floor."""
    worth = items.price(item) if item.title else ws.sale_value(item)      # f970 valued a relic at its worth, whatever its dealer asks
    floor = ws.least_cost(item)
    return max(1, round(min(worth * n * ws.sell_rate(item, buyer), floor * n))) if floor is not None else \
        max(1, round(worth * n * ws.sell_rate(item, buyer)))


# ---- a relic worth far more than its dealer asks
# calderaplate (data/world/relics.yaml): dealer 20,000,000, worth 396,000,000. Merchant 20,000,000 x 0.4 = 8,000,000; x 0.3 = 6,000,000.
# stoneheart_plate: dealer 8,500,000, worth 267,200,000. Merchant x 0.4 = 3,400,000; x 0.3 = 2,550,000.
standing()
for rid, price, worth, at_merchant, at_store in (("calderaplate", 20_000_000, 396_000_000, 8_000_000, 6_000_000),
                                                 ("stoneheart_plate", 8_500_000, 267_200_000, 3_400_000, 2_550_000)):
    it = prop.relic_item(rid)
    check(f"({rid}: its dealer asks {price:,} and it is worth {worth:,})", (prop.RELICS[rid]["price"], inv.unit_value(it)) == (price, worth),
          (prop.RELICS[rid]["price"], inv.unit_value(it)))
    got = ws.sell_total(it, merchant), ws.sell_total(it, store_master)
    check(f"[red] {rid} sells for {at_merchant:,} at a merchant and {at_store:,} at a quartermaster", got == (at_merchant, at_store),
          (got, before(it, merchant), before(it, store_master)))
    check(f"[red] ...two of it twice that", ws.sell_total(it, merchant, 2) == 2 * at_merchant, ws.sell_total(it, merchant, 2))

# ---- a relic worth less than its dealer asks: tidemages_robe, dealer 6,200,000, worth 1,173,600. x 0.4 = 469,440; x 0.3 = 352,080.
low = prop.relic_item("tidemages_robe")
check("(tidemages_robe is worth less than its dealer asks)", inv.unit_value(low) == 1_173_600 < prop.RELICS["tidemages_robe"]["price"] == 6_200_000)
got = ws.sell_total(low, merchant), ws.sell_total(low, store_master)
check("[pinned] a relic worth less than its dealer asks sells for its worth at the buyer's rate", got == (469_440, 352_080), got)

# ---- the hole: bought through a won haggle, sold straight back. 20,000,000 less a quarter = 15,000,000 paid.
real_stock, real_resolve = prop.stock, ws.resolve
prop.stock = lambda world, seed: {"calderaplate": prop.town_of(world, "parth")}       # its shelf, here
ws.resolve = lambda *a, **k: "strong success"
try:
    ws.pack.clear()
    c.coins = start = 30_000_000
    store.save_player(me)
    ledger.begin()
    piece = next(i for n, i, p in ws.stock_here([dealer]))
    ws.on_haggle(simlib.plain_reading(ws, A(kind="haggle", item=piece.name, target=dealer.id)), f"I haggle for the {piece.name}")
    paid = start - c.coins
    check("(bought for 15,000,000 through the real haggle and buy)", paid == 15_000_000 and [i.name for i in ws.pack] == [piece.name],
          (paid, [i.name for i in ws.pack], shown[-4:]))
    check("(the haggle was for that one purchase)", ws.haggle_factor == 1.0)
    if ws.pack:
        coins = c.coins
        ok = ws.settle_sale(ws.acting, ws.pack[0].uid, 1, merchant.id, quiet=True)
        back = c.coins - coins
        check("[red] sold straight back to a merchant it brings less than was paid: 8,000,000", ok and back == 8_000_000 < paid and not ws.pack, (ok, back, paid))
finally:
    prop.stock, ws.resolve = real_stock, real_resolve

# ---- the discounts: a relic never sells for more than it would cost this character to buy
standing(rank="A", haggler=20)
for rid in ("calderaplate", "stoneheart_plate", "tidemages_robe"):
    it, price = prop.relic_item(rid), prop.RELICS[rid]["price"]
    cost, got = ws.price_of(price, dealer), ws.sell_total(it, merchant)
    check(f"[pinned] with haggler 20 and rank A {rid} sells for no more than it costs", cost == round(price * 0.6) and got <= cost, (got, cost))
# haggler 20 raises the merchant's 0.4 to 0.48: 20,000,000 x 0.48 = 9,600,000, under the 12,000,000 it costs
check("[red] ...calderaplate for 9,600,000, the dealer's price at the raised rate", ws.sell_total(prop.relic_item("calderaplate"), merchant) == 9_600_000,
      ws.sell_total(prop.relic_item("calderaplate"), merchant))

# ---- where f970's floor decides: reapers_tally_ring, dealer 15,000,000 (data/world/relics.yaml), worth far more. A merchant pays 0.4,
# raised by haggler 20, veterans_eye 30 and fence_friend 50: 15,000,000 x 0.4 x 1.2 x 1.3 x 1.5 = 14,040,000. The floor is what the
# character would pay: 15,000,000 less haggler's 20 in the hundred = 12,000,000.
standing(haggler=20, veterans_eye=30, fence_friend=50)
ring = prop.relic_item("reapers_tally_ring")
got = ws.sell_total(ring, merchant)
check("[pinned] with selling perks a relic is still held to what it would cost: reapers_tally_ring pays 12,000,000", got == 12_000_000, got)
real_floor = ws.least_cost
ws.least_cost = lambda item: None
try:
    got = ws.sell_total(ring, merchant)
    check("[red] ...and without the floor the same sale would pay 14,040,000", got == 14_040_000, got)
finally:
    ws.least_cost = real_floor

# ---- every relic, to every role that buys it
rows, over, above = 0, [], []
for held in (dict(), dict(barter=25, haggler=20, fence_friend=50)):
    standing(**held)
    for rid in prop.RELICS:
        it = prop.relic_item(rid)
        for role in ws.world.roles:
            who = SimpleNamespace(role=role)
            if not ws.buys(who, inv.category(it)):
                continue
            rows += 1
            got, was = ws.sell_total(it, who), before(it, who)
            if got > was:
                over.append((rid, role, held, got, was))
            if got > max(1, round(prop.RELICS[rid]["price"] * ws.sell_rate(it, who))):
                above.append((rid, role, held, got))
print(f"     {rows} rows: {len(prop.RELICS)} relics, each role that buys it, no perks and haggler 20 + fence_friend 50 + barter 25")
check("[pinned] no relic sells for more than before", rows > 0 and not over, over[:5])
check("[red] no relic sells for more than its dealer's price at the buyer's full rate", not above, (len(above), above[:3]))

# ---- nothing that is not a relic moves
standing()
for what, it, want in (("a bar of iron", items.make_raw("iron"), 36), ("a draught", inv.make_good("healing_draught"), 60),
                       ("a looted blade", items.make("longsword", "rare", 30, material="iron"), None),
                       ("a plate of one's own", items.make("plate", "common", 4, material="bronze").model_copy(update={"source": "your own work"}), 290)):
    got, was = ws.sell_total(it, merchant), before(it, merchant)
    check(f"[pinned] {what} sells as it did", got == was and (want is None or got == want), (got, was, want))

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
