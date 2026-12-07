"""(f606) The act ruling's grammar, built for the call (docs/measure/2026-11-12_phase2_pod.md: three answers in five failed in the
corpus, a quarter of improvised acts found no ruling in play). Every one of the 77 answers cut off at the answer's limit was a loop in
`fail`, a free string; 28 named a change word that is none; 32 said no without saying what happens instead; some named a target in
words. The grammar the model writes against is now made for the scene: targets by code with only the change words that land on their
kind (never the situation itself), the fail, the check and the capabilities from their lists, a no that must say what happens instead,
and short free text. The engine's own checks stand behind it unchanged, so a ruling validates as it did.
Run: python tools/sim/act_grammar_606_test.py"""
import copy
import random
import sys
from unittest.mock import patch
sys.path.insert(0, ".")
import simlib
import config
stub = simlib.Stub("warrior", 6)
simlib.install(stub)
simlib.quiet_console()
from engine import act, checks, features, objects, pulse, retrieval, ruling, situation_parts, situations, targets
from llm import gbnf
from llm.contracts import ActRuling, PlaceEffect, SituationParts

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)


g = simlib.campaign("act_grammar_606", seed=6, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
world = ws.world
town = pulse.town_of(world, "trading_square")
ws.present = list(ws.present) or list(ws.residents[:2])
with ws.operation("test", "looters, and a barrel") as op:
    st = store.load_world_state() or {}
    for k, v in pulse.empty_state(ws.minutes).items():
        st.setdefault(k, v)
    th = {"id": "th606", "title": "Looting", "tier": "rare", "place": "trading_square", "times": [ws.minutes, ws.minutes + 9 * 1440],
          "status": "active", "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "Looters.", "effects": []}],
          "kind": "unrest", "groups": ["everyone"], "fallout": {"description": "", "effects": []}}
    st.setdefault("threads", []).append(th)
    prop = {"people": [{"who": ws.present[0].id, "stake": "harmed", "want": "safety"}],
            "conditions": [{"on": "trading_square", "kind": "danger", "label": "looters in the square", "by": "the looting band", "by_kind": "group"}]}
    acc, _ = situations.check(SituationParts.model_validate(prop), store, world, "rare", random.Random(6), town=town, ways=False,
                              now=ws.minutes, players=(ws.acting,))
    situation_parts.register(store, world, st, th, acc, ws.minutes, catalog=ws.catalog, ways=False)
    store.save_world_state(st)
    objects.make(store, "trading_square", "a barrel", minute=ws.minutes)
    features.register(ws, "trading_square", "the arch", "tunnel", "A passage into the yard.", "known", "authored")
assert op.state == "committed", op.state

T = targets.targets_for(ws, ws.acting)
with patch.object(config, "IMPROVISED_EFFECT_CHOICES", False):
    normal = act.shape(ws, T).model_json_schema()
with patch.object(config, "IMPROVISED_EFFECT_CHOICES", True):
    Shaped = act.shape(ws, T)
    with patch.object(act, "RULING_PROTOCOL", 1):
        legacy = act.shape(ws, T).model_json_schema()
s = Shaped.model_json_schema()
by_kind = {}
for t in T.rows:
    by_kind.setdefault(t.kind, []).append(t.code)
variants = s["anyOf"]
check("the grammar is the act ruling's (its title, so the stand-ins and the log name it), and llama.cpp's converter takes it",
      s.get("title") == "ActRuling" and bool(gbnf.grammar(s)), s.get("title"))

no = next(v for v in variants if v["properties"]["sense"].get("enum") == ["no"])
other = next(v for v in variants if v is not no)
check("a no must say what happens instead: its answer is required and never empty; yes and cost are the other shape",
      "answer" in no["required"] and no["properties"]["answer"].get("minLength") == 1
      and sorted(other["properties"]["sense"]["enum"]) == ["cost", "yes"], (no.get("required"), other["properties"]["sense"]))
props = other["properties"]
check("old recordings keep the entire normal grammar, even with the current preview switch on", legacy == normal)
# (c181) The one optional field is the entire difference, including required fields and the refusal branch.
plain = copy.deepcopy(s)
for branch in plain["anyOf"]:
    branch["properties"].pop("place_effect")
check("both normal branches match the preview exactly except for the scoped proposal",
      plain == normal and bool(gbnf.grammar(normal)))
preview = props["place_effect"]["anyOf"]
effect_schema = PlaceEffect.model_json_schema()
effect_schema["properties"]["target"] = {"enum": ["actor", "needed"] + [t.code for t in T.rows if t.kind in ("part", "object")]}
check("a successful ruling can propose an optional effect on a current physical target; a refusal can propose only null",
      preview == [effect_schema, {"type": "null"}] and no["properties"]["place_effect"] == {"type": "null"}
      and all("place_effect" not in branch["required"] for branch in variants))
check("the fail is one of FAIL, never free text (all 77 answers cut off were a loop there)", props["fail"].get("enum") == list(act.A["fails"]),
      props["fail"])
check("the check is one of CHECKS or an attribute, or none", props["stakes"]["properties"]["check"]["enum"]
      == [""] + sorted(checks.CHECKS) + list(ruling.ATTRS), props["stakes"])
check("what it requires is a capability, or a check or attribute (which the contract moves to the stakes): never a capability "
      "forced where the model meant a check (the corpus rerun: 'pass_through' to climb a ledge)",
      props["requires"]["items"]["enum"] == list(ruling.C) + sorted(checks.CHECKS) + list(ruling.ATTRS), props["requires"])
check("what it uses is named by code", set(props["uses"]["items"]["enum"]) == set(T.codes()), props["uses"])

changes = props["changes"]["items"]["anyOf"]
targets_in = {}
for v in changes:
    for c in v["properties"]["target"]["enum"]:
        targets_in.setdefault(c, []).extend(v["properties"]["becomes"]["enum"])
cond = next(t.code for t in T.rows if t.kind == "condition")
obj = next(t.code for t in T.rows if t.kind == "object")
check("a change names a target by code, with only the words that land on its kind: a condition is lifted, a thing broken or moved",
      sorted(targets_in.get(cond, [])) == sorted(w for w in targets.CH["changes"] if targets.lands_on(w, "condition"))
      and "lifted" in targets_in[cond]
      and "broken" in targets_in.get(obj, []) and "lifted" not in targets_in.get(obj, []), {cond: targets_in.get(cond), obj: targets_in.get(obj)})
check("...and never the situation itself, which no change lands on", not any(c in targets_in for c in by_kind.get("situation", [])),
      [c for c in by_kind.get("situation", []) if c in targets_in])
shape_of = lambda w: next(v for v in changes if w in v["properties"]["becomes"]["enum"])
person_codes = sorted(by_kind.get("person", []))
check("a change a person makes by their own doing names who: surrenders, flees, joins and warns require it, from the people here",
      all("who" in shape_of(w)["required"] and sorted(shape_of(w)["properties"]["who"]["enum"]) == person_codes
          for w in ("surrenders", "flees", "joins", "warns")), shape_of("surrenders"))
empty = lambda sch: sch in ({"enum": [""]}, {"type": "string", "maxLength": 0})
check("...a change the act makes needs no one (who stays empty), and a feeling never names who", empty(shape_of("afraid")["properties"]["who"])
      and "who" not in shape_of("afraid")["required"], shape_of("afraid"))
if by_kind.get("part"):
    check("a change of state names the state it gives, and an access change says open or closed",
          shape_of("state")["properties"]["state"]["enum"] == list(features.F["becomes"]) and "state" in shape_of("state")["required"]
          and shape_of("access")["properties"]["state"]["enum"] == list(targets.CH["changes"]["access"]["args"]), shape_of("access"))
fields = lambda model: set(model.model_fields)
asked = lambda model: set(model.model_json_schema()["properties"])   # (f625) less what the engine fills itself: a change's number
from llm.contracts import ActChange, Need, Stakes
check("the grammar asks for no field the contract lacks, and every field the contract has (a new field is never unwritable): a yes's "
      "or a cost's success and a no's answer each on its own branch (f609)",
      set(props) | set(no["properties"]) == fields(ActRuling) and set(props) ^ set(no["properties"]) == {"works", "answer"} and all(set(v["properties"]) == asked(ActChange) for v in changes)
      and set(props["needs"]["items"]["properties"]) == fields(Need) and set(props["stakes"]["properties"]) == fields(Stakes),
      (set(props) ^ fields(ActRuling), set(no["properties"]), [set(v["properties"]) ^ asked(ActChange) for v in changes][:1]))
check("...as many changes as act.yaml allows", props["changes"].get("maxItems") == int(act.A["most_changes"]), props["changes"])
check("free text is short: why, the answer, what to try instead, a change's label",
      props["why"].get("maxLength") and no["properties"]["answer"].get("maxLength") and props["instead"]["items"].get("maxLength")
      and all(v["properties"]["label"].get("maxLength") for v in changes), props["why"])

ctx = act.context(ws, T)
good = {"sense": "cost", "why": "a show of steel", "works": "The looters back off.", "stakes": {"check": "intimidation", "hard": "fair"}, "fail": "hurt",
        "changes": [{"target": cond, "becomes": "lifted", "because": "force"}]}
a, b = ActRuling.model_validate(good, context=ctx), Shaped.model_validate(good, context=ctx)
check("a ruling validates through the shaped contract exactly as through the act ruling's own", a.model_dump() == b.model_dump()
      and isinstance(b, ActRuling))
try:
    Shaped.model_validate({**good, "changes": [{"target": cond, "becomes": "cleared", "because": "force"}]}, context=ctx)
    stood = True
except ValueError:
    stood = False
check("...and the engine's checks stand behind the grammar: a word that is none is still refused", not stood)

def fits(x, sch) -> bool:
    """The grammar's subset, checked in Python: does this answer fit the shape the model writes against?"""
    if "anyOf" in sch:
        return any(fits(x, a) for a in sch["anyOf"])
    if "enum" in sch:
        return x in sch["enum"]
    t = sch.get("type")
    if t == "object":
        P = sch.get("properties", {})
        return isinstance(x, dict) and all(k in x for k in sch.get("required", [])) and all(k in P and fits(v, P[k]) for k, v in x.items())
    if t == "array":
        return isinstance(x, list) and len(x) <= sch.get("maxItems", 10 ** 6) and all(fits(i, sch.get("items", {})) for i in x)
    if t == "string":
        return isinstance(x, str) and sch.get("minLength", 0) <= len(x) <= sch.get("maxLength", 10 ** 6)
    if t == "integer":
        return isinstance(x, int)
    if t == "null":
        return x is None
    return True


who = person_codes[-1]
part = (by_kind.get("part") or [None])[0]
proposal = dict(effect="signal", target=obj, subject="a barrel", source="I beat a barrel.", eligibility="unconditional")
denied = dict(sense="no", answer="The barrel is out of reach.", requires=[])
check("a typed proposal fits only an enabled successful ruling with an offered target",
      fits({**good, "place_effect": proposal}, s) and not fits({**good, "place_effect": proposal}, normal)
      and not fits({**good, "place_effect": {**proposal, "target": cond}}, s)
      and fits({**denied, "place_effect": None}, s) and not fits({**denied, "place_effect": proposal}, s))
fair = [good,
        {"sense": "cost", "why": "steel", "works": "They give up.", "stakes": {"check": "strength", "hard": "fair"}, "fail": "hurt",
         "changes": [{"target": who, "becomes": "surrenders", "who": who, "because": "force"}]},
        {"sense": "no", "why": "no power for it", "answer": "The looters laugh as nothing happens.", "fail": "hurt", "requires": []},
        {"sense": "yes", "why": "simply done", "works": "It is moved.", "uses": [obj], "fail": "noticed", "changes": [{"target": obj, "becomes": "moved",
                                                                                           "because": "skill"}]}]
if part:
    fair.append({"sense": "cost", "why": "a bar", "works": "It is barred.", "fail": "hurt", "changes": [{"target": part, "becomes": "state",
                                                                             "state": next(iter(features.F["becomes"])), "because": "skill"}]})
climb = {"sense": "cost", "why": "wet rock", "works": "You reach the ledge.", "requires": ["dexterity"], "fail": "hurt"}
moved = Shaped.model_validate(climb, context=ctx)
check("a climb that names its check under requires fits the grammar, and the check moves to the stakes with nothing required",
      fits(climb, s) and moved.requires == [] and moved.stakes.check == "dexterity", (fits(climb, s), moved.requires, moved.stakes))
check("fair rulings fit the grammar: a lifted danger, a surrender by the one who surrenders, a no that answers, a thing moved, a state",
      all(fits(x, s) for x in fair), [x for x in fair if not fits(x, s)])
unfair = [{**good, "fail": "time_lost, noise, noticed, hurt"},
          {**good, "changes": [{"target": cond, "becomes": "cleared", "because": "force"}]},
          {**good, "changes": [{"target": by_kind["situation"][0], "becomes": "safe"}]},
          {**good, "changes": [{"target": who, "becomes": "surrenders", "because": "force"}]},
          {"sense": "no", "why": "no", "fail": "hurt"}]
check("...and the pod's failures cannot be written: a listed fail, an invented word, the situation itself, a surrender with no one "
      "surrendering, a no with no answer", not any(fits(x, s) for x in unfair), [x for x in unfair if fits(x, s)])

seen = []
from llm import gateway
orig = gateway.generate
def spy(task, system, user, schema, *a, **k):
    seen.append(schema)
    return orig(task, system, user, schema, *a, **k)
gateway.generate = spy
try:
    stub.act_ruling = good
    with patch.object(config, "IMPROVISED_EFFECT_CHOICES", True):
        r = act.ask(ws, ws.acting, T, "drive off the looters", "I drive the looters off.")
finally:
    gateway.generate = orig
check("the act's own call asks with the shaped grammar", seen and seen[-1].model_json_schema() == s and r is not None
      and r.changes and r.changes[0].becomes == "lifted", (seen, r))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
