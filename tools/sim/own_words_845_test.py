"""(f845) Goods and coin move only on the line's own words (docs/design/42 step 1h, row H9; doc 46, "H7 as the owner approved it",
part 3).

Coin handed to someone with nothing to book it against (no ware paid for, no fee asked, no bribe) moves nothing and the game asks what
it is for, in one of the two approved wordings (data/rules/questions.yaml coin_lines, where a question's lines live), unless the line's own words call it a gift (one list
in data/rules/inventory.yaml). The answer: a gift word or a plain "nothing" gives it; a ware the person sells, a fee or a bribe goes down
the game's own road for it; anything else, and any deed, lets the question go with no coin moved. A key item given is shown, unless the
line's own words part with it (one list beside the gift words). The audit's second reading is read as the first was (the world's repairs,
then the compare, then it runs), and the audit's "no" stands where the second reading repeats a plan that takes the player's coin or
another's goods: nothing runs and the player is asked to put it another way.
Held: the deposit line and a second line of its kind at another person and sum; a tip and a gift said; "nothing, keep it", a deed, a
ware and a bribe at the question; a fee and a bribe as before; the badge shown and a line that parts with it; an ordinary thing given; a
repeated buy and a repeated theft stopped, a repeated talk run, a repeat that differs only by the repairs run as repaired (f887: in the
order read); a repair that throws is a fault, never the model's; both lists refused malformed; a second character's coin question
theirs (rule 8).
Round six: the answer to the coin question gives the coin only when every clause is a giving form whole or a filler (one leading no
allowed); any sentence that asks, any clause that is a no, any negation lets it go before the ware, fee and bribe roads, and the
bribe road never reads a take-back word; a stated purpose is paid by saying it is given. Every line of the third review's section a,
the second review's eighteen and forty fresh lines move nothing and roll no die.
Round five: the answer to the coin question moves coin only on a yes, a giving form (read before any no, never negated, never in a
clause of the speaker's own taking it back) or a stated purpose, and lets the question go on anything else (a battery of take-backs,
hesitations and questions moves nothing); a negation undoes a gift form; the audit compares what the engine resolves a taking to and
the first plan of a no that takes never runs; B acts on the target the reader named, a filled target only a hint; the step's own ware
before a mount or a house (the pony); a role-only key item goes to the one of that trade here; the house and the mount read for a
second character; of two land agents, the one named. Through the real turn where a line is played.
Round four: the gift list holds only forms that give in themselves; a key item is delivered to the one its own data names
with any verb of giving, job or no job, and shown, kept, to anyone else, whatever the words; a house is read only where one is sold,
after a named seller; the audit's no stands when the second reading keeps the taking, recorded repeated when it repeats.
Round two: a quest's item handed to the one the quest names is the delivery with any verb of giving ("hand", "give", "pass"), and shown,
kept, when handed to anyone else; a second character's own delivery read by their id (rule 8). The coin question and the sale's "who"
let go say a line that fits a question that is not yes or no, chosen by the question's kind in data (questions.yaml open_questions), as
the wait's are. One function chooses who sells the thing a purchase names (seller_of), for the haggle, the purchase and the stock alike:
the person a haggle says came down is the person the purchase is made with (a ware held in stock by one who does not stand first); a
named person who sells it is honoured; a named person who sells other things is refused, before any roll, with the purchase's own
refusal; of two who both sell it the first standing; a ware no one here sells is refused before any roll, at no cost; and run for a
second character the choice names the seller as they know them (rule 8), its price still the scene's own character's (price_of takes no
id: known).
Run: python tools/sim/own_words_845_test.py"""
import json
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
import config
from engine import actions, intent_audit as ia, inventory as inv, items, ledger, money, questions, refusals, regard, told
from llm.contracts import ActionIntent as A

bad = []
REPEATED_IN = lambda r: ia.REPEATED in (r.reason or "")


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


# ---------------------------------------------------------------- the approved line, word for word, and the two lists
LINES = ["Pay {name} {amount} for what?", "What's the {amount} for?"]
check("the coin question is the owner's two approved wordings, word for word, from data, beside the wait's own lines",
      (questions.Q.get("coin_lines") or {}).get("what_for") == LINES and "coin_for_what" not in told.T, questions.Q.get("coin_lines"))
from engine import data_check                                      # noqa: E402
_real_load = data_check._load
for what, broken in (("missing", {}), ("with a dash", {"what_for": ["Pay {name} {amount} " + chr(0x2014) + " for what?"]}),
                     ("without the sum", {"what_for": ["Pay {name} for what?"]})):
    data_check._load = lambda p, b=broken: {**_real_load(p), "coin_lines": b} if p.endswith("questions.yaml") else _real_load(p)
    check(f"...and refused at startup, checked as the wait's lines are, when {what}",
          any("coin_lines" in x for x in data_check.reader_number_problems()), what)
data_check._load = _real_load
check("...and the shipped lines pass that check", not any("coin_lines" in x for x in data_check.reader_number_problems()))
check("the gift list is in data and the shipped data has no problem; no list of parting words and no list of answers is left",
      inv.word_problems() == [] and "parting_words" not in inv.RULES and "gift_answers" not in inv.RULES
      and not hasattr(inv, "parts_with"), inv.word_problems())
if hasattr(inv, "word_problems"):
    import copy
    for what, mutate in (("the gift words missing", lambda d: d.pop("gift_words")),
                         ("a gift word that is no text", lambda d: d["gift_words"].append(3)),
                         ("an empty list", lambda d: d.__setitem__("gift_words", [])),
                         ("a gift word twice", lambda d: d["gift_words"].append(d["gift_words"][0])),
                         ("a dash in a gift word", lambda d: d["gift_words"].append("as a " + chr(0x2014) + " tip"))):
        d = copy.deepcopy(inv.RULES)
        mutate(d)
        check(f"the list is refused at startup when malformed: {what}", bool(inv.word_problems(d)), what)
HONEST = ["I hand him the coin, keep it safe for me until tomorrow.", "I give the farmer two silver to keep it quiet.",
          "I give the farmer two silver to keep them off my back.", "I give the farmer two silver for the tip of the spear he found.",
          "Here, two silver. No need to thank me, it is for the fence you mended.", "I give him five copper, nothing in this town is for free.",
          "I give the smith two silver, keep the change safe for me until I am back.", "Two silver for your trouble, and you never saw me.",
          "I lend him two silver, it is yours until the harvest.", "I hand her the coin, a tip on where the wolves den is worth it.",
          "Five copper for luck charms, if you have any.", "Two silver for nothing but your silence.",
          "I give her three silver, no need to rush the order.", "I lend him two silver, not as a gift.",
          "Two silver, as a loan and not as a gift.", "I put two silver down as a deposit, not in thanks."]
check("no line that holds coin back (a deposit, a loan, a bribe, a purpose) is a gift at once", not any(inv.gift_said(h) for h in HONEST),
      [h for h in HONEST if inv.gift_said(h)])
check("...and the startup check runs the list's check", "word_problems" in open(data_check.__file__, encoding="utf-8").read())

# ---------------------------------------------------------------- coin for nothing
g = simlib.campaign("own_words_845", cls="warrior", seed=845, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
c = ws.player.character
who = lambda role: next((n for n in ws.present if n.role == role), None)
smith, herbalist, hunter = who("smith"), who("herbalist"), who("hunter")
farmer = next(n for n in ws.present if n.role == "farmer")
shepherd = next((n for n in ws.present if n.role == "shepherd"), None) or next(n for n in ws.present if n.role == "farmer" and n is not farmer)
check("(Parth has a smith, a herbalist, a hunter, a farmer and a shepherd)", None not in (smith, herbalist, hunter, farmer, shepherd))
for n in ws.present:
    v = simlib.view(n)
    v.met, v.trust = True, 60
TALKED: list = []
real_talk = type(ws).on_talk
ws.on_talk = lambda intent, text: (TALKED.append((intent.target, intent.speech)), real_talk(ws, intent, text))[1]


def fresh(coins=money.to_smallest(gold=5)):
    global c
    c = ws.player.character                                         # the record as it is now: a turn saves and reloads it
    c.coins = coins
    store.save_player(ws.player_of(ws.acting))  # (c326) Start each example with the same saved and live purse.
    store.clear_question()
    ws.halted = False
    TALKED.clear()
    ledger.begin()


def give(npc, item, text, **more):
    k = len(shown)
    ws.on_give(A(kind="give", target=npc.id if npc else "", item=item, **more), text)
    return " ".join(t for _, t in shown[k:])


def asked():
    return store.load_question() or {}


def trust(npc):
    return regard.of(npc, ws.acting).trust


DEPOSIT = "Fair enough. Then keep the shield for me: take my seven silver as a deposit, set it aside with my name."
fresh()
coins, was = c.coins, trust(smith)
out = give(smith, "7 silver", DEPOSIT, count=7)
q = asked()
check("the deposit line moves nothing: the purse and the seller's trust as they were", c.coins == coins and trust(smith) == was,
      (c.coins, coins, trust(smith), was))
check("...and the game asks what the coin is for, in the acting character's question, through the turn's one question rule",
      q.get("kind") == "coin_for" and (q.get("data") or {}).get("actor") == ws.acting and ws.halted, q)
check("...in one of the approved wordings, the person as the character knows them and the sum as the game writes one",
      q.get("question") in [l.format(name=smith.label(ws.acting), amount="7 silver") for l in LINES]
      and any(t == q.get("question") for _, t in shown), (q.get("question"), shown[-3:]))
check("...and no gift is written: no Gift row, no 'Gave' line", "Gave" not in out and not any(r.get("kind") == "given" for r in ledger.this_turn()),
      (out, ledger.this_turn()))
check("a deed at the question lets it go by the turn's rule, and nothing moves", questions.lets_go(q, "I walk over to the well.", ws.acting)
      and ws.take_line("I walk over to the well.") is False and not asked() and c.coins == coins, (asked(), c.coins))

fresh()
coins = c.coins
out = give(farmer, "2 silver", "I give the farmer two silver as a tip.")
check("a line that calls it a tip gives it at once, with no question", c.coins == coins - 200 and not asked() and "Gave" in out, (c.coins, asked(), out))
fresh()
coins = c.coins
give(shepherd, "5 copper", "I hand the shepherd five copper as a gift for the little ones.")
check("...and one that calls it a gift", c.coins == coins - 5 and not asked(), (c.coins, asked()))

fresh()
coins, was = c.coins, trust(farmer)
give(farmer, "5 copper", "I give him five copper.")
check("a plain 'I give him five copper' is asked once (give alone does not make coin a gift)", asked().get("kind") == "coin_for" and c.coins == coins,
      asked())
check("'nothing, keep it' at the question gives it, as the step would have", ws.take_line("nothing, keep it") is True and c.coins == coins - 5
      and not asked() and trust(farmer) >= was, (c.coins, coins, asked()))
fresh()
coins = c.coins
give(farmer, "5 copper", "I give him five copper.")
check("...and 'No reason.' gives it: a giving form, read before the no it opens on", ws.take_line("No reason.") is True
      and c.coins == coins - 5 and not asked(), c.coins)
fresh()
coins = c.coins
give(farmer, "5 copper", "I give him five copper.")
k = len(shown)
check("...and a no ('Never mind.') takes it back: the question let go, no coin moved",
      ws.take_line("Never mind.") is False and not asked() and c.coins == coins, (asked(), c.coins))
LET = [t for _, t in shown[k:] if t in questions.Q["dropped"]]
check("...said in one let-go line that fits a question that is not yes or no (questions.yaml dropped_open), as the wait's are",
      len(LET) == 1 and LET[0] in questions.Q["dropped_open"], LET)
OPEN = questions.Q.get("open_questions") or []
check("what kind of question it is decides the let-go line, once, in data: the coin question, the sale's who and the wait's are open, "
      "the yes-or-no ones are not", {"coin_for", "sale_buyer", "wait_hours", "wait_long"} <= set(OPEN)
      and not {"discard", "give_wanted", "enchant", "allocate"} & set(OPEN), OPEN)
lets = []
for _ in range(6):
    fresh()
    give(farmer, "5 copper", "I give him five copper.")
    k = len(shown)
    ws.take_line("Forget it.")
    lets += [t for _, t in shown[k:] if t in questions.Q["dropped"]]
check("...six coin questions let go in a row: every line said is one of the open ones", len(lets) == 6
      and all(t in questions.Q["dropped_open"] for t in lets), lets)
PURPOSES = [("farmer", "2 silver", "I pay the farmer two silver for the directions.", "Keep it."),
            ("farmer", "1 silver", "I give the farmer a silver for what he knows about the wolves.", "Keep it."),
            ("farmer", "3 silver", "I pay back the farmer the three silver I owe him.", "Keep it."),
            ("farmer", "1 copper", "I toss the farmer a copper for his help.", "Keep it."),
            ("farmer", "5 copper", "I pay the farmer the toll, five copper.", "Keep it."),
            ("farmer", "5 silver", "I pay the farmer his share of the bounty, five silver.", "Keep it."),
            ("smith", "1 gold", "I pay the smith a gold for the repair she did yesterday.", "Keep it."),
            ("land_agent", "5 silver", "I give the land agent five silver for his time.", "Keep it."),
            ("farmer", "2 silver", "I hand the farmer two silver for keeping an eye on my horse.", "Keep it."),
            ("shepherd", "3 copper", "I give the shepherd three copper for the stew.", "Keep it."),
            ("farmer", "3 silver", "I wager three silver with the farmer that I can hit the post.", "Keep it."),
            ("smith", "7 silver", "Take my seven silver as a deposit on the shield.", "Keep it."),
            ("farmer", "5 copper", "I give him five copper.", "Nothing, keep it.")]
for who_, sum_, said_, answer_ in PURPOSES:
    npc_ = next(n for n in ws.present if n.role == who_)
    fresh()
    coins = c.coins
    amount_ = ws.coin_amount(sum_)
    give(npc_, sum_, said_)
    first_ = asked().get("kind") == "coin_for" and c.coins == coins
    took_ = ws.take_line(answer_)
    check(f"a stated purpose no road books is paid in two lines by saying it is given: {said_!r}, asked, then {answer_!r}: once",
          first_ and took_ is True and c.coins == coins - amount_ and not asked(), (first_, took_, coins - c.coins, amount_, asked()))
store.clear_question()
ws.ask_next("sale_buyer", "Who to, then?", actor=ws.acting, uid="none", count=1, buyers=[], text="I sell it.")
k = len(shown)
ws.halted = False
check("the sale's 'who' let go by a line that names no one says an open line too", ws.take_line("What a fine day it is.") is False
      and [t for _, t in shown[k:] if t in questions.Q["dropped"]][:1] and all(t in questions.Q["dropped_open"] for _, t in shown[k:]
                                                                              if t in questions.Q["dropped"]), shown[k:])
if hasattr(questions, "open_problems"):
    check("the list of open questions is refused at startup when it names a kind the scene does not ask",
          bool(questions.open_problems({**questions.Q, "open_questions": ["no_such_kind"]})))
else:
    check("the list of open questions is checked at startup", False, "no questions.open_problems")

fresh()
coins = c.coins
give(herbalist, "2 silver", "I hand the herbalist two silver.")
check("(two silver to the herbalist names no ware and meets no price: asked)", asked().get("kind") == "coin_for", asked())
draughts = sum(1 for i in ws.pack if i.good == "healing_draught")
ws.take_line("for a healing draught")
check("an answer naming a ware the person sells goes to the sale: a draught bought at its price", c.coins < coins
      and sum(1 for i in ws.pack if i.good == "healing_draught") == draughts + 1 and not asked(), (coins - c.coins, asked()))

guard_like = smith
fresh()
coins = c.coins
give(guard_like, "2 silver", "I give the smith two silver.")
BRIBED: list = []
real_bribe = type(ws).offer_bribe
ws.offer_bribe = lambda intent, text, npc, amount: BRIBED.append((npc.id, amount))
ws.take_line("so she will look the other way tonight")
check("an answer that makes it a bribe goes down the bribe's road", BRIBED == [(smith.id, 200)] and not asked(), (BRIBED, asked()))
BRIBED.clear()
fresh()
give(smith, "2 silver", "I offer the smith two silver to look the other way.")
check("a bribe in the line runs as before, with no question", BRIBED == [(smith.id, 200)] and not asked(), (BRIBED, asked()))
ws.offer_bribe = lambda intent, text, npc, amount: real_bribe(ws, intent, text, npc, amount)

fresh()
coins = c.coins
give(shepherd, "3 copper", "I press three copper into the shepherd's palm.")
q = asked()
check("a second kind of line, another person and another sum, is asked the same way", q.get("kind") == "coin_for" and c.coins == coins
      and q.get("question") in [l.format(name=shepherd.label(ws.acting), amount="3 copper") for l in LINES], q)
store.clear_question()

# ---------------------------------------------------------------- a fee, as before (the clerk's joining fee)
from npc.models import NPC                                         # noqa: E402
clerk = NPC(id="clerk_845", name="Odile Marsh", people="human", role="guild_clerk", location="parth", traits=[])
store.save_npc(clerk)
ws.present = list(ws.present) + [clerk]
JOINED: list = []
ws.on_join_guild = lambda intent, text: JOINED.append(intent.target)
ws.player.guild_rank = ""
fresh()
fee = ws.joining_fee_of(clerk)[0]
give(clerk, money.words(fee), f"I hand the clerk {money.words(fee)} for the joining fee.")
check("a fee runs as before: coin for the clerk's fee joins, with no question", JOINED == [clerk.id] and not asked(), (JOINED, asked()))
ws.present = [n for n in ws.present if n is not clerk]
del ws.on_join_guild

# ---------------------------------------------------------------- a key item is shown, not given, unless the line parts with it
from core.models import KeyItem


def badge():
    c.key_items = [k for k in c.key_items if k.id != "guild_badge"] + [KeyItem(id="guild_badge", name="guild badge", description="a rank F badge")]


fresh()
badge()
out = give(farmer, "guild badge", "Here is my guild badge.")
check("'Here is my guild badge.' shows it: the character still holds it", any(k.id == "guild_badge" for k in c.key_items), c.key_items)
check("...and the one shown it is told it was shown, not handed over", any("[They show you guild badge" in s for _, s in TALKED)
      and "Handed over" not in out, (TALKED, out))
for said_ in ("I hand over my guild badge for good. It's yours.", "I will not give it up.", "Do not keep it, I need it.",
              "I give the farmer a look at my badge.", "I hand over the badge for her to read.",
              "It is yours to read but I will need it back.", "Keep an eye on it while I look around."):
    fresh()
    badge()
    out = give(farmer, "guild badge", said_)
    check(f"a key item given to someone it is not meant for is shown and kept, whatever the words: {said_!r}",
          any(k.id == "guild_badge" for k in c.key_items) and "Delivered" not in out, (c.key_items, out))
fresh()
ws.to_pack(inv.make_good("trail_ration", 1))
n_ration = sum(i.quantity for i in ws.pack if i.good == "trail_ration")
ws.partner = farmer
stub.gift_addressee = ""
give(farmer, "trail ration", "Here, have this trail ration.")
check("an ordinary thing given is given as before", sum(i.quantity for i in ws.pack if i.good == "trail_ration") == n_ration - 1, ws.pack)


# ---------------------------------------------------------------- a quest's item handed to the one the quest names is the delivery
def letter_job(rec=None, to=None):
    """A delivery job of this record's for this very letter, to `to` by id (the quest's own data), and the letter held."""
    rec, to = rec or ws.player, to or farmer
    q = {"id": "q845", "kind": "deliver", "title": "Deliver the sealed letter", "guild": False, "progress": 0, "count": 1, "to_id": to.id,
         "to_name": to.name, "to_role": "farmer", "item": "sealed letter", "issuer": "", "issuer_name": "Odile Marsh"}
    rec.quests = [x for x in rec.quests if x.get("id") != "q845"] + [q]
    key = KeyItem(id="quest_q845", name="sealed letter", description="a letter sealed in red wax", kind="quest", source="Odile Marsh",
                  for_whom="the farmer")
    rec.character.key_items = [k for k in rec.character.key_items if k.id != "quest_q845"] + [key]
    return q, key


for verb, said in (("hand", "I hand the farmer the sealed letter."), ("give", "I give the farmer the sealed letter."),
                   ("pass", "I pass the sealed letter to the farmer."), ("return", "I return the sealed letter to the farmer."),
                   ("hand back", "I hand the sealed letter back to the farmer.")):
    fresh()
    q, key = letter_job()
    out = give(farmer, "sealed letter", said)
    check(f"'{verb}': the letter handed to the one the quest names is the delivery: the letter gone and the job delivered",
          not any(k.id == key.id for k in c.key_items) and q["progress"] == 1 and "Delivered" in out, (c.key_items, q["progress"], out))
fresh()
q, key = letter_job()
out = give(shepherd, "sealed letter", "I hand the shepherd the sealed letter.")
check("the same letter handed to someone the quest does not name is shown, and kept", any(k.id == key.id for k in c.key_items)
      and q["progress"] == 0 and "Handed over" not in out and any("[They show you sealed letter" in sp for _, sp in TALKED), (out, TALKED))
ws.player.quests = [x for x in ws.player.quests if x.get("id") != "q845"]
for verb, said in (("hand", "I hand the farmer the old ledger."), ("give", "I give the farmer the old ledger."),
                   ("pass", "I pass the old ledger to the farmer."), ("return", "I return the old ledger to the farmer."),
                   ("hand back", "I hand the old ledger back to the farmer.")):
    fresh()
    c.key_items = [k for k in c.key_items if k.id != "old_ledger"] + [KeyItem(id="old_ledger", name="old ledger", kind="quest",
                                                                             source="the miller", for_whom=farmer.name)]
    out = give(farmer, "old ledger", said)
    check(f"'{verb}': an item whose own data names this very person, with no job, is delivered", not any(k.id == "old_ledger" for k in c.key_items)
          and "Delivered" in out, (c.key_items, out))
fresh()
c.key_items = [k for k in c.key_items if k.id != "old_ledger"] + [KeyItem(id="old_ledger", name="old ledger", kind="quest",
                                                                         source="the miller", for_whom=farmer.name)]
out = give(shepherd, "old ledger", "I hand the shepherd the old ledger.")
check("...and to anyone else it is shown, and kept", any(k.id == "old_ledger" for k in c.key_items) and "Delivered" not in out, out)
c.key_items = [k for k in c.key_items if k.id != "old_ledger"]
other = simlib.stood_beside(ws, "vessa")
q2, key2 = letter_job(other)
key2.for_whom = ""                                                 # the job alone names the farmer (to_id)
ws.player.quests = [x for x in ws.player.quests if x.get("id") != "q845"]       # the scene's own holds the like letter, with no job for it
key = next(k for k in c.key_items if k.id == "quest_q845") if any(k.id == "quest_q845" for k in c.key_items) else letter_job()[1]
ws.player.quests = [x for x in ws.player.quests if x.get("id") != "q845"]
key.for_whom = ""
mine_before = store.load_player().model_dump_json()
ok = hasattr(ws, "delivers")
check("rule 8: a second character's own job names the farmer: handing them the letter is the second's delivery, read by their id",
      ok and ws.delivers("vessa", farmer, key2), "no delivers" if not ok else other.quests)
check("...while the scene's own character, holding the like letter and no job for it, would only show it; neither record changed",
      ok and not ws.delivers(ws.acting, farmer, key) and q2["progress"] == 0 and store.load_player().model_dump_json() == mine_before
      and any(k.id == key.id for k in c.key_items))
del ws.player_of
c.key_items = [k for k in c.key_items if k.id != "quest_q845"]

# ---------------------------------------------------------------- rule 8: a second character's coin for nothing
other = simlib.stood_beside(ws, "vessa")
other.character.coins = money.to_smallest(silver=9)
mine_before = (c.coins, store.load_player().model_dump_json())
simlib.view(farmer, "vessa").name_known = True
check("(the second knows the farmer by name, the scene's own does not)", farmer.label("vessa") != farmer.label(ws.acting), farmer.label("vessa"))
store.clear_question()
store.meta.turn += store.meta.turn % 2                             # the wording that names the person (told.say draws by the turn)
ok = hasattr(ws, "ask_coin_for")
if ok:
    ws.ask_coin_for("vessa", farmer, 300, A(kind="give", target=farmer.id, item="3 silver"), "I give her three silver.")
q = asked()
check("run for the second character, the question is theirs: their id on it, named as THEY know the person",
      ok and (q.get("data") or {}).get("actor") == "vessa" and farmer.name in (q.get("question") or "")
      and farmer.label(ws.acting) not in (q.get("question") or ""), q)
check("...the second's purse is as it was, and the scene's own character's purse and saved record are untouched",
      other.character.coins == money.to_smallest(silver=9) and (c.coins, store.load_player().model_dump_json()) == mine_before)
taken = ws.take_line("nothing, keep it") if q else None
check("...and the scene's own character answering it books nothing for either: it is not theirs to answer",
      taken is not True and other.character.coins == money.to_smallest(silver=9) and c.coins == mine_before[0], (taken, other.character.coins, c.coins))
store.clear_question()
other.character.coins = 100
if ok:
    k = len(shown)
    ws.ask_coin_for("vessa", farmer, 300, A(kind="give", target=farmer.id, item="3 silver"), "I give her three silver.")
check("...and what it reads is the second's purse: three silver they do not have is refused, though the scene's own has it",
      not asked() and ok and any("1 silver" in t for _, t in shown[k:]) and c.coins >= 300, shown[-2:] if ok else "no ask_coin_for")
del ws.player_of
store.clear_question()

# ---------------------------------------------------------------- the audit's no stands on a repeated plan that takes coin or goods
PLANS: list = []
ASKED: dict = {"clarify": []}
VERDICT = [True]
real_plan = stub.a_ActionPlan
stub.a_ActionPlan = lambda u, k: {"actions": PLANS.pop(0)} if PLANS else real_plan(u, k)
stub.a_AuditVerdict = lambda u, k: {"matches": VERDICT[0], "reason": "it matches" if VERDICT[0] else "the plan does something else"}
stub.a_AuditMeaning = lambda u, k: {"meaning": "They want to do what they said."}
stub.a_Clarify = lambda u, k: ASKED["clarify"].append(u) or {"line": "", "speaker": "narrator"}
config.AUDIT_ENABLED = True
config.TURN_LOG_PATH = str(simlib.saves_path("own_words_845", "turns.jsonl"))


def row_of(text):
    rows = [json.loads(l) for l in open(config.TURN_LOG_PATH, encoding="utf-8")]
    return next((r for r in reversed(rows) if r.get("text") == text and r.get("handled_by") == "interpret"), {})


def line(text, first, reread=None, matches=False):
    PLANS[:] = [first] + ([reread] if reread is not None else [])
    VERDICT[0] = matches
    ws.pending_clarify = None
    store.clear_question()
    ASKED["clarify"].clear()
    n_ref = len(refusals.SESSION)
    before = {"coins": ws.player.character.coins, "minutes": ws.minutes, "turn": store.meta.turn, "pack": [i.model_dump_json() for i in ws.pack]}
    ws.turn(text)
    PLANS[:] = []
    r = row_of(text)
    return {"row": r, "ran": list(getattr(ws, "ran", []) or []), "coins": ws.player.character.coins - before["coins"], "minutes": ws.minutes - before["minutes"],
            "turned": store.meta.turn - before["turn"], "pack": [i.model_dump_json() for i in ws.pack] == before["pack"],
            "refused": refusals.SESSION[n_ref:], "why": [l for u in ASKED["clarify"] for l in u.splitlines() if l.startswith("WHY IT COULD")]}


MACHINERY = ("buy", "steal", "plan", "repair", "second reading", "repeat")


def stood_no(got) -> bool:
    """(f845) Nothing ran, nothing moved, the turn is not counted, and the player is asked on the audit_failed road."""
    return (got["row"].get("audit") == "failed" and ia.NO_STANDS in (got["row"].get("reason") or "") and not got["ran"]
            and got["coins"] == 0 and got["pack"] and got["minutes"] == 0 and got["turned"] == 0
            and [r["kind"] for r in got["refused"]] == ["audit_failed"])


from scenes import audit_actions                                   # noqa: E402
fresh()
RUNNER = "I walk up to the herbalist. \"Two healing draughts for the steward's sick page. He pays on delivery, I'm only the runner.\""
BUY2 = [{"kind": "talk", "target": herbalist.id, "speech": "Two healing draughts for the steward's sick page. He pays on delivery, I'm only the runner."},
        {"kind": "buy", "target": herbalist.id, "ware": "healing_draught", "count": 2}]
got = line(RUNNER, BUY2, BUY2) if hasattr(ia, "NO_STANDS") else {"row": {}, "ran": ["?"], "coins": 0, "pack": True, "minutes": 0, "turned": 0, "refused": [], "why": []}
check("a repeated 'no' on a plan that buys fails the reading: nothing runs, no coin moves, the turn is not counted", stood_no(got),
      {k: got[k] for k in ("ran", "coins", "minutes", "turned", "refused")} | {"audit": got["row"].get("audit"), "reason": got["row"].get("reason")})
check("...the record says the audit said no and the second reading repeated a plan that takes coin or goods, and names the step",
      "buy" in (got["row"].get("reason") or "") and got["row"].get("verdict") == "the plan does something else", got["row"].get("reason"))
check("...the clarify call is asked on the audit_unsure road's own sentence: no verdict, no kind's name, no machinery",
      got["why"] == [f"WHY IT COULD NOT BE ACTED ON: {audit_actions.UNSURE_WHY}"] and not any(w in got["why"][0].lower() for w in MACHINERY),
      got["why"])
WRENCH = "I take the kettle, borrow the smith's hammer, and hammer out the dent."
STEAL = [{"kind": "steal", "target": smith.id, "item": "hammer", "summary": "taking the smith's hammer"},
         {"kind": "other", "summary": "hammering out the dent in the kettle"}]
got = line(WRENCH, STEAL, STEAL)
check("...and on one that steals", stood_no(got) and "steal" in (got["row"].get("reason") or ""),
      {k: got[k] for k in ("ran", "coins", "refused")} | {"audit": got["row"].get("audit"), "reason": got["row"].get("reason")})
TALK = "\"Smith, what do you make of the wolves this season?\" I ask, and wait for her answer."
TALKS = [{"kind": "talk", "target": smith.id, "speech": "Smith, what do you make of the wolves this season?"}, {"kind": "wait", "wait_minutes": 10}]
got = line(TALK, TALKS, TALKS)
check("a repeated 'no' on a talk runs, and the record says the second reading repeated the first",
      got["row"].get("audit") == "repeated" and got["ran"] == ["talk", "wait"], (got["row"].get("audit"), got["ran"], got["row"].get("reason")))
DRAUGHT = "\"Good morning to you.\" I buy a healing draught from the herbalist."
BUYS = [{"kind": "talk", "target": herbalist.id, "speech": "Good morning to you."},
        {"kind": "buy", "target": herbalist.id, "ware": "healing_draught"}]
agreeing = stub.a_AuditVerdict
del stub.a_AuditVerdict                                             # the stand-in's own answer: its schema's default, a no
fresh()
got = line(DRAUGHT, BUYS, BUYS)
check("on the stand-in's own default (its compare says no, the second reading repeats), a line that buys is asked back through the "
      "turn and nothing is paid (why older tests set their stand-in to agree)", stood_no(got) and "buy" in (got["row"].get("reason") or ""),
      {k: got[k] for k in ("ran", "coins", "refused")} | {"audit": got["row"].get("audit")})
stub.a_AuditVerdict = agreeing
fresh()
got = line(DRAUGHT, BUYS, BUYS, matches=True)
check("...and with the compare agreeing, the same line buys", got["coins"] < 0 and "buy" in got["ran"] and not got["refused"],
      {k: got[k] for k in ("ran", "coins", "refused")} | {"audit": got["row"].get("audit")})

fresh()
hide_ = items.make_raw(next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide"))
ws.to_pack(hide_)
SELL = "\"I've a hide here, fresh from the Greywood,\" I tell the hunter, and I sell him the hide."
FIRST = [{"kind": "talk", "target": hunter.id, "speech": "I've a hide here, fresh from the Greywood,"},
         {"kind": "sell", "target": hunter.id, "item": hide_.name}]
TALKED.clear()
got = line(SELL, FIRST, FIRST)
final = got["row"].get("final") or []
check("a second reading that differs only by what the repairs do is recorded as repeated, and the repaired plan runs as read (f887): "
      "the words to the hunter as repaired, then the sale, the hide gone and paid for",
      got["row"].get("audit") == "repeated" and got["ran"] == ["talk", "sell"] and [s.get("kind") for s in final] == ["talk", "sell"]
      and TALKED[:1] == [(hunter.id, final[0].get("speech"))] and final[0].get("speech") != FIRST[0]["speech"]
      and got["coins"] > 0 and not got["pack"], (got["row"].get("audit"), got["ran"], final, TALKED, got["coins"], got["pack"]))
reps = got["row"].get("repairs") or []
check("...the turn row keeps the first reading's repairs and the second reading's, told apart",
      any(r.get("rule") == "scrub_markup" and not r.get("reading") for r in reps)          # (f887) deal_then_word is gone; scrub_markup acts on both
      and any(r.get("rule") == "scrub_markup" and r.get("reading") == 2 for r in reps), reps)

calls = [0]
real_repair = type(ws).repair


def boom(text, plan):
    calls[0] += 1
    if calls[0] == 2:
        raise KeyError("a repair's own fault")
    return real_repair(ws, text, plan)


ws.repair = boom
fresh()
n_ref = len(refusals.SESSION)
PLANS[:] = [TALKS, TALKS]
VERDICT[0] = False
ws.last_crash = False
ws.turn(TALK)
del ws.repair
check("a repair of the second reading that throws is a fault of the game's (the crash log), never the model's: no unsure, no question",
      getattr(ws, "last_crash", False) and not any(r["kind"] in ("audit_unsure", "audit_failed") for r in refusals.SESSION[n_ref:])
      and row_of(TALK).get("audit") != "unsure", (getattr(ws, "last_crash", None), refusals.SESSION[n_ref:]))

stub.a_ActionPlan = real_plan

sit = ia.Situation(present={"clerk1": "the clerk", "guard1": "the guard"}, abilities={}, place="Hall")


class Ask:
    def __init__(self, proposals):
        self.proposals = list(proposals)

    def meaning(self, t, s):
        return "They want two trail rations from the clerk."

    def compare(self, t, m, d, r):
        return False, "the plan does something else"

    def propose(self, t, h):
        return self.proposals.pop(0) if self.proposals else []


RATIONS = "\"Two rations, please,\" I tell the clerk, and I buy two trail rations from her."
TALK_ = A(kind="talk", target="clerk1", speech="Two rations, please.")
BUY_ = A(kind="buy", target="clerk1", ware="trail_ration", count=2)
for what, second in (("the speech trimmed", [A(kind="talk", target="clerk1", speech="Two rations"), BUY_]),
                     ("the order swapped", [BUY_, TALK_]),
                     ("a padded step of its own, which f707 drops", [TALK_, BUY_, A(kind="other", summary="juggles three burning torches")])):
    r = ia.audit(RATIONS, [TALK_, BUY_], sit, Ask([second]))
    check(f"a near repeat ({what}) keeps the taking the compare refused: the reading fails and nothing runs",
          r.status == "failed" and r.reason.startswith(ia.NO_STANDS) and "buy" in r.reason, (r.status, r.reason))
for what, second in (("another ware", [TALK_, A(kind="buy", target="clerk1", ware="bandage", count=2)]),
                     ("another count", [TALK_, A(kind="buy", target="clerk1", ware="trail_ration", count=1)]),
                     ("the taking gone", [TALK_])):
    r = ia.audit(RATIONS, [TALK_, BUY_], sit, Ask([second]))
    check(f"a real change of the taking ({what}) runs as changed", r.status == "changed" and len(r.plan) == len(second), (r.status, r.reason))
WAITS = [A(kind="talk", target="guard1", speech="Quiet night."), A(kind="wait", wait_minutes=10)]
r = ia.audit("\"Quiet night,\" I tell the guard, and wait ten minutes.", WAITS, sit,
             Ask([[*WAITS, A(kind="other", summary="juggles three burning torches")]]))
check("a repeat after f707's drop, of a plan that takes nothing, is recorded repeated, never unchanged: the compare said no",
      r.status == "repeated" and REPEATED_IN(r), (r.status, r.reason))
check("TAKES is declared on the action table, checked at startup: buy, commission, join_guild, gamble, train and haggle take coin, "
      "steal takes goods",
      ia.TAKES == {"buy", "commission", "join_guild", "steal", "gamble", "train", "haggle"} and actions.BY_KIND["steal"].takes == "goods"
      and not any("takes" in p for p in actions.problems(type(ws), __import__("scenes.world_prompts", fromlist=["x"]).INTERPRET_SYSTEM)),
      sorted(ia.TAKES))

# ---------------------------------------------------------------- the haggle and the purchase take one seller
config.AUDIT_ENABLED = False
g.close()


def market(where):
    global g, ws, store, c
    g = simlib.campaign(f"own_words_845_{where}", cls="warrior", seed=845, minutes=1500, location=where)
    ws, store = g.scene, g.store
    ws.enter(where)
    c = ws.player.character
    c.coins = money.to_smallest(gold=20)
    for n in ws.present:
        v = simlib.view(n)
        v.met, v.trust = True, 60
    ws.resolve = lambda check, npc=None, **k: (ROLLED.append(npc.id if npc is not None else ""), "success")[1]
    ws.buy_stock_item = lambda npc, item, price, text="", quiet=False: BOUGHT.append((npc.id, item.name)) or True
    ws.buy_ware = lambda seller, ware, text="", quiet=False, count=1: BOUGHT.append((seller.id, ware.id)) or True


ROLLED: list = []
BOUGHT: list = []


def deal(kind, ware, target=None, text=""):
    """A haggle or a purchase, run: who was rolled against, who the haggle said came down, who sold, what was refused, and its cost."""
    ROLLED.clear()
    BOUGHT.clear()
    store.clear_question()
    ws.halted = False
    k, n_ref = len(shown), len(refusals.SESSION)
    t0, coins = ws.minutes, c.coins
    trust = {n.id: regard.of(n, ws.acting).trust for n in ws.present}
    getattr(ws, f"on_{kind}")(A(kind=kind, target=target.id if target is not None else "", ware=ware), text or f"I {kind} for the {ware}.")
    said = [t for _, t in shown[k:]]
    return {"rolled": list(ROLLED), "bought": [b[0] for b in BOUGHT], "came": [n.id for n in ws.present if any(
            f"{n.label(ws.acting)} comes down" in t for t in said)], "refused": [r["why"] for r in refusals.SESSION[n_ref:]],
            "said": said, "free": ws.minutes == t0 and c.coins == coins and trust == {n.id: regard.of(n, ws.acting).trust for n in ws.present}}


market("parth")
role = lambda r: next(n for n in ws.present if n.role == r)
smith, herbalist, hunter = role("smith"), role("herbalist"), role("hunter")
gear = lambda n: [i.name for m, i, _ in ws.stock_here() if m.id == n.id]
boots, mail = next(x for x in gear(hunter) if "boots" in x or "wraps" in x), next(x for x in gear(smith) if "mail" in x or "gauntlets" in x)
ws.present = [smith] + [n for n in ws.present if n is not smith]               # the smith stands first: 2.15 had the hunter first
got = deal("haggle", boots)
check(f"a haggle for the hunter's {boots}, the smith standing first: the hunter is the one rolled against, said to come down, and sold by",
      got["rolled"] == [hunter.id] and got["came"] == [hunter.id] and got["bought"] == [hunter.id], got)
ws.present = [hunter] + [n for n in ws.present if n is not hunter]
got = deal("haggle", mail)
check(f"...and 2.15's own case: the smith's {mail}, the hunter standing first: the smith, all three", got["rolled"] == [smith.id]
      and got["came"] == [smith.id] and got["bought"] == [smith.id], got)
got = deal("haggle", mail, smith)
check("a named person who sells it is honoured, the haggle and the purchase alike", got["rolled"] == [smith.id] and got["came"] == [smith.id]
      and got["bought"] == [smith.id], got)
got = deal("buy", boots, hunter)
check("...and a purchase from stock naming the one who holds it", got["bought"] == [hunter.id], got)
bought = deal("buy", mail, hunter)
haggled = deal("haggle", mail, hunter)
check("a named person who sells other things: the purchase is refused, nothing bought from anyone, with what they sell",
      not bought["bought"] and bought["refused"] and hunter.label(ws.acting) in bought["refused"][0] and boots in bought["refused"][0], bought)
check("...and the haggle is refused the same, before any roll and at no cost", not haggled["rolled"] and not haggled["bought"] and haggled["free"]
      and haggled["refused"] == bought["refused"], haggled)
bought = deal("buy", "bandage", smith)
haggled = deal("haggle", "bandage", smith)
check("...a listed ware too (the herbalist's bandage asked of the smith): refused alike, the haggle before its roll", not bought["bought"]
      and not haggled["rolled"] and haggled["free"] and haggled["refused"] == bought["refused"] and bought["refused"], (bought, haggled))
bought = deal("buy", "longbow")
haggled = deal("haggle", "longbow")
check("a ware no one here sells: the haggle is refused before any roll, at no cost, with the purchase's own refusal", not haggled["rolled"]
      and haggled["free"] and not haggled["bought"] and haggled["refused"] == bought["refused"] and bought["refused"], (bought, haggled))

agent = role("land_agent")
got = deal("haggle", "house", text="I haggle with the land agent over a house.")
check("Parth sells no house: a haggle over one, the land agent standing here, is refused before any roll with the purchase's own line",
      not got["rolled"] and got["free"] and got["refused"] and "No houses are for sale here" in got["refused"][0], got)
got = deal("haggle", "arrows", hunter, text="I haggle with the hunter over a lot of arrows.")
check("'a lot of arrows' asked of the hunter: never the land agent; the hunter, who sells other things, is the one named (B)",
      agent.id not in got["rolled"] and not got["came"] and got["refused"] and hunter.label(ws.acting) in got["refused"][0], got)
got = deal("haggle", "healing draught", herbalist, text="I haggle with the herbalist for a healing draught to take home.")
check("'a healing draught to take home' asked of the herbalist: rolled against the herbalist, who comes down and sells it",
      got["rolled"] == [herbalist.id] and got["came"] == [herbalist.id] and got["bought"] == [herbalist.id], got)
got = deal("haggle", "horse", text="I haggle for a horse.")
check("a mount has no person who sells it (the stable does): a haggle for one is refused before any roll, at no cost",
      not got["rolled"] and got["free"] and got["refused"] and not got["bought"], got)
ws.player.guild_rank = "C"                                         # the scene's own has the guild's shop discount, the second has none
other = simlib.stood_beside(ws, "vessa", guild_rank="")
simlib.view(hunter, "vessa").name_known = True
mine_before = store.load_player().model_dump_json()
ok = hasattr(ws, "seller_of")
theirs = ws.seller_of("vessa", "", hunter.id, mail) if ok else None
check("rule 8: run for a second character, a named person who sells other things is refused in the words THEY know them by",
      ok and theirs.npc is None and theirs.why.startswith(f"{hunter.name} sells") and hunter.label(ws.acting) != hunter.name, theirs)
theirs = ws.seller_of("vessa", "", "", boots) if ok else None
mine = ws.seller_of(ws.acting, "", "", boots) if ok else None
check("...the seller chosen for them is the one who sells it, and the scene's own record is untouched", ok and theirs.npc is hunter
      and store.load_player().model_dump_json() == mine_before, theirs)
check("...and, known (price_of takes no id), the price quoted for them is the scene's own character's, guild discount and all",
      ok and theirs.stock[2] == mine.stock[2] and other.guild_rank == "" and ws.player.guild_rank == "C", (theirs, mine))
del ws.player_of
ws.player.guild_rank = ""
g.close()

market("cinderhold")
agent = role("land_agent")
got = deal("haggle", "house", text="I haggle with the land agent over a house.")
check("where a house is sold (Cinderhold): the haggle is rolled against the land agent its purchase reads (property.yaml agent_role), "
      "who comes down", got["rolled"] == [agent.id] and got["came"] == [agent.id] and ws.house_terms(ws.acting, "a house")[0] is agent, got)
ws.present = [n for n in ws.present if n is not agent]
got = deal("haggle", "house", text="I haggle over a house.")
check("...and with no land agent here, it is refused before any roll with the purchase's own line", not got["rolled"]
      and got["free"] and got["refused"] and ws.AGENT_AWAY.rstrip(".") in got["refused"][0], got)
g.close()

market("eldervale_inn")
inn = next(n for n in ws.present if any(w.id == "meal" for w in ws.wares_of(n)))
ws.buy_ware = type(ws).buy_ware.__get__(ws)
mounts_before = list(ws.player.mounts)
got = deal("haggle", "meal", inn, text="I haggle with the innkeeper over a meal for me and my pony.")
check("in a city with a stable, a meal for 'my pony' haggled with the innkeeper is the innkeeper's meal: no pony bought",
      got["came"] == [inn.id] and ws.player.mounts == mounts_before, (got, ws.player.mounts))
got = deal("buy", "meal", inn, text="I buy a meal from the innkeeper for me and my pony.")
check("...and the purchase alike", ws.player.mounts == mounts_before and got["free"] is False, (got, ws.player.mounts))
g.close()

market("tilted_plough")
inn, cook = role("innkeeper"), role("cook")
got, bought = deal("haggle", "meal"), deal("buy", "meal")
check("two here who both sell it (a meal: the innkeeper and the cook): the first standing, the haggle and the purchase alike",
      got["came"] == [inn.id] and got["bought"] == [inn.id] and bought["bought"] == [inn.id], (got, bought))
got, bought = deal("haggle", "meal", cook), deal("buy", "meal", cook)
check("...and the one named, when both do", got["came"] == [cook.id] and got["bought"] == [cook.id] and bought["bought"] == [cook.id], (got, bought))
g.close()


# ---------------------------------------------------------------- round five: the coin answer's battery, through take_line
KEEP = ["Actually, I'll keep my coin.", 'On second thought, never mind.', 'Hmm, I changed my mind.', 'Wait, put it back.',
        'I take it back.', 'Give it back.', 'Nevermind.', 'Hold on.', "It's not for you.", 'I was just showing it.',
        'Sorry, my mistake.', 'Oops, wrong person.', 'Let me think about it.', 'Keep your hands off my purse.',
        "I'd rather not say.", 'Why do you ask?', 'What do you mean?', 'Huh?', 'Nope.', 'Not yet.', 'Cancel.',
        "Never mind, I'll hold on to it.", 'Hang on a moment.', 'Um.', 'Uh, wait.', 'Er, sorry.', 'Let me count it first.',
        'I think I need it after all.', 'Not right now.', 'No, I misspoke.', 'Nah, forget it.', 'Wrong coin, sorry.',
        "I'd better not.", "I'm not sure.", 'Maybe later.', 'Is that too much?', 'How much do you want?',
        'Who said it was for you?', 'Hands off.', "It's mine.", "That's my coin.", 'I changed my mind, sorry.',
        "I'll keep it, actually.", 'Back in my purse it goes.', 'Stop.', 'Hold that thought.', 'Not for you, friend.',
        "It isn't yours.", "I don't want to give it now.", "I'm only showing you the coin.", 'Let me think on that.',
        'Give me a moment.', 'Dunno.', 'Hmm.', 'Never mind that.', "Don't take it.",
        "It's a loan, I want it back by spring, so I'll keep it till then.", "It's yours, but I'll need it back.",
        "For god's sake, give it back.", 'For now, nothing.', 'To hell with you.', "To be honest, I'm not sure.",
        'So I can get it back later.', 'As if.', 'As a loan.', 'Because I felt like it, but forget it.',
        "For a moment I thought you'd take it, but no.", 'To be fair, it was a mistake.', "As I said, I'll keep it.",
        'So, never mind.', "Because it's mine, give it back.", "For the record, I'm keeping it.", 'Yes, I want it back.',
        'Sure, hand it back.', 'Okay, never mind.', 'Okay, wait.', 'Yes, sorry, wrong person.', "Alright, I'll hold onto it.",
        'Okay.', 'Take it? No.', 'Keep it? I think not.', 'Yours? Hardly.', "It's yours if you earn it.",
        'Keep the change coming.', "Keep it safe for me until I'm back.", "It's yours to hold until I return.",
        'Take it to my room.', 'Ah, forget it.', 'Just forget it.', 'Actually, forget it.', 'Ugh, forget about it.',
        'Oh, forget it.', 'So what?', 'Yes?', 'Just kidding.', 'Just a moment.', "It's nothing to do with you.",
        "That's my business.", "That's not for you.", 'Wait.', 'Fine.', 'Whatever.', 'Never mind that, put it back.',
        'Fine, give it back.', 'Right, I changed my mind.', 'Forget about the coin.', "Okay, I'll hang on to it.",
        "Fine, I'll keep it then.", 'Sure, after supper.', 'Well, maybe not.', 'Oh, right, wrong pouch.',
        'Here, give that back.', 'Please hand it back.', 'Yeah, no.', "Nah, I'm good.", 'Just a loan, mind you.',
        'Keep it warm for me.', "Keep it till I'm back.", 'Take it home and bring it back tomorrow.', 'Yours for a day.',
        'None of your business.', 'Nothing, actually, give it here.', "It's my rent money.", 'That was a mistake.',
        "Sorry, that's not for you.", 'Ah, let me keep it.', 'Oh well, forget I asked.', 'Hold it for me.',
        'Keep hold of it until dawn.', "That's for later.", 'Back off.', 'Easy now.', 'Steady.', 'Not that one.', 'Leave it.',
        'I need it for the inn.', 'Cancel that.', 'Stop, stop.', 'Ehh.', 'No way.', 'Forget you saw it.',
        'Pretend you never saw that.', 'Overlook it.', 'Never.', 'Undo that.']
GIVE = ["No, it's a gift.", 'No no, take it.', "No strings, it's yours.", 'No reason, keep it.', 'Nah, he earned it.',
        'Nothing, keep it.', 'Not for anything.', 'None. Take it.', 'Yeah, keep it.', 'Just take it.', 'Keep it.', "It's yours.",
        'Take it, friend.', 'Keep the change.', 'As thanks.', 'Here, take it.', 'Nothing.', 'He earned it.', 'Just because.',
        "Well, it's a gift."]
MISSED = ['For the directions.', 'He looks hungry.', 'Nothing, he looks hungry.', 'Never mind why, just take it.',
          'Forget it, keep the coin.', 'The toll.', "No need, it's yours.", 'For his help.', 'Alms.', 'Do it.']
place_ = "parth"
g = simlib.campaign("own_words_845_answers", cls="warrior", seed=845, minutes=1500, location=place_)
ws, store = g.scene, g.store
ws.enter(place_)
farmer = next(n for n in ws.present if n.role == "farmer")


ROLLS: list = []
_resolve = ws.resolve
ws.resolve = lambda *a, **k: (ROLLS.append(a[0]), _resolve(*a, **k))[1]


def answered(answer):
    ws.player.character.coins = money.to_smallest(gold=5)
    store.clear_question()
    ws.halted = False
    ws.on_give(A(kind="give", target=farmer.id, item="2 silver"), "I give the farmer two silver.")
    if (store.load_question() or {}).get("kind") != "coin_for":
        return None
    before = ws.player.character.coins
    ws.take_line(answer)
    store.clear_question()
    return before - ws.player.character.coins


moved = []
for k_ in KEEP:
    ROLLS.clear()
    if answered(k_) != 0 or ROLLS:
        moved.append(k_)
check(f"no answer that takes back, hesitates, asks or is not read moves the coin or rolls a die ({len(KEEP)} lines: the third review's "
      f"section a, the second review's eighteen, and mine)", not moved, moved)
kept = [k for k in GIVE if answered(k) != 200]
check(f"the gifts said whole give ({len(GIVE)} lines, 'No, it's a gift.' to 'Well, it's a gift.')", not kept, kept)
gave = [k for k in MISSED if answered(k) != 0]
check(f"the listed misses ({len(MISSED)}: 'For the directions.', 'Nothing, he looks hungry.' and the like) let the question go",
      not gave, gave)
check("'He looks hungry.' names no purpose and no gift: let go, nothing moved (a gift that has to be retyped)", answered("He looks hungry.") == 0)
check("a negation undoes a gift form ('not as a gift', 'and not in thanks'); 'No, it's a gift' (the no in its own clause) is one",
      not inv.gift_said("I lend him two silver, not as a gift.") and not inv.gift_said("Two silver, as a loan and not as a gift.")
      and not inv.gift_said("I put two silver down as a deposit, not in thanks.") and inv.gift_said("No, it's a gift.")
      and inv.answer_gives("No, it's a gift.", questions.Q["no"]))
g.close()

# ---------------------------------------------------------------- round five: the audit compares what the engine resolves
g = simlib.campaign("own_words_845_resolve", cls="warrior", seed=845, minutes=1500, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
herbalist, smith = (next(n for n in ws.present if n.role == r) for r in ("herbalist", "smith"))


class Said(Ask):
    def __init__(self, proposals, reason="the plan does something else"):
        super().__init__(proposals)
        self.reason = reason

    def compare(self, t, m, d, r):
        return False, self.reason


DRAUGHT_LINE = "\"Morning,\" I say, and buy a healing draught from the herbalist."
ws.last_text = DRAUGHT_LINE
sit5 = ws.situation()
HI = A(kind="talk", target=herbalist.id, speech="Morning")
BUY1 = A(kind="buy", target=herbalist.id, ware="healing_draught", count=1)
for what, second in (("the ware spelt 'healing draught'", [HI, A(kind="buy", target=herbalist.id, ware="healing draught")]),
                     ("the ware spelt 'healing draughts'", [HI, A(kind="buy", target=herbalist.id, ware="healing draughts")]),
                     ("the count raised from 1 to 3", [HI, A(kind="buy", target=herbalist.id, ware="healing_draught", count=3)]),
                     ("the target dropped", [HI, A(kind="buy", ware="healing_draught")])):
    r = ia.audit(DRAUGHT_LINE, [HI, BUY1], sit5, Said([second]))
    check(f"a second reading that keeps the purchase the engine resolves ({what}) is asked back", r.status == "failed"
          and r.reason.startswith(ia.NO_STANDS), (r.status, r.reason))
r = ia.audit(DRAUGHT_LINE, [HI, BUY1], sit5, Said([[HI, A(kind="buy", target=herbalist.id, ware="bandage")]]))
check("...another ware, with a reason, runs as changed", r.status == "changed", (r.status, r.reason))
r = ia.audit(DRAUGHT_LINE, [HI, BUY1], sit5, Said([[HI, A(kind="buy", target=herbalist.id, ware="bandage")]], reason=""))
check("...and with no reason, the first plan never runs: asked back", r.status == "failed" and "no reason" in r.reason, (r.status, r.reason))
r = ia.audit(DRAUGHT_LINE, [HI, BUY1], sit5, Said([[HI]]))
check("...the taking gone, with a reason, runs as changed", r.status == "changed" and len(r.plan) == 1, (r.status, r.reason))
HAMMER_LINE = "I lift the smith's hammer while she looks away."
ws.last_text = HAMMER_LINE
sit5 = ws.situation()
STEAL = A(kind="steal", target=smith.id, item="hammer")
for what, second in (("'the hammer'", [A(kind="steal", target=smith.id, item="the hammer")]),
                     ("'smith hammer'", [A(kind="steal", target=smith.id, item="smith hammer")]),
                     ("the target dropped", [A(kind="steal", item="hammer")])):
    r = ia.audit(HAMMER_LINE, [STEAL, A(kind="look")], sit5, Said([[*second, A(kind="look")]]))
    check(f"a theft kept by another spelling ({what}) is asked back", r.status == "failed" and r.reason.startswith(ia.NO_STANDS),
          (r.status, r.reason))
g.close()
g = simlib.campaign("own_words_845_resolve2", cls="warrior", seed=845, minutes=240, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")
inn, cook = (next(n for n in ws.present if n.role == r) for r in ("innkeeper", "cook"))
MEAL_LINE = "\"Evening,\" I say, and buy a hot meal from the innkeeper."
ws.last_text = MEAL_LINE
r = ia.audit(MEAL_LINE, [A(kind="talk", target=inn.id, speech="Evening"), A(kind="buy", target=inn.id, ware="meal")], ws.situation(),
             Said([[A(kind="talk", target=inn.id, speech="Evening"), A(kind="buy", target=cook.id, ware="meal")]]))
check("...and a purchase moved to another seller of the same ware is kept: asked back", r.status == "failed", (r.status, r.reason))
g.close()

# ---------------------------------------------------------------- round five: through the real turn, purchases and haggles
config.AUDIT_ENABLED = False
from engine import purse as _purse                                 # noqa: E402
PAID: list = []
_real_move = _purse.move


def _move(character, amount, why, *a, **k):
    if why == "price":
        PAID.append(k.get("to", ""))
    return _real_move(character, amount, why, *a, **k)


_purse.move = _move


def place(where, gold=500):
    global g, ws, store
    g = simlib.campaign(f"own_words_845_t_{where}", cls="warrior", seed=845, minutes=240, location=where)
    ws, store = g.scene, g.store
    ws.enter(where)
    ws.player.character.coins = money.to_smallest(gold=gold)
    store.save_player(ws.player)
    for n in ws.present:
        v = simlib.view(n)
        v.met, v.trust = True, 60
    ws.resolve = lambda check, npc=None, **k: (ROLLED.append(npc.id if npc is not None else ""), "success")[1]


def play_(kind, step, line):
    """The line through the real turn, the reader's plan its one step: who was rolled against, who was paid, what was bought."""
    ROLLED.clear()
    PAID.clear()
    store.clear_question()
    ws.halted = False
    stub.plan = [{"kind": kind, **step}]
    coins, pack, mounts_, homes = ws.player.character.coins, len(ws.pack), list(ws.player.mounts), dict(ws.player.homes)
    k = len(shown)
    ws.turn(line)
    return {"rolled": list(ROLLED), "paid": sorted(set(PAID)), "spent": coins - ws.player.character.coins, "pack": len(ws.pack) - pack,
            "mount": ws.player.mounts != mounts_, "home": ws.player.homes != homes, "said": " | ".join(t for _, t in shown[k:])[:300]}


place("parth")
herbalist, hunter, smith = (next(n for n in ws.present if n.role == r) for r in ("herbalist", "hunter", "smith"))
for line in ("I thank the smith for her time and buy a healing draught.", "Tell the smith I said hello, then I buy a healing draught.",
             "I buy a bandage, the smith says I'll need it."):
    ware = "bandage" if "bandage" in line else "healing_draught"
    got = play_("buy", {"ware": ware}, line)
    check(f"B acts on the reader's own target, never one the repairs filled from a person mentioned: {line!r} buys from the herbalist",
          got["paid"] == [herbalist.id] and got["spent"] > 0, got)
boots = next(i.name for m, i, _ in ws.stock_here() if m.id == hunter.id)
got = play_("buy", {"item": boots}, f"I thank the smith for her time and buy the {boots}.")
check("...a stock piece asked so is bought from the one who holds it", got["paid"] == [hunter.id], got)
got = play_("buy", {"ware": "healing_draught"}, "I buy a healing draught to take home.")
check("no one named: 'a healing draught to take home' buys the draught, never a house refusal (the step's ware before the line)",
      got["paid"] == [herbalist.id] and "No houses" not in got["said"], got)
got = play_("haggle", {"ware": "healing_draught"}, "I haggle for a healing draught to take home.")
check("...and haggled, the roll's counterpart is the purchase's", got["rolled"] == [herbalist.id] and got["paid"] == [herbalist.id], got)
KEY_ROLE = KeyItem(id="smith_note", name="smith's note", kind="quest", source="the miller", for_whom="the smith")
ws.player.character.key_items = [k for k in ws.player.character.key_items if k.id != "smith_note"] + [KEY_ROLE]
farmer = next(n for n in ws.present if n.role == "farmer")
check("a key item naming only a trade, two or more of that trade here (the farmers), goes to none of them: shown",
      not ws.meant_for(farmer, KeyItem(id="x", name="x", kind="quest", for_whom="the farmer"), ws.acting))
check("...and with exactly one of that trade here (the smith), to that one", ws.meant_for(smith, KEY_ROLE, ws.acting)
      and not ws.meant_for(hunter, KEY_ROLE, ws.acting))
g.close()

place("eldervale_inn")
inn = next(n for n in ws.present if any(w.id == "meal" for w in ws.wares_of(n)))
got = play_("buy", {"ware": "meal"}, "I buy a meal for me and my pony.")
check("no one named: 'a meal for me and my pony' buys the meal, no pony", got["paid"] == [inn.id] and not got["mount"], got)
got = play_("haggle", {"ware": "meal"}, "I haggle over a meal for me and my pony.")
check("...and haggled, rolled against the innkeeper, who sells the meal; no pony", got["rolled"] == [inn.id] and not got["mount"], got)
got = play_("buy", {"ware": "oats"}, "I buy oats for my horse.")
check("'I buy oats for my horse.' buys no horse", not got["mount"] and not got["spent"], got)
got = play_("haggle", {"ware": "oats"}, "I haggle for oats for my horse.")
check("...and haggled, no roll and no horse", not got["rolled"] and not got["mount"], got)
got = play_("buy", {"ware": "pony"}, "I buy a pony.")
check("'I buy a pony.' still buys a pony", got["mount"] and got["spent"] > 0, got)
got = play_("haggle", {"ware": "courser"}, "I haggle for a courser.")
check("...and a haggle for a mount has no person to roll against: refused before the roll", not got["rolled"] and not got["spent"], got)
g.close()

place("cinderhold", gold=5000)
agent = next(n for n in ws.present if n.role == "land_agent")
guard = next(n for n in ws.present if n.role == "guard")
got = play_("buy", {"ware": "cottage"}, "I buy the cottage.")
check("'I buy the cottage.' where one is for sale buys it from the land agent", got["home"] and got["paid"] == [agent.id], got)
ws.player.homes = {}
ws.player.character.coins = money.to_smallest(gold=5000)
store.save_player(ws.player)
got = play_("haggle", {"ware": "cottage"}, "I haggle over the cottage.")
check("...and haggled, the roll's counterpart is the purchase's: the land agent", got["rolled"] == [agent.id]
      and got["paid"] in ([agent.id], []), got)
ws.player.homes = {}
ws.player.character.coins = money.to_smallest(gold=5000)
store.save_player(ws.player)
got = play_("buy", {"ware": "house"}, "I thank the guard and buy a house.")
check("a house asked so (the guard thanked, the target filled) is bought from the land agent", got["paid"] == [agent.id], got)
ws.player.homes = {}
store.save_player(ws.player)
from npc.models import NPC                                         # noqa: E402
second = NPC(id="agent_845b", name="Tolle Brand", people="human", role="land_agent", location="cinderhold", traits=[])
store.save_npc(second)
ws.present = list(ws.present) + [second]
ROLLED.clear()
ws.on_haggle(A(kind="haggle", target=second.id, ware="house"), "I haggle with Tolle Brand over a house.")
check("of two land agents here, the one the line names is the one rolled against", ROLLED == [second.id], ROLLED)
ws.present = [n for n in ws.present if n is not second]
town = prop_town = __import__("engine.property", fromlist=["x"]).town_of(ws.world, "cinderhold")
ws.player.homes = {town: {"day": 1, "upgrades": [], "last_garden": -1, "last_hearth": -1}}
other = simlib.stood_beside(ws, "vessa")
other.homes, other.location = {}, "parth"
check("rule 8: the house is read for the character handed in: the scene's own owns one here, the second, standing in Parth, is "
      "told none is sold there", ws.house_terms(ws.acting, "a house")[1] == ws.OWNED and ws.house_terms("vessa", "a house")[0] is None
      and "No houses" in ws.house_terms("vessa", "a house")[1], (ws.house_terms(ws.acting, "a house"), ws.house_terms("vessa", "a house")))
check("...and the mount too: the city's stable for the scene's own, no stable for the second in Parth",
      bool(ws.mount_asked(ws.acting, "pony", "", "")[2]) and not ws.mount_asked("vessa", "pony", "", "")[2],
      (ws.mount_asked(ws.acting, "pony", "", ""), ws.mount_asked("vessa", "pony", "", "")))
del ws.player_of
_purse.move = _real_move
g.close()

print(f"\n{len(bad)} failed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
