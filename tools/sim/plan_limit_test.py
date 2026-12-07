"""The plan keeps the deeds beyond the line's limit (f332), the scene tells
the player what was not done, and the refusal is logged. An improvisation's success makes something true in the world besides its mark
(improv.yaml changes): a barred way is closed for a while, a snare makes the wood a little safer, a broken thing is talked of."""
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from world.loader import load_world
from storage.campaign import CampaignStore, PlayerState
from scenes.world import WorldScene
from npc.traits import load_traits
from llm.contracts import ActionIntent, ActionPlan
from engine import candidates, features, pulse, refusals, world_improv
from storage import saves
from ui import console

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

# ---- the plan keeps what it set aside
limit = candidates.I["actions_per_line"]
within = [ActionIntent(kind="look", item=f"stone {i}") for i in range(limit)]
plan = ActionPlan(actions=[*within, ActionIntent(kind="move", destination="greywood", summary="go to the wood"),
                           ActionIntent(kind="pray", summary="pray")])
check("a plan keeps the allowed actions and sets the rest aside, in order", plan.actions == within and [a.summary for a in plan.dropped] == ["go to the wood", "pray"])
check("...and a plan at the limit keeps nothing aside", ActionPlan(actions=within).dropped == [])

saves.scratch("plan_limit_test")
world = load_world()
store = CampaignStore.open_or_create("plan_limit_test")
store.meta.seed = 5; store.save_meta()
char, _ = simlib.make_character("warrior", random.Random(2))
store.save_player(PlayerState(character=char, location="trading_square"))
ws = WorldScene(store, world, load_traits(), store.load_player())
ws.player.mentor["never"] = True                       # Maren's tutorial would stop to ask the player a question
ws.enter("trading_square")
store.save_world_state(pulse.empty_state(ws.minutes))
notes, narrated = [], []
console.put("note", lambda t, *a, **k: notes.append(t))
ws._narrate_now = lambda event, player_text="": narrated.append(event)

# ---- the scene tells the player
stub.a_ActionPlan = lambda u, k: {"actions": [*[a.model_dump(exclude_defaults=True) for a in within],
                                              {"kind": "search", "summary": "search the square for tracks"}]}
ws.audit_plan = lambda text, plan, raw_plan=None: plan
for k in ("look", "wait", "search"):
    setattr(ws, f"on_{k}", lambda intent, text: None)
refusals.SESSION.clear()
ws.handle("I look at each stone in turn and search the square for tracks")
check("the player is told what the line left undone", any("Left undone: search the square for tracks" in n for n in notes), notes[-2:])
check("...and it is logged as a refusal of its own kind", refusals.SESSION and refusals.SESSION[-1]["kind"] == "undone" and "search the square" in refusals.SESSION[-1]["why"], refusals.SESSION[-1:])
stub.a_ActionPlan = lambda u, k: {"actions": [{"kind": "look", "summary": "look around"}]}
notes.clear()
ws.handle("I look around")
check("...and nothing is said when a line fits", not any("Left undone:" in n for n in notes))

# ---- an improvisation's success makes something true
ws.enter("greywood")
t = ws.minutes
world_improv.land(ws, "rig a snare across the deer path", "success", effect="rig")
st = store.load_world_state()
mine = [e for e in st["effects"] if e.get("cause") == "improvised"]
check("a snare rigged in the wood makes it a little safer for a day", any(e["kind"] == "danger" and e["place"] == "greywood" and e["value"] == -10 and e["until"] == t + 1440 for e in mine), mine)
check("...and the place carries the mark", any(m.startswith("rigged: rig a snare") for m in store.load_place("greywood").marks))
ws.enter("trading_square")
t = ws.minutes
gate = features.register(ws, "trading_square", "the garden gate", "tunnel", "A narrow gate into the garden.", "known", "authored")
other = features.register(ws, "trading_square", "the east arch", "tunnel", "The arch at the east end.", "known", "authored")
told = world_improv.land(ws, "bar the garden gate with the cart", "success", effect="block", subject=gate)
saved_gate = store.load_entity(gate.ref)
check("the named gate is blocked for 90 minutes and the outcome names it",
      any(gate.name in s.lower() for s in told) and not features.open_now(saved_gate, t + 89)[0] and features.open_now(saved_gate, t + 90)[0], told)
check("the other opening and travel across the square remain open",
      features.open_now(store.load_entity(other.ref), t + 1)[0] and not pulse.closed_reason(store, "trading_square", t + 1)
      and not any("barred" in h for h in pulse.happenings_at(store, world, "trading_square", t + 1)))
world_improv.land(ws, "ring the alarm bell", "success", effect="signal")
st = store.load_world_state()
check("a signal is talked of", any("signal was raised" in n["text"] and n["origin"] == "trading_square" for n in st["news"]), st["news"][-1:])
world_improv.land(ws, "rig a tripwire", "partial", effect="rig")
st = store.load_world_state()
check("a partial in the square rigs nothing the wood would feel (no danger here), and spreads no word", not any(e["kind"] == "danger" and e["place"] == "trading_square" for e in st["effects"]) and not any("tripwire" in n["text"] for n in st["news"]))
check("the improv changes check clean", world_improv.problems() == [])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), bad if bad else "")
sys.exit(1 if bad else 0)
