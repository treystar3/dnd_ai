"""(f1143 to f1145) What somebody written in data says of a thing that nobody has told them, and of what was said to them before. Codex's hidden test
players, 2026-12-29: she priced a draught in crowns, told a player to bring the troll's head to the village elders, changed the pay of the hunt from one
line to the next, said that she would walk out again and did not, and had forgotten what she was asked for on the way out.
Run: python tools/sim/asked_of_her_1143_test.py"""
import re
import sys
from collections import defaultdict
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, M, check, line                                                                    # noqa: E402
from engine import figures, data_check, mentor                                                                        # noqa: E402
from npc import authored, unasked, voiced                                                                    # noqa: E402

HELD = "The wolf hunt pays 7 silver and 50 copper. You say: is that all?"
for said in ("Seven silver and fifty copper.", "7 silver, 50 copper. No more.", "I've three brothers and a goat."):
    check(f"1. a sum that KNOW holds is theirs to name: {said}", unasked.sums(said, HELD) == [], unasked.sums(said, HELD))
for said in ("About three crowns.", "Five silver and twenty copper.", "Twelve gold, last I looked."):
    check(f"...one that it does not is of their own making: {said}", unasked.sums(said, HELD) != [])
check("...nor is 'a coin', of no amount, a price: 'I haven't a coin on me'", unasked.sums("I haven't got any coin on me.", HELD) == [])

for said in ("I haven't a coin on me.", "She had a gold tooth.", "Dov lost two silver rings.", "There are three marks on the bark.", "It's seven silver, and fifty copper on top."):
    check(f"...(f1148) no price at all, or the right one: {said}", unasked.sums(said, HELD) == [], unasked.sums(said, HELD))
for said in ("Nine silver up front.", "nine silver apiece", "Seven gold this time.", "fourteen silver", "nine silver buys you a bed"):
    check(f"...and a price is one whatever is said after it: {said}", unasked.sums(said, HELD) != [])
check("...a number comes to what it says", [figures.amount(w) for w in ("two thousand five hundred", "two dozen", "fourteen", "a hundred and fifty", "7")] == [2500, 24, 14, 150, 7])
check("...the figures of a sum the other way round are another sum", unasked.sums("Fifty silver and seven copper.", HELD) != [])

fact = lambda x: bool(re.search(unasked.U["asks_fact"], x, re.I))
check("2. asks a thing that is so or is not", all(map(fact, ("how much of that troll do we have to take back", "how far is the sea", "do i need a permit", "what does a horse cost here", "How many of them are there?"))))
check("...these do not", not any(map(fact, ("how are you", "do you miss her", "what do you want", "I have to go", "what are you making"))))

own_life = unasked.of_themselves
for x in ("Where are you from?", "Do you see what I mean?", "Can you show me how to hold a sword?", "Do you have any regrets about her?", "How long have you known Dov?", "Did I have you worried?", "how much do you miss her?", "Is there anything you want to tell me?", "How many brothers do you have?", "Is there anyone waiting for you at home?"):
    check(f"...(f1148) asked of herself, she is not to say that she has not seen it: {x}", own_life(x) or not fact(x) and not re.search(unasked.U["asks_after"], x, re.I))
check("...asked of the world she is", not any(map(own_life, ("do you see any tracks", "is there a stream near here", "how much does a horse cost", "how far is the sea", "do we have to take it back", "any mushrooms around here?", "Can you tell me how far the sea is?", "Do you remember how much the inn costs?", "How long have we got before dark?", "How many wolves did you see?", "can you show me what is there past the ridge"))))

known = lambda said, **now: [i for i, _ in authored.known_lines({**M["npc"]}, said, {**dict.fromkeys(mentor.KNOWS_WHEN, False), "answered": {}, "drew": [], **now}, (), defaultdict(str, who="")).rows if i]
for said, row, now in (("do i get to keep the skins as well", "skins_yours", dict(stage="hunt")), ("do we get paid for the troll", "troll_left", dict(stage="harvest", troll=True)),
                       ("do they pay by the head or by the job", "by_job", dict(stage="met")), ("would you come a little way with me", "out_again", dict(stage="done", paid=True)),
                       ("what does a healing draught cost", "draught_costs", dict(stage="harvest"))):
    check(f"3. she knows: {said}", row in known(said, **now), known(said, **now))
check("...and going out with you again is none of it before the hunt is paid", "out_again" not in known("would you come a little way with me", stage="harvest"))

check("...hurt by the troll she says so, and nothing of the lesson on wounds (f1147)", known("you hurt anywhere maren? where did it hit you?", stage="harvest", troll=True, fresh=True)[:1] == ["her_blow"]
      and "her_blow" not in known("where did it hit you?", stage="harvest", troll=True, fresh=True, had_draught=True), known("you hurt anywhere maren? where did it hit you?", stage="harvest", troll=True, fresh=True))
for said, row, now in (("maren i need to go straight back out there. would you come a little way", "out_again", dict(stage="done", paid=True)),
                       ("That was a long day for me. What does a healing draught cost?", "draught_costs", dict(stage="harvest")),
                       ("I am so tired of the rain. Will you walk me back?", "back_too", dict(stage="harvest", place="wood"))):
    rows = authored.known_lines({**M["npc"]}, said, {**dict.fromkeys(mentor.KNOWS_WHEN, False), "answered": {}, "drew": [], **now}, (), defaultdict(str, who="")).rows
    check(f"...(f1146) asked in the second half of a line: {said}", rows and rows[0][0] == row, rows)

back = lambda x: bool(authored.recalled(x, ["give me a mark out of ten when we're done"]))
check("4. points back at what was said", all(map(back, ("hey that thing i asked you for on the way out", "remember what I told you about my brother?", "you promised me something", "ive changed my mind i dont want a mark"))))
check("...these do not", not any(map(back, ("I ask you to stay", "I said nothing", "whose sword is that", "you say that a lot"))))
g, ws = m.game("asked1143")
m.to_wood(ws)
for x in ("give me a mark out of ten when we're done yeah", "dont go easy on me either"):
    line(ws, x, kind="talk", target=HER, speech=x)
kept = lambda: ws.store.load_npc(HER).regard[ws.acting].lines
check("5. what is said to her is kept, by who said it", kept()[-2:] == ["give me a mark out of ten when we're done yeah", "dont go easy on me either"], kept())
own = authored.lines_for(ws.store.load_npc(HER), "that thing i asked you for", ws.player, ws.store.load_npc(HER).regard[ws.acting], ws.world, ws.minutes)
check("...and she is told of it when a line points back", any("mark out of ten" in t for i, t in own.rows if not i), own.rows)
for n in range(20):
    line(ws, f"line number {n}", kind="talk", target=HER, speech=f"line number {n}")
check("...no more of it than the table keeps", len(kept()) == voiced.V["unasked"]["keeps_lines"], len(kept()))
for x in ("I stare at Maren and wonder if she is lying to me", "I wonder if she likes me", "I think she is lying to me", "My hand shakes. I wonder whether she sees"):
    check(f"...(f1148) nothing was said in: {x}", voiced.aloud(x, x, "Maren Holt") == "")
for x in ("I give you my word, I'll come back for you", "I killed three of them by myself", "I come from the north", "I think we did well"):
    check(f"...and this was: {x}", voiced.aloud(x, x, "Maren Holt") == x)
check("...what was said in a line that does more is", voiced.aloud("I owe you one.", 'I shake her hand. "I owe you one."') == "I owe you one." and voiced.aloud("i want a mark out of ten", "i want a mark out of ten") != "")
check("...and a long speech is kept by its beginning", len(voiced.aloud("word " * 900, "")) <= voiced.V["unasked"]["line_chars"] + 3)
g.close()
check("6. the tables are sound", data_check.check() == [], data_check.check())
m.finish()
