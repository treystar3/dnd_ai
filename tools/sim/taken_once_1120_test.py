"""(f1120) An invitation to sit is taken once and for no longer than it asked; a length of the player's own is held to the wait's own rule; a yes to a
question that a wait answers is a yes however long the wait. Quiet asked for a while is quiet asked, and holds on the day she leaves. A word to
anybody is a word said, in the quiet two people share."""
from maren_day import HALL, HER, M, WOOD, at, check, copied, finish, game, line, opened
from engine import company, mentor, regard
from npc import unasked

g, ws = game("taken_once_1120", location=HALL)
clerk = ws.clerk_here()


def asked(ws, words):
    """The clerk has just said this to them."""
    clerk = ws.clerk_here()
    ws.end_company(ws.acting)
    ws._hire_last = None
    ws.partner, ws.convo = next(n for n in ws.present if n.id == clerk.id), [("Stranger", "Hello."), (clerk.name, words)]
    ws.player_of(ws.acting).took_up = []


def spent(ws, text, **step):
    before = ws.minutes
    line(ws, text, **step)
    return ws.minutes - before


yes = lambda ws, said: spent(ws, said, kind="talk", target=ws.clerk_here().id, speech=said)
asked(ws, "Sit for half an hour.")
first, second = spent(ws, "I sit down.", kind="wait"), spent(ws, "I sit beside the guild clerk.", kind="wait", target=clerk.id)
check("1. asked to sit for half an hour, they do, and the next time they sit it is a few minutes", (first, second) == (30, 10), (first, second))
at(ws, 240)
asked(ws, "Sit for half an hour.")
spent(ws, "I sit down.", kind="wait")
g.close()
g, ws = opened(copied("taken_once_1120", "taken_once_1120b"))
check("...and so when the save has been opened again", (n := spent(ws, "I sit beside the guild clerk.", kind="wait", target=clerk.id)) == 10, n)
for words in ("I finish in two hours, so sit down.", "My shift ends in two hours, but sit down."):
    asked(ws, words)
    check(f"2. the time in it that asks for nothing is not spent: {words}", 10 <= (n := yes(ws, "Sure.")) <= 14, n)
asked(ws, "Sit for half an hour.")
check("...and a day of their own is refused as any wait of a day is", (n := yes(ws, "Yes, 24 hours.")) <= 4 and not ws.company_of(ws.acting), (n, ws.company_of(ws.acting)))
asked(ws, "Sit for half an hour.")
check("...an hour of their own is an hour", 60 <= (n := yes(ws, "Yes, an hour.")) <= 64, n)

# ---------------------------------------------------------------- quiet
FORMS = ["maren", "maren holt"]
for said in ("Leave me alone for five minutes.", "Please don't talk to me for ten minutes.", "Give me an hour of quiet.", "Leave me alone until dark.", "Give us a few minutes in peace.", "Maren, leave me alone for the rest of the evening."):
    check(f"3. asks for quiet: {said}", company.hushes(said, FORMS))
for said in ("Give me five minutes.", "Leave the door alone for a minute.", "Wait for five minutes."):
    check(f"...does not: {said}", not company.hushes(said, FORMS))
at(ws, 24 * 60)
ws.end_company(ws.acting)
for _ in range(2):
    spent(ws, "I sit beside the guild clerk.", kind="wait", target=ws.clerk_here().id)
quiet = ws.company_of(ws.acting)["quiet"]
hers_ = next(n for n in ws.present if n.id == HER)
line(ws, "I ask Maren how she is.", kind="talk", target=HER, speech="How are you?")
check("4. two quiet stretches beside the clerk, and a word to somebody else: none", (quiet, ws.company_of(ws.acting).get("quiet")) == (2, 0), (quiet, ws.company_of(ws.acting)))
true = {**dict.fromkeys(mentor.WHEN, False), "event": "hall", "stage": "done", "paid": True, "last_day": True, "answered": {}, "drew": []}
rows = {h: unasked.pick(M["day"], {**true, "hushed": h}, ()) for h in (False, True)}
check("5. the day she leaves: two mugs for a friend, and for one who asked for quiet only that she is going", all(r["id"] == "going" for r in rows.values()) and "mug" in str(rows[False]["tells"]) and "mug" not in str(rows[True]) and "first light" in str(rows[True]["tells"]), rows[True])
g.close()

# ---------------------------------------------------------------- her question, and a long sit
g, ws = game("taken_once_1120c", location=WOOD, mentor={"stage": "harvest", "paid": None, "troll_done": True})
ws.mentor_put(ws.mentor_record(), WOOD)
ws.refresh_present()
her = next(n for n in ws.present if n.id == HER)
asks = next(r["asks"] for r in M["day"] if (r.get("asks") or {}).get("id") == "stop")
with ws.operation("test", ""):
    mine = regard.own(her, ws.acting)
    mine.met, mine.asked = True, {"id": asks["id"], "what": asks["what"], "keeps": asks["keeps"], "minute": ws.minutes, "deeds": asks["deeds"], "aloud": ""}
    ws.store.save_npc(her)
    ws.reread_here()
check("6. two hours beside her are two hours", (n := spent(ws, "I sit beside Maren for two hours.", kind="wait", target=HER)) == 120, n)
mine = regard.of(ws.mentor_record(), ws.acting)
check("...and a yes to stopping a while", "stop" in mine.answers and not mine.asked, (mine.answers, mine.asked))
from llm.contracts import ActionIntent
plan = [ActionIntent(kind="wait", target=HER), ActionIntent(kind="move", destination=HALL)]
got = ws.keeping_company("I sit beside Maren for another ten minutes, then I head back to the guild hall.", plan) or plan
check("7. sat with her and then on the way: the sitting is with her, and the way stands", [(a.kind, a._beside or "") for a in got] == [("wait", HER), ("move", "")], [(a.kind, a._beside) for a in got])
g.close()
finish()
