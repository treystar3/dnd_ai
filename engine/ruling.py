"""(f395) The dungeon master's ruling (GOAL.md; BUILD_PLAN.md: RULE, MAKE ROOM, STAKES, SAY NO).

A good dungeon master listens to what a player tries and rules on it: does it make sense here, for this character, in this world? What
must exist for it? What does it cost? When it makes sense and the world does not hold it yet, the world grows to hold it; when it does
not, the world says no in its own words, and nothing is made or broken. "Investigate further into the cave" is met with more cave; "I
grow wings and fly away" is not.

The model rules on sense: it is the dungeon master's imagination and judgement. The engine is the rulebook and memory, and may refuse a
yes on four grounds only:
  means        a yes that needs a capability the character lacks (data/rules/capabilities.yaml) is a no: no wings without something
               that grants flight, whatever the model says;
  consistency  nothing made may contradict what is established (a part of the place that is gone, a person who is dead);
  kind         every addition fits a template: a kind of part, a role; the engine writes every number;
  budget       the world grows outward from the player at a measured pace (engine/features.py budgets; people appearing, per place
               and day).
It asks only past the fast path: an improvised act (the interpreter's `other`). Ordinary play never waits on it."""
from __future__ import annotations

import random
import re
from pathlib import Path

import yaml
from core import yamlio

from ui import console

ROOT = Path(__file__).resolve().parent.parent
C = yamlio.safe_load((ROOT / "data" / "rules" / "capabilities.yaml").read_text(encoding="utf-8"))
ATTRS = ("strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma")
HARD = {"easy": 20, "fair": 0, "hard": -20, "": 0}
HARDER = ("easy", "fair", "hard")                    # (f618) each harder than the one before
APPEAR_PER_DAY = 2

SYSTEM = """You are the dungeon master of a fantasy role-playing game. A player has said what their character tries. You rule on it the
way a good dungeon master does at the table: if it makes sense here, for this character, in this world, the world makes room for it; if
not, it does not happen.

Rule with:
  sense:    "yes"  - it makes sense and they can simply do it with what they have (walk on, call out, look closely, sit down).
            "cost" - it makes sense, but it takes time, effort or skill, or carries a risk (climbing, digging, swimming, sneaking).
            "no"   - it does not make sense in this world or for this character: impossible for anyone (summoning a dragon from
                     nothing, conjuring gold, making the sun set), or it needs a power they do not have.
  why:      one short line, in the world's terms.
  needs:    what the world must hold for it to happen that is NOT already listed under PARTS OF THIS PLACE or PEOPLE HERE: a part of the
            place (kind "feature": a ledge, a tunnel, a pool), a person (kind "person", with a role from ROLES when one fits), a
            thing (kind "thing": a loose rock, a rope left behind), or a way (kind "way": a passage onward). Only what it cannot happen
            without; at most two; nothing already listed; never treasure, magic items or creatures to fight - the game decides those.
            Each: name (short, "the high ledge"), what (one sentence of what it is), where (where it is from the player).
  requires: the names from CAPABILITIES the attempt needs, whether or not the character has them. Most attempts need none.
  stakes:   check - one of CHECKS, or an attribute, when chance decides it; hard - easy, fair or hard. Leave empty for a plain yes.
  changes:  what the attempt, if it works, makes lastingly different about a part of the place (one listed, or one under needs): part
            (its name; empty for where the player stands) and becomes (one of BECOMES): a tunnel blocked, a chamber lit, a way cleared.
            Most attempts change nothing that lasts; leave it empty then.
  answer:   for a no only: what happens instead, in the world, second person, as it would be seen.
  instead:  for a no only: one or two things they could try that would make sense.
Respond only with JSON matching the schema."""


def the_name(name: str) -> str:
    """(f421) 'the' and a part's name, with whatever article it came with taken off first: 'the a secluded nook' reached the page."""
    return "the " + re.sub(r"^(?:the|a|an)\s+", "", name.strip(), flags=re.I).strip()


def _person_status(ws, actor_id: str, label: str) -> tuple[str, str]:
    """(c100) A proper name outranks even a local double's epithet. A familiar description belongs to this character."""
    from engine import presence, regard
    present = {n.id: n for n in presence.people_for(ws, actor_id)}
    rows = {r.id: r for r in ws.store.npc_rows(called=label)}
    names = {nid: r.name for nid, r in rows.items()}
    names.update((nid, n.name) for nid, n in present.items())
    here = set(present)
    actor = ws.player_of(actor_id)
    for member in actor.party:
        if not member.get("npc") and not member.get("id"):
            continue
        nid = member.get("npc") or "hire:" + member["id"]
        names.setdefault(nid, member.get("name", ""))
        if presence.hire_here(actor, member, assisting=True):
            here.add(nid)
    head = re.split(r",|\s+(?:of|from|for|by|with|to)\s+", label, maxsplit=1)[0].strip()
    named = []
    for nid, canonical in names.items():
        full = canonical.casefold()
        first = full.partition(" ")[0]
        for rank, name in ((2, full), (1, first)):
            if name and (label == name or head == name or head.endswith(" " + name)):
                named.append(((rank, len(name)), nid))
                break
    if named:
        best = max(rank for rank, _ in named)
        matches = [nid for rank, nid in named if rank == best]
        if len(matches) == 1:
            nid = matches[0]
            row = rows.get(nid)
            if row and row.gone:
                if row.name.casefold() == label or regard.of(ws.store.load_npc(nid), actor_id).name_known:
                    return "gone", row.name
            elif nid in here:
                return "here", nid
        return "unavailable", ""
    # (c210) When no name decides, a model copying someone's id means that person: identity by id, as given or spaced.
    by_id = next((nid for nid in here if label.casefold().replace(" ", "_") == nid.casefold()), None)
    if by_id is not None:
        return "here", by_id
    local = {n.id for n in present.values() if _same(n.epithet, label)}
    local.update(r.id for r in rows.values() if not r.gone and r.id in here and _same(r.epithet, label))
    if not local:
        local = {n.id for n in present.values() if _same(n.role.replace("_", " "), label)}
    if len(local) == 1:
        return "here", next(iter(local))
    if local:
        return "unavailable", ""
    for row in rows.values():
        if row.met_player and _same(row.epithet, label) and regard.of(ws.store.load_npc(row.id), actor_id).met:
            return "unavailable", ""
    return "new", ""


def _person_needs(ws, actor_id: str, r):
    """(c100) Settle every person before making anyone or spending the place's remaining appearance slots."""
    pending = []
    additions = set()
    for need in r.needs:
        if need.kind != "person":
            pending.append(need)
            continue
        name = the_name(" ".join(need.name.split())).removeprefix("the ").casefold()
        status, who = _person_status(ws, actor_id, name)
        if status == "here":
            continue
        if status == "gone":
            return [], {"answer": f"{who} is gone from the world.", "why": "they are gone", "instead": r.instead}
        if status == "unavailable":
            return [], {"answer": "Nobody comes.", "why": "no single person here answers to that name", "instead": []}
        if name not in additions:
            additions.add(name)
            pending.append(need)
    if additions and appeared_today(ws, actor_id) + len(additions) > APPEAR_PER_DAY:
        return [], {"answer": "Nobody comes.", "why": "no more people appear here today", "instead": r.instead}
    return pending, None


def request(ws, actor_id: str, words: str, text: str) -> str:
    from engine import features, inventory
    mine = ws.player_of(actor_id)
    c, place = mine.character, ws.world.places[mine.location]
    parts = features.lines(ws) or ["(none known)"]
    people = [f"{n.label(actor_id)} ({n.role.replace('_', ' ')})" for n in ws.present][:8] or ["no one"]
    gear = ", ".join(i.name for i in c.equipment.values())[:200] or "nothing"
    pack = ", ".join(inventory.label(i) for i in c.inventory[:12]) or "nothing"
    abilities = ", ".join(a.name for a in c.actives[:12]) or "none"
    caps = "\n".join(f"  {k}: {v['about']}" for k, v in C.items())
    have = ", ".join(sorted(means_of(ws, actor_id))) or "none"
    from engine import checks
    last = ws.recent_narration[-1] if ws.recent_narration else "(none)"
    return (f"PLACE: {place.name} ({place.type}{', ' + place.biome if place.biome else ''}{', dangerous' if place.danger else ''})\n"
            f"PARTS OF THIS PLACE:\n" + "\n".join(f"  - {p}" for p in parts) + "\n"
            f"PEOPLE HERE: {', '.join(people)}\n"
            f"THE CHARACTER: level {c.level} {c.custom_class or c.archetype.value}; carries {gear}; in the pack {pack}; abilities {abilities}\n"
            f"WHAT THEY CAN DO BEYOND THE ORDINARY: {have}\n"
            f"CAPABILITIES:\n{caps}\n"
            f"CHECKS: {', '.join(sorted(checks.CHECKS))}, or an attribute ({', '.join(ATTRS)})\n"
            f"BECOMES: {', '.join(features.F['becomes'])}\n"
            f"ROLES: {', '.join(ws.world.invented_roles())}\n"
            f"THE LAST PASSAGE: {last}\n\n"
            f"THE PLAYER TRIES: {words}\nTHEIR WORDS: \"{text}\"")


def means_of(ws, actor_id: str) -> set[str]:
    """What the character can do beyond the ordinary: the story's and items' gifts, their abilities' field uses, their people."""
    c = ws.player_of(actor_id).character
    have = set(getattr(c, "capabilities", []) or [])
    fields = {getattr(a, "field_use", "") for a in c.actives}
    effects = {getattr(a.effect, "value", str(a.effect)) for a in c.actives}
    element = ((getattr(c, "look", None) or {}).get("look") or {}).get("element", "")
    for cap, spec in C.items():
        g = spec.get("grants") or {}
        if fields & set(g.get("field", [])) or effects & set(g.get("ability_effect", [])) \
                or (getattr(c, "people", "") in g.get("people", [])) or (element and element in g.get("look_element", [])):
            have.add(cap)
    return have


def standing(have: set[str], r) -> tuple[str, str, dict | None]:
    """(f618) A ruling as the engine takes it for what the character can do beyond the ordinary, on either path: (how, the capability,
    the stakes). "has": nothing it requires is lacked, and it is as ruled. "lacks": it requires a capability they lack that nothing
    stands in for: a no. "stand_in": every capability it requires and they lack has something that stands in for it (capabilities.yaml
    `without`): a cost on the first one's check, at the hardest of their difficulties and the ruling's own. A no is read the same
    way, by the power it says it wants."""
    lacked = [cap for cap in r.requires if cap in C and cap not in have]
    if not lacked:
        return "has", "", None
    bare = [cap for cap in lacked if not C[cap].get("without")]
    if bare:
        return "lacks", bare[0], None
    own = getattr(getattr(r, "stakes", None), "hard", "") or ""
    hard = max([C[cap]["without"]["hard"] for cap in lacked] + ([own] if own in HARDER else []), key=HARDER.index)
    return "stand_in", lacked[0], {"check": C[lacked[0]]["without"]["check"], "hard": hard}


def settled(ws, actor_id: str, r, feat=None):
    """(f618, f623) The road's ruling as the engine takes it for the one who tries: what lacking a power means, then what their body can
    do of the feat read for the attempt (f624: a reading of its own, engine/body.py). A no stays a no; a feat past the body's limit,
    or a drop that would hurt, is no way through."""
    from engine import body
    have = means_of(ws, actor_id)
    how, _, stakes = standing(have, r)
    if how == "stand_in":
        r = r.model_copy(update={"sense": "cost", "stakes": type(r.stakes)(**stakes)})
    elif how == "lacks":
        r = r.model_copy(update={"sense": "no"})
    if r.sense == "no":
        return r
    j = body.judge(body.of_character(ws.player_of(actor_id).character), have, r, feat)
    if j.how in ("nearly", "past", "fall"):
        return r.model_copy(update={"sense": "no"})
    return body.with_effort(r, j) if j.how == "effort" else r


def ask(ws, actor_id: str, words: str, text: str):
    """The model's ruling, or None when it cannot give one (on the road, pressing on past an obstacle: f603)."""
    from engine import checks, features
    from llm.contracts import Ruling
    from llm.gateway import LLMError, generate
    try:
        return generate("ruling", SYSTEM, request(ws, actor_id, words, text), Ruling, temperature=0.3, max_tokens=500,
                        validation_context={"capabilities": list(C), "checks": sorted(checks.CHECKS) + list(ATTRS), "roles": ws.world.invented_roles(),
                                            "becomes": list(features.F["becomes"])})
    except LLMError as e:
        console.debug(f"ruling: none ({e})")
        return None


def verdict(ws, actor_id: str, r) -> dict:
    """The engine's checks on a ruling: {ok, answer, instead, why}. A no from the model stands; a yes may be refused on the engine's
    grounds only."""
    how, cap, _ = standing(means_of(ws, actor_id), r)  # (f618) a stand-in's stakes are the caller's to roll
    here = ws.player_of(actor_id).location
    if r.sense == "no" and how != "stand_in":
        return {"ok": False, "answer": r.answer, "instead": r.instead, "why": r.why or "it does not make sense here"}
    if how == "lacks":
        return {"ok": False, "answer": C[cap]["lacking"], "instead": r.instead, "why": f"needs {cap}, which they do not have"}
    from engine import features
    needs, refusal = _person_needs(ws, actor_id, r)
    if refusal:
        return {"ok": False, **refusal}
    for n in needs:
        if n.kind in ("feature", "way"):
            e = features.find(ws, n.name)
            name = the_name(n.name).lower()
            gone = None if e is not None else next((x for x in ws.store.find_entities(kind="feature", place=here)
                                                     if x.state == "gone" and x.name.lower() == name), None)
            if gone is not None:                       # a part that fell in or was lost is not called back by asking for it
                return {"ok": False, "answer": f"{gone.name[0].upper() + gone.name[1:]} is gone.", "instead": r.instead, "why": "it is gone"}
            if e is None and not features.room(ws, here):
                return {"ok": False, "answer": f"There is no {n.name.removeprefix('the ')} here, and nowhere it could be.", "instead": r.instead,
                        "why": "the place holds all it can"}
    for ch in r.changes:                               # a change to a part this place does not have, and that is not being made, is no change
        if ch.part and features.find(ws, ch.part) is None and not any(features.find(ws, n.name) is None and _same(n.name, ch.part) for n in r.needs):
            ch.part = "-"
    return {"ok": True, "answer": "", "instead": [], "why": r.why, "needs": needs}


def _same(a: str, b: str) -> bool:
    norm = lambda s: re.sub(r"^(the|a|an)\s+", "", (s or "").strip().lower())
    return norm(a) == norm(b)


def appeared_today(ws, actor_id: str) -> int:
    """People who appeared for an attempt at this place today (the pace: a place does not fill with whoever is called for)."""
    from engine import clock
    return len((ws.__dict__.get("_appeared") or {}).get((ws.player_of(actor_id).location, clock.day(ws.minutes)), []))


def make_room(ws, actor_id: str, r) -> list[str]:
    """What the world now holds that it did not, made for the attempt: parts of the place (kept, linked to where the player stands), a
    person (made by the engine: name, people, gender; the model's words only say what they are), a thing (engine/objects.py, its words
    kept on the place)."""
    from engine import features, ledger
    here = ws.player_of(actor_id).location
    out = []
    needs, refusal = _person_needs(ws, actor_id, r)
    if refusal:
        return []
    for n in needs:
        if n.kind in ("feature", "way"):
            if features.find(ws, n.name) is not None:
                continue
            named = features.named_part(n.name) or features.named_part(f"the {n.name.removeprefix('the ')}")
            kind = named[1] if named else ("tunnel" if n.kind == "way" else features.kinds_here(ws.world.places[here])[0])
            name = named[0] if named else the_name(n.name)
            e = features.adopt(ws, here, name, kind, "ruled")
            if e is not None:
                if n.what:
                    e.data["what"] = n.what.strip()
                    ws.store.save_entity(e)
                out.append(f"{e.name}: {e.data.get('what', '')}")
        elif n.kind == "person":
            npc = appear(ws, actor_id, n)
            if npc is not None:
                out.append(f"{npc.label(actor_id)} ({npc.role.replace('_', ' ')}): {npc.description}")
        elif n.kind == "thing":
            from engine import objects
            mark = f"{n.name}: {n.what}".strip(": ")
            ws.add_mark(mark)                                   # what is said of the place
            spot = features.spot_of(ws)
            obj = objects.make(ws.store, here, n.name, n.what, "ruled", ws.minutes,
                               part=spot.ref if spot is not None else "", mark=mark)   # (f592) and the thing itself, there to be used
            came = (getattr(n, "where", "") or "").strip()                     # (f706) where it came from, never out of nowhere
            ledger.add("made", ref=obj.ref, name=obj.name, how="ruled", of=actor_id,
                       say=f"{obj.name} was at hand at {ws.world.places[here].name}: {n.what}" + (f", {came}" if came else ""))
            out.append(f"{n.name}: {n.what}" + (f" ({came})" if came else ""))
        elif n.kind == "own":                                   # (f895) a thing of theirs the game does not track: made in their hands
            from engine import objects, operation, owned_act
            obj = objects.make(ws.store, here, owned_act.bare(n.name, keep_case=True), n.what, "ruled", ws.minutes, holder=actor_id)
            ledger.add("made", ref=obj.ref, name=obj.name, how="ruled", of=actor_id, say=f"{obj.name} came out of the player's things")
            operation.transfer(actor_id, "in", obj.name)       # (f895) c102's check sees it come into their hands; no row, no stand-in
            out.append(f"{obj.name}" + (f": {n.what.strip()}" if (n.what or "").strip() else "") + " (in your hands)")
    return out


def appear(ws, actor_id: str, n):
    """(f395) Someone the attempt calls for, made a real person of this place: the engine draws their name, people and gender (as for
    any townsperson); the ruling's words say only what they are. Kept, present at once, and counted per place and day."""
    from engine import clock, ledger
    from npc import life, names
    from npc.models import NPC
    from npc.traits import assign_traits, npc_rng
    pid = ws.player_of(actor_id).location
    rng = random.Random(f"{ws.store.meta.seed}:appear:{pid}:{ws.minutes}:{n.name}")
    made = set(ws.world.invented_roles())
    roles = [r for r in ws.world.roles if r in made]     # (f856) never a role written only in data; in the data's order, as before
    role = n.role if n.role in roles else next((r for r in roles if r in f"{n.name} {n.what}".lower().replace(" ", "_")), "wanderer")
    peoples = ws.world.peoples_at(pid) or {"human": 1}
    people = rng.choices(list(peoples), weights=list(peoples.values()))[0]
    name, gender = names.pick(people, ws.store.npc_names(), rng)
    label = the_name(" ".join(n.name.split())).removeprefix("the ").lower() or role.replace("_", " ")
    npc = NPC(id=life._unique_id(ws.store, name), name=name, gender=gender, people=people, role=role, location=pid,
              epithet=f"the {label}", description=(n.what or ws.world.roles[role].description).strip(), activity="here, as you called for")
    if ws.catalog:
        assign_traits(npc, ws.catalog, npc_rng(ws.store.meta.seed, npc.id))
    life.inner_life(npc, ws.store, ws.world)
    ws.store.save_npc(npc)
    st = ws.store.load_place(pid)
    st.residents.append(npc.id)
    ws.store.save_place(st)
    ws.residents = ws.residents + [npc]
    ws.present = ws.present + [npc]
    ws.__dict__.setdefault("_appeared", {}).setdefault((pid, clock.day(ws.minutes)), []).append(npc.id)
    ledger.add("made", ref=f"person:{npc.id}", name=npc.label(actor_id), how="ruled", of=actor_id,
               say=f"{npc.label(actor_id)} was there at {ws.world.places[pid].name}: {npc.description}")
    return npc


def refuse(ws, actor_id: str, v: dict, words: str, text: str) -> None:
    """No, in the world's own words: nothing made, nothing broken, a moment spent, and what could be tried instead."""
    from engine import ledger, refusals, world_improv
    ws.advance(1)
    ledger.add("refused", say=f"What the player tries does not happen: {v['answer']}")
    refusals.note("refused", text, v["why"], ws.player_of(actor_id).location, ws.store.meta.turn)
    instead = f" They could instead: {'; '.join(v['instead'])}." if v.get("instead") else ""
    ws.narrate(f"THE GAME HAS DECIDED: what the player tries ({world_improv.what_of(words or text)}) does not happen. Show it as it would be "
               f"seen: {v['answer']} Nothing is made, nothing breaks, and nobody makes much of it.{instead} Let the way forward be plain "
               "without telling them what to do.", text)


def odds(ws, actor_id: str, effect: str, ruled: dict) -> float:
    """The chance an attempt succeeds, from the rules: the ruling's check (a skill, or an attribute), or the act's own attribute, made
    easier or harder by how hard the ruling says it is."""
    from engine import checks, world_improv
    c = ws.player_of(actor_id).character
    check = ruled.get("check") or ""
    if check in checks.CHECKS:
        base, _ = checks.chance(c, check, ws.check_triggers(check, False))
    elif check in ATTRS:
        R = checks.RULES
        base = world_improv.W["base_odds"] + (getattr(c.attributes, check) - R["attribute_center"]) * R["attribute_weight"]
    else:
        base = world_improv.odds_for(c, effect)
    return max(world_improv.W["min"], min(world_improv.W["max"], base + HARD.get(ruled.get("hard") or "", 0)))


def problems() -> list[str]:
    bad = []
    for k, spec in C.items():
        if not spec.get("about") or not spec.get("lacking"):
            bad.append(f"capabilities.yaml {k}: needs about and lacking")
        if "without" in spec:                        # (f618) what stands in for it: a real check, a difficulty, how it is then done
            from engine import checks
            w = spec["without"]
            if not (isinstance(w, dict) and w.get("check") in set(checks.CHECKS) | set(ATTRS) and w.get("hard") in HARDER
                    and str(w.get("told") or "").strip()):
                bad.append(f"capabilities.yaml {k} without: needs check (one of the checks or an attribute), hard ({', '.join(HARDER)}) and told")
    return bad
