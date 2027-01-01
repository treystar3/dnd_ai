"""(f1091) What a person with a voice of their own is told is around them is what is there. The small things of a place are the same ones a line
later, and another place has others; what the game holds to be lying there comes first: the fallen, whoever's kill they were, and what was
set down. What she is said to be at after a fight goes by that fight's end, not by the one before it."""
import random
import sys

from maren_day import HER, WOOD, check, end_troll, find, finish, game, hers, line, skin, to_board, to_wood, win
from engine import inventory, reach
from npc import voiced
from scenes.world import WorldScene

ROWS = reach.R["about"]
wood = next(k for k in ROWS if len(ROWS[k]) > reach.R["has"])
one = reach.about(wood, "a_place", "")
check("1. a place has the same few of the things such a place has, whenever it is asked", one == reach.about(wood, "a_place", "") and len(one) == reach.R["has"]
      and set(one) <= set(ROWS[wood]), one)
check("...another place, or another spot in it, has its own", len({tuple(reach.about(wood, f"p{i}", s)) for i in range(8) for s in ("", "a")}) > 4)
check("...and what is asked of no place at all is the whole list, as it was", reach.about(wood) == list(ROWS[wood]))

V = voiced.V["around"]
v = voiced.Voice("a ferryman", "", around=["a rope", "a post", "mud", "a gull"], here=["two dead eels"])
got = [voiced.dealt(v, random.Random(i)) for i in range(30)]
check("2. what is lying there is always among what they are told of, and no more is told than before", all("two dead eels" in x and len(x) == V for x in got), got[0])
v = voiced.Voice("a ferryman", "", around=["a rope", "a post", "mud", "a gull"])
check("...and with nothing lying there it is drawn from the place, as it was", all(len(x) == V and set(x) <= set(v.around) for x in (voiced.dealt(v, random.Random(i)) for i in range(30))))

voiced.V["enabled"], SEEN = True, []
_voice_for = WorldScene.voice_for


def _seen(self, *a, **k):
    SEEN.append(_voice_for(self, *a, **k))
    return SEEN[-1]


WorldScene.voice_for = _seen

g, ws = game("around_1091")
to_wood(ws)
find(ws)
win(ws)
wolves = len(ws.bodies_here())
check("3. the wolves dead, she stands by them, and they are what lies there", "wolves" in hers(ws).activity and ws.on_the_ground(ws.acting)[0].endswith("dead wolves"),
      (hers(ws).activity, ws.on_the_ground(ws.acting)))
skin(ws)
had = len(ws.store.load_place(WOOD).carcasses)
end_troll(ws)
check("4. the troll dead, what she is at is no longer the wolves' and is so at once, with no line between", ws.combat is None and "wolves" not in hers(ws).activity
      and next(n.activity for n in ws.present if n.id == HER) == hers(ws).activity, hers(ws).activity)
lies = ws.on_the_ground(ws.acting)
check("...the troll lies there with them, though it was not theirs", len(ws.bodies_here()) == wolves + 1 and lies[0].endswith("a dead troll"), lies)
check("...and there is nothing more of it for them to work", len(ws.store.load_place(WOOD).carcasses) == had)
SEEN.clear()
line(ws, '"What do we do now?"', kind="talk", target=HER)
check("5. her answer is written from it", SEEN and SEEN[-1].here == lies and SEEN[-1].around == reach.about(ws.place.type, WOOD, ws.player.spot or ""), SEEN and (SEEN[-1].here, SEEN[-1].around))
g.close()

g, ws = game("around_1091_hall")
to_board(ws)
check("6. in a hall with nothing on the floor, nothing is said to lie there", ws.on_the_ground(ws.acting) == [], ws.on_the_ground(ws.acting))
with ws.operation("test", ""):
    at, thing = ws.store.load_place(ws.player.location), inventory.make_good("healing_draught" if "healing_draught" in inventory.GOODS else next(iter(inventory.GOODS)), 1)
    inventory.leave_on_ground(at, thing, ws.minutes)
    ws.store.save_place(at)
name = inventory.label(thing)
check("...and a thing set down there is", ws.on_the_ground(ws.acting) == [name], ws.on_the_ground(ws.acting))
g.close()

sys.exit(finish())
