"""(f973) A Sell row, in the window and in the terminal's listing, and a deal card's row say why its price is lower than the thing's worth would pay, in the owner's three approved lines, and says nothing
when the sale's rule lowered nothing: a thing a shop sells, a piece of one's own making, a piece made to order (scenes/shop_actions.py
sale_note). What a sale would pay by worth and rate alone is worked out here, and the kind from the thing itself, never asked of sale_note.
A deal keeps each row's line in its terms, beside the price it was worked out with, so that a card is drawn without pricing.
Each check is marked [red] (fails on the code before f973) or [pinned] (the same before and after).
Run: python tools/sim/sale_note_973_test.py"""
import os
import random
import re
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
from core.models import Passive, PowerTier
from engine import crafting, data_check, hygiene, inventory as inv, items, ledger, money, obligations, property as prop, pulse
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


SHOP, MINE, ORDER = "No more than it sells for.", "Priced by what went into it.", "No more than it cost to have made."
OWN, MARK = "your own work", "made to order"
g = simlib.campaign("sale_note_973", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
smith = next(n for n in ws.present if n.role == "smith")
merchant = next(n for n in ws.present if n.role == "farmer")             # a villager given the trade Parth lacks
merchant.role = "merchant"
for n in ws.present:
    simlib.view(n, ws.acting).met = True
    store.save_npc(n)
simlib.notes_seen(ws)
me = ws.player_of(ws.acting)
c = me.character
BARE = list(c.passives)
check("(Parth's prices are the list's: no town rise, no heat)", pulse.price_factor(store, ws.world, me.location, ws.minutes) == 1 and ws.heat_price() == 1)


def perks(**held):
    return BARE + [Passive(id=f"f973_{k}", name=k, description="d", tier=PowerTier.LIGHT, mechanic=k, value=v) for k, v in held.items()]


def standing(rank="", barter=0, **held):
    """What the acting character holds: a guild rank, a barter running, and perks by their mechanic."""
    me.guild_rank = rank
    c.passives[:] = perks(**held)
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}


def note(it, buyer, n=None):
    return ws.sale_note(it, buyer, n) if hasattr(ws, "sale_note") else ""


def unlowered(it, buyer, n=None):
    """What the sale would pay by the thing's worth and the buyer's rate alone."""
    return max(1, round(inv.unit_value(it) * (it.quantity if n is None else n) * ws.sell_rate(it, buyer)))


def made(base, rarity, material, source="", level=1):
    return items.make(base, rarity, level, material=material, rng=random.Random(1)).model_copy(update={"source": source})


def says(name, it, want, buyers=(merchant,), n=None):
    """The note of one sale, and that the price really was lowered, or was not, by this test's own sum."""
    for who in buyers:
        pays, was = ws.sell_total(it, who, n), unlowered(it, who, n)
        check(f"[{'red' if want else 'pinned'}] {name}, to the {who.role}: {want or 'no note'} ({was} by worth, pays {pays})",
              note(it, who, n) == want and (pays < was) == bool(want), (note(it, who, n), pays, was))


# ---- a thing a shop sells
TOP = dict(rank="A", haggler=20, apothecary=50)
BOTH = (smith, merchant)
iron, copper, draught = items.make_raw("iron"), items.make_raw("copper"), inv.make_good("healing_draught")
standing()
says("an iron bar", iron, SHOP, BOTH)
says("a copper bar, which no shop sells", copper, "", BOTH)
says("a draught with no perks", draught, "")
standing(**TOP)
says("a draught with haggler 20, rank A and apothecary 50", draught, SHOP)
standing()
says("a relic, valued at its dealer's price (f1080)", prop.relic_item("stoneheart_plate"), "")
standing(haggler=20, veterans_eye=30, fence_friend=50)
says("a relic where the perks would lift the sale past what it costs to buy", prop.relic_item("reapers_tally_ring"), SHOP)
standing()

# ---- one's own work, work made to order, and loot
says("one's own common bronze plate", made("plate", "common", "bronze", OWN), MINE)
says("one's own epic one, which has no cap", made("plate", "epic", "bronze", OWN), "")
says("one's own wool robe, its cap above what it sells for", made("robe", "common", "wool_linen", OWN, level=4), "")
says("an uncommon plate made to order", made("plate", "uncommon", "bronze", MARK), ORDER)
says("a common one, under its floor", made("plate", "common", "bronze", MARK), "")
says("a looted plate", made("plate", "uncommon", "bronze"), "")

# ---- a pile: its own price decides. With haggler 25 and apothecary 50 one draught comes to 112 either way, seven to 788 against 784
standing(haggler=25, apothecary=50)
says("one draught whose price rounds to the same", draught, "", n=1)
says("...seven of them, which do not", draught, SHOP, n=7)
says("...the pile's own count, when none is named", inv.make_good("healing_draught", 7), SHOP)
standing()

# ---- the Sell row carries the line, for the buyer and the count it names
MIXED = [(items.make_raw("iron").model_copy(update={"quantity": 3}), SHOP), (copper, ""), (made("plate", "common", "bronze", OWN), MINE),
         (made("plate", "uncommon", "bronze", MARK), ORDER), (made("plate", "uncommon", "bronze"), "")]
ws.pack.clear()
want = {}
for it, line in MIXED:
    had = {i.uid for i in ws.pack}
    ws.to_pack(it)
    want[next(i.uid for i in ws.pack if i.uid not in had)] = line
store.save_player(me)
ledger.begin()
rows = {r["uid"]: r for r in ws.shop_data()["sell"]}
check("(the pane has a row for each of the five, all to the merchant)", len(want) == 5 and set(rows) == set(want) and {r["buyer"] for r in rows.values()} == {merchant.id}, rows)
for it in ws.pack:
    row = rows.get(it.uid, {})
    check(f"[red] the Sell row of {row.get('name')} carries {want.get(it.uid) or 'an empty note'}", row.get("note") == want.get(it.uid), row)
    check("[pinned] ...and its price is the sale's", row.get("total") == ws.sell_total(it, merchant), row)


# ---- the deal card and the terminal's listing
class Device(console.Channel):
    """What a player's screen gets: the panels a window is handed, or the text a terminal prints."""

    def __init__(self, drawn):
        self.drawn, self.panels, self.text = drawn, [], []

    def write(self, text, end="\n"):
        self.text.append(text + end)

    def panel(self, name, data):
        self.panels.append((name, data))
        return self.drawn


def shop(line="#shop"):
    """The shop's data as the window is handed it when the line is played, and the listing the terminal prints for #shop."""
    window, terminal = Device(True), Device(False)
    with console.use(window):
        ws.play(line)
    with console.use(terminal):
        ws.play("#shop")
    return next((d for n, d in reversed(window.panels) if n == "shop"), {"sell": [], "deal": []}), "".join(terminal.text)


def deal():
    return next(iter(obligations.open_ones(store, "deal", who=ws.acting)), None)


# five draughts (a stack) are held to what they cost and one is not; copper and the found dagger never are
standing(haggler=25, apothecary=50)
ws.pack.clear()
GOODS = [(items.make_raw("iron").model_copy(update={"quantity": 3}), SHOP), (copper, ""), (inv.make_good("healing_draught", 5), SHOP),
         (made("plate", "common", "bronze", OWN), MINE), (made("longsword", "uncommon", "bronze", MARK), ORDER), (made("dagger", "uncommon", "bronze"), "")]
for it, _ in GOODS:
    ws.to_pack(it)
LINES = dict(zip([i.uid for i in ws.pack], [line for _, line in GOODS]))
store.save_player(me)
ledger.begin()
check("(the six goods are six lots)", len(LINES) == 6, ws.pack)
stub.plan = [{"kind": "sell", "item": items.display_name(i), "count": i.quantity, "target": merchant.id} for i in ws.pack]
ws.play(f"I sell the three raw iron, the raw copper, the five healing draughts, the bronze plate armor, the bronze longsword and the bronze dagger to {merchant.name}.")
stub.plan = None
data, listing = shop()
sells, cards = {r["uid"]: r for r in data["sell"]}, data["deal"]
got = {l["uid"]: r for card in cards for r in card["rows"] for l in r["lots"]}
check("(a typed sale of all six is one card of six rows)", len(cards) == 1 and set(got) == set(LINES) and len(cards[0]["rows"]) == 6, cards)
for it in ws.pack:
    row, line = got.get(it.uid, {}), LINES[it.uid]
    check(f"[red] on a deal of mixed goods, {row.get('name')}: {line or 'no note'}, as its Sell row says", (row.get("note"), sells[it.uid].get("note")) == (line, line)
          and row.get("total") == sells[it.uid]["total"], (row, sells[it.uid]))
check("[pinned] ...the card's own hint holds none of the lines", cards and cards[0]["note"] and not any(x in cards[0]["note"] for x in (SHOP, MINE, ORDER)), cards and cards[0]["note"])

for it in ws.pack:
    row, line = sells[it.uid], LINES[it.uid]
    want = f"  {row['name']}: {row['total_text']} (from {row['buyer_name']})" + (f". {line}" if line else "")
    check(f"[{'red' if line else 'pinned'}] the terminal's listing: {want.strip()}", want in listing.splitlines() or f"[{want}]" in listing.splitlines(), listing)

# ---- a deal changed, and drawn again: the line follows its price
drink = next(i for i in ws.pack if i.good == "healing_draught")
kept = lambda: next((r for r in deal().data["terms"]["rows"] if drink.uid in r["uids"]), {})
row_of = lambda data: next((r for r in data["deal"][0]["rows"] if r["lots"][0]["uid"] == drink.uid), {}) if data["deal"] else {}
if deal() is not None:
    for qty, line in ((1, ""), (5, SHOP)):
        data, _ = shop(f"#deal change {deal().ref} {drink.uid} {qty}")
        row = row_of(data)
        check(f"[red] the draughts' row changed to {qty}: {line or 'no note'}, on the card and as kept", (row.get("note"), kept().get("note")) == (line, line)
              and row["total"] == ws.sell_total(drink, merchant, qty), (row, kept()))
    before = deal().model_dump_json()
    ws.sell_total, real = (lambda *a, **k: 1 / 0), ws.sell_total
    try:
        cards = ws.deal_cards(ws.acting)
    finally:
        del ws.sell_total
    check("[pinned] a card drawn prices nothing and changes nothing kept", cards and deal().model_dump_json() == before)
    old = deal()
    for r in old.data["terms"]["rows"]:
        r.pop("note", None)
    store.save_entity(old)
    cards = ws.deal_cards(ws.acting)
    check("[red] a deal made before this draws, with no note", [r.get("note") for r in cards[0]["rows"]] == [""] * 6, cards)
    coins, total = c.coins, old.data["terms"]["total"]
    ws.play(f"#deal settle {old.ref} " + " ".join(f"{x['uid']}:{x['qty']}" for x in old.data["terms"]["lots"]) + f" {total}")
    c = (me := ws.player_of(ws.acting)).character
    check("[pinned] ...and settles at its price: the missing line does not make it look changed", c.coins - coins == total and not ws.pack and deal() is None, (c.coins - coins, total))
standing()

# ---- the window's page. No browser runs here: this reads the source alone, and proves only that renderShop has the lines that put a
# row's note in its info box, not how it looks
js = Path("ui/gui/web/game_panes.js").read_text(encoding="utf-8")
body = re.search(r"^function renderShop\(.*?(?=^function |^// -----)", js, re.S | re.M).group(0)
card, rest = body.split("for (const s of d.sellers)")
wares, sell = rest.split("SELL FROM YOUR PACK")
DRAWN = 'if ({0}.note) info.appendChild(el("div", "{1}", {0}.note));'
check("(the page draws a Buy row's note, as a warning)", DRAWN.format("w", "warn") in wares)
check("[red] the page's source draws a Sell row's note, as a detail line and no warning", DRAWN.format("x", "dt") in sell)
check("[red] ...and a deal row's, inside the card's rows", DRAWN.format("r", "dt") in card.partition("for (const r of c.rows)")[2].partition("c.text")[0])

# ---- the acting character's perks decide it, not the scene's player's
for theirs, ours, line in ((TOP, {}, SHOP), ({}, TOP, "")):
    standing(**ours)
    other = simlib.stood_beside(ws, ws.acting, guild_rank=theirs.get("rank", ""))
    other.character.passives[:] = perks(**{k: v for k, v in theirs.items() if k != "rank"})
    try:
        got = note(draught, merchant), ws.sell_total(draught, merchant)
        check(f"[{'red' if line else 'pinned'}] the acting character holds {theirs or 'nothing'}, the scene's player {ours or 'nothing'}: {line or 'no note'}", got[0] == line, got)
    finally:
        del ws.player_of
standing()

# ---- over everything: a note exactly when the price was lowered, and the line of its kind
sold = {w.item for r in ws.world.roles.values() for w in r.sells if w.kind in ("material", "item")}
GEAR = [made(b.id, r, m.id, source, m.levels[0]) for b in crafting.CRAFTABLE for m in items.MATERIALS.values() if m.family == b.family
        for r in items.RULES["rarities"] for source in ("", OWN, MARK)]
EVERY = [(it, SHOP if it.material in sold else "") for it in map(items.make_raw, items.MATERIALS)] + \
        [(it, SHOP if it.good in sold else "") for it in map(inv.make_good, inv.GOODS)] + \
        [(prop.relic_item(r), SHOP) for r in prop.RELICS] + [(it, {OWN: MINE, MARK: ORDER}.get(it.source, "")) for it in GEAR]
swept, off, seen = 0, [], {}
for held in ({}, TOP, dict(rank="A", haggler=40, barter=25, material_eye=40, veterans_eye=30, signature_work=50, apothecary=50, quartermasters_friend=25)):
    standing(**held)
    for it, line in EVERY:
        for who in BOTH:
            for n in ((1, 7) if inv.stack_size(it) > 1 else (1,)):
                swept += 1
                lowered = ws.sell_total(it, who, n) < unlowered(it, who, n)
                got = note(it, who, n)
                seen[got] = seen.get(got, 0) + 1
                if bool(got) != lowered or got not in ("", line):
                    off.append((it.name, it.rarity, it.source, who.role, n, got, lowered, line))
standing()
print(f"     swept {swept} rows ({len(EVERY)} things, two buyers, one and what stacks by seven too, three sets held): {seen}")
check("[red] a note is there exactly when the rule lowered the price, in the line of its kind", not off, (len(off), off[:3]))
check("[red] ...each of the three lines among them, and nothing else", set(seen) == {"", SHOP, MINE, ORDER}, seen)
check("[pinned] no dash in a line, and the page's gate leaves each as written", not any(data_check.DASHED.search(s) or hygiene.clean(s) != s for s in (SHOP, MINE, ORDER)))

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
