"""(f900) A card lapses when its buyer, their shift or the player is gone (docs/design/76a section 6, approved by the owner on
2026-12-06; section 8's lapse fact; section 11 items E and F). A deal of the acting character's that no longer stands (f878's
deal_stands: its buyer not here, gone or away; their working day over; the character away from its place) is closed (withdrawn, for
buyer_left, day_over or left_place) wherever it is found inside an operation: each line by the world's own operation
(engine/obligations.py lapse), as the character leaves its place (scenes/world.py enter, whatever moved them: a typed walk, the pane's,
a walk there and back in one line; and a road stop's leave_road, before the stop's people are taken away with it), and at use (the
card's Settle, the which question's answer). A walk tells it in its own passage. Each close writes one row of the
character's, the buyer's to hear too (visible_to), with the lapse fact of data/rules/deal.yaml and carry=True, so a passage of that
input tells it or f875 carries it to the next passage, under the earlier header; a person answering hears it only if they are the
buyer (f875's person filter). c132's "interrupted" close is not copied: an unrelated line leaves the card standing (the owner, 9.4).

Marks, as deal_card_878_test's: [red] fails on the f879 tree, for the fault named; [pinned] passes there and here; [guard] holds
before and after, guarding a fault the feature could bring (nothing moved, regard, the save). The buyer is Parth's herbalist with
f878's two-lot deal (bandages and torches). Her shift: in this world everyone off work goes home at their hours' end, so a typed wait
past her hours closes the deal for buyer_left; the day_over cause is met with a buyer who lingers past her hours (the scene keeps her
among those present: a visitor's or a partner's way), the work offers' case (obligations_481 sets the present by hand). Added: a walk
there and back in one line and by the pane (a world_tick lapse alone would not see them, as the character stands at the deal's place
again when it runs); the which question answered after the named buyer's day ended; the world's operation failing (rolled back: the
deal stays open and nothing is carried, and the next line closes it); and the data's words. From the review of the first build: a
merchant met at a road stop (any role can be met there; a merchant buys anything) and a two-lot card, then a walk on, where the
stop's people were taken out of the story (pulse.remove_npc, released for gone, untold) before enter() looked for the card.
Run: python tools/sim/deal_lapse_900_test.py"""
import os
import sys
from pathlib import Path
from types import SimpleNamespace

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from engine import inventory as inv, items, money, obligations, regard
from llm.contracts import RoadEvent
from llm.gateway import LLMError
from ui import console
import scenes.road_actions as ra

NAME = "deal_lapse_900"
STALE = "That is no longer on offer."
# (f900) The owner's words, docs/design/76a section 8: pinned here as approved
LAPSE = "The offer of {goods} to {buyer} has lapsed. Nothing changed hands."
GOODS = "bandage x2 and torch x3"
HEADER = ("EARLIER, ALREADY SETTLED (true. It happened before this moment. Never tell it as happening now, and say nothing against "
          "it): ")
HEARD = "SETTLED EARLIER (true. Say nothing against it): "
DID = "WHAT THE GAME DID THIS TURN"
DECIDED = "WHAT THE GAME HAS DECIDED THIS TURN"
NARRATOR = ("Narration", "TradePassage")
PEOPLE = ("NPCReply", "NPCDecision", "NPCSpeech", "NPCRemark", "NPCReplyMany")
LOOK = [{"kind": "look"}]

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


def scene(name, goods=None):
    """A fresh campaign in Parth on the second morning (nine o'clock), everyone there met, the first-time notes seen, the pack holding
    exactly `goods` (bandages and torches by default, their uids kept) and five gold."""
    stub = Capture("warrior", 7)
    simlib.install(stub)
    shown = simlib.quiet_console()
    statuses = []
    console.put("status_block", lambda *a, **k: statuses.append(dict(k)))
    console.put("panel", lambda name, data, *a, **k: True)
    g = simlib.campaign(f"{NAME}_{name}", cls="warrior", seed=7, minutes=1500, location="parth")
    w = g.scene
    w.enter("parth")
    for npc in w.present:
        simlib.view(npc, w.acting).met = True
        g.store.save_npc(npc)
    simlib.notes_seen(w)
    w.pack.clear()
    for it in goods or (good("bandage", 2, "bandage0002"), good("torch", 3, "torch00003")):
        w.pack.append(it.model_copy(deep=True))
    w.player_of(w.acting).character.coins = money.to_smallest(gold=5)
    g.store.save_player(w.player_of(w.acting))
    return SimpleNamespace(g=g, w=w, stub=stub, shown=shown, statuses=statuses)


def who(sc, role):
    return next((n for n in sc.w.present if n.role == role), None)


def line(sc, text, plan=None):
    """A typed line (or a pane's command) played through the game's loop: its requests and the lines it showed."""
    sc.stub.plan = plan or LOOK
    sc.stub.seen.clear()
    k = len(sc.shown)
    sc.w.play(text)
    return SimpleNamespace(reqs=list(sc.stub.seen), lines=[t for _, t in sc.shown[k:]])


def sell(item, buyer, count=1):
    return {"kind": "sell", "item": item, "count": count, "target": buyer.id}


def proposed(name, goods=None):
    """A scene with f878's two-lot deal standing: bandages and torches offered to the herbalist in one line: (scene, herbalist, deal)."""
    sc = scene(name, goods)
    herb = who(sc, "herbalist")
    line(sc, "I sell the bandage and the torch to the herbalist.", [sell("bandage", herb, 2), sell("torch", herb, 3)])
    d = deals(sc)
    return sc, herb, (d[0] if d else None)


def deals(sc, who_=None) -> list:
    return obligations.open_ones(sc.g.store, "deal", who=who_ or sc.w.acting)


def state(sc, deal) -> tuple:
    e = sc.g.store.load_entity(deal.ref) if deal is not None else None
    return (e.state, e.data.get("cause")) if e is not None else (None, None)


def snap(sc) -> dict:
    c = sc.w.player_of(sc.w.acting).character
    return {"coins": c.coins, "items": [i.model_dump_json() for i in c.inventory]}


def saved(sc) -> dict:
    s = sc.g.store.load_player().character
    return {"coins": s.coins, "items": [i.model_dump_json() for i in s.inventory]}


def regard_of(sc, npc) -> tuple:
    return regard.of(sc.g.store.load_npc(npc.id), sc.w.acting).model_dump(), len(simlib.remembered(sc.g.store, npc.id))


def fact(sc, herb) -> str:
    return LAPSE.format(goods=GOODS, buyer=herb.label(sc.w.acting))


def where(reqs, say, titles=NARRATOR) -> list[str]:
    """Each time `say` stands in these requests, the block it stands in (carried_fact_875_test's reading)."""
    out = []
    for t, text in reqs:
        if t in titles:
            for l in text.splitlines():
                out += [("earlier" if l.startswith(HEADER) else "heard" if HEARD in l else "decided" if DECIDED in l
                         else "did" if l.startswith(DID) else "other")] * l.count(say)
    return out


def carried(sc) -> list[dict]:
    return list(getattr(sc.w.player_of(sc.w.acting), "carried", None) or [])


def leave(sc, npc) -> None:
    """The buyer steps away for the day (away_until, as deal_card_878_test's leave): their row and the scene's copy, then who is here
    read again."""
    row = sc.g.store.load_npc(npc.id)
    row.away_until = sc.w.minutes + 600
    sc.g.store.save_npc(row)
    for n in sc.w.residents:
        if n.id == npc.id:
            n.away_until = row.away_until
    sc.w.refresh_present()


def linger(sc, npc):
    """The buyer kept among those present whatever her routine says (a buyer lingering past her hours); returns the undoing."""
    real = sc.w.refresh_present

    def kept(*a, **k):
        real(*a, **k)
        if all(n.id != npc.id for n in sc.w.present):
            sc.w.present.append(sc.g.store.load_npc(npc.id))
    sc.w.refresh_present = kept
    kept()
    return lambda: (delattr(sc.w, "refresh_present"), sc.w.refresh_present())


def after_hours(sc, minutes=8 * 60 + 30) -> None:
    """The clock moved on from nine o'clock (to half past five by default, the herbalist's hours being 8 to 17)."""
    sc.g.store.meta.minutes = 1500 + minutes
    sc.g.store.save_meta()


def settle_words(deal) -> str:
    t = deal.data["terms"]
    return f"#deal settle {deal.ref} " + " ".join(f"{x['uid']}:{x['qty']}" for x in t["lots"]) + f" {t['total']}"


# ---- 1. [red] the buyer leaves, then a line: closed, nothing moves; the NEXT passage tells the lapse, once, under the earlier header
def buyer_left():
    sc, herb, deal = proposed("buyer_left")
    try:
        said = fact(sc, herb)
        was, before = regard_of(sc, herb), snap(sc)
        leave(sc, herb)
        first = line(sc, "I look around the square.")
        check("[red] the buyer leaves, then a line: the deal closed, withdrawn for buyer_left", state(sc, deal) == ("withdrawn", "buyer_left"),
              state(sc, deal))
        check("[guard] ...nothing moves, in memory or the save; her regard and memory unchanged", snap(sc) == before and saved(sc) == before
              and regard_of(sc, herb) == was, (snap(sc) == before, regard_of(sc, herb) == was))
        check("[guard] ...that line's own passage, asked before the world's operation, does not tell it", where(first.reqs, said) == [],
              where(first.reqs, said))
        entry = [e for e in carried(sc) if e.get("say") == said]
        check("[red] ...the lapse fact carried on the character's record, the buyer's to hear too (visible_to kept)", len(entry) == 1
              and entry[0].get("visible_to") == [f"character:{sc.w.acting}", f"npc:{herb.id}"], carried(sc))
        second = line(sc, "I look around again.")
        check("[red] ...the next line's request holds the lapse fact once, under the earlier header", where(second.reqs, said) == ["earlier"],
              (where(second.reqs, said), [t for t, _ in second.reqs]))
        third = line(sc, "I look at the sky.")
        check("[red] ...once: not in the line after, and carried no more", where(third.reqs, said) == [] and not
              [e for e in carried(sc) if e.get("say") == said] and where(first.reqs + second.reqs + third.reqs, said) == ["earlier"],
              (where(third.reqs, said), carried(sc)))
    finally:
        sc.g.close()


case("the buyer leaves", buyer_left)


# ---- 2. [red] the buyer's shift ends: a typed wait past her hours (she goes home), and a buyer lingering past them (day_over)
def shift_ends():
    sc, herb, deal = proposed("shift_wait")
    try:
        said, before = fact(sc, herb), snap(sc)
        after_hours(sc, 7 * 60 + 50)
        line(sc, "I wait half an hour.", [{"kind": "wait", "minutes": 30}])
        check("(the case can tell: the wait ended past the herbalist's hours, and she has gone home)", who(sc, "herbalist") is None
              and obligations.off_work(sc.w.world, herb, sc.w.minutes, deal.since if deal else 0), sc.w.minutes)
        check("[red] the buyer's shift ends during a typed wait: the deal closed, withdrawn (she went home with her shift: buyer_left)",
              state(sc, deal) == ("withdrawn", "buyer_left"), state(sc, deal))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        nxt = line(sc, "I look around the square.")
        check("[red] ...the next line's request holds the lapse fact once, under the earlier header", where(nxt.reqs, said) == ["earlier"],
              where(nxt.reqs, said))
    finally:
        sc.g.close()
    sc, herb, deal = proposed("shift_linger")
    undo = None
    try:
        said, before = fact(sc, herb), snap(sc)
        undo = linger(sc, herb)
        after_hours(sc)
        sc.w.refresh_present()
        check("(the case can tell: past her hours, she is still here)", who(sc, "herbalist") is not None
              and obligations.off_work(sc.w.world, herb, sc.w.minutes, deal.since if deal else 0), sc.w.minutes)
        first = line(sc, "I look around the square.")
        check("[red] a buyer lingering past her hours: the deal closed, withdrawn for day_over", state(sc, deal) == ("withdrawn", "day_over"),
              state(sc, deal))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        nxt = line(sc, "I look around again.")
        check("[red] ...the next line's request holds the lapse fact once, under the earlier header",
              where(first.reqs, said) == [] and where(nxt.reqs, said) == ["earlier"], (where(first.reqs, said), where(nxt.reqs, said)))
    finally:
        if undo:
            undo()
        sc.g.close()


case("the shift ends", shift_ends)


# ---- 3. [red] the player walks away: closed for left_place; the walk's passage (or the next) tells it, once
def walks_away():
    sc, herb, deal = proposed("walks_away")
    try:
        said, before = fact(sc, herb), snap(sc)
        walk = line(sc, "I walk to the trading square.", [{"kind": "move", "destination": "trading_square"}])
        check("(walked to the trading square)", sc.w.player_of(sc.w.acting).location == "trading_square")
        check("[red] the player walks away: the deal closed, withdrawn for left_place", state(sc, deal) == ("withdrawn", "left_place"),
              state(sc, deal))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        nxt = line(sc, "I look around.")
        check("[red] ...the walk's own passage tells the lapse fact, once, as this turn's; the next line does not",
              where(walk.reqs, said) == ["did"] and where(nxt.reqs, said) == [], (where(walk.reqs, said), where(nxt.reqs, said)))
        e = sc.g.store.load_entity(deal.ref) if deal else None
        check("[red] ...closed once: one end in its history", e is not None and [h[2] for h in e.history].count("withdrawn") == 1,
              e.history if e else None)
    finally:
        sc.g.close()


case("the player walks away", walks_away)


# ---- 4. [red] Settle clicked after the buyer left, then a line: refused, closed, and the next passage tells it
def settle_left():
    sc, herb, deal = proposed("settle_left")
    try:
        said = fact(sc, herb)
        leave(sc, herb)
        before = snap(sc)
        click = line(sc, settle_words(deal))
        check("[pinned] Settle after the buyer left: refused once, the stale line and no other", click.lines == [STALE], click.lines)
        check("[pinned] ...the deal closed, withdrawn for buyer_left", state(sc, deal) == ("withdrawn", "buyer_left"), state(sc, deal))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        check("[red] ...the click's close carried, for no passage told it", [e.get("say") for e in carried(sc)].count(said) == 1, carried(sc))
        nxt = line(sc, "I look around the square.")
        check("[red] ...then a line: its request holds the lapse fact once, under the earlier header", where(nxt.reqs, said) == ["earlier"],
              where(nxt.reqs, said))
    finally:
        sc.g.close()


case("Settle after the buyer left", settle_left)


# ---- 5. [pinned] an unrelated typed line leaves the card standing (c132's "interrupted" close not copied: the owner, 9.4)
def unrelated():
    sc, herb, deal = proposed("unrelated")
    try:
        said = fact(sc, herb)
        smith = who(sc, "smith")
        a = line(sc, "I look around the square.")
        b = line(sc, "I ask the smith how business is.", [{"kind": "talk", "target": smith.id, "summary": "ask how business is"}])
        check("[pinned] an unrelated look and a talk to someone else: the card stands, open and shown", state(sc, deal) == ("offered", None)
              and [c["id"] for c in sc.w.deal_cards(sc.w.acting)] == [deal.ref], (state(sc, deal), sc.w.deal_cards(sc.w.acting)))
        check("[pinned] ...and no lapse is told", where(a.reqs + b.reqs, said, NARRATOR + PEOPLE) == [] and not carried(sc), carried(sc))
    finally:
        sc.g.close()


case("an unrelated line", unrelated)


# ---- 6. [red] the player walks away and comes back: the deal does not stand again (today it does)
def round_trip():
    for how in ("two lines", "one line", "the pane"):
        sc, herb, deal = proposed(f"round_trip_{how.replace(' ', '_')}")
        try:
            said, before = fact(sc, herb), snap(sc)
            walked = []
            if how == "two lines":
                walked.append(line(sc, "I walk to the trading square.", [{"kind": "move", "destination": "trading_square"}]))
                walked.append(line(sc, "I walk back.", [{"kind": "move", "destination": "parth"}]))
            elif how == "one line":
                walked.append(line(sc, "I walk to the trading square and back.",
                                   [{"kind": "move", "destination": "trading_square"}, {"kind": "move", "destination": "parth"}]))
            else:
                walked.append(line(sc, "#goto trading_square"))
                check(f"(by the pane: walked to the trading square)", sc.w.player_of(sc.w.acting).location == "trading_square",
                      (sc.w.player_of(sc.w.acting).location, walked[-1].lines))
                walked.append(line(sc, "#goto parth"))
            check(f"({how}: back at the deal's place, the herbalist here)", sc.w.player_of(sc.w.acting).location == "parth"
                  and who(sc, "herbalist") is not None, (sc.w.player_of(sc.w.acting).location, walked[-1].lines))
            check(f"[red] walked away and back ({how}): the deal does not stand again: closed for left_place, no card",
                  state(sc, deal) == ("withdrawn", "left_place") and sc.w.standing_deals(sc.w.acting) == []
                  and sc.w.deal_cards(sc.w.acting) == [], (state(sc, deal), [e.ref for e in sc.w.standing_deals(sc.w.acting)]))
            check(f"[guard] ...nothing moves ({how})", snap(sc) == before and saved(sc) == before)
            nxt = line(sc, "I look around.")
            check(f"[red] ...the walk away tells the lapse in its own passage, once; the walk back and the next line do not ({how})",
                  where(walked[0].reqs, said) == ["did"] and where([r for x in walked[1:] for r in x.reqs] + nxt.reqs, said) == [],
                  [where(x.reqs, said) for x in walked] + [where(nxt.reqs, said)])
        finally:
            sc.g.close()


case("walks away and back", round_trip)


# ---- 7. [red] the people answering: a bystander does not hear the lapse; the buyer does, under the person's header (visible_to)
def people():
    sc, herb, deal = proposed("people")
    undo = None
    try:
        said = fact(sc, herb)
        smith = who(sc, "smith")
        undo = linger(sc, herb)
        after_hours(sc)
        sc.w.refresh_present()
        line(sc, "I look around the square.")
        check("[red] (the deal lapsed for day_over, and its fact is carried)", state(sc, deal) == ("withdrawn", "day_over")
              and [e.get("say") for e in carried(sc)].count(said) == 1, (state(sc, deal), carried(sc)))
        by = line(sc, "I ask the smith how business is.", [{"kind": "talk", "target": smith.id, "summary": "ask how business is"}])
        check("(the smith was asked to answer)", any(t in PEOPLE for t, _ in by.reqs), [t for t, _ in by.reqs])
        check("[guard] a bystander answering: their request does not hold the lapse fact", where(by.reqs, said, PEOPLE) == [],
              where(by.reqs, said, PEOPLE))
        named = line(sc, "I ask the herbalist how business is.", [{"kind": "talk", "target": herb.id, "summary": "ask how business is"}])
        heard = [where([r], said, PEOPLE) for r in named.reqs if r[0] in PEOPLE]
        check("[red] ...the buyer answering: her request holds it once, under the person's header", heard and all(h == ["heard"] for h in heard),
              heard)
    finally:
        if undo:
            undo()
        sc.g.close()


case("the people answering", people)


# ---- 8. doc 45 rule 8: a second character beside the acting one, with a deal of its own; the acting character walks away
def rule_8():
    sc, herb, first = proposed("rule_8")
    w = sc.w
    try:
        second = simlib.stood_beside(w, "second")
        second.character.inventory = [good("bandage", 4, "second0004")]
        t = {"kind": "sale", "lots": [{"uid": "second0004", "qty": 4}], "rows": [{"name": "bandage x4", "total": 9}], "total": 9,
             "words": "I sell my bandages", "place": second.location, "input": None, "opened": w.minutes}
        with w.operation("test", "the second's deal"):
            theirs = obligations.open_(sc.g.store, "deal", herb.id, "second", "bandage x4", w.minutes, terms=t, key=f"deal:second:{herb.id}")
        check("(the case can tell: each character has a deal standing with the herbalist, at the same place)",
              [e.ref for e in w.standing_deals(w.acting)] == [first.ref] and [e.ref for e in w.standing_deals("second")] == [theirs.ref])
        line(sc, "I walk to the trading square.", [{"kind": "move", "destination": "trading_square"}])
        check("[red] rule 8: the acting character walks away: their own deal closed, for left_place", state(sc, first) == ("withdrawn", "left_place"),
              state(sc, first))
        e = sc.g.store.load_entity(theirs.ref)
        check("[pinned] ...the second's deal untouched: open, its history and terms as written (the scene's present is the acting "
              "character's, so whether it stands is not asked here)", state(sc, theirs) == ("offered", None)
              and e.history == theirs.history and e.data["terms"] == t, (state(sc, theirs), e.history))
        check("[pinned] ...and no lapse of the second's told or carried", not [e for e in carried(sc) if "bandage x4" in e.get("say", "")],
              carried(sc))
        del w.player_of
    finally:
        sc.g.close()


case("rule 8", rule_8)


# ---- 9. [red] the which question answered after the named buyer's day ended: refused, closed, and the next passage tells it
def which_lapsed():
    sc = scene("which", (good("bandage", 2, "bandage0002"), good("torch", 3, "torch00003"), hide(1, "hide000001")))
    undo = None
    try:
        herb, hunter = who(sc, "herbalist"), who(sc, "hunter")
        name = items.display_name(sc.w.pack[2])
        line(sc, f"I sell the bandage and the torch to the herbalist and the {name} to the hunter.",
             [sell("bandage", herb, 2), sell("torch", herb, 3), sell(name, hunter)])
        by = {e.links.get("npc"): e for e in deals(sc)}
        hd, nd = by.get(herb.id), by.get(hunter.id)
        line(sc, "deal")
        asked = sc.g.store.load_question(sc.w.acting) or {}
        check("(two cards, and 'deal' asked which)", hd is not None and nd is not None and asked.get("kind") == "deal_which", asked)
        said, before = fact(sc, herb), snap(sc)
        undo = linger(sc, herb)
        after_hours(sc)
        r = line(sc, "the herbalist")
        check("[pinned] the which question answered with the herbalist after her day ended: refused, the stale line", STALE in r.lines,
              r.lines)
        check("[pinned] ...her deal closed, withdrawn for day_over; nothing moves", state(sc, hd) == ("withdrawn", "day_over")
              and snap(sc) == before, state(sc, hd))
        nxt = line(sc, "I look around the square.")
        check("[red] ...the next line's request holds the lapse fact once, under the earlier header", where(r.reqs + nxt.reqs, said) == ["earlier"],
              (where(r.reqs, said), where(nxt.reqs, said)))
    finally:
        if undo:
            undo()
        sc.g.close()


case("the which question after the day ended", which_lapsed)


# ---- 10. [red] the world's operation fails: the close rolls back with it (the deal open, nothing carried); the next line closes it
def world_fails():
    sc, herb, deal = proposed("world_fails")
    try:
        said = fact(sc, herb)
        leave(sc, herb)
        real = sc.w.run_pulse

        def broken():
            real()
            raise RuntimeError("the pulse broke")
        sc.w.run_pulse = broken
        line(sc, "I look around the square.")
        del sc.w.run_pulse
        check("(the world's operation did not stand)", [f["kind"] for f in sc.w.world_failures()] == ["world"], sc.w.world_failures())
        check("[guard] the world's operation failing: the deal still open, nothing carried", state(sc, deal) == ("offered", None)
              and not [e for e in carried(sc) if e.get("say") == said], (state(sc, deal), carried(sc)))
        line(sc, "I look around again.")
        check("[red] ...the next line closes it, for buyer_left", state(sc, deal) == ("withdrawn", "buyer_left"), state(sc, deal))
        nxt = line(sc, "I look at the sky.")
        check("[red] ...and the line after tells it once, under the earlier header", where(nxt.reqs, said) == ["earlier"], where(nxt.reqs, said))
    finally:
        sc.g.close()


case("the world's operation failing", world_fails)


# ---- 11. [red] a merchant met at a road stop, a two-lot card, then a walk on: the stop's people go with it, the card lapses first
def road_stop():
    sc = scene("road_stop")
    world = sc.w.world
    road = next(r for r in world.roads.values() if r.from_ == "parth" and r.to in world.places and world.travel_minutes(r.from_, r.to) >= 180)
    a, b = road.from_, road.to
    kept, real_gen = {k: ra.R[k] for k in ("hostile", "kinds")}, ra.generate
    try:
        ra.R["hostile"], ra.R["kinds"] = 0, {"meeting": 1}
        ra.generate = lambda *x, **k: RoadEvent(title="A trader's cart", journey="You walk on.", kind="meeting", meets_role="merchant",
                                                scene="A trader sits on the tail of a cart by the road, sorting goods.", detail="a trader")
        out = sc.w.road_event([a, b], a, b, world.travel_minutes(a, b), 0.5, "I walk on.", [], walked=120)
        merchant = who(sc, "merchant")
        check("(a walk stopped at a road stop, a merchant met there)", out == "stopped" and sc.w.player.road and merchant is not None,
              (out, [(n.id, n.role) for n in sc.w.present]))
        simlib.view(merchant, sc.w.acting).met = True
        sc.g.store.save_npc(merchant)
        sc.w.refresh_present()
        line(sc, "I sell the bandage and the torch to the trader.", [sell("bandage", merchant, 2), sell("torch", merchant, 3)])
        d = deals(sc)
        check("(...a two-lot card with the merchant, held at the stop)", len(d) == 1 and d[0].links.get("npc") == merchant.id
              and d[0].data["terms"]["place"] == sc.w.player.road["id"], [(e.links, e.data["terms"].get("place")) for e in d])
        deal, said, before = (d[0] if d else None), fact(sc, merchant), snap(sc)

        def quiet(*x, **k):
            raise LLMError("nothing happens on the road")
        ra.generate = quiet
        walk = line(sc, f"I walk on to {world.places[b].name}.", [{"kind": "move", "destination": b}])
        check(f"(walked on to {b}, the stop tidied away)", sc.w.player_of(sc.w.acting).location == b and not sc.w.player.road,
              sc.w.player_of(sc.w.acting).location)
        check("[red] walked on from the stop: the card closed, withdrawn for left_place (not released with the stop's people)",
              state(sc, deal) == ("withdrawn", "left_place"), state(sc, deal))
        check("[guard] ...nothing moves", snap(sc) == before and saved(sc) == before)
        nxt = line(sc, "I look around.")
        check("[red] ...the walk's own passage tells the lapse fact once, the merchant named as the character knows them",
              "merchant" in merchant.label(sc.w.acting) and where(walk.reqs, said) == ["did"] and where(nxt.reqs, said) == [],
              (said, where(walk.reqs, said), where(nxt.reqs, said)))
    finally:
        ra.R.update(kept)
        ra.generate = real_gen
        sc.g.close()


case("a road stop", road_stop)


# ---- 12. the data: section 8's lapse fact, checked at startup
D = __import__("scenes.shop_actions", fromlist=["DEAL"]).DEAL
check("[red] data: deal.yaml lapse_fact is section 8's words", D.get("lapse_fact") == LAPSE, D.get("lapse_fact"))
from engine import data_check                                       # noqa: E402
wrong = [p for p in data_check.check() if "deal.yaml" in p]
check("[pinned] ...and the startup check finds nothing wrong in deal.yaml", not wrong, wrong)
for broken, why in (("The offer of {goods} to {buyer} for {amount} has lapsed.", "an amount"),
                    ("The offer of {goods} has lapsed. Nothing changed hands.", "no buyer"),
                    ("The offer of {goods} to {buyer} has lapsed; nothing changed hands.", "a semicolon")):
    found = data_check.deal_problems({**D, "lapse_fact": broken})
    check(f"[red] ...deal_problems refuses a lapse fact with {why}", any("lapse_fact" in p for p in found), found)
check("[red] ...and one with none", any("lapse_fact" in p for p in data_check.deal_problems({k: v for k, v in D.items() if k != "lapse_fact"})))

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
