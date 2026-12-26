"""(f875) A fact no passage told is told by the next one, once (docs/design/76a section 1, approved by the owner on 2026-12-06).
A coin a pane click moved, one a typed intercept moved with no passage, or any row written with carry=True, waited untold in the
turn's rows until the next typed line's ledger.begin() wiped it: no passage ever heard of it. Now each such fact that no committed
passage of its input told goes on its character's record (PlayerState.carried, by the row's `of`, capped by data/rules/purse.yaml
carried_kept); every narrator's request reads it from there under its own header (earlier_header), a person answering under theirs
(earlier_heard, filtered as decided() filters, and never what decided() already gives); the operation whose passage showed it
records its id, so only a passage that stood counts as telling it, and the input's end drops it.
Each case is marked [red] (fails on the code before f875, for the fault named) or [pinned] (passes before and after):
a pane sale, then a look (red), then another line (red); two passages in one input, the fact in the first only (red, added); a
pane Buy of a ware and of stock (red); a typed errand payment with no
passage (red); two clicks, then a board hire (red); ten clicks (red); the passage after a click failing (red); a passage shown as a
stand-in in an operation that stands (red, added: no id recorded where the request is built); a trade outcome's draft refused, its
receipt shown (red, added); a reopen between (red); a walk across town (red); a walk to another town (red); a person answering
(red); a passage claiming coin in a line that moved none, sent back as before (pinned); a silent line (pinned, the fact still
carried: red); a game with no clicks and an input with nothing to carry (pinned); a click, a second click ending in a passage and a
remark (red); a bystander and the named person after a fact carried with visible_to (pinned, red); doc 45 rule 8 with
simlib.stood_beside: carry_plan("vessa") and the carry for vessa (red), earlier_lines("vessa") (red, added), and vessa's carried
fact kept out of the acting character's passage (pinned); a remark said to a second character the scene holds no record for
(simlib.two_characters: pinned, added); the data's words (red).
Run: python tools/sim/carried_fact_875_test.py"""
import json
import os
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
import simlib                                    # (f741) a test run by hand gets saves and logs folders of its own
from engine import inventory as inv, ledger, money, purse, quirks, streams, voice_rules
from npc import unasked
from storage.campaign import PlayerState

NAME = "carried_fact_875"
HEADER = ("EARLIER, ALREADY SETTLED (true. It happened before this moment. Never tell it as happening now, and say nothing against "
          "it): ")
HEARD = "SETTLED EARLIER (true. Say nothing against it): "
DID = "WHAT THE GAME DID THIS TURN"
DECIDED = "WHAT THE GAME HAS DECIDED THIS TURN"
NARRATOR = ("Narration", "TradePassage")
PEOPLE = ("NPCReply", "NPCDecision", "NPCSpeech", "NPCVoice", "NPCReplyMany")
HAS_FIELD = "carried" in PlayerState.model_fields
LOOK = [{"kind": "look"}]

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


class Capture(simlib.Stub):
    """The stub, keeping each request as (title, its messages' text); a title in `fail` fails as a model that is down; `passages`
    answers the next Narration requests with these words."""
    def __init__(self, *a):
        super().__init__(*a)
        self.seen, self.fail, self.passages = [], set(), []

    def chat(self, **k):
        t = k["format"].get("title", "?")
        self.seen.append((t, "\n".join(str(m.get("content", "")) for m in k["messages"])))
        if t in self.fail:
            raise RuntimeError(f"{t}: the model is down")
        return super().chat(**k)

    def a_Narration(self, u, k):
        return {"text": self.passages.pop(0)} if self.passages else super().a_Narration(u, k)


def scene(sizes=(1, 2, 3)):
    """A fresh campaign in Parth, everyone there met, the first-time notes seen, bandage stacks of these sizes in the pack."""
    stub = Capture("warrior", 7)
    simlib.install(stub)
    shown = simlib.quiet_console()
    g = simlib.campaign(NAME, cls="warrior", seed=7, minutes=1500, location="parth")
    w = g.scene
    w.enter("parth")
    for npc in w.present:
        simlib.view(npc, w.acting).met = True
        g.store.save_npc(npc)
    simlib.notes_seen(w)
    w.pack.clear()
    streams.begin(7, 0, "pack")
    for n in sizes:
        w.pack.append(inv.make_good("bandage", n))       # not to_pack: one stack, one Sell row
    w.player_of(w.acting).character.coins = money.to_smallest(gold=500)
    g.store.save_player(w.player_of(w.acting))
    return g, w, stub, shown


def own_rows(w, why):
    """The rows of the input just played, by its committed operations, of this coin reason."""
    ids = {o.id for o in w.line_ops}
    return [r for r in ledger.this_turn() + ledger.last() if r.get("op") in ids and r.get("why") == why]


def sell(w):
    """The pane's first Sell row clicked, as the window sends it: the say of the sale it wrote."""
    row = w.shop_data()["sell"][0]
    w.play(f"#shopsell {row['buyer']} {row['uid']} {row['qty']} {row['total']}")
    sale, = own_rows(w, "sale")
    return sale["say"]


def buy(w, kind):
    """The pane's first Buy row of this kind clicked: the say of the payment it wrote."""
    seller, row = next((s["id"], r) for s in w.shop_data()["sellers"] for r in s["wares"] if r["kind"] == kind)
    w.play(f"#shopbuy {row['kind']} {seller} {row['key']} {row['price']}")
    paid, = own_rows(w, "price")
    return paid["say"]


def line(w, stub, text, plan):
    """A typed line played through the game's loop: the requests it made."""
    stub.plan = plan
    stub.seen.clear()
    w.play(text)
    return list(stub.seen)


def where(reqs, say, titles=NARRATOR) -> list[str]:
    """Each time `say` stands in these requests, the block it stands in."""
    out = []
    for t, text in reqs:
        if t in titles:
            for l in text.splitlines():
                out += [("earlier" if l.startswith(HEADER) else "heard" if HEARD in l else "decided" if DECIDED in l
                         else "did" if l.startswith(DID) else "other")] * l.count(say)
    return out


def each(reqs, say, titles) -> list[list[str]]:
    return [where([(t, text)], say, titles) for t, text in reqs if t in titles]


def in_order(reqs) -> bool:
    """In every narrator's request that has the earlier block: after the turn's own block, before GAME EVENT."""
    found = False
    for t, text in reqs:
        lines = text.splitlines()
        at = next((i for i, l in enumerate(lines) if l.startswith(HEADER)), None)
        if t not in NARRATOR or at is None:
            continue
        found = True
        did = next((i for i, l in enumerate(lines) if l.startswith(DID)), -1)
        event = next((i for i, l in enumerate(lines) if l.startswith("GAME EVENT:")), len(lines))
        if not did < at < event:
            return False
    return found


def carried(g, who=None) -> list[dict]:
    return json.loads(g.store.player_text(who) or "{}").get("carried", [])


def says(entries) -> list[str]:
    return [e.get("say") for e in entries]


def kinds(g) -> list[str]:
    return [o["kind"] for o in g.store.load_operations()["ops"] if o.get("steps") == g.store.meta.steps]


def herbalist(w):
    return next(n for n in w.present if n.role == "herbalist")


def talk(w, stub, npc):
    return line(w, stub, f"I ask {npc.label(w.acting)} how business is today.",
                [{"kind": "talk", "target": npc.id, "summary": "ask how business is"}])


# ---- [red] a pane sale, then a typed look; then another line
g, w, stub, shown = scene()
try:
    sale = sell(w)
    first = line(w, stub, "I look around the square.", LOOK)
    check("[red] a pane sale, then a typed look: the look's request holds the sale once, under the earlier header",
          where(first, sale) == ["earlier"], where(first, sale))
    check("[red] ...after the turn's own block and before GAME EVENT", in_order(first))
    check("[red] ...and the look ends with one carry operation, which empties the record", kinds(g).count("carry") == 1 and carried(g) == [],
          (kinds(g), carried(g)))
    second = line(w, stub, "I look around again.", LOOK)
    check("[red] ...then another typed line: not in its request; told once over the two lines",
          where(second, sale) == [] and where(first + second, sale) == ["earlier"], (where(first, sale), where(second, sale)))
    check("[pinned] ...an emptied list is not saved: the record has no carried key", "carried" not in json.loads(g.store.player_text()))
    check("[pinned] ...and the second line, with nothing to carry, ran no carry operation", "carry" not in kinds(g), kinds(g))
finally:
    g.close()


# ---- [red] (added) a pane sale, then a typed look with a second passage from its tail: the fact in the first request only
g, w, stub, shown = scene()
try:
    sale = sell(w)
    notes = w.turn_notes
    w.turn_notes = lambda: (notes(), w.narrate("A cart rattles past the stalls."))
    reqs = line(w, stub, "I look around the square.", LOOK)
    del w.turn_notes
    told = [where([r], sale) for r in reqs if r[0] in NARRATOR]
    ids = [(o.kind, i) for o in w.line_ops for i in getattr(o, "earlier", [])]
    check("(the line asked two passages)", len(told) == 2, len(told))
    check("[red] two passages in one input: the sale in the first request only, under the earlier header", told == [["earlier"], []], told)
    check("[red] ...its id recorded by one operation only, and the record empty after", len(ids) == 1 and carried(g) == [] and HAS_FIELD,
          (ids, carried(g)))
finally:
    g.close()


# ---- [red] a pane Buy of a ware, and of stock, then a line
g, w, stub, shown = scene()
try:
    ware, stock = buy(w, "ware"), buy(w, "stock")
    reqs = line(w, stub, "I look around the square.", LOOK)
    check("[red] a pane Buy of a ware, and of stock, then a line: each told once, under the earlier header",
          where(reqs, ware) == ["earlier"] and where(reqs, stock) == ["earlier"], (ware, where(reqs, ware), stock, where(reqs, stock)))
finally:
    g.close()


# ---- [red] a typed errand payment with no passage (the quirk intercept), then a line
g, w, stub, shown = scene()
try:
    E = quirks.Q["errands"]["coin"]
    w._errand = ({"id": "m875", "name": "Ansel Pike", "permanent": True, "motive": "coin", "quirks": {"errand": "asked"},
                  "pronoun": "he", "bond": 0}, E)
    asked = line(w, stub, "Yes, take it.", LOOK)
    paid, = own_rows(w, "upkeep")
    check("(the errand's yes paid its coin, and no passage was asked)", paid["amount"] == E["cost"] and not where(asked, paid["say"])
          and not [t for t, _ in asked if t in NARRATOR], [t for t, _ in asked])
    reqs = line(w, stub, "I look around the square.", LOOK)
    check("[red] a typed errand payment with no passage, then a line: told once by the next passage, under the earlier header",
          where(reqs, paid["say"]) == ["earlier"], where(reqs, paid["say"]))
finally:
    g.close()


# ---- [red] two clicks, then a board hire (a narrated command)
g, w, stub, shown = scene()
try:
    one, two = sell(w), sell(w)
    me = w.player_of(w.acting)
    me.guild_rank = "F"
    stub.seen.clear()
    w.enter("guild_house")
    g.store.save_player(me)
    check("(walked into the hall with no passage)", not [t for t, _ in stub.seen if t in NARRATOR], [t for t, _ in stub.seen])
    pick = next(h for h in w.board_data()["hires"] if h["ok"])
    stub.seen.clear()
    w.play(f"#boardhire {pick['id']}")
    reqs = list(stub.seen)
    fee, = own_rows(w, "fee")
    check("[red] two clicks, then a board hire: the hire's request holds each sale once, under the earlier header",
          where(reqs, one) == ["earlier"] and where(reqs, two) == ["earlier"], (where(reqs, one), where(reqs, two)))
    check("[pinned] ...and the hire's own fee under WHAT THE GAME DID THIS TURN", where(reqs, fee["say"]) == ["did"], where(reqs, fee["say"]))
    check("[red] ...and the record empty after it", carried(g) == [] and kinds(g).count("carry") == 1, (carried(g), kinds(g)))
finally:
    g.close()


# ---- [red] ten clicks: the store keeps eight, the newest
g, w, stub, shown = scene(sizes=tuple(range(1, 11)))
try:
    sold = [sell(w) for _ in range(10)]
    check("(ten sales, each said in its own words)", len(set(sold)) == 10, sold)
    check("[red] ten clicks: the record keeps eight, the newest, in order", says(carried(g)) == sold[-8:], says(carried(g)))
    check("[red] ...in memory as saved, each in the town it happened in, with its coin",
          getattr(w.player_of(w.acting), "carried", None) == carried(g)
          and all(e.get("town") == "parth" and (e.get("coin") or {}).get("why") == "sale" for e in carried(g)), carried(g)[:1])
finally:
    g.close()


# ---- [red] the passage after a click fails; the next one tells it
g, w, stub, shown = scene()
try:
    sale = sell(w)
    stub.fail = {"Narration"}
    failed = line(w, stub, "I look around the square.", LOOK)
    stub.fail = set()
    check("(the look's passage failed, and a stand-in was shown)", [o.kind for o in w.line_untold] == ["passage"], [o.kind for o in w.line_untold])
    check("[red] the passage after a click fails: its request held the sale, under the earlier header", "earlier" in where(failed, sale),
          where(failed, sale))
    check("[red] ...the sale still carried, saved", says(carried(g)) == [sale], carried(g))
    reqs = line(w, stub, "I look around again.", LOOK)
    check("[red] ...told once by the next passage, under the earlier header", where(reqs, sale) == ["earlier"], where(reqs, sale))
    check("[red] ...then carried no more", carried(g) == [] and HAS_FIELD, carried(g))
finally:
    g.close()


# ---- [red] (added) a passage whose operation stands but shows a stand-in in its place (voice_rules.ATTEMPT_ONLY) tells nothing
g, w, stub, shown = scene()
try:
    sale = sell(w)
    notes = w.turn_notes
    w.turn_notes = lambda: (notes(), w.narrate("The player tries to mend the stall's awning. " + voice_rules.NOTHING))
    stub.passages = ["The awning is finished in a single breath.", "It is all done, completed."]
    stub.seen.clear()
    w.play("#stats")
    del w.turn_notes
    tried = list(stub.seen)
    check("(the passage stood, and showed the stand-in)", "passage" in [o.kind for o in w.line_ops]
          and ("narrate", voice_rules.ATTEMPT_ONLY) in shown, [o.kind for o in w.line_ops])
    check("[red] a passage shown as a stand-in in an operation that stands: its request held the sale, and it is still carried",
          "earlier" in where(tried, sale) and says(carried(g)) == [sale], (where(tried, sale), carried(g)))
    reqs = line(w, stub, "I look around the square.", LOOK)
    check("[red] ...told once by the next passage, under the earlier header", where(reqs, sale) == ["earlier"], where(reqs, sale))
finally:
    g.close()


# ---- [red] (added) a trade outcome's passage (c132's switch on) whose draft is not accepted: the receipt is shown, nothing is told
g, w, stub, shown = scene()
try:
    sale = sell(w)
    seller = herbalist(w)
    ware = next(x for x in w.wares_of(seller) if x.id == "bandage")
    notes, switch = w.turn_notes, inv.RULES["bind_typed_trades"]

    def bought():
        notes()
        inv.RULES["bind_typed_trades"] = True
        try:
            w.buy_ware(seller, ware)
        finally:
            inv.RULES["bind_typed_trades"] = switch
    w.turn_notes = bought
    stub.seen.clear()
    k = len(shown)
    w.play("#stats")
    del w.turn_notes
    reqs = list(stub.seen)
    check("(the purchase was told as a trade outcome, and its draft was not accepted: the receipt stood in)",
          "TradePassage" in [t for t, _ in reqs] and not any(s.startswith("[scene") for kind, s in shown[k:] if kind == "narrate"),
          ([t for t, _ in reqs], shown[k:]))
    check("[red] a trade outcome's passage: its request held the sale once, under the earlier header, not in the turn's record",
          where(reqs, sale) == ["earlier"], where(reqs, sale))
    check("[red] ...and with its draft refused, the sale is still carried", says(carried(g)) == [sale], carried(g))
finally:
    g.close()


# ---- [red] reopen between the click and the line
g, w, stub, shown = scene()
try:
    sale = sell(w)
    w = g.reopen()
    reqs = line(w, stub, "I look around the square.", LOOK)
    check("[red] reopen between the click and the line: told after the reopen, once, under the earlier header",
          where(reqs, sale) == ["earlier"], where(reqs, sale))
finally:
    g.close()


# ---- [red] a pane sale, a walk across town, then a line
g, w, stub, shown = scene()
try:
    sale = sell(w)
    walk = line(w, stub, "I walk to the trading square.", [{"kind": "move", "destination": "trading_square"}])
    check("(walked to the trading square, in Parth)", w.player_of(w.acting).location == "trading_square")
    look = line(w, stub, "I look around.", LOOK)
    check("[red] a pane sale, a walk across town, then a line: told once over the walk and the line, under the earlier header",
          where(walk + look, sale) == ["earlier"], (where(walk, sale), where(look, sale)))
finally:
    g.close()


# ---- [red] the character walks to another town first
g, w, stub, shown = scene()
try:
    sale = sell(w)
    after_click = says(carried(g))
    walk = line(w, stub, "I head to the Greywood.", [{"kind": "move", "destination": "greywood"}])
    check("(stood in the Greywood, a town of its own)", w.player_of(w.acting).location == "greywood")
    after_walk = carried(g)
    look = line(w, stub, "I look around.", LOOK)
    check("[pinned] the character walks to another town first: the sale is told in neither request", where(walk + look, sale) == [],
          (where(walk, sale), where(look, sale)))
    check("[red] ...carried after the click, then dropped untold by the walk's end", after_click == [sale] and after_walk == [],
          (after_click, after_walk))
finally:
    g.close()


# ---- [red] a person answering in the next line
g, w, stub, shown = scene()
try:
    sale = sell(w)
    reqs = talk(w, stub, herbalist(w))
    heard = each(reqs, sale, PEOPLE)
    check("[red] a person answering in the next line: the talk request holds the sale once, under the person's header",
          heard and all(h == ["heard"] for h in heard), heard)
finally:
    g.close()


# ---- [pinned] f797: a line that moves no coin, whose passage claims coin, is sent back as today
g, w, stub, shown = scene()
try:
    sale = sell(w)
    stub.passages = ["You received three copper for the bandages earlier."]
    reqs = line(w, stub, "I look around the square.", LOOK)
    told = [text for t, text in reqs if t == "Narration"]
    check("[pinned] a line that moves no coin, its passage \"You received three copper\": sent back, as today (f797)",
          len(told) >= 2 and purse.P["reasons"]["gain"] in told[-1] and purse.P["reasons"]["gain"] not in told[0], len(told))
finally:
    g.close()


# ---- [pinned] a silent line after a click: no passage asked, the fact still carried
g, w, stub, shown = scene()
try:
    sale = sell(w)
    w.on_look = lambda intent, text: None
    reqs = line(w, stub, "I gaze at nothing.", LOOK)
    del w.on_look
    check("(the line showed nothing: silent)", w.silent is True)
    check("[pinned] a silent line after a click: no passage asked", not [t for t, _ in reqs if t in NARRATOR], [t for t, _ in reqs])
    check("[red] ...and the fact stays carried", says(carried(g)) == [sale], carried(g))
finally:
    g.close()


# ---- [pinned] a game with no clicks; an input with nothing to carry
g, w, stub, shown = scene()
try:
    line(w, stub, "I look around the square.", LOOK)
    check("[pinned] a game with no clicks: the saved record has no carried key", "carried" not in json.loads(g.store.player_text()))
    check("[pinned] an input with nothing to carry: no carry operation; the line's operations as before",
          kinds(g) == ["action:look", "passage", "world", "arrival", "law", "tail"] == [o.kind for o in w.line_ops], kinds(g))
    w.play("#stats")
    check("[pinned] ...a command with nothing to carry: its one operation", kinds(g) == ["command:stats"] == [o.kind for o in w.line_ops], kinds(g))
finally:
    g.close()


# ---- [red] a click, then a second click that ends in a passage and a remark (bring_over, f859)
g, w, stub, shown = scene()
try:
    one = sell(w)
    comer = next(n for n in w.present if n.role == "farmer")
    notes = w.turn_notes
    w.turn_notes = lambda: (notes(), w.bring_over(comer.id, w.acting, brief="A farmer wanders over to see what the herbalist bought.",
                                                  moment=unasked.Moment("m875", "You have just sold something to the herbalist.",
                                                                        tells=(unasked.Tell("it is a busy morning", (), "Busy morning for you."),)),
                                                  say="{label} has come over to the player."))
    stub.seen.clear()
    two = sell(w)
    del w.turn_notes
    reqs = list(stub.seen)
    check("(the second click asked a passage and a remark)", {"Narration", "NPCVoice"} <= {t for t, _ in reqs}, [t for t, _ in reqs])
    check("[red] a click, then a second click ending in a passage and a remark: the first sale told once, under the earlier header only",
          where(reqs, one) == ["earlier"], where(reqs, one))
    check("[pinned] ...the second sale, the command's own, under WHAT THE GAME DID THIS TURN", where(reqs, two) == ["did"], where(reqs, two))
    check("[pinned] ...the remark's request holds neither sale (f1054: what bears on it is its moment's to say), so never one told before",
          each(reqs, one, ("NPCVoice",)) == each(reqs, two, ("NPCVoice",)) == [[]], (each(reqs, one, ("NPCVoice",)), each(reqs, two, ("NPCVoice",))))
finally:
    g.close()


# ---- [red] a bystander answering after a fact carried with visible_to (c157); then the person it was for
SECRET = "The herbalist has quoted the player a price for bandages, between the two of them."
g, w, stub, shown = scene()
try:
    buyer, other = herbalist(w), next(n for n in w.present if n.role == "smith")
    notes = w.turn_notes
    w.turn_notes = lambda: (notes(), ledger.add("not_done", of=w.acting, visible_to=[f"character:{w.acting}", f"npc:{buyer.id}"],
                                                say=SECRET, carry=True))
    w.play("#stats")
    del w.turn_notes
    by = talk(w, stub, other)
    check("[pinned] a bystander answering after a fact carried with visible_to: their request does not hold it",
          [t for t, _ in by if t in PEOPLE] and where(by, SECRET, PEOPLE) == [], where(by, SECRET, PEOPLE))
    named = each(talk(w, stub, buyer), SECRET, PEOPLE)
    check("[red] ...the named person's does, once, under the person's header", named and all(h == ["heard"] for h in named), named)
    check("[red] ...the carried entry keeps its visible_to", [e.get("visible_to") for e in carried(g)] == [[f"character:{w.acting}", f"npc:{buyer.id}"]],
          carried(g))
finally:
    g.close()


# ---- [red] doc 45 rule 8: carry_plan("vessa") and the carry for a stood_beside record
X = {"id": "x875:0", "say": "Vessa sold a lamp to the smith earlier; it is settled.", "town": "parth"}
Y = {"id": "y875:0", "say": "The first character sold a rope to the smith earlier; it is settled.", "town": "parth"}
MINE = "The first character has found seven copper by the well; it is settled."
THEIRS = "Vessa has found nine copper by the well; it is settled."
g, w, stub, shown = scene()
try:
    me = w.player_of(w.acting)
    if HAS_FIELD:
        me.carried = [dict(Y)]
        g.store.save_player(me)
    vessa = simlib.stood_beside(w, "vessa", **({"carried": [dict(X)]} if HAS_FIELD else {}))
    plans = []
    real = getattr(w, "carry_plan", None)
    def spied(who):
        plans.append((who, real(who)))
        return plans[-1][1]
    if real is not None:
        w.carry_plan = spied
    notes = w.turn_notes

    def coin():
        notes()
        purse.move(me.character, 7, "find", say=MINE)
        ledger.told()                                     # a passage told the first character's coin
        purse.move(vessa.character, 9, "find", say=THEIRS)
    w.turn_notes = coin
    w.play("#stats")
    del w.turn_notes
    if real is not None:
        del w.carry_plan
    theirs = next((r for r in ledger.this_turn() if r.get("say") == THEIRS), {})
    got = dict(plans)
    check("[red] rule 8: carry_plan(\"vessa\") reads vessa's record and vessa's rows: their old fact, then their coin",
          says(got.get("vessa") or []) == [X["say"], THEIRS], plans)
    check("[red] ...and for the acting character, whose coin a passage told, nothing to change", w.acting in got and got[w.acting] is None, plans)
    check("[red] ...vessa's saved record carries vessa's row only, with its coin", says(carried(g, "vessa")) == [X["say"], THEIRS]
          and carried(g, "vessa")[-1].get("coin") == {"why": "find", "amount": 9}, carried(g, "vessa"))
    check("[red] ...the acting character's record unchanged, in memory and saved", HAS_FIELD and me.carried == [Y] and carried(g) == [Y],
          (getattr(me, "carried", None), carried(g)))
    check("[red] ...vessa's row marked told once the carry stood", theirs.get("told") is True, theirs)
    del w.player_of
finally:
    g.close()


# ---- [pinned] doc 45 rule 8: vessa's record holds a carried fact; the acting character's passage does not tell it
g, w, stub, shown = scene()
try:
    vessa = simlib.stood_beside(w, "vessa", **({"carried": [dict(X)]} if HAS_FIELD else {}))
    lines_of = getattr(w, "earlier_lines", lambda who: None)
    check("[red] rule 8: earlier_lines(\"vessa\") reads vessa's record; the acting character's holds none of it",
          lines_of("vessa") == [(X["id"], X["say"], None)] and lines_of(w.acting) == [], (lines_of("vessa"), lines_of(w.acting)))
    reqs = line(w, stub, "I look around the square.", LOOK)
    check("[pinned] rule 8: vessa's carried fact is not in the acting character's passage",
          [t for t, _ in reqs if t in NARRATOR] and where(reqs, X["say"]) == [], where(reqs, X["say"]))
    check("[pinned] ...and vessa's record still holds it", getattr(vessa, "carried", [X]) == [X], getattr(vessa, "carried", None))
    del w.player_of
finally:
    g.close()


# ---- [pinned] doc 45 rule 8: a remark said to a second character the scene holds no record for (simlib.two_characters)
g, w, stub, shown = scene()
try:
    sale = sell(w)
    c1, c2 = simlib.two_characters(w)
    w.characters = lambda: [c1, c2]
    notes = w.turn_notes
    w.turn_notes = lambda: (notes(), w.remark_due(herbalist(w).id, unasked.Moment("m875", "A traveller has just come in out of the rain.",
                                                                                  tells=(unasked.Tell("it is wet out"),)), of=c2.id))
    stub.seen.clear()
    w.play("#stats")
    del w.turn_notes, w.characters
    said = [text for t, text in stub.seen if t == "NPCVoice"]
    check("[pinned] rule 8: a remark said to a second character the scene holds no record for is asked, with no block of facts told "
          "earlier (the first character's are not theirs)", said and not any(HEARD in text for text in said), [t for t, _ in stub.seen])
finally:
    g.close()


# ---- [red] the data: section 8's words and the cap, checked at startup
check("[red] data: purse.yaml carried_kept is 8, and its two headers are section 8's words",
      purse.P.get("carried_kept") == 8 and purse.P.get("earlier_header") == HEADER and purse.P.get("earlier_heard") == HEARD,
      {k: purse.P.get(k) for k in ("carried_kept", "earlier_header", "earlier_heard")})
from engine import data_check                                       # noqa: E402
wrong = [p for p in data_check.check() if "purse.yaml" in p]
check("[pinned] ...and the startup check finds nothing wrong in purse.yaml", not wrong, wrong)

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
