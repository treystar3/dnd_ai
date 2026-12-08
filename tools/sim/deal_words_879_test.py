"""(f879) Typed card words settle or close the card in a narrated turn (docs/design/76a section 5, approved by the owner on
2026-12-06; section 8's words; section 11 items D and H; and the closing paragraph). While the acting character has a deal that
stands (f878's deal_stands), a line that is wholly one of the settle words of data/rules/questions.yaml deal ("deal", "it's a
deal", "settle it", "yes settle it") settles it, with punctuation ignored and only a standing deal's buyer named and the courtesy
words of sale_tail after the word: its exact lots at its recorded total, as one sale (settle_sale's lots, f877), not quiet, so the
passage tells it and the buyer answers in it, and the sale's coin is told there, never carried (f875). A close word ("no deal",
"never mind", "forget it") closes the newest at no cost, the engine's sale_declined line said and the declining event of
data/rules/deal.yaml narrated so the buyer answers. "deal" with two cards standing asks which (told.yaml deal_which), answered as
"who buys?" is (on_answer_deal_which, its claim claims_deal_which, its rows in questions.yaml deed and open_questions): a buyer
named settles that one; a no settles nothing; "deal" again asks again; a bare command lets it go. A deal whose lot or price moved is
refused once, refreshed, and stated again. Bare "no", "yes" and "settle" are no card words; a line that only opens with one, a line with no deal standing,
and a line the world's open question takes, read as before. An intercept of the table (order 20, after the world's question): a
stop-gap word test ahead of the reader until the label spec's accept and cancel labels.

The doc's names are stand-ins, as in deal_card_878_test: Chase is Parth's herbalist (her first name known for the case that names
her); rope and lamp oil are bandages and torches; the second buyer is the hunter, with a hide. Marks: [red] fails on the f878 tree,
for the fault named; [pinned] passes there and here; [guard] holds before and after, guarding a fault the feature could bring;
[pinned, R1] passes on the f878 tree and failed on f879's first build, which the goals review sent back: the owner's ruling (7)
(docs/design/76a section 12), that "never mind" and "forget it" close a card only when they name its buyer or when nobody but a
card's buyer spoke to the player last ("no deal" always closes), and the deal guard on settle_deal; [red, R2] fails on the f878
tree (it has no card words) and on f879's second build, which a review sent back: a buyer who answered in the passage (a card's
offer, opened, grown or stated again by the "who buys?" answer; its typed settling; its typed closing) did not count as having
spoken to the player last, so "never mind" went to whoever spoke before them. Each of those narrated deal events now records its
buyer as last spoken with (last_spoken), as a talk does; the pane's quiet clicks, with no passage, record no one.
Run: python tools/sim/deal_words_879_test.py"""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from engine import inventory as inv, items, ledger, money, obligations, regard
from engine.names import cap_first
from ui import console

NAME = "deal_words_879"
STALE = "That is no longer on offer."
NARRATOR = ("Narration", "TradePassage")
# (f879) The owner's words, docs/design/76a sections 5 and 8: pinned here as approved
SETTLE = ["deal", "it's a deal", "settle it", "yes settle it"]
CLOSE = ["no deal", "never mind", "forget it"]
YIELDS = ["never mind", "forget it"]
WHICH = ["Which deal: {names}?", "Settle with whom, {names}?", "{all} are waiting. Which one?"]
DECLINE = "The player decides not to sell {goods} to {buyer}. Nothing changes hands."
TITLE = ["{Buyer} will buy:", "{Buyer} would take:", "{Buyer} offers to buy:"]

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
LOTS = [("bandage0002", 2), ("torch00003", 3)]


def scene(name, goods=(), where="parth"):
    """A fresh campaign at `where` (Parth) on the second morning, everyone there met, the first-time notes seen, the pack holding
    exactly `goods` and five gold; the lines shown, the statuses drawn and who took each line kept."""
    stub = Capture("warrior", 7)
    simlib.install(stub)
    shown = simlib.quiet_console()
    statuses = []
    console.put("status_block", lambda *a, **k: statuses.append(dict(k)))
    console.put("panel", lambda name, data, *a, **k: True)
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
    took = []
    real = w.handled
    w.handled = lambda text, by, **f: (took.append((text, by)), real(text, by, **f))[1]
    return SimpleNamespace(g=g, w=w, stub=stub, shown=shown, statuses=statuses, took=took)


def who(sc, role):
    return next((n for n in sc.w.present if n.role == role), None)


def line(sc, text, plan=None):
    """A typed line played through the game's loop: its requests, the lines it showed, the statuses drawn, and who took it."""
    sc.stub.plan = plan or [{"kind": "look", "summary": "look around"}]
    sc.stub.seen.clear()
    k, s, t = len(sc.shown), len(sc.statuses), len(sc.took)
    sc.w.play(text)
    return SimpleNamespace(reqs=list(sc.stub.seen), lines=sc.shown[k:], statuses=sc.statuses[s:],
                           by=[b for x, b in sc.took[t:] if x == text])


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


def state(sc, deal) -> tuple:
    e = sc.g.store.load_entity(deal.ref) if deal is not None else None
    return (e.state, e.data.get("cause")) if e is not None else (None, None)


def lots_of(deal) -> list:
    return [(x["uid"], x["qty"]) for x in (deal.data.get("terms") or {}).get("lots", [])]


def price(sc, lots, buyer) -> int:
    return sum(t for _, t in sc.w.price_lots(sc.w.acting, lots, buyer))


def proposed(name, goods=None):
    """A scene with a deal standing: bandages and torches offered to the herbalist in one line (f878's case 2): (scene, herbalist, deal)."""
    sc = scene(name, goods or (BANDAGES(), TORCHES()))
    herb = who(sc, "herbalist")
    line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
    d = deals(sc)
    return sc, herb, (d[0] if d else None)


def two_cards(name):
    """A scene with two deals standing from one line: the bandages to the herbalist, a hide to the hunter (f878's case 17)."""
    sc = scene(name, (BANDAGES(), hide(1, "hide000001")))
    herb, hunter = who(sc, "herbalist"), who(sc, "hunter")
    hide_name = items.display_name(sc.w.pack[1])
    line(sc, f"I sell the bandage to the herbalist and the {hide_name} to the hunter.", [sell("bandage", herb, 2), sell(hide_name, hunter)])
    by = {e.links.get("npc"): e for e in deals(sc)}
    return sc, herb, hunter, by.get(herb.id), by.get(hunter.id)


def told_in(r, words) -> bool:
    """A narrator's request of the line holds these words."""
    return any(words in text for t, text in r.reqs if t in NARRATOR)


def sale_rows(sc) -> list:
    ids = {o.id for o in sc.w.line_ops}
    return [r for r in ledger.this_turn() + ledger.last() if r.get("op") in ids and r.get("why") == "sale"]


def sold_event(goods, label) -> str:
    return f"The player sells {goods} to {label}, who pays for"


def regard_of(sc, npc) -> tuple:
    return regard.of(sc.g.store.load_npc(npc.id), sc.w.acting).model_dump(), len(simlib.remembered(sc.g.store, npc.id))


def settles(sc, herb, deal, text, label=None):
    """The checks of a card settled by typed words: one sale of exactly its lots at its total, the deal closed, a passage asked that
    holds the sale, the receipt before it, the coin told there and never carried."""
    total = price(sc, LOTS, herb)
    label = label or herb.label(sc.w.acting)
    before = snap(sc)
    r = line(sc, text, [{"kind": "talk", "target": herb.id, "speech": text}])
    after = snap(sc)
    check(f"[red] {text!r} with one card standing: one sale of exactly its lots at {total}, one purse row", after["coins"] - before["coins"] == total
          and not after["items"] and [x.get("amount") for x in sale_rows(sc)] == [total],
          (after["coins"] - before["coins"], len(after["items"]), [x.get("amount") for x in sale_rows(sc)]))
    check(f"[red] ...taken by the card words' intercept, the deal closed, settled", r.by == ["deal"] and state(sc, deal) == ("taken", "settled"),
          (r.by, state(sc, deal)))
    check("[red] ...a passage asked, holding the sale (not quiet: the buyer answers in it)",
          told_in(r, sold_event("bandage x2 and torch x3", label)), [t for t, _ in r.reqs])
    receipt = [i for i, (k, t) in enumerate(r.lines) if t.startswith(f"Sold bandage x2 and torch x3 to {label} for {money.fmt(total)}.")]
    told = [i for i, (k, t) in enumerate(r.lines) if k == "narrate"]
    check("[red] ...the receipt said once, before the passage", len(receipt) == 1 and told and receipt[0] < told[0], r.lines)
    carried = [e for e in sc.w.player_of(sc.w.acting).carried if "has bought" in e.get("say", "")]
    check("[red] (f875) ...its coin told in this turn's own passage: marked told, never carried", sale_rows(sc)
          and all(x.get("told") for x in sale_rows(sc)) and not carried, ([x.get("told") for x in sale_rows(sc)], carried))
    check("[guard] ...the save holds it", saved(sc) == after)
    return r


# ---- 1. [red] "deal" with one standing card
def one_card():
    sc, herb, deal = proposed("one_card")
    try:
        check("(the case can tell: one deal standing, the bandages and torches)", deal is not None and lots_of(deal) == LOTS, deal)
        r = settles(sc, herb, deal, "deal")
        check("[red] ...the Shop mark gone", r.statuses and r.statuses[-1].get("deals") == 0, r.statuses[-1:])
    finally:
        sc.g.close()


case("deal with one card", one_card)


# ---- 2. [red] "Deal, Chase." (her first name known), and "it's a deal, thanks" with a curled apostrophe: the same
def named():
    sc = scene("named", (BANDAGES(), TORCHES()))
    try:
        herb = who(sc, "herbalist")
        simlib.view(herb, sc.w.acting).name_known = True
        sc.g.store.save_npc(herb)
        line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
        d = deals(sc)
        first = herb.name.split()[0]
        check("(the case can tell: her name known, the card hers)", regard.of(herb, sc.w.acting).name_known and len(d) == 1, d)
        settles(sc, herb, d[0] if d else None, f"Deal, {first}.", label=herb.label(sc.w.acting))
    finally:
        sc.g.close()
    for text in ("It\u2019s a deal, thanks.", "settle it with the herbalist", "Yes, settle it, please!", "its a deal"):
        sc, herb, deal = proposed(f"words_{len(text)}")
        try:
            if text == "settle it with the herbalist":
                before = snap(sc)
                r = line(sc, text, [{"kind": "talk", "target": herb.id, "speech": text}])
                check(f"[pinned] {text!r}: 'with' is no buyer's name, so the line is no card word; the card stands, nothing moves",
                      r.by == ["interpret"] and snap(sc) == before and state(sc, deal) == ("offered", None), (r.by, state(sc, deal)))
            else:
                settles(sc, herb, deal, text)
        finally:
            sc.g.close()


case("Deal, Chase", named)


# ---- 3. [red] "no deal", "never mind", "forget it": closed at no cost, nothing moves, the declining event narrated
def close_words():
    for text in ("no deal", "Never mind.", "forget it", "No deal, herbalist."):
        sc, herb, deal = proposed(f"close_{len(text)}")
        try:
            was, before = regard_of(sc, herb), snap(sc)
            r = line(sc, text)                              # (f879) a look on the f878 tree, so no talk moves her regard there
            check(f"[red] {text!r}: taken by the card words, the deal closed, released for no_deal", r.by == ["deal"]
                  and state(sc, deal) == ("released", "no_deal"), (r.by, state(sc, deal)))
            check("[red] ...a passage asked, holding the declining event, so the buyer answers in it",
                  told_in(r, DECLINE.format(goods="bandage x2 and torch x3", buyer=herb.label(sc.w.acting))), [t for t, _ in r.reqs])
            declined = [i for i, (k, t) in enumerate(r.lines) if t in inv_told("sale_declined")]
            told = [i for i, (k, t) in enumerate(r.lines) if k == "narrate"]
            check("[red] ...the engine's line (sale_declined) said once, before the passage", len(declined) == 1 and told
                  and declined[0] < told[0], r.lines)
            check("[guard] ...nothing moves; regard, trust and memory unchanged", snap(sc) == before and saved(sc) == before
                  and regard_of(sc, herb) == was, (snap(sc) == before, regard_of(sc, herb) == was))
        finally:
            sc.g.close()


def inv_told(kind) -> list:
    from engine import told
    return list(told.T.get(kind) or [])


case("the close words", close_words)


# ---- 3b. the owner's ruling (7): "never mind" and "forget it" are a card's only when they name its buyer, or when nobody but a card's
# buyer spoke to the player last; "no deal" always closes
def ruling_7():
    talk = lambda sc, npc, text: line(sc, text, [{"kind": "talk", "target": npc.id, "speech": text}])
    sc, herb, deal = proposed("r7_person")
    try:
        smith = who(sc, "smith")
        talk(sc, smith, "Any work going, smith?")
        check("(the case can tell: the smith spoke to the player last)", sc.w.last_spoken == smith.id, sc.w.last_spoken)
        for text in ("Never mind.", "forget it"):
            before = snap(sc)
            r = talk(sc, smith, text)
            check(f"[pinned, R1] {text!r} right after the smith spoke: his to answer, read as before; the card stands, nothing moves",
                  r.by == ["interpret"] and state(sc, deal) == ("offered", None) and snap(sc) == before, (r.by, state(sc, deal)))
        r = line(sc, "never mind, herbalist")
        check("[red] ...'never mind, herbalist' names the card's buyer: her card closes", r.by == ["deal"]
              and state(sc, deal) == ("released", "no_deal"), (r.by, state(sc, deal)))
    finally:
        sc.g.close()
    sc, herb, deal = proposed("r7_no_deal")
    try:
        talk(sc, who(sc, "smith"), "Any work going, smith?")
        r = line(sc, "no deal")
        check("[red] 'no deal' right after the smith spoke: it always closes", r.by == ["deal"] and state(sc, deal) == ("released", "no_deal"),
              (r.by, state(sc, deal)))
    finally:
        sc.g.close()
    sc, herb, deal = proposed("r7_hire")
    try:
        sc.w.player.party = [{"id": "h1", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "people": "human", "said": []}]
        sc.w._hire_last = ("Bram Voss", sc.g.store.meta.turn - 1)
        before = snap(sc)
        r = line(sc, "never mind")
        check("[pinned, R1] 'never mind' right after a hire spoke: the hire's to answer (their reply path); the card stands, nothing moves",
              r.by == ["hire"] and state(sc, deal) == ("offered", None) and snap(sc) == before, (r.by, state(sc, deal)))
        r = line(sc, "No deal.")
        check("[red] ...'No deal.' then: it always closes", r.by == ["deal"] and state(sc, deal) == ("released", "no_deal"), (r.by, state(sc, deal)))
    finally:
        sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("r7_buyer")
    try:
        talk(sc, herb, "Is that your best price?")
        check("(the case can tell: the herbalist spoke last, and the hunter's card is the newer)", sc.w.last_spoken == herb.id
              and (not hasattr(sc.w, "newest_deal") or sc.w.newest_deal([hd, nd]).ref == nd.ref), sc.w.last_spoken)
        r = line(sc, "forget it")
        check("[red] 'forget it' right after a card's buyer spoke: that buyer's card closes, not the newest", r.by == ["deal"]
              and state(sc, hd) == ("released", "no_deal") and state(sc, nd) == ("offered", None), (r.by, state(sc, hd), state(sc, nd)))
    finally:
        sc.g.close()


case("ruling (7)", ruling_7)


# ---- 3c. [red, R2] ruling (7) when a card's buyer spoke last by answering in the passage: the offer (opened, or by the "who buys?"
# answer), the typed settling and the typed closing each make its buyer the one last spoken with; the quiet clicks [guard] make no one
def talk_to(sc, npc, text):
    return line(sc, text, [{"kind": "talk", "target": npc.id, "speech": text}])


def buyer_answered():
    sc = scene("r2_offer", (BANDAGES(), TORCHES()))
    try:
        herb, smith = who(sc, "herbalist"), who(sc, "smith")
        talk_to(sc, smith, "Any work going, smith?")
        check("(the case can tell: the smith spoke to the player last, before the offer)", sc.w.last_spoken == smith.id, sc.w.last_spoken)
        line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
        d = deals(sc)
        deal = d[0] if d else None
        check("(the case can tell: her card stands)", len(d) == 1 and deal.links.get("npc") == herb.id, d)
        check("[red, R2] the herbalist answered the offer in its passage: she spoke last, in the scene and in the saved talk",
              sc.w.last_spoken == herb.id and (sc.g.store.load_talk() or {}).get("last_spoken") == herb.id,
              (sc.w.last_spoken, sc.g.store.load_talk()))
        r = line(sc, "I look around.")
        check("[red, R2] ...so the reader's next request says LAST SPOKE TO: the herbalist",
              any(f"LAST SPOKE TO: {herb.id}\n" in text for t, text in r.reqs if t == "ActionPlan"),
              [ln for t, text in r.reqs if t == "ActionPlan" for ln in text.splitlines() if ln.startswith("LAST SPOKE TO")])
        before = snap(sc)
        r = line(sc, "Never mind.")
        check("[red, R2] ...'Never mind.' then: hers to answer, so her card closes (released, no_deal); nothing moves", r.by == ["deal"]
              and state(sc, deal) == ("released", "no_deal") and snap(sc) == before, (r.by, state(sc, deal)))
    finally:
        sc.g.close()
    sc = scene("r2_newer", (BANDAGES(), TORCHES(), hide(1, "hide000001")))
    try:
        herb, hunter = who(sc, "herbalist"), who(sc, "hunter")
        hide_name = items.display_name(sc.w.pack[2])
        talk_to(sc, herb, "What do you pay for bandages?")
        line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
        line(sc, f"I sell the {hide_name} to the hunter for 2 silver.", [sell(hide_name, hunter)])
        by = {e.links.get("npc"): e for e in deals(sc)}
        hd, nd = by.get(herb.id), by.get(hunter.id)
        check("(the case can tell: two cards, the hunter's offered last, by a line of its own)", hd is not None and nd is not None
              and (not hasattr(sc.w, "newest_deal") or sc.w.newest_deal([hd, nd]).ref == nd.ref), list(by))
        before = snap(sc)
        r = line(sc, "never mind")
        check("[red, R2] 'never mind' after the hunter answered his offer: his card closes, the herbalist's older one stands",
              r.by == ["deal"] and state(sc, nd) == ("released", "no_deal") and state(sc, hd) == ("offered", None) and snap(sc) == before,
              (r.by, state(sc, nd), state(sc, hd)))
    finally:
        sc.g.close()
    sc = scene("r2_answer", (hide(1, "hide000001"),), where="guild_house")
    try:
        butcher, qm = who(sc, "butcher"), who(sc, "quartermaster")
        name = items.display_name(sc.w.pack[0])
        talk_to(sc, qm, "Anything you need brought in?")
        spoke = sc.w.last_spoken
        line(sc, f"I sell the {name} for 10 silver.", [sell(name)])
        asked = (sc.g.store.load_question(sc.w.acting) or {}).get("kind")
        line(sc, "the butcher", [{"kind": "look"}])
        d = deals(sc)
        deal = d[0] if d else None
        check("(the case can tell: the quartermaster spoke, 'who buys?' was asked, and the answer opened the butcher's card)",
              spoke == qm.id and asked == "sale_buyer" and len(d) == 1 and deal.links.get("npc") == butcher.id, (spoke, asked, d))
        check("[red, R2] the butcher answered the offer the answer opened: he spoke last", sc.w.last_spoken == butcher.id, sc.w.last_spoken)
        before = snap(sc)
        r = line(sc, "forget it")
        check("[red, R2] ...'forget it' then: his card closes", r.by == ["deal"] and state(sc, deal) == ("released", "no_deal")
              and snap(sc) == before, (r.by, state(sc, deal)))
    finally:
        sc.g.close()
    for how in ("Deal, the hunter.", "deal"):
        sc, herb, hunter, hd, nd = two_cards(f"r2_settled_{len(how)}")
        try:
            talk_to(sc, herb, "Is that your best price?")
            check("(the case can tell: the herbalist spoke last, two cards standing)", sc.w.last_spoken == herb.id and hd is not None
                  and nd is not None, sc.w.last_spoken)
            line(sc, how)
            if how == "deal":
                line(sc, "the hunter")                                 # (f879) the which question's answer settles his
            before = snap(sc)
            r = line(sc, "never mind")
            check(f"[red, R2] the hunter's card settled by {how!r}{' and the which answer' if how == 'deal' else ''}, answered in its "
                  "passage: he spoke last and holds no card, so 'never mind' reads as before; the herbalist's card stands, nothing moves",
                  state(sc, nd) == ("taken", "settled") and r.by == ["interpret"] and state(sc, hd) == ("offered", None)
                  and snap(sc) == before, (state(sc, nd), r.by, state(sc, hd)))
        finally:
            sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("r2_declined")
    try:
        talk_to(sc, herb, "Is that your best price?")
        check("(the case can tell: the herbalist spoke last before 'no deal')", sc.w.last_spoken == herb.id, sc.w.last_spoken)
        line(sc, "no deal")
        before = snap(sc)
        r = line(sc, "forget it")
        check("[red, R2] the hunter's card closed by 'no deal', answered in its passage: he spoke last and holds no card, so 'forget it' "
              "reads as before; the herbalist's card stands", state(sc, nd) == ("released", "no_deal") and r.by == ["interpret"]
              and state(sc, hd) == ("offered", None) and snap(sc) == before, (state(sc, nd), r.by, state(sc, hd)))
    finally:
        sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("r2_clicks")
    try:
        smith = who(sc, "smith")
        talk_to(sc, smith, "Any work going, smith?")
        said = []
        for words in (f"#deal no {nd.ref if nd else 'obl:none'}", settle_click(hd)):
            r = line(sc, words, [{"kind": "look"}])
            said.append((sc.w.last_spoken, (sc.g.store.load_talk() or {}).get("last_spoken"), [t for t, _ in r.reqs if t in NARRATOR]))
        check("[guard] the quiet No deal and Settle clicks (no passage): no one answered, so the smith is still the one last spoken with",
              state(sc, nd) == ("released", "no_deal") and state(sc, hd) == ("taken", "settled")
              and said == [(smith.id, smith.id, [])] * 2, (state(sc, nd), state(sc, hd), said))
    finally:
        sc.g.close()


def settle_click(deal) -> str:
    """The pane's Settle command for a deal, as the card sends it (f878's settle_words)."""
    t = deal.data["terms"] if deal is not None else {"lots": [{"uid": "none", "qty": 1}], "total": 1}
    return f"#deal settle {deal.ref if deal is not None else 'obl:none'} " + " ".join(f"{x['uid']}:{x['qty']}" for x in t["lots"]) + f" {t['total']}"


case("ruling (7): a card's buyer answering in the passage", buyer_answered)


# ---- 4. [pinned] "no" alone, "yes" alone, and lines that only open with or hold the words: ordinary lines, the card stands
def ordinary():
    texts = ("no", "Yes.", "settle", "I never mind the rain", "deal with the bandits", "settle the bill", "settle in for the night",
             "Never mind the rain, how much is the room?", "Deal, the smith.")
    sc, herb, deal = proposed("ordinary")
    try:
        for text in texts:
            before = snap(sc)
            r = line(sc, text, [{"kind": "talk", "target": herb.id, "speech": text}])
            check(f"[pinned] {text!r}: an ordinary line, read by the interpreter; the card stands, nothing moves", r.by == ["interpret"]
                  and snap(sc) == before and state(sc, deal) == ("offered", None) and len(deals(sc)) == 1, (r.by, state(sc, deal)))
    finally:
        sc.g.close()


case("ordinary lines", ordinary)


# ---- 5. [pinned] "deal" with no standing card: the interpreter reads it as before; and with the only deal lapsed (the buyer gone)
def no_card():
    sc = scene("no_card", (BANDAGES(),))
    try:
        herb = who(sc, "herbalist")
        before = snap(sc)
        r = line(sc, "deal", [{"kind": "talk", "target": herb.id, "speech": "deal"}])
        check("[pinned] 'deal' with no card: read by the interpreter as before, nothing moves", r.by == ["interpret"] and snap(sc) == before,
              (r.by, snap(sc) == before))
    finally:
        sc.g.close()
    sc, herb, deal = proposed("lapsed")
    try:
        row = sc.g.store.load_npc(herb.id)
        row.away_until = sc.w.minutes + 600
        sc.g.store.save_npc(row)
        for n in sc.w.residents:
            if n.id == herb.id:
                n.away_until = row.away_until
        sc.w.refresh_present()
        before = snap(sc)
        r = line(sc, "deal")
        check("[pinned] 'deal' when the only deal no longer stands (its buyer gone): read as before, nothing sold",
              r.by == ["interpret"] and snap(sc) == before and state(sc, deal)[0] != "taken", (r.by, state(sc, deal)))
    finally:
        sc.g.close()


case("no card", no_card)


# ---- 6. [pinned] "deal" with a world question open: the question takes it (the watch waits for a straight answer); the card stands
def question_open():
    sc, herb, deal = proposed("question")
    try:
        smith = who(sc, "smith")
        with sc.w.operation("test", "the watch asks"):
            sc.g.store.save_question({"kind": "law", "question": "Pay the fine, talk, or run?", "speaker": "", "turn": sc.g.store.meta.turn,
                                      "data": {"guard": smith.id, "town": "parth", "fine": 5, "keys": ["pay", "talk", "run"], "tries": 0}},
                                     sc.w.acting)
        before = snap(sc)
        r = line(sc, "deal")
        asked = sc.g.store.load_question(sc.w.acting) or {}
        check("[pinned] 'deal' with the watch's question open: the question takes it, asked again", r.by == ["answer:law"]
              and asked.get("kind") == "law" and asked["data"].get("tries") == 1, (r.by, asked))
        check("[pinned] ...the card stands, nothing moves", state(sc, deal) == ("offered", None) and snap(sc) == before, state(sc, deal))
    finally:
        sc.g.close()


case("a world question open", question_open)


# ---- 7. [red] "deal" with two cards standing: asked which; the answer settles that one only
def two():
    sc, herb, hunter, hd, nd = two_cards("two")
    try:
        check("(the case can tell: two deals standing, one a buyer)", hd is not None and nd is not None)
        before = snap(sc)
        r = line(sc, "deal")
        asked = sc.g.store.load_question(sc.w.acting) or {}
        labels = [herb.label(sc.w.acting), hunter.label(sc.w.acting)]
        lines_ = {cap_first(w.format(names=f"{a} or {b}", all=f"{a} and {b}")) for w in WHICH for a, b in (labels, labels[::-1])}
        check("[red] 'deal' with two cards: asked which, in a deal_which line, the question the acting character's", r.by == ["deal"]
              and asked.get("kind") == "deal_which" and asked["data"].get("actor") == sc.w.acting
              and sorted(asked["data"].get("deals") or []) == sorted([hd.ref, nd.ref]) and [t for _, t in r.lines if t in lines_],
              (r.by, asked, r.lines))
        check("[guard] ...nothing moves, both stand", snap(sc) == before and state(sc, hd) == state(sc, nd) == ("offered", None))
        shown = [t for _, t in r.lines if t in lines_]
        r = line(sc, "Deal!")
        from engine import questions
        dropped = set(questions.Q["dropped"]) | set(questions.Q["dropped_open"])
        check("[red] ...'Deal!' again at it: asked again in the same words, no line letting it go, nothing moves", r.by == ["answer:deal_which"]
              and (sc.g.store.load_question(sc.w.acting) or {}).get("kind") == "deal_which" and [t for _, t in r.lines] == shown
              and not [t for _, t in r.lines if t in dropped] and snap(sc) == before, (r.by, r.lines))
        hide_total = price(sc, [("hide000001", 1)], hunter)
        r = line(sc, "the hunter")
        check(f"[red] ...the answer 'the hunter' settles the hunter's only: the hide sold for {hide_total}", r.by == ["answer:deal_which"]
              and state(sc, nd) == ("taken", "settled") and state(sc, hd) == ("offered", None)
              and snap(sc)["coins"] - before["coins"] == hide_total and [i.uid for i in sc.w.pack] == ["bandage0002"],
              (r.by, state(sc, nd), state(sc, hd), snap(sc)["coins"] - before["coins"]))
        check("[red] ...in a narrated turn: the passage holds that sale", told_in(r, sold_event(items.display_name(hide(1, "x")), hunter.label(sc.w.acting))),
              [t for t, _ in r.reqs])
    finally:
        sc.g.close()
    for answer in ("settle with the herbalist", "Sell to the herbalist, please.", "yes, the herbalist", "The herbalist's."):
        sc, herb, hunter, hd, nd = two_cards(f"two_{len(answer)}")
        try:
            line(sc, "deal")
            r = line(sc, answer, [{"kind": "sell", "item": "bandage", "count": 2, "target": herb.id}])
            check(f"[red] ...{answer!r} is its answer, not a command that lets it go: the herbalist's settles, the hunter's stands",
                  r.by == ["answer:deal_which"] and state(sc, hd) == ("taken", "settled") and state(sc, nd) == ("offered", None),
                  (r.by, state(sc, hd), state(sc, nd)))
        finally:
            sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("two_lines")
    try:
        w, said = sc.w, []
        console.put("note", lambda t, *a, **k: said.append(str(t)))
        was = sc.g.store.meta.turn
        with w.operation("test", "asked three times"):
            for k in range(3 if hasattr(w, "ask_which_deal") else 0):          # (f879) none to ask on the f878 tree
                sc.g.store.meta.turn = was + k
                w.ask_which_deal([hd, nd], "deal")
            sc.g.store.clear_question(w.acting)
        sc.g.store.meta.turn = was
        a, b = herb.label(w.acting), hunter.label(w.acting)
        waiting = [t for t in said if "are waiting" in t]
        check("[red] the which line that says who is waiting joins the buyers with and; the two that ask, with or", len(said) == 3
              and waiting and all(t in (f"{cap_first(a)} and {b} are waiting. Which one?", f"{cap_first(b)} and {a} are waiting. Which one?")
                                  for t in waiting) and all((f"{a} or {b}" in t or f"{b} or {a}" in t) for t in said if t not in waiting), said)
    finally:
        sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("two_never")
    try:
        from engine import questions
        line(sc, "deal")
        before = snap(sc)
        r = line(sc, "never mind")
        said = [t for _, t in r.lines]
        check("[red] ...'never mind' at the which question settles nothing and closes nothing: both stand", r.by == ["answer:deal_which"]
              and snap(sc) == before and state(sc, hd) == state(sc, nd) == ("offered", None) and not sc.g.store.load_question(sc.w.acting),
              (r.by, state(sc, hd), state(sc, nd)))
        check("[red] ...and says only that the question was dropped (a let-go line), never that nothing was sold",
              len(said) == 1 and said[0] in questions.Q["dropped_open"] and said[0] not in inv_told("sale_declined"), said)
    finally:
        sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("two_command")
    try:
        line(sc, "deal")
        asked = (sc.g.store.load_question(sc.w.acting) or {}).get("kind")
        before = snap(sc)
        r = line(sc, "look around")
        check("[red] ...a bare command at it lets it go: read as new, both stand", asked == "deal_which" and r.by == ["interpret"]
              and not sc.g.store.load_question(sc.w.acting) and snap(sc) == before
              and state(sc, hd) == state(sc, nd) == ("offered", None), (asked, r.by, state(sc, hd), state(sc, nd)))
    finally:
        sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("two_named")
    try:
        r = line(sc, "Deal, the hunter.")
        check("[red] 'Deal, the hunter.' with two cards: no question, the hunter's settles, the herbalist's stands", r.by == ["deal"]
              and not sc.g.store.load_question(sc.w.acting) and state(sc, nd) == ("taken", "settled") and state(sc, hd) == ("offered", None),
              (r.by, state(sc, nd), state(sc, hd)))
    finally:
        sc.g.close()
    sc, herb, hunter, hd, nd = two_cards("two_close")
    try:
        r = line(sc, "no deal")
        check("[red] 'no deal' with two cards: the newest (the line's later sale, to the hunter) closed, the other stands", r.by == ["deal"]
              and state(sc, nd) == ("released", "no_deal") and state(sc, hd) == ("offered", None), (r.by, state(sc, nd), state(sc, hd)))
    finally:
        sc.g.close()


case("two cards", two)


# ---- 8. [red] "deal" after the price moved: refused once, nothing moves, the deal refreshed and stated again; then it settles at it
def price_moved():
    sc, herb, deal = proposed("price_moved")
    try:
        sc.w.field_barter(SimpleNamespace(tier="moderate"), None, "")
        sc.g.store.save_player(sc.w.player_of(sc.w.acting))
        bonus = price(sc, LOTS, herb)
        check("(the case can tell: the barter moves the price)", deal is not None and bonus != deal.data["terms"]["total"],
              (bonus, deal.data["terms"].get("total") if deal else None))
        before = snap(sc)
        r = line(sc, "deal")
        e = sc.g.store.load_entity(deal.ref) if deal else None
        said = [t for _, t in r.lines]
        check("[red] 'deal' after the price moved: taken, refused once with the stale line, nothing moves", r.by == ["deal"]
              and said.count(STALE) == 1 and snap(sc) == before and saved(sc) == before, (r.by, said))
        check(f"[red] ...the deal refreshed: repriced to {bonus}, still open", e is not None and e.state == "offered"
              and e.data["terms"]["total"] == bonus, (e.state, e.data["terms"].get("total")) if e else None)
        title = TITLE[int(e.data["terms"]["opened"]) % 3].format(Buyer=cap_first(herb.label(sc.w.acting))) if e else "?"
        card = [t for t in said if t.startswith(title)]
        check("[red] ...the new card stated after the stale line, at the new total", len(card) == 1 and money.words(bonus) in card[0]
              and said.index(card[0]) > said.index(STALE), said)
        r = line(sc, "deal")
        check(f"[red] ...and 'deal' again sells at it ({bonus})", r.by == ["deal"] and snap(sc)["coins"] - before["coins"] == bonus
              and not snap(sc)["items"], (r.by, snap(sc)["coins"] - before["coins"]))
    finally:
        sc.g.close()


case("the price moved", price_moved)


# ---- 9. [red] doc 45 rule 8: a second character beside the acting one, with a deal standing of its own; the acting one's "deal"
# settles the acting one's, and the second's is untouched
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
        held = second.character.model_dump_json()
        check("(the case can tell: each character has one deal standing)", [e.ref for e in w.standing_deals(w.acting)] == [first.ref]
              and [e.ref for e in w.standing_deals("second")] == [theirs.ref])
        before = snap(sc)
        r = line(sc, "deal")
        check("[red] the acting character's 'deal': their own deal settles, no question asked", r.by == ["deal"]
              and state(sc, first) == ("taken", "settled") and snap(sc)["coins"] - before["coins"] == price_was(first)
              and not sc.g.store.load_question(w.acting), (r.by, state(sc, first)))
        check("[guard] ...the second's deal untouched, and its goods", state(sc, theirs) == ("offered", None)
              and second.character.model_dump_json() == held and lots_of(sc.g.store.load_entity(theirs.ref)) == [("second0004", 4)])
        from scenes.world import WorldScene
        writes, rows, was, err = sc.g.store._writes, len(ledger.this_turn()), (snap(sc), held), None
        try:
            w.settle_deal("second", sc.g.store.load_entity(theirs.ref))
        except Exception as e:
            err = e
        check("[pinned] settle_deal for 'second', not acting, is refused by the deal guard's ValueError (once it exists), and writes nothing",
              (not hasattr(WorldScene, "settle_deal") or isinstance(err, ValueError) and "acting character" in str(err))
              and sc.g.store._writes == writes and len(ledger.this_turn()) == rows and (snap(sc), second.character.model_dump_json()) == was
              and state(sc, theirs) == ("offered", None), repr(err))
    finally:
        del w.player_of
        sc.g.close()


def price_was(deal) -> int:
    return int(deal.data["terms"]["total"]) if deal is not None else -1


case("rule 8", rule_8)


# ---- 10. the words and the table: as the owner approved them [red]; the startup checks hold them [red]
def source():
    from engine import data_check, questions, told
    from scenes import intercepts
    from scenes.world import WorldScene
    D = questions.Q.get("deal") or {}
    check("[red] questions.yaml deal: the settle and close words, as approved", D.get("settle") == SETTLE and D.get("close") == CLOSE, D)
    check("[red] ...and those that yield to whoever spoke last (ruling 7): never mind and forget it, never no deal", D.get("yields") == YIELDS, D)
    check("[red] told.yaml deal_which: the three lines, as approved", told.T.get("deal_which") == WHICH, told.T.get("deal_which"))
    check("[red] deal.yaml declining_event, as approved", data_check._load("data/rules/deal.yaml").get("declining_event") == DECLINE)
    check("[red] the which question's rows: a deed row [command, deed], and an open question",
          (questions.Q.get("deed") or {}).get("deal_which") == ["command", "deed"] and "deal_which" in (questions.Q.get("open_questions") or []))
    table = intercepts.gather(WorldScene)
    names = [i.name for i in table]
    row = next((i for i in table if i.name == "deal"), None)
    check("[red] the card words' intercept: order 20, after the errand's answer and before the trial", row is not None and row.order == 20
          and row.method == "deal_intercept" and names.index("errand") < names.index("deal") < names.index("trial"), names)
    check("[red] ...answered by on_answer_deal_which, claimed by claims_deal_which", callable(getattr(WorldScene, "on_answer_deal_which", None))
          and callable(getattr(WorldScene, "claims_deal_which", None)))
    check("[pinned] the table and the questions' startup checks find nothing", intercepts.problems(WorldScene) == []
          and questions.problems() == [] and data_check.deal_problems() == [], (intercepts.problems(WorldScene), questions.problems(),
                                                                                  data_check.deal_problems()))
    q = dict(questions.Q)
    for broken, why in (({**D, "close": ["no", "no deal"]}, "a bare no"), ({**D, "settle": ["deal", "no deal"]}, "a word both ways"),
                        ({k: v for k, v in D.items() if k != "settle"}, "no settle words"),
                        ({**D, "yields": list(CLOSE)}, "every close word yielding (no deal must always close)")):
        check(f"[red] questions.problems refuses card words with {why}", any("deal" in p for p in questions.problems({**q, "deal": broken})))


case("the words and the table", source)

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
