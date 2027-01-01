"""(f1121) A look for the quarry's signs is that search from its first minute, and takes its time once. A sign is looked for on the ground of the place:
one on a sleeve or on the clerk, or of a foot the quarry has not, is a look."""
from maren_day import check, find, finish, game, line, to_wood
from engine import encounters
from world.loader import authored

w = authored()
for quarry, own, other in (("wolf", ("paw prints", "pawprints", "their tracks", "fur on the brambles", "blood on the leaves", "tracks in the mud by the stream", "prints near the old oak tree", "signs left by the wolves", "tracks around here", "tracks that look fresh"),
                            ("hoofprints", "hoof prints", "blood on my sleeve", "blood on the clerk", "fur on her collar", "scratch marks on the door", "blood on my sword", "blood that isn't mine", "tracks left by the wagon")),
                           ("boar", ("hoofprints", "hoof prints", "tracks in the mud"), ("paw prints", "pawprints", "blood on the cart"))):
    for thing in own:
        check(f"1. {quarry}: {thing!r}", encounters.signs_of(w, thing, quarry))
    for thing in other:
        check(f"...{quarry}: not {thing!r}", not encounters.signs_of(w, thing, quarry))
took = {}
for name, go in (("searched", find), ("looked", lambda ws: line(ws, "I look at the trees for fur.", kind="look", seek="fur"))):
    g, ws = game(f"searched_once_1121_{name}")
    to_wood(ws)
    before = ws.minutes
    go(ws)
    took[name] = (ws.minutes - before, ws.combat is not None and ws.combat.fight.mentor)
    g.close()
check("2. found by a search or by a look for fur: the same time, once", took["searched"] == took["looked"] and took["looked"][1], took)
finish()
