"""(f1056, and the scene's half of f1057) A day with the mentor is played from its table (data/world/mentor.yaml day, gives, saw, keepsakes),
and she goes along as herself (docs/design/87_maren_a_mentor.md). The class is a person of the world who has a thing to say or to hand over
at an event the engine tells of, once to each character, and who goes along with one: her record stands where they stand, one of the people
present like any other. Held, through whole inputs, her words the table's own (the call made to fail, so the written lines are said):
0. the startup check: the table is sound; a word an event does not bring, a figure that is not there, a hand-over with no words of its
   own, a last row that may not hold, a keepsake or an activity left out are each refused, for rows of the test's own;
1. for anybody: of two things due from one person to one character the later is said; another person's, and another character's, stand;
   a thing due from a step on the map is said at that step;
2. the day by typed lines: the approach, the signing, the taking (she goes along, the draught in hand), the wood, the pack found, that
   she stands by, a killing blow caught, again, no running, no talking, the pack dead by the character alone, the hides, the troll, her
   draught, the word, the troll dead, the fire, the guild house shut, paid the next morning with the keepsake their fight earned, and the
   visits after; each row is said once, nothing is handed over twice, and she is one person in one place all day;
3 to 9. the same by the pane, in another order, by two characters, from an older save and without her: day_more_1056_test.py;
10. what she keeps of the day is written on her record when it happened, of the character by id.
Run: python tools/sim/day_1056_test.py"""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import (DAY, HALL, HER, INN, M, ORDER, SQUARE, WOOD, by_her, check, draughts, find, finish, fought, game, here, hers, line, lines_of, paid,
                       pane, put, row, simlib, skin, stage, to_board, told, until_held, visit, win, words)
from engine import clock, data_check, ground_words, mentor, regard
from npc import unasked
from npc.models import NPC


# ---------------------------------------------------------------- 0. the startup check
def refused(**change):
    return data_check.day_problems({**M, **change})


check("0. her table is sound", data_check.day_problems() == [], data_check.day_problems())
ROW = {"id": "x", "when": {"event": "hall"}, "happened": "A thing has happened.", "tells": [{"tell": "one thing", "line": "One thing."}]}
for name, r, word in (
        ("a word its event does not bring", {**ROW, "when": {"event": "hall", "held": True}}, "held"),
        ("a word no moment has", {**ROW, "when": {"event": "hall", "rain": True}}, "rain"),
        ("an event nothing tells of", {**ROW, "when": {"event": "weather"}}, "weather"),
        ("a figure no moment has", {**ROW, "happened": "It rained {drops}."}, "drops"),
        ("a figure its `when` does not make sure of", {**ROW, "happened": "She caught you {times}."}, "times"),
        ("an answer nobody was asked for", {**ROW, "happened": "You said {buy}."}, "buy"),
        ("a dash", {**ROW, "happened": "A thing \u2014 it happened."}, "dash")):
    got = refused(day=[*M["day"], r])
    check(f"...it refuses {name}", any(word in p for p in got), got)
GIVE = M["gives"][0]
for name, change, word in (
        ("a hand-over with no words of its own", {"gives": [{k: v for k, v in GIVE.items() if k != "note"}]}, "note"),
        ("...of a thing that is no good", {"gives": [{**GIVE, "item": "moonbeam"}]}, "moonbeam"),
        ("...at an event nothing tells of", {"gives": [{**GIVE, "when": {"event": "weather"}}]}, "weather"),
        ("a last thing seen that may not be true", {"saw": {**M["saw"], "best": M["saw"]["best"][:1]}}, "best"),
        ("a last keepsake that may not be", {"keepsakes": M["keepsakes"][:1]}, "keepsakes"),
        ("a keepsake with no reason", {"keepsakes": [{k: v for k, v in M["keepsakes"][-1].items() if k != "because"}]}, "because"),
        ("a stay that is no number of days", {"stays": {"met": 10, "done": "long"}}, "stays")):
    got = refused(**change)
    check(f"...it refuses {name}", any(word in p for p in got), got)

# ---------------------------------------------------------------- 1. for anybody
g, ws = game("day_1056_anybody", location=INN)
with ws.operation("test", ""):
    for nid in ("orla_x", "tam_x"):
        n = NPC(id=nid, name=nid[:4].strip("_").title(), people="human", role="farmer", location=INN, traits=[], trust=50)
        ws.store.save_npc(n)
        ps = ws.store.load_place(INN)
        ps.residents = [*ps.residents, nid]
        ws.store.save_place(ps)
    ws.reread_here()
    ws.refresh_present()
MOMENTS = {k: unasked.Moment(id=k, happened=f"{k} has happened.", tells=(unasked.Tell(k, (), f"So, {k}."),)) for k in ("rain", "hail", "snow")}
with ws.operation("test", ""):
    ws.remark_due("orla_x", MOMENTS["rain"], of=ws.acting)
    ws.remark_due("tam_x", MOMENTS["snow"], of=ws.acting)
    ws.remark_due("orla_x", MOMENTS["hail"], of=ws.acting)
check("1. of two things due from one person to one character the later is said, and another's stands",
      [(r["speaker"], r["moment"].id) for r in ws.remarks] == [("tam_x", "snow"), ("orla_x", "hail")], ws.remarks)
two = simlib.stood_beside(ws, "vessa")
real_characters = ws.characters
ws.characters = lambda: [ws.player.character, two.character]
with ws.operation("test", ""):
    ws.remark_due("tam_x", MOMENTS["rain"], of="vessa")
check("...and what is due to another character stands beside it", len(ws.remarks) == 3, ws.remarks)
del ws.player_of
ws.characters = real_characters
ws.remarks = []
_tick = ws.orenna_tick
ws.orenna_tick = lambda: ws.remark_due("orla_x", MOMENTS["hail"], of=ws.acting)
ws.play(f"#goto {SQUARE}")
o = len(ORDER)
with ws.operation("test", ""):
    n = ws.store.load_npc("orla_x")
    n.location = INN
    ws.store.save_npc(n)
got = pane(ws, f"#goto {INN}")
check("...a thing due from a step on the map is said at that step, and is not kept for the next input", "So, hail." in words(got, "says") and not ws.remarks, (got, ws.remarks))
ws.orenna_tick = _tick
g.close()

# ---------------------------------------------------------------- 2. the day, typed
g, ws = game("day_1056_typed")
COUNT = []
got = line(ws); COUNT.append(here(ws))
check("2. she comes over and says who she is", told(ws) == ["meet"] and "Maren Holt." in by_her(got) and stage(ws) == "met", (told(ws), got))
got = to_board(ws); COUNT.append(here(ws))
check("...at the signing she tells of the wolf hunt", told(ws)[-1] == "signed" and lines_of(row("signed")) in by_her(got) and stage(ws) == "board", (told(ws), got))
got = line(ws, "I take the wolf hunt.", kind="accept_quest", item="1"); COUNT.append(here(ws))
check("...at the taking she goes along with them, her stay's date cleared", stage(ws) == "hunt" and ws.mentor_along() == ws.acting and hers(ws).stays_until == 0,
      (stage(ws), ws.mentor_along(), hers(ws).stays_until))
check("...the draught is handed over by the game's own word, and then her words of it", draughts(ws) == 1 and ws.player.mentor["given"] == ["draught"]
      and "hands you a healing draught" in words(got, "note") and lines_of(row("taken")) in by_her(got), got)
check("...the posting is off the board, and nothing of hers is in the party", not ws.player.mentor.get("posting") and not ws.player.party)
got = line(ws, "I head to the Greywood.", kind="move", destination=WOOD); COUNT.append(here(ws))
check("...in the wood she tells how wolves are looked for, and asks what they will buy", ws.player.location == WOOD and lines_of(row("arrive")) in by_her(got), got)
check("...she stands there with them, seen at her carving", hers(ws).location == WOOD and "kindling" in next(n.activity for n in ws.present if n.id == HER),
      [(n.id, n.activity) for n in ws.present])
with ws.operation("test", ""):
    her = next(n for n in ws.present if n.id == HER)
    regard.own(her, ws.acting).answers["buy"] = {"words": "a pair of dry boots", "minute": ws.minutes}
    ws.store.save_npc(her)
got = find(ws); COUNT.append(here(ws))
f = ws.combat.fight
check("...the search finds as many wolves as the contract is for, who do not lose heart", [e.name for e in f.enemies()] == ["wolf 1", "wolf 2", "wolf 3"]
      and all(e.yields_at == 0 and e.behaviors.get("fearless") for e in f.enemies()), [e.name for e in f.enemies()])
check("...she stands by and holds the floor", f.floor_holder == HER and f.mentor and not any(x.id == HER for x in f.fighters), (f.floor_holder, f.mentor))
P1 = ground_words.say("stands_by", mentor=mentor.NAME)
check("...the pane's line that she will not fight this one is told before anything she says", P1 in words(got, "note")
      and words(got).index(P1) < words(got).index("I step in if you're dying."), got)
check("...and she says where she is", lines_of(row("found")) in by_her(got), got)
got = until_held(ws, 1)
check("...a killing blow is caught, and she says to drink the draught they carry", told(ws)[-1] == "floor" and lines_of(row("floor", draught=True)) in by_her(got), (told(ws), got))
check("...no second is handed to one who carries it", draughts(ws) == 1 and ws.player.mentor["given"] == ["draught"], ws.player.mentor["given"])
got = until_held(ws, 2)
check("...caught again, she counts it", told(ws)[-1] == "floor_again" and "That's twice." in by_her(got), (told(ws), got))
rnd = ws.combat.fight.round
got = fought(ws, "I run for it.", kind="flee")
check("...running is refused before it is tried, by the pane, and by her in her own words", ws.combat.fight.round == rnd
      and ground_words.say("no_flight") in words(got, "note") and lines_of(row("no_run")) in by_her(got), got)
got = fought(ws, "Good dog, easy now.", kind="talk", target="e0", approach="persuade")
check("...so is talking a wolf out of it", ws.combat.fight.round == rnd and ground_words.say("no_words") in words(got, "note"), got)
got = fought(ws, "Maren, what do I do?", kind="talk", target="", approach="")
check("...a line to her in the fight takes no round, and she is the one who hears it", ws.combat.fight.round == rnd and ws.last_spoken == HER, (ws.last_spoken, got))
got = win(ws); COUNT.append(here(ws))
check("...the pack dead, the lesson's stage is the hides", ws.combat is None and stage(ws) == "harvest", (stage(ws), got))
saw = ws.player.mentor["saw"]
check("...what she saw of the fight is on the character's own record", saw["downs"] == 2, saw)
check("...she tells what they did best, what to do better, and of the hides", told(ws)[-1] == "wolvesdown" and "I had to catch you twice." in by_her(got)
      and "Upwind." in by_her(got), by_her(got))
got = skin(ws); COUNT.append(here(ws))
f = ws.combat.fight
check("...the hides off, the troll comes, and she is a fighter of it", f.mentor_troll and f.mentor_ally.id == HER and f.floor_holder == HER and f.no_rewards
      and "You are still wiping the knife when" in words(got, "narrate") and lines_of(row("troll")) in by_her(got), got)
rnd = f.round
check("...there is no way out of it", ground_words.say("no_flight") in words(fought(ws, "I run.", kind="flee"), "note") and ws.combat.fight.round == rnd)
got = fought(ws, "I set my guard.", kind="defend")
check("...its blow lands on her, her draught rolls over to them, and she asks for it", ws.player.mentor["given"] == ["draught", "hers"] and draughts(ws) == 2
      and "has rolled over to you" in words(got, "note") and lines_of(row("hurt")) in by_her(got), (ws.player.mentor["given"], draughts(ws), got))
fought(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
check("...given to her, it is out of their pack", draughts(ws) == 1, draughts(ws))
got = fought(ws, "I set my guard.", kind="defend")
check("...she has the troll held, and waits to be told that they are clear", ws.combat.fight.waits_on_word and lines_of(row("held")) in by_her(got), got)
got = fought(ws, "I'm clear! Do it!", kind="talk", target="", approach="")
check("...what they then say to nobody by name is said to her", ws.last_spoken == HER, got)
put(ws, lambda f: setattr(f, "mentor_word", True))
got = fought(ws, "I set my guard.", kind="defend")
check("...told so, she kills it", ws.combat is None and ws.player.mentor["troll_done"], got)
check("...and thanks them for the draught", ws.player.mentor["gave_draught"] and lines_of(row("trolldead", gave_draught=True)) in by_her(got), by_her(got))
got = line(ws, "I rest here for an hour.", kind="wait", wait_minutes=60); COUNT.append(here(ws))
check("...an hour by the fire, and she tells whose the sword was", lines_of(row("fire", event="rested")) in by_her(got), got)
line(ws, "I rest here until evening.", kind="wait", wait_minutes=(600 - ws.minutes) % DAY or 60)
got = line(ws, "I walk back to the guild house in Parth.", kind="move", destination=HALL); COUNT.append(here(ws))
check("...the guild house after the clerk has gone home: she says when they are paid, and asks what to tell her brother",
      ws.player.location == HALL and lines_of(row("evening")) in by_her(got), (ws.minutes, got))
check("...no word of a hunt in it is said a second time", not [x for x in told(ws) if told(ws).count(x) > 1], told(ws))
line(ws, "I go to the Tilted Plough.", kind="move", destination=INN); COUNT.append(here(ws))
check("...after the troll she is left at the guild house, at home there again", hers(ws).location == HALL and ws.mentor_along() == "", (hers(ws).location, ws.mentor_along()))
with ws.operation("test", ""):
    ws.store.meta.minutes = DAY + 120                          # ten the next morning
    ws.refresh_present()
line(ws, "I go to the guild hall.", kind="move", destination=HALL)
got = paid(ws)
check("...paid, the lesson is over", stage(ws) == "done" and 0 <= ws.minutes - ws.player.mentor["paid"] < 60 and not mentor.has_contract(ws.player),
      (stage(ws), ws.player.mentor.get("paid"), ws.minutes, got))
check("...the keepsake is the one their own fight earned, in the pack and in her words", ws.player.mentor["keepsake"] == "hare"
      and "You have a small wooden hare." in words(got, "note") and "It's a hare. It's yours. It was going to be better. You went down twice" in by_her(got), (ws.player.mentor.get("keepsake"), got))
kept = [i for i in ws.player.character.key_items if "hare" in i.name]
check("...one thing, which says why", len(kept) == 1 and "you went down twice" in kept[0].description, kept)
check("...she stays some days yet", clock.day(hers(ws).stays_until) == clock.day(ws.minutes) + M["stays"]["done"], (hers(ws).stays_until, ws.minutes))
check("...and is not gone", not hers(ws).gone and hers(ws).location == HALL)
was = len(told(ws))
got = visit(ws, DAY + 240)
check("...the same day she has said what she had to", len(told(ws)) == was and not by_her(got), (told(ws), got))
got = visit(ws, 2 * DAY + 240)
check("...a day on she asks after what they were going to buy", told(ws)[-1] == "bought" and lines_of(row("bought"), buy="a pair of dry boots") in by_her(got), (told(ws), got))
with ws.operation("test", ""):
    her = next(n for n in ws.present if n.id == HER)
    regard.own(her, ws.acting).answers["brother"] = {"words": "that she fought a troll", "minute": ws.minutes - 4 * DAY}
    ws.store.save_npc(her)
got = visit(ws, 3 * DAY + 240)
check("...her brother has answered", told(ws)[-1] == "answered" and lines_of(row("answered")) in by_her(got), (told(ws), got))
got = visit(ws, hers(ws).stays_until - DAY + 240)
check("...and on her last day she is packed, and says where she goes", told(ws)[-1] == "going" and lines_of(row("going")) in by_her(got), (told(ws), got))
check("...one of her, all day long", all(c == 1 for c in COUNT[:-1]) and COUNT[-1] == 0, COUNT)
check("...each thing said once, nothing handed over twice", len(set(told(ws))) == len(told(ws)) and ws.player.mentor["given"] == ["draught", "hers", "keepsake"],
      (told(ws), ws.player.mentor["given"]))
check("...and nobody died of it", ws.player.character.deaths == 0)
MEM = [m["text"] for m in simlib.remembered(ws.store, HER, subject=ws.acting)]
check("10. what she keeps of the day: the wolves, how often she caught them, the draught, the hand-in, of the character by id",
      all(any(w in m for m in MEM) for w in ("killed the wolves", "twice", "healing draught into me", "handed in that first contract")), MEM)
g.close()
finish()
