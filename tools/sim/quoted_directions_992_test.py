"""(f992) Directions you quote to someone are not your own steps. The exit rules read the player's own deeds (own_deeds), which kept
quoted words, so 'I say to the baker "we leave by the north gate at dawn"' walked the player out of town.
The rules act on a line only when they'd say the same with its quoted words taken out; any other is the reader's, whose step it is.
Held here, whole lines through the scene: a quoted direction leaves the player where they stand, no time walked, and the line goes on to
the reader; a departure of the player's own still leaves, beside quoted words or not; curly quotes and a line in quotes to nobody too.
Run: python tools/sim/quoted_directions_992_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
from engine import exits
from llm.contracts import RoadEvent
from npc.models import NPC
import scenes.road_actions as ra

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def played(n, line, plan=None, set_up=None):
    """One line on a fresh save in the square, a baker beside the player; the reader stubbed with `plan` (talk to them when none)."""
    g = simlib.campaign(f"quoted_directions_992_{n}", seed=7, minutes=700, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    if set_up:
        set_up(ws)
    baker = NPC(id="ida", name="Ida Marrow", people="human", role="baker", location="trading_square", traits=[])
    store.save_npc(baker)
    ws.present = [baker]
    read, took, way = [], [], []
    real_leave = ws.leave_by
    ws.leave_by = lambda gp, text, member=None: (way.append((gp["dir"], (member or {}).get("name", ""))), real_leave(gp, text, member))[1]
    real_took = ws.took
    ws.took = lambda text, by: (took.append(by), real_took(text, by))[1]
    ws.on_talk = lambda intent, text, *a, **k: read.append(intent.kind)
    stub.plan = plan or [{"kind": "talk", "target": "ida", "speech": "x", "summary": "speak"}]
    m0 = ws.minutes
    ws.handle(line)
    here = ws.world.places.get(ws.player.location)
    out = {"minutes": ws.minutes - m0, "at": ws.player.location, "read": read, "took": took, "way": way,
           "asked": (store.load_question() or {}).get("kind", ""), "sees": list(here.visible) if here else []}
    g.close()
    print(f"     {line!r}: { {k: v for k, v in out.items() if k != 'sees'} }", file=sys.__stdout__)
    return out


SAID = (('I tell the baker "go north to the mill and turn left at the bridge".', "told the way"),
        ('I say to the baker "we leave by the north gate at dawn".', "told of a plan to leave"),
        ('I whisper to the baker "run out the east gate".', "whispered an order"),
        ('"Go out by the north gate," I tell the baker.', "the quote first"),
        ('I shout "Get out the north gate, all of you!"', "shouted to all"),
        ("I explain to the baker: \u201chead out the west gate and follow the river\u201d.", "curly quotes, another verb and gate"),
        ('"I leave by the north gate."', "wholly in quotes, to nobody"))
for n, (line, what) in enumerate(SAID):
    r = played(f"said{n}", line)
    check(f"quoted words walk nobody ({what}): the player stays, no time walked",
          r["at"] == "trading_square" and r["minutes"] <= 60, r)
    check(f"...and the line goes on to the reader, no rule taking it ({what})", r["took"] == [] and r["read"] == ["talk"], r)

GONE = (("I head out the north gate.", "nothing quoted"),
        ("I tell the baker goodbye and head out the north gate.", "a goodbye unquoted"),
        ('I say "farewell" and head out the north gate.', "a quoted goodbye, then the deed"),
        ('"Mind the shop," I tell the baker, and I head out the east gate.', "a quoted order, then the deed by another gate"),
        ('I tell the baker "the north road is quiet" and head out the north gate.', "a way spoken of, and the same way taken"))
for n, (line, what) in enumerate(GONE):
    r = played(f"gone{n}", line)
    check(f"the player's own departure still leaves ({what})",
          "exit" in r["took"] and (r["at"] != "trading_square" or r["minutes"] > 60), r)

# a way named in quotes: the word rule stands aside, and the reader's move is what walks
NAMED = (('I take the "King\'s Road" south.', "kings_road", ("east", "the King's Road"), "a road's name, a direction beside it"),
         ('I take "the King\'s Road" south.', "kings_road", ("east", "the King's Road"), "the article inside the quotes"),
         ('I head out the "north" gate.', "north", ("north", ""), "a gate's direction"))
for n, (line, dest, road, what) in enumerate(NAMED):
    r = played(f"named{n}", line, plan=[{"kind": "move", "destination": dest}])
    check(f"a way named in quotes goes to the reader and takes the road named, never another ({what})",
          r["took"] == [] and r["way"] == [road], r)

for n, (line, what) in enumerate((('I say that "we leave by the north gate at dawn".', "that, before the quote"),
                                  ('I read aloud the "go out by the north gate" notice.', "an article, before the quote"),
                                  ('I tell the baker the "north road" is safe.', "a road spoken of to the baker"))):
    r = played(f"about{n}", line)
    check(f"quoted words that only speak of a way walk nobody ({what})",
          r["at"] == "trading_square" and r["minutes"] <= 60 and r["took"] == [] and r["way"] == [], r)


# a quote that holds a question or a place stops the word rule, as it does unquoted
for n, (line, what) in enumerate((('"Where can I find the smith?" I ask the baker, and I head out the north gate.', "a question asked on the way out"),
                                  ('I head south to "Kelpmoor".', "a place in quotes, a direction beside it"))):
    r = played(f"kept{n}", line)
    check(f"the whole line goes to the reader ({what})", r["took"] == [] and r["way"] == [] and r["read"] == ["talk"], r)


def kept_sight(ws):
    """A sight kept on the King's Road, as road_seen_709 keeps one."""
    road = next(x for x in ws.world.roads.values() if x.name == "the King's Road" and x.from_ == ws.here_top())
    ev = RoadEvent(title="The Echo of the Greywood", journey="You walk on.", kind="sight",
                   scene="Two dazed men sit huddled beneath a lean-to of sodden canvas, muttering of digging at night.")
    real, saved = ra.generate, {k: ra.R[k] for k in ("hostile", "kinds")}
    ra.generate = lambda *a, **k: ev.model_copy(deep=True)
    ra.R.update(hostile=0.0, kinds={"sight": 1})
    ws.road_event([road.from_, road.to], road.from_, road.to, 300, 0.4, "We walk on.", [])
    ra.generate = real
    ra.R.update(saved)
    ws.enter("trading_square")


r = played("sight", 'I take the King\'s Road to "The Echo of the Greywood".', set_up=kept_sight)
check("a sight named in quotes on a road named plainly is still where the walk stops",
      "exit" in r["took"] and r["way"] == [] and r["at"] != "trading_square" and any("echo of the greywood" in v.lower() for v in r["sees"]), r)

# at a fork a road is taken only when the player's own words and the whole line name the same one
g = simlib.campaign("quoted_directions_992_fork", seed=7, minutes=700, location="trading_square")
ws = g.scene
ws.enter("trading_square")
ws.present = [NPC(id="ida", name="Ida Marrow", people="human", role="baker", location="trading_square", traits=[])]
went = []
ws.fork_walk = lambda *a, **k: 0                           # nothing on the road before the fork
ws.travel_route = lambda to, *a, **k: went.append(to)
ws.exit_request('I tell the baker "take the left fork" and head out the north gate.')
asked = g.store.load_question() or {}
check("a fork named only in words told to the baker is not taken: the north road is left by and the fork asked",
      went == [] and asked.get("kind") == "fork" and asked["data"]["dir"] == "north", (went, asked))
ways = exits.groups(ws.world, "parth")
forks = [(gp, m, other) for gp in ways if len(gp["members"]) > 1 for m in gp["members"] for other in gp["members"] if m is not other and m["name"] and other["side"]]
wrong = []
for gp, m, other in forks:
    side = other["side"].replace(" fork", "")
    for line in (f'I take "{m["name"]}" out the {gp["dir"]} gate, the {side} one.', f'I head out the {gp["dir"]} gate, the {side} one, to "{m["name"]}".'):
        went.clear()
        ws.leave_by(gp, line)
        if went:
            wrong.append((line, list(went)))
check(f"...nor is a fork taken by a word beside the quotes when the quoted road is another ({len(forks)} pairs of roads at Parth's forks)", forks and not wrong, wrong[:3])
went.clear()
gp, m, _ = forks[0]
ws.leave_by(gp, f'I take {m["name"]} out the {gp["dir"]} gate.')
check("...and one named plainly is taken as before", went == [m["to"]], (went, m["to"]))
g.close()

# every settlement with named roads: a road named in quotes, another way's direction beside it
g = simlib.campaign("quoted_directions_992_towns", seed=7, minutes=700, location="trading_square")
ws = g.scene
ws.enter("trading_square")
ws.present = []
answered, fired = [], []
ws.leave_by = lambda gp, *a, **k: fired.append(("left", gp["dir"]))
ws.go_landmark = lambda *a, **k: fired.append("sight")
ws.refuse_way = lambda why: fired.append(("refused", why))
tried = 0
for top, place in ws.world.places.items():
    if place.type not in ("city", "town", "village"):
        continue
    ways = exits.groups(ws.world, top)
    for gp in ways:
        for m in gp["members"]:
            if not m["name"]:
                continue
            other = next((w["dir"] for w in ways if w["dir"] != gp["dir"]), "south" if gp["dir"] != "south" else "north")
            ws.player.location = top
            for line in (f'I take the "{m["name"]}" {other}.', f'I take "{m["name"]}" {other}.'):
                tried += 1
                fired.clear()
                if (ws.exit_request(line) or fired) and fired != [("left", gp["dir"])]:
                    answered.append((top, line, list(fired)))
check(f"in every settlement, a road named in quotes beside another way's direction never leads out by another road ({tried} lines)",
      tried > 0 and not answered, answered[:4])
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
