"""Speaking to an enemy mid-fight. Free: it does not use the player's turn. One try per enemy, win or lose.
intimidate: a hurt or outmatched foe yields (people surrender and can be taken prisoner; others bolt).
persuade:   the foe stands down and walks away.
deceive:    the foe hesitates and loses its next turn.
The engine rolls; the narrator only describes what happened."""

import random

from engine import behaviors, checks
from engine import combat as C
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

T = C.RULES["talk"]
APPROACHES = ("intimidate", "persuade", "deceive")


def speaks(target) -> bool:
    """(f668) Whether this kind of foe can be reasoned with at all: its family and its category, as the rules hold them."""
    fam = behaviors.FAMILIES.get(target.family, {})
    return fam.get("talk") is not False and target.category in T["categories"]


def why_not(target) -> str | None:
    """Why this enemy cannot be spoken to, or None."""
    if target.boss:
        return f"{cap_first(target.name)} is past parley - it will fight."
    if not speaks(target):
        return f"{cap_first(target.name)} cannot be reasoned with - it only understands the fight."
    if target.talked:
        return f"You have already spoken to {target.name}. Words will not work again this fight."
    return None


def odds(character, combat, target, approach: str) -> tuple[float, list[str]]:
    p = combat.player
    extra = []
    share = target.hp / max(1, target.max_hp)
    if share <= 0.25:
        extra.append(("it is badly hurt", T["hurt"]["quarter"]))
    elif share <= 0.5:
        extra.append(("it is hurt", T["hurt"]["half"]))
    elif approach == "intimidate":
        extra.append(("it is unhurt", T["unhurt_intimidate"]))
    mine = 1 + len(combat.allies())
    theirs = len(combat.enemies())
    if mine > theirs:
        extra.append(("you outnumber them", T["numbers"]))
    elif theirs > mine:
        extra.append(("they outnumber you", -T["numbers"]))
    gap = target.level - p.level
    if gap > 0:
        extra.append(("it outclasses you", T["level_gap"] * gap))
    if target.rank == "elite":
        extra.append(("an elite", T["elite"]))
    extra.append((f"{target.temperament}", T["temperament"].get(target.temperament, 0)))
    if approach == "persuade":
        if target.temperament == "aggressive":
            extra.append(("hungry for a fight", T["persuade_aggressive"]))
        if "fearless" in target.behaviors:
            extra.append(("unshakeable", T["fearless_persuade"]))
    return checks.chance(character, T["checks"][approach], {"always"}, extra=extra)


@C.one_action
def attempt(combat, target, approach: str, character, rng: random.Random, who=None) -> str | None:
    """Try it. Returns an error line when the words cannot be tried (nothing happens), else None. (f810) who: the fighter speaking,
    named on the words' fact."""
    from engine import facts
    if approach not in APPROACHES:
        approach = "persuade"
    bad = why_not(target)
    if bad:
        return bad
    if approach == "intimidate" and "fearless" in target.behaviors:
        target.talked = True
        C.tell(combat, f"you try to frighten {C.who(target)}, but it has no fear in it")
        facts.write(combat, "talk", who, target, "refused", what=approach, why="fearless", line=f"{target.name} cannot be frightened")
        return None
    chance, why = odds(character, combat, target, approach)
    degree, roll = checks.roll(chance, rng, c=character)
    target.talked = True
    ok = degree in ("success", "strong success")
    facts.write(combat, "talk", who, target, degree, what=approach, figures={"chance": chance},                    # (f810) the words' fact
                line=f"talk ({approach}) {chance:.0f}% rolled {roll}: {degree} [{', '.join(why)}]")
    C.tell(combat, f"you speak to {C.who(target)} ({ {'intimidate': 'a threat', 'persuade': 'reason and persuasion', 'deceive': 'a lie'}[approach]})")
    if not ok:
        C.tell(combat, {"intimidate": f"{C.who(target)} laughs it off and does not back down",
                        "persuade": f"{C.who(target)} will not listen",
                        "deceive": f"{C.who(target)} sees through it"}[approach])
        if approach == "intimidate":
            from engine import combat_perks
            combat_perks.failed_threat(combat, target)
        return None
    if approach == "intimidate":
        yields = behaviors.can_surrender(target) or target.category in ("hostile people", "person template", "monstrous race")
        if behaviors._break(combat, target, yields) and \
                (degree == "strong success" or target.level >= max([e.level for e in combat.enemies()] + [0])):
            behaviors.morale(combat, target, rng)
    elif approach == "persuade":
        C.leave(combat, target, "fled", line=f"{target.name} stands down", why="persuaded")     # (f809) its line on the leaving's fact
        C.tell(combat, f"{C.who(target)} lowers {C.whose(target)} guard, thinks it over, and stands down - it leaves the fight")
    else:
        if C.add_status(combat, target, "stunned", int(T["hesitate_rounds"])):
            C.tell(combat, f"{C.who(target)} is caught off guard by the lie and hesitates, wrong-footed")
    return None
