"""(f970) A thing a shop sells at a fixed price is never bought back for more than the shop would charge this character for it today.
Before this an iron bar bought at 90 sold for 125 at the smith who sold it and 166 at a merchant, 34 of the 52 named relics sold for
more than their dealer asks, and a draught bought with every standing discount sold for more than it cost.
The rule (scenes/shop_actions.py): a raw material a trade sells is valued at the lower of its worth and that trade's price
(sale_value), and no sale pays more than the least the acting character would be quoted for the thing (least_cost), an active barter
and a won haggle left out. (f974) A relic is valued at the lower of its worth and its dealer's price too. Everything else sells as it did.
Each check is marked [red] (fails on the code before f970) or [pinned] (the same before and after).
Run: python tools/sim/sale_floor_970_test.py"""
import os
import sys
from pathlib import Path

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


g = simlib.campaign("sale_floor_970", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
role_of = lambda role: next(n for n in ws.present if n.role == role)
smith, herb = role_of("smith"), role_of("herbalist")
merchant, dealer, keeper, store_master = [n for n in ws.present if n.role == "farmer"][:4]      # villagers given the trades Parth lacks
merchant.role, dealer.role, keeper.role, store_master.role = "merchant", "relic_dealer", "innkeeper", "quartermaster"
for n in ws.present:
    simlib.view(n, ws.acting).met = True
    store.save_npc(n)
simlib.notes_seen(ws)
me = ws.player_of(ws.acting)
c = me.character
BARE = list(c.passives)
check("(Parth's prices are the list's: no town rise, no heat)", pulse.price_factor(store, ws.world, me.location, ws.minutes) == 1 and ws.heat_price() == 1)


def perk(mid, value):
    return Passive(id=f"f970_{mid}", name=mid, description="d", tier=PowerTier.LIGHT, mechanic=mid, value=value)


def standing(rank="", barter=0, **perks):
    """What the acting character holds: a guild rank, a barter running, and perks by their mechanic."""
    me.guild_rank = rank
    c.passives[:] = BARE + [perk(k, v) for k, v in perks.items()]
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}


def raw(material, n=1, **fields):
    return items.make_raw(material).model_copy(update={"quantity": n, **fields})


def packed(*goods):
    """These in an empty pack, through the pack's own door (which gives each a new uid)."""
    ws.pack.clear()
    for it in goods:
        ws.to_pack(it)
    c.coins = money.to_smallest(gold=5)
    store.clear_question()
    ws.halted = False
    store.save_player(me)
    ledger.begin()
    shown.clear()
    return list(ws.pack)


def as_main(item, buyer, n=1):
    """What this sale paid before f970: the thing's worth at the buyer's rate, and nothing else."""
    return max(1, round(inv.unit_value(item) * n * ws.sell_rate(item, buyer)))


# ---- a bar a trade sells: the case that found it, and the second one a trade sells
standing()
for material, at_smith, at_merchant, was in (("iron", 27, 36, (125, 166)), ("bronze", 12, 16, (32, 42))):
    bar = raw(material)
    got = ws.sell_total(bar, smith), ws.sell_total(bar, merchant)
    check(f"(a bar of {material} paid {was} before)", (as_main(bar, smith), as_main(bar, merchant)) == was, (as_main(bar, smith), as_main(bar, merchant)))
    check(f"[red] a bar of {material} sells for {at_smith} at a smith and {at_merchant} at a merchant", got == (at_smith, at_merchant), got)
    # looted, dug and bought bars are one item, make_raw's (loot and mining add nothing the price reads): a source set by hand moves nothing
    dug = raw(material, source="dug from the hill")
    check(f"[red] ...and one looted or dug the same", (ws.sell_total(dug, smith), ws.sell_total(dug, merchant)) == (at_smith, at_merchant))
    check(f"[red] ...and ten of them ten times that", ws.sell_total(raw(material, 10), smith) == at_smith * 10, ws.sell_total(raw(material, 10), smith))
copper = raw("copper")
check("[pinned] a bar of copper, which no shop sells, is 17 at a smith and 23 at a merchant", (ws.sell_total(copper, smith), ws.sell_total(copper, merchant)) == (17, 23),
      (ws.sell_total(copper, smith), ws.sell_total(copper, merchant)))

# ---- a ware: a draught, with and without what makes it cheap to buy and dear to sell
draught = inv.make_good("healing_draught")
check("[pinned] a draught with no perks is 60 at a merchant", ws.sell_total(draught, merchant) == 60, ws.sell_total(draught, merchant))
standing(barter=25)
check("[pinned] ...75 with a barter running: under what it costs, the barter helps as it did", ws.sell_total(draught, merchant) == 75, ws.sell_total(draught, merchant))
TOP = dict(rank="A", haggler=20, apothecary=50)
standing(**TOP)
check("(rank A is the guild's 20 off, and the draught paid 108 before)", ws.guild_perks()["shop_discount"] == 20 and as_main(draught, merchant) == 108,
      (ws.guild_perks(), as_main(draught, merchant)))
check("[red] with haggler 20, rank A and apothecary 50 it is 90, what this character would pay for one", ws.sell_total(draught, merchant) == 90 == ws.price_of(150, merchant),
      (ws.sell_total(draught, merchant), ws.price_of(150, merchant)))
standing(barter=25, **TOP)
check("(...and paid 130 before with a barter running)", as_main(draught, merchant) == 130, as_main(draught, merchant))
check("[red] ...with a barter running still 90: the barter is no part of the floor", ws.sell_total(draught, merchant) == 90 > ws.price_of(150, merchant),
      (ws.sell_total(draught, merchant), ws.price_of(150, merchant)))
ws.haggle_factor = 0.5
check("[red] ...nor is a haggle won", ws.sell_total(draught, merchant) == 90, ws.sell_total(draught, merchant))
del ws.haggle_factor
check("(the scene's haggle is its own again)", ws.haggle_factor == 1.0)
standing(rank="A", haggler=20, quartermasters_friend=25)
check("[red] the lowest quote of any trade that sells it is the floor: with haggler 20, rank A and a quartermaster's friend 25, 52 (72 before)",
      ws.sell_total(draught, merchant) == 52 and as_main(draught, merchant) == 72, (ws.sell_total(draught, merchant), as_main(draught, merchant)))
standing()
real_factor = pulse.price_factor
pulse.price_factor = lambda st, world, place, now, good="": 0.3 if good == "healing_draught" else 1.0
try:
    check("[red] the town's own price on the good is counted, as the quote counts it: 45 when a draught costs 45", ws.sell_total(draught, merchant) == 45, ws.sell_total(draught, merchant))
    check("[pinned] ...and moves no other good", ws.sell_total(inv.make_good("mana_tonic"), merchant) == 60)
finally:
    pulse.price_factor = real_factor

# ---- relics: known in the pack by what the pack keeps, never by the uid, which changes there
above, below = "stoneheart_plate", "tidemages_robe"
for rid in (above, below):
    it, = packed(prop.relic_item(rid))
    check(f"({rid} has a uid of the pack's own)", not it.uid.startswith("relic_"), it.uid)
    price, was = prop.RELICS[rid]["price"], as_main(it, merchant)
    check(f"({rid} sold for {'more' if rid == above else 'less'} than its dealer's price before)", (was > price) == (rid == above), (was, price))
    got = ws.sell_total(it, merchant)
    if rid == above:
        check("[red] a relic worth more than its dealer asks sells at the merchant's share of the dealer's price", got == round(price * 0.4), (got, price))     # (f974)
        standing(haggler=10)
        check("[red] ...haggler 10 raising the share, under what it would cost", ws.sell_total(it, merchant) == round(price * 0.44) < ws.price_of(price, dealer), ws.sell_total(it, merchant))
        standing()
        coins = c.coins
        ok = ws.settle_sale(ws.acting, it.uid, 1, merchant.id, quiet=True)
        check("[red] ...and a sale of it settles at that", ok and c.coins - coins == round(price * 0.4) and not ws.pack, (ok, c.coins - coins, price))
    else:
        check("[pinned] a relic worth less sells as it did", got == was, (got, was))
over = [rid for rid in prop.RELICS if ws.sell_total(prop.relic_item(rid), merchant) != round(min(inv.unit_value(prop.relic_item(rid)), prop.RELICS[rid]["price"]) * 0.4)]
check(f"[red] every relic of the {len(prop.RELICS)}: the merchant's share of the lower of its worth and its dealer's price", not over, over)     # (f974)

# ---- no shop's thing: loot, and a worked piece (its floor is another feature's)
sword = items.make("longsword", "rare", 30, material="iron")
check("[pinned] a looted blade sells as it did", ws.sell_total(sword, smith) == as_main(sword, smith), (ws.sell_total(sword, smith), as_main(sword, smith)))
mine = items.make("longsword", "epic", 10, material="iron").model_copy(update={"source": "your own work"})    # (f971) plainer work has a floor of its own
check("[pinned] an epic piece of one's own work sells as it did", ws.sell_total(mine, smith) == as_main(mine, smith))
floor_of = getattr(ws, "least_cost", lambda item: "no such function")
check("[red] neither has a floor, nor has copper", [floor_of(x) for x in (sword, mine, copper)] == [None] * 3, [floor_of(x) for x in (sword, mine, copper)])

# ---- the law of it, over everything a pack can hold: never more than before, and never less for a barter
every = [raw(m) for m in items.MATERIALS] + [inv.make_good(x) for x in inv.GOODS] + [prop.relic_item(r) for r in prop.RELICS] + [sword, mine]
buyers = (smith, herb, merchant, store_master)
more, less = [], []
for held in (dict(), TOP, dict(rank="S", haggler=60, material_eye=40, fence_friend=30, veterans_eye=20, quartermasters_friend=30)):
    for it in every:
        for buyer in buyers:
            for n in (1, 7):
                standing(**held)
                plain, before = ws.sell_total(it, buyer, n), as_main(it, buyer, n)
                standing(barter=25, **held)
                helped, before_helped = ws.sell_total(it, buyer, n), as_main(it, buyer, n)
                if plain > before or helped > before_helped:
                    more.append((it.name, buyer.role, n, plain, before, helped, before_helped))
                if helped < plain:
                    less.append((it.name, buyer.role, n, plain, helped))
standing()
check(f"[pinned] nothing of {len(every)} kinds pays more than it did, whatever is held, one or seven", not more, more[:5])
check("[pinned] ...and a barter never makes a sale pay less than the same sale without it", not less, less[:5])

# ---- the acting character's discounts decide the floor, not another's
standing()
other = simlib.stood_beside(ws, ws.acting, guild_rank="A")              # the record the id gives; the scene's own player keeps nothing
other.character.passives[:] = BARE + [perk("haggler", 20), perk("apothecary", 125)]
try:
    check("[red] the floor is the acting character's (90), where the scene's player holds no perk", floor_of(draught) == 90 and ws.sell_total(draught, merchant) == 90,
          (floor_of(draught), ws.sell_total(draught, merchant)))
finally:
    del ws.player_of
standing(rank="A", haggler=20)
other = simlib.stood_beside(ws, ws.acting, guild_rank="")
other.character.passives[:] = list(BARE)
try:
    check("[red] ...and the other way: the scene's player holds them, the acting character does not (150), and the sale is not held down",
          floor_of(draught) == 150 and ws.sell_total(draught, merchant) == as_main(draught, merchant), (floor_of(draught), ws.sell_total(draught, merchant)))
finally:
    del ws.player_of
standing()

# ---- one number: the Sell row, the deal card, the row's click and the typed sale
for what, n, want in (("iron", 3, 108), ("healing_draught", 2, 180)):
    standing(**(TOP if what == "healing_draught" else {}))
    goods = lambda: raw(what, n) if what in items.MATERIALS else inv.make_good(what, n)
    it, = packed(goods())
    row = next(r for r in ws.shop_data()["sell"] if r["uid"] == it.uid)
    check(f"[red] {what} x{n}: the Sell row says {want}, to the merchant", (row["total"], row["buyer"]) == (want, merchant.id), (row["total"], row["buyer_name"]))
    sheet = ws.deal_sheet(ws.acting, [(it.uid, n)], merchant)
    check(f"[red] ...the deal card's row and total the same", [r["total"] for r in sheet["rows"]] == [want] and sheet["total"] == want, sheet)
    coins = c.coins
    ws.play(f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}")
    check(f"[red] ...the row's click pays it", c.coins - coins == want and not ws.pack, (c.coins - coins, want))
    it, = packed(goods())
    coins = c.coins
    ws.on_sell(simlib.plain_reading(ws, A(kind="sell", item=items.display_name(it), count=n, target=merchant.id)), f"I sell the {items.display_name(it)}")
    check(f"[red] ...and so does the typed sale", c.coins - coins == want and not ws.pack, (c.coins - coins, want, shown[-3:]))
standing()

# ---- several piles at once
iron, bronze, copper3 = packed(raw("iron", 2), raw("bronze", 3), raw("copper", 3))
piles = [(iron, 2), (bronze, 3), (copper3, 3)]
alone = [ws.sell_total(i, smith, n) for i, n in piles]
together = [t for _, t in ws.priced_groups(piles, smith)]
check("[red] two piles of bars and one of copper: 54, 36 and what copper paid", together == [54, 36, as_main(copper3, smith, 3)], together)
check("[pinned] ...each as it pays alone, and price_lots the same", together == alone == [t for _, t in ws.price_lots(ws.acting, [(i.uid, n) for i, n in piles], smith)], (together, alone))
halves = [(raw("iron", 2, uid="ironpile01"), 2), (raw("iron", 5, uid="ironpile02"), 5)]
check("[red] two piles of one metal are one group, at what each pays alone", [t for _, t in ws.priced_groups(halves, smith)] == [189]
      and 189 == sum(ws.sell_total(i, smith, n) for i, n in halves), ws.priced_groups(halves, smith))

# ---- the buyer chosen for a thing is one who pays the most for it, and the same one as before
for held in (dict(), TOP):
    standing(**held)
    for it in (raw("iron"), draught, prop.relic_item(above), sword):
        who = [n for n in (herb, smith, store_master, merchant) if ws.buys(n, inv.category(it))]
        best = ws.best_buyer(it, who)
        check(f"[pinned] {it.name}{' with the perks' if held else ''}: the buyer chosen is the merchant, and no one pays more",
              best is merchant and ws.sell_total(it, best) == max(ws.sell_total(it, n) for n in who), (best and best.role, [(n.role, ws.sell_total(it, n)) for n in who]))
standing()

# ---- [pinned] every price asked is as it was: a ware, a stock piece, a room, a relic, plain, bartered and haggled
ws.ensure_stock(merchant)
piece = next(i for n, i, p in ws.stock_here([merchant]))
ASKED = (("a draught at the herbalist's", 150, herb, "item", "healing_draught", 40), ("a draught at the quartermaster's", 150, store_master, "item", "healing_draught", 50),
         ("a stock piece", items.price(piece), merchant, "", "", 40), ("a room", 50, keeper, "room", "", 50), ("a relic", 8_000_000, dealer, "", "", 40))
for name, base, seller, kind, good, off in ASKED:
    held = dict(rank="A", haggler=20, quartermasters_friend=10, ascetic=5)               # 20 off at the shop, 25 on a room
    for barter, haggle in ((0, 1.0), (15, 1.0), (0, 0.75), (15, 0.75)):
        standing(barter=barter, **held)
        ws.haggle_factor = haggle
        want, got = round(base * max(0, 1 - (off + barter) / 100) * haggle), ws.price_of(base, seller, kind, good)
        check(f"[pinned] {name}, barter {barter}, haggle {haggle}: asked {want}", got == want, got)
        del ws.haggle_factor
standing(barter=15)
ware = next(w for w in ws.world.roles["herbalist"].sells if w.item == "healing_draught")
check("[pinned] a quoted ware counts the barter still", ws.quote_ware(herb, ware).price == round(150 * 0.85))
check("[pinned] pricing a sale spends no barter", (ws.sell_total(draught, merchant), ws.barter_pct())[1] == 15)

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
