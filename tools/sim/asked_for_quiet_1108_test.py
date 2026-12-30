"""(f1108) Asked for quiet, a person starts no talk of their own until the character speaks to them again: that person, and no other, wherever they go and
however long it is. What asks for quiet is a clause that asks it and nothing else."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import ASKED, DAY, HALL, HER, M, SQUARE, at, check, finish, game, hers, line                                   # noqa: E402
import maren_day                                                                           # noqa: E402
from engine import company, mentor, regard                                                 # noqa: E402

FORMS = ["maren", "maren holt", "the guild clerk"]
for said in ("Leave me alone.", "Leave me alone for a bit.", "Please leave me be, Maren.", "Let me be.", "I want to be alone.", "I'd like to be left alone.", "Go away.", "Give me some space.", "Can we sit in silence?", "Can you be quiet for a minute?",
             "I don't want to talk.", "I don't feel like talking right now.", "I'd rather not talk about it.", "Maren, shut up.", "Let's just sit quietly.", "I need a moment alone.", "Just give me a little peace.", 'I say "Leave me alone for a bit."',
             "I sit beside Maren. I don't want to talk.", "No more talking.", "Let's not talk."):
    check(f"1. asks for quiet: {said}", company.hushes(said, FORMS))
for said in ("Don't leave me alone.", "Let's just sit and talk.", "You don't talk much, do you?", "I don't speak elvish.", "Let me be clear.", "Is it quiet out here?", "I don't want to talk to the clerk, I want to talk to you.", "They left me alone in the wood.",
             "The wolves won't leave me alone.", "Be quiet as you cross the leaves.", "I give the clerk some space on the bench.", "Not now that the troll is dead.", "Why did she go away?"):
    check(f"...does not: {said}", not company.hushes(said, FORMS))

g, ws = game("asked_quiet_1108", location=HALL, guild_rank="F", mentor={"stage": "done", "troll_done": True, "troll_at": -3 * DAY, "paid": 240, "keepsake": "fox", "given": ["draught", "hers", "keepsake"]})
me = lambda: ws.player_of(ws.acting)
with ws.operation("test", ""):
    her = hers(ws)
    regard.meet(her, ws.acting, ws.minutes).name_known = True
    ws.store.save_npc(her)
    ws.mentor_put(her, HALL)
clerk = ws.clerk_here()
talk = lambda text, to: line(ws, text, kind="talk", target=to, speech=text)
line(ws, "I sit with Maren.", kind="wait", target=HER)
talk("Leave me alone for a bit.", HER)
check("2. it is asked of her", [*me().hushed] == [HER], me().hushed)
talk("What time do you close?", clerk.id)
line(ws, "I sit beside Maren.", kind="wait", target=HER)
check("...and a word with the clerk does not take it back", [*me().hushed] == [HER], me().hushed)
at(ws, ws.minutes + 100)
line(ws, "I go out to the square.", kind="move", destination=SQUARE)
line(ws, "I go to the guild hall.", kind="move", destination=HALL)
check("...nor do two hours, nor going out and coming back", [*me().hushed] == [HER], me().hushed)
talk("Maren, how is the letter?", HER)
check("...speaking to her does", not me().hushed, me().hushed)
talk("Leave me alone.", clerk.id)
check("...and asked of the clerk, it is the clerk's", [*me().hushed] == [clerk.id], me().hushed)
talk("Sorry. What work is there?", clerk.id)
line(ws, "I sit beside Maren. I don't want to talk.", kind="wait", target=HER)
check("...sat down with, and told so in the same line, it is hers", [*me().hushed] == [HER], me().hushed)

# ---------------------------------------------------------------- 3. what she says unasked by the way she is asked for quiet
seen, true = regard.own(hers(ws), ws.acting), lambda event, **more: mentor.true_of(event, regard.own(hers(ws), ws.acting), hers(ws), ws.world, ws.minutes, me(), **more)
row = lambda event, **over: (lambda m: m and m.id)(mentor.moment_of({**true(event), **over}, "Maren", type(seen)(), me()))
check("3. at her table, days on, she starts nothing about her brother or her mug", row("hall", days=3, hushed=True) is None and row("hall", days=3, hushed=False) is not None, (row("hall", days=3, hushed=True), row("hall", days=3, hushed=False)))
owed = dict(stage="harvest", paid=False, owed=True, desk="shut")
quiet, open_ = (mentor.moment_of({**true("hall"), **owed, "hushed": h}, "Maren", type(seen)(), me()) for h in (True, False))
check("...home after dark she says where the bed is and when they are paid, and asks nothing", quiet and quiet.id == "evening" and quiet.asks is None and len(quiet.tells) == 2 and "brother" not in str(quiet), quiet)
check("...not asked for quiet, the letter is there as it was", open_ and open_.asks is not None and len(open_.tells) == 3, open_)
g.close()

# ---------------------------------------------------------------- 4. a companion
g, ws = game("asked_quiet_1108b")
ws.player.party = [{"id": i, "name": n, "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "she", "hp_frac": 1.0, "hp_at": 0, "memories": [], "said": [], "talk": [], "blurb": "", "temper": ["dry"]}
                   for i, n in (("h1", "Odly Garth"), ("h2", "Bree Tarn"))]
ws.player.mentor = {"skipped": True}
ws.store.save_player(ws.player)
check("4. two companions, who talk among themselves", len(ws.banter_crew()) == 2, ws.banter_crew())
line(ws, "Odly, leave me alone.", kind="talk", target="hire:h1", speech="Odly, leave me alone.")
check("...one asked for quiet starts none of it", [m["id"] for m in ws.banter_crew()] == ["h2"] and [*me().hushed] == ["hire:h1"], (me().hushed, ws.banter_crew()))
line(ws, "Odly, how is the arm?", kind="talk", target="hire:h1", speech="Odly, how is the arm?")
check("...until spoken to", len(ws.banter_crew()) == 2, me().hushed)
g.close()
finish()
