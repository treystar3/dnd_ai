"""(f1158 to f1160) A test player shouted "ive got safely out of her way" forty times and was never heard: before she has the troll held, the
words were matched to a list, and only then left to her. Another heard "get clear, then shout" straight after they had. A third never read that
the troll had died. And a she who fought beside them was "he" in one round of ten."""
import sys
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check, finish                                                                     # noqa: E402
from engine import company, inventory, mentor, names                                                          # noqa: E402
from llm.contracts import CombatIntent                                                                       # noqa: E402
from npc import unasked                                                                                      # noqa: E402
from scenes import combat_scene                                                                              # noqa: E402

ASKED, SAYS_SO = [], ("safely out", "nowhere near you now", "off up the bank")

def reply(u, k):
    said = u.split('THEY SAY: "')[1].split('"')[0]
    asked = "they_are_clear" in k["format"]["properties"]
    ASKED.append((said, asked))
    return {"speech": ["Go on, then.", "Good.", "Right."][len(ASKED) % 3], "intent": "small_talk", **({"they_are_clear": any(s in said for s in SAYS_SO)} if asked else {})}

m.stub.a_NPCReply = reply

def by_the_troll(name):
    g, ws = m.game(name, m.WOOD)
    ws.mentor_put(ws.mentor_record(), m.WOOD)
    mentor.set_stage(ws.player, "harvest")
    ws.begin_going_along(ws.acting, HER, ["parth", "greywood"], "guild_house")
    ws.player.character.inventory.append(inventory.make_good("healing_draught", 20))
    ws.mentor_troll_comes("skinned")
    return g, ws

for n, text in enumerate(("i shout down to maren that ive got safely out of her way", "Maren! I'm nowhere near you now!", "im off up the bank maren")):
    g, ws = by_the_troll(f"clear1158_{n}")
    m.fought(ws, "I set my guard.", kind="defend")
    f = ws.combat.fight
    check(f"1. hit, and not yet holding it, she is asked whether they are clear: {text}", f.mentor_phase == 1 and ws.combat.part_of(HER, "Maren Holt", ws.acting) == "near", f.mentor_phase)
    m.fought(ws, "are you all right?", kind="talk")
    check("...a question is no such word, and no round goes by", ASKED[-1][1] and f.mentor_phase == 1 and not f.mentor_clear, (ASKED[-1], f.mentor_phase, f.mentor_clear))
    m.fought(ws, text, kind="talk")
    check("...the word is heard however it is said: she has it held, and strikes, with no second asking", ws.combat is None, ws.combat and (ws.combat.fight.mentor_phase, ws.combat.fight.mentor_clear))
    g.close()

g, ws = by_the_troll("clear1158_list")
m.fought(ws, "I set my guard.", kind="defend")
m.fought(ws, "I'm clear", kind="flee")
check("2. said in plain words, it is not asked for again", ws.combat is None, ws.combat and ws.combat.fight.mentor_phase)
g.close()

g, ws = by_the_troll("clear1158_back")
m.fought(ws, "I'm clear", kind="flee")
f = ws.combat.fight
check("...said before it has hit her, it is kept", f.mentor_phase == 1 and len(f.mentor_clear) == 1, (f.mentor_phase, f.mentor_clear))
m.fought(ws, "I climb onto the troll's back and hang on", kind="other", summary="climbs onto the troll's back")
f = ws.combat and ws.combat.fight
check("...and it is no longer so of one who goes back in: she holds it, and waits", bool(f) and f.waits_on_word and not f.mentor_clear, f and (f.mentor_phase, f.mentor_clear))
g.close()
for n, (text, hears) in enumerate((("i get right over by the roots and shout across to her that im clear over here", True), ("I run up the bank and yell to Maren that I'm out of the way", True),
                                   ("i stab the troll and shout that im clear", False), ("I climb on the troll's back and shout that I'm clear", False), ("i get behind the roots and shout at the troll", False))):      # (f1170)
    g, ws = by_the_troll(f"clear1170_{n}")
    m.fought(ws, "I set my guard.", kind="defend")
    f = ws.combat.fight
    check(f"2b. told that they are clear, in a line that got them there, or not: {text}", ws.combat.says_clear(text) == hears)
    if hears:
        m.fought(ws, text, kind="move")
        check("...and she does not ask for it again", ws.combat is None or f.mentor_clear or f.mentor_struck, ws.combat and (f.mentor_phase, f.mentor_clear))
    g.close()
for n, (text, back) in enumerate((("i jump the brambles and land clear on the far side", True), ("i go sliding down the bank feet first", True), ("I climb up behind the troll to get on its back", False))):      # (f1173, f1180)
    g, ws = by_the_troll(f"clear1173_{n}")
    m.fought(ws, "I set my guard.", kind="defend")
    was = ws.combat.fight.round
    m.fought(ws, text, kind="move", move="high_ground")
    check(f"2c. no height to take here, {'and it is a way out of reach all the same' if back else 'and that is all it was for'}: {text}", (ws.combat is None or ws.combat.fight.round > was) == back, (was, ws.combat and ws.combat.fight.round))
    g.close()
g, ws = by_the_troll("clear1180")
for text, said in (("i get right over by the roots and shout across to her that im clear over here.", True), ("I run back and shout that I'm clear!", True), ('I run back and shout, "I\'m clear!"', True), ('I run back and shout "I\'m clear"', True),
                   ("I run up the bank, shouting that I'm clear.", True), ("I back off and tell her to wait until I'm clear", False), ("I back away and call to Maren not to swing before I'm clear.", False),
                   ("Tell me when I'm clear", False), ("I run back and tell her I think I'm clear", False), ("I climb on the troll's back and shout that I'm clear", False)):
    check(f"2d. {'told that they are clear' if said else 'not that they are clear'}: {text}", ws.combat.says_clear(text) == said)
g.close()
for n, (text, kind, hears) in enumerate((("IM WELL CLEAR OF THAT SWORD", "defend", True), ("Maren, I've got myself up the bank!", "move", True), ("im hurt", "defend", True),
                                         ("I'm getting behind that tree", "move", False), ("i leg it as fast as i can", "move", False))):
    g, ws = by_the_troll(f"clear1158_say{n}")
    m.fought(ws, "I set my guard.", kind="defend")
    o, was = len(ASKED), ws.combat.fight.round
    m.fought(ws, text, kind=kind, **({"move": "back"} if kind == "move" else {}))
    check(f"2. read as {kind}, {'a word to her' if hears else 'a deed'}: {text}", (len(ASKED) > o and ASKED[o] == (text, True)) == hears and (hears or ws.combat.fight.round > was), (ASKED[o:], was, ws.combat and ws.combat.fight.round))
    g.close()
for first, second in (("I'm clear", "I'm on its back now"), ("I'm clear", "I'm at the troll's throat with my knife"), ("I'm clear", "I climb onto its back")):
    g, ws = by_the_troll("clear1158_on" + second[:9].replace("'", "").replace(" ", ""))
    m.fought(ws, first, kind="flee")
    m.fought(ws, second, kind="other", summary="gets on the troll")
    m.fought(ws, "I set my guard.", kind="defend")
    check(f"2. close to it again, it is no longer so: {second}", bool(ws.combat) and not ws.combat.fight.mentor_clear and ws.combat.fight.waits_on_word, ws.combat and (ws.combat.fight.mentor_phase, ws.combat.fight.mentor_clear))
    g.close()
g, ws = by_the_troll("clear1158_words")
for want, lines in ((True, ("IM WELL CLEAR OF THAT SWORD", "I'm standing well back", "I'm off up the bank", "Got clear!", "well away now", "Maren, I'm well away from it. Finish it!", "I'm bleeding", "Im hurt, help me", "I've got myself up the bank",
                            "I'm out of its reach")),
                    (False, ("I'm on its back now", "im done waiting i cut its leg", "I've got my rope round its legs", "im on its back stabbing it", "I've had enough of this I stab it", "im behind it so i cut its leg", "i'm about to throw the net",
                             "I have to get out of here", "I'm ready", "I'm getting behind that tree", "Am I clear? I'm not sure"))):
    for text in lines:
        check(f"2. {'said of oneself' if want else 'done, or asked'}: {text}", ws.combat.how_they_are(text) == want)
g.close()
for part in ("near", "heard", "clears", "strikes"):
    check(f"3. what she is told of it names what is fought: {part}", "troll" in unasked.standing_by(part, "female", "troll") and "{" not in unasked.standing_by(part, "female"), unasked.standing_by(part, "female", "troll"))

STORY = ["You set your guard and wait", "Maren lets go of the troll, and her greatsword comes round.", "Maren Holt hits the troll with her greatsword: a devastating blow [h1]", "The troll falls and does not rise"]
for text, want in (("You pull back into an open stance, breathing through your nose as your hands find a firm grip once more.", ["The troll falls and does not rise."]),
                   ("Maren's sword comes round, and the brute drops like a felled oak.", []), ("The brute crumples into the mud and lies still.", []), ("You stumble and fall. The troll's arm sweeps past and Maren braces.", ["The troll falls and does not rise."])):
    check(f"4. a fall the telling leaves out is said: {text[:40]}", combat_scene.untold_falls(text, STORY) == want, combat_scene.untold_falls(text, STORY))
check("...and a round where nobody fell says nothing", combat_scene.untold_falls("You breathe.", STORY[:3]) == [])

for text, want in (("Maren Holt moves before gravity can take hold. His hand clamps onto your chest, his strength anchoring you.", "Maren Holt moves before gravity can take hold. Her hand clamps onto your chest, her strength anchoring you."),
                   ("Maren sits beside you, his greatsword propped between his knees. He says nothing.", "Maren sits beside you, her greatsword propped between her knees. She says nothing."),
                   *((same, same) for same in ("Maren lets go of the troll, and his greatsword comes round.", "Maren drives the beast back, his blade flashing.", "Maren steps in. The hound surges, his teeth in your flank.",
                                               "The beast abandons his focus on Maren. He lunges forward, snapping those massive jaws.", "Maren falls back. His jaws snap shut.", "Maren kneels by the dead man. She closes his eyes. Maren looks up, his face still.", "You raise his sword.", "This is the heath."))):
    got = names.nobody_is_he(text, ["Maren Holt"], ["wolf", "wolves", "troll"])
    check(f"5. hers where only she can be meant, and otherwise as it was told: {text[:45]}", got == want, got)
for text in ("dont come with me please", "leave me alone, im tired", "i dont want to talk", "im not in the mood to talk", "i need a minute on my own", "Don't follow me."):
    check(f"6. (f1161) asked for in the letters most type, it is asked for: {text}", company.hushes(text))
for text in ("dont leave me alone", "excuse me a minute", "im all right", "hes a wont of mine"):
    check(f"...and this is not: {text}", not company.hushes(text))
finish()
