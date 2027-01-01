"""(f822) One function settles a sale, and the person named is the buyer or it is refused (docs/design/42, row 4i). A sale to the one
named, whoever pays best; a named person who does not buy that kind refused, naming who here does; nobody named: the one buyer, or
the question when there are several, answered by the next line through the same function; a named person who is not here; a count
the pack does not hold, refused with the pack as it was; the pane's click through the same checks; and the source holds one place that
moves goods for coin on a sale.
Run: python tools/sim/sale_settles_822_test.py"""
import ast
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 3))
shown = simlib.quiet_console()
from engine import inventory as inv, items, ledger, money, questions, told, truth
from llm.contracts import ActionIntent as A

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

g = simlib.campaign("sale_settles_822", cls="warrior", seed=7, minutes=1500, location="parth")
ws, store, world = g.scene, g.store, g.scene.world
ws.enter("parth")
c = ws.player.character
who = lambda role: next((n for n in ws.present if n.role == role), None)
smith, hunter = who("smith"), who("hunter")
check("(Parth has a smith and a hunter)", smith is not None and hunter is not None)
for n in ws.present:
    simlib.view(n).met = True


def pack_bytes() -> str:
    return "|".join(i.model_dump_json() for i in ws.pack)


def lines_since(k: int) -> str:
    return " ".join(t for _, t in shown[k:])


def fresh(*goods):
    ws.pack.clear()
    for it in goods:
        ws.to_pack(it)
    c.coins = money.to_smallest(gold=5)
    store.clear_question()
    ws.halted = False
    ledger.begin()


def hide(n=1):
    m = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    it = items.make_raw(m)
    return it.model_copy(update={"quantity": n})


def shirt():
    base = next(b for b in items.CATALOG.values() if not b.is_weapon and b.slot not in ("neck", "ring"))
    return items.make(base.id, "common", 1, name="iron chain shirt")


def sell(item, target="", count=1, text="I sell it"):
    shown_at = len(shown)
    ws.on_sell(simlib.plain_reading(ws, A(kind="sell", item=item, count=count, target=target)), text)     # (f878) as the reader hands it on
    return lines_since(shown_at)


def untouched(before, coins, why):
    check(why + ": the pack is as it was, byte for byte, and no coin moved", pack_bytes() == before and c.coins == coins, (c.coins, coins))


# ---- sold to the one named: paid by that buyer's rate, the goods gone, both rows written
fresh(hide(2))
coins = c.coins
want = ws.sell_total(hide(2), hunter)
out = sell("raw", hunter.id, 2)
check("a sale to the one named pays that buyer's price for the whole count", c.coins == coins + want and not ws.pack and "Sold" in out, (c.coins - coins, want, out))
check("...and the turn keeps the row a buyer's answer reads", any(r["kind"] == "received" and "settled" in r["say"] for r in ledger.this_turn()), ledger.this_turn())

# ---- named, here, does not buy that kind: refused, naming who here does
fresh(shirt())
before, coins = pack_bytes(), c.coins
check("(the smith buys armour, the hunter does not)", inv.category(ws.pack[0]) == "armor" and "armor" in world.roles["smith"].buys
      and "armor" not in world.roles["hunter"].buys)
out = sell("iron chain shirt", hunter.id)
check("a person who does not buy that kind is refused, and the smith is named as who does", smith.label(ws.acting) in out and "armor" in out, out)
untouched(before, coins, "...and the refusal")
fresh(shirt())
out = sell("iron chain shirt", smith.id)
check("the same goods to the smith, named, sell", "Sold" in out and not ws.pack, out)

# ---- the blind plays' case: the smith named, a better payer (anyone's buyer) also here
other = next(n for n in ws.present if n.role == "farmer")
other.role = "merchant"
fresh(shirt())
before, coins = pack_bytes(), c.coins
want = ws.sell_total(shirt(), smith)
dear = ws.sell_total(shirt(), other)
check("(the merchant pays more than the smith, so the old fallback would choose the merchant)", dear > want, (dear, want))
out = sell("iron chain shirt", smith.id, text="I hand the smith the iron chain shirt")
check("'I hand the smith the iron chain shirt' sells to the smith, at the smith's price", c.coins == coins + want and not ws.pack
      and smith.label(ws.acting) in out and other.label(ws.acting) not in out, (c.coins - coins, want, out))
fresh(shirt())
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", hunter.id)
check("a named person who does not buy it is refused with both who here do: the smith or the merchant",
      smith.label(ws.acting) in out and other.label(ws.acting) in out and " or " in out, out)
untouched(before, coins, "...and the refusal")

# ---- nobody named, two buyers (hunter and merchant buy hide): asked, nothing moves, the answer settles through the same function
fresh(hide(1))
before, coins = pack_bytes(), c.coins
out = sell("raw", "")
asked = store.load_question()
check("with no one named and two buyers the question is asked, and it names them", asked and asked["kind"] == "sale_buyer"
      and hunter.label(ws.acting) in out and other.label(ws.acting) in out, (asked, out))
untouched(before, coins, "...nothing sold while it stands")
check("...and the turn stops on it", ws.halted)
ws.halted = False
taken = ws.take_line("to the merchant")
check("the answer naming the merchant by trade settles with the merchant, at the merchant's price", taken is True and not ws.pack
      and c.coins == coins + ws.sell_total(hide(1), other) and store.load_question() is None, (taken, c.coins - coins))
from engine import regard
regard.of(hunter, ws.acting).name_known = True
for how, words in (("full name", f"I sell it to {hunter.name}"), ("first name", f"to {hunter.name.split()[0]}"), ("trade word", "the hunter, please")):
    fresh(hide(1))
    coins = c.coins
    sell("raw", "")
    ws.halted = False
    taken = ws.take_line(words)
    check(f"the answer by {how} settles with the one named", taken is True and not ws.pack and c.coins == coins + ws.sell_total(hide(1), hunter), (taken, words, c.coins - coins))
for words in ("hunter", "the hunter.", "to the hunter", "the hunter, please", f"to {hunter.name.split()[0]}", f"{hunter.name}", f"to {hunter.name.lower()}, please"):
    fresh(hide(1))
    coins = c.coins
    sell("raw", "")
    ws.halted = False
    taken = ws.take_line(words)
    check(f"a name taken whole answers ({words!r})", taken is True and not ws.pack and c.coins == coins + ws.sell_total(hide(1), hunter), (taken, c.coins - coins))
fresh(hide(1))
before, coins = pack_bytes(), c.coins
sell("raw", "")
taken = ws.take_line("the hunter or the merchant")
check("an answer that matches two of those asked is not taken", not taken and len(ws.pack) == 1 and store.load_question() is None, taken)
untouched(before, coins, "...and the line")

fresh(hide(1))
before, coins = pack_bytes(), c.coins
sell("raw", "")
taken = ws.take_line("I look at the sky")
check("an answer that names no one of them is not taken: the question is let go, nothing moves", not taken and store.load_question() is None, taken)
untouched(before, coins, "...and the line")
fresh(hide(1))
sell("raw", "")
taken = ws.take_line("no")
check("a no leaves the goods", taken is True and len(ws.pack) == 1 and store.load_question() is None, taken)
fresh(hide(1))
sell("raw", "")
taken = ws.take_line(f"{smith.label(ws.acting)}")
check("an answer naming someone who is not among those asked is not taken", not taken and len(ws.pack) == 1, taken)

# ---- one list of a person's names, and those_named reads it without change
import re
def old_those_named(text):
    low = text.lower()
    hits = []
    for n in ws.present:
        role = n.role.replace("_", " ")
        words = {role, f"the {role.split()[-1]}"} | ({n.name.split()[0].lower()} if regard.of(n, ws.acting).name_known and n.name else set())
        if any(re.search(rf"\b{re.escape(w.lower())}\b", low) for w in words if w):
            hits.append(n.id)
    for m in ws.player.party:
        if m.get("permanent") and m.get("name") and re.search(rf"\b{re.escape(m['name'].split()[0].lower())}\b", low):
            hits.append(f"hire:{m['id']}")
    return hits
check("name_forms is a person's trade, 'the' and its last word, and the first name once known",
      ws.name_forms(hunter) == {"hunter", "the hunter", hunter.name.split()[0].lower()}, ws.name_forms(hunter))
for line in ("ask the hunter about the road", "the smith and the merchant", f"hello {hunter.name.split()[0]}", "I look at the sky", "the farmer's field",
             "the hunter or the merchant", f"{smith.name.split()[0].lower()} please", "sell the rope to the hunter"):
    check(f"those_named reads {line!r} as it did", ws.those_named(line) == old_those_named(line), (ws.those_named(line), old_those_named(line)))

# ---- a person is shown by how the player knows them: an epithet with no trade word in it is still answered
for n, ep in ((hunter, "the lean woman in green"), (other, "a broad-shouldered woman")):
    n.epithet = ep
    regard.of(n, ws.acting).name_known = False
truth.scene_of(ws)._present = None
for words, who_ in (("the lean woman in green", hunter), ("lean woman in green", hunter), ("I sell it to the lean woman in green", hunter), ("to the lean woman in green", hunter), ("sell it to the lean woman in green, please", hunter),
                    ("the lean woman in green, please", hunter),
                    ("the broad-shouldered woman", other), ("a broad-shouldered woman", other), ("to the broad-shouldered woman", other)):
    fresh(hide(1))
    coins = c.coins
    out = sell("raw", "")
    ws.halted = False
    taken = ws.take_line(words)
    check(f"the shown label answers the question ({words!r})", taken is True and not ws.pack and c.coins == coins + ws.sell_total(hide(1), who_), (taken, out, c.coins - coins))
# a line that is a deed of its own, or that negates, or that is more than the name: let go, nothing sold, the line read as new
for words in ("I ask the broad-shouldered woman about the road", "I walk past the hunter and leave town", "not the hunter, the other one",
              "I look at the sky and the lean woman in green", "ask the hunter about the road", "walk past the hunter", "the hunter looks tired",
              "who is the hunter?", "sell the rope to the hunter", "the hunter looks at the hide", "the hunter and the merchant",
              f"to {hunter.name.split()[0]}", "the lean woman in grey", "the lean women in green", "the lean woman in gren", "the broad-shoulderd woman"):
    fresh(hide(1))
    before, coins = pack_bytes(), c.coins
    sell("raw", "")
    ws.halted = False
    taken = ws.take_line(words)
    check(f"a line that is no plain answer ({words!r}) is let go: not taken, nothing sold, the question cleared", not taken and store.load_question() is None, taken)
    untouched(before, coins, "...and the line")
fresh(hide(1))
before, coins = pack_bytes(), c.coins
sell("raw", "")
taken = ws.take_line("the woman")
check("a word that is in both labels is not an answer", not taken and len(ws.pack) == 1, taken)
untouched(before, coins, "...and the line")
# two buyers who show the same words are one choice to the player: the better payer is that choice
hunter.epithet = other.epithet = "the lean woman in green"
truth.scene_of(ws)._present = None
check("(the two pay differently)", ws.sell_total(hide(1), hunter) != ws.sell_total(hide(1), other))
best = max((hunter, other), key=lambda n: ws.sell_total(hide(1), n))
fresh(hide(1))
coins = c.coins
out = sell("raw", "")
check("two buyers with one shown label alone: no question, the better payer buys", store.load_question() is None and not ws.pack
      and c.coins == coins + ws.sell_total(hide(1), best), (out, c.coins - coins))
third = next(n for n in ws.present if n.role == "farmer" and n.id not in (hunter.id, other.id))
third.role, third.epithet = "tinker", "the tinker"
truth.scene_of(ws)._present = None
fresh(hide(1))
before, coins = pack_bytes(), c.coins
out = sell("raw", "")
asked = store.load_question()
check("two with one label and a third: the question lists two names", asked and out.count("the lean woman in green") == 1 and "the tinker" in out, out)
untouched(before, coins, "...and nothing moves")
store.clear_question()
third.role = "farmer"
for n in (hunter, other):
    n.epithet = ""
other.role = "farmer"
other.epithet = ""

# ---- nobody named, one buyer: that one
other.role = "farmer"
fresh(hide(1))
coins = c.coins
out = sell("raw", "")
check("with no one named and one buyer here, that one buys", "Sold" in out and hunter.label(ws.acting) in out and not ws.pack, out)
fresh(shirt())
out = sell("iron chain shirt", ws.acting)
check("the seller's own id as the target is no one named: the one buyer, the smith", "Sold" in out and smith.label(ws.acting) in out and not ws.pack, out)
for target in ("Gorrin the smith", "wildlife", "hire:zz", "no_such_thing_here"):
    fresh(shirt())
    before, coins = pack_bytes(), c.coins
    out = sell("iron chain shirt", target)
    check(f"a target that is no one here ({target!r}) is refused, never sold to the one buyer", "Sold" not in out and "here" in out, out)
    untouched(before, coins, "...and the refusal")
fresh(shirt())
out = sell("iron chain shirt", "Gorrin the smith")
check("words that match no one get the line that does not repeat them", "Gorrin" not in out and out in [l.format() for l in told.T["sale_no_such"]], out)
from types import SimpleNamespace
from engine import truth
ws.wildlife = (None, [SimpleNamespace(name="raven")])
truth.scene_of(ws)._present = None
fresh(shirt())
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", "wildlife")
check("an animal here is refused, naming who does buy armour", "Sold" not in out and smith.label(ws.acting).lower() in out.lower(), out)
untouched(before, coins, "...and the refusal")
ws.wildlife = None
truth.scene_of(ws)._present = None
odly = {"id": "h1", "name": "Odly Garth", "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "she",
        "hp_frac": 0.4, "hp_at": 0, "memories": [], "said": [], "talk": [], "blurb": "a sellsword"}
ws.player.party, ws.player.party_mode = [odly], "with"
truth.scene_of(ws)._present = None
fresh(shirt())
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", "hire:h1")
check("a hire is refused, naming who does buy armour, and nothing moves", "Sold" not in out and smith.label(ws.acting).lower() in out.lower(), out)
untouched(before, coins, "...and the refusal")
ws.player.party, ws.player.party_mode = [], "alone"
truth.scene_of(ws)._present = None
other.role = "farmer"

# ---- nobody here buys it
fresh(items.make_raw(next(m for m in items.MATERIALS if items.MATERIALS[m].family == "cloth")))
before, coins = pack_bytes(), c.coins
out = sell("raw", "")
check("nobody here buying that kind is the old plain line", out.startswith("No one here buys"), out)
untouched(before, coins, "...and the refusal")

# ---- a person who is somewhere else
from engine import retrieval
elsewhere = next(n for n in retrieval.people_in_town(store, world, "parth") if n.id not in {p.id for p in ws.present})
fresh(hide(1))
before, coins = pack_bytes(), c.coins
out = sell("raw", elsewhere.id)
check("a person named who is not here is refused, by name", "Sold" not in out and elsewhere.label(ws.acting).lower() in out.lower() and "here" in out, out)
untouched(before, coins, "...and the refusal")
# (f835) one gone from the story (dead, or left for good) is no one to find: no such person here, never "find them first"
for how in ("killed by wolves", "left for Riverhaven", ""):
    person = store.load_npc(elsewhere.id)
    held = person.gone
    person.gone = how
    store.save_npc(person)
    for k in range(3):                                        # each of the three lines, by the turn
        store.meta.turn += 1
        fresh(hide(1))
        before, coins = pack_bytes(), c.coins
        out = sell("raw", person.id)
        kind = "sale_no_such" if how else "sale_not_here"
        want = told.say(kind, store.meta.turn, **({} if how else {"name": person.label(ws.acting)}))
        print(f"      [{how or 'living, elsewhere'}] {out}")
        check(f"a person {how or 'living and elsewhere'} named in a sale is answered with {kind}", out == want, (out, want))
        untouched(before, coins, "...and nothing is taken or sold")
    person.gone = held
    store.save_npc(person)

# ---- the count: never fewer than agreed, and nothing taken before the checks
fresh(hide(3))
before, coins = pack_bytes(), c.coins
out = sell("raw", hunter.id, 5)
check("five offered of three held: refused with what is held", "Sold" not in out and "3" in out and "5" in out, out)
untouched(before, coins, "...and the refusal")
fresh(shirt())
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", smith.id, 2)
check("two shirts offered, one held: refused with what is held", "Sold" not in out and "1" in out and "2" in out, out)
untouched(before, coins, "...and the refusal")
fresh(shirt(), shirt())
coins = c.coins
want = ws.sell_total(shirt(), smith)
narr = []
real_narrate = ws.narrate
ws.narrate = lambda fact, text="", *a, **k: narr.append(fact)
out = sell("iron chain shirt", smith.id, 2)
ws.narrate = real_narrate
rows = [r for r in ledger.this_turn() if r["kind"] == "received"]
check("two shirts offered, two held: one settlement, one price for both, one line saying two", not ws.pack and c.coins == coins + 2 * want
      and out.count("Sold") == 1 and "two iron chain shirts" in out, (c.coins - coins, want, out))
check("...one row in the turn's record, naming two, and one thing told to the narrator, saying two", len(rows) == 1 and "two iron chain shirts" in rows[0]["say"]
      and len(narr) == 1 and "two iron chain shirts" in narr[0], (rows, narr))
check("...and both say 'for them', not 'for it'", "paid for them" in rows[0]["say"] and "pays for them" in narr[0], (rows, narr))
fresh(hide(3))
narr.clear()
ws.narrate = lambda fact, text="", *a, **k: narr.append(fact)
sell("raw", hunter.id, 3)
ws.narrate = real_narrate
check("a stack of three says 'for them' too", narr and "pays for them" in narr[0], narr)
fresh(shirt())
narr.clear()
ws.narrate = lambda fact, text="", *a, **k: narr.append(fact)
sell("iron chain shirt", smith.id, 1)
ws.narrate = real_narrate
check("one piece still says 'for it'", narr and "pays for it" in narr[0], narr)
base_item = shirt()
gem = next(iter(items.GEMS))
fresh(shirt(), shirt().model_copy(update={"title": "Gift of Bram", "gem": gem}))
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", smith.id, 2)
check("a named and an untitled shirt require the seller to choose the lot",
      out == "Which one: 1. iron chain shirt or 2. iron chain shirt, Gift of Bram?", out)
untouched(before, coins, "...and the choice")
fresh(shirt(), shirt().model_copy(update={"gem": gem}))
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", smith.id, 2)
check("two shirts that differ in what the player can see are not a pair: told they are not the same, sold one at a time",
      "Sold" not in out and out in [l.format() for l in told.T["sale_unlike"]], out)
untouched(before, coins, "...and the refusal")
fresh(shirt(), shirt())
before, coins = pack_bytes(), c.coins
out = sell("iron chain shirt", smith.id, 3)
check("three shirts offered, two held: refused, nothing taken", "Sold" not in out, out)
untouched(before, coins, "...and the refusal")
fresh(shirt(), shirt())
coins = c.coins
want = ws.sell_total(shirt(), smith)
sell("iron chain shirt", smith.id, 1)
check("one of two shirts sells one and keeps one", len(ws.pack) == 1 and c.coins == coins + want)
fresh(hide(3))
coins = c.coins
sell("raw", hunter.id, 3)
check("three of three sells all three", not ws.pack and c.coins > coins)
fresh(hide(3))
coins = c.coins
sell("raw", hunter.id, 2)
check("two of three sells two and keeps one, paid for two", sum(i.quantity for i in ws.pack) == 1 and c.coins == coins + ws.sell_total(hide(2), hunter),
      (sum(i.quantity for i in ws.pack), c.coins - coins))

# ---- the pane goes through the same checks, with the buyer the command names
fresh(shirt())
uid = ws.pack[0].uid
row = next(r for r in ws.shop_data()["sell"] if r["uid"] == uid)       # (f873) a click carries its row's count and price
before, coins = pack_bytes(), c.coins
shown_at = len(shown)
ws.command(f"#shopsell {hunter.id} {uid} {row['qty']} {row['total']}")
check("a click on a buyer who does not buy that kind is refused by the same check, naming who does", smith.label(ws.acting) in lines_since(shown_at) and "armor" in lines_since(shown_at), lines_since(shown_at))
untouched(before, coins, "...and the click")
ws.command(f"#shopsell {smith.id} {uid} {row['qty']} {row['total']}")
check("a click on one who does buys", not ws.pack and c.coins > coins)
fresh(hide(4))
before, coins = pack_bytes(), c.coins
row = next(r for r in ws.shop_data()["sell"] if r["uid"] == ws.pack[0].uid)
ws.command(f"#shopsell {hunter.id} {ws.pack[0].uid} {row['qty']} {row['total']}")
check("the pane sells the whole stack through the same function", not ws.pack and c.coins == coins + ws.sell_total(hide(4), hunter), c.coins - coins)

# ---- by a character's id: a seller the scene does not hold is refused, nothing moves
fresh(hide(1))
before, coins = pack_bytes(), c.coins
try:
    ws.settle_sale("someone_else", "raw", 1, hunter.id)
    refused = False
except ValueError:
    refused = True
check("a seller the scene holds no record of is refused", refused)
untouched(before, coins, "...and the call")
check("the function takes the seller's id and the buyer's id", ws.settle_sale.__code__.co_varnames[:5] == ("self", "seller_id", "what", "count", "buyer_id"), ws.settle_sale.__code__.co_varnames[:5])

# ---- the source: one place moves goods for coin on a sale
def calls(path, names):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    out = []
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                if isinstance(n, ast.Call):
                    f = n.func
                    nm = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                    if nm in names:
                        out.append((fn.name, nm))
    return out

def sale_moves() -> list:
    out = []
    for p in sorted(Path("scenes").glob("*.py")) + sorted(Path("engine").glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef):
                for n in ast.walk(fn):
                    if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "move" and getattr(n.func.value, "id", "") == "purse":
                        kinds = [a for a in n.args[2:3]] + [k.value for k in n.keywords if k.arg == "kind"]
                        if any(isinstance(k, ast.Constant) and k.value == "sale" for k in kinds):
                            out.append((p.name, fn.name))
    return out

fs = []
for p in sorted(Path("scenes").glob("*.py")) + sorted(Path("engine").glob("*.py")) + [Path("simbot.py")]:
    fs += [(p.name, f) for f, nm in calls(p, {"finish_sale"})]
check("finish_sale is called only inside settle_sale", fs and set(fs) == {("shop_actions.py", "settle_sale")}, fs)
check("exactly one purse.move of kind 'sale', in finish_sale", sale_moves() == [("shop_actions.py", "finish_sale")], sale_moves())
for path, names in (("scenes/inventory_actions.py", ("on_sell", "on_answer_sale_buyer")), ("scenes/shop_actions.py", ("shop_click",))):
    held = [(f, nm) for f, nm in calls(path, {"take", "take_item", "take_stack", "finish_sale"}) if f in names]
    check(f"{', '.join(names)} hold no inv.take and no finish_sale of their own", not held, held)

# ---- the lines: three to a kind, no dash, none carrying an id
from engine import told
for kind in ("sale_not_buyer", "sale_not_here", "sale_no_such", "sale_unlike", "sale_who", "sale_short", "sale_declined"):
    check(f"told.yaml {kind} has three lines", len(told.T.get(kind, [])) == 3, told.T.get(kind))
check("told.problems finds nothing", told.problems() == [], told.problems())
check("questions.problems finds nothing, and holds the answer's lead words", questions.problems() == [] and "to" in questions.Q["sale_lead"], questions.problems())
broken = dict(questions.Q, sale_lead=[])
check("...and names an empty lead list", any("sale_lead" in b for b in questions.problems(broken)))
check("...and an empty tail list", any("sale_tail" in b for b in questions.problems(dict(questions.Q, sale_tail=[]))) and "please" in questions.Q["sale_tail"])

check("take_stack is gone", "def take_stack" not in Path("scenes/shop_actions.py").read_text(encoding="utf-8"))
check("simbot's selling names its buyer", '"target": buyer.id' in Path("simbot.py").read_text(encoding="utf-8"))
check("pick_one is gone: the answer is read by the house's those_named", not hasattr(questions, "pick_one"))

# ---- the lines read right for one and for several, and the question's heading names the goods
for kind in ("sale_short",):
    for held in (1, 3):
        for line in told.T[kind]:
            said = line.format(held=held, count=5)
            check(f"{kind} reads at {held}: {said}", "those" not in said and "short of" not in said and "Not enough" not in said)
other.role = "merchant"
fresh(hide(1))
out = sell("raw", "")
check("the question is asked of two buyers", store.load_question() is not None, out)
fresh(shirt())
out = sell("iron chain shirt", "")
check("the question names one piece as 'the iron chain shirt'", "the iron chain shirt" in out, out)
fresh(shirt(), shirt())
out = sell("iron chain shirt", "", 2)
check("...two as 'the two iron chain shirts'", "the two iron chain shirts" in out, out)
fresh(hide(3))
out = sell("raw", "", 3)
check("...and a stack with no 'some': 'the raw rawhide'", "the raw" in out and "some" not in out and "the the" not in out, out)
other.role = "farmer"

print(f"\n{len(bad)} failed" if bad else "\nall ok")
sys.exit(1 if bad else 0)
