"""(f1088) The dead lying where a character stands can be searched. "Search the troll", with the troll dead, was read as a hunt for trolls: the
reader was never told of the dead, and the search knew hunts only, so the wood was searched and another animal's tracks were told.
Held here:
- the reader is told of the dead lying here, each kind once, and of nothing where there are none;
- a search of one of them, by its handle in the step's seek or its target, takes a deed's time, finds nothing, and hunts nothing: in a wood,
  in the mentor's wood with wolves still owed, and in a town; a carcass not skinned yet is said to be so;
- the dead told of are those where the character asked about stands, not another's;
- a search for the living kind is the hunt it was, with one of that kind lying here, and so is a look for its tracks beside one;
- words with no handle are the search they were; a handle of no body here is refused, and hunts nothing.
Run: python tools/sim/search_a_body_1088_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from maren_day import INN, WOOD, check, finish, game, stub, to_wood
from engine import actions, encounters, ledger
from llm.contracts import ActionIntent as A

DEED = actions.TIME_COST["other"]
TOLD = []


def lay(ws, *names, place=None):
    state = ws.store.load_place(place or ws.player_of(ws.acting).location)
    state.bodies = [{"creature": n.split()[0], "name": n, "level": 1, "category": "beast", "rank": "normal", "minute": ws.minutes, "asked": False} for n in names]
    ws.store.save_place(state)


def search(ws, seek, text="I search it.", target=""):
    """A search played as a step: the minutes it took, what the narrator was told, and whether a fight or a trail came of it."""
    TOLD.clear()
    ledger.begin()
    was, trail, ws.narrate = ws.minutes, ws.fresh_trail(), lambda event, *a, **k: TOLD.append(event)
    coins, pack = ws.player.character.coins, len(ws.player.character.inventory)
    try:
        ws.on_search(A(kind="search", seek=seek, target=target), text)
    finally:
        del ws.narrate
    same = (ws.player.character.coins, len(ws.player.character.inventory)) == (coins, pack)
    return ws.minutes - was, " ".join(TOLD), bool(ws.combat or ws.wildlife or ws.fresh_trail() != trail), same


def searched(ws, seek, *named):
    took, told, hunted, same = search(ws, seek)
    check(f"{seek!r}: the dead are searched ({', '.join(named)}), and nothing is hunted or found",
          took == DEED and all(n in told for n in named) and "NOTHING" in told.upper() and not hunted and same, (took, told, hunted, same))


# ---- on a boar hunt, no mentor
boar = {"id": "q1", "letter": "A", "kind": "hunt", "title": "Hunt 2 boars in the Greywood", "creature": "boar", "place": WOOD, "count": 2, "progress": 0, "coins": 10}
done = {"stage": "done", "paid": 0, "troll_done": True}
g, ws = game("search_a_body_1088", location=WOOD, mentor=done, quests=[boar])
check("no dead here: the reader is told nothing", ws.bodies_reading(ws.acting) == "" and not ws.search_body(A(kind="search", seek="the body"), "x"))
lay(ws, "troll", "wolf 1", "wolf 2", "bandit captain (elite)")
said = ws.bodies_reading(ws.acting)
check("the reader is told of each kind once, with its handle", all(w in said for w in ("troll [body:troll]", "wolf (2 of them) [body:wolf]", "bandit captain [body:bandit captain]", "body:all")), said)
searched(ws, "body:troll", "the dead troll")
searched(ws, "body:wolf", "the 2 dead wolves")
searched(ws, "body:wolf 1", "wolves")
searched(ws, "body:all", "troll", "wolves", "bandit captain")
searched(ws, "Body:Troll", "troll")
searched(ws, "body:bandit_captain", "the dead bandit captain")
searched(ws, "body:captain", "bandit captain")
searched(ws, "body:young wolf", "wolves")
for seek, target in (("troll", "body:troll"), ("", "body:troll"), ("body:troll", "body:troll"), ("letter", "body:troll"), ("anything valuable", "troll"), ("", "troll"), ("troll", "Troll")):
    took, told, hunted, _ = search(ws, seek, target=target)
    check(f"the body in the step's target, {target!r}, seek {seek!r}, is the same search", took == DEED and "the dead troll" in told and not hunted, (took, told))
check("one body searched names no other", "wolf" not in search(ws, "body:troll")[1] and "troll" not in search(ws, "body:wolf")[1])
check("...and the turn's record says it was tried", (search(ws, "body:troll"), [r["kind"] for r in ledger.this_turn()])[1] == ["failed"], ledger.this_turn())
for seek in ("wolves", "wolf", "tracks around the dead wolf", "what killed the dead wolf", "the dead tree", "the fallen log", ""):
    check(f"{seek!r} is no search of the dead", not ws.search_body(A(kind="search", seek=seek), seek))
took, told, _, _ = search(ws, "boars")
check("a hunt with the dead lying here is the hunt it was", took >= encounters.E["search_minutes"], (took, told))
ws.wildlife = None
for seek in ("body:ogre", "body:"):
    took, told, hunted, _ = search(ws, seek)
    check(f"{seek!r}, of no body here, is refused or is all of them, and hunts nothing", took in (0, DEED) and not hunted, (took, told))
check("the page and the record never show a handle", ws.step_facts(A(kind="search", seek="body:troll"))["what"] == "troll")
ws.player_of(ws.acting).delve = {"floor": 0}
check("in a dungeon the dead are not told of: no record says which chamber they lie in", ws.bodies_reading(ws.acting) == "")
ws.player_of(ws.acting).delve = None

lay(ws, "bandit", "bandit captain", "giant spider")
check("a handle is of its own body, not of another that shares a word", "captain" not in search(ws, "body:bandit")[1] and search(ws, "body:giant rat")[0] == 0, TOLD)
lay(ws, "Grask the Red", "wolf")
check("a name keeps its capitals", "Grask the Red [body:Grask the Red]" in ws.bodies_reading(ws.acting) and "the dead Grask the Red" in search(ws, "body:grask the red")[1], TOLD)
state = ws.store.load_place(ws.player.location)
state.carcasses = [{"creature": "wolf", "level": 1, "minute": ws.minutes}]
ws.store.save_place(state)
check("a carcass not skinned yet is said to be so, and of its own kind only", "Not yet skinned: wolf." in search(ws, "body:wolf")[1] and "skinned" not in search(ws, "body:grask the red")[1], TOLD)
check("what is told claims nothing was taken before", "more" not in search(ws, "body:all")[1].split("Describe")[0].split(), TOLD)
state = ws.store.load_place(ws.player.location)
state.bodies, state.carcasses = [{**b, "minute": ws.minutes - 60 * 24 * 60} for b in state.bodies], []
ws.store.save_place(state)
check("the long dead are no longer told of", ws.bodies_reading(ws.acting) == "", ws.bodies_reading(ws.acting))

# ---- a second character, standing elsewhere: the dead told of are those where that character stands
lay(ws, "wolf")
lay(ws, "ogre", place=INN)
mine, real = ws.player_of(ws.acting), ws.player_of
other = mine.model_copy(update={"location": INN})
ws.player_of = lambda cid: other if cid == "another" else real(cid)
try:
    check("each character is told of the dead where they stand", list(ws.lying_bodies("another")) == ["ogre"] and list(ws.lying_bodies(ws.acting)) == ["wolf"]
          and "ogre" in ws.bodies_reading("another") and "ogre" not in ws.bodies_reading(ws.acting), (ws.lying_bodies("another"), ws.lying_bodies(ws.acting)))
finally:
    del ws.player_of

# ---- played: the reader's request, and the step it sends
SENT = []
stub.a_ActionPlan = lambda u, k: (SENT.append(u), {"actions": [{"kind": "search", "seek": "body:troll", "summary": "search the troll"}]})[1]
was = ws.minutes
ws.play("search the troll")
check("typed: the reader is told of the troll, and its search is of the troll", "BODIES LYING HERE" in SENT[0] and ws.minutes - was < encounters.E["search_minutes"] and not ws.combat, SENT[:1])
lay(ws)
SENT.clear()
ws.play("search the troll")
check("typed with no dead here: nothing of them is told", SENT and "BODIES LYING HERE" not in SENT[0])

# ---- a look for the quarry's tracks beside one of its dead is the hunt it is, whatever the reader gave as the look's target (f1121)
lay(ws, "boar")
for target in ("", "boar", "body:boar"):
    ws.wildlife, ws._trail, ws.combat = None, None, None
    stub.a_ActionPlan = lambda u, k, t=target: {"actions": [{"kind": "look", "looks_for": "tracks", "target": t, "summary": "look for tracks"}]}
    was = ws.minutes
    ws.play("I look around the dead boar for tracks")
    check(f"a look for tracks by the dead boar, target {target!r}, is a hunt", ws.minutes - was >= encounters.E["search_minutes"], ws.minutes - was)
ws.wildlife, ws._trail, ws.combat = None, None, None
ws.enter(INN)
lay(ws, "troll")
searched(ws, "body:troll", "troll")
g.close()

# ---- her wood, wolves still owed: the pack does not come of searching a body
taught = stub.__class__.a_ActionPlan
stub.a_ActionPlan = lambda u, k: taught(stub, u, k)
g, ws = game("search_a_body_1088_b")
to_wood(ws)
lay(ws, "wolf")
searched(ws, "body:wolf", "the dead wolf")
search(ws, "wolves")
check("...and a search for wolves finds them", ws.combat is not None)
g.close()
finish()
