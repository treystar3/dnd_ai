"""What a new character wakes up with: a rudimentary weapon, a companion as well for a class that keeps companions, and some coin.

(f389) Everyone wakes armed. A companion is a living creature, tamed, that grows with the player; it used to take the weapon's place,
and a beast-master woke with a worg and empty hands and punched its way through every fight (f385 armed only the ones whose words named
a weapon). The weapon is chosen at the Threshold, when the attributes page opens, so the player sees what they will wake with while
they decide what to raise (scenes/goddess.py); the kit hands over that one (Character.start_weapon) and chooses only for a character made
without it. (A summoner's Bound summon is not part of the kit: it is made by its summon ability, engine/summons.py, and the summoner
carries a weapon like anyone else.)

The model only chooses from lists. The engine builds the items, the companion and the purse.
"""

import random
import re


from core.models import Character, Companion, Effect
from engine import items, money
from llm.contracts import StartingKit
from llm.gateway import LLMError, generate
from world.loader import World

KIT_SYSTEM = """You equip a new character in a fantasy role-playing game with the plainest possible starting gear.
For an ordinary class, choose the one weapon id from WEAPON OPTIONS that best fits how they fight AND uses one of
  their STRONGEST ATTRIBUTES - a weapon driven by a weak attribute is nearly useless to them.
  HOW THEY FIGHT comes first: a spearman carries a spear whatever else they are, an archer a bow, a swordsman a sword.
  Casters use a focus (wand, staff, charm), performers an instrument, archers a bow or sling,
  and martial artists who fight bare-handed use hand wraps.
When COMPANION OPTIONS are listed, choose one creature id from them that fits their theme, give it a short fitting name, and
  leave weapon empty: their weapon is chosen on its own.
Respond only with JSON matching the schema."""

from llm.prompts import WORLD_FACTS
KIT_SYSTEM += "\n\n" + WORLD_FACTS

COMPANION_CATEGORIES = {"beast", "dragon", "monstrosity", "plant", "fey"}     # living things that grow - never made things


def weapon_options() -> list[items.BaseItem]:
    return [b for b in items.CATALOG.values() if b.is_weapon and not b.requires]


def companion_options(world: World) -> list:
    return [c for c in world.bestiary.values()
            if c.category in COMPANION_CATEGORIES and c.levels[0] <= 2 and not c.unique
            and c.roster and c.rarity in ("common", "uncommon") and "cracked_plains" not in c.biomes]


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


FAMILIES = ("sword", "axe", "bow", "staff", "hammer")      # (f895) the plain words inside a compound id, read by owned_act too


def weapon_words(b: items.BaseItem) -> set[str]:
    """The words a weapon answers to: its id, the words of its name and label, its tags, and the plain word inside a compound id
    (longsword: sword)."""
    out = {b.id} | set(b.tags) | set(re.findall(r"[a-z]+", f"{b.name} {b.label}".lower()))
    for w in list(out):
        for tail in FAMILIES:
            if w.endswith(tail) and w != tail:
                out.add(tail)
    return {w for w in out if len(w) >= 3}


AGENT_ENDINGS = ("", "s", "man", "men", "sman", "smen", "woman", "women", "er", "r", "ers", "rs")   # spearman, lancer, swordsmen, bows
CALLINGS = {"archer": "bow", "archers": "bow", "archery": "bow", "marksman": "bow", "knife": "dagger", "knives": "dagger",
            "bludgeon": "blunt", "bludgeons": "blunt", "cudgel": "club", "maul": "hammer", "mallet": "hammer", "flail": "blunt"}   # a calling or a plain word that names its weapon
GENERIC = {"heavy", "light", "simple", "thrown", "focus", "hand", "arcane", "warding", "blade"}     # (f385) words that fit many weapons and name none


def named_weapons(text: str, options: list) -> list:
    """The weapons the class's own words name: a word of theirs that is a weapon word, or one with an agent's ending on it (spearman,
    bowman, axeman, lancer, swordsman), or a calling that means one (archer). The engine decides this; the model only chooses among
    what fits, so a 'spearman hunter' is never handed a bow for the hunter in them. (f389) A word of the weapon's own wins over one
    that fits many: 'heavy hammer and shield' is the warhammer, not every heavy weapon with it."""
    own = weapon_named(text, options)
    if own:
        return own
    said = {w for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) >= 3}
    said |= {CALLINGS[w] for w in said if w in CALLINGS}
    fits = []
    for b in options:
        words = weapon_words(b)
        if any(w == v + end for w in said for v in words for end in AGENT_ENDINGS):
            fits.append(b)
    return fits


def weapon_named(text: str, options: list) -> list:
    """(f385) The weapons a class's words name by a word of the weapon's own (hammer, bow, bludgeon), not one that fits many (heavy,
    light)."""
    said = {w for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) >= 3}
    said |= {CALLINGS[w] for w in said if w in CALLINGS}
    return [b for b in options if any(w == v + end for w in said for v in weapon_words(b) - GENERIC for end in AGENT_ENDINGS)]


def required_weapon_options(c: Character) -> list[list[items.BaseItem]]:
    """Each group is one requirement that a weapon in the starting kit must cover."""
    from engine import martial
    options = weapon_options()
    tags = dict.fromkeys(tag for a in c.actives if (tag := martial.required_weapon(a)))
    groups = [[b for b in options if tag in b.tags] for tag in tags]
    if any(a.channel for a in c.actives):
        groups.append([b for b in options if b.reach in ("melee", "extended") and b.damage == "physical"])
    return groups


def for_concept(c: Character, options: list[items.BaseItem]) -> list[items.BaseItem]:
    return named_weapons(f"{c.concept} {c.combat_identity} {c.custom_class}", options) or options


def for_attributes(c: Character, options: list[items.BaseItem]) -> items.BaseItem:
    return max(options, key=lambda b: max(getattr(c.attributes, a, 0) for a in b.attributes))


def give_starting_kit(c: Character, class_text: str, uses_companions: bool, world: World, die: random.Random) -> str:
    """Equip the character. Returns a plain description of what they received, for the narrator. `die` is the caller's, for the
    engine's pick of a companion when the model cannot choose one."""
    rules = items.RULES
    c.coins += money.to_smallest(**rules["starting_coins"])
    c.kit_given = True
    purse = money.fmt(money.to_smallest(**rules["starting_coins"]))

    made = next((a for a in c.actives if a.effect == Effect.SUMMON and a.id == c.bound_summon), None)
    bound = (f" {(made.summoned.name if made.summoned else made.name)}, the summon they made, stands bound to them."
             if made is not None else "")
    creatures = companion_options(world) if uses_companions else []
    weapon = starting_weapon(c.start_weapon if _is_weapon(c.start_weapon) else choose_weapon(c, class_text))
    c.equipment[items.base_of(weapon).slot] = weapon
    from engine import equipment
    spares = []
    for options in required_weapon_options(c):
        usable = {b.id for b in options}
        if any(item.base in usable and equipment.check(c, item) is None for item in [weapon, *c.inventory]):
            continue
        spare = starting_weapon(for_attributes(c, for_concept(c, options)).id)
        c.inventory.append(spare)
        spares.append(spare.name)
    packed = f" Their pack holds {' and '.join('a ' + name for name in spares)}." if spares else ""
    if creatures:
        try:
            kit = _ask_kit(c, class_text, uses_companions, [], creatures)
            creature, given = world.bestiary[kit.companion], kit.companion_name.strip()
        except LLMError:                    # (f745) the engine's answer, so the first waking goes on: called by its kind, as a tamed one is
            creature, given = die.choice(creatures), ""
        name = given or creature.name
        c.companions.append(Companion(id=_slug(name) or creature.id, name=name, creature=creature.id,
                                      kind=creature.category, description=f"a {creature.name.lower()}",
                                      source="bonded before the player woke"))
        named = f" named {given}" if given else ""
        return (f"A {creature.name.lower()}{named} is with them, bonded to them - their companion - and a {weapon.name} lies "
                f"beside them; they carry a small purse of {purse}.{bound}{packed}")
    return f"A {weapon.name} lies beside them, and they carry a small purse of {purse}.{bound}{packed}"


def _is_weapon(base_id: str) -> bool:
    return base_id in items.CATALOG and items.CATALOG[base_id].is_weapon


def starting_weapon(base_id: str):
    """The weapon itself, as the kit hands it over: the plainest make of it, the same every time (the page shows this name)."""
    return items.make(base_id, items.RULES["starting_rarity"])


def choose_weapon(c: Character, class_text: str) -> str:
    """(f389) The weapon a new character wakes with, for any class: the class's own words decide when they name one (f342), a channeled
    strike needs a melee weapon (f260), and the model chooses among what is left by how they fight and their strongest attributes. If the
    model cannot answer, the one their strongest attribute drives best."""
    options = weapon_options()
    for group in required_weapon_options(c):
        options = [b for b in options if b in group] or options
    options = for_concept(c, options)
    if len(options) == 1:
        return options[0].id
    try:
        return _ask_kit(c, class_text, c.uses_companions, options, []).weapon
    except LLMError:
        return for_attributes(c, options).id


def _ask_kit(c: Character, class_text: str, uses_companions: bool, weapons: list, creatures: list):
    attrs = sorted(((a, getattr(c.attributes, a)) for a in type(c.attributes).model_fields), key=lambda x: -x[1])
    lines = [f"CLASS: {class_text}", f"RELIES ON COMPANIONS: {'yes' if uses_companions else 'no'}",
             f"STRONGEST ATTRIBUTES: {', '.join(f'{a} {v}' for a, v in attrs[:2])}"]
    if c.casting_attribute:
        lines.append(f"MAGIC USES: {c.casting_attribute} - a caster's focus should use this attribute "
                     "(wand: intelligence, charm: wisdom, lute: charisma).")
    if creatures:
        lines.append("COMPANION OPTIONS:\n" + "\n".join(f"  {b.id}: {b.name} ({b.category}, {b.size})" for b in creatures))
    if weapons:
        lines.append("WEAPON OPTIONS:\n" + "\n".join(f"  {b.id}: {b.name} ({b.reach}, {'/'.join(b.attributes)}, {', '.join(b.tags)})" for b in weapons))
    return generate(
        "starting_kit", KIT_SYSTEM, "\n".join(lines), StartingKit, temperature=0.3, max_tokens=200,
        validation_context={"needs_companion": bool(creatures), "weapons": [b.id for b in weapons],
                            "companions": [b.id for b in creatures]},
    )
