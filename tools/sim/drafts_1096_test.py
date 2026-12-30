"""(f1096) What one written in data says is drafted several times and the best is shown: the draft that misses least, and of those that miss nothing the
one least worn by what was said before. Where their words are given them, and for townspeople, it is asked once, as before."""
import copy
import sys
from dataclasses import replace
sys.path.insert(0, ".")
from types import SimpleNamespace as NS
import simlib
simlib.install(simlib.Stub("warrior", 1096))
simlib.quiet_console()
import config                                                                              # noqa: E402,F401
import llm.gateway as gateway                                                              # noqa: E402
from engine import data_check, mentor                                                      # noqa: E402
from llm.contracts import NPCVoice                                                         # noqa: E402
from llm.gateway import LLMError                                                           # noqa: E402
from npc import unasked, voiced                                                            # noqa: E402

BAD = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


ASKED, COMES = [], []


CHOICE = []                                                      # (f1167) what the reading of the drafts answers, and what it was asked


def generate(task, system, ask, schema, **k):
    if task == "npc_choose":
        CHOICE.append(system + "\n" + ask)
        if not CHOICE[0]:
            raise LLMError("the model server cannot be reached")
        return schema(best=CHOICE[0])
    ASKED.append(ask)
    text = COMES.pop(0) if COMES else None
    if text is None:
        raise LLMError("the model server cannot be reached")
    return NPCVoice.model_construct(passage=text)


gateway.generate = generate
OWN = mentor.M["npc"]["own"]
npc = NS(id="maren", name="Maren Holt", said=["Good. I like being asked."], gender="female", tier="significant", traits=[], speech=None, concern="")
voice = lambda **k: voiced.Voice(**{"label": "Maren", "head": "Maren Holt.", "own": OWN, "pronoun": "she", **k})
IT = unasked.Moment("beside", "You have been sitting with Maren a good while.", around="a tree", tells=(unasked.Tell("one thing out of today", ("flask",)),), shape=("words_act",))


def said(*comes, of=IT, **k):
    ASKED.clear()
    COMES[:] = comes
    return unasked.passage(npc, of, voice(**k), {})


THREE = ('"You had the bottle out early." Maren turns the wood over.', '"You had the flask out before I asked." Maren turns the wood over.', '"Good. I like being asked. The flask was yours." Maren turns the wood over.')
check("1. three drafts are asked for, all with the same request", said(*THREE) == THREE[1] and len(ASKED) == 3 and len({*ASKED}) == 1, (len(ASKED), {*ASKED}))
check("...of two that hold what she had to say, the one less like what she has said before", said(THREE[2], THREE[1], THREE[0]) == THREE[1])
check("...one that every draft leaves out is asked for once more, by name", said(THREE[0], THREE[0], THREE[0], THREE[1]) == THREE[1] and len(ASKED) == 4 and "leaves out" in ASKED[-1], ASKED[-1][:200])
WORSE = '"What." Maren hands you an iron key.'
check("...and what comes back worse than there was is not taken (f1113)", said(THREE[0], THREE[0], THREE[0], WORSE, WORSE) == THREE[0] and len(ASKED) > 3, ASKED[-1][:200])
check("...a call that fails after one draft leaves that draft", said(THREE[1]) == THREE[1] and len(ASKED) == 2, len(ASKED))
try:
    said()
    check("...none at all is no answer", False)
except LLMError:
    check("...none at all is no answer", len(ASKED) == 1, len(ASKED))
check("2. her words given her: once", said(THREE[1], of=replace(IT, worded=True)) == THREE[1] and len(ASKED) == 1, len(ASKED))
check("...and one of the world's own people: once", said(THREE[1], own=None) == THREE[1] and len(ASKED) == 1, len(ASKED))
fight = next(r for r in mentor.M["day"] if r["id"] == "held")
dead = next(r for r in mentor.M["day"] if r["id"] == "trolldead")
slots = {"who": "Maren", "left_things": "", "times": ""}
check("...which a row says by keeping her lines from the call, or not", unasked.moment(fight, slots).worded and not unasked.moment(dead, slots).worded)
check("3. fresh words are worn by nothing, her own said again wholly", unasked.worn('"Turnips, mostly."', voice(), npc) == 0 and unasked.worn('"I like being asked."', voice(), npc) == 1
      and unasked.worn("She nods.", voice(), npc) == 1)
ANSWER = unasked.Moment("asks_them", said="what happened to her?", know=("Ansa was dead when others found her.",), shape=("words_act",))
TRUE, FALSE = '"She died. They found her." Maren puts the wood down.', '"They said she was breathing still." Maren looks at the wood.'


def picks(letter, *comes, of=ANSWER, **k):
    CHOICE[:] = [letter]
    return said(*comes, of=of, **k), CHOICE[1:]


got, asked = picks("B", FALSE, TRUE, FALSE, talk=[("whose sword is that", '"Ansa Pike\'s."')])
check("4. (f1167) of drafts as good, an answer is the one the reading of them picks", len(asked) == 1 and got == asked[0].split("\n\nB: ")[1].strip(), (got, asked))
check("...which is shown what is true, the talk before and what was said", all(x in asked[0] for x in ("Ansa was dead when others found her.", "whose sword is that", 'JUST SAID TO HER: "what happened to her?"', "said to her in the sense")), asked)
check("...the freshest, when it cannot be asked", picks("", FALSE, TRUE, TRUE)[0] in (TRUE, FALSE) and len(ASKED) == 3)
check("...a letter that no draft has is the first", picks("D", FALSE, TRUE, TRUE)[0] in (TRUE, FALSE))
check("...a draft with something wrong is not put to it", all('"What." Maren hands you an iron key.' not in x for x in picks("A", FALSE, TRUE, WORSE)[1]))
check("...nor is one that is all said before", all("I like being asked" not in x for x in picks("A", FALSE, TRUE, '"I like being asked." Maren sits.')[1]))
check("...what nobody asked for is chosen as it was, and one draft is nothing to choose from", picks("B", *THREE, of=IT)[1] == [] and picks("B", TRUE, TRUE, TRUE)[1] == [])
D = copy.deepcopy(voiced.V)
D["unasked"]["drafts"] = 0
check("5. the number of drafts is one of the table's", data_check.check() == [] and any("drafts" in x for x in voiced.problems(D)), voiced.problems(D))
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
sys.exit(1 if BAD else 0)
