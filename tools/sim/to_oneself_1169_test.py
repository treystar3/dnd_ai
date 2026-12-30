"""(f1169) What a character does to nothing but themselves is done. A test player let her hair down to have it looked at and turned her back, the game
answered that it could not be settled, and the one she asked how it looked had seen nothing of it and spoke of a wound.
Run: python tools/sim/to_oneself_1169_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from types import SimpleNamespace as NS                                                                      # noqa: E402
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check                                                                             # noqa: E402
from engine import act, act_outcome                                                                          # noqa: E402

ROWS = NS(rows=[NS(line="Maren (an adventurer)", kind="person", ref="maren"), NS(line="the door", kind="object", ref="door")])
own = lambda text: act_outcome.private_action(text, ROWS, act.A["private_actions"], self_only=True)
for text, told in (("I take my hair down and turn my back to her.", "take your hair down and turn your back to her"), ("i wipe my mouth on the inside of my shirt", "wipe your mouth on the inside of your shirt"),
                   ("i take a few good long breaths", "take a few good long breaths"), ("i get a bit of dirt out of my mouth", "get a bit of dirt out of your mouth"), ("i wipe the blood off me chin", "wipe the blood off your chin"),
                   ("I roll up my sleeve and show my arm to Maren", "roll up your sleeve and show your arm to maren"), ("I bring my hands round very carefully", "bring your hands round very carefully"),
                   ("I tuck my elbow in against my ribs.", "tuck your elbow in against your ribs"), ("I open and close my hands a few times.", "open and close your hands a few times"),
                   ("I turn the cuff back down and do up the button.", "turn your cuff back down and do up your button")):
    check(f"1. done, and told in the player's words: {text}", own(text) == told, own(text))
for text in ("I put my hand on her shoulder", "I put my hands round her neck", "I kiss her hand", "I put my hand on the door", "I find a coin in my boot", "i tip a stone out of my boot", "I pull a rope from my sleeve",
             "I cut my hand", "I heal my leg", "I take some gold", "I take my sword back", "I get my boots", "I hide my hand", "I open and cut my hands", "I open the door and close my hands", "I press the button", "I take my hair down and open the door"):
    check(f"2. with anything else in it, it is the ruling's to say: {text}", not own(text), own(text))

g, ws = m.game("oneself1169")
m.to_wood(ws)
m.stub.plan = [{"kind": "other", "summary": "I take my hair down and turn my back to her"}]
got = ws.play("I take my hair down and turn my back to her")
check("3. in play it is no refusal, and whoever goes along has seen it", "could not be settled" not in str(got) and "hair down" in ws.done_before(ws.store.load_npc(HER), ws.acting), (str(got)[-400:], ws.done_before(ws.store.load_npc(HER), ws.acting)))
m.stub.plan = [{"kind": "show", "item": "crescent just above my wrist", "target": HER}]
got = ws.play("I roll up my sleeve and show her the crescent just above my wrist.")
check("4. a mark on oneself can be shown, and is spoken of", "don't have that to show" not in str(got) and any("just above their wrist" in c.text for c in m.ASKED), str(got)[-400:])
for item, shown in (("my hands", "their hands"), ("the scar on me left arm", "the scar on their left arm"), ("the coin in my hand", ""), ("the ring on my finger", ""), ("my badge", ""), ("the knife at my belt", "")):
    check(f"5. {'shown' if shown else 'a thing, and has to be carried'}: {item}", act_outcome.on_ones_body(item, act.A["private_actions"]) == shown, act_outcome.on_ones_body(item, act.A["private_actions"]))
g.close()
m.finish()
