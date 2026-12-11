"""(f878) A typed sale that is not simple waits on a card (docs/design/76a section 4, approved by the owner on 2026-12-06; section 11
items C, E, I, L and M). A typed sale settles at once only when it is simple: one sale step in the line, nothing dropped by the cap,
the reader's item the one the player named (no repair rewrote it), no money named in the line, the buyer certain. Any other is a
deal: an obligation of the family `deal` (data/rules/obligations.yaml), the acting character's, held by the buyer, its lots the exact
ones the sale would take, priced once by price_lots (f877), nothing moved. The engine states it before the passage (an action result
from data/rules/told.yaml deal_title, deal_gets and deal_hint); the narrator and the buyer are told it (data/rules/deal.yaml); the
step's failed rows (proposed=True) let outcome_prose send back a passage that hands the goods over, while act, not_got and the next
line's reading context do not read them as a failure. The card shows in the shop pane (deal_cards, for a viewer's id, a view that
only filters) and on the Shop button's count (status_block deals); #deal settle sells exactly its lots as one sale or refreshes it;
#deal no closes it at no cost.

The table of 76a 4.4 and the brief's three. Marks: [red] fails on the code before f878 (f877), for the fault named; [red, Mn]
passes there only for want of a deal, and fails for its own fault under mutation Mn of the built code (the commit names each);
[pinned] passes before and after; [guard] holds before and after, guarding a fault the feature could bring (nothing moved, the
save, regard). The doc's names are stand-ins: rope and lamp oil to Chase are bandages and torches to Parth's herbalist; the silver
wire is raw silver to the smith; the sword for 10 silver is the bandage for 10 silver; c247's repaired reading is tidy_fields'
rewrite, since f887 took out grounded_item, and c247's line is kept, marked [f887] (case 3); steps dropped
by the cap are a cap of one (data/rules/interpret.yaml's actions_per_line, set for that case) and a look after the sale; the hunter
buying hides on the road is the butcher at the guild house, which is no place of business; the uncertain buyer is a hide at the
guild house, where the butcher and the quartermaster both buy it. Added: a sale step that names no item (6b). By amendment A1 (76a
section 12, the owner, 2026-12-07) a line's sales to one buyer are one deal, written once, in its final form, in the operation of
the first sale step to that buyer: that step looks ahead over the line for every later sale step bind_sale binds silently to the
same buyer; a step so taken in returns at once. In case 9, beside the one-step line: a line of three sale steps to one buyer (one
card, final, before the passage; one fact and one event to the narrator; one proposal row), the same with a look before the sales
(the card where a plain sale's receipt stands in that line) and with the passage failing (a stand-in); for each, the save's record
of the operations keeps the proposal row as it was committed, and the next line's reader is given that one proposal (case 8 too).
Also in case 9: a sale, a talk to someone else, then a second sale to the same buyer (one card with both lots, at the first sale);
and a step taken into the deal rolled back after it ran (the deal its first step wrote stands). Cases 25 to 31, A1's: a buyer
spoken to later in the line, the talk moved after the sales by f417, has the fact in her request; bind_sale(silent=True) returns
what a loud bind returns and says and writes nothing where a loud one refuses or asks; a later step a loud bind refuses is left
out and refused after the card, nothing replacing the deal; a later step to another buyer makes its own deal; two steps selling
one stack are merged and held to the pack; the "who buys?" answer proposes with no look-ahead, its stale plan holding a step equal
to its own; and a good bought in the line and then sold to the buyer grows the deal its first step wrote, stated again (no second
deal opens; A1 says such a step cannot come, and it can). Cases 32 to 34, the review's: steps on one alike gear lot or on one good
over two stacks each take what is left once the earlier steps' goods had gone; a later sale step that leaves run_step's ordinary way
to on_sell (a check that makes it a talk) is not taken in; and the "who buys?" answer joins the deal its own line wrote with that
buyer. Cases 35 to 39, the third review's and the owner's ruling (5) of 2026-12-07: claims are counted across every deal the line
writes, whatever the buyer (two smiths named for one lot of alike daggers, the butcher and the quartermaster for one hide in two
stacks: each card holds its own pieces, and settling one leaves the other current); a step whose goods another buyer's card holds
is refused with f822's short line and opens no card (the first step to its buyer, a later one the look ahead met, a step carrying a
mark the look ahead passes over, and the "who buys?" answer); a step whose goods its own buyer's card already holds says nothing
again in its line, and the answer restates the card; the answer's step on a stack its line's deal partly holds takes the rest;
ordinary_sale, one check a mark of AHEAD_GATES and each trade trial, with a scan pinning AHEAD_GATES to the marks the step's way to
on_sell reads; and a step taken in, more of its good bought before its turn, takes none of it. Case 40, the owner's ruling (6): two
pieces of one name that are not alike are each offered, and a piece that answers the words less well is never taken in their place.
Cases 41 and 42, the fourth review's: a step the look ahead took in waits on its card at its turn, asked before its piece is looked
for (taken_in), where the line's claims, its own card's pieces among them, steered it to another piece that a loud bind refused as
a different piece, halting the line; and a step passes over a piece the cards hold only to a single piece no card holds or a stack
with some left, never to a stack the cards hold in full. (Case 9's rolled-back step is crashed in on_sell, the step's own handler,
since a step taken in no longer reaches propose_sale.)
Run: python tools/sim/deal_card_878_test.py"""
import ast
import os
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from engine import act, candidates, inventory as inv, items, ledger, money, obligations, regard
from engine.names import cap_first
from game_files import game_files
from llm.gateway import LLMError
from ui import console

NAME = "deal_card_878"
R = inv.RULES
STALE = "That is no longer on offer."
# (f878) The owner's words, docs/design/76a section 8: pinned here as approved
TITLE = ["{Buyer} will buy:", "{Buyer} would take:", "{Buyer} offers to buy:"]
GETS = ["Comes to {amount}.", "{Buyer} pays {amount}.", "For {amount}."]
HINT = ["Type deal to settle, or no deal to walk away.", "Say deal to agree, or no deal to keep the goods.",
        "Deal settles it. No deal keeps the goods."]
FACT = "{Buyer} has been offered {goods} for {amount}. Nothing has changed hands. The player has not agreed yet."
EVENT = "The player offers {goods} to {buyer}, who would pay {amount}. Nothing changes hands yet."
NARRATOR = ("Narration", "TradePassage")
PEOPLE = ("NPCReply", "NPCDecision", "NPCSpeech", "NPCRemark", "NPCReplyMany")
SENT_BACK = "CONTRADICTED THE GAME RESULT"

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
    """The stub, keeping each request as (title, its messages' text); `passages` answers the next Narration requests."""
    def __init__(self, *a):
        super().__init__(*a)
        self.seen, self.passages, self.fail = [], [], set()

    def chat(self, **k):
        self.seen.append((k["format"].get("title", "?"), "\n".join(str(m.get("content", "")) for m in k["messages"])))
        if k["format"].get("title") in self.fail:
            raise LLMError("the model is down")                # a title in `fail` fails as a model that is down (the gateway's error)
        return super().chat(**k)

    def a_Narration(self, u, k):
        return {"text": self.passages.pop(0)} if self.passages else super().a_Narration(u, k)

    def a_AuditVerdict(self, u, k):
        return {"matches": True, "reason": "it matches"}


def good(gid, n, uid):
    return inv.make_good(gid, n).model_copy(update={"uid": uid})


def hide(n, uid):
    m = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    return items.make_raw(m).model_copy(update={"quantity": n, "uid": uid})


def raw(material, uid):
    return items.make_raw(material).model_copy(update={"uid": uid})


BANDAGES, TORCHES = (lambda: good("bandage", 2, "bandage0002")), (lambda: good("torch", 3, "torch00003"))


def scene(name, where="parth", goods=()):
    """A fresh campaign at `where` on the second morning, everyone there met, the first-time notes seen, the pack holding exactly
    `goods` (their uids kept) and five gold; the status and the panels the game draws kept."""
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


def line(sc, text, plan, passages=()):
    """A typed line played through the game's loop: its requests, the lines it showed, the panels and statuses it drew."""
    sc.stub.plan, sc.stub.passages = plan, list(passages)
    sc.stub.seen.clear()
    k, p, s = len(sc.shown), len(sc.panels), len(sc.statuses)
    sc.w.play(text)
    return SimpleNamespace(reqs=list(sc.stub.seen), lines=sc.shown[k:], panels=sc.panels[p:], statuses=sc.statuses[s:])


click = lambda sc, text: line(sc, text, [{"kind": "look"}])


def sell(item, buyer=None, count=1):
    return {"kind": "sell", "item": item, "count": count, **({"target": buyer.id} if buyer is not None else {})}


def snap(sc) -> dict:
    c = sc.w.player_of(sc.w.acting).character
    return {"coins": c.coins, "items": [i.model_dump_json() for i in c.inventory]}


def saved(sc) -> dict:
    s = sc.g.store.load_player().character
    return {"coins": s.coins, "items": [i.model_dump_json() for i in s.inventory]}


def deals(sc, who_=None) -> list:
    return obligations.open_ones(sc.g.store, "deal", who=who_ or sc.w.acting)


def lots_of(deal) -> list:
    return [(x["uid"], x["qty"]) for x in (deal.data.get("terms") or {}).get("lots", [])]


def price(sc, lots, buyer) -> int | None:
    """price_lots' total for these lots, or None when a lot is no longer in the pack (sold before f878)."""
    try:
        return sum(t for _, t in sc.w.price_lots(sc.w.acting, lots, buyer))
    except LookupError:
        return None


def leave(sc, npc) -> None:
    """The buyer steps away for the day (away_until, as a person who walks off for a while): their row and the scene's copy, then who
    is here read again."""
    row = sc.g.store.load_npc(npc.id)
    row.away_until = sc.w.minutes + 600
    sc.g.store.save_npc(row)
    for n in sc.w.residents:
        if n.id == npc.id:
            n.away_until = row.away_until
    sc.w.refresh_present()


def card_line(sc, deal, buyer) -> str:
    """The engine's proposal line, as section 8 builds it from the owner's lines: the title, the rows, what it comes to, the hint."""
    t = deal.data["terms"]
    n, b = int(t["opened"]), cap_first(buyer.label(sc.w.acting))
    rows = ", ".join(r["name"] for r in t["rows"])
    return (f"{TITLE[n % 3].format(Buyer=b)} {rows}. {GETS[n % 3].format(Buyer=b, amount=money.words(t['total']))} "
            f"{HINT[n % 3]}")


def mark(statuses):
    """The count the last status drawn carried (status_block deals), or None when none was drawn or it carried none."""
    return statuses[-1].get("deals") if statuses else None


def drawn(r):
    """The first card of the last shop pane an input drew, or None."""
    cards = [d.get("deal") for n, d in r.panels if n == "shop"]
    return cards[-1][0] if cards and cards[-1] else None


def sold_rows(sc) -> list:
    ids = {o.id for o in sc.w.line_ops}
    return [r for r in ledger.this_turn() + ledger.last() if r.get("op") in ids and r.get("why") == "sale"]


def proposal(say) -> bool:
    return "has been offered" in (say or "")


def saved_offers(sc) -> list:
    """What the save's record of the line's operations keeps of its proposal rows, as each was committed: (the operation's kind, its
    say), in order."""
    ids = {o.id for o in sc.w.line_ops}
    return [(op["kind"], r.get("say")) for op in sc.g.store.load_operations()["ops"] if op["id"] in ids
            for r in op.get("rows", []) if r.get("kind") == "not_done" and proposal(r.get("say"))]


def read_offers(sc) -> list:
    """The proposal outcomes the next line's reader is given for the last line (recent_inputs): their details, in order."""
    turns = sc.g.store.recent_inputs(sc.w.acting, None)
    return [o.get("detail") for o in (turns[-1].get("outcomes", []) if turns else []) if proposal(o.get("detail"))]


def in_reader(fact) -> str:
    from engine import interpreter_context
    return interpreter_context.excerpt(fact, candidates.I["recent_inputs"]["excerpt_chars"])


def cards_said(r) -> list:
    """The proposal lines an input showed (a card's line ends with its hint): (their place among its lines, the line)."""
    return [(i, t) for i, (k, t) in enumerate(r.lines) if k == "note" and any(t.endswith(h) for h in HINT)]


def all_deals(sc) -> list:
    """Every deal of the acting character's in the store, open or closed: (state, holder, lots), oldest first."""
    return [(e.state, e.links.get("npc"), lots_of(e)) for e in sc.g.store.find_entities(kind="offer")
            if e.data.get("family") == "deal" and e.data.get("with") == sc.w.acting]


# ---- 1. [pinned] a plain sale settles at once
def plain():
    sc = scene("plain", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        want = sc.w.sell_total(sc.w.pack[0], herb, 2)
        before = snap(sc)
        r = line(sc, "I sell the bandage to the herbalist.", [sell("bandage", herb, 2)])
        after = snap(sc)
        check("[pinned] 'sell the bandage to the herbalist': sold at once, at the engine's price", after["coins"] - before["coins"] == want
              and not after["items"], (after["coins"] - before["coins"], want, after["items"]))
        check("[pinned] ...no deal opened", not deals(sc), deals(sc))
    finally:
        sc.g.close()


case("a plain sale", plain)


# ---- 2. [red] two sale steps in one line: nothing moves, one deal with both lots at price_lots' total, the mark at 1
def two_steps():
    sc = scene("two_steps", goods=(BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        lots = [("bandage0002", 2), ("torch00003", 3)]
        total = price(sc, lots, herb)
        before = snap(sc)
        r = line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
        check("[red] 'sell the bandage and the torch to the herbalist': nothing moves, in memory or the save", snap(sc) == before
              and saved(sc) == before, (snap(sc)["coins"] - before["coins"], len(snap(sc)["items"])))
        d = deals(sc)
        check("[red] ...one deal, held by the herbalist, with both lots", len(d) == 1 and d[0].links.get("npc") == herb.id
              and lots_of(d[0]) == lots, [(e.links, lots_of(e)) for e in d])
        terms = d[0].data["terms"] if d else {}
        check(f"[red] ...at price_lots' total ({total}), its rows price_lots' groups, adding up", terms.get("total") == total
              and [x["name"] for x in terms.get("rows", [])] == ["bandage x2", "torch x3"]
              and sum(x["total"] for x in terms.get("rows", [])) == total, terms)
        check("[red] ...a sale, of the acting character's, at the place they stand", terms.get("kind") == "sale" and d
              and d[0].data.get("with") == sc.w.acting and terms.get("place") == sc.w.player_of(sc.w.acting).location, terms)
        check("[red] ...the Shop mark shows 1", mark(r.statuses) == 1, r.statuses[-1:] if r.statuses else r.statuses)
    finally:
        sc.g.close()


case("two sale steps", two_steps)


# ---- 3. [red] a reading a repair rewrote: a card shows it, nothing moves. The doc's case was c247's line, where grounded_item
# rewrote the reader's bandage into the healing draught the line keeps; f887 (the owner, 2026-12-06) took that repair out, so the
# repair here is tidy_fields, the one left that rewrites a sale's item (the label "bandage from <id>" copied). c247's line is
# checked as f887 left it, the draught it keeps neither sold nor offered; marked [f887], since it fails on the f877 tree, which
# still had grounded_item.
def repaired():
    sc = scene("repaired", goods=(good("healing_draught", 1, "draught0001"), BANDAGES()))
    try:
        herb = who(sc, "herbalist")
        before = snap(sc)
        r = line(sc, "I sell a bandage to the herbalist.", [sell(f"bandage from {herb.id}", herb, 1)])
        rules = [x.get("rule") for x in getattr(sc.w, "repairs", None) or []]
        check("(the case can tell: the tidy_fields repair rewrote the reader's item)", "tidy_fields" in rules, rules)
        check("[red] a sale the repair rewrote: nothing moves", snap(sc) == before and saved(sc) == before,
              (snap(sc)["coins"] - before["coins"], len(snap(sc)["items"])))
        d = deals(sc)
        check("[red] ...a card showing what would be sold: the bandage", len(d) == 1
              and [x["name"] for x in d[0].data["terms"]["rows"]] == ["bandage"], [lots_of(e) for e in d])
    finally:
        sc.g.close()
    sc = scene("kept", goods=(good("healing_draught", 1, "draught0001"), BANDAGES()))
    try:
        herb = who(sc, "herbalist")
        line(sc, "The healing draught stays with me; sell the rest to the herbalist.", [sell("bandage", herb, 1)])
        check("[f887] c247's line: the healing draught it keeps is still in the pack and on no card",
              any(i.uid == "draught0001" for i in sc.w.player_of(sc.w.acting).character.inventory)
              and not any(uid == "draught0001" for e in deals(sc) for uid, _ in lots_of(e)),
              ([i.uid for i in sc.w.player_of(sc.w.acting).character.inventory], [lots_of(e) for e in deals(sc)]))
    finally:
        sc.g.close()


case("a repaired reading", repaired)


# ---- 4. [red] money named: a card at the engine's price
def money_named():
    sc = scene("money", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        want = sc.w.sell_total(sc.w.pack[0], herb, 2)
        before = snap(sc)
        line(sc, "I sell the bandage to the herbalist for 10 silver.", [sell("bandage", herb, 2)])
        d = deals(sc)
        check("[red] 'sell the bandage for 10 silver': nothing moves", snap(sc) == before, snap(sc)["coins"] - before["coins"])
        check(f"[red] ...a card at the engine's price ({want}), never the one named", len(d) == 1 and d[0].data["terms"]["total"] == want
              and lots_of(d[0]) == [("bandage0002", 2)], [(lots_of(e), e.data["terms"].get("total")) for e in d])
    finally:
        sc.g.close()


case("money named", money_named)


# ---- 5. [pinned] the money test reads no item's own name: raw silver to the smith settles at once
def silver():
    sc = scene("silver", goods=(raw("silver", "silver0001"),))
    try:
        smith = who(sc, "smith")
        name = items.display_name(sc.w.pack[0])
        want = sc.w.sell_total(sc.w.pack[0], smith)
        before = snap(sc)
        line(sc, f"I sell the {name} to the smith.", [sell(name, smith)])
        check(f"[pinned] 'sell the {name} to the smith': sold at once", snap(sc)["coins"] - before["coins"] == want
              and not snap(sc)["items"] and not deals(sc), (snap(sc)["coins"] - before["coins"], want, deals(sc)))
    finally:
        sc.g.close()


case("an item named with a coin's word", silver)


# ---- 6. [red] steps dropped by the cap: a card
def dropped():
    sc = scene("dropped", goods=(BANDAGES(),))
    was = candidates.I["actions_per_line"]
    try:
        herb = who(sc, "herbalist")
        candidates.I["actions_per_line"] = 1
        before = snap(sc)
        r = line(sc, "I sell the bandage to the herbalist and look around.", [sell("bandage", herb, 2), {"kind": "look", "summary": "look around"}])
        check("(the case can tell: the look was left undone by the cap)", any("Left undone" in t for _, t in r.lines), r.lines)
        check("[red] a sale with a step dropped by the cap: nothing moves, a card", snap(sc) == before and len(deals(sc)) == 1,
              (snap(sc)["coins"] - before["coins"], deals(sc)))
    finally:
        candidates.I["actions_per_line"] = was
        sc.g.close()


case("steps dropped by the cap", dropped)


# ---- 6b. [red] (added) a sale step that names no item is sold by the engine's search of the line's words: not the reader's item,
# so a card (the doc's "the reader's item is the one the player named")
def no_item():
    sc = scene("no_item", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        before = snap(sc)
        line(sc, "I sell the bandage to the herbalist.", [{"kind": "sell", "count": 2, "target": herb.id}])
        check("[red] (added) a sale step with no item read: nothing moves, a card for what the line's words found",
              snap(sc) == before and len(deals(sc)) == 1 and lots_of(deals(sc)[0]) == [("bandage0002", 2)],
              (snap(sc)["coins"] - before["coins"], [lots_of(e) for e in deals(sc)]))
    finally:
        sc.g.close()


case("a step that names no item", no_item)


# ---- 7. [red] the proposing turn: the fact with its amount in the request, a passage that hands the goods over sent back, the deed
# awaiting the player's choice
def proposing():
    sc = scene("proposing", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        total = sc.w.sell_total(sc.w.pack[0], herb, 2)
        label = herb.label(sc.w.acting)
        fact = FACT.format(Buyer=cap_first(label), goods="bandage x2", amount=money.words(total))
        event = EVENT.format(goods="bandage x2", buyer=label, amount=money.words(total))
        r = line(sc, "I sell the bandage to the herbalist for 10 silver.", [sell("bandage", herb, 2)],
                 passages=["You hand the herbalist the bandage."])
        told = [text for t, text in r.reqs if t in NARRATOR]
        check("[red] the proposing turn: the narrator's request holds the proposal fact, with the amount", told and fact in told[0], told[:1])
        check("[red] ...and the proposal event", told and event in told[0], told[:1])
        check("[red] ...a passage that hands the bandage over is sent back (outcome_prose)", len(told) >= 2 and SENT_BACK in told[1]
              and "did not give up" in told[1], [t[-300:] for t in told[1:2]])
        fates = [(x.get("kind"), x.get("fate")) for x in sc.w.deed_outcomes()]
        check("[red] ...the deed's fate is awaiting_choice", fates == [("sell", "awaiting_choice")], fates)
        row = next((x for x in ledger.last() if x.get("kind") == "not_done" and x.get("say") == fact), None)
        check("[red] ...its row is the seller's and seen by the seller and the buyer (rule 3, c157)", row is not None
              and row.get("of") == sc.w.acting and row.get("visible_to") == [f"character:{sc.w.acting}", f"npc:{herb.id}"], row)
    finally:
        sc.g.close()


case("the proposing turn", proposing)


# ---- 8. [red] a later act step and the next line's reading context: the proposal is no failure
def no_failure():
    sc = scene("no_failure", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        sc.stub.plan = [sell("bandage", herb, 2)]
        ledger.begin()
        sc.w.handle("I sell the bandage to the herbalist for 10 silver.")
        rows = [x for x in ledger.this_turn() if x.get("kind") == "failed" and x.get("of") == sc.w.acting]
        check("[red] (the step's row for outcome_prose is there, marked proposed, its step 'sell', after the bandage)",
              [(x.get("step"), (x.get("after") or {}).get("item"), x.get("proposed")) for x in rows] == [("sell", "bandage", True)], rows)
        check("[red, M1] a later act step in the same line is not told the sale failed (act.earlier)", not act.earlier(sc.w, sc.w.acting),
              act.earlier(sc.w, sc.w.acting))
        check("[red, M1] ...and a later step needing the bandage is not refused for it (not_got's test)",
              not act.denied(sc.w, sc.w.acting, SimpleNamespace(kind="thing", name="bandage")))
        check("[red] ...the bandage still in the pack, a deal open", any(i.uid == "bandage0002" for i in sc.w.pack) and len(deals(sc)) == 1,
              (sc.w.pack, deals(sc)))
    finally:
        sc.g.close()
    sc = scene("no_failure_context", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        line(sc, "I sell the bandage to the herbalist for 10 silver.", [sell("bandage", herb, 2)])
        turns = sc.g.store.recent_inputs(sc.w.acting, None)
        outcomes = [o for t in turns for o in t.get("outcomes", [])]
        check("[red] the next line's reading context shows no failed sale, a deal open",
              turns and not [o for o in outcomes if o.get("kind") == "failed"] and len(deals(sc)) == 1, (outcomes, deals(sc)))
        check("[red] ...and the proposal there as the fact it is, a sale offered and not agreed (76a's closing paragraph)",
              any(o.get("kind") == "not_done" and "has been offered" in (o.get("detail") or "") for o in outcomes), outcomes)
    finally:
        sc.g.close()
    sc = scene("no_failure_context3", goods=(BANDAGES(), TORCHES(), good("healing_draught", 1, "draught0001")))
    try:
        herb = who(sc, "herbalist")
        total = price(sc, [("bandage0002", 2), ("torch00003", 3), ("draught0001", 1)], herb)
        fact = FACT.format(Buyer=cap_first(herb.label(sc.w.acting)), goods="bandage x2, torch x3 and healing draught",
                           amount=money.words(total))
        line(sc, "I sell the bandage, the torch and the healing draught to the herbalist.",
             [sell("bandage", herb, 2), sell("torch", herb, 3), sell("healing draught", herb, 1)])
        outcomes = [o for t in sc.g.store.recent_inputs(sc.w.acting, None) for o in t.get("outcomes", [])]
        check("[red] (added) after three sale steps to one buyer, the next line's reading context holds one proposal for the deal, the "
              "final lots and total, no partial one", read_offers(sc) == [in_reader(fact)], (read_offers(sc), fact))
        check("[red, M1] ...and no failed sale", not [o for o in outcomes if o.get("kind") == "failed"], outcomes)
    finally:
        sc.g.close()


case("the proposal is no failure", no_failure)


# ---- 9. [red] the proposing line's result lines: the card stated before the passage (GOALS.md:161), once. A line of several sale steps
# (the reviewer's three) states one proposal a deal, in its final form, by its first sale step (A1): before the passage, or after a look
# where a plain sale's receipt stands too (f722); the narrator is told one fact and one event, with the final total; the line's record
# keeps one proposal row for it
def result_line():
    sc = scene("result_line", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I sell the bandage to the herbalist for 10 silver.", [sell("bandage", herb, 2)])
        d = deals(sc)
        want = card_line(sc, d[0], herb) if d else None
        at = next((i for i, (k, t) in enumerate(r.lines) if k == "note" and t == want), None)
        told = next((i for i, (k, _) in enumerate(r.lines) if k == "narrate"), None)
        check(f"[red] an action result states the card: \"{want}\"", at is not None, [t for k, t in r.lines if k == "note"])
        check("[red] ...before the passage", at is not None and told is not None and at < told, (at, told, r.lines))
    finally:
        sc.g.close()
    sc = scene("result_lines", goods=(BANDAGES(), TORCHES(), good("healing_draught", 1, "draught0001")))
    try:
        herb = who(sc, "herbalist")
        lots = [("bandage0002", 2), ("torch00003", 3), ("draught0001", 1)]
        total = price(sc, lots, herb)
        r = line(sc, "I sell the bandage, the torch and the healing draught to the herbalist.",
                 [sell("bandage", herb, 2), sell("torch", herb, 3), sell("healing draught", herb, 1)])
        d = deals(sc)
        want = card_line(sc, d[0], herb) if d else None
        stated = [(i, t) for i, (k, t) in enumerate(r.lines) if k == "note" and any(t.endswith(h) for h in HINT)]
        told = next((i for i, (k, _) in enumerate(r.lines) if k == "narrate"), None)
        check("[red] three sale steps to one buyer: one deal holding the three lots", len(d) == 1 and lots_of(d[0]) == lots,
              [lots_of(e) for e in d])
        check("[red] ...exactly one proposal line, the card in its final form (the three rows, the whole total)",
              want is not None and [t for _, t in stated] == [want], (want, [t for _, t in stated]))
        check("[red] ...stated before the passage", stated and told is not None and stated[0][0] < told, r.lines)
        label = herb.label(sc.w.acting)
        goods = "bandage x2, torch x3 and healing draught"
        fact = FACT.format(Buyer=cap_first(label), goods=goods, amount=money.words(total or 0))
        event = EVENT.format(goods=goods, buyer=label, amount=money.words(total or 0))
        asked = [text for t, text in r.reqs if t in NARRATOR]
        first = asked[0] if asked else ""
        check("[red] ...the narrator's request holds one fact and one event, each the final one",
              first.count("has been offered") == 1 and first.count("The player offers") == 1 and fact in first and event in first,
              [l for l in first.splitlines() if "offer" in l])
        rows = [x for x in ledger.last() if x.get("kind") == "not_done" and "has been offered" in (x.get("say") or "")]
        check("[red] ...and the line's record keeps one proposal row, saying the final form", [x.get("say") for x in rows] == [fact],
              [x.get("say") for x in rows])
        kept = saved_offers(sc)
        check("[red] ...the save's record of the operations keeps what each said at its commit: the same proposal rows, unchanged since",
              kept and [say for _, say in kept] == [x.get("say") for x in rows], (kept, [x.get("say") for x in rows]))
        check("[red] ...and there the deal's one proposal, in its final form", [say for _, say in kept] == [fact], kept)
        check("[red] ...and the next line's reader is given that one proposal", read_offers(sc) == [in_reader(fact)], read_offers(sc))
        sells = [o for o in sc.w.line_ops if o.kind == "action:sell"]
        check("[red] (A1) ...all written in the operation of the first sale step, a failed row marked proposed for each lot; the two "
              "steps it took in write no row of the sale", len(sells) == 3
              and [(x.get("kind"), x.get("proposed"), (x.get("after") or {}).get("item")) for x in sells[0].rows
                   if x.get("kind") in ("failed", "not_done")]
              == [("failed", True, "bandage"), ("failed", True, "torch"), ("failed", True, "healing draught"), ("not_done", None, None)]
              and not [x for o in sells[1:] for x in o.rows if x.get("kind") in ("failed", "not_done", "refused")],
              [(o.kind, [(x.get("kind"), (x.get("after") or {}).get("item")) for x in o.rows]) for o in sells])
    finally:
        sc.g.close()
    sc = scene("result_lines_plain_look", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I look around, then sell the bandage to the herbalist.", [{"kind": "look"}, sell("bandage", herb, 2)])
        receipt = next((i for i, (k, t) in enumerate(r.lines) if k == "note" and t.startswith("Sold ")), None)
        told = next((i for i, (k, _) in enumerate(r.lines) if k == "narrate"), None)
        receipt_after = receipt is not None and told is not None and receipt > told
        check("[pinned] (the case can tell) after a look in one line, a plain sale's receipt is told where f722 puts a later step's "
              "result: after the line's one passage", receipt_after, r.lines)
    finally:
        sc.g.close()
    for how, words, first, fail in (("a look before the sales", "I look around, then sell the bandage and the torch to the herbalist.",
                                     [{"kind": "look"}], ()),
                                    ("its passage failing (a stand-in)", "I sell the bandage and the torch to the herbalist.", [], NARRATOR)):
        sc = scene("result_lines_" + ("look" if first else "standin"), goods=(BANDAGES(), TORCHES()))
        try:
            herb = who(sc, "herbalist")
            sc.stub.fail = set(fail)
            r = line(sc, words, first + [sell("bandage", herb, 2), sell("torch", herb, 3)])
            sc.stub.fail = set()
            d = deals(sc)
            want = card_line(sc, d[0], herb) if d else None
            stated = cards_said(r)
            told = next((i for i, (k, _) in enumerate(r.lines) if k == "narrate"), None)
            check(f"[red] two sale steps with {how}: exactly one proposal line, final", want is not None and [t for _, t in stated] == [want],
                  ([t for _, t in stated], want))
            if first:
                check("[red] ...told where a plain sale's receipt is told in that line (the sale step's own result, f722)", stated
                      and told is not None and (stated[0][0] > told) == receipt_after, r.lines)
            else:
                check("[red] ...before the stand-in", stated and told is not None and stated[0][0] < told, r.lines)
            t = d[0].data["terms"] if d else {"total": 0}
            fact = FACT.format(Buyer=cap_first(herb.label(sc.w.acting)), goods="bandage x2 and torch x3", amount=money.words(t["total"]))
            check(f"[red] ...the save's record keeps the deal's one proposal, final, as it was committed", [say for _, say in saved_offers(sc)]
                  == [fact], saved_offers(sc))
            check(f"[red] ...and the next line's reader is given it, and no partial one", read_offers(sc) == [in_reader(fact)], read_offers(sc))
        finally:
            sc.g.close()
    sc = scene("result_lines_mid", goods=(BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        label, b = herb.label(sc.w.acting), cap_first(herb.label(sc.w.acting))
        total = price(sc, [("bandage0002", 2), ("torch00003", 3)], herb)
        smith = who(sc, "smith")                     # someone who buys nothing here: the buyer spoken to is case 25's
        r = line(sc, "I sell the bandage to the herbalist, ask the smith how his day goes, and sell the herbalist the torch.",
                 [sell("bandage", herb, 2), {"kind": "talk", "target": smith.id, "speech": "How goes the day?"}, sell("torch", herb, 3)])
        check("(the case can tell: the talk to the smith ran between the sales)", [o.kind for o in sc.w.line_ops][:3]
              == ["action:sell", "action:talk", "action:sell"], [o.kind for o in sc.w.line_ops])
        d = deals(sc)
        fact = FACT.format(Buyer=b, goods="bandage x2 and torch x3", amount=money.words(total or 0))
        want = card_line(sc, d[0], herb) if d else None
        stated = cards_said(r)
        told = [i for i, (k, _) in enumerate(r.lines) if k == "narrate"]
        check("[red] (A1) a sale, a talk to someone else, then another sale to the same buyer: one deal, one card with both lots",
              len(d) == 1 and lots_of(d[0]) == [("bandage0002", 2), ("torch00003", 3)] and want is not None
              and [t for _, t in stated] == [want], ([lots_of(e) for e in d], [t for _, t in stated], want))
        check("[red] ...stated at the first sale, before the first passage", stated and told and stated[0][0] < told[0], r.lines)
        check("[red] ...the record holds one proposal row, final, as it was committed", [say for _, say in saved_offers(sc)] == [fact]
              and [x.get("say") for x in ledger.last() if proposal(x.get("say"))] == [fact],
              (saved_offers(sc), [x.get("say") for x in ledger.last() if proposal(x.get("say"))]))
        check("[red] ...and the next line's reader is given it, one outcome", read_offers(sc) == [in_reader(fact)], read_offers(sc))
    finally:
        sc.g.close()
    sc = scene("result_lines_crash", goods=(BANDAGES(), TORCHES()))
    cls = type(sc.w)
    real, calls = getattr(cls, "on_sell", None), []         # the step's own handler, whichever way it returns

    def crashing(self, *a, **k):
        calls.append(1)
        real(self, *a, **k)
        if len(calls) == 2:
            raise ValueError("the second sale step breaks after it ran")
    try:
        herb = who(sc, "herbalist")
        b = cap_first(herb.label(sc.w.acting))
        lots = [("bandage0002", 2), ("torch00003", 3)]
        if real is not None:
            cls.on_sell = crashing
        r = line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
        if real is not None:
            cls.on_sell = real
        d = deals(sc)
        fact = FACT.format(Buyer=b, goods="bandage x2 and torch x3", amount=money.words(price(sc, lots, herb) or 0))
        stated = [t for _, t in cards_said(r)]
        asked = [text for t, text in r.reqs if t in NARRATOR]
        check("(the case can tell: the second sale step ran and its operation was rolled back)", len(calls) == 2
              and [o.kind for o in sc.w.line_ops].count("action:sell") == 1, (calls, [o.kind for o in sc.w.line_ops]))
        check("[red] (A1) a step taken into the deal, rolled back after it ran: the deal its first step wrote stands, both lots, one card, "
              "the record's one proposal", len(d) == 1 and lots_of(d[0]) == lots and stated == [card_line(sc, d[0], herb)]
              and [say for _, say in saved_offers(sc)] == [fact], ([lots_of(e) for e in d], stated, saved_offers(sc)))
        check("[red] ...and the narrator is told it once", asked and asked[0].count("has been offered") == 1 and fact in asked[0],
              [l for l in (asked or [""])[0].splitlines() if "offer" in l])
    finally:
        if real is not None:
            cls.on_sell = real
        sc.g.close()


case("the proposal stated before the passage", result_line)


# ---- 10. [red] the pane drawn and the status built after the buyer left: no card, a count of 0, nothing written, the deal still open
def view_after_left():
    sc = scene("view_after_left", goods=(BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
        leave(sc, herb)
        check("(the herbalist has left)", who(sc, "herbalist") is None)
        writes, s = sc.g.store._writes, len(sc.statuses)
        data = sc.w.shop_data()
        sc.w.header_key()
        sc.w.show_header()
        check("[red] the pane's data after the buyer left: no card", "deal" in data and data["deal"] == [], data.get("deal"))
        check("[red] ...the status built: a count of 0", mark(sc.statuses[s:]) == 0, sc.statuses[s:])
        check("[red, M2] ...nothing written by the view (doc 45 rule 6)", sc.g.store._writes == writes, sc.g.store._writes - writes)
        d = deals(sc)
        check("[red] ...the deal still open in the store until an operation closes it", len(d) == 1 and d[0].state == "offered",
              [(e.ref, e.state) for e in d])
    finally:
        sc.g.close()


case("a view after the buyer left", view_after_left)


# ---- 11. [red] a person answering in the proposing turn knows the price
def answering():
    sc = scene("answering", goods=(BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        lots = [("bandage0002", 2), ("torch00003", 3)]
        total = price(sc, lots, herb)
        fact = FACT.format(Buyer=cap_first(herb.label(sc.w.acting)), goods="bandage x2 and torch x3", amount=money.words(total))
        r = line(sc, "I sell the bandage and the torch to the herbalist and ask what she makes of them.",
                 [sell("bandage", herb, 2), sell("torch", herb, 3), {"kind": "talk", "target": herb.id, "speech": "What do you make of these?"}])
        asked = [text for t, text in r.reqs if t in PEOPLE]
        check("(the herbalist was asked to answer)", bool(asked), [t for t, _ in r.reqs])
        check("[red] a person answering in the proposing turn: the buyer's request holds the proposal fact", any(fact in a for a in asked),
              [a[-400:] for a in asked[:1]])
    finally:
        sc.g.close()


case("a person answering", answering)


def proposed(name, goods=None, where="parth"):
    """A scene with the two-step deal of case 2 standing: (scene, herbalist, deal)."""
    sc = scene(name, where, goods or (BANDAGES(), TORCHES()))
    herb = who(sc, "herbalist")
    line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
    d = deals(sc)
    return sc, herb, (d[0] if d else None)


def settle_words(deal) -> str:
    t = deal.data["terms"] if deal is not None else {"lots": [{"uid": "bandage0002", "qty": 2}, {"uid": "torch00003", "qty": 3}], "total": 1}
    return f"#deal settle {deal.ref if deal is not None else 'obl:none'} " + " ".join(f"{x['uid']}:{x['qty']}" for x in t["lots"]) + f" {t['total']}"


# ---- 12. [red] Settle on a standing card: one sale of exactly those lots, the deal closed, the mark gone
def settle():
    sc, herb, deal = proposed("settle")
    try:
        lots = [("bandage0002", 2), ("torch00003", 3)]
        total = price(sc, lots, herb)
        before = snap(sc)
        r = click(sc, settle_words(deal))
        after = snap(sc)
        receipt = f"Sold bandage x2 and torch x3 to {herb.label(sc.w.acting)} for {money.fmt(total)}." if total is not None else "?"
        check(f"[red] Settle: one sale of exactly those lots at {total}, one purse row, one receipt", after["coins"] - before["coins"] == total
              and not after["items"] and [x.get("amount") for x in sold_rows(sc)] == [total]
              and [t for _, t in r.lines if t.startswith("Sold ")] and [t for _, t in r.lines if t.startswith("Sold ")][0].startswith(receipt),
              (after["coins"] - before["coins"], [x.get("amount") for x in sold_rows(sc)], [t for _, t in r.lines if t.startswith("Sold")]))
        e = sc.g.store.load_entity(deal.ref) if deal else None
        check("[red] ...the deal closed, settled", e is not None and e.state == "taken" and e.data.get("cause") == "settled",
              (e.state, e.data.get("cause")) if e else None)
        check("[red] ...the mark gone", mark(r.statuses) == 0, r.statuses[-1:])
        check("[guard] ...the save holds it", saved(sc) == after)
    finally:
        sc.g.close()


case("Settle", settle)


# ---- 13. [red] Settle after a lot shrank, or the price moved: refused once, nothing moves, the deal refreshed, the card redrawn
def settle_stale():
    sc, herb, deal = proposed("settle_shrunk")
    try:
        me = sc.w.player_of(sc.w.acting)
        for i in me.character.inventory:
            if i.uid == "bandage0002":
                i.quantity = 1
        sc.g.store.save_player(me)
        before, words = snap(sc), settle_words(deal)
        r = click(sc, words)
        check("[red] Settle after a lot shrank: refused once, the stale line and no other", [t for _, t in r.lines] == [STALE],
              [t for _, t in r.lines])
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        e = sc.g.store.load_entity(deal.ref) if deal else None
        lots = [("bandage0002", 1), ("torch00003", 3)]
        total = price(sc, lots, herb)
        check(f"[red] ...the deal refreshed: the bandage cut to the one held, repriced to {total}, still open", e is not None
              and e.state == "offered" and lots_of(e) == lots and e.data["terms"]["total"] == total, (e.state, lots_of(e), e.data["terms"].get("total")) if e else None)
        card = drawn(r)
        check("[red] ...the card redrawn with them", card is not None and [(x["uid"], x["qty"]) for x in card["lots"]] == lots
              and card["total"] == total, card)
    finally:
        sc.g.close()
    sc, herb, deal = proposed("settle_price")
    try:
        sc.w.field_barter(SimpleNamespace(tier="moderate"), None, "")
        sc.g.store.save_player(sc.w.player_of(sc.w.acting))
        lots = [("bandage0002", 2), ("torch00003", 3)]
        bonus = price(sc, lots, herb)
        check("(the case can tell: the barter moves the price)", deal is not None and bonus != deal.data["terms"]["total"],
              (bonus, deal.data["terms"].get("total") if deal else None))
        before = snap(sc)
        r = click(sc, settle_words(deal))
        e = sc.g.store.load_entity(deal.ref) if deal else None
        check("[red] Settle after the price moved: refused once, nothing moves", [t for _, t in r.lines] == [STALE] and snap(sc) == before,
              [t for _, t in r.lines])
        check(f"[red] ...the deal repriced to {bonus}, the card redrawn at it", e is not None and e.state == "offered"
              and e.data["terms"]["total"] == bonus and (drawn(r) or {}).get("total") == bonus,
              (e.state, e.data["terms"].get("total")) if e else None)
        r = click(sc, settle_words(e if e is not None and e.data.get("terms") else None))
        check("[red] ...and Settle on the redrawn card sells at it", snap(sc)["coins"] - before["coins"] == bonus and not snap(sc)["items"],
              snap(sc)["coins"] - before["coins"])
    finally:
        sc.g.close()


case("Settle on a stale card", settle_stale)


# ---- 14. [red] Settle after the buyer left: refused once, nothing moves, the deal closed
def settle_left():
    sc, herb, deal = proposed("settle_left")
    try:
        leave(sc, herb)
        before = snap(sc)
        r = click(sc, settle_words(deal))
        e = sc.g.store.load_entity(deal.ref) if deal else None
        check("[red] Settle after the buyer left: refused once, the stale line and no other", [t for _, t in r.lines] == [STALE],
              [t for _, t in r.lines])
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        check("[red] ...the deal closed: withdrawn, the buyer gone", e is not None and e.state == "withdrawn" and e.data.get("cause") == "buyer_left",
              (e.state, e.data.get("cause")) if e else None)
    finally:
        sc.g.close()


case("Settle after the buyer left", settle_left)


# ---- 15. [red] No deal: closed at no cost, the existing line
def no_deal():
    sc, herb, deal = proposed("no_deal")
    try:
        view = lambda: regard.of(sc.g.store.load_npc(herb.id), sc.w.acting).model_dump()
        was, kept, before = view(), len(simlib.remembered(sc.g.store, herb.id)), snap(sc)
        r = click(sc, f"#deal no {deal.ref if deal else 'obl:none'}")
        e = sc.g.store.load_entity(deal.ref) if deal else None
        declined = set(inv_told("sale_declined"))
        check("[red] No deal: closed, released for no_deal", e is not None and e.state == "released" and e.data.get("cause") == "no_deal",
              (e.state, e.data.get("cause")) if e else None)
        check("[red] ...the existing line (sale_declined) said once, and no other", [t for _, t in r.lines if t in declined] and len(r.lines) == 1,
              [t for _, t in r.lines])
        check("[guard] ...nothing moves; regard, trust and memory unchanged", snap(sc) == before and view() == was
              and len(simlib.remembered(sc.g.store, herb.id)) == kept, (view() == was, len(simlib.remembered(sc.g.store, herb.id)) - kept))
    finally:
        sc.g.close()


def inv_told(kind) -> list:
    from engine import told
    return list(told.T.get(kind) or [])


case("No deal", no_deal)


# ---- 16. [red] a later input proposing to the same buyer replaces the old deal
def replaced():
    sc, herb, first = proposed("replaced", goods=(BANDAGES(), TORCHES(), good("bandage", 1, "bandage0001")))
    try:
        line(sc, "I sell the bandage to the herbalist for 10 silver.", [sell("bandage", herb, 1)])
        d = deals(sc)
        e = sc.g.store.load_entity(first.ref) if first else None
        check("[red] a later input proposing to the same buyer: the old deal withdrawn, replaced", e is not None and e.state == "withdrawn"
              and e.data.get("cause") == "replaced", (e.state, e.data.get("cause")) if e else None)
        check("[red] ...one card for that buyer, the new one", len(d) == 1 and first is not None and d[0].ref != first.ref, [x.ref for x in d])
    finally:
        sc.g.close()


case("a later proposal replaces", replaced)


# ---- 17. [red] two buyers in one line: two deals, the mark at 2
def two_buyers():
    sc = scene("two_buyers", goods=(BANDAGES(), hide(1, "hide000001")))
    try:
        herb, hunter = who(sc, "herbalist"), who(sc, "hunter")
        name = items.display_name(sc.w.pack[1])
        before = snap(sc)
        r = line(sc, f"I sell the bandage to the herbalist and the {name} to the hunter.", [sell("bandage", herb, 2), sell(name, hunter)])
        d = deals(sc)
        check("[red] two buyers in one line: two deals, each holding its own buyer's lot, nothing moved", snap(sc) == before
              and sorted((e.links.get("npc"), tuple(lots_of(e))) for e in d) == sorted([(herb.id, (("bandage0002", 2),)), (hunter.id, (("hide000001", 1),))]),
              [(e.links, lots_of(e)) for e in d])
        check("[red] ...the mark shows 2", mark(r.statuses) == 2, r.statuses[-1:])
    finally:
        sc.g.close()


case("two buyers", two_buyers)


# ---- 18. the buyer uncertain: "who buys?" as today [pinned]; its answer opens a card when the line was not simple [red]
def uncertain():
    for simple in (True, False):
        sc = scene(f"uncertain_{simple}", "guild_house", (hide(1, "hide000001"),))
        try:
            butcher = who(sc, "butcher")
            name = items.display_name(sc.w.pack[0])
            check("(the guild house: the butcher and the quartermaster both buy the hide)", butcher is not None
                  and sum(1 for n in sc.w.present if sc.w.buys(n, inv.category(sc.w.pack[0]))) >= 2)
            before = snap(sc)
            words = f"I sell the {name}." if simple else f"I sell the {name} for 10 silver."
            line(sc, words, [sell(name)])
            asked = sc.g.store.load_question(sc.w.acting) or {}
            check(f"[pinned] '{words}' with two buyers here: 'who buys?' as today, nothing moved", asked.get("kind") == "sale_buyer"
                  and snap(sc) == before, asked)
            line(sc, "the butcher", [{"kind": "look"}])
            if simple:
                check("[pinned] ...the answer to a simple line settles at once, as today", not snap(sc)["items"] and not deals(sc),
                      (snap(sc)["items"], deals(sc)))
            else:
                d = deals(sc)
                check("[red] ...the answer to a line that was not simple opens a card with the butcher, nothing moved", snap(sc) == before
                      and len(d) == 1 and d[0].links.get("npc") == butcher.id and lots_of(d[0]) == [("hide000001", 1)],
                      ([(e.links, lots_of(e)) for e in d], snap(sc) == before))
        finally:
            sc.g.close()
    sc = scene("uncertain_c132", "guild_house", (hide(1, "hide000001"),))
    try:
        name = items.display_name(sc.w.pack[0])
        line(sc, f"I sell the {name} for 10 silver.", [sell(name)])
        asked = sc.g.store.load_question(sc.w.acting)
        was, before, k = R["bind_typed_trades"], snap(sc), len(sc.shown)
        R["bind_typed_trades"] = True
        try:
            got = sc.w.on_answer_sale_buyer(asked, "the butcher")
        finally:
            R["bind_typed_trades"] = was
        check("[pinned] with c132's switch on the answer is declined as today: nothing moved, no card", got is True and snap(sc) == before
              and not deals(sc) and [t for _, t in sc.shown[k:]] and [t for _, t in sc.shown[k:]][-1] in inv_told("sale_declined"),
              (got, sc.shown[k:]))
    finally:
        sc.g.close()


case("the buyer uncertain", uncertain)


# ---- 19. [red] a card outside a place of business: the pane draws it (and only it)
def outside():
    sc = scene("outside", "guild_house", (hide(1, "hide000001"),))
    try:
        butcher = who(sc, "butcher")
        name = items.display_name(sc.w.pack[0])
        check("(the guild house is no place of business)", sc.w.place.type not in sc.w.BUSINESS_PLACES, sc.w.place.type)
        line(sc, f"I sell the {name} to the butcher for 10 silver.", [sell(name, butcher)])
        r = click(sc, "#shop")
        shops = [d for n, d in r.panels if n == "shop"]
        check("[red] a card outside a place of business: #shop draws the pane, with the card", shops and len(shops[-1].get("deal") or []) == 1
              and shops[-1]["deal"][0]["lots"] == [{"uid": "hide000001", "qty": 1}], (shops[-1:], [t for _, t in r.lines]))
        check("[red] ...and nothing to buy or sell by the pane there", shops and shops[-1].get("sellers") == [] and shops[-1].get("sell") == [],
              shops[-1:])
    finally:
        sc.g.close()


case("a card outside a place of business", outside)


# ---- 20. [red] a command that opens no card and moves no coin, after a line that opened one: the status redraws with the count
def stale_mark():
    sc, herb, deal = proposed("stale_mark")
    try:
        r = click(sc, f"#deal no {deal.ref if deal else 'obl:none'}")
        check("[red] a command that moves no coin and closes the card: the status redrawn with a count of 0", mark(r.statuses) == 0,
              r.statuses[-1:])
        r = click(sc, "#character")
        check("[pinned] ...a view after it draws no status (the bar unchanged)", not r.statuses, r.statuses)
    finally:
        sc.g.close()


case("the mark redrawn", stale_mark)


# ---- 21. [red] reopen with a card open: the deal and the mark are there
def reopened():
    sc, herb, deal = proposed("reopened")
    try:
        w = sc.g.reopen()
        sc.w = w
        s = len(sc.statuses)
        w.show_header()
        cards = w.deal_cards(w.acting) if hasattr(w, "deal_cards") else None
        check("[red] reopen with a card open: the deal there, standing, its card shown", deal is not None and len(deals(sc)) == 1
              and cards and cards[0]["id"] == deal.ref, (deals(sc), cards))
        check("[red] ...and the mark", mark(sc.statuses[s:]) == 1, sc.statuses[s:])
    finally:
        sc.g.close()


case("reopen", reopened)


# ---- 22. [red] doc 45 rule 8: a second character beside the acting one, with a deal of its own; asked for "second"
def rule_8():
    sc, herb, first = proposed("rule_8")
    try:
        w = sc.w
        second = simlib.stood_beside(w, "second")
        second.character.inventory = [good("bandage", 4, "second0004")]
        t = {"kind": "sale", "lots": [{"uid": "second0004", "qty": 4}], "rows": [{"name": "bandage x4", "total": 9}], "total": 9,
             "words": "I sell my bandages", "place": second.location, "input": None, "opened": w.minutes}
        theirs = None
        with w.operation("test", "the second's deal"):
            try:
                theirs = obligations.open_(sc.g.store, "deal", herb.id, "second", "bandage x4", w.minutes, terms=t,
                                           key=f"deal:{herb.id}")
            except KeyError:
                pass                                 # no family "deal" before f878
        try:
            check("[red] (the acting character's own deal stands beside it)", first is not None and [e.ref for e in deals(sc)] == [first.ref],
                  [e.ref for e in deals(sc)])
            check("[red] open_ones(who='second') gives the second's only", theirs is not None
                  and [e.ref for e in deals(sc, "second")] == [theirs.ref],
                  [e.ref for e in deals(sc, "second")])
            cards = w.deal_cards("second") if hasattr(w, "deal_cards") else None
            check("[red] deal_cards('second') shows only the second's", cards is not None and theirs is not None
                  and [c["id"] for c in cards] == [theirs.ref], cards)
            mine = w.deal_cards(w.acting) if hasattr(w, "deal_cards") else None
            check("[red] ...and the acting character's cards only theirs", mine is not None and first is not None
                  and [c["id"] for c in mine] == [first.ref], mine)
            ref = theirs.ref if theirs is not None else "obl:none"
            r = click(sc, f"#deal no {ref}")
            check("[red] the acting character's No deal on the second's card is refused, the second's left open",
                  [x for _, x in r.lines] == [STALE] and theirs is not None and sc.g.store.load_entity(ref).state == "offered",
                  [x for _, x in r.lines])
            if theirs is not None:
                with w.operation("test", "the second's deal closed"):
                    obligations.close(sc.g.store, sc.g.store.load_entity(ref), "released", "no_deal", w.minutes, remember=False)
            check("[red] closing the second's leaves the first's open", first is not None and sc.g.store.load_entity(first.ref).state == "offered"
                  and not deals(sc, "second"), sc.g.store.load_entity(first.ref).state if first else None)
        finally:
            del w.player_of
    finally:
        sc.g.close()


case("rule 8: a second character's deal", rule_8)


# ---- 23. [pinned] doc 45 rule 8: propose_sale (and sales_ahead, sale_lots, taken_in) for "second", not acting, is refused by the
# guard; nothing written
def rule_8_guard():
    sc = scene("rule_8_guard", goods=(BANDAGES(),))
    try:
        w = sc.w
        herb = who(sc, "herbalist")
        second = simlib.stood_beside(w, "second")
        theirs = good("bandage", 4, "second0004")
        second.character.inventory = [theirs]
        try:
            from scenes import shop_actions
            from llm.contracts import ActionIntent
            step = ActionIntent(kind="sell", item="bandage", count=4, target=herb.id)
            bound = shop_actions.Bound(theirs, 4, herb, None, True)
            writes, rows, was = sc.g.store._writes, len(ledger.this_turn()), (snap(sc), second.character.model_dump_json())
            err = None
            try:
                w.propose_sale("second", step, bound, "I sell my bandages")
            except Exception as e:
                err = e
            from scenes.world import WorldScene
            check("[pinned] propose_sale for a second character not acting is refused before anything (once it exists, by the guard's "
                  "ValueError)", err is not None and (not hasattr(WorldScene, "propose_sale") or isinstance(err, ValueError)
                                                       and "acting character" in str(err)), repr(err))
            check("[pinned] ...nothing written: no deal for anyone, no row, no store write, both records as they were",
                  not deals(sc) and not deals(sc, "second") and len(ledger.this_turn()) == rows and sc.g.store._writes == writes
                  and (snap(sc), second.character.model_dump_json()) == was)
            for fn, call in (("sales_ahead", lambda: w.sales_ahead("second", 0, herb, "I sell my bandages")),
                             ("sale_lots", lambda: w.sale_lots("second", bound)), ("taken_in", lambda: w.taken_in("second", step))):
                err = None
                try:
                    call()
                except Exception as e:
                    err = e
                check(f"[pinned] {fn} for a second character not acting is refused by the guard's ValueError (once it exists)",
                      not hasattr(WorldScene, fn) or isinstance(err, ValueError) and "acting character" in str(err), repr(err))
            check("[pinned] ...and nothing written by any of them", not deals(sc) and not deals(sc, "second") and len(ledger.this_turn()) == rows
                  and sc.g.store._writes == writes and (snap(sc), second.character.model_dump_json()) == was)
        finally:
            del w.player_of
    finally:
        sc.g.close()


case("rule 8: the guard", rule_8_guard)


# ---- 24. the source: f822's fences [pinned]; "#deal" in all five command lists [red]
def source():
    ROOT = Path(__file__).resolve().parents[2]

    def called(fn) -> list[str]:
        return [n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(fn) if isinstance(n, ast.Call)]
    calls, sale_moves = [], []
    for rel in game_files(with_tools=True):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if "finish_sale" in called(fn):
                calls.append((rel.as_posix(), fn.name))
            for n in ast.walk(fn):
                if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "move" and getattr(n.func.value, "id", "") == "purse":
                    kinds = list(n.args[2:3]) + [k.value for k in n.keywords if k.arg == "kind"]
                    if any(isinstance(k, ast.Constant) and k.value == "sale" for k in kinds):
                        sale_moves.append((rel.as_posix(), fn.name))
    check("[pinned] finish_sale is called only inside settle_sale", calls == [("scenes/shop_actions.py", "settle_sale")], calls)
    check("[pinned] exactly one purse.move of kind 'sale', in finish_sale", sale_moves == [("scenes/shop_actions.py", "finish_sale")], sale_moves)
    from core import typed
    from scenes.world import WorldScene
    from ui.gui import bridge
    world = ast.parse((ROOT / "scenes" / "world.py").read_text(encoding="utf-8"))
    fns = {f.name: f for f in ast.walk(world) if isinstance(f, ast.FunctionDef)}

    def beside_shopsell(fn) -> bool:
        tuples = [n for n in ast.walk(fn) if isinstance(n, ast.Tuple) and any(isinstance(e, ast.Constant) and e.value == "shopsell" for e in n.elts)]
        return bool(tuples) and all(any(isinstance(e, ast.Constant) and e.value == "deal" for e in t.elts) for t in tuples)
    lists = {"bridge HIDDEN": "#deal" in bridge.HIDDEN, "typed PANE_ACTIONS": "deal" in typed.PANE_ACTIONS,
             "FIGHT_LOCKED": "deal" in WorldScene.FIGHT_LOCKED, "the dispatch": beside_shopsell(fns["command"]),
             "customer_rows": beside_shopsell(fns["customer_rows"])}
    check("[red] 'deal' in all five command lists", all(lists.values()), lists)


case("the source", source)


# ---- 25. [red] (A1) a buyer spoken to later in the same line, after the sales as the line says them (steps run in the order read;
# f887 took out deal_then_word, which once moved a talk there): her request holds the deal's one fact, final, since the first sale
# step wrote it before her request was built
def heard_later():
    sc = scene("heard_later", goods=(BANDAGES(), good("healing_draught", 1, "draught0001")))
    try:
        herb = who(sc, "herbalist")
        total = price(sc, [("bandage0002", 2), ("draught0001", 1)], herb)
        fact = FACT.format(Buyer=cap_first(herb.label(sc.w.acting)), goods="bandage x2 and healing draught", amount=money.words(total or 0))
        r = line(sc, "I sell the herbalist the bandage and the healing draught, and ask her what she would give.",
                 [sell("bandage", herb, 2), sell("healing draught", herb, 1),
                  {"kind": "talk", "target": herb.id, "speech": "What would you give for these?"}])
        check("(the case can tell: the talk ran after the two sales)",
              [o.kind for o in sc.w.line_ops][:3] == ["action:sell", "action:sell", "action:talk"], [o.kind for o in sc.w.line_ops])
        asked = [text for t, text in r.reqs if t in PEOPLE]
        check("(the herbalist was asked to answer)", bool(asked), [t for t, _ in r.reqs])
        check("[red] (A1) the buyer spoken to after the sales of her line: her request holds the deal's fact, final, once",
              asked and asked[0].count(fact) == 1 and asked[0].count("has been offered") == 1,
              [l for l in (asked or [""])[0].splitlines() if "offer" in l])
    finally:
        sc.g.close()


case("a buyer spoken to later in the line", heard_later)


# ---- 26. [red] (A1) bind_sale(silent=True): what a loud bind returns, and nothing said or written where a loud one refuses or asks
def silent_bind():
    from engine import retrieval

    def shape(b):
        return None if b is None else (b.item.uid, b.count, getattr(b.buyer, "id", None),
                                       None if b.lot is None else [x.uid for x in b.lot], b.buyer_certain)

    def fresh(sc, goods):
        sc.w.pack.clear()
        for it in goods:
            sc.w.pack.append(it.model_copy(deep=True))
        sc.g.store.clear_question(sc.w.acting)
        ledger.begin()

    def traced(sc, goods, call):
        fresh(sc, goods)
        k, rows, writes, before = len(sc.shown), len(ledger.this_turn()), sc.g.store._writes, snap(sc)
        try:
            got, err = shape(call()), None
        except Exception as e:
            got, err = None, e
        return SimpleNamespace(got=got, err=err, lines=[t for _, t in sc.shown[k:]], rows=ledger.this_turn()[rows:],
                               writes=sc.g.store._writes - writes, asked=sc.g.store.load_question(sc.w.acting), moved=snap(sc) != before)

    def both(sc, name, goods, what, count, buyer_id, writes):
        quiet = traced(sc, goods, lambda: sc.w.bind_sale(sc.w.acting, what, count, buyer_id, "I sell it", silent=True))
        loud = traced(sc, goods, lambda: sc.w.bind_sale(sc.w.acting, what, count, buyer_id, "I sell it"))
        if writes:
            check(f"(the case can tell: {name}: a loud bind says or writes something)", bool(loud.lines or loud.rows or loud.asked),
                  (loud.lines, loud.rows, loud.asked))
        check(f"[red] silent bind_sale, {name}: returns what a loud one returns", quiet.err is None and loud.err is None
              and quiet.got == loud.got, (quiet.err, quiet.got, loud.err, loud.got))
        check(f"[red] ...says nothing and writes nothing: no line, no row, no store write, no question, nothing moved",
              quiet.err is None and not quiet.lines and not quiet.rows and quiet.writes == 0 and quiet.asked is None and not quiet.moved,
              (quiet.err, quiet.lines, quiet.rows, quiet.writes, quiet.asked, quiet.moved))

    sc = scene("silent_bind", goods=())
    try:
        herb, hunter = who(sc, "herbalist"), who(sc, "hunter")
        cloth = items.make_raw(next(m for m in items.MATERIALS if items.MATERIALS[m].family == "cloth"))
        hide_name = items.display_name(hide(1, "hide000001"))
        away = next(n for n in retrieval.people_in_town(sc.g.store, sc.w.world, "parth") if n.id not in {p.id for p in sc.w.present})
        both(sc, "a named buyer", (BANDAGES(),), "bandage", 2, herb.id, False)
        both(sc, "the one buyer here, no one named", (hide(1, "hide000001"),), hide_name, 1, "", False)
        both(sc, "the seller's own id named (no one named)", (hide(1, "hide000001"),), hide_name, 1, sc.w.acting, False)
        both(sc, "an item not carried", (BANDAGES(),), "lantern", 1, herb.id, True)
        both(sc, "a named person who does not buy it", (BANDAGES(),), "bandage", 1, hunter.id, True)
        both(sc, "no one here buys it", (cloth,), items.display_name(cloth), 1, "", True)
        both(sc, "a named person who is not here", (hide(1, "hide000001"),), hide_name, 1, away.id, True)
        both(sc, "words that match no one", (BANDAGES(),), "bandage", 1, "Gorrin the smith", True)
        both(sc, "more than is held", (BANDAGES(),), "bandage", 5, herb.id, True)
    finally:
        sc.g.close()
    sc = scene("silent_bind_ask", "guild_house", ())
    try:
        both(sc, "two buyers here, no one named (the question)", (hide(1, "hide000001"),), items.display_name(hide(1, "hide000001")), 1, "",
             True)
    finally:
        sc.g.close()


case("bind_sale silent", silent_bind)


# ---- 27. [red] (A1) a later step a loud bind would refuse (an item not carried) is left out of the deal: it runs itself and is refused
# with its own line, after the card; nothing replaces the deal
def left_out():
    sc = scene("left_out", goods=(BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        lots = [("bandage0002", 2), ("torch00003", 3)]
        r = line(sc, "I sell the bandage, the lantern and the torch to the herbalist.",
                 [sell("bandage", herb, 2), sell("lantern", herb, 1), sell("torch", herb, 3)])
        d = deals(sc)
        want = card_line(sc, d[0], herb) if d else None
        stated = cards_said(r)
        refusal = [i for i, (_, t) in enumerate(r.lines) if t == "You aren't carrying that."]
        check("(the case can tell: the lantern's refusal stopped the line, f416, so the torch's own step never ran)",
              [o.kind for o in sc.w.line_ops].count("action:sell") == 2, [o.kind for o in sc.w.line_ops])
        check("[red] (A1) a later step a loud bind refuses (a lantern not carried) is left out: one deal, the bandage and the torch, "
              "the torch taken in by the first sale step's look ahead", len(d) == 1 and lots_of(d[0]) == lots, [lots_of(e) for e in d])
        check("[red] ...one card, final", want is not None and [t for _, t in stated] == [want], ([t for _, t in stated], want))
        check("[red] ...the lantern refused with its own line, once, after the card", len(refusal) == 1 and stated
              and refusal[0] > stated[0][0], r.lines)
        check("[red] ...and nothing replaced the deal: the one deal written, open", all_deals(sc) == [("offered", herb.id, lots)], all_deals(sc))
    finally:
        sc.g.close()


case("a later step left out", left_out)


# ---- 28. [red] (A1) a later step to another buyer makes its own deal; the one after it, to the first buyer, joins the first deal
def other_buyer():
    sc = scene("other_buyer", goods=(BANDAGES(), hide(1, "hide000001"), TORCHES()))
    try:
        herb, hunter = who(sc, "herbalist"), who(sc, "hunter")
        name = items.display_name(sc.w.pack[1])
        r = line(sc, f"I sell the bandage to the herbalist, the {name} to the hunter, and the torch to the herbalist.",
                 [sell("bandage", herb, 2), sell(name, hunter), sell("torch", herb, 3)])
        d = {e.links.get("npc"): e for e in deals(sc)}
        check("[red] (A1) a later step to another buyer makes its own deal: the herbalist's holds the bandage and the torch, the hunter's "
              "the hide", set(d) == {herb.id, hunter.id} and lots_of(d[herb.id]) == [("bandage0002", 2), ("torch00003", 3)]
              and lots_of(d[hunter.id]) == [("hide000001", 1)], {k: lots_of(e) for k, e in d.items()})
        stated = [t for _, t in cards_said(r)]
        want = [card_line(sc, d[herb.id], herb), card_line(sc, d[hunter.id], hunter)] if set(d) == {herb.id, hunter.id} else None
        check("[red] ...two cards, each once, each final, the herbalist's first", want is not None and stated == want, (stated, want))
        check("[red] ...two proposal rows, one for each deal", len([x for x in ledger.last() if proposal(x.get("say"))]) == 2,
              [x.get("say") for x in ledger.last() if proposal(x.get("say"))])
        check("[red] ...the mark shows 2", mark(r.statuses) == 2, r.statuses[-1:])
    finally:
        sc.g.close()


case("a later step to another buyer", other_buyer)


# ---- 29. [red] (A1) two steps selling one stack: merged into one lot, held to what the pack holds
def one_stack():
    sc = scene("one_stack", goods=(good("bandage", 3, "bandage0003"),))
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I sell two bandages to the herbalist, and two more bandages to her.",
                 [sell("bandage", herb, 2), sell("bandages", herb, 2)])
        d = deals(sc)
        check("(the case can tell: both sale steps ran, neither dropped as a repeat by the audit)",
              [o.kind for o in sc.w.line_ops][:2] == ["action:sell", "action:sell"], [o.kind for o in sc.w.line_ops])
        check("[red] (A1) two steps selling one stack of three, two each: one deal, one lot of three (held to the pack, never four)",
              len(d) == 1 and lots_of(d[0]) == [("bandage0003", 3)], [lots_of(e) for e in d])
        check("[red] ...priced as that lot", len(d) == 1 and d[0].data["terms"]["total"] == price(sc, [("bandage0003", 3)], herb),
              [e.data["terms"].get("total") for e in d])
        check("[red] ...one card, final", len(d) == 1 and [t for _, t in cards_said(r)] == [card_line(sc, d[0], herb)],
              [t for _, t in cards_said(r)])
    finally:
        sc.g.close()


case("two steps selling one stack", one_stack)


# ---- 30. [red] (A1) the "who buys?" answer proposes with no look-ahead: its step is built outside run_step and the plan it finds is
# an earlier input's, here holding a step equal to its own by value and a sale of a wolf hide to the butcher after it
def answer_alone():
    wolf = items.make_raw("wolf_hide").model_copy(update={"uid": "wolfhide01"})
    sc = scene("answer_alone", "guild_house", (hide(1, "hide000001"), wolf))
    cls = type(sc.w)
    real, seen = getattr(cls, "propose_sale", None), []

    def watched(self, seller_id, intent, *a, **k):
        seen.append(intent)
        return real(self, seller_id, intent, *a, **k)
    try:
        from llm.contracts import ActionIntent
        butcher = who(sc, "butcher")
        name, other = items.display_name(sc.w.pack[0]), items.display_name(sc.w.pack[1])
        words = f"I sell the {name} for 10 silver."
        line(sc, words, [sell(name)])
        check("(the case can tell: 'who buys?' was asked)", (sc.g.store.load_question(sc.w.acting) or {}).get("kind") == "sale_buyer",
              sc.g.store.load_question(sc.w.acting))
        twin = ActionIntent(kind="sell", item=name, count=1, target=butcher.id)
        twin._source_clause = words
        sc.w.plan_now = [twin, ActionIntent(kind="sell", item=other, count=1, target=butcher.id)]
        if real is not None:
            cls.propose_sale = watched
        r = line(sc, "the butcher", [{"kind": "look"}])
        if real is not None:
            cls.propose_sale = real
        check("(the case can tell: the answer's step equals the stale plan's first by value, and is not it)", len(seen) == 1
              and seen[0] == twin and seen[0] is not twin, seen)
        d = deals(sc)
        check("[red] (A1) the answer proposes the hide alone: no look-ahead over a plan that is not its own, the wolf hide left out",
              len(d) == 1 and d[0].links.get("npc") == butcher.id and lots_of(d[0]) == [("hide000001", 1)]
              and not (d[0].data["terms"].get("steps") or []), [(e.links, lots_of(e), e.data["terms"].get("steps")) for e in d])
        check("[red] ...one card, final", len(d) == 1 and [t for _, t in cards_said(r)] == [card_line(sc, d[0], butcher)],
              [t for _, t in cards_said(r)])
    finally:
        if real is not None:
            cls.propose_sale = real
        sc.g.close()


case("the answer proposes alone", answer_alone)


# ---- 31. [red] a good bought in the line after its deal was written, then sold to the same buyer: that deal grows, stated again by
# the step that grew it; no second deal opens and nothing is withdrawn (A1 holds such a step cannot come, and it can: the
# look-ahead found no bandage in the pack)
def grown():
    sc = scene("grown", goods=(TORCHES(),))
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I sell the torches to the herbalist, buy a bandage from her, and sell her the bandage.",
                 [sell("torch", herb, 3), {"kind": "buy", "ware": "bandage", "target": herb.id}, sell("bandage", herb, 1)])
        bandage = next((i for i in sc.w.pack if items.display_name(i) == "bandage"), None)
        check("(the case can tell: the bandage was bought in the line, between the sales)", [o.kind for o in sc.w.line_ops][:3]
              == ["action:sell", "action:buy", "action:sell"] and any(x.get("kind") == "paid" for x in sc.w.line_ops[1].rows),
              [(o.kind, [x.get("kind") for x in o.rows]) for o in sc.w.line_ops])
        lots = [("torch00003", 3), (getattr(bandage, "uid", ""), 1)]
        d = deals(sc)
        check("[red] a good bought in the line, then sold to the same buyer: her one deal grown to hold it", len(d) == 1
              and lots_of(d[0]) == lots, [lots_of(e) for e in d])
        check("[red] ...no second deal written, nothing withdrawn", all_deals(sc) == [("offered", herb.id, lots)], all_deals(sc))
        stated = [t for _, t in cards_said(r)]
        check("[red] ...stated again by the step that grew it: two cards, the first the torches alone, the second the grown deal",
              len(stated) == 2 and "bandage" not in stated[0] and d and stated[1] == card_line(sc, d[0], herb), stated)
        total = price(sc, lots, herb)
        fact = FACT.format(Buyer=cap_first(herb.label(sc.w.acting)), goods="torch x3 and bandage", amount=money.words(total or 0))
        says = [say for _, say in saved_offers(sc)]
        check("[red] ...the record keeps each proposal as it was committed, the last the grown one", len(says) == 2 and says[-1] == fact
              and says == [x.get("say") for x in ledger.last() if proposal(x.get("say"))], (says, fact))
    finally:
        sc.g.close()


case("a deal grown by a good bought in the line", grown)


# ---- 32. [red] several sale steps on one alike gear lot, or on one good over two stacks: each step taken in gets what it would take
# once the earlier steps' goods had gone (the next alike piece, the next stack), never the first one's uid again with the rest lost
def alike_lots():
    dagger = items.make("dagger", "common", 2)
    sc = scene("alike_lots", goods=(dagger.model_copy(deep=True, update={"uid": "daggerA001"}),
                                     dagger.model_copy(deep=True, update={"uid": "daggerB001"})))
    try:
        name = items.display_name(sc.w.pack[0])
        smith = who(sc, "smith")
        check("(the case can tell: the two daggers are one alike lot, and the smith buys them)", smith is not None
              and sc.w.buys(smith, inv.category(sc.w.pack[0])) and inv.alike(sc.w.pack[0], sc.w.pack[1]), name)
        lots = [("daggerA001", 1), ("daggerB001", 1)]
        r = line(sc, f"I sell a dagger to the smith and the other {name} to him too.", [sell("dagger", smith, 1), sell(name, smith, 1)])
        check("(the case can tell: both sale steps ran)", [o.kind for o in sc.w.line_ops].count("action:sell") == 2,
              [o.kind for o in sc.w.line_ops])
        d = deals(sc)
        check("[red] two sale steps on two alike daggers: one deal holding both daggers, never the first one twice", len(d) == 1
              and lots_of(d[0]) == lots, [(lots_of(e), e.data["terms"].get("steps")) for e in d])
        check("[red] ...priced as both, and one card, final", len(d) == 1 and d[0].data["terms"]["total"] == price(sc, lots, smith)
              and [t for _, t in cards_said(r)] == [card_line(sc, d[0], smith)], [t for _, t in cards_said(r)])
    finally:
        sc.g.close()
    sc = scene("two_stacks", goods=(good("bandage", 2, "bandageA01"), good("bandage", 2, "bandageB01")))
    try:
        herb = who(sc, "herbalist")
        lots = [("bandageA01", 2), ("bandageB01", 2)]
        r = line(sc, "I sell two bandages to the herbalist and two more to her.", [sell("bandage", herb, 2), sell("bandages", herb, 2)])
        check("(the case can tell: both sale steps ran)", [o.kind for o in sc.w.line_ops].count("action:sell") == 2,
              [o.kind for o in sc.w.line_ops])
        d = deals(sc)
        check("[red] two sale steps of two on two stacks of two bandages: one deal holding both stacks, never the first one twice",
              len(d) == 1 and lots_of(d[0]) == lots, [(lots_of(e), e.data["terms"].get("steps")) for e in d])
        check("[red] ...priced as both, and one card, final", len(d) == 1 and d[0].data["terms"]["total"] == price(sc, lots, herb)
              and [t for _, t in cards_said(r)] == [card_line(sc, d[0], herb)], [t for _, t in cards_said(r)])
    finally:
        sc.g.close()


case("several steps on one alike lot or two stacks", alike_lots)


# ---- 33. [red] a later sale step that leaves run_step's ordinary way to on_sell (here a persuasion check, which makes the step a talk)
# is not taken into a deal ahead of its turn: only a step that would reach on_sell as the first did is
def off_path():
    sc = scene("off_path", goods=(BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I sell the bandage to the herbalist, and talk her into taking the torch.",
                 [sell("bandage", herb, 2), {**sell("torch", herb, 3), "checks": ["persuasion"]}])
        asked = [t for t, _ in r.reqs if t in PEOPLE]
        check("(the case can tell: the torch's step was made a talk by its check: the herbalist was asked to answer, the torch kept)",
              bool(asked) and any(i.uid == "torch00003" for i in sc.w.pack), ([t for t, _ in r.reqs], [i.uid for i in sc.w.pack]))
        d = deals(sc)
        check("[red] a later sale step a check makes a talk is not taken in: one deal, the bandage alone", len(d) == 1
              and lots_of(d[0]) == [("bandage0002", 2)], [lots_of(e) for e in d])
        check("[red] ...one card, final", len(d) == 1 and [t for _, t in cards_said(r)] == [card_line(sc, d[0], herb)],
              [t for _, t in cards_said(r)])
    finally:
        sc.g.close()


case("a later step off the ordinary path", off_path)


# ---- 34. [red] the "who buys?" answer to a step of a line that wrote a deal with the buyer it names joins that deal (the asked input
# kept with the question), and never replaces it
def answer_joins():
    wolf = items.make_raw("wolf_hide").model_copy(update={"uid": "wolfhide01"})
    sc = scene("answer_joins", "guild_house", (hide(1, "hide000001"), wolf))
    try:
        butcher = who(sc, "butcher")
        a, b = items.display_name(sc.w.pack[0]), items.display_name(sc.w.pack[1])
        line(sc, f"I sell him the {a}, and the {b} as well.", [sell(a, butcher), sell(b)])     # no one named in the words (f667)
        first = deals(sc)
        check("(the case can tell: the line asked who buys the wolf hide)", (sc.g.store.load_question(sc.w.acting) or {}).get("kind")
              == "sale_buyer", sc.g.store.load_question(sc.w.acting))
        r = line(sc, "the butcher", [{"kind": "look"}])
        d = deals(sc)
        lots = [("hide000001", 1), ("wolfhide01", 1)]
        check("[red] the answer joins the deal its line wrote with the butcher: the same deal, holding both hides", len(d) == 1
              and len(first) == 1 and d[0].ref == first[0].ref and lots_of(d[0]) == lots, [(e.ref, lots_of(e)) for e in d])
        check("[red] ...nothing withdrawn or replaced", all_deals(sc) == [("offered", butcher.id, lots)], all_deals(sc))
        check("[red] ...the answer states the joined deal, final", len(d) == 1 and [t for _, t in cards_said(r)] == [card_line(sc, d[0], butcher)],
              [t for _, t in cards_said(r)])
        total = price(sc, lots, butcher)
        fact = FACT.format(Buyer=cap_first(butcher.label(sc.w.acting)), goods=f"{a} and {b}", amount=money.words(total or 0))
        check("[red] ...and its record keeps that proposal as committed", [say for _, say in saved_offers(sc)] == [fact], (saved_offers(sc), fact))
    finally:
        sc.g.close()


case("the answer joins its line's deal", answer_joins)


def held_by(sc) -> dict:
    """The open deals of the acting character's: {their buyer: their lots}."""
    return {e.links.get("npc"): lots_of(e) for e in deals(sc)}


def deal_of(sc, npc):
    return next((e for e in deals(sc) if npc is not None and e.links.get("npc") == npc.id), None)


def shorts(held, count) -> list:
    """f822's short lines (told.yaml sale_short) for this count held and this count offered."""
    return [s.format(held=held, count=count) for s in inv_told("sale_short")]


def refusals(sc) -> list:
    """The refused rows the last line's operations committed: (the operation's kind, the reason)."""
    return [(o.kind, x.get("why")) for o in sc.w.line_ops for x in o.rows if x.get("kind") == "refused"]


def marked(sc, *places):
    """Before the next line's first step runs, the steps at these places carry a mark the look ahead passes over and run_step lets
    through to on_sell: a focused inspection whose action is other (world.py run_step), so each runs its own sale at its turn."""
    real = sc.w.prepare_step

    def marking(i, plan, text):
        if i == 0:
            for k in places:
                if k < len(plan):
                    plan[k]._focused_inspection = SimpleNamespace(action="other", settles_time=False)
        return real(i, plan, text)
    sc.w.prepare_step = marking
    return lambda: sc.w.__dict__.pop("prepare_step", None)


def settled_apart(sc, how, one, two, first, second):
    """Two buyers' cards from one line: each holds its own pieces; Settle on the first leaves the second current, and it settles."""
    check(f"[red] {how}: each card holds its own pieces, never the same one", one is not None and two is not None
          and held_by(sc) == {one.id: first, two.id: second}, held_by(sc))
    a, b = deal_of(sc, one), deal_of(sc, two)
    before = snap(sc)
    if a is not None:
        click(sc, settle_words(a))
    e = sc.g.store.load_entity(b.ref) if b is not None else None
    cards = sc.w.deal_cards(sc.w.acting) if hasattr(sc.w, "deal_cards") else []
    check("[red] ...Settle on the first card sells its pieces and leaves the second current: open, its lots unchanged and in the pack, "
          "its card drawn", a is not None and snap(sc)["coins"] - before["coins"] == a.data["terms"]["total"] and e is not None
          and e.state == "offered" and lots_of(e) == second and [c["id"] for c in cards] == [e.ref]
          and all(any(i.uid == uid and i.quantity >= n for i in sc.w.pack) for uid, n in second),
          ((e.state, lots_of(e)) if e else None, [c["id"] for c in cards], [(i.uid, i.quantity) for i in sc.w.pack]))
    mid = snap(sc)
    if e is not None:
        click(sc, settle_words(e))
    e = sc.g.store.load_entity(b.ref) if b is not None else None
    check("[red] ...and Settle on the second sells its own pieces at its total, the deal taken", e is not None
          and snap(sc)["coins"] - mid["coins"] == e.data["terms"]["total"] and e.state == "taken"
          and not [i for i in sc.w.pack if i.uid in {uid for uid, _ in second}],
          ((e.state, e.data["terms"].get("total")) if e else None, snap(sc)["coins"] - mid["coins"]))


# ---- 35. [red] (the owner's ruling (5)) claims across buyers: two buyers named for one lot of alike gear, or for one good in two
# stacks, each hold their own pieces and settling one leaves the other current; a step whose goods another buyer's card holds is
# refused with f822's short line and opens no card, as the first step to its buyer, or as a later step to a buyer whose card the
# look ahead wrote (not taken in, it runs itself)
def across_buyers():
    dagger = items.make("dagger", "common", 2)
    sc = scene("across_alike", "cinderhold_forge", (dagger.model_copy(deep=True, update={"uid": "daggerA001"}),
                                                    dagger.model_copy(deep=True, update={"uid": "daggerB001"})))
    try:
        smiths = [n for n in sc.w.present if n.role == "smith"]
        name = items.display_name(sc.w.pack[0])
        check("(the case can tell: two smiths at the Cinderhold forge, each buying the two alike daggers)", len(smiths) == 2
              and all(sc.w.buys(n, inv.category(sc.w.pack[0])) for n in smiths) and inv.alike(sc.w.pack[0], sc.w.pack[1]),
              [n.role for n in sc.w.present])
        one, two = (smiths + [None, None])[:2]
        line(sc, f"I sell a {name} to one smith and the other {name} to the other smith.", [sell(name, one, 1), sell(name, two, 1)])
        check("(the case can tell: both sale steps ran)", [o.kind for o in sc.w.line_ops].count("action:sell") == 2,
              [o.kind for o in sc.w.line_ops])
        settled_apart(sc, "two smiths named for one lot of two alike daggers", one, two, [("daggerA001", 1)], [("daggerB001", 1)])
    finally:
        sc.g.close()
    sc = scene("across_stacks", "guild_house", (hide(1, "hideA00001"), hide(1, "hideB00001")))
    try:
        butcher, quarter = who(sc, "butcher"), who(sc, "quartermaster")
        name = items.display_name(sc.w.pack[0])
        check("(the case can tell: one good in two stacks, and both the butcher and the quartermaster buy it)", butcher is not None
              and quarter is not None and inv.same_stack(sc.w.pack[0], sc.w.pack[1]) and sc.w.buys(quarter, inv.category(sc.w.pack[0])))
        line(sc, f"I sell a {name} to the butcher and the other {name} to the quartermaster.", [sell(name, butcher, 1), sell(name, quarter, 1)])
        settled_apart(sc, "the butcher and the quartermaster named for one hide in two stacks", butcher, quarter, [("hideA00001", 1)],
                      [("hideB00001", 1)])
    finally:
        sc.g.close()
    sc = scene("across_none_left", "guild_house", (hide(1, "hideA00001"),))
    try:
        butcher, quarter = who(sc, "butcher"), who(sc, "quartermaster")
        name = items.display_name(sc.w.pack[0])
        r = line(sc, f"I sell the {name} to the butcher and the {name} to the quartermaster.", [sell(name, butcher, 1), sell(name, quarter, 1)])
        said = [t for _, t in r.lines]
        check("[red] a step whose goods another buyer's card holds (one hide, named for the butcher and then the quartermaster): "
              "refused with f822's short line, once (held 1, offered 2)", len([t for t in said if t in shorts(1, 2)]) == 1, said)
        check("[red] ...no card for the quartermaster, written or said: the butcher's alone, holding the hide",
              all_deals(sc) == [("offered", butcher.id if butcher else "", [("hideA00001", 1)])]
              and len(cards_said(r)) == 1 and deal_of(sc, butcher) is not None
              and cards_said(r)[0][1] == card_line(sc, deal_of(sc, butcher), butcher), (all_deals(sc), cards_said(r)))
    finally:
        sc.g.close()
    wolf = items.make_raw("wolf_hide").model_copy(update={"uid": "wolfhide01"})
    sc = scene("across_ahead", "guild_house", (hide(1, "hideA00001"), wolf))
    try:
        butcher, quarter = who(sc, "butcher"), who(sc, "quartermaster")
        a, b = items.display_name(sc.w.pack[0]), items.display_name(sc.w.pack[1])
        r = line(sc, f"I sell the {a} to the quartermaster, the {b} to the butcher, and the {a} to the butcher.",
                 [sell(a, quarter, 1), sell(b, butcher, 1), sell(a, butcher, 1)])
        check("(the case can tell: the three sale steps ran)", [o.kind for o in sc.w.line_ops].count("action:sell") == 3,
              [o.kind for o in sc.w.line_ops])
        said = [t for _, t in r.lines]
        check("[red] a later step to the butcher, whose goods the quartermaster's card took first: not taken into the butcher's card "
              "by its look ahead; refused at its turn with the short line, once", len([t for t in said if t in shorts(1, 2)]) == 1
              and held_by(sc) == {quarter.id: [("hideA00001", 1)], butcher.id: [("wolfhide01", 1)]}, (held_by(sc), said))
    finally:
        sc.g.close()


case("claims across buyers", across_buyers)


# ---- 36. [red] a step the look ahead passed over for a mark it carries, which still sells at its turn: when its own buyer's card
# already holds its goods it says nothing again in its line (no second card, row or event, as a step taken in does); when another
# buyer's card holds them it is refused with the short line, and neither card changes
def gated():
    sc = scene("gated_held", goods=(BANDAGES(),))
    undo = marked(sc, 1)
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I sell two bandages to the herbalist, and the bandages to her as well.",
                 [sell("bandage", herb, 2), sell("bandages", herb, 2)])
        d = deals(sc)
        check("(the case can tell: the second step carried the mark and ran its own sale step)",
              len(sc.w.plan_now or ()) == 2 and getattr(sc.w.plan_now[1], "_focused_inspection", None) is not None
              and [o.kind for o in sc.w.line_ops].count("action:sell") == 2, [o.kind for o in sc.w.line_ops])
        fact = FACT.format(Buyer=cap_first(herb.label(sc.w.acting)), goods="bandage x2",
                           amount=money.words(price(sc, [("bandage0002", 2)], herb) or 0))
        asked = [text for t, text in r.reqs if t in NARRATOR]
        check("[red] a marked step whose goods its own buyer's card holds: the deal unchanged (its lots, and the one step it was written "
              "for: the look ahead passed the marked one over), one card said once", len(d) == 1 and lots_of(d[0]) == [("bandage0002", 2)]
              and [s[1] for s in d[0].data["terms"].get("steps") or []] == [0] and [t for _, t in cards_said(r)] == [card_line(sc, d[0], herb)],
              ([(lots_of(e), e.data["terms"].get("steps")) for e in d], [t for _, t in cards_said(r)]))
        check("[red] ...one proposal row in the line's record, the narrator told it once, and nothing refused",
              [say for _, say in saved_offers(sc)] == [fact] and asked and asked[0].count("has been offered") == 1
              and asked[0].count("The player offers") == 1 and not refusals(sc),
              (saved_offers(sc), [l for l in (asked or [""])[0].splitlines() if "offer" in l], refusals(sc)))
    finally:
        undo()
        sc.g.close()
    wolf = items.make_raw("wolf_hide").model_copy(update={"uid": "wolfhide01"})
    sc = scene("gated_other", "guild_house", (hide(1, "hideA00001"), wolf))
    undo = marked(sc, 2)
    try:
        butcher, quarter = who(sc, "butcher"), who(sc, "quartermaster")
        a, b = items.display_name(sc.w.pack[0]), items.display_name(sc.w.pack[1])
        r = line(sc, f"I sell the {a} to the butcher, the {b} to the quartermaster, and the {a} to the quartermaster as well.",
                 [sell(a, butcher, 1), sell(b, quarter, 1), sell(a, quarter, 1)])
        check("(the case can tell: the third step carried the mark and ran its own sale step)",
              len(sc.w.plan_now or ()) == 3 and getattr(sc.w.plan_now[2], "_focused_inspection", None) is not None
              and [o.kind for o in sc.w.line_ops].count("action:sell") == 3, [o.kind for o in sc.w.line_ops])
        said = [t for _, t in r.lines]
        check("[red] a marked step whose goods another buyer's card holds, its own buyer's card written: refused with the short line, "
              "once, and neither card changes", len([t for t in said if t in shorts(1, 2)]) == 1
              and held_by(sc) == {butcher.id: [("hideA00001", 1)], quarter.id: [("wolfhide01", 1)]}
              and len(cards_said(r)) == 2, (held_by(sc), said))
    finally:
        undo()
        sc.g.close()


case("a marked step whose goods a card holds", gated)


# ---- 37. [red] the "who buys?" answer and the line's claims: on a stack its line's deal with that buyer partly holds, it takes the
# rest; when that deal holds it all, the answer (its own input) restates the card unchanged; naming a buyer whose goods another card
# of the line holds, it is refused with the short line and opens no card
def answer_claims():
    sc = scene("answer_shared", "guild_house", (hide(1, "hideA00001"), hide(1, "hideB00001")))
    try:
        butcher = who(sc, "butcher")
        name = items.display_name(sc.w.pack[0])
        line(sc, f"I sell him a {name}, and the other {name} as well.", [sell(name, butcher, 1), sell(name, None, 1)])
        first = deals(sc)
        check("(the case can tell: the line asked who buys the second hide)", (sc.g.store.load_question(sc.w.acting) or {}).get("kind")
              == "sale_buyer", sc.g.store.load_question(sc.w.acting))
        r = line(sc, "the butcher", [{"kind": "look"}])
        d = deals(sc)
        lots = [("hideA00001", 1), ("hideB00001", 1)]
        check("[red] the answer's step on a stack its line's deal partly holds: the same deal, holding both hides, never the first twice",
              len(d) == 1 and len(first) == 1 and d[0].ref == first[0].ref and lots_of(d[0]) == lots, [(e.ref, lots_of(e)) for e in d])
        check("[red] ...stated by the answer, final", len(d) == 1 and [t for _, t in cards_said(r)] == [card_line(sc, d[0], butcher)],
              [t for _, t in cards_said(r)])
    finally:
        sc.g.close()
    for answer, role in (("the butcher", "butcher"), ("the quartermaster", "quartermaster")):
        sc = scene(f"answer_none_left_{role}", "guild_house", (hide(1, "hideA00001"),))
        try:
            butcher, named = who(sc, "butcher"), who(sc, role)
            name = items.display_name(sc.w.pack[0])
            line(sc, f"I sell him the {name}, and the {name} as well.", [sell(name, butcher, 1), sell(name, None, 1)])
            check("(the case can tell: the line asked who buys the hide again)", (sc.g.store.load_question(sc.w.acting) or {}).get("kind")
                  == "sale_buyer", sc.g.store.load_question(sc.w.acting))
            r = line(sc, answer, [{"kind": "look"}])
            d = deal_of(sc, butcher)
            said = [t for _, t in r.lines]
            if role == "butcher":
                check("[red] the answer naming the buyer whose card of the line holds it all: the card restated unchanged, nothing refused",
                      all_deals(sc) == [("offered", butcher.id, [("hideA00001", 1)])] and d is not None
                      and [t for _, t in cards_said(r)] == [card_line(sc, d, butcher)] and not [t for t in said if t in shorts(1, 2)],
                      (all_deals(sc), said))
            else:
                check("[red] the answer naming another buyer, the line's card holding it all: refused with the short line, once, no card "
                      "for the quartermaster", len([t for t in said if t in shorts(1, 2)]) == 1 and not cards_said(r)
                      and all_deals(sc) == [("offered", butcher.id, [("hideA00001", 1)])], (all_deals(sc), said))
        finally:
            sc.g.close()


case("the answer and the line's claims", answer_claims)


# ---- 38. [red] ordinary_sale: a sale step carrying any mark the step's way to on_sell reads, or with either trade trial on (c132,
# c182), or with a social check, is not one the look ahead takes in; AHEAD_GATES is pinned to the marks run_step, prepare_step,
# material_declaration.blocked and execute_deed read, less those named here as no gate, so a mark added there fails here
NOT_GATES = {"_deed_key": "the deed's key (execute_deed), on every step of a deed's plan",
             "_stock_gift": "a give has already handled its stock before the final contract check (c273)",
             "_named": "the target the reader named (f824), kept before a handler fills one in",
             "_source_clause": "the step's own words", "_replaces_question": "set only on a step carrying _deed_first",
             "_improv_outcome_checked": "set after on_<kind> has run (c201)", "_improv_unsettled": "read after on_<kind> has run (c201)",
             "_repeat_minutes": "a watch's length", "approach": "a watch's (run_step reads it for look, wait, other, search, move)",
             "choice": "a watch's", "_viewer": "a watch's", "_place": "a watch's", "_subjects": "a watch's", "_trail": "a watch's"}


def step_marks(root) -> set:
    """The marks the step's way to on_sell reads: every name read off the step (getattr with a constant name, or an attribute) in
    world.py run_step, prepare_step and execute_deed and material_declaration.blocked that is not an ActionIntent field or method."""
    from llm.contracts import ActionIntent
    found = set()
    for rel, names, steps in (("scenes/world.py", {"run_step", "prepare_step", "execute_deed"}, {"intent"}),
                              ("scenes/material_declaration.py", {"blocked"}, {"step"})):
        tree = ast.parse((root / rel).read_text(encoding="utf-8"))
        for fn in [f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name in names]:
            def is_step(n):
                return (isinstance(n, ast.Name) and n.id in steps or isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name)
                        and n.value.id == "plan")
            for n in ast.walk(fn):
                if (isinstance(n, ast.Call) and getattr(n.func, "id", "") == "getattr" and len(n.args) >= 2 and is_step(n.args[0])
                        and isinstance(n.args[1], ast.Constant)):
                    found.add(n.args[1].value)
                elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load) and is_step(n.value):
                    found.add(n.attr)
    return {m for m in found if m not in ActionIntent.model_fields and not callable(getattr(ActionIntent, m, None))}


def ordinary():
    from llm.contracts import ActionIntent
    from scenes import road_reading, shop_actions
    root = Path(__file__).resolve().parents[2]
    marks = step_marks(root)
    gates = getattr(shop_actions, "AHEAD_GATES", None)
    check("[red] AHEAD_GATES is the marks the step's way to on_sell reads, less those named as no gate (a hand-kept list drifts)",
          gates is not None and set(gates) == marks - set(NOT_GATES) and len(set(gates)) == len(gates),
          (sorted(marks - set(NOT_GATES) - set(gates or ())), sorted(set(gates or ()) - marks)))
    check("(the scan can tell: it finds marks, every one named as no gate among them)", len(marks) > 20 and set(NOT_GATES) <= marks,
          sorted(set(NOT_GATES) - marks))
    sc = scene("ordinary", goods=(BANDAGES(),))
    try:
        w = sc.w
        herb = who(sc, "herbalist")
        has = hasattr(w, "ordinary_sale")
        plain = lambda **k: ActionIntent(kind="sell", item="bandage", count=2, target=herb.id, **k)
        check("[red] ordinary_sale: a plain sale step is one the look ahead takes in", has and w.ordinary_sale(plain()))
        for g in sorted(marks - set(NOT_GATES)):
            if g == "road_option":
                step = road_reading.step_type(ActionIntent)(kind="sell", item="bandage", count=2, target=herb.id, road_option="attempt_aid")
            else:
                step = plain()
                setattr(step, g, SimpleNamespace(action="other"))
            check(f"[red] ...one carrying {g} is not", has and not w.ordinary_sale(step))
        check("[red] ...nor one with a social check (it is made a talk)", has and not w.ordinary_sale(plain(checks=["persuasion"])))
        check("[red] ...nor a step of another kind", has and not w.ordinary_sale(ActionIntent(kind="give", item="bandage", target=herb.id)))
        for switch, trial in (("bind_typed_trades", "c132"), ("verify_purchase_authority", "c182")):
            was = R.get(switch)
            R[switch] = True
            try:
                check(f"[red] ...nor any sale step with {trial}'s switch on ({switch}): its trial reads the step again at its turn",
                      has and not w.ordinary_sale(plain()))
            finally:
                if was is None:
                    R.pop(switch, None)
                else:
                    R[switch] = was
    finally:
        sc.g.close()


case("ordinary_sale and its gates", ordinary)


# ---- 39. [red] a step taken in by the look ahead, more of its good bought before its turn: at its turn it returns, as taken in, and
# takes none of what was bought (the deal holds what the line named)
def taken_then_bought():
    sc = scene("taken_then_bought", goods=(BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        r = line(sc, "I sell a bandage to the herbalist, buy a bandage from her, and sell her the other bandage.",
                 [sell("bandage", herb, 1), {"kind": "buy", "ware": "bandage", "target": herb.id}, sell("bandages", herb, 1)])
        held = sum(i.quantity for i in sc.w.pack if items.display_name(i) == "bandage")
        check("(the case can tell: the three steps ran, and the bandage bought joined the stack the deal holds)",
              [o.kind for o in sc.w.line_ops][:3] == ["action:sell", "action:buy", "action:sell"] and held == 3
              and [(i.uid, i.quantity) for i in sc.w.pack if items.display_name(i) == "bandage"] == [("bandage0002", 3)],
              ([o.kind for o in sc.w.line_ops], [(i.uid, i.quantity) for i in sc.w.pack]))
        d = deals(sc)
        check("[red] the step taken in returns at its turn: the deal holds the two bandages the line named, one card said once",
              len(d) == 1 and lots_of(d[0]) == [("bandage0002", 2)] and [t for _, t in cards_said(r)] == [card_line(sc, d[0], herb)],
              ([lots_of(e) for e in d], [t for _, t in cards_said(r)]))
    finally:
        sc.g.close()


case("a step taken in, more of its good bought before its turn", taken_then_bought)


# ---- 40. [red] (the owner's ruling (6)) a step that names a piece passes over a piece the line's cards hold when another answers its
# words as well: two copper daggers of different item levels (one name, not alike) are each offered, to two smiths or to one, with
# nothing refused or dropped; when the only piece the words best name is on a card, the outcome stands (refused to another buyer,
# silent to the same one), and a piece that answers the words less well (an iron dagger) is never taken in its place
def unlike_pieces():
    def daggers(*extra):
        a = items.make("dagger", "common", 2).model_copy(update={"uid": "daggerA001"})
        b = items.make("dagger", "common", 3).model_copy(update={"uid": "daggerB001"})
        return (a, b, *extra)
    iron = items.make("dagger", "common", 2, material="iron").model_copy(update={"uid": "daggerI001"})
    sc = scene("unlike_two_smiths", "cinderhold_forge", daggers())
    try:
        smiths = [n for n in sc.w.present if n.role == "smith"]
        one, two = (smiths + [None, None])[:2]
        name = items.display_name(sc.w.pack[0])
        check("(the case can tell: two daggers of one name that are not alike, and two smiths)", len(smiths) == 2
              and items.display_name(sc.w.pack[1]) == name and not inv.alike(sc.w.pack[0], sc.w.pack[1]), name)
        r = line(sc, f"I sell a {name} to one smith and the other {name} to the other smith.", [sell(name, one, 1), sell(name, two, 1)])
        check("[red] two pieces of one name, not alike, to two smiths: each card holds its own dagger, nothing refused",
              one is not None and held_by(sc) == {one.id: [("daggerA001", 1)], two.id: [("daggerB001", 1)]} and not refusals(sc)
              and len(cards_said(r)) == 2, (held_by(sc), refusals(sc), [t for _, t in r.lines]))
    finally:
        sc.g.close()
    sc = scene("unlike_one_smith", "cinderhold_forge", daggers())
    try:
        smith = who(sc, "smith")
        name = items.display_name(sc.w.pack[0])
        r = line(sc, f"I sell a {name} to the smith, and the other {name} to her too.",
                 [sell(name, smith, 1), sell("other " + name, smith, 1)])
        check("(the case can tell: both sale steps ran)", [o.kind for o in sc.w.line_ops].count("action:sell") == 2,
              [o.kind for o in sc.w.line_ops])
        d = deal_of(sc, smith)
        check("[red] ...and to one smith: one card holding both daggers, said once, nothing refused or dropped",
              len(deals(sc)) == 1 and d is not None and lots_of(d) == [("daggerA001", 1), ("daggerB001", 1)] and not refusals(sc)
              and [t for _, t in cards_said(r)] == [card_line(sc, d, smith)], (held_by(sc), refusals(sc), [t for _, t in r.lines]))
    finally:
        sc.g.close()
    for how, plan_two in (("to the other smith", lambda one, two: two), ("to the same smith again", lambda one, two: one)):
        sc = scene("unlike_only_" + ("other" if "other" in how else "same"), "cinderhold_forge",
                   (items.make("dagger", "common", 2).model_copy(update={"uid": "daggerA001"}), iron))
        try:
            smiths = [n for n in sc.w.present if n.role == "smith"]
            one, two = (smiths + [None, None])[:2]
            name = items.display_name(sc.w.pack[0])
            check("(the case can tell: a copper dagger and an iron dagger, the words 'copper dagger' best naming the copper one)",
                  items.display_name(sc.w.pack[1]) != name and inv.find(sc.w.pack, name) is sc.w.pack[0]
                  and inv.find(sc.w.pack[1:], name) is sc.w.pack[1], [items.display_name(i) for i in sc.w.pack])
            r = line(sc, f"I sell the {name} to one smith and the {name}s {how}.", [sell(name, one, 1), sell(name + "s", plan_two(one, two), 1)])
            check("(the case can tell: both sale steps ran)", [o.kind for o in sc.w.line_ops].count("action:sell") == 2,
                  [o.kind for o in sc.w.line_ops])
            said = [t for _, t in r.lines]
            iron_held = any(uid == "daggerI001" for lots in held_by(sc).values() for uid, _ in lots)
            if "other" in how:
                check("[red] the only piece the words best name on another buyer's card: refused with f822's short or unlike line, as "
                      "before; the iron dagger, answering the words less well, not taken in its place", one is not None and not iron_held
                      and held_by(sc) == {one.id: [("daggerA001", 1)]}
                      and len([t for t in said if t in shorts(1, 2) + inv_told("sale_unlike")]) == 1, (held_by(sc), said))
            else:
                check("[red] ...on its own buyer's card: said nothing again, as before; the iron dagger not taken in its place",
                      one is not None and not iron_held and held_by(sc) == {one.id: [("daggerA001", 1)]} and not refusals(sc)
                      and len(cards_said(r)) == 1, (held_by(sc), refusals(sc), said))
        finally:
            sc.g.close()


case("pieces of one name, not alike (ruling 6)", unlike_pieces)


# ---- 41. [red] a step the look ahead took in waits on its card at its turn, asked before its piece is looked for (taken_in): the
# line's claims, its own card's pieces among them, would steer its words to another piece, which a loud bind refuses (four copper
# daggers of item levels 2, 3, 3 and 4, the two of level 3 alike: "a copper dagger to the smith, two more to her, and the last to the
# other smith"; and the same with no fourth dagger)
def taken_waits():
    def daggers(*extra):
        b = items.make("dagger", "common", 3)
        return (items.make("dagger", "common", 2).model_copy(update={"uid": "daggerA001"}), b.model_copy(update={"uid": "daggerB001"}),
                b.model_copy(update={"uid": "daggerB002"}), *extra)
    three = [("daggerA001", 1), ("daggerB001", 1), ("daggerB002", 1)]
    sc = scene("taken_waits", "cinderhold_forge", daggers(items.make("dagger", "common", 4).model_copy(update={"uid": "daggerC001"})))
    try:
        smiths = [n for n in sc.w.present if n.role == "smith"]
        one, two = (smiths + [None, None])[:2]
        p, name = sc.w.pack, items.display_name(sc.w.pack[0])
        check("(the case can tell: four daggers of one name, the two of level 3 alike and no other two; two smiths)", len(smiths) == 2
              and len({items.display_name(i) for i in p}) == 1 and inv.alike(p[1], p[2]) and not inv.alike(p[0], p[1])
              and not inv.alike(p[2], p[3]), [items.display_name(i) for i in p])
        r = line(sc, f"I sell a {name} to the smith, two more {name}s to her, and the last {name} to the other smith.",
                 [sell(name, one, 1), sell(name, one, 2), sell("last " + name, two, 1)])
        check("[red] a step the look ahead took in, at its turn: the smith's card holds the first three daggers, the other smith's the "
              "fourth, each card said once", one is not None and held_by(sc) == {one.id: three, two.id: [("daggerC001", 1)]}
              and len(cards_said(r)) == 2, (held_by(sc), [t for _, t in r.lines]))
        check("[red, M23] ...it waits on its card: nothing refused, and the line not halted, the three sale steps ran",
              not refusals(sc) and [o.kind for o in sc.w.line_ops].count("action:sell") == 3, (refusals(sc), [o.kind for o in sc.w.line_ops]))
    finally:
        sc.g.close()
    sc = scene("taken_waits_three", "cinderhold_forge", daggers())
    try:
        smith = who(sc, "smith")
        name = items.display_name(sc.w.pack[0])
        r = line(sc, f"I sell a {name} to the smith, and two more {name}s to her too.", [sell(name, smith, 1), sell(name, smith, 2)])
        d = deal_of(sc, smith)
        check("[red] ...with no fourth dagger: one card holding the three, said once", len(deals(sc)) == 1 and d is not None
              and lots_of(d) == three and [t for _, t in cards_said(r)] == [card_line(sc, d, smith)], (held_by(sc), [t for _, t in r.lines]))
        check("[red, M23] ...and nothing refused", not refusals(sc), (refusals(sc), [t for _, t in r.lines]))
    finally:
        sc.g.close()


case("a step taken in waits on its card", taken_waits)


# ---- 42. [red] (ruling (6)) a step passes over a piece the line's cards hold only to a single piece no card holds or a stack with some
# left: raw copper the first smith's card holds in full, which answers "the copper" as well as the copper dagger it also holds, is
# never switched to (the step is refused for the dagger its words best name); with some of it left, it is, and the step takes the rest
def claimed_stack():
    for left in (0, 1):
        sc = scene(f"claimed_stack_{left}", "cinderhold_forge", (items.make("dagger", "common", 2).model_copy(update={"uid": "daggerA001"}),
                                                                 raw("copper", "copper0001").model_copy(update={"quantity": 3})))
        try:
            smiths = [n for n in sc.w.present if n.role == "smith"]
            one, two = (smiths + [None, None])[:2]
            p = sc.w.pack
            dagger, ore = (items.display_name(i) for i in p)
            check("(the case can tell: 'the copper' answers the copper dagger and the raw copper alike, find keeping the first; the two "
                  "smiths buy both)", len(smiths) == 2 and inv.find(p, "the copper") is p[0] and inv.find(p[::-1], "the copper") is p[1]
                  and all(sc.w.buys(n, inv.category(i)) for n in smiths for i in p), (dagger, ore))
            r = line(sc, f"I sell the {dagger} and {3 - left} {ore} to one smith, and the copper to the other smith.",
                     [sell(dagger, one, 1), sell(ore, one, 3 - left), sell("copper", two, 1)])
            said = [t for _, t in r.lines]
            first = [("daggerA001", 1), ("copper0001", 3 - left)]
            if not left:
                check("[red] a stack the first smith's card holds in full, answering the words as well as a piece it holds: never switched "
                      "to; refused with the dagger's short line (held 1, offered 2), once, never the raw copper's (held 3, offered 4)",
                      one is not None and held_by(sc) == {one.id: first} and len([t for t in said if t in shorts(1, 2)]) == 1
                      and not [t for t in said if t in shorts(3, 4)], (held_by(sc), said))
            else:
                check("[red] ...one with some left is: the other smith's card takes the last raw copper, nothing refused",
                      one is not None and held_by(sc) == {one.id: first, two.id: [("copper0001", 1)]} and not refusals(sc),
                      (held_by(sc), refusals(sc), said))
        finally:
            sc.g.close()


case("a stack the line's cards hold in full", claimed_stack)

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
