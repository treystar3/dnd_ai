"""(f812) A known part of the place the character is in is reached, or refuses with its reason, before any search (doc 42 row R1).

Found in a live playtest (2026-11-23): the trading square of Parth held two parts a ruling had made, "the front passage" and "the side
passage". The reader was offered their exact ids, but the move to one gave up on a place that grows no parts before it read the id, cut
the id down to a name, found no person or place by it, and took "follow" in the rest of the line for exploring: three hours of game
time searching for a passage that was saved and offered. Held here, in the town and in a wild place (a case other than the one that
found it): a known part is arrived at by its id or its name, for go_to_part's minutes and no more, never searched for; a closed one
gives its reason and halts; an id that names no part offered here (gone, unseen, another place's, or none at all) is refused with its
reason, for no time, whatever words the line holds; every id the reader is offered ends in arriving or a stated reason; a town still
grows no parts (adopt, further in) while the wild still does; and a road and a dungeon keep their own rules, as they were.
Run: python tools/sim/known_part_812_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 3))
shown = simlib.quiet_console()
from llm.contracts import ActionIntent as A
from engine import entities, features, ledger, roads
from engine.names import cap_first
from world.loader import Place

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


g = simlib.campaign("known_part_812", seed=5, location="trading_square")
ws = g.scene
store = ws.store
STEP = features.F["budget"]["step_minutes"]
R = features.F.get("refused") or {}
CALLS = []
real_explore, real_search = ws.on_explore, ws.on_search


def spy(on: bool) -> None:
    """The search and the exploring watched (and kept from running) where the fault was; a road's and a dungeon's run as they do."""
    if on:
        ws.on_explore = lambda intent, text, *a, **k: CALLS.append(("explore", intent.destination, text))
        ws.on_search = lambda intent, text, *a, **k: CALLS.append(("search", intent.destination, text))
    else:
        ws.__dict__.pop("on_explore", None); ws.__dict__.pop("on_search", None)


def move(dest: str, text: str) -> dict:
    shown.clear(); CALLS.clear(); ws.halted = False
    m0, spot0, loc0, ref0, cl0 = ws.minutes, ws.player.spot, ws.player.location, ledger.count("refused"), ledger.count("closed")
    ws.on_move(A(kind="move", destination=dest), text)
    return {"minutes": ws.minutes - m0, "spot": ws.player.spot, "spot_was": spot0, "stayed": ws.player.location == loc0,
            "halted": ws.halted, "notes": [t for k, t in shown if k == "note"], "calls": list(CALLS),
            "refused": ledger.count("refused") - ref0, "closed": ledger.count("closed") - cl0}


def explore(text: str, **intent) -> dict:
    """An explore step, as the reader may give one with a part's id in seek or destination: the real on_explore, the search watched."""
    shown.clear(); CALLS.clear(); ws.halted = False
    m0, spot0, loc0, ref0, cl0 = ws.minutes, ws.player.spot, ws.player.location, ledger.count("refused"), ledger.count("closed")
    found0 = store.load_discoveries()
    real_explore(A(kind="explore", **intent), text)
    return {"minutes": ws.minutes - m0, "spot": ws.player.spot, "spot_was": spot0, "stayed": ws.player.location == loc0,
            "halted": ws.halted, "notes": [t for k, t in shown if k == "note"], "calls": list(CALLS),
            "refused": ledger.count("refused") - ref0, "closed": ledger.count("closed") - cl0, "found": store.load_discoveries() == found0}


def line(key: str, name: str = "", place: str = "") -> str:
    return cap_first(R[key].format(name=name, place=place)) if key in R else f"<no refused.{key} line in features.yaml>"


def arrives(label: str, r: dict, ref: str) -> None:
    check(f"{label}: arrives, for go_to_part's minutes and no more, never searched for",
          r["spot"] == ref and r["minutes"] == STEP and not r["calls"] and r["stayed"] and not r["halted"], r)


def closed(label: str, r: dict, e) -> None:
    why = features.open_now(store.load_entity(e.ref), ws.minutes)[1]
    check(f"{label}: closed, it says why (go_to_part's line and row) and halts, for no time, never searched for",
          why and why in r["notes"] and r["closed"] == 1 and r["halted"] and r["minutes"] == 0 and r["spot"] == r["spot_was"]
          and not r["calls"], (why, r))


def refused(label: str, r: dict, said: str) -> None:
    check(f"{label}: refused with its reason, for no time, never searched for, the chain stopped",
          r["notes"] == [said] and r["refused"] == 1 and r["halted"] and r["minutes"] == 0 and r["spot"] == r["spot_was"]
          and r["stayed"] and not r["calls"], (said, r))


# ---- the wild place's first parts, made on the first visit (the entry known, the rest unseen)
ws.enter("greywood")
wood_first = features.here(store, "greywood")
wood_unseen = next(e for e in wood_first if e.state == "unseen")

# ---- the town: the square of the fault, which grows no parts, holding two a ruling made
ws.enter("trading_square")
spy(True)
check("the trading square grows no parts of its own", not features.grows_here(ws.place))
front = features.register(ws, "trading_square", "the front passage", "tunnel", "A narrow passage between the warehouses.", "known", "ruled",
                          extra={"holds": "none"})
side = features.register(ws, "trading_square", "the side passage", "tunnel", "A passage behind the stalls.", "known", "ruled",
                         extra={"holds": "none"})
old = features.register(ws, "trading_square", "the old passage", "tunnel", "A passage long bricked up.", "known", "ruled", extra={"holds": "none"})
old = entities.move(store, old, "gone", ws.minutes, "fell in")
hidden = features.register(ws, "trading_square", "the hidden stair", "ruin", "A stair under a grate.", "unseen", "ruled", extra={"holds": "none"})
offered = {ref for ref, _ in features.candidates(ws)}
check("the reader is offered the square's known parts, not the gone or the unseen", offered == {front.ref, side.ref}, offered)

arrives("town, by its id, the line holding 'follow', 'shortcut' and 'out of the square' (the id wins)",
        move(front.ref, "I follow the front passage, a shortcut out of the square."), front.ref)
arrives("town, by its name", move("the side passage", "I follow the side passage as a shortcut."), side.ref)
r = explore("I follow the front passage to see where the shortcut goes.", seek=front.ref)
arrives("town, an explore step with the id in seek", r, front.ref)
check("...and nothing was looked for beyond the place (discovery untouched)", r["found"], r)
r = explore("I follow the side passage to see where the shortcut goes.", destination=side.ref)
arrives("town, an explore step with the id in destination", r, side.ref)
check("...and nothing was looked for beyond the place (discovery untouched)", r["found"], r)
r = explore("I follow the old passage to see where the shortcut goes.", seek=old.ref)
refused("town, an explore step with a gone part's id", r, line("gone", old.name))
check("...and nothing was looked for beyond the place (discovery untouched)", r["found"], r)

ws._trail = {"place": "trading_square", "creature": "wolf", "minutes": ws.minutes}     # (f381) signs a search here just turned up
check("a trail is fresh here and the line goes where it leads", ws.fresh_trail() and ws.toward_trail("the front passage", "I follow the tracks."))
ws.player.spot = ""
arrives("town, with a fresh trail, a part's name is gone to before any search", move("the front passage", "I follow the tracks to the front passage."),
        front.ref)
ws.__dict__.pop("_trail", None)

features.change(ws, store.load_entity(front.ref), "blocked")
closed("town, blocked, by its id", move(front.ref, "I follow the front passage as a shortcut."), front)
closed("town, blocked, by its name", move("the front passage", "I follow the front passage as a shortcut."), front)

refused("town, a gone part's id (never cut to 'old passage' and walked to the side passage)",
        move(old.ref, "I follow the old passage as a shortcut."), line("gone", old.name))
refused("town, an unseen part's id", move(hidden.ref, "I follow the hidden stair as a shortcut."), line("unknown"))
wood_known = next(e for e in wood_first if e.state == "known")
refused("town, another place's part's id", move(wood_known.ref, "I follow it as a shortcut."),
        line("elsewhere", wood_known.name, ws.world.places["greywood"].name))
refused("town, an id of no part at all", move("feature:trading_square:the_lost_way", "I follow the lost way as a shortcut."), line("unknown"))

# ---- a town grows nothing: no part adopted, no way further in
n0, at0 = len(features.here(store, "trading_square")), ws.player.spot
check("a town adopts no part a player names", not ws.part_move("the ashen glade", "I go to the ashen glade.", adopt=True)
      and len(features.here(store, "trading_square")) == n0)
check("...and has no further in", not ws.part_move("further in", "I go further in.") and len(features.here(store, "trading_square")) == n0
      and ws.player.spot == at0)

# ---- every id the reader is offered in the town ends in arriving or a stated reason
for ref, label in features.candidates(ws):
    ws.player.spot = ""
    r = move(ref, "I follow it as a shortcut.")
    check(f"town, offered {label}: arrives or says why, never searched for",
          (r["spot"] == ref and not r["halted"] or r["halted"] and r["notes"]) and not r["calls"] and r["minutes"] <= STEP, r)

# ---- where nothing grows, a person or a place the words name comes before a part's name; the part's own name and its id still reach it
ws.enter("tilted_plough")
check("the Tilted Plough grows no parts, and its innkeeper is here", not features.grows_here(ws.place)
      and any(n.role == "innkeeper" for n in ws.present), [n.role for n in ws.present])
keeper = next(n for n in ws.present if n.role == "innkeeper")
cellar = features.register(ws, "tilted_plough", "the innkeeper's cellar", "chamber", "A cellar under the bar.", "known", "ruled",
                           extra={"holds": "none"})
check("...and the cellar's name would be found by the words 'the innkeeper' (the case the order guards)",
      features.find(ws, "the innkeeper", "tilted_plough") is not None)
ws.player.spot, ws.last_spoken = "", None
r = move("the innkeeper", "I walk over to the innkeeper.")
check("'the innkeeper' walks over to the innkeeper, not down to the innkeeper's cellar",
      ws.last_spoken == keeper.id and r["spot"] == "" and r["minutes"] == 0 and not r["calls"] and r["stayed"], (ws.last_spoken, r))
arrives("the inn, the part's own name", move("the innkeeper's cellar", "I go down to the innkeeper's cellar."), cellar.ref)
ws._trail = {"place": "tilted_plough", "creature": "rat", "minutes": ws.minutes}
ws.last_spoken = None
r = move("the innkeeper", "I follow the tracks over to the innkeeper.")
check("...with a fresh trail too, 'the innkeeper' walks over to the innkeeper", ws.last_spoken == keeper.id and r["spot"] == cellar.ref
      and not r["calls"] and r["minutes"] == 0, (ws.last_spoken, r))
ws.__dict__.pop("_trail", None)
ws.player.spot = ""
arrives("the inn, the part's id", move(cellar.ref, "I go down to the cellar."), cellar.ref)

ws.enter("trading_square")
before_part = move("the Tilted Plough", "I walk to the Tilted Plough.")
tilted = features.register(ws, "trading_square", "the tilted cellar", "chamber", "A cellar door, tilted in its frame.", "known", "ruled",
                           extra={"holds": "none"})
r = move("the Tilted Plough", "I walk to the Tilted Plough.")
check("a world place's name from the square is read as it was before the square held a part sharing its word, never as the part",
      r["spot"] != tilted.ref and r["notes"] == before_part["notes"] and r["minutes"] == before_part["minutes"]
      and r["stayed"] == before_part["stayed"], (before_part, r))
ws.on_move(A(kind="move", destination="tilted_plough"), "I walk to the Tilted Plough.")
check("...and the place by its id is walked to", ws.player.location == "tilted_plough", ws.player.location)
ws.enter("trading_square")

# ---- the wild: a case other than the one that found it
ws.enter("greywood")
check("the Greywood grows parts", features.grows_here(ws.place))
entry = features.spot_of(ws)
arch = features.register(ws, "greywood", "the leaning arch", "ruin", "An arch of old stone, leaning.", "known", "ruled",
                         links=[entry.ref], extra={"holds": "none"})
brook = features.register(ws, "greywood", "the singing brook", "spring", "A brook over pebbles.", "known", "ruled",
                          links=[entry.ref], extra={"holds": "none"})
stump = features.register(ws, "greywood", "the split stump", "hollow", "A stump split by lightning.", "known", "ruled", extra={"holds": "none"})
stump = entities.move(store, stump, "gone", ws.minutes, "burned")
arrives("wild, by its id", move(arch.ref, "I follow the path to the leaning arch as a shortcut."), arch.ref)
arrives("wild, by its name", move("the singing brook", "I head to the singing brook."), brook.ref)
r = explore("I follow the old path to see where the shortcut leads.", seek=arch.ref)
arrives("wild, an explore step with the id in seek", r, arch.ref)
check("...and nothing was looked for beyond the place (discovery untouched)", r["found"], r)
r = explore("I follow the brook to see where the shortcut leads.", destination=brook.ref)
arrives("wild, an explore step with the id in destination", r, brook.ref)
r = explore("I follow the trail to the split stump as a shortcut.", seek=stump.ref)
refused("wild, an explore step with a gone part's id", r, line("gone", stump.name))
check("...and nothing was looked for beyond the place (discovery untouched)", r["found"], r)
features.change(ws, store.load_entity(arch.ref), "blocked")
closed("wild, blocked, by its id", move(arch.ref, "I follow the path to the leaning arch as a shortcut."), arch)
closed("wild, blocked, by its name", move("the leaning arch", "I follow the path to the leaning arch as a shortcut."), arch)
refused("wild, a gone part's id", move(stump.ref, "I follow the trail to the split stump as a shortcut."), line("gone", stump.name))
refused("wild, an unseen part's id", move(wood_unseen.ref, "I follow the trail there as a shortcut."), line("unknown"))
refused("wild, another place's part's id", move(side.ref, "I follow the side passage as a shortcut."),
        line("elsewhere", side.name, ws.world.places["trading_square"].name))
for ref, label in features.candidates(ws):
    ws.player.spot = entry.ref
    r = move(ref, "I follow it as a shortcut.")
    check(f"wild, offered {label}: arrives or says why, never searched for",
          (r["spot"] == ref and not r["halted"] or r["halted"] and r["notes"]) and not r["calls"] and r["minutes"] <= STEP, r)

# ---- the wild still grows: a part named into being, and further in
store.meta.minutes += 180                                   # past the hour's pace of growth
ws.player.spot = entry.ref
n0 = len(features.here(store, "greywood"))
check("the wild adopts a part a player names", ws.part_move("the ashen glade", "I go to the ashen glade.", adopt=True)
      and len(features.here(store, "greywood")) == n0 + 1 and features.spot_of(ws).name == "the ashen glade",
      [e.name for e in features.here(store, "greywood")])
ws.player.spot = entry.ref
check("...and goes further in", ws.part_move("further in", "I go further in.") and ws.player.spot != entry.ref, ws.player.spot)

# ---- a road and a dungeon keep their own rules: no part is offered there, and a part's name does what it did before f812
spy(False)
BEFORE = {"follow": "Not from here. Get to a proper place first.", "name": "You look about for the front passage, but nothing here goes by that name."}


def pinned(where: str, place_id: str) -> None:
    features.register(ws, place_id, "the front passage", "tunnel", "A passage.", "known", "ruled", extra={"holds": "none"})
    check(f"{where}: a part a ruling made there is not offered to the reader", features.candidates(ws) == []
          and features.offered(ws, place_id) == [], features.candidates(ws))
    for how, text in (("follow", "I follow the front passage as a shortcut."), ("name", "I go to the front passage.")):
        r = move("the front passage", text)
        check(f"{where}, {text!r}: as before f812", r["notes"] and r["notes"][-1].startswith(BEFORE[how]) and r["minutes"] == 0
              and r["halted"] and r["stayed"] and r["spot"] == r["spot_was"], r)


ws.enter("trading_square")
stop = roads.make_stop(ws.world, "parth", "greywood", 0.5, 30, "A cart waits by the way.", "", "A cart by the way")
stop.update(bound="greywood")
ws.player.road = stop
ws.ensure_road_place()
ws.enter(stop["id"])
check("standing on a road's stop", ws.place.type == "road", ws.place.type)
pinned("road", stop["id"])
ws.player.road = None
ws.enter("greywood")
ws.world.add_place(Place(id="deep_812", name="The Test Deep (beneath the Greywood)", type="dungeon", region=ws.place.region,
                         connects={"greywood": 10}, biome=ws.place.biome, visible=["Steps lead down into the dark."]), replace=True)
ws.enter("deep_812")
check("standing in a dungeon", ws.place.type == "dungeon", ws.place.type)
pinned("dungeon", "deep_812")

# ---- the lines themselves
check("each reason has its line in features.yaml refused", set(R) >= {"gone", "elsewhere", "unknown"}, sorted(R))
check("...plain: no dash, nothing of the story or the telling",
      all(not any(d in v for d in ("—", "–", " - ", "--")) and not any(w in v.lower() for w in ("story", "telling", "narrat"))
          for v in R.values()), R)
check("the place data checks clean", features.problems(ws.world) == [], features.problems(ws.world))

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
