"""Creature families in a fight: how a wolf, a wyvern and a bandit each behave. The numbers live in data/world/families.yaml;
this is the engine that carries them out. A family is a few traits - gear-style mechanics (rending, terrify...) plus behaviours
(flank, dive, breath, surrender...). Bosses keep their own kits (engine/bosses.py)."""

import random
from pathlib import Path

import yaml
from core import yamlio

ROOT = Path(__file__).resolve().parent.parent / "data"
FAMILIES: dict = yamlio.safe_load((ROOT / "world" / "families.yaml").read_text(encoding="utf-8"))["families"]

CAP_CORRODE = 30            # armor never wears more than this percent in one fight
SURRENDER_ODDS = 0.45       # the chance, each turn once below its threshold, that it yields
FLEE_ODDS = 0.5
DRINK_ODDS = 0.6
GUARD_ODDS = 0.5
DRAUGHT = 0.30              # share of its health a healing draught restores
KEEP_RANGE_EVERY = 3         # a caster gives ground every third blow, so a fighter who has to chase it still gets to swing
MORALE_ODDS = 0.35          # the others, when the strongest of them breaks


def apply(f, creature) -> None:
    """Give an enemy fighter its family's traits."""
    fam = FAMILIES.get(getattr(creature, "family", "") or "")
    if not fam or f.boss:
        return
    f.family = creature.family
    f.weapon_damage *= fam.get("power", 1.0)           # keeps a family's tricks from changing how hard its fights are overall
    f.behaviors = dict(fam.get("behaviors", {}))
    for k, v in fam.get("legendary", {}).items():
        f.legendary[k] = f.legendary.get(k, 0) + v


def beh(f, name: str, default: float = 0.0) -> float:
    return f.behaviors.get(name, default)


def text_for(f) -> str:
    return FAMILIES.get(f.family, {}).get("text", "")


def can_surrender(f) -> bool:
    return "surrender" in f.behaviors and "fearless" not in f.behaviors


def _hurt(f, share: float) -> bool:
    return f.hp <= f.max_hp * share


def _break(combat, f, surrender: bool) -> bool:
    """A foe gives up the fight: it yields or runs. (f766) True when it broke; False when it turned its coat instead (Dread Regent),
    was cut down by the parting strike owed a runner, or was already out of it, so its callers tell no break and roll nothing on one."""
    from engine import combat as C
    from engine import battlefield as bf
    if not C.in_fight(combat, f):
        return False
    if not surrender:
        from engine import combat_perks as _cp
        if _cp.turn_coat(combat, f):
            return False                                # Dread Regent: it turns on its own instead of running
        hunter = next((o for o in bf.standing(combat, f.zone_id) if bf.hostile(o, f) and f.id in o.engaged_with
                       and "no_one_escapes" in C.mechanics(o, combat)), None)
        if hunter is not None:
            C.tell(combat, f"{C.who(f)} turns to run, and {C.who(hunter)} {C.vb(hunter, 'take', 'takes')} the parting strike owed (No One Escapes)")
            from engine import streams
            C.apply_damage(combat, hunter, f, 1.0, "cuts down the fleeing", streams.keyed("escape", f.id, combat.serial, combat.round),
                           can_cleave=False, can_riposte=False)                           # (f501) its own die, never seeded by what was logged
            if not C.in_fight(combat, f):
                return False                            # (f766) cut down as it turned to run: its fall is told, never a flight
    C.leave(combat, f, "yielded" if surrender else "fled", line=f"{f.name} yields" if surrender else f"{f.name} flees",
            why="morale")                               # (f809) the leaving's fact carries the line
    if surrender:
        C.tell(combat, f"{C.who(f)} throws down {C.whose(f)} weapon and yields")
    else:
        C.tell(combat, f"{C.who(f)} breaks and runs")
    if bf.is_foe(f):                                    # (f663) the player is told, not only the narrator: it leaves the foes' list
        from engine import told
        combat.told.append(told.say("foe_yields" if surrender else "foe_flees", combat.round, foe=f.name))
    return True


def _breaks(combat, e, surrender: bool, line: str) -> None:
    """(f770) A break a rout asked for: held to the end of the action in progress (engine/combat.py hold_break), else made at once;
    its line told only if it broke."""
    from engine import combat as C
    if not C.hold_break(combat, e, surrender, line) and _break(combat, e, surrender):
        C.tell(combat, line)


def morale(combat, source, rng: random.Random) -> None:
    """When the strongest of a group breaks, the rest may break with it: the rest of the side as it stands (combat.foes_standing, which
    leaves out one held to break, f770)."""
    from engine import combat as C
    rest = C.foes_standing(combat, but=source)
    if not rest or any(e.level > source.level for e in rest):
        return
    for e in rest:
        if e.boss or "fearless" in e.behaviors or rng.random() >= MORALE_ODDS:
            continue
        _breaks(combat, e, can_surrender(e), f"{C.who(e)} loses heart seeing {C.who(source)} break")


def _routs(e, combat) -> bool:
    from engine import combat as C
    M = C.RULES.get("morale") or {}
    return not e.boss and "fearless" not in e.behaviors and e.category not in (M.get("never") or ()) and not e.spawn


def morale_on_death(combat, fallen, rng: random.Random) -> None:
    """A fight's second way to end (engine: a death may rout the rest). The leader slain - nobody left stronger than the fallen - or a
    death that leaves half of them or more down, and each survivor who can break may break: the yielding yield, the rest run. The
    survivors are the side as it stands (combat.foes_standing: one held to break counts as gone, as one that fled, f770)."""
    from engine import combat as C
    from engine import battlefield as bf
    if not bf.is_foe(fallen) or combat.duel:
        return
    M = C.RULES.get("morale") or {}
    living = C.foes_standing(combat)
    if not living:
        return
    dead = [f for f in combat.fighters if bf.is_foe(f) and not f.alive]
    leader_fell = not any(e.level > fallen.level for e in living) and (fallen.rank in ("elite", "boss") or len(dead) + len(living) > 1)
    half_down = len(dead) >= len(living)
    if not leader_fell and not half_down:
        return
    odds = M.get("leader_odds", 0.5) if leader_fell else M.get("half_down_odds", 0.3)
    why = f"seeing {C.who(fallen)} fall" if leader_fell else "with so many of them down"
    for e in living:
        if not _routs(e, combat):
            continue
        chance = odds + (M.get("frightened_bonus", 0.25) if "frightened" in e.statuses else 0)
        if rng.random() < chance:
            _breaks(combat, e, can_surrender(e), f"{C.who(e)} breaks, {why}")


def pre_turn(combat, e, target, rng: random.Random) -> bool:
    """Choices made before it strikes: bolt, yield, drink, guard, or loose a signature attack. True if the turn is spent."""
    from engine import combat as C
    if not e.family or e.boss:
        return False
    fearless = "fearless" in e.behaviors
    s = beh(e, "surrender")
    if s and not fearless and _hurt(e, s) and rng.random() < SURRENDER_ODDS:
        if _break(combat, e, True):
            morale(combat, e, rng)
        return True
    s = beh(e, "flee_low")
    from engine import combat_perks as _cp
    if s and not fearless and _hurt(e, s) and rng.random() < FLEE_ODDS and "grappled" not in e.statuses and "frostwelded" not in e.statuses and not _cp.held_fast(combat, e):
        if _break(combat, e, False):
            morale(combat, e, rng)
        return True
    s = beh(e, "use_item")
    if s and _hurt(e, s) and not e.counters.get("drank") and rng.random() < DRINK_ODDS:
        e.counters["drank"] = 1
        heal = round(e.max_hp * DRAUGHT)
        C.restore(combat, e, heal)
        from engine import facts
        facts.write(combat, "item", e, e, "used", what="draught", line=f"{e.name} drinks a draught: +{heal}")    # (f817) the heal's own fact keeps its figures
        C.tell(combat, f"{C.who(e)} pulls a flask from {C.whose(e)} belt and drinks, the worst of the hurt easing")
        return True
    s = beh(e, "defend_low")
    if s and _hurt(e, s) and rng.random() < GUARD_ODDS:
        C.act_defend(combat, e)
        return True
    every = int(beh(e, "breath_every", 0))
    if beh(e, "breath") and every and combat.round % every == 0:
        _area(combat, e, rng, beh(e, "breath"), "breath", f"{C.who(e)} rears back and looses {C.whose(e)} breath over everyone")
        return True
    every = int(beh(e, "surge_every", 0))
    if beh(e, "surge") and every and combat.round % every == 0 and C.in_reach(e, target):
        C.tell(combat, f"{C.who(e)} gathers itself and surges at {C.who(target)}")
        C.apply_damage(combat, e, target, beh(e, "surge"), "surges against", rng,
                       riders=lambda hit: after_hit(combat, e, target, True, rng))          # (f772) what the blow carries is the blow
        return True
    every = int(beh(e, "slam_every", 0))
    if beh(e, "slam") and every and combat.round % every == 0 and C.in_reach(e, target):
        C.tell(combat, f"{C.who(e)} heaves up a crushing blow for {C.who(target)}")

        def stuns(hit):
            if hit and C.in_fight(combat, e) and C.reaches(combat, target) and rng.random() < 0.3 \
                    and C.add_status(combat, target, "stunned", 1):
                C.tell(combat, f"{C.who(target)} {C.STATUS_WORDS['stunned'][0 if target.side == 'player' else 1]}")
            after_hit(combat, e, target, hit, rng)
        C.apply_damage(combat, e, target, beh(e, "slam"), "slams", rng, riders=stuns)
        return True
    return False


def _area(combat, e, rng, mult: float, label: str, intro: str) -> None:
    from engine import combat as C
    C.tell(combat, intro)
    foes = combat.foes_of(e)                            # (f774) whom it may strike: never one out of the fight
    for t in foes:
        if not C.in_fight(combat, e):
            break                                       # (f772) felled or driven off by its own blow (thorns): it breathes no more
        C.apply_damage(combat, e, t, mult, f"{label}s over", rng, can_cleave=False, can_riposte=False, can_flurry=False)


def pack_bonus(combat, e) -> float:
    """(f815) The percent its family's flank adds to its blow now: the figure while another enemy is also fighting, else 0 (a boss and a
    fighter with no family have none). What attack_mult applies and the pane's pack mark shows."""
    if not e.family or e.boss:
        return 0.0
    return beh(e, "flank") if beh(e, "flank") and len(combat.enemies()) >= 2 else 0.0


def attack_mult(combat, e, target) -> tuple[float, list[str]]:
    """The multiplier on its ordinary blow this turn, and what made it."""
    if not e.family or e.boss:
        return 1.0, []
    m, why = 1.0, []
    if pack_bonus(combat, e):
        m *= 1 + pack_bonus(combat, e) / 100
        why.append("presses in with the rest")
    if beh(e, "pounce") and not e.counters.get("struck"):
        m *= 1 + beh(e, "pounce") / 100
        why.append("strikes from ambush")
    if beh(e, "dive") and e.counters.get("dive", 1):
        m *= 1 + beh(e, "dive") / 100
        e.counters["dive"] = 0
        why.append("swoops in")
    if beh(e, "frenzy") and target.hp < target.max_hp * 0.5:
        m *= 1 + beh(e, "frenzy") / 100
        why.append("is driven harder by the scent of blood")
    if beh(e, "rage") and e.hp < e.max_hp * 0.5:
        m *= 1 + beh(e, "rage") / 100
        why.append("grows wilder with every wound")
    return m, why


def charge_bonus(e) -> float:
    """Closing the distance and striking in the same turn: a charge or a dive."""
    return 1 + max(beh(e, "charge"), beh(e, "dive")) / 100 if e.family and not e.boss else 1.0


def closes_and_strikes(e) -> bool:
    return bool(e.family and not e.boss and (beh(e, "charge") or beh(e, "dive")))


def sweeps(combat, e, rng) -> bool:
    """A swarm strikes everyone against it at once."""
    from engine import combat as C
    if not e.family or e.boss or not beh(e, "sweep"):
        return False
    foes = [f for f in combat.foes_of(e) if C.in_reach(e, f)]
    if not foes:
        return False
    C.tell(combat, f"{C.who(e)} boils over everyone in reach at once")
    for t in foes:
        if not C.in_fight(combat, e):
            break                                       # (f772) felled or driven off by its own blow (thorns): the swarm is spent
        C.apply_damage(combat, e, t, beh(e, "sweep"), "swarms over", rng, can_cleave=False, can_riposte=False, can_flurry=False,
                       riders=lambda hit, t=t: after_hit(combat, e, t, hit, rng))
    return True


def after_hit(combat, e, target, landed: bool, rng: random.Random) -> None:
    """What a landed blow does besides damage: poison, seize, scatter the mind, wear armor, drain stamina. (f772) It rides the blow
    (apply_damage riders): nothing of it from one that fell or yielded at its own blow, nor onto one a floor held in it."""
    from engine import combat as C
    if not e.family or e.boss:
        return
    e.counters["struck"] = 1
    if not landed or not C.in_fight(combat, e) or not C.reaches(combat, target):
        return
    for key, status, rounds in (("venom", "poisoned", 3), ("grapple", "grappled", 2), ("befuddle", "befuddled", 1)):
        chance = beh(e, key)                            # (f768) laid by e, for the record: the dose is sized as before, with no source
        if chance and status not in target.statuses and rng.uniform(0, 100) < chance and C.add_status(combat, target, status, rounds, by=e,
                                                                                                                  line=f"{target.name} is {status}"):
            C.tell(combat, f"{C.who(target)} {C.STATUS_WORDS[status][0 if target.side == 'player' else 1]}")
    c = beh(e, "corrode")
    if c and target.armor > 0 and target.counters.get("corroded", 0) < CAP_CORRODE:
        step = min(c, CAP_CORRODE - target.counters.get("corroded", 0))
        target.counters["corroded"] = target.counters.get("corroded", 0) + step
        C.wear_armor(target, step)
        C.tell(combat, f"{C.whose(e)} touch eats at {C.whose(target)} armor")
    d = beh(e, "drain")
    if d and target.max_stamina:
        stamina0 = target.stamina
        target.stamina = max(0, target.stamina - target.max_stamina * d / 100)
        C.paid(combat, target, target.hp, target.mana, "drain", e, stamina0=stamina0)           # (f810) what the touch took
        C.tell(combat, f"{C.whose(target)} strength drains away under {C.whose(e)} touch")


def after_turn(combat, e, rng) -> None:
    """Withdrawing: a flyer wheels out of reach every few rounds; a caster steps back."""
    from engine import combat as C
    if not e.family or e.boss or not e.alive or e.fled:
        return
    hover = int(beh(e, "hover", 0))
    if hover and beh(e, "dive"):
        e.counters["since"] = e.counters.get("since", 0) + 1
        from engine import battlefield as bf
        from engine import combat_perks as _cp
        if e.counters["since"] >= hover and bf.engaged(combat, e) and not _cp.held_fast(combat, e):
            e.counters["since"] = 0
            e.counters["dive"] = 1
            bf.slip_away(combat, e)
            C.tell(combat, f"{C.who(e)} wheels back up and out of reach", beat=f"dive_away:{e.id}")      # (f960) every few rounds
            return
    from engine import battlefield as bf
    from engine import combat_perks as _cp
    if beh(e, "keep_range") and bf.engaged(combat, e) and not _cp.held_fast(combat, e):
        e.counters["back"] = e.counters.get("back", 0) + 1
        if e.counters["back"] >= KEEP_RANGE_EVERY:
            e.counters["back"] = 0
            bf.slip_away(combat, e)
            C.tell(combat, f"{C.who(e)} steps back to keep its distance", beat=f"keep_range:{e.id}")     # (f960) every few rounds
