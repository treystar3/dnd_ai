"""(f1167) What a reply made of a line reaches the words it is given in: asked how to write a word, she had understood it, and none of her three drafts did."""
import sys
sys.path.insert(0, ".")
from types import SimpleNamespace as NS
import simlib
simlib.install(simlib.Stub("warrior", 1167))
simlib.quiet_console()
from engine import mentor                                                                  # noqa: E402
from npc import unasked, voiced                                                            # noqa: E402
import re                                                                                  # noqa: E402

BAD = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


for text, want, name in (("The stranger wants to learn how to write 'proud'.", "You want to learn how to write 'proud'.", ""),
                         ("The stranger's daughter wrote to them; the stranger is glad.", "Your daughter wrote to you; you are glad.", ""),
                         ("Jo wants space after the fight.", "You want space after the fight.", "Jo"),
                         ("Jo has a brother. Jo wants him home.", "You have a brother. You want him home.", "Jo"),
                         ("They asked about keeping the skins.", "You asked about keeping the skins.", ""), ("John owes Jo a drink.", "John owes you a drink.", "Jo"), ("", "", ""),
                         ("The stranger is checking their gear for damage.", "You are checking your gear for damage.", ""), ("The stranger's sister gave them a hat they like.", "Your sister gave you a hat you like.", ""),      # (f1183)
                         ("The stranger asked them to hold the rope.", "You asked them to hold the rope.", ""), ("The stranger wants me to look at my net.", "You want them to look at their net.", ""),
                         ("The stranger is curious about my rank and why I'm paired with them.", "You are curious about their rank and why they are paired with you.", ""),
                         ("The stranger is named Jo; they carry a bow and have a cold.", "You are named Jo; you carry a bow and have a cold.", "Jo"), ("The stranger always carries bread and is tired.", "You always carries bread and are tired.", ""),
                         ("The stranger watches the river and fishes.", "You watch the river and fishes.", "")):
    got = unasked.meant(NS(remember=text), name)
    check(f"1. told to the one who said it: {text}", got == want, got)

ASKED = []
unasked.passage = lambda npc, moment, *a: ASKED.append(moment.decided) or '"Right."'
npc = NS(id="maren", name="Maren Holt", said=[], gender="female", concern="")


def decided(said, **k):
    voice = voiced.Voice(label="Maren", head="Maren Holt.", own=mentor.M["npc"]["own"], pronoun="she", said=said)
    ASKED.clear()
    unasked.answer(npc, NS(**{"speech": "Right.", "heard_as": "asks_them", "intent": "share", "reveals": [], "remember": "", "they_are_clear": False, "they_answered": "", **k}), voice, {})
    return ASKED[0]


got = decided("can you show me how to write proud", remember="The stranger wants to learn how to write 'proud'.")
check("2. her words are found from what she made of the line, as hers", "She takes it so: You want to learn how to write 'proud'." in got, got)
check("...and asked to show how, she is not told to say that she has not seen it", "KNOW does not hold" not in got, got)
check("...nothing noted, nothing told", "takes it so" not in decided("hm"), decided("hm"))
check("...nor of the word she waited on", "takes it so" not in decided("im clear", remember="The stranger is clear.", they_are_clear=True))
after = lambda x: bool(re.search(unasked.U["asks_after"], x, re.I))
for x, want in (("show me how to hold it", False), ("can you show me how that works", False), ("can you hear me", False), ("can you see any tracks", True), ("can you show me the inn", True), ("show me the way out", True)):
    check(f"3. asks whether a thing is there, or not: {x}", after(x) == want)
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
sys.exit(1 if BAD else 0)
