"""(f975) What raises a sale raises the cap on one's own work by the same percent, and no discount on buying lowers it.
Before this a haggler's own bronze plate sold for less than a plain crafter's (242, not 290), and signature work did nothing for it.
The rule (scenes/shop_actions.py sell_total), for own work from crude to rare: the lower of what main paid and the higher of
  its cap: (units x the material's plain shop price + the lowest authored fee) x the rarity's price multiplier, never under 1, x the lift
  (sell_rate over the buyer's plain rate: every perk that raises the sale, and a barter running); and
  what this buyer pays for its materials unworked.
Main's price is worked out here from the data and the perks held, never asked of the code under test.
Each check is marked [red] (fails on the code before f975) or [pinned] (the same before and after).
Run: python tools/sim/own_work_perks_975_test.py"""
import functools
import os
import random
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
simlib.install(simlib.Stub("warrior", 7))
shown = simlib.quiet_console()
from core.models import Passive, PowerTier
from engine import crafting, inventory as inv, items, ledger, money, pulse
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


g = simlib.campaign("own_work_perks_975", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
smith = next(n for n in ws.present if n.role == "smith")
merchant = next(n for n in ws.present if n.role == "farmer")           # a villager given the trade Parth lacks
merchant.role = "merchant"
for n in ws.present:
    simlib.view(n, ws.acting).met = True
    store.save_npc(n)
simlib.notes_seen(ws)
me = ws.player_of(ws.acting)
c = me.character
BARE, WORN = list(c.passives), dict(c.equipment)
OWN = "your own work"
RARITIES = ("crude", "common", "uncommon", "rare")
RATE = {smith.id: ws.world.roles["smith"].buy_rate or inv.RULES["sell_rate"], merchant.id: ws.world.roles["merchant"].buy_rate}
check("(a smith pays 0.3 of a thing's worth and a merchant 0.4)", list(RATE.values()) == [0.3, 0.4], RATE)
SEAL, EYE = items.LEGENDARY["brokers_seal"], items.LEGENDARY["assayers_eye"]
check("(the Broker's Seal is a haggler's 20, the Assayer's Eye a material eye's 40)",
      [(e.world, e.value) for e in (SEAL, EYE)] == [("haggler", 20), ("material_eye", 40)])


def perk(mid, value):
    return Passive(id=f"f975_{mid}", name=mid, description="d", tier=PowerTier.LIGHT, mechanic=mid, value=value)


def standing(rank="", barter=0, worn=(), **perks):
    """What the acting character holds: a guild rank, a barter running, legendary rings worn, and perks by their mechanic."""
    raw_sum.cache_clear()
    quoted_unit.cache_clear()
    me.guild_rank = rank
    c.passives[:] = BARE + [perk(k, v) for k, v in perks.items()]
    c.equipment.clear()
    c.equipment.update(WORN)
    for slot, effect in zip(("ring_1", "ring_2"), worn):
        c.equipment[slot] = items.make("ring", "legendary", 100).model_copy(update={"legendary_effect": effect})
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}


def lift_of(rate=1, rank="", barter=0, worn=(), haggler=0, veterans_eye=0, signature_work=0, **_):
    """This rate as these raise it for gear of one's own, by their words: a haggler's percent and a barter's are one sum, the rest multiply
    (in main's own order, so that a half rounds as it did there)."""
    return rate * (1 + (haggler + barter + (SEAL.value if "brokers_seal" in worn else 0)) / 100) * (1 + veterans_eye / 100) * (1 + signature_work / 100)


def on_main(item, buyer, held, n=1):
    """What main (before f970) paid for gear of one's own: its worth, at the buyer's rate, as these raise it."""
    return max(1, round(inv.unit_value(item) * n * lift_of(RATE[buyer.id], **held)))


@functools.cache                                 # emptied by standing(): what is held moves both sums
def raw_sum(material, units, buyer_id):
    buyer, raw = next(n for n in (smith, merchant) if n.id == buyer_id), items.make_raw(material)
    return ws.sell_total(raw, buyer, units) if ws.buys(buyer, inv.category(raw)) else 0


@functools.cache
def quoted_unit(material):
    raw = items.make_raw(material)
    quoted = ws.least_cost(raw)
    return inv.unit_value(raw) if quoted is None else quoted


def raw_total(item, buyer):
    """What this buyer pays for the piece's materials as they are (f970's rules); 0 when they do not buy them."""
    return raw_sum(item.material, crafting.units_for(items.base_of(item)), buyer.id)


def at_f971(item, buyer, held):
    """What the commit before f975 paid: the cap at what this character would be quoted for the material, and no lift."""
    return min(on_main(item, buyer, held), max(crafting.work_cost(item, quoted_unit(item.material), ws.least_fee(item)), raw_total(item, buyer)))


def piece(base, material, rarity):
    """One the maker made at skill 30, at this rarity, its source as crafting sets it."""
    rng = random.Random(1)
    return items.make(base, rarity, crafting.item_level(material, 30, rng), material=material, rng=rng).model_copy(update={"source": OWN})


def sells(name, item, buyer, want, **held):
    """This piece, with these held, sells for `want`; red where the commit before paid another sum."""
    standing(**held)
    before, got = at_f971(item, buyer, held), ws.sell_total(item, buyer)
    check(f"[{'pinned' if before == want else 'red'}] {name}, to the {buyer.role}: {want} (f971 {before}, main {on_main(item, buyer, held)})", got == want, got)
    standing()


# ---- a common bronze plate of one's own: 6 bars at the shop's 40 and the cheapest forge's 50 are 290
plate = piece("plate", "bronze", "common")
for who in (smith, merchant):                                          # the lift is over the buyer's own plain rate, so both pay the same
    sells("no perks", plate, who, 290)
    sells("haggler 20: 290 x 1.2", plate, who, 348, haggler=20)
    sells("the Broker's Seal: 290 x 1.2", plate, who, 348, worn=("brokers_seal",))
    sells("veteran's eye 30: 290 x 1.3", plate, who, 377, veterans_eye=30)
    sells("signature work 50: 290 x 1.5", plate, who, 435, signature_work=50)
    sells("a barter of 10: 290 x 1.1", plate, who, 319, barter=10)
    sells("haggler 20 and the Seal, one sum: 290 x 1.4", plate, who, 406, haggler=20, worn=("brokers_seal",))
    sells("haggler 20 and signature work 50: 290 x 1.2 x 1.5", plate, who, 522, haggler=20, signature_work=50)
    # haggler 20, the Seal 20 and a barter of 25 are 1.65;  x 1.3 x 1.5 = 3.2175;  x 290 = 933.1
    sells("all five", plate, who, 933, haggler=20, worn=("brokers_seal",), barter=25, veterans_eye=30, signature_work=50)
    # ---- what makes a thing cheaper to buy is no part of it
    sells("guild rank A alone", plate, who, 290, rank="A")
    sells("a quartermaster's friend 25", plate, who, 290, quartermasters_friend=25)
    sells("haggler 20 and rank A: the haggler's 20 alone", plate, who, 348, rank="A", haggler=20)
real = pulse.price_factor
for factor, what in ((0.3, "low"), (1.5, "high")):
    pulse.price_factor = lambda st, world, place, now, good="": factor
    try:
        check(f"(the town's {what} price moves the quote for a bar)", ws.price_of(40, smith) == round(40 * factor))
        check(f"[red] a town's {what} prices move nothing for one's own work: 290", ws.sell_total(plate, merchant) == 290, ws.sell_total(plate, merchant))
    finally:
        pulse.price_factor = real
check("[pinned] two alike at once are twice one", ws.sell_total(plate, merchant, 2) == 580)

# ---- each quality, by its multiplier: 1, 1, 3, 10
for rarity, times in zip(RARITIES, (1, 1, 3, 10)):
    sells(f"haggler 20, a {rarity} plate: 290 x {times} x 1.2", piece("plate", "bronze", rarity), merchant, 348 * times, haggler=20)

# ---- other kinds: ash is 176 a unit (no shop sells it), so a longbow is 4 x 176 + 20 = 724;  rawhide 46, so rare leather (6 x 46 + 20) x 10 = 2960
bow, coat, robe = piece("longbow", "ash", "common"), piece("leather", "rawhide", "rare"), piece("robe", "wool_linen", "common")
sells("an ash longbow, no perks", bow, merchant, 724)
sells("an ash longbow, haggler 20: 868.8", bow, merchant, 869, haggler=20)
sells("an ash longbow, signature work 50", bow, merchant, 1086, signature_work=50)
sells("an ash longbow, rank A", bow, merchant, 724, rank="A")
sells("a rare rawhide leather, no perks", coat, merchant, 2960)
sells("a rare rawhide leather, haggler 20", coat, merchant, 3552, haggler=20)
sells("a rare rawhide leather, veteran's eye 30", coat, merchant, 3848, veterans_eye=30)
held = dict(haggler=20, signature_work=50)
sells("a wool robe, worth less than went into it, sells as on main", robe, merchant, on_main(robe, merchant, held), **held)

# ---- the cap follows the rate itself, so a perk nobody has written yet is covered
plain = ws.sell_multiplier
ws.sell_multiplier = lambda item: plain(item) * 1.1
try:
    check("[red] a new perk of 10 on the sale raises the cap by 10: 319", ws.sell_total(plate, merchant) == 319, ws.sell_total(plate, merchant))
finally:
    del ws.sell_multiplier

# ---- what is not capped is not lifted
epic, loot = piece("plate", "bronze", "epic"), plate.model_copy(update={"source": ""})
held = dict(haggler=20, signature_work=50)
standing(**held)
check("[pinned] epic work of one's own has no cap, and sells as on main", ws.least_cost(epic) is None and ws.sell_total(epic, merchant) == on_main(epic, merchant, held),
      ws.sell_total(epic, merchant))
check("[pinned] a found plate sells as on main", ws.sell_total(loot, merchant) == on_main(loot, merchant, dict(haggler=20)), ws.sell_total(loot, merchant))
standing(rank="A", haggler=20, apothecary=50)
check("[pinned] a draught, which a shop sells, keeps its floor with the discounts counted: 150 less 40 in the hundred", ws.sell_total(inv.make_good("healing_draught"), merchant) == 90)
standing()

# ---- the acting character's perks, not another's
for theirs, ours, want in ((dict(haggler=20), {}, 348), (dict(signature_work=50), {}, 435), ({}, dict(haggler=20, signature_work=50), 290)):
    standing(**ours)
    other = simlib.stood_beside(ws, ws.acting, guild_rank="")
    other.character.passives[:] = BARE + [perk(k, v) for k, v in theirs.items()]
    try:
        got = ws.sell_total(plate, merchant)
        check(f"[{'red' if theirs else 'pinned'}] the acting character holds {theirs or 'nothing'}, the scene's player {ours or 'nothing'}: {want}", got == want, got)
    finally:
        del ws.player_of
standing()


# ---- made at Parth's forge, then sold: the row, the card, the click and the typed sale say one number
def made(**held):
    """A common bronze plate through the craft action, by a maker who holds these."""
    standing(**held)
    ws.pack.clear()
    ws.to_pack(items.make_raw("bronze").model_copy(update={"quantity": 6}))
    c.coins, c.crafting_skill = money.to_smallest(gold=5), 25                # 25, give or take 15: common work, whatever the die
    store.clear_question()
    ws.halted = False
    store.save_player(me)
    ledger.begin()
    shown.clear()
    ws.on_craft(A(kind="craft", item="bronze plate armor"), "I make bronze plate armor at the forge")
    if all(n.id != merchant.id for n in ws.present):                          # two hours on, the scene has read its people again
        ws.present.append(merchant)
    it, = ws.pack
    check("(made: common bronze plate of one's own work)", (it.base, it.material, it.rarity, it.source) == ("plate", "bronze", "common", OWN), (it, shown[-3:]))
    return it


for held, want in ((dict(rank="A", haggler=20), 348), (dict(signature_work=50, worn=("brokers_seal",)), 522)):
    it = made(**held)
    row = next(r for r in ws.shop_data()["sell"] if r["uid"] == it.uid)
    check(f"[red] {held}: the Sell row says {want}, to the merchant", (row["total"], row["buyer"]) == (want, merchant.id), (row["total"], row["buyer_name"]))
    sheet = ws.deal_sheet(ws.acting, [(it.uid, 1)], merchant)
    check("[red] ...the deal card's row and total the same", [r["total"] for r in sheet["rows"]] == [want] and sheet["total"] == want, sheet)
    coins = c.coins
    ws.play(f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}")
    check("[red] ...the row's click pays it", c.coins - coins == want and not ws.pack, (c.coins - coins, shown[-3:]))
    it = made(**held)
    coins = c.coins
    ws.on_sell(simlib.plain_reading(ws, A(kind="sell", item=items.display_name(it), count=1, target=merchant.id)), f"I sell the {items.display_name(it)}")
    check("[red] ...and so does the typed sale", c.coins - coins == want and not ws.pack, (c.coins - coins, shown[-3:]))

# ---- the law of it, over everything that can be made: (a) never more than main, (b) nothing held lowers it, (c) never under its materials
SETS = [dict(), dict(haggler=20), dict(rank="A"), dict(rank="A", haggler=20), dict(signature_work=50), dict(veterans_eye=30), dict(worn=("brokers_seal",)), dict(barter=25),
        dict(rank="A", haggler=20, worn=("brokers_seal",), barter=25, signature_work=50, veterans_eye=30),
        dict(haggler=20, material_eye=40, worn=("assayers_eye",)), dict(haggler=20, material_eye=40, worn=("assayers_eye",), barter=25),
        dict(rank="A", haggler=20, worn=("assayers_eye", "brokers_seal"), material_eye=40, barter=25, signature_work=50, veterans_eye=30)]
within = lambda a, b: all(set(v) <= set(b.get(k, ())) if k == "worn" else b.get(k) == v for k, v in a.items())
every = [piece(b.id, m.id, r) for b in crafting.CRAFTABLE for m in items.MATERIALS.values() if m.family == b.family for r in RARITIES]
plain_unit = {m: min([w.price for r in ws.world.roles.values() for w in r.sells if (w.kind, w.item) == ("material", m)], default=inv.unit_value(items.make_raw(m)))
              for m in items.MATERIALS}
at_cost = [crafting.work_cost(it, plain_unit[it.material], ws.least_fee(it)) for it in every]
paid, rows, up, down = {}, 0, 0, 0
over, under, off = [], [], []
for i, held in enumerate(SETS):
    standing(**held)
    for j, it in enumerate(every):
        for who in (smith, merchant):
            rows += 1
            now, main, bare, before = ws.sell_total(it, who), on_main(it, who, held), raw_total(it, who), at_f971(it, who, held)
            paid[i, j, who.id] = now
            up += now > before
            down += now < before
            if now > main:
                over.append((it.name, it.rarity, who.role, held, now, main))
            if now < min(main, bare):
                under.append((it.name, it.rarity, who.role, held, now, main, bare))
            cap = at_cost[j] * lift_of(**held)
            if abs(now - min(main, max(cap, bare))) > 0.51:               # a half may round either way
                off.append((it.name, it.rarity, who.role, held, now, cap, main))
standing()
pairs = [(a, b) for a in range(len(SETS)) for b in range(len(SETS)) if a != b and within(SETS[a], SETS[b])]
lowered = [(every[j].name, every[j].rarity, SETS[a], paid[a, j, w], SETS[b], paid[b, j, w])
           for a, b in pairs for j in range(len(every)) for w in RATE if paid[b, j, w] < paid[a, j, w]]
print(f"     swept {rows} rows ({len(every)} pieces, two buyers, {len(SETS)} sets held): {up} pay more than on f971, {down} pay less; {len(pairs)} pairs of sets compared")
check("[pinned] (a) no row pays more than main", not over, over[:4])
check("[red] (b) holding more never lowers a piece: every set against every set within it", not lowered, (len(lowered), lowered[:4]))
check("[pinned] (c) no row pays under the lower of main's price and its materials unworked", not under, under[:4])
check("[red] every row is the rule's own sum", not off, (len(off), off[:4]))
check("[red] the ruling raises some rows, and lowers none", up > 0 and down == 0, (up, down))

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
