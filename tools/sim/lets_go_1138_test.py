"""(f1138) "Ok let's go back and get paid", said to somebody who goes along, is going, whether the reader made a step of it or only words: one reading in
four of that very line was words alone, and the mentor said "We'd best move" and nobody moved. Tried with her and with a hire, to a town and to a place named.
Run: python tools/sim/lets_go_1138_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, WOOD, check, line                                                                 # noqa: E402
from engine import company                                                                                   # noqa: E402

for text, to in (("ok lets go back and get paid", "back and get paid"), ("race you back to town", "back to town"), ("Come on, let's head home.", "home"), ("Right. We should get going to Parth", "to parth")):
    check(f"1. '{text}' proposes that they go", company.heads_off(text) == to or to in (company.heads_off(text) or ""), company.heads_off(text))
for text in ("shall we go back?", "let's go back later", "let's not go back", "I go back to town", "You should go home", "If it rains let's go home", "Come on, Parth is not that bad", "We should go to Parth someday", "She said \"let's go home\""):
    check(f"...and '{text}' does not", company.heads_off(text) is None, company.heads_off(text))
check("...where to is the town only when no other thing is meant", company.to_town("back and get paid") and company.to_town("back to the village") and not company.to_town("back to the wolves") and not company.to_town("on"))
for text in ("let's go back and look for the wolf tracks", "let's go back and skin the wolves", "let's go back inside", "let's walk back a little", "Let's go back for the hides", "let's go back and find my knife", "let's go back up the hill", "let's get back at it", "let's go back, I dropped my knife", "let's get back behind the tree", "let's go back and burn the body", "let's go back and set a trap", "Time to get your own back"):
    check(f"...(f1148) back to something else: '{text}'", not company.to_town(company.heads_off(text) or ""), company.heads_off(text))
for text in ("let's go back and tell the clerk", "let's head back to get our money", "let's go back now", "let's go home", "let's go home, Maren", "Let's go back, I'm tired", "let's go back and hand in the skins", "let's go back and get some rest", "let's head back while it's light", "let's go back and find an inn", "let's go back and check in with the clerk", "let's go back on foot", "let's head back up the road", "let's go home, my feet hurt"):
    check(f"...and back for what is in town: '{text}'", company.to_town(company.heads_off(text) or ""), company.heads_off(text))
NAMES = {"parth": "Parth", "greywood": "The Greywood"}
check("...a place is where they go only when it is gone to", [company.named_in(w, NAMES) for w in ("over what the clerk in parth told us", "paid more than parth pays", "to parth", "into the greywood", "back to the greywood")]
      == [set(), set(), {"parth"}, {"greywood"}, {"greywood"}], [company.named_in(w, NAMES) for w in ("over what the clerk in parth told us", "to parth", "into the greywood")])

check("...said of the place itself or of what they mean to do there", [company.named_in(company.heads_off(t) or "", NAMES) for t in ("let's go hunt in the Greywood", "let's go visit Parth", "let's go through the Greywood", "let's go home to Parth", "let's get out of here and go to Parth", "let's go south to Parth", "let's get ready for Parth", "let's get something nice for Parth")]
      == [{"greywood"}, {"parth"}, {"greywood"}, {"parth"}, {"parth"}, {"parth"}, set(), set()])
g, ws = m.game("going1138")
m.to_wood(ws)
got = line(ws, "let's get back to the wolves", kind="talk", target=HER, speech="let's get back to the wolves")
check("2. with the mentor along: a line that names no place goes nowhere", ws.player.location == WOOD, got)
got = line(ws, "shall we go back?", kind="talk", target=HER, speech="shall we go back?")
check("...nor does one that only asks", ws.player.location == WOOD, got)
got = line(ws, "ok lets go back and get paid", kind="talk", target=HER, speech="ok lets go back and get paid")
check("...read as words and no more, it is said to her and they go, she with them", ws.player.location == "parth" and m.here(ws) == 1 and m.words(got, "says"), (ws.player.location, got))
got = line(ws, "Come on, let's go to the Greywood", kind="talk", target=HER, speech="Come on, let's go to the Greywood")
check("...and to a place that it names", ws.player.location == WOOD, (ws.player.location, got))
ws.end_company(ws.acting)
stands = ws.minutes
line(ws, "race you back to town", kind="talk", target=HER, speech="race you back to town")
check("...the walk takes its time, as any does", ws.player.location == "parth" and ws.minutes > stands + 5, (stands, ws.minutes))
got = line(ws, "let's go back in", kind="talk", target=HER, speech="let's go back in")
check("...and in a town 'back' is no walk to it", ws.player.location == "parth", (ws.player.location, got))
other = next(n for n in ws.present if n.id != HER) if any(n.id != HER for n in ws.present) else None
if other:
    got = line(ws, "let's go to the Greywood", kind="talk", target=other.id, speech="let's go to the Greywood")
    check("3. said to one who does not go along, it is words", ws.player.location == "parth", got)
g.close()
m.finish()
