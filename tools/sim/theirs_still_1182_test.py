"""(f1182) A test player opened his hand to show Maren the ring he meant to propose with, and she put it in her pouch "to keep it safe". Another
tried twenty-two times to run from the troll as she had told them to, and was told each time that they can't. And in two replies of three she was at
the same bit of wood.
Run: python tools/sim/theirs_still_1182_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check                                                                             # noqa: E402
from engine import act, act_outcome, inventory, mentor                                                       # noqa: E402
from npc import unasked                                                                                      # noqa: E402

RING, HAT = "i open my hand for her to see [They show you ring (a small metal band).]", "look [They show you the straw hat (frayed).]"
for said, passage, kept in ((RING, '"I\'ll keep it safe for you." Maren takes the ring and puts it in a pouch at her belt.', "ring"), (RING, 'Maren pockets the ring. "Pretty."', "ring"),
                            (HAT, '"I will hold on to that." Joss nods.', "hat"), (HAT, 'Joss takes the hat and hangs it on his own peg. "Good straw."', "hat"),
                            (RING, 'Maren takes the ring, turns it to the light and puts it back in your palm. "He\'ll like it."', ""), (RING, 'Maren bends to look at the ring. "Keep it dry."', ""),
                            (HAT, 'Joss takes the hat by the brim and hands it back. "Good straw."', ""), ("look [They show you your hand.]", 'Maren takes your hand. "Hold still."', ""),
                            ("i open my hand", 'Maren takes the wood and cuts at it. "Aye."', "")):
    check(f"1. {passage[:60]}", unasked.shown_and_kept(said, passage) == kept, unasked.shown_and_kept(said, passage))

WOOD, NETS = "Just now: whittling a small animal out of a bit of wood, to give her hands something to do.", "Just now: mending a torn net on the landing."
for doing, before, told in ((WOOD, ['Maren turns the wood over. "Aye."'], True), (WOOD, ['Maren whittles. "Aye."'], True), (WOOD, ['Maren looks at the troll. "Aye."'], False), (WOOD, ['Maren nods. "There is wood enough."'], False),
                            (NETS, ['Joss pulls a knot tight in the net. "No."'], True), (NETS, ['Joss gives a small shrug. "No."'], False), (WOOD, [], False)):
    check(f"2. what they are at was shown already: {before}", unasked.at_it(doing, before) == told)

A = act.A["private_actions"]
check("3. getting up is told of you", act_outcome._moment("get back on my feet", A, "", "", False) == "get back on your feet", act_outcome._moment("get back on my feet", A, "", "", False))


def by_the_troll(name):
    g, ws = m.game(name, m.WOOD)
    ws.mentor_put(ws.mentor_record(), m.WOOD)
    mentor.set_stage(ws.player, "harvest")
    ws.begin_going_along(ws.acting, HER, ["parth", "greywood"], "guild_house")
    ws.player.character.inventory.append(inventory.make_good("healing_draught", 20))
    ws.mentor_troll_comes("skinned")
    return g, ws


for n, text in enumerate(("I gather my skirts in after me. That's all of me clear, Maren.", "i leave the draught there and run back up the path", "I leg it")):
    g, ws = by_the_troll(f"runs1182_{n}")
    said = []
    for _ in range(6):
        if ws.combat:
            said += m.fought(ws, text, kind="flee")
    check(f"4. running from it is getting clear, and she strikes: {text}", ws.combat is None and "can't run" not in str(said), ws.combat and (ws.combat.fight.round, ws.combat.fight.mentor_phase))
    g.close()

g, ws = by_the_troll("away1182")                             # asked to keep away before the troll came
ws.hush(ws.acting, HER, True, True)
got = m.fought(ws, "I set my guard.", kind="defend")
got = m.fought(ws, "im well out of it", kind="talk")
check("5. in a fight she hears them, whatever they asked of her before it", "does not hear" not in str(got), got)
g.close()
m.finish()
