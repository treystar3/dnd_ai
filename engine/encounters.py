"""Encounters: each dangerous place gets a saved roster of creature kinds on first visit, and
encounters are rolled from it when the player arrives or lingers."""

import random
import re
from pathlib import Path

import yaml
from core import yamlio

from engine import clock, combat, events, roads

CREATURE_RULES = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "creatures.yaml").read_text(encoding="utf-8"))
E = combat.RULES["encounters"]


def rest_periods(creature):
    rules = CREATURE_RULES["rest"]
    if creature.category in rules["sleepless"]:
        return ()
    return rules["families"].get(creature.family, rules["ordinary"])


def owned(world, creature, place_id: str) -> bool:
    """(f1063) Has this animal an owner? One of a kind people keep has, on a farm or in a town, not at a stop on the road between."""
    place = world.places[place_id]
    biome = place.biome or (world.places[place.parent].biome if place.parent in world.places else None)
    return creature.kept and not roads.is_stop(world, place_id) and biome in CREATURE_RULES["owned_in"]


def resting(creature, minutes, disturbed=False):
    return not disturbed and clock.period(minutes) in rest_periods(creature)


def watch_minutes(mode, creature, minutes, disturbed=False):
    interval = E["search_minutes"]
    periods = rest_periods(creature)
    if mode == "await_rest" and periods and not disturbed:
        if clock.period(minutes) in periods:
            return 1
        return min(clock.minutes_until(minutes, period) for period in periods)
    return interval


def roster_of(store, world, place_id: str) -> list[str]:
    """(f698) The creatures a place holds, as ensure_roster would keep them, read and never written: drawn from the seed when none
    is kept yet."""
    state = store.load_place(place_id)
    anchors = world.places[place_id].anchors
    if state.roster:
        return [a for a in anchors if a not in state.roster] + state.roster
    if not world.places[place_id].danger:
        return state.roster
    found = world.creature_candidates(place_id, CREATURE_RULES["rarity_weight"], CREATURE_RULES.get("fit"))   # peers before stragglers
    rng = random.Random(f"{store.meta.seed}:roster:{place_id}")
    roster = list(anchors)
    pool = [f for f in found if f[0].id not in roster]
    while pool and len(roster) < E["roster_size"]:
        pick = rng.choices(pool, weights=[w for _, w in pool])[0]
        roster.append(pick[0].id)
        pool.remove(pick)
    return roster


def ensure_roster(store, world, place_id: str) -> list[str]:
    state = store.load_place(place_id)
    roster = roster_of(store, world, place_id)
    if roster != state.roster:
        state.roster = roster
        store.save_place(state)
    return roster


# What a word of several ends in, and of one, the first that fits. (f1128) "branches", "foxes"
_MANY = (("ves", "f"), ("ies", "y"), ("ches", "ch"), ("shes", "sh"), ("sses", "ss"), ("xes", "x"), ("ss", "ss"), ("s", ""))


def singular(w: str) -> str:
    for many, one in _MANY:
        if w.endswith(many):
            return w[:-len(many)] + one
    return w


def forms(word: str) -> set[str]:
    """A word as written and as one of its kind: 'wolves' and 'wolf', 'harpies' and 'harpy', 'zombies' and 'zombie'."""
    from engine import inventory as inv
    return {word, inv._stem(word), *([word[:-3] + "y"] if word.endswith("ies") else [])}


def named_in(world, roster: list[str], words: str) -> list[str]:
    """(f1114) Roster creatures with one of these words in their name, whole: what left a sign is this creature, never a longer word it ends."""
    sought = {singular(w) for w in words.lower().split() if len(w) > 2}
    return [r for r in roster if sought.intersection(re.findall(r"[a-z]+", world.bestiary[r].name.lower()))]


def matching(world, roster: list[str], seek: str) -> list[str]:
    """Roster creatures whose name matches what the player is looking for ('wolves' finds wolf, dire wolf...)."""
    from engine import features
    words = {f for w in re.findall(r"[a-z]+", seek.lower()) if len(w) > 2 and w not in features.STOP for f in forms(w)}
    # (f1089) a word of the name, never letters inside one ("the" is no panther); a kind also ends a longer word (a werewolf is a wolf)
    named = lambda rows: {w for r in rows for w in re.findall(r"[a-z]+", world.bestiary[r].name.lower())}
    ends = tuple(w for w in words & named(world.bestiary) if len(w) > 3)
    return [r for r in roster if any(forms(w) & words or w.removeprefix("were") in words or ends and w.endswith(ends) for w in named([r]))]


_GAME = re.compile(r"\b(?:animals?|beasts?|wildlife|game)\b", re.I)
_QUARRY = re.compile(r"\b(?:quarry|prey|creatures?|enemies|foes?|footprints?|hoofprints?|pawprints?|spoor|droppings)\b", re.I)
_HUNT = re.compile(r"(?:i |we )?(?:(?:go |start )?hunting|hunt)[.!? ]*$", re.I)
_PRINTS = re.compile(r"(?:^|\b(?:follow|following|read|find|for)\s+)(?:(?:the|any|their|its|these|those|fresh|recent|old|muddy)\s+)*"
                     r"(?:tracks?|prints?|signs|trail)\b(?:\s+(?:in|on|across|through|here|nearby)\b.*)?[.!? ]*$", re.I)


_SIGNS = re.compile(rf"(?P<kind>(?:[\w'-]+ ){{0,4}})(?:{'|'.join(map(re.escape, CREATURE_RULES['signs']))})s?(?: (?:of|from|left by) (?P<whose>.+)| (?:(?:caught|snagged|stuck|left|pressed|dropped) )?(?:on|in|along|by|near|around|under|across|among|over|between|against|where) (?P<where>.+)| (?:as|here|around|nearby|left|that|which)\b(?P<how>.*))?", re.I)
_ANY_OF = re.compile(r"(?:it|them|those|(?:the|an?|any) (?:pack|quarry|beasts?|animals?|creatures?))", re.I)


def signs_of(world, thing: str, quarry: str) -> bool:
    """(f1114) Whether what a look is for, as the reader names it, is what this creature leaves behind it: "fur", "a print as wide as my palm", "signs of
    them", "wolf tracks". Not somebody's own ("her hair"), nor (f1118) what is called anything else's ("wagon tracks"), nor (f1121) what is looked for on anything but the
    ground of the place ("blood on my sleeve"), or is of another foot than this creature's."""
    said = _SIGNS.fullmatch(re.sub(r"\b(hoof|paw)(?=prints?\b)", r"\1 ", " ".join(thing.lower().split()).strip(" .?!")))
    if not said or re.search(r"\b(?:not|mine|yours|ours|his|hers)\b|n't\b", said["how"] or ""):
        return False
    if said["where"] and (re.search(r"\w's\b|\b(?:my|your|our|his|her)\b", said["where"]) or not {singular(w) for w in re.findall(r"[a-z]+", said["where"])} & {*CREATURE_RULES["signs_on"]}):
        return False
    of = [w for w in (said["kind"].lower().split() if not said["whose"] or _ANY_OF.fullmatch(said["whose"]) else said["whose"].lower().split()) if w not in CREATURE_RULES["signs_said"] and singular(w) not in CREATURE_RULES["signs"]]
    feet = CREATURE_RULES["signs_feet"]
    if any(w in feet and not named_in(world, [quarry], " ".join(feet[w])) for w in of):
        return False
    of = [w for w in of if w not in feet]
    return not of or quarry in named_in(world, [quarry], " ".join(re.sub(r"'s?$", "", w) for w in of))


def hunted_here(world, player) -> str:
    """The creature of a hunt or bounty that this character holds for the place they stand in, while some are still to be found; "" for none."""
    return next((q["creature"] for q in player.quests if q.get("kind") in ("hunt", "bounty") and q.get("place") == player.location
                 and q.get("progress", 0) < q.get("count", 1) and q.get("creature") in world.bestiary), "")


def search_subject(seek: str, text: str) -> str:
    """Read the object of an unfilled search before testing any of its words as creature names."""
    if not seek or re.match(r"^\s*(?:i|we)\b", seek, re.I):
        line = seek or text
        parts = re.split(r"\bfor\s+", line, maxsplit=1, flags=re.I)
        seek = parts[-1] if len(parts) > 1 else re.sub(r"^(?:(?:i|we)\s+)?(?:scout|search|track|follow|inspect|examine)\s+", "", line, flags=re.I)
    return " ".join(re.findall(r"[\w'-]+", seek))


def hunt_scope(world, seek: str) -> str:
    """An unnamed animal hunt, or a search for whoever left prints. A named species narrows either."""
    if _GAME.search(seek) or _HUNT.fullmatch(seek.strip()):
        scope = "game"
    elif _QUARRY.search(seek) or _PRINTS.search(seek):
        scope = "any"
    else:
        return ""
    from engine import phantoms
    return "" if phantoms.named(seek, world.bestiary, strict=False) else scope


def quarry_kinds(world, roster, seek, scope):
    if scope == "game":
        return [r for r in roster if world.bestiary[r].category in ("beast", "swarm")]
    if scope == "any":
        return list(roster)
    return matching(world, roster, seek) if seek else []


CREATURE_RULES_COMBAT = combat.RULES["creatures"]


def roll(store, world, place_id: str, chance: float, rng: random.Random, seek: str = "", force: str = "",
         contracts: list | None = None) -> tuple[object, list[combat.Fighter]] | None:
    """Maybe produce an encounter: (creature, fighters). Fighters are all of one kind for now."""
    place = world.places[place_id]
    if not place.danger or rng.random() >= chance:
        return None
    if not force:
        spawned = events.pick_spawn(store, place_id, rng, store.meta.minutes)
        if spawned:
            return events.spawn_fighters(world, spawned, rng, 0)
    roster = ensure_roster(store, world, place_id)
    if not roster and not force:
        return None
    scope = hunt_scope(world, seek)
    wanted = quarry_kinds(world, roster, seek, scope)
    if force and force in world.bestiary:
        creature = world.bestiary[force]
    else:
        if scope and not wanted:
            return None
        creature = world.bestiary[rng.choice(wanted) if wanted and (scope or rng.random() < 0.75) else rng.choice(roster)]
        fits = lambda c: c.levels[0] <= place.danger[1] and c.levels[1] >= place.danger[0]
        if not fits(creature):                           # (f705) never a foe past anything the place holds: one of the roster that fits
            fitting = [r for r in (wanted if scope else roster) if fits(world.bestiary[r])]
            if fitting:
                sought = [r for r in wanted if r in set(fitting)]
                creature = world.bestiary[rng.choice(sought or fitting)]
    return creature, group(place, creature, rng, contracts)


def group(place, creature, rng: random.Random, contracts=None) -> list[combat.Fighter]:
    """Build the individuals of one encounter, including one first known by its tracks."""
    low = max(place.danger[0], creature.levels[0])
    high = min(place.danger[1], creature.levels[1])
    if low > high:                                       # (f705) none fits: met at the place's top, never at its own
        low = high = place.danger[1]
    posted = next((q["scale"] for q in contracts or [] if q.get("scale") and q["kind"] == "hunt" and q.get("place") == place.id
                   and q.get("creature") == creature.id and q["progress"] < q["count"]), None)
    if posted:
        low = high = posted             # a contract posted for this rank is fought at the rank's level
    cap = max(creature.group[0], 2 + place.danger[1] // 10)
    top = creature.group[1]
    falloff = CREATURE_RULES_COMBAT.get("group_size_falloff", 1.0)
    lp = CREATURE_RULES_COMBAT.get("late_pack")
    if lp and high > lp["from_level"]:       # far-land packs run bigger
        t = min(1.0, (high - lp["from_level"]) / max(1, lp["full_level"] - lp["from_level"]))
        falloff += (lp["falloff"] - falloff) * t
        extra = round(lp["extra_cap"] * t)
        cap += extra
        top += extra
    sizes = list(range(creature.group[0], min(top, cap) + 1))
    count = rng.choices(sizes, weights=[falloff ** i for i in range(len(sizes))])[0]
    late = E.get("elite_late")
    chance = E["elite_chance"] + (min(late["cap"] - E["elite_chance"], late["per_level"] * max(0, high - late["start_level"])) if late else 0)
    rank = "elite" if rng.random() < chance else "normal"
    start = "engaged" if creature.temperament == "aggressive" and rng.random() < 0.3 else "near"
    fighters = []
    for i in range(count):
        level = rng.randint(min(low, high), max(low, high))
        name = creature.name.lower() + (f" {i + 1}" if count > 1 else "")
        if rank == "elite" and i == 0:
            name = f"{creature.name.lower()} (elite)"
        fighters.append(combat.fighter_from_creature(creature, level, rank if i == 0 else "normal", f"e{i + 1}", name, start))
    return fighters


def add_member(world, place_id: str, creature_id: str, rng: random.Random, rank: str, fid: str, name: str, start: str = "near"):
    """One more fighter of a given kind, at a level that suits the place (a camp's captain)."""
    c = world.bestiary[creature_id]
    p = world.places[place_id]
    lo, hi = max(p.danger[0], c.levels[0]), min(p.danger[1], c.levels[1])
    if lo > hi:                                          # (f705) never past anything the place holds
        lo = hi = p.danger[1]
    level = rng.randint(lo, hi)
    return combat.fighter_from_creature(c, level, rank, fid, name, start)
