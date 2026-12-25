"""(f971) A piece of the player's own making sells for no more than went into it, by its quality; its bare materials are never worth more.
Before this a bronze plate made from 240 of bronze at a forge that asks 50 sold for thousands.
The rule (scenes/shop_actions.py sell_total): own work from crude to rare pays the lower of what it paid before and the higher of
  its cost floor (least_cost): (units x the material's cost + the lowest fee an authored place asks for the station) x the rarity's
  price multiplier, never under 1; and its materials' floor: what this buyer pays today for the same materials unworked.
Epic work, loot and shop gear sell as they did.
Each check is marked [red] (fails on the code before f971) or [pinned] (the same before and after).
Run: python tools/sim/own_work_floor_971_test.py"""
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
from engine import crafting, inventory as inv, items, ledger, money, streams
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


g = simlib.campaign("own_work_floor_971", cls="warrior", seed=7, minutes=1500, location="parth")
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


def perk(mid, value):
    return Passive(id=f"f971_{mid}", name=mid, description="d", tier=PowerTier.LIGHT, mechanic=mid, value=value)


def ring(effect):
    return items.make("ring", "legendary", 100).model_copy(update={"legendary_effect": effect})


def standing(rank="", barter=0, worn=(), **perks):
    """What the acting character holds: a guild rank, a barter running, legendary jewels worn, and perks by their mechanic."""
    me.guild_rank = rank
    c.passives[:] = BARE + [perk(k, v) for k, v in perks.items()]
    c.equipment.clear()
    c.equipment.update(WORN)
    for slot, effect in zip(("ring_1", "ring_2"), worn):
        c.equipment[slot] = ring(effect)
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}


def piece(base, material, rarity, own=True):
    """One the maker made at skill 30, at this rarity: its source as crafting sets it, or loot with none."""
    rng = random.Random(1)
    it = items.make(base, rarity, crafting.item_level(material, 30, rng), material=material, rng=rng)
    return it.model_copy(update={"source": OWN if own else ""})


def as_f970(item, buyer, n=1):
    """What this sale paid on the commit before f971: gear has no fixed price, so its value at the buyer's rate and nothing else."""
    return max(1, round(ws.sale_value(item) * n * ws.sell_rate(item, buyer)))


def unworked(item, buyer):
    """What this buyer pays for the piece's materials as they are (f970's rules, which f971 leaves alone); 0 when they do not buy them."""
    raw = items.make_raw(item.material)
    return ws.sell_total(raw, buyer, crafting.units_for(items.base_of(item))) if ws.buys(buyer, inv.category(raw)) else 0


def sold_at(name, item, buyer, want):
    before, got = as_f970(item, buyer), ws.sell_total(item, buyer)
    mark = "red" if before > want else "pinned"
    check(f"[{mark}] {name}, {item.rarity}, to the {buyer.role}: {min(before, want)} (before {before})", got == min(before, want), got)


# ---- the case that found it, two more of its metal, each with its own units: (units x 40 + 50) x 1, 1, 3, 10
standing()
for base, units in (("plate", 6), ("warplate", 6), ("longsword", 3)):
    check(f"(a {base} takes {units})", crafting.units_for(items.CATALOG[base]) == units)
    for rarity, times in zip(RARITIES, (1, 1, 3, 10)):
        for buyer in (smith, merchant):
            sold_at(f"a bronze {base}", piece(base, "bronze", rarity), buyer, (units * 40 + 50) * times)
two = piece("plate", "bronze", "common")
check("[red] two alike at once are twice one", ws.sell_total(two, merchant, 2) == 2 * 290, ws.sell_total(two, merchant, 2))

# ---- wood, hide and cloth, which no trade sells: each unit at its formula price, 5 x (the middle of its levels) ^ 1.3
# ash    levels 1 to 30: 5 x 15.5 ^ 1.3 = 176;  longbow 4 x 176 + 20 = 724    (workbenches ask 20 and 40)
# rawhide levels 1 to 10: 5 x 5.5 ^ 1.3 = 46;   leather 6 x 46 + 20 = 296     (the one tanning rack asks 20)
# wool   levels 1 to 15: 5 x 8 ^ 1.3 = 75;      robe    6 x 75 + 20 = 470     (the one loom asks 20): the robe is worth less than that
for base, material, cost in (("longbow", "ash", 724), ("leather", "rawhide", 296), ("robe", "wool_linen", 470)):
    for rarity, times in (("common", 1), ("uncommon", 3)):
        sold_at(f"a {base} of {material}", piece(base, material, rarity), merchant, cost * times)
        check(f"[red] ...its floor {cost * times}", ws.least_cost(piece(base, material, rarity)) == cost * times, ws.least_cost(piece(base, material, rarity)))

# ---- a metal no shop sells: steel, levels 40 to 120: 5 x 80 ^ 1.3 = 1489;  plate 6 x 1489 + 50 = 8984
sold_at("a steel plate", piece("plate", "steel", "common"), merchant, 8984)

# ---- what has no floor
it = piece("plate", "bronze", "epic")
check("[pinned] epic work of one's own sells as it did, with no floor", ws.sell_total(it, smith) == as_f970(it, smith) and ws.least_cost(it) is None,
      (ws.sell_total(it, smith), as_f970(it, smith)))
for rarity in (*RARITIES, "epic"):
    it = piece("plate", "bronze", rarity, own=False)
    check(f"[pinned] a {rarity} plate not of one's own making sells as it did", ws.sell_total(it, smith) == as_f970(it, smith) and ws.least_cost(it) is None)

# ---- standing discounts make the bars cheaper: 40 less 40 in the hundred is 24;  6 x 24 + 50 = 194
standing(rank="A", haggler=20)
sold_at("with haggler 20 and rank A, a bronze plate", piece("plate", "bronze", "common"), merchant, 194)
standing(rank="A", haggler=20, barter=25)
sold_at("...and a barter running moves no cost floor: a bronze plate", piece("plate", "bronze", "common"), merchant, 194)

# ---- open for the owner: the perk does nothing on a capped piece
for rarity, floor in zip(RARITIES, (290, 290, 870, 2900)):
    it = piece("plate", "bronze", rarity)
    standing()
    plain = as_f970(it, merchant)
    standing(signature_work=50)
    check(f"(the perk raised a {rarity} plate before f971)", as_f970(it, merchant) > plain)
    check(f"[red] OPEN FOR THE OWNER: the signature work perk does nothing on a capped piece: a {rarity} plate is {floor} with it",
          ws.sell_total(it, merchant) == floor, ws.sell_total(it, merchant))
it = piece("plate", "bronze", "epic")
check("[pinned] ...and still raises epic work", ws.sell_total(it, merchant) == as_f970(it, merchant))

# ---- open for the owner as well: two more perks whose words a capped piece does not keep
it = piece("plate", "bronze", "common")
standing(veterans_eye=30)
check("[red] OPEN FOR THE OWNER: 'weapons and armor sell for more' (veterans_eye) does nothing on a capped piece: 290 with it",
      ws.sell_total(it, merchant) == 290, ws.sell_total(it, merchant))
standing(haggler=20)
check("[red] OPEN FOR THE OWNER: 'better prices, buying and selling' (haggler) LOWERS a capped piece: 242 with it, 290 without",
      ws.sell_total(it, merchant) == 242, ws.sell_total(it, merchant))
standing()

# ---- the materials' floor: raw goods at more than their formula price (a late character), where the cost floor alone would pay less
EYES = dict(haggler=20, material_eye=40, worn=("assayers_eye",))
for barter in (0, 25):
    standing(barter=barter, **EYES)
    said = f"haggler 20, material eye 40, the Assayer's Eye, barter {barter}"
    it = piece("plate", "steel", "common")
    bars = unworked(it, merchant)
    check(f"({said}: the six bars unworked fetch {bars}, {'over' if barter else 'under'} the 8984 of the cost floor)", (bars > 8984) == bool(barter), bars)
    sold_at(f"{said}: a steel plate", it, merchant, max(8984, bars))
    check("[pinned] ...and never less than its bars", ws.sell_total(it, merchant) >= bars, (ws.sell_total(it, merchant), bars))
    check("(the smith buys metal, and pays less for the bars than the cost floor)", 0 < unworked(it, smith) < 8984, unworked(it, smith))
    sold_at(f"{said}: a steel plate", it, smith, 8984)
    for rarity, times in (("uncommon", 3), ("rare", 10)):
        it = piece("plate", "steel", rarity)
        check(f"(the bars are under the {rarity} plate's cost floor)", unworked(it, merchant) < 8984 * times)
        sold_at(f"{said}: a steel plate", it, merchant, 8984 * times)
standing(haggler=100, material_eye=200)                                  # beyond any the game gives, so that a smith's rate for raw goods passes 1
bow, plate = piece("longbow", "ash", "common"), piece("plate", "steel", "common")
check("(at such a rate the smith pays more for steel than its cost)", unworked(plate, smith) > 6 * 1489)
sold_at("...the smith's steel plate", plate, smith, unworked(plate, smith))
check("(the smith buys no wood)", not ws.buys(smith, "wood"))
sold_at("...a bow, whose wood the smith would not buy, has the cost floor alone", bow, smith, 724)

# ---- the acting character's discounts decide the floor, not another's
for theirs, ours, want in ((dict(haggler=20), {}, 242), ({}, dict(haggler=20), 290)):    # 40 less 20 in the hundred is 32;  6 x 32 + 50 = 242
    standing(**ours)
    other = simlib.stood_beside(ws, ws.acting, guild_rank="")
    other.character.passives[:] = BARE + [perk(k, v) for k, v in theirs.items()]
    try:
        got = ws.sell_total(piece("plate", "bronze", "common"), merchant)
        check(f"[red] the acting character holds {theirs or 'nothing'}, the scene's player {ours or 'nothing'}: {want}", got == want, got)
    finally:
        del ws.player_of
standing()

# ---- a workshop at home is free, and is not a fee anyone charges
from engine import property as prop
me.homes["highmarch" if "highmarch" in prop.P["homes"] else next(iter(prop.P["homes"]))] = {"upgrades": ["workshop"]}
prop.register(ws.world, me)
check("(the character's own free forge is on the map)", any(p.stations.get("forge", {}).get("fee") == 0 for p in ws.world.places.values()))
check("[red] with a free forge at home the fee counted is still 50", ws.sell_total(piece("plate", "bronze", "common"), merchant) == 290)
me.homes.clear()

# ---- a price is only read: no id is drawn, no barter spent
standing(barter=15)
state = streams.current().get("ids").getstate()
ws.sell_total(plate, merchant)
check("[pinned] pricing one's own work draws no id and spends no barter", streams.current().get("ids").getstate() == state and ws.barter_pct() == 15)
standing()


# ---- made by the player's own hands at Parth's forge, then sold: the row, the card, the click and the typed sale say one number
def made():
    """A bronze plate through the craft action: six bars and the fee of 50 gone."""
    ws.pack.clear()
    ws.to_pack(items.make_raw("bronze").model_copy(update={"quantity": 6}))
    c.coins, c.crafting_skill = money.to_smallest(gold=5), 25                # 25, give or take 15: common work, whatever the die
    store.clear_question()
    ws.halted = False
    store.save_player(me)
    ledger.begin()
    shown.clear()
    coins = c.coins
    ws.on_craft(A(kind="craft", item="bronze plate armor"), "I make bronze plate armor at the forge")
    if all(n.id != merchant.id for n in ws.present):                          # two hours on, the scene has read its people again
        ws.present.append(merchant)
    it, = ws.pack
    check("(made: common bronze plate of one's own work, the fee paid)", (it.base, it.material, it.rarity, it.source, coins - c.coins) == ("plate", "bronze", "common", OWN, 50),
          (it, coins - c.coins, shown[-3:]))
    return it


it = made()
row = next(r for r in ws.shop_data()["sell"] if r["uid"] == it.uid)
check("[red] the Sell row says 290, to the merchant", (row["total"], row["buyer"]) == (290, merchant.id), (row["total"], row["buyer_name"]))
sheet = ws.deal_sheet(ws.acting, [(it.uid, 1)], merchant)
check("[red] ...the deal card's row and total the same", [r["total"] for r in sheet["rows"]] == [290] and sheet["total"] == 290, sheet)
coins = c.coins
ws.play(f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}")
check("[red] ...the row's click pays it", c.coins - coins == 290 and not ws.pack, (c.coins - coins, shown[-3:]))
it = made()
coins = c.coins
ws.on_sell(simlib.plain_reading(ws, A(kind="sell", item=items.display_name(it), count=1, target=merchant.id)), f"I sell the {items.display_name(it)}")
check("[red] ...and so does the typed sale", c.coins - coins == 290 and not ws.pack, (c.coins - coins, shown[-3:]))

# ---- the law of it, over everything that can be made
SETS = (dict(), dict(rank="A", haggler=20), dict(haggler=20, material_eye=40), dict(haggler=20, material_eye=40, barter=25), EYES, dict(barter=25, **EYES),
        dict(haggler=20, material_eye=40, worn=("assayers_eye", "brokers_seal")), dict(haggler=20, material_eye=40, barter=25, worn=("assayers_eye", "brokers_seal")),
        dict(rank="A", haggler=20, signature_work=50, veterans_eye=30))
every = [(piece(b.id, m.id, r), piece(b.id, m.id, r, own=False)) for b in crafting.CRAFTABLE for m in items.MATERIALS.values() if m.family == b.family for r in RARITIES]
rows, held, more, less, loot, shop = 0, 0, [], [], [], []
for perks in SETS:
    standing(**perks)
    raws = {(m, n, who.id): ws.sell_total(items.make_raw(m), who, n) if ws.buys(who, items.MATERIALS[m].family) else 0
            for m in {o.material for o, _ in every} for n in set(crafting.RULES["units"].values()) for who in (smith, merchant)}
    for own, found in every:
        units = crafting.units_for(items.base_of(own))
        for who in (smith, merchant):
            rows += 2
            now, before, bare = ws.sell_total(own, who), as_f970(own, who), raws[own.material, units, who.id]
            held += now < before
            if now > before:
                more.append((own.name, who.role, perks, now, before))
            if now < min(before, bare):                                  # a piece worth less than its materials paid less before, and still does
                less.append((own.name, who.role, perks, now, bare))
            if ws.sell_total(found, who) != as_f970(found, who):
                loot.append((found.name, who.role, perks))
            if own.material in ("bronze", "iron") and bare > (ws.least_cost(own) or bare):
                shop.append((own.name, who.role, perks, bare, ws.least_cost(own)))
standing()
print(f"     swept {rows} rows ({len(every)} pieces of one's own and as many found, two buyers, {len(SETS)} sets of perks); {held} pay less than before")
check("[pinned] no row pays more than before", not more, more[:4])
check("[pinned] no piece of one's own pays under its materials unworked, nor under what it paid before if that was the lower", not less, less[:4])
check("[pinned] every found piece pays what it did", not loot, loot[:4])
check("[red] pieces of one's own are held down in the sweep", held > 0, held)
check("[pinned] in bronze and iron, which trades sell, the materials never pass the cost floor", not shop, shop[:4])

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
