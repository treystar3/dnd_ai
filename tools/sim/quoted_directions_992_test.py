"""(f992) Directions you quote to someone are not your own steps. The exit rule reads the player's own deeds (own_deeds), which kept
quoted words, so 'I say to the baker "we leave by the north gate at dawn"' walked the player out of town.
The rule acts on a line only when it'd say the same with the line's quoted words taken out; any other is the reader's, whose words they are
to tell. The reader is shown the ways out for such a line, by road and direction (f881's list, then off for every other line): without them
it gave 'I set off down the "King's Road".' the town the player stood in, or a far place. The answers in OWN are the real reader's, asked on
2026-12-25 with the ways shown, but where a row says otherwise; those in STAYS are the right ones, which it doesn't always give.
Held here, whole lines through the scene: quoted words read as said leave the player where they stand, no time walked, curly quotes too; a
departure of the player's own still leaves, beside quoted words or not; a way named in quotes and taken is taken, in every settlement, and
no repair undoes it; a line wholly in quotes ends as the reader tells it. At a road's stop and a dungeon's mouth the rule leaves such a line
too, though no way out is shown there. With the key off (interpret.yaml quoted_ways_to_reader) all of it is as it was.
The rule stands aside for every line since f1048 (exit_shortcut_aside): held here with that key and ways_out_shown off.
Run: python tools/sim/quoted_directions_992_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
from engine import candidates, data_check, exits, roads
from llm.contracts import ActionIntent, RoadEvent
from npc.models import NPC
from world.loader import Place
import scenes.road_actions as ra

candidates.I.update(exit_shortcut_aside=False, ways_out_shown=False)          # (f1048) the rule itself is what is held
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def played(n, line, plan=None, set_up=None, place="trading_square"):
    """One line on a fresh save in the square, a baker beside the player; the reader stubbed with `plan` (talk to them when none)."""
    g = simlib.campaign(f"quoted_directions_992_{n}", seed=7, minutes=700, location=place)
    ws, store = g.scene, g.store
    ws.enter(place)
    if set_up:
        set_up(ws)
    baker = NPC(id="ida", name="Ida Marrow", people="human", role="baker", location=place, traits=[])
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
        ('I tell the baker "we leave by the northwest gate at dawn".', "a gate this town hasn't got, in another town", "riverhaven"))
for n, (line, what, *place) in enumerate(SAID):
    place = (place or ["trading_square"])[0]
    r = played(f"said{n}", line, place=place)
    check(f"quoted words read as said walk nobody ({what}): the player stays, no time walked", r["at"] == place and r["minutes"] <= 60, r)
    check(f"...and the line goes on to the reader, no rule taking it ({what})", r["took"] == [] and r["read"] == ["talk"], r)
WHOLE = '"I leave by the north gate."'
said, gone = played("whole_said", WHOLE), played("whole_gone", WHOLE, plan=[{"kind": "move", "destination": "north"}])
check("a line wholly in quotes is the reader's: read as said it walks nobody", said["took"] == [] and said["read"] == ["talk"] and said["way"] == [], said)
check("...and read as a departure, as the real reader reads it with nobody by, it leaves", gone["took"] == [] and gone["way"] == [("north", "")], gone)

GONE = (("I head out the north gate.", "nothing quoted"),
        ("I tell the baker goodbye and head out the north gate.", "a goodbye unquoted"),
        ('I say "farewell" and head out the north gate.', "a quoted goodbye, then the deed"),
        ('"Mind the shop," I tell the baker, and I head out the east gate.', "a quoted order, then the deed by another gate"),
        ('I tell the baker "the north road is quiet" and head out the north gate.', "a way spoken of, and the same way taken"))
for n, (line, what) in enumerate(GONE):
    r = played(f"gone{n}", line)
    check(f"the player's own departure still leaves ({what})",
          "exit" in r["took"] and (r["at"] != "trading_square" or r["minutes"] > 60), r)

# a way named in quotes: the exit rule stands aside, the reader is shown the ways out, and its move is what walks
SHOWN = []


def a_plan(u, k):
    if "repeat_clause" not in k["format"].get("properties", {}):                  # the reading, not the current-input check (c160)
        SHOWN.append(u.split("PLACES", 1)[-1].split("PEOPLE HERE:", 1)[0])
    return {"actions": stub.plan or [{"kind": "look"}]}


stub.a_ActionPlan = a_plan
SQUARE, KINGS = "trading_square", ("east", "the King's Road")
said = lambda words, to="ida": {"kind": "talk", "target": to, "speech": words}
walk = lambda to, words="": {"kind": "move", "destination": to, "speech": words}
OWN = (('I set off down the "King\'s Road".', SQUARE, [walk("kings_road")], KINGS, "a road's name"),
       ('I take the "King\'s Road" south.', SQUARE, [walk("kings_road")], KINGS, "a road's name, a direction beside it"),
       ('I take "the King\'s Road" south.', SQUARE, [walk("kings_road")], KINGS, "the article inside the quotes"),
       ('I take \u201cthe King\u2019s Road\u201d.', SQUARE, [walk("kings_road")], KINGS, "curly quotes, a row of the test's own"),
       ('I follow the road they call "the Red Road".', SQUARE, [walk("red_road")], ("east", "the Red Road"), "its neighbour at the fork"),
       ('I say "farewell" and set off down the "King\'s Road".', SQUARE, [said("farewell"), walk("kings_road")], KINGS, "a goodbye said, a road named"),
       ('I head out the "north" gate.', SQUARE, [walk("north")], ("north", ""), "a gate's compass word"),
       ('I leave by the "north gate".', SQUARE, [walk("north", "north gate")], ("north", ""), "the gate whole"),
       ('I go "east".', SQUARE, [walk("east")], ("east", ""), "a compass word alone"),
       ('We take the "Valley Road".', "riverhaven", [walk("valley_road")], ("north", "the Valley Road"), "another town"),
       ('I take the "Cairn Road" and don\'t look back.', "whitehaven", [walk("cairn_road")], ("northwest", "the Cairn Road"), "a third"),
       ('I climb out of town by the "Cloud Stair".', "frostholm", [walk("cloud_stair")], ("north", "the Cloud Stair"), "a road with no road's word in its name"),
       ('I leave by the "west" road.', "redstone", [walk("red_road", "west")], ("west", "the Red Road"), "a compass word, answered with its road"),
       ('I follow the "Landing Track" out of town.', "kelpmoor", [walk("landing_track")], ("west", "the Landing Track"), "a track with a name"))
for n, (line, place, plan, road, what) in enumerate(OWN):
    SHOWN.clear()
    r = played(f"own{n}", line, plan=plan, place=place)
    check(f"a way named in quotes and taken is taken: the rule leaves the line, and the reader's move walks it ({what})", r["took"] == [] and r["way"] == [road], r)
    dest = plan[-1]["destination"]
    check(f"...and the reader was shown that way out, each time it was asked ({dest})", SHOWN and all(f"\n  {dest}: " in s for s in SHOWN), SHOWN[:1])
STAYS = (('I answer "the King\'s Road" and head back to the inn.', [said("the King's Road", ""), walk("tilted_plough")], "tilted_plough", "a road told somebody, then a walk in town"),
         ('I walk over to the "King\'s Road" sign.', [{"kind": "look"}], SQUARE, "a sign that bears a road's name"),
         ('I go and ask the baker about the "Red Road".', [said("Red Road")], SQUARE, "a road asked about"),
         ('I walk to the "east" side of the square.', [{"kind": "look"}], SQUARE, "a side of the square"),
         ('I walk past the "North Star" to the well.', [walk("well")], SQUARE, "a name with a compass word in it"))
for n, (line, plan, end, what) in enumerate(STAYS):
    r = played(f"stays{n}", line, plan=plan)
    check(f"...and one only spoken of or looked at is not ({what})", r["took"] == [] and r["way"] == [] and r["at"] == end and r["minutes"] <= 60, r)

# no repair takes a way the reader was shown and chose for a step inside the place; the reader's summary is the whole line, as the real one's is
BESIDE = (('I get up from the table and set off down the "King\'s Road".', SQUARE, "kings_road", KINGS, "a table left"),
          ('I finish my ale at the bar and take the "Valley Road".', "riverhaven", "valley_road", ("north", "the Valley Road"), "a bar, another town"),
          ('I come down the stairs and leave by the "west" gate.', "redstone", "west", ("west", ""), "the stairs, a gate's compass word"))
for n, (line, place, dest, road, what) in enumerate(BESIDE):
    r = played(f"beside{n}", line, plan=[dict(walk(dest), summary=line)], place=place)
    check(f"a word for a spot in the room beside it doesn't undo the walk ({what})", r["took"] == [] and r["way"] == [road], r)
AFTER = (('I take the "King\'s Road" and tell the baker goodbye.', SQUARE, "kings_road", KINGS, "a goodbye"),
         ('I ride out by the "west" gate, and I promise the baker I\'ll be back.', "redstone", "red_road", ("west", "the Red Road"), "a promise, in another town"))
for n, (line, place, dest, road, what) in enumerate(AFTER):
    r = played(f"after{n}", line, plan=[walk(dest), said("goodbye")], place=place)
    check(f"...nor does a word said to somebody after it ({what})", r["took"] == [] and r["way"] == [road], r)
FAR = 'I set off down the Old Quarry Road and ask the baker "is it far?"'
r = played("after_own", FAR, plan=[walk("old_quarry_road"), said("is it far?")])
check("...but where the way was the player's own, and the quotes only a question, the rule never took the line: the word after it drops the walk, as before",
      r["took"] == [] and r["way"] == [] and r["read"] == ["talk"], r)
r = played("beside_bar", 'I walk over to the bar, past the "King\'s Road" sign.', plan=[dict(walk("the bar"), summary="I walk over to the bar")])
check("...and a walk to a spot in the room is still a step inside the place", r["took"] == [] and r["way"] == [] and r["at"] == SQUARE and r["minutes"] <= 60, r)
r = played("beside_plain", "I cross to the east side of the room.", plan=[dict(walk("east"), summary="I cross to the east side of the room.")])
check("...as is a compass word the reader gives for a line it was shown no way out for", r["took"] == [] and r["way"] == [] and r["at"] == SQUARE, r)
candidates.I["ways_out_shown"] = True
r = played("beside_shown", "I get up from the table and go up the quarry rd.", plan=[dict(walk("old_quarry_road"), summary="I get up from the table and go up the quarry rd.")])
s = played("beside_shown_said", "I go up the quarry rd and tell the baker goodbye.", plan=[walk("old_quarry_road"), said("goodbye")])
candidates.I["ways_out_shown"] = False
check("with f881's key on, which shows them for every line, the same holds with no quotes", r["took"] == [] and r["way"] == [("north", "the Old Quarry Road")], r)
check("...but a word said after it still drops such a walk: move_to_present is Codex's to measure (the owner, 2026-12-06)", s["way"] == [] and s["read"] == ["talk"], s)


def handles(line, place=SQUARE, set_up=None):
    """The ways out in what the reader is shown for this line there."""
    g = simlib.campaign("quoted_directions_992_shown", seed=7, minutes=700, location=place)
    g.scene.enter(place)
    if set_up:
        set_up(g.scene)
    SHOWN.clear()
    stub.plan = [{"kind": "look"}]
    g.scene.interpret(line)
    g.close()
    return [s.split(":")[0].strip() for s in "\n".join(SHOWN).splitlines() if "(a road out of " in s or "(a way out of " in s or "; it forks)" in s]


check("no other line is shown them: quotes that hold no way, a way named with no quotes, no quotes at all",
      not any(handles(x) for x in ('I tell the baker "good morning".', "I look down the King's Road.", "I look around.")))
check("...nor is one in a dungeon, whose own ways out these are not",
      handles('I go "east".') and not handles('I go "east".', set_up=lambda ws: setattr(ws.player, "delve", {"dungeon": "d1", "floor": 0, "chamber": 1, "rest": False})))
check("a way of the player's own that the quotes hide from the rule (a question asked, a place named) is shown too",
      all("north" in handles(x) for x in ('"Where can I find the smith?" I ask the baker, and I head out the north gate.', 'I head north to "Kelpmoor".')))
check("the ways are the acting character's, in their own town, not those of where the scene's player stands",
      "valley_road" in handles('We take the "Valley Road".', set_up=lambda ws: simlib.stood_beside(ws, ws.acting, location="riverhaven")))

for n, (line, what) in enumerate((('I say that "we leave by the north gate at dawn".', "that, before the quote"),
                                  ('I read aloud the "go out by the north gate" notice.', "an article, before the quote"),
                                  ('I tell the baker the "north road" is safe.', "a road spoken of to the baker"))):
    r = played(f"about{n}", line)
    check(f"quoted words that only speak of a way walk nobody ({what})",
          r["at"] == "trading_square" and r["minutes"] <= 60 and r["took"] == [] and r["way"] == [], r)


# where no way out is shown the rule leaves such a line all the same; and all of it only with the key on
g = simlib.campaign("quoted_directions_992_stop", seed=7, minutes=700, location="parth")
ws = g.scene
ws.enter("parth")
stop = roads.make_stop(ws.world, "parth", "greywood", 0.5, 30, "A cart waits by the way.", "", "A cart by the way")
stop.update(bound="greywood")
ws.player.road = stop
ws.ensure_road_place()
ws.enter(stop["id"])
fired = []
ws.leave_by = lambda gp, *a, **k: fired.append(gp["dir"])
ends = [(ws.exit_request(x), list(fired), fired.clear()) for x in ('I tell the peddler "go east, the inn is close".', 'I head "east".', "I head east.")]
check("at a road's stop the rule leaves quoted words too, though the reader is shown no way out there, and takes a way named plainly",
      not any(took or walked for took, walked, _ in ends[:2]) and ends[2][0] and len(ends[2][1]) == 1 and not ws.ways_shown('I head "east".'), ends)
ws.player.road = None
ws.enter("greywood")
ws.world.add_place(Place(id="deep_992", name="The Test Deep", type="dungeon", region=ws.place.region, connects={"greywood": 10}, biome=ws.place.biome,
                         visible=["Steps lead down into the dark."]), replace=True)
ws.enter("deep_992")
ends = [(ws.exit_request(x), list(fired), fired.clear()) for x in ('I tell the peddler "head south, out of here".', "I head south.")]
check("...and so at a dungeon's mouth", not ends[0][0] and not ends[0][1] and ends[1][0] and not ws.ways_shown('I head "south".'), ends)
g.close()
KEY = "quoted_ways_to_reader"
check("the key ships on", candidates.I[KEY] is True)
candidates.I[KEY] = False
r = played("off", 'I tell the baker "we leave by the north gate at dawn".')
check("...and off, the rule takes the quoted words for the player's own as it did, and the reader is shown no way out",
      r["took"] == ["exit"] and [d for d, _ in r["way"]] == ["north"] and not handles('I go "east".'), r)
candidates.I[KEY] = "yes"
check("...and the startup check asks for true or false", any(KEY in p for p in data_check.check()))
candidates.I[KEY] = True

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
went.clear()
candidates.I[KEY] = False
ws.exit_request('I take the "King\'s Road".')
candidates.I[KEY] = True
check("...as is one in quotes with the key off, at once", went == [m["to"] for gp in ways for m in gp["members"] if m["name"] == "the King's Road"], went)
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
ws.leave_by = lambda gp, text, member=None: fired.append(("left", gp["dir"], (member or {}).get("name", "")))
tried, wrong = 0, []
for top, place in ws.world.places.items():
    if place.type not in ("city", "town", "village"):
        continue
    ws.player.location = top
    for hid, label in candidates.way_handles(ws.world, top):
        road = ws.world.roads.get(hid)
        line = f'I set off down the "{road.name}".' if road else f'I leave by the "{hid} gate".'
        tried += 1
        fired.clear()
        SHOWN.clear()
        by_rule = ws.exit_request(line)
        ws.interpret(line)
        ws.on_move(ActionIntent(kind="move", destination=hid), line)
        way = next((gp["dir"], road.name if road else "") for gp in exits.groups(ws.world, top) if gp["dir"] == hid or road and any(m["road"] is road for m in gp["members"]))
        if by_rule or f"\n  {hid}: {label}" not in SHOWN[0] or fired != [("left", *way)]:
            wrong.append((top, line, by_rule, list(fired), SHOWN[:1]))
check(f"in every settlement, for each road and each gate named in quotes: the rule leaves the line, the reader is shown that way, and its move takes it ({tried})",
      tried > 100 and not wrong, wrong[:2])
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
