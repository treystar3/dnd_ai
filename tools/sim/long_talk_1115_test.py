"""(f1115) A long talk is the same talk in play as when its save is opened again: both keep the last lines of it (voice.yaml conversation.lines), so
who "she" is, and what is said next, does not change by closing the game."""
from maren_day import HALL, check, finish, game, line, opened
from engine import presence

g, ws = game("long_talk_1115", location=HALL)
clerk = next(n for n in ws.present if n.role == "guild_clerk")
cap = presence.lines_cap()
say = lambda w, text: line(w, f'"{text}"', kind="talk", target=clerk.id, speech=text)
for i in range(cap // 2 - 1):
    say(ws, f"Is there news of the road, day {i}?")
check("1. a talk under the cap is kept whole", len(ws.convo) == cap - 2 and "day 0" in ws.convo[0][1], (len(ws.convo), ws.convo[:1]))
for i in range(4):
    say(ws, f"And of the mill, day {i}?")
check("2. past it the last lines are kept, in play", len(ws.convo) == cap and "day 3" in ws.convo[0][1], (len(ws.convo), ws.convo[:1]))
was = [tuple(x) for x in ws.convo]
g.close()
h, again = opened("long_talk_1115")
check("...the same as when the save is opened again", [tuple(x) for x in again.convo] == was and again.partner.id == clerk.id, (len(again.convo), len(was)))
say(again, "Goodbye.")
h.close()
finish()
