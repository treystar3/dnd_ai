"""(f1235) "Which one: 1. bronze plate armor or 2. bronze plate armor (made to order)?" is a question kept, and every choice in it can be picked.
Before this it was a refusal: the next line was a new command, and where one choice's label is also the name of both no typed words picked it.
A place in the list or one offered label, whole, is the answer and needs no model: the deed first asked is done to that very piece, by its id.
Every other line goes to the reader with the question and a slot `which` on each step (scenes/lot_reading.py); what is done is the reader's,
which piece the question's. A line done with none of them lets the question go and nothing is said of it (owner, 2027-01-01: "it can silently
just do what the player wants"); a bare no drops it with a line.
The stub gives the steps and their `which`: this is what the game does with a reading, never how well the real model reads.
Run: python tools/sim/which_one_1235_test.py"""
import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib                                    # its own saves and logs folders, when run by hand (simlib._own)
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import combat, inventory as inv, items, mapview, obligations, questions, spells
from llm import contracts
from scenes import custody_give, lot_reading

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


NAME = "which_one_1235"
MARK, OWN = "made to order", "your own work"
SILENT = set(questions.Q["dropped_open"]) | set(questions.Q["dropped"])


def opened(**k):
    global g, ws, store, smith, baker
    g = simlib.campaign(NAME, cls="warrior", seed=7, minutes=1500, location="parth", **k)
    ws, store = g.scene, g.store
    ws.enter("parth")
    smith = next(n for n in ws.present if n.role == "smith")
    simlib.view(smith, ws.acting).met = True
    store.save_npc(smith)
    baker = smith.model_copy(deep=True, update={"id": "zz_baker", "name": "Odo Fenn", "role": "baker"})
    store.save_npc(baker)
    simlib.notes_seen(ws)


opened()
HOME, TOP = ws.player.location, mapview.top_of(ws.world, ws.player.location)
AWAY = next(p for p, v in ws.world.places.items() if v.type not in ("road", "town", "city", "village") and p != HOME and mapview.top_of(ws.world, p) == TOP)


def piece(base, uid, source="", material="bronze"):
    return items.make(base, "common", 1, material=material).model_copy(update={"uid": uid, "source": source})


def good(kind, uid, n=1, origin=""):
    return inv.make_good(kind, n).model_copy(update={"uid": uid, "origin": origin})


loot, own, ordered = piece("plate", "loot"), piece("plate", "own", OWN), piece("plate", "ordered", MARK)
dagger, iron = piece("dagger", "dag"), piece("dagger", "iron", material="iron")
X, D, I = items.display_name(loot), items.display_name(dagger), items.display_name(iron)
ASKED = f"Which one: 1. {X} or 2. {X} ({MARK})?"


def step(kind, which="", **k):
    return {"kind": kind, "item": X, "count": 1, **({"which": which} if which else {}), **k}


GO = {"kind": "move", "destination": AWAY}


def me():
    return ws.player_of(ws.acting)


def standing():
    return store.load_question(ws.acting)


def start(pack=(), stash=(), ground=()):
    """A fresh pack, no question, no deal, in the town square."""
    for e in obligations.open_ones(store, "deal", None, ws.acting):
        obligations.close(store, e, "withdrawn", "replaced", ws.minutes, remember=False)
    p = me()
    p.location = HOME
    p.character.inventory = [i.model_copy(deep=True) for i in pack]
    p.stash = [i.model_copy(deep=True) for i in stash]
    store.save_player(p)
    store.clear_question()
    ws.halted = False


def line(text, *plan, here=()):
    """The line through the whole turn, read as these steps: what the page's notes and ledger said."""
    for n in (smith, *here):
        if n.id not in {p.id for p in ws.present}:
            ws.present.append(n)
    shown.clear()
    stub.calls.clear()
    stub.plan = list(plan)
    try:
        ws.turn(text)
    finally:
        stub.plan = None
    return [t for k, t in shown if k in ("note", "ledger")]


def pack():
    return [i.uid for i in me().character.inventory]


def read():
    """Was the reader asked for this line?"""
    return any("Plan" in str(c) for c in stub.calls)


def let_go(said):
    return [t for t in said if t in SILENT]


def deals():
    return [[x["uid"] for x in e.data["terms"]["lots"]] for e in obligations.open_ones(store, "deal", None, ws.acting)]


ws.can_store = lambda: True                      # an item box stands here
DROP = (f"I drop the {X}.", step("drop"))

# ---- asked, numbered and kept
start([loot, ordered])
said = line(*DROP)
q = standing()
check("two pieces the words name equally: asked with each numbered, nothing moved", said == [ASKED] and pack() == ["loot", "ordered"], (said, pack()))
check("...and the question is kept as the acting character's", q and q["kind"] == "lot_which" and q["data"]["actor"] == ws.acting
      and q["data"]["lots"] == ["loot", "ordered"], q)
three = inv.LotSelection(choices=("a", "b", "c"), lots=("1", "2", "3"))
check("three are numbered with an or before the last", three.question == "Which one: 1. a, 2. b or 3. c?", three.question)
check("...and the unnumbered refusal is as it was, for the callers that keep no question", three.refusal == "Which one: a, b or c?", three.refusal)
start([loot, ordered])
line(f"I drop the {X} and go off.", step("drop"), GO)
check("the rest of a line that asks is not done", me().location == HOME and standing() and pack() == ["loot", "ordered"], (me().location, pack()))

# ---- a plain answer, in both orders of the pack, needs no model
LABEL = f"{X} ({MARK})"
for held in ([loot, ordered], [ordered, loot]):
    names = [i.uid for i in held]
    for words, at in (("1", 0), ("2", 1), ("2.", 1), ("2, please", 1), ("one", 0), ("two", 1), ("number two", 1), ("the first", 0), ("the second one", 1),
                      ("the last one", 1), ("yes, the second one", 1), ("I'll take the second one", 1),
                      (LABEL, names.index("ordered")), (f"the {LABEL}", names.index("ordered")), (X, names.index("loot"))):
        start(held)
        line(*DROP)
        said = line(words, GO)
        left = [u for i, u in enumerate(names) if i != at]
        check(f"{names}: {words!r} drops that one, by no reading", pack() == left and not read() and not standing() and not let_go(said), (pack(), stub.calls, said))
for words in ("no", "never mind", "no thanks", "No, thank you."):
    start([loot, ordered])
    line(*DROP)
    said = line(words, GO)
    check(f"a bare no ({words!r}) drops the question with a line, and nothing else", pack() == ["loot", "ordered"] and not standing() and not read()
          and len(let_go(said)) == 1 and me().location == HOME, (pack(), said))

for words in ("no, the second one", "never the second one", "I won't take the second one", "no second one", "not now, second"):
    start([loot, ordered])
    line(*DROP)
    line(words, {"kind": "look"})
    check(f"a line that opens on a no ({words!r}) is read, never taken as a pick", read() and pack() == ["loot", "ordered"], (pack(), stub.calls))
for words in ("don't drop the second one", "I don't drop the second one", "I won't drop the second one"):
    start([loot, ordered])
    line(*DROP)
    line(words, step("drop", "2"))
    check(f"held back in the player's own words ({words!r}), though read as a drop: kept", pack() == ["loot", "ordered"], pack())
start([loot, ordered, dagger])
line(*DROP)
line("I drop the dagger", step("drop", "1", item=D))
check("a step that names another thing held is done to that thing, whatever number came with it", pack() == ["loot", "ordered"], pack())

# ---- any other line is the reader's, which is told the question
for words, steps, left, away in (
        ("never mind, i go north", [GO], ["loot", "ordered"], True),
        ("never mind i go north", [GO], ["loot", "ordered"], True),
        ("I go north", [GO], ["loot", "ordered"], True),
        ("drop the second one", [step("drop", "2", item="second one")], ["loot"], False),
        ("no, drop the second one", [step("drop", "2", item="")], ["loot"], False),
        ("the one made for the customer", [step("drop", f"2. {X} ({MARK})")], ["loot"], False),
        ("toss number 1 away", [step("discard", "1", item="number 1")], ["ordered"], False),
        ("keep the second one, drop the first one", [step("drop", "1", item="first one")], ["ordered"], False),
        ("go north and drop the second one", [GO, step("drop", "2")], ["loot"], True),
        ("drop the third one", [step("drop", "none of these", item="third one")], ["loot", "ordered"], False),
        ("tell me about the second one", [{"kind": "look", "which": "2"}], ["loot", "ordered"], False),
        ("I'll take one", [{"kind": "look"}], ["loot", "ordered"], False)):
    start([loot, ordered])
    line(*DROP)
    said = line(words, *steps)
    check(f"{words!r}: done as read, to the piece meant, and nothing said of the question", pack() == left and (me().location != HOME) == away and read()
          and not standing() and not let_go(said), (pack(), me().location, said, standing()))
start([loot, ordered, dagger])
line(*DROP)
said = line("I drop the dagger and look at the second one", step("drop", item=D), {"kind": "look", "which": "2"})
check("a step about another thing is done to that thing", pack() == ["loot", "ordered"] and not let_go(said), (pack(), said))
for words, which in (("drop the third one", "3. not offered"), ("drop that other thing", "9. not offered"), ("drop the third one", "1"),
                     ("drop number 5", "2"), ("drop the 4th one", "2"), ("3", "1")):
    start([loot, ordered])
    line(*DROP)
    said = line(words, step("drop", which))
    check(f"{words!r}, a number past the list: neither is dropped, and the game asks again", pack() == ["loot", "ordered"] and said == [ASKED]
          and standing()["data"]["first"] == DROP[0] and "which" not in standing()["data"]["step"], (pack(), said, standing()))
    line("2", GO)
    check("...and the answer then does it", pack() == ["loot"], pack())
for one, other, left in (("1", "2", ["loot", "ordered"]), ("2", "2", ["loot"]), ("", "2", ["loot"])):
    start([loot, ordered])
    line(*DROP)
    plans = iter([[step("drop", one)], [step("drop", other)]])
    stub.a_ActionPlan = lambda u, k: {"actions": next(plans)}
    said = line("keep the one and drop the other")
    del stub.a_ActionPlan
    check(f"the line read twice, as {one or 'none'} and as {other}: {'done' if len(left) == 1 else 'asked again, as the two differ'}",
          pack() == left and bool(standing()) == (len(left) == 2) and next(plans, None) is None, (pack(), said))
start([loot, ordered])
line(*DROP)
line("leave the last one here", step("drop", item=f"2. {X} ({MARK})"))
check("the choice read as the step's item, whole, is that choice", pack() == ["loot"], pack())
start([loot, ordered])
line(*DROP)
line("leave the plain one here", step("drop"))
check("...but the name both share is neither", pack() == ["loot", "ordered"] and standing(), pack())
start([loot, ordered])
line(*DROP)
coins = me().character.coins
said = line("drop the first one, sell the second one to the smith and go north", step("drop", "1"), step("sell", "2", target=smith.id), GO)
check("three deeds in a line, two pieces: each done to its own", pack() == [] and me().character.coins > coins and me().location != HOME, (pack(), said))
start([loot, ordered])
line(*DROP)
line("drop the second one", step("drop", "2"))
request = ws.interpret_calls[-1]["request"]
check("the reader is shown the question and the line it is about", ASKED in request and DROP[0].rstrip(".") in request, request[-700:])
Q2 = {"data": {"labels": [X, f"{X} ({MARK})"], "lots": ["loot", "ordered"], "text": DROP[0]}, "question": ASKED}
offers = json.dumps(lot_reading.contract(contracts.ActionPlan, Q2).model_json_schema())
check("a step may say each of them as the question numbers it, a number past them, or none", json.dumps(["", f"1. {X}", f"2. {X} ({MARK})", *(f"{n}. not offered" for n in range(3, 10)), "none of these"]) in offers, offers[:300])
check("...and the plan's own contract is as it was", "none of these" not in json.dumps(contracts.ActionPlan.model_json_schema()))
line("I look around", {"kind": "look"})
check("...and a line with no question standing is sent nothing of it", "THE GAME JUST ASKED" not in ws.interpret_calls[-1]["request"])
start([loot, ordered])
line(*DROP)
wolf = ws.world.bestiary["wolf"]
ws.wildlife = (wolf, [combat.fighter_from_creature(wolf, 2, "normal", "e1", name="wolf 1")])
line("drop the second one", step("drop", "2"))
check("with game near by, the other reading keeps the number on its step", pack() == ["loot"] and "EncounterPlan" in stub.calls, (pack(), stub.calls))
ws.wildlife = None

# ---- the deeds
for kind, extra in (("drop", {}), ("discard", {}), ("store", {}), ("sell", {"target": smith.id})):
    for words in ("2", "that second one"):
        start([ordered, own])
        coins = me().character.coins
        line(f"I {kind} the {X}", step(kind, **extra))
        line(words, step(kind, "2", **extra))
        gain = me().character.coins - coins
        check(f"{kind}, {words!r}: the second piece and no other", pack() == ["ordered"] and not standing() and (gain > 0) == (kind == "sell"), (pack(), gain))
        if kind == "sell":
            one = gain
start([ordered, own])
coins = me().character.coins
line(f"I sell the {X}", step("sell", target=smith.id))
line("1", GO)
check("...each sold at its own price", me().character.coins - coins > one > 0, (me().character.coins - coins, one))
start([dagger], stash=[loot, ordered])
line(f"I take the {X} out of the box", step("retrieve"))
line("2", GO)
check("retrieve: the second piece", [i.source for i in me().character.inventory] == ["", MARK] and [i.uid for i in me().stash] == ["loot"], pack())
start([loot, own, ordered])
for n in range(3):                               # (the ground holds what the lines above let fall too)
    me().character.inventory = [[loot, own, ordered][n].model_copy(deep=True)]
    store.save_player(me())
    line(f"I drop the {X}", step("drop"))
start([])
line(f"I pick up the {X}", step("pick_up"))
check("pick up: asked between the pieces lying here", standing() and standing()["question"].startswith("Which one: 1. "), standing())
want = [i for i, l in enumerate((standing() or {"data": {"labels": []}})["data"]["labels"]) if MARK in l]
line(f"{want[0] + 1}" if want else "1", GO)
check("...and that one is in the pack", [i.source for i in me().character.inventory] == [MARK], [i.source for i in me().character.inventory])
line(f"I pick up the {X}", step("pick_up"))
line("the last one", step("pick_up", "1", item=""))
check("...and another, by a line the reader read", len(pack()) == 2, pack())
meals = [good("hearty_meal", "m1", origin="wolf"), good("hearty_meal", "m2", origin="bear")]
M = items.display_name(meals[0])
for words in ("2", "eat the second"):
    start(meals)
    line(f"I eat the {M}", step("use", item=M))
    line(words, step("use", "2", item="second"))
    check(f"use, {words!r}: the second meal eaten", pack() == ["m1"], pack())
start([loot, own, loot.model_copy(update={"uid": "loot2"})])
line("I drop two plates", step("drop", item="plate", count=2))
line("1", GO)
check("how many were asked for stands with a plain answer", pack() == ["own"], pack())

# ---- spell books: their own shortcut asks, and passes the next line by while the question stands
import random
tomes = []
for uid, title in (("t1", "Rime"), ("t2", "Rime")):
    book = spells.make_codex(1, random.Random(len(tomes)), ("ice", "fire")[len(tomes)])
    tomes.append(book.model_copy(update={"uid": uid, "source": ("", MARK)[len(tomes)]}))
start(tomes)
took = []
real_codex = ws.read_codex
ws.read_codex = lambda item, text: took.append(item.uid)
line("I read the codex")
first = standing()
line("2", GO)
by_two = took[:]
start(tomes)
line("I read the codex")
line("study the second codex", {"kind": "use", "item": "codex", "which": "2"})
del ws.read_codex
check("a codex: asked, and the second read by '2' and by a line that names it", first and by_two == ["t2"] and took == ["t2", "t2"], (first, took))

# ---- whom it is for
heard = []
real_gift = custody_give.authorized
custody_give.authorized = lambda sc, said_, npc, *a: bool(heard.append((said_, npc.id))) or True
GIVE = (f"I give the {X} to the smith", step("give", target=smith.id))
for words, steps, whom, by in (("2", [GO], smith.id, GIVE[0]), ("give the second one", [step("give", "2")], smith.id, f"{GIVE[0]} give the second one"),
                               ("give him that second one", [step("give", "2", target=smith.id)], smith.id, GIVE[0]),
                               ("give him the second one", [step("give", "2", target=baker.id)], baker.id, f"{GIVE[0]} give him the second one"),
                               ("give the second one to the innkeeper", [step("give", "2")], smith.id, f"{GIVE[0]} give the second one to the innkeeper"),
                               ("give the second one to the baker", [step("give", "2")], baker.id, None),
                               ("give the second one to the baker", [step("give", "2", destination=baker.id)], baker.id, None),
                               ("give the second one to the baker", [step("give", "2", target=baker.id)], baker.id, None)):
    start([loot, ordered])
    line(*GIVE, here=[baker])
    heard.clear()
    line(words, *steps, here=[baker])
    check(f"a gift, {words!r} ({steps[0].get('target') or steps[0].get('destination') or 'nobody'} read): for {whom}, judged by the line that names them",
          heard and all(h == (by or words, whom) for h in heard), heard)
custody_give.authorized = real_gift
start([loot, ordered])
me().party = [dict(id="odly", name="Odly Garth", role="fighter", level=2, permanent=True, rank="F", bond=12, hp_frac=1.0, hp_at=ws.minutes, memories=[],
                   said=[], talk=[], blurb="", pronoun="she")]
me().party_mode = "with"
store.save_player(me())
H = (f"I give the {X} to Odly", step("give", target="hire:odly"))
for words, plan in (("2", GO), ("give the second one", step("give", "2")), ("give him the second one", step("give", "2", target="hire:odly")),
                    ("give Odly the second one", step("give", "2", target="hire:odly"))):
    start([loot, ordered])
    line(*H)
    said = line(words, plan)
    check(f"a hire, {words!r}: the second piece", pack() == ["loot"], (pack(), said))
me().party = []
store.save_player(me())


# ---- asked twice: the second answer is for whom, and how many, the line before it said
custody_give.authorized = lambda sc, said_, npc, *a: bool(heard.append((said_, npc.id))) or True
start([loot, ordered])
line(*GIVE, here=[baker])
line("give the third one to the baker", step("give", "3. not offered", target=baker.id), here=[baker])
heard.clear()
line("2", GO, here=[baker])
check("a gift asked about again for the baker goes to the baker, judged by the line that names them", heard and all(h == ("give the third one to the baker", baker.id) for h in heard), heard)
custody_give.authorized = real_gift
start([loot, ordered])
line(f"I sell the {X} to the smith", step("sell", target=smith.id), here=[baker])
line("sell the third one to the baker", step("sell", "3. not offered", target=baker.id), here=[baker])
check("a sale asked about again is the one the second line asked for", standing()["data"]["step"]["target"] == baker.id, standing())
other = smith.model_copy(deep=True, update={"id": "zz_buyer", "name": "Hale Orr", "role": "merchant", "epithet": "the merchant"})
store.save_npc(other)
start([loot, ordered])
line(f"I sell the {X} to {smith.name.split()[0]}", step("sell", target=smith.id), here=[other])
ws.partner = None
said = line("sell the second one to the innkeeper", step("sell", "2"), here=[other])
ws.present = [n for n in ws.present if n.id != other.id]
check("a sale read as for nobody, with two to buy: never the first one's by default", pack() == ["loot", "ordered"], (pack(), said, standing()))
start([loot, loot.model_copy(update={"uid": "loot2"}), ordered])
line("I drop two plates", step("drop", item="plate", count=2))
line("drop just one, the third one", step("drop", "3. not offered", item="plate"))
line("1", GO)
check("how many is the later line's", len(pack()) == 2, pack())
start([loot, ordered])
line(*DROP)
line("drop the first one and the third one", step("drop", "1"), step("drop", "1"))
check("one dropped and the other past the list: what is gone is not offered again", "loot" not in str((standing() or {"data": {"lots": []}})["data"]["lots"]), standing())
start([dagger], stash=[loot, ordered])
line(f"I take the {X} out of the box", step("retrieve"))
said = line("drop the third one", step("drop", "3. not offered"))
check("a piece in the box is not offered for a deed on the pack", not standing() and said == ["You aren't carrying that."], (said, standing()))
for words in ("for the third time, drop the made to order one", "drop the made to order one on the third step"):
    start([loot, ordered])
    line(*DROP)
    line(words, step("drop", "2"))
    check(f"{words!r}: a third that is no place in the list holds nothing back", pack() == ["loot"], pack())
start([loot, ordered, dagger, iron])
line(*DROP)
line("I drop the dagger", step("drop", "1", item="dagger"))
check("a thing named that could be either of two others: never one of those asked about", {"loot", "ordered"} <= set(pack()), pack())
check("two readings differ where a piece changes, whatever the deed", lot_reading.differ(*(MagicMock(actions=[MagicMock(kind=k, which=w, item="")]) for k, w in (("drop", "1"), ("discard", "2"))), Q2)
      and not lot_reading.differ(*(MagicMock(actions=[MagicMock(kind=k, which=w, item="")]) for k, w in (("drop", "1"), ("discard", "1"))), Q2))

# ---- a sale beside others: one card, nothing lost
sale = {"kind": "sell", "item": D, "count": 1, "target": smith.id}
SELL = (f"I sell the {X} to the smith", step("sell", target=smith.id))
TWO = (f"I sell the {I} for 90 copper to the smith and the {X} to the smith", {**sale, "item": I}, step("sell", target=smith.id))
for first, words, steps, card in ((SELL, "sell the dagger and the second one to the smith", [sale, step("sell", "2", target=smith.id)], ["dag", "ordered"]),
                                  (SELL, "sell the second one and the dagger to the smith", [step("sell", "2", target=smith.id), sale], ["ordered", "dag"]),
                                  (TWO, "2", [GO], ["iron", "ordered"]),
                                  (TWO, "sell the second one and the dagger to the smith", [step("sell", "2", target=smith.id), sale], ["iron", "ordered", "dag"]),
                                  (TWO, "sell the second one to the smith for 5 gold", [step("sell", "2", target=smith.id)], ["iron", "ordered"])):
    start([loot, ordered, dagger, iron])
    line(*first)
    line(words, *steps)
    check(f"after {first[0]!r}, {words!r}: one card with {card}, nothing moved", deals() == [card] and len(pack()) == 4, (deals(), pack()))

start([loot, ordered, dagger, iron])
line(*TWO)
line("sell the dagger and the third one to the smith", sale, step("sell", "3. not offered", target=smith.id))
line("2", GO)
check("asked again in the middle of a sale: the card keeps all of it", len(deals()) == 1 and {"iron", "ordered"} <= set(deals()[0]), deals())

# ---- a deed taken back, a piece gone, a save closed, another character, a fight
for words, plan in (("2", GO), ("drop the second one", step("drop", "2"))):
    start([loot, ordered])
    line(*DROP)
    real = ws.on_drop

    def boom(*a, **k):
        real(*a, **k)
        raise RuntimeError("the test's own fault")
    ws.on_drop = boom
    line(words, plan)
    del ws.on_drop
    check(f"{words!r}, the deed taken back: the piece and the question are as they were", pack() == ["loot", "ordered"] and standing(), (pack(), standing()))
    line(words, plan)
    check("...and the same line then does it", pack() == ["loot"], pack())
start([loot, ordered])
line(*DROP)
me().character.inventory = [i for i in me().character.inventory if i.uid != "ordered"]
store.save_player(me())
said = line("2", GO)
check("the piece gone by then: refused, and no other taken", pack() == ["loot"] and said == ["You aren't carrying that."], (pack(), said))
start([loot, ordered])
line(*DROP)
checked = [dict(s) for s in (step("drop", checks=["stealth"]),)]
start([loot, ordered])
line(f"I quietly drop the {X}.", *checked)
check("a check rolled when it asked is not rolled again", "checks" not in standing()["data"]["step"], standing()["data"]["step"])
ws = g.reopen(opening=False)
store = g.store
check("a save closed on the question still holds it", standing() and standing()["kind"] == "lot_which")
shown.clear()
ws.ask_again(standing())
check("...and it is shown again, numbered", [t for _, t in shown] == [ASKED], list(shown))
line("2", GO)
check("...and answered", pack() == ["loot"], pack())
start([loot, ordered])
line(*DROP)
first = ws.player
second = simlib.stood_beside(ws, "second")
store.save_player(second, second.character.id)
del ws.player_of
ws.player = second
who = ws.acting
mine = standing()
line("2", GO)
theirs = pack()
ws.player = store.load_player()
check("two characters: the one who was not asked answers nothing, and the other's question stands", who != ws.acting and mine is None
      and len(theirs) == 2 and standing(), (who, mine, theirs, standing()))
line("2", GO)
check("...until they answer it", pack() == ["loot"], pack())
start([loot, ordered])
line(*DROP)
ws.combat = MagicMock()
ws.take_fight_line = lambda text: True
with ws.operation("line", "2"):
    took, left = ws.take_line("2"), standing()             # asked inside: a stand-in fight is nothing the save can keep
ws.combat = None
del ws.take_fight_line
check("in a fight '2' is the fight's line: nothing dropped, the question gone", took and pack() == ["loot", "ordered"] and not left, (took, pack(), left))
start([loot, ordered])
line(*DROP)
ic = next(x for x in ws.INTERCEPT_TABLE if x.name != "spell_book" and not x.after)
setattr(ws, ic.method, lambda text, **k: True)
said = line("something a shortcut takes", GO)
delattr(ws, ic.method)
check("a line a shortcut takes lets the question go, and nothing is said of it", not standing() and not let_go(said) and not read(), (standing(), said, ic.name))
for words, plan, stands in (("I go north", GO, False), ("drop the second one", step("drop", "2"), True)):
    start([loot, ordered])
    line(*DROP)
    stub.plan = [plan]
    steps = ws.read_line(words)
    stub.plan = None
    check(f"read_line({words!r}): the same as the turn's own reading", bool(standing()) == stands and [bool(x._lot) for x in steps] == [stands], (standing(), steps))
from engine import mercy
real_row, mercy.here = mercy.here, lambda sc, who: {"zz": {"name": "the fallen man"}}
real_choices, mercy.custody_choices = mercy.custody_choices, lambda sc, who: {"fallen:zz": "the fallen man"}
real_label, mercy.label = mercy.label, lambda *a: "the fallen man"
tended = []
ws.tend_fallen = lambda intent, item, text: tended.append((intent.target, item.uid))
for words in ("2", "give them the second one"):
    start([loot, ordered])
    line(f"I give the {X} to the fallen man", step("give", target="fallen:zz"))
    line(words, step("give", "2"))
del ws.tend_fallen
mercy.here, mercy.custody_choices, mercy.label = real_row, real_choices, real_label
check("someone fallen: the second piece, by either way of saying it", tended == [("fallen:zz", "ordered")] * 2, tended)

# ---- the words
check("after_no and plain_no", questions.after_no("never mind, i go north") == "i go north" and questions.after_no("i go") == "" and questions.plain_no("No thanks.")
      and not questions.plain_no("no, drop it there") and not questions.plain_no("north"))
check("past_the_list: a place past the end and none inside it", all(questions.past_the_list(t, 2) for t in ("drop the third one", "sell number 3", "the 10th", "3"))
      and not any(questions.past_the_list(t, 2) for t in ("the second one", "drop the second one at the third house", "drop 5 plates", "the last one", "no")))
check("place_in_list: one alone is a place only where asked for", questions.place_in_list("one", 2) is None and questions.place_in_list("one", 2, bare_one=True) == 0
      and questions.place_in_list("the third", 2) == -1 and questions.place_in_list("the last one", 3) == 2 and questions.place_in_list("bronze", 2) is None)
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
