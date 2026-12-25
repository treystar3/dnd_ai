"""(f994) A place under the open sky is not a room. The stay's lines and the narrator's examples asked only for a place's kind: at a
shrine in the open rain "starts on the roof", fog was never told and people came in at a door, and in the player's own house, whose kind
no list held, the weather came in as if there were no roof.
Held here: the eight places the map marks open_air tell the weather, who comes and who goes as out of doors, and take no room's
examples; a house bought in play is a room, ruined it is not, mended it is again, and a ruin whose turn fails is taken back; opened
again, the save gives each character's house its own mark; every other place of an indoor kind on the map, and a found hut, stays a
room; the mark is written down only where it is, kept by a place saved with it, and refused misspelt or when it is not true or false.
Run: python tools/sim/open_air_994_test.py"""
import json
import random
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import events, property as prop, pulse, stay
from llm.gateway import LLMError
from npc.models import NPC
from world import loader
from world.loader import Place

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NOON, TOWN = 240, "cinderhold"
SKY = ("eldervale_temple", "hrimgard_temple", "cinderhold_temple", "brinewatch_temple", "amaranth_temple", "skarnhelm_trading",
       "sunspire_workshop", "redstone_smithy")
OPEN, ROOM = "out of doors", "a room"
g = simlib.campaign("open_air_994_test", seed=7, minutes=NOON, location="parth")
ws, store = g.scene, g.store


def turns(sky: str, tell=lambda: stay.tick(ws, rng=random.Random(1))) -> str:
    """The stay's line here when the weather turns to `sky`."""
    real = stay.snapshot
    ws.__dict__["_stay"] = dict(real(ws), weather="storm" if sky != "storm" else "clear")
    stay.snapshot = lambda w: dict(real(w), weather=sky)
    try:
        return tell()
    finally:
        stay.snapshot = real


def told() -> str:
    """How a change here is told: OPEN when every line is one for out of doors, ROOM when every one is a room's, else the lines."""
    ws.halted = False
    weather = {sky: turns(sky) for sky in stay.S["weather"]}
    guest = NPC(id="guest_994", name="Osk Varr", people="human", role="hunter", location=ws.player.location, activity="wringing out a cloak")
    rest, seen = list(ws.present), {"arrive": set(), "leave": set()}
    stay.reset(ws)
    for k in range(24):
        for way, there in (("arrive", [guest]), ("leave", [])):
            ws.present = rest + there
            ws.__dict__["_stay_people_turn"] = -99                   # the gap between lines about people is stay_test's
            seen[way].add(stay.tick(ws, rng=random.Random(k)))
    ws.present = rest
    for name, table, end in ((OPEN, "weather", "out"), (ROOM, "weather_in", "in")):
        lines = {way: {(s := t.format(label=guest.label(ws.acting), doing=guest.activity))[:1].upper() + s[1:]
                       for t in stay.S["lines"][f"{way}_{end}"]} for way in seen}
        if weather == {sky: stay.S[table].get(sky, "") for sky in weather} and seen == lines:
            return name
    return f"{weather} {seen}"


def stand(pid: str) -> str:
    """The character walks in at `pid`, by day. How a change there is told."""
    ws.enter(pid)
    ws.line_from = pid                                              # a step within the town, not a new one reached
    store.meta.minutes += (NOON - store.meta.minutes) % 1440
    return told()


# ---- the eight, and what is as it was
for pid in SKY:
    how, pool = stand(pid), ws.narration_pool()
    check(f"{ws.place.name}: rain, fog, who comes and who goes are told as out of doors", how == OPEN, how)
    check("...and a passage there is given no room's examples", pool == "general", pool)
for pid, want, examples in (("parth_temple", ROOM, "interior"), ("tilted_plough", ROOM, "interior"), ("trading_square", OPEN, "general"),
                            ("parth", OPEN, "general")):
    how, pool = stand(pid), ws.narration_pool()
    check(f"{ws.place.name} is as it was: {want}", (how, pool) == (want, examples), (how, pool))
stand("hrimgard_temple")
shown.clear()
turns("rain", tell=ws.stay_tick)
check("the page itself says so as rain comes on at the judgment ring", shown == [("narrate", stay.S["weather"]["rain"])], shown)

# ---- the whole map, by both of its readers
kinds = [p for p in ws.world.authored.places.values() if p.type in stay.S["indoors"]]
rooms = {"the stay": [], "the examples": []}
for p in kinds:
    ws.player.location = ws.line_from = p.id
    if turns("rain") == stay.S["weather_in"]["rain"]:
        rooms["the stay"].append(p.id)
    if ws.narration_pool() == "interior":
        rooms["the examples"].append(p.id)
want = [p.id for p in kinds if p.id not in SKY]
check(f"of the map's {len(kinds)} places of an indoor kind, {len(want)} are rooms, for the stay and for the examples: all but the eight",
      rooms["the stay"] == want and rooms["the examples"] == want, {k: (len(v), sorted(set(v) ^ set(want))) for k, v in rooms.items()})
marked = [p for p in ws.world.authored.places.values() if getattr(p, "open_air", False)]
check("...and no place is marked whose kind is no room to begin with", marked and all(p in kinds for p in marked), [p.id for p in marked])

# ---- the player's own house, as play makes and unmakes it
HOUSE = prop.home_id(TOWN)
stand(TOWN)
ws.player.character.coins = 60_000_000
store.save_player(ws.player)


def typed(line: str, **step) -> None:
    shown.clear()
    stub.plan = [step]
    ws.turn(line)


def falls() -> bool:
    """The town falls, until the house falls with it (seven times in ten)."""
    for _ in range(40):
        state = store.load_world_state() or pulse.empty_state(ws.minutes)
        state["player_events"] = [{"kind": "fell", "town": TOWN, "title": "the Long Night"}]
        store.save_world_state(state)
        events.apply_player_events(ws)
        if ws.player.homes[TOWN].get("ruined"):
            return True
        store.meta.minutes += 7
    return False


typed("I buy a house from the land agent.", kind="buy", ware="a house")
check("(a house is bought in play)", TOWN in ws.player.homes and HOUSE in ws.world.places, shown[-3:])
how, pool = stand(HOUSE), ws.narration_pool()
check("the house just bought is a room: rain is on its roof, and people come in and go out", how == ROOM, how)
check("...and a passage there is given a room's examples", pool == "interior", pool)
check("(the town falls, and the house with it)", falls())
how, pool = stand(HOUSE), ws.narration_pool()
check("ruined, with its roof fallen, it is out of doors", how == OPEN, how)
check("...and a passage there is given no room's examples", pool == "general", pool)
ws = g.reopen(opening=False)
store = g.store
how = stand(HOUSE)
check("...and so it is when the save is opened again", how == OPEN, how)
typed("I rebuild the house.", kind="buy", ware="the house")
check("(the house is built again in play)", not ws.player.homes[TOWN].get("ruined"), shown[-3:])
how = stand(HOUSE)
check("mended, it is a room again", how == ROOM, how)
with ws.operation("test", "the town falls, and what follows fails"):
    ws.home_here()["ruined"] = True
    ws.ensure_homes()
    within = told()
    raise LLMError("the model failed")
how = told()
check("a ruin whose operation fails is taken back: the house is a room", (within, how) == (OPEN, ROOM), (within, how))

# ---- each character's house by their own deed, and what was found, over the save
FAR = prop.home_id("hrimgard")
second = simlib.copy_for_guest(ws.player, "second")
second.homes = {"hrimgard": {"day": 1, "upgrades": [], "last_garden": -1, "last_hearth": -1, "ruined": True}}
store.save_player(second, "second")


def found(pid: str, **more) -> dict:
    """A hut found in the wild, as the game writes one down."""
    place = Place(id=pid, name=f"the hut {pid}", type="hut", region="wend_vale", connects={"parth": 30}, visible=["A herder's hut."], **more)
    return {"anchor": "parth", "minutes": 30, "made": ws.minutes, "place": place.model_dump(mode="json")}


data = store.load_discoveries()
data["places"] += [found("x_whole"), found("x_roofless", open_air=True)]
store.save_discoveries(data)
ws = g.reopen(opening=False)
store = g.store
how = {pid: stand(pid) for pid in (HOUSE, FAR, "x_whole", "x_roofless")}
check("over a save of two characters, each house goes by its owner's deed: one a room, one a ruin", (how[HOUSE], how[FAR]) == (ROOM, OPEN), how)
ws.ensure_homes()
how.update({pid: stand(pid) for pid in (HOUSE, FAR)})
check("...and the acting character's deed, read again in play, leaves the other's as it was", (how[HOUSE], how[FAR]) == (ROOM, OPEN), how)
check("a hut found in the wild is a room, as it was", how["x_whole"] == ROOM, how["x_whole"])
check("a place saved with the mark has it when the save is opened again", how["x_roofless"] == OPEN, how["x_roofless"])
check("a place without it is written down with no word of it", "open_air" not in found("x_whole")["place"]
      and "open_air" not in ws.world.places["parth"].model_dump())


# ---- the startup check of places.yaml
def read(**row) -> tuple[list, object]:
    """What the check at startup says of one row of places.yaml, and the place it read."""
    problems: list = []
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "places.yaml"
        path.write_text(json.dumps([dict(id="probe", name="the probe", type="temple", region="wend_vale", **row)]), encoding="utf-8")
        return problems, loader._load_list(path, Place, problems).get("probe")


problems, place = read(open_air=True)
check("the mark is read from places.yaml", not problems and getattr(place, "open_air", None) is True, problems)
problems, place = read(open_sky=True)
check("a mark by another name is refused at startup, and named", place is None and len(problems) == 1 and "open_sky" in problems[0], problems)
for value in ("yes", 1, None):
    problems, place = read(open_air=value)
    check(f"...and so is the mark set to {value!r}, which is neither true nor false", place is None and len(problems) == 1
          and "open_air" in problems[0] and "boolean" in problems[0], problems)
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
