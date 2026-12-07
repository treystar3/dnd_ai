"""(f874) A stale Buy click is refused (docs/design/75, f874). The pane is driven as a player drives it: a row read from
shop_data()["sellers"][...]["wares"], its five words "#shopbuy <kind> <seller id> <key> <price>" played through the command path,
and the next row read from the pane the click drew again. With c131's switches off (data/rules/inventory.yaml, as shipped), a Buy
click carries the price its row showed; the purchase goes ahead at that price or not at all (owner, 2026-12-06: refuse any change;
old four-word Buy commands are refused, as for Sell).
Every refusal: "That is no longer on offer." said once, the purse, the pack, the seller's stock and the save as they were, no
payment in the turn's record, the pane drawn again. Every purchase: paid the row's price, one payment in the record, the pane drawn
again, and the save reopened holding what memory holds.
Cases, each price moved by a real change of the game's state: a ware row and a stock row buy at their prices; a free room (price 0,
won by a song) is bought free and announced as before, a paid room at its price; the ware cheaper after the barter function is
used (refused, then the redrawn row buys); the stock piece dearer after another click spends the barter (refused, then the
redrawn row buys); a paid room's row after a song wins the night free (refused, and no free night announced); four words, for a
ware and for stock; letters, a sign or a superscript digit for the price; six words (each refused, then the row's five words buy).
Doc 45 rule 8: buy_selection for a second character who is not the acting one is refused, nothing moved. c131 switched on: its
offer command buys as before, and a five-word command is none of its offers.
Run: python tools/sim/stale_buy_874_test.py"""
import os
import sys
import tempfile
import types
from pathlib import Path

room = tempfile.TemporaryDirectory(prefix="f874-")
os.environ.setdefault("MERAVIA_SAVES", str(Path(room.name) / "saves"))
os.environ.setdefault("MERAVIA_LOGS", str(Path(room.name) / "logs"))
os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
import simlib
from core.models import Passive, PowerTier
from engine import crafting, inventory as inv, ledger, money
from ui import console

STALE = "That is no longer on offer."
FREE = "The room is yours tonight, free."

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def scene(where="parth", minutes=1500):
    """A fresh campaign at `where`, everyone there met and saved, the first-time notes seen, 500 gold in the purse; the shop pane
    drawn into `panels` as a window draws it."""
    simlib.install(simlib.Stub("warrior", 7))
    shown = simlib.quiet_console()
    panels = []
    console.put("panel", lambda name, data: panels.append((name, data)) is None)
    g = simlib.campaign("stale_buy_874", cls="warrior", seed=7, minutes=minutes, location=where)
    w = g.scene
    w.enter(where)
    for npc in w.present:
        simlib.view(npc, w.acting).met = True
        g.store.save_npc(npc)
    simlib.notes_seen(w)
    w.player_of(w.acting).character.coins = money.to_smallest(gold=500)
    g.store.save_player(w.player_of(w.acting))
    ledger.begin()
    return g, w, shown, panels


def row_of(data, kind, key=None, seller=None):
    """The pane's first Buy row of this kind (and key, and seller, when named): (seller id, row), or (None, None)."""
    return next(((s["id"], r) for s in data["sellers"] for r in s["wares"]
                 if r["kind"] == kind and key in (None, r["key"]) and seller in (None, s["id"])), (None, None))


def five(seller, row) -> str:
    return f"#shopbuy {row['kind']} {seller} {row['key']} {row['price']}"


def held_of(p) -> dict:
    return {"coins": p.character.coins, "items": [i.model_dump(mode="json", exclude_defaults=True) for i in p.character.inventory],
            "room": (p.room, p.room_until)}


def snapshot(w) -> dict:
    return held_of(w.player_of(w.acting))


def saved(g) -> dict:
    return held_of(g.store.load_player())


def shelf(g, w, seller) -> tuple:
    """What the seller holds to sell, in memory and in the save: their gear's lots, and how many of each good they hold."""
    npc = next((n for n in w.present if n.id == seller), None)
    lots = lambda n: sorted(i.model_dump_json() for i in crafting.stock_items(n))
    goods = sorted((x.id, sum(int(e.data.get("count", 0)) for e in w.held_of(npc, x))) for x in w.wares_of(npc) if x.kind == "item" and x.item)
    return lots(npc), lots(g.store.load_npc(seller)), goods


def click(g, w, shown, panels, text, seller):
    """One click through the command path: what it changed, said, recorded and drew."""
    before, was, stock = snapshot(w), saved(g), shelf(g, w, seller)
    ledger.begin()
    k, p = len(shown), len(panels)
    w.play(text)
    lines = [t for _, t in shown[k:]]
    return types.SimpleNamespace(before=before, was=was, stock=stock, after=snapshot(w), lines=lines, said=" ".join(lines),
                                 paid=[r for r in ledger.this_turn() if r.get("why") == "price"],
                                 drawn=[d for n, d in panels[p:] if n == "shop"])


def refused(name, g, w, shown, panels, text, seller):
    r = click(g, w, shown, panels, text, seller)
    check(f"{name}: refused, \"{STALE}\" said once", r.said.count(STALE) == 1, r.lines)
    check(f"{name}: ...the purse and the pack as they were", r.after == r.before,
          (r.before["coins"], r.after["coins"], len(r.before["items"]), len(r.after["items"]), r.after["room"]))
    check(f"{name}: ...the seller's stock as it was", shelf(g, w, seller) == r.stock)
    check(f"{name}: ...and the save as it was", saved(g) == r.was == r.before, (r.was["coins"], saved(g)["coins"]))
    check(f"{name}: ...no payment in the turn's record", not r.paid, r.paid)
    check(f"{name}: ...the pane drawn again", len(r.drawn) == 1, len(r.drawn))
    return r


def bought(name, g, w, shown, panels, seller, row, text=None):
    r = click(g, w, shown, panels, text or five(seller, row), seller)
    paid = r.before["coins"] - r.after["coins"]
    print(f"      [{name}] {row['kind']} {row['key']} from {seller}: the row's price {row['price']}; paid {paid}")
    check(f"{name}: bought, paid the row's price ({row['price']})", paid == row["price"] and len(r.paid) == 1, (paid, row["price"], r.lines))
    check(f"{name}: ...one payment in the turn's record, of that amount", [x["amount"] for x in r.paid] == [row["price"]], r.paid)
    check(f"{name}: ...no stale line", STALE not in r.said, r.lines)
    check(f"{name}: ...the pane drawn again", len(r.drawn) == 1, len(r.drawn))
    return r


def reopened(name, g, w):
    mem = snapshot(w)
    check(f"{name}: the save, reopened, holds what memory holds", snapshot(g.reopen(opening=False)) == mem)


def ware_now(w, seller, key) -> int:
    npc = next(n for n in w.present if n.id == seller)
    return w.quote_ware(npc, next(x for x in w.wares_of(npc) if x.id == key)).price


def stock_now(w, seller, key):
    return next((p for n, i, p in w.stock_here() if n.id == seller and i.uid == key), None)


def song(g, w):
    """A song at the inn that wins tonight's room (scenes/check_actions.py performance, with Sing for Your Supper); the save kept."""
    c = w.player_of(w.acting).character
    c.passives.append(Passive(id="supper_874", name="Supper Song", description="A song for a room.", tier=PowerTier.LIGHT,
                              mechanic="sing_for_supper", value=0))
    w.performance("success")
    g.store.save_player(w.player_of(w.acting))


def bandages(w) -> int:
    return sum(i.quantity for i in w.pack if "bandage" in inv.label(i).lower())


# ---- pinned: a current ware row and a current stock row, five words: each buys at its row's price
g, w, shown, panels = scene()
try:
    name = "a current ware row"
    seller, row = row_of(w.shop_data(), "ware", "bandage")
    check(f"{name}: (the pane shows the herbalist's bandage, with a price)", row is not None and row["price"] > 0, row)
    n0 = bandages(w)
    r = bought(name, g, w, shown, panels, seller, row)
    check(f"{name}: ...a bandage more in the pack", bandages(w) == n0 + 1, (n0, bandages(w)))
    name = "a current stock row"
    seller, row = row_of(r.drawn[-1], "stock") if r.drawn else (None, None)
    check(f"{name}: (the redrawn pane shows a piece of gear)", row is not None and row["price"] > 0, row)
    if row:
        packn = len(w.pack)
        r = bought(name, g, w, shown, panels, seller, row)
        check(f"{name}: ...the piece is in the pack", len(w.pack) == packn + 1 or any(i.uid == row["key"] for i in w.pack))
        check(f"{name}: ...and gone from the seller's stock", row["key"] not in {i.uid for i in crafting.stock_items(g.store.load_npc(seller))}
              and r.drawn and row_of(r.drawn[-1], "stock", row["key"], seller)[1] is None)
    reopened("a ware row and a stock row", g, w)
finally:
    g.close()

# ---- pinned: a free room (a song won tonight's room): the row's price 0, bought free, the free night announced as before
g, w, shown, panels = scene("tilted_plough", 600)
try:
    name = "a free room row (price 0)"
    song(g, w)
    seller, row = row_of(w.shop_data(), "ware", "room")
    check(f"{name}: (the innkeeper's room row shows 0)", row is not None and row["price"] == 0, row)
    if row:
        r = bought(name, g, w, shown, panels, seller, row)
        check(f"{name}: ...the free night announced once, as before", r.said.count(FREE) == 1, r.lines)
        check(f"{name}: ...and the room is theirs", w.has_room(), r.after["room"])
    reopened(name, g, w)
finally:
    g.close()

# ---- pinned: a paid room row buys at its price, with no free night announced
g, w, shown, panels = scene("tilted_plough", 600)
try:
    name = "a paid room row"
    seller, row = row_of(w.shop_data(), "ware", "room")
    check(f"{name}: (the innkeeper's room row shows a price)", row is not None and row["price"] > 0, row)
    if row:
        r = bought(name, g, w, shown, panels, seller, row)
        check(f"{name}: ...no free night announced", FREE not in r.said, r.lines)
        check(f"{name}: ...and the room is theirs", w.has_room(), r.after["room"])
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f874: the ware cheaper after drawing (the barter function used): refused, then the redrawn row buys
g, w, shown, panels = scene()
try:
    name = "the ware's price moved (lower: the barter used)"
    seller, row = row_of(w.shop_data(), "ware", "bandage")
    w.field_barter(types.SimpleNamespace(tier="moderate"), None, "")
    now = ware_now(w, seller, row["key"])
    check(f"{name}: (the bandage now costs less than its row showed)", now < row["price"], (now, row["price"]))
    r = refused(name, g, w, shown, panels, five(seller, row), seller)
    fresh = row_of(r.drawn[-1], "ware", row["key"], seller)[1] if r.drawn else None
    check(f"{name}: the redrawn row shows the new price", fresh is not None and fresh["price"] == now, fresh)
    if fresh:
        bought(f"{name}, then the redrawn row", g, w, shown, panels, seller, fresh)
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f874: the stock piece dearer after drawing (drawn with the barter on; a click on another row spends it)
g, w, shown, panels = scene()
try:
    name = "the stock piece's price moved (higher: the barter spent)"
    w.field_barter(types.SimpleNamespace(tier="moderate"), None, "")
    d = w.shop_data()
    herb, bandage = row_of(d, "ware", "bandage")
    seller, row = row_of(d, "stock")
    bought(f"{name}: the bandage first, with the barter", g, w, shown, panels, herb, bandage)
    now = stock_now(w, seller, row["key"])
    check(f"{name}: (the barter is spent, and the piece costs more than its row showed)", not w.barter_pct() and now is not None and now > row["price"],
          (w.barter_pct(), now, row["price"]))
    r = refused(name, g, w, shown, panels, five(seller, row), seller)
    fresh = row_of(r.drawn[-1], "stock", row["key"], seller)[1] if r.drawn else None
    check(f"{name}: the redrawn row shows the new price", fresh is not None and fresh["price"] == now, fresh)
    if fresh:
        bought(f"{name}, then the redrawn row", g, w, shown, panels, seller, fresh)
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f874: a paid room's row after a song wins the night free: refused, with no free night announced before it
g, w, shown, panels = scene("tilted_plough", 600)
try:
    name = "the room's price moved (free after a song)"
    seller, row = row_of(w.shop_data(), "ware", "room")
    song(g, w)
    now = ware_now(w, seller, "room")
    check(f"{name}: (the row showed a price, and the room is now free)", row is not None and row["price"] > 0 and now == 0, (row, now))
    r = refused(name, g, w, shown, panels, five(seller, row), seller)
    check(f"{name}: ...and no free night announced for a room not taken", FREE not in r.said and not w.has_room(), r.lines)
    fresh = row_of(r.drawn[-1], "ware", "room", seller)[1] if r.drawn else None
    check(f"{name}: the redrawn row shows 0", fresh is not None and fresh["price"] == 0, fresh)
    if fresh:
        r = bought(f"{name}, then the redrawn row", g, w, shown, panels, seller, fresh)
        check(f"{name}, then the redrawn row: ...the free night announced once", r.said.count(FREE) == 1, r.lines)
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f874: an old four-word command (the owner's ruling); letters, a sign or a superscript digit for the price; six
# words. Each in a scene of its own, refused; then the row's five words buy.
for name, kind, make in (("four words, for a ware", "ware", lambda s, r: f"#shopbuy {r['kind']} {s} {r['key']}"),
                         ("four words, for stock", "stock", lambda s, r: f"#shopbuy {r['kind']} {s} {r['key']}"),
                         ("letters for the price", "ware", lambda s, r: f"#shopbuy {r['kind']} {s} {r['key']} twenty"),
                         ("letters in the price", "stock", lambda s, r: five(s, r) + "c"),
                         ("a sign on the price", "ware", lambda s, r: f"#shopbuy {r['kind']} {s} {r['key']} +{r['price']}"),
                         ("a superscript digit for the price", "stock", lambda s, r: f"#shopbuy {r['kind']} {s} {r['key']} \u00b2"),
                         ("six words", "stock", lambda s, r: five(s, r) + f" {r['price']}")):
    g, w, shown, panels = scene()
    try:
        seller, row = row_of(w.shop_data(), kind, "bandage" if kind == "ware" else None)
        refused(name, g, w, shown, panels, make(seller, row), seller)
        bought(f"{name}: then the row's five words", g, w, shown, panels, seller, row)
        reopened(name, g, w)
    finally:
        g.close()

# ---- pinned, doc 45 rule 8: buy_selection for a second character who is not the acting one: False, nothing moved for either
g, w, shown, panels = scene()
try:
    d = w.shop_data()
    first = w.player_of(w.acting)
    other = simlib.stood_beside(w, "vessa")
    other.character.inventory = [inv.make_good("torch", 4)]
    other.character.coins = first.character.coins + 777
    for npc in w.present:                      # every seller met by vessa too, so only buy_selection's acting guard can refuse her
        simlib.view(npc, "vessa").met = True
    check("rule 8: (the second's pack and purse differ from the first's, player_of serves the second's record, and she has met every seller)",
          other.character.inventory[0].uid not in {i.uid for i in first.character.inventory}
          and other.character.coins != first.character.coins and w.player_of("vessa") is other and w.acting != "vessa"
          and all(simlib.view(npc, "vessa").met for npc in w.present))
    for kind, key in (("ware", "bandage"), ("stock", None)):
        seller, row = row_of(d, kind, key)
        mine, theirs, stock = snapshot(w), held_of(other), shelf(g, w, seller)
        texts = g.store.player_text(), g.store.player_text("vessa")
        got = w.buy_selection("vessa", five(seller, row).split(), {n.id: n for n in w.present})
        check(f"rule 8, a {kind} row: buy_selection for vessa, not acting, is refused", got is False, got)
        check(f"rule 8, a {kind} row: ...both purses and packs as they were", snapshot(w) == mine and held_of(other) == theirs)
        check(f"rule 8, a {kind} row: ...the seller's stock and the saved rows as they were", shelf(g, w, seller) == stock
              and (g.store.player_text(), g.store.player_text("vessa")) == texts)
    del w.player_of
finally:
    g.close()

# ---- pinned: c131's switch on: its offer command buys at the row's price, as before; a five-word command is none of its offers
g, w, shown, panels = scene()
inv.RULES["bind_shop_clicks"] = True
try:
    name = "c131 on"
    seller, row = row_of(w.shop_data(), "ware", "bandage")
    check(f"{name}: (the pane's rows carry c131's offer command)", row is not None and str(row.get("buy_command", "")).startswith("#shopbuy offer "), row)
    r = refused(f"{name}: a five-word command", g, w, shown, panels, five(seller, row), seller)
    for kind, key in (("ware", "bandage"), ("stock", None)):
        seller, row = row_of(r.drawn[-1], kind, key) if r.drawn else (None, None)
        if row is None or "buy_command" not in row:
            check(f"{name}: (the redrawn pane shows a {kind} row with its offer command)", False, row)
            break
        r = bought(f"{name}: a {kind} row's offer command", g, w, shown, panels, seller, row, text=row["buy_command"])
    reopened(name, g, w)
finally:
    inv.RULES["bind_shop_clicks"] = False
    g.close()

print("\nFAILED: " + ", ".join(bad) if bad else "\nall ok")
sys.exit(1 if bad else 0)
