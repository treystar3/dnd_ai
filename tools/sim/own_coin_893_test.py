"""(f893) Coin an act's ruling needs from the player's own purse is never made, and nothing the ruling buys with coin is granted
unless the coin moves (docs/design/77 "f893 alone", the owner's Q26, Q36 (c), Q44 (a) and Q45 (a), 2026-12-08). In a live play "I
give the laborer five silver to pay a wheelwright" made five silver coins lying in the square, the purse the same before and after,
and the passage had her take them.
Held here, each case alone in a fresh game, through ws.on_other as carried_706 drives it, every case reading the page:
- the live line, its coin change on a person called by an epithet, the coin from "the purse at your belt": handed to the give path,
  f845's question on the page, nothing made, the purse as it was, the step unsettled; "keep it" gives it (one given row, five silver
  less); typed again, the same question from the kept ruling with no model call; and the same line through ws.play, as the turn runs it
- the live line without a coin change: refused with a coin_bought line, kept (typed again, the same, no model call); with a belief of
  the laborer's beside the payment: handed off; with a person needed beside it: refused
- the bribe the chain drops ("open"): "How much?"; the bribe with a climb (a change on a part, or a part needed): refused, the guard and
  the wall as they were; "Giving the guard some coin" and "slip": handed off
- a part lit because coin, with and without a coin need; a thing found, and a thing mended, because coin: refused, nothing changed
- coin to Bram, a permanent hire: paid through the give path, one given row; to a companion who is no permanent hire: refused
- "I give the farmer five silver as a gift and flip a coin": the give step pays once, the flip's coin change is refused
- the flip, unrolled: a coin_used line, nothing made or moved, the narrator told the step's own words; rolled: the roll alone on the
  page; "my last copper" in the step with no where; "from your pocket": the coin used
- made as today, none of this clause's: the purse itself, a ring from the pouch, the fountain's coin, her purse, the guard's purse at
  your belt, a purse of silver
- an empty purse: lacks_good with "coin", nothing made, granted or moved
- a second character, stood beside and not acting: a coin change ruled for them is refused, nothing paid from either purse
- an act taken up from waiting with a coin change: refused, nothing asked
- the lines are the approved ones, and act.yaml's new lists are checked at startup.
Run: python tools/sim/own_coin_893_test.py"""
import sys
import traceback
import types
from unittest.mock import patch
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import act, features, ledger, money, objects, operation, pulse, regard, targets, told
from llm.contracts import ActionIntent
from npc.models import NPC
from ui.gui.handoff import AcceptedInput

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else str(x)[:900], file=sys.__stdout__)
    if not ok:
        bad.append(n)


COIN_USED = ["You fish a coin out of your purse.", "You fish out a coin.", "You take a coin from your purse."]
COIN_BOUGHT = ["Pay first, then try that.", "That costs coin. Hand it over first.", "Not without paying. Give the coin first."]
LACKS = ["You've got no {thing} with you.", "You look through your things. No {thing}.", "No {thing} on you."]
NO_COIN = [x.format(thing="coin") for x in LACKS]
HOW_MUCH = "How much? Say an amount, or what you're paying for."
BASE = {"sense": "yes", "why": "simple", "uses": [], "requires": [], "changes": [], "fail": "noticed", "works": "It is done."}
LIVE = "I give the laborer five silver to pay a wheelwright."
LIVE_SAID = "give the laborer five silver to pay a wheelwright"
BELT = "from the purse at your belt"
PURSE = "from your purse"


def need(name, where, kind="thing"):
    return {"kind": kind, "name": name, "what": "", "where": where}


def game(name, *, hire=True, ally=False, coins=None, parts=False):
    """A fresh game at the trading square: the laborer (a farmer called by her epithet), a guard and a farmer here, Bram a permanent
    hire beside the character (or a companion who is none), and with `parts` a shrine and a low wall."""
    g = simlib.campaign("own_coin_893_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    simlib.notes_seen(ws)
    people = [NPC(id="lab893", name="Wenna Cole", people="human", role="farmer", epithet="the laborer", location="trading_square",
                  traits=[], trust=50),
              NPC(id="guard893", name="Tobin Ash", people="human", role="guard", location="trading_square", traits=[], trust=50),
              NPC(id="farm893", name="Hal Brack", people="human", role="farmer", location="trading_square", traits=[], trust=50)]
    for p in people:
        store.save_npc(p)
    ws.present = [*ws.present, *people]
    if ally:
        store.save_npc(NPC(id="ally893", name="Ilsa Wren", people="human", role="guard", location="elsewhere", traits=[], trust=50))
        ws.player.party = [{"id": "npc_ally", "name": "Ilsa Wren", "role": "fighter", "level": 3, "npc": "ally893", "event": "t1"}]
        ws.partner = people[1]
    elif hire:
        ws.player.party = [{"id": "h0", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True}]
    if coins is not None:
        ws.player.character.coins = coins
    store.save_player(ws.player)
    C = types.SimpleNamespace(g=g, ws=ws, store=store, people=people, told=[], wall=None, shrine=None)
    if parts:
        with ws.operation("setup", "parts"):
            C.shrine = features.register(ws, "trading_square", "the wayside shrine", "shrine", "a small shrine with candles", "known", "test")
            C.wall = features.register(ws, "trading_square", "the low wall", "ruin", "a low wall at the square's edge", "known", "test")
    ws.narrate = lambda event, text="": C.told.append(str(event))
    return C


def code(C, ref, actor=None):
    return next(t.code for t in targets.targets_for(C.ws, actor or C.ws.acting).rows if t.ref == ref)


def change(C, ref, becomes, because, actor=None, **more):
    return {"target": code(C, ref, actor), "becomes": becomes, "because": because, **more}


def run(C, text, said, ruling, *, actor=None):
    """One line's other step in its own operation, as carried_706 drives it: what the page showed, what the narrator was told, the
    purse, what was made, every trust, the step's flags, the question kept, the turn's rows and the act rulings asked."""
    ws, store = C.ws, C.store
    stub.act_ruling = {**BASE, **ruling}
    step = ActionIntent(kind="other", summary=said)
    ws.plan_now, ws.step, ws.halted = [step], step, False
    store.clear_question()
    who = actor or ws.acting
    place = ws.player_of(who).location
    before = {o.ref for o in objects.here(store, place, ws.minutes)}
    coins, host = ws.player_of(who).character.coins, ws.player.character.coins
    trust = {n.id: regard.of(n, who).trust for n in C.people}
    asked = stub.calls.get("ActRuling", 0)
    k, t0, m0 = len(shown), len(C.told), ws.minutes
    ledger.begin()
    with ws.operation("action:other", text):
        if actor:
            act.act(ws, actor, said, text)
        else:
            ws.on_other(step, text)
    rows = ledger.this_turn()
    return types.SimpleNamespace(
        page=[t for kind, t in shown[k:] if kind != "narrate"], told=" ".join(C.told[t0:]),
        coins=(coins, ws.player_of(who).character.coins), host=(host, ws.player.character.coins),
        made=[o.name for o in objects.here(store, place, ws.minutes) if o.ref not in before] + [r.get("say", "") for r in rows if r.get("kind") == "made"],
        trust=(trust, {n.id: regard.of(store.load_npc(n.id), who).trust for n in C.people}),
        unsettled=getattr(step, "_improv_unsettled", False), minutes=ws.minutes - m0, question=store.load_question(ws.acting) or {},
        rows=rows, asked=stub.calls.get("ActRuling", 0) - asked)


def one_of(lines, page):
    return any(x in page for x in lines)


def unmoved(r):
    return r.coins[0] == r.coins[1] and r.host[0] == r.host[1] and not r.made and r.trust[0] == r.trust[1]


def case(name, fn):
    """Each case alone; a case that throws is a failure of its own, the rest still run."""
    try:
        fn()
    except Exception:
        check(f"{name}: runs", False, traceback.format_exc()[-900:])


# ---------------------------------------------------------------- the live line
def live():
    C = game("live")
    ruling = {"needs": [need("five silver coins", BELT)], "changes": [change(C, "lab893", "grateful", "coin")]}
    r = run(C, LIVE, LIVE_SAID, ruling)
    q = r.question
    check("the live line, its coin change on the laborer (called by her epithet), the coin from 'the purse at your belt': handed to "
          "the give path, which asks what the coin is for (f845), on the page", q.get("kind") == "coin_for" and q.get("question") in r.page,
          (q, r.page))
    check("...nothing made, the purse as it was, the laborer told nothing of being paid", unmoved(r) and "grateful" not in " ".join(r.page)
          + r.told, (r.made, r.coins, r.page, r.told[-300:]))
    check("...the step left unsettled, no minutes charged for it", r.unsettled and r.minutes == 0, (r.unsettled, r.minutes))
    ledger.begin()
    k = len(shown)
    C.ws.halted = False
    took = C.ws.take_line("keep it")
    given = [x for x in ledger.this_turn() if x.get("kind") == "given"]
    check("...'keep it' gives it: one given row, the purse five silver lighter", took is True and len(given) == 1
          and C.ws.player.character.coins == r.coins[0] - money.to_smallest(silver=5),
          (took, given, C.ws.player.character.coins, [t for _, t in shown[k:]]))
    again = run(C, LIVE, LIVE_SAID, ruling)
    check("...typed again, the same question from the kept ruling, no model call", again.asked == 0
          and again.question.get("kind") == "coin_for" and again.question.get("question") in again.page and not again.made,
          (again.asked, again.question, again.page))
    C.g.close()


def live_play():
    C = game("live_play")
    ws, store = C.ws, C.store
    del ws.narrate
    with ws.operation("setup", "residents"):
        pl = store.load_place("trading_square")
        pl.residents = [*pl.residents, "lab893"]
        store.save_place(pl)
    stub.plan = [dict(kind="other", summary=LIVE_SAID)]
    stub.act_ruling = {**BASE, "needs": [need("five silver coins", BELT)], "changes": [change(C, "lab893", "grateful", "coin")]}
    before = {o.ref for o in objects.here(store, "trading_square", ws.minutes)}
    coins, k = ws.player.character.coins, len(shown)
    assert store.input_outcomes.reserve(ws.acting, "live", LIVE) == "accepted"
    ws.play(AcceptedInput(LIVE, "live", LIVE))
    stub.plan = [{"kind": "look"}]
    page = [t for kind, t in shown[k:] if kind != "narrate"]
    q = store.load_question(ws.acting) or {}
    rows = [x for op in store.input_outcomes.get(ws.acting, "live")["operations"] for x in op["rows"]]
    made = [o.name for o in objects.here(store, "trading_square", ws.minutes) if o.ref not in before]
    check("through ws.play (the act ruling asked outside the operation, which runs again): the same question on the page, nothing made "
          "and no made row, the purse as it was", q.get("kind") == "coin_for" and q.get("question") in page and not made
          and not any(x.get("kind") == "made" for x in rows) and store.load_player(ws.acting).character.coins == coins,
          (q, page, made, [x.get("kind") for x in rows], coins))
    C.g.close()
    C = game("gift_play")
    ws, store = C.ws, C.store
    del ws.narrate
    with ws.operation("setup", "residents"):
        pl = store.load_place("trading_square")
        pl.residents = [*pl.residents, "lab893"]
        store.save_place(pl)
    text = "I give the laborer five silver as a gift."
    stub.plan = [dict(kind="other", summary="give the laborer five silver as a gift")]
    stub.act_ruling = {**BASE, "needs": [need("five silver coins", BELT)], "changes": [change(C, "lab893", "grateful", "coin")]}
    coins = ws.player.character.coins
    assert store.input_outcomes.reserve(ws.acting, "gift", text) == "accepted"
    ws.play(AcceptedInput(text, "gift", text))
    stub.plan = [{"kind": "look"}]
    rows = [x for op in store.input_outcomes.get(ws.acting, "gift")["operations"] for x in op["rows"]]
    check("...and a gift said in the line, through ws.play (the give path's talk asked outside too, the operation run again with the "
          "hand-off in it): the coin moved once, one given row, nothing made", store.load_player(ws.acting).character.coins
          == coins - money.to_smallest(silver=5) and [x.get("kind") for x in rows].count("given") == 1
          and not any(x.get("kind") == "made" for x in rows), (store.load_player(ws.acting).character.coins, [x.get("kind") for x in rows]))
    C.g.close()


def live_plain():
    C = game("live_plain")
    ruling = {"needs": [need("five silver coins", BELT)]}
    r = run(C, LIVE, LIVE_SAID, ruling)
    check("the live line with no coin change (the ruling names no one paid, Q45 a): refused with a coin_bought line, nothing made or "
          "moved, no question", one_of(COIN_BOUGHT, r.page) and unmoved(r) and not r.question, (r.page, r.made, r.coins, r.question))
    check("...and the narrator is never told the give worked", "works" not in r.told.lower() or "give the laborer" not in r.told.lower(),
          r.told[-300:])
    again = run(C, LIVE, LIVE_SAID, ruling)
    check("...typed again, the same refusal from the kept ruling, no model call", again.asked == 0 and one_of(COIN_BOUGHT, again.page)
          and unmoved(again), (again.asked, again.page))
    C.g.close()


def live_feel():
    C = game("live_feel")
    r = run(C, LIVE, LIVE_SAID, {"needs": [need("five silver coins", BELT)],
                                 "changes": [change(C, "lab893", "grateful", "coin"), change(C, "lab893", "believes", "words")]})
    check("a belief of the laborer's beside the payment is set aside with the ruling: still handed off, the question asked",
          r.question.get("kind") == "coin_for" and r.question.get("question") in r.page and unmoved(r), (r.question, r.page))
    C.g.close()


def live_person():
    C = game("live_person")
    r = run(C, LIVE, LIVE_SAID, {"needs": [need("five silver coins", BELT), need("a wheelwright", "in town", "person")],
                                 "changes": [change(C, "lab893", "grateful", "coin")]})
    check("a person needed beside the payment is other content: refused with a coin_bought line, nobody made, nothing asked",
          one_of(COIN_BOUGHT, r.page) and unmoved(r) and not r.question, (r.page, r.made, r.question))
    C.g.close()


# ---------------------------------------------------------------- bribes
def bribe_open():
    C = game("bribe_open")
    r = run(C, "I slip the guard a bribe to let me pass.", "slip the guard a bribe to let me pass",
            {"needs": [need("a bribe", PURSE)], "changes": [change(C, "guard893", "open", "coin")]})
    check("a bribe whose change the chain drops (the guard 'open') is still a payment: the give path asks how much", HOW_MUCH in r.page
          and unmoved(r) and r.unsettled, (r.page, r.made, r.coins, r.trust))
    C.g.close()


def bribe_climb():
    C = game("bribe_climb", parts=True)
    wall = lambda: (lambda e: (e.state, repr(sorted(e.data.items()))))(C.store.load_entity(C.wall.ref))
    was = wall()
    r = run(C, "I bribe the guard and climb the wall.", "bribe the guard and climb the wall",
            {"needs": [need("a bribe", PURSE)], "changes": [change(C, "guard893", "warmer", "coin"),
                                                           change(C, C.wall.ref, "access", "skill", state="open")]})
    check("the bribe with a climb (a change on the wall beside it): refused with a coin_bought line, the guard and the wall as they "
          "were, nothing asked", one_of(COIN_BOUGHT, r.page) and unmoved(r) and wall() == was and not r.question,
          (r.page, r.trust, wall() == was, r.question))
    C.g.close()
    C = game("bribe_climb_need")
    r = run(C, "I bribe the guard and climb the wall.", "bribe the guard and climb the wall",
            {"needs": [need("a bribe", PURSE), need("a low wall", "by the square", "feature")],
             "changes": [change(C, "guard893", "warmer", "coin")]})
    check("...and with the wall a need: refused alike, no wall made, the guard as he was", one_of(COIN_BOUGHT, r.page) and unmoved(r)
          and features.find(C.ws, "a low wall") is None, (r.page, r.trust))
    C.g.close()


def bribe_words():
    for tag, text, said in (("giving", "I give the guard some coin.", "Giving the guard some coin"),
                            ("slip", "I slip the guard some coin.", "slip the guard some coin")):
        C = game("bribe_" + tag)
        r = run(C, text, said, {"needs": [need("some coin", PURSE)], "changes": [change(C, "guard893", "warmer", "coin")]})
        check(f"the pay word in any form ({said!r}): handed off, the give path asks how much, the guard as he was", HOW_MUCH in r.page
              and unmoved(r), (r.page, r.trust))
        C.g.close()


# ---------------------------------------------------------------- what coin buys that is no person
def toll():
    for tag, needs in (("toll", [need("the toll", PURSE)]), ("toll_noneed", [])):
        C = game(tag, parts=True)
        lit = lambda: "lit" in features.now_of(C.store.load_entity(C.shrine.ref), C.ws.minutes)
        r = run(C, "I pay the toll for the wayside shrine.", "pay the toll for the wayside shrine",
                {"needs": needs, "changes": [change(C, C.shrine.ref, "state", "coin", state="lit")]})
        check(f"the shrine lit because coin ({'with' if needs else 'without'} a coin need): refused with a coin_bought line, never lit",
              one_of(COIN_BOUGHT, r.page) and unmoved(r) and not lit(), (r.page, lit()))
        C.g.close()


def thing_bought():
    C = game("found")
    with C.ws.operation("setup", "a ring"):
        ring = objects.make(C.store, "trading_square", "the silver ring", "a plain silver ring", "authored", C.ws.minutes)
    r = run(C, "I find the silver ring in the straw.", "find the silver ring in the straw",
            {"changes": [change(C, ring.ref, "found", "coin")]})
    check("a thing found because coin: refused with a coin_bought line, the ring as it lay", one_of(COIN_BOUGHT, r.page)
          and C.store.load_entity(ring.ref).state == "here" and unmoved(r), (r.page, C.store.load_entity(ring.ref).state))
    C.g.close()
    C = game("mended")
    with C.ws.operation("setup", "a pot"):
        pot = objects.make(C.store, "trading_square", "the clay pot", "a clay pot", "authored", C.ws.minutes)
        objects.change(C.store, pot, "broken", C.ws.minutes, "cracked")
    r = run(C, "I mend the clay pot.", "mend the clay pot", {"changes": [change(C, pot.ref, "mended", "coin")]})
    check("...and a thing mended because coin: refused, still broken", one_of(COIN_BOUGHT, r.page)
          and C.store.load_entity(pot.ref).state == "broken", (r.page, C.store.load_entity(pot.ref).state))
    C.g.close()


# ---------------------------------------------------------------- companions
def hire():
    C = game("hire")
    r = run(C, "I give Bram two silver.", "give Bram two silver",
            {"needs": [need("two silver coins", "from your coin purse")], "changes": [change(C, "h0", "grateful", "coin")]})
    given = [x for x in r.rows if x.get("kind") == "given"]
    check("coin to Bram, a permanent hire (his change the chain drops): paid through the give path, one given row, two silver less, "
          "nothing made", len(given) == 1 and r.coins[1] == r.coins[0] - money.to_smallest(silver=2) and not r.made
          and not one_of(COIN_USED + COIN_BOUGHT, r.page), (given, r.coins, r.made, r.page))
    C.g.close()
    C = game("ally", ally=True)
    r = run(C, "I give Ilsa two silver.", "give Ilsa two silver",
            {"needs": [need("two silver coins", "from your coin purse")], "changes": [change(C, "npc_ally", "grateful", "coin")]})
    check("...a companion who is no permanent hire is no payee: refused with a coin_bought line, nothing asked of anyone, nothing moved",
          one_of(COIN_BOUGHT, r.page) and not r.question and unmoved(r), (r.page, r.question, r.coins))
    C.g.close()


def double_more():
    for tag, second, said, ruling in (
            ("toss", "toss the farmer a coin", "toss the farmer a coin",
             lambda C: {"needs": [need("a coin", PURSE)], "changes": [change(C, "farm893", "grateful", "coin")]}),
            ("bribe", "slip the guard a bribe", "slip the guard a bribe",
             lambda C: {"needs": [need("a bribe", PURSE)], "changes": [change(C, "guard893", "warmer", "coin")]})):
        C = game("double_" + tag)
        ws = C.ws
        line = f"I give the farmer five silver as a gift and {second}."
        gstep = ActionIntent(kind="give", item="five silver", target="farm893", summary="give the farmer five silver as a gift")
        ostep = ActionIntent(kind="other", summary=said)
        ws.plan_now, ws.step = [gstep, ostep], gstep
        coins = ws.player.character.coins
        with ws.operation("action:give", line):
            ws.on_give(gstep, line)
        gave = coins - ws.player.character.coins                     # the gift taken or declined, by the farmer's own leaning
        stub.act_ruling = {**BASE, **ruling(C)}
        ws.step = ostep
        k = len(shown)
        with ws.operation("action:other", line):
            ws.on_other(ostep, line)
        page = [t for kind, t in shown[k:] if kind != "narrate"]
        check(f"{line!r}: the hand-off reads only its own step's words, so the gift's five silver is never paid again and the give "
              f"path asks how much", gave in (0, money.to_smallest(silver=5)) and coins - ws.player.character.coins == gave
              and HOW_MUCH in page, (gave, coins - ws.player.character.coins, page))
        C.g.close()


def nouns():
    for tag, text, said in (("hand", "I flip a coin and catch it on the back of my hand.", "flip a coin and catch it on the back of my hand"),
                            ("tip", "I balance a coin on the tip of my finger.", "balance a coin on the tip of my finger")):
        C = game("noun_" + tag)
        r = run(C, text, said, {"needs": [need("a coin", PURSE)]})
        check(f"{text!r}: a pay word that is no verb of the step pays no one: the coin used, never refused", one_of(COIN_USED, r.page)
              and not one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
        C.g.close()
    for tag, said in (("one_hand", "flip a coin with one hand"), ("shout", "flip a coin and give a shout"), ("before", "give a shout and flip a coin"),
                      ("attention", "pay close attention and flip a coin"), ("hat", "tip my hat and flip a coin"),
                      ("open_hand", "flip a coin in my open hand and grin"), ("coin_flip", "give the coin a flip"),
                      ("comma", "give a loud shout, flip a coin"), ("air", "toss a coin in the air and give the crowd a bow"),
                      ("knuckles", "roll a coin over my knuckles and tip my hat"), ("catch", "toss a coin in the air and catch it in my other hand"), ("passed", "flip a coin and pass it from hand to hand"),
                      ("decide", "flip a coin to decide and give a shrug"), ("to_hand", "flip a coin from hand to hand"),
                      ("behind", "flip a coin, one hand behind my back"), ("give_up", "spin a coin and give up"), ("who", "flip a coin to see who pays")):
        C = game("other_verb_" + tag)
        r = run(C, f"I {said}.", said, {"needs": [need("a coin", PURSE)]})
        check(f"{said!r}: the pay word hands over no coin, so the coin is used, never refused", one_of(COIN_USED, r.page)
              and not one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
        C.g.close()
    C = game("each")
    r = run(C, "We each pay the guard a silver.", "each pay the guard a silver",
            {"needs": [need("a silver coin", PURSE)], "changes": [change(C, "guard893", "warmer", "coin")]})
    check("'each pay the guard a silver', his coin change in the ruling: handed off, what it is for asked", r.question.get("kind") == "coin_for"
          and unmoved(r), (r.question, r.page))
    C.g.close()
    C = game("other_verb_wave")
    r = run(C, "I flip a coin and give the guard a wave.", "flip a coin and give the guard a wave",
            {"needs": [need("a coin", PURSE)], "uses": [code(C, "guard893")]})
    check("'flip a coin and give the guard a wave', the guard in the ruling: a wave is no payment, the coin used", one_of(COIN_USED, r.page)
          and not one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
    C.g.close()
    for tag, said in (("it", "take a coin and hand it to the guard"), ("whom", "count out five silver and pay the laborer"),
                      ("wages", "take out five silver and give the laborer her wages"), ("ale", "take out a coin and pay for the ale"),
                      ("some", "give the guard something for his trouble"),
                      ("absent", "pay the ferryman with a coin"), ("debt", "take out five silver and pay the fine"),
                      ("in_silver", "pay my tab in silver"), ("beggar", "take a coin from my purse and give it to the beggar"),
                      ("bribe", "bribe the gate guard with a handful of silver"), ("over", "hand over five silver"), ("gate", "give the guard at the gate a silver"),
                      ("owed", "give the beggar all the coins I have"), ("digit", "take out 10 silver and give him 5"),
                      ("thousand", "give the merchant 1,000 gold"),
                      ("title", "pay the head guard a silver"), ("clerk", "bribe the court clerk with five silver"),
                      ("amount", "take out ten silver and give the merchant the full amount"),
                      ("owe", "take out ten silver and give the laborer what I owe"), ("few", "take out my coins and give the beggar a few"),
                      ("gift", "give five silver as a gift"), ("monk", "take a coin and give that to the monk"),
                      ("meal", "give the beggar a coin so he can buy a meal"), ("song", "give the bard a coin if he sings a song"),
                      ("silver_each", "take out my coins and give the guards a silver each"), ("village", "bribe the village head with ten gold"), ("two", "get out my coins and give him two"),
                      ("bag", "give the captain a bag of gold"), ("pouch", "hand the merchant a pouch with fifty silver in it"),
                      ("at_gate", "give a guard at the gate two gold"), ("pair", "give the messenger a letter and a silver"),
                      ("smile", "give him a smile and a gold"), ("three", "give the healer a nod, a smile and a gold coin"),
                      ("shiny", "give her a small, shiny silver coin"), ("hundred", "take out my gold and give him a hundred"),
                      ("bonus", "take out ten silver and give the crew a bonus"), ("penny", "open my purse and give the girl a penny"),
                      ("wink", "slip the guard a coin and give him a wink"), ("bard", "flip the bard a coin and tip my hat"),
                      ("bowl", "toss a coin in the beggar's bowl and give him a nod"), ("bar", "toss a silver on the bar and give the barmaid a wink"),
                      ("palm", "drop a silver into his waiting hand"), ("mended", "take out a silver and pay the cobbler who mended my hat"),
                      ("visit", "pay the head guard a visit and a silver"), ("over_alone", "count out three silver and hand over"),
                      ("symbol", "give the guard a coin & a nod"), ("plus", "give him a silver + a smile"), ("dash", "give the guard a coin - a nod"),
                      ("cut_off", "take out a coin, which I hand, reluctantly, to the guard"), ("dues", "count out ten silver and hand in my dues"),
                      ("change_hands", "a few coins change hands and the guard steps aside"), ("beggars", "put a coin in the beggars hand"),
                      ("outstretched", "drop a coin into the outstretched hand"), ("tab", "toss a coin to settle my tab and give the barkeep a nod"),
                      ("open_palm", "flip a coin into the open palm and tip my hat"), ("shake", "shake hands with the guard and slip him a coin"),
                      ("over_hand", "toss a coin over with one hand"), ("over_nod", "flip a coin, give the guard a nod and pass it over with my left hand"),
                      ("tossed_over", "toss a coin over and give him a nod"), ("toss_it", "flip a coin, give the bard a nod and toss it to him"), ("throw_it", "tip my hat, flip a coin and throw it in his hat"),
                      ("lose", "flip a coin to see who wins i lose so i pay him 5 gold"), ("cover", "flip a coin to see who pays and I lose so I cover the tab"),
                      ("look_slip", "give the coin a look and slip it to the guard"), ("wink_gp", "flip a coin and give the bard a wink and 5gp"),
                      ("without", "flip a coin and give him the lot without a glance"), ("coin_toss_to", "give the coin a toss to the bard"), ("the_one", "I'm the one who pays the barkeep a silver")):
        C = game("still_pays_" + tag)
        r = run(C, f"I {said}.", said, {"needs": [need("a coin", PURSE)]})
        check(f"{said!r}: still a payment to no one the ruling names, refused (Q45 a)", one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
        C.g.close()
    C = game("noun_his_hand")
    r = run(C, "I press a coin into the palm of his hand.", "press a coin into the palm of his hand", {"needs": [need("a coin", PURSE)]})
    check("'...the palm of his hand': 'hand' after a possessive is a noun, the press a hand word with no one the ruling names: the "
          "coin used", one_of(COIN_USED, r.page) and not one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
    C.g.close()
    for tag, text, said in (("adverb", "I quietly give the laborer five silver.", "quietly give the laborer five silver"),
                            ("third", "I give the laborer five silver.", "The player gives the laborer five silver"),
                            ("later", "I walk up to the laborer and hand her five silver.", "walk up to the laborer and hand her five silver")):
        C = game("verb_" + tag)
        r = run(C, text, said, {"needs": [need("five silver coins", BELT)]})
        check(f"a pay verb not first in the step ({said!r}), no one the ruling names: refused with a coin_bought line (Q45 a)",
              one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
        C.g.close()
        C = game("verb_paid_" + tag)
        r = run(C, text, said, {"needs": [need("five silver coins", BELT)], "changes": [change(C, "lab893", "grateful", "coin")]})
        check(f"...and with the laborer's coin change: handed off, f845's question asked", r.question.get("kind") == "coin_for"
              and unmoved(r), (r.question, r.page))
        C.g.close()
    C = game("slip_person")
    r = run(C, "I slip the guard a coin.", "slip the guard a coin", {"needs": [need("a coin", PURSE)], "uses": [code(C, "guard893")]})
    check("'I slip the guard a coin', the guard in the ruling's uses and no coin change: refused with a coin_bought line (Q45 a), "
          "nothing moved", one_of(COIN_BOUGHT, r.page) and unmoved(r), r.page)
    C.g.close()


def double():
    C = game("double")
    ws = C.ws
    line = "I give the farmer five silver as a gift and flip a coin."
    gstep = ActionIntent(kind="give", item="five silver", target="farm893", summary="give the farmer five silver as a gift")
    fstep = ActionIntent(kind="other", summary="flip a coin")
    ws.plan_now, ws.step = [gstep, fstep], gstep
    coins = ws.player.character.coins
    with ws.operation("action:give", line):
        ws.on_give(gstep, line)
    paid = coins - ws.player.character.coins
    stub.act_ruling = {**BASE, "needs": [need("a coin", PURSE)], "changes": [change(C, "farm893", "grateful", "coin")]}
    ws.step = fstep
    k = len(shown)
    with ws.operation("action:other", line):
        ws.on_other(fstep, line)
    page = [t for kind, t in shown[k:] if kind != "narrate"]
    check("'I give the farmer five silver as a gift and flip a coin': the give step pays once, the flip's coin change (no pay word in "
          "its own words) refused", paid == money.to_smallest(silver=5) and coins - ws.player.character.coins == paid
          and one_of(COIN_BOUGHT, page), (paid, ws.player.character.coins, page))
    C.g.close()


# ---------------------------------------------------------------- the player's coin used
def flips():
    C = game("flip")
    r = run(C, "I flip a coin to decide.", "flip a coin to decide", {"needs": [need("a coin", PURSE)]})
    check("'I flip a coin to decide', unrolled: a coin_used line, nothing made or moved", one_of(COIN_USED, r.page) and unmoved(r),
          (r.page, r.made, r.coins))
    check("...the narrator told the attempt in the step's own words, nothing lasting different",
          "the attempt to flip a coin to decide WORKS" in r.told and "Nothing lasting is different" in r.told, r.told[-400:])
    C.g.close()
    C = game("flip_rolled")
    with patch("engine.checks.roll", return_value=("success", 1)):
        r = run(C, "I flip a coin high and catch it on the back of my hand.", "flip a coin and catch it",
                {"sense": "cost", "stakes": {"check": "dexterity", "hard": "fair"}, "needs": [need("a coin", PURSE)]})
    check("...rolled: the roll on the page and no coin line, the narrator told the step's own words, nothing made",
          not one_of(COIN_USED, r.page) and any("Attempt: success" in x for x in r.page) and "the attempt to flip a coin and catch it"
          in r.told and unmoved(r), (r.page, r.told[-300:], r.made))
    C.g.close()
    C = game("my_copper")
    r = run(C, "I flip my last copper to decide.", "flip my last copper to decide", {"needs": [need("a copper coin", "")]})
    check("'my last copper' in the step's own words, the need with no where: the coin used, nothing made", one_of(COIN_USED, r.page)
          and unmoved(r), (r.page, r.made))
    C.g.close()
    C = game("pocket")
    r = run(C, "I flip a copper from my pocket.", "flip a copper from my pocket", {"needs": [need("a copper", "from your pocket")]})
    check("'from your pocket': the coin used, nothing made", one_of(COIN_USED, r.page) and unmoved(r), (r.page, r.made))
    C.g.close()
    for tag, text, said in (("toss", "I toss a coin into the fountain for luck.", "toss a coin into the fountain for luck"),
                            ("drop", "I drop a coin into the well and listen.", "drop a coin into the well and listen"),
                            ("pass", "I pass the stalls and flip a coin.", "pass the stalls and flip a coin"),
                            ("offer", "I offer a coin at the shrine.", "offer a coin at the shrine")):
        C = game("hand_" + tag)
        r = run(C, text, said, {"needs": [need("a coin", PURSE)]})
        check(f"{text!r}, a word that hands coin over but no one the ruling names: the coin used, never refused, nothing made",
              one_of(COIN_USED, r.page) and not one_of(COIN_BOUGHT, r.page) and unmoved(r), (r.page, r.made))
        C.g.close()


def as_today():
    for tag, text, said, n in (
            ("hide", "I hide my purse in my boot.", "hide my purse in my boot", need("your coin purse", "at your belt")),
            ("ring", "I take my silver ring from my pouch.", "take my silver ring from my pouch", need("my silver ring", "from your pouch")),
            ("your_gold", "I snatch your gold from the table.", "snatch your gold from the table", need("your gold", "on the table")),
            ("fountain", "I fish a coin out of the fountain.", "fish a coin out of the fountain", need("a coin", "from the fountain basin")),
            ("herpurse", "I take a coin from her purse.", "take a coin from her purse", need("a coin", "from her purse")),
            ("guardpurse", "I take a coin from the guard's purse at my belt.", "take a coin from the guard's purse at my belt",
             need("a coin", "from the guard's purse at your belt")),
            ("purse_of_silver", "I hold up a purse of silver from my belt.", "hold up a purse of silver from my belt",
             need("a purse of silver", "at your belt"))):
        C = game(tag)
        r = run(C, text, said, {"needs": [n]})
        check(f"none of this clause's, made as today: {said!r} ({n['name']}, {n['where']})", bool(r.made)
              and not one_of(COIN_USED + COIN_BOUGHT + NO_COIN, r.page) and r.coins[0] == r.coins[1], (r.made, r.page))
        C.g.close()


def empty():
    C = game("empty", coins=0)
    r = run(C, "I flip a coin to decide.", "flip a coin to decide", {"needs": [need("a coin", PURSE)]})
    check("an empty purse: refused with a lacks_good line for coin, nothing made", one_of(NO_COIN, r.page) and unmoved(r), (r.page, r.made))
    C.g.close()
    C = game("empty_bribe", coins=0)
    r = run(C, "I slip the guard a bribe.", "slip the guard a bribe",
            {"needs": [need("a bribe", PURSE)], "changes": [change(C, "guard893", "warmer", "coin")]})
    check("...and a bribe from it: the same, the guard never warmer, nothing asked", one_of(NO_COIN, r.page) and unmoved(r)
          and not r.question, (r.page, r.trust, r.question))
    C.g.close()


def second():
    C = game("second")
    ws, store = C.ws, C.store
    simlib.stood_beside(ws, "pc2", location=ws.player.location)
    with ws.operation("setup", "residents"):
        pl = store.load_place("trading_square")
        pl.residents = [*pl.residents, "guard893"]
        store.save_place(pl)
    r = run(C, "I slip the guard a bribe.", "slip the guard a bribe",
            {"needs": [need("a bribe", PURSE)], "changes": [change(C, "guard893", "warmer", "coin", actor="pc2")]}, actor="pc2")
    check("a second character, stood beside and not acting: their coin change refused with a coin_bought line, nothing paid from "
          "their purse or the host's, the guard as he was, nothing asked", one_of(COIN_BOUGHT, r.page) and unmoved(r)
          and not r.question, (r.page, r.coins, r.host, r.trust, r.question))
    C.g.close()


def taken_up():
    C = game("takeup")
    ws = C.ws
    text, said = "I slip the guard a bribe.", "slip the guard a bribe"
    step = ActionIntent(kind="other", summary=said)
    ws.plan_now, ws.step = [step], step
    with ws.operation("action:other", text):
        act.wait(ws, ws.acting, said, text)
    ws.present = [*[n for n in ws.present if n.id not in ("lab893", "guard893", "farm893")], *C.people]
    stub.act_ruling = {**BASE, "needs": [need("a bribe", PURSE)], "changes": [change(C, "guard893", "warmer", "coin")]}
    ws.step = None
    C.store.clear_question()
    coins, trust = ws.player.character.coins, regard.of(C.store.load_npc("guard893"), ws.acting).trust
    k = len(shown)
    with ws.operation("act:waiting", "I look around."):
        act.take_up(ws, ws.acting, "I look around.")
    page = [t for kind, t in shown[k:] if kind != "narrate"]
    check("an act taken up from waiting with a coin change: refused with a coin_bought line, nothing asked before the line typed is "
          "read, nothing moved", one_of(COIN_BOUGHT, page) and not C.store.load_question(ws.acting) and ws.player.character.coins == coins
          and regard.of(C.store.load_npc("guard893"), ws.acting).trust == trust and not act.waiting(ws, ws.acting), (page,))
    C.g.close()


# ---------------------------------------------------------------- the lines and the data
def data():
    T = told.T
    check("lacks_good's lines are the approved three", T.get("lacks_good") == LACKS, T.get("lacks_good"))
    check("coin_used's and coin_bought's lines are the approved three each", T.get("coin_used") == COIN_USED
          and T.get("coin_bought") == COIN_BOUGHT, (T.get("coin_used"), T.get("coin_bought")))
    check("told.yaml and act.yaml check clean", told.problems() == [] and act.problems() == [], (told.problems(), act.problems()))
    for key, broken in (("own_possessives", []), ("own_reach", 0), ("own_purse", ["purse", 3]), ("own_about", None),
                        ("payment_nouns", ["bribe", "bribe"]), ("money_words", ["pay", "sing"]), ("unpaid_things", []), ("clause_joins", ["and", True]),
                        ("thing_ends", ["with", True]), ("gestures", None), ("others_act", None), ("unpaid_marks", None), ("caught", ["Catch"]), ("one_coin", []), ("kept_phrases", ["in the air"]), ("kept_reach", 0), ("hand_nouns", ["one", "one"]), ("questions", "who"), ("coin_uses", [""]), ("coin_places", []), ("place_words", ["in", True]), ("coin_settles", ["to decide"]), ("pay_words", ["give" + chr(0x2014)]), ("hand_words", ["toss", 1])):
        with patch.dict(act.A, {key: broken}):
            found = [x for x in act.problems() if key in x]
        check(f"act.yaml {key}: refused at startup when malformed ({broken!r})", bool(found), act.problems())
        held = act.A.pop(key, None)
        try:
            found = [x for x in act.problems() if key in x]
        finally:
            if held is not None:
                act.A[key] = held
        check(f"act.yaml {key}: refused at startup when missing", bool(found))
    with patch.dict(act.A, {"hand_words": [*act.A["hand_words"], "give"]}):
        check("act.yaml pay_words and hand_words: a word in both is refused at startup",
              any("hand_words" in x for x in act.problems()), act.problems())


for name, fn in (("live", live), ("live_play", live_play), ("live_plain", live_plain), ("live_feel", live_feel),
                 ("live_person", live_person), ("bribe_open", bribe_open), ("bribe_climb", bribe_climb), ("bribe_words", bribe_words),
                 ("toll", toll), ("thing_bought", thing_bought), ("hire", hire), ("double", double), ("double_more", double_more),
                 ("nouns", nouns), ("flips", flips),
                 ("as_today", as_today), ("empty", empty), ("second", second), ("taken_up", taken_up), ("data", data)):
    case(name, fn)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
