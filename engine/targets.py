"""(f593) What an act can name, by a short code (docs/design/02 section 4; data/rules/changes.yaml).

An act's ruling names the things it uses and the things it changes. Here they are numbered for the prompt and looked up again by their
code, so a ruling never names a thing by words the engine has to guess at:

    p1  a person here                     (npc id)
    c1  a companion with the character    (hire id)
    a1  an animal of theirs with them     ("companion:<actor>/<id>", "summon:<ability id>", "mount:<id>"; f896, only with act.yaml
                                          own_rows on)
    y1  a place of theirs, here           ("room:<place>", "camp:<place>", "home:<place>"; f896, the same)
    f1  a part of this place              (feature ref)
    o1  a thing lying here, or carried    (object ref)
    h1  a thing worn, packed or kept      ("<store>:<id>"; f894, only with act.yaml held_codes on)
    r1  a road out                        (road id)
    s1  a situation whose trouble is here, and s1.2 its second part, numbered as engine/situation_parts.py parts_lines numbers them

The list is built for one character (its id): the things they carry, what they know of the parts and the people. Built twice on the same
world, the same thing has the same code; a code is a place in this list, so what is kept of a ruling is keyed by `ref` and `state`, never
by code. A person who is also a situation's part is one person: the part's line says so ("(p1)") and carries their id in `who`. What is
gone, or carried by someone else, is not listed. No change lands on a whole situation (s1), only on its parts.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import config
from core import yamlio

CH = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "changes.yaml").read_text(encoding="utf-8"))
OWN_KINDS = ("animal", "own_place")      # (f896) the kinds of what is the character's and here: no change lands on them


@dataclass(frozen=True)
class Target:
    code: str            # p1, f2, o1, r3, s1.2
    kind: str            # a kind of changes.yaml: person, part, object, road, condition, resource, tie, evidence, held, animal, own_place (a situation: "situation")
    ref: str             # the record: an npc id, a feature or object ref, a road id, a thread id (for s1.2: "<thread id>#<index>")
    line: str            # how the prompt shows it
    state: str = ""      # what a ruling on it read of it: a changed state is a changed circumstance (the reuse rule)
    who: str = ""        # a situation's person: their npc id
    tags: tuple = ()     # a thing's tags (data/rules/objects.yaml): what it can be used as or for


@dataclass
class Targets:
    rows: list[Target] = field(default_factory=list)

    def get(self, code: str) -> Target | None:
        code = (code or "").strip().split(":", 1)[0].strip().lower()   # "f2: the brazier" names f2
        return next((t for t in self.rows if t.code == code), None)

    def exists(self, code: str) -> bool:
        return self.get(code) is not None

    def kind_of(self, code: str) -> str:
        t = self.get(code)
        return t.kind if t else ""

    def lines(self) -> list[str]:
        return [f"{t.code} {t.line}" for t in self.rows]

    def codes(self) -> list[str]:
        return [t.code for t in self.rows]


def _state(*parts) -> str:
    return "|".join(str(p) for p in parts if p not in (None, "", [], {}))


def targets_for(ws, actor_id: str) -> Targets:
    """Everything an act of this character here can name: the people present, the parts of the place, the things lying here and the
    things they carry, the roads out, and each live situation whose trouble is here with its parts."""
    from engine import features, objects, presence, pulse, road_rescue, roads, situation_parts
    store, world = ws.store, ws.world
    mine = ws.player_of(actor_id)
    place = mine.location
    out: list[Target] = []
    codes: dict[str, str] = {}
    held = road_rescue.held_doings(ws, actor_id, place)
    for i, n in enumerate(presence.people_for(ws, actor_id), 1):
        label, role = n.label(actor_id), n.role.replace("_", " ")
        codes[n.id] = f"p{i}"
        now = f"; right now: {held[n.id]}" if n.id in held else ""      # (c210) a doing a situation holds says who it is about
        out.append(Target(f"p{i}", "person", n.id, f"{label}{'' if role in label else f' ({role})'}, here{now}", state=_state(n.location)))
    for i, m in enumerate(getattr(mine, "party", None) or [], 1):          # the character's own companions
        if not presence.hire_here(mine, m, assisting=True):
            continue
        out.append(Target(f"c{i}", "person", str(m.get("id", "")), f"{m.get('name', 'a companion')} ({m.get('role', 'companion')}), "
                          "your companion", state=_state(getattr(mine, "party_mode", ""))))
    from engine import act
    if act.A.get("own_rows"):                                          # (f896) what is theirs and here, by code: never made new
        out += own_rows(ws, actor_id)
    known = [e for e in sorted(features.here(store, place), key=lambda e: (features.depth(e), e.ref))
             if e.state != "unseen" and features.in_sight(ws, e, actor_id)]
    for i, e in enumerate(known, 1):
        now = sorted(features.now_of(e, ws.minutes))
        if features.operable(e):
            now.append(e.data["operable"]["position"])
        out.append(Target(f"f{i}", "part", e.ref, f"{e.name}: {e.data.get('what', '')}".rstrip(": "), state=_state(e.state, ",".join(now))))
    things = [(e, "") for e in objects.within_reach(ws, actor_id)] + [(e, "carried by you") for e in objects.carried(store, actor_id)]
    for i, (e, how) in enumerate(things, 1):
        said = [x for x in (e.data.get("what", ""), objects.condition_of(e), how) if x]
        instance = e.data.get("incarnation") if config.LODGING_AGREEMENTS else None
        out.append(Target(f"o{i}", "object", e.ref, e.name + (f" ({'; '.join(said)})" if said else ""), state=_state(e.state, e.owner, instance),
                          tags=tuple(e.data.get("tags") or ())))
    if act.A.get("held_codes"):                                        # (f894) what they hold, by code: used, never made again
        out += held_rows(ws, actor_id)
    town = pulse.town_of(world, place) if place in world.places else ""
    ways = sorted(rid for rid, r in world.roads.items() if {r.from_, r.to} & {place, town} or roads.on_road(world, place, rid))
    shut = pulse.shut_roads(store.load_world_state() or {}, world, ws.minutes)
    for i, rid in enumerate(ways, 1):
        r = world.roads[rid]
        ends = [x for x in (r.from_, r.to) if x in world.places and x not in (place, town)] or [x for x in (r.from_, r.to) if x in world.places]
        out.append(Target(f"r{i}", "road", rid, f"{r.name}, between {' and '.join(world.places[x].name for x in (r.from_, r.to) if x in world.places)}"
                          if len(ends) == 2 else f"{r.name}" + (f", to {world.places[ends[0]].name}" if ends else ""),
                          state=_state("shut" if rid in shut else "")))
    state = store.load_world_state() or {}
    live = sorted((th for th in state.get("threads", []) if th.get("status") == "active" and th.get("parts")),
                  key=lambda th: (int(th.get("made", 0)), th["id"]))
    k = 0
    for th in live:
        near, on = situation_parts.trouble_near(world, th, th["parts"])
        if place not in near and not any(roads.on_road(world, place, rid) for rid in on):
            continue
        k += 1
        out.append(Target(f"s{k}", "situation", th["id"], th.get("title", "a situation")))
        for j, (a, line) in enumerate(zip(th["parts"], situation_parts.parts_lines(store, world, th, actor_id)), 1):
            who = a.get("who", "") if a.get("kind") == "person" else ""
            text = line.split(". ", 1)[-1] if ". " in line else line
            out.append(Target(f"s{k}.{j}", a.get("kind", ""), f"{th['id']}#{j - 1}", text + (f" ({codes[who]})" if who in codes else ""),
                              state=_state(a.get("now"), (a.get("willing") or {}).get(actor_id)), who=who))
    return Targets(out)


def held_rows(ws, actor_id: str) -> list[Target]:
    """(f894) What this character wears (in the slots' order), packs (with any left, the first held_pack_most) and keeps (the first
    held_keys_most), as h rows of kind "held", read through holding.reach alone (c267). A row's ref is "<store>:<id>"; a second of
    theirs under one ref (a split stack, two loot keys of one id) is "<ref>#2", by position."""
    from engine import act, holding, items
    refs = holding.reach(ws, actor_id, ("worn", "pack", "key"))
    worn = in_slot_order(r for r in refs if r.store == "worn")
    packed = [r for r in refs if r.store == "pack" and r.n > 0][:int(act.A["held_pack_most"])]
    kept = [r for r in refs if r.store == "key"][:int(act.A["held_keys_most"])]
    out: list[Target] = []
    seen: dict[str, int] = {}
    for r in worn + packed + kept:
        ref = f"{r.store}:{r.id}"
        seen[ref] = seen.get(ref, 0) + 1
        ref += f"#{seen[ref]}" if seen[ref] > 1 else ""
        if r.store == "worn":
            line, state = f"{items.display_name(r.thing)} (worn: {r.slot.replace('_', ' ')})", f"worn:{r.slot}"
        elif r.store == "pack":
            line, state = f"{items.display_name(r.thing)} (in your pack{f', {r.n} of them' if r.n > 1 else ''})", f"packed:{r.n}"
        else:
            line, state = f"{r.name} (yours)", "key"
        out.append(Target(f"h{len(out) + 1}", "held", ref, line, state=state))
    return out


def own_rows(ws, actor_id: str) -> list[Target]:
    """(f896) What is this character's and here, read from their own record by their id (never the scene's one player), each line led
    by the thing's own name, every other word in brackets. Kind "animal" (a rows): each animal of theirs active and with them (c177's
    companions_here), their bound summon while it stands, and the mount they ride at a place a horse can stand at (act.yaml
    own_mount_places, less own_mount_not_at), never in a delve. Kind "own_place" (y rows): the room they rent here, their camp standing here (made in this
    chamber, in a delve) and their home when they are at it. No change lands on either kind."""
    from engine import act, presence, property as prop, quarry
    mine = ws.player_of(actor_id)
    c, place = mine.character, mine.location
    animals: list[tuple[str, str, str]] = []
    for comp in presence.companions_here(mine):
        beast = ws.world.bestiary.get(comp.creature) if comp.creature else None
        kind = (beast.name if beast is not None else comp.creature.replace("_", " ")).lower()
        about = f"your {kind}" if kind and kind not in comp.name.lower() else "your animal companion"   # (f896) a tamed one bears its kind's name
        animals.append((quarry.companion_ref(comp, actor_id), f"{comp.name} ({about})", "here"))
    bound = next((a for a in c.actives if a.id == c.bound_summon), None) if c.bound_summon and not c.bound_broken else None
    if bound is not None:                                               # (f896) by the summon's own name, as the card and the fight show it
        animals.append((f"summon:{bound.id}", f"{bound.summoned.name if bound.summoned else bound.name} (your bound summon)", "bound"))
    ridden = next((m for m in mine.mounts if m.get("id") == mine.mount), None) if mine.mount else None
    here = ws.world.places.get(place)
    if (ridden is not None and not mine.delve and here is not None and here.type in (act.A.get("own_mount_places") or ())
            and place not in (act.A.get("own_mount_not_at") or ())):         # (f896) a cave or a hall of an open type
        name = re.sub(r"^(?:an?|the)\s+", "the ", ridden.get("name") or "your mount", flags=re.I)   # (f896) "a gentle palfrey": the one ridden
        animals.append((f"mount:{ridden['id']}", f"{name} (the mount you ride)", "ridden"))
    places: list[tuple[str, str, str]] = []
    if mine.room == place and int(mine.room_until) > ws.minutes:
        places.append((f"room:{place}", "your rented room", f"until:{int(mine.room_until)}"))
    camp = (mine.field or {}).get("camp")
    pos = [mine.delve.get("floor"), mine.delve.get("chamber")] if mine.delve else None      # (f896) what camp_active compares
    if camp and camp.get("loc") == place and int(camp.get("until", 0)) > ws.minutes and camp.get("pos") == pos:
        places.append((f"camp:{place}", "your camp (standing)", f"until:{int(camp['until'])}"))
    if any(prop.home_id(town) == place and not h.get("ruined") for town, h in (mine.homes or {}).items()):
        places.append((f"home:{place}", "your home", "home"))
    return ([Target(f"a{i}", "animal", ref, line, state=state) for i, (ref, line, state) in enumerate(animals, 1)]
            + [Target(f"y{i}", "own_place", ref, line, state=state) for i, (ref, line, state) in enumerate(places, 1)])


def own_codes(T: Targets, codes) -> list[str]:
    """(f896) The codes among these that name a row of what is the character's and here (an a or y row)."""
    return [t.code for u in codes if (t := T.get(u)) is not None and t.kind in OWN_KINDS]


def in_slot_order(refs) -> list:
    """(f894) Worn refs in items.SLOTS order by Ref.slot: the one order the h rows and their lookup (owned_act.held) share."""
    from engine import items
    order = {slot: i for i, slot in enumerate(items.SLOTS)}
    return sorted(refs, key=lambda r: order.get(r.slot, len(order)))


def lands_on(change: str, kind: str) -> bool:
    """Whether a change of changes.yaml may land on this kind of target. (f897) On a held thing only with both of act.yaml's keys on."""
    on = kind in ((CH.get("changes") or {}).get(change) or {}).get("lands_on", [])
    return on and (kind != "held" or marking())


def marking() -> bool:
    """(f897) Whether a ruling may mark what the character holds: act.yaml held_codes and held_changes both on."""
    from engine import act
    return bool(act.A.get("held_codes")) and bool(act.A.get("held_changes"))


def held_only(change: str) -> bool:
    """(f897) A mark: a change of changes.yaml that lands on what the character holds and on nothing else (read from the data)."""
    return ((CH.get("changes") or {}).get(change) or {}).get("lands_on") == ["held"]


def offered(T: Targets) -> list[str]:
    """(f897) The change words a ruling on these targets is offered, in changes.yaml's order: every one, the marks left out unless both
    keys are on and the targets hold a thing of the character's (an h row), so c209's scoped scene is asked as before."""
    marks = marking() and any(t.kind == "held" for t in T.rows)
    return [w for w in (CH.get("changes") or {}) if marks or not held_only(w)]


def problems(C: dict | None = None, S: dict | None = None, becomes: set | None = None) -> list[str]:
    """(f593) changes.yaml's shape: every change lands on known kinds; the situation ruling's words are all here, on at least the kinds
    they land on there; a state's `becomes` are the parts' own (features.yaml)."""
    C = CH if C is None else C
    if S is None:
        S = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "situations.yaml").read_text(encoding="utf-8"))
    if becomes is None:
        from engine import features
        becomes = set(features.F["becomes"])
    bad = []
    kinds, changes = set(C.get("kinds") or ()), C.get("changes") or {}
    if not kinds:
        bad.append("changes.yaml kinds: needs the kinds of target")
    for name, row in changes.items():
        on = (row or {}).get("lands_on") or []
        if not on:
            bad.append(f"changes.yaml changes.{name}: needs `lands_on`, the kinds it may land on")
        for k in on:
            if k not in kinds:
                bad.append(f"changes.yaml changes.{name}: '{k}' is no kind of target")
    theirs_all = (S.get("rulings") or {}).get("changes") or {}
    for word, row in theirs_all.items():
        theirs = set((row or {}).get("kinds") or ())
        mine = set(((changes.get(word) or {}).get("lands_on")) or ())
        if word not in changes:
            bad.append(f"changes.yaml changes: the situation ruling's '{word}' is missing")
        elif not theirs <= mine:
            bad.append(f"changes.yaml changes.{word}: must land on {sorted(theirs)} as the situation ruling's does")
    part_kinds = {"person", "condition", "resource", "tie", "evidence"}           # what only the situation ruling's words write
    for word, row in changes.items():
        if set((row or {}).get("lands_on") or ()) & part_kinds and word not in theirs_all:
            bad.append(f"changes.yaml changes.{word}: lands on a person or a situation's part, but the situation ruling has no such word")
    for word, row in changes.items():                                             # (f897) a mark lands on held alone, told by its about
        on, about = list((row or {}).get("lands_on") or ()), (row or {}).get("about")
        if "held" in on and on != ["held"]:
            bad.append(f"changes.yaml changes.{word}: a change that lands on held lands on nothing else (apply() has no writer for a mark)")
        elif on == ["held"] and not (isinstance(about, str) and about.strip()):
            bad.append(f"changes.yaml changes.{word}: a change that lands on held needs its `about`, the words the request prints beside it")
        if about is not None and on != ["held"]:
            bad.append(f"changes.yaml changes.{word}: only a change that lands on held alone has an `about`")
    if "situation" in kinds:
        bad.append("changes.yaml kinds: no change lands on a whole situation, only on its parts")
    if "state" in changes and not becomes:
        bad.append("changes.yaml changes.state: the parts' states (features.yaml becomes) are missing")
    return bad
