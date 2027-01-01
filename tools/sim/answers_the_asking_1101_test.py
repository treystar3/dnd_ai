"""(f1101) A yes answers what was asked, and nothing else does. What counts is the sentence that asked: a "mind" or a length said elsewhere in the
same speech is not part of it. A line that goes on to anything of its own has not said yes to sitting down, and what only begins like an invitation
("Rest assured", "Sit tight") is none. A yes is ten minutes with them, or as long as they asked for, and the page tells it."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import check, finish, game, line, to_board                                  # noqa: E402
from engine import company                                                                 # noqa: E402

took = lambda words, said: bool(company.asked(words)) and company.takes_up(said, company.asked(words))
# ---------------------------------------------------------------- 1. what asks
for words in ("Can we stop here for an hour?", "Stay an hour.", "Join me.", "You should rest.", "Sit. Rest an hour, before you go anywhere.", "Come and sit by the fire, if you like.", "Do you mind if we stop here a while?",
              "It was a long road. Take the stool, sit down, and tell me about it.", "Stay with me a minute.", "Rest your legs a bit.", "Keep me company a while.", "We could sit here until dusk."):
    check(f"1. asks: {words}", bool(company.asked(words)), company.asked(words))
for words in ("Rest assured, I'll find him.", "Sit tight.", "Stay with the road and you'll be home by dark.", "Stay close to me in there.", "Rest is for the dead.", "Wait with your bow drawn.", "I used to sit here with my brother.", "Stop a cart if you see one.",
              "Sit the exam in spring.", "He could rest here, once."):
    check(f"...does not: {words}", not company.asked(words), company.asked(words))
# ---------------------------------------------------------------- 2. what takes it up
YES = [("Can we stop here a while? I don't mind if you say no.", "Yes."), ("Do you mind if I sit with you?", "No."), ("Do you mind if we stop here?", "Not at all."), ("Sit down a minute.", "Sure, why not."), ("Sit down a minute.", "why not?"), ("Rest an hour.", "Okay, for a bit"),
       ("Rest an hour.", "Yes please"), ("Take a seat.", "Okay, thank you."), ("Take a seat.", "alright then"), ("Come and sit by the fire.", "I'd like that."), ("Rest an hour.", "Alright, I could use the rest"), ("Can we rest here?", "Of course we can")]
NO = [("Can we stop here a while? I don't mind if you say no.", "No."), ("Never mind him. Sit down a minute.", "No."), ("Sit. Rest an hour, before you go anywhere.", "Okay, let's go home and rest."), ("Rest an hour.", "Okay, you rest. I'm going to skin the wolves."),
      ("Rest an hour.", "Okay, one minute."), ("Sit down.", "Okay. Back to town then."), ("Sit down.", "Sure. Where is the clerk?"), ("Take a seat.", "Yes, but standing."), ("Do you mind if I sit with you?", "Yes."), ("Do you mind if I sit with you?", "Yes, I do."), ("Take a seat.", "Fine, I'll look for work."),
      ("Can we rest here?", "Not here."), ("Can we rest here?", "Okay, after we find the wolves")]
for words, said in YES:
    check(f"2. yes: {words!r} {said!r}", took(words, said))
for words, said in NO:
    check(f"...no: {words!r} {said!r}", not took(words, said))

# ---------------------------------------------------------------- 3. with the clerk of the guild
g, ws = game("answers_1101")
to_board(ws)
clerk = ws.clerk_here()


def told(words, said):
    ws.end_company(ws.acting)
    ws.convo = [("Stranger", "Hello."), (clerk.name, words)]
    ws.partner = next(n for n in ws.present if n.id == clerk.id)
    before = ws.minutes
    got = line(ws, said, kind="talk", target=clerk.id, speech=said)
    return ws.minutes - before, ws.company_of(ws.acting), got


for words, said, least, most in (("Sit down. The master's back in three hours.", "Okay.", 10, 14), ("You should rest. That arm needs three days.", "Okay, thanks.", 10, 14), ("Stay a while.", "Sure.", 10, 14), ("Sit. Half an hour, before you go anywhere.", "Alright.", 30, 34), ("Sit down. Three hours until the clerk is back.", "Okay.", 10, 14),
                                 ("Rest an hour.", "Yes please", 60, 64), ("Stay a week.", "Okay.", 10, 14)):
    went, now, got = told(words, said)
    check(f"3. {words!r} {said!r}: {least} minutes with them", least <= went <= most and now.get("with") == clerk.id and now["quiet"] == 1, (went, now))
    check("...and the page tells it, with no refusal", any(k == "narrate" for k, *_ in got) and not any("most you can wait" in str(x) for x in got), got)
for words, said in (("Can we talk here a while? I don't mind if you say no.", "No."), ("Never mind him. Sit down a minute.", "No."), ("Rest an hour.", "Okay, you rest. I'm off.")):
    went, now, got = told(words, said)
    check(f"...{words!r} {said!r}: nobody has sat down", went < 10 and not now, (went, now))
g.close()
sys.exit(finish())
