"""(f912) A find is either a thing on the ground or said to be no object. At the Shipwreck Shoals a search that met a job's find path
told the narrator to show the finding "as it would be seen and handled" and made nothing: a satchel was narrated into the pack, which
never held it, and a coil of wire inside it came back in later passages.
Held here, on matters other than that one. The board's stakes answer validates with an object on its find path and without one, and
the object reaches the matter's path. A find path with an object (a torn page of the harbour ledger) lays it on the ground where it
was found, says once that it lies there and never that it was taken, and a pick-up carries it; one with no object (a chalk mark on a
wall, a lost cart) makes nothing and is told as no thing to carry away; an object written as machinery is no thing. A situation's
evidence lying at a place is found the same way, by a search or by a ruling. The write goes with its operation when that is rolled
back, and the one function that writes lays a thing where the character it is handed stands.
Run: python tools/sim/finds_real_912_test.py"""
import random
import re
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from engine import checks, events, ledger, matters, objects, pulse, pulse_prompts, retrieval, situation_parts, situations, stakes
from llm.contracts import ActionIntent, BoardStakes, PathProposal, SituationParts
from llm.gateway import LLMError

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


g = simlib.campaign("finds_real_912", seed=5, location="trading_square")
ws, store, world = g.scene, g.store, g.scene.world
ws.enter("trading_square")
if not store.load_world_state():
    store.save_world_state(pulse.empty_state(ws.minutes))
told = []
ws.narrate = lambda what, text="", *a, **k: told.append(what)
TAKEN = re.compile(r"\b(handled|takes?|taken|took|tucks?|tucked|pockets?|pocketed|picks? up|carries|pulls? free)\b", re.I)
NONE = "Nothing of it is a thing to carry away."
PAGE = "a torn page of the harbour ledger"


def lying(place, words):
    return [e for e in objects.here(store, place, ws.minutes) if words in e.name]


def thread_of(title):
    return next(t for t in store.load_world_state()["threads"] if t["title"] == title)


def search(place, text):
    ws.enter(place)
    told.clear()
    real = checks.roll
    checks.roll = lambda odds, rng=None, c=None: ("success", 1)
    try:
        return matters.try_find(ws, text)
    finally:
        checks.roll = real


def lies_told(words):
    """How often the narrator is told that a thing of these words lies here: in the find's event and the turn's rows."""
    return sum("found lying at" in s and words in s.lower() for s in [told[-1] if told else ""] + ledger.untold())


# ---- the board's one stakes call: the find path's object, with and without one
def more(target, **path):
    return {"truth": "The harbour master is selling berths twice over.", "reveal": "Two names in the ledger for one berth.",
            "clue": "That ledger has been rewritten, mark me.", "path": {"name": "Find what settles it", "how": "", "kind": "find",
                                                                          "target": target, **path}}
answer = {"postings": [{"id": "q1", "reason": "My berth was sold under me.", "more": more("watch_tower", object=PAGE, how="Search the watch tower's store room.")},
                       {"id": "q2", "reason": "Someone marks the doors at night.", "more": more("tilted_plough", how="Look along the inn's back wall for the sign.")},
                       {"id": "q3", "reason": "Ask them.", "more": more("guild_house", object="none")},
                       {"id": "q4", "reason": "The tally is short.", "more": more("parth", object="ledger_page_02", how="Search the tally house.")}]}
r = BoardStakes.model_validate(answer, context={"ids": ["q1", "q2", "q3", "q4"]})
paths = {p.id: p.more.path for p in r.postings}
check("a stakes answer validates with an object on its find path and without one, and a placeholder object is none",
      getattr(paths["q1"], "object", None) == PAGE and getattr(paths["q2"], "object", None) == "" and getattr(paths["q3"], "object", None) == "",
      {k: getattr(v, "object", None) for k, v in paths.items()})
schema = BoardStakes.model_json_schema()["$defs"]["PathProposal"]["properties"]
check("...the object is in the answer's schema and the stakes prompt says what it is", "object" in schema
      and "path {name, how, kind, target, object}" in " ".join(stakes.STAKES_SYSTEM.split()) and "object the thing found" in " ".join(stakes.STAKES_SYSTEM.split()))
check("...and so does the pulse's, whose situations write find paths too", "{name, how, kind, target, object}" in pulse_prompts.THREAD_SYSTEM
      and "object the thing found" in " ".join(pulse_prompts.THREAD_SYSTEM.split()))
for q in ({"id": "q1", "kind": "deliver", "title": "The sold berth", "place": "watch_tower", "more": r.postings[0].more.model_dump()},
          {"id": "q2", "kind": "deliver", "title": "Marks on the doors", "place": "tilted_plough", "more": r.postings[1].more.model_dump()},
          {"id": "q4", "kind": "deliver", "title": "The short tally", "place": "parth", "more": r.postings[3].more.model_dump()}):
    stakes.done(ws, q)                                                    # the job paid: its matter opens with the path the board wrote
p1, p2 = thread_of("The sold berth")["paths"], thread_of("Marks on the doors")["paths"]
check("the board's matter keeps the object on its find path, and a path written without one has none",
      p1 and p1[0]["kind"] == "find" and p1[0].get("object") == PAGE and p2 and p2[0]["kind"] == "find" and not p2[0].get("object"), (p1, p2))
plain = events.build_paths(store, world, store.load_world_state(), [PathProposal(name="Find the cause", how="Search it.", kind="find",
                                                                                  target="watch_tower")], {"id": "x"}, False)
check("...a path from a template, which writes no object, has none", plain and not plain[0].get("object"), plain)

# ---- the write is the operation's: rolled back with it, nothing lies there and the matter is as it was
ws.enter("watch_tower")
with ws.operation("test", "a find that does not stand") as op:
    real = checks.roll
    checks.roll = lambda odds, rng=None, c=None: ("success", 1)
    try:
        matters.try_find(ws, "I search the store room")
    finally:
        checks.roll = real
    laid_inside = bool(lying("watch_tower", "torn page"))
    raise LLMError("the model failed")
check("a find laid inside an operation that is rolled back leaves nothing lying there, and the matter open",
      laid_inside and op.state == "rolled_back" and not lying("watch_tower", "torn page") and thread_of("The sold berth")["status"] == "active",
      (laid_inside, op.state, [e.name for e in objects.here(store, "watch_tower")], thread_of("The sold berth")["status"]))

# ---- a find with an object: it lies here, said once, never as taken
carried0, pack0 = len(ws.carried_things()), len(ws.pack)
found = search("watch_tower", "I search the store room")
event = told[-1] if told else ""
page = lying("watch_tower", "torn page")
check("a find path with an object lays the thing on the ground where it was found", found and len(page) == 1, [e.name for e in objects.here(store, "watch_tower")])
check("...the narrator's event names it and gives the path's how", "The torn page of the harbour ledger. Search the watch tower's store room." in event, event)
check("...and is told once that it lies here, by the turn's record", lies_told("torn page") == 1
      and f"The torn page of the harbour ledger was found lying at {ws.world.places[ws.player.location].name}." in ledger.untold(), (event, ledger.untold()))
check("...and nothing of it being taken or handled", not TAKEN.search(event) and NONE not in event, event)
row = next((x for x in ledger.this_turn() if x["kind"] == "made" and page and x.get("ref") == page[0].ref), None)
check("...the turn's record holds it as made, for the character who found it", row is not None and row.get("of") == ws.acting, row)
check("...nobody carries it yet, and the pack is as it was", len(ws.carried_things()) == carried0 and len(ws.pack) == pack0)
check("...and a later passage is given it as lying on the ground here", any("torn page" in x for x in ws.lying_here()), ws.lying_here())
st = store.load_world_state()
th1 = thread_of("The sold berth")
check("...and the matter is met as before: touched, answered, found, ended", th1["touched"] and th1["answered"] and th1["status"] != "active"
      and any(d["kind"] == "found" and d.get("thread") == th1["id"] for d in st.get("deeds", [])), (th1["status"], th1["touched"]))
told.clear()
with simlib.acts(ws):
    ws.on_pick_up(ActionIntent(kind="pick_up", item="the torn page"), "I pick up the torn page.")
check("a pick-up takes it: carried, as the inventory lists it, and gone from the ground",
      any("torn page" in e.name for e in ws.carried_things()) and not lying("watch_tower", "torn page")
      and not any("torn page" in x for x in ws.lying_here()), ([e.name for e in ws.carried_things()], told))

# ---- a find with no object: nothing made, told as no thing to carry away
before = [e.ref for e in objects.here(store, "tilted_plough")]
rows0 = len([x for x in ledger.this_turn() if x["kind"] == "made"])
found = search("tilted_plough", "I look along the back wall")
event = told[-1] if told else ""
check("a find path with no object makes nothing", found and [e.ref for e in objects.here(store, "tilted_plough")] == before
      and len([x for x in ledger.this_turn() if x["kind"] == "made"]) == rows0, [e.name for e in objects.here(store, "tilted_plough")])
check("...and the narrator is told it is no thing to carry away", "Look along the inn's back wall for the sign. " + NONE in event
      and "found lying at" not in event and "handled" not in event, event)
st = store.load_world_state()
cart = {"id": "th_cart", "title": "The lost cart", "tier": "uncommon", "place": "parth_temple", "pressure": "", "stage": 0, "status": "active",
        "made": ws.minutes, "stages": [{"description": "A cart due at the temple never came.", "effects": []}],
        "fallout": {"description": "It comes to nothing, in the end.", "effects": []}, "times": [ws.minutes, ws.minutes + 1440],
        "groups": ["everyone"], "resolution": "", "contract": None, "truth": "", "clues": [], "reveal": "", "revealed": False, "touched": False,
        "door": "word", "hidden": False, "opened": ws.minutes, "answered": False, "moment": "", "summons": "", "sender": ""}
st["threads"].append(cart)
cart["paths"] = events.build_paths(store, world, st, [PathProposal(name="Find the lost cart", how="Search along the temple road for what never arrived.",
                                                                   kind="find", target="parth_temple")], cart, False)
store.save_world_state(st)
before = [e.ref for e in objects.here(store, "parth_temple")]
found = search("parth_temple", "I search along the road")
event = told[-1] if told else ""
check("a cart found, written with no object as a template writes it, makes nothing and is told as no thing to carry away",
      found and [e.ref for e in objects.here(store, "parth_temple")] == before
      and "Search along the temple road for what never arrived. " + NONE in event, event)

# ---- an object written as the game's machinery is no thing
check("(an object in underscored plain words is made plain, as a label is; a coded one is machinery)",
      situations.words_of("torn_sail_cloth", world, store) == "torn sail cloth" and situations.words_of("ledger_page_02", world, store) == "")
before = [e.ref for e in objects.here(store, "parth")]
found = search("parth", "I search the tally house")
event = told[-1] if told else ""
check("a find whose object names the game's machinery makes nothing and is told as no thing to carry away",
      found and [e.ref for e in objects.here(store, "parth")] == before and "Search the tally house. " + NONE in event
      and "ledger_page" not in event, ([e.name for e in objects.here(store, "parth")], event))

# ---- a situation's evidence lying at a place: the same two ways, by a search and by a ruling
town = pulse.town_of(world, "trading_square")
someone = retrieval.people_in_town(store, world, town)[0]
t0 = ws.minutes
st = store.load_world_state()
th = {"id": "th912", "title": "The tar on the doorsteps", "tier": "rare", "place": "trading_square", "times": [t0, t0 + 4 * 1440],
      "status": "active", "made": t0, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "Tar on the doorsteps.", "effects": []}],
      "kind": "trouble", "groups": ["everyone"]}
st["threads"].append(th)
parts = SituationParts.model_validate({
    "people": [{"who": someone.id, "stake": "knows", "want": "believed"}],
    "evidence": [{"label": "a bloodied gaff hook under a bench", "holder": "guild_house", "points_to": "watch_tower", "certainty": "sure",
                  "object": "a bloodied gaff hook"},
                 {"label": "fresh tar on the doorstep", "holder": "trading_square", "points_to": "watch_tower", "certainty": "sure"},
                 {"label": "a tarred rag", "holder": someone.id, "points_to": "watch_tower", "certainty": "sure", "object": "a tarred rag"},
                 {"label": "an oilskin purse wedged in the stair", "holder": "watch_tower", "points_to": "trading_square", "certainty": "sure",
                  "object": "an oilskin purse"}]})
acc, dropped = situations.check(parts, store, world, "rare", random.Random(7), town=town, ways=True, now=t0, players=(ws.acting,))
situation_parts.register(store, world, st, th, acc, t0, catalog=ws.catalog, ways=True)
store.save_world_state(st)
clues = thread_of("The tar on the doorsteps")["clues"]
hook = next((c for c in clues if c.get("place") == "guild_house"), {})
check("evidence lying at a place keeps the thing the situation said it is; evidence a person holds keeps none",
      hook.get("object") == "a bloodied gaff hook" and not any(c.get("object") for c in clues if c.get("npc"))
      and not next((c for c in clues if c.get("place") == "trading_square"), {"object": "?"}).get("object"), clues)
found = search("guild_house", "I search under the benches")
event = told[-1] if told else ""
check("searched for where it lies, the thing is laid on the ground, said once to lie there, never as taken",
      found and lying("guild_house", "gaff hook") and "The bloodied gaff hook. A bloodied gaff hook under a bench." in event
      and lies_told("gaff hook") == 1 and not TAKEN.search(event), (event, ledger.untold()))
before = [e.ref for e in objects.here(store, "trading_square")]
found = search("trading_square", "I search the doorsteps")
event = told[-1] if told else ""
check("...and a piece that is no thing makes nothing and is told as no thing to carry away",
      found and [e.ref for e in objects.here(store, "trading_square")] == before and "fresh tar on the doorstep. " + NONE in event, event)
ws.enter("watch_tower")
st = store.load_world_state()
th = next(t for t in st["threads"] if t["id"] == "th912")
k = next(i for i, a in enumerate(th["parts"]) if a.get("kind") == "evidence" and a.get("holder") == "watch_tower")
situation_parts.keep_changes(ws, st, th, {"kind": "search", "by": ws.acting, "place": "watch_tower"},
                             [{"n": 1, "part": k + 1, "who": 0, "becomes": "found", "because": "skill", "needs": []}])
store.save_world_state(st)
purse = lying("watch_tower", "oilskin purse")
row = next((x for x in ledger.this_turn() if purse and x.get("ref") == purse[0].ref), None)
clue = th["clues"][th["parts"][k]["clue"]]
check("a ruling that finds a piece lying where the character stands lays the thing there, as a search does",
      clue["found"] and len(purse) == 1 and row is not None and row.get("of") == ws.acting
      and row.get("say") == f"The oilskin purse was found lying at {ws.world.places[ws.player.location].name}.", (clue, [e.name for e in objects.here(store, "watch_tower")], row))

# ---- (rule 8) the one write, run for a second character: the thing lies where that one stands, on their record
lay = getattr(matters, "found_here", None)
check("(the one function that writes a found thing)", lay is not None)
if lay is not None:
    elsewhere = next(p for p in sorted(world.places) if p not in (ws.player.location, "watch_tower", "guild_house")
                     and world.places[p].type != "road" and not world.places[p].danger)
    mine = [e.ref for e in objects.here(store, ws.player.location)]
    simlib.stood_beside(ws, "another", location=elsewhere)
    try:
        said = lay(ws, "another", "a brass compass", "Under the third plank.")
    finally:
        del ws.player_of
    theirs = [e for e in objects.here(store, elsewhere) if "brass compass" in e.name]
    row = next((x for x in ledger.this_turn() if theirs and x.get("ref") == theirs[0].ref), None)
    check("handed a second character's id, it lays the thing where that character stands, on their row, and nothing where the scene's own does",
          theirs and row and row.get("of") == "another" and [e.ref for e in objects.here(store, ws.player.location)] == mine
          and said == "The brass compass. Under the third plank.", (said, [e.name for e in objects.here(store, elsewhere)], row))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
