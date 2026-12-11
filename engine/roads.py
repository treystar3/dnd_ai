"""Road events: the pure parts. Where on a journey an event falls, how likely it is to be a fight, and the stop on the road
where the player is left when an event is big enough to halt them. Scene-side effects live in scenes/road_actions.py."""

import math
import random
from pathlib import Path

import yaml
from core import yamlio
from engine import streams

R = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "road.yaml").read_text(encoding="utf-8"))
TIER_ORDER = ["normal", "uncommon", "rare"]
STOP_TYPE = "road"           # (f896) the type of a stop on the road: act.yaml own_mount_places is checked against it


def is_stop(world, place_id: str) -> bool:
    """(f734) A stop on the road: a place of type road made for one journey, with no parent. The one rule every reader asks."""
    p = world.places.get(place_id)
    return p is not None and p.type == "road" and not p.parent


def spot(world, place_id: str) -> tuple[str, str, float] | None:
    """(a, b, how far from a) of a point on a road, or None off the map: a real place is its own end; a stop stands between the two
    real places it is joined to (f426), as far along as its walks to them say. (f734) make_stop and keep_landmark share one reckoning."""
    p = world.places.get(place_id)
    if p is None:
        return None
    if is_stop(world, place_id):
        ends = sorted((k, v) for k, v in p.connects.items() if k in world.places and not is_stop(world, k))
        if len(ends) == 2:
            (ea, da), (eb, db) = ends
            return ea, eb, da / max(1, da + db)
    return place_id, place_id, 0.0


def stop_ends(world, stop: dict) -> tuple[str, str]:
    """(f734) Behind and ahead of a stop (its record, as a character's state keeps it): the record's own when both are on the map, else
    the place's own ways, the first behind (a record made before a stop named real ends only may name the stop walked on from)."""
    places = world.places
    a, b = stop.get("from", ""), stop.get("to", "")
    if a in places and b in places and a != b:
        return a, b
    p = places.get(stop.get("id", ""))
    ways = [k for k in ((stop.get("place") or {}).get("connects") or (p.connects if p is not None else {})) if k in places]
    if not ways:
        return "", ""
    behind = a if a in ways else ways[0]
    return behind, b if b in ways and b != behind else next((k for k in reversed(ways) if k != behind), behind)


def edge_key(world, a: str, b: str) -> str:
    """A road's name for the pulse: the named road's id, or the two places joined."""
    r = world.road_between(a, b)
    return r.id if r else "|".join(sorted((a, b)))


def way_key(world, a: str, b: str) -> str:
    """(f541) The pulse's name for the stretch from a to b: edge_key, except that a stop on a road (a place of type road made for one
    journey) lies on the road between its two real ends, so a walk from or to it meets what is laid on that road."""
    for x, y in ((a, b), (b, a)):
        p = world.places.get(x)
        if is_stop(world, x) and y in (p.connects or {}):
            start, end, _ = spot(world, x)
            r = world.road_between(start, end) if start != end else None
            if r is not None:
                return r.id
    return edge_key(world, a, b)


def on_road(world, place_id: str, road_id: str) -> bool:
    """(f541's review) Is this a stop on that road: a place of type road made for one journey, joined to the road's two ends?"""
    p, r = world.places.get(place_id), world.roads.get(road_id)
    return bool(r is not None and is_stop(world, place_id) and r.from_ in p.connects and r.to in p.connects)


def far_side(world, place_id: str, road_id: str, at: float, came_from: str = "") -> str:
    """(f541's review) For a stop on a shut road, the end across its barrier. The barrier is one fixed point on the road, `at` of the
    way from its first end (from_), so every stop on the road is on one side of it; a stop on the mark itself is on the side it came
    from."""
    r, p = world.roads[road_id], world.places[place_id]
    total = (p.connects[r.from_] + p.connects[r.to]) or 1
    d, mark = p.connects[r.from_], at * total
    if d < mark:
        return r.to
    if d > mark:
        return r.from_
    return r.from_ if came_from == r.to else r.to


def barrier_frac(world, a: str, b: str, road_id: str, at: float) -> float:
    """(f541's review) How far along the stretch from a to b the road's barrier lies, as a share of the stretch: from either end of
    the road, or from a stop on it."""
    r = world.roads[road_id]
    if on_road(world, a, road_id):
        p = world.places[a]
        total = (p.connects[r.from_] + p.connects[r.to]) or 1
        gap = abs(at * total - p.connects[r.from_])
        return min(0.95, max(0.05, gap / max(1, p.connects.get(b) or total)))
    return at if a == r.from_ else 1 - at


def way_round(world, road_id: str, shut=()) -> bool:
    """(f540) Whether a named road's two ends are joined some other way: with its stretch shut, can one still walk from one end to the
    other? A stop on the road (a place of type road made for one journey) is never a way round: it lies on the stretch itself; nor
    (f540's review) is any road in `shut`, the roads already shut, so two closures never cut a town off between them."""
    r = world.roads.get(road_id)
    if r is None or r.from_ not in world.places or r.to not in world.places:
        return False
    cut = {r.from_, r.to}
    barred = [{x.from_, x.to} for k, x in world.roads.items() if k in set(shut or ()) and k != road_id]
    seen, todo = {r.from_}, [r.from_]
    while todo:
        here = todo.pop()
        for nxt in world.neighbors(here):
            if nxt in seen or {here, nxt} == cut or world.places[nxt].type == "road" or {here, nxt} in barred:
                continue
            if nxt == r.to:
                return True
            seen.add(nxt)
            todo.append(nxt)
    return False


def road_text(world, a: str, b: str) -> str:
    r = world.road_between(a, b)
    pa, pb = world.places[a], world.places[b]
    where = f"between {pa.name} and {pb.name}"
    if r:
        return f"{r.name} {where} - {r.description}"
    return f"the way {where} (no named road: a track across {pa.biome or pb.biome or 'open country'})"


def edges(world, route: list[str], walk: int) -> list[tuple[str, str, int]]:
    """Each stretch of the route with its minutes, scaled so they add up to the actual walking time."""
    raw = [world.travel_minutes(a, b) for a, b in zip(route, route[1:])]
    total = sum(raw) or 1
    scaled = [max(1, round(m * walk / total)) for m in raw]
    scaled[-1] += walk - sum(scaled)
    return [(a, b, m) for (a, b), m in zip(zip(route, route[1:]), scaled)]


def plan_legs(walk: int) -> list[int]:
    leg = R["leg_hours"] * 60
    if walk < R["min_trip_hours"] * 60:
        return [walk]
    n = max(1, math.ceil(walk / leg))
    base = walk // n
    legs = [base] * n
    legs[-1] += walk - base * n
    return legs


def position(stretches: list[tuple[str, str, int]], done: int) -> tuple[int, float]:
    """Which stretch the traveler is on after `done` minutes, and how far along it (0..1)."""
    acc = 0
    for i, (_, _, m) in enumerate(stretches):
        if done < acc + m:
            return i, (done - acc) / m
        acc += m
    return len(stretches) - 1, 1.0


def roll_tier(rng: random.Random) -> str:
    return rng.choices(TIER_ORDER, weights=[R["tiers"][t]["weight"] for t in TIER_ORDER])[0]


def nearby_wilds(world, a: str, b: str) -> list[str]:
    """Wild places that border either end of a stretch: what the road's trouble comes from."""
    found = []
    for end in (a, b):
        for other in world.neighbors(end):
            p = world.places.get(other)
            if p and p.danger and p.type != "dungeon" and other not in found:
                found.append(other)
    return found


def anchor(world, pid: str) -> str:
    """(f366) The real place a road stop stands nearest to: a journey begun from a stop names the towns, not 'the way between the way
    between...'. (f702) Lifted out for the landmarks a sight leaves."""
    p = world.places.get(pid)
    if is_stop(world, pid) and p.connects:
        ends = [k for k in p.connects if not is_stop(world, k)]
        if ends:
            return min(ends, key=p.connects.__getitem__)       # (c198) Links to another point on a road are not its ends.
        return anchor(world, min(p.connects, key=lambda k: p.connects[k]))
    return pid


def real_ends(world, a: str, b: str, ta: int, tb: int) -> tuple[str, str, dict[str, int]]:
    """(f734) For a point `ta` along a stretch from a to b (`tb` short of b): the road's real end behind it, the one ahead, and its
    ways to them, by where a and b stand on the road (spot). A stretch between two real places is its own road, its ways ta and tb.
    (f426) A stop is joined to real places only: one joined to an older stop broke every route once the older one was tidied away."""
    sa, sb = spot(world, a), spot(world, b)
    ends = sorted({sa[0], sa[1], sb[0], sb[1]})
    if len(ends) != 2 or any(is_stop(world, e) for e in ends):       # a stop with no two real ways, from a save made before
        ways = {e: t for e, t in ((a, ta), (b, tb)) if not is_stop(world, e)} or {a: ta, b: tb}
        return next(iter(ways)), next(reversed(ways)), ways
    pos = lambda s: (0.0 if s[0] == ends[0] else 1.0) if s[0] == s[1] else s[2]
    behind, ahead = (ends[0], ends[1]) if pos(sa) <= pos(sb) else (ends[1], ends[0])
    back = 0 if a == behind else world.places[a].connects.get(behind, 0)
    on = 0 if b == ahead else world.places[b].connects.get(ahead, 0)
    return behind, ahead, {behind: back + ta, ahead: on + tb}


def make_stop(world, a: str, b: str, frac: float, minutes: int, scene: str, role: str, title: str, detail: str = "", name: str = "") -> dict:
    """A place on the road between a and b where the player is left. Returned as the dict saved in the player's state. (f734) Its ways
    and its record's `from` and `to` are the road's two real ends (real_ends), so nothing of it names a stop tidied away."""
    from world.loader import Place
    near = a if frac < 0.5 else b
    ta = max(1, round(minutes * frac))
    tb = max(1, minutes - ta)
    aa, bb = anchor(world, a), anchor(world, b)
    r = world.road_between(aa, bb)
    if aa == bb and not name:                         # (f423) a journey resumed from a stop near its end: never "between Hrimgard and Hrimgard"
        old = next((world.places[x] for x in (a, b) if is_stop(world, x)), None)
        name = old.name if old else f"the way near {world.places[aa].name}"
    name = name or f"{r.name if r else 'the way'} between {world.places[aa].name} and {world.places[bb].name}"
    pid = f"road_{streams.new_id(8)}"
    behind, ahead, connects = real_ends(world, a, b, ta, tb)
    place = Place(id=pid, name=name, type=STOP_TYPE, region=world.places[a].region, biome=world.places[near].biome,
                  connects=connects, peoples=dict(world.places[near].peoples), residents={role: 1} if role else {},
                  visible=[scene] if scene else [], origin=detail.strip() if role else "")
    return {"id": pid, "from": behind, "to": ahead, "title": title, "place": place.model_dump(mode="json")}
