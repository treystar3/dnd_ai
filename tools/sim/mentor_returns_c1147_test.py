"""(c1147) An earlier offer can still be missed. Returning after the farewell cannot turn the story back."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import DAY, HALL, INN, M, at, by_her, check, finish, game, hers, opened, to_hall, told, visit
from engine import pulse, regard
from npc import unasked


def paid(name):
    g, ws = game(name, location=INN, guild_rank="F",
                 mentor={"stage": "done", "troll_done": True, "paid": 240, "keepsake": "fox", "given": ["draught", "hers", "keepsake"]})
    with ws.operation("test", ""):
        her = hers(ws)
        regard.meet(her, ws.acting, ws.minutes).told = ["parting", "fire"]
        pulse.stay_for(her, M["stays"]["done"], ws.minutes)
        ws.mentor_put(her, HALL)
        ws.store.save_npc(her)
    return g, ws


g, ws = paid("missed_c1147")
last = hers(ws).stays_until - DAY
at(ws, last + 180)
check("first return on her last morning gets the hot mug", "hot" in by_her(to_hall(ws)) and told(ws)[-1] == "going")
g.close()
g, ws = opened("missed_c1147")
got = visit(ws, last + 900)
check("a previously missed invitation stays missed after the hot mug and a reload",
      "mug" not in told(ws) and "cold" not in by_her(got), (told(ws), got))
check("another conversation at the same table is still possible", "writing" in told(ws) and "brother" in by_her(got), got)
check("a later visit neither invents the old offer nor repeats the goodbye",
      not by_her(visit(ws, last + 930)) and told(ws).count("going") == 1 and "mug" not in told(ws), told(ws))
g.close()

g, ws = paid("early_c1147")
at(ws, DAY + 240)
check("a normal early visit still gets the cold offer", "cold" in by_her(to_hall(ws)) and "mug" in told(ws))
check("her last visit still moves forward", "hot" in by_her(visit(ws, hers(ws).stays_until - DAY + 180)))
g.close()

# The same night at the hall, different listeners have heard different things.
day = dict(event="hall", stage="done", paid=True, days=4, last_day=True, desk="shut")
def next_id(heard):
    return (unasked.pick(M["day"], day, heard) or {}).get("id")


check("cold mug eligible on later days without the farewell", unasked.pick(M["day"], {**day, "last_day": False}, ["fire", "evening"])["id"] == "mug")
check("the farewell belongs only to the person who heard it", next_id(["going", "fire", "evening"]) is None and next_id(["fire", "evening"]) == "going")
check("an earlier conversation with her brother's letter is still respected", next_id(["going", "fire", "mug", "evening"]) is None)
finish()
