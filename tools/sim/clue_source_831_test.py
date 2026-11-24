"""(f831) A clue held from hearsay is kept as heard, not as the holder's own knowledge. engine/matters.py hold() writes the row by which
a person holds a matter's clue (knows, held, about thread:<id>:<n>). Given no source, the row is kept from the holder themselves only
when the clue's own certainty is one a first hand memory carries (data/rules/memory.yaml), else with the engine's mark for words
overheard (engine/memory.py OVERHEARD); a clue with no certainty (a thread's own, the guild's, the road's) is the holder's own, and a
source the caller gives stands. Pinned through the real writers: a situation the pulse starts and a played turn gives its parts, and
one registered in another town with evidence at each certainty; a thread's own clue and a posting's; the road's; hold() writing once;
and, with recall.attributed on, the lead each clue's line carries in a reply's request.
Run: python tools/sim/clue_source_831_test.py"""
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console(("narrate", "say", "note", "ledger", "debug", "npc_says", "dialogue"))
from engine import matters, memory, pulse, retrieval, situation_parts, situations, stakes
from llm.contracts import SituationParts

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


FIRST = {memory.certainty(k) for k in memory.FIRST_HAND}            # the certainties a first hand memory carries, from the data
MARK = memory.OVERHEARD[0]                                           # the engine's mark for words overheard
CERTS = list(situations.S["lists"]["certainties"])
want_source = lambda cert: "self" if cert in FIRST else MARK
check("(the data: the situations' certainties hold one a first hand memory carries and two it does not)",
      len([c for c in CERTS if c in FIRST]) == 1 and len([c for c in CERTS if c not in FIRST]) == 2, (CERTS, FIRST))

pulse.P["eventful_chance"] = 0.0                                    # the world starts nothing of its own while the test runs
pulse.P["engine_roll"]["chance"] = 0.0
pulse.P["engine_roll"]["quiet_hours"] = 10 ** 6
for tier in pulse.P["tiers"].values():
    tier["resolved_by_others"] = 0.0
g = simlib.campaign("clue_source_831", seed=7, location="trading_square")
ws = g.scene
ws.enter("trading_square")
store, world = g.store, ws.world


def thread_of(tid):
    return next(x for x in store.load_world_state()["threads"] if x["id"] == tid)


def row_of(nid, tid, i):
    return [r for r in memory.records(store, nid) if r["kind"] == "knows" and r["about"] == f"thread:{tid}:{i}"]


def rows_right(th):
    """Each clue a person holds from a piece of evidence, against the row the game wrote: (clue, wanted source, rows)."""
    out = []
    for i, c in enumerate(th.get("clues") or []):
        if c.get("certainty") and c.get("npc"):
            out.append((i, c, want_source(c["certainty"]), row_of(c["npc"], th["id"], i)))
    return out


def as_held(i, c, src, rows):
    return len(rows) == 1 and rows[0]["source"] == src and rows[0]["state"] == "held" and rows[0]["text"] == c["text"]


# ---------------------------------------------------------------- one: a situation the pulse starts, its parts given by a played turn
state = store.load_world_state() or {}
for k, v in pulse.empty_state(ws.minutes).items():
    state.setdefault(k, v)
ids = {x["id"] for x in state.get("threads", [])}
ok = pulse.start_thread(store, world, ws.catalog, state, ws.minutes, random.Random(5), tier="rare", place_id="trading_square", made_by="model")
store.save_world_state(state)
born = next((x for x in state["threads"] if x["id"] not in ids), None) if ok else None
check("(the pulse starts a rare situation at Parth)", born is not None)
ws.turn("I look around.")
th1 = thread_of(born["id"]) if born else {}
one = rows_right(th1)
check("(a played turn gives it its parts, as the game does, with a person holding hearsay evidence)",
      th1.get("parts") and any(c["certainty"] not in FIRST for _, c, _, _ in one), [(c.get("certainty"), c.get("npc")) for c in th1.get("clues", [])])
check("a clue held from evidence not sure is kept with the overheard mark, never from the holder themselves: kind knows, held, about the "
      "clue, in the clue's words", one and all(as_held(*x) for x in one), [(c["certainty"], src, rows) for _, c, src, rows in one])

# ---------------------------------------------------------------- two: a situation registered in another town, evidence at each certainty
TOWN = "riverhaven"
ws.player.location = TOWN
ws.enter(TOWN)
here = sorted((n for n in ws.present if n.role not in situations.S["never_roles"]), key=lambda n: n.id)
check("(Riverhaven's square holds four people to cast, none of them Parth's)", len(here) >= 4
      and not {n.id for n in here} & {c.get("npc") for c in th1.get("clues", [])}, [(n.id, n.role) for n in here])
SURE, SAY, RUMOUR, AIMED = here[0], here[1], here[2], here[3]
by_cert = {"sure": SURE, "they say": SAY, "hearsay": RUMOUR}
check("(the test's certainties are the data's)", set(by_cert) == set(CERTS), CERTS)
t0 = ws.minutes
KIND = next(k for k in ("economic", "mystery") if k != th1.get("kind"))          # a thread kind of the contract's, not the pulse one's
th2 = {"id": "th831", "title": "The barge tolls", "tier": "rare", "place": TOWN, "times": [t0, t0 + 4 * 1440], "status": "active", "made": t0,
       "clues": [], "paths": [], "stage": 0, "stages": [{"description": "The barge tolls doubled overnight.", "effects": []}], "kind": KIND,
       "groups": ["everyone"]}
st = store.load_world_state()
st["threads"].append(th2)
store.save_world_state(st)
acc, dropped = situations.check(SituationParts.model_validate({
    "people": [{"who": SURE.id, "stake": "harmed", "want": "safety"}, {"who": SAY.id, "stake": "knows", "want": "believed"},
               {"who": RUMOUR.id, "stake": "harmed", "want": "road_open"}, {"who": AIMED.id, "stake": "gains", "want": "coin"}],
    "evidence": [{"label": "a ledger with two sets of tolls", "holder": SURE.id, "points_to": AIMED.id, "certainty": "sure"},
                 {"label": "a bribe paid at the wharf", "holder": SAY.id, "points_to": AIMED.id, "certainty": "they say"},
                 {"label": "a night barge with no lamps", "holder": RUMOUR.id, "points_to": AIMED.id, "certainty": "hearsay"}]}),
    store, world, "rare", random.Random(7), town=TOWN, ways=True, now=t0, players=(ws.acting,))
st = store.load_world_state()
row = next(x for x in st["threads"] if x["id"] == "th831")
situation_parts.register(store, world, st, row, acc, t0, catalog=ws.catalog, ways=True)
store.save_world_state(st)
th2 = thread_of("th831")
two = rows_right(th2)
check("(every piece of evidence was kept, one at each certainty, each held by its own person)",
      not dropped and sorted(c["certainty"] for _, c, _, _ in two) == sorted(CERTS)
      and all(c["npc"] == by_cert[c["certainty"]].id for _, c, _, _ in two), (dropped, [(c.get("certainty"), c.get("npc")) for c in th2.get("clues", [])]))
check("(two situations of different kinds, with different holders, in different towns)", th1.get("kind") != th2.get("kind")
      and pulse.town_of(world, th1.get("place", "")) != pulse.town_of(world, th2["place"]), (th1.get("kind"), th2.get("kind")))
sure_rows = [x for x in two if x[1]["certainty"] in FIRST]
heard_rows = [x for x in two if x[1]["certainty"] not in FIRST]
check("a clue held from sure evidence is kept from the holder themselves: knows, held, about the clue, in its words",
      sure_rows and all(as_held(*x) and x[2] == "self" for x in sure_rows), [(c["certainty"], rows) for _, c, _, rows in sure_rows])
check("a clue held from 'they say' and from hearsay evidence is kept with the overheard mark: knows, held, about the clue, in its words",
      len(heard_rows) == 2 and all(as_held(*x) and x[2] == MARK for x in heard_rows), [(c["certainty"], rows) for _, c, _, rows in heard_rows])

# ---------------------------------------------------------------- a clue with no certainty: the holder's own, as before
parth = retrieval.people_in_town(store, world, pulse.town_of(world, "trading_square"))
OWN = parth[0]
th3 = {"id": "own831", "title": "The bell rope", "place": "trading_square", "status": "active", "opened": t0, "door": "",
       "clues": [{"text": "The bell rope was cut, not frayed.", "holder": OWN.id, "npc": "", "found": False}], "times": [t0, t0 + 1440]}
matters._bind_holders(store, world, th3)
r3 = row_of(OWN.id, "own831", 0)
check("a thread's own clue, with no certainty (engine/matters.py binding its holder), is kept from the holder themselves",
      len(r3) == 1 and r3[0]["source"] == "self" and r3[0]["state"] == "held" and r3[0]["text"] == th3["clues"][0]["text"], r3)
ISSUER = parth[1]
ws.player.location = "trading_square"
ws.enter("trading_square")
before = {x["id"] for x in store.load_world_state()["threads"]}
stakes._open_matter(ws, {"title": "Rats in the granary", "place": "trading_square", "issuer": ISSUER.id,
                         "more": {"clue": "The rats came in on the miller's own carts.", "reveal": "Gnawed sacks under the floor.",
                                  "truth": "The miller's carts carry them."}})
th4 = next((x for x in store.load_world_state()["threads"] if x["id"] not in before), None)
r4 = row_of(ISSUER.id, th4["id"], 0) if th4 else []
check("a posting's clue (engine/stakes.py, held by its issuer), with no certainty, is kept from the issuer themselves",
      th4 and len(r4) == 1 and r4[0]["source"] == "self" and r4[0]["state"] == "held", (th4 and th4.get("clues"), r4))

# ---------------------------------------------------------------- a source the caller gives stands
ws.player.location = TOWN
ws.enter(TOWN)
SURE_I = next(i for i, c, _, _ in sure_rows)
GUARD = next((n for n in ws.present if n.id not in {SURE.id, SAY.id, RUMOUR.id} and n.role != SURE.role and n.role not in situations.S["never_roles"]), None)
check("(the road's writer takes the matter's next clue, the sure one, to someone of another trade)",
      matters.next_clue(th2) == SURE_I and GUARD is not None, (matters.next_clue(th2), SURE_I, GUARD and GUARD.id))
if GUARD is not None:
    ws.hold_road_clue("th831", GUARD.role, GUARD.location)
r5 = row_of(GUARD.id, "th831", SURE_I) if GUARD else []
check("the road's explicit source stands: a sure clue in another's words is held as heard, never as their own",
      len(r5) == 1 and r5[0]["source"] == "heard" and r5[0]["text"] != th2["clues"][SURE_I]["text"], r5)
HEARD_I = next(i for i, c, _, _ in heard_rows if c["certainty"] == "hearsay")
matters.hold(store, th2, HEARD_I, AIMED.id, t0, source="self")
r6 = row_of(AIMED.id, "th831", HEARD_I)
check("...and so does a caller's 'self' on a hearsay clue", len(r6) == 1 and r6[0]["source"] == "self", r6)

# ---------------------------------------------------------------- written once
was = memory.records(store, RUMOUR.id)
matters.hold(store, th2, HEARD_I, RUMOUR.id, t0 + 30)
matters.hold(store, th2, HEARD_I, RUMOUR.id, t0 + 60, source="self")
check("hold() writes once: a second call, with or without a source, changes nothing", memory.records(store, RUMOUR.id) == was)

# ---------------------------------------------------------------- with the key on: the lead each clue's line carries in a reply's request
LEADS = memory.caps()["recall"]["leads"]
REQ = []
real = simlib.below()


def chat(**k):
    if k["format"].get("title") == "NPCReply":
        REQ.append(k["messages"][1]["content"])
    return real.chat(**k)


spy = simlib.stand_in(chat=chat)


def asked(person, words):
    """The request of the whole reply made to this person, in a played turn."""
    REQ.clear()
    stub.plan = [{"kind": "talk", "target": person.id, "speech": words}]
    try:
        ws.turn(f'I say to {person.name}, "{words}"')
    finally:
        stub.plan = None
    return next((x for x in REQ if f"YOU ARE: {person.name}," in x), "")


was_key = memory.override({"recall.attributed": True})
try:
    rumour_req = asked(RUMOUR, "What is the talk about the barges?")
    sure_req = asked(SURE, "What do you know of the tolls?")
finally:
    memory.override(was_key)
spy()
rumour_text = memory.render(th2["clues"][HEARD_I]["text"])
sure_text = memory.render(th2["clues"][SURE_I]["text"])
check("key on: the hearsay clue's line in the reply's request carries the lead for words heard from someone, never the first hand lead",
      f" ({LEADS['heard_someone']}): {rumour_text}" in rumour_req and f" ({LEADS['first_hand']}): {rumour_text}" not in rumour_req,
      [ln for ln in rumour_req.splitlines() if rumour_text[:20] in ln])
check("key on: the sure clue's line carries the first hand lead", f" ({LEADS['first_hand']}): {sure_text}" in sure_req,
      [ln for ln in sure_req.splitlines() if sure_text[:20] in ln])
check("the key is put back after", memory.overrides() == {} and memory.attributed() is False)
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
