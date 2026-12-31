"""(f1141) Told to stop following, she leaves them to themselves and keeps her word: she walks the same way a good stretch behind, says so when it is
asked, and starts nothing until she is spoken to. Two test players were told "I'll stay here", and found her beside them in the town square.
Run: python tools/sim/left_alone_1141_test.py"""
import sys
from collections import defaultdict
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, M, check, line                                                                    # noqa: E402
from engine import company, mentor                                                                           # noqa: E402
from npc import authored                                                                                     # noqa: E402

for said in ("stop following me", "Stop following me around, Maren.", "Don't follow me.", "Quit following me!"):
    check(f"1. asks to be left alone: {said}", company.hushes(said, ["maren"]) and company.parts(said, ["maren"]))
for said in ("Are you following me?", "Follow me.", "Stop following the tracks.", "The wolves keep following me."):
    check(f"...does not: {said}", not company.hushes(said, ["maren"]))

known = lambda said, **now: [i for i, _ in authored.known_lines({**M["npc"]}, said, {**dict.fromkeys(mentor.KNOWS_WHEN, False), "answered": {}, "drew": [], **now}, (), defaultdict(str, who="")).rows if i]
check("2. on the way home she knows what she will do about it", "alone_after" in known("stop following me", stage="harvest") and "alone_after" not in known("stop following me", stage="hunt"))
check("...and once the hunt is paid, that she is at her table", "here_first" in known("stop following me", stage="done"), known("stop following me", stage="done"))

g, ws = m.game("alone1141")
m.to_wood(ws)
seen = lambda: next((n.activity for n in ws.present if n.id == HER), None)
apart = M["activities"]["apart"]
line(ws, "stop following me", kind="talk", target=HER, speech="stop following me")
check("3. asked, she keeps away where they stand", HER in ws.player.hushed and seen() == apart, (ws.player.hushed, seen()))
got = line(ws, "I walk off to town on my own", kind="move", destination="parth")
check("...she comes the same way, since she gave her word, and is seen well off from them", ws.player.location == "parth" and seen() == apart, (ws.player.location, seen(), got))
m.stub.plan = [{"kind": "talk", "target": HER, "speech": "keep going till im out of sight"}, {"kind": "move", "destination": "greywood"}]
ws.play("keep going till im out of sight")
check("...a word as they walk on, with nothing in it for her, does not bring her back", HER in ws.player.hushed and ws.player.left_be == [HER] and seen() in (apart, None), (ws.player.hushed, seen()))
m.stub.plan = [{"kind": "talk", "target": HER, "speech": "lets go back to town, come on"}, {"kind": "move", "destination": "parth"}]
ws.play("lets go back to town, come on")
check("...and one that calls her does", HER not in ws.player.hushed and seen() == M["activities"]["walk"], (ws.player.hushed, seen()))
line(ws, "leave me alone", kind="talk", target=HER, speech="leave me alone")
line(ws, "Maren, are you all right?", kind="talk", target=HER, speech="Maren, are you all right?")
check("...and spoken to, she is with them again", HER not in ws.player.hushed and seen() == M["activities"]["walk"], (ws.player.hushed, seen()))
line(ws, "be quiet", kind="talk", target=HER, speech="be quiet")
check("4. (f1148) told to be quiet, she says nothing, and stays where she was", HER in ws.player.hushed and seen() == M["activities"]["walk"], (ws.player.hushed, ws.player.left_be, seen()))
line(ws, "leave me alone", kind="talk", target=HER, speech="leave me alone")
check("...and then to leave them alone, she keeps away", seen() == apart and ws.player.left_be == [HER], (ws.player.left_be, seen()))
g.close()

# (f1181) A test player asked her to stay on her side of the bank while he practised a proposal where nobody could hear. She said yes, came along, and answered him.
for said in ("could you stay this side of the bank please? theres something i want to practise on my own where nobody can hear", "Wait over there, would you.", "Stay out of earshot a minute.", "There's a bit I want to say in private."):
    check(f"5. asks for room: {said}", company.hushes(said, ["maren"]) and company.parts(said, ["maren"]))
for said in ("Which side of the river is Parth?", "Wait for me.", "Stay with me.", "There's something I want to ask you.", "I want to sit on this side of the fire.", "Is it over there?"):
    check(f"...does not: {said}", not company.hushes(said, ["maren"]))
g, ws = m.game("hearing1181")
m.to_wood(ws)
ask = "maren could you stay this side of the bank please? theres something i want to practise on my own where nobody can hear"
line(ws, ask, kind="talk", target=HER, speech=ask)
check("6. she answers that, and keeps away", ws.player.left_be == [HER] and seen() == apart, (ws.player.left_be, seen()))
for said in ("i say kit we need to talk", "oh god that sounds like im about to chuck him", "kit will you marry me", "Kit, will you marry me?"):
    n = len(m.ASKED)
    got = line(ws, said, kind="talk", target=HER, speech=said)
    check(f"...and does not hear: {said}", ws.player.left_be == [HER] and not any(k == "says" for k, _, _ in got) and "does not hear" in str(got), got)
got = line(ws, "ok im done maren", kind="talk", target=HER, speech="ok im done maren")
check("...until they call her", ws.player.left_be == [] and any(k == "says" for k, _, _ in got) and "does not hear" not in str(got), (ws.player.left_be, got))
line(ws, ask, kind="talk", target=HER, speech=ask)
got = line(ws, "what do you think of that?", kind="talk", target=HER, speech="what do you think of that?")
check("...or ask her something", ws.player.left_be == [] and "does not hear" not in str(got), (ws.player.left_be, got))
for said in ("i call out for her", "I wave at her", "i call her over"):      # (f1188)
    line(ws, ask, kind="talk", target=HER, speech=ask)
    got = line(ws, said, kind="talk", target=HER, speech=said)
    check(f"...or call for her without her name: {said}", ws.player.left_be == [] and "does not hear" not in str(got), (ws.player.left_be, got))
check("...but not at what they only say of her", not any(company.calls_back(x, ["maren"]) for x in ("i call her a slave driver under my breath", "i whistle a tune", "i shout at the troll")))
g.close()
m.finish()
