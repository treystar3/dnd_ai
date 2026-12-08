"""(f872) A Sell click sells exactly the row clicked (docs/design/75, f872). The pane is driven as a player drives it: each row's
buyer, uid and total read from shop_data()["sell"], then "#shopsell <buyer> <uid> <qty> <total>" played through the command path, and the save
reopened after each click to hold the saved pack and purse to what memory holds. Every sale from a shop row, of a stack or a
piece, whatever the pack order and however many stacks of the same thing the pack holds: bandages x10 then x2 (each row), x2
then x10, three stacks with the middle clicked, raw hides (another kind of stack), three alike shirts with the middle clicked,
one stack alone. A typed sale keeps its own path, which spans stacks (twelve bandages over 10 and 2) and sells f822's lot of
alike gear as one sale (three shirts, then two of three). Doc 45 rule 8: settle_sale's exact path, run for a second character
whom player_of serves (simlib.stood_beside), refuses with its own message before anything is read, both records and the save
as they were (rule 2's first way: finish_sale, sell_total and sell_rate pay and price the acting character only).
Run: python tools/sim/sale_row_872_test.py"""
import ast
import inspect
import os
import sys
import tempfile
from pathlib import Path

room = tempfile.TemporaryDirectory(prefix="f872-")
os.environ.setdefault("MERAVIA_SAVES", str(Path(room.name) / "saves"))
os.environ.setdefault("MERAVIA_LOGS", str(Path(room.name) / "logs"))
os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
import simlib
from engine import inventory as inv, items, ledger, money, streams
from llm.contracts import ActionIntent as A

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def scene(build):
    """A fresh campaign in Parth, everyone there met, the pack holding exactly what build() makes, in that order."""
    simlib.install(simlib.Stub("warrior", 7))
    shown = simlib.quiet_console()
    g = simlib.campaign("sale_row_872", cls="warrior", seed=7, minutes=1500, location="parth")
    w = g.scene
    w.enter("parth")
    for npc in w.present:
        simlib.view(npc).met = True
        g.store.save_npc(npc)
    c = w.player_of(w.acting).character
    w.pack.clear()
    c.coins = money.to_smallest(gold=5)
    streams.begin(7, 0, "pack")
    for it in build():
        w.pack.append(it)                     # not to_pack: it fills a stack with room, and the stacks' sizes and order are the case
    g.store.save_player(w.player_of(w.acting))
    ledger.begin()
    return g, shown


def snapshot(w) -> dict:
    c = w.player_of(w.acting).character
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


def click_row(name, build, pick):
    """Build the pack, click row `pick` (its index in the pack), and hold the click to that row: its own lot gone, every other lot
    kept with its uid and count, the row's total paid, and the save reopened holding what memory holds."""
    g, shown = scene(build)
    try:
        w = g.scene
        uids = [i.uid for i in w.pack]
        check(f"{name}: (the stacks have uids of their own)", len(set(uids)) == len(uids), uids)
        row = next((r for r in w.shop_data()["sell"] if r["uid"] == uids[pick]), None)
        check(f"{name}: (the pane shows a row for the stack clicked, with a buyer)", row is not None and row["buyer"], w.shop_data()["sell"])
        if row is None:
            return
        before = snapshot(w)
        w.play(f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}")
        after = snapshot(w)
        reopened = snapshot(g.reopen(opening=False))
        kept = [x for x in before["items"] if x["uid"] != row["uid"]]
        sold, paid = held(before) - held(after), after["coins"] - before["coins"]
        print(f"      [{name}] row {pick + 1} of {stacks(before)} shows x{row['qty']} for {row['total']}: sold {sold}, paid {paid}, kept {stacks(after)}")
        check(f"{name}: the click sells the row's own {row['qty']} and nothing else", after["items"] == kept and sold == row["qty"],
              (sold, row["qty"], stacks(after)))
        check(f"{name}: every other stack is kept with its own uid and count", stacks(after) == stacks({"items": kept}), (stacks(after), stacks({"items": kept})))
        check(f"{name}: paid exactly the row's total ({row['total']})", paid == row["total"], (paid, row["total"]))
        check(f"{name}: the saved pack and purse, reopened, are what memory holds", reopened == after, (reopened, after))
    finally:
        g.close()


# ---- red before f872: a click on one stack of a kind sold every stack of it, the first stacks first
click_row("bandages x10 then x2, the x2 row", bandages(10, 2), 1)
click_row("bandages x2 then x10, the x10 row", bandages(2, 10), 1)
click_row("bandages x10 then x2, the x10 row", bandages(10, 2), 0)
click_row("bandages 10, 10, 3, the middle row", bandages(10, 10, 3), 1)
click_row("raw hides x10 then x4, the second row", lambda: [hide(10), hide(4)], 1)

# ---- pinned: what was already exact stays exact
click_row("three alike shirts, the middle row", lambda: [shirt(), shirt(), shirt()], 1)
click_row("one stack of seven bandages", bandages(7), 0)


# ---- pinned: a typed sale keeps its own path, as on_sell calls settle_sale (no exact)
def typed(name, build, what, count, words):
    g, shown = scene(build)
    try:
        w = g.scene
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
        shown.clear()
        w.on_sell(simlib.plain_reading(w, A(kind="sell", item=what, count=count, target=buyer.id)), words)     # (f878) a plain reading
        after = snapshot(w)
        said = " ".join(t for _, t in shown)
        reopened = snapshot(g.reopen(opening=False))
        return before, after, reopened, want, traded, said
    finally:
        g.close()


before, after, reopened, want, traded, said = typed("twelve bandages", bandages(10, 2), "bandage", 12, "I sell twelve bandages")
check("a typed sale of twelve bandages over stacks of 10 and 2 sells all twelve", held(before) == 12 and not after["items"], stacks(after))
check("...paid for twelve", after["coins"] - before["coins"] == want, (after["coins"] - before["coins"], want))
check("...and the save holds it", reopened == after, (reopened, after))

before, after, reopened, want, traded, said = typed("three shirts", lambda: [shirt(), shirt(), shirt()], "iron chain shirt", 3,
                                                   "I sell the three iron chain shirts")
check("f822's lot: a typed sale of three alike shirts takes all three", len(before["items"]) == 3 and not after["items"], stacks(after))
check("...as one sale: one Traded event, naming three", len(traded) == 1 and "three" in traded[0].item, [e.item for e in traded])
check("...the receipt says three", "Sold three iron chain shirts" in said, said)
check("...paid sell_total for three", after["coins"] - before["coins"] == want, (after["coins"] - before["coins"], want))
check("...and the save holds it", reopened == after, (reopened, after))

before, after, reopened, want, traded, said = typed("two of three shirts", lambda: [shirt(), shirt(), shirt()], "iron chain shirt", 2,
                                                   "I sell two iron chain shirts")
check("a typed sale of two of three alike shirts takes two and keeps one", len(after["items"]) == 1
      and stacks(after)[0] in stacks(before), (stacks(before), stacks(after)))
check("...one sale of two, paid sell_total for two", len(traded) == 1 and "two" in traded[0].item and after["coins"] - before["coins"] == want,
      ([e.item for e in traded], after["coins"] - before["coins"], want))
check("...and the save holds it", reopened == after, (reopened, after))


# ---- doc 45 rule 8: the exact path for a second character whom player_of serves is refused by its own guard, nothing moved
g, shown = scene(bandages(5))
try:
    w = g.scene
    buyer = w.best_buyer(w.pack[0], w.present)
    try:
        w.player_of("no_one_here")
        theirs = ""
    except ValueError as e:
        theirs = str(e)
    first = w.player_of(w.acting)
    other = simlib.stood_beside(w, "vessa")
    lot = inv.make_good("torch", 4)
    other.character.inventory = [lot]
    other.character.coins = first.character.coins + 777
    check("(the second's pack and purse differ from the first's, and the lot's uid is only in the second's pack)",
          lot.uid not in {i.uid for i in first.character.inventory} and other.character.coins != first.character.coins
          and other.character.inventory is not first.character.inventory)
    check("(player_of serves the second's record, so a refusal cannot be player_of's own)", w.player_of("vessa") is other)
    mine, theirs_before = snapshot(w), {"coins": other.character.coins, "items": [i.model_dump_json() for i in other.character.inventory]}
    saved, saved_second = g.store.player_text(), g.store.player_text("vessa")
    try:
        w.settle_sale("vessa", lot.uid, lot.quantity, buyer.id, exact=True)
        err = None
    except Exception as e:
        err = e
    check("an exact sale for a second character is refused with a ValueError", isinstance(err, ValueError), repr(err))
    check("...carrying the guard's own message, not player_of's", isinstance(err, ValueError) and "exact sale" in str(err)
          and str(err) != theirs, (str(err), theirs))
    check("...the first's pack and purse as they were", snapshot(w) == mine)
    check("...the second's pack and purse as they were", {"coins": other.character.coins,
                                                          "items": [i.model_dump_json() for i in other.character.inventory]} == theirs_before)
    check("...and the saved rows as they were", g.store.player_text() == saved and g.store.player_text("vessa") == saved_second)
    del w.player_of
    # an exact sale finds its lot by uid only: a name is no row
    before = snapshot(w)
    try:
        sold = w.settle_sale(w.acting, "bandage", 1, buyer.id, exact=True)
    except Exception as e:
        sold = e
    check("an exact sale named by words, not a uid, is refused and nothing moves", sold is False and snapshot(w) == before, (sold, stacks(snapshot(w))))
finally:
    g.close()


# ---- the source: exact is keyword-only, the click asks for it, and the click no longer counts every stack
from scenes.world import WorldScene
sig = inspect.signature(WorldScene.settle_sale)
check("settle_sale still takes the seller's id and the buyer's id first", list(sig.parameters)[:5]
      == ["self", "seller_id", "what", "count", "buyer_id"], list(sig.parameters)[:5])
check("...and `exact` is keyword-only, off by default", "exact" in sig.parameters and sig.parameters["exact"].kind is inspect.Parameter.KEYWORD_ONLY
      and sig.parameters["exact"].default is False, sig)
tree = ast.parse(Path("scenes/shop_actions.py").read_text(encoding="utf-8"))
click = next(f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == "shop_click")
asks = [n for n in ast.walk(click) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "settle_sale"]
check("shop_click settles with exact=True", asks and all(any(k.arg == "exact" and isinstance(k.value, ast.Constant) and k.value.value is True
                                                              for k in n.keywords) for n in asks), [ast.unparse(n) for n in asks])
check("...and counts no other stack", not any(isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "stacked_count" for n in ast.walk(click)))

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
