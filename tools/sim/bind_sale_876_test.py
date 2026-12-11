"""(f876) A sale's checks are split from its settling, with no change in behaviour (docs/design/76a, section 2). bind_sale runs f822's
checks in f822's order (the seller guard of f872, the item, the buyer or the question "who buys?", the count held) and moves nothing.
For a sale that would settle it returns the Bound settle_sale settles on and writes nothing at all. For one it refuses or asks, it
writes exactly what settle_sale writes for the same sale today (the refusal's row and line, or the saved question) and returns None.
Every branch of f822's sequence is a case: a named buyer, the one buyer here, the seller's own id as the buyer, two buyers who show
one label, a row's exact lot, f822's lot of alike gear; not carried, an exact sale named by words, a named person who does not buy
that kind, a hire named (near, no trader), a named person when no one here buys it, one not here, one gone from the story, words
matching no one, no one here buying, a stack short, a lot short, pieces of one make that are not alike; the question, for a stack
and for a lot. Where two checks fail at once, the one said is the first in f822's order (f877 and f878 call bind_sale directly).
Each refusal and question is run twice on the same pack, through settle_sale and through bind_sale, and the two must write the same;
settle_sale's half is pinned on the code before f876, which is what shows the move changed nothing. Then the Bound is what
settle_sale settles: the same sale, paid sell_total for the bound item, buyer and count, the lot's first pieces taken. Doc 45 rule 8,
with a second character whom player_of serves: an exact bind raises the f872 guard's ValueError before player_of is asked, nothing
written; a typed bind reads their own pack; a refusal is their row (refuse_for(seller_id)); a question is held under the acting
character, its data naming the second (known: ask_next takes no id). The source: settle_sale's parameters as they were, bind_sale
holds every check and moves nothing, settle_sale holds none of the checks, finish_sale is called only in settle_sale.
Run: python tools/sim/bind_sale_876_test.py"""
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
simlib.install(simlib.Stub("warrior", 3))
shown = simlib.quiet_console()
from engine import inventory as inv, items, ledger, money, refusals, regard, retrieval, told, truth
from scenes import shop_actions
from game_files import game_files

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


g = simlib.campaign("bind_sale_876", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store, world = g.scene, g.store, g.scene.world
ws.enter("parth")
for n in ws.present:
    simlib.view(n, ws.acting).met = True
me = ws.player_of(ws.acting)
c = me.character
role_of = lambda role: next((n for n in ws.present if n.role == role), None)
smith, hunter, herb = role_of("smith"), role_of("hunter"), role_of("herbalist")
farmers = [n for n in ws.present if n.role == "farmer"]
check("(Parth has a smith, a hunter, a herbalist and two farmers)", None not in (smith, hunter, herb) and len(farmers) >= 2)
other = farmers[0]
BIND = getattr(ws, "bind_sale", None)
Bound = getattr(shop_actions, "Bound", None)
check("the scene has bind_sale", callable(BIND), "no bind_sale on the scene")
check("shop_actions has Bound, beside SaleTerms, with the fields item, count, buyer, lot, buyer_certain",
      Bound is not None and getattr(Bound, "_fields", None) == ("item", "count", "buyer", "lot", "buyer_certain"), Bound)


def bind(*a, **k):
    if BIND is None:
        raise LookupError("no bind_sale on the scene")
    return BIND(*a, **k)


def hide(n=1):
    m = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    return items.make_raw(m).model_copy(update={"quantity": n})


def cloth():
    return items.make_raw(next(m for m in items.MATERIALS if items.MATERIALS[m].family == "cloth"))


def shirt():
    base = next(b for b in items.CATALOG.values() if not b.is_weapon and b.slot not in ("neck", "ring"))
    return items.make(base.id, "common", 1, name="iron chain shirt")


def bandages(n):
    return inv.make_good("bandage", n)


def fresh(*goods):
    """The pack holding copies of exactly these, in this order, their uids kept (so two runs read the same lots); a full purse, no
    question, the line not stopped, the turn's rows cleared."""
    ws.pack.clear()
    for it in goods:
        ws.pack.append(it.model_copy(deep=True))
    c.coins = money.to_smallest(gold=5)
    store.clear_question()
    ws.halted = False
    ledger.begin()


def db_rows() -> dict:
    tables = [t for (t,) in store._db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    return {t: sorted(repr(r) for r in store._db.execute(f'SELECT * FROM "{t}"').fetchall()) for t in tables}


def log_lines() -> int:
    p = refusals.path()
    return len(p.read_text(encoding="utf-8").splitlines()) if p.exists() else 0


def trace(call):
    """One call, and everything it could have written: what it returned or raised, the lines shown, the turn's rows added, the
    database rows changed, the store's count of writes and of people left to save, the refusal log, the question, whether the line
    was stopped, the pack and the purse."""
    k, rows, pack, coins = len(shown), len(ledger.this_turn()), [i.model_dump_json() for i in ws.pack], c.coins
    db, writes, later, logged = db_rows(), store._writes, len(store._later), log_lines()
    try:
        got, err = call(), None
    except Exception as e:
        got, err = None, e
    after = db_rows()
    changed = {t: (sorted(set(db.get(t, [])) - set(after.get(t, []))), sorted(set(after.get(t, [])) - set(db.get(t, []))))
               for t in sorted(set(db) | set(after)) if db.get(t) != after.get(t)}
    return SimpleNamespace(got=got, err=err, lines=[t for _, t in shown[k:]], rows=ledger.this_turn()[rows:], changed=changed,
                           writes=store._writes - writes, later=len(store._later) - later, logged=log_lines() - logged,
                           question=store.load_question(), halted=ws.halted,
                           moved=[i.model_dump_json() for i in ws.pack] != pack or c.coins != coins)


def wrote(t) -> tuple:
    """What a trace wrote, to compare two runs: lines, rows, database changes, writes, the refusal log, the question, the stop."""
    return (t.lines, t.rows, t.changed, t.writes, t.later, t.logged, t.question, t.halted)


def nothing_written(name, t):
    check(f"{name}: nothing shown, no row, no database row, no write, no question, the line not stopped, nothing moved",
          not t.lines and not t.rows and not t.changed and t.writes == 0 and t.later == 0 and t.logged == 0 and t.question is None
          and not t.halted and not t.moved, (t.lines, t.rows, t.changed, t.writes, t.later, t.logged, t.question, t.halted, t.moved))


# ---- 1. a sale that would settle: the Bound, and nothing written. Then the same arguments settle as the Bound says
def would_settle(name, goods, what, count, buyer_id, *, exact=False, expect_buyer, expect_item=0, expect_lot=None, settle=True):
    """`what` is the typed words, or with exact=True the uid of the pack's lot at expect_item."""
    fresh(*goods)
    want_item = ws.pack[expect_item]
    want_lot = None if expect_lot is None else [ws.pack[i] for i in expect_lot]
    what = want_item.uid if exact else what
    t = trace(lambda: bind(ws.acting, what, count, buyer_id, "I sell it", exact=exact))
    b = t.got
    check(f"{name}: a Bound is returned", Bound is not None and isinstance(b, Bound), (t.err, b))
    if Bound is None or not isinstance(b, Bound):
        return None
    check(f"{name}: ...its item is the pack's own lot", b.item is want_item, (b.item.uid, want_item.uid))
    check(f"{name}: ...its count is the count asked ({count})", b.count == max(1, count), b.count)
    check(f"{name}: ...its buyer is {expect_buyer.role}", b.buyer is not None and b.buyer.id == expect_buyer.id, getattr(b.buyer, "id", None))
    check(f"{name}: ...its lot is {'f822 lot of alike pieces' if want_lot else 'none (a stack, or a row of its own)'}",
          (b.lot is None) if want_lot is None else (b.lot is not None and [x.uid for x in b.lot] == [x.uid for x in want_lot]
                                                    and all(x is y for x, y in zip(b.lot, want_lot))), b.lot)
    check(f"{name}: ...and the buyer is certain", b.buyer_certain is True, b.buyer_certain)
    nothing_written(name, t)
    if not settle:
        return b
    coins, kept = c.coins, [i.uid for i in ws.pack]
    ok = ws.settle_sale(ws.acting, what, count, buyer_id, "I sell it", quiet=True, exact=exact)
    check(f"{name}: settle_sale on the same arguments sells, paid sell_total for the bound item, buyer and count",
          ok is True and c.coins - coins == ws.sell_total(b.item, b.buyer, b.count), (ok, c.coins - coins, ws.sell_total(b.item, b.buyer, b.count)))
    if b.lot is not None:
        check(f"{name}: ...and takes the lot's first {b.count}, keeping the rest", [i.uid for i in ws.pack]
              == [u for u in kept if u not in {x.uid for x in b.lot[:b.count]}], ([i.uid for i in ws.pack], [x.uid for x in b.lot]))
    return b


armour = [n for n in ws.present if ws.buys(n, "armor")]
hides = [n for n in ws.present if ws.buys(n, inv.category(hide()))]
check("(the smith is the one here who buys armour, the hunter the one who buys hides)", [n.id for n in armour] == [smith.id]
      and [n.id for n in hides] == [hunter.id], ([n.id for n in armour], [n.id for n in hides]))
B10, B2, S1, S2, S3, H3 = bandages(10), bandages(2), shirt(), shirt(), shirt(), hide(3)
returned = []
returned.append(would_settle("a named buyer, twelve bandages over stacks of 10 and 2", (B10, B2), "bandage", 12, herb.id, expect_buyer=herb))
returned.append(would_settle("a row's exact lot, the x2 of 10 and 2", (B10, B2), "", 2, herb.id, exact=True, expect_buyer=herb, expect_item=1))
returned.append(would_settle("f822's lot: two of three alike shirts, the smith named", (S1, S2, S3), "iron chain shirt", 2, smith.id,
                             expect_buyer=smith, expect_lot=(0, 1, 2)))
returned.append(would_settle("the one buyer here, no one named (a shirt)", (S1,), "iron chain shirt", 1, "", expect_buyer=smith,
                             expect_lot=(0,)))
returned.append(would_settle("the seller's own id as the buyer is no one named: the one buyer", (S1,), "iron chain shirt", 1, ws.acting,
                             expect_buyer=smith, expect_lot=(0,)))
returned.append(would_settle("two of a stack of three hides, the one buyer", (H3,), "raw", 2, "", expect_buyer=hunter))

# two buyers who show the same words are one choice to the player, the better payer (f822): certain, no question
other.role = "merchant"
for n in (hunter, other):
    n.epithet = "the lean woman in green"
    regard.of(n, ws.acting).name_known = False
truth.scene_of(ws)._present = None
best = max((hunter, other), key=lambda n: ws.sell_total(hide(1), n))
check("(the two pay differently, and show one label)", ws.sell_total(hide(1), hunter) != ws.sell_total(hide(1), other)
      and hunter.label(ws.acting) == other.label(ws.acting), (hunter.label(ws.acting), other.label(ws.acting)))
H1 = hide(1)
returned.append(would_settle("two buyers with one label, no one named: the better payer", (H1,), "raw", 1, "", expect_buyer=best))
for n in (hunter, other):
    n.epithet = ""
other.role = "farmer"
truth.scene_of(ws)._present = None


# ---- 2 and 3. a refusal or a question: bind_sale writes what settle_sale writes for the same sale, moves nothing, returns None
def same_as_settle(name, goods, what, count, buyer_id, *, exact=False, text="I sell it"):
    fresh(*goods)
    t_settle = trace(lambda: ws.settle_sale(ws.acting, what, count, buyer_id, text, exact=exact))
    fresh(*goods)
    t_bind = trace(lambda: bind(ws.acting, what, count, buyer_id, text, exact=exact))
    check(f"{name}: (pinned) settle_sale returns False and moves nothing", t_settle.got is False and t_settle.err is None and not t_settle.moved,
          (t_settle.got, t_settle.err, t_settle.moved))
    check(f"{name}: bind_sale returns None, raises nothing and moves nothing", t_bind.got is None and t_bind.err is None and not t_bind.moved,
          (t_bind.got, t_bind.err, t_bind.moved))
    check(f"{name}: ...and writes exactly what settle_sale writes", wrote(t_bind) == wrote(t_settle), (wrote(t_bind), wrote(t_settle)))
    return t_settle, t_bind


def refused(name, goods, what, count, buyer_id, *, exact=False, line=None):
    t_settle, t_bind = same_as_settle(name, goods, what, count, buyer_id, exact=exact)
    for who_, t in (("(pinned) settle_sale", t_settle), ("bind_sale", t_bind)):
        r = t.rows
        check(f"{name}: {who_} writes one refusal row of the acting character and says one line, no database row, no question",
              len(r) == 1 and r[0]["kind"] == "refused" and r[0].get("of") == ws.acting and len(t.lines) == 1 and not t.changed
              and t.writes == 0 and t.question is None, (r, t.lines, t.changed, t.question))
        if line is not None:
            check(f"{name}: {who_}'s line names the reason", t.lines and line(t.lines[0]), t.lines)
    print(f"      [{name}] {t_bind.lines}")


turn = store.meta.turn
refused("an item not carried", (B10,), "lantern", 1, herb.id, line=lambda s: s == "You aren't carrying that.")
refused("an exact sale named by words, not a uid", (B10,), "bandage", 1, herb.id, exact=True, line=lambda s: s == "You aren't carrying that.")
refused("a named person who does not buy that kind (a shirt to the hunter)", (S1,), "iron chain shirt", 1, hunter.id,
        line=lambda s: smith.label(ws.acting) in s and "armor" in s)
refused("a named person here when no one here buys that kind (cloth)", (cloth(),), "raw", 1, hunter.id,
        line=lambda s: s.startswith("No one here buys"))
elsewhere = next(n for n in retrieval.people_in_town(store, world, "parth") if n.id not in {p.id for p in ws.present})
refused("a named person who is not here", (H1,), "raw", 1, elsewhere.id,
        line=lambda s: s == told.say("sale_not_here", turn, name=elsewhere.label(ws.acting)))
person = store.load_npc(elsewhere.id)
was_gone, person.gone = person.gone, "killed by wolves"
store.save_npc(person)
refused("a named person gone from the story", (H1,), "raw", 1, elsewhere.id, line=lambda s: s == told.say("sale_no_such", turn))
person.gone = was_gone
store.save_npc(person)
odly = {"id": "h1", "name": "Odly Garth", "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "she",
        "hp_frac": 0.4, "hp_at": 0, "memories": [], "said": [], "talk": [], "blurb": "a sellsword"}
me.party, me.party_mode = [odly], "with"
truth.scene_of(ws)._present = None
check("(a hire stands near, and is not among the people here who trade)", any(p.id == "hire:h1" for p in truth.scene_of(ws).present_people())
      and all(n.id != "hire:h1" for n in ws.present))
refused("a hire named, near but no trader", (S1,), "iron chain shirt", 1, "hire:h1",
        line=lambda s: "Odly" in s and smith.label(ws.acting) in s and "armor" in s)
me.party, me.party_mode = [], "alone"
truth.scene_of(ws)._present = None
refused("words that match no one", (S1,), "iron chain shirt", 1, "Gorrin the smith", line=lambda s: s == told.say("sale_no_such", turn))
refused("no one here buys that kind, no one named", (cloth(),), "raw", 1, "", line=lambda s: s.startswith("No one here buys"))
refused("five offered of three held", (H3,), "raw", 5, hunter.id, line=lambda s: s == told.say("sale_short", turn, held=3, count=5))
refused("two shirts offered, one held (a lot short)", (S1,), "iron chain shirt", 2, smith.id,
        line=lambda s: s == told.say("sale_short", turn, held=1, count=2))
gem = next(iter(items.GEMS))
refused("two shirts with different titles offer the actual choices", (S1, shirt().model_copy(update={"title": "Gift of Bram", "gem": gem})),
        "iron chain shirt", 2, smith.id, line=lambda s: s == "Which one: iron chain shirt or iron chain shirt, Gift of Bram?")
refused("two of one make differing in their gem still cannot be sold as alike", (S1, shirt().model_copy(update={"gem": gem})),
        "iron chain shirt", 2, smith.id, line=lambda s: s == told.say("sale_unlike", turn))

# two checks failing at once: the one said is the first in f822's order (item, buyer, count, question); f877 and f878 call bind_sale
refused("not carried, and a named person who does not buy it: the item is said", (S1,), "lantern", 1, hunter.id,
        line=lambda s: s == "You aren't carrying that.")
refused("a named person who does not buy it, and a count short: the buyer is said", (S1,), "iron chain shirt", 2, hunter.id,
        line=lambda s: smith.label(ws.acting) in s and "armor" in s)
refused("no one here buys it, and a count short: the buyer is said", (cloth(),), "raw", 5, "", line=lambda s: s.startswith("No one here buys"))
other.role = "merchant"
truth.scene_of(ws)._present = None
refused("a count short with two buyers and none named: the count is said, and no question asked", (H1,), "raw", 3, "",
        line=lambda s: s == told.say("sale_short", turn, held=1, count=3))
other.role = "farmer"
truth.scene_of(ws)._present = None

# the question: several buyers, none named
other.role = "merchant"
truth.scene_of(ws)._present = None
for name, goods, what, count in (("a hide, the hunter and the merchant here", (H1,), "raw", 1),
                                 ("two alike shirts, the smith and the merchant here", (S1, S2), "iron chain shirt", 2)):
    t_settle, t_bind = same_as_settle(f"the question: {name}", goods, what, count, "", text="I sell it")
    for who_, t in (("(pinned) settle_sale", t_settle), ("bind_sale", t_bind)):
        q = t.question or {}
        d = q.get("data", {})
        check(f"the question, {name}: {who_} saves f822's 'who buys?' for the acting character, of the first lot, the count, both "
              "buyers and the line", q.get("kind") == "sale_buyer" and d.get("actor") == ws.acting and d.get("uid") == goods[0].uid
              and d.get("count") == count and len(d.get("buyers", ())) == 2 and d.get("text") == "I sell it", q)
        check(f"the question, {name}: {who_} says it once, naming both, writes no row, stops the line, and changes only the question's "
              "database row", len(t.lines) == 1 and other.label(ws.acting) in t.lines[0] and not t.rows and t.halted
              and set(t.changed) == {"kv"} and all("question" in r for r in t.changed["kv"][1]) and not t.changed["kv"][0],
              (t.lines, t.rows, t.halted, t.changed))
    print(f"      [the question, {name}] {t_bind.lines}")
other.role = "farmer"
truth.scene_of(ws)._present = None
store.clear_question()

# ---- 4. buyer_certain: true in every Bound returned; the one uncertain case, the question, returns no Bound
check("every Bound returned holds buyer_certain True (named, or the one choice there was)", returned and all(
    b is not None and b.buyer_certain is True for b in returned), [getattr(b, "buyer_certain", None) for b in returned])


# ---- 8. doc 45 rule 8: a second character whom player_of serves
fresh(bandages(5))
first = ws.player_of(ws.acting)
second = simlib.stood_beside(ws, "vessa")
theirs = bandages(4)
second.character.inventory = [theirs]
second.character.coins = first.character.coins + 777
check("(the second's pack and purse differ from the first's, and player_of serves the second's record)",
      theirs.uid not in {i.uid for i in first.character.inventory} and second.character.coins != first.character.coins
      and ws.player_of("vessa") is second)


def theirs_now():
    return second.character.coins, [i.model_dump_json() for i in second.character.inventory]


held2, texts = theirs_now(), (store.player_text(), store.player_text("vessa"))
served, asked_for = ws.player_of, []


def exact_bind():
    """The exact bind with a spy on player_of for the length of the call alone."""
    ws.player_of = lambda who: (asked_for.append(who), served(who))[1]
    try:
        return bind("vessa", theirs.uid, 4, herb.id, exact=True)
    finally:
        ws.player_of = served


t = trace(exact_bind)
check("rule 8: an exact bind for a second character raises the f872 guard's ValueError", isinstance(t.err, ValueError)
      and "exact sale" in str(t.err), repr(t.err))
check("rule 8: ...before player_of is asked for anyone", asked_for == [], asked_for)
nothing_written("rule 8, the exact bind", t)
check("rule 8: ...the second's pack and purse as they were, and both saved rows", theirs_now() == held2
      and (store.player_text(), store.player_text("vessa")) == texts)
t = trace(lambda: bind("vessa", "bandage", 2, herb.id))
check("rule 8: a typed bind for the second character reads that character's own pack, as f822's checks did", Bound is not None and isinstance(t.got, Bound)
      and t.got.item is second.character.inventory[0] and t.got.count == 2 and t.got.buyer.id == herb.id, (t.err, t.got))
nothing_written("rule 8, the typed bind", t)
check("rule 8: ...the second's pack and purse as they were", theirs_now() == held2)
# a refusal for the second character is that character's row (refuse_for(seller_id), f876), through bind_sale and settle_sale alike
for how, call, gave in (("bind_sale", lambda: bind("vessa", "bandage", 9, herb.id), None),
                        ("settle_sale", lambda: ws.settle_sale("vessa", "bandage", 9, herb.id), False)):
    ws.halted = False
    ledger.begin()
    t = trace(call)
    check(f"rule 8: a typed {how} for the second character that refuses (nine of four held) gives {gave}, its one refusal row the second's",
          t.got is gave and t.err is None and [(r["kind"], r.get("of")) for r in t.rows] == [("refused", "vessa")]
          and t.lines == [told.say("sale_short", turn, held=4, count=9)], (t.got, t.err, t.rows, t.lines))
    check(f"rule 8: ...the first's pack and purse as they were, the second's too, and no question", not t.moved and theirs_now() == held2
          and t.question is None and not t.changed, (t.moved, t.question, t.changed))
# Known (doc 45 rule 2, its second way): ask_next saves a question under the acting character, so a second character's sale that
# asks "who buys?" is held as the acting character's question, its data naming the second as the seller, until ask_next takes an id.
other.role = "merchant"
truth.scene_of(ws)._present = None
check("(the herbalist and the merchant both buy bandages, so none named asks)", sum(1 for n in ws.present if ws.buys(n, inv.category(theirs))) == 2)
ws.halted = False
ledger.begin()
t = trace(lambda: bind("vessa", "bandage", 2, ""))
q = store.load_question(ws.acting) or {}
check("rule 8 (known): a typed bind for the second character that asks returns None, nothing moved, no row", t.got is None and t.err is None
      and not t.moved and theirs_now() == held2 and not t.rows, (t.got, t.err, t.moved, t.rows))
check("rule 8 (known): ...the question is held under the acting character, its data naming the second as the seller and the second's lot",
      q.get("kind") == "sale_buyer" and q.get("data", {}).get("actor") == "vessa" and q["data"].get("uid") == theirs.uid
      and store.load_question("vessa") is None, (q, store.load_question("vessa")))
other.role = "farmer"
truth.scene_of(ws)._present = None
store.clear_question()
del ws.player_of


# ---- 5, 6, 7. the source
from scenes.world import WorldScene
sig = inspect.signature(WorldScene.settle_sale)
P = inspect.Parameter
check("settle_sale's parameters as they were: seller_id, what, count, buyer_id, text, quiet, then exact and terms by keyword only "
      "(and f877's lots after them)",
      [(p.name, p.kind, p.default) for p in sig.parameters.values()]
      == [("self", P.POSITIONAL_OR_KEYWORD, P.empty), ("seller_id", P.POSITIONAL_OR_KEYWORD, P.empty), ("what", P.POSITIONAL_OR_KEYWORD, P.empty),
          ("count", P.POSITIONAL_OR_KEYWORD, P.empty), ("buyer_id", P.POSITIONAL_OR_KEYWORD, ""), ("text", P.POSITIONAL_OR_KEYWORD, ""),
          ("quiet", P.POSITIONAL_OR_KEYWORD, False), ("exact", P.KEYWORD_ONLY, False), ("terms", P.KEYWORD_ONLY, None),
          ("lots", P.KEYWORD_ONLY, None)], sig)
bsig = inspect.signature(WorldScene.bind_sale) if hasattr(WorldScene, "bind_sale") else None
check("bind_sale takes seller_id, what, count, buyer_id, text, and exact by keyword only (and f878's ask_data and silent after it)", bsig is not None
      and [(p.name, p.kind, p.default) for p in bsig.parameters.values()]
      == [("self", P.POSITIONAL_OR_KEYWORD, P.empty), ("seller_id", P.POSITIONAL_OR_KEYWORD, P.empty), ("what", P.POSITIONAL_OR_KEYWORD, P.empty),
          ("count", P.POSITIONAL_OR_KEYWORD, P.empty), ("buyer_id", P.POSITIONAL_OR_KEYWORD, ""), ("text", P.POSITIONAL_OR_KEYWORD, ""),
          ("exact", P.KEYWORD_ONLY, False), ("ask_data", P.KEYWORD_ONLY, None), ("silent", P.KEYWORD_ONLY, False)], bsig)


def called(fn) -> list[str]:
    return [n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(fn) if isinstance(n, ast.Call)]


ROOT = Path(__file__).resolve().parents[2]
tree = ast.parse((ROOT / "scenes" / "shop_actions.py").read_text(encoding="utf-8"))
fns = {f.name: f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)}
bind_fn, settle_fn = fns.get("bind_sale"), fns["settle_sale"]
MOVES = {"remove", "take", "take_item", "take_stack", "finish_sale", "move", "transfer", "save_player", "use_barter", "salvage",
         "known_work_sold", "notice"}
check("bind_sale moves nothing: no pack.remove, take, take_item, purse.move, finish_sale, transfer, save or payment", bind_fn is not None
      and not MOVES & set(called(bind_fn)), sorted(MOVES & set(called(bind_fn or settle_fn))))
CHECKS = {"refuse", "refuse_for", "ask_next", "say", "select_lot", "settle_target", "load_npc", "or_list", "buys"}
check("bind_sale holds f822's checks: the refusals, the question, the lines, the item and the buyer found", bind_fn is not None
      and CHECKS - {"refuse"} <= set(called(bind_fn)), sorted(CHECKS - {"refuse"} - set(called(bind_fn))) if bind_fn else None)
refusing = [n for n in ast.walk(bind_fn) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") in ("refuse", "refuse_for")] if bind_fn else []
check("...and each of its refusals hands the seller's id on: refuse_for(seller_id, ...), never refuse() (doc 45 rule 2)", len(refusing) == 6
      and all(n.func.attr == "refuse_for" and n.args and isinstance(n.args[0], ast.Name) and n.args[0].id == "seller_id" for n in refusing),
      [ast.unparse(n)[:60] for n in refusing])
check("settle_sale holds none of them: it calls bind_sale once, then settles", called(settle_fn).count("bind_sale") == 1
      and not CHECKS & set(called(settle_fn)), (called(settle_fn).count("bind_sale"), sorted(CHECKS & set(called(settle_fn)))))
guard = [n for n in ast.walk(bind_fn) if isinstance(n, ast.Raise)] if bind_fn else []
check("bind_sale raises the f872 guard's ValueError and nothing else", len(guard) == 1 and "exact sale" in ast.unparse(guard[0]),
      [ast.unparse(n) for n in guard])
calls = []
for rel in game_files(with_tools=True):
    t_ = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for fn in ast.walk(t_):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and "finish_sale" in called(fn):
            calls.append((rel.as_posix(), fn.name))
check("finish_sale is called only inside settle_sale", calls == [("scenes/shop_actions.py", "settle_sale")], calls)

g.close()
print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
