"""(f1035) The first walk to a place shows what it looks like. The owner, after the play of 2026-12-24: "the narration at the arrival of
parth really isn't descriptive enough to get an idea of what the place looks like". The narrator was told to give the place and one person,
and that the rest waits for a look. Now a town, or open country, walked to for the first time is asked for whole, by name, out of its own
lines and with no building, road or landmark added; in an order only when it has lines enough to fill one; then one person of the place,
never one who came with the player (data/rules/voice.yaml first_sight, engine/first_sight.py). A town the character has been inside, by way
of its inn, is still built but not called a first sight. With the switch off every request is as it was.
Second cases: Greyhollow beside Parth, open country beside a town, the pane's button beside a typed line, a hire beside Maren, a second
character beside the first.
Run: python tools/sim/arrivals_1035_test.py"""
import contextlib
import copy
import re
import sys
import types
sys.path.insert(0, ".")
import simlib
import config
config.AUDIT_ENABLED = False
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console(("narrate", "say", "note", "ledger", "status_block", "wait"))
from engine import arrival_people, data_check, entities, mentor, roads, routines, voice_rules
from storage import saves
from world.loader import authored

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


W = voice_rules.V.setdefault("first_sight", {})
SHIPPED = copy.deepcopy(W)
try:
    from engine import first_sight
except ImportError:
    first_sight = None


@contextlib.contextmanager
def switched(on):
    W["enabled"] = on
    try:
        yield
    finally:
        W.clear()
        W.update(copy.deepcopy(SHIPPED))


# ---- the block in data
check("it ships switched on, and the data passes its check", SHIPPED.get("enabled") is True and not [p for p in data_check.check() if "first_sight" in p], SHIPPED)
if first_sight is not None:
    wrong = {"enabled": ("yes", 1, None), "order_least": (0, True, "3", 2.5, None), "build": ("", "All of {place}"), "town": (None, "All of it \u2014 now", "In {order}"),
             "open": ("  ", 3, "Give it \u2013 all"), "first": ("The first sight of it.", "{place} and {place}", "{place", "{who}"), "inside": ("", "{0}"), "person": (None, "", ["x"], "Someone.")}
    missed = [(k, v) for k, vs in wrong.items() for v in vs if not any(f"first_sight.{k}" in p for p in first_sight.problems({**SHIPPED, k: v}))]
    check("a bad value of any key is refused, and the shipped block is not", missed == [] and first_sight.problems(SHIPPED) == [], missed)
    check("...a key left out, one that nothing reads, and no block at all",
          all(any(f"first_sight.{k}" in p for p in first_sight.problems({a: b for a, b in SHIPPED.items() if a != k})) for k in SHIPPED)
          and any("glow" in p for p in first_sight.problems({**SHIPPED, "glow": 1})) and first_sight.problems("x"))
else:
    check("the block has a module that reads and checks it (engine/first_sight.py)", False)
    print("\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)

LEGACY = "Give the place and one person doing one thing; the rest waits until they look."
MANY, NOBODY = 240, 634                                                # an hour when the streets are full, and one when they are empty
roads.R["chance_per_leg"] = 0.0                                        # nothing else happens on the road
ASKED, real = [], stub.a_Narration
stub.a_Narration = lambda u, k: (ASKED.append((k["messages"][0]["content"], re.sub(r"\[scene \d+\]", "[scene]", u))), real(u, k))[1]   # the stub numbers its scenes


def says(key, **names) -> str:
    return " ".join(SHIPPED[key].split()).format(**names)


def named(pid) -> str:
    return authored().places[pid].name


def walk(ws, step) -> list:
    """What the narrator is asked, (its system prompt, its request), for one line: a place id is walked to in words, "#id" by the pane's
    button, "look" is a look round."""
    del ASKED[:]
    stub.plan = [{"kind": "look"}] if step == "look" else [{"kind": "move", "destination": step.lstrip("#")}]
    try:
        ws.play(f"#goto {step[1:]}" if step.startswith("#") else "I look around." if step == "look" else f"I go to {ws.world.places[step].name}.")
    finally:
        stub.plan = None
    at = ws.player_of(ws.acting).location
    if step != "look" and at != step.lstrip("#"):
        raise RuntimeError(f"the walk to {step} ended at {at}")
    return list(ASKED)


@contextlib.contextmanager
def playing(start, minutes=MANY, on=True):
    name = "arrivals_1035_test"
    g = simlib.campaign(name, seed=7, minutes=minutes, location=start)
    g.scene.maybe_encounter = lambda *a, **k: None
    try:
        with switched(on):
            yield g.scene
    finally:
        g.close()
        saves.drop(name)


def told(start, steps, minutes=MANY, on=True, before=lambda ws: None):
    with playing(start, minutes, on) as ws:
        before(ws)
        return [walk(ws, step) for step in steps]


def event(calls) -> str:
    return calls[0][1] if calls else ""


def directive(request) -> str:
    """The first sight's own words in a request, "" when it has none."""
    m = re.search(r"(?:The player has not stopped in|The player has been inside).*", request)
    return m[0] if m else ""


def pointed(request) -> str:
    """Whom the narrator is told the eye falls on."""
    m = re.search(re.escape(says("person", who="@@")).replace("@@", "(.+?)"), request)
    return m[1] if m else ""


def people(request) -> list[str]:
    block = re.search(r"^PEOPLE HERE[^\n]*:\n(.*?)(?=^\S)", request, re.M | re.S)[1]
    return re.findall(r"^  - (.+?): \(", block, re.M)


# ---- a town, twice over
for start, town, minutes in (("trading_square", "parth", MANY), ("south_fields", "parth", MANY), ("parth", "greyhollow", 0)):
    off, on = (told(start, [town, "look"], minutes, x) for x in (False, True))
    req, whole = event(on[0]), " ".join([says("first", place=named(town)), says("build"), says("town")])
    who = pointed(req)
    check(f"{start} to {town}: asked for whole and by name, in order from its road, then one person who is there",
          directive(req) == f"{whole} {says('person', who=who)}" and who in people(req) and LEGACY not in req, (who, people(req), directive(req)))
    check("...with its own lines to build it from", all(v in req for v in authored().places[town].visible), req[:900])
    check("...with the switch off the request is as it was, and that is all that differs",
          len(off[0]) == len(on[0]) == 1 and LEGACY in event(off[0]) and off[0][0][0] == on[0][0][0] and req.replace(directive(req), LEGACY) == event(off[0]), event(off[0])[-900:])
    check("...and a look round there is asked for as before", "looks closely" in event(on[1]) and on[1] == off[1], event(on[1])[-600:])
check("a town with nobody in its streets: no person is asked for", directive(event(told("trading_square", ["parth"], NOBODY)[0])) == whole.replace(named("greyhollow"), named("parth")))
check("the pane's button asks for it as the typed line does", directive(event(told("trading_square", ["#parth"])[0])) == directive(event(told("trading_square", ["parth"])[0])) != "")

# ---- nobody who came with the player is the one the eye falls on
def maren(ws):
    mentor.set_stage(ws.player, "hunt")


def hire(ws):
    ws.player.party = [{"id": "h0", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "people": "human", "said": []}]
    ws.player.party_mode = "with"


for name, beside in (("Maren", maren), ("a hire", hire), ("Maren and a hire", lambda ws: (maren(ws), hire(ws)))):
    wild, full = event(told("parth", ["greywood"], before=beside)[0]), event(told("trading_square", ["parth"], before=beside)[0])
    her = "Maren" in name
    check(f"the empty Greywood with {name}: nobody is asked for", directive(wild) and not pointed(wild) and people(wild) == (["An armored woman"] if her else []), (people(wild), directive(wild)))
    check(f"...and in Parth it is one of its own people, not {name}", pointed(full) in people(full) and pointed(full) not in ("", "An armored woman", "Bram Voss")
          and ("An armored woman" in people(full)) == her, (pointed(full), people(full)))
with playing("trading_square") as ws:
    walk(ws, "parth")
    crowd = [n.id for n in ws.present]
    seen, walking = first_sight.local_seen(ws), entities.walking
    entities.walking = lambda store: [types.SimpleNamespace(links={"npc": i}) for i in crowd]
    try:
        check("...nor a townsperson who walks with a character (a captive, one going along)", seen and first_sight.local_seen(ws) == "", (seen, crowd))
    finally:
        entities.walking = walking

# ---- a place is given an order only when it has the lines to fill it
@contextlib.contextmanager
def lines(pid, n):
    place = authored().places[pid]
    was, place.visible = place.visible, [f"A mark numbered {i}." for i in range(n)]
    try:
        yield
    finally:
        place.visible = was


def reached(start, pid, n, on=True):
    """The request on walking to a place that has `n` lines of its own."""
    with lines(pid, n):
        return event(told(start, [pid], NOBODY, on)[0])


wild = event(told("parth", ["greywood"])[0])
check("open country with two lines: built from them, in no order", directive(wild) == f"{says('first', place=named('greywood'))} {says('build')}", directive(wild))
for n in (1, 2, 3, 4):
    got = [directive(reached(a, b, n)) for a, b in (("parth", "greywood"), ("trading_square", "parth"))]
    check(f"...{n} line(s), in the open and in a town: {'in' if n >= SHIPPED['order_least'] else 'no'} order", [says(k) in d for k, d in zip(("open", "town"), got)] == [n >= SHIPPED["order_least"]] * 2 and all(got), got)
bare = [reached("parth", "greywood", 0, x) for x in (True, False)]
check("...and with none it is asked for as before", LEGACY in bare[0] and bare[0] == bare[1], bare[0][-600:])

# ---- a house in a town, and the town come out into
shop = [event(told("trading_square", ["tilted_plough"], on=x)[0]) for x in (True, False)]
check("a house in a town is asked for as before", LEGACY in shop[0] and shop[0] == shop[1], shop[0][-600:])
for start, house, town in (("south_fields", "tilted_plough", "parth"), ("greyhollow_foothills", "greyhollow_smithy", "greyhollow")):
    out = event(told(start, [house, town], NOBODY)[1])
    check(f"{named(town)}, first stood in on the way out of {named(house)}: built, and not called a first sight or told from the road inward",
          directive(out).startswith(" ".join([says("inside", place=named(town)), says("build"), says("open")])) and "has not stopped" not in out and LEGACY not in out, directive(out) or out[-700:])

# ---- a place already seen, and one only another character has seen
back = [told("parth", ["greyhollow", "parth", "greyhollow"], on=x)[2] for x in (True, False)]
check("a town come back to is told as before", back[0] == back[1] and not directive(event(back[0])), event(back[0])[-600:])
with playing("parth") as ws:
    second = simlib.copy_for_guest(ws.player, "second")
    first = ws.player
    ws.store.save_player(second, "second")
    check("(the first character reaches Greyhollow)", says("first", place=named("greyhollow")) in event(walk(ws, "greyhollow")) and "greyhollow" in first.visited)
    ws.player = second
    ws.restore("parth")
    got = event(walk(ws, "greyhollow"))
    check("a second character, who has not been there, is given a first sight of a town the first has seen",
          ws.acting == "second" and says("first", place=named("greyhollow")) in got and "been here before" not in got, (ws.acting, directive(got)))

# ---- the arrival that points at a real person keeps its words and its check
routines.R["arrival_visits"]["enabled"] = True
try:
    met = event(told("trading_square", ["parth"])[0])
    check("an arrival that points at a real person keeps its own words", "arrives at" in met and not directive(met) and LEGACY not in met, met[-600:])
finally:
    routines.R["arrival_visits"]["enabled"] = False
check("an arrival with no such person has nothing to check: the event goes on as it is",
      all(arrival_people.bind(e, arrival_people.Arrival(d)) is e for e, d in (("x", LEGACY), ("y", whole))))

check("the switch is as it shipped", W == SHIPPED)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
