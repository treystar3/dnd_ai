"""(f1168) Asked to leave the character to themselves, she does, and her words are found from that. A test player wrote "dont come with me please": the game
had it that she kept away, and she was heard to say that she was staying with them. And a child of her own, that nothing says she has, is a fault.
Run: python tools/sim/given_what_they_ask_1168_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check, line                                                                       # noqa: E402

from npc import authored, unasked, voiced                                                                    # noqa: E402

ASKED = []
was = unasked.passage


def passage(npc, moment, voice, *a):
    ASKED.append((moment, voice))
    return was(npc, moment, voice, *a)


unasked.passage = passage
voiced.V["enabled"] = True
g, ws = m.game("given1168")
m.to_wood(ws)


def said(text):
    ASKED.clear()
    line(ws, text, kind="talk", target=HER, speech=text)
    return ASKED[-1] if ASKED else (None, None)


LET = unasked.U["let_be"]
for text in ("dont come with me please", "I'd like to be by myself for a bit", "leave me alone"):
    moment, voice = said(text)
    check(f"1. what the game has settled is what her words are found from: {text}", moment and voice.let_be == "apart" and moment.bears in (("alone",), ("alone_after",))
          and moment.decided.startswith(LET["known"][:30]), moment and (voice.let_be, moment.bears, moment.decided))
    check("...with nothing else of hers beside it", moment and len(moment.know) == 1 and "party" not in moment.know[0], moment and moment.know)
moment, voice = said("be quiet")
check("2. asked for no talk, she is told that much and hands over nothing", moment and voice.let_be == "quiet" and not moment.know and moment.decided.startswith(LET["quiet"][:30]), moment and (voice.let_be, moment.know, moment.decided))
for text in ("Maren, are you all right?", "will you come with me?"):
    moment, voice = said(text)
    check(f"3. any other line is answered as it was: {text}", moment and not voice.let_be and not any(x[:30] in moment.decided for x in LET.values()), moment and moment.decided)

for words, want in (("I have a name for my kid too. I just don't get to see her face.", "kid"), ("My mother was a washerwoman.", "mother"), ("I had a husband once.", "husband"), ("I've got two sons in Harrow.", "sons"),
                    ("My brother would hate this.", ""), ("Good work, kid.", ""), ("I never had kids.", ""), ("She's lucky to have a father like you.", ""), ("Is your mother well?", "")):
    got = authored.own_kin(HER, words)
    check(f"4. nobody is hers that nothing written of her holds: {words}", bool(got) == bool(want) and (not want or f" {want} " in got[0]), got)
check("...nor are you a man by what you will be", authored.miscalled(HER, "A big day for her. You’ll be a fine man to walk her to it.") != [] and authored.miscalled(HER, "You'll be a big help.") == [])
check("...and nobody the world made is held to it", not authored.own_kin("nobody", "My mother was a washerwoman."))
g.close()
m.finish()
