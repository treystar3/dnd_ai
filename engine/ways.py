"""(f814) One rule for a move (docs/design/42 row 2c): for a fighter and a zone, whether they may go there now, by which way, what it
costs, who strikes as they leave, and whether an ally holding the line makes leaving free. Drawn out of engine/combat.py act_move,
retreat and advance_step, engine/battlefield.py withdraw and services/fight.py apply_step with no outcome changed; those, the check
on a round's intent before it is played (FightService.round), the improvised climb and the pane's Ground read it.

The rules as they stand, each kept as it is: only falling back as the action draws parting blows (closing in and climbing leave an
engagement free); a step back rides free behind any line of its own side, the fighter's own hold counted, or with nothing threatening,
but never in slow armor, while the action's fall back is free only behind an ally's line or for the sure footed; a frozen fighter
leaves no zone and cannot fall back. Pure reads: no dice, no writes. Fighters are named by id."""
from __future__ import annotations

from typing import NamedTuple

FORMS = ("closer", "back", "high_ground")          # the short forms a move may take; a named zone is f828's
ASKS = FORMS + ("zone", "advance_step", "withdraw_step")   # (f815) every way a player can ask to reach a place: the pane's reach items
COSTS = ("action", "free")                         # (f815) what a way costs: the whole action, or nothing (a step riding an action)


class Leaving(NamedTuple):
    """What leaving costs this fighter now. on_me: who is engaged with them. parting and held_by: falling back as the action (who
    strikes as they go, and the ally whose line makes it free). step_free and step_held_by: a step back riding along with an action
    (free, and whose line made it so: the fighter's own counts)."""
    on_me: tuple[str, ...]
    parting: tuple[str, ...]
    held_by: str
    step_free: bool
    step_held_by: str


class Way(NamedTuple):
    """A move to a zone as the action. to: the zone ('' for none); by: stay (its own zone: a row, a stance), step, or hard (a climb, a
    jump, hard going); ok, and why not (frozen, no_high_ground, not_joined, no_field, not_in_fight; a step's also in_reach, pinned,
    no_target); cost: action, or free for a step riding an action (step_way); parting and held_by as leaving says for this move;
    form: the short form that goes there ('' when none does; a step's own name for step_way)."""
    to: str
    by: str
    ok: bool
    why: str
    cost: str
    parting: tuple[str, ...]
    held_by: str
    form: str


NOWHERE = Leaving((), (), "", False, "")              # (f814) a fighter not in the fight goes nowhere: it cannot move


def one(fight, fid: str):
    """The fighter with this id in the fight (or a stand-in that lists its fighters), None when there is none."""
    return next((x for x in fight.fighters if x.id == fid), None)


def stood(fight, by_id: str, before: str, aimed_at: str = "") -> bool:
    """A move that was to leave `before` (toward a foe elsewhere, when one is named) and did not, the fighter frozen in place."""
    f, t = one(fight, by_id), one(fight, aimed_at) if aimed_at else None
    return f is not None and frozen(f) and f.zone_id == before and (t is None or t.zone_id != before)


def frozen(f) -> bool:
    """Frostweld (f268): its feet are frozen to the ground."""
    return "frostwelded" in getattr(f, "statuses", {})


def leaving(fight, by_id: str) -> Leaving:
    from engine import battlefield as bf
    from engine import combat as C
    f = one(fight, by_id)
    if f is None:
        return NOWHERE
    on_me = bf.engaged(fight, f)
    here = bf.standing(fight, f.zone_id)
    held = next((o for o in here if not bf.hostile(f, o) and bf.can_hold(o) and o is not f), None)
    covered = held is not None or "sure_footed" in C.mechanics(f, fight)
    line = next((o for o in here if not bf.hostile(f, o) and bf.can_hold(o)), None)
    threatened = bool(on_me) or any(bf.hostile(f, o) for o in here)
    return Leaving(tuple(o.id for o in on_me), tuple(o.id for o in on_me) if on_me and not covered else (), held.id if held else "",
                   (line is not None or not threatened) and f.pace != "slow", line.id if line else "")


def advance(fight, by_id: str) -> str:
    """The step toward the fight that rides along with an action: 'step' (free), 'action' (in slow armor moving is the round's
    work), or 'none' (pinned: no free step this round)."""
    from engine import combat_perks
    f = one(fight, by_id)
    if f is None:
        return "none"
    if f.pace == "slow":
        return "action"
    return "none" if combat_perks.pinned(fight, f) else "step"


def high_ground(fight, by_id: str) -> str:
    """Where taking the high ground goes: this zone when it is elevated, else the first elevated zone a way joins to it; '' for none."""
    field = fight.battlefield
    if field is None:
        return ""
    f = one(fight, by_id)
    if f is None:
        return ""
    here = field.zones.get(f.zone_id)
    if here is not None and here.has("elevated"):
        return f.zone_id
    return next((z for z in field.adjacent(f.zone_id) if field.zones[z].has("elevated")), "")


def toward(fight, by_id: str, target_id: str, hard_ok: bool = True) -> str:
    """The zone one step toward this target ends in: their zone's way, the fighter's own when they share it, '' when no way leads on."""
    from engine import battlefield as bf
    field, f, t = fight.battlefield, one(fight, by_id), one(fight, target_id)
    if f is None:
        return ""
    if field is not None and t is not None and f.zone_id != t.zone_id:
        return bf.next_toward(field, f.zone_id, t.zone_id, hard_ok)
    return f.zone_id


def back_to(fight, by_id: str) -> tuple[str, str]:
    """Where falling back goes, and how: (zone, 'behind_line') to the back of their own working line, (zone, 'calmer') into a joined
    zone with no foe in it, or (their zone, 'distance') to the back of their side; ('', 'none') for a fighter not in the fight."""
    from engine import battlefield as bf
    field, f = fight.battlefield, one(fight, by_id)
    if f is None:
        return "", "none"
    if field is not None and any(bf.hostile(f, o) for o in bf.standing(fight, f.zone_id)):
        calmer = [z for z in field.adjacent(f.zone_id) if not any(bf.hostile(f, o) for o in bf.standing(fight, z))]
        if f.row != "back" and any(not bf.hostile(f, o) and bf.can_hold(o) for o in bf.standing(fight, f.zone_id)):
            return f.zone_id, "behind_line"
        if calmer:
            return calmer[0], "calmer"
    return f.zone_id, "distance"


def _target(fight, f, target_id: str) -> str:
    """The foe a move toward the fight is aimed at: the one named, else the closest."""
    from engine import battlefield as bf
    if target_id and one(fight, target_id) is not None:
        return target_id
    t = bf.closest(fight, f, fight.enemies()) if fight.enemies() else None
    return t.id if t is not None else ""


def _by(fight, here: str, to: str) -> str:
    field = fight.battlefield
    if to == here:
        return "stay"
    return "hard" if field is not None and field.hard(here, to) else "step"


def form_way(fight, by_id: str, form: str, target_id: str = "") -> Way:
    """The move a short form names (closer, back, high_ground), as the action."""
    f = one(fight, by_id)
    if f is None:
        return Way("", "stay", False, "not_in_fight", "action", (), "", form)
    here = f.zone_id
    if form == "high_ground":
        to = high_ground(fight, by_id)
        if not to:
            return Way("", "stay", False, "no_high_ground", "action", (), "", form)
    elif form == "back":
        to = back_to(fight, by_id)[0]
    else:
        aim = _target(fight, f, target_id)
        to = (toward(fight, by_id, aim) if aim else here) or here
    if frozen(f) and (form == "back" or to != here):
        return Way(to, _by(fight, here, to), False, "frozen", "action", (), "", form)
    leave = leaving(fight, by_id) if form == "back" else None
    return Way(to, _by(fight, here, to), True, "", "action", leave.parting if leave else (), leave.held_by if leave else "", form)


def way(fight, by_id: str, zone_id: str, target_id: str = "") -> Way:
    """A move to a named zone as the action. A zone a short form goes to is that form's move; any other joined zone costs the action
    and draws parting blows by falling back's rule (no fighter goes there yet: the zone offered to the reading is f828's)."""
    field, f = fight.battlefield, one(fight, by_id)
    if f is None:
        return Way("", "stay", False, "not_in_fight", "action", (), "", "")
    here = f.zone_id
    if field is None:
        return Way(zone_id, "stay", False, "no_field", "action", (), "", "")
    if zone_id == here:
        return Way(here, "stay", True, "", "action", (), "", "")
    if zone_id not in field.zones or zone_id not in field.adjacent(here):
        return Way(zone_id, "step", False, "not_joined", "action", (), "", "")
    by = _by(fight, here, zone_id)
    if frozen(f):
        return Way(zone_id, by, False, "frozen", "action", (), "", "")
    form = next((x for x in ("high_ground", "closer", "back") if form_way(fight, by_id, x, target_id).to == zone_id), "")
    if form in ("high_ground", "closer"):
        return Way(zone_id, by, True, "", "action", (), "", form)
    leave = leaving(fight, by_id)                        # (f828) a zone no form reaches: falling back's blows, the owner's to confirm
    return Way(zone_id, by, True, "", "action", leave.parting, leave.held_by, form)


def step_way(fight, by_id: str, step: str, target_id: str = "") -> Way:
    """(f815) The step that rides along with an action (services/fight.py apply_step, engine/combat.py ride_step): advance, one step
    toward the target (free, or the action in slow armor; none when the target is already in reach or the fighter is pinned), or
    withdraw, falling back (free behind a line, else the action with falling back's blows). ok False when it takes the fighter nowhere."""
    from engine import battlefield as bf
    f = one(fight, by_id)
    if f is None:
        return Way("", "stay", False, "not_in_fight", "action", (), "", step)
    here = f.zone_id
    if step == "withdraw":
        to, leave = back_to(fight, by_id)[0], leaving(fight, by_id)
        cost = "free" if leave.step_free else "action"
        parting, held = (leave.parting, leave.held_by) if cost == "action" else ((), "")
        return Way(to, _by(fight, here, to), not frozen(f), "frozen" if frozen(f) else "", cost, parting, held, "withdraw_step")
    pace = advance(fight, by_id)
    cost = "action" if pace == "action" else "free"
    aim = _target(fight, f, target_id)
    t = one(fight, aim) if aim else None
    if t is None:
        return Way(here, "stay", False, "no_target", cost, (), "", "advance_step")
    if bf.attack_access(fight, f, t).ok:
        return Way(here, "stay", False, "in_reach", cost, (), "", "advance_step")
    if pace == "none":
        return Way(here, "stay", False, "pinned", cost, (), "", "advance_step")
    to = toward(fight, by_id, t.id, hard_ok=pace == "action") or here
    if frozen(f) and to != here:
        return Way(to, _by(fight, here, to), False, "frozen", cost, (), "", "advance_step")
    return Way(to, _by(fight, here, to), True, "", cost, (), "", "advance_step")


def chases(f) -> bool:
    """(f815) Whether a foe on a fighter that falls back as the action goes after it: the fast, while they stand (retreat)."""
    return f.pace == "fast" and f.alive


def follows(fight, foe_id: str, to: str) -> str:
    """(f815) How a foe that chases follows a fall back ending in `to` (retreat): 'step' when it is already there (it stays on them),
    'cross' over a way it can take in stride, '' when it cannot follow."""
    field, e = fight.battlefield, one(fight, foe_id)
    if e is None:
        return ""
    if e.zone_id == to:
        return "step"
    return "cross" if field is not None and field.connected(e.zone_id, to) and not field.hard(e.zone_id, to) else ""


def followers(fight, by_id: str, to: str) -> tuple[str, ...]:
    """(f815) The foes on this fighter that would follow its fall back to `to`, as retreat decides it (the fighter still standing)."""
    return tuple(i for i in leaving(fight, by_id).on_me if chases(one(fight, i)) and follows(fight, i, to))


def ways(fight, by_id: str, target_id: str = "") -> list[Way]:
    """Each zone a way joins to the fighter's own, as way() answers it, in the field's order."""
    field, f = fight.battlefield, one(fight, by_id)
    if field is None or f is None:
        return []
    return [way(fight, by_id, z, target_id) for z in field.adjacent(f.zone_id)]
