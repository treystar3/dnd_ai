"""(f1232) What a thing in a bag is shown to be worth follows the sale's rule, before any perks.
Before this an iron bar that sells for 27 to 36 showed 416, and a common bronze plate of one's own that sells for 290 showed thousands.
The rule (scenes/shop_actions.py shown_worth): a material a trade sells shows its lowest shop price, a relic no more than its dealer's
price; a piece of one's own from crude to rare no more than what went into it by its quality; a piece made to order no more than the order
would cost anyone with no perk and no discount; everything else its value, as before.
Every number is read off the real displays: the pane's rows as the window is handed them, and the console listing's own text.
Each check is marked [red] (fails on the code before f1232) or [pinned] (the same before and after).
Run: python tools/sim/shown_worth_1232_test.py"""
import os
import random
import re
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
simlib.install(simlib.Stub("warrior", 7))
import config
from core.models import Passive, PowerTier
from engine import crafting, inventory as inv, items, money, property as prop, pulse
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


g = simlib.campaign("shown_worth_1232", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
merchant = next(n for n in ws.present if n.role == "farmer")           # a villager given the trade Parth lacks
merchant.role = "merchant"
for n in ws.present:
    simlib.view(n, ws.acting).met = True
    store.save_npc(n)
simlib.notes_seen(ws)
me = ws.player_of(ws.acting)
BARE = list(me.character.passives)


def standing(rank="", barter=0, **perks):
    """What the acting character holds: a guild rank, a barter running, and perks by their mechanic."""
    me.guild_rank = rank
    me.character.passives[:] = BARE + [Passive(id=f"f1232_{k}", name=k, description="d", tier=PowerTier.LIGHT, mechanic=k, value=v) for k, v in perks.items()]
    ws.fld.pop("barter", None)
    if barter:
        ws.fld["barter"] = {"pct": barter, "until": ws.minutes + 600}
    store.save_player(me)


def piece(base, material, rarity, source="your own work"):
    rng = random.Random(1)
    return items.make(base, rarity, crafting.item_level(material, 30, rng), material=material, rng=rng).model_copy(update={"source": source})


class Device(console.Channel):
    """What a player's screen gets: the panels a window is handed, or the text a terminal prints."""
    drawn = True

    def __init__(self):
        self.panels, self.text = [], []

    def write(self, text, end="\n"):
        self.text.append(text + end)

    def panel(self, name, data):
        self.panels.append((name, data))
        return self.drawn


def window(line, name="inventory", scene=None, device=None):
    """What the window is handed for this pane when the line is played: the last panel's data."""
    device = device or Device()
    device.drawn = True
    device.panels.clear()
    with console.use(device):
        (scene or ws).play(line)
    return next((data for n, data in reversed(device.panels) if n == name), {"items": []})


def terminal(line, scene=None, device=None):
    """The worths the console's listing prints when the line is played, in the pack's order, as printed."""
    device = device or Device()
    device.drawn = False
    device.text.clear()
    with console.use(device):
        (scene or ws).play(line)
    return re.findall(r"^ +\d+\. .* · worth (.+?)(?: each)?$", "".join(device.text), re.M)


def values(data):
    return [r["value"] for r in data["items"]]


def bag(*things):
    me.character.inventory[:] = things
    store.save_player(me)


def shows(tag, name, item, want):
    """This thing, alone in the pack, shows `want` in the pane and in the listing."""
    bag(item)
    got = values(window("#inventory")), terminal("#inventory")
    check(f"[{tag}] {name} shows {want:,} in the pane and in the listing", got == ([money.short(want)], [money.fmt(want)]), (got, inv.unit_value(item)))


own_plate = lambda rarity: piece("plate", "bronze", rarity)

# ---- materials: the shop's price where a trade sells one, else its value
shows("red", "an iron bar", items.make_raw("iron"), 90)
shows("red", "a bronze bar", items.make_raw("bronze"), 40)
shows("red", "a stack of four iron bars, each,", items.make_raw("iron").model_copy(update={"quantity": 4}), 90)
shows("pinned", "a copper bar, which no trade sells,", items.make_raw("copper"), inv.unit_value(items.make_raw("copper")))
sold = {}
for r in ws.world.roles.values():
    for w in r.sells:
        if w.kind == "material":
            sold[w.item] = min(w.price, sold.get(w.item, w.price))
bag(*[items.make_raw(m) for m in items.MATERIALS])
want = [money.short(min(sold.get(m, 10 ** 12), inv.unit_value(items.make_raw(m)))) for m in items.MATERIALS]
got = values(window("#inventory"))
check(f"[red] all {len(want)} materials, whatever they are: the lowest shop price of the {len(sold)} a trade sells, the value of the rest", got == want,
      [(m, a, b) for m, a, b in zip(items.MATERIALS, got, want) if a != b])

# ---- a piece of one's own: what went into it, by its quality, and never more than its value
shows("red", "a crude bronze plate of one's own", own_plate("crude"), 290)
shows("red", "a common one", own_plate("common"), 290)
shows("red", "an uncommon one", own_plate("uncommon"), 870)
shows("red", "a rare one", own_plate("rare"), 2_900)
shows("pinned", "an epic one, at its value,", own_plate("epic"), inv.unit_value(own_plate("epic")))
shows("red", "a common ash longbow of one's own", piece("longbow", "ash", "common"), 724)
robe = piece("robe", "wool_linen", "common")
check("(a wool robe is worth less than what went into it)", inv.unit_value(robe) < ws.least_cost(robe), (inv.unit_value(robe), ws.least_cost(robe)))
shows("pinned", "a wool robe of one's own, at its value,", robe, inv.unit_value(robe))

# ---- everything else: its value, as before
looted, ordered = piece("plate", "bronze", "common", ""), piece("plate", "bronze", "common", "made to order")
shows("pinned", "a looted bronze plate", looted, inv.unit_value(looted))
shows("red", "a bronze plate made to order", ordered, 12_640)     # level 4: half of 24,800, and six bars at 40
shows("pinned", "a healing draught", inv.make_good("healing_draught"), inv.GOODS["healing_draught"].price)

# ---- a relic: no more than its dealer asks
shows("red", "calderaplate, worth 396,000,000 and sold by its dealer for 20,000,000,", prop.relic_item("calderaplate"), 20_000_000)
shows("red", "stoneheart_plate, worth 267,200,000 and sold for 8,500,000,", prop.relic_item("stoneheart_plate"), 8_500_000)
shows("pinned", "tidemages_robe, worth less than its dealer's 6,200,000,", prop.relic_item("tidemages_robe"), 1_173_600)

# ---- a mixed pack: the pane and the listing agree on every thing, whatever is held
MIXED = {"iron bar": items.make_raw("iron"), "bronze bar": items.make_raw("bronze"), "copper bar": items.make_raw("copper"),
         "own common bronze plate": own_plate("common"), "own rare bronze plate": own_plate("rare"), "own epic bronze plate": own_plate("epic"),
         "own wool robe": robe, "looted bronze plate": looted, "ordered bronze plate": ordered,
         "healing draught": inv.make_good("healing_draught", 3), "calderaplate": prop.relic_item("calderaplate")}
CHANGED = {"iron bar": 90, "bronze bar": 40, "own common bronze plate": 290, "own rare bronze plate": 2_900, "calderaplate": 20_000_000,
           "ordered bronze plate": 12_640}
WORTH = [CHANGED.get(k, inv.unit_value(it)) for k, it in MIXED.items()]
SHORT, FULL = [money.short(w) for w in WORTH], [money.fmt(w) for w in WORTH]
bag(*MIXED.values())
pane, text = values(window("#inventory")), terminal("#inventory")
check("[red] a mixed pack shows the rule's number for every thing, the same in the pane and the listing", (pane, text) == (SHORT, FULL), (pane, text))
plain = pane, text
for held in (dict(haggler=20), dict(rank="A"), dict(signature_work=50), dict(veterans_eye=30), dict(barter=25), dict(material_eye=40), dict(quartermasters_friend=25),
             dict(rank="A", haggler=20, signature_work=50, veterans_eye=30, barter=25)):
    standing(**held)
    got = values(window("#inventory")), terminal("#inventory")
    check(f"[pinned] holding {held} changes no number shown", got == plain, got)
standing()

# ---- every other way to the displays
check("[red] the pack drawn again after a Use click on a lot that is gone", values(window(f"#useitem @lot {ws.acting} gone")) == SHORT)
check("[red] ...and its listing", terminal(f"#useitem @lot {ws.acting} gone") == FULL)
config.PACK_OBSERVATION = True                                          # (c190) its switch: the typed look is off without it
got = values(window("What am I carrying?"))
check("[red] a typed look into one's own pack (c190): the pane", got == SHORT, got)
got = terminal("What am I carrying?")
check("[red] ...and the listing", got == FULL, got)
me.stash[:] = MIXED.values()
bag()
got = values(window("#stash", "stash"))
me.stash.clear()
check("[red] the item box's pane shows what the pack's does", got == SHORT, got)
bag(inv.make_good("bandage", 2), *MIXED.values())
got = values(window("#useitem bandage"))[-len(SHORT):]
check("[red] the pack drawn again after a Use click", got == SHORT, got)
check("[pinned] a caller that hands no worth shows each thing's value", [r["value"] for r in console.item_rows(list(MIXED.values()))]
      == [money.short(inv.unit_value(it)) for it in MIXED.values()])

# ---- a second character, in a scene of their own, who holds every perk: the same numbers
bag(*MIXED.values())
state = simlib.copy_for_guest(me, "bex")
state.guild_rank = "A"
state.character.passives[:] = BARE + [Passive(id=f"f1232_{k}", name=k, description="d", tier=PowerTier.LIGHT, mechanic=k, value=v)
                                      for k, v in dict(haggler=20, signature_work=50, veterans_eye=30).items()]
store.save_player(state, "bex")
screen = Device()                                                       # a character's scene keeps the screen it was opened on
with console.use(screen):
    theirs = g.session.scene(g.catalog, state)
seen = window("#inventory", scene=theirs, device=screen)
check("[red] a second character sees the same numbers in the pane", (seen.get("actor"), values(seen)) == ("bex", SHORT), seen)
got = terminal("#inventory", scene=theirs, device=screen)
check("[red] ...and in the listing", got == FULL, got)

# ---- a piece made to order: no more than the order would cost anyone, at every rarity
def made(base, material, rarity, level):
    return piece(base, material, rarity, inv.MADE_TO_ORDER).model_copy(update={"item_level": level})


ORDERED = [("a common bronze plate", made("plate", "bronze", "common", 1), 10_240),
           ("an uncommon bronze plate", made("plate", "bronze", "uncommon", 1), 10_240),
           ("a common copper plate at level 2", made("plate", "copper", "common", 2), 11_142),
           ("an uncommon copper plate at level 2", made("plate", "copper", "uncommon", 2), 11_142),
           ("an uncommon iron plate at level 5", made("plate", "iron", "uncommon", 5), 13_740),
           ("an uncommon bronze longsword", made("longsword", "bronze", "uncommon", 1), 870)]
for name, it, want in ORDERED:
    shows("red", f"{name} made to order", it, want)
cheap = made("robe", "wool_linen", "common", 1)
shows("pinned", "a wool robe made to order, worth less than its order, at its value,", cheap, 300)
chain = made("chainmail", "bronze", "uncommon", 1)
shows("red", "an uncommon bronze chainmail made to order", chain, 3_990)
check("[pinned] ...which is what a character with no perks sells it for at most", (ws.least_cost(chain), ws.sell_total(chain, merchant)) == (3_990, 3_990),
      (ws.least_cost(chain), ws.sell_total(chain, merchant)))
PACK = [it for _, it, _ in ORDERED] + [cheap, chain]
NUMBERS = [w for *_, w in ORDERED] + [300, 3_990]
PANE, LINES = [money.short(w) for w in NUMBERS], [money.fmt(w) for w in NUMBERS]
bag(*PACK)
for held in (dict(haggler=20), dict(commission_broker=35), dict(rank="A"), dict(veterans_eye=30), dict(signature_work=50), dict(barter=25),
             dict(rank="A", haggler=20, commission_broker=35, veterans_eye=30, signature_work=50, barter=25)):
    standing(**held)
    got = values(window("#inventory")), terminal("#inventory")
    check(f"[red] made to order, holding {held}: the same numbers", got == (PANE, LINES), got)
standing()
real_factor = pulse.price_factor
for factor in (0.3, 3.0):
    pulse.price_factor = lambda st, world, place, now, good="": factor
    got = values(window("#inventory")), terminal("#inventory")
    check(f"[red] made to order, the town's prices times {factor}: the same numbers", got == (PANE, LINES), got)
pulse.price_factor = real_factor
theirs.player_of("bex").character.inventory[:] = [it.model_copy(update={"uid": f"bex{n}"}) for n, it in enumerate(PACK)]   # their own things
store.save_player(theirs.player_of("bex"), "bex")
got = values(window("#inventory", scene=theirs, device=screen)), terminal("#inventory", scene=theirs, device=screen)
check("[red] made to order, a second character with every selling perk: the same numbers", got == (PANE, LINES), got)

# ---- every piece a crafter can make, in every material of its family, crude to epic
SHAPES = [(b, m, level) for b in crafting.CRAFTABLE for m, mat in items.MATERIALS.items() if mat.family == b.family for level in (1, 5, 30)]
pulse.price_factor = lambda st, world, place, now, good="": 1.0
standing()
above, apart, rows, held_down = [], [], 0, 0
for b, m, level in SHAPES:
    for rarity in ("crude", "common", "uncommon", "rare", "epic"):
        it = items.Item(uid="s", base=b.id, name=b.name, rarity=rarity, item_level=level, material=m, source=inv.MADE_TO_ORDER)
        got, value = ws.shown_worth(it), inv.unit_value(it)
        rows += 1
        held_down += got < value
        if got > value:
            above.append((b.id, m, level, rarity, got, value))
        if got != min(value, ws.least_cost(it)):
            apart.append((b.id, m, level, rarity, got, value, ws.least_cost(it)))
print(f"     swept {rows} made to order pieces; {held_down} show less than their value")
check(f"[pinned] none of {rows} shows more than its value", rows > 1000 and not above, above[:5])
check(f"[red] each of {rows} shows the lower of its value and what it can sell for with no perks at list prices", not apart, (len(apart), apart[:5]))

# ---- what an order is charged: the arithmetic of 9964318a, restated here
asked, differ = 0, []
for held in ({}, dict(haggler=20), dict(commission_broker=35), dict(haggler=20, commission_broker=35), dict(haggler=7, commission_broker=13),
             dict(rank="A", barter=25)):
    standing(**held)
    off = (held.get("haggler", 0) + held.get("commission_broker", 0)) / 100
    for b, m, level in SHAPES:
        it = items.Item(uid="s", base=b.id, name=b.name, rarity="uncommon", item_level=level, material=m)
        worth = items.price(it.model_copy(update={"rarity": "common"}))
        for own in (True, False):
            bars = 0 if own else crafting.units_for(b) * items.price(crafting.unworked(it))
            want = round((worth * crafting.RULES["commission_labor"] + bars) * (1 - off))
            asked += 1
            if ws.order_price(ws.acting, it, own) != want:
                differ.append((b.id, m, level, own, held, ws.order_price(ws.acting, it, own), want))
pulse.price_factor = real_factor
standing()
check(f"[pinned] {asked} orders are charged what they were", not differ, (len(differ), differ[:5]))

# ---- for the report: ten things, what each showed, shows, and sells for at a merchant with nothing held
standing()
print(f"\n     {'thing':<26}{'showed':>14}{'shows':>14}{'sells for':>14}")
for (name, it), w in zip(MIXED.items(), WORTH):
    print(f"     {name:<26}{inv.unit_value(it):>14,}{w:>14,}{ws.sell_total(it, merchant, 1):>14,}")

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
