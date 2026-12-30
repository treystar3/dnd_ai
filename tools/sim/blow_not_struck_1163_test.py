"""(f1163) A test player met the troll and read of the greatsword cutting into its shoulder, before the fight had begun: who strikes whom is the game's
to decide, and what a person does beside their words shows no blow landing on a foe."""
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, by_her, check, find, finish, game, skin, to_wood, win                             # noqa: E402
from npc import voiced                                                                                       # noqa: E402

g, ws = game("blow_not_struck_1163")
other = NS(name="Hob Tally", id="hob", gender="male")
to_wood(ws), find(ws), win(ws)
for who in (ws.store.load_npc(HER), other):
    of = lambda text: [x for x in voiced.misses(who, text, "", text, (), []) if x.startswith(voiced.V["again"]["lands"].split("{")[0])]
    for text in ('She swings the massive blade in a wide arc that bites into the troll\'s shoulder. "Get behind me."', '"Back!" The axe sinks into its hide.', 'His spear drives deep into the old boar.'):
        check(f"1. {who.name}: no blow of theirs is told: {text}", of(text))
    for text in ('She swings her greatsword in a wide arc, the steel singing as it cuts the air. "Get behind me."', "She takes a slow cut at the wood, the knife biting into the grain.", "She raises her greatsword between you and the troll.",
                 'She drives the blade into the mud beside the dead wolf.', '"My blade bit into the troll\'s shoulder once."'):
        check(f"...and what lands on nobody is theirs: {text}", not of(text), of(text))

voiced.V["enabled"] = True
said = []
m.stub.a_NPCVoice = lambda u, k: said.append(u) or {"passage": 'She swings the greatsword and the steel bites deep into the troll\'s shoulder. "That\'s a troll. Get behind me."'}
m.SILENT.discard("NPCVoice")
got = by_her(skin(ws))
check("2. told so each time, it is asked for again and then only the words are kept", len(said) > 1 and "Get behind me" in str(got) and "bites" not in str(got), (len(said), got))
g.close()
finish()
