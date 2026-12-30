"""(f1116) A yes answers what was asked and spends no other time that was spoken of; a question of theirs that a wait answers is an invitation however
it is put; a line that sits down and does or says something more keeps every step of it; and time with somebody in which nothing was said is quiet,
whatever small thing was done in it."""
from maren_day import HALL, HER, M, check, end_troll, find, finish, game, line, skin, to_wood, win
from engine import company, regard
from npc import unasked, voiced

FORMS = ["maren", "maren holt"]
yes = lambda words, said: bool(a := company.asked(words, True)) and company.takes_up(said, a, FORMS)
for words, said in (("Take a seat, the master is back in three hours.", "Okay."), ("Can we stop here a while?", "Sure, Maren."), ("Can we stop here a while?", "Yes, we can stop here a while."), ("Rest a while.", "Yes, as long as you like."),
                    ("Can we stop here for an hour before we walk anywhere?", "Yes."), ("Would you mind stopping here a while?", "Not at all."), ("Would you sit with me a while?", "Yes."), ("Do you mind if I sit with you?", "Yes, of course."),
                    ("Do you mind if I sit with you?", "Yes, go ahead."), ("Sit with me, so I can look at that arm.", "All right."), ("Come and sit down.", "Yes, thank you.")):
    check(f"1. {words!r} {said!r}: yes", yes(words, said))
for words, said in (("Rest an hour.", "Okay, you rest."), ("Rest an hour.", "Yes, you do that."), ("Do you mind if I sit with you?", "Yes."), ("Do you mind if I sit with you?", "Yes, I do."), ("Wait a minute. You're the one who killed the wolves?", "Yes."),
                    ("Sit with me. Are you hurt?", "Yes."), ("Stop a moment.", "Okay."), ("Come and sit down.", "Thank you.")):
    check(f"...{words!r} {said!r}: not that", not yes(words, said))
check("...the time agreed to is the one in the asking", company.asked("Take a seat, the master is back in three hours.") == "take a seat" and company.asked("Sit. Rest an hour, before you go anywhere.") == "rest an hour", company.asked("Sit. Rest an hour, before you go anywhere."))
for said in ("Keep quiet, there's something in the trees.", "Be quiet, they'll hear us.", "Stay quiet and follow me.", "Hush, did you hear that?", "Wait here quietly, I'll look ahead."):
    check(f"2. a warning asks for no peace: {said}", not company.hushes(said, FORMS))
for said in ("Be quiet.", "Quiet, please.", "Maren, shut up.", "I tell Maren to leave me alone.", "I need a minute alone.", "Can we sit in silence?"):
    check(f"...this does: {said}", company.hushes(said, FORMS))

# ---------------------------------------------------------------- 3. the clerk
g, ws = game("agreed_to_1116", location=HALL)
clerk = ws.clerk_here()
trade = f"the {clerk.role.replace('_', ' ')}"


def steps(text, *plan):
    """What the plan of this line comes to, each step with whom it is spent with."""
    from llm.contracts import ActionIntent
    made = [ActionIntent(**p) for p in plan]
    got = ws.keeping_company(text, made) or made
    return [(a.kind, a._beside or "", a.speech) for a in got]


ask = "How is the road?"
check("3. sat by the fire, the clerk asked: both, and alone by the fire", steps(f"I sit by the fire and ask {trade} about the road.", dict(kind="wait"), dict(kind="talk", target=clerk.id, speech=ask)) == [("wait", "", ""), ("talk", "", ask)])
check("...sat beside the clerk, and asked: both, the first with them", steps(f"I sit down beside {trade} and ask about the road.", dict(kind="wait"), dict(kind="talk", target=clerk.id, speech=ask)) == [("wait", clerk.id, ""), ("talk", "", ask)])
check("...somebody else asked, the one sat beside is the one sat beside", steps(f"I sit down beside {trade} and ask Odly about the road.", dict(kind="wait"), dict(kind="talk", target="hire:h1", speech=ask)) == [("wait", clerk.id, ""), ("talk", "", ask)])
before = ws.minutes
line(ws, f"I sit beside {trade} and watch the room.", kind="wait")
check("...sat with them and the room watched: a few minutes, and quiet", ws.minutes - before == 10 and ws.company_of(ws.acting) | {"since": 0, "last": 0} == {"with": clerk.id, "at": HALL, "since": 0, "last": 0, "quiet": 1}, (ws.minutes - before, ws.company_of(ws.acting)))
g.close()

# ---------------------------------------------------------------- 4. her own question, however she puts it
g, ws = game("agreed_to_1116b")
to_wood(ws), find(ws), win(ws), skin(ws), end_troll(ws)
her = next(n for n in ws.present if n.id == HER)
asks = next(r["asks"] for r in M["day"] if (r.get("asks") or {}).get("id") == "stop")
moment = unasked.Moment(id="trolldead", happened="The troll is dead.", asks=unasked.Asks(asks["id"], asks["what"], asks["keeps"], "", asks["deeds"]))
said = '"Would it be all right with you if we didn\'t walk just yet?" Maren turns the kindling over.'
with ws.operation("test", ""):
    ws.end_conversation()
    ws.partner, ws.convo = her, [(her.name, voiced.words(said))]
    mine = regard.of(her, ws.acting)
    mine.asked = unasked.question(moment, said, ws.minutes)
    ws.store.save_npc(her)
check("4. words no list holds, and it is an invitation: she asked it", ws.asked_to_stay(answered=True)[0] == HER and company.asked(voiced.words(said)) == "", (mine.asked, ws.asked_to_stay()))
before = ws.minutes
line(ws, "Yes.", kind="talk", target=HER, speech="Yes.")
check("...a yes to it is a while with her", ws.company_of(ws.acting).get("with") == HER and ws.minutes - before == 12, (ws.minutes - before, ws.company_of(ws.acting)))
g.close()
finish()
