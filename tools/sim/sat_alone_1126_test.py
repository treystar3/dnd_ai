"""(f1126) A yes is to what was last asked: only a question that is the one they were to ask stands open, and only a yes to it is time spent with
them. Asked if they mind, leave given is a yes. One who asks to be alone and then sits is alone; one who goes on sitting with somebody is with them."""
from maren_day import HALL, HER, M, check, end_troll, find, finish, game, line, skin, to_wood, win
from engine import company, regard
from npc import unasked, voiced

FORMS = ["maren", "maren holt"]
row = next(r for r in M["day"] if (r.get("asks") or {}).get("id") == "stop")
asks = unasked.Asks("stop", row["asks"]["what"], row["asks"]["keeps"], "", row["asks"]["deeds"], tuple(row["asks"]["says"]))
moment = unasked.Moment(id="trolldead", happened="The troll is dead.", asks=asks)
for said in ("Can we stop here a while?", "Would you mind if we didn't walk just yet?", "Have you got a minute?", "Shall we sit?", "Do you need a rest?"):
    check(f"1. asked: {said}", unasked.asked_in(asks, f'"{said}"') == said and not unasked.left_out(moment, f'"{said}"'), unasked.asked_in(asks, f'"{said}"'))
for said in ("Do you have to be back by dark?", "Are you in a hurry?", "Do you want to keep walking?", "You're not hurt, are you?"):
    check(f"...not asked, and wanted again: {said}", not unasked.asked_in(asks, f'"{said}"') and unasked.left_out(moment, f'"{said}"') == [asks] and unasked.question(moment, f'"{said}"', 5) == {}, unasked.question(moment, f'"{said}"', 5))
plain = unasked.Asks("hat", "what you did with your hat")
check("...one with no words of its own is asked by any question, as before", unasked.asked_in(plain, '"Well? Where is it?"') == "Where is it?")

yes = lambda words, said: bool(a := company.asked(words, True)) and company.takes_up(said, a, FORMS)
for words in ("Do you mind if I sit with you?", "Would you mind if I sit down?", "Can I sit here with you?"):
    for said in ("Of course you can.", "Yes, you can.", "No, sit down.", "No, please do.", "Sure, have a seat.", "Be my guest."):
        check(f"2. {words!r} {said!r}: yes", yes(words, said))
    for said in ("No, you can't.", "You can sit over there.", "Sit somewhere else."):
        check(f"...{words!r} {said!r}: not that", not yes(words, said))
check("...asked which of two, a bare yes is to neither", not yes("Shall we sit a while, or do you want to get going?", "Yes.") and yes("Shall we sit a while?", "Yes."))

# ---------------------------------------------------------------- 3. played: her question open, and another asked after it
g, ws = game("sat_alone_1126")
to_wood(ws), find(ws), win(ws), skin(ws), end_troll(ws)
her = lambda: next(n for n in ws.present if n.id == HER)


def said_by_her(words):
    """She has just said this, and what she was to ask stands open if it was in it."""
    with ws.operation("test", ""):
        ws.end_company(ws.acting)
        ws.end_conversation()
        npc = her()
        ws.partner, ws.convo, ws._hire_last = npc, [(npc.name, words)], None
        mine = regard.of(npc, ws.acting)
        mine.asked, mine.answers = unasked.question(moment, f'"{words}"', ws.minutes), {}
        ws.player_of(ws.acting).took_up = []
        ws.player_of(ws.acting).hushed = {}
        ws.store.save_npc(npc)


def after(text, **step):
    before = ws.minutes
    line(ws, text, **step)
    return ws.minutes - before, ws.company_of(ws.acting).get("with", ""), regard.own(her(), ws.acting).answers.get("stop", {}).get("words", "")


YES = dict(kind="talk", target=HER, speech="Yes.")
for words in ("Do you have to be back by dark?", "Can we stop here a while? You're not hurt, are you?", "Are you in a hurry?"):
    said_by_her(words)
    got = after("Yes.", **YES)
    check(f"3. {words!r} yes: nobody has sat down, and nothing is kept of it", got[0] < 5 and got[1:] == ("", ""), got)
said_by_her("Can we stop here a while?")
got = after("Yes.", **YES)
check("...asked that and no more, a yes is a while with her, and kept", got[0] == 12 and got[1] == HER and got[2].startswith("yes"), got)
said_by_her("Can we stop here a while? You're not hurt, are you?")
got = after("I sit down next to Maren.", kind="wait", target=HER)
check("...and sitting down with her is an answer whatever she asked last", got[1] == HER and got[2].startswith("yes"), got)

# ---------------------------------------------------------------- 4. alone, and together
for alone in ("Leave me alone.", "I just need a minute. leave me alone", "I want to be by myself for a bit."):
    said_by_her("It was a big one.")
    after("I sit with Maren.", kind="wait", target=HER)
    after(alone, kind="talk", target=HER, speech=alone)
    got = after("I sit down against a tree.", kind="wait")
    check(f"4. {alone!r} and then sat down: by themselves", got[1] == "" and HER in ws.player.hushed, (got, ws.player.hushed))
got = after("I sit with Maren.", kind="wait", target=HER)
check("...and with her once they go and sit with her", got[1] == HER, got)
said_by_her("Sit, if you like.")
after("Let's not talk.", kind="talk", target=HER, speech="Let's not talk.")
after("I sit with Maren.", kind="wait", target=HER)
quiet = ws.company_of(ws.acting)["quiet"]
for n, on in enumerate(("I keep sitting with her", "I stay sitting with Maren for a while", "I sit quietly and watch the trees", "I go on resting", "I wait for the birds to start up again"), 1):
    got = after(on, kind="wait")
    check(f"5. {on!r}: still with her, a few minutes, one more quiet stretch", got[:2] == (10, HER) and ws.company_of(ws.acting)["quiet"] == quiet + n, (got, ws.company_of(ws.acting)))
got = after("I walk over and sit by the water", kind="wait")
check("...gone off to sit somewhere else, they are not", got[1] == "", got)
g.close()
finish()
