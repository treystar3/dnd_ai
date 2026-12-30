"""(f1133 to f1136) What the mentor answers is found from what she knows, and never from words written for her; who is a she stays a she; nobody is
called a boy who has not said they are one; "you owe me" is not "I owe you"; and getting up to stretch is an act like any other. Six test
players, 2026-12-29: asked if she was scared she said "Come here, let me look at you", the words written for another question.
Run: python tools/sim/true_of_them_1133_test.py"""
import copy
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib                                                                                                # noqa: E402
simlib.install(simlib.Stub("warrior", 1133))
simlib.quiet_console()
from engine import act, act_outcome, mentor                                                                  # noqa: E402
from llm import gateway                                                                                      # noqa: E402
from llm.contracts import NPCVoice                                                                           # noqa: E402
from npc import authored, unasked, voiced                                                                    # noqa: E402

BAD, ASKED, COMES = [], [], []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


def generate(task, system, ask, schema, **k):
    if task == "npc_choose":                         # (f1167) which draft is said: the first
        return schema(best="A")
    ASKED.append(ask)
    return NPCVoice.model_construct(passage=COMES[(len(ASKED) - 1) % len(COMES)])


gateway.generate = generate
HER, KNOWS = mentor.M["npc"]["id"], {r["id"]: r for r in mentor.M["npc"]["knows"]}
npc = NS(id=HER, name="Maren Holt", said=[], gender="female", tier="significant", traits=[], speech=None, concern="")


def answers(line, *ids, comes=('"All right." Maren nods.',), theirs=""):
    """What she says to a line that asks for these rows outright, and what the calls were asked."""
    ASKED.clear()
    COMES[:] = comes
    voice = voiced.Voice(label="Maren", head="Maren Holt.", own=mentor.M["npc"]["own"], pronoun="she", said=line, theirs=theirs,
                         know=tuple((i, KNOWS[i]["text"]) for i in ids), asked=frozenset(ids), says={i: KNOWS[i]["says"] for i in ids if "says" in KNOWS[i]})
    reply = NS(heard_as="question", intent="small_talk", reveals=[*ids], speech="", they_answered="", they_are_clear=False)
    return unasked.answer(npc, reply, voice, {})


answers("were you scared?", "nearly")
check("1. asked for what she has words for, she is given what she knows and not the words", KNOWS["nearly"]["text"] in ASKED[0] and "let me look at you" not in ASKED[0], ASKED[0][-900:])
check("...and it is drafted as often as anything else she says", len(ASKED) >= int(unasked.U["drafts"]), len(ASKED))
check("...of anyone written in data: no row's words reach the call that finds them", not [i for i, r in KNOWS.items() if "says" in r and "{" not in r["says"] and len(r["says"].split()) > 6 and (answers("So?", i), r["says"] in " ".join(ASKED))[1]])
HE, SHE = '"It was Ansa Pike\'s. He was the worst teacher I ever had." Maren turns the wood over.', '"It was Ansa Pike\'s. She said that I hit like a door." Maren turns the wood over.'
check("2. of drafts, the one that has her teacher right is hers", answers("Whose sword is that?", "K2", comes=(HE, HE, SHE)) == SHE)
wrong = lambda text, you="": authored.miscalled(HER, text, you)
check("...a man who comes into it is a he", wrong("It was Ansa's. A man came down the street and he wanted it.") == [] and wrong("Dov has the map. She says that he can't read it.") == [] and wrong("Ansa taught me. She was quick.") == [])
check("...and the one with the map is no she", wrong("Dov has the map. She can't read it.") != [])
check("3. nobody is a boy or a girl to her before they have said so", all(wrong(t) for t in ("That's my boy.", "Good girl.", "Easy, lad.", "Then you're a man of your word.", "You are a brave woman.")) and wrong("That's my boy.", "he") == [] and wrong("Good girl.", "she") == [] and wrong("Good girl.", "he") != [])
check("...what she was herself is hers to say", wrong("I was a girl then, and I scraped hides.") == [] and wrong("My brother was a boy of six.") == [])
check("...and so is what somebody else was (f1148)", all(wrong(t) == [] for t in ("Wilf was a good boy.", "Dov's a good lad, really.", "He's my boy, Wilf.")) and wrong("Wilf would say so. Good girl.") != [])
check("...and with somebody else in the sentence, the one called so is still the one spoken to", all(wrong(t) for t in ("That was a good hit, lad.", "He's down, lad.", "Dov's late, lad.")) and wrong("If you see Dov, tell him he's a good lad.") == [])
check("...nor by the back door, spoken of as anybody (f1149)", wrong("That's a lot of talk for someone who just faced a troll and kept his head.") != [] and wrong("Not bad for somebody who dropped her sword.", "she") == []
      and all(wrong(t) == [] for t in ("Ansa was someone who kept her word.", "That's a lot of talk for someone who just faced a troll.", "She was someone who sang to her mule.")))
BLOCK = copy.deepcopy(mentor.M["npc"])
BLOCK["knows"] = [{k: v for k, v in r.items() if k != "when"} for r in BLOCK["knows"] if "{" not in r["text"] + r.get("says", "")]
near = lambda line: [i for i, _ in authored.known_lines(BLOCK, line).rows if i]
check("4. \"you owe me\" is not thanks", "thanks" not in near("you owe me one") and "thanks" in near("I owe you one"), (near("you owe me one"), near("I owe you one")))
check("...and who is to teach whom is the same, asked two ways", not authored._swaps("I want you to teach me to fight", "Can you teach me to fight?") and authored._swaps("Shall I teach you to fight?", "Can you teach me to fight?"))
own = lambda text: act_outcome.private_action(text, NS(rows=[]), act.A["private_actions"], self_only=True)
check("5. getting up is an act of the character's own, with another or by itself", own("I get up and stretch") and own("I stand up slowly") and own("I yawn and get to my feet") and own("I stretch my legs"))
check("...and is no word for anything it does to the world", not own("I get up and take the lantern") and not own("I stand up the ladder") and not own("I stretch my rope"))
HOLDS = unasked.U["not_known"].split(",")[0]
says_so = lambda line, *ids: (answers(line, *ids), HOLDS in ASKED[0])[1]
check("6. asked if something is there, or where it is, she is told that what she does not know of she says she does not know of (f1137)",
      all(says_so(x, "where_wood") for x in ("is there a stream nearby?", "any mushrooms around here?", "Do you see any tracks?", "show me", "Where can I get water?")))
check("...and asked about herself she is not", not any(says_so(x, "nearly") for x in ("were you scared?", "Do you miss her?", "What are you making?", "You were there for me.")))
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
sys.exit(1 if BAD else 0)
