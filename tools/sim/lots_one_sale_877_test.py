"""(f877) Several exact lots settle as one sale (docs/design/76a, section 3, as amended by section 11 item I). A deal's lots
((uid, count), ...) are checked before anything leaves (every lot, the first as every other, held in the seller's pack in the count
asked, lots naming one uid counted together, and of a kind the buyer buys, before bind_sale confirms the buyer), priced once by
price_lots (the lots grouped as a plain typed sale takes them, alike gear together and stacks of one good together, each group
sell_total once for its count), and settled as one sale on the deal's terms or not at all: one purse row, one Traded event, one
receipt naming every good, the barter used once, one transfer and one salvage a piece, the result's facts listing every lot.
A change to any lot, the first included, is refused alike: "That is no longer on offer." said once and nothing else, the line not
stopped, nothing in the refusals log, one refusal row kept to the seller, nothing moved.
Cases, red before f877 unless marked pinned: two lots with the barter up, both paid at the bonus; ten alike daggers as lots of one,
and three torch stacks of one each, priced as the plain typed sale of the same goods and not piece by piece; a stale lot among three
(gone, short, the price or the count moved), the first lot gone and the first lot short; a buyer no longer here (known: bind_sale's
own line, a card never reaches it); a lot the buyer does not buy, and a first lot of that kind; part of a stack, the rest kept under
its uid; two lots naming one uid, settled as one lot of their sum when the pack holds it and refused (never a take that falls short)
when it does not, merging them when a deal is built being f878's; three alike shirts with the salvager passive, salvaged once a
piece, as the plain typed sale of three is (pinned); finish_sale with `paid` taken as given and with `pieces` recorded each; the
misuses refused with a ValueError before anything is said (no buyer, the seller as buyer, no terms, no lot, what and count not the
first lot's, a deal's pieces with no paid); the source (pinned: finish_sale only in settle_sale, one purse.move of kind sale,
use_barter once; red: the new parameters, and the new helpers moving and saying nothing); doc 45 rule 8, a second character stood
beside and not acting: settle_sale with lots and price_lots both raise the guard's ValueError before player_of is asked, nothing
moved in either record.
Run: python tools/sim/lots_one_sale_877_test.py"""
import ast
import inspect
import os
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
simlib.install(simlib.Stub("warrior", 7))
shown = simlib.quiet_console()
from core.models import Passive, PowerTier
from engine import inventory as inv, items, ledger, money, refusals
from scenes import shop_actions
from game_files import game_files

SaleTerms = shop_actions.SaleTerms
STALE = "That is no longer on offer."

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def case(name, body):
    """One case of the table: a case that raises is a failure of that case, and the rest still run."""
    try:
        body()
    except Exception as e:
        check(f"{name}: runs to its end", False, f"{type(e).__name__}: {e}")


g = simlib.campaign("lots_one_sale_877", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
for n in ws.present:
    simlib.view(n, ws.acting).met = True
simlib.notes_seen(ws)
me = ws.player_of(ws.acting)
c = me.character
role_of = lambda role: next((n for n in ws.present if n.role == role), None)
smith, hunter, herb = role_of("smith"), role_of("hunter"), role_of("herbalist")
check("(Parth has a smith, a hunter and a herbalist)", None not in (smith, hunter, herb))

traded = []
_notice = ws.notice
def witness(e, *a):
    if type(e).__name__ == "Traded":
        traded.append(e)
    return _notice(e, *a)
ws.notice = witness


def good(gid, n, uid):
    return inv.make_good(gid, n).model_copy(update={"uid": uid})


def hide(n, uid):
    m = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    return items.make_raw(m).model_copy(update={"quantity": n, "uid": uid})


SHIRT = items.make(next(b for b in items.CATALOG.values() if not b.is_weapon and b.slot not in ("neck", "ring")).id, "common", 1,
                   name="iron chain shirt")
DAGGER = items.make("dagger", "common", 2)


def gear(proto, uid):
    return proto.model_copy(deep=True, update={"uid": uid})


def fresh(*goods):
    """The pack holding exactly these, in this order, their uids kept; a full purse, no barter, no question, the line not stopped."""
    ws.pack.clear()
    for it in goods:
        ws.pack.append(it.model_copy(deep=True))
    c.coins = money.to_smallest(gold=5)
    ws.fld.pop("barter", None)
    store.clear_question()
    ws.halted = False
    store.save_player(ws.player_of(ws.acting))
    ledger.begin()


def snap() -> dict:
    return {"coins": c.coins, "items": [i.model_dump_json() for i in ws.pack]}


def saved() -> dict:
    s = store.load_player().character
    return {"coins": s.coins, "items": [i.model_dump_json() for i in s.inventory]}


def held() -> list:
    return [(i.uid, i.quantity) for i in ws.pack]


def total_of(*groups):
    """The test's own sum: each group sell_total once, for its count, as a plain typed sale prices it."""
    return sum(ws.sell_total(item, buyer, n) for item, buyer, n in groups)


def receipt(words, buyer, paid):
    return f"Sold {words} to {buyer.label(ws.acting)} for {money.fmt(paid)}. Purse: {money.fmt(c.coins)}"


def settle(lots, buyer, total, *, qty=None, text="I settle the deal", quiet=True, plain=None):
    """settle_sale for a deal's lots on its terms (or, `plain`, a plain typed sale of (words, count)), inside one operation, and
    everything it did."""
    lots = [tuple(x) for x in lots]
    before, was, k, t0, logged = snap(), saved(), len(shown), len(traded), len(refusals.SESSION)
    ws.halted = False
    ledger.begin()
    r = SimpleNamespace(got=None, err=None)
    with ws.operation("test", text) as op:
        try:
            if plain is not None:
                r.got = ws.settle_sale(ws.acting, plain[0], plain[1], buyer.id, text, quiet)
            else:
                terms = SaleTerms(sum(n for _, n in lots) if qty is None else qty, total)
                r.got = ws.settle_sale(ws.acting, lots[0][0], lots[0][1], buyer.id, text, quiet, lots=lots, terms=terms)
        except Exception as e:
            r.err = e
    r.op, r.before, r.was, r.after, r.saved = op, before, was, snap(), saved()
    r.halted, r.logged = ws.halted, refusals.SESSION[logged:]
    r.refusals = [row for row in op.rows if row.get("kind") == "refused"]
    r.lines = [t for _, t in shown[k:]]
    r.receipts = [t for t in r.lines if t.startswith("Sold ")]
    r.sales = [row for row in op.rows if row.get("why") == "sale"]
    r.traded = traded[t0:]
    r.paid = r.after["coins"] - r.before["coins"]
    r.salvaged = [t for t in r.lines if t.startswith("Salvaged:")]
    return r


def refused(name, r):
    check(f"{name}: refused, nothing raised", r.got is False and r.err is None, (r.got, repr(r.err)))
    check(f"{name}: ...\"{STALE}\" said once, and nothing else", r.lines == [STALE], r.lines)
    check(f"{name}: ...the line not stopped, nothing in the refusals log, one refusal row kept to the seller",
          r.halted is False and not r.logged and [x.get("visible_to") for x in r.refusals] == [[f"character:{ws.acting}"]],
          (r.halted, r.logged, [x.get("visible_to") for x in r.refusals]))
    check(f"{name}: ...the pack and the purse as they were, and the save", r.after == r.before and r.saved == r.before,
          (r.before["coins"], r.after["coins"], len(r.before["items"]), len(r.after["items"])))
    check(f"{name}: ...no sale row, no Traded event, no receipt, nothing salvaged, the step not undone", not r.sales and not r.traded
          and not r.receipts and not r.salvaged and r.op.state == "committed", (r.sales, r.traded, r.receipts, r.op.state))


def one_sale(name, r, paid, words, buyer):
    check(f"{name}: settles, nothing raised, the step stands", r.got is True and r.err is None and r.op.state == "committed",
          (r.got, repr(r.err), r.op.state))
    check(f"{name}: ...paid {paid} once: one purse row of that amount", r.paid == paid and [s["amount"] for s in r.sales] == [paid],
          (r.paid, [s.get("amount") for s in r.sales]))
    check(f"{name}: ...one Traded event, naming the goods ({words}), for that amount", len(r.traded) == 1 and r.traded[0].item == words
          and r.traded[0].coins == paid, [(e.item, e.coins) for e in r.traded])
    check(f"{name}: ...one receipt: \"{receipt(words, buyer, paid)}\"", r.receipts == [receipt(words, buyer, paid)], r.receipts)
    check(f"{name}: ...the purse row says the goods once", len(r.sales) == 1 and words in r.sales[0].get("say", ""), r.sales)
    check(f"{name}: ...and the save holds what memory holds", r.saved == r.after)


# ---- 1. red: two lots with the barter up: one sale at the bonus price for both
def two_lots_barter():
    name = "two lots, the barter up"
    fresh(good("bandage", 2, "bandage0002"), good("torch", 3, "torch00003"))
    A, B = ws.pack
    plain, second_plain = total_of((A, herb, 2), (B, herb, 3)), total_of((B, herb, 3))
    ws.field_barter(SimpleNamespace(tier="moderate"), None, "")
    bonus = total_of((A, herb, 2), (B, herb, 3))
    lot_by_lot = total_of((A, herb, 2)) + second_plain
    check(f"{name}: (the case can tell: {plain} with no bonus, {bonus} with it on both, {lot_by_lot} lot by lot, the first payment "
          "spending it)", plain < lot_by_lot < bonus, (plain, lot_by_lot, bonus))
    groups = ws.price_lots(ws.acting, [(A.uid, 2), (B.uid, 3)], herb)
    check(f"{name}: price_lots gives two groups, each priced once with the bonus, adding up to {bonus}",
          [([(i.uid, n) for i, n in grp], t) for grp, t in groups] == [([(A.uid, 2)], ws.sell_total(A, herb, 2)), ([(B.uid, 3)], ws.sell_total(B, herb, 3))]
          and sum(t for _, t in groups) == bonus, groups)
    words = f"{inv.label(A)} and {inv.label(B)}"
    check(f"{name}: (the goods in words: \"{words}\")", words == "bandage x2 and torch x3", words)
    r = settle([(A.uid, 2), (B.uid, 3)], herb, bonus)
    one_sale(name, r, bonus, words, herb)
    check(f"{name}: ...the barter used once: \"Your bargaining pays off.\" said once, and spent", r.lines.count("Your bargaining pays off.") == 1
          and not ws.barter_pct(), (r.lines, ws.barter_pct()))
    check(f"{name}: ...both lots left the pack", r.after["items"] == [], held())
    check(f"{name}: ...one transfer a lot, out", [(w, f, x) for w, f, x, _ in r.op.transfers] == [(ws.acting, "out", "bandage x2"), (ws.acting, "out", "torch x3")],
          r.op.transfers)
    check(f"{name}: ...the result's facts list every lot", r.op.result_facts.get("lots") == [{"uid": A.uid, "qty": 2}, {"uid": B.uid, "qty": 3}]
          and r.op.result_facts.get("paid") == bonus and r.op.result_facts.get("buyer") == herb.id and r.op.result_facts.get("quantity") == 5,
          r.op.result_facts)
    print(f"      [{name}] {r.receipts}")


case("two lots, the barter up", two_lots_barter)


# ---- 2. red: alike pieces and stacks of one good, as lots, priced as the plain typed sale of the same goods, not piece by piece
def priced_as_plain():
    name = "ten alike daggers as lots of one"
    daggers = [gear(DAGGER, f"dagger{i:04d}") for i in range(10)]
    fresh(*daggers)
    lot = ws.sell_total(DAGGER, smith, 10)
    each = 10 * ws.sell_total(DAGGER, smith, 1)
    check(f"{name}: (the case can tell: the lot of ten fetches {lot}, ten pieces priced one by one {each})", lot != each, (lot, each))
    groups = ws.price_lots(ws.acting, [(d.uid, 1) for d in daggers], smith)
    check(f"{name}: price_lots gives one group of the ten, priced once at {lot}", len(groups) == 1 and len(groups[0][0]) == 10
          and groups[0][1] == lot, [(len(grp), t) for grp, t in groups])
    words = ws.counted(DAGGER, 10)
    r = settle([(d.uid, 1) for d in daggers], smith, lot)
    one_sale(name, r, lot, words, smith)
    check(f"{name}: ...all ten left the pack", r.after["items"] == [], held())
    fresh(*daggers)
    p = settle([], smith, 0, plain=("dagger", 10), text="I sell the ten daggers")
    check(f"{name}: the plain typed sale of the ten pays the same ({p.paid}) with the same receipt", p.got is True and p.paid == lot == r.paid
          and p.receipts == r.receipts, (p.paid, r.paid, p.receipts, r.receipts))

    name = "three torch stacks of one each as lots"
    torches = [good("torch", 1, f"torch{i:05d}") for i in range(3)]
    fresh(*torches)
    lot = ws.sell_total(torches[0], herb, 3)
    each = 3 * ws.sell_total(torches[0], herb, 1)
    check(f"{name}: (the case can tell: three torches fetch {lot}, one by one {each})", lot != each, (lot, each))
    groups = ws.price_lots(ws.acting, [(t.uid, 1) for t in torches], herb)
    check(f"{name}: price_lots gives one group of the three stacks, priced once at {lot}", len(groups) == 1 and groups[0][1] == lot
          and [i.uid for i, _ in groups[0][0]] == [t.uid for t in torches], groups)
    r = settle([(t.uid, 1) for t in torches], herb, lot)
    one_sale(name, r, lot, "torch x3", herb)
    fresh(*torches)
    p = settle([], herb, 0, plain=("torch", 3), text="I sell three torches")
    check(f"{name}: the plain typed sale of three torches pays the same ({p.paid}) with the same receipt", p.got is True and p.paid == lot == r.paid
          and p.receipts == r.receipts, (p.paid, r.paid, p.receipts, r.receipts))


case("alike goods priced as a plain sale", priced_as_plain)


# ---- 3. red: a stale lot among three: refused, nothing moves (half a deal never settles)
def stale_among_three():
    goods = (good("bandage", 2, "bandage0002"), good("torch", 3, "torch00003"), good("silverleaf", 4, "silver0004"))
    lots = [("bandage0002", 2), ("torch00003", 3), ("silver0004", 4)]

    def deal_total():
        A, B, S = ws.pack
        return total_of((A, herb, 2), (B, herb, 3), (S, herb, 4))

    fresh(*goods)
    t = deal_total()
    ws.field_barter(SimpleNamespace(tier="moderate"), None, "")
    t_bonus = deal_total()
    ws.pack.remove(ws.pack[1])
    r = settle(lots, herb, t_bonus)
    refused("the middle lot gone (the barter up)", r)
    check("the middle lot gone: ...the barter not spent", ws.barter_pct() > 0, ws.barter_pct())

    fresh(*goods)
    ws.pack[2].quantity = 3
    refused("the last lot short (three silverleaf held, four in the deal)", settle(lots, herb, t))

    fresh(*goods)
    refused("the price moved (the deal's total one off)", settle(lots, herb, t + 1))

    fresh(*goods)
    refused("the count moved (the deal's count one off)", settle(lots, herb, t, qty=8))

    fresh(*goods)
    ws.pack.remove(ws.pack[0])
    refused("the first lot gone, refused as any other lot is", settle(lots, herb, t))

    fresh(*goods)
    ws.pack[0].quantity = 1
    refused("the first lot short (one bandage held, two in the deal), refused as any other lot is", settle(lots, herb, t))

    # Known, bind_sale's: a buyer no longer here is refused with f822's own line; f878 closes a deal whose buyer has gone before it
    # settles (doc 76a 4.3), so a card never reaches it.
    from engine import retrieval, told
    away = next(n for n in retrieval.people_in_town(store, ws.world, "parth") if n.id not in {p.id for p in ws.present})
    fresh(*goods)
    r = settle(lots, away, t)
    check("(known) a buyer not here: bind_sale's own line (sale_not_here), nothing moved", r.got is False and r.err is None
          and r.lines == [told.say("sale_not_here", store.meta.turn, name=away.label(ws.acting))] and r.after == r.before
          and not r.sales and not r.traded, (r.got, repr(r.err), r.lines))


case("a stale lot among three", stale_among_three)


# ---- 4. red: a lot the buyer does not buy: refused, nothing moves
def not_bought():
    fresh(good("bandage", 2, "bandage0002"), hide(1, "hide000001"))
    A, H = ws.pack
    check("(the herbalist buys bandages and not hides)", ws.buys(herb, inv.category(A)) and not ws.buys(herb, inv.category(H)))
    t = total_of((A, herb, 2), (H, herb, 1))
    refused("a hide among the lots, the herbalist the buyer", settle([(A.uid, 2), (H.uid, 1)], herb, t))
    fresh(hide(1, "hide000001"), good("bandage", 2, "bandage0002"))
    refused("the first lot of a kind the buyer does not buy, refused as any other lot is",
            settle([("hide000001", 1), ("bandage0002", 2)], herb, t))


case("a lot the buyer does not buy", not_bought)


# ---- 5. red: part of a stack: the part sells, the rest kept under its uid
def part_of_stack():
    name = "three of ten bandages and two of five torches"
    fresh(good("bandage", 10, "bandage0010"), good("torch", 5, "torch00005"))
    A, B = ws.pack
    t = total_of((A, herb, 3), (B, herb, 2))
    r = settle([(A.uid, 3), (B.uid, 2)], herb, t)
    one_sale(name, r, t, "bandage x3 and torch x2", herb)
    check(f"{name}: ...the rest kept, each under its own uid", held() == [("bandage0010", 7), ("torch00005", 3)], held())
    lots = r.op.result_facts.get("lots") or []
    check(f"{name}: ...the result's facts list both parts sold, by count", [x.get("qty") for x in lots] == [3, 2], r.op.result_facts)


case("part of a stack", part_of_stack)


# ---- 6. red: two lots naming one uid (f878 merges them when a deal is built): settled as one lot of their sum, or refused
def one_uid_twice():
    name = "two lots of one stack of ten (2 and 3)"
    fresh(good("bandage", 10, "bandage0010"))
    A = ws.pack[0]
    t = total_of((A, herb, 5))
    groups = ws.price_lots(ws.acting, [(A.uid, 2), (A.uid, 3)], herb)
    check(f"{name}: price_lots prices them as one group of five", [(len(grp), t_) for grp, t_ in groups] == [(2, t)], groups)
    r = settle([(A.uid, 2), (A.uid, 3)], herb, t)
    one_sale(name, r, t, "bandage x5", herb)
    check(f"{name}: ...five left under the stack's uid", held() == [("bandage0010", 5)], held())

    fresh(good("bandage", 4, "bandage0004"))
    A = ws.pack[0]
    r = settle([(A.uid, 2), (A.uid, 3)], herb, total_of((A, herb, 5)))
    refused("two lots of one stack of four (2 and 3: each held alone, not both)", r)

    fresh(gear(SHIRT, "shirt00001"))
    S = ws.pack[0]
    refused("one shirt named in two lots", settle([(S.uid, 1), (S.uid, 1)], smith, total_of((S, smith, 2))))


case("two lots naming one uid", one_uid_twice)


# ---- 7. red: three alike shirts as lots, the salvager passive: salvaged once a piece, as the plain typed sale of three (pinned)
def salvaged_once_a_piece():
    c.passives.append(Passive(id="f877_salvager", name="Salvager", description="d", tier=PowerTier.LIGHT, mechanic="salvager", value=1))
    try:
        check("(the character salvages, and a shirt has a material to give back)", ws.owns("salvager") and bool(SHIRT.material), SHIRT.material)
        shirts = [gear(SHIRT, f"shirt{i:05d}") for i in range(3)]

        def raw_back() -> int:
            return sum(i.quantity for i in ws.pack if i.base == "raw_material" and i.material == SHIRT.material)

        fresh(*shirts)
        t = ws.sell_total(SHIRT, smith, 3)
        p = settle([], smith, 0, plain=("iron chain shirt", 3), text="I sell the three shirts")
        check("(pinned) the plain typed sale of three alike shirts salvages three, one a piece", p.got is True and raw_back() == 3
              and len(p.salvaged) == 3, (p.got, raw_back(), p.salvaged))
        name = "three alike shirts as lots"
        fresh(*shirts)
        r = settle([(s.uid, 1) for s in shirts], smith, t)
        one_sale(name, r, t, ws.counted(SHIRT, 3), smith)
        check(f"{name}: ...salvaged once a piece: three units back, three lines", raw_back() == 3 and len(r.salvaged) == 3, (raw_back(), r.salvaged))
        check(f"{name}: ...the pack holds only what was salvaged", [i.base for i in ws.pack] == ["raw_material"], held())
        check(f"{name}: ...one transfer out a piece (the salvage's own come in)", [x for _, f, x, _ in r.op.transfers if f == "out"]
              == ["iron chain shirt"] * 3, r.op.transfers)
        check(f"{name}: ...the result's facts list every piece", [x.get("uid") for x in r.op.result_facts.get("lots") or []]
              == [s.uid for s in shirts], r.op.result_facts)
        check(f"{name}: ...and the same receipt words and price as the plain typed sale", r.paid == p.paid
              and [x.split(". Purse")[0] for x in r.receipts] == [x.split(". Purse")[0] for x in p.receipts], (r.receipts, p.receipts))
    finally:
        c.passives = [x for x in c.passives if x.id != "f877_salvager"]


case("three alike shirts, salvaged", salvaged_once_a_piece)


# ---- 8. finish_sale: `paid` as given is not priced again (red); a plain call is as before (pinned)
def finish_given():
    fresh(good("bandage", 2, "bandage0002"))
    A = ws.pack.pop(0)
    worth = ws.sell_total(A, herb)
    coins, out = c.coins, SimpleNamespace(got=None, err=None)
    with ws.operation("test", "finish") as op:
        try:
            out.got = ws.finish_sale(A, herb, quiet=True, paid=worth + 7)
        except Exception as e:
            out.err = e
    check("finish_sale with paid given pays it as given, not sell_total again", out.got == worth + 7 and c.coins - coins == worth + 7,
          (out.got, c.coins - coins, worth, repr(out.err)))
    fresh(good("bandage", 2, "bandage0002"))
    A = ws.pack.pop(0)
    with ws.operation("test", "finish") as op:
        ws.finish_sale(A, herb, quiet=True)
    check("(pinned) a plain finish_sale: one transfer, and the facts of before, with no lots", [x for _, _, x, _ in op.transfers] == ["bandage x2"]
          and op.result_facts == {"sold": A.uid, "quantity": 2, "paid": ws.sell_total(A, herb), "buyer": herb.id}, (op.transfers, op.result_facts))


case("finish_sale's paid and pieces", finish_given)


# ---- 8b. red: a sale of lots is a deal's: its first lot as what and count, its buyer named, its terms given; a deal's pieces are
# paid its total. Never f822's question for its first lot alone, never an IndexError, never sell_total of the first piece alone
def lots_named_and_agreed():
    fresh(good("bandage", 2, "bandage0002"), good("torch", 3, "torch00003"))
    t = total_of((ws.pack[0], herb, 2), (ws.pack[1], herb, 3))
    two = [("bandage0002", 2), ("torch00003", 3)]
    before, k, logged = snap(), len(shown), len(refusals.SESSION)
    sale = ws.settle_sale
    for how, call in (("no buyer named", lambda: sale(ws.acting, "bandage0002", 2, "", lots=two, terms=SaleTerms(5, t))),
                      ("the seller named as the buyer", lambda: sale(ws.acting, "bandage0002", 2, ws.acting, lots=two, terms=SaleTerms(5, t))),
                      ("no terms", lambda: sale(ws.acting, "bandage0002", 2, herb.id, lots=two)),
                      ("no lot at all, on terms of nothing", lambda: sale(ws.acting, "bandage0002", 2, herb.id, lots=[], terms=SaleTerms(0, 0))),
                      ("what and count not the first lot's", lambda: sale(ws.acting, "torch00003", 3, herb.id, lots=two, terms=SaleTerms(5, t))),
                      ("count not the first lot's", lambda: sale(ws.acting, "bandage0002", 1, herb.id, lots=two, terms=SaleTerms(5, t)))):
        ws.halted = False
        try:
            call()
            err = None
        except Exception as e:
            err = e
        check(f"lots with {how}: a ValueError, before anything is checked or said", isinstance(err, ValueError) and "deal" in str(err), repr(err))
    check("...nothing moved, nothing said, no row, no refusals log, no question asked, the line not stopped", snap() == before
          and len(shown) == k and not ledger.this_turn() and len(refusals.SESSION) == logged and store.load_question() is None
          and not ws.halted, (ledger.this_turn(), store.load_question()))
    A = ws.pack.pop(0)
    coins, out = c.coins, SimpleNamespace(err=None)
    with ws.operation("test", "finish") as op:
        try:
            ws.finish_sale(A, herb, quiet=True, pieces=(A,))
        except Exception as e:
            out.err = e
    check("finish_sale with pieces and no paid: a ValueError, nothing paid", isinstance(out.err, ValueError) and c.coins == coins
          and not [x for x in op.rows if x.get("why") == "sale"], (repr(out.err), c.coins - coins))


case("a sale of lots names its buyer and its terms", lots_named_and_agreed)


# ---- 9. the source
def source():
    from scenes.world import WorldScene
    P = inspect.Parameter
    sig = inspect.signature(WorldScene.settle_sale)
    check("settle_sale takes `lots` by keyword only, None by default, after `terms`", list(sig.parameters)[-3:] == ["exact", "terms", "lots"]
          and sig.parameters["lots"].kind is P.KEYWORD_ONLY and sig.parameters["lots"].default is None, sig)
    fsig = inspect.signature(WorldScene.finish_sale)
    check("finish_sale takes `paid` (None) and `pieces` (()) by keyword only", "paid" in fsig.parameters and "pieces" in fsig.parameters
          and fsig.parameters["paid"].kind is P.KEYWORD_ONLY and fsig.parameters["paid"].default is None
          and fsig.parameters["pieces"].kind is P.KEYWORD_ONLY and fsig.parameters["pieces"].default == (), fsig)
    psig = inspect.signature(WorldScene.price_lots) if hasattr(WorldScene, "price_lots") else None
    check("price_lots takes the seller's id, the lots and the buyer", psig is not None and list(psig.parameters) == ["self", "seller_id", "lots", "buyer"], psig)

    def called(fn) -> list[str]:
        return [n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(fn) if isinstance(n, ast.Call)]

    ROOT = Path(__file__).resolve().parents[2]
    calls, sale_moves, barters = [], [], []
    for rel in game_files(with_tools=True):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            names = called(fn)
            if "finish_sale" in names:
                calls.append((rel.as_posix(), fn.name))
            if rel.as_posix() == "scenes/shop_actions.py" and fn.name in ("settle_sale", "finish_sale", "bind_sale", "price_lots"):
                barters.append((fn.name, names.count("use_barter")))
            for n in ast.walk(fn):
                if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "move" and getattr(n.func.value, "id", "") == "purse":
                    kinds = list(n.args[2:3]) + [k.value for k in n.keywords if k.arg == "kind"]
                    if any(isinstance(k, ast.Constant) and k.value == "sale" for k in kinds):
                        sale_moves.append((rel.as_posix(), fn.name))
    check("(pinned) finish_sale is called only inside settle_sale", calls == [("scenes/shop_actions.py", "settle_sale")], calls)
    check("(pinned) exactly one purse.move of kind 'sale', in finish_sale", sale_moves == [("scenes/shop_actions.py", "finish_sale")], sale_moves)
    check("(pinned) on a sale's path the barter is used once, in finish_sale (bind_sale, settle_sale and price_lots use none)",
          dict(barters).get("finish_sale") == 1 and sum(n for f, n in barters if f != "finish_sale") == 0, barters)
    shop = ast.parse((ROOT / "scenes" / "shop_actions.py").read_text(encoding="utf-8"))
    settle_fn = next(f for f in ast.walk(shop) if isinstance(f, ast.FunctionDef) and f.name == "settle_sale")
    removes = [ast.unparse(n) for n in ast.walk(settle_fn) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "remove"]
    check("(pinned) settle_sale takes nothing out of a pack by identity but f822's gear lot (pack.remove(one), reagent_stack_740's table)",
          removes == ["pack.remove(one)"], removes)
    fns = {f.name: f for f in ast.walk(shop) if isinstance(f, ast.FunctionDef)}
    PURE = ("deal_seller", "bind_lots", "price_lots", "priced_groups", "sold_together", "group_words")
    MOVES = {"remove", "pop", "clear", "take", "take_item", "take_stack", "move", "move_lots", "finish_sale", "transfer", "save_player",
             "use_barter", "salvage", "known_work_sold", "notice", "to_pack", "add"}
    SAYS = {"refuse", "refuse_for", "stale_offer", "note", "action_result", "ask_next", "narrate", "say"}
    check(f"{', '.join(PURE)} are there and move nothing: no remove, take, take_item, purse.move, finish_sale, transfer, save or payment",
          all(p in fns for p in PURE) and not {p: sorted(MOVES & set(called(fns[p]))) for p in PURE if p in fns and MOVES & set(called(fns[p]))},
          {p: sorted(MOVES & set(called(fns[p]))) for p in PURE if p in fns})
    check("...and say nothing: no refusal, note, result line, question or passage (settle_sale says the stale line)",
          all(p in fns for p in PURE) and not any(SAYS & set(called(fns[p])) for p in PURE if p in fns),
          {p: sorted(SAYS & set(called(fns[p]))) for p in PURE if p in fns})


case("the source", source)


# ---- 10. doc 45 rule 8: a second character stood beside, not acting
def rule_8():
    fresh(good("bandage", 5, "bandage0005"))
    second = simlib.stood_beside(ws, "vessa")
    try:
        theirs = good("bandage", 4, "vessa00004")
        second.character.inventory = [theirs]
        second.character.coins = c.coins + 777

        def both():
            return (c.coins, [i.model_dump_json() for i in ws.player_of(ws.acting).character.inventory],
                    second.character.coins, [i.model_dump_json() for i in second.character.inventory],
                    store.player_text(), store.player_text("vessa"))

        was = both()
        served, asked_for = ws.player_of, []

        def spied(call):
            ws.player_of = lambda who: (asked_for.append(who), served(who))[1]
            try:
                return call(), None
            except Exception as e:
                return None, e
            finally:
                ws.player_of = served

        t = ws.sell_total(theirs, herb, 2)
        got, err = spied(lambda: ws.settle_sale("vessa", theirs.uid, 2, herb.id, lots=[(theirs.uid, 2)], terms=SaleTerms(2, t)))
        check("rule 8: settle_sale with lots for a second character raises the guard's ValueError (f872's, as deal_seller has it)",
              isinstance(err, ValueError) and "the acting character's" in str(err), repr(err))
        check("rule 8: ...before player_of is asked for anyone", asked_for == [], asked_for)
        check("rule 8: ...nothing moved in either record, nor in either save", both() == was)
        asked_for.clear()
        got, err = spied(lambda: ws.price_lots("vessa", [(theirs.uid, 2)], herb))
        check("rule 8: price_lots for a second character raises the guard's ValueError", isinstance(err, ValueError)
              and "the acting character's" in str(err), repr(err))
        check("rule 8: ...before player_of is asked for anyone", asked_for == [], asked_for)
        check("rule 8: ...nothing moved in either record, nor in either save", both() == was)
    finally:
        del ws.player_of


case("rule 8", rule_8)

g.close()
print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
