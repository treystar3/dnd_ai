"""(f823) The act's dependencies hold through a partial result and across a situation, and a situation ruling's are checked as an act's
are (doc 42 row R2). An act's ruling lists changes, each naming in `needs` the earlier changes it cannot stand without. A partial
result keeps only a part's state: a kept change whose needs, followed through in order, reach a change that did not stand is refused
too, with its reason, and told as not happening. A change to a situation's part that rests on an earlier change outside that situation
(a thing broken, a part of the place changed, a person outside it moved) is weighed by the situation's own rule knowing that need held;
an outside change dropped still takes with it a situation change that needs it, and the other way round. A change resting on
"earlier" counts for no more than what its needs rest on, followed through, inside the situation or outside it: words alone (or coin)
never change the world, however many steps they pass through (the owner's rule, f547). A situation's own ruling
(JudgeVerdict) sends back a need of itself or of a later change, by the same check as the act's.
Run: python tools/sim/act_needs_823_test.py"""
import random
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 11)
simlib.install(stub)
simlib.quiet_console()
from engine import act, checks, features, objects, pulse, retrieval, situation_parts, situations, targets
from llm.contracts import ActRuling, JudgeVerdict, SituationParts

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


g = simlib.campaign("act_needs_823", seed=11, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
world = ws.world
town = pulse.town_of(world, "trading_square")
folk = retrieval.people_in_town(store, world, town)
told = []
ws.narrate = lambda event, text="": told.append(event)
with ws.operation("test", "set the scene") as op:
    kind = features.kinds_here(world.places["trading_square"])[0]
    PARTS = {nm: features.register(ws, "trading_square", nm, kind, "", "known", "authored")
             for nm in ("the mill sluice", "the bell rope", "the cistern hatch", "the tannery vat", "the signal brazier")}
    ladder = objects.make(store, "trading_square", "a pruning ladder", "", minute=ws.minutes)
    wagon = objects.make(store, "trading_square", "a hay wagon", "", minute=ws.minutes)
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
check("the scene is set", op.state == "committed")
HERE = [store.load_npc(p.id) for p in folk[:3]]        # two of the situation's people and one outside it, all here
stranger = folk[2]


def table():
    ws.present = list(HERE)
    return targets.targets_for(ws, ws.acting)


def code_of(ref):
    return next(t.code for t in table().rows if t.ref == ref)


def other(text):
    """A line the interpreter could not name, as play reaches it, in an operation of its own."""
    ws.present = list(HERE)
    with ws.operation("action:other", text) as op_:
        ws.on_other(types.SimpleNamespace(kind="other", summary=text), text)
    return op_


def lit(name):
    return set(features.now_of(store.load_entity(PARTS[name].ref), ws.minutes))


def not_happened(text):
    return text.split("WHAT DID NOT HAPPEN", 1)[1] if "WHAT DID NOT HAPPEN" in text else ""


# ---- A. a partial result keeps a part's state only as far as its needs still stand
checks.roll = lambda odds, rng=None, c=None: ("partial", 50)
stub.act_ruling = {"sense": "cost", "stakes": {"check": "persuasion", "hard": "fair"},
                   "changes": [{"target": code_of(stranger.id), "becomes": "grateful", "because": "words"},
                               {"target": code_of(PARTS["the mill sluice"].ref), "becomes": "state", "state": "fouled", "needs": [1]},
                               {"target": code_of(PARTS["the bell rope"].ref), "becomes": "state", "state": "marked"}]}
told.clear()
op = other("I talk the miller round so he lets me foul his sluice, and I chalk the bell rope on my way out.")
nots = not_happened(told[-1] if told else "")
check("A. on a partial, a part's state that needs a change refused for half working is refused too, never made",
      op.state == "committed" and "fouled" not in lit("the mill sluice"), (op.state, lit("the mill sluice")))
check("A. ...and the narrator is told it did not happen, as any refused change is", "state fouled" in nots, nots)
check("A. ...while a part's state that needs nothing stands", "marked" in lit("the bell rope") and "state marked" not in nots,
      (lit("the bell rope"), nots))

stub.act_ruling = {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"},
                   "changes": [{"target": code_of(ladder.ref), "becomes": "broken", "because": "force"},
                               {"target": code_of(PARTS["the cistern hatch"].ref), "becomes": "state", "state": "lit", "needs": [1]},
                               {"target": code_of(PARTS["the tannery vat"].ref), "becomes": "state", "state": "blocked", "needs": [2]},
                               {"target": code_of(PARTS["the signal brazier"].ref), "becomes": "state", "state": "lit"},
                               {"target": code_of(PARTS["the bell rope"].ref), "becomes": "state", "state": "fouled", "needs": [4]}]}
told.clear()
op = other("I snap the ladder for kindling, light the cistern hatch with it and wedge the vat shut, then fire the brazier and soot the rope.")
nots = not_happened(told[-1] if told else "")
check("A. a chain of two: a state resting on a state that rested on what was refused is refused, both of them",
      op.state == "committed" and "lit" not in lit("the cistern hatch") and "blocked" not in lit("the tannery vat")
      and "state lit" in nots and "state blocked" in nots, (op.state, lit("the cistern hatch"), lit("the tannery vat"), nots))
check("A. ...and a state resting on a state that stood stands with it", "lit" in lit("the signal brazier") and "fouled" in lit("the bell rope"),
      (lit("the signal brazier"), lit("the bell rope")))
check("A. ...the thing broken was refused as only half working", store.load_entity(ladder.ref).state == "here", store.load_entity(ladder.ref).state)

# ---- a situation in the square: one harmed, one set against the character, a piece of evidence lying here
with ws.operation("test", "a situation") as op:
    st = store.load_world_state() or {}
    th = {"id": "th823", "title": "The bad grain", "tier": "rare", "place": "trading_square", "times": [ws.minutes, ws.minutes + 9 * 1440],
          "status": "active", "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "Trouble.", "effects": []}],
          "kind": "politics", "groups": ["everyone"]}
    st.setdefault("threads", []).append(th)
    prop = {"people": [{"who": folk[0].id, "stake": "blocks", "want": "left_alone"}, {"who": folk[1].id, "stake": "harmed", "want": "safety"}],
            "evidence": [{"label": "a sack of spoiled grain", "holder": "trading_square", "points_to": folk[0].id, "certainty": "sure"}]}
    acc, _ = situations.check(SituationParts.model_validate(prop), store, world, "rare", random.Random(11), town=town, ways=False,
                              now=ws.minutes, players=(ws.acting,))
    situation_parts.register(store, world, st, th, acc, ws.minutes, catalog=ws.catalog, ways=False)
    for a in th["parts"]:
        if a.get("kind") == "person" and a.get("who") == folk[0].id:
            a.setdefault("willing", {})[ws.acting] = "firmly_opposed"
    store.save_world_state(st)
check("a situation is set", op.state == "committed")
T = table()
ctx = act.context(ws, T)
sit = next(t for t in T.rows if t.kind == "situation" and t.ref == "th823")
S_ = [t for t in T.rows if t.code.startswith(sit.code + ".")]
EV = next((t.code for t in S_ if t.kind == "evidence"), "")
HARMED = next((t.code for t in S_ if t.kind == "person" and t.who == folk[1].id), "")
BLOCKER = next((t.code for t in S_ if t.kind == "person" and t.who == folk[0].id), "")
OUT = next((t.code for t in T.rows if t.kind == "person" and t.ref == stranger.id), "")
check("(the situation's parts and one outside it are among the act's targets)", bool(EV and HARMED and BLOCKER and OUT), [t.code for t in T.rows])


def ruled(chk, changes):
    return ActRuling.model_validate({"sense": "cost", "stakes": {"check": chk, "hard": "fair"}, "changes": changes}, context=ctx)


def weigh(chk, changes):
    v = act.validate(ws, ws.acting, table(), ruled(chk, changes))
    return [c.n for c in v.ruling.changes], {c.n: w for c, w in v.dropped}


# ---- B. a need across the situation's edge is seen to hold
kept, why = weigh("strength", [{"target": code_of(wagon.ref), "becomes": "broken", "because": "force"},
                               {"target": EV, "becomes": "found", "because": "earlier", "needs": [1]}])
check("B. a thing broken outside the situation, and the evidence found under it resting on that: both stand", kept == [1, 2], (kept, why))
kept, why = weigh("dexterity", [{"target": code_of(PARTS["the mill sluice"].ref), "becomes": "state", "state": "opened"},
                                {"target": HARMED, "becomes": "safe", "because": "earlier", "needs": [1]}])
check("B. a part of the place changed, and one harmed made safe by it: both stand", kept == [1, 2], (kept, why))
kept, why = weigh("persuasion", [{"target": OUT, "becomes": "believes", "because": "words"},
                                 {"target": HARMED, "becomes": "open", "because": "earlier", "needs": [1]}])
check("B. a person outside the situation won over, and one in it open to the character because of it (a stance, which words may move): both"
      " stand", kept == [1, 2], (kept, why))
kept, why = weigh("intimidation", [{"target": OUT, "becomes": "afraid", "because": "force"},
                                   {"target": HARMED, "becomes": "safe", "because": "earlier", "needs": [1]}])
check("B. a person outside the situation driven off by force, and one harmed made safe by it: both stand, the outside need being force",
      kept == [1, 2], (kept, why))
kept, why = weigh("persuasion", [{"target": OUT, "becomes": "believes", "because": "words"},
                                 {"target": HARMED, "becomes": "open", "because": "earlier"}])
check("B. ...what 'earlier' accepts is not loosened: resting on an earlier change and naming none is still refused", kept == [1]
      and 2 in why, (kept, why))

th_now = pulse.thread_of(store.load_world_state(), "th823")
rows = [{"n": 3, "part": int(EV.split(".")[1]), "who": 0, "becomes": "found", "because": "earlier", "needs": [1], "hand": True, "about": 0}]
deed = {"kind": "acted", "by": ws.acting, "npc": "", "witnesses": sorted(n.id for n in HERE), "place": "trading_square", "coin": 0,
        "item": "", "count": 1, "degree": "", "words_only": False, "force_by_change": True}
k_none, d_none = situation_parts.ruled(store, th_now, deed, rows, world)
try:
    k_held, _ = situation_parts.ruled(store, th_now, deed, rows, world, held={1: {"n": 1, "because": "force", "needs": []}})
    k_own, d_own = situation_parts.ruled(store, th_now, deed, [{"n": 1, "part": int(BLOCKER.split(".")[1]), "who": 0, "becomes": "open",
                                                               "because": "words", "needs": [], "about": 0}] + rows, world, held={2: {"n": 2, "because": "force", "needs": []}})
except TypeError as e:                                 # a rule that cannot be told what held outside it
    k_held, k_own, d_own = repr(e), repr(e), []
check("B. the situation's own rule is the one place it lives: told an outside need held, it keeps the change; not told, it refuses it",
      not k_none and d_none and d_none[0][1] == situation_parts.S["reasons"]["rests_on"] and isinstance(k_held, list)
      and [c["n"] for c in k_held] == [3], (k_none, d_none, k_held))
check("B. ...and an outside need held never stands in for one inside it that was refused", k_own == []
      and {c["n"] for c, _ in d_own} == {1, 3}, (k_own, d_own))

# ---- B. the other direction: what did not hold still takes what needs it, either side of the edge
road = next(t.code for t in T.rows if t.kind == "road")
kept, why = weigh("strength", [{"target": road, "becomes": "access", "state": "closed"},
                               {"target": EV, "becomes": "found", "because": "earlier", "needs": [1]}])
check("B. an outside change dropped in the first pass takes the situation's change that needs it", kept == [] and "needs a change" in why.get(2, ""),
      (kept, why))
kept, why = weigh("intimidation", [{"target": OUT, "becomes": "afraid", "because": "force"},
                                   {"target": OUT, "becomes": "angry", "because": "force"},
                                   {"target": HARMED, "becomes": "safe", "because": "earlier", "needs": [2]}])
check("B. an outside change dropped at the last pass (one a person can be at once) takes the situation's change that needs it, for that reason",
      kept == [1] and "as well as" in why.get(2, "") and "needs a change that did not hold" in why.get(3, ""), (kept, why))
kept, why = weigh("persuasion", [{"target": BLOCKER, "becomes": "open", "because": "words"},
                                 {"target": code_of(wagon.ref), "becomes": "broken", "because": "earlier", "needs": [1]}])
check("B. a situation's change its rule refused takes the outside change that needs it", kept == [] and "needs a change" in why.get(2, ""),
      (kept, why))

# ---- B, round 2. a change resting on "earlier" counts for no more than what it rests on: words alone never change the world
WORDS = situation_parts.S["reasons"]["words_only"]
kept, why = weigh("persuasion", [{"target": OUT, "becomes": "believes", "because": "words"},
                                 {"target": HARMED, "becomes": "safe", "because": "earlier", "needs": [1]}])
check("B2. one outside talked round, and one harmed made safe resting on that alone: refused, words only", kept == [1]
      and why.get(2) == WORDS, (kept, why))
kept, why = weigh("persuasion", [{"target": BLOCKER, "becomes": "believes", "because": "words"},
                                 {"target": HARMED, "becomes": "safe", "because": "earlier", "needs": [1]}])
check("B2. ...the same resting on a person inside the situation talked round: refused, words only", kept == [1]
      and why.get(2) == WORDS, (kept, why))
kept, why = weigh("persuasion", [{"target": OUT, "becomes": "grateful", "because": "words"},
                                 {"target": EV, "becomes": "found", "because": "earlier", "needs": [1]}])
check("B2. evidence found resting on one outside made grateful by words: refused", kept == [1] and why.get(2) == WORDS, (kept, why))
kept, why = weigh("persuasion", [{"target": OUT, "becomes": "believes", "because": "words"},
                                 {"target": HARMED, "becomes": "open", "because": "earlier", "needs": [1]},
                                 {"target": EV, "becomes": "found", "because": "earlier", "needs": [2]}])
check("B2. a chain of two, words then a stance then the world: the stance stands, the world change is refused", kept == [1, 2]
      and why.get(3) == WORDS, (kept, why))
kept, why = weigh("dexterity", [{"target": code_of(wagon.ref), "becomes": "broken", "because": "skill"},
                                {"target": EV, "becomes": "found", "because": "earlier", "needs": [1]}])
check("B2. control: the wagon broken by a hand's work, and the evidence found under it, stand", kept == [1, 2], (kept, why))
kept, why = weigh("strength", [{"target": OUT, "becomes": "believes", "because": "words"},
                               {"target": code_of(wagon.ref), "becomes": "broken", "because": "force"},
                               {"target": EV, "becomes": "found", "because": "earlier", "needs": [1, 2]}])
check("B2. control: resting on words and on force together, the force carries it: all stand", kept == [1, 2, 3], (kept, why))
for claim, w in (("goods", "grateful"), ("evidence", "believes")):
    kept, why = weigh("persuasion", [{"target": OUT, "becomes": w, "because": claim},
                                     {"target": HARMED, "becomes": "safe", "because": "earlier", "needs": [1]}])
    check(f"B2. one outside {w} on the ruling's word '{claim}', which nothing in the act backs, and one harmed made safe on that: "
          "refused, words only", kept == [1] and why.get(2) == WORDS, (kept, why))
kept, why = weigh("intimidation", [{"target": OUT, "becomes": "afraid", "because": "force"},
                                   {"target": EV, "becomes": "found", "because": "earlier", "needs": [1]}])
check("B2. control: one outside frightened by force, and the evidence found on that, stand", kept == [1, 2], (kept, why))
row_ = lambda n, part, w, because, needs=(): {"n": n, "part": int(part.split(".")[1]), "who": 0, "becomes": w, "because": because,
                                             "needs": list(needs), "about": 0}
k_in, d_in = situation_parts.ruled(store, th_now, deed, [row_(1, BLOCKER, "believes", "words"), row_(2, HARMED, "safe", "earlier", [1])], world)
check("B2. a situation's own ruling, no act outside it (held empty): safe resting on a belief talked in is refused, words only",
      [c["n"] for c in k_in] == [1] and d_in and d_in[0][1] == WORDS, (k_in, d_in))
st = store.load_world_state()                          # (a model call is never inside an operation, f470: as situation_ruling_547 asks it)
th_r = pulse.thread_of(st, "th823")
stub.changes = [{"part": int(BLOCKER.split(".")[1]), "becomes": "believes", "because": "words"},
                {"part": int(HARMED.split(".")[1]), "becomes": "safe", "because": "earlier", "needs": [1]}]
_, k_rule, d_rule = situation_parts.rule(ws, st, th_r, dict(deed, kind="gift"))
stub.changes = None
check("B2. ...and through the model's ruling (rule), the same: one believes, no one is made safe", [c["n"] for c in k_rule] == [1]
      and [w for _, w in d_rule] == [WORDS] and th_r["parts"][int(HARMED.split(".")[1]) - 1].get("now") != "safe", (k_rule, d_rule))

# ---- B. in play: written through, the thing broken and the evidence found
checks.roll = lambda odds, rng=None, c=None: ("success", 1)
stub.act_ruling = {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"},
                   "changes": [{"target": code_of(wagon.ref), "becomes": "broken", "because": "force"},
                               {"target": EV, "becomes": "found", "because": "earlier", "needs": [1]}]}
op = other("I tip the hay wagon over and drag out the sack of grain hidden under its bed.")
th_now = pulse.thread_of(store.load_world_state(), "th823")
check("B. in play, both are written: the wagon broken, and the evidence found on the situation's record", op.state == "committed"
      and store.load_entity(wagon.ref).state == "broken" and th_now["parts"][int(EV.split(".")[1]) - 1].get("now") == "found",
      (op.state, store.load_entity(wagon.ref).state, th_now["parts"][int(EV.split(".")[1]) - 1].get("now")))

# ---- C. a situation's ruling: a need is an earlier change, checked as an act's is


def sent_back(fn):
    try:
        fn()
        return ""
    except ValueError as e:                            # the validator's own words, without pydantic's wrapping
        return str(e).split("Value error, ", 1)[-1].split(" [type=", 1)[0]


V = lambda changes: JudgeVerdict.model_validate({"verdict": "partial", "reason": "x", "changes": changes})
P = lambda **k: {"part": int(HARMED.split(".")[1]), "becomes": "grateful", "because": "earlier", **k}
k_self, d_self = situation_parts.ruled(store, th_now, deed, [{"n": 1, "part": int(HARMED.split(".")[1]), "who": 0, "becomes": "grateful",
                                                             "because": "earlier", "needs": [1], "about": 0}], world)
check("C. (what the engine makes of a change that needs itself: dropped as resting on a change not kept)",
      not k_self and d_self[0][1] == situation_parts.S["reasons"]["rests_on"], (k_self, d_self))
act_said = sent_back(lambda: ActRuling.model_validate({"sense": "cost", "changes": [{"target": OUT, "becomes": "grateful", "needs": [1]}]},
                                                      context=ctx))
for label, chs in (("of itself", [P(needs=[1])]), ("of a later change", [P(needs=[2]), P()]), ("of no change there is", [P(), P(needs=[5])]),
                   ("of none (0)", [P(), P(needs=[0])])):
    said = sent_back(lambda: V(chs))
    check(f"C. a situation's ruling with a need {label} is sent back, in the act's own words", said and said == act_said, (said, act_said))
ok_v = V([P(), P(needs=[1]), P(needs=[1, 2])])
check("C. ...a need of an earlier change is no fault", [(c.n, c.needs) for c in ok_v.changes] == [(1, []), (2, [1]), (3, [1, 2])],
      [(c.n, c.needs) for c in ok_v.changes])

g.close()
print("\nALL PASS" if not bad else f"\n{len(bad)} FAILED: {bad}")
sys.exit(1 if bad else 0)
