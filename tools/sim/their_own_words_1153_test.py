"""(f1152 to f1156) What Codex's reading of eight whole days showed. After the troll she asks to stop only of one who has asked about her. A second
reading never changes the words a character says. A small thing that comes to nothing does not end a sitting, and "can we stay here a bit" begins one
unless it is turned down. What she says shows the thing she was asked, and is kept as told only when it is. What was said before is spoken of still for
a line or two. Run: python tools/sim/their_own_words_1153_test.py"""
import types

from maren_day import check, finish, game, line, to_board
from engine import company, intent_audit, mentor
from llm.contracts import ActionIntent
from npc import authored, life, unasked

# ---------------------------------------------------------------- 1. the words said
step = lambda kind="talk", target="maren", speech="", **k: ActionIntent(kind=kind, target=target, speech=speech, **k)
EGGS = "i sat by the bed telling her what the eggs cost and who'd had a baby"
for text, first, second, want in (
        (EGGS, [step(speech=EGGS)], [step(speech="I tell her stories about what the eggs cost.")], EGGS),
        (EGGS, [step(speech="")], [step(speech="I tell her stories about what the eggs cost.")], ""),
        ("Good morning. My brother sold his boat for nine silver", [step(speech="My brother sold his boat for nine silver")], [step(speech="He sold a boat.")], "My brother sold his boat for nine silver"),
        (EGGS, [step(speech=EGGS)], [step(target="clerk", speech="Eggs.")], "Eggs."),
        ("follow me, i open the door", [step(speech="follow me, i open the door")], [step(speech="Follow me"), step("other", "")], "Follow me"),
        ("Good morning. I'll give you 5 silver for the map", [step(speech="Good morning.")], [step(speech="Good morning. I will give you five silver for the map.")], "Good morning. I will give you five silver for the map."),
        ("tell her no, im not paying two silver", [step(speech="no")], [step(speech="No, I'm not paying two silver.")], "No, I'm not paying two silver."),
        ("i ask her what it costs", [step(speech="What does it cost?")], [step(speech="How much is it?")], "How much is it?")):
    intent_audit.own_words(text, first, second)
    check(f"1. {text!r} to {second[0].target}: {want!r}", second[0].speech == want, second[0].speech)

# ---------------------------------------------------------------- 2. sitting together
for said, reply, no in (("can we just stay here a bit", "I'm fine with that.", False), ("can we sit here a while?", "No. The road's no place to sit.", True), ("mind if we rest here a bit?", "No, sit.", False),
                        ("could we wait here a few minutes", "Not here. Too open.", True), ("do you mind if we sit a while?", "Not at all.", False), ("can we stay here a bit", "Nobody's chasing us.", False),
                        ("can we sit here a while", "No trouble. Sit.", False), ("can we sit here a while?", "No one's chasing us. Sit.", False), ("can we sit here a while?", "Don't see why not.", False), ("can we stay here a bit", "You don't have to go yet. Sit.", False),
                        ("can we rest here a while", "Sit, then. We'll move on when you're ready.", False), ("can we rest here a while", "I'm not here to rush you.", False), ("can we sit here a while", "Nah.", True), ("can we stay here a bit", "Don't mind if we do.", False), ("can we stay here a bit", "Can't say I mind.", False), ("can we stay here a bit", "Don't be daft. Sit.", False),
                        ("can we stay here a bit", "No, sit. We've time.", False), ("can we stay here a bit", "Move along.", True), ("can we stay here a bit", "No place to sit.", True), ("can we stay here a bit", "Later, maybe.", True), ("mind if we sit a while?", "I'd rather not.", True), ("can we sit here a while", "Hm. No.", True), ("can we rest here a while", "Maybe later.", True), ("can we stay here a bit", "We close at six. You'll have to go.", True),
                        ("do you mind if we sit a while?", "Yes, I do. Off with you.", True), ("do you mind if we sit a while?", "I do mind. Move on.", True), ("can we sit here a bit", "Don't be daft. I've a desk to run.", True)):
    check(f"2. {said!r}, {reply!r}: {'no' if no else 'they stay'}", bool(company.invites(said)) and company.turned_down(reply, said) == no)
for said in ("rest", "sit down", "take a break", "let's rest here a while", "wait an hour", "You should rest. I'll go and find the wolves.", "sit down, I'll get help", "will you wait here a while? i have to go home", "do you want to sit down?"):
    check(f"...{said!r} asks nobody to sit with them", not company.invites(said))
check("...asked for in one breath with quiet, it is both", company.invites("can we just sit here a bit without talking") and company.hushes("can we just sit here a bit without talking", ["maren"]))
g, ws = game("own_words_1153")
to_board(ws)
clerk = ws.clerk_here()
line(ws, "can we just sit here a bit", kind="talk", target=clerk.id, speech="can we just sit here a bit")
check("...asked of anyone here, it is time with them", ws.company_of(ws.acting).get("with") == clerk.id, ws.company_of(ws.acting))
line(ws, "i stand up", kind="other")
check("...until they get up", not ws.company_of(ws.acting))
line(ws, "i sit down beside the clerk", kind="wait", target=clerk.id)
held = ws.company_of(ws.acting).get("with")
line(ws, "good morning", kind="talk", target=clerk.id, speech="good morning")
line(ws, "sit down", kind="wait")
check("...sat down by themselves, they are with nobody", not ws.company_of(ws.acting), ws.company_of(ws.acting))
kept, clerk_says = ws.answered_with, ws.company_said
for how, words, stays in (("refuse", "Well, well.", False), ("small_talk", "Not here. This is a guild, not an inn.", False), ("small_talk", "If you like.", True)):
    ws.end_company(ws.acting)
    ws.partner, ws.convo[-1:] = clerk, [(clerk.name, words)]
    wait = step("wait", "")
    ws.answered_with, ws.plan_now = how, [step(target=clerk.id, speech="can we sit here a bit"), wait]
    ws.company_said(ws.plan_now[0], "can we sit here a bit", ("", ""))
    check(f"...told {words!r} ({how}), what is waited after it is {'with them' if stays else 'their own'}", (ws.company_of(ws.acting).get("with") == clerk.id) == stays == (wait._beside == clerk.id), (ws.company_of(ws.acting), wait))
from engine import operation
stood, operation.stood = operation.stood, lambda op=None: False
ws.company_after(step("other", ""))
kept = ws.company_of(ws.acting).get("with")
operation.stood = stood
ws.company_after(step("other", ""))
check("...a small thing that came to nothing leaves them where they were, and one that was done does not", held == kept == clerk.id and not ws.company_of(ws.acting), (held, kept))
g.close()

# ---------------------------------------------------------------- 3. after the troll
won = dict(event="won", fight="troll", gave_draught=False, drank_draught=False, hushed=False)
row = lambda **now: unasked.pick(mentor.M["day"], {**won, **now}, ())
for has in (True, False):
    check(f"3. nobody who has asked nothing of her is asked to stop (draught {has}), and who has is", not row(draught=has, drew=[]).get("asks") and row(draught=has, drew=["home"])["asks"]["id"] == "stop")
check("...and how often she caught them is no tally", [mentor.often(n) for n in (1, 2, 4, 14)] == ["once", "twice", "four times", "again and again"])

# ---------------------------------------------------------------- 4. what she was asked, and what she is kept as having told
marks = {r["id"]: tuple(r["shown"]) for r in mentor.M["npc"]["knows"] if r["id"] in ("ansa_died", "why_drink", "misses", "needed_caught", "want") if "shown" in r}
told = lambda words, *picked: set(life.told_in(types.SimpleNamespace(marks=marks, says={}, brings=("", ""), know=(), asked=()),
                                               types.SimpleNamespace(speech=words, passage=words, reveals=list(picked))))
FOUND = "They found her with a full one still on her belt."
check("4. the words of two things tell the one that was asked", told(FOUND, "ansa_died") == {"ansa_died"} and told(FOUND, "why_drink") == {"why_drink"}, (told(FOUND, "ansa_died"), told(FOUND, "why_drink")))
check("...missing her is told in more ways than one", told("I'd give a lot to hear one of her bad tunes.", "misses") == {"misses"})
check("...and why she says to drink is told with it when she says so", told("She died with a full draught on her belt. That's why I tell you to drink yours.", "ansa_died") == {"ansa_died", "why_drink"})

# ---------------------------------------------------------------- 5. what was said before
said = [f"line {n}" for n in range(5)] + ["give me a mark out of ten when we are done"]
first = authored.recalled("that thing i asked you for", said)
later = [*said, "that thing i asked you for"]
check("5. pointed at, it is told, and for the next two lines", first and "mark out of ten" in first[0] and authored.recalled("well hang on", later) == first
      and authored.recalled("what would i get for the wolves", [*later, "well hang on"]) == first)
check("...pointed at again, it is the same words", authored.recalled("i changed my mind", [*later, "hm"]) == first, authored.recalled("i changed my mind", [*later, "hm"]))
check("...and then it is let go", authored.recalled("nice morning", [*later, "well hang on", "all right"]) == [] == authored.recalled("nice morning", said))

finish()
