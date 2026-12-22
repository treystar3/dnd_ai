"""(f1002) Protocol 3's answer (engine/act.py shape3) and the contract behind it (llm/contracts.py ActRuling3) agree: nothing the game
cannot use gets through, and nothing the grammar can write is refused. The second half matters as much: the old path's own checks refused
7, 7 and 11 right rulings of the corpus. Answers are written from the schema itself for three staged scenes: an inn with things in the
hand and facts standing, the second character with nothing at all, and a square with a situation's parts.
Run: python tools/sim/leaves_grammar_1002_test.py"""
import itertools
import json
import random
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from core.models import Item
from engine import act, inventory, lasting, pulse, situation_parts, situations
from llm import gbnf
from llm.contracts import SituationParts

BESIDE = ["spends", "takes", "ends_at", "took"]                                   # (f1016) study 31's arm y5
ORDER = {("yes", "no"): ["reads", "doing", "sense", "requires", "needs", "works", *BESIDE, "standing", "lasting"],
         ("yes", "yes"): ["reads", "doing", "sense", "requires", "needs", "works", *BESIDE, "standing", "lasting", "leaves"],
         ("cost", "no"): ["reads", "doing", "sense", "requires", "stakes", "fail", "needs", "works", *BESIDE, "standing", "lasting"],
         ("cost", "yes"): ["reads", "doing", "sense", "requires", "stakes", "fail", "needs", "works", *BESIDE, "standing", "lasting", "leaves"],
         ("no", ""): ["reads", "doing", "sense", "answer", "requires", "instead"]}


def objects_in(schema):
    """Every object a schema can write, but a need and a situation's change, whose shapes are the old ones."""
    if schema.get("type") == "object":
        yield schema
        for k, v in schema["properties"].items():
            yield from () if k in ("needs", "changes") else objects_in(v)
    for x in [*schema.get("anyOf", ()), *([schema["items"]] if "items" in schema else [])]:
        yield from objects_in(x)


def shaped(S, ws):
    """The five shapes hold what they should, in the measured order, with nothing optional."""
    schema = act.shape3(ws, S).model_json_schema()
    wrong = [f"optional: {set(x['properties']) - set(x['required'])}" for x in objects_in(schema) if list(x["properties"]) != x["required"]]
    seen = {}
    for v in schema["anyOf"]:
        p = v["properties"]
        seen[p["sense"]["enum"][0], p["lasting"]["enum"][0] if "lasting" in p else ""] = p
        if ("leaves" in p) != (p.get("lasting", {}).get("enum") == ["yes"]):
            wrong.append("leaves offered when nothing lasts")
    for key, order in ORDER.items():
        want = [k for k in order if k != "standing" or S.facts] + (["changes"] if S.parts() and key[0] != "no" else [])
        if list(seen.get(key, {})) != want:
            wrong.append(f"{key}: {list(seen.get(key, {}))}")
        if key[0] != "no" and S.facts and list(seen[key]["standing"]["properties"]) != [c for c, _, _ in S.facts]:
            wrong.append(f"{key}: a fact with no word on it")
    return schema, seen, wrong


def answers(S, seen):
    """An answer for each shape and each value of each choice in it, the sentence naming what it says is left there."""
    def fill(s, **chosen):
        if "enum" in s:
            return s["enum"][0]
        if s["type"] == "string":
            return ("It is so. " * 40)[:max(s.get("minLength", 0), 1)].strip().ljust(s.get("minLength", 0), ".") if s.get("minLength") else ""
        if s["type"] == "integer":
            return s["minimum"]
        if s["type"] == "array":
            return [fill(s["items"]) for _ in range(s.get("minItems", 0))]
        return False if s["type"] == "boolean" else {k: chosen.get(k, fill(v)) for k, v in s["properties"].items()}
    names = {x.code: x.name for x in S.things}
    for (sense, lasts), p in seen.items():
        base = {k: fill(v) for k, v in p.items() if k != "leaves"}
        choices = [base] + [{**base, "doing": d} for d in p["doing"]["enum"]]
        for k in ("fail", "requires"):
            choices += [{**base, k: [x] if k == "requires" else x} for x in (p.get(k, {}).get("enum") or p.get(k, {}).get("items", {}).get("enum") or ())]
        if "stakes" in p:
            choices += [{**base, "stakes": {"check": c, "hard": h}} for c, h in itertools.product(*(p["stakes"]["properties"][k]["enum"] for k in ("check", "hard")))]
        if "standing" in p:
            codes = list(p["standing"]["properties"])
            choices += [{**base, "standing": dict(zip(codes, how))} for how in itertools.product(("unchanged", "gone"), repeat=len(codes))]
        for k in ("ends_at", "took"):
            choices += [{**base, k: x} for x in p.get(k, {}).get("enum", ())]
        for k in ("spends", "takes"):                            # (f1016) each code, and a small thing by its name
            kinds = p[k]["items"].get("anyOf") or [p[k]["items"]] if k in p else []
            choices += [{**base, k: [x]} for v in kinds for x in v.get("enum") or ([fill(v)] if v.get("minLength") else [])]
        for k in ("changes",):
            for v in p.get(k, {}).get("items", {}).get("anyOf", ()):
                choices += [{**base, k: [{**{f: fill(v["properties"][f]) for f in v["required"]}, "target": t, "becomes": b}]}
                            for t in v["properties"]["target"]["enum"] for b in v["properties"]["becomes"]["enum"]]
        if lasts != "yes":
            yield from choices
            continue
        kinds = p["leaves"]["items"].get("anyOf") or [p["leaves"]["items"]]
        some = [{**fill(v), "on": on, "what": f"This stands {n} times over."} for v in kinds if "which" not in v["properties"]
                for n, on in enumerate(v["properties"]["on"]["enum"])]
        some += [{**fill(v), "what": f"Here lies {names[c]}.", "which": [c]} for v in kinds if "which" in v["properties"]
                 for c in v["properties"]["which"]["items"]["enum"]]
        some += [{**some[0], "puts_there": x} for x in kinds[0]["properties"].get("puts_there", {}).get("enum", ())]
        some += [{**some[0], "what": "A coin lies here.", "coin": {"count": 1, "unit": x}}
                 for x in kinds[0]["properties"].get("coin", {"properties": {"unit": {"enum": ()}}})["properties"]["unit"]["enum"][:2]]
        some += [{**some[0], k: x} for k, x in (("blocks", True), ("secret", True), ("called", "Biscuit"), ("at", "by the hearth"))]
        yield from ({**c, "leaves": some[:1]} for c in choices)
        yield from ({**base, "leaves": [x]} for x in some)
        yield {**base, "leaves": some[:2]}


def accepted(S, ws) -> tuple[int, list]:
    """Each such answer taken by the contract, strictly, and by the engine's check."""
    schema, seen, wrong = shaped(S, ws)
    Shaped, known, n = act.shape3(ws, S), {**act.context(ws, S), "strict": True}, 0
    for a in answers(S, seen):
        n += 1
        try:
            r = Shaped.model_validate_json(json.dumps(a), context=known)
            v = act.validate(ws, ws.acting, S, r)
        except Exception as e:
            wrong.append(f"{type(e).__name__}: {str(e)[:200]} for {json.dumps(a)[:300]}")
            continue
        lacks = [x for x in a.get("requires", ())] or a["sense"] == "no" or a.get("stakes", {}).get("hard") == "beyond"
        if not v.ok and not lacks:
            wrong.append(f"refused ({v.why}): {json.dumps(a)[:300]}")
        if a.get("leaves") and a["doing"] == act.DOES and "gone" not in a.get("standing", {}).values() and len(r.leaves) != len(a["leaves"]):
            wrong.append(f"a leave lost: {json.dumps(a)[:300]}")
    return n, wrong


room = Room("leaves_grammar_1002")
ws = room.ws
with KEY():
    room.say("I bar the doors.", ruling(leaves=[leave("the double doors", "An ash quarterstaff bars the doors.", ["ash quarterstaff"], blocks=True)]))
    room.say("I carve my name.", ruling(leaves=[leave("the corner table", "The name Kest is carved into the table.")]))
    S = room.seen_by()
    schema, seen, wrong = shaped(S, ws)
    check("an answer the game cannot use gets through: a field left optional, out of its measured order, or offered where it means nothing", wrong == [], wrong)
    n, wrong = accepted(S, ws)
    check(f"what the grammar can write is refused by the contract or the check ({n} answers, with things and facts)", n > 100 and wrong == [], wrong[:5])

    # ---- a character with nothing, where nothing stands that they know
    guest = room.scenes[SECOND]
    c = room.character(SECOND)
    c.equipment, c.inventory, c.coins = {}, [], 0
    for f in room.facts():
        room.inside(lambda w: lasting.end(w, w.acting, f))
    bare = room.seen_by(SECOND)
    schema, seen, wrong = shaped(bare, guest)
    check("a character with nothing is offered something to leave, or a word on facts that do not stand", bare.things == [] and bare.facts == []
          and wrong == [] and "left there" not in json.dumps(schema) and '"standing"' not in json.dumps(schema), wrong)
    n, wrong = accepted(bare, guest)
    check(f"...and what it can write is refused ({n} answers)", n > 50 and wrong == [], wrong[:5])

    # ---- fourteen things and more, eight facts and more
    me = room.character()
    me.inventory = [Item(uid=f"D{i}", base="dagger", name=f"dagger of the {w} watch") for i, w in enumerate("first second third fourth fifth sixth seventh".split())] \
        + [inventory.make_good(g, 2) for g in list(inventory.GOODS)[:12]]
    for i in range(9):
        room.inside(lambda w: lasting.leave(w, w.acting, on=room.table.ref, at="", what=f"Mark number {i} is scratched into the table."))
    full = room.seen_by()
    grammar = gbnf.grammar(act.shape3(ws, full).model_json_schema())
    print(f"     the largest grammar: {len(grammar)} characters", file=sys.__stdout__)
    check("a full pack and many facts make a grammar that does not build, or a list with no end", len(full.things) == 15 and len(full.facts) == 8
          and full.things[-1].name == act.PURSE and "k8" in grammar and "i15" in grammar and len(grammar) < 45000, (len(full.things), len(full.facts), len(grammar)))
    check("...nor for a scene with nothing in it", bool(gbnf.grammar(schema)))

    # ---- what the contract alone holds back
    known, base = act.context(ws, S), {"reads": "The staff is slid through.", "doing": act.DOES, "sense": "yes", "works": "You slide it through the handles."}
    S = room.seen_by()
    known = act.context(ws, S)
    base["standing"] = {c: "unchanged" for c, _, _ in S.facts}
    staff = next(x.code for x in S.things)
    good = {"on": "here", "at": "", "what": f"{S.thing(staff).name} lies here.", "own_things": "left there", "which": [staff], "blocks": False, "secret": False, "called": ""}

    def taken(strict=True, **leaves_out):
        x = {**good, **leaves_out}
        try:
            return act.shape3(ws, S).model_validate({**base, "lasting": "yes", "leaves": [x]}, context={**known, "strict": strict})
        except ValueError:
            return None
    check("a code that is not theirs is taken, on or which", taken() is not None and taken(which=["i99"]) is None and taken(on="z9") is None
          and taken(strict=False, on="z9") is None)
    try:
        guessed = act.shape3(ws, S).model_validate({**base, "standing": {}, "lasting": "no"}, context=known)
    except ValueError:
        guessed = None
    check("a fact with no word on it is guessed at", guessed is None, guessed)
    dash = "The old dagger " + chr(0x2014) + " worn thin " + chr(0x2014) + " lies here."
    check("a dash or a code reaches what a player reads", taken(what="It lies on i2 here.") is None and taken(what=dash, own_things="none", which=[]) is None
          and taken(strict=False, what="It lies on i2 here.").leaves == [] and chr(0x2014) not in taken(strict=False, what=dash, own_things="none", which=[]).leaves[0].what
          and taken(strict=False, at="on k1").leaves[0].at == "")
    two = {**base, "lasting": "yes", "leaves": [good, {**good, "what": good["what"] + " Still."}]}
    r = act.shape3(ws, S).model_validate(two, context=known)
    same = {**good, "own_things": "none", "which": []}
    for more in ({"own_things": "left there", "which": [staff]}, {"coin": {"count": 1, "unit": "silver"}, "what": "A coin lies here."}):
        pair = {**base, "lasting": "yes", "leaves": [{**same, "what": more.get("what", good["what"])}, {**same, **more}]}
        try:
            sent = act.shape3(ws, S).model_validate(pair, context={**known, "strict": True})
        except ValueError as e:
            sent = str(e)
        loose = act.shape3(ws, S).model_validate(pair, context=known)
        check("a second entry with the first's words is dropped without a word", "say each thing once" in str(sent) and len(loose.leaves) == 1, sent)
    check("one thing is left in two places", [x.which for x in r.leaves] == [[staff], []], r.leaves)

    # ---- a situation's parts keep their own words, and only there
    with ws.operation("test", "looters") as op:
        st = room.store.load_world_state() or {}
        for k, v in pulse.empty_state(ws.minutes).items():
            st.setdefault(k, v)
        town = pulse.town_of(ws.world, room.place)
        th = {"id": "th1002", "title": "Looting", "tier": "rare", "place": town, "times": [ws.minutes, ws.minutes + 9 * 1440], "status": "active",
              "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "Looters.", "effects": []}], "kind": "unrest",
              "groups": ["everyone"], "fallout": {"description": "", "effects": []}}
        st.setdefault("threads", []).append(th)
        prop = {"people": [], "conditions": [{"on": room.place, "kind": "danger", "label": "looters at the inn", "by": "the looting band", "by_kind": "group"}]}
        parts, _ = situations.check(SituationParts.model_validate(prop), room.store, ws.world, "rare", random.Random(6), town=town, ways=False,
                                    now=ws.minutes, players=(ws.acting,))
        situation_parts.register(room.store, ws.world, st, th, parts, ws.minutes, catalog=ws.catalog, ways=False)
        room.store.save_world_state(st)
    assert op.state == "committed", op.failure
    check("the change words are asked for where no situation is", "CHANGES:" not in act.request(ws, ws.acting, S, "x", "x") and "BECOMES" not in
          act.request(ws, ws.acting, S, "x", "x") and "carries" not in act.request(ws, ws.acting, S, "x", "x"))
    S = room.seen_by()
    schema, seen, wrong = shaped(S, ws)
    on = {t for v in seen["yes", "no"]["changes"]["items"]["anyOf"] for t in v["properties"]["target"]["enum"]} if S.parts() else set()
    check("...or not where one is, or on anything but its parts", S.parts() and on and on <= set(S.parts()) and wrong == []
          and "CHANGES:" in act.request(ws, ws.acting, S, "x", "x") and not set(S.anchors()) & set(S.parts()), (S.parts(), on, wrong))
    room.character().inventory = room.character().inventory[:2]
    for f in room.facts()[1:]:
        room.inside(lambda w: lasting.end(w, w.acting, f))
    S = room.seen_by()
    n, wrong = accepted(S, ws)
    check(f"what the grammar can write there is refused ({n} answers)", S.parts() and n > 100 and wrong == [], wrong[:5])
    room.say("I shout at the looters.", ruling(changes=[]))
    check("...and the rule for them is not given", "CHANGES" in room.asked[0].system and room.asked[0].system.index("  standing:") < room.asked[0].system.index("  changes:")
          < room.asked[0].system.index("  fail:") and "changes:" not in act.SYSTEM3, room.asked[0].system[-900:])
finish()
