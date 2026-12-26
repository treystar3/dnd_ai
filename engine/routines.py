"""(f352) Where people are when they are not at work: a routine per townsperson, drawn by the engine and kept nowhere.

Why: a townsperson was at their work in their role's hours and nowhere at all outside them, so the inn stood empty of anyone but its
keeper of an evening, nobody was ever met twice in two places, and a person asked where the smith was could only say where she worked.
Now some people (routines.yaml chance, by role) have one period of the day at one other place in their town: the inn of an evening, the
square at midday, the temple at dawn. The draw is seeded by the campaign and the person, so it is the same every time it is asked for and
nothing is stored. In that period they are away from their work and present at the routine place, doing what people do there
(doings here, not their trade's); the scene adds them to who is present (scenes/world.py refresh_present), their neighbours can say where
they are at this hour (npc/life.social_circle), and walking to them goes where they are (scenes/world.py go_to_person).

(f483, G2) A habit, once settled, stays when the town gains a place: the draw is over the written world's places only, and someone whose
written town had nowhere to go takes the first place of a fitting kind the campaign added, never a later one. Records and index rows
(visitor_ids) are drawn the same way."""
from __future__ import annotations

import random
from pathlib import Path

import yaml
from core import yamlio

ROOT = Path(__file__).resolve().parent.parent
R = yamlio.safe_load((ROOT / "data" / "rules" / "routines.yaml").read_text(encoding="utf-8"))

def chance(role: str) -> float:
    return float((R.get("roles") or {}).get(role, R.get("chance", 0.4)))


def _written(world, pid: str) -> bool:
    """(f483) Whether a place is the written world's: a bare World has nothing else."""
    authored = getattr(world, "is_authored", None)
    return authored is None or authored(pid)


def _places(world, town: str, ptype: str, exclude: str) -> list[str]:
    """The town's places of a kind, the written world's only (f483, G2): a place this campaign added (an inn found, a square built)
    never moves a habit already drawn, so who drinks at the Tilted Plough of an evening stays who they were."""
    from engine import retrieval                        # (f452) the campaign's own list, which follows its map: never a module's, kept
    return [pid for pid in retrieval.town_places(world, town) if pid != exclude and world.places[pid].type == ptype   # across saves
            and _written(world, pid)]


def _first_added(world, town: str, exclude: str):
    """(f483) For someone whose written town has no place to go: the first place this campaign added of a kind a routine goes to, in
    the order places were added, so a later one never moves them (owner's decision: newcomers wait for Stage 4)."""
    from engine import retrieval
    kinds = {s["where"] for s in R["slots"]}
    return next((pid for pid in retrieval.town_places(world, town) if pid != exclude and world.places[pid].type in kinds
                 and not _written(world, pid)), None)


def routine_for(world, seed, npc) -> dict | None:
    """This person's routine, {when: period, place: id}, or None. `npc` is anything with id, role and location (a record or an index row)."""
    if getattr(npc, "protected", False) or npc.id == "maren" or getattr(npc, "tier", "") == "significant" or npc.id.startswith("arrival:"):
        return None
    rng = random.Random(f"{seed}:routine:{npc.id}")
    if rng.random() >= chance(npc.role):
        return None
    from engine import pulse
    town = pulse.town_of(world, npc.location)
    if npc.location not in world.places or world.places[npc.location].danger:
        return None
    slots = [s for s in R["slots"] if _places(world, town, s["where"], npc.location)]
    if not slots:
        first = _first_added(world, town, npc.location)
        if first is None:
            return None
        fit = [s for s in R["slots"] if s["where"] == world.places[first].type]
        s = rng.choices(fit, weights=[float(x.get("weight", 1)) for x in fit])[0]
        return {"when": s["when"], "place": first}
    s = rng.choices(slots, weights=[float(x.get("weight", 1)) for x in slots])[0]
    return {"when": s["when"], "place": rng.choice(_places(world, town, s["where"], npc.location))}


def where_now(world, seed, npc, minutes: int, cast: dict | None = None) -> str:
    """Where this person is at this minute: where a running situation has placed them (f357, `cast`: npc id -> place id), else their
    routine place in its period, else their work."""
    from engine import clock
    if cast and cast.get(npc.id) in world.places:
        return cast[npc.id]
    r = routine_for(world, seed, npc)
    return r["place"] if r and clock.period(minutes) == r["when"] else npc.location


def away(world, seed, npc, minutes: int, cast: dict | None = None) -> bool:
    return where_now(world, seed, npc, minutes, cast) != npc.location


def visitor_ids(store, world, seed, place_id: str, minutes: int, cast: dict | None = None) -> list[str]:
    """Who of the town is at this place now on their routine, or placed here by a running situation (ids; load_npc for the records)."""
    from engine import clock, pulse, retrieval
    if place_id not in world.places or world.places[place_id].danger:
        return []
    town = pulse.town_of(world, place_id)
    period = clock.period(minutes)
    out = []
    for row in retrieval.people_in_town(store, world, town):
        if row.location == place_id or row.away_until > minutes:
            continue
        if cast and cast.get(row.id) == place_id:
            out.append(row.id)
            continue
        if cast and row.id in cast:
            continue
        r = routine_for(world, seed, row)
        if r and r["when"] == period and r["place"] == place_id:
            out.append(row.id)
    return out


def usual_line(world, seed, npc) -> str:
    """'at the Tilted Plough most evenings', or ''."""
    r = routine_for(world, seed, npc)
    if not r or r["place"] not in world.places:
        return ""
    return f"at {world.places[r['place']].name} {(R.get('usual') or {}).get(r['when'], 'some days')}"


def doing_at(place_type: str, rng: random.Random, taken=(), others=None) -> str:
    """What someone on their routine is doing here, by the kind of place; not one already taken."""
    D = R.get("doings") or {}
    opts = list(D.get(place_type) or D.get("default") or ["passing the time"])
    fresh = [o for o in opts if o not in taken] or opts
    first = rng.choice(fresh)
    from engine import doings                            # inside the function: doings.py imports this file the same way
    if doings.supported(first, others):
        return first
    left = [o for o in opts if o not in taken and doings.supported(o, others)] \
        or [o for o in D["default"] if o not in taken and doings.supported(o, others)]           # (f998) only this one is drawn again
    return rng.choice(left) if left else first


def problems(place_types: set[str], periods: set[str], roles: set[str]) -> list[str]:
    bad = []
    visits = R.get("arrival_visits", {})
    if (type(visits.get("enabled")) is not bool or visits.get("check_mode") not in ("count", "retry")
            or type(visits.get("minutes")) is not int or visits["minutes"] <= 0
            or visits.get("role") not in roles or not visits.get("places") or set(visits["places"]) - place_types
            or not visits.get("periods") or set(visits["periods"]) - periods):
        bad.append("routines.yaml arrival_visits: needs a switch, positive duration, known role, places and periods")
    for s in R.get("slots") or []:
        if s.get("when") not in periods:
            bad.append(f"routines.yaml slot: '{s.get('when')}' is not a period of the day")
        if s.get("where") not in place_types:
            bad.append(f"routines.yaml slot: '{s.get('where')}' is not a kind of place")
    for role in (R.get("roles") or {}):
        if role not in roles:
            bad.append(f"routines.yaml roles: '{role}' is not a role")
    for k, v in (R.get("doings") or {}).items():
        if k != "default" and k not in place_types:
            bad.append(f"routines.yaml doings: '{k}' is not a kind of place")
        if not v or len(v) < 3:
            bad.append(f"routines.yaml doings.{k}: three or more")
    if not (R.get("doings") or {}).get("default"):
        bad.append("routines.yaml doings: needs a default list")
    return bad
