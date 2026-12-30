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

check("1. with nothing done, nothing is said of it", all("in your own words" not in t and "in front of you" not in t for _, t in asks("How far is it?")))
m.stub.act_ruling = {"sense": "yes", "why": "a stick is easy to find", "needs": [{"kind": "thing", "name": "a stick", "what": "off the ground"}]}
line(ws, "i squat down and write MAY in the dirt with a stick", kind="other", summary="writes MAY in the dirt")
got = asks("can you read that maren")
check("2. what was done in front of her is in what she decides from, and in what she speaks from", {t for t, x in got if "write MAY in the dirt" in x} == {"NPCReply", "NPCVoice"}, [(t, "write MAY" in x) for t, x in got])
line(ws, "i secretly pocket a stone while she's not looking", kind="other", summary="pockets a stone")
line(ws, "i wonder what my wife would say", kind="other", summary="thinks of home")
got = asks("what do you think?")
check("3. what is hidden or only thought is not told her", got and not any("pocket a stone" in x or "my wife" in x for _, x in got), got and got[-1][1][-300:])
check("...and what she saw before it still is", all("write MAY in the dirt" in x for _, x in got))

ws.present = [n for n in ws.present if n.id == HER]
check("4. told out here with nobody else by, she is no he", ws.hers_alone("Maren watches, focus narrowing behind his eyes. He carves on. The wolf lies on his side.") == "Maren watches, focus narrowing behind her eyes. She carves on. The wolf lies on his side.",
      ws.hers_alone("Maren watches, focus narrowing behind his eyes. He carves on. The wolf lies on his side."))
R = lambda n, kind, text, fate="committed", **more: {"actor": "a", "kind": f"action:{kind}", "text": text, "deed": {"submission": n, "occurrence": 1, "actor": "a", "role": "resolve", "fate": fate, **more}}
has = lambda *ops: deed_history.done_here(list(ops), "a", D)
check("5. a deed the game did not settle is not told", has(R(1, "other", "i cut the tree down", "refused"), R(2, "other", "i lift the stone", effect="unsettled")) == [])
check("...nor one of a line whose other step failed", has(R(1, "other", "i cut it and carry it"), R(1, "use", "i cut it and carry it", "refused")) == [])
check("...nor another character's", has({**R(1, "other", "i dig"), "actor": "b"}) == [])
check("...nor what was done before they went elsewhere", has(R(1, "other", "i dig"), R(2, "move", "on to the town"), R(3, "other", "i wave")) == ["i wave"])
check("...and the last few only, the oldest first", has(*(R(n, "other", f"i dig {n}") for n in range(6))) == ["i dig 3", "i dig 4", "i dig 5"])
g.close()
finish()
