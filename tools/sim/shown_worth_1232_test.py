"""(f1232) What a thing in a bag is shown to be worth follows the sale's rule, before any perks.
Before this an iron bar that sells for 27 to 36 showed 416, and a common bronze plate of one's own that sells for 290 showed thousands.
The rule (scenes/shop_actions.py shown_worth): a material a trade sells shows its lowest shop price, a relic no more than its dealer's
price; a piece of one's own from crude to rare no more than what went into it by its quality; everything else its value, as before.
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
from engine import crafting, inventory as inv, items, money, property as prop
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
shows("pinned", "a bronze plate made to order", ordered, inv.unit_value(ordered))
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
CHANGED = {"iron bar": 90, "bronze bar": 40, "own common bronze plate": 290, "own rare bronze plate": 2_900, "calderaplate": 20_000_000}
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

# ---- for the report: ten things, what each showed, shows, and sells for at a merchant with nothing held
standing()
print(f"\n     {'thing':<26}{'showed':>14}{'shows':>14}{'sells for':>14}")
for (name, it), w in zip(MIXED.items(), WORTH):
    print(f"     {name:<26}{inv.unit_value(it):>14,}{w:>14,}{ws.sell_total(it, merchant, 1):>14,}")

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + ", ".join(bad))
sys.exit(1 if bad else 0)
