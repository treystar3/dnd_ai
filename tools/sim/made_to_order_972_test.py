"""(f972) A piece ordered from a smith sells for no more than the order cost: it is marked "made to order", and that mark holds its price.
Before this an ordered piece sold as loot does: an order for 10,636 that came out uncommon went for 16,000 to a merchant.
The rule (scenes/shop_actions.py least_cost, sell_total): an ordered piece, at every rarity, pays the lower of what it paid before and its floor,
which is the lower of
  A, the whole order from the crafter's material, at what the acting character would be charged for it today; and
  B, the order's labour alone, and the piece's units at what the acting character would be quoted for them today (discounts counted, a barter
     and a won haggle left out), or at the material's worth where no shop sells it.
Nothing lifts that floor, neither a selling perk nor what the materials would fetch.
A, B and the price before are worked out here from the data and the perks held, never asked of the code under test.
Each check is marked [red] (fails on the code before f972) or [pinned] (the same before and after).
Run: python tools/sim/made_to_order_972_test.py"""
import os
import random
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from core.models import Passive, PowerTier
from engine import crafting, inventory as inv, items, ledger, money, pulse, quests, streams, world_perks
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


g = simlib.campaign("made_to_order_972", cls="warrior", seed=7, minutes=1500, location="parth")


def look_around():
    """The people of Parth as the test needs them, on the scene as it stands (a reopened one is another)."""
    global ws, store, smith, merchant, me, c
    ws, store = g.scene, g.store
    ws.enter("parth")
    smith = next(n for n in ws.present if n.role == "smith")
    merchant = next((n for n in ws.present if n.role == "merchant"), None) or next(n for n in ws.present if n.role == "farmer")
    merchant.role = "merchant"                   # a villager given the trade Parth lacks
    for n in ws.present:
        simlib.view(n, ws.acting).met = True
        store.save_npc(n)
    simlib.notes_seen(ws)
    me = ws.player_of(ws.acting)
    c = me.character


look_around()
pulse.price_factor = lambda st, world, place, now, good="": 1.0         # the list's prices, however many days the orders take
BARE = list(c.passives)
MARK, OWN = "made to order", "your own work"
RATE = {"smith": ws.world.roles["smith"].buy_rate or inv.RULES["sell_rate"], "merchant": ws.world.roles["merchant"].buy_rate}
RULES = crafting.RULES
SHOP = {m: min([w.price for r in ws.world.roles.values() for w in r.sells if (w.kind, w.item) == ("material", m)], default=None) for m in items.MATERIALS}
check("(a smith pays 0.3 of a thing's worth and a merchant 0.4; bronze is 40 at a shop, iron 90, copper and steel at none; labour is half)",
      (RATE, SHOP["bronze"], SHOP["iron"], SHOP["copper"], SHOP["steel"], RULES["commission_labor"]) == ({"smith": 0.3, "merchant": 0.4}, 40, 90, None, None, 0.5), RATE)


def perk(mid, value):
    return Passive(id=f"f972_{mid}", name=mid, description="d", tier=PowerTier.LIGHT, mechanic=mid, value=value)


def standing(barter=0, rank="", **perks):
    """What the acting character holds: a barter running, a guild rank, and perks by their mechanic."""
    me.guild_rank = rank
    c.passives[:] = BARE + [perk(k, v) for k, v in perks.items()]
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}


def charge(it, own, haggler=0, commission_broker=0, **_):
    """What an order for this piece costs, by the data: half the worth of a common one, and the crafter's material when it is theirs."""
    worth = items.price(items.Item(uid="", base=it.base, name="", rarity="common", item_level=it.item_level, material=it.material))
    bars = 0 if own else crafting.units_for(items.base_of(it)) * items.price(items.Item(uid="", base="raw_material", name="", material=it.material))
    return round((worth * RULES["commission_labor"] + bars) * (1 - (haggler + commission_broker) / 100))


def bars_cost(it, haggler=0, rank="", **_):
    """What the bars for this piece cost this character: at a shop a haggler's percent off, and a guild rank's; their worth where none sells them."""
    unit, off = SHOP[it.material], haggler + quests.perks(rank)["shop_discount"]
    return crafting.units_for(items.base_of(it)) * (items.price(items.make_raw(it.material)) if unit is None else round(unit * (1 - off / 100)))


def floor(it, **held):
    return min(charge(it, False, **held), charge(it, True, **held) + bars_cost(it, **held))


def before(it, buyer, haggler=0, barter=0, veterans_eye=0, **_):
    """What main and the commit before f972 both paid for an ordered piece, which bore no mark: its worth, at the buyer's rate, as these raise it."""
    return max(1, round(inv.unit_value(it) * (RATE[buyer.role] * (1 + (haggler + barter) / 100) * (1 + veterans_eye / 100))))


def played(line, *plan):
    """A line through the whole turn, read as this plan. The scene may hold the character's record anew after it."""
    global me, c
    stub.plan = list(plan) or None
    try:
        ws.play(line)
    finally:
        stub.plan = None
    me = ws.player_of(ws.acting)
    c = me.character


def rested():
    """Ready for the next line: both buyers here (a played turn reads the place's people again), no question open, nothing shown yet."""
    for n in (smith, merchant):
        if n.id not in {x.id for x in ws.present}:
            ws.present.append(n)
    store.clear_question()
    ws.halted = False
    store.save_player(me)
    ledger.begin()
    shown.clear()


def ordered(rarity, text, item="plate armor", level=None, bars=None, bought=False, by=None, **held):
    """An order placed with the smith through the game's own action, its quality fixed: what was charged, and the piece as it lies with the smith.
    level: fixed too, in a town whose market reaches level 14, where the smith's own metal is bronze (Parth's reaches 6, and there it is copper).
    bought: the bars are bought from the smith first, and what was spent is both."""
    standing(**held)
    ws.pack.clear()
    if bars and not bought:
        ws.to_pack(items.make_raw(bars).model_copy(update={"quantity": 6}))
    c.coins = money.to_smallest(gold=500)
    rested()
    real, crafting.roll_quality = crafting.roll_quality, lambda *a, **k: rarity
    real_level, market = crafting.item_level, ws.place.trade_level
    if level:
        crafting.item_level, ws.place.trade_level = lambda *a, **k: level, (4, 14)
    coins, had = c.coins, len(me.commissions)
    if bought:
        played(f"I buy six {bars} bars from the smith.", {"kind": "buy", "item": f"{bars} bar", "ware": bars, "count": 6, "target": smith.id})
        check(f"(six bars of {bars} were bought at this character's quote)", [(i.material, i.quantity) for i in ws.pack] == [(bars, 6)]
              and coins - c.coins == 6 * ws.price_of(SHOP[bars], smith), (ws.pack, coins - c.coins, shown[-3:]))
        rested()
    try:
        if by == "play":
            played(text, {"kind": "commission", "item": item, "target": smith.id, "summary": text})
        else:
            ws.on_commission(A(kind="commission", item=item, target=smith.id), text)
    finally:
        crafting.roll_quality, crafting.item_level, ws.place.trade_level = real, real_level, market
    if len(me.commissions) != had + 1:
        check(f"(the order was taken: {text})", False, shown[-3:])
        g.close()
        sys.exit(1)
    return coins - c.coins, items.Item.model_validate(me.commissions[-1]["item"])


def collected():
    """A day on, the smith hands it over at the end of the character's next step."""
    ws.advance(max(0, me.commissions[-1]["ready"] - ws.minutes))
    while smith.id not in {n.id for n in ws.present}:                         # their working hours
        ws.advance(60)
        ws.enter("parth")
    ws.pack.clear()
    rested()
    played("I look around.", {"kind": "look"})
    it = next((i for i in ws.pack if i.base != "raw_material"), None)
    check("(the smith handed it over)", it is not None and not me.commissions, shown[-3:])
    rested()
    return it


def sold_typed(it, buyer, words=""):
    words = words or items.display_name(it)
    coins = c.coins
    played(f"I sell the {words} to {buyer.name}.", {"kind": "sell", "item": words, "count": 1, "target": buyer.id})
    return c.coins - coins


SMITHS, MINE = "I order plate armor from the smith.", "I ask the smith to make plate armor from my bars."
BROKER = dict(haggler=20, commission_broker=35)

# ---- a bronze plate at level 1, from the smith's bronze: 20,000 x 0.5 + 6 x 106 = 10,636.  B is 10,000 + 6 x 40 = 10,240, the lower
TABLE = [("no perks", {}, 10636, 10240), ("haggler 20 and commission broker 35", BROKER, 4786, 4692)]     # 10,636 x 0.45 = 4,786.2;  4,500 + 6 x 32
for name, held, asked, most in TABLE:
    for rarity in ("crude", "common", "uncommon", "rare", "epic"):
        paid, it = ordered(rarity, SMITHS, level=1, **held)
        standing(**held)
        check(f"[pinned] {name}: a {rarity} plate of the smith's bronze is charged {asked}", (paid, it.rarity, it.item_level, it.material) == (asked, rarity, 1, "bronze") and paid == charge(it, False, **held), (paid, it))
        for who in (smith, merchant):
            was, want = before(it, who, **held), min(before(it, who, **held), most)
            check(f"[{'pinned' if was == want else 'red'}] ...and sells to the {who.role} for {want} ({was} before)", ws.sell_total(it, who) == want, ws.sell_total(it, who))
        me.commissions.clear()
standing()

# ---- a whole order, played: asked for, a day passing, handed over, and sold by a typed line
for held in ({}, BROKER):
    for rarity in ("common", "uncommon"):
        paid, it = ordered(rarity, SMITHS, by="play", **held)
        want_charge = charge(it, False, **held)
        check(f"[pinned] played, {held or 'no perks'}, {rarity}: charged {want_charge}", paid == want_charge, paid)
        got = collected()
        check(f"[red] ...the piece in the pack is marked {MARK}", got.source == MARK, got.source)
        was, most = before(got, merchant, **held), floor(got, **held)
        want = min(was, most)
        coins = sold_typed(got, merchant)
        check(f"[{'pinned' if was == want else 'red'}] ...the typed sale pays {want} ({was} before), and no more than the order cost",
              coins == want <= paid and not ws.pack, (coins, paid, shown[-3:]))

# ---- from the player's own bars. Copper, which no shop sells: 57 a bar, by its worth.  Bronze, at its shop price
for metal in ("copper", "bronze", "steel"):
    for held in ({}, BROKER):
        paid, it = ordered("uncommon", MINE, item="plate armor", bars=metal, **held)
        check(f"[pinned] own {metal}, {held or 'no perks'}: the labour alone is charged, and the bars are used", paid == charge(it, True, **held) and it.material == metal and not ws.pack, (paid, it, ws.pack))
        got = collected()
        cost, was = paid + bars_cost(got, **held), before(got, merchant, **held)
        now = ws.sell_total(got, merchant)
        check(f"[red] ...it sells for no more than the labour and the metal, {cost} ({was} before)", now == floor(got, **held) <= cost < was, (now, floor(got, **held), cost, was))
        if not held:
            check("[red] ...and the metal is counted, not the labour alone", now == cost > paid, (now, cost, paid))

# ---- the bars bought at this character's own discounts, the order placed from them, the piece sold: no more than was spent
# iron at level 10: labour 34,400 x 0.5 = 17,200, or 7,740 with the two perks; six bars are 540, 432 with haggler 20, 324 with rank A too
# bronze at level 1: labour 10,000, or 4,500;  six bars 240, 192, 144
SPENT = {("iron", 10): (17740, 8172, 8064), ("bronze", 1): (10240, 4692, 4644)}
for (metal, level), sums in SPENT.items():
    for held, want in zip(({}, BROKER, dict(rank="A", **BROKER)), sums):
        spent, it = ordered("uncommon", MINE, level=level, bars=metal, bought=True, **held)
        check(f"[pinned] {held or 'no perks'}: six {metal} bars bought and an order placed from them come to {want}", spent == want and it.material == metal, (spent, it))
        got = collected()
        coins = sold_typed(got, merchant)
        check(f"[red] ...and the uncommon plate sells for {want}, no more than was spent", coins == want <= spent and not ws.pack, (coins, spent, shown[-3:]))
standing()

# ---- it is not one's own work
_, plate = ordered("uncommon", SMITHS, level=1)
me.commissions.clear()
plain = plate.model_copy(update={"source": ""})
standing(signature_work=50, known_craftsman=1, shaped_to_you=1)
own = plate.model_copy(update={"source": OWN})
raised = []
ws.reputation_add = lambda *a, **k: raised.append(a)
try:
    for it in (plate, own):
        ws.known_work_sold(it)
finally:
    del ws.reputation_add
check("[pinned] a maker's three perks know one's own work", (ws.sell_multiplier(own), world_perks.fitted(c, own), len(raised)) == (1.5, True, 1), raised)
check("[pinned] ...and none fires for an ordered piece", (ws.sell_multiplier(plate), world_perks.fitted(c, plate)) == (1.0, False), ws.sell_multiplier(plate))
check("[pinned] ...nor is it held as one's own work is", not crafting.capped_work(plate))
for name, held in (("veteran's eye 30", dict(veterans_eye=30)), ("a barter of 25", dict(barter=25)), ("signature work 50", dict(signature_work=50)),
                   ("all three", dict(veterans_eye=30, barter=25, signature_work=50))):
    standing(**held)
    check(f"[red] {name} does not lift what an ordered plate sells for: 10240", ws.sell_total(plate, merchant) == 10240, ws.sell_total(plate, merchant))
standing()
common = plate.model_copy(update={"rarity": "common"})
standing(veterans_eye=20)
check("[pinned] ...a perk still raises a sale that is under it: a common one, 8,000 x 1.2", ws.sell_total(common, merchant) == 9600, ws.sell_total(common, merchant))
standing()
state = streams.current().get("ids").getstate()
ws.sell_total(plate, merchant)
check("[pinned] pricing an ordered piece draws no id", streams.current().get("ids").getstate() == state)

# ---- one ordered and one found, alike but for that
ws.pack.clear()
for it in (plain, plate):
    ws.to_pack(it)
c.coins = 0
rested()
word = items.display_name(plain)
ask = inv.select_lot(ws.pack, word, clause=f"I sell the {word}", world=ws.world)
check(f"[red] the game asks which: {word} or {word} ({MARK})", ask.refusal == f"Which one: {word} or {word} ({MARK})?", ask)
check("[red] ...and the typed sale takes neither", sold_typed(plain, merchant) == 0 and len(ws.pack) == 2, shown[-3:])
rested()
rows = {r["uid"]: r for r in ws.shop_data()["sell"]}
found, made = next(i for i in ws.pack if not i.source), next((i for i in ws.pack if i.source), ws.pack[-1])
check("[red] ...each has a row at its own price: 16,000 found, 10,240 ordered", (rows[found.uid]["total"], rows.get(made.uid, {}).get("total")) == (16000, 10240), rows)
rested()
check("[red] ...and naming the mark sells that one, at its price", sold_typed(made, merchant, f"{word} ({MARK})") == 10240 and ws.pack == [found], (c.coins, shown[-3:]))
ws.pack.clear()
ws.to_pack(plain)
found, = ws.pack
rested()
check("[pinned] ...the found one sells as it did", sold_typed(found, merchant) == 16000 and not ws.pack, (c.coins, shown[-3:]))

# ---- the row, the card, the click and the typed sale say one number
for held, want in (({}, 10240), (BROKER, 4692), (dict(rank="A", **BROKER), 4644), (dict(veterans_eye=30, **BROKER), 4692)):
    standing(**held)
    for way in ("click", "typed"):
        ws.pack.clear()
        ws.to_pack(plate)
        it, = ws.pack
        rested()
        if way == "click":
            row = next(r for r in ws.shop_data()["sell"] if r["uid"] == it.uid)
            check(f"[red] {held or 'no perks'}: the Sell row says {want}, to the merchant", (row["total"], row["buyer"]) == (want, merchant.id), row)
            sheet = ws.deal_sheet(ws.acting, [(it.uid, 1)], merchant)
            check("[red] ...the deal card's row and total the same", [r["total"] for r in sheet["rows"]] == [want] and sheet["total"] == want, sheet)
            coins = c.coins
            played(f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}")
            check("[red] ...the row's click pays it", c.coins - coins == want and not ws.pack, (c.coins - coins, shown[-3:]))
        else:
            check("[red] ...and so does the typed sale", sold_typed(it, merchant) == want and not ws.pack, shown[-3:])
standing()

# ---- the acting character's perks decide it, not the scene's player's
for theirs, ours, want in ((BROKER, {}, 4692), ({}, BROKER, 10240)):
    standing(**ours)
    other = simlib.stood_beside(ws, ws.acting, guild_rank="")
    other.character.passives[:] = BARE + [perk(k, v) for k, v in theirs.items()]
    try:
        check(f"[red] the acting character holds {theirs or 'nothing'}, the scene's player {ours or 'nothing'}: {want}", ws.sell_total(plate, merchant) == want, ws.sell_total(plate, merchant))
    finally:
        del ws.player_of
standing()

# ---- what a town charges, and what is found, bought or one's own, are no part of it
real = pulse.price_factor
pulse.price_factor = lambda st, world, place, now, good="": 0.3
try:
    check("[red] a town's low prices count for the bars, as a quote for them does, and not for the labour: 10,000 + 6 x 12", ws.sell_total(plate, merchant) == 10072, ws.sell_total(plate, merchant))
finally:
    pulse.price_factor = real
check("[pinned] found, one's own common and one's own epic sell as they did", [ws.sell_total(plain, merchant), ws.sell_total(own.model_copy(update={"rarity": "common"}), merchant),
      ws.sell_total(own.model_copy(update={"rarity": "epic"}), merchant)] == [16000, 290, 320000], ws.sell_total(own.model_copy(update={"rarity": "epic"}), merchant))

# ---- the law of it, over everything that can be ordered
SETS = [dict(), BROKER, dict(rank="A", **BROKER), dict(barter=25, veterans_eye=30, signature_work=50, **BROKER), dict(barter=25, veterans_eye=30, signature_work=50, material_eye=80, **BROKER)]
PIECES = []
for b in crafting.CRAFTABLE:
    for m in items.MATERIALS.values():
        if m.family == b.family:
            for level in sorted({m.levels[0], m.levels[1]}):
                PIECES += [items.make(b.id, r, level, material=m.id, rng=random.Random(1)).model_copy(update={"source": MARK}) for r in items.RULES["rarities"]]
rows = lowered = above_raw = 0
over, gain, off = [], [], []
for held in SETS:
    standing(**held)
    for it in PIECES:
        whole, labour = charge(it, False, **held), charge(it, True, **held)
        for who in (smith, merchant):
            rows += 1
            now, was, most = ws.sell_total(it, who), before(it, who, **held), min(whole, labour + bars_cost(it, **held))
            lowered += now < was
            row = (it.name, it.rarity, it.item_level, who.role, held, now, was, whole, most)
            if now > was:
                over.append(row)
            if now > whole or now > labour + bars_cost(it, **held):
                gain.append(row)
            if now != min(was, most):
                off.append(row)
            above_raw += held is SETS[-1] and ws.buys(who, items.base_of(it).family) and \
                items.price(items.make_raw(it.material)) * crafting.units_for(items.base_of(it)) * RATE[who.role] * 1.45 * 1.8 > most
standing()
print(f"     swept {rows} rows ({len(PIECES)} pieces, two buyers, {len(SETS)} sets held): {lowered} pay less than before; in {above_raw} the materials alone would fetch more than the order cost")
check("[pinned] (a) no row pays more than before", not over, (len(over), over[:3]))
check("[red] (b) no row pays more than the order cost, from the crafter's material or one's own", not gain, (len(gain), gain[:3]))
check("[red] every row is the rule's own sum", not off, (len(off), off[:3]))
check("(the sweep holds rows where a floor of raw materials, as one's own work has, would pay over the order's cost)", above_raw > 0)

# ---- the mark is kept with the piece: waiting at the smith's, and in the pack, through a save closed and opened
ws.pack.clear()
ws.to_pack(plate)
ordered_row = ordered("uncommon", SMITHS, level=1)[1]
ws.to_pack(plate)
store.save_player(me)
g.reopen()
look_around()
kept = [i.source for i in ws.pack if i.base == "plate"]
check("[red] reopened, the piece in the pack keeps its mark", kept == [MARK], kept)
check("[red] ...and the one still on order", [o["item"]["source"] for o in me.commissions] == [MARK], [o["item"]["source"] for o in me.commissions])
check("[red] ...each held to 10240", [ws.sell_total(i, merchant) for i in ws.pack if i.base == "plate"] == [10240] == [ws.sell_total(items.Item.model_validate(o["item"]), merchant) for o in me.commissions])

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
