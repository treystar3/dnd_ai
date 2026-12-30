"""(f1166) What a second reader found by reading eight whole days: a word taken back in the troll fight, a deed done while she keeps away, a letter of a
guessing game taken for a name, what she told unasked counted as what she was asked for, a beast's fall that was the player's own, and how fond she is moved
by a mouth wiped on a sleeve."""
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check, find, finish, game, line, skin, to_wood, win                   # noqa: E402
from engine import act, company, deed_history, reply                                                         # noqa: E402
from npc import life, voiced                                                                                       # noqa: E402
from scenes.combat_scene import untold_falls                                                                 # noqa: E402

FELL = ["The troll falls and does not rise."]
for text, want in (("The troll's fist sends you to the ground.", FELL), ("You fall as the beast looms over you.", FELL), ("Your knees buckle. The beast roars.", FELL),
                   ("The troll falls at your feet.", []), ("The beast crumples to the ground.", []), ("It knocks you down, then sags and dies.", [])):
    check(f"1. told of the foe or not: {text}", untold_falls(text, [FELL[0].rstrip('.')]) == want, untold_falls(text, [FELL[0].rstrip('.')]))

g, ws = game("true_line_1166")
to_wood(ws), find(ws), win(ws), skin(ws)
me = lambda: ws.combat.fighter_in(ws.acting)[1].id
m.fought(ws, "I'm clear", kind="flee")
check("2. said once, she has it", me() in ws.combat.fight.mentor_clear)
for back in ("Maren, I'm not clear, I'm in the way!", "wait, don't swing!", "I'm still in your way"):
    m.put(ws, lambda f: setattr(f, 'mentor_clear', [p.id for p in f.player_fighters()]))
    m.fought(ws, back, kind="talk", target=HER)
    check(f"...and taken back in words, it is not so: {back}", me() not in ws.combat.fight.mentor_clear, ws.combat.fight.mentor_clear)
m.put(ws, lambda f: setattr(f, 'mentor_clear', [p.id for p in f.player_fighters()]))
type(ws.combat).refusal = lambda *a: True                      # (no such place here)
m.fought(ws, "I take the higher ground", kind="move", move="high_ground")
check("...and a step that came to nothing takes nothing back", me() in ws.combat.fight.mentor_clear)
g.close()

unseen = re.compile(rf"\b(?:{'|'.join(reply.R['done_here']['unseen']).replace('{them}', 'maren')})\b")
for text, hid in (("i write may in the dirt while maren looks away", True), ("i hide the coin", True), ("i drop the raw wolf hide at maren's feet", False), ("i write may in the dirt", False)):
    check(f"3. open to see, or not: {text}", bool(unseen.search(text)) == hid)
for text, along in (("I head back to Parth with the hides tied together", False), ("let's go back together", True), ("we walk back together", True), ("come on then", True)):
    check(f"4. asks somebody along, or not: {text}", company.calls_along(text) == along)

g, ws = game("true_line_1166b")
to_wood(ws)
line(ws, "leave me alone", kind="talk", target=HER, speech="leave me alone")
m.stub.act_ruling = {"sense": "yes", "why": "easy to find", "needs": [{"kind": "thing", "name": "a stick", "what": "off the ground"}]}
line(ws, "i draw a boat in the mud", kind="other", summary="draws a boat")
last = [o for o in ws.store.load_operations()["ops"] if o.get("deed") and o["text"].startswith("i draw")][-1]
check("5. what is done while she keeps away she was not there for", HER not in (last["deed"].get("before") or ()), last["deed"])
for text, moved in (("i wipe my mouth on the inside of my shirt", False), ("i sit down hard", False), ("i put my coat round her shoulders", True), ("i spit at Maren", True)):
    check(f"6. how fond she is moves by what is done to her: {text}", act._done_to(ws, HER, text) == moved)
check("...and anybody else's as it did", act._done_to(ws, "nobody_here", "i wipe my mouth"))
for text, name, want in (("ok another one. G", "G", False), ("call me Tobias", "Tobias", True), ("i tobble along", "Tob", False)):
    ans = NS(learned_name=name, they_promised="", remember="", they_answered="", trust_change=0, trust_reason="")
    _, got = life.apply_answer(ws.store.load_npc(HER), ws.store, ans, ws.acting, text, "share", False, "Right.", text)
    check(f"7. a name is one they gave: {text}", (got.knows_as == name) == want, got.knows_as)
g.close()

of = lambda text: [x for x in voiced.misses(NS(name="Hob Tally", id="hob", gender="male"), text, "", text, (), []) if "has not done it" in x]
for text, told in (("He waits until you step back before he lifts the latch.", True), ("Once you are clear of the door, he shuts it.", True), ("He watches you work the knife.", False), ("He waits until the kettle sings.", False)):
    check(f"8. what the stranger does is theirs to do: {text}", bool(of(text)) == told, of(text))
finish()
