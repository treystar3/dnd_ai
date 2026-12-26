"""(f997) One shared word proved that someone told a fact: "What would I know about the quarry?" counted as telling that wolves were
seen near it. A fact now needs two of its telling words said (one when it has only one), three when it is long; the reply to several
people is held to the same rule.
Run: python tools/sim/shared_word_997_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 997)
simlib.install(stub)
simlib.quiet_console()
from npc import life
from world.loader import Fact

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


FACT = "Wolves were seen near the quarry."
DODGE = "What would I know about the quarry?"
check("a speech that shares one word of a fact does not tell it", life.carries(DODGE, FACT) is False)
check("...one that says two of its words does", life.carries("Aye, wolves by the quarry.", FACT) is True)
check("...the same on another fact", life.carries("The miller keeps to himself.", "The miller waters his flour with chalk.") is False
      and life.carries("The miller puts chalk in it.", "The miller waters his flour with chalk.") is True)
check("...an empty speech, or a fact with no telling word, tells nothing", life.carries("", FACT) is False and life.carries("The old red cow.", "The old red cow.") is False)

# ---- facts of one to sixteen telling words, with none, one, two and all of them said
WORDS = ("amber bronze candle dagger ember falcon garnet harbor island juniper kettle lantern marble needle orchard pepper").split()
SAID = ("none", "one", "two", "all")
NEEDED = {1: 1, 2: 2, 3: 2, 4: 2, 8: 2, 16: 3}
table = {}
for n in NEEDED:
    fact = "The " + " ".join(WORDS[:n]) + "."
    for label, k in zip(SAID, (0, 1, 2, n)):
        table[n, label] = (min(k, n), life.carries("It is " + " ".join(WORDS[:min(k, n)]) + " and so on.", fact))
print("telling words | " + " | ".join(SAID), file=sys.__stdout__)
for n in NEEDED:
    print(f"{n:>13} | " + " | ".join(f"{str(table[n, s][1]):<5}" for s in SAID), file=sys.__stdout__)
wrong = {key: v for key, v in table.items() if v[1] is not (v[0] >= NEEDED[key[0]])}
check("each size of fact needs one, two, two, two, two and three of its words", not wrong, wrong)
check("a fact of a single telling word is still tellable", life.carries("A candle, yes.", "The candle.") is True)

# ---- in play: the reply to one person and the reply to two, held to the one rule
game = simlib.campaign("shared_word_997", minutes=600, location="guild_house")
ws, store = game.scene, game.store
ws.enter("guild_house")
c1, c2 = simlib.two_characters(ws)
npc = sorted((n for n in ws.present if n.role not in ("guild_clerk", "guild_master")), key=lambda n: n.id)[0]
fact = Fact(id="quarry_997", text=FACT, known_by=[])
real = life._request


def with_fact(*a, **k):
    prompt, facts, recent = real(*a, **k)
    return prompt, [fact], recent


life._request = with_fact


def one(speech):
    stub.reply_extra = {"speech": speech, "reveals": [fact.id]}
    _reply, revealed = life.converse(npc, store, ws.world, ws.catalog, [], "Anything about the quarry?", who=c1.id)
    stub.reply_extra = None
    return revealed


def many(speech):
    stub.a_NPCReplyMany = lambda u, k: {"speech": speech, "intent": "share", "reveals": [fact.id], "answers": [{"to": c1.id}, {"to": c2.id}]}
    _reply, revealed = life.converse_many(npc, store, ws.world, ws.catalog, [], [(c1.id, "the stranger", "Anything about the quarry?"),
                                                                                (c2.id, "their friend", "Yes, what of it?")])
    del stub.a_NPCReplyMany
    return revealed


got = (one(DODGE), one("They say wolves were up at the quarry."))
check("a reply to one person: a dodge reveals nothing, a telling reveals the fact", got == ([], [fact.id]), got)
got = (many("Why would the quarry trouble me?"), many("Folk saw wolves above the quarry."))
check("a reply to two people: the same", got == ([], [fact.id]), got)
life._request = real
game.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
