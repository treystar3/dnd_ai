"""(f1118) On a hunt, a look for tracks is the search for the quarry; for a wagon's, a man's boots or a friend's blood it is a look, whoever is hunted."""
from maren_day import WOOD, check, finish, game, line
from engine import encounters
from world.loader import authored

w = authored()
for quarry, own in (("wolf", ("wolf tracks", "the wolves' tracks", "signs of the wolves", "fresh wolf prints", "wolf fur")), ("boar", ("boar tracks", "signs of the boars", "a boar's prints"))):
    for thing in ("the tracks", "the prints", "the droppings", "the claw marks", "fresh tracks", "any more signs of them", "a trail", *own):
        check(f"1. {quarry}: {thing!r}", encounters.signs_of(w, thing, quarry))
    for thing in ("wagon tracks", "tracks from the wagon", "boot prints", "human footprints", "bird feathers", "blood on Maren's sword", "signs of Dov and Linnet", "signs of a struggle", "the trail to town", "deer tracks"):
        check(f"...{quarry}: not {thing!r}", not encounters.signs_of(w, thing, quarry))
g, ws = game("whose_tracks_1118", location=WOOD, guild_rank="F", mentor={"stage": "done", "paid": 0, "troll_done": True},
             quests=[{"id": "q1", "letter": "A", "kind": "hunt", "title": "Boars", "creature": "boar", "place": WOOD, "count": 2, "progress": 0, "coins": 10}])
sought = []
ws.on_search = lambda intent, text, on_sight=None: sought.append(intent.seek)
line(ws, "I look for wagon tracks.", kind="look", seek="wagon tracks")
check("2. a hunt on, wagon tracks looked for: a look", not sought, sought)
line(ws, "I look for the tracks.", kind="look", seek="the tracks")
check("...the tracks: the search", len(sought) == 1, sought)
g.close()
finish()
