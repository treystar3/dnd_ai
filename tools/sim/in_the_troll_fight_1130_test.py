"""(f1130 to f1132, f1142) What a line is when somebody stands in the fight beside the character. Six test players, 2026-12-29: "I'm clear", said before the
mentor had the troll in hand, was read as running away and refused, and no round ever passed again; "what do I do??" was a blow at the troll; and a
healing draught went into somebody who was not hurt. Played on the mentor's troll, on her standing by the wolves, and on a guard with no mentor in it.
Run: python tools/sim/in_the_troll_fight_1130_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import CHOICE, HER, POTION, check                                                             # noqa: E402
from engine import combat, inventory, mentor                                                                 # noqa: E402
from llm.contracts import CombatIntent                                                                       # noqa: E402
from npc.models import NPC                                                                                   # noqa: E402

ANSWERED = []
m.stub.a_NPCReply = lambda u, k: {"speech": "Go on, then.", "intent": "small_talk", **({"they_are_clear": False} if "they_are_clear" in k["format"]["properties"] else {})}


def listening(ws):
    real = type(ws).on_talk
    ws.on_talk = lambda intent, text, *a, **k: ANSWERED.append(intent.target) or real(ws, intent, text, *a, **k)


def said(ws, text, **choice):
    """(who answered, rounds gone by, what reached the page) of one line of the fight, read as this choice."""
    n, was = len(ANSWERED), ws.combat.fight.round
    got = m.fought(ws, text, **choice)
    return list(dict.fromkeys(ANSWERED[n:])), (ws.combat.fight.round if ws.combat else 99) - was, got


def by_the_troll(name):
    g, ws = m.game(name, m.WOOD)
    ws.mentor_put(ws.mentor_record(), m.WOOD)
    mentor.set_stage(ws.player, "harvest")
    ws.begin_going_along(ws.acting, HER, ["parth", "greywood"], "guild_house")
    ws.player.character.inventory.append(inventory.make_good("healing_draught", 20))
    ws.mentor_troll_comes("skinned")
    listening(ws)
    return g, ws


g, ws = by_the_troll("clear1130")
foe = ws.combat.fight.enemies()[0].id
who, went, got = said(ws, "what do I do??", kind="attack", target=foe)
check("1. a line that only asks strikes nobody: whoever fights beside them answers, and no round goes by", (who, went) == ([HER], 0), (who, went, got))
who, went, got = said(ws, "thats not a wolf", kind="talk", target=foe)
check("...and words that speak of a foe that will not be talked to are for them", (who, went) == ([HER], 0) and "talked out of" not in m.words(got), (who, went, got))
who, went, got = said(ws, "Get back, you ugly brute!", kind="talk", target=foe)
check("...but what is shouted at the foe is not", who == [] and "talked out of" in m.words(got), (who, got))
who, went, got = said(ws, "Good dog, easy now.", kind="talk", target=foe, approach="persuade")
check("...nor is what is crooned at it", who == [] and "talked out of" in m.words(got), (who, got))
who, went, got = said(ws, "I run for it!", kind="flee")
check("2. there is no running from it before she has it held", went == 0 and "can't run" in m.words(got), (went, got))
who, went, got = said(ws, "I'm clear", kind="flee")
check("...but \"I'm clear\" before anybody waits on it is getting out of the way: a round goes by, and nothing is refused", went == 1 and "can't run" not in m.words(got), (who, went, got))
for _ in range(3):
    if ws.combat.fight.waits_on_word:
        break
    said(ws, "I set my guard.", kind="defend")
check("...and in a round or two she waits on the word", ws.combat.fight.waits_on_word, ws.combat.fight.mentor_phase)
for text, read in (("all clear, hit him!", {"kind": "attack", "target": foe}), ("clear", {"kind": "other"}), ("I'm clear Maren", {"kind": "flee"}), ("ok im out of the way now", {"kind": "move", "move": "back"})):
    who, went, got = said(ws, text, **read)
    check(f"3. once she does, '{text}' is the word to her, however it was read", who == [HER], (who, went, got))
who, went, got = said(ws, "maren love im clear you can hit it now", kind="attack", target=foe)
check("...and so it is run together with what she is to do", who == [HER], (who, went, got))
who, went, got = said(ws, "I swing at its leg and get clear", kind="attack", target=foe)
check("...and a blow struck is a blow", who == [], (who, got))
g.close()

g, ws = by_the_troll("run_on1142")
foe = ws.combat.fight.enemies()[0].id
who, went, got = said(ws, "Maren, kill it!", kind="attack", target=foe)
check("4. (f1142) told to do what she is at, it is a word to her: no blow of theirs, and no order", (who, went) == ([HER], 0) and "You tell" not in m.words(got), (who, went, got))
fresh = lambda text: ws.combat.meant_here(CombatIntent(kind="attack", target=foe), text, ws.acting).kind
for text in ("Maren, guard me. Attack the troll.", "Maren, guard me! Attack the thing!", "Maren, cover me. Swing my axe at it", "Stab it. Maren, guard me!", "Maren keep it busy. I stab the troll"):
    check(f"...(f1148) with a blow of their own beside it, the blow is struck: {text}", fresh(text) == "attack", fresh(text))
for text in ("Maren! Kill it!", "Maren, kill it! Now!", "Maren, kill it! It's getting up!", "Oh god. Maren, kill it!", "Maren, hit it! Hit it now!", "Come on, Maren! Kill it!", "Please, Maren. Kill it.",
             "Maren, attack! Go for the legs!", "Maren, kill it. You can do it.", "Maren, attack the troll!", "kill the troll maren", "hit it now maren!", "Hit it! Maren, hit it!", "Go for its eyes! Maren, attack!", "Maren, grab it and hit the troll in the head", "Maren, protect me, kill the troll",
             "Maren, attack it. Kill that troll!", "Maren, attack! Stab the troll in the leg."):
    check(f"...and a cry or a word more beside the order leaves it hers: {text}", fresh(text) == "talk", fresh(text))
for text in ("attack it with maren", "i hit it maren", "hit the troll like maren"):
    check(f"...and a blow that only names her is theirs: {text}", fresh(text) == "attack", fresh(text))
for text in ("im clear hit it while its down", "im clear hit it while you can"):
    check(f"...and what she is to do while it is so is no doubt of it: {text}", ws.combat.says_clear(text))
for text in ("what if i miss?", "why not help me", "why don't i have a sword", "why not kill it yourself"):
    check(f"...and a question with no blow in it is a question: {text}", fresh(text) == "talk", fresh(text))
who, went, got = said(ws, "do your job", kind="talk", target=foe)
check("...asking for a hand is for her, whomever the reading has it said to", who == [HER] and "talked out of" not in m.words(got), (who, went, got))
for n in range(4):
    who, went, got = said(ws, "maren love im clear you can hit it now", kind="attack", target=foe)
    if ws.combat is None or ws.combat.fight.waits_on_word:
        break
check("...and that they are clear, run together with the rest, is getting clear: rounds go by, till she waits on it", went > 0 and (ws.combat is None or ws.combat.fight.waits_on_word), (n, who, went, got))
scene = ws.combat
for text in ("Maren, get away from it!", "Get out of the way, Maren!", "Out of the way!", "you hold it while i get clear", "maren you have to wait im nearly clear", "do your thing im nowhere near clear",
             "get Odly out of the way", "Swing at its leg and get clear", "Attack the troll and get out of the way"):
    check(f"5. (f1148) told to somebody else, or not yet so: {text}", not scene.says_clear(text))
drinks = CombatIntent(kind="item", item="healing draught")
check("5. (f1157) said beside the use of a thing, it is used", scene.meant_here(drinks, "I'm clear. Drink the healing draught.", scene.ws.acting).kind == "item")
for text in ("I am clear you can hit it now", "i am clear", "im clear maren hit it", "I'm out of your way maren go on", "im out of the way maren im clear", "you can hit it now, im clear", "you can hit it now im clear", "ok love I'm clear"):
    check(f"5. says that they are clear: {text}", scene.says_clear(text))
for text in ("hit it when im clear", "am I clear", "do you think im clear", "im not clear you fool", "clear the brush away", "I'm clear about what you said", "you clear the way", "is it clear", "take care im out of draughts"):
    check(f"...does not: {text}", not scene.says_clear(text))
g.close()

g, ws = m.game("wolves1130")
m.to_wood(ws)
m.find(ws)
listening(ws)
foe = ws.combat.fight.enemies()[0].id
who, went, got = said(ws, "where do I hit it", kind="attack", target=foe)
check("6. by the wolves, she who only stands by is asked as well", (who, went) == ([HER], 0), (who, went, got))
who, went, got = said(ws, "why not stab it in the eye", kind="attack", target=foe)
check("...(f1148) a question that puts a blow forward is one", who == [] and went == 1, (who, went))
who, went, got = said(ws, "I hit it where it hurts", kind="attack", target=foe)
check("...and a blow that has a question's word in it is a blow", who == [] and went == 1, (who, went))
g.close()

g, ws = by_the_troll("draught1130")
had = m.draughts(ws)
who, went, got = said(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
check("7. a draught that only heals is not spent on her before she is hurt: it stays in the pack, and the line says why", m.draughts(ws) == had and went == 0 and "is not hurt" in m.words(got), (had, m.draughts(ws), got))
said(ws, "I set my guard.", kind="defend")
hurt = ws.combat.fight.mentor_ally.hp
who, went, got = said(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
check("...and the same line, once she is, gets it into her, with no turn or allowance spent on the first", ws.combat.fight.mentor_ally.hp > hurt and went == 0, (hurt, got))
g.close()
m.finish()
