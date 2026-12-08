"""(f901) Change on the card (docs/design/76a section 7, approved by the owner on 2026-12-06; section 4.4's card, #deal, deal_click and
refresh_deal; section 8's page words "-" and "+"; section 12, A1 and the owner's rulings). Beside the card's rows the pane draws [-] and
[+]; each sends the per-lot command #deal change <id> <uid> <qty>. A change is taken only for a deal that is open, of the family deal,
the acting character's, and that still stands (one that no longer stands is closed there, f900, and the click refused); the uid must
be one of the deal's lots and qty ASCII digits; a lot that moved under the card refreshes it, as Settle does, and the click is
refused. A raise stops at what the pack holds of that lot less what the character's other cards that stand hold of it (deal_room),
so by the owner's ruling (5) a raise never puts a piece on two cards, whichever lines made them; that cap never refuses a lowering. The
lot's count is set to qty, a lot at 0 dropped, the lots kept in their order; no lot left closes the deal at no cost (released,
no_deal) with the sale_declined line, as #deal no does; otherwise the deal is priced again by price_lots (set_deal through
deal_sheet), its opening minute and so its card's words kept, and saved; the pane redraws. A qty equal to the lot's count changes
nothing and says nothing. The card's rows are price_lots' groups, so a row may hold several lots (alike gear, one each; a stack split
over two lots): deal_sheet keeps each row's uids, and deal_cards gives each row its lots with `most`, how far a raise may take that
lot (deal_room: a read of the pack and the store, never a pricing: doc 45 rule 6); the page's [-] lowers the row's last lot by one,
its [+] raises the row's first lot with room by one and is off when no lot of the row has room.

Marks, as deal_card_878_test's and deal_lapse_900_test's: [red] fails on the f900 tree (where every #deal change is refused with the
stale line), for the fault named; [pinned] passes there and here; [guard] holds before and after, guarding a fault the feature could
bring (nothing moved, regard, the save). The buyer is Parth's herbalist with f878's two-lot deal (bandages and torches) unless a case
says otherwise; the smith takes two alike daggers (one row, two lots); the butcher and the quartermaster at the guild house both buy
hides, for the cases of ruling (5) (12 to 15, the review's). The page's logic is mirrored here (page_minus, page_plus) and its source
checked; the phone draws no buttons.
Run: python tools/sim/deal_change_901_test.py"""
import json
import os
import re
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from engine import inventory as inv, items, ledger, money, obligations, regard
from ui import console

NAME = "deal_change_901"
ROOT = Path(__file__).resolve().parents[2]
STALE = "That is no longer on offer."
# (f900) The owner's words, docs/design/76a section 8
LAPSE = "The offer of {goods} to {buyer} has lapsed. Nothing changed hands."

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


def case(name, body):
    """One case of the table: a case that raises is a failure of that case, and the rest still run."""
    try:
        body()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(f"{name}: runs to its end", False, f"{type(e).__name__}: {e}")


class Capture(simlib.Stub):
    """The stub, keeping each request as (title, its messages' text)."""
    def __init__(self, *a):
        super().__init__(*a)
        self.seen = []

    def chat(self, **k):
        self.seen.append((k["format"].get("title", "?"), "\n".join(str(m.get("content", "")) for m in k["messages"])))
        return super().chat(**k)

    def a_AuditVerdict(self, u, k):
        return {"matches": True, "reason": "it matches"}


def good(gid, n, uid):
    return inv.make_good(gid, n).model_copy(update={"uid": uid})


def hide(n, uid):
    m = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    return items.make_raw(m).model_copy(update={"quantity": n, "uid": uid})


BANDAGES, TORCHES = (lambda: good("bandage", 2, "bandage0002")), (lambda: good("torch", 3, "torch00003"))


def scene(name, goods=(), where="parth"):
    """A fresh campaign at `where` on the second morning (nine o'clock), everyone there met, the first-time notes seen, the pack
    holding exactly `goods` (their uids kept) and five gold; the statuses and the panels the game draws kept."""
    stub = Capture("warrior", 7)
    simlib.install(stub)
    shown = simlib.quiet_console()
    statuses, panels = [], []
    console.put("status_block", lambda *a, **k: statuses.append(dict(k)))
    console.put("panel", lambda name, data, *a, **k: panels.append((name, data)) or True)
    g = simlib.campaign(f"{NAME}_{name}", cls="warrior", seed=7, minutes=1500, location=where)
    w = g.scene
    w.enter(where)
    for npc in w.present:
        simlib.view(npc, w.acting).met = True
        g.store.save_npc(npc)
    simlib.notes_seen(w)
    w.pack.clear()
    for it in goods:
        w.pack.append(it.model_copy(deep=True))
    w.player_of(w.acting).character.coins = money.to_smallest(gold=5)
    g.store.save_player(w.player_of(w.acting))
    return SimpleNamespace(g=g, w=w, stub=stub, shown=shown, statuses=statuses, panels=panels)


def who(sc, role):
    return next((n for n in sc.w.present if n.role == role), None)


def line(sc, text, plan=None):
    """A typed line (or a pane's command) played through the game's loop: the lines it showed, the panels and statuses it drew."""
    sc.stub.plan = plan or [{"kind": "look"}]
    sc.stub.seen.clear()
    k, p, s = len(sc.shown), len(sc.panels), len(sc.statuses)
    sc.w.play(text)
    return SimpleNamespace(reqs=list(sc.stub.seen), lines=[t for _, t in sc.shown[k:]], panels=sc.panels[p:], statuses=sc.statuses[s:])


def sell(item, buyer, count=1):
    return {"kind": "sell", "item": item, "count": count, "target": buyer.id}


def deals(sc, who_=None) -> list:
    return obligations.open_ones(sc.g.store, "deal", who=who_ or sc.w.acting)


def proposed(name, goods=None, text="I sell the bandage and the torch to the herbalist.", plan=None):
    """A scene with a deal standing with the herbalist (f878's two-lot deal by default): (scene, herbalist, deal)."""
    sc = scene(name, goods or (BANDAGES(), TORCHES()))
    herb = who(sc, "herbalist")
    line(sc, text, plan or [sell("bandage", herb, 2), sell("torch", herb, 3)])
    d = deals(sc)
    return sc, herb, (d[0] if d else None)


def fresh(sc, deal):
    return sc.g.store.load_entity(deal.ref) if deal is not None else None


def lots_of(deal) -> list:
    return [(x["uid"], x["qty"]) for x in ((deal.data.get("terms") or {}).get("lots", []) if deal is not None else [])]


def record(sc, deal) -> tuple:
    """The deal as the store keeps it: its state, its cause, its terms and its history's length."""
    e = fresh(sc, deal)
    return (e.state, e.data.get("cause"), json.dumps(e.data.get("terms"), sort_keys=True), len(e.history)) if e is not None else None


def state(sc, deal) -> tuple:
    e = fresh(sc, deal)
    return (e.state, e.data.get("cause")) if e is not None else (None, None)


def price(sc, lots, buyer) -> int | None:
    try:
        return sum(t for _, t in sc.w.price_lots(sc.w.acting, lots, buyer))
    except LookupError:
        return None


def priced_right(sc, deal, lots, buyer) -> bool:
    """The deal holds exactly these lots, its total price_lots' for them and its rows price_lots' groups, named as the receipt names
    them and adding up to the total."""
    e = fresh(sc, deal)
    if e is None or lots_of(e) != lots:
        return False
    t, groups = e.data["terms"], sc.w.price_lots(sc.w.acting, lots, buyer)
    return (t["total"] == sum(x for _, x in groups) and [r["total"] for r in t["rows"]] == [x for _, x in groups]
            and [r["name"] for r in t["rows"]] == [sc.w.group_words(gr) for gr, _ in groups] and sum(r["total"] for r in t["rows"]) == t["total"])


def snap(sc) -> dict:
    c = sc.w.player_of(sc.w.acting).character
    return {"coins": c.coins, "items": [i.model_dump_json() for i in c.inventory]}


def saved(sc) -> dict:
    s = sc.g.store.load_player().character
    return {"coins": s.coins, "items": [i.model_dump_json() for i in s.inventory]}


def regard_of(sc, npc) -> tuple:
    return regard.of(sc.g.store.load_npc(npc.id), sc.w.acting).model_dump(), len(simlib.remembered(sc.g.store, npc.id))


def carried(sc) -> list[dict]:
    return list(getattr(sc.w.player_of(sc.w.acting), "carried", None) or [])


def leave(sc, npc) -> None:
    """The buyer steps away for the day (away_until): their row and the scene's copy, then who is here read again."""
    row = sc.g.store.load_npc(npc.id)
    row.away_until = sc.w.minutes + 600
    sc.g.store.save_npc(row)
    for n in sc.w.residents:
        if n.id == npc.id:
            n.away_until = row.away_until
    sc.w.refresh_present()


def mark(statuses):
    return statuses[-1].get("deals") if statuses else None


def drawn(r):
    """The first card of the last shop pane an input drew, None when the pane drew none, or 'no pane' when no shop pane was drawn."""
    cards = [d.get("deal") for n, d in r.panels if n == "shop"]
    return (cards[-1][0] if cards[-1] else None) if cards else "no pane"


def change(deal, uid, qty) -> str:
    return f"#deal change {deal.ref if deal is not None else 'obl:none'} {uid} {qty}"


def settle_words(deal) -> str:
    t = deal.data["terms"]
    return f"#deal settle {deal.ref} " + " ".join(f"{x['uid']}:{x['qty']}" for x in t["lots"]) + f" {t['total']}"


def declined() -> set:
    from engine import told
    return set(told.T.get("sale_declined") or [])


def card_of(sc, deal):
    return next((c for c in sc.w.deal_cards(sc.w.acting) if deal is not None and c["id"] == deal.ref), None)


def page_minus(card, row):
    """The page's [-] on a row, as app.js renderShop builds it: the row's last lot with a count above 0, lowered by one; None when
    there is none."""
    lot = next((x for x in reversed(row.get("lots") or []) if x["qty"] > 0), None)
    return f"#deal change {card['id']} {lot['uid']} {lot['qty'] - 1}" if lot else None


def page_plus(card, row):
    """The page's [+] on a row: the row's first lot with room (the pack holding more of it than the card), raised by one; None (the
    button off) when no lot of the row has room."""
    lot = next((x for x in row.get("lots") or [] if x["qty"] < x.get("most", 0)), None)
    return f"#deal change {card['id']} {lot['uid']} {lot['qty'] + 1}" if lot else None


# ---- 1. [red] a lot's count down by one, then up by one: the deal's lots, rows and total as price_lots gives them, saved, redrawn
def down_up():
    sc, herb, deal = proposed("down_up")
    try:
        before = snap(sc)
        r = line(sc, change(deal, "torch00003", 2))
        down = [("bandage0002", 2), ("torch00003", 2)]
        check("[red] the torches down by one: the deal holds bandage x2 and torch x2, priced by price_lots, its rows its groups adding up",
              priced_right(sc, deal, down, herb), (lots_of(fresh(sc, deal)), fresh(sc, deal).data["terms"] if deal else None))
        check("[red] ...still open, nothing said (no stale line)", state(sc, deal) == ("offered", None) and STALE not in r.lines, r.lines)
        card = drawn(r)
        check("[red] ...the pane redrawn with the changed card", isinstance(card, dict) and [(x["uid"], x["qty"]) for x in card["lots"]] == down
              and card["total"] == price(sc, down, herb), card)
        check("[guard] ...nothing moves, in memory or the save", snap(sc) == before and saved(sc) == before)
        w = sc.g.reopen()
        sc.w = w
        check("[red] ...the deal saved: reopened, it holds the changed lots and total", deal is not None and lots_of(fresh(sc, deal)) == down
              and fresh(sc, deal).data["terms"]["total"] == price(sc, down, herb), lots_of(fresh(sc, deal)))
        r = line(sc, change(deal, "torch00003", 3))
        up = [("bandage0002", 2), ("torch00003", 3)]
        check("[red] ...then up by one again: bandage x2 and torch x3, priced by price_lots, its rows adding up", priced_right(sc, deal, up, herb)
              and STALE not in r.lines, (lots_of(fresh(sc, deal)), r.lines))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
    finally:
        sc.g.close()


case("down and up", down_up)


# ---- 2. above what the pack holds: refused, the stale line once, nothing changes [pinned: the f900 tree refuses every change]; up to
# what it holds: taken [red]
def above_held():
    sc, herb, deal = proposed("above_held", goods=(good("bandage", 3, "bandage0003"), TORCHES()),
                              text="I sell two bandages and the torches to the herbalist.")
    try:
        check("(the case can tell: the deal holds two of the three bandages)", lots_of(deal) == [("bandage0003", 2), ("torch00003", 3)],
              lots_of(deal))
        was, before = record(sc, deal), snap(sc)
        for uid, qty, what in (("bandage0003", 4, "four bandages of three"), ("torch00003", 4, "four torches of three"),
                               ("torch00003", 99999999999999999999, "a count past any pack")):
            r = line(sc, change(deal, uid, qty))
            check(f"[pinned] {what}: refused, the stale line once and no other", r.lines == [STALE], r.lines)
            check(f"[pinned] ...nothing changes: the deal as it was, nothing moves", record(sc, deal) == was and snap(sc) == before
                  and saved(sc) == before, (record(sc, deal) == was, snap(sc) == before))
        r = line(sc, change(deal, "bandage0003", 3))
        check("[red] three bandages of three, the most: taken, priced by price_lots", priced_right(sc, deal, [("bandage0003", 3), ("torch00003", 3)], herb)
              and STALE not in r.lines, (lots_of(fresh(sc, deal)), r.lines))
    finally:
        sc.g.close()


case("above what is held", above_held)


# ---- 3. [red] a lot to 0: dropped, the others kept in their order, repriced; then [red] the last lot to 0 closes the deal at no cost
def to_zero():
    sc, herb, deal = proposed("to_zero")
    try:
        was, before = regard_of(sc, herb), snap(sc)
        r = line(sc, change(deal, "bandage0002", 0))
        check("[red] the bandages to 0: dropped, the torches kept, priced by price_lots", priced_right(sc, deal, [("torch00003", 3)], herb)
              and state(sc, deal) == ("offered", None) and STALE not in r.lines, (lots_of(fresh(sc, deal)), r.lines))
        card = drawn(r)
        check("[red] ...the card redrawn with one row", isinstance(card, dict) and [x["name"] for x in card["rows"]] == ["torch x3"], card)
        r = line(sc, change(deal, "torch00003", 0))
        check("[red] the last lot to 0: the deal closed, released for no_deal", state(sc, deal) == ("released", "no_deal"), state(sc, deal))
        check("[red] ...the existing line (sale_declined) said once, and no other", len(r.lines) == 1 and r.lines[0] in declined(), r.lines)
        check("[guard] ...nothing moves; regard, trust and memory unchanged", snap(sc) == before and saved(sc) == before
              and regard_of(sc, herb) == was, (snap(sc) == before, regard_of(sc, herb) == was))
        check("[red] ...the Shop mark gone, and no card drawn", mark(r.statuses) == 0 and drawn(r) in (None, "no pane")
              and sc.w.deal_cards(sc.w.acting) == [], (r.statuses[-1:], drawn(r)))
        check("[red] ...no deal of the character's left open", not deals(sc), [e.ref for e in deals(sc)])
    finally:
        sc.g.close()


def one_lot():
    """A one-lot deal (money named, so it waits on a card) taken to 0 at once: closed as No deal closes it."""
    sc = scene("one_lot", (BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        line(sc, "I sell the bandage to the herbalist for 10 silver.", [sell("bandage", herb, 2)])
        d = deals(sc)
        deal = d[0] if d else None
        check("(the case can tell: a one-lot card stands)", lots_of(deal) == [("bandage0002", 2)], lots_of(deal))
        before = snap(sc)
        r = line(sc, change(deal, "bandage0002", 0))
        check("[red] a one-lot card's lot to 0: closed, released for no_deal, the sale_declined line once, nothing moves",
              state(sc, deal) == ("released", "no_deal") and len(r.lines) == 1 and r.lines[0] in declined() and snap(sc) == before,
              (state(sc, deal), r.lines))
    finally:
        sc.g.close()


case("a lot to 0, and the last", to_zero)
case("a one-lot card to 0", one_lot)


# ---- 4. [red] the card's rows are price_lots' groups: a row holding several lots (a stack split over two lots; two alike daggers)
# gives its lots with `most`, and the page's [-] and [+] on it each change one lot, the total price_lots' and the rows adding up
def rows():
    sc = scene("split_stack", (good("bandage", 2, "bandageA01"), good("bandage", 3, "bandageB01")))
    try:
        herb = who(sc, "herbalist")
        line(sc, "I sell two bandages to the herbalist and two more to her.", [sell("bandage", herb, 2), sell("bandages", herb, 2)])
        d = deals(sc)
        deal = d[0] if d else None
        check("(the case can tell: one deal, a stack split over two lots, priced as one group)", lots_of(deal) == [("bandageA01", 2), ("bandageB01", 2)]
              and len(deal.data["terms"]["rows"]) == 1, (lots_of(deal), deal.data["terms"]["rows"] if deal else None))
        card = card_of(sc, deal)
        row = (card or {}).get("rows", [{}])[0]
        check("[red] deal_cards: the row gives its lots with what the pack holds of each (most)", row.get("lots") ==
              [{"uid": "bandageA01", "qty": 2, "most": 2}, {"uid": "bandageB01", "qty": 2, "most": 3}], row)
        check("[guard] ...the card's own lots as before: uid and qty, for Settle", card is not None and card["lots"] ==
              [{"uid": "bandageA01", "qty": 2}, {"uid": "bandageB01", "qty": 2}], card)
        plus = page_plus(card, row) if card else None
        check("[red] ...the page's [+] raises the first lot with room (the second stack) by one", plus == change(deal, "bandageB01", 3), plus)
        r = line(sc, plus or change(deal, "bandageB01", 3))
        check("[red] ...sent: bandage x5 on one row, priced by price_lots, the row adding up", priced_right(sc, deal,
              [("bandageA01", 2), ("bandageB01", 3)], herb) and [x["name"] for x in fresh(sc, deal).data["terms"]["rows"]] == ["bandage x5"]
              and STALE not in r.lines, (lots_of(fresh(sc, deal)), r.lines))
        card = card_of(sc, deal)
        row = (card or {}).get("rows", [{}])[0]
        check("[red] ...now the [+] is off, no lot of the row having room", card is not None and row.get("lots") and page_plus(card, row) is None,
              row)
        minus = page_minus(card, row) if card else None
        check("[red] ...the page's [-] lowers the row's last lot by one", minus == change(deal, "bandageB01", 2), minus)
        for qty in (2, 1, 0):
            line(sc, change(deal, "bandageB01", qty))
        check("[red] ...lowered to 0: the second stack dropped, bandage x2 left on the row, priced by price_lots",
              priced_right(sc, deal, [("bandageA01", 2)], herb) and (card_of(sc, deal) or {}).get("rows", [{}])[0].get("lots")
              == [{"uid": "bandageA01", "qty": 2, "most": 2}], lots_of(fresh(sc, deal)))
    finally:
        sc.g.close()
    dagger = items.make("dagger", "common", 2)
    sc = scene("alike", (dagger.model_copy(deep=True, update={"uid": "daggerA001"}), dagger.model_copy(deep=True, update={"uid": "daggerB001"})))
    try:
        smith = who(sc, "smith")
        name = items.display_name(sc.w.pack[0])
        line(sc, f"I sell a dagger to the smith and the other {name} to him too.", [sell("dagger", smith, 1), sell(name, smith, 1)])
        d = deals(sc)
        deal = d[0] if d else None
        check("(the case can tell: one deal, two alike daggers on one row)", lots_of(deal) == [("daggerA001", 1), ("daggerB001", 1)]
              and len(deal.data["terms"]["rows"]) == 1, lots_of(deal))
        card = card_of(sc, deal)
        row = (card or {}).get("rows", [{}])[0]
        check("[red] two alike daggers: the row's lots, one each, each the most the pack holds; the [+] off",
              row.get("lots") == [{"uid": "daggerA001", "qty": 1, "most": 1}, {"uid": "daggerB001", "qty": 1, "most": 1}]
              and page_plus(card, row) is None, row)
        minus = page_minus(card, row) if card else None
        r = line(sc, minus or change(deal, "daggerB001", 0))
        check("[red] ...the [-] drops the second dagger: one dagger left, priced by price_lots", minus == change(deal, "daggerB001", 0)
              and priced_right(sc, deal, [("daggerA001", 1)], smith) and STALE not in r.lines, (minus, lots_of(fresh(sc, deal)), r.lines))
        was = record(sc, deal)
        r = line(sc, change(deal, "daggerA001", 2))
        check("[pinned] ...a dagger raised to 2: refused, the stale line once, nothing changes", r.lines == [STALE] and record(sc, deal) == was,
              r.lines)
    finally:
        sc.g.close()


case("rows of several lots", rows)


# ---- 5. [red] Settle after a change sells exactly the changed counts: a part of a stack as a part, the rest staying in the pack; the
# purse moves by the new total
def settle_after():
    sc, herb, deal = proposed("settle_after", goods=(good("bandage", 5, "bandage0005"), TORCHES()),
                              text="I sell two bandages and the torches to the herbalist.")
    try:
        check("(the case can tell: the deal holds two of five bandages and the three torches)",
              lots_of(deal) == [("bandage0005", 2), ("torch00003", 3)], lots_of(deal))
        line(sc, change(deal, "bandage0005", 3))
        line(sc, change(deal, "torch00003", 2))
        lots = [("bandage0005", 3), ("torch00003", 2)]
        total, before = price(sc, lots, herb), snap(sc)
        check("[red] (changed: three bandages and two torches, at price_lots' total)", priced_right(sc, deal, lots, herb),
              lots_of(fresh(sc, deal)))
        e = fresh(sc, deal)
        r = line(sc, settle_words(e))
        c = sc.w.player_of(sc.w.acting).character
        left = sorted((i.good, i.quantity) for i in c.inventory)
        check(f"[red] Settle after the change: the purse moves by the new total ({total})", c.coins - before["coins"] == total,
              (c.coins - before["coins"], total))
        check("[red] ...exactly the changed counts sold: two bandages and one torch stay in the pack", left == [("bandage", 2), ("torch", 1)], left)
        receipt = f"Sold bandage x3 and torch x2 to {herb.label(sc.w.acting)} for {money.fmt(total or 0)}."
        check("[red] ...one receipt, for the changed goods", [t for t in r.lines if t.startswith("Sold ")][:1]
              and [t for t in r.lines if t.startswith("Sold ")][0].startswith(receipt) and len([t for t in r.lines if t.startswith("Sold ")]) == 1,
              [t for t in r.lines if t.startswith("Sold")])
        check("[guard] ...the deal closed, settled", state(sc, deal) == ("taken", "settled"), state(sc, deal))
        check("[guard] ...the save holds it", saved(sc) == snap(sc))
    finally:
        sc.g.close()


case("Settle after a change", settle_after)


# ---- 6. [red] a change that took keeps the card's words: its title, text and note picked by the deal's opening minute, even a minute on
def words_kept():
    sc, herb, deal = proposed("words_kept")
    try:
        card = card_of(sc, deal)
        words = (card["title"], card["text"], card["note"]) if card else None
        opened = deal.data["terms"]["opened"] if deal else None
        sc.g.store.meta.minutes = sc.w.minutes + 1                  # a minute on: a change re-picking its words by the clock would show
        sc.g.store.save_meta()
        line(sc, change(deal, "torch00003", 1))
        after = card_of(sc, deal)
        check("(the case can tell: the clock moved a minute, which picks other lines)", sc.w.minutes == 1501 and opened % 3 != 1501 % 3,
              (sc.w.minutes, opened))
        old, now = deal.data["terms"]["total"], price(sc, lots_of(fresh(sc, deal)), herb)
        check("[red] a change that took (torch x1) keeps the card's title and note, and the deal's opening minute",
              lots_of(fresh(sc, deal)) == [("bandage0002", 2), ("torch00003", 1)] and after is not None
              and (after["title"], after["note"]) == (words[0], words[2]) and fresh(sc, deal).data["terms"]["opened"] == opened,
              ((after["title"], after["note"]) if after else None, words, lots_of(fresh(sc, deal))))
        check("[red] ...and its text the same line, telling the new total the change moved to", after is not None and now != old
              and after["text"] == words[1].replace(money.words(old), money.words(now)), (after["text"] if after else None, words[1], now))
    finally:
        sc.g.close()


case("the card's words", words_kept)


# ---- 7. [red] a change on a deal that no longer stands (the buyer gone): refused, closed, the lapse fact carried (f900)
def lapsed():
    sc, herb, deal = proposed("lapsed")
    try:
        leave(sc, herb)
        before = snap(sc)
        r = line(sc, change(deal, "torch00003", 2))
        check("[pinned] a change after the buyer left: refused, the stale line once and no other", r.lines == [STALE], r.lines)
        check("[red] ...the deal closed, withdrawn for buyer_left", state(sc, deal) == ("withdrawn", "buyer_left"), state(sc, deal))
        check("[guard] ...nothing moves, its lots as they were", snap(sc) == before and saved(sc) == before
              and lots_of(fresh(sc, deal)) == [("bandage0002", 2), ("torch00003", 3)])
        said = LAPSE.format(goods="bandage x2 and torch x3", buyer=herb.label(sc.w.acting))
        check("[red] ...the lapse fact carried (f900), once", [e.get("say") for e in carried(sc)].count(said) == 1, carried(sc))
    finally:
        sc.g.close()


case("a change on a lapsed deal", lapsed)


# ---- 7b. (added) a lot that moved under the card (a bandage used since): the change refused [pinned], and the deal made true again, as
# Settle makes it (refresh_deal) [red]; a change on the card redrawn is then taken [red]
def moved_under():
    sc, herb, deal = proposed("moved_under")
    try:
        me = sc.w.player_of(sc.w.acting)
        for i in me.character.inventory:
            if i.uid == "bandage0002":
                i.quantity = 1
        sc.g.store.save_player(me)
        before = snap(sc)
        r = line(sc, change(deal, "torch00003", 2))
        check("[pinned] a change after a lot shrank under the card: refused, the stale line once and no other", r.lines == [STALE], r.lines)
        check("[red] ...the deal made true again: the bandage cut to the one held, the torches as they were, priced by price_lots",
              priced_right(sc, deal, [("bandage0002", 1), ("torch00003", 3)], herb) and state(sc, deal) == ("offered", None),
              lots_of(fresh(sc, deal)))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        r = line(sc, change(deal, "torch00003", 2))
        check("[red] ...then the change on the card redrawn is taken", priced_right(sc, deal, [("bandage0002", 1), ("torch00003", 2)], herb)
              and STALE not in r.lines, (lots_of(fresh(sc, deal)), r.lines))
    finally:
        sc.g.close()


case("a lot that moved under the card", moved_under)


# ---- 8. [pinned] a malformed change: refused, the stale line once, nothing changes
def malformed():
    sc, herb, deal = proposed("malformed", goods=(BANDAGES(), TORCHES(), hide(1, "hide000001")))
    try:
        check("(the case can tell: the hide is in the pack and not on the deal)", lots_of(deal) == [("bandage0002", 2), ("torch00003", 3)]
              and any(i.uid == "hide000001" for i in sc.w.pack), lots_of(deal))
        ref = deal.ref if deal is not None else "obl:none"
        was, before = record(sc, deal), snap(sc)
        for text, what in ((f"#deal change {ref} hide000001 1", "a uid of the pack not on the deal"),
                           (f"#deal change {ref} nosuch0001 1", "a uid of nothing"),
                           (f"#deal change {ref} torch00003 two", "a count in words"),
                           (f"#deal change {ref} torch00003 -1", "a count below 0"),
                           (f"#deal change {ref} torch00003 2.0", "a count with a point"),
                           (f"#deal change {ref} torch00003 {chr(0xFF12)}", "a count in digits that are not ASCII"),
                           (f"#deal change {ref} torch00003", "four parts"),
                           (f"#deal change {ref} torch00003 2 3", "six parts"),
                           (f"#deal change {ref} torch00003:2 2", "a lot in Settle's form"),
                           ("#deal change obl:none torch00003 2", "a deal of no such id")):
            r = line(sc, text)
            check(f"[pinned] {what}: refused, the stale line once and no other", r.lines == [STALE], r.lines)
            check(f"[pinned] ...nothing changes", record(sc, deal) == was and snap(sc) == before and saved(sc) == before, record(sc, deal))
    finally:
        sc.g.close()


case("a malformed change", malformed)


# ---- 9. [red] a change to the count the lot has: nothing changes and nothing is said, not even the stale line
def same_count():
    sc, herb, deal = proposed("same_count")
    try:
        was, before = record(sc, deal), snap(sc)
        r = line(sc, change(deal, "torch00003", 3))
        check("[red] the torches 'changed' to the three they are: no line at all", STALE not in r.lines and not r.lines, r.lines)
        check("[guard] ...nothing changes", record(sc, deal) == was and snap(sc) == before)
    finally:
        sc.g.close()


case("a change to the same count", same_count)


# ---- 10. doc 45 rule 8: a second character beside the acting one, with a deal of its own; the acting character sends a change for it
def rule_8():
    sc, herb, first = proposed("rule_8")
    w = sc.w
    second = simlib.stood_beside(w, "second")
    try:
        second.character.inventory = [good("bandage", 4, "second0004")]
        t = {"kind": "sale", "lots": [{"uid": "second0004", "qty": 4}], "rows": [{"name": "bandage x4", "total": 9}], "total": 9,
             "words": "I sell my bandages", "place": second.location, "input": None, "opened": w.minutes, "steps": [], "sure": False}
        with w.operation("test", "the second's deal"):
            theirs = obligations.open_(sc.g.store, "deal", herb.id, "second", "bandage x4", w.minutes, terms=t, key=f"deal:second:{herb.id}")
        check("(the case can tell: each character has one deal standing)", [e.ref for e in w.standing_deals(w.acting)] == [first.ref]
              and [e.ref for e in w.standing_deals("second")] == [theirs.ref])
        mine, held = record(sc, first), second.character.model_dump_json()
        for qty in (2, 0):
            was = record(sc, theirs)
            r = line(sc, change(theirs, "second0004", qty))
            check(f"[pinned] rule 8: the acting character's change of the second's deal (to {qty}): refused, the stale line once",
                  r.lines == [STALE], r.lines)
            check(f"[pinned] ...the second's deal unchanged, and their goods; the acting character's own deal unchanged",
                  record(sc, theirs) == was and second.character.model_dump_json() == held and record(sc, first) == mine,
                  (record(sc, theirs), record(sc, first) == mine))
        from scenes.world import WorldScene
        writes, rows, err = sc.g.store._writes, len(ledger.this_turn()), None
        try:
            w.change_deal("second", sc.g.store.load_entity(theirs.ref), ["#deal", "change", theirs.ref, "second0004", "0"])
        except Exception as e:
            err = e
        check("[pinned] change_deal for 'second', not acting, is refused by the deal guard's ValueError before anything (once it exists), "
              "and writes nothing", (not hasattr(WorldScene, "change_deal") or isinstance(err, ValueError) and "acting character" in str(err))
              and sc.g.store._writes == writes and len(ledger.this_turn()) == rows and state(sc, theirs) == ("offered", None), repr(err))
    finally:
        del w.player_of
        sc.g.close()


case("rule 8", rule_8)


# ---- 12 to 15. the owner's ruling (5): a raise never puts a piece on two cards, whichever lines made them (the review of f901). On the
# f900 tree every #deal change is refused, so a refused raise is pinned there; the cap the pane shows, a lowering and a raise taken once
# the other card is gone are red
def butcher_quarter(sc):
    return who(sc, "butcher"), who(sc, "quartermaster"), items.display_name(sc.w.pack[0])


def deal_with(sc, buyer):
    return next((e for e in deals(sc) if buyer is not None and e.links.get("npc") == buyer.id), None)


def row_lots(sc, deal) -> list | None:
    card = card_of(sc, deal)
    return (card or {}).get("rows", [{}])[0].get("lots") if card else None


def one_line_one_stack():
    """12. One stack of three hides, one line: two to the butcher and one to the quartermaster; two cards on the same uid."""
    sc = scene("split_one_stack", (hide(3, "hideS00003"),), "guild_house")
    try:
        butcher, quarter, name = butcher_quarter(sc)
        line(sc, f"I sell two {name}s to the butcher and one to the quartermaster.", [sell(name, butcher, 2), sell(name, quarter, 1)])
        bd, qd = deal_with(sc, butcher), deal_with(sc, quarter)
        check("(the case can tell: two cards of one line on the one stack of three hides, the butcher's two and the quartermaster's one)",
              lots_of(bd) == [("hideS00003", 2)] and lots_of(qd) == [("hideS00003", 1)], (lots_of(bd), lots_of(qd)))
        card = card_of(sc, bd)
        check("[red] the butcher's row: most 2, what the pack holds beside the quartermaster's card, so its [+] is off",
              row_lots(sc, bd) == [{"uid": "hideS00003", "qty": 2, "most": 2}] and card and page_plus(card, card["rows"][0]) is None,
              row_lots(sc, bd))
        mine, theirs, before = record(sc, bd), record(sc, qd), snap(sc)
        r = line(sc, change(bd, "hideS00003", 3))
        check("[pinned] the butcher's lot raised to 3 (a stale page): refused, the stale line once; both cards and the pack unchanged",
              r.lines == [STALE] and record(sc, bd) == mine and record(sc, qd) == theirs and snap(sc) == before and saved(sc) == before,
              (r.lines, lots_of(fresh(sc, bd))))
        line(sc, f"#deal no {qd.ref if qd else 'obl:none'}")
        check("(the quartermaster's card closed by No deal)", state(sc, qd) == ("released", "no_deal"), state(sc, qd))
        card = card_of(sc, bd)
        plus = page_plus(card, card["rows"][0]) if card and card["rows"][0].get("lots") else None
        check("[red] ...then the butcher's row: most 3, the [+] on for the third hide", row_lots(sc, bd) == [{"uid": "hideS00003", "qty": 2,
              "most": 3}] and plus == change(bd, "hideS00003", 3), (row_lots(sc, bd), plus))
        r = line(sc, change(bd, "hideS00003", 3))
        check("[red] ...and the same raise is taken: three hides, priced by price_lots", priced_right(sc, bd, [("hideS00003", 3)], butcher)
              and STALE not in r.lines, (lots_of(fresh(sc, bd)), r.lines))
    finally:
        sc.g.close()


case("12. one line, one stack, two buyers", one_line_one_stack)


def one_line_two_stacks():
    """13. One good in two stacks, one line: three to the butcher (the first stack and one of the second) and one to the quartermaster
    (the second stack's other)."""
    sc = scene("split_two_stacks", (hide(2, "hideA00002"), hide(2, "hideB00002")), "guild_house")
    try:
        butcher, quarter, name = butcher_quarter(sc)
        line(sc, f"I sell three {name}s to the butcher and one to the quartermaster.", [sell(name, butcher, 3), sell(name, quarter, 1)])
        bd, qd = deal_with(sc, butcher), deal_with(sc, quarter)
        check("(the case can tell: the butcher's card holds the first stack and one of the second, on one row; the quartermaster's the "
              "second stack's other)", lots_of(bd) == [("hideA00002", 2), ("hideB00002", 1)] and lots_of(qd) == [("hideB00002", 1)]
              and bd is not None and len(bd.data["terms"]["rows"]) == 1, (lots_of(bd), lots_of(qd)))
        card = card_of(sc, bd)
        check("[red] the butcher's row: the second stack's most 1, what the quartermaster's card leaves of it, so the [+] is off",
              row_lots(sc, bd) == [{"uid": "hideA00002", "qty": 2, "most": 2}, {"uid": "hideB00002", "qty": 1, "most": 1}]
              and card and page_plus(card, card["rows"][0]) is None, row_lots(sc, bd))
        mine, theirs = record(sc, bd), record(sc, qd)
        r = line(sc, change(bd, "hideB00002", 2))
        check("[pinned] the second stack raised to 2 on the butcher's card: refused, the stale line once; both cards unchanged",
              r.lines == [STALE] and record(sc, bd) == mine and record(sc, qd) == theirs, r.lines)
        line(sc, f"#deal no {qd.ref if qd else 'obl:none'}")
        card = card_of(sc, bd)
        plus = page_plus(card, card["rows"][0]) if card and card["rows"][0].get("lots") else None
        check("[red] ...after the quartermaster's No deal: the [+] raises the second stack to 2", plus == change(bd, "hideB00002", 2), plus)
        r = line(sc, plus or change(bd, "hideB00002", 2))
        check("[red] ...and it is taken: four hides on the row, priced by price_lots", priced_right(sc, bd, [("hideA00002", 2), ("hideB00002", 2)],
              butcher) and STALE not in r.lines, (lots_of(fresh(sc, bd)), r.lines))
    finally:
        sc.g.close()


case("13. one line, two stacks, two buyers", one_line_two_stacks)


def two_lines():
    """14. Two cards made by DIFFERENT lines on one stack of three hides, which together claim five (f878's named gap: a proposal counts
    only its own line's cards): a raise within the pack is capped all the same, and a lowering is never refused, even one that leaves
    the cards claiming more than the pack holds."""
    sc = scene("two_lines", (hide(3, "hideS00003"),), "guild_house")
    try:
        butcher, quarter, name = butcher_quarter(sc)
        line(sc, f"I sell three {name}s to the butcher for 10 silver.", [sell(name, butcher, 3)])
        line(sc, f"I sell two {name}s to the quartermaster for 5 copper.", [sell(name, quarter, 2)])
        bd, qd = deal_with(sc, butcher), deal_with(sc, quarter)
        check("(the case can tell: two cards from two lines, the butcher's three of the three hides and the quartermaster's two)",
              lots_of(bd) == [("hideS00003", 3)] and lots_of(qd) == [("hideS00003", 2)]
              and bd.data["terms"]["input"] != qd.data["terms"]["input"], (lots_of(bd), lots_of(qd)))
        check("[red] each row's most is what the other card leaves (the butcher's 1, the quartermaster's 0), so neither [+] is on",
              row_lots(sc, bd) == [{"uid": "hideS00003", "qty": 3, "most": 1}] and row_lots(sc, qd) == [{"uid": "hideS00003", "qty": 2,
              "most": 0}], (row_lots(sc, bd), row_lots(sc, qd)))
        mine, theirs = record(sc, bd), record(sc, qd)
        r = line(sc, change(qd, "hideS00003", 3))
        check("[pinned] the quartermaster's raised to 3, within the pack: refused, the stale line once; both cards unchanged",
              r.lines == [STALE] and record(sc, bd) == mine and record(sc, qd) == theirs, r.lines)
        r = line(sc, change(bd, "hideS00003", 2))
        check("[red] a lowering of the butcher's to 2 is taken, though the cards still claim four of three: priced by price_lots",
              priced_right(sc, bd, [("hideS00003", 2)], butcher) and STALE not in r.lines and record(sc, qd) == theirs,
              (lots_of(fresh(sc, bd)), r.lines))
        was, now = record(sc, bd), (lots_of(fresh(sc, bd)) or [("", 0)])[0][1]
        r = line(sc, change(bd, "hideS00003", now + 1))
        check("[pinned] ...and raised again by one: refused, the stale line once, the card as it was (the quartermaster's holds two of "
              "three)", r.lines == [STALE] and record(sc, bd) == was, (r.lines, lots_of(fresh(sc, bd))))
    finally:
        sc.g.close()


case("14. two lines, one stack", two_lines)


def other_character():
    """15. Doc 45 rule 8: another character's card on a lot of the same uid (stood_beside copies the pack) does not cap the acting
    character's raise: deal_room counts the acting character's cards only."""
    sc = scene("other_character", (hide(3, "hideS00003"),), "guild_house")
    w, second = sc.w, None
    try:
        butcher, quarter, name = butcher_quarter(sc)
        line(sc, f"I sell two {name}s to the butcher for 10 silver.", [sell(name, butcher, 2)])
        second = simlib.stood_beside(w, "second")
        bd = deal_with(sc, butcher)
        second.character.inventory = [hide(3, "hideS00003")]
        t = {"kind": "sale", "lots": [{"uid": "hideS00003", "qty": 2}], "rows": [{"name": f"{name} x2", "total": 9, "uids": ["hideS00003"]}],
             "total": 9, "words": "I sell my hides", "place": second.location, "input": None, "opened": w.minutes, "steps": [], "sure": False}
        with w.operation("test", "the second's deal"):
            theirs = obligations.open_(sc.g.store, "deal", quarter.id, "second", f"{name} x2", w.minutes, terms=t,
                                       key=f"deal:second:{quarter.id}")
        check("(the case can tell: the acting character's card and the second's stand, on lots of one uid)", lots_of(bd) == [("hideS00003", 2)]
              and [e.ref for e in w.standing_deals("second")] == [theirs.ref], lots_of(bd))
        check("[red] rule 8: the acting character's row: most 3, the second's card not counted", row_lots(sc, bd) == [{"uid": "hideS00003",
              "qty": 2, "most": 3}], row_lots(sc, bd))
        was = record(sc, theirs)
        r = line(sc, change(bd, "hideS00003", 3))
        check("[red] ...the raise to 3 taken", priced_right(sc, bd, [("hideS00003", 3)], butcher) and STALE not in r.lines,
              (lots_of(fresh(sc, bd)), r.lines))
        check("[guard] ...the second's card untouched", record(sc, theirs) == was)
    finally:
        if second is not None:
            del w.player_of
        sc.g.close()


case("15. another character's card", other_character)


# ---- 11. the page: renderShop draws [-] and [+] on each row of a card, sending the per-lot command; the phone draws none
def page():
    js = (ROOT / "ui/gui/web/app.js").read_text(encoding="utf-8")
    body = re.search(r"^function renderShop\(.*?(?=^function )", js, re.S | re.M)
    body = body.group(0) if body else ""
    cards = body.split("for (const s of d.sellers)")[0]
    check("[red] renderShop: a '-' and a '+' button drawn with shopButton, inside the card's rows", 'shopButton("-",' in cards
          and 'shopButton("+",' in cards and cards.index('shopButton("-",') > cards.index("for (const r of c.rows)"), cards[:400])
    sent = re.findall(r"`#deal change \$\{c\.id\} \$\{(\w+)\.uid\} \$\{(\w+)\.qty ([-+]) 1\}`", cards)
    check("[red] ...each sends the per-lot command #deal change <id> <uid> <qty>, one lot's count less or more by one",
          sorted(op for _, _, op in sent) == ["+", "-"] and all(a == b for a, b, _ in sent), sent)
    check("[red] ...the [+] only while a lot of the row has room (its count below the most the pack holds)", re.search(r"\.qty\s*<\s*\w+\.most", cards)
          is not None, cards[:400])
    check("[red] ...and the [-] on the row's last lot", re.search(r"reverse\(\)|findLast\(", cards) is not None, cards[:400])
    phone = (ROOT / "ui/gui/web/phone.js").read_text(encoding="utf-8")
    check("[pinned] the phone draws no card buttons: no #deal command in phone.js", "#deal" not in phone)


case("the page", page)

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
