"""(f995) Shown a building they are in, the player is told of from inside it. The request for a passage named the place, its kind and its
lines, the sign over the door among them, and nothing said which side of the door the player is on: a passage left them standing on the
inn's step, though the engine had them inside from the moment they arrived.
The event says it, and only an event that shows the place: walking in, a look, a waking after a death, a save opened with no page to show
again. One passage may tell several things, and some of them happen elsewhere (the fork of a road taken out of the inn, a mount bought in
the street), so each event is true of its own moment and the place line stays as it was.
Held here by typed lines, the pane's button, a death and a save opened again, in the requests the model is really asked: said in a town's
buildings and in the player's own house; never under the sky, in a ruin, in a hut found in the wild, at a stop on the road, or at a part
of the building, which is told as the part. Over the whole map a look says it at every room in a town and nowhere else.
Run: python tools/sim/inside_told_995_test.py"""
import re
import sys
import types
sys.path.insert(0, ".")
import simlib
import config
config.AUDIT_ENABLED = False
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console(("narrate", "say", "note", "ledger", "status_block", "wait"))
from engine import exits, features, mounts, property as prop, roads, ruling, stay
from llm.contracts import ActionIntent
from world.loader import Place

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


SKY = ("eldervale_temple", "hrimgard_temple", "cinderhold_temple", "brinewatch_temple", "amaranth_temple", "skarnhelm_trading",
       "sunspire_workshop", "redstone_smithy")
INN, HALL, SQUARE = "tilted_plough", "guild_house", "trading_square"
g = simlib.campaign("inside_told_995_test", seed=7, minutes=240, location=SQUARE)
ws, store = g.scene, g.store
asked, real = [], stub.a_Narration
stub.a_Narration = lambda u, k: (asked.append(u), real(u, k))[1]


def told_of(tell) -> list[str]:
    """The event of every passage the model is asked for while `tell` runs."""
    asked.clear()
    shown.clear()
    tell()
    return [re.search(r"^GAME EVENT: (.*?)(?=^RECENT NARRATION:)", u, re.M | re.S).group(1) for u in asked]


def typed(line: str, *steps: dict) -> list[str]:
    """The player types `line`, read as these steps."""
    stub.plan = list(steps)
    return told_of(lambda: ws.turn(line))


def go(pid: str) -> dict:
    return {"kind": "move", "destination": pid}


def look_at(pid: str) -> list[str]:
    """The player stands at `pid` and looks around."""
    ws.enter(pid)
    return typed("I look around.", LOOK)


def says(event: str, name: str = "") -> bool:
    """The event tells of the player inside a building: that one, when it is named."""
    return bool(re.search(rf"arrives at {name or '[^.]*'} and goes inside\.|(?:is|wakes) inside {name}", event))


def unseen() -> str:
    """A room of Parth the player has not been in: walked into, it is always told (a known one is a line: "You are back at")."""
    return next(p.id for p in ws.world.places.values() if p.parent == "parth" and stay.indoors(p) and p.id not in ws.player.visited)


def named(pid: str) -> str:
    return ws.world.places[pid].name


LOOK, PRAY = {"kind": "look"}, {"kind": "pray", "summary": "prays"}

# ---- walking in, as typed and by the pane's list of places
for words, pid in (("I go to the Tilted Plough.", INN), ("I go to the guild house.", HALL)):
    got = typed(words, go(pid))
    check(f"walking into {named(pid)}, the narrator is told the player goes inside",
          ws.player.location == pid and len(got) == 1 and f"arrives at {named(pid)} and goes inside." in got[0], got)
got = typed("I go to the trading square.", go(SQUARE))
check("...and walking out to the square, no such thing", len(got) == 1 and "arrives at the trading square." in got[0] and not says(got[0]), got)
new = unseen()
got = told_of(lambda: ws.play(f"#goto {new}"))
check(f"the pane's button that walks to {named(new)} says it as a typed line does", len(got) == 1 and says(got[0], named(new)), got)

# ---- once inside: a look says where they are, an act does not
ws.enter(INN)
got = typed("I look around.", LOOK)
check("a look in the inn says it", len(got) == 1 and f"The player is inside {named(INN)} and looks closely," in got[0], got)
got = typed("I pray.", PRAY)
check("an act there does not", len(got) == 1 and "PRAYS" in got[0] and not says(got[0]), got)

# ---- several things in one passage: each is told where it happens
roads.R["chance_per_leg"] = 0.0                                        # nothing else happens on the road
way = next(gp["dir"] for gp in exits.groups(ws.world, "parth") if len(gp["members"]) > 1)


def in_order(got: list[str], first: str, then: str) -> bool:
    """One passage of two things: the first inside, the second not."""
    a, _, b = (got or [""])[0].partition(" THEN: (2) ")
    return len(got) == 1 and first in a and says(a) and then in b and not says(b)


got = typed(f"I look round, then {way}.", LOOK, go(way))
check("a look in the inn and the fork of the road out of it: the fork is not told inside", in_order(got, "looks closely", "the road forks"), got)
store.clear_question(ws.acting)
ws.enter(SQUARE)
got = typed(f"Is the Tilted Plough open yet? I walk in, then {way}.", go(INN), go(way))     # a line that asks something is told its arrival
check("...nor when they walk into the inn first", in_order(got, "arrives at", "the road forks"), got)
store.clear_question(ws.acting)
CITY = next(p for p in ws.world.places.values() if p.type == "city" and mounts.stock(ws.world, store.meta.seed, p.id))
rest = next(p.id for p in ws.world.places.values() if p.parent == CITY.id and p.type == "inn" and stay.indoors(p))
pony = mounts.stock(ws.world, store.meta.seed, CITY.id)[0]["name"]
ws.player.character.coins, purse = 60_000_000, ws.player.character.coins
store.save_player(ws.player)
ws.enter(CITY.id)
got = typed(f"I go into {named(rest)} and buy {pony}.", go(rest), {"kind": "buy", "ware": pony, "item": pony})
check("a walk into an inn and a mount bought from the stables: the reins are not taken inside", in_order(got, "arrives at", "takes the reins"), got)
ws.player.mount, ws.player.character.coins = "", purse
store.save_player(ws.player)
ws.enter(SQUARE)
got = typed("I look around the square, then go to the watch tower.", LOOK, go("watch_tower"))
first, _, then = (got or [""])[0].partition(" THEN: (2) ")
check("a look at the square and a walk into the watch tower: the look is not told inside", "looks closely" in first and not says(first)
      and says(then, named("watch_tower")), got)

# ---- a part of the building is told as the part: its yard is under the sky
ws.enter(INN)
yard = types.SimpleNamespace(needs=[types.SimpleNamespace(kind="feature", name="the inn yard", what="A cobbled yard behind the inn, open to the sky, with a pump.")])
with ws.operation("test", "a ruling makes a part of the inn"):
    made = ruling.make_room(ws, ws.acting, yard)
typed("I go out to the inn yard.", go("the inn yard"))
got = typed("I look around.", LOOK)
check("a look from the inn's yard does not say it", features.spot_of(ws) is not None and len(got) == 1 and not says(got[0]), (made, features.spot_of(ws), got))
ws.enter(SQUARE)
got = look_at(INN)
check("...and one from the common room does again", features.spot_of(ws) is None and len(got) == 1 and says(got[0], named(INN)), got)

# ---- waking after a death, in a room and out of doors
for pid in (INN, SQUARE):
    ws.player.character.last_rest, ws.player.goddess_said = pid, []
    got = told_of(lambda: ws.dies(ws.acting))
    where = f"inside {named(INN)}" if pid == INN else "here"
    check(f"waking at {named(pid)} after a death: the player wakes {where}",
          ws.player.location == pid and f"The player wakes {where}, alive again," in got[-1], got)

# ---- the player's own house, standing and in ruins
HOUSE = prop.home_id("cinderhold")
ws.player.homes = {"cinderhold": {"day": 1, "upgrades": [], "last_garden": -1, "last_hearth": -1}}
ws.ensure_homes()
got = look_at(HOUSE)
check("in the player's own house a look says it", len(got) == 1 and says(got[0], named(HOUSE)), got)
ws.player.homes["cinderhold"]["ruined"] = True
ws.ensure_homes()
got = look_at(HOUSE)
check("...and not once it is a ruin with its roof fallen", len(got) == 1 and not says(got[0]) and "ruined" in named(HOUSE), (named(HOUSE), got))

# ---- under the sky, and out in the wild
got = look_at("hrimgard_temple")
check("a shrine under the open sky is not a thing to be inside of", len(got) == 1 and not says(got[0]), got)
hut = Place(id="x_hut", name="the herder's hut", type="hut", region="wend_vale", connects={"greywood": 30}, visible=["A herder's hut, its door shut."])
data = store.load_discoveries()
data["places"].append({"anchor": "greywood", "minutes": 30, "made": ws.minutes, "place": hut.model_dump(mode="json")})
store.save_discoveries(data)
ws.ensure_discoveries()
got = look_at("x_hut")
check("a hut found in the wild is told from outside, as it was", len(got) == 1 and not says(got[0]), got)
stop = roads.make_stop(ws.world, "parth", "greywood", 0.5, 30, "A cart waits by the way.", "", "A cart by the way")
ws.player.road = stop
ws.ensure_road_place()
got = look_at(stop["id"])
check("a stop on the road is nowhere to be inside of", ws.place.type == "road" and len(got) == 1 and not says(got[0]), got)

# ---- the rest of the request is as it was
ws.enter(INN)
ws.__dict__["_crowd_told"] = {}                                        # the crowd is named once a visit: this is the visit's first passage
typed("I look around.", LOOK)
seen = asked[-1].split("VISIBLE:\n", 1)[1].split("\nPEOPLE HERE", 1)[0]
check("the place line stays as it was, and every line of the inn is still there, its sign among them, and the street's with them",
      re.search(rf"^PLACE: {named(INN)} \(inn\)$", asked[-1], re.M) and all(f"  - {v}" in seen for v in ws.place.visible)
      and len(seen.splitlines()) > len(ws.place.visible) and re.search(r"^TIME: \S", asked[-1], re.M), seen)

# ---- the whole map, a look at each place
places = list(ws.world.authored.places.values())
rooms = [p.id for p in places if p.type in stay.S["indoors"] and p.id not in SKY]
said, silent = [], []
for p in places:
    ws.player.location = p.id
    got = told_of(lambda: ws.on_look(ActionIntent(kind="look"), "I look around."))
    said += [p.id] if any(says(e, p.name) for e in got) else []
    silent += [p.id] if not got else []
check(f"of the map's {len(places)} places, a look says it at the {len(rooms)} rooms of its towns and at no other", rooms and said == rooms and not silent,
      (len(said), sorted(set(said) ^ set(rooms))[:12], silent[:12]))
g.close()

# ---- a save opened with no page to show again: the place is described
for n, pid in enumerate((INN, SQUARE)):
    g = simlib.campaign(f"inside_told_995_{'bc'[n]}_test", seed=7, minutes=240, location=pid)
    ws = g.scene
    got = told_of(ws.opening)
    where = f"inside {named(INN)}" if pid == INN else "here"
    check(f"a save opened at {named(pid)} with nothing to show again: the player is {where}", got and f"The player is {where}, picking up where they left off." in got[0], got)
    g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
