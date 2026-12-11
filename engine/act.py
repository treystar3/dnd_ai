"""(f594) An act a character tries, ruled on by the dungeon master and kept (docs/design/02 sections 3, 5 and 8; data/rules/act.yaml).

One call gives the ruling and what the act changes if it works (llm/contracts.py ActRuling), the targets named by their codes
(engine/targets.py) and the changes from the closed list (data/rules/changes.yaml). It is asked before the transaction
(data/rules/budget.yaml asked_outside). The engine then checks it, reading only (validate): what the character can do, that each thing
it relies on is there, and each change in order as one chain, a situation's parts by the situation ruling's own rules
(engine/situation_parts.py ruled). A ruling is kept per character (the save's `act_rulings` row) with what it read, a no among them:
the same act at the same place and time of day, the targets it named and the things lying here in the same state, and the character able
to do the same, is ruled the same with no call (the reuse rule).
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from core import yamlio
import config

A = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "act.yaml").read_text(encoding="utf-8"))
_STOP = set(A.get("filler") or ())
EARLIER_KINDS = ("refused", "failed")           # (f839) the rows of a step not done that the ruling is told of and never makes
RULING_PROTOCOL = 2  # (c181) A recording retains the request contract its model actually saw.


SYSTEM = """You are the dungeon master of a fantasy role-playing game. A player has said what their character tries. You rule on it the
way a good dungeon master does at the table: if it makes sense here, for this character, in this world, the world makes room for it; if
not, it does not happen. And you say what it changes if it works.

Rule with:
  sense:    "yes"  - it makes sense and they can simply do it with what they have (walk on, call out, look closely, sit down).
            "cost" - it makes sense, but it takes time, effort or skill, or carries a risk (climbing, digging, swimming, sneaking).
            "no"   - it does not make sense in this world or for this character: impossible for anyone (summoning a dragon from
                     nothing, conjuring gold, making the sun set), or it needs a power they do not have.
  why:      one short line, in the world's terms.
  uses:     the codes from TARGETS the act relies on, if any: the thing to hide behind, the rope to climb, the person spoken to.
  needs:    what the world must hold for it that is NOT in TARGETS: a part of the place (kind "feature"), a person (kind "person", with
            a role from ROLES when one fits), a thing (kind "thing": a loose rock, a fallen branch), or a way (kind "way": a passage
            onward). A thing the act uses is named too, carried or not: one of the KIT (<KIT>) by its own name, and the game
            looks in the pack; any other small thing (a stick of charcoal, a scrap of cloth) with where it comes from (from the cold
            hearth). Only what it cannot happen without; at most two; never treasure, magic items or creatures to fight. Each: name
            (short), what (one sentence of what it is), where (where it is from the player).
  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. Most attempts need none.
  stakes:   check - one of CHECKS, or an attribute, when chance decides it; hard - easy, fair, hard, or beyond: past anything someone
            with what they have could do, however they try (it then does not happen). Leave empty for a plain yes.
  changes:  what the act, if it works, makes lastingly different, each on one target by its code from TARGETS, named from CHANGES and
            only on the kinds that change lands on: a door barred (state, on a part), a road closed (access), a rope broken (on a
            thing), a frightened clerk (afraid, on a person), a situation's guard won over (open, on its part). needs: the earlier
            changes it cannot stand without, each by its place in the list (1 for the first); because: what it rests on (words,
            coin, goods, force, evidence, earlier, skill). Most acts change nothing that lasts; leave it empty then. Whether a
            situation is over is never yours to say.
  fail:     what a failure costs, one of FAIL.
  works:    for a yes or a cost: what it comes to if it works, second person, as it would be seen. Only what someone with what they have
            could bring about here, however much the words claim: a claim is heard, not granted; a speech is made, not obeyed.
  answer:   for a no only: what happens instead, in the world, second person, as it would be seen.
  instead:  for a no only: one or two things they could try that would make sense.
Respond only with JSON matching the schema."""


def _kit_names() -> str:
    """(f706) The kit an act leans on that a character carries (act.yaml carried_goods), in the goods' own names."""
    from engine import inventory as inv
    return ", ".join(inv.GOODS[g].name for g in A.get("carried_goods") or () if g in inv.GOODS)


# (f894) With act.yaml held_codes on: a thing the character has is named by its code in uses, never a need.
SYSTEM_HELD = SYSTEM.replace(
    "the rope to climb, the person spoken to.\n",
    "the rope to climb, the person spoken to, a thing\n            they wear, carry or keep: by its code.\n").replace(
    "A thing the act uses is named too, carried or not: one of the KIT (<KIT>) by its own name, and the game\n            looks in the pack;",
    "A thing they have is never a need: name its code in uses. One of the KIT (<KIT>) they do not have, by its own\n"
    "            name, and the game looks for it;").replace("<KIT>", _kit_names())
SYSTEM = SYSTEM.replace("<KIT>", _kit_names())
# (f895) With act.yaml own_claims on as well: a thing they say they have on them that TARGETS do not show is a need of kind "own".
SYSTEM_OWN = SYSTEM_HELD.replace(
    f"One of the KIT ({_kit_names()}) they do not have, by its own\n            name, and the game looks for it;",
    f"A thing they say they have on them that TARGETS do not\n            show is a need of kind \"own\", by its own name, and the game "
    f"looks for it (one of the KIT ({_kit_names()}) among them);")


# ---------- the request

def request(ws, actor_id: str, T, words: str, text: str, *, scoped=False) -> str:
    from engine import checks, features, inventory, ruling, targets
    mine = ws.player_of(actor_id)
    c, place = mine.character, ws.world.places[mine.location]
    gear = ", ".join(i.name for i in c.equipment.values())[:200] or "nothing"
    pack = ", ".join(inventory.label(i) for i in c.inventory[:int(A["held_pack_most"])]) or "nothing"
    carries = "" if any(t.kind == "held" for t in T.rows) else f"carries {gear}; in the pack {pack}; "   # (f894) h rows say it
    abilities = ", ".join(a.name for a in c.actives[:12]) or "none"
    caps = "\n".join(f"  {k}: {v['about']}" for k, v in ruling.C.items())
    have = ", ".join(sorted(means(ws, actor_id))) or "none"
    changes = "\n".join(f"  {k}: on {', '.join(v['lands_on'])}" + (f" ({v['about']})" if v.get("about") else "")
                        for k in targets.offered(T) for v in (targets.CH["changes"][k],))   # (f897) a mark only with both keys and an h row
    history = ""
    if not scoped:
        last = ws.recent_narration[-1] if ws.recent_narration else "(none)"
        history = f"THE LAST PASSAGE: {last}\n" + earlier_block(ws, actor_id) + "\n"
    return (f"PLACE: {place.name} ({place.type}{', ' + place.biome if place.biome else ''}{', dangerous' if place.danger else ''})\n"
            "TARGETS (what the act can name, by code):\n" + ("\n".join(f"  {x}" for x in T.lines()) or "  (none)") + "\n"
            f"THE CHARACTER: level {c.level} {c.custom_class or c.archetype.value}; {carries}abilities {abilities}\n"
            f"WHAT THEY CAN DO BEYOND THE ORDINARY: {have}\n"
            f"CAPABILITIES:\n{caps}\n"
            f"CHECKS: {', '.join(sorted(checks.CHECKS))}, or an attribute ({', '.join(ruling.ATTRS)})\n"
            f"CHANGES:\n{changes}\n"
            f"BECOMES (a part's state): {', '.join(features.F['becomes'])}\n"
            f"FAIL: {', '.join(A['fails'])}\n"
            f"ROLES: {', '.join(ws.world.invented_roles())}\n"
            f"{history}THE PLAYER TRIES: {words}\nTHEIR WORDS: \"{text}\"")


def earlier(ws, actor_id: str) -> list[dict]:
    """(f839) The steps of this character's line so far that the game refused or that failed (the turn's record, engine/ledger.py),
    each with what it was after: `things` (names), `names` (a person's own name, as the character knows it), `looks` (a person known
    by look or trade), and `told`, False when any of it could not be named as the character knows it (an id is never a model's)."""
    from engine import ledger
    out = []
    for r in ledger.this_turn():
        if r.get("kind") not in EARLIER_KINDS or r.get("of") != actor_id or r.get("proposed"):
            continue                                 # (f878) a sale waiting on its card did not fail: its goods are still held
        after = r.get("after") or {}
        row = {"row": r, "things": [], "names": [], "looks": [], "told": True}
        for k in ("item", "ware"):
            x = after.get(k) or ""
            if x:
                row["things"].append(x.replace("_", " "))
                row["told"] = row["told"] and not re.search(r"[_:]", x)
        t = after.get("target") or ""
        if t:
            n = next((p for p in ws.present if p.id == t), None)
            n = n if n is not None or not ws.store.npc_exists(t) else ws.store.load_npc(t)
            if n is not None:
                label = n.label(actor_id)
                row["names" if label == n.name else "looks"].append(label)
                row["looks"] += [n.epithet] if n.epithet and n.epithet != label else []
            else:                                    # words or an id the game cannot name: the guard's, never the request's
                row["things"].append(t.replace("_", " "))
                row["looks"].append(t.replace("_", " "))
                row["told"] = False
        out.append(row)
    return out


def earlier_block(ws, actor_id: str) -> str:
    """(f839) The request's rows of the line's earlier steps not done, under their heading (act.yaml earlier); '' when none, so a line
    with none asks what it asked before. A row whose thing or person cannot be named as the character knows it is left out."""
    rows = [x for x in earlier(ws, actor_id) if x["told"]]
    if not rows:
        return ""
    E = A["earlier"]
    out = []
    for x in rows:
        r = x["row"]
        what = r.get("what") if r.get("what") and not re.search(r"[_:]", r["what"]) else (r.get("step") or "a step").replace("_", " ")
        named = [w for w in dict.fromkeys(x["things"] or x["names"] or x["looks"]) if w.lower() not in what.lower()]
        out.append(f"  {what}" + (f" ({', '.join(named)})" if named else "") + f": {E[r['kind']]}")
    return E["heading"] + "\n" + "\n".join(out) + "\n"


def means(ws, actor_id: str) -> set[str]:
    """What this character can do beyond the ordinary (engine/ruling.py means_of)."""
    from engine import ruling
    return ruling.means_of(ws, actor_id)


def own_body(ws, actor_id: str):
    """(f623) This character's body, as the body's table reads it."""
    from engine import body
    return body.of_character(ws.player_of(actor_id).character)


def need_kinds(T) -> list[str] | None:
    """(f895) The need kinds a ruling on these targets is offered: with act.yaml own_claims on and TARGETS holding an h row (as the held
    instructions are chosen, f894 A5), today's four and "own" (llm/contracts.py ActNeed); else None, today's four, so c209's scoped
    scene and the key off are asked as before."""
    from llm.contracts import ActNeed
    if A.get("own_claims") and any(t.kind == "held" for t in T.rows):
        return list(ActNeed.model_fields["kind"].annotation.__args__)
    return None


def context(ws, T) -> dict:
    from engine import checks, ruling, targets
    out = {"capabilities": list(ruling.C), "checks": sorted(checks.CHECKS) + list(ruling.ATTRS), "roles": ws.world.invented_roles(),
           "changes": targets.offered(T), "codes": T.codes(), "most": int(A["most_changes"]), "fails": list(A["fails"])}   # (f897)
    kinds = need_kinds(T)
    if kinds:
        out["need_kinds"] = kinds                    # (f895) "own" only where it is offered; no entry, today's four
    return out


def shape(ws, T, *, condition=""):
    """(f606) The act ruling's contract for this call: it validates as ActRuling does, and the grammar the model writes against is made
    for the scene, so a ruling can only be written in words the engine takes: targets by code, each with only the change words that land
    on its kind (never a situation itself), who acts where a change needs it, the state a change of state or of access gives, the fail,
    the check and the capabilities from their lists, a no that says what happens instead, and short free text."""
    import copy
    from engine import checks, features, ruling, situation_parts, targets
    from llm.contracts import NEED_KINDS, ActRuling
    L = A["grammar"]
    defs = ActRuling.model_json_schema()["$defs"]
    actor = {w: r.get("actor") for w, r in situation_parts.S["rulings"]["changes"].items()}
    kinds: dict[str, list[str]] = {}
    for t in T.rows:
        kinds.setdefault(t.kind, []).append(t.code)
    codes = T.codes()
    beside = [c for c in codes if T.kind_of(c) != "situation"]
    people = kinds.get("person", [])
    enum = lambda xs, empty=True: {"enum": ([""] if empty else []) + list(xs)} if xs else {"type": "string", "maxLength": 0}
    text = lambda n: {"type": "string", "maxLength": int(L[n])}
    states = {"state": list(features.F["becomes"]), "access": list(targets.CH["changes"]["access"]["args"])}

    def variant(cs: list[str], group: list[str], how: str) -> dict:
        """One shape of change: these targets, these words, and what the words need (who acts; the state given)."""
        need = ["target", "becomes", "because"]                # (f613) what it rests on, never left to a default
        props = {"target": {"enum": cs}, "becomes": {"enum": group}, "to": enum(kinds.get("part", [])),   # (f625) no number: the engine counts them
                 "about": enum(beside), "because": {"enum": defs["ActChange"]["properties"]["because"]["enum"]},
                 "needs": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": int(A["most_changes"])},
                           "maxItems": int(A["most_changes"])}, "label": text("label")}
        if how in ("self", "person"):
            props["who"], need = enum(people, empty=False), need + ["who"]      # done by a person of the situation: who, by name
        else:
            props["who"] = enum([] if how == "act" else people)
        if how in states:
            props["state"], need = enum(states[how], empty=False), need + ["state"]
        else:
            props["state"] = enum([])                                        # no state for a change that gives none
        return {"type": "object", "required": need, "properties": props}

    changes = []
    for kind, cs in kinds.items():
        if kind == "situation":
            continue
        groups: dict[str, list[str]] = {}
        for w in targets.CH["changes"]:
            if targets.lands_on(w, kind):
                how = w if w in states else ("person" if actor.get(w) == "person" else actor.get(w) or "either")
                groups.setdefault(how if how in ("self", "person", "act", *states) else "either", []).append(w)
        changes += [variant(cs, group, how) for how, group in groups.items() if not (how in ("self", "person") and not people)]
    offered = need_kinds(T) or NEED_KINDS                        # (f895) "own" only where it is offered
    need = {"type": "object", "required": ["kind", "name"], "properties": {
        "kind": {"enum": [k for k in defs["ActNeed"]["properties"]["kind"]["enum"] if k in offered]}, "name": text("need_name"),
        "what": text("need_what"), "where": text("need_where"), "role": enum(ws.world.invented_roles())}}
    common = {
        "why": text("why"),
        "uses": {"type": "array", "items": enum(codes, empty=False), "maxItems": int(L["uses"])} if codes else {"type": "array", "maxItems": 0},
        "needs": {"type": "array", "items": need, "maxItems": int(L["needs"])},
        "requires": {"type": "array", "items": {"enum": list(ruling.C) + sorted(checks.CHECKS) + list(ruling.ATTRS)},   # a check named
                     "maxItems": int(L["requires"])},                                        # here moves to the stakes, as the contract has it
        "stakes": {"type": "object", "properties": {"check": {"enum": [""] + sorted(checks.CHECKS) + list(ruling.ATTRS)},
                                                    "hard": {"enum": defs["ActStakes"]["properties"]["hard"]["enum"]}}},
        "fail": {"enum": list(A["fails"])},
        "instead": {"type": "array", "items": text("instead"), "maxItems": int(L["instead_items"])}}
    acts = {"type": "array", "items": {"anyOf": changes} if changes else {"type": "object"},
            "maxItems": int(A["most_changes"]) if changes else 0}
    yes = {"type": "object", "required": ["sense", "works"], "properties": {"sense": {"enum": ["yes", "cost"]}, **common, "changes": acts,
                                                                            "works": {**text("works"), "minLength": 1}}}   # (f609)
    no = {"type": "object", "required": ["sense", "answer", "requires"], "properties": {       # (f618) a no says what power it wants, if any
        "sense": {"enum": ["no"]}, **common, "changes": {"type": "array", "maxItems": 0}, "answer": {**text("answer"), "minLength": 1}}}
    if RULING_PROTOCOL >= 2 and config.IMPROVISED_EFFECT_CHOICES:
        from llm.contracts import PlaceEffect
        addendum = PlaceEffect.model_json_schema()
        addendum["properties"]["target"] = {"enum": ["actor", "needed"] + [t.code for t in T.rows if t.kind in ("part", "object")]}
        yes["properties"]["place_effect"] = {"anyOf": [addendum, {"type": "null"}]}
        no["properties"]["place_effect"] = {"type": "null"}
    schema = {"title": "ActRuling", "anyOf": [yes, no]}
    if condition:
        # (c210) Relief is its own answer, carrying only what a removal may, so the grammar cannot write one the engine must refuse.
        relief = {"type": "object", "required": ["sense", "remove_condition", "stakes"], "properties": {
            "sense": {"enum": ["cost"]}, "remove_condition": {"enum": [condition]},
            "stakes": {"type": "object", "required": ["check"], "properties": {
                "check": {"enum": sorted(checks.CHECKS) + list(ruling.ATTRS)}, "hard": common["stakes"]["properties"]["hard"]}},
            "fail": common["fail"], "uses": common["uses"], "why": common["why"], "works": yes["properties"]["works"],
            "changes": {"type": "array", "maxItems": 0}, "needs": {"type": "array", "maxItems": 0}}}
        schema["anyOf"].append(relief)

    from llm.contracts import OvercomeRuling
    parent = OvercomeRuling if condition else ActRuling

    class Shaped(parent):
        @classmethod
        def model_json_schema(cls, *a, **k) -> dict:
            return copy.deepcopy(schema)
    Shaped.__name__ = Shaped.__qualname__ = "ActRuling"
    return Shaped


def road_holder(ws, actor_id: str, T, road) -> str:
    """(c210) The selected need's holder as the ruling can name them: their TARGETS code and label, never the id the model would copy."""
    from engine import road_rescue
    label = road_rescue.holder_label(ws, actor_id, road)
    row = next((t for t in T.rows if t.kind == "person" and t.ref == road["holder"]), None)
    if row is None:
        return f"{label or 'someone here'}, not among TARGETS"
    return f"{row.code} ({label})" if label else row.code


def present_need(ws, actor_id: str, holder: str = ""):
    """(c210) The pending road need here, told to a ruling on a step the reader aimed at its holder but did not select it for (the
    step's target, or `holder` for an act taken up); None for any other step, or none pending."""
    from engine import road_rescue
    option = road_rescue.option(ws, actor_id)
    aimed = holder or (getattr(ws.step, "target", "") if ws.step is not None else "")
    return option if option and not option["helped"] and aimed and aimed == option["holder"] else None


def need_floor(ws, actor_id: str, hard: str) -> str:
    """(c210) An unselected relief is rolled no easier than the need's own difficulty for its tier (road.yaml hard_by_tier)."""
    from engine import roads, ruling
    aid = ws.player_of(actor_id).road["aid"]
    own = roads.R["aid_weights"][aid["condition"]["weight"]]["default_overcome"]["hard_by_tier"][aid["tier"]]
    return own if ruling.HARD.get(hard or "", 0) > ruling.HARD[own] else hard


def ask(ws, actor_id: str, T, words: str, text: str, *, scoped=False, road=None, offered=None):
    """The model's ruling, or None when it cannot give one (the act is then never rolled unruled)."""
    from llm.contracts import ActRuling
    from llm.gateway import LLMError, generate
    from ui import console
    try:
        instructions = SYSTEM_HELD if any(t.kind == "held" for t in T.rows) else SYSTEM   # (f894) as the CHARACTER line: h rows say it
        instructions = SYSTEM_OWN if need_kinds(T) else instructions                       # (f895) and an own need, with the key
        if RULING_PROTOCOL >= 2 and config.IMPROVISED_EFFECT_CHOICES:
            instructions += ("\nplace_effect is optional. Propose a lasting local effect only if your successful ruling establishes it as"
                             " the consequence of this character's own action now. Copy their entire original clause to source and the"
                             " affected subject's words verbatim to subject. Use its TARGETS code, needed for a matching physical need"
                             " you actually ruled present, or actor for a signal the character makes with their own body. Distinguish"
                             " the affected subject from a tool, landmark, aspiration, or another person's deed. A condition that has"
                             " not been established, a negation and an incidental effect cannot take effect. Omit place_effect otherwise.")
        message = request(ws, actor_id, T, words, text, scoped=scoped)
        need = road or offered
        condition = need["condition"] if need else ""
        if need:
            # (c210) A need present but not selected is told as here, never as the reading's choice.
            head = "SELECTED ROAD NEED" if road else "ROAD NEED HERE"
            message += (f"\n{head}: {need['need']} Holder: {road_holder(ws, actor_id, T, need)}. "
                        "Rule the character's stated method with ordinary available changes and prerequisites. "
                        "The road's eventual settlement and rewards belong to the game.")
            if condition:
                message += (f"\nReachable condition: {condition} ({need['need']}). Propose remove_condition with that "
                            "id only if the character's stated method now acts to relieve that need. Give the relevant "
                            "check and difficulty. A full success can remove it; possible payoff prose cannot.")
        options = {"retries": 0, "outside": True} if scoped else {}
        return generate("act_ruling", instructions, message, shape(ws, T, condition=condition), temperature=0.3, max_tokens=700,
                        validation_context=context(ws, T), **options)
    except LLMError as e:
        console.debug(f"act ruling: none ({e})")
        return None


# ---------- the kept rulings (the reuse rule)

def words_key(text: str) -> str:
    """The act's words as the reuse rule compares them: lower case, plain words, the filler left out."""
    return " ".join(w for w in re.findall(r"[a-z0-9']+", (text or "").lower()) if w not in _STOP)


def ruled_key(ws, actor_id: str, text: str, *, nth=0, road=None, offered=None) -> str:
    """(f839) The act as a kept ruling is found by: its words, and what the request told of the line's earlier steps not done, when it
    told any (a line with none keys as it did before). (f885) `nth`: the step's place among the line's steps that entered the ruling
    (act), whether or not one was then made, kept or told."""
    told = earlier_block(ws, actor_id)
    key = words_key(text) + (f"|{hashlib.sha1(told.encode('utf-8')).hexdigest()[:12]}" if told else "")
    key += f"|n{nth}" if nth else ""             # (f885) a line's later ruled step never stands on its first's ruling
    if road:
        # (c210) A ruling for an offered need cannot authorize a different scene, incarnation, or ordinary act.
        key += "|" + hashlib.sha256(json.dumps([text, road], sort_keys=True).encode()).hexdigest()
    elif offered:
        # (c210) Nor can one made with a present need offered stand for one made without it, or for the selected need.
        key += "|here|" + hashlib.sha256(json.dumps([text, offered], sort_keys=True).encode()).hexdigest()
    if A.get("held_codes"):
        key += "|held"                               # (f894) a ruling kept with the key off (its need made) is never reused with it on
    from engine import targets
    if targets.marking():
        key += "|marks"                              # (f897) nor one kept without marks reused with them
    if A.get("own_claims"):
        key += "|own"                                # (f895) nor one kept without own needs reused with them
    if A.get("own_rows"):
        key += "|own_rows"                           # (f896) nor one kept without the rows of what is theirs reused with them
    return key


def _means_key(ws, actor_id: str) -> str:
    return hashlib.sha1("|".join(sorted(means(ws, actor_id))).encode("utf-8")).hexdigest()[:12]


def _named(r) -> list[str]:
    """Every code a ruling names: what it uses and every target, who and about of its changes."""
    out = [u.split(":", 1)[0].strip().lower() for u in r.uses]
    for ch in r.changes:
        out += [x for x in (ch.target, ch.who, ch.about, ch.to) if x]
    if r.place_effect:
        out.append(r.place_effect.target)
    return out


def _to_refs(r, T) -> dict:
    """The ruling as kept: every code turned into the record it names, so a later list (where codes may stand elsewhere) reads it."""
    d = r.model_dump()
    ref = lambda c: ("@" + T.get(c).ref) if c and T.get(c) else c
    d["uses"] = [ref(u.split(":", 1)[0].strip().lower()) for u in r.uses]
    if d.get("place_effect"):
        d["place_effect"]["target"] = ref(d["place_effect"]["target"])
    for ch in d["changes"]:
        for k in ("target", "who", "about", "to"):
            ch[k] = ref(ch[k])
    return d


def _from_refs(d: dict, T, ctx: dict):
    """A kept ruling read back against today's list: each record to its code now; None when one is no longer there."""
    from llm.contracts import ActRuling, OvercomeRuling
    by_ref = {t.ref: t.code for t in T.rows}
    d = json.loads(json.dumps(d))

    def code(x):
        if isinstance(x, str) and x.startswith("@"):
            if x[1:] not in by_ref:
                raise KeyError(x)
            return by_ref[x[1:]]
        return x
    try:
        d["uses"] = [code(u) for u in d.get("uses") or []]
        if d.get("place_effect"):
            d["place_effect"]["target"] = code(d["place_effect"]["target"])
        for ch in d.get("changes") or []:
            for k in ("target", "who", "about", "to"):
                ch[k] = code(ch.get(k, ""))
        contract = OvercomeRuling if d.get("remove_condition") else ActRuling
        return contract.model_validate(d, context=ctx)
    except (KeyError, ValueError):
        return None


def _scene_key(ws, actor_id: str, T) -> str:
    """What a ruling reads of the scene beyond the targets it names: the time of day, and the things lying here and their state."""
    from engine import clock
    things = sorted(f"{t.ref}={t.state}" for t in T.rows if t.kind == "object" and "carried by you" not in t.line)
    return hashlib.sha1(f"{clock.period(ws.minutes)}|{'|'.join(things)}".encode("utf-8")).hexdigest()[:12]


def kept(ws, actor_id: str, T, text: str, *, key=None, step=None):
    """The ruling this character was given for the same act here, if all it read is as it was; else None. Reads only: the act that
    stands on it marks it used (use). (f885) `step`: a line's later ruled step's own words, which the ruling must have been kept for."""
    rows = ws.store.load_act_rulings().get(actor_id) or []
    key = ruled_key(ws, actor_id, text) if key is None else key
    place, m, scene = ws.player_of(actor_id).location, _means_key(ws, actor_id), _scene_key(ws, actor_id, T)
    states = {t.ref: t.state for t in T.rows}
    for row in reversed(rows):
        if (row["key"], row["place"], row["means"], row["scene"], row.get("step")) != (key, place, m, scene, step):
            continue
        if any(ref not in states or states[ref] != st for ref, st in row["read"].items()):
            continue
        r = _from_refs(row["ruling"], T, context(ws, T))
        if r is not None:
            return r
    return None


def use(ws, actor_id: str, text: str, *, key=None, step=None) -> None:
    """A kept ruling stood for an act again: its days unused start over (within the act's operation)."""
    data = ws.store.load_act_rulings()
    key = ruled_key(ws, actor_id, text) if key is None else key
    place = ws.player_of(actor_id).location
    for row in data.get(actor_id) or []:
        if row["key"] == key and row["place"] == place and row.get("step") == step:
            row["used"] = int(ws.minutes)
    ws.store.save_act_rulings(data)


def keep(ws, actor_id: str, T, text: str, r, *, key=None, step=None) -> None:
    """Keep a ruling for this character with all it read, in place of an older one for the same act here; past per_character, or
    after days unused, the oldest go. (f885) `step`: a line's later ruled step's own words, kept with it (kept)."""
    data = ws.store.load_act_rulings()
    key = ruled_key(ws, actor_id, text) if key is None else key
    place, now = ws.player_of(actor_id).location, int(ws.minutes)
    read = {T.get(c).ref: T.get(c).state for c in _named(r) if T.get(c)}
    rows = [x for x in data.get(actor_id) or [] if not (x["key"] == key and x["place"] == place and x.get("step") == step)
            and now - int(x.get("used", x["minute"])) < int(A["kept"]["days"]) * 1440]
    rows.append({"key": key, "place": place, "means": _means_key(ws, actor_id), "scene": _scene_key(ws, actor_id, T), "read": read,
                 "minute": now, "used": now, "ruling": _to_refs(r, T)})
    if step is not None:
        rows[-1]["step"] = step                      # (f885) another step read in its place is asked afresh, never handed this ruling
    data[actor_id] = rows[-int(A["kept"]["per_character"]):]
    ws.store.save_act_rulings(data)


# ---------- the engine's check (reads, never writes)

@dataclass
class Checked:
    ok: bool
    ruling: object = None
    answer: str = ""
    instead: list = field(default_factory=list)
    why: str = ""
    dropped: list = field(default_factory=list)      # (change, why)
    enabled: bool = False      # a real thing it relies on (a tagged thing, the ground of a part): a strong success may match an ability's
    without: str = ""          # (f618) the capability it is done without, on what stands in for it
    body: object = None        # (f623) the attempt's feat as the body's table takes it (engine/body.py Judged)
    deadly: bool = False       # (f623) a drop that would take all the character has left, however it is landed


def validate(ws, actor_id: str, T, r, feat=None, *, source=None) -> Checked:
    """The engine's checks on a ruling, reading only. A no stands; a yes may be refused on the engine's grounds (a power the character
    lacks, a feat past their body, a need the world cannot hold); each change is checked in order as one chain, and one that does not
    hold is dropped with its reason and so is every change that needs it. `feat`: what the attempt asks of the body (body.reading)."""
    from types import SimpleNamespace
    from engine import ruling
    how, cap, stakes = ruling.standing(means(ws, actor_id), r)   # (f618) the engine decides what lacking a power means
    if r.sense == "no" and how != "stand_in":
        return Checked(False, r, r.answer, list(r.instead), r.why or "it does not make sense here")
    if r.stakes.hard == "beyond":                    # (f613) the ruling's own word: past anyone with what they have
        why = (r.why or "").strip().rstrip(".")
        return Checked(False, r, A["beyond"]["answer"] + (f" ({why})" if why else "") + ".", list(r.instead), A["beyond"]["why"])
    if how == "lacks":
        return Checked(False, r, ruling.C[cap]["lacking"], list(r.instead), f"needs {cap}, which they do not have")
    if how == "stand_in":                            # done without it: a cost on what stands in, whichever way the model ruled
        r = r.model_copy(update={"sense": "cost", "stakes": type(r.stakes)(**stakes)})
    from engine import body
    j = body.judge(own_body(ws, actor_id), means(ws, actor_id), r, feat)   # (f623) whether a body can is the engine's
    if j.how in ("nearly", "past"):
        return Checked(False, r, j.answer, list(r.instead),
                       f"{j.kind} of {j.size:g} {body.K[j.kind]['unit']}: past what their body can do ({j.limit:g})", body=j)
    if j.how in ("effort", "fall"):
        r = body.with_effort(r, j)
    v = ruling.verdict(ws, actor_id, SimpleNamespace(sense=r.sense, requires=[], needs=r.needs, changes=[], answer=r.answer, instead=r.instead,
                                           why=r.why))
    if not v["ok"]:
        return Checked(False, r, v["answer"], v["instead"], v["why"])
    kept_changes, dropped = _chain(ws, actor_id, T, r, source=source)
    out = r.model_copy(update={"changes": kept_changes, "needs": v["needs"]})
    enabled = any((t := T.get(u)) is not None and (t.kind == "part" or (t.kind == "object" and t.tags)) for u in r.uses)
    return Checked(True, out, "", [], r.why, dropped, enabled, cap if how == "stand_in" else "", j, _deadly(ws, actor_id, j))


def _deadly(ws, actor_id: str, j) -> bool:
    """(f623) Whether a drop would take all the character has left even landed as well as it can be."""
    if j.how != "fall":
        return False
    from engine import body, pools
    c = ws.player_of(actor_id).character
    best = min(body.landed(j.share, degree) for degree in body.F["landing"])
    return best * pools.maximum(c, "health") >= pools.current(c, "health")


# ---------- (f623) a drop that would kill: warned first, then made

def warned(ws, actor_id: str, feet: float | None = None) -> bool:
    """Whether this character was warned of a deadly drop at the place they stand; with `feet`, of a drop that one is the same as."""
    from engine import body
    mark = ws.store.load_fall_warned().get(actor_id) or {}
    return mark.get("place") == ws.player_of(actor_id).location and (feet is None or feet >= float(mark.get("feet", 0)) * float(body.F["same_drop"]))


def left(ws, actor_id: str) -> None:
    """The character leaves a place, or the drop was made: the warning goes."""
    data = ws.store.load_fall_warned()
    if actor_id in data:
        del data[actor_id]
        ws.store.save_fall_warned(data)


def warn(ws, actor_id: str, v: Checked, words: str, text: str) -> None:
    """The drop is not made: the character is told at the edge that it would kill, and the warning kept, one for the character."""
    from engine import body, world_improv
    from ui import console
    feet = f"{v.body.size:g}"
    data = ws.store.load_fall_warned()
    data[actor_id] = {"place": ws.player_of(actor_id).location, "feet": v.body.size}
    ws.store.save_fall_warned(data)
    console.ledger(body.F["warned_line"].format(feet=feet))
    ws.narrate(f"THE GAME HAS DECIDED: the player goes to do what they attempt ({world_improv.what_of(words or text)}) and stops at the "
               f"edge. {body.F['warned'].format(feet=feet)} The player has not jumped: nothing has happened and no time has passed. "
               "Show them at the edge, seeing it, and stop there.", text)


def died(ws, actor_id: str, v: Checked) -> None:
    """Warned, they jump: told in the engine's own words (the narrator's passage would be written after they wake elsewhere), then
    the game's one death."""
    from engine import body
    from ui import console
    left(ws, actor_id)
    console.narrate(ws.rng.choice(body.F["died"]).format(feet=f"{v.body.size:g}"))
    ws.dies(actor_id)


def fell(ws, actor_id: str, j, degree: str) -> str:
    """A drop past what the character lands unhurt, made: what it takes of their health as it was landed, never the last of it (a
    drop that would is warned of and never reaches here). Returns what the narrator is told of it."""
    from engine import body, ledger, pools
    from ui import console
    c = ws.player_of(actor_id).character
    top = pools.maximum(c, "health")
    took = body.landed(j.share, degree)
    lost = max(1, round(top * took))
    c.health = max(1.0, pools.current(c, "health") - top * took)
    ws.store.save_player(ws.player_of(actor_id))
    left(ws, actor_id)                               # a drop made: an older warning here was of another state of things
    console.ledger(f"The fall: -{lost} health.")
    ledger.add("hurt", amount=lost, say=f"The player dropped {j.size:g} feet and was hurt by the landing ({lost} health).")
    return (f" THE FALL: they did drop, {j.size:g} feet, more than they can land unhurt. They land {body.F['landing'][degree][1]} "
            f"and come away {body.word(took)}. Show the landing as that hard, never softer.")


def _chain(ws, actor_id: str, T, r, *, source=None) -> tuple[list, list]:
    from engine import act_object_scope, entities, features, situation_parts, targets, world_improv
    store, world = ws.store, ws.world
    kept, dropped, gone = [], [], set()
    sits: dict[str, list] = {}
    part_of = {t.who: t.code for t in T.rows if t.who}            # a person here who is also a situation's part: that part
    now: dict[str, str] = {}                                      # a thing's state as the changes before leave it
    physical = set()
    moves = entities.L["object"].get("moves") or {}
    after = {"broken": "broken", "mended": "here", "found": "here", "hidden_here": "hidden", "destroyed": "destroyed", "moved": "here"}
    layer = {w: x.get("layer") for w, x in situation_parts.S["rulings"]["changes"].items()}
    group = {l: i for i, g in enumerate(A["one_a_person"]) for l in g}
    taken: dict[tuple, str] = {}                                  # (f613) (a person, a group of layers): the change that took it
    proposed_ref = world_improv.covered_ref(ws, actor_id, T, r)
    for ch in r.changes:
        t = T.get(ch.target)
        if proposed_ref and world_improv.covered_change(r.place_effect, proposed_ref, ch, t):
            gone.add(ch.n)
            continue
        if t is not None and t.kind == "person" and t.ref in part_of and ch.becomes in situation_parts.S["rulings"]["changes"]:
            ch = ch.model_copy(update={"target": part_of[t.ref]})   # the situation's own rules hold for them
            t = T.get(ch.target)
        for k in ("who", "about"):
            x = getattr(ch, k)
            if x and T.get(x) is not None and T.get(x).ref in part_of:
                ch = ch.model_copy(update={k: part_of[T.get(x).ref]})
        why = ""
        physical_cause = config.LODGING_AGREEMENTS and (
            _because(ch, r.stakes.check) in ("work", "force") or ch.because == "earlier" and physical.intersection(ch.needs))
        if t is None:
            why = "no such target"
        elif not targets.lands_on(ch.becomes, t.kind):
            why = f"{ch.becomes} does not land on a {t.kind}"
        elif t.kind == "object" and source is not None and not act_object_scope.allows(ws, T, t, ch, source, A["object_methods"]):
            why = act_object_scope.UNBOUND
        elif set(ch.needs) & gone:
            why = "it needs a change that did not hold"
        elif ch.becomes == "state" and ch.state not in features.F["becomes"]:
            why = f"a part does not become '{ch.state}'"
        elif ch.becomes == "access" and ch.state not in ("open", "closed"):
            why = "a way through is opened or closed"
        elif t.kind == "person" and t.code.startswith("c"):
            why = "a companion is moved by their own story, never by a ruling"
        elif t.kind == "person" and not t.code.startswith("s") and ch.becomes not in A["outside_situation"]:
            why = "one outside a situation is moved only in what they believe and how they feel"
        elif t.kind == "object":
            e = store.load_entity(t.ref)
            was = now.get(t.ref, e.state if e is not None else "")
            to = after.get(ch.becomes, was)
            if e is None:
                why = "the thing is gone"
            elif config.LODGING_AGREEMENTS and ch.becomes in ("mended", "found") and was != {"mended": "broken", "found": "hidden"}[ch.becomes]:
                why = f"a thing {was} cannot be {ch.becomes}"
            elif config.LODGING_AGREEMENTS and ch.becomes == "mended" and not physical_cause:
                why = "mending needs work on the thing"
            elif config.LODGING_AGREEMENTS and ch.becomes != "moved" and to == was:
                why = "the thing is already in that state"
            elif to != was and to not in moves.get(was, []):
                why = f"a thing {was} cannot be {ch.becomes}"
            elif ch.becomes == "moved" and (was != "here" or T.kind_of(ch.to) != "part"):
                why = "a thing lying here is moved to a part of this place"
            else:
                now[t.ref] = to
        if why:
            dropped.append((ch, why))
            gone.add(ch.n)
            continue
        if physical_cause and t.kind in ("part", "object"):
            physical.add(ch.n)
        if t.code.startswith("s") and "." in t.code:
            sits.setdefault(t.code.split(".")[0], []).append(ch)
        kept.append(ch)
    for scode, chs in sits.items():                   # a situation's parts by the situation ruling's own chain
        th_id = T.get(scode).ref
        th = next((x for x in (store.load_world_state() or {}).get("threads", []) if x["id"] == th_id), None)
        held: set[int] = set()
        why_of: dict[int, str] = {}
        if th is not None:
            rows = part_rows(scode, chs, r.stakes.check)
            act = {"kind": "acted", "by": actor_id, "npc": "", "witnesses": sorted(n.id for n in ws.present), "place": ws.player_of(actor_id).location,
                   "coin": 0, "item": "", "count": 1, "degree": "", "words_only": False, "force_by_change": True}   # (f600) never a violent act
            mine = {c.n for c in chs}                     # (f823) what held outside, with its basis; a later drop still takes what needs it, below
            outside = {c.n: {"n": c.n, "because": _held_because(c, r.stakes.check), "needs": list(c.needs)} for c in kept
                       if c.n not in mine and c.n not in gone}
            ok, bad = situation_parts.ruled(store, th, act, rows, world, held=outside)
            held = {c["n"] for c in ok}
            why_of = {c.get("n"): w for c, w in bad}
        for ch in chs:
            if ch.n not in held:
                dropped.append((ch, why_of.get(ch.n) or ("the situation is over" if th is None else "it does not hold in the situation")))
                gone.add(ch.n)
    out = []
    for ch in kept:                                    # in order: what needed a dropped change goes too
        if ch.n in gone:
            continue
        if set(ch.needs) & gone:
            dropped.append((ch, "it needs a change that did not hold"))
            gone.add(ch.n)
            continue
        t = T.get(ch.target)
        key = (t.ref, group.get(layer.get(ch.becomes))) if t is not None and t.kind == "person" and layer.get(ch.becomes) in group else None
        if key in taken:                               # (f613) over what held only: a refused change takes no one's stance
            dropped.append((ch, f"they cannot be {ch.becomes} as well as {taken[key]}"))
            gone.add(ch.n)
            continue
        if key is not None:
            taken[key] = ch.becomes
        out.append(ch)
    return out, dropped


def _because(ch, check: str) -> str:
    """(f600) What a change rests on, to a situation's rules: force only on a test of body or arms (act.yaml force_checks), the work of a
    hand for skill and for force claimed on anything else; (f604) on an act rolled on talk (act.yaml talk_checks), words."""
    if ch.because in ("force", "skill") and check in A["talk_checks"]:
        return "words"
    if ch.because == "force":
        return "force" if check in A["force_checks"] else "work"
    return "work" if ch.because == "skill" else ch.because


def _held_because(ch, check: str) -> str:
    """What an outside change rests on, to a situation's rule: only what the act's chain can verify."""
    b = _because(ch, check)
    return b if b in ("force", "work", "earlier") else "words"   # (f823) goods, coin or evidence outside a situation are only the model's word


def problems() -> list[str]:
    """(f594) act.yaml's shape: the kept rulings capped, the changes a ruling may carry, the failures to choose from."""
    bad = []
    k = A.get("kept") or {}
    for name, v in (("kept.per_character", k.get("per_character")), ("kept.days", k.get("days")), ("most_changes", A.get("most_changes"))):
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml {name}: needs a whole number above 0")
    F = A.get("fails")
    if not (isinstance(F, dict) and F and all(isinstance(v, dict) and v.get("text") for v in F.values())):
        bad.append("act.yaml fails: needs each failure with its text")
    for k in ("success_minutes",):
        v = A.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml {k}: needs a whole number above 0")
    from engine import inventory as inv                                        # (f706) the carried kit, by goods.yaml id
    bad += [f"act.yaml carried_goods: '{g}' is no good of goods.yaml" for g in A.get("carried_goods") or () if g not in inv.GOODS]
    from engine import situation_parts
    words = set(situation_parts.S["rulings"]["changes"])
    if not (isinstance(A.get("outside_situation"), list) and set(A["outside_situation"]) <= words):
        bad.append("act.yaml outside_situation: needs a list of the situation ruling's words")
    P_ = A.get("pending") or {}
    for k in ("most", "tries", "minutes", "moment_minutes", "lapse_hours"):
        v = P_.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml pending.{k}: needs a whole number above 0")
    from engine import checks, ruling
    if not (isinstance(A.get("force_checks"), list) and A["force_checks"] and set(A["force_checks"]) <= set(checks.CHECKS) | set(ruling.ATTRS)):
        bad.append("act.yaml force_checks: a list of the checks and attributes force is tested on")
    talk = A.get("talk_checks")
    if not (isinstance(talk, list) and talk and set(talk) <= set(checks.CHECKS) | set(ruling.ATTRS)
            and not set(talk) & set(A.get("force_checks") or ())):
        bad.append("act.yaml talk_checks: a list of the checks talk is tested on, none of force_checks")
    hand = A.get("hand_checks")
    if not (isinstance(hand, list) and hand and set(hand) <= set(checks.CHECKS) | set(ruling.ATTRS) and not set(hand) & set(talk or ())):
        bad.append("act.yaml hand_checks: a list of the checks a hand's work is tested on, none of talk_checks")
    private = A.get("private_actions")
    if not isinstance(A.get("unsettled"), str) or not A["unsettled"].strip():
        bad.append("act.yaml unsettled: needs a nonempty outcome line")
    if (not isinstance(private, dict) or set(private) != {"gesture", "motion", "sound", "senses", "speech", "manner", "quality"}
            or not all(isinstance(row, list) and row and all(isinstance(w, str) and re.fullmatch("[a-z]+", w) for w in row)
                       for row in private.values())):
        bad.append("act.yaml private_actions: expected lists of simple words for the transient action grammar")
    from engine import act_object_scope, situation_parts, targets
    bad.extend(act_object_scope.problems(A.get("object_methods"), [k for k in targets.CH["changes"] if targets.lands_on(k, "object")]))
    B = A.get("beyond") or {}
    if not (isinstance(B, dict) and str(B.get("answer") or "").strip() and str(B.get("why") or "").strip()):
        bad.append("act.yaml beyond: needs an answer and a why")
    layers = {x.get("layer") for x in situation_parts.S["rulings"]["changes"].values()}
    O = A.get("one_a_person")
    if not (isinstance(O, list) and O and all(isinstance(g, list) and g and set(g) <= layers for g in O)
            and len([l for g in O for l in g]) == len({l for g in O for l in g})):
        bad.append(f"act.yaml one_a_person: groups of layers from situation_parts.yaml rulings ({', '.join(sorted(layers))}), none twice")
    G = A.get("grammar") or {}
    if set(G) != {"why", "answer", "works", "instead", "instead_items", "label", "need_name", "need_what", "need_where", "needs", "uses",
                  "requires"} or not all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in G.values()):
        bad.append("act.yaml grammar: why, answer, works, instead, instead_items, label, need_name, need_what, need_where, needs, uses and "
                   "requires, each a whole number above 0")
    if not (isinstance(A.get("filler"), list) and all(isinstance(x, str) and x for x in A["filler"])):
        bad.append("act.yaml filler: needs a list of words")
    E = A.get("earlier") or {}                                                  # (f839) the line's earlier steps not done
    if not (isinstance(E, dict) and all(isinstance(E.get(k), str) and E[k].strip() for k in ("heading",) + EARLIER_KINDS)
            and "{thing}" in str(E.get("not_made") or "") and "{who}" in str(E.get("not_found") or "")):
        bad.append(f"act.yaml earlier: needs heading, {', '.join(EARLIER_KINDS)}, not_made (with {{thing}}) and not_found (with {{who}}), each words")
    elif any(chr(0x2014) in str(v) or chr(0x2013) in str(v) for v in E.values()):
        bad.append("act.yaml earlier: a dash in its words")
    own = A.get("own_reach")                                                    # (f893) the player's own coin, and a step that pays
    if not (isinstance(own, int) and not isinstance(own, bool) and own > 0):
        bad.append("act.yaml own_reach: needs a whole number above 0")
    for k, form in (("own_possessives", r"[a-z']+(?: [a-z']+)*"), ("own_purse", "[a-z]+"), ("own_about", "[a-z]+"),
                    ("own_first", "[a-z]+"), ("others_possessives", "[a-z]+"), ("noun_markers", "[a-z]+"),
                    ("payment_nouns", "[a-z]+"), ("pay_words", "[a-z]+"), ("hand_words", "[a-z]+")):
        v = A.get(k)
        if not (isinstance(v, list) and v and all(isinstance(w, str) and re.fullmatch(form, w) for w in v) and len(set(v)) == len(v)):
            bad.append(f"act.yaml {k}: needs a list of lower case words, none twice")
    if set(A.get("pay_words") or ()) & set(A.get("hand_words") or ()):
        bad.append("act.yaml pay_words and hand_words: a word in both")
    if not isinstance(A.get("held_codes"), bool):                              # (f894) the player's things by code
        bad.append("act.yaml held_codes: needs true or false")
    for k in ("held_pack_most", "held_keys_most"):
        v = A.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"act.yaml {k}: needs a whole number above 0")
    fallback = A.get("held_fallback_fail")
    if not (isinstance(fallback, str) and isinstance(F, dict) and fallback in F and not (F[fallback] or {}).get("breaks")):
        bad.append("act.yaml held_fallback_fail: needs one of fails that breaks nothing")
    if "they wear, carry or keep: by its code." not in " ".join(SYSTEM_HELD.split()) or "carried or not" in SYSTEM_HELD:
        bad.append("engine/act.py SYSTEM_HELD: its uses and needs sentences must be the held ones (the text it replaces has moved)")
    marks = A.get("held_changes")                                               # (f897) a held thing marked by the ruling (Q52 a)
    if not isinstance(marks, bool):
        bad.append("act.yaml held_changes: needs true or false")
    elif marks and not A.get("held_codes"):
        bad.append("act.yaml held_changes: true only with held_codes true (a mark lands on an h row, which only held_codes makes)")
    spent = A.get("held_spent_kinds")
    good_kinds = {g.kind for g in inv.GOODS.values()}
    if not (isinstance(spent, list) and spent and all(isinstance(k, str) and k in good_kinds for k in spent) and len(set(spent)) == len(spent)):
        bad.append(f"act.yaml held_spent_kinds: needs a list of the goods' kinds ({', '.join(sorted(good_kinds))}), none twice")
    from engine import owned_act
    if not targets.held_only(owned_act.SPENT):                                  # (f897) the word that hands a good on is data's
        bad.append(f"engine/owned_act.py SPENT: '{owned_act.SPENT}' must be a change of changes.yaml that lands on held alone")
    own = A.get("own_claims")                                                   # (f895) a thing they say is theirs (Q57 a)
    if not isinstance(own, bool):
        bad.append("act.yaml own_claims: needs true or false")
    elif own and not A.get("held_codes"):
        bad.append("act.yaml own_claims: true only with held_codes true (an own need is offered only where TARGETS show h rows)")
    for k in ("own_purse_heads", "own_pack_heads", "own_counts"):
        v = A.get(k)
        if not (isinstance(v, list) and v and all(isinstance(w, str) and re.fullmatch("[a-z]+", w) for w in v) and len(set(v)) == len(v)):
            bad.append(f"act.yaml {k}: needs a list of lower case words, none twice")
    from engine import items
    tags = {t for b in items.CATALOG.values() for t in b.tags}
    gear = A.get("own_gear_words")
    if not (isinstance(gear, dict) and gear and all(isinstance(w, str) and re.fullmatch("[a-z]+", w) and t in tags for w, t in gear.items())):
        bad.append("act.yaml own_gear_words: needs lower case words, each naming gear by a tag a base of data/world/items.yaml has")
    said = " ".join(SYSTEM_OWN.split())
    if 'is a need of kind "own", by its own name' not in said or "they do not have, by its own" in said:
        bad.append("engine/act.py SYSTEM_OWN: its needs sentence must be the f895 one (the text it replaces has moved)")
    if not isinstance(A.get("own_rows"), bool):                                # (f896) what is theirs and here, by code
        bad.append("act.yaml own_rows: needs true or false")
    horse = A.get("own_mount_places")                                           # (f896) Q64 a: where the mount they ride stands
    if not (isinstance(horse, list) and horse and all(isinstance(t, str) and re.fullmatch("[a-z_]+", t) for t in horse)
            and len(set(horse)) == len(horse)):
        bad.append("act.yaml own_mount_places: needs a list of place types, lower case, none twice")
    else:
        made = place_types()
        bad += [f"act.yaml own_mount_places: '{t}' is no type of place the game makes" for t in horse if t not in made]
    not_at = A.get("own_mount_not_at")                                          # (f896) a cave or a hall of an open type
    ids = {p.get("id") for p in written_places()}
    if not (isinstance(not_at, list) and all(isinstance(p, str) for p in not_at) and len(set(not_at)) == len(not_at)):
        bad.append("act.yaml own_mount_not_at: needs a list of place ids, none twice")
    else:
        bad += [f"act.yaml own_mount_not_at: '{p}' is no place of data/world/places.yaml" for p in not_at if p not in ids]
    return bad


def written_places() -> list[dict]:
    """(f896) data/world/places.yaml as written, each place's own fields."""
    return yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "world" / "places.yaml").read_text(encoding="utf-8")) or []


def place_types() -> set[str]:
    """(f896) Every type of place the game makes: data/world's places and explore.yaml's finds, read from that data, and the road
    stop's, a dungeon's and a home's, read from the constants of the modules that make them."""
    from engine import discovery, dungeons, property as prop, roads
    return ({p.get("type", "") for p in written_places()} | set(discovery.X["safe_types"]) | set(discovery.X["wild_types"])
            | {roads.STOP_TYPE, dungeons.ENTRANCE_TYPE, prop.HOME_TYPE}) - {""}


# ---------- (f595) the act: ruled, checked, kept, resolved and told

def act(ws, actor_id: str, words: str, text: str, *, giver: str = "") -> str:
    """The whole loop for an act outside combat: its targets, the kept ruling or the model's, the engine's check, the ruling kept, what
    the world must hold made, the roll, what changed written through the game's own writers, the deed, and the telling. A no is told in
    the world's words; with no ruling, the act waits for one (never rolled unruled). (f824) Returns how it ended: the roll's degree, or
    "" when it was not made (waiting, refused, warned)."""
    from engine import targets
    nth = ordinal(ws)
    if ws.step is not None:
        ws.step._improv_outcome_checked = True
        ws.step._entered_ruling = True                 # (f885) counted by the line's later steps (ordinal), waiting or refused alike
    T = targets.targets_for(ws, actor_id)
    road = offered = None
    if getattr(ws.step, "road_option", ""):
        from engine import road_rescue
        road = road_rescue.option(ws, actor_id)
    else:
        offered = present_need(ws, actor_id)           # (c210) a step aimed at the holder is told the need is here
    shown = road or offered
    if shown and shown["condition"]:
        from engine import road_relief
        verdict = road_relief.allowed(ws, actor_id, shown, text)
        if verdict is None:                            # (c210) a check that could not be asked waits, as a ruling that could not be made
            wait(ws, actor_id, words, text, road=road, offered=offered, nth=nth)
            return ""
        if verdict is not True:
            shown = {**shown, "condition": ""}         # (c210) relief only after the check's yes; withheld, the need is shown as native shows it
    road_shown, offered_shown = (shown, None) if road else (None, shown)
    key = ruled_key(ws, actor_id, text, nth=nth, road=road_shown, offered=offered_shown)
    step = step_of(words, nth)
    # (f885) only a line's later step is looked up by its own words; the first exactly as before (c210's test plants kept)
    r = kept(ws, actor_id, T, text, key=key) if step is None else kept(ws, actor_id, T, text, key=key, step=step)
    fresh = r is None
    if fresh:
        r = ask(ws, actor_id, T, words, text, road=road_shown, offered=offered_shown)
    if r is None:
        # (c210) The real need, never the one shown: take-up compares the stored need with the need as it then stands.
        wait(ws, actor_id, words, text, road=road, offered=offered, nth=nth)   # (f596) it waits for its ruling, never rolled unruled
        return ""
    return decide(ws, actor_id, T, r, fresh, words, text, road=road_shown, offered=offered_shown, nth=nth, giver=giver)


def ordinal(ws) -> int:
    """(f885) The step's place among the steps of its line before it that entered the ruling (0 with no plan or no step), counted from
    the plan's own steps, which a restarted attempt puts back as they were (scenes/world.py asked_operation), never from the scene."""
    plan = list(getattr(ws, "plan_now", None) or ())
    at = next((i for i, x in enumerate(plan) if x is ws.step), None) if ws.step is not None else None
    return 0 if at is None else sum(1 for x in plan[:at] if getattr(x, "_entered_ruling", False))


def step_of(words: str, nth: int):
    """(f885) What a line's later ruled step keeps its ruling for, its own words (the owner, 2026-12-06: "Guard it"); None for the
    line's first, which keys as before."""
    return words_key(words) if nth else None


def decide(ws, actor_id: str, T, r, fresh: bool, words: str, text: str, continuing: str = "", *, road=None, offered=None,
           nth=0, giver: str = "") -> str:
    """A ruling in hand: checked, kept, and refused or made real. `continuing`: the attempt was told beginning before (f596); how it
    turned out is told as of then. (f824) Returns the roll's degree, "" when nothing was made (a no, a warning, a death, a good lacking)."""
    from engine import act_object_scope, act_outcome, body, markers, owned_act, ruling, targets
    removal = getattr(r, "remove_condition", "")
    relief = road or (offered if removal else None)    # (c210) a relief of the need offered is ruled as a selected one's
    if removal and (not relief or removal != relief["condition"] or relief["helped"] or r.sense != "cost"
                    or not r.stakes.check or r.changes or r.needs or r.place_effect):
        return act_outcome.unsupported(ws, actor_id, T, [])
    put = markers.reading(text)
    if not config.IMPROVISED_EFFECT_CHOICES and r.place_effect:
        r = r.model_copy(update={"place_effect": None})
    if not put and markers.proposal(text):
        ws.refuse_for(actor_id, markers.words("unconfirmed"))
        return ""
    projection = ""
    body_source = text or words
    step = step_of(words, nth)                         # (f885) the step's own words, before a take-up's telling is put in front
    said = words or text                               # (f893) and as they were typed, for the coin the step pays or uses
    if continuing:
        words = f"{continuing} {words or text}"
    # (c201) A wholly personal action gives no authority to invent prerequisites or change another subject.
    if (not put and r.sense != "no" and (r.changes or r.needs or r.place_effect or A["fails"].get(r.fail, {}).get("breaks")
                                        or A["fails"].get(r.fail, {}).get("health_pct"))
            and act_outcome.private_action(text, T, A["private_actions"], self_only=True)):
        r = r.model_copy(update={"needs": [], "uses": [], "changes": [], "place_effect": None, "requires": [],
                                 "sense": "yes", "stakes": type(r.stakes)(), "fail": "time_lost"})
    v = validate(ws, actor_id, T, r, body.reading(ws, actor_id, body_source), source=text if not put else None)
    if removal and (put or v.without or v.deadly or (v.body and v.body.how == "fall")):
        return act_outcome.unsupported(ws, actor_id, T, [])
    if v.ok and not put:
        if A["fails"].get(v.ruling.fail, {}).get("breaks") and (v.ruling.sense == "cost" or v.ruling.stakes.check):
            bearing, projection = act_object_scope.load_bearing(ws, T, v.ruling, text, A["object_methods"])
            ours = (A.get("held_codes") and owned_act.holds(ws, actor_id, T, v.ruling.uses)
                    or A.get("own_claims") and any(n.kind == owned_act.OWN for n in v.ruling.needs)    # (f895) or a thing they claim
                    or A.get("own_rows") and targets.own_codes(T, v.ruling.uses))                     # (f896) or what is theirs and here
            if ours and not _lying(ws, T, bearing):
                # (f894) nothing lying here bears it, and an act never breaks what they hold: it fails as time lost
                v.ruling = v.ruling.model_copy(update={"fail": A["held_fallback_fail"]})
            elif not bearing:
                return act_outcome.unsupported(ws, actor_id, T, v.dropped)
            if bearing:
                v.ruling = v.ruling.model_copy(update={"uses": [bearing]})
        if any(why == act_object_scope.UNBOUND for _, why in v.dropped):
            if not (v.ruling.changes or projection):
                return act_outcome.unsupported(ws, actor_id, T, v.dropped)
            v.ruling = v.ruling.model_copy(update={"needs": []})
    opening = None
    opening_checked = config.REGISTERED_OPENING and config.OWNED_ACT_SEMANTIC and v.ok and not put
    if opening_checked:
        from engine import registered_opening
        opening = registered_opening.selection(ws, actor_id, T, r, text)
    if config.OWNED_ACT_SEMANTIC and v.ok and not put:
        from engine import improv_material
        supported, reason, verified = (v.ruling, "", "") if opening else improv_material.check(ws, actor_id, T, v.ruling, text)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        if supported is not v.ruling:
            r = r.model_copy(update={"works": ""})
            v.ruling = supported
        projection = verified or projection
    elif config.OWNED_ACT_AUTHORITY and v.ok and not put:
        from engine import owned_act
        supported, reason, verified = owned_act.check(ws, actor_id, T, v.ruling, text)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        if supported is not v.ruling:
            r = r.model_copy(update={"works": supported.works})
            v.ruling = supported
        projection = verified or projection
    if road and v.ok and not (removal or opening or put or projection or v.without or v.deadly):
        from engine import road_rescue
        if not road_rescue.native_effect_fits(ws, actor_id, T, v.ruling):
            return act_outcome.unsupported(ws, actor_id, T, v.dropped)
    if fresh:
        keep(ws, actor_id, T, text, r, key=ruled_key(ws, actor_id, text, nth=nth, road=road, offered=offered), step=step)
    else:
        use(ws, actor_id, text, key=ruled_key(ws, actor_id, text, nth=nth, road=road, offered=offered), step=step)
    if not v.ok:
        ruling.refuse(ws, actor_id, {"answer": v.answer, "instead": v.instead, "why": v.why}, words, text)
        return ""
    marked = owned_act.marks(T, v)
    if marked:                                       # (f897) any mark settles the act (Q51 b): nothing of it made, applied or rolled
        from engine import operation
        goods = owned_act.handed(ws, actor_id, T, v, marked)
        if goods:
            from llm.contracts import ActionIntent
            for name, whom in goods:                 # (f897) Q54 a: a good used up goes to the use path, on the step's own words
                ws.on_use(ActionIntent(kind="use", item=name, target=whom, summary=said), said)
            if ws.step is not None:
                ws.step._improv_personal = True      # (f897) a use gets no one past a road hazard, as a typed use does not
        else:
            from engine import told
            ws.refuse_for(actor_id, told.say("held_kept", ws.store.meta.turn, thing=owned_act.kept_names(ws, actor_id, T, marked)))
        if ws.step is not None and not operation.stood():
            ws.step._improv_unsettled = True         # (f897) refused here or by the use path: no minute (Q24), as f893's hand-off
        return ""
    owned = []
    if A.get("own_claims") and not put:              # (f895) a thing they say is theirs: used, refused before any warning, or carried
        reason, owned, carry = owned_act.claimed(ws, actor_id, v)
        if reason:
            from engine import operation
            ws.refuse_for(actor_id, reason)
            if ws.step is not None and not operation.stood():
                ws.step._improv_unsettled = True     # (f895) no minute (Q24), as f897
            return ""
        if any(n.kind == owned_act.OWN for n in v.ruling.needs):
            v.ruling = v.ruling.model_copy(update={"needs": owned_act.left(ws, actor_id, v.ruling.needs, carry)})
    if v.deadly:                                     # (f623) warned first; tried again at this place, it is made
        if warned(ws, actor_id, v.body.size):
            died(ws, actor_id, v)
        else:
            warn(ws, actor_id, v, words, text)
        return ""
    coin_used = ""
    if not put:                                      # (f893) the player's coin is never made, and what it buys is never granted unpaid
        from engine import owned_act, world_improv
        paying, reason, handoff = owned_act.coin(ws, actor_id, T, v, said, continuing, giver)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        if handoff:
            from engine import operation
            from llm.contracts import ActionIntent
            ws.on_give(ActionIntent(kind="give", target=handoff[0], item=handoff[1], summary=said), said)   # (f893) this step's words only
            if ws.step is not None and not operation.stood():
                ws.step._improv_unsettled = True     # (f893) asked or refused by the give path: the act's minutes are not charged
            return ""
        if paying is not v.ruling:
            v.ruling, coin_used = paying, world_improv.what_of(said)
    used = owned_act.held(ws, actor_id, T, v) if not put else []   # (f894) what they hold, used by its code, is never made again
    used += [pair for pair in owned if pair not in used]          # (f895) and what they said is theirs and hold: one use for all
    good = good_lacking(ws, actor_id, v.ruling)
    if good:                                         # (f706) a catalogued good is carried, never conjured (Q34)
        from engine import told
        ws.refuse_for(actor_id, told.say("lacks_good", ws.store.meta.turn, thing=good))
        return ""
    gone = not_got(ws, actor_id, v.ruling)
    if gone is not None:                             # (f839) never made what the line was refused; the page was told why, and the rest goes on
        why = A["earlier"]["not_found"].format(who=gone.name) if gone.kind == "person" else A["earlier"]["not_made"].format(thing=gone.name)
        ws.refuse_for(actor_id, why, needed_by_rest=False, shown=False)
        return ""
    if removal:
        u = v.ruling                                   # (c210) the ruling as rewritten here must still be a rolled relief with nothing else
        if u.sense != "cost" or not u.stakes.check or u.changes or u.needs or u.place_effect:
            return act_outcome.unsupported(ws, actor_id, T, [])
        if not road:
            from engine import road_aid_writes
            road_aid_writes.authorize_attempt(ws, actor_id)   # (c210) the step selected nothing; its relief is the attempt
            hard = need_floor(ws, actor_id, u.stakes.hard)
            v.ruling = u.model_copy(update={"stakes": u.stakes.model_copy(update={"hard": hard})})
        return resolve(ws, actor_id, T, v, words, text, [], road=relief)
    if put:
        prepared, reason = markers.prepare(ws, actor_id, put, v.ruling)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
        return resolve(ws, actor_id, T, v, words, text, [], placement=(put, prepared))
    if config.REGISTERED_OPENING:
        from engine import registered_opening
        if not opening_checked:
            opening = registered_opening.selection(ws, actor_id, T, r, text)
        if opening is not None:
            return resolve(ws, actor_id, T, v, words, text, [], opening=opening)
    made = make_needs(ws, actor_id, v.ruling)
    return resolve(ws, actor_id, T, v, words, text, made, projection=projection, continuing=continuing, coin_used=coin_used, used=used,
                   said=said)


def _lying(ws, T, code: str) -> bool:
    """(f894) Whether the thing that bears an act's load lies here whole, where a failure can break it."""
    t = T.get(code) if code else None
    e = ws.store.load_entity(t.ref) if t is not None and t.kind == "object" else None
    return e is not None and e.state == "here"


def _good_of(name: str) -> str:
    """(f706) The kit good (act.yaml carried_goods) a thing's own name is, the good's words and nothing but filler beside them ('a coil
    of rope' is rope; 'the bell rope' and 'the torch in the wall bracket' are things of the place), or ''."""
    from engine import inventory as inv
    from engine.inventory import _stem
    words = lambda s: {_stem(w) for w in re.findall(r"[a-z]+", (s or "").lower())}
    said, filler = words(name), words(" ".join(A.get("good_filler") or ()))
    for gid in A.get("carried_goods") or ():
        own = words(inv.GOODS[gid].name) if gid in inv.GOODS else set()
        if own and own <= said and said - own <= filler:
            return gid
    return ""


def kit_held(ws, actor_id: str) -> set[str]:
    """(f706) The kit goods the character has to hand: in the pack or worn, or a thing of that name carried or lying here."""
    from engine import inventory as inv, objects
    me = ws.player_of(actor_id)
    c = me.character
    held = {i.good for i in list(c.inventory) + [i for i in (c.equipment or {}).values() if i is not None] if i.good}
    things = objects.here(ws.store, me.location, ws.minutes) + objects.carried(ws.store, actor_id)
    return held | {_good_of(t.name) for t in things} - {""}            # a bell rope lying here is no rope to hand


def good_lacking(ws, actor_id: str, r) -> str:
    """(f706) A thing the ruling needs that is a kit good the character does not have to hand, and that is no part of the place; ''
    when none. Trifles are the place's to supply (Q34)."""
    from engine import features, inventory as inv
    held = kit_held(ws, actor_id)
    for n in r.needs:
        gid = _good_of(n.name) if n.kind == "thing" else ""
        if gid and gid not in held and features.find(ws, n.name) is None:
            return inv.GOODS[gid].name
    return ""


# ---------- (f596) an act waiting for its ruling

def wait(ws, actor_id: str, words: str, text: str, *, road=None, offered=None, nth=0) -> None:
    """The ruling could not be made: the act is kept for the character, its beginning told (never how it turns out), its time spent.
    The same act typed again waits once. Past `most` waiting, the oldest is let go and counted as a ruling that failed."""
    from engine import refusals, world_improv
    P_ = A["pending"]
    data = ws.store.load_act_pending()
    same = lambda t, n, w: (words_key(t), n, step_of(w, n))      # (f885) a later step is its own act, by its words
    key, place = same(text, nth, words), ws.player_of(actor_id).location
    rows = [x for x in data.get(actor_id) or []
            if not (same(x["text"], int(x.get("nth", 0)), x["words"]) == key and x["place"] == place)]   # typed again: one act
    rows.append({"words": words, "text": text, "place": place, "minute": int(ws.minutes), "tries": 0})
    if nth:
        rows[-1]["nth"] = nth                        # (f885) taken up, kept under its own step's key and words (words, decide)
    if road:
        rows[-1]["road"] = dict(road)
    elif offered:
        rows[-1]["holder"] = offered["holder"]       # (c210) aimed at the need's holder: taken up, it is told the need if still theirs
    for old in rows[:-int(P_["most"])]:
        refusals.note("ruling_failed", old["text"], "let go: newer acts were waiting", old["place"], ws.store.meta.turn)
    data[actor_id] = rows[-int(P_["most"]):]
    ws.store.save_act_pending(data)
    if not road:
        ws.advance(int(P_["minutes"]))
    ws.narrate(f"THE GAME HAS NOT DECIDED YET: the player begins what they attempt ({world_improv.what_of(words or text)}). Show only the "
               "attempt beginning, as it would be seen: never how it turns out, and nothing it would change.", text)


def waiting(ws, actor_id: str) -> list[dict]:
    return ws.store.load_act_pending().get(actor_id) or []


def take_up(ws, actor_id: str, text: str) -> None:
    """(f596) At the next input, before its line is read: the oldest act this character left waiting is ruled on, or lapses (they have
    left the place, or it has waited past lapse_hours), or after its tries is told as come to nothing and counted as a ruling that
    failed. One a line. `text` is the new line, never handed the narrator for the waiting act: the act's own words are."""
    from engine import targets, world_improv
    P_ = A["pending"]
    data = ws.store.load_act_pending()
    rows = data.get(actor_id) or []
    if not rows:
        return
    row = rows[0]
    what = world_improv.what_of(row["words"] or row["text"])
    since = int(ws.minutes) - int(row.get("minute", ws.minutes))
    if row["place"] != ws.player_of(actor_id).location or since > int(P_["lapse_hours"]) * 60:
        _end(ws, actor_id, data, row, "lapsed: " + ("the character left the place" if row["place"] != ws.player_of(actor_id).location else "it waited too long"),
             f"THE GAME HAS DECIDED: what the player began earlier ({what}) was left unfinished; it came to nothing. Tell how it was left.")
        return
    road = row.get("road")
    if road:
        from engine import road_aid_writes, road_rescue
        road_aid_writes.authorize_attempt(ws, actor_id)
        if road_rescue.option(ws, actor_id) != road:
            _end(ws, actor_id, data, row, "need no longer available", "The earlier attempt has lapsed. It changed nothing.")
            return
    # (c210) Aimed at the holder when it began, and the need here still theirs: re-asked with it told, never from the new line's step.
    offered = present_need(ws, actor_id, row["holder"]) if not road and row.get("holder") else None
    shown = road or offered
    if shown and shown["condition"]:
        from engine import road_relief
        verdict = road_relief.allowed(ws, actor_id, shown, row["text"])   # (c210) on the stored words, never the new line's
        if verdict is None:
            missed(ws, actor_id)
            return
        if verdict is not True:
            shown = {**shown, "condition": ""}
    road_shown, offered_shown = (shown, None) if road else (None, shown)
    T = targets.targets_for(ws, actor_id)
    r = ask(ws, actor_id, T, row["words"], row["text"], road=road_shown, offered=offered_shown)
    if r is None:
        missed(ws, actor_id)
        return
    data[actor_id] = rows[1:]
    ws.store.save_act_pending(data)
    when = "the attempt they began a moment ago," if since <= int(P_["moment_minutes"]) else "the attempt they began earlier,"
    decide(ws, actor_id, T, r, True, row["words"], row["text"], continuing=when, road=road_shown, offered=offered_shown,
           nth=int(row.get("nth", 0)))


def missed(ws, actor_id: str) -> None:
    """(f596) A try at the oldest waiting act did not stand (no ruling, or its operation failed for any reason): one of its tries spent,
    in an operation of its own; past them it is told as come to nothing and counted as a ruling that failed."""
    from engine import world_improv
    data = ws.store.load_act_pending()
    rows = data.get(actor_id) or []
    if not rows:
        return
    row = rows[0]
    row["tries"] = int(row.get("tries", 0)) + 1
    if row["tries"] >= int(A["pending"]["tries"]):
        what = world_improv.what_of(row["words"] or row["text"])
        _end(ws, actor_id, data, row, f"no ruling after {row['tries']} tries",
             f"THE GAME HAS DECIDED: what the player began ({what}) comes to nothing in the end: it peters out, unfinished, and nothing is "
             "changed by it. Tell how it ends.")
        return
    ws.store.save_act_pending(data)


def _end(ws, actor_id: str, data: dict, row: dict, why: str, telling: str) -> None:
    """A waiting act ended without a ruling: let go, counted as a ruling that failed, and told ending in its own words."""
    from engine import refusals
    data[actor_id] = [x for x in data.get(actor_id) or [] if x is not row]
    ws.store.save_act_pending(data)
    refusals.note("ruling_failed", row["text"], why, row["place"], ws.store.meta.turn)
    ws.narrate(telling, row["text"])


def _to_make(ws, actor_id: str, r) -> list:
    """Skip goods the validated ruling can use from the ground or the character's pack."""
    from engine import objects
    fresh = []
    carried = kit_held(ws, actor_id)
    for n in r.needs:
        if n.kind == "thing" and objects.find(objects.here(ws.store, ws.player_of(actor_id).location, ws.minutes), n.name) is not None:
            continue
        if n.kind == "thing" and _good_of(n.name) in carried:      # (f706) the good they carry is the one it uses: none is made
            continue
        fresh.append(n)
    return fresh


def denied(ws, actor_id: str, n) -> bool:
    """(f839) Whether a need (a thing or a person) is what a step of this line was refused or failed to get, by the game's own test
    that two names are one thing (engine/objects.py same_thing): a person's own name by its words alone, a look or a trade and a
    thing by their head word too."""
    if n.kind not in ("thing", "person", "own"):
        return False
    from engine import objects
    for x in earlier(ws, actor_id):
        if n.kind in ("thing", "own") and any(objects.needs_failed_item(w, n.name) for w in x["things"]):   # (f895) as a thing is
            return True
        if n.kind == "person" and (any(objects.same_thing(w, n.name, head=False) for w in x["names"])
                                   or any(objects.same_thing(w, n.name) for w in x["looks"])):
            return True
    return False


def not_got(ws, actor_id: str, r):
    """(f839) A need the act would make that this line already tried for and did not get; None when none."""
    return next((n for n in _to_make(ws, actor_id, r) if denied(ws, actor_id, n)), None)


def make_needs(ws, actor_id: str, r) -> list[str]:
    """What the world must hold for the act and does not yet (engine/ruling.py make_room), never made twice (_to_make), and never what a
    step of this line was refused or failed to get (f839)."""
    from engine import ruling
    fresh = [n for n in _to_make(ws, actor_id, r) if not denied(ws, actor_id, n)]
    return ruling.make_room(ws, actor_id, r.model_copy(update={"needs": fresh})) if fresh else []


def own_alone(T, v: Checked) -> bool:
    """(f896) Whether a checked ruling (v) uses only rows of what is the character's and here: every code of its uses an a or y row, and
    no change of it, kept or dropped, aimed at one of them (a change dropped on one leaves the act as today, refused)."""
    from engine import targets
    uses = list(v.ruling.uses)
    own = targets.own_codes(T, uses)
    aimed = {t.code for ch in [*v.ruling.changes, *(ch for ch, _ in v.dropped)] if (t := T.get(ch.target)) is not None}
    return bool(uses) and len(own) == len(uses) and not aimed & set(own)


def _said(T, ch) -> str:
    t = T.get(ch.target)
    name = (t.line.split(":")[0].split(" (")[0] if t else ch.target)
    return f"{name}: {ch.becomes.replace('_', ' ')}" + (f" {ch.state}" if ch.state else "")


def resolve(ws, actor_id: str, T, v: Checked, words: str, text: str, made: list[str], *, placement=None, opening=None,
            projection="", continuing="", road=None, coin_used="", used=(), said="") -> str:
    """The roll and what came of it. A plain yes needs no roll; a cost is rolled on the ruling's check and how hard it is. A strong
    success counts as such only when a real thing enables it (the owner, 2026-11-11); a partial success makes only what can be half
    made (a part's state, for less time). The narrator is told what changed and what the engine refused, never to show the latter.
    The act is a deed when anything was at stake, made or changed. Returns the degree."""
    from engine import act_outcome, checks, ruling, world_improv
    from engine.domain_events import Acted
    from ui import console
    r = v.ruling
    if road:
        from engine import road_relief, road_rescue
        if road["helped"] or road_rescue.option(ws, actor_id) != road:
            return act_outcome.unsupported(ws, actor_id, T, [])
        if not road_relief.granted(actor_id, road["condition"], text):   # (c210) refused before the die, as remove would refuse after it
            return act_outcome.unsupported(ws, actor_id, T, [])
    c = ws.player_of(actor_id).character
    what = world_improv.what_of(words or text)
    if opening is not None:
        from engine import registered_opening
        _, reason = registered_opening.check(ws, actor_id, opening)
        if reason:
            ws.refuse_for(actor_id, reason)
            return ""
    moment = projection or act_outcome.private_action(text, T, A["private_actions"])
    if not moment:
        moment = act_outcome.addressed_step(ws, actor_id, T, text)
    if not moment and ws.step and ws.step.kind == "talk" and getattr(ws.step, "force", False):
        spoken = getattr(ws.step, "speech", "")
        if spoken and re.fullmatch(r'[^"“”]+[.!?]\s+["“]' + re.escape(spoken.rstrip(".!?")) + r'[.!?]?["”]', text):
            moment = "speak"
    if not moment and v.body and v.body.kind:
        from engine import body
        moment = f"{v.body.kind.replace('_', ' ')} ({v.body.size:g} {body.K[v.body.kind]['unit']})"
    by_held = bool(used) and not (moment or r.changes or made or r.place_effect or v.without)
    names = list(dict.fromkeys(plain for _, plain in used))           # (f894) each plain name once, in the order used
    if by_held:
        moment = "use your " + " and ".join(names)                     # (f894) the narrator is told only the use (c187, c201)
    by_coin = bool(coin_used) and not (moment or r.changes or made or r.place_effect or v.without)
    if by_coin:
        moment = coin_used                           # (f893) the player's coin used and nothing else: the step's own words
    by_own = bool(A.get("own_rows")) and not (moment or r.changes or v.dropped or made or r.place_effect or v.without or used
                                              or coin_used or road or placement or opening) and own_alone(T, v)   # (f896) a dropped change: refused as today
    if by_own:
        moment = world_improv.what_of(said or words or text)   # (f896) what is theirs used alone: the step's own words, the narrator's only
    if not (road or placement or opening or r.place_effect or moment or v.without or made or r.changes):
        return act_outcome.unsupported(ws, actor_id, T, v.dropped)
    rolled = not (r.sense == "yes" and not r.stakes.check)
    if not rolled:
        degree = "success"
    else:
        odds = ruling.odds(ws, actor_id, "attempt", {"check": r.stakes.check, "hard": r.stakes.hard})
        degree, _ = checks.roll(odds, ws.rng, c=c)
    if degree == "strong success" and not v.enabled:
        degree = "success"
    if road:
        success = degree in ("success", "strong success")
        cost = ""
        if success:
            if not road_rescue.remove(ws, actor_id, road["condition"], text):
                return act_outcome.unsupported(ws, actor_id, T, [])
            ws.advance(int(A["success_minutes"]))
        elif degree == "partial":
            ws.advance(int(A["partial"]["minutes"]))
        else:
            failure = A["fails"][r.fail]
            cost = " " + failure["text"] + fail(ws, actor_id, T, r, failure)
        road_rescue.show_status(road["need"], success)
        ws.notice(Acted(minute=ws.minutes, place=road["stop"], what=road_rescue.attempt_status(degree), degree=degree, by=actor_id,
                        changes=("overcome",) if success else (),
                        heat=0.0 if success or degree == "partial" else float(A["fails"][r.fail].get("heat", 0))))
        road_rescue.tell_attempt(ws, text, degree, cost)
        return degree
    if opening is not None:
        minutes = A["success_minutes"]
        if degree not in {"success", "strong success"}:
            missed = A["partial"] if degree == "partial" else A["fails"].get(r.fail, A["fails"]["time_lost"])
            minutes = missed.get("minutes", 0)
        return registered_opening.finish(ws, actor_id, opening, degree, int(minutes))
    falls = v.body is not None and v.body.how == "fall"
    drop = fell(ws, actor_id, v.body, degree) if falls else ""      # (f623) made however it goes, and paid for
    worked = degree in ("success", "strong success", "partial")
    if placement:
        from engine import markers
        if degree in ("success", "strong success"):
            fact = markers.place_marker(ws, actor_id, *placement)
        else:
            cost = fail(ws, actor_id, T, r, A["fails"][r.fail], health=not falls) if not worked else ""
            fact = markers.words("failed") + cost
        ws.notice(Acted(minute=ws.minutes, place=ws.player_of(actor_id).location, what=what, degree=degree, by=actor_id))
        console.narrate(fact)
        ws.remember_narration(fact)
        return degree
    changes = list(r.changes) if worked else []
    refused = [(ch, why) for ch, why in v.dropped]
    if degree == "partial":
        half, gone = [], set()
        for ch in changes:                           # (f823) in order: a state kept only while what it needs stood
            why = "it only half worked" if ch.becomes != "state" else "it needs a change that did not hold" if set(ch.needs) & gone else ""
            if why:
                refused.append((ch, why))
                gone.add(ch.n)
            else:
                half.append(ch)
        changes = half
    F = A["fails"].get(r.fail) or A["fails"][next(iter(A["fails"]))]
    no = {ch.becomes for ch, _ in refused} | {ch.state for ch, _ in refused if ch.state}
    if config.LODGING_AGREEMENTS and any(ch.becomes == "mended" for ch in r.changes):
        # (c155) Force used for a repair cannot publish a second, contradictory break or rumor.
        no.update(("broken", "destroyed"))
    proposed = bool(getattr(r, "place_effect", None))
    # (c201) Record only changes the writer made; situation rulings retain their deed's sequence number.
    local = [ch for ch in changes if "." not in ch.target]
    situations = [ch for ch in changes if "." in ch.target]
    effects = []
    applied = []
    told = apply(ws, actor_id, T, local, degree, check=r.stakes.check, effects=effects, applied=applied) if local else []
    method = moment or (ruling.C[v.without]["without"]["told"] if v.without else "")
    if worked and not (method or proposed or told or situations or made or drop):
        return act_outcome.unsupported(ws, actor_id, T, refused)
    if (rolled and (method or not worked)) or proposed:
        console.ledger(f"Attempt: {degree.replace('_', ' ')}")
    if (rolled or applied or situations or made or drop) and not (proposed and worked and not (applied or situations or made or drop)):
        details = told + [_said(T, ch) for ch in situations] + made
        deed = " ".join(details) or method or "an attempt"
        if not worked:
            deed = world_improv.what_of(text)
        ws.notice(Acted(minute=ws.minutes, place=ws.player_of(actor_id).location, what=deed, degree=degree, by=actor_id,
                        changes=tuple(ch.becomes for ch in applied + situations), heat=0.0 if worked else float(F.get("heat", 0) or 0),
                        considered=tuple(t.ref for t in T.rows if t.kind == "situation")))
    if situations:
        seq = int((ws.store.load_world_state() or {}).get("seq") or 0)
        told += apply(ws, actor_id, T, situations, degree, seq, r.stakes.check)
    room = (" THE WORLD NOW HOLDS (made for this, and real from now on; show it): " + "; ".join(made) + ".") if made else ""
    lasting = (" WHAT IS DIFFERENT NOW (real from now on; show it): " + " ".join(told)) if told else ""
    nots = (" WHAT DID NOT HAPPEN (the game refused it; never show it happening): " + "; ".join(_said(T, ch) for ch, _ in refused) + ".") \
        if refused and worked else ""
    lack = ""
    if v.without:                                    # (f618) how it is done by one who lacks the power it would take
        W = ruling.C[v.without]
        lack = f" THEY DO NOT HAVE THIS POWER: {W['about']}. They do it {W['without']['told']}. Tell it that way, never as that power."
    if degree in ("success", "strong success"):
        ws.advance(int(A["success_minutes"]))
        if effects:
            from scenes import lodging_agreement
            for evidence in effects:
                if evidence.effect == "mended":
                    lodging_agreement.settle_object(ws, evidence)
    if worked and proposed:
        # (c181) A ruling's success prose can already assert its unconfirmed consequence.
        if degree == "partial":
            ws.advance(int(A["partial"]["minutes"]))
        if room or lasting or drop:
            act_outcome.tell(ws, (room + lasting + drop).strip())
        world_improv.offer_effect(ws, actor_id, T, r, text, degree, no)
        return degree
    if worked:
        if ws.step is not None and moment and not (told or made or falls or v.without):
            ws.step._improv_personal = True  # (c201) A private action supplies no change to a road stop.
        if degree == "partial":
            ws.advance(int(A["partial"]["minutes"]))
        if not rolled:
            if told or made:
                console.note(" ".join(told + made))
            elif moment and not by_own:              # (f896) Q66 a: what is theirs used alone has no line of its own; the passage tells it
                from engine import told as wording
                turn = ws.store.meta.turn
                console.note(wording.say("coin_used", turn) if by_coin
                             else wording.say("held_used" if len(names) == 1 else "held_used_many", turn,
                                              thing=" and ".join(names)) if by_held
                             else wording.say("act_done", turn, what="you " + moment))
        outcome = "half works" if degree == "partial" else "WORKS" if method else "was resolved"
        subject = f"the attempt to {method}" if method else "the attempt"
        if v.without:
            subject = "the stand-in"
        event = f"THE GAME HAS DECIDED: {continuing + ' ' if continuing else ''}{subject} {outcome}. Show only what is established and nothing beyond it."
        if not (told or made or drop):
            event += " Nothing lasting is different. Nothing is gained that was not there."
        act_outcome.tell(ws, event + lack + room + lasting + nots + drop)
        return degree
    cost = fail(ws, actor_id, T, r, F, health=not falls)
    ws.narrate(f"THE GAME HAS DECIDED: what the player attempts ({world_improv.what_of(text)}) FAILS: {F['text']}. Show the failure as it happens and what it "
               "costs them, and stop there; nothing it was meant to change has changed, no one gives them anything, and nobody speaks "
               "beyond a look or a word." + room + cost + drop, text)
    return degree


def fail(ws, actor_id: str, T, r, F: dict, health: bool = True) -> str:
    """What a failure costs (act.yaml fails): time, health, the thing relied on broken. Returns what the narrator is told of it.
    (f623) `health` False: a fall has already taken what the landing cost."""
    from engine import objects, pools
    c = ws.player_of(actor_id).character
    ws.advance(int(F.get("minutes", 0) or 0))
    out = ""
    if health and F.get("health_pct"):
        top = pools.maximum(c, "health")
        c.health = max(1.0, pools.current(c, "health") - top * float(F["health_pct"]) / 100)
        ws.store.save_player(ws.player_of(actor_id))
    if F.get("breaks"):
        for u in r.uses:
            t = T.get(u)
            e = ws.store.load_entity(t.ref) if t is not None and t.kind == "object" else None
            if e is not None and e.state == "here":
                objects.change(ws.store, e, "broken", ws.minutes, "gave way")
                out = f" {e.name} breaks."
                break
    return out


def feature_state(change):
    return change.state if change.becomes == "state" else {"open": "opened", "closed": "barred"}.get(change.state, "")


def apply(ws, actor_id: str, T, changes, degree: str, seq: int = 0, check: str = "", *, effects=None, applied=None) -> list[str]:
    """Each checked change written through the game's own writers; returns what the narrator is told is different now."""
    from engine import entities, features, objects
    store = ws.store
    told: list[str] = []
    sits: dict[str, list] = {}
    for ch in changes:
        t = T.get(ch.target)
        if t is None:
            continue
        if t.code.startswith("s") and "." in t.code:
            sits.setdefault(t.code.split(".")[0], []).append(ch)
            continue
        before = len(told)
        if t.kind == "part":
            e = store.load_entity(t.ref)
            word = feature_state(ch)
            said = features.change(ws, e, word, degree) if e is not None and word else ""
            if said:
                told.append(said)
        elif t.kind == "object":
            e = store.load_entity(t.ref)
            if e is None:
                continue
            if ch.becomes == "moved":
                to = T.get(ch.to)
                objects.displace(store, e)
                e.data["part"], e.data["touched"] = to.ref, int(ws.minutes)
                store.save_entity(e)
                told.append(f"{e.name} is at {to.line.split(':')[0]} now.")
            else:
                to = {"broken": "broken", "mended": "here", "found": "here", "hidden_here": "hidden", "destroyed": "destroyed"}[ch.becomes]
                if to != e.state and to in (entities.L["object"].get("moves") or {}).get(e.state, []):
                    proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)
                    if proof and effects is not None:
                        effects.append(proof)
                    told.append(f"{e.name} is {'hidden away' if ch.becomes == 'hidden_here' else ch.becomes} now.")
        elif t.kind == "person":
            told += _person(ws, actor_id, t, ch)
        if applied is not None and len(told) > before:
            applied.append(ch)
    for scode, chs in sits.items():
        told += _situation(ws, actor_id, T, scode, chs, degree, seq, check)
    return [x for x in told if x]


def _person(ws, actor_id: str, t, ch) -> list[str]:
    """One outside a situation moved in what they believe, feel or will do toward the one who acted (as a situation's person is)."""
    from engine import circumstance, regard, situation_parts
    RU = situation_parts.S["rulings"]
    n = ws.npc_by_id(t.ref)                          # the scene's own copy, which it saves: never one it would save over
    if n is None:
        return []
    w, now, key = ch.becomes, int(ws.minutes), f"act:{t.ref}:{ws.minutes}:{ch.n}"
    if w in ("believes", "doubts"):
        situation_parts.keep_belief(n, actor_id, w, key, f"act:{t.ref}", now)
    elif w in ("afraid", "angry", "grateful"):
        circumstance.set_mood(n, situation_parts._pick(RU["moods"][w], key), now, f"act:{actor_id}")
    else:
        regard.step(n, actor_id, int(RU["trust"]) * (1 if w == "warmer" else -1), "an act", about=f"act:{w}", minute=now)
    ws.store.save_npc(n)
    from engine import operation
    operation.touched(n.id, w)                       # (f824) the step's record of who its ruling changed, for the law
    return [f"{n.label(actor_id)} is {w} now."]


def _situation(ws, actor_id: str, T, scode: str, chs, degree: str = "success", seq: int = 0, check: str = "") -> list[str]:
    """A situation's parts changed through its own writer (engine/situation_parts.py keep_changes)."""
    from engine import situation_parts
    state = ws.store.load_world_state() or {}
    th = next((x for x in state.get("threads", []) if x["id"] == T.get(scode).ref), None)
    if th is None:
        return []
    rows, act_ = part_rows(scode, chs, check), acted(ws, actor_id, degree, seq)
    situation_parts.keep_changes(ws, state, th, act_, rows)
    after = situation_parts.follow(ws.store, state, th, ws.minutes)   # (f619) what follows from it, the narrator told with the rest
    from engine import events
    events.read_end(ws, state, th, "by what was done")      # (f598) whether it is over is the world's to say
    ws.store.save_world_state(state)
    out = []
    for part, word in [(r_["part"], r_["becomes"]) for r_ in rows] + [(i + 1, w) for i, w in after if w]:
        t = T.get(f"{scode}.{part}")
        if t is not None:
            out.append(f"{t.line.split(' (p')[0]} ({word})")
    return out


def part_rows(scode: str, chs, check: str = "") -> list[dict]:
    """An act's changes to one situation as its own writer takes them (situation_parts.keep_changes), each part by its number."""
    idx = lambda code: int(code.split(".")[1]) if code.startswith(scode + ".") else 0
    return [{"n": ch.n, "part": idx(ch.target), "who": idx(ch.who), "becomes": ch.becomes,
             "because": _because(ch, check), "hand": check in A["hand_checks"], "about": idx(ch.about),
             "needs": list(ch.needs)} for ch in chs]          # (f823) every need, outside the situation too: its rule is told which held


def acted(ws, actor_id: str, degree: str = "success", seq: int = 0) -> dict:
    """The act an attempt was, to a situation's rules."""
    return {"kind": "acted", "by": actor_id, "npc": "", "witnesses": sorted(n.id for n in ws.present), "place": ws.player_of(actor_id).location,
            "coin": 0, "item": "", "count": 1, "degree": degree, "words_only": False, "seq": seq or None, "force_by_change": True}
