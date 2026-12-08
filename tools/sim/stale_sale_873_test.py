"""(f873) A stale Sell click is refused (docs/design/75, f873). The pane is driven as a player drives it: a row read from
shop_data()["sell"], its five words "#shopsell <buyer> <uid> <qty> <total>" played through the command path, and the next row read
from the pane the click drew again. A click carries the count and the price its row showed; the sale goes ahead on those or not at
all, whatever changed between drawing and clicking (owner, 2026-12-06: refuse any change; the buyer's name is not in it; old
three-word commands are refused).
Every refusal: "That is no longer on offer." said once, the pack, the purse and the save as they were, no sale in the turn's record,
the pane drawn again. Every sale: paid the row's total, one sale in the record, and the save reopened holding what memory holds.
Cases, each by a real change of the game's state: each kind of row sells at its price (a goods stack, a raw stack, a piece of gear, a
legendary piece); a bandage bought that merges into the shown stack (refused, then the redrawn row's three sell); the shown stack
smaller after a typed sale; the price higher after the barter function is used, and lower after another sale spends the barter;
the buyer's name learned by looking for them (sells); three words, letters or a sign for a number, six words (refused); a buyer
who does not buy that kind (f822's line alone); the buyer away (refused); the same click twice; a second window's purchase that
forms a new stack (the shown lot sells alone); typed sales as before. Doc 45 rule 8: settle_sale with terms for a second character
is refused by f872's guard, nothing moved; stale_offer writes its refusal for the character handed in. The price moving as the
sale settles (an artificial dependency, as c247's reviewer made one) undoes the step.
Run: python tools/sim/stale_sale_873_test.py"""
import ast
import inspect
import os
import random
import sys
import tempfile
import types
from pathlib import Path

room = tempfile.TemporaryDirectory(prefix="f873-")
os.environ.setdefault("MERAVIA_SAVES", str(Path(room.name) / "saves"))
os.environ.setdefault("MERAVIA_LOGS", str(Path(room.name) / "logs"))
os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
import simlib
from engine import inventory as inv, items, ledger, loot, money, streams
from llm.contracts import ActionIntent as A
from scenes import shop_actions
from ui import console

SaleTerms = getattr(shop_actions, "SaleTerms", None)
STALE = "That is no longer on offer."

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def scene(build):
    """A fresh campaign in Parth, everyone there met, the first-time notes seen, the pack holding exactly what build() makes, in that
    order; the shop pane drawn into `panels` as a window draws it."""
    simlib.install(simlib.Stub("warrior", 7))
    shown = simlib.quiet_console()
    panels = []
    console.put("panel", lambda name, data: panels.append((name, data)) is None)
    g = simlib.campaign("stale_sale_873", cls="warrior", seed=7, minutes=1500, location="parth")
    w = g.scene
    w.enter("parth")
    for npc in w.present:
        simlib.view(npc).met = True
        g.store.save_npc(npc)
    simlib.notes_seen(w)
    c = w.player_of(w.acting).character
    w.pack.clear()
    c.coins = money.to_smallest(gold=5)
    streams.begin(7, 0, "pack")
    for it in build():
        w.pack.append(it)                     # not to_pack: the stacks' sizes and order are the case
    g.store.save_player(w.player_of(w.acting))
    ledger.begin()
    return g, w, shown, panels


def snapshot(w) -> dict:
    c = w.player_of(w.acting).character
    return {"coins": c.coins, "items": [i.model_dump(mode="json", exclude_defaults=True) for i in c.inventory]}


def saved(g) -> dict:
    c = g.store.load_player().character
    return {"coins": c.coins, "items": [i.model_dump(mode="json", exclude_defaults=True) for i in c.inventory]}


def stacks(snap) -> list:
    return [(x["uid"], x.get("quantity", 1)) for x in snap["items"]]


def held(snap) -> int:
    return sum(x.get("quantity", 1) for x in snap["items"])


def bandages(*sizes):
    return lambda: [inv.make_good("bandage", n) for n in sizes]


def hide(n):
    m = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    return items.make_raw(m).model_copy(update={"quantity": n})


def shirt():
    base = next(b for b in items.CATALOG.values() if not b.is_weapon and b.slot not in ("neck", "ring"))
    return items.make(base.id, "common", 1, name="iron chain shirt")


def legendary():
    """A legendary piece someone in Parth buys (the smith: weapons and armor)."""
    return next(it for s in range(50) if inv.category(it := loot.make_drop(5, "legendary", random.Random(s))) in ("weapon", "armor"))


def herbalist(w):
    return next(n for n in w.present if n.role == "herbalist")


def row_of(rows, uid):
    return next((r for r in rows if r["uid"] == uid), None)


def five(row) -> str:
    return f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}"


def click(g, w, shown, panels, text):
    """One click through the command path: what it changed, said, recorded and drew."""
    before, was = snapshot(w), saved(g)
    ledger.begin()
    k, p = len(shown), len(panels)
    w.play(text)
    lines = [t for _, t in shown[k:]]
    return types.SimpleNamespace(before=before, was=was, after=snapshot(w), lines=lines, said=" ".join(lines),
                                 sales=[r for r in ledger.this_turn() if r.get("why") == "sale"],
                                 drawn=[d for n, d in panels[p:] if n == "shop"])


def refused(name, g, w, shown, panels, text):
    r = click(g, w, shown, panels, text)
    check(f"{name}: refused, \"{STALE}\" said once", r.said.count(STALE) == 1, r.lines)
    check(f"{name}: ...the pack and purse as they were", r.after == r.before, (stacks(r.before), stacks(r.after), r.before["coins"], r.after["coins"]))
    check(f"{name}: ...and the save as it was", saved(g) == r.was == r.before, stacks(saved(g)))
    check(f"{name}: ...no sale in the turn's record", not r.sales, r.sales)
    check(f"{name}: ...the pane drawn again", len(r.drawn) == 1, len(r.drawn))
    return r


def sold(name, g, w, shown, panels, row):
    r = click(g, w, shown, panels, five(row))
    kept = [x for x in r.before["items"] if x["uid"] != row["uid"]]
    paid = r.after["coins"] - r.before["coins"]
    print(f"      [{name}] {stacks(r.before)}: the row x{row['qty']} for {row['total']}; sold {held(r.before) - held(r.after)}, paid {paid}, kept {stacks(r.after)}")
    check(f"{name}: sells the row's own {row['qty']} and nothing else", r.after["items"] == kept and held(r.before) - held(r.after) == row["qty"],
          (stacks(r.before), stacks(r.after)))
    check(f"{name}: ...paid the row's total ({row['total']})", paid == row["total"], (paid, row["total"]))
    check(f"{name}: ...one sale in the turn's record, of that amount", [s["amount"] for s in r.sales] == [row["total"]], r.sales)
    check(f"{name}: ...no stale line", STALE not in r.said, r.lines)
    check(f"{name}: ...the pane drawn again", len(r.drawn) == 1, len(r.drawn))
    return r


def reopened(name, g, w):
    mem = snapshot(w)
    check(f"{name}: the save, reopened, holds what memory holds", snapshot(g.reopen(opening=False)) == mem)


# ---- pinned: the current row, for each kind of row, sells its exact lot at the row's price
for name, build, pick in (("a goods stack (bandages x10 and x2, the x2 row)", bandages(10, 2), 1), ("a raw stack (hides x4)", lambda: [hide(4)], 0),
                          ("a piece of gear (a shirt)", lambda: [shirt()], 0), ("a legendary piece", lambda: [legendary()], 0)):
    g, w, shown, panels = scene(build)
    try:
        row = row_of(w.shop_data()["sell"], w.pack[pick].uid)
        check(f"{name}: (the pane shows its row, with a buyer)", row is not None and row["buyer"], w.shop_data()["sell"])
        if row:
            sold(name, g, w, shown, panels, row)
            reopened(name, g, w)
    finally:
        g.close()

# ---- red before f873: a bandage bought after drawing merges into the shown x2; the old click refused, the redrawn row's three sell
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "a bandage merged into the shown stack"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    w.on_buy(A(kind="buy", ware="bandage", target=herbalist(w).id), "I buy a bandage")
    check(f"{name}: (the purchase merged into the shown x2, the full x10 untouched)", [i.quantity for i in w.pack] == [10, 3], stacks(snapshot(w)))
    r = refused(name, g, w, shown, panels, five(row))
    fresh = row_of(r.drawn[-1]["sell"], row["uid"]) if r.drawn else None
    check(f"{name}: the redrawn row shows the three", fresh is not None and fresh["qty"] == 3, fresh)
    if fresh:
        sold(f"{name}, then the redrawn row", g, w, shown, panels, fresh)
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f873: the shown stack lost one after drawing (a typed sale of one bandage)
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the shown stack smaller"
    rows = w.shop_data()["sell"]
    was = {i.uid: i.quantity for i in w.pack}
    w.on_sell(simlib.plain_reading(w, A(kind="sell", item="bandage", count=1, target=herbalist(w).id)), "I sell a bandage")   # (f878)
    less = [i.uid for i in w.pack if i.quantity < was.get(i.uid, 0)]
    check(f"{name}: (one stack is one smaller)", len(less) == 1, stacks(snapshot(w)))
    if less:
        refused(name, g, w, shown, panels, five(row_of(rows, less[0])))
finally:
    g.close()

# ---- red before f873: the price rose after drawing, better for the player (the barter function used): refused, then the new price sells
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the price risen"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    w.field_barter(types.SimpleNamespace(tier="moderate"), None, "")
    buyer = next(n for n in w.present if n.id == row["buyer"])
    check(f"{name}: (the barter raises what the lot fetches)", w.sell_total(w.pack[1], buyer) > row["total"], (w.sell_total(w.pack[1], buyer), row["total"]))
    r = refused(name, g, w, shown, panels, five(row))
    fresh = row_of(r.drawn[-1]["sell"], row["uid"]) if r.drawn else None
    check(f"{name}: the redrawn row shows the higher price", fresh is not None and fresh["total"] > row["total"], fresh)
    if fresh:
        sold(f"{name}, then the redrawn row", g, w, shown, panels, fresh)
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f873: the price fell after drawing (drawn with the barter on; another row's sale spends it)
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the price fallen"
    w.field_barter(types.SimpleNamespace(tier="moderate"), None, "")
    rows = w.shop_data()["sell"]
    first, row = row_of(rows, w.pack[0].uid), row_of(rows, w.pack[1].uid)
    sold(f"{name}: the other row first, with the barter", g, w, shown, panels, first)
    buyer = next(n for n in w.present if n.id == row["buyer"])
    check(f"{name}: (the barter is spent, and the x2 fetches less than its row showed)", not w.barter_pct() and w.sell_total(w.pack[0], buyer) < row["total"],
          (w.barter_pct(), w.sell_total(w.pack[0], buyer), row["total"]))
    refused(name, g, w, shown, panels, five(row))
    reopened(name, g, w)
finally:
    g.close()

# ---- pinned: the buyer's name learned after drawing, the same buyer: it sells (the name is not in the terms)
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the buyer's name learned"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    herb = herbalist(w)
    w.seek_person(herb.name, f"I look for {herb.name}")
    check(f"{name}: (the row named the buyer by trade; now by name, and they are still here)", row["buyer"] == herb.id
          and row["buyer_name"] != herb.label(w.acting) == herb.name and any(n.id == herb.id for n in w.present), (row["buyer_name"], herb.label(w.acting)))
    sold(name, g, w, shown, panels, row)
    reopened(name, g, w)
finally:
    g.close()

# ---- red before f873: an old three-word command; letters or a sign for a number; six words. Each in a scene of its own, then the five words sell
for name, make in (("a three-word command", lambda r: f"#shopsell {r['buyer']} {r['uid']}"),
                   ("letters for the count", lambda r: f"#shopsell {r['buyer']} {r['uid']} two {r['total']}"),
                   ("letters in the price", lambda r: f"#shopsell {r['buyer']} {r['uid']} {r['qty']} {r['total']}c"),
                   ("a sign on the price", lambda r: f"#shopsell {r['buyer']} {r['uid']} {r['qty']} +{r['total']}"),
                   ("six words", lambda r: f"#shopsell {r['buyer']} {r['uid']} {r['qty']} {r['total']} {r['total']}")):
    g, w, shown, panels = scene(bandages(10, 2))
    try:
        row = row_of(w.shop_data()["sell"], w.pack[1].uid)
        refused(name, g, w, shown, panels, make(row))
        sold(f"{name}: then the row's five words", g, w, shown, panels, row)
        reopened(name, g, w)
    finally:
        g.close()

# ---- pinned: a buyer named who does not buy that kind: f822's line alone, not the stale line as well
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "a buyer who does not buy bandages"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    smith = next(n for n in w.present if n.role == "smith")
    r = click(g, w, shown, panels, five({**row, "buyer": smith.id}))
    check(f"{name}: one line, f822's, naming who does buy", len(r.lines) == 1 and herbalist(w).label(w.acting) in r.said, r.lines)
    check(f"{name}: ...and not the stale line too", STALE not in r.said, r.lines)
    check(f"{name}: ...nothing moved, nothing saved, no sale", r.after == r.before and saved(g) == r.was and not r.sales, (stacks(r.after), r.sales))
    check(f"{name}: ...the pane drawn again", len(r.drawn) == 1, len(r.drawn))
finally:
    g.close()

# ---- pinned: the buyer gone from the scene (away for the evening) between drawing and clicking
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the buyer away"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    herb = herbalist(w)
    herb.away_until = w.minutes + 600
    g.store.save_npc(herb)
    w.refresh_present()
    check(f"{name}: (the buyer is no longer here)", all(n.id != herb.id for n in w.present))
    refused(name, g, w, shown, panels, five(row))
finally:
    g.close()

# ---- pinned: the same click twice: the second refused, the lot gone after the first
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the same click twice"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    sold(f"{name}, the first", g, w, shown, panels, row)
    refused(f"{name}, the second", g, w, shown, panels, five(row))
    check(f"{name}: the x10 is still there", stacks(snapshot(w)) == [(w.pack[0].uid, 10)] if w.pack else False, stacks(snapshot(w)))
    reopened(name, g, w)
finally:
    g.close()

# ---- pinned: a second window: the x10 shown; a bandage bought there forms a new x1; the old click sells the x10 alone
g, w, shown, panels = scene(bandages(10))
try:
    name = "a second window's purchase"
    row = row_of(w.shop_data()["sell"], w.pack[0].uid)
    w.on_buy(A(kind="buy", ware="bandage", target=herbalist(w).id), "I buy a bandage")
    check(f"{name}: (the bandage formed a new stack of one)", [i.quantity for i in w.pack] == [10, 1], stacks(snapshot(w)))
    new = w.pack[1].uid
    sold(name, g, w, shown, panels, row)
    check(f"{name}: the new x1 is kept", stacks(snapshot(w)) == [(new, 1)], stacks(snapshot(w)))
    reopened(name, g, w)
finally:
    g.close()


# ---- pinned: typed sales keep their own path, as on_sell calls settle_sale (no terms)
def typed(build, what, count, words):
    g, w, shown, panels = scene(build)
    try:
        first = w.pack[0]
        buyer = w.best_buyer(first, w.present)
        want = w.sell_total(first, buyer, count)
        traded = []
        notice = w.notice
        def witness(e, *a):
            if type(e).__name__ == "Traded":
                traded.append(e)
            return notice(e, *a)
        w.notice = witness
        before = snapshot(w)
        k = len(shown)
        w.on_sell(simlib.plain_reading(w, A(kind="sell", item=what, count=count, target=buyer.id)), words)     # (f878) a plain reading
        after = snapshot(w)
        said = " ".join(t for _, t in shown[k:])
        return before, after, snapshot(g.reopen(opening=False)), want, traded, said
    finally:
        g.close()


before, after, again, want, traded, said = typed(bandages(10, 2), "bandage", 12, "I sell twelve bandages")
check("a typed sale of twelve bandages over stacks of 10 and 2 sells all twelve", held(before) == 12 and not after["items"], stacks(after))
check("...paid for twelve, and the save holds it", after["coins"] - before["coins"] == want and again == after, (after["coins"] - before["coins"], want))
before, after, again, want, traded, said = typed(lambda: [shirt(), shirt(), shirt()], "iron chain shirt", 3, "I sell the three iron chain shirts")
check("f822's lot: a typed sale of three alike shirts takes all three, as one sale", not after["items"] and len(traded) == 1 and "three" in traded[0].item,
      (stacks(after), [e.item for e in traded]))
check("...the receipt says three, paid for three, and the save holds it", "Sold three iron chain shirts" in said and after["coins"] - before["coins"] == want
      and again == after, said)


# ---- doc 45 rule 8: settle_sale with terms (and no exact) for a second character is refused by f872's guard, nothing moved
g, w, shown, panels = scene(bandages(5))
try:
    buyer = w.best_buyer(w.pack[0], w.present)
    first = w.player_of(w.acting)
    other = simlib.stood_beside(w, "vessa")
    lot = inv.make_good("torch", 4)
    other.character.inventory = [lot]
    other.character.coins = first.character.coins + 777
    check("(the second's pack and purse differ from the first's, and player_of serves the second's record)",
          lot.uid not in {i.uid for i in first.character.inventory} and other.character.coins != first.character.coins and w.player_of("vessa") is other)
    mine, theirs = snapshot(w), {"coins": other.character.coins, "items": [i.model_dump_json() for i in other.character.inventory]}
    texts = g.store.player_text(), g.store.player_text("vessa")
    terms = SaleTerms(lot.quantity, 1) if SaleTerms else (lot.quantity, 1)
    try:
        w.settle_sale("vessa", lot.uid, lot.quantity, buyer.id, terms=terms)
        err = None
    except Exception as e:
        err = e
    check("a sale with terms for a second character is refused with the guard's ValueError", isinstance(err, ValueError) and "exact sale" in str(err), repr(err))
    check("...both packs and purses as they were", snapshot(w) == mine and {"coins": other.character.coins,
          "items": [i.model_dump_json() for i in other.character.inventory]} == theirs)
    check("...and the saved rows as they were", (g.store.player_text(), g.store.player_text("vessa")) == texts)
    # rule 8 for stale_offer(actor_id), new in f873: the refusal row is the character's handed in, never the scene's own
    ledger.begin()
    w.stale_offer("vessa")
    refused = [r for r in ledger.this_turn() if r.get("kind") == "refused"]
    check("stale_offer for a second character writes one refusal row, that character's, seen by them alone",
          len(refused) == 1 and refused[0].get("of") == "vessa" and refused[0].get("visible_to") == ["character:vessa"], refused)
    check("...and no row of the first character's", not any(r.get("of") == w.acting for r in ledger.this_turn()), ledger.this_turn())
    del w.player_of
finally:
    g.close()


# ---- the price moving as the sale settles (an artificial dependency of the rate on the pack, as c247's reviewer made): the step undone
g, w, shown, panels = scene(bandages(10, 2))
try:
    name = "the price moving as it settles"
    row = row_of(w.shop_data()["sell"], w.pack[1].uid)
    w.barter_pct = lambda: 0 if any(i.uid == row["uid"] for i in w.pack) else 20
    r = click(g, w, shown, panels, five(row))
    check(f"{name}: nothing moved, nothing saved, no sale", r.after == r.before and saved(g) == r.was and not r.sales,
          (stacks(r.before), stacks(r.after), r.after["coins"] - r.before["coins"], r.sales))
    check(f"{name}: ...the operation stood down, for the price moving", w.stood is False and "price moved" in (w.last_failure or ""),
          (w.stood, w.last_failure))
    del w.barter_pct
finally:
    g.close()


# ---- the source: terms are keyword-only, off by default, and the click passes them
from scenes.world import WorldScene
sig = inspect.signature(WorldScene.settle_sale)
check("settle_sale's `terms` is keyword-only, None by default", "terms" in sig.parameters and sig.parameters["terms"].kind is inspect.Parameter.KEYWORD_ONLY
      and sig.parameters["terms"].default is None, sig)
tree = ast.parse(Path("scenes/shop_actions.py").read_text(encoding="utf-8"))
click_fn = next(f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == "shop_click")
asks = [n for n in ast.walk(click_fn) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "settle_sale"]
check("shop_click passes terms= to settle_sale", asks and all(any(k.arg == "terms" for k in n.keywords) for n in asks), [ast.unparse(n) for n in asks])

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
