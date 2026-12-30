"""(f1162) A test player squatted down, wrote his daughter's name in the dirt and asked her to read it. She was told only of what is said to her, so she
read out a letter that was not there. What a character does in front of whoever goes along with them, they have seen."""
import sys
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import ASKED, HER, check, find, finish, game, line, skin, to_wood, win, end_troll             # noqa: E402
from engine import deed_history, reply                                                                       # noqa: E402
from npc import voiced                                                                                       # noqa: E402

D = reply.R["done_here"]
check("0. the table is sound", not deed_history.problems(D) and deed_history.problems({**D, "kinds": ["dance"]}) and deed_history.problems({**D, "told": "x"}))

g, ws = game("seen_done_1162")
to_wood(ws), find(ws), win(ws), skin(ws), end_troll(ws, give=True)
voiced.V["enabled"] = True

def asks(text, **step):
    n = len(ASKED)
    line(ws, text, kind="talk", target=HER, speech=text, **step)
    return [(a.title, a.text) for a in ASKED[n:] if a.title in ("NPCReply", "NPCVoice")]

THINGS = iter("stick pebble feather acorn cone thorn twig leaf reed shell nut root vine flint".split())

def does(text):
    """One line of theirs that the game takes as done."""
    thing = next(THINGS)
    m.stub.act_ruling = {"sense": "yes", "why": "easy to find", "needs": [{"kind": "thing", "name": f"a {thing}", "what": "off the ground"}]}
    line(ws, text, kind="other", summary=text)
    done = [o for o in ws.store.load_operations()["ops"] if o.get("deed") and o["text"] == text]
    check(f"(done: {text})", done and done[-1]["deed"]["fate"] == "committed", done and done[-1]["deed"])

check("1. with nothing done, nothing is said of it", all("in your own words" not in t and "in front of you" not in t for _, t in asks("How far is it?")))
does("i squat down and write MAY in the dirt with a stick")
got = asks("can you read that maren")
check("2. what was done in front of her is in what she decides from, and in what she speaks from", {t for t, x in got if "write MAY in the dirt" in x} == {"NPCReply", "NPCVoice"}, [(t, "write MAY" in x) for t, x in got])
just = lambda x: "just done this, or tried to, in front of" in x.lower()
check("...(f1185) and right beside the line, once, for it was done since anything was said", all(just(x) and x.count("write MAY in the dirt") == 1 and x.index("write MAY") > x.index("KNOW") for _, x in got), [x[-400:] for _, x in got])
got = asks("it took me a while to learn")
check("...and once something has been said, among what she has seen", got and all(not just(x) and "write MAY in the dirt" in x for _, x in got), [x[-400:] for _, x in got])
does("i secretly pocket a stone while she's not looking")
does("i wonder what my wife would say")
got = asks("what do you think?")
check("3. what is hidden or only thought is not told her", got and not any("pocket a stone" in x or "my wife" in x for _, x in got), got and got[-1][1][-300:])
check("...and what she saw before it still is", all("write MAY in the dirt" in x for _, x in got))

ws.present = [n for n in ws.present if n.id == HER]
check("4. told out here with nobody else by, she is no he", ws.hers_alone("Maren watches, focus narrowing behind his eyes. He carves on. The wolf lies on his side.") == "Maren watches, focus narrowing behind her eyes. She carves on. The wolf lies on his side.",
      ws.hers_alone("Maren watches, focus narrowing behind his eyes. He carves on. The wolf lies on his side."))
for text in ("I slip the ring into my boot", "I tuck the letter away before Maren sees it", "when nobody is looking i take the pen", "I write something she can't see", "I decide not to trust Maren", "I silently curse her",
             "I cut a slit while Maren's back is turned", "I say a few words under my breath"):
    does(text)
    got = asks("well?")
    check(f"3. nor this: {text}", got and not any(text in x for _, x in got))
does("i draw a boat beside it")
check("...and what is open to see is told", all("draw a boat" in x for _, x in asks("what about that?")))
ws.present, here = [n for n in ws.present if n.id != HER], ws.present
does("i scratch COWARD into the bark")
ws.present = here
check("4. nor what was done while she was not there", not any("COWARD" in x for _, x in asks("hello again")))
ws.advance(D["minutes"] + 5)
check("...nor what was done long ago, as if it were just now", not any("draw a boat" in x for _, x in asks("still here?")))

check("...refused: no words for what was just done", deed_history.problems({**D, "just_told": "x"}))
R = lambda n, kind, text, fate="committed", at=0, by=("p",), **more: {"actor": "a", "kind": f"action:{kind}", "text": text, "deed_plan": [{"submission": n, "occurrence": 1, "intent": {}}],
                                                                "deed": {"submission": n, "occurrence": 1, "actor": "a", "role": "resolve", "fate": fate, "before": list(by), "minute": at, **more}}
has = lambda *ops: deed_history.done_here(list(ops), "a", D, "p", ("Maren",), 0)
right = lambda *ops: deed_history.just_done(list(ops), "a", D, "p", ("Maren",), 0)
check("5. what was just done is the last of it, and nothing once they have spoken", (right(R(1, "other", "i dig"), R(2, "other", "i wave")), right(R(1, "other", "i dig"), R(2, "talk", "hello")),
                                                                                       right(R(1, "other", "i dig"), R(2, "talk", "hello"), R(3, "other", "i wave")), right(), right(R(1, "other", "i dig"), R(2, "show", "i show her my wrist"))) == ("i wave", "", "i wave", "", ""))
check("5. a deed the game did not settle is not told", has(R(1, "other", "i cut the tree down", "refused"), R(2, "other", "i lift the stone", effect="unsettled")) == [])
two = R(1, "other", "i cut it and carry it")
two["deed_plan"].append({"submission": 1, "occurrence": 2, "intent": {}})
check("...nor one of a line whose other step never began", has(two) == [])
sly = R(1, "other", "i leave a mark")
sly["deed_plan"][0]["intent"] = {"checks": ["stealth"]}
check("...nor one read as a try at not being seen", has(sly) == [])
check("...nor another character's", has({**R(1, "other", "i dig"), "actor": "b"}) == [])
check("...nor what was done before they went elsewhere", has(R(1, "other", "i dig"), R(2, "move", "on to the town"), R(3, "other", "i wave")) == ["i wave"])
check("...and the last few only, the oldest first", has(*(R(n, "other", f"i dig {n}") for n in range(6))) == ["i dig 3", "i dig 4", "i dig 5"])
g.close()
finish()
