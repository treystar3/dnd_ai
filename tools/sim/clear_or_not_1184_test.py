"""(f1184) A shout to draw the troll's eye was taken for the word that he was clear, and "I'm clear! Wait, don't swing!" for leave to swing. Whoever was
asked to keep away came back with a question of the game's own, and an apprentice he told her of became himself.
Run: python tools/sim/clear_or_not_1184_test.py"""
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check                                                                             # noqa: E402
from engine import act, act_outcome, inventory, mentor                                                       # noqa: E402
from npc import unasked                                                                                      # noqa: E402

A = act.A["private_actions"]
for said, whole in (("kick the chest open with my boot", ""), ("wipe my mouth on the inside of my shirt", "wipe your mouth on the inside of your shirt"), ("pull the door shut with my foot", ""), ("rub the back of my neck", "rub the back of your neck")):
    check(f"1. {said}", act_outcome._moment(said, A, "", "", False) == whole, act_outcome._moment(said, A, "", "", False))
for said, body in (("the token in my hand", False), ("the seed in my palm", False), ("the swollen knuckles on my hand", True), ("my bitten hand", True), ("my blistered palm", True), ("my broken toes", True)):
    check(f"1. shown: {said}", bool(act_outcome.on_ones_body(said, A)) == body, act_outcome.on_ones_body(said, A))
for note, called, told in (("The stranger had an apprentice named Lew and spoke of training them near fire.", "Ivo", "You had an apprentice named Lew and spoke of training Lew near fire."),
                           ("The stranger taught Lew to protect their wrist.", "Ivo", "You taught Lew to protect Lew's wrist."), ("The stranger has a daughter named May and pays a man to write their letters.", "Davy", "You have a daughter named May and pays a man to write your letters."),
                           ("The stranger is called Ivo and wants me to show them the mark.", "Ivo", "You are called Ivo and want them to show you the mark.")):
    check(f"2. {note}", unasked.meant(NS(remember=note), called) .endswith(told), unasked.meant(NS(remember=note), called))


def by_the_troll(name):
    g, ws = m.game(name, m.WOOD)
    ws.mentor_put(ws.mentor_record(), m.WOOD)
    mentor.set_stage(ws.player, "harvest")
    ws.begin_going_along(ws.acting, HER, ["parth", "greywood"], "guild_house")
    ws.player.character.inventory.append(inventory.make_good("healing_draught", 20))
    ws.mentor_troll_comes("skinned")
    return g, ws


g, ws = by_the_troll("said1184")
c = ws.combat
for text, plain, may in (("I'm clear!", True, True), ("Clear! Are you hurt?", True, True), ("Wait! ... I'm clear.", True, True), ("*I signal that I'm clear*", True, True), ("im well out of it, love", False, True),
                         ("I'm clear! Wait, don't swing!", False, False), ("I'm not clear! Can you wait?", False, False), ("I'm not clear, hurry up!", False, False), ("I'm clear! Don't swing, okay?", False, False), ("I'm clear! Why don't you swing?", True, True),
                         ("I drink the draught. Clear!", True, True), ("I dodged it! Swing now!", False, True), ("I shove it back! Are you all right?", False, True), ("I try to stab it and shout that I'm clear", False, False), ("Are you clear?", False, True),
                         ("I try to draw its eye with a shout.", False, False), ("Back off, you brute!", False, False), ("Hit it now, Maren!", False, True), ("Do it!", False, True)):
    check(f"3. {text}", (c.says_clear(text), c.may_be_clear(text)) == (plain, may), (c.says_clear(text), c.may_be_clear(text)))
g.close()

for n, (text, kind, struck) in enumerate((("*I signal that I'm clear*", "other", True), ("Drink the draught. Clear!", "item", True), ("I drink the draught. Clear!", "item", True), ("I'm clear! Wait, don't swing!", "talk", False), ("Clear! Are you hurt?", "talk", True),
                                          ("Stay over there! I'm clear!", "talk", True))):
    g, ws = by_the_troll(f"runs1184_{n}")
    for _ in range(6):
        if ws.combat and not ws.combat.fight.waits_on_word:
            m.fought(ws, "I set my guard.", kind="defend")
    check("4. she has it held", ws.combat and ws.combat.fight.waits_on_word)
    got = m.fought(ws, text, kind=kind, **({"item": "healing draught"} if kind == "item" else {}))
    check(f"4. held, and said: {text}", (ws.combat is None) == struck, got)
    g.close()

g, ws = m.game("apart1184", m.WOOD)
ws.mentor_put(ws.mentor_record(), m.WOOD)
her = next(p for p in ws.present if p.id == HER)
import scenes.audit_actions as aa                                                                            # noqa: E402
heard = []
aa.generate = lambda task, system, req, *a, **k: heard.append(req) or NS(line="Into the trees?", speaker=HER)
ws.partner = her
for away in (False, True):
    ws.pending_clarify = None
    ws.player_of(ws.acting).left_be = [HER] if away else []
    with m.L.capture() if hasattr(m, "L") and hasattr(m.L, "capture") else __import__("contextlib").nullcontext():
        ws.ask_back("move", "i walk off into the trees", "no such place")
    check(f"5. the game's question is put by {"nobody" if away else "her"}", (HER in heard[-1]) != away, heard[-1])
g.close()

# (f1185) in the game's own requests: what she is at is told while no passage of hers on the page shows it, and a question of hers they did not answer, once
from npc import voiced                                                                                       # noqa: E402
g, ws = m.game("wood1185")
m.to_wood(ws)
m.find(ws)
m.win(ws)
m.skin(ws)
m.end_troll(ws)
voiced.V["enabled"] = True
m.SILENT.discard("NPCVoice")
says = [""]
m.stub.a_NPCVoice = lambda u, k: {"passage": says[0]}
from engine import regard                                                                                    # noqa: E402
with ws.operation("test", ""):
    her = m.hers(ws)
    regard.own(her, ws.acting).asked = dict(id="stop", what="whether the two of you can stop here a while", keeps="whether you would stop", minute=ws.minutes)
    ws.store.save_npc(her)
    ws.present = [her if p.id == HER else p for p in ws.present]
WOODEN, OTHER = 'Maren turns the bit of wood over in her fingers. "Aye, number {n} will do."', 'Maren looks along the path. "Quiet out here, says number {n}."'
got = []
for n, (text, passage) in enumerate((("Nice morning, this.", WOODEN), ("I had a dog like that once.", OTHER), ("He was brown all over.", OTHER), ("He ate my hat.", OTHER))):
    m.stub.reply_extra = {"heard_as": "asks_them", "reveals": [], "they_answered": ""}      # nothing of her own to tell beside it
    says[0], o = passage.format(n=n), len(m.ASKED)
    m.line(ws, text, kind="talk", target=HER, speech=text)
    req = next((a.text for a in m.ASKED[o:] if a.title == "NPCVoice"), "")
    got.append(("Just now: " in req, "you have not told" in req, bool(req)))
check("6. what she is at is told, is left out while it was just shown, and is told again", [a for a, _, _ in got][1:] == [False, False, True], (got, list(ws.recent_narration)[-5:]))
check("7. her question that they did not answer is told once, and let go", [b for _, b, _ in got] == [True, False, False, False] and all(c for _, _, c in got), got)
g.close()
m.finish()
