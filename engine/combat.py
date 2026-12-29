"""The combat engine. Pure rules: no model calls, no printing.

Everything here is deterministic given a random generator, so the same code runs real fights,
the danger estimate (the debug view's and the tools', f647), and the balance simulator (tools/balance.py).
"""

import contextlib
import copy
import functools
import math
import random
import re
from dataclasses import dataclass, field as dataclass_field
from pathlib import Path
from typing import Any, ClassVar, Literal, NamedTuple

import yaml
from core import yamlio
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, model_validator

from core.models import Character
from core.rules import ATTRIBUTES
from engine import ability_traits as AT
from engine import elements, items, pools, stats as _stats
from engine.battlefield import Battlefield, engaged_pair, hostile, is_foe, on_feet
from engine import streams
from engine import effects as _fx
from engine.effects import ActiveEffect
from engine.facts import Fact


RULES = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "combat.yaml").read_text(encoding="utf-8"))
# Who can reach whom lives in engine/battlefield.py since B2: zones, rows, engagement and containment, not range bands.
LARGE = {"Large", "Huge", "Gargantuan"}


def move_names_zone() -> bool:
    """(f828) The key (combat.yaml move_names_zone): on, the fight's reading may name the zone a move goes to."""
    return bool(RULES.get("move_names_zone"))


def growth(level: int) -> float:
    """How a fighter's numbers grow with level: the one formula (engine/items.py level_growth; f506: it was written twice)."""
    return items.level_growth(level)


class Bonus(BaseModel):
    modifies: str
    trigger: str
    magnitude: int
    flat: bool = False
    weapon_uid: str | None = Field(default=None, exclude_if=lambda value: value is None)


class Move(BaseModel):
    """An ability as combat sees it."""
    id: str
    name: str
    effect: str
    tier: str
    reach: str
    resource: str
    cooldown: int = 0
    attribute: str = ""
    element: str = ""              # fire, cold... read from the ability's name and description (engine/elements.py)
    rider: str = ""                # an extra effect when it lands (engine/ability_traits.py)
    shape: str = ""                # how a damage ability delivers its damage
    buff: str = ""                 # bulwark, thorns or mend (effect buff)
    buff_stat: str = ""
    command: str = ""
    channel: bool = False          # a mana strike through the wielded weapon
    movement: str = ""             # for mobility: the engine-owned movement kind (data/rules/movement.yaml, engine/movement.py)
    expressions: list[str] = []    # what its element does (data/rules/spellcraft.yaml): each rides on every hit, or is part of the control spell
    power: float = 0               # its own damage multiplier, in place of its tier's (0 = the tier's)
    cost_percent: float = 0        # its own cost, a percent of the pool, in place of its tier's (0 = the tier's)
    cast_turns: int = 0            # turns it takes, the first included; 0 = one, or two for a charged spell (engine/spellcraft.py)
    martial_form: str = ""         # a technique: strike, sweep, flurry, windup or counter (engine/martial.py)
    hits: int = 0                  # a flurry: how many hits
    maneuver: str = ""             # a technique's maneuver: trip, hamstring, rend, disarm, stagger, pin, shove, hook, sunder, feint
    spell_form: str = ""           # a mana damage spell: bolt, blast, burst, curse or charged (engine/spellcraft.py)
    heal_form: str = ""            # for healing: mend, renew, ward, cleanse, transfer or rescue (engine/healing.py)
    summon_form: str = ""          # for a summon: the form it makes (engine/summons.py)
    summon_name: str = ""          # for a summon: what the summoned being is called
    uses: int = 0                  # a relic power: how many times a fight (0 = no limit)
    text: str = ""                 # a relic power: what it does, in words (for the ability list)
    relic: dict = {}               # a relic power: its kind and numbers (engine/relics.py)
    rank: int = 0                  # (f397) a spell's rank (engine/spells.py): it and its form set its numbers
    line: str = ""
    named: bool = False            # (f397) a named spell: stronger, once a fight
    cooldown_days: int = 0         # ...and then not again for this many days (the scene keeps the day on the character)


class Part(BaseModel):
    """(f508) One part of a fighter: its own fields and no other part's; a key it does not declare is refused, never read in part."""
    model_config = ConfigDict(extra="forbid")

class Identity(Part):
    """Who this fighter is: their id and name, their side, their level and rank, what kind of creature or hire, the part they are."""
    id: str
    name: str
    side: str                            # player | ally | enemy
    level: int
    flaw: str = ""                       # a hired ally's weakness that shows in a fight (engine/quirks.py)
    flaw_used: bool = False
    size: str = "Medium"
    category: str = ""
    creature: str = ""
    spawn: str = ""                      # the id of the big-event creature this fighter is (engine/events.py), if any
    quarry_ref: str = Field(default="", exclude_if=lambda value: not value)
    rank: str = "normal"
    family: str = ""                     # a creature's family (data/world/families.yaml): how it fights
    story_id: str = ""                   # (c104) their lasting identity when wounds carry between fights
    ally_role: str = ""                  # a hired party member's role (priests heal)
    can_heal: bool = False               # a story companion who can tend wounds
    always_miss: bool = False            # the first hunt's troll: its blows go wide, but for the one that lands on her (mentor_script)


class Stats(Part):
    """What they fight with and how they are made: attributes, the weapon, their element, armour and ward, the modifiers of their kind."""
    attrs: dict[str, int]
    weapon_name: str = "fists"
    weapon_uid: str = Field(default="", exclude_if=lambda value: not value)
    weapon_tags: list[str] = Field(default_factory=list, exclude_if=lambda tags: not tags)
    weapon_damage: float = 2
    weapon_attrs: list[str] = ["strength"]
    reach: str = "melee"
    damage_type: str = "physical"
    element: str = ""                    # what this fighter's attacks are made of, if anything (a fire elemental, a red dragon)
    armor: float = 0
    ward: float = 0
    evasion_penalty: int = 0
    armor_pierce: float = 0
    crit_resist: float = 0
    offhand_spell: float = 0             # an off-hand focus's spell power
    spell_share: float = 1.0             # (f400) a hire's spells: the share of a player's spell of the same rank they hit and heal for
    adaptive: bool = False
    weary: float = 0                     # hunger and fatigue: percent change to all damage dealt (negative)
    armor_weight: str = ""               # the heaviest armor actually worn (fitted or not), for the perks that care what you carry
    wears_metal: bool = False            # any metal armor worn (Curse of Rust)


class Resources(Part):
    """The bars: health, stamina and mana against their maximums, and the shield before them."""
    hp: float
    max_hp: int
    stamina: float = 0
    max_stamina: int = 0
    mana: float = 0
    max_mana: int = 0
    shield: float = 0                    # barrier that absorbs damage before health


class Position(Part):
    """Where they stand (engine/battlefield.py): the zone and row, the facts of position, who they are tied up with, their pace."""
    zone_id: str = ""                    # where they stand on the battlefield (engine/battlefield.py), the only range model since B2
    row: str = "loose"                   # their place in their side's local formation there: front, back or loose
    position_tags: list[str] = []        # temporary personal facts of position: elevated, covered, concealed, exposed
    engaged_with: list[str] = []         # who they are tied up with in close combat: explicit, symmetric, same zone (battlefield.engage)
    hold: int = 0                        # how many enemies they contain while holding a front row (0: they hold nobody)
    pace: str = "normal"                 # slow, normal or fast (battlefield.pace_of): how fast they cover ground
    covering: str = ""                   # the ally this fighter has put themselves in front of, until their own next turn
    starts_far: bool = False             # spotted at a distance: they begin loose in a side zone when the field has one
    fled: bool = False                   # left the fight alive


class Carried(Part):
    """What they carry between rounds (engine/effects.py): every status, buff and curse as a row, and the cooldowns."""
    effects: list[ActiveEffect] = []     # (f507) every status, buff and curse on this fighter, a row each (engine/effects.py); statuses,
    #                                      status_from, ignite, poison, poison_fixed, bleed, buffs and curses below are views over them
    cooldowns: dict[str, int] = {}


class Kit(Part):
    """What they can do: their moves, their gear's and passives' bonuses, legendary effects, slays and wards, the conditional mechanics."""
    moves: list[Move] = []
    bonuses: list[Bonus] = []
    legendary: dict[str, float] = {}     # legendary effect id -> value
    slays: dict[str, float] = {}         # creature category -> bonus % (dragonslayer etc.)
    wards: dict[str, float] = {}         # creature category -> damage reduction % (dragonward etc.)
    mech_names: dict[str, str] = {}      # mechanic id -> what the passive or gear that gives it is called, for the damage breakdown
    conditional: list[dict] = []         # passive mechanics active only when a trigger is true
    tether: int = 0                      # Soul Tether: a killing blow is survived once, at this percent of max health


class Turn(Part):
    """The fight's own scratch on them: what the last rounds did, what they are casting or winding up, the tallies and the one-shots spent."""
    extra_action: Literal["", "next_turn", "remaining"] = Field(default="", exclude_if=lambda value: not value)
    mercy_ref: str = Field(default="", exclude_if=lambda value: not value)
    defending: float = 0
    move_round: int = -9
    kill_round: int = -9
    attacked_since_turn: bool = False
    hit_element: str = ""                # the element of the move being used right now
    spell_mult: float = 1.0              # while a spell is cast: 1 + its casting attribute / spell_attribute
    spell_parts: list = []               # while a spell is cast: [[label, value]] making up its weapon_damage, for the hit breakdown
    spell_kind: str = ""                 # "spell" or "channel" while one is cast
    counters: dict[str, Any] = {}        # small per-fight tallies for gear and element effects: counts, ids, [who, how much, until round] lists
    relic_uses: dict[str, int] = {}      # how many times each relic power has been used this fight
    recent_casts: list[str] = []         # the last few spells cast, in order, for the perks that count them (engine/combat_perks.py)
    last_mobility: str = ""              # the mobility ability used last, for the perks that reset it
    shadow: dict = {}                    # Shadowmark: where the shadow waits {zone, row, until, move}; empty when none
    last_hurt_by: str = ""               # the last hostile fighter whose blow landed on this one (Vengeance Leap)
    charging: dict = {}                  # a charged spell this fighter is winding up, released at the start of its next turn
    casting: dict = {}                   # (f499) the element expressions of the ability being used, while it is (engine/spellcraft.py begin/end)
    winding: dict = {}                   # a telegraphed blow being wound up: {"target": fid, "round": n}; lands on their next turn
    counter_move: dict = {}              # a readied counter (engine/martial.py), until this fighter's next turn
    sundered: float = 0                  # the share of armor broken by Sunder this fight (engine/martial.py)
    corroded: float = 0                  # acid: the share of armor and ward eaten away this fight (engine/spellcraft.py)
    attuned: str = ""                    # the element of the last spell cast, carried on the weapon (Attuned Edge)
    hardening_stacks: int = 0
    windwalker_ready: bool = False
    deathward_used: bool = False
    breath: bool = False                 # Orenna's Last Breath, unspent: one killing blow restores health and mana in full
    second_wind_used: bool = False
    first_blood_used: bool = False
    relentless: int = 0
    aegis_round: int = -1
    archmage_used: bool = False
    spells_cast: int = 0


class Behaviour(Part):
    """How they fight and yield: temperament, a family's behaviours, a boss's state, orders given, whether they surrendered or spoke."""
    temperament: str = "aggressive"
    behaviors: dict[str, float] = {}     # that family's behaviours (engine/behaviors.py)
    boss: dict = {}                      # set-piece boss state: legendary actions and resistance, phases (engine/bosses.py)
    yields_at: float = 0.0               # a foe that gives up the fight, unhurt past this, at this share of its health (never dies)
    yield_text: str = ""
    surrendered: bool = False            # yielded rather than fled: it can be taken prisoner
    unconscious_round: int = Field(default=0, ge=0, exclude_if=lambda value: not value)
    talked: bool = False                 # spoken to once this fight, for good or ill (engine/parley.py)
    order: str = ""                      # what the player told this ally to do: focus | guard | hold | heal ("" = fight on their own)
    order_target: str = ""               # the enemy a focus order names; (f406) for a heal order, who to heal ("self", or an ally's id); (f649) for a guard, whom


class Summon(Part):
    """A summon's form and maker (engine/summons.py), and a bound one's seal."""
    summon_form: str = ""                # a summon (engine/summons.py): its form - bound, sentinel, striker, swarm, totem, decoy, volatile
    summon_owner: str = ""               # fighter who summoned it or keeps the tamed companion
    summon_of: str = ""                  # the summon ability that made it
    summon_until: int = 0                # the round it fades (0: it lasts - a Bound summon)
    summon_tier: str = ""
    summon_cast: int = 0                 # tells one casting's bodies from another's
    bound: bool = False                  # held to its master by a sworn seal (the Bound Executioner)


PARTS: dict[str, type] = {"identity": Identity, "stats": Stats, "resources": Resources, "position": Position, "carried": Carried,
                          "kit": Kit, "turn": Turn, "behaviour": Behaviour, "summon": Summon}
FLAT: dict[str, str] = {name: part for part, cls in PARTS.items() for name in cls.model_fields}   # every flat name -> the part that holds it
# (f752) Whose each field is, by field: the character gives it (rebuild takes it again) or the fight owns it (rebuild keeps it)
GIVEN: frozenset[str] = frozenset("""
    name level
    attrs weapon_name weapon_uid weapon_tags weapon_damage weapon_attrs reach damage_type armor ward evasion_penalty armor_pierce crit_resist offhand_spell
    adaptive weary armor_weight wears_metal
    max_hp max_stamina max_mana
    hold pace
    moves bonuses legendary slays wards mech_names conditional""".split())
FIGHT_OWNS: frozenset[str] = frozenset("""
    id side flaw flaw_used size category creature spawn rank family story_id ally_role can_heal always_miss quarry_ref
    element spell_share
    hp stamina mana shield
    zone_id row position_tags engaged_with covering starts_far fled
    effects cooldowns
    tether
    extra_action mercy_ref defending move_round kill_round attacked_since_turn hit_element spell_mult spell_parts spell_kind counters relic_uses recent_casts
    last_mobility shadow last_hurt_by charging casting winding counter_move sundered corroded attuned hardening_stacks windwalker_ready
    deathward_used breath second_wind_used first_blood_used relentless aegis_round archmage_used spells_cast
    temperament behaviors boss yields_at yield_text surrendered unconscious_round talked order order_target
    summon_form summon_owner summon_of summon_until summon_tier summon_cast bound""".split())


def fold_flat(data: dict) -> dict:
    """(f508) Flat fighter keys folded into their parts: a part given whole (a dict or a Part) is taken as it is, flat keys of the same
    part laid over it; a key no part declares is left as it is, for extra="forbid" to name."""
    out: dict = {}
    for k, v in data.items():
        if k in PARTS:
            out[k] = v.model_dump() if isinstance(v, BaseModel) else dict(v)
    for k, v in data.items():
        if k in PARTS:
            continue
        part = FLAT.get(k)
        if part is None:
            out[k] = v
        else:
            out.setdefault(part, {})[k] = v
    return out


class Fighter(BaseModel):
    """(f508) A fighter composed of parts, each holding its own fields (decision 9: the fighter is built of parts). It is built flat
    (Fighter(id=..., hp=..., ...), as every builder and test does) or nested (the saved row); a flat key folds into its part before
    validation, so a flat f507 row loads too. The dump is nested. Every flat name is a property over its part, read and written there,
    so there is never a second copy of a figure. A key no part declares is refused, never read in part."""
    model_config = ConfigDict(extra="forbid")
    identity: Identity
    stats: Stats
    resources: Resources
    position: Position = Field(default_factory=Position)
    carried: Carried = Field(default_factory=Carried)
    kit: Kit = Field(default_factory=Kit)
    turn: Turn = Field(default_factory=Turn)
    behaviour: Behaviour = Field(default_factory=Behaviour)
    summon: Summon = Field(default_factory=Summon)

    @model_validator(mode="before")
    @classmethod
    def _fold(cls, data):
        """Flat keys go into their parts; a part given whole (a dict or a Part) is taken as it is, flat keys of the same part laid over it."""
        return fold_flat(data) if isinstance(data, dict) else data

    @classmethod
    def model_construct(cls, _fields_set=None, **values):
        """A fighter made without validation (a stand-in in a test): flat keys fold into their parts, each part made unvalidated too."""
        folded = fold_flat(values)
        parts = {k: (PARTS[k].model_construct(**v) if isinstance(v, dict) else v) for k, v in folded.items() if k in PARTS}
        for k in PARTS:
            parts.setdefault(k, PARTS[k].model_construct())
        return super().model_construct(_fields_set, **parts)

    @property
    def alive(self) -> bool:
        return self.hp > 0

    # (f507) views over the effects rows: read here, written in engine/effects.py alone
    @property
    def statuses(self) -> dict[str, int]:
        """Each status on this fighter and its rounds left, in the order they landed."""
        return _fx.statuses_of(self)

    @property
    def status_from(self) -> dict[str, str]:
        """Who put each status on this fighter (Malefic Step finds your curses by it): only the statuses still on it."""
        return _fx.sources_of(self)

    @property
    def ignite(self) -> float:
        """Burning: damage each round, from the strongest ignite on it (engine/afflictions.py); 0.0 when not burning."""
        return _fx.strength_of(self, "burning")

    @property
    def poison(self) -> list:
        """Poisoned: each stack's damage each round (engine/afflictions.py); [] when not poisoned."""
        return _fx.strength_of(self, "poisoned")

    @property
    def poison_fixed(self) -> list:
        """Poison stacks that never fade while it lives (Persistent Toxin, f268)."""
        return _fx.fixed_of(self)

    @property
    def bleed(self) -> float:
        """Bleeding: the open wound's tick (engine/afflictions.py); 0.0 when not bleeding."""
        return _fx.strength_of(self, "bleeding")

    @property
    def buffs(self) -> dict[str, dict]:
        """Timed effects (stances, commands, relic powers, renews): {key: {rounds, mech, drain, collapse, name, kind...}}, the dicts
        the rows hold (their readers tick rounds in place)."""
        return _fx.buffs_of(self)

    @property
    def curses(self) -> list:
        """Curses laid on this fighter, dealing their damage over its turns (engine/spellcraft.py), oldest first."""
        return _fx.curses_of(self)

    def best_attr(self, names: list[str]) -> int:
        return max((self.attrs.get(a, 10) for a in names), default=10)


def _delegate(name: str, part: str) -> property:
    return property(lambda self: getattr(getattr(self, part), name),
                    lambda self, value: setattr(getattr(self, part), name, value),
                    doc=f"{name}: the fighter's {part} part holds it (f508)")


for _name, _part in FLAT.items():                          # (f508) the flat names, read and written on their parts
    setattr(Fighter, _name, _delegate(_name, _part))


SHAPE = 1       # (f507) the saved fight's shape: a row of another is let go of with a line, never read in part (services/fight.py resume)


class Purpose(BaseModel):
    """(f765) What a fight is for beyond itself, kept on the fight so a resumed fight ends with it: its kind (scenes/combat_scene.py
    PURPOSES says what each does at the end), the facts its end reads, and the id of the character it is for."""
    model_config = ConfigDict(extra="forbid")
    kind: str
    data: dict = {}
    by: str = ""


class Combat(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: int = SHAPE
    round: int = 1
    battlefield: Battlefield | None = None   # the ground this fight is on (engine/battlefield.py); None in bare simulations and old saves
    gentle: bool = False           # Gentle Approach: timid animals don't flee
    fighters: list[Fighter]
    players: list[str] = []        # (f508) the player fighters' ids, in order (several in shape, decision 9); empty: every fighter on the player side
    log: list[str] = []
    over: str = ""                 # "" | victory | defeat | fled
    rounds_fought: int = 0         # (f813) the round the fight ended in, set with `over` by set_over; 0 while it goes on, and absent from the row
    place: str = ""
    conditions: list[str] = []     # triggers true for the whole fight: at_night, in_bad_weather, in_swamp...
    story: list[str] = []          # this round's events in words, for the narrator
    told: list[str] = []           # (f661) this round's lines for the player: what the engine did beside what they asked (engine/told.py)
    opened: bool = False
    focus: str = ""                # the enemy the player last went after; companions follow it
    player_acted: bool = False     # the player has done something other than run
    reserves: list[Fighter] = []   # the rest of a big camp: they join the fight in waves
    reinforce_every: int = 2       # a wave arrives every this many rounds (and at once if the field is clear)
    reinforce_count: int = 2       # how many come at a time
    reinforce_from: int = 1        # no wave comes before this round (a quiet start gives the player time)
    thrall_used: bool = False      # the first foe slain has already risen to fight for the player
    ally_reserves: list[Fighter] = []   # a party told to hold back: they reach the fight on ally_arrive
    ally_arrive: int = 3
    order_round: int = 0           # the round the player last gave an order (one a turn, and it does not use the action)
    ordered: list[str] = []        # (f383) the allies that order went to: telling the same ones again this turn corrects it
    record: bool = False           # keep a breakdown of every blow (the window's combat log); off while the odds are simulated
    serial: str = ""               # tells this fight's blows apart from another fight's
    hits: list[dict] = []          # this turn's blows: who, how the roll and the damage were worked out, what was dealt
    duel: bool = False             # a trial of rank: its duellists cannot die; the blow that would end one decides it (duellist)
    mentor: bool = False           # the first hunt's two set fights: no way out of them, and no loss (f1056: what catches a killing blow is floor_holder)
    mentor_troll: bool = False     # the second: the troll's blow lands on her, she has it held, and ends it (mentor_script, mentor_strikes)
    mentor_ally: Fighter | None = None    # she who takes that blow, has the troll held and ends it
    mentor_strike_line: str = ""   # how she ends it on a word, told to the narrator
    mentor_shove_line: str = Field(default="", exclude_if=lambda value: not value)     # (f1057) how she ends it when no word came
    mentor_struck: bool = False    # she has struck
    item_round: int = 0            # the round the player last used an item (one a turn, and it does not use up the action)
    heals: int = 0                 # how many restorations this fight has recorded, to tell their figures apart
    no_rewards: bool = False       # no experience, coin or loot for this fight (the player did not earn it)
    mentor_phase: int = 0          # the troll script: 0 its blow is still to land on her, 1 it has, 2 she has it held and waits for a word
    mentor_stalls: int = 0         # rounds she has held it since, with no word
    mentor_clear: list[str] = Field(default_factory=list, exclude_if=lambda value: not value)       # (f1057) who beside her has said that they are clear (f1107), by their fighter's id
    bound_id: str = ""             # the summon ability that holds the player's Bound summon (engine/summons.py)
    bound_fell: bool = False       # the Bound summon was destroyed in this fight: it cannot be made again until the fight is over
    mentor_hurt_line: str = ""     # the blow that lands on her, told to the narrator
    mentor_guard_line: str = ""    # how she has it held, told to the narrator each round she does
    floor_holder: str = ""         # (f863, f1056) the id of the person (an NPC's) who catches a character's killing blow, fighting in it or standing by
    known_as: dict[str, dict[str, str]] = {}   # (f853) by a player fighter's id, then an ally's (or floor_holder): what that character knows them as
    mentor_beats: list[str] = []   # (f1056) the rounds she spoke at
    burn_told: bool = False        # (f349) the element on the player's blade has been told to the narrator once; after that it is a figure, not a sentence
    effects: list[ActiveEffect] = []   # (f499) what the fight remembers between rounds (the quarry, a withering's placer, the last heal), on the row
    shown: list[str] = []          # (f499) what the player has read of this fight (the ground, the light, each foe's look): the next telling is told not to describe them again
    tamed: list[str] = []          # (f499) who was tamed in it, told at its end
    ground_told: dict = {}         # (f571) each zone as last told to the narrator and who stood there then (battlefield.note_ground_told)
    felled_by: dict[str, str] = {}  # (f412) who struck each fallen fighter down, as the story names them: a night's narration gave a
                                    # pirate's killing blow on a companion to the player's own blade
    purpose: Purpose | None = None  # (f765) a chamber, a camp, the Keeper, a town's gate: none for a fight for nothing beyond itself
    facts: list[Fact] = []         # (f809) the fight's outcomes, one typed fact each (engine/facts.py), held to facts_keep
    fact_seq: int = 0              # (f809) the last fact's number: facts are told apart by it after the oldest are let go
    shown_from: int = 0            # (f817) the last fact of the opening, whose log is emptied unprinted: the recap shows those after it
    _open: list = PrivateAttr(default_factory=list)  # (f768, f770) in progress, innermost last (OpenAction, OpenHarm): never in the row
    def set_over(self, how: str) -> None:
        """(f813) The one way a fight is set over: the ending, and the round it ended in (before finish_round adds its one)."""
        self.over = how
        self.rounds_fought = self.round
        for fighter in self.player_fighters():
            if fighter.extra_action:
                fighter.extra_action = ""
                fighter.counters.pop("acting_again", None)

    ONE_OF_THE_FIGHT: ClassVar[tuple[str, ...]] = ("mentor_ally",)             # (f643) held by name while also in `fighters`
    NOT_YET_IN_IT: ClassVar[tuple[str, ...]] = ("reserves", "ally_reserves")   # (f643) they leave their list as they enter

    @model_validator(mode="after")
    def one_fighter_each(self) -> "Combat":
        """(f643) A fight read from its row has one fighter for each person: a field that names one of `fighters` holds that very
        fighter, so an order, a wound or a draught on either is on both. Someone not in the fight yet keeps their own record."""
        for name in self.ONE_OF_THE_FIGHT:
            held = getattr(self, name)
            there = self.get(held.id) if held is not None else None
            if there is not None and there is not held:
                setattr(self, name, there)
        return self

    @model_validator(mode="after")
    def no_stale_tie(self) -> "Combat":
        """(f766) A fight read from its row holds no tie to someone out of it: one a writer saved without the release is let go of
        here, and the fight's log says so. It runs on every construction and pydantic keeps the fighters it is handed, so a
        throwaway Combat is built from fresh fighters, never from live ones whose ties it would drop."""
        from engine import battlefield as bf
        for f, oid in bf.let_go_stale(self):
            o = self.get(oid)
            self.log.append(f"{f.name} is no longer tied to {o.name if o else oid}, who is out of the fight")
        return self

    def get(self, fid: str) -> Fighter | None:
        return next((f for f in self.fighters if f.id == fid), None)

    @property
    def zone_effects(self) -> dict[str, dict]:
        """(f507) Ground a spell or a perk has changed for a while, a view over the ground rows of `effects`: {zone_id: {effect: its
        dict}} (frozen_ground {frozen_until, by}; burning_ground, static_field and the rest {until, by, ...}; sealed, a list of
        {until, edge}). Written by engine/effects.py put_ground and drop_ground alone."""
        return _fx.ground_of(self)

    @property
    def player(self) -> Fighter:
        """The first player fighter (the one the rules address as 'you' today); StopIteration when there is none."""
        return next(iter(self.player_fighters()))

    def player_fighters(self) -> list[Fighter]:
        """(f508) Every player fighter, in order: those `players` names, else everyone on the player side."""
        if self.players:
            return [f for i in self.players if (f := self.get(i)) is not None]
        return [f for f in self.fighters if f.side == "player"]

    def player_side(self) -> list[Fighter]:
        """(f508) The player's side as the foes and the rules see it: every player fighter, then the allies (alive, here, not turned)."""
        return self.player_fighters() + self.allies()

    def waiting_for(self) -> str:
        """(c118) Who still has an action to choose before the others can act."""
        return next((f.id for f in self.player_fighters() if f.extra_action == "remaining"), "")

    @property
    def waits_on_word(self) -> bool:
        """(f1057) Whether this fight waits on a word that the characters in it are clear: the troll held, her standing and yet to
        strike. The one thing the scene, the notes and the pane ask of it."""
        return self.mentor_troll and self.mentor_phase >= 2 and not self.mentor_struck and not self.over and in_fight(self, self.mentor_ally)

    def enemies(self) -> list[Fighter]:
        """The foes still in the fight (in_fight): those fighting for the foes' side now (battlefield.is_foe), so never a foe turned."""
        return [f for f in self.fighters if is_foe(f) and in_fight(self, f)]

    def foes_of(self, f: Fighter) -> list[Fighter]:
        """(f774) Whom this fighter may strike: everyone still in the fight on the other side from it now (battlefield.hostile), for a
        foe as for the player. The player's fighters first, then the allies, then the rest in the fight's order."""
        first = self.player_side()
        return [x for x in first + [y for y in self.fighters if not any(y is z for z in first)] if in_fight(self, x) and hostile(f, x)]

    def allies(self) -> list[Fighter]:
        """The allies still in the fight (in_fight): a companion, a hire, a summon or a thrall, never one down, fled or gone."""
        return [f for f in self.fighters if f.side == "ally" and in_fight(self, f)]


# ---------- telling the story ----------
# Every mechanical event is also described in words, so the narrator can dramatize what really happened.

ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]


def plain_name(name: str, counted: bool = False) -> str:
    """(f696) A fighter's name without the game's tags ("(elite)", "(bounty)") and, unless `counted`, its counter ("wolf 2"): the name
    a narrator is told."""
    out = re.sub(r"(?:\s*\([^()]*\))+\s*$", "", name or "").replace(" (elite)", "")
    return out if counted else re.sub(r"\s+\d{1,2}$", "", out)


def who(f: Fighter) -> str:
    if f.side == "player":
        return "you"
    if f.side == "ally":
        return f.name
    name = plain_name(f.name, counted=True)                  # (f422) a tag such as "(bounty)" is not their name
    if name.lower().startswith(("the ", "a ", "an ", "one of ")) or (f.boss and name[:1].isupper()):
        return name                                   # already says what it is, or is a person with a name of their own
    prefix = "the hulking " if "(elite)" in f.name else "the "
    parts = name.rsplit(" ", 1)
    if len(parts) == 2 and parts[1].isdigit() and 1 <= int(parts[1]) <= 10:
        return f"{prefix}{ORDINALS[int(parts[1]) - 1]} {parts[0]}"
    return prefix + name


def whose(f: Fighter) -> str:
    return "your" if f.side == "player" else f"{who(f)}'s"


def vb(f: Fighter, you_form: str, other_form: str) -> str:
    return you_form if f.side == "player" else other_form


def spoken_to(combat: Combat, f: Fighter) -> bool:
    """(f1056) Whether the fight is told to this fighter's character, the first of those in it; who, whose and vb say 'you' of each."""
    return f is combat.player


def condition(f: Fighter) -> str:
    if f.unconscious_round:
        return "unconscious"
    frac = f.hp / f.max_hp if f.max_hp else 0
    if frac <= 0:
        return "down"
    if frac > 0.75:
        return "barely touched"
    if frac > 0.5:
        return "wounded"
    if frac > 0.25:
        return "badly wounded"
    return "barely standing"


def severity(dealt: float, max_hp: int) -> str:
    frac = dealt / max_hp if max_hp else 0
    if frac < 0.06:
        return "barely a scratch"
    if frac < 0.15:
        return "a solid hit"
    if frac < 0.3:
        return "a heavy blow"
    return "a devastating blow"


def possessive(f: Fighter) -> str:
    """(f419) Whose weapon, said rightly: 'your' for the player, a companion's own his or her (engine/names.py CAST, Maren hers), 'their'
    for any other person, 'its' for a beast or a thing. Every ally was 'its' before: 'Odly strikes with its sword'."""
    if f.side == "player":
        return "your"
    from engine import names
    pron = names.cast().get(f.name.split()[0]) if f.side == "ally" and f.name else None
    if pron is None and f.side == "ally" and f.name == "Maren Holt":
        pron = "she"
    if pron in names.POSSESSIVE:
        return names.POSSESSIVE[pron]
    from engine.arcs import A as ARCS
    return "their" if f.ally_role or f.category in ARCS["people_categories"] else "its"


def weapon_phrase(f: Fighter) -> str:
    return f"with {possessive(f)} {f.weapon_name}"


def tell(combat: Combat, text: str, rec: dict | None = None, at: int | None = None) -> None:
    """Add an event to this round's story. A blow's event carries its tag ([h2]) so the narrator can place the figure. (f620) at: where
    in the story it goes when not at the end (what was tried, before what came of it): the story's one way in."""
    from engine import hygiene
    text = hygiene.undash(text, count=False)        # (f413) the story the narrator is handed has no dashes to copy (f403)
    if rec is not None:
        text += f" [{rec['tag']}]"
    text = text[0].upper() + text[1:]
    if at is None:
        combat.story.append(text)
    else:
        combat.story.insert(at, text)


def new_hit(combat: Combat, att: Fighter, dfn: Fighter, label: str) -> dict | None:
    """Start the record of one blow, or None when blows are not being recorded."""
    if not combat.record:
        return None
    if not combat.serial:
        fight_key(combat)
    n = 1 + max((int(h["tag"][1:]) for h in combat.hits if str(h.get("tag", "")).startswith("h")), default=0)   # (f371) not the count: merged records leave gaps
    rec = {"id": f"{combat.serial}-{combat.round}-{n}", "tag": f"h{n}", "round": combat.round, "att": att.name, "dfn": dfn.name,
           "att_side": att.side, "dfn_side": dfn.side, "label": label, "outcome": "", "chance": 0.0, "roll": 0.0,
           "note": "", "base": {}, "steps": [], "defence": {}, "extras": [], "final": 0, "figure": ""}
    combat.hits.append(rec)
    return rec


def new_heal(combat: Combat, who: Fighter, label: str, pool: str, amount: int, extras: list) -> dict | None:
    """The record of a restoration (a draught drunk), shown like a blow's: a figure in the story, and the working on hover."""
    if not combat.record:
        return None
    if not combat.serial:
        fight_key(combat)
    combat.heals += 1
    rec = {"id": f"{combat.serial}-{combat.round}-i{combat.heals}", "tag": "", "round": combat.round, "att": who.name, "dfn": who.name,
           "att_side": who.side, "dfn_side": who.side, "label": label, "outcome": "heal", "chance": 0.0, "roll": 0.0, "note": "",
           "base": {}, "steps": [], "defence": {}, "extras": extras, "final": amount, "figure": f"(+{amount} {pool})"}
    combat.hits.append(rec)
    return rec


def hit_step(rec: dict | None, mult: float, label: str, factor: float) -> float:
    """One multiplier in the damage chain, written into the record as it is applied."""
    if rec is not None and label and abs(factor - 1) > 1e-9:
        rec["steps"].append([label, round(factor, 3)])
    return mult * factor


COVER = {"dragon": "scales", "plant": "bark", "construct": "plating", "beast": "hide", "monstrosity": "hide", "lycanthrope": "hide",
         "aberration": "hide", "swarm": "mass", "ooze": "body", "elemental": "outer shell"}


def cover(f: Fighter) -> str:
    """(f373) What turns a blow on this fighter, in words: a wolf's hide, a dragon's scales, a soldier's armor. A wolf told as wearing
    'armor' came out of the narrator as plate mail."""
    if f.side in ("player", "ally") or not f.category:
        return "armor"
    return COVER.get(f.category, "armor")


def figure(rec: dict) -> str:
    out = rec["outcome"]
    if out == "miss":
        return "(miss)"
    if out == "phase":
        return "(passes through)"
    word = {"crit": "critical, ", "graze": "graze, "}.get(out, "")
    more = (f" +{rec['bleed']} from the open wound" if rec.get("bleed") else "") + "".join(f", {s}" for s in rec.get("inflicted", []))
    return f"({word}{rec['final']} damage{more})"


# ---------- building fighters ----------

def fighter_from_character(c: Character, fid: str = "player") -> Fighter:
    from engine import equipment, loadout as _loadout
    weapon = c.equipment.get("main_hand")
    _gear = _stats.gear_attributes(c)
    attrs = {a: _stats.effective(c, a, _gear) for a in ATTRIBUTES}
    armor = ward = 0.0
    raw_heaviest, heaviest = equipment.armor_weights(c)
    penalty = items.RULES["weight_classes"][heaviest]["evasion"]
    wears_metal = False
    flags = {"armor_pierce": 0.0, "crit_resist": 0.0, "adaptive": False}
    offhand_spell = 0.0
    for item in c.equipment.values():
        b = items.base_of(item)
        f = items.flags(item)
        flags["armor_pierce"] += f.get("armor_pierce", 0)
        flags["crit_resist"] += f.get("crit_resist", 0)
        flags["adaptive"] = flags["adaptive"] or bool(f.get("adaptive"))
        if b.is_offhand_focus:
            offhand_spell += items.value(item)
            continue
        if b.is_weapon:
            continue
        v = items.value(item)
        if b.ward:
            ward += v
        else:
            armor += v
            ward += v * f.get("ward_fraction", 0) / 100
        if getattr(b, "family", None) == "metal":
            wears_metal = True
    bonuses = [Bonus(modifies=p.modifies.value, trigger=p.trigger.value, magnitude=p.magnitude)
               for p in c.passives if not p.mechanic]
    bonuses.extend(equipment_bonuses(c))
    from engine import sets
    bonuses += [Bonus(modifies=e.modifies, trigger=e.trigger, magnitude=e.magnitude, flat=e.flat) for e in sets.effects(c.equipment)]
    legendary, slays, wards = dict(sets.fight(c.equipment)), {}, {}
    for p_ in c.passives:
        if p_.mechanic == "sworn_enemy" and p_.subject:
            slays[p_.subject] = slays.get(p_.subject, 0) + (p_.value or 20)
    from engine import world_perks
    for mid, v in world_perks.gift_mechanics(c).items():          # Symbiosis: the beast's gift, until the character sleeps
        legendary[mid] = legendary.get(mid, 0) + v
    for item in c.equipment.values():
        le = items.LEGENDARY.get(item.legendary_effect)
        if le:
            if le.category and le.applies == "armor":
                wards[le.category] = wards.get(le.category, 0) + le.value
            elif le.category:
                slays[le.category] = slays.get(le.category, 0) + le.value
            else:
                legendary[le.id] = legendary.get(le.id, 0) + (le.value or 1)
    if "still_water" in legendary and "body" not in c.equipment:        # monk wraps: the bare-skinned are hard to hurt
        legendary["stoneskin"] = legendary.get("stoneskin", 0) + legendary["still_water"]
    relics = []
    for slot, item in c.equipment.items():
        for k, v in (item.trait or {}).get("fight", {}).items():
            legendary[k] = legendary.get(k, 0) + (v or 1)
        if item.relic:
            r = item.relic
            relics.append(Move(id=f"relic_{slot}", name=r["name"], effect="relic", tier="moderate", reach="ranged", resource="stamina",
                               uses=r["uses"], text=r["text"], relic=r))
    from core.rules import MECHANICS
    conditional = []
    mech_names: dict[str, str] = {}
    for p in c.passives:
        m = MECHANICS.get(p.mechanic)
        if not m or m.kind != "combat":
            continue
        mech_names[p.mechanic] = p.name
        if p.when:
            conditional.append({"mechanic": p.mechanic, "when": p.when, "value": p.value})
            continue
        le = items.LEGENDARY.get(p.mechanic)
        if le and le.category and le.applies == "armor":
            wards[le.category] = wards.get(le.category, 0) + p.value
        elif le and le.category:
            slays[le.category] = slays.get(le.category, 0) + p.value
        else:
            legendary[p.mechanic] = legendary.get(p.mechanic, 0) + (p.value or 1)
    legacy = c.casting_attribute or next((x for x in c.primary_attributes if x in ("intelligence", "wisdom", "charisma")),
                                         "intelligence")
    moves = [Move(id=a.id, name=a.name, effect=a.effect.value, tier=a.tier.value, reach=a.reach.value,
                  resource=a.resource.value, cooldown=a.cooldown, movement=getattr(a, "movement", ""), heal_form=getattr(a, "heal_form", ""),
                  rider=a.rider, shape=a.shape, buff=a.buff, buff_stat=a.buff_stat, command=a.command, channel=a.channel,
                  attribute=a.attribute or (legacy if a.resource.value == "mana" else ""),
                  summon_form=a.summon_form, summon_name=a.summoned.name if a.summoned else "",
                  element=a.element, expressions=list(getattr(a, "expressions", []) or []), power=getattr(a, "power", 0),
                  cost_percent=getattr(a, "cost_percent", 0), cast_turns=getattr(a, "cast_turns", 0),
                  martial_form=getattr(a, "martial_form", ""), hits=getattr(a, "hits", 0), maneuver=getattr(a, "maneuver", ""),
                  spell_form=getattr(a, "spell_form", ""), rank=getattr(a, "rank", 0), line=getattr(a, "line", ""),
                  named=getattr(a, "named", False), cooldown_days=getattr(a, "cooldown_days", 0))
             for a in _loadout.prepared(c)] + relics      # only what is brought (engine/loadout.py)      # the planned element, never read from the words
    if weapon:
        b = items.base_of(weapon)
        wname, wdmg, wattrs, reach, dtype = weapon.name, items.value(weapon), b.attributes, b.reach, b.damage
        if weapon.legendary_effect == "longreach" and reach == "melee":
            reach = "extended"
    else:
        wname, wdmg, wattrs, reach, dtype = "fists", RULES["damage"]["unarmed"], ["strength"], "melee", "physical"
    from engine import needs, martial
    required = {tag for m in moves if (tag := martial.required_weapon(m))}
    return Fighter(
        id=fid, name=c.name, side="player", level=c.level, attrs=attrs,
        hp=pools.current(c, "health"), max_hp=pools.maximum(c, "health"),
        stamina=pools.current(c, "stamina"), max_stamina=pools.maximum(c, "stamina"),
        mana=pools.current(c, "mana"), max_mana=pools.maximum(c, "mana"),
        weapon_name=wname, weapon_damage=wdmg, weapon_attrs=wattrs, reach=reach, damage_type=dtype,
        weapon_tags=[tag for tag in b.tags if tag in required] if weapon else [],
        weapon_uid=weapon.uid if weapon and any(bonus.weapon_uid for bonus in bonuses) else "",
        armor=armor, ward=ward + attrs["wisdom"] * RULES["mitigation"]["wisdom_ward"],
        evasion_penalty=penalty, bonuses=bonuses, moves=moves,
        armor_pierce=min(90, flags["armor_pierce"]), crit_resist=min(90, flags["crit_resist"]),
        offhand_spell=offhand_spell, adaptive=flags["adaptive"],
        legendary=legendary, slays=slays, wards=wards, conditional=conditional, mech_names=mech_names, breath=bool(getattr(c, 'orenna_breath', False)),
        weary=needs.penalties(c)["damage"],
        hold=(int((RULES.get("hold", {}).get("player") or {}).get(c.archetype.value, 1)) + int(legendary.get("shield_bearer", 0)))
        if reach != "ranged" else 0,
        pace=__import__("engine.battlefield", fromlist=["pace_of"]).pace_of(armor_weight=heaviest),
        armor_weight=raw_heaviest, wears_metal=wears_metal,
    )


def wear_armor(f: Fighter, step: float) -> None:
    """(f752) What a fight takes from the armour the character gives: the armour cut by `step` percent, and the step kept after the
    others in the fighter's counters (the caller's cap bounds them), so a rebuild wears a fresh armour by the same steps to the same
    number, to the last bit."""
    f.counters["armor_steps"] = [*f.counters.get("armor_steps", []), step]
    f.armor *= 1 - step / 100


def equipment_bonuses(c: Character):
    contact = items.RULES["gear_only_stats"]["onhit"]
    for item in c.equipment.values():
        for e in items.effects(item):
            origin = None
            if e.modifies in contact:
                origin = item.uid if items.base_of(item).is_weapon else ""  # (c136) old cache armor grants a wearer effect.
            yield Bonus(modifies=e.modifies, trigger=e.trigger, magnitude=e.magnitude, flat=e.flat, weapon_uid=origin)


def recover_contact_sources(f: Fighter, c: Character) -> None:
    contact = items.RULES["gear_only_stats"]["onhit"]
    old = [b for b in f.bonuses if b.modifies in contact and b.weapon_uid is None]
    if not old:
        return
    main = c.equipment.get("main_hand")
    if (main.name if main else "fists") != f.weapon_name:
        return
    worn = [b for b in equipment_bonuses(c) if b.weapon_uid is not None]
    def signature(b):
        return b.modifies, b.trigger, b.magnitude, b.flat
    old.sort(key=signature)
    worn.sort(key=signature)
    if [signature(b) for b in old] == [signature(b) for b in worn]:
        for previous, current in zip(old, worn):
            previous.weapon_uid = current.weapon_uid
        f.weapon_uid = main.uid if main and any(b.weapon_uid for b in worn) else ""


def rebuild(f: Fighter, c: Character) -> None:
    """(f752) The one Character -> Fighter step for a fighter already in a fight: every field the character gives (GIVEN) is taken
    again from a fighter built fresh, every field the fight owns (FIGHT_OWNS) is kept. A maximum's gain is added to the current value
    and a current is held under a maximum that fell; the fresh armour is worn by the steps the fight took (wear_armor); a pace the fight
    quickened stays fast until the quickening ends and then falls back to the fresh pace."""
    fresh = fighter_from_character(c, f.id)
    for cur, top in (("hp", "max_hp"), ("stamina", "max_stamina"), ("mana", "max_mana")):
        gained = getattr(fresh, top) - getattr(f, top)
        setattr(f, top, getattr(fresh, top))
        if gained > 0:
            setattr(f, cur, min(getattr(f, top), getattr(f, cur) + gained))
        elif gained < 0:
            setattr(f, cur, min(getattr(f, top), getattr(f, cur)))
    for name in sorted(GIVEN - {"max_hp", "max_stamina", "max_mana", "armor", "pace"}):
        setattr(f, name, getattr(fresh, name))
    steps = f.counters.get("armor_steps", [])
    older = sum(steps) < f.counters.get("corroded", 0)        # (f752) worn before steps were kept (a fight saved earlier): left as it is
    if not older:
        armor = fresh.armor
        for step in steps:
            armor *= 1 - step / 100
        f.armor = armor
    if f.counters.get("quick_until") is None:
        f.pace = fresh.pace
    elif fresh.pace == "fast":                                # (f752) quickened: fast until it ends (on_turn_start), then pace_was
        f.counters.pop("pace_was", None)
    else:
        f.counters["pace_was"] = ["slow", "normal", "fast"].index(fresh.pace)


def creature_attrs(profile: dict[str, int], level: int) -> dict[str, int]:
    budget = 100 + 5 * (max(1, level) - 1)
    total = sum(profile.values()) or 1
    return {a: max(1, round(budget * profile.get(a, 10) / total)) for a in ATTRIBUTES}


def calibration(level: int, key: str = "calibration") -> tuple[float, float]:
    """(health, damage) multipliers that keep a wild creature's strength in step with what gear gives a character at this level.
    Anchors are in data/rules/combat.yaml (creatures.calibration), measured with tools/tune.py; levels in between blend smoothly."""
    pts = RULES["creatures"].get(key)
    if not pts:
        return 1.0, 1.0
    if level <= pts[0][0]:
        return pts[0][1], pts[0][2]
    for (l0, h0, d0), (l1, h1, d1) in zip(pts, pts[1:]):
        if level <= l1:
            t = (level - l0) / (l1 - l0)
            return h0 + (h1 - h0) * t, d0 + (d1 - d0) * t
    return pts[-1][1], pts[-1][2]



def fight_key(combat) -> str:
    """(f439) This fight's own mark, made once from the ids stream and kept with the fight: it tells its blows' records apart from another
    fight's (never id(combat), which a later fight can be handed once this one is gone, and a reloaded fight is a new object). (f500)
    Drawn as the fight is made (scenes/combat_scene.py begin), so no estimate's copy and no later read draws it: here only for a fight
    built without the scene (a simulation of the camp's odds, a test's bare Combat), when a blow is first recorded."""
    if not combat.serial:
        combat.serial = streams.new_id(4)
    return combat.serial


_LIFT_CACHE: dict = {}


def _raw_power(creature, level: int, late) -> float:
    """Health times damage for a creature at a level before rank, pack and calibration: what it costs a character to beat it."""
    cr = RULES["creatures"]
    attrs = creature_attrs(creature.profile or {a: 10 for a in ATTRIBUTES}, level)
    hp = (10 + 5 * (level - 1) + 3 * attrs["constitution"] + 0.5 * attrs["strength"]) * cr["health_factor"] * cr["size_health"].get(creature.size, 1)
    over = max(0, level - late["start_level"]) * late.get("size_factor", {}).get(creature.size, 1.0) if late else 0
    hp *= 1 + (late["health"] * over if late else 0)
    dmg = cr["size_damage"].get(creature.size, 3) * growth(level) * (1 + (late["damage"] * over if late else 0))
    natural = cr["natural_armor"].get(getattr(creature, "category", ""), 1) * (1 + (late["armor"] * over if late else 0))
    hp *= 1 + natural / RULES["mitigation"]["armor_k"]       # armor makes every point of health take longer to chew through
    return hp * dmg


def power_lift(creature, level: int, late) -> tuple[float, float]:
    """(health, damage) multipliers that lift a creature weaker than the benchmark build of its level toward it. Stronger creatures are
    left as they are, so a dragon still outclasses a wolf of the same level. Rules: creatures.lift in combat.yaml."""
    lf = RULES["creatures"].get("lift")
    if not lf:
        return 1.0, 1.0
    key = (level, creature.id)
    if key not in _LIFT_CACHE:
        from types import SimpleNamespace
        ref = SimpleNamespace(profile={a: lf["benchmark_score"] for a in ATTRIBUTES}, size=lf["benchmark_size"], category=lf["benchmark_category"], id="ref")
        ratio = _raw_power(ref, level, late) / max(1.0, _raw_power(creature, level, late))
        s = min(lf["max"], max(1.0, ratio ** (lf["strength"] / 2)))
        t = min(1.0, max(0.0, (level - lf["from_level"]) / max(1, lf["full_level"] - lf["from_level"])))   # phased in with level
        s = 1 + (s - 1) * t
        _LIFT_CACHE[key] = (s, s)
    return _LIFT_CACHE[key]


def hold_of(reach: str, rank: str = "normal", size: str = "Medium", role: str = "") -> int:
    """How many enemies this fighter contains while holding a front row (data/rules/combat.yaml hold). The same law for everyone:
    ranged fighters hold nobody; rank and bulk hold more; a hired ally holds what their role says."""
    H = RULES.get("hold") or {}
    if reach == "ranged":
        return 0
    if role:
        return int((H.get("ally") or {}).get(role, 1))
    if rank == "boss":
        return int(H.get("boss", 3))
    if rank == "elite" or size in ("Huge", "Gargantuan"):
        return int(H.get("elite", 2))
    return int(H.get("normal", 1))


def fighter_from_creature(creature, level: int, rank: str, fid: str, name: str = "", start: str = "near", late: bool = True) -> Fighter:
    late_flag = late
    cr = RULES["creatures"]
    attrs = creature_attrs(creature.profile or {a: 10 for a in ATTRIBUTES}, level)
    rank_rule = cr["rank"][rank]
    es = cr.get("elite_scaling")
    if es and rank == "elite" and late_flag:         # elites keep getting stronger past a level, so they stay a threat to a strong character
        t = min(1.0, max(0.0, (level - es["from_level"]) / max(1, es["full_level"] - es["from_level"])))
        rank_rule = {"health": rank_rule["health"] * (1 + (es["health"] - 1) * t), "damage": rank_rule["damage"] * (1 + (es["damage"] - 1) * t)}
    raw_hp = 10 + 5 * (level - 1) + 3 * attrs["constitution"] + 0.5 * attrs["strength"]
    late = cr.get("late_growth") if late_flag else None
    over = max(0, level - late["start_level"]) * late.get("size_factor", {}).get(creature.size, 1.0) if late else 0
    raw_hp *= 1 + (late["health"] * over if late else 0)
    pack = cr["pack"]["health"] if creature.group[0] >= 2 and cr.get("pack") else 1.0
    cal_health, cal_damage = calibration(level) if late_flag else (1.0, 1.0)
    if late_flag and creature.group[0] >= 2:
        ph, pd = calibration(level, "pack_calibration")
        cal_health, cal_damage = cal_health * ph, cal_damage * pd
    even_h, even_d = (power_lift(creature, level, late) if late_flag else (1.0, 1.0))
    max_hp = max(1, round(raw_hp * cr["health_factor"] * cr["size_health"].get(creature.size, 1) * rank_rule["health"] * pack * cal_health * even_h))
    words = " ".join(creature.attacks).lower()
    ranged = any(w in words for w in cr["ranged_attack_words"])
    magical = creature.category in cr["magical_categories"]
    dmg = cr["size_damage"].get(creature.size, 3) * growth(level) * rank_rule["damage"] * (1 + (late["damage"] * over if late else 0))
    dmg *= cal_damage * even_d
    if creature.group[0] >= 2 and cr.get("pack"):
        dmg *= cr["pack"]["damage"]
    soft = cr.get("low_level_damage")
    if soft and level < soft["full_by_level"]:
        eased = 1.0 if level <= soft["soft_until_level"] else \
            (soft["full_by_level"] - level) / (soft["full_by_level"] - soft["soft_until_level"])
        dmg *= 1 - (1 - soft["factor"]) * eased
    attack = re.sub(r"\s*\([^)]*\)", "", next((a for a in creature.attacks), "strike")).strip() or "strike"   # (f419) no '(Fiend Form Only)
    fighter = Fighter(
        id=fid, name=name or creature.name.lower(), side="enemy", level=level, size=creature.size,
        category=creature.category, creature=creature.id, rank=rank, attrs=attrs, hp=max_hp, max_hp=max_hp,
        weapon_name=attack.lower(), weapon_damage=dmg, element=elements.of_creature(creature),
        weapon_attrs=["strength", "dexterity"], reach="ranged" if ranged else "melee",
        damage_type="magical" if magical and ranged else "physical",
        armor=cr["natural_armor"].get(creature.category, 1) * growth(level) * (1 + (late["armor"] * over if late else 0)),
        ward=(2 if magical else 0) * growth(level) + attrs["wisdom"] * RULES["mitigation"]["wisdom_ward"],
        starts_far=start == "far", hold=hold_of("ranged" if ranged else "melee", rank, creature.size),
        pace=__import__("engine.battlefield", fromlist=["pace_of"]).pace_of(creature.size, creature.category), temperament=creature.temperament,
    )
    if late_flag:
        from engine import behaviors
        behaviors.apply(fighter, creature)
    return fighter


def companion_fighter(shape, level: int, fid: str, name: str, gift: bool = False) -> Fighter:
    """A companion: a living creature, tamed - its kind's stats, strengthened by the companion rule as the player grows.
    (A summon is not a companion: engine/summons.py builds those from their caster.)"""
    f = fighter_from_creature(shape, level, "normal", fid, name, "near", late=False)
    g = RULES["creatures"].get("companion_gift")
    c = RULES["creatures"].get("companion")
    if gift and g:                          # an animal given as a reward: a helper, not a partner
        f.max_hp = f.hp = round(f.max_hp * g["health"])
        f.weapon_damage *= g["damage"]
    elif c:
        over = max(0, level - c["start_level"])
        f.max_hp = f.hp = round(f.max_hp * (c["health"] + c["late_health"] * over))
        f.weapon_damage *= c["damage"] + c["late_damage"] * over
    f.side = "ally"
    return f


# ---------- rules ----------

CATEGORY_TRIGGERS = {"undead": "against_undead", "fiend": "against_fiends", "fey": "against_fey", "beast": "against_beasts",
                     "swarm": "against_beasts", "celestial": "against_celestials", "lycanthrope": "against_lycanthropes"}


def active_triggers(f: Fighter, combat: Combat, target: Fighter | None = None, incoming_magic: bool = False) -> set[str]:
    t = {"always"} | set(combat.conditions)
    if target and target.category in CATEGORY_TRIGGERS:
        t.add(CATEGORY_TRIGGERS[target.category])
    if combat.round - f.move_round <= 1:
        t.add("after_moving")
    if f.attacked_since_turn:
        t.add("when_attacked")
    if f.defending:
        t.add("while_defending")
    if f.hp < f.max_hp / 3:
        t.add("at_low_health")
    if "elevated" in f.position_tags:
        t.add("while_elevated")
    if target and target.size in LARGE:
        t.add("against_large_foes")
    if incoming_magic:
        t.add("against_magic")
    if combat.round == 1:
        t.add("first_round_of_combat")
    if combat.round - f.kill_round <= 1:
        t.add("after_defeating_foe")
    if f.side == "player" and combat.allies():
        t.add("with_companion_present")
    return t


def bonus(f: Fighter, stat: str, triggers: set[str]) -> float:
    """Percentage (or chance points) from passives and percentage gear; flat gear amounts are in flat_bonus."""
    return sum(b.magnitude for b in f.bonuses if b.modifies == stat and b.trigger in triggers and not b.flat)


def contact_bonus(f: Fighter, stat: str, triggers: set[str], weapon_uid: str) -> float:
    return sum(b.magnitude for b in f.bonuses if b.modifies == stat and b.trigger in triggers and not b.flat
               and (not b.weapon_uid or b.weapon_uid == weapon_uid))


def flat_bonus(f: Fighter, stat: str, triggers: set[str]) -> float:
    return sum(b.magnitude for b in f.bonuses if b.modifies == stat and b.trigger in triggers and b.flat)


def in_fight(combat: Combat | None, f: Fighter) -> bool:
    """(f763) Still in the fight: alive, not fled (nor yielded), and one of the fight's fighters by id, so not one leave(..., "gone")
    took off the field. With no fight (a bare simulation), alive and not fled."""
    if not on_feet(f):
        return False
    if combat is None:
        return True
    for x in combat.fighters:                           # (f774) the same object first, cheaply: asked on every blow and list of foes
        if x is f:
            return True
    return any(x.id == f.id for x in combat.fighters)


def reaches(combat: Combat | None, f: Fighter, by: Fighter | None = None) -> bool:
    """(f772) Whether harm can still reach this fighter: in the fight, not held by a floor in the harm in progress, and, for a strike,
    not held by a floor in an earlier strike of the same striker's on it in this action (may_strike). A floor that holds a harm holds
    the whole of it, whatever carries it: a blow's torn wound, its riders, a gear element's damage, a Death's Door it sets off; a
    curse's Death's Door. One striker's strikes on one target in one action (a flurry, a volley, a follow-through, a perk's repeat)
    are one blow; another striker's is its own, and so is a harm that is no strike (a curse's turn, a tick). by: the striker of a
    strike about to begin, when no harm is open yet. Every damage path, side_damage, add_status and the blow's own riders ask it."""
    now = harm_now(combat)
    if now is not None and any(x is f for x in now.floored):
        return False
    by = by if by is not None else (now.att if now is not None and now.strike and now.dfn is f else None)
    return may_strike(combat, by, f) if by is not None else in_fight(combat, f)


def may_strike(combat: Combat | None, att: Fighter, dfn: Fighter) -> bool:
    """(f773) Whether a strike of att's on dfn may begin: dfn still in the fight, and no floor held it in an earlier strike of att's on
    it in this action. What the head of a blow asks (through reaches); a readied counter and a riposte ask it before they are told or
    spent, and a counter meets only a blow it may answer."""
    act = open_action(combat)
    if act is not None and any(a is att and d is dfn for a, d in act.floored):
        return False
    return in_fight(combat, dfn)


def hold_in_harm(combat: Combat | None, f: Fighter) -> None:
    """(f772) A floor has held this fighter: noted on the harm in progress (the innermost) for as long as it lasts and, when it was
    the target of a strike (a blow), on the action in progress against that strike's striker. A harm that is no strike (a curse's
    turn) notes nothing on the action: its hold lasts its own record."""
    now = harm_now(combat)
    if now is None:
        return
    if not any(x is f for x in now.floored):
        now.floored.append(f)
    act = open_action(combat)
    if act is not None and now.strike and f is now.dfn and not any(a is now.att and d is f for a, d in act.floored):
        act.floored.append((now.att, f))


def takes_turn(combat: Combat | None, f: Fighter) -> bool:
    """(f769) Whether this fighter has a turn: in the fight (in_fight: not down, fled, yielded, tamed, bound or freed). Every way into
    a turn asks it at the moment of the turn: start_turn, enemy_turn and ally_turn. (f1057) Nor has a foe while the one who has it held waits
    on a word."""
    return in_fight(combat, f) and not (combat is not None and combat.waits_on_word and engaged_pair(f, combat.mentor_ally))


def duellist(combat: Combat, f: Fighter) -> bool:
    """(f771) Whether this fighter decides the trial of rank it stands in, read from the fight as it stands: one of its player fighters,
    or a foe nobody summoned. A summon on either side, and anyone else on the player's side, decides nothing."""
    return not f.summon_form and (is_foe(f) or any(p is f for p in combat.player_fighters()))


def no_summons(combat: Combat) -> str:
    """(f771) Why no summon may stand in this fight, or '' when one may. Only a trial of rank can keep summons out, and only while
    data/rules/guild.yaml trial.summons says so, in that table's own words (summons_refused). Every summon made inside asks it
    (engine/summons.py refuse), and the door asks it through stands."""
    if not combat.duel:
        return ""
    from engine import quests
    t = quests.G["trial"]
    return "" if t["summons"] else t["summons_refused"]


def stands(combat: Combat, f: Fighter) -> bool:
    """(f771) Whether this fighter may stand in this fight: anyone in a fight that is no trial of rank; in a trial its duellists, and a
    summon while no_summons lets one in (a summon is its summoner's own ability), never a companion or a hire. The door asks it of
    everyone (services/fight.py begin, engine/summons.py join_bound)."""
    return not combat.duel or duellist(combat, f) or (bool(f.summon_form) and not no_summons(combat))


LEAVINGS = ("fled", "yielded", "gone")       # (f766) how a fighter leaves: out of it alive, out of it a prisoner, off the field


def leave(combat: Combat, f: Fighter, how: str, line: str = "", by: Fighter | None = None, why: str = "") -> bool:
    """(f766) The one way a living fighter goes out of the fight: every tie released first, then fled (it ran, stood down or bolted),
    yielded (fled, and can be taken prisoner) or gone (off the field: tamed, bound, freed by the seal). One who is down or already
    out does not leave: False, and the fight's log says so. (f809) Its fact, with the caller's line: who left and how, and by whose
    doing when there is one."""
    if how not in LEAVINGS:
        raise ValueError(f"a fighter leaves a fight {' or '.join(LEAVINGS)}, not {how!r}")
    if not in_fight(combat, f):
        combat.log.extend([f"{f.name} is down and cannot leave the fight" if not f.alive else f"{f.name} has already left the fight"]
                          + ([line] if line else []))     # (f817) no leaving, no fact: exempt in the guard (bare_log_writes_809)
        return False
    from engine import battlefield as bf
    bf.release(combat, f)
    if fighter_for(combat, combat.floor_holder) is f:
        combat.floor_holder = ""                          # (f1056) whoever leaves the fight catches no one in it
    if how == "gone":
        combat.fighters[:] = [x for x in combat.fighters if x is not f]
    else:
        f.fled, f.surrendered = True, how == "yielded"
    from engine import facts
    facts.write(combat, "leave", by, f, how, what=f.name if how == "gone" else "", why=why, line=line)
    return True


FOE_EFFECTS = ("damage", "control", "influence")       # (f763) the abilities that need a foe to land on


def aim(combat: Combat, att: Fighter, move: Move, target: Fighter | None) -> Fighter | None:
    """(f763) Who an ability goes at: one that needs a foe, named at someone no longer a foe in the fight (down, fled or turned),
    goes at the nearest foe standing (None when none stands); anything else keeps its target. Only the player's side acts
    through act_ability, so the foes are Combat.enemies(). (f772) A foe a floor held in this striker's blow earlier in the action
    is no foe for it to go at again (a perk's repeat)."""
    foes = [e for e in combat.enemies() if reaches(combat, e, by=att)]
    if target is None or any(e is target for e in foes):
        return target
    from engine import battlefield as bf
    if move.effect not in FOE_EFFECTS and not (move.effect == "mobility" and not bf.kin(att, target)):
        return target
    return bf.closest(combat, att, foes)


def is_companion(f: Fighter) -> bool:
    """A companion: a tamed, living creature (not a summon, a hired party member or a risen thrall)."""
    return f.side == "ally" and not f.ally_role and not f.id.startswith("thrall") and not f.summon_form


def kind_word(bestiary, f: Fighter) -> str:
    """(f854) A foe's kind as a line names it: its creature's name in lower case ('' for one of no kind the bestiary holds, a person
    fought by name). What an order is matched by, and what the first-time notes name."""
    c = bestiary.get(getattr(f, "creature", "") or "") if bestiary else None
    return c.name.lower() if c is not None else ""


def by_kind(bestiary, foes: list, low: str, focus: str = "", *, plural) -> "Fighter | None":
    """(f854) The foe a line names by its kind: of the kinds standing whose word or plural (the caller's `plural`, quests.plural) the
    line holds, the one named first, the longest at that place (so 'bandit captain' is not 'bandit'); the focus if it is of that kind,
    else the first of that kind in the fight's order; None when the line names none."""
    best = None
    for k in dict.fromkeys(kind_word(bestiary, e) for e in foes):    # (f854) the fight's order, never a set's: a tie goes the same way each run
        for w in (k, plural(k)) if k else ():
            m = re.search(rf"(?<![\w']){re.escape(w)}(?![\w'])", low)
            if m and (best is None or (m.start(), -len(w)) < best[:2]):
                best = (m.start(), -len(w), k)
    if best is None:
        return None
    of_kind = [e for e in foes if kind_word(bestiary, e) == best[2]]
    return next((e for e in of_kind if e.id == focus), of_kind[0])


def takes_orders(f: Fighter) -> bool:
    """(f854) An ally an order can be given to: standing, and a hire or a companion (the orders' test, and the first-time note's)."""
    return f.alive and bool(f.ally_role or is_companion(f))


def takes_items(f: Fighter) -> bool:
    """(f854) An ally an item can be handed to in a fight: standing, and a hire (the hand-over's test, and the first-time note's)."""
    return f.alive and bool(f.ally_role)


def _still(f: Fighter) -> bool:
    """A summon that neither moves nor strikes (a totem, a decoy)."""
    if not f.summon_form:
        return False
    from engine import summons
    return bool(summons.FORMS.get(f.summon_form, {}).get("still"))


def fights_for_you(f: Fighter) -> bool:
    """One of the player's own: a companion or a summon (the things 'your companions' perks and commands reach) - not a hired party
    member or a risen thrall."""
    return f.side == "ally" and not f.ally_role and not f.id.startswith("thrall")


def keeper_of(combat: Combat, companion: Fighter) -> Fighter | None:
    if not fights_for_you(companion):
        return None
    players = combat.player_fighters()
    if companion.summon_owner:
        return next((p for p in players if p.id == companion.summon_owner), None)
    return players[0] if len(players) == 1 else None


def companion_boost(combat: Combat, companion: Fighter, stat: str) -> float:
    keeper = keeper_of(combat, companion)
    return bonus(keeper, stat, active_triggers(keeper, combat)) if keeper else 0


def mechanics(f: Fighter, combat: Combat | None, other: Fighter | None = None) -> dict[str, float]:
    """Every mechanic active for this fighter right now: legendary gear, passives, and conditional passives."""
    from engine import stacking
    sources = [f.legendary]
    if f.buffs:
        from engine import relics
        sources.append(relics.buff_mechanics(f))
    if f.conditional and combat is not None:
        active = active_triggers(f, combat, other)
        sources += [{c["mechanic"]: c["value"] or 1} for c in f.conditional if c["when"] in active]
    out, _ = stacking.combine("mechanics", {"sources": sources})   # (f506) the recipe: additive
    return out


def category_bonus(f: Fighter, active: dict[str, float], target: Fighter | None, kind: str) -> float:
    """Slayer (kind='slay') or ward (kind='ward') percentage against the target's creature category."""
    if not target:
        return 0
    total = (f.slays if kind == "slay" else f.wards).get(target.category, 0)
    for mid, v in active.items():
        le = items.LEGENDARY.get(mid)
        if le and le.category and le.category == target.category and (le.applies == "armor") == (kind == "ward"):
            total += v
    return total


def status_mod(f: Fighter, key: str) -> float:
    return sum(RULES["statuses"].get(s, {}).get(key, 0) for s in f.statuses)


def hit_parts(att: Fighter, dfn: Fighter, combat: Combat) -> tuple[float, list[list]]:
    """The chance to hit and every step that makes it: [label, points] pairs, starting from the base for an equal match-up."""
    h = RULES["hit"]
    a = att.best_attr(att.weapon_attrs)
    d = dfn.attrs.get("dexterity", 10)
    steps = [["equal match-up", h["base"]], [f"{'accuracy' if a >= d else 'evasion'} edge ({a} against {d})", h["spread"] * (a - d) / max(1, a + d)]]
    acc = bonus(att, "accuracy", active_triggers(att, combat, dfn))
    if acc:
        steps.append(["accuracy from passives and gear", acc])
    ev = bonus(dfn, "evasion", active_triggers(dfn, combat, att))
    if ev:
        steps.append(["their evasion", -ev])
    slip = mechanics(dfn, combat, att).get("evasion", 0)
    if slip:
        steps.append(["slipping away", -slip])
    if dfn.evasion_penalty:
        steps.append(["their footing", -dfn.evasion_penalty])
    st = status_mod(att, "accuracy") - status_mod(dfn, "evasion")
    if st:
        steps.append(["conditions", st])
    if "elevated" in att.position_tags and "elevated" not in dfn.position_tags:
        steps.append(["high ground", RULES["elevated_accuracy"]])
    from engine import battlefield as bfm
    if att.reach == "ranged" and att.damage_type == "physical" and (bfm.tied(combat, att) if combat is not None else att.engaged_with):
        steps.append(["point-blank (a ranged weapon with a foe on top of you)", -h.get("point_blank", 0)])     # (f766) only someone standing on them
    if combat is not None:
        steps += [st for st in bfm.hit_modifiers(combat, att, dfn) if st[0] != "high ground"]
    chance = sum(v for _, v in steps)
    return max(h["min"], min(h["max"], chance)), [[n, round(v, 1)] for n, v in steps if abs(v) >= 0.05]


def hit_chance(att: Fighter, dfn: Fighter, combat: Combat) -> float:
    return hit_parts(att, dfn, combat)[0]


def roll_attack(att: Fighter, dfn: Fighter, combat: Combat, rng: random.Random, trace: dict | None = None) -> tuple[str, float]:
    """Returns (outcome, chance). outcome: miss | graze | hit | crit."""
    chance, hit_steps = hit_parts(att, dfn, combat)
    if is_open(dfn, combat.round):
        chance = min(RULES["hit"]["max"], chance + RULES["opening"]["accuracy"])
        hit_steps = hit_steps + [["they are open", RULES["opening"]["accuracy"]]]
    r = rng.uniform(0, 100)                         # high is good: a hit needs a roll of (100 - chance) or more, a crit lands in the top of the range
    dm = mechanics(dfn, combat, att)
    if "blur" in dm:
        r = min(r, rng.uniform(0, 100))             # Blur: the attack is rolled twice and the worse roll is kept (f244)
        hit_steps = hit_steps + [["rolled twice, the worse kept (Blur)", 0]]
    c = RULES["crit"]
    dex_a, dex_d = att.attrs.get("dexterity", 10), dfn.attrs.get("dexterity", 10)
    crit = c["base"] + c["dexterity_spread"] * max(0, dex_a - dex_d) / max(1, dex_a + dex_d)
    crit += mechanics(att, combat, dfn).get("killer_instinct", 0)
    crit += mechanics(att, combat, dfn).get("precision", 0)             # Precision (f235)
    crit += bonus(att, "crit_chance", {"always"})
    if is_open(dfn, combat.round):
        crit += RULES["opening"]["crit"]
    if "elevated" in att.position_tags:
        crit += mechanics(att, combat, dfn).get("vantage_fighter", 0)
    from engine import combat_perks
    crit = combat_perks.crit_chance(combat, att, crit)
    crit = min(c.get("max", 50) * (combat_perks.crit_cap_mult(combat, att)), crit)
    crit *= 1 - dfn.crit_resist / 100
    if "brittle" in dfn.statuses:
        crit *= 2                                       # Brittle (f268): twice as likely to be struck critically
    if "humbled" in att.statuses or att.counters.get("tarnished", 0) > 0:
        crit = 0                                        # Humbled, Tarnish (f268): no critical hits
    if trace is not None:
        trace.update(hit_steps=hit_steps, chance=round(chance, 1), roll=round(r, 1), need=round(100 - chance, 1), crit=round(crit, 1), crit_need=round(100 - crit, 1))
    if r < 100 - chance:
        return "miss", chance
    if r >= 100 - crit:
        return "crit", chance
    if r < 100 - chance + RULES["hit"]["graze_band"]:
        return "graze", chance
    return "hit", chance


def crit_profile(f: Fighter) -> dict:
    """The fighter's crit numbers for display: chance against an equal-Dexterity target, the most Dexterity can add, and the damage multiplier."""
    c = RULES["crit"]
    plain = c["base"] + mechanics(f, None, None).get("killer_instinct", 0) + bonus(f, "crit_chance", {"always"})
    top = c.get("max", 50)
    return {"chance": min(top, plain), "most": min(top, plain + c["dexterity_spread"]), "multiplier": crit_multiplier(f), "cap": top}


def crit_multiplier(att: Fighter) -> float:
    """What a critical hit multiplies damage by: the base, plus the flat percentage points gear adds."""
    return RULES["crit"]["multiplier"] + bonus(att, "crit_damage", {"always"}) / 100


def damage_parts(att: Fighter, multiplier: float, triggers: set[str], variance: float = 1.0) -> dict:
    """(f506) The parts of a blow before armour, for the base_damage recipe (engine/stacking.py): the weapon, the attribute's share and
    the flat gear (none of the last two for a spell: spell base + spell power x its casting attribute, no flat attribute bonus), the
    move's multiplier, the percent from passives and gear, the variance rolled, and a spell's multiplier. The fight and the stat sheet
    read the same parts."""
    d = RULES["damage"]
    spell = att.spell_kind == "spell"
    return {"weapon": att.weapon_damage, "attr_bonus": 0.0 if spell else att.best_attr(att.weapon_attrs) * d["attribute_bonus"],
            "flat": 0.0 if spell else flat_bonus(att, "damage", triggers), "multiplier": multiplier,
            "percent": bonus(att, "damage", triggers), "variance": variance, "magic": att.spell_mult if spell else 1.0}


def raw_damage(att: Fighter, multiplier: float, triggers: set[str], rng: random.Random, steady: bool = False,
               trace: dict | None = None) -> float:
    from engine import stacking
    d = RULES["damage"]
    parts = damage_parts(att, multiplier, triggers, 1.0 if steady else rng.uniform(1 - d["variance"], 1 + d["variance"]))
    total, _ = stacking.combine("base_damage", parts)   # (f506) the recipe: weapon + attribute + flat, x multiplier x (1 + percent) x variance x magic
    if trace is not None:
        if att.spell_kind:
            trace.update(kind=att.spell_kind, parts=[[n, round(v, 1)] for n, v in att.spell_parts])
        trace.update(weapon=round(att.weapon_damage, 1), attr=att.best_attr(att.weapon_attrs), attr_bonus=round(parts["attr_bonus"], 1), spell_mult=round(att.spell_mult, 3),
                     flat=round(parts["flat"], 1), base=round(parts["weapon"] + parts["attr_bonus"] + parts["flat"], 1), pct=round(parts["percent"], 1),
                     variance=round(parts["variance"], 3), magic=round(parts["magic"], 3), multiplier=round(multiplier, 3), total=round(total, 2))
    return total


def mitigate(dfn: Fighter, amount: float, damage_type: str, attacker_level: int, combat: Combat,
             attacker: Fighter | None = None, trace: dict | None = None) -> tuple[float, float]:
    """Returns (damage taken, damage absorbed)."""
    m = RULES["mitigation"]
    if attacker and attacker.adaptive:
        damage_type = "magical" if dfn.ward < dfn.armor else "physical"
    protection = dfn.ward if damage_type == "magical" else dfn.armor
    base_prot, prot_steps = protection, []
    if dfn.buffs:
        bw = mechanics(dfn, combat).get("bulwark_ward" if damage_type == "magical" else "bulwark_armor", 0)
        if bw:
            floor = AT.T["bulwark_floor"] * m["armor_k"] * growth(attacker_level)
            protection = max(protection, floor) * (1 + bw / 100)
            prot_steps.append(["Bulwark stance", f"+{bw:g}%"])
    if status_mod(dfn, "protection"):
        prot_steps.append(["Exposed", f"{status_mod(dfn, 'protection'):+g}%"])
    protection *= max(0.1, 1 + status_mod(dfn, "protection") / 100)        # Exposing
    if dfn.sundered and damage_type != "magical":
        prot_steps.append(["Sundered", f"-{dfn.sundered:g}%"])
        protection *= 1 - dfn.sundered / 100                                # armor broken by Sunder (engine/martial.py)
    if dfn.corroded:
        prot_steps.append(["Corroded", f"-{dfn.corroded:g}%"])
        protection *= 1 - dfn.corroded / 100                                # acid has eaten into armor and ward (engine/spellcraft.py)
    am = mechanics(attacker, combat, dfn) if attacker else {}
    if attacker is not None:
        from engine import spellcraft as _sc
        if damage_type == "magical" and _sc.scorching(attacker):      # Scorch (f266): straight through the ward
            prot_steps.append(["Scorch", "-100%"])
            protection = 0.0
        if _sc.etching(attacker):                          # Etch (f268): half of it eaten through
            prot_steps.append(["Etch", "-50%"])
            protection *= 0.5
    if damage_type == "magical" and "wardbreaker" in am:
        prot_steps.append(["Wardbreaking", f"-{min(90, am['wardbreaker']):g}%"])
        protection *= 1 - min(90, am["wardbreaker"]) / 100
    pierce = (attacker.armor_pierce if attacker else 0) + am.get("piercing", 0)
    if pierce and damage_type != "magical":
        prot_steps.append(["Piercing / Sundering", f"-{min(90, pierce):g}%"])
        protection *= 1 - min(90, pierce) / 100
    reduction = armour_cut(protection, attacker_level)
    after = amount * (1 - reduction / 100)
    triggers = active_triggers(dfn, combat, incoming_magic=damage_type == "magical")
    before = after
    cuts = [["armour" if damage_type != "magical" else "ward", amount - after]]
    def_pct, def_flat = bonus(dfn, "defense", triggers), flat_bonus(dfn, "defense", triggers)
    from engine import stacking
    after, applied = stacking.combine("mitigate", {"amount": before, "percent": def_pct, "flat": def_flat})   # (f506) the recipe: percent, then flat
    cuts += applied
    step = after
    from engine import spellcraft as _scb
    guarded = not (attacker is not None and _scb.burning_through(attacker))      # Burn Through (f268): the guard counts for nothing
    if dfn.defending and guarded:
        after *= 1 - dfn.defending / 100
    stance = mechanics(dfn, combat, attacker).get("stance", 0)
    if stance and guarded:
        after *= 1 - min(60, stance) / 100
    cuts.append(["guarding", step - after])
    if trace is not None:                   # (f497) defending by its type: an int left in the float field read 0 live, 0.0 resumed from the row
        trace.update(kind=damage_type, protection=round(protection, 1), base_protection=round(base_prot, 1), prot_steps=prot_steps,
                     k=round(m["armor_k"] * growth(attacker_level), 1), who=dfn.name, reduction=round(reduction, 1),
                     raw_reduction=round(100 * protection / max(0.01, protection + m["armor_k"] * growth(attacker_level)), 1), defense_pct=round(def_pct, 1),
                     defense_flat=round(def_flat, 1), defending=round(float(dfn.defending), 1), before=round(amount, 2), after=round(after, 2),
                     cuts=[[n, round(v, 1)] for n, v in cuts if v >= 0.05])
    return after, amount - after


def armour_cut(protection: float, attacker_level: int) -> float:
    """(f506) The share of a blow armour or ward turns away, in percent: protection against the attacker's growth, capped. The fight
    (mitigate) and the stat sheet read the same line."""
    m = RULES["mitigation"]
    return min(m["cap"], 100 * protection / max(0.01, protection + m["armor_k"] * growth(attacker_level)))


def is_open(f: Fighter, round_now: int) -> bool:
    """Left open (a whiffed or interrupted big blow): attacks against them land easier for a round."""
    return f.counters.get("open_until", -9) >= round_now


def leave_open(combat: Combat, f: Fighter) -> None:
    f.counters["open_until"] = combat.round + int(RULES["opening"].get("rounds", 1))


def add_status(combat: Combat, f: Fighter, status: str, rounds: int, source: Fighter | None = None, by: Fighter | None = None,
               line: str = "") -> bool:
    """Apply a status unless something turns it aside: (f507) the eligibility stages data/rules/stages.yaml status_eligibility names,
    in order (engine/effects.py land: Unyielding, Earthshaker, Stoneform, Iron Will, an archon's ward and its longer chill, Sanctified,
    a boss's legendary resistance, the perks that change how an affliction lands, the bloodless, the affliction law, the record,
    Crippling Wounds, a wound-up blow interrupted). Returns True if it took hold. The source, when the caller knows it, is whoever did
    it: the perks that change how an affliction lands (engine/combat_perks.py) belong to one side or the other. (f768) by: who laid
    it when no source is passed (a family's venom), written on its row for the record and read by nothing that sizes or turns it.
    (f817) line: the site's words when it took hold, on the status's own fact (effects.land)."""
    return _fx.land(combat, f, status, rounds, source, by=by, line=line)


def approached(combat: Combat, f: Fighter, target: Fighter | None, n0: int, story: str, line: str, why: str = "") -> None:
    """(f817) The words of a step toward someone (battlefield.approach), on what the step did: the crossing's fact; a step taken (a
    story) that crossed nothing and left them still in another zone than the one they went at, move frozen (its feet refused it); an
    engagement (an opening taken, a closing in), move closed_in; else nothing came of it, the turn lost, out of reach."""
    from engine import battlefield as bf, facts
    if facts.last(combat, n0, "move", by=f, results=("crossed",)) is not None:
        facts.words(combat, n0, "move", line, {}, by=f, results=("crossed",))
    elif story and target is not None and combat.battlefield is not None and f.zone_id != target.zone_id:
        facts.write(combat, "move", f, target, "frozen", why=why, figures={"from": f.zone_id, "to": f.zone_id}, line=line)
    elif target is not None and bf.engaged_pair(f, target):
        facts.write(combat, "move", f, target, "closed_in", why=why or ("breach" if story == bf.BREACH else ""), line=line)
    else:
        facts.write(combat, "turn_lost", f, target, "lost", why=why or "out_of_reach", line=line)


def element_factor(dfn: Fighter, element: str) -> float:
    """How much of an element gets through the target's resistance to it alone (gear, nature, kind); above 1 is a weakness. This is
    all a burn or a poisoning has to get through (engine/afflictions.py)."""
    if not element:
        return 1.0
    from engine import stacking
    values = [b.magnitude for b in dfn.bonuses if b.trigger == "always" and b.modifies in (f"{element}_resistance", "all_elemental_resistance")]
    if dfn.element == element:
        values.append(elements.R.get("native_resist", 0))
    values.append((elements.R.get("category_resist") or {}).get(dfn.category, {}).get(element, 0))
    values.append(warded(dfn, element))                     # Attunement (f246)
    factor, _ = stacking.combine("resistance", {"values": values, "cap": elements.CAP, "floor": -100})   # (f506) below zero is a weakness
    if element == "lightning" and "conductive" in dfn.statuses:
        from engine import spellcraft as _sc
        factor *= 1 + _sc.num(_sc.EXPR["conductor"], "light", "pct", 25) / 100      # Conductor (f268)
    return factor


ELEMENT_STATUS = {"burning": "fire", "poisoned": "poison", "withered": "necrotic", "unraveled": "necrotic", "illuminated": "radiant"}


def warded(f: Fighter, element: str) -> float:
    """How much an Attunement on this fighter resists this element (0 if it is not that element's archon)."""
    if not element:
        return 0
    for b in (f.buffs or {}).values():
        if b.get("kind") == "attunement" and b.get("element") == element:
            return float(b.get("mech", {}).get("element_ward", 0))
    return 0


def attuned(f: Fighter | None, element: str) -> bool:
    """Whether this fighter is an archon of this element right now (Attunement, f246): its own effects of it are stronger."""
    return f is not None and bool(element) and any(b.get("kind") == "attunement" and b.get("element") == element
                                                   for b in (f.buffs or {}).values())


ATTUNE = {"fire": 1.5, "lightning": 1.5, "acid": 1.5, "drain": 1.5, "nature": 1.5}     # how much stronger an archon's own effects are, where it is a size      # below zero is a weakness: plants to fire, the undead to radiant


def resist_factor(dfn: Fighter, damage_type: str, element: str) -> float:
    """How much of an attack gets through the target's resistances: physical or magical, then the element it carries."""
    from engine import stacking
    kind = "physical" if damage_type == "physical" else "magical"
    through, _ = stacking.combine("resistance", {"values": [b.magnitude for b in dfn.bonuses if b.modifies == f"{kind}_resistance" and b.trigger == "always"],
                                                 "cap": elements.CAP, "floor": 0})          # (f506) the recipe: summed, clamped
    return through * element_factor(dfn, element)


def restore(combat: Combat | None, f: Fighter, amount: float, source: Fighter | None = None, rng: random.Random | None = None,
            line: str = "") -> float:
    """Every bit of health a fighter gets back in a fight comes through here (f263). Unraveled (necrotic), healing turns on its
    owner: it deals that much damage instead. Returns the health actually gained (negative when it hurt). (f817) line: the site's words,
    on the heal's fact; on a heal fact with no figures when nothing came back (full health, or turned to harm)."""
    n0 = combat.fact_seq if combat is not None else 0
    if amount <= 0 or not f.alive:
        return _healed(combat, n0, f, source, line, 0.0)
    thief = combat.get(f.counters.get("life_theft", "")) if combat is not None and f.counters.get("life_theft") else None
    if thief is not None and thief.alive and thief is not f:
        f.counters.pop("life_theft", None)                 # Life Theft (f268): this healing goes to the thief instead
        tell(combat, f"the healing meant for {who(f)} is drawn away into {who(thief)} (Life Theft)")
        return restore(combat, thief, amount, source, rng, line)     # (f817) the words go with it, onto the thief's heal
    if "unraveled" in f.statuses and combat is not None:
        dealt = side_damage(combat, f, amount, source, rng or streams.get("combat"), "magical",
                            told=lambda d: f"the healing curdles in {who(f)} and tears at {vb(f, 'you', 'it')} instead ({d})",
                            logged=lambda d: f"{f.name}'s healing turns on it: {d} damage (Unraveled)",
                            cause=combat.get(f.status_from.get("unraveled", "")), harm="healing")   # (f768) a death by it is the unraveller's
        return _healed(combat, n0, f, source, line, -float(dealt))
    before = f.hp
    f.hp = min(f.max_hp, f.hp + amount)
    if combat is not None and f.hp != before:
        from engine import facts
        facts.write(combat, "heal", source, f, "restored", figures={"hp": f.hp - before})    # (f809) a heal's fact
        if f.unconscious_round:
            wake(combat, f)
    return _healed(combat, n0, f, source, line, f.hp - before)


def wake(combat: Combat, f: Fighter) -> None:
    from engine import facts
    f.unconscious_round = 0
    line = f"{f.name} wakes up."
    facts.write(combat, "effect", None, f, "ended", what="unconscious", line=line)
    tell(combat, line)


def _healed(combat: Combat | None, n0: int, f: Fighter, source: Fighter | None, line: str, got: float) -> float:
    """(f817) restore's words, on the heal they speak of (the first on f since n0), never on one the heal set off; a heal fact with no
    figures when none was written."""
    if line and combat is not None:
        from engine import facts
        facts.words(combat, n0, "heal", line, {"kind": "heal", "by": source, "on": f, "result": "restored"}, on=f, first=True)
    return got


def gain_mana(combat: Combat | None, f: Fighter, amount: float, why: str, source: Fighter | None = None, line: str = "") -> float:
    """(f810) Mana got back in a fight (a kill's harvest, a siphon, a refund, a relic, pain turned to power): to its maximum, and its
    fact. Returns what was gained."""
    return _gain(combat, f, "mana", amount, why, source, line)


def gain_stamina(combat: Combat | None, f: Fighter, amount: float, why: str, source: Fighter | None = None, line: str = "") -> float:
    """(f810) Stamina got back in a fight (the round's momentum, a blow's, a perk's): to its maximum, and its fact."""
    return _gain(combat, f, "stamina", amount, why, source, line)


def _gain(combat, f, pool: str, amount: float, why: str, source, line: str = "") -> float:
    before = getattr(f, pool)
    setattr(f, pool, min(getattr(f, f"max_{pool}"), before + amount))
    if combat is not None and (getattr(f, pool) != before or line):
        from engine import facts                       # (f817) the site's words ride it; none came back, a heal fact with no figures
        changed = getattr(f, pool) != before
        facts.write(combat, "heal", source, f, "restored", what=why, figures={pool: getattr(f, pool) - before} if changed else None, line=line)
    return getattr(f, pool) - before


def paid(combat: Combat | None, f: Fighter, hp0: float, mana0: float, why: str, source: Fighter | None = None, line: str = "",
         stamina0: float | None = None) -> None:
    """(f810) Health, mana or stamina a fighter paid or was drained of outside the damage path (a blood price, a relic's drain, a
    transfer, a stance's upkeep): its fact, from what they had before. The line, when the site writes one, rides on it."""
    from engine import facts
    figures = {k: v for k, v in (("hp", f.hp - hp0), ("mana", f.mana - mana0),
                                 ("stamina", f.stamina - (f.stamina if stamina0 is None else stamina0))) if abs(v) >= 0.005}
    if combat is None:
        return
    if figures or line:                                # (f817) words with nothing paid: the price's fact with no figures
        facts.write(combat, "harm", source, f, "dealt", what=why, why="price", figures=figures, line=line)


AS_SOURCE: Any = object()      # (f768) a harm's death is the kill of its source, unless the caller names another cause


def take_damage(combat: Combat, dfn: Fighter, amount: float, source: Fighter | None, rng: random.Random,
                damage_type: str = "physical", rec: dict | None = None, cause=AS_SOURCE, harm: str | None = None,
                out: dict | None = None) -> int:
    """Apply final damage to a fighter, with defensive legendary effects. Returns damage actually dealt. With a record, every effect that
    changed the figure is written into it by the name of the passive or gear that caused it. (f505) The blow's path, stage by stage, as
    data/rules/stages.yaml declares it and engine/damage.py runs it: one calculation, the value and its explanation together. (f772)
    harm: what a floor that holds it calls side harm (a key of combat.yaml harms)."""
    from engine import damage
    return damage.resolve("blow", combat, dfn, amount, source, rng, damage_type, rec, cause=cause, harm=harm, out=out)


def side_damage(combat: Combat, dfn: Fighter, amount: float, source: Fighter | None, rng: random.Random,
                damage_type: str = "physical", told=None, logged=None, cause=AS_SOURCE, harm: str | None = None) -> int:
    """(f757) Damage outside a blow's own path, told in order: the caller's lines (told for the story, logged for the log; a line, or
    a function of what was dealt, "" to tell nothing) go before whatever the damage set off. Returns what was dealt. (f772) Harm that
    cannot reach its fighter (reaches) deals nothing and tells nothing; harm names it for a floor's line (a key of combat.yaml
    harms; none, and the floor says "that", after the caller's own line)."""
    if not reaches(combat, dfn):
        return 0                                           # (f773) the dead too: no floor raises one who has left
    from engine import facts
    at, log_at, n0 = len(combat.story), len(combat.log), combat.fact_seq
    dealt = take_damage(combat, dfn, amount, source, rng, damage_type, cause=cause, harm=harm)
    from engine import damage
    seen = damage.shown(combat, n0, dfn, dealt)          # (f842) its words show what it took; what it sets off reads what was dealt
    line = logged(seen) if callable(logged) else logged
    if line:                                               # (f809) the caller's line is the terminal's words of the harm's own fact
        facts.say(combat, facts.last(combat, n0, "harm", dfn) or facts.last(combat, n0, "held", dfn)
                  or facts.write(combat, "harm", source, dfn, "dealt", what=harm or "", why="side"), line, log_at)   # (f817) nothing dealt: a harm fact with no figures
    line = told(seen) if callable(told) else told
    if line:
        tell(combat, line, at=at)
    return dealt


def kill_outright(combat: Combat, dfn: Fighter, source: Fighter | None, rng: random.Random, told: str) -> bool:
    """(f773) A harm that ends a fighter with no blow's arithmetic (Death's Door): the kill outright's declared path (stages.yaml
    outright), all the health it has, past any armour, ward or barrier, meeting every floor the table gives it, then the fall step.
    The caller's line is told only when it ends them, before what their fall sets off; a floor that holds tells its own, naming the
    harm by what carries it (the source's harm in progress on them: a blow, a curse), or by the path's own word with none. Returns
    whether it ended them."""
    from engine import damage
    if not reaches(combat, dfn):
        return False
    at = len(combat.story)
    damage.resolve("outright", combat, dfn, dfn.hp, source, rng)
    if dfn.alive:
        return False
    tell(combat, told, at=at)
    return True


def apply_damage(combat: Combat, att: Fighter, dfn: Fighter, multiplier: float, label: str, rng: random.Random,
                 can_cleave: bool = True, can_riposte: bool = True, how: str = "", can_flurry: bool = True,
                 reliable: bool = False, riders=None, weapon: bool = True, *, impact: str = "") -> bool:
    """Attack roll, damage and mitigation. Returns True if it landed. A defender with a readied counter meets the first engaged blow:
    it lands weakened, and the defender strikes back (engine/martial.py). riders(landed): what the blow carries besides its damage (a
    family's venom, a slam's stun), run last and as part of the blow, so a floor that held the blow holds them too."""
    from engine import martial
    meet = martial.countering(att, dfn, combat)
    if meet:
        multiplier *= martial.FORMS["counter"]["weaken"]
    blow = OpenHarm(att, dfn, weapon=weapon and att.spell_kind != "spell")
    parent = harm_now(combat)
    if parent and parent.att is att and not parent.weapon:
        blow.weapon = False
    with in_progress(combat, blow):                        # (f768) the blow in progress, held on the fight and never in its row
        landed = _apply_damage(combat, att, dfn, multiplier, label, rng, can_cleave, can_riposte, how, can_flurry, reliable, blow=blow, impact=impact)
    if blow.fell and not blow.tail:
        credit(combat, blow.by, dfn, rng)                  # (f768) its target fell before its tail (a miss whose riposte met thorns)
    if meet:
        martial.strike_back(combat, dfn, att, rng)
    if riders is not None:
        blow.tail = True                                   # its target's fall, if any, is already paid
        with in_progress(combat, blow):                    # (f772) what the blow carries is the blow: its floors' notes hold
            riders(landed)
    return landed


@dataclass(eq=False)
class OpenHarm:
    """(f768) A harm in progress that carries more than its own damage, whatever carries it (f773): a blow, or a curse's turn at its
    target's turn start. Its striker and its target; the word a floor's line calls it (a key of combat.yaml harms); whether it is a
    strike (a blow is; a curse's turn is not, so a floor's hold on it lasts this record and notes nothing on the action, as a tick's);
    whether its tail has run, so that a fall of its target is paid at once (a curse's turn has no tail to come: it opens with it run);
    and whether its target fell inside it and by whose doing. The fall step notes such a fall here; the tail pays it. (f772) floored:
    whom a floor has held in it."""
    att: Fighter | None
    dfn: Fighter
    harm: str = "blow"
    strike: bool = True
    weapon: bool = False
    tail: bool = False
    fell: bool = False
    by: Fighter | None = None
    floored: list = dataclass_field(default_factory=list)


@contextlib.contextmanager
def in_progress(combat: Combat, rec):
    """(f770) What is in progress on the fight (an OpenAction, an OpenHarm): held on its private list for the block, and taken off
    however the block ends."""
    combat._open.append(rec)
    try:
        yield rec
    finally:
        combat._open.remove(rec)


def harm_now(combat: Combat | None, on: Fighter | None = None) -> OpenHarm | None:
    """(f773) The harm in progress: the innermost on this fight, or with `on` the innermost on that fighter; None when there is none.
    reaches, a floor's hold and a floor's word read the first; the fall step reads the second, to leave a fall to its harm's tail."""
    return next((o for o in reversed(getattr(combat, "_open", None) or []) if isinstance(o, OpenHarm) and (on is None or o.dfn is on)),
                None)


@dataclass(eq=False)
class HeldBreak:
    """(f770) A break a death's rout rolled inside an action, held to its end: the fighter, whether it yields, and the line its
    caller tells if it breaks."""
    f: Fighter
    surrender: bool
    line: str


@dataclass(eq=False)
class OpenAction:
    """(f770) The outermost action in progress (an ability, an attack, a movement or a retreat, a turn or its start, an improvisation,
    a talk, the mentor's strike, a boss's action between turns): the breaks its deaths' routs asked for, in the order they were rolled,
    settled when it is done. (f772) floored: (striker, target) for each target a floor held in that striker's blow. (f774) after:
    (fighter, line) for each line that rests on the held breaks, told once they are settled (after_breaks)."""
    held: list[HeldBreak] = dataclass_field(default_factory=list)
    floored: list = dataclass_field(default_factory=list)
    after: list = dataclass_field(default_factory=list)


def open_action(combat: Combat | None) -> OpenAction | None:
    """(f770) The action in progress on this fight, or None."""
    return next((o for o in (getattr(combat, "_open", None) or []) if isinstance(o, OpenAction)), None)


def one_action(entry):
    """(f770) An entry that is one whole action runs inside an action's scope on its fight (the argument that is a Combat): a break a
    death's rout asks for in it is held (hold_break), and when the outermost closes the held breaks are settled (settle). One opened
    inside another (a perk's repeat, a release) settles nothing of its own. A failed action leaves nothing held."""
    @functools.wraps(entry)
    def run(*args, **kwargs):
        fight = next((a for a in (*args, *kwargs.values()) if isinstance(a, Combat)), None)
        if fight is None or open_action(fight) is not None:
            return entry(*args, **kwargs)
        act = OpenAction()
        with in_progress(fight, act):
            out = entry(*args, **kwargs)
            settle(fight, act)
        return out
    return run


def hold_break(combat: Combat, f: Fighter, surrender: bool, line: str) -> bool:
    """(f770) A break a death's rout asked for, held to the end of the action in progress: True when held, False when no action is."""
    act = open_action(combat)
    if act is None:
        return False
    act.held.append(HeldBreak(f, surrender, line))
    return True


def after_breaks(combat: Combat, f: Fighter, line: str) -> None:
    """(f774) A line about this fighter that rests on the breaks held in the action in progress (Dominate's `alone`: no one of its
    own left): told when they are settled, once however often it is asked, and only if the fighter is still a foe in the fight then;
    with none held, told now."""
    act = open_action(combat)
    if act is None or not act.held:
        tell(combat, line)
    elif not any(g is f and said == line for g, said in act.after):
        act.after.append((f, line))


def held(combat: Combat, f: Fighter) -> bool:
    """(f770) Whether this fighter's break is held to the end of the action in progress: a rout's roll counts it gone, as one fled."""
    act = open_action(combat)
    return act is not None and any(b.f is f for b in act.held)


def settle(combat: Combat, act: OpenAction) -> None:
    """(f770) The action is done: each held break, in the order it was rolled, through the one way out (behaviors._break), its line
    told only when it broke; one no longer a foe in the fight (fallen, gone or turned since) does not break. A break settled here can
    end in a death (No One Escapes) whose rout is held in turn and settled after it, until none is left. (f774) Whether that one foe
    is still a foe in the fight is the question asked (is_foe, in_fight), not whether its side is gone (foes_gone). Then the lines
    that rested on the breaks (after_breaks), each of a fighter still a foe in the fight."""
    from engine import behaviors
    while act.held:
        b = act.held[0]
        if is_foe(b.f) and in_fight(combat, b.f) and behaviors._break(combat, b.f, b.surrender):
            tell(combat, b.line)
        act.held.pop(0)
    for f, line in act.after:
        if is_foe(f) and in_fight(combat, f):
            tell(combat, line)
    act.after.clear()


def credit(combat: Combat, killer: Fighter | None, fallen: Fighter, rng: random.Random, A: dict | None = None) -> None:
    """(f768) The one payment of a kill: kill round, on_kill, the Risen Thrall or the marks that wait for death, Soul Harvest, Triumph.
    With no killer standing, nothing is paid but the marks and Plaguebearer still work. A: the killer's mechanics as its blow read them."""
    from engine import combat_perks
    from engine import spellcraft as _sc
    if killer is None or killer is fallen or not in_fight(combat, killer):
        combat_perks.on_kill(combat, None, fallen, rng)
        _sc.on_death(combat, fallen, killer)
        return
    A = mechanics(killer, combat, fallen) if A is None else A
    killer.kill_round = combat.round
    combat_perks.on_kill(combat, killer, fallen, rng, echo=bool(killer.counters.get("echo_cast")))
    if "thrall" in A and killer.side == "player" and hostile(killer, fallen) and not combat.thrall_used:
        raise_thrall(combat, fallen)
    else:
        _sc.on_death(combat, fallen, killer)                # Reap, Pyre, Contagion: the marks that wait for death (f266, f268)
    if "soul_harvest" in A and killer.max_mana:
        gain_mana(combat, killer, killer.max_mana * A["soul_harvest"] / 100, "soul_harvest")    # (f810)
        tell(combat, f"something passes from the fallen into {who(killer)} (Soul Harvest)")
    if "triumph" in A:
        heal = round(killer.max_hp * A["triumph"] / 100)
        restore(combat, killer, heal, line=f"{killer.name} is renewed by the kill: +{heal} health (Triumph)")
        tell(combat, f"the kill fills {who(killer)} with fresh strength (Triumph)")


def _apply_damage(combat: Combat, att: Fighter, dfn: Fighter, multiplier: float, label: str, rng: random.Random,
                  can_cleave: bool = True, can_riposte: bool = True, how: str = "", can_flurry: bool = True,
                  reliable: bool = False, blow: OpenHarm | None = None, *, impact: str = "") -> bool:
    if not reaches(combat, dfn):
        return False                                        # (f763) no blow starts on one who is down or gone: no die, no second fall;
    #                                                         (f772) nor on one a floor held in this striker's earlier strike this action
    how = how or weapon_phrase(att)
    from engine import spellcraft as _sc
    if can_cleave and att.alive:
        _sc.on_attack(combat, att)                          # Caustic Drip (f268): the acid bites as the arm swings
        if not att.alive:
            return False                                    # ...and the swing never lands: the acid finished them first
    rec = new_hit(combat, att, dfn, label)
    open_wound = "bleeding" in dfn.statuses             # a wound opened by this very blow is not torn by it (engine/afflictions.py)
    if "concealed" in att.position_tags:
        att.counters["struck_hidden"] = 1               # striking from hiding gives you away, once the action is done
    A, D = mechanics(att, combat, dfn), mechanics(dfn, combat, att)
    if att.counters.get("blessed"):
        from engine import techniques
        multiplier *= techniques.blessed(att, combat)              # (f396) a hired priest's Blessing
    if fights_for_you(att):
        multiplier *= 1 + max(0, companion_boost(combat, att, "companion_damage")) / 100
        if "press" in A:
            multiplier *= 1 + A["press"] / 100
    dfn.attacked_since_turn = True
    if att.weary:
        multiplier *= 1 + att.weary / 100
    first_phase = "phantom" in D and not dfn.counters.get("phantom_used")
    if hostile(att, dfn) and (first_phase or (D.get("phase_chance", 0) and rng.uniform(0, 100) < D["phase_chance"])):
        if first_phase:
            dfn.counters["phantom_used"] = 1
        from engine import facts
        facts.write(combat, "blow", att, dfn, "phase", what=label, ref=rec["id"] if rec else "",            # (f809) the blow's fact
                    line=f"{att.name} {label} {dfn.name}: passes through them like smoke (Phantom)")
        if rec is not None:
            rec.update(outcome="phase", note="Phantom: the blow passes through")
            rec["figure"] = figure(rec)
        tell(combat, f"{who(att)} {vb(att, 'strike', 'strikes')} at {who(dfn)} {how}, but the blow passes through {vb(dfn, 'you', 'them')} like smoke (Phantom)", rec)
        dfn.windwalker_ready = "windwalker" in D
        if "flowing_step" in D:
            dfn.counters["flow"] = min(3, dfn.counters.get("flow", 0) + 1)
        return False
    roll_info: dict = {}
    outcome, chance = roll_attack(att, dfn, combat, rng, trace=roll_info)
    if rec is not None:
        rec.update(chance=roll_info.get("chance", round(chance, 1)), roll=roll_info.get("roll", 0.0), need=roll_info.get("need", 0.0),
                   crit=roll_info.get("crit", 0.0), crit_need=roll_info.get("crit_need", 100.0))
    from engine import combat_perks
    outcome = combat_perks.on_outcome(combat, att, dfn, outcome, rec)
    if "first_blood" in A and not att.first_blood_used:
        att.first_blood_used = True
        outcome = "crit"
        if rec is not None:
            rec["note"] = "First Blood: the first strike is always critical"
    if att.counters.get("avenging") and att.side == "player" and hostile(att, dfn):
        att.counters.pop("avenging", None)
        outcome = "crit" if outcome == "crit" else "hit"
        multiplier *= 1 + mechanics(att, combat).get("avenger", 50) / 100
        if rec is not None:
            rec["note"] = "Avenger: this one cannot miss"
    if "bladeward" in D and outcome != "miss" and att.reach in ("melee", "extended") and hostile(att, dfn) \
            and dfn.counters.get("bladeward_round") != combat.round:
        dfn.counters["bladeward_round"] = combat.round
        multiplier *= 1 - D["bladeward"] / 100                  # Bladeward: the first blade each round is turned (f244)
        tell(combat, f"the ward around {who(dfn)} turns the worst of the blade (Bladeward)")
    if outcome == "miss" and "enlarged" in D and hostile(att, dfn):
        outcome = "hit"                                # Enlarge: too big to miss
    if outcome == "graze" and "precision" in A:
        outcome = "hit"                                # Precision: no glancing blows (f235)
    if outcome == "graze" and "vantage_fighter" in A and "elevated" in att.position_tags:
        outcome = "hit"                                # Vantage: no glancing blows from high ground
    if reliable:
        outcome = "hit"                            # Reliable: never misses, never crits
        if rec is not None:
            rec["note"] = "Reliable: never misses, never crits"
    guide = dfn.counters.get("guided")
    if outcome == "miss" and guide and guide != att.id and hostile(att, dfn):
        dfn.counters.pop("guided", None)
        outcome = "hit"                            # Guiding Light (f268): an ally's next blow cannot miss
        if rec is not None:
            rec["note"] = "Guiding Light: the blow cannot miss"
    if att.counters.get("tarnished", 0) > 0 and outcome != "miss":
        att.counters["tarnished"] -= 1
    att.counters["last_outcome"] = outcome
    if att.always_miss:
        outcome = "miss"
        if rec is not None:
            rec["note"] = "Its blow goes wide"
    if rec is not None:
        rec["outcome"] = outcome
    if outcome == "miss":
        att.relentless = 0
        att.counters.pop("stoke", None)                 # Stoke (f268): a miss lets the fire die back
        from engine import facts
        facts.write(combat, "blow", att, dfn, "miss", what=label, ref=rec["id"] if rec else "",             # (f809) the blow's fact
                    line=f"{att.name} {label} {dfn.name}: miss")
        if rec is not None:
            rec["figure"] = figure(rec)
        tell(combat, f"{who(att)} {vb(att, 'go', 'goes')} for {who(dfn)} {how} - and {vb(att, 'miss', 'misses')}", rec)
        if "windwalker" in D:
            dfn.windwalker_ready = True
        if "flowing_step" in D:
            dfn.counters["flow"] = min(3, dfn.counters.get("flow", 0) + 1)
        if can_riposte and "riposte" in D and att.reach in ("melee", "extended") and may_strike(combat, dfn, att) and dfn.alive \
                and hostile(att, dfn) and dfn.counters.get("riposte_round") != combat.round:    # (f773) never spent on one out of reach
            dfn.counters["riposte_round"] = combat.round               # the first blade that misses you each round is answered
            apply_damage(combat, dfn, att, 1.0, "ripostes against", rng, can_cleave=False, can_riposte=False,
                         how=f"answering the miss in a lightning riposte {weapon_phrase(dfn)}")
        return False
    mult = hit_step(rec, 1.0, "Move power", multiplier)
    mult = hit_step(rec, mult, {"graze": "Glancing blow", "hit": "", "crit": "Critical hit"}[outcome], {"graze": 0.5, "hit": 1.0, "crit": crit_multiplier(att)}[outcome])
    mult = hit_step(rec, mult, "Weakened or strengthened", max(0.2, 1 + status_mod(att, "power") / 100))                  # poisoned or weakened attackers hit softer
    if hostile(att, dfn):
        mult = hit_step(rec, mult, "Target marked", 1 + status_mod(dfn, "taken") / 100)                       # a marked target takes more
    if "empowered" in A:
        mult = hit_step(rec, mult, "Empowered", 1 + A["empowered"] / 100)
    rally = att.counters.pop("rallied", 0)
    if rally and hostile(att, dfn):
        mult = hit_step(rec, mult, "Rallying Light", 1 + rally / 100)
    if "scented" in dfn.statuses and (fights_for_you(att) or att.summon_form) and hostile(att, dfn):
        from engine import spellcraft as _sc2
        mult = hit_step(rec, mult, "Pack Scent", 1 + _sc2.num(_sc2.EXPR["pack_scent"], "light", "pct", 30) / 100)
    if "enlarged" in A and att.reach in ("melee", "extended"):
        mult = hit_step(rec, mult, "Enlarged", 1 + A["enlarged"] / 100)        # a bigger body behind every melee blow
    if "executioner" in A and dfn.hp < dfn.max_hp * 0.3:
        mult = hit_step(rec, mult, "Executioner", 1 + A["executioner"] / 100)
    if "relentless" in A:
        mult = hit_step(rec, mult, "Relentless", 1 + A["relentless"] * min(5, att.relentless) / 100)
        att.relentless += 1
    if "last_stand" in A and att.hp < att.max_hp / 4:
        mult = hit_step(rec, mult, "Last Stand", 1 + A["last_stand"] / 100)
    slay = category_bonus(att, A, dfn, "slay")
    if slay:
        mult = hit_step(rec, mult, "Slayer", 1 + slay / 100)
    if "opportunist" in A and set(dfn.statuses) & {"slowed", "prone", "stunned", "bleeding", "frightened"}:
        mult = hit_step(rec, mult, "Opportunist", 1 + A["opportunist"] / 100)
    if "press_the_opening" in A and (is_open(dfn, combat.round) or "exposed" in dfn.position_tags):
        mult = hit_step(rec, mult, "Press the Opening", 1 + A["press_the_opening"] / 100)
    if _fx.placed_by(dfn, "hexed", att):
        mult = hit_step(rec, mult, "Hex", 1 + A.get("hex", items.LEGENDARY["hex"].value) / 100)
    if "blood_pact" in A:
        mult = hit_step(rec, mult, "Blood Pact", 1 + A["blood_pact"] / 100)
    if "attunement" in A and att.counters.get("attune"):
        mult = hit_step(rec, mult, "Attunement", 1 + A["attunement"] * att.counters["attune"] / 100)
    if "iron_will" in A and att.counters.get("shrugged"):
        mult = hit_step(rec, mult, "Iron Will", 1 + 0.10 * att.counters["shrugged"])
    from engine import spellcraft as _sc
    mult = _sc.hit_mult(combat, att, dfn, mult, rec)   # Shatter, Blister, Smite (f266)
    if "unaware" in dfn.statuses:                  # a sneak attack on someone who never saw it coming (less spread over an area)
        mult = hit_step(rec, mult, "Unaware target", RULES["unaware_area_damage" if att.counters.get("area_hit") else "unaware_damage"])
    if att.windwalker_ready:
        att.windwalker_ready = False
        mult = hit_step(rec, mult, "Windwalker", 1 + A.get("windwalker", 0) / 100)
    if "flowing_step" in A and att.counters.get("flow"):
        mult = hit_step(rec, mult, "Flowing Step", 1 + A["flowing_step"] * att.counters["flow"] / 100)
        tell(combat, f"{who(att)} {vb(att, 'flow', 'flows')} out of the dodge and into the blow (Flowing Step)")
        att.counters["flow"] = 0
    mult = combat_perks.damage_mult(combat, att, dfn, mult, rec)
    base_info: dict = {}
    opposing_spell = dfn.charging.get("move", {}).get("resource") == "mana"
    dmg = raw_damage(att, mult, active_triggers(att, combat, dfn, incoming_magic=opposing_spell), rng, steady=reliable, trace=base_info)
    def_info: dict = {}
    taken, absorbed = mitigate(dfn, dmg, att.damage_type, att.level, combat, att, trace=def_info)
    if rec is not None:
        rec["base"], rec["defence"] = base_info, def_info
    if "spellblade" in A:
        extra, _ = mitigate(dfn, dmg * A["spellblade"] / 100, "magical", att.level, combat, att)
        taken += extra
        if rec is not None:
            rec["extras"].append(["Spellblade (magic, after defence)", f"+{round(extra)}"])
    from engine import facts
    at, mark = len(combat.story), facts.mark(combat)     # (f757) the blow's lines go here, before all the blow sets off
    if "deflect" in D and rng.uniform(0, 100) < D["deflect"]:
        taken *= 0.5
        if rec is not None:
            rec["extras"].append(["Deflect: half turned aside", "×0.5"])
        tell(combat, f"{who(dfn)} {vb(dfn, 'turn', 'turns')} the worst of it aside (Deflect)")
    from engine import damage
    if "guarded" in D and dfn.side == "player":
        guard = next((a for a in combat.allies() if fights_for_you(a)), None)
        if guard:
            moved = taken * min(90, D["guarded"]) / 100
            taken -= moved
            if rec is not None:
                rec["extras"].append(["Guardian takes a share", f"-{round(moved)}"])
            k = combat.fact_seq
            side_damage(combat, guard, moved, att, rng, att.damage_type,           # (f842) a floor on the guard: what it took
                        told=lambda d: f"{who(guard)} throws itself in the way and takes {d if damage.held_fact(combat, k, guard) else round(moved)} of it",
                        harm="blow")
    pre_shield = taken
    landed: dict = {}
    n0 = combat.fact_seq                                 # (f842) a floor that holds the blow writes its fact after this
    taken = take_damage(combat, dfn, taken, att, rng, att.damage_type, rec=rec, out=landed)
    floored, shown = damage.held_fact(combat, n0, dfn), damage.shown(combat, n0, dfn, taken)    # (f842) what every reader of the blow shows
    att.counters["last_hit"] = int(taken)               # what this blow dealt, for an ignite it sets (engine/afflictions.py)
    from engine import spellcraft
    spellcraft.on_hit(combat, att, dfn, taken, rng)      # the element of the ability being used does its work (engine/spellcraft.py)
    spellcraft.on_any_hit(combat, att, dfn, taken, rng)  # and the marks already on the two of them (f268)
    if open_wound and att.damage_type == "physical" and "bleeding" in dfn.statuses:
        from engine import afflictions
        deep = combat_perks.P["open_wound"]["deep"] if "open_wound" in A else 1.0     # Open Wound (f311): your blows tear it twice as deep
        n1 = combat.fact_seq
        lost = afflictions.tear(combat, dfn, deep, "(Open Wound)" if deep > 1 else "",   # any physical blow on an open wound tears it again;
                                cause=att)                                                # (f768) a death by it is the striker's kill
        lost = damage.shown(combat, n1, dfn, lost)       # (f842) a tear a floor held shows what it took
        if rec is not None and lost:
            rec["bleed"] = lost                          # shown on the blow's line and in its working (f286)
            rec["extras"].append(["Open wound tears" + (" twice as deep (Open Wound)" if deep > 1 else "") + " (after defence, not in the figure above)", f"+{lost}"])
    if rec is not None:
        rec["final"] = shown
        if shown != round(taken):
            rec["dealt"] = round(taken)                  # (f842) the blow's force, for a flurry's words; the figure is what it took
        rest = (shown - round(pre_shield)) - rec.pop("named_total", 0)
        if rest:
            rec["extras"].append(["Other last-moment effects", f"{rest:+d}"])
        rec["figure"] = figure(rec)
    if att.side == "ally" and is_foe(dfn):
        dfn.counters["flanked"] = combat.round                             # an ally has struck it (Flanking)
    answers = in_fight(combat, dfn)                      # (f772) a defender the blow felled or drove off answers nothing
    if "frost_armor" in D and att.reach in ("melee", "extended") and att.alive and hostile(att, dfn) and answers:
        if add_status(combat, att, "slowed", 2, dfn):     # 2: it holds through the attacker's next turn
            tell(combat, f"{who(att)} {vb(att, 'strike', 'strikes')} the ice around {who(dfn)} and the cold bites deep - {vb(att, 'you are', 'it is')} slowed (Frost Armor)")
    if "thorn_pct" in D and att.reach in ("melee", "extended") and att.alive and hostile(att, dfn) and answers:
        back = D.get("thorn_flat", 0) + dfn.armor * D["thorn_pct"] / 100          # Thorns (buff): a little for anyone, a lot for the armored
        side_damage(combat, att, back, dfn, rng, "physical",
                    told=lambda d: f"{who(att)} {vb(att, 'are', 'is')} torn for {d} by the thorns around {who(dfn)} (Thorns)",
                    logged=lambda d: f"{att.name} is hurt by {dfn.name}'s thorns: {d}", harm="thorns")
    if "thorns" in D and att.reach == "melee" and att.alive and hostile(att, dfn) and answers:
        floor = AT.T["thorns_floor"] * RULES["mitigation"]["armor_k"] * growth(att.level)
        back = max(dfn.armor, floor) * D["thorns"] / 100
        side_damage(combat, att, back, dfn, rng, "physical", told=lambda d: f"{who(att)} {vb(att, 'are', 'is')} hurt for {d} as the blow rebounds (Thorns)",
                    logged=lambda d: f"{att.name} is hurt by {dfn.name}'s thorns: {d}", harm="thorns")
    note = {"graze": " (graze)", "crit": " (critical)"}.get(outcome, "")
    soak = f", {round(absorbed)} absorbed" if absorbed >= 1 else ""
    noun = att.weapon_name if not impact and how == weapon_phrase(att) else ""      # (f842) the blow's noun, when it is its weapon's own
    facts.write(combat, "blow", att, dfn, outcome, what=label, ref=rec["id"] if rec else "",            # (f809) the blow's fact
                figures={"damage": shown, "absorbed": round(absorbed), **landed},
                line=damage.held_line(combat, floored, att, dfn, f"{att.name} {label} {dfn.name}: {shown} damage{note}{soak}", shown, noun),
                at=mark)
    quality = {"graze": "only a glancing blow", "crit": "a perfect strike, " + severity(taken, dfn.max_hp)}.get(outcome, severity(taken, dfn.max_hp))
    turned = f"; {whose(dfn)} {cover(dfn)} turns part of it" if absorbed > taken * 0.4 else ""
    after = f" - {who(dfn)} {vb(dfn, 'are', 'is')} {condition(dfn)}" if dfn.alive else ""
    # (c1145) A staged hit has its own account of contact, on the same marker as its damage.
    detail = f"{quality}{turned}{after}"
    contact = f"{impact} ({detail})" if impact else f"{who(att)} {vb(att, 'hit', 'hits')} {who(dfn)} {how}: {detail}"
    tell(combat, contact, rec, at=at)
    emult = multiplier * {"graze": 0.5, "hit": 1.0, "crit": crit_multiplier(att)}[outcome]
    for el in elements.ELEMENTS:                         # (f772) what else the blow carries reaches only one it still reaches
        flat = flat_bonus(att, f"{el}_damage", {"always"})
        if flat > 0 and reaches(combat, dfn):
            part, _ = mitigate(dfn, flat * emult, "magical", att.level, combat, att)
            held, att.hit_element, k = att.hit_element, el, combat.fact_seq
            dealt = side_damage(combat, dfn, part, att, rng, "magical",          # (f349) told once a fight (lightning was narrated 56 rounds running); a kill by it is always told
                                told=lambda d: (f"{el} damage follows the {'spell' if att.spell_kind == 'spell' else 'blow'} into {who(dfn)}"
                                                + (f" - {who(dfn)} {vb(dfn, 'are', 'is')} {condition(dfn)}" if dfn.alive else ""))
                                if not combat.burn_told or not dfn.alive else "",
                                logged=lambda d: f"{att.name}'s {el} damage from gear hits {dfn.name}: {d}")       # (f419) lightning does not burn
            att.hit_element = held
            taken += dealt
            if rec is not None:
                rec["extras"].append([f"{el.capitalize()} damage from gear", f"+{damage.shown(combat, k, dfn, dealt)}"])    # (f842) what it took
            combat.burn_told = True
    if "acid_weapon" in A and reaches(combat, dfn) and taken > 0 and att.spell_kind != "spell" and not warded(dfn, "acid"):
        cap = AT.BUFFS.get("acidcoat", {}).get("cap", 75)
        cut = min(cap, dfn.corroded + A["acid_weapon"] * (ATTUNE["acid"] if attuned(att, "acid") else 1))   # Acid Coating
        if cut > dfn.corroded:
            dfn.corroded = cut
            tell(combat, f"the acid eats into {whose(dfn)} armor ({cut:g}% gone)")
    if "envenom_weapon" in A and reaches(combat, dfn) and taken > 0 and att.spell_kind != "spell":
        add_status(combat, dfn, "poisoned", 3, att)        # Envenom Weapon: every weapon hit adds a stack, and nothing more
    if "elemental_weapon" in A and reaches(combat, dfn) and taken > 0 and att.spell_kind != "spell":     # Imbue: weapon hits only, never spells
        buff = next((b for b in att.buffs.values() if b.get("kind") == "imbue"), {})
        el = buff.get("element") or "fire"
        part, _ = mitigate(dfn, dmg * A["elemental_weapon"] / 100, "magical", att.level, combat, att)
        held, att.hit_element, k = att.hit_element, el, combat.fact_seq
        extra = side_damage(combat, dfn, part, att, rng, "magical",
                            told=f"{el} flares along the blow and bites into {who(dfn)} ({buff.get('name') or 'Elemental Weapon'})",
                            logged=lambda d: f"{att.name}'s {el} weapon hits {dfn.name}: {d}")
        att.hit_element = held
        if rec is not None:
            rec["extras"].append([f"{el.capitalize()} weapon", f"+{damage.shown(combat, k, dfn, extra)}"])    # (f842) what it took
        if buff.get("exprs"):
            from engine import spellcraft
            spellcraft.carried(combat, att, dfn, buff["exprs"], buff.get("etier", "light"), buff.get("name", ""), taken, rng)
    att.counters["storm"] = att.counters.get("storm", 0) + 1 if "stormcaller" in A else 0
    if "stormcaller" in A and reaches(combat, dfn) and att.counters["storm"] % 3 == 0:
        bolt, _ = mitigate(dfn, dmg * 0.5, "magical", att.level, combat, att)
        side_damage(combat, dfn, bolt, att, rng, "magical", told=f"lightning answers {whose(att)} weapon and cracks down onto {who(dfn)} (Stormcaller)",
                    logged=lambda d: f"lightning strikes {dfn.name}: {d} damage (Stormcaller)")
    if outcome == "crit" and "bloodlust" in A:
        gain = round(att.max_hp * A["bloodlust"] / 100)
        restore(combat, att, gain)
        tell(combat, f"the perfect strike sets {whose(att)} blood singing (Bloodlust)")
    if att.side == "player" and att.max_stamina and label.startswith("attacks") and outcome != "graze":
        m = RULES["momentum"]["crit" if outcome == "crit" else "hit"]
        gain_stamina(combat, att, pools.reference_pool("stamina", att.level) * m / 100, "momentum")          # (f810)
    if "ki_strike" in A and att.max_stamina and outcome != "graze":
        gain_stamina(combat, att, att.max_stamina * A["ki_strike"] * (2 if outcome == "crit" else 1) / 100, "ki_strike")   # (f810)
    if "battle_rhythm" in A and att.max_stamina:
        gain_stamina(combat, att, att.max_stamina * A["battle_rhythm"] / 100, "battle_rhythm")               # (f810)
    if "vampiric" in A:
        heal = round(taken * A["vampiric"] / 100)
        if heal:
            restore(combat, att, heal, line=f"{att.name} drinks {heal} health from the wound (Vampiric)")
            tell(combat, f"{whose(att)} weapon drinks from the wound, and strength flows back into {who(att)} (Vampiric)")
    if att.side == "player" and taken > 0:                                  # on-hit properties rolled on the weapon
        triggers = active_triggers(att, combat, dfn)
        weapon_uid = att.weapon_uid if blow and blow.weapon else ""
        leech = contact_bonus(att, "vampiric", triggers, weapon_uid)
        if leech and att.alive:
            heal = round(taken * leech / 100)
            if heal:
                restore(combat, att, heal)
                tell(combat, f"the weapon drinks from the wound, and strength flows back into {who(att)}")        # (f419) no figure, no game word
        if att.max_mana:
            gain_mana(combat, att, att.max_mana * contact_bonus(att, "siphon_mana", triggers, weapon_uid) / 100, "siphon_mana")
        if att.max_stamina:
            gain_stamina(combat, att, att.max_stamina * contact_bonus(att, "siphon_stamina", triggers, weapon_uid) / 100, "siphon_stamina")
        for stat, status, rounds, word in (("envenom_chance", "poisoned", 3, "envenomed"), ("ignite_chance", "burning", 3, "ignited"),
                                           ("jolt_chance", "stunned", 1, "jolted")):
            chance = contact_bonus(att, stat, triggers, weapon_uid)
            if chance and reaches(combat, dfn) and rng.uniform(0, 100) < chance and add_status(combat, dfn, status, rounds, att,
                                                                                                line=f"{dfn.name} is {status} (weapon)"):
                tell(combat, f"{who(dfn)} {STATUS_WORDS[status][0 if dfn.side == 'player' else 1]} (the weapon {word} it)")
    if att.side == "player" and "lifebinder" in A:
        for ally in (a for a in combat.allies() if keeper_of(combat, a) is att):
            restore(combat, ally, round(taken * A["lifebinder"] / 100))
    if can_cleave and att.side == "player" and "packbond" in A and dfn.alive:
        for ally in [a for a in combat.allies() if keeper_of(combat, a) is att]:
            if dfn.alive and rng.uniform(0, 100) < A["packbond"]:
                apply_damage(combat, ally, dfn, 1.0, "strikes alongside", rng, can_cleave=False, can_riposte=False,
                             can_flurry=False, how="as the bond answers the blow (Packbond)")
    if "hex" in A and reaches(combat, dfn) and not _fx.placed_by(dfn, "hexed", att) and add_status(combat, dfn, "hexed", 99, att,
                                                                                                         line=f"{dfn.name} is hexed"):   # (f507) through the stages
        tell(combat, f"a curse settles on {who(dfn)} like cold ash (Hex)")
    if reaches(combat, dfn):
        for effect, status, rounds in (("frostbite", "slowed", 2), ("rending", "bleeding", 3), ("thunderous", "stunned", 1),
                                       ("blinding", "blinded", 1), ("terrify", "frightened", 2)):
            if effect in A and rng.uniform(0, 100) < A[effect] and add_status(combat, dfn, status, rounds, att, line=f"{dfn.name} is {status}"):
                if rec is not None:
                    rec.setdefault("inflicted", []).append(status)       # on the blow's line in the combat log (f286)
                    rec["figure"] = figure(rec)
                tell(combat, f"{who(dfn)} {STATUS_WORDS[status][0 if dfn.side == 'player' else 1]} ({effect.capitalize()})")
    if "earthshaker" in A and reaches(combat, dfn) and (outcome == "crit" or (outcome == "hit" and rng.uniform(0, 100) < A["earthshaker"])):
        if add_status(combat, dfn, "prone", 1, att, line=f"{dfn.name} is knocked flat"):
            tell(combat, f"the blow lands like a falling wall and {who(dfn)} {STATUS_WORDS['prone'][0 if dfn.side == 'player' else 1]} (Earthshaker)")
    if "open_palm" in A and reaches(combat, dfn) and (outcome == "crit" or (outcome == "hit" and rng.uniform(0, 100) < A["open_palm"])):
        if add_status(combat, dfn, "prone", 1, att, line=f"{dfn.name} is swept off their feet"):
            tell(combat, f"the open palm turns {whose(dfn)} balance against {who(dfn)} and {who(dfn)} {STATUS_WORDS['prone'][0 if dfn.side == 'player' else 1]} (Open Palm)")
    combat_perks.after_hit(combat, att, dfn, outcome, taken, rng)
    if blow is not None:
        blow.tail = True                                   # (f768) its target, fallen inside it, is paid here; told at its fall
        if blow.fell:
            credit(combat, blow.by, dfn, rng, A if blow.by is att else None)
    if can_flurry and "flurry" in A and reaches(combat, dfn) and att.alive and rng.uniform(0, 100) < A["flurry"]:   # (f772) one blow
        apply_damage(combat, att, dfn, multiplier * 0.6, "strikes again at", rng, can_cleave=False, can_riposte=False,
                     how="in a blur of follow-up blows (Flurry)", can_flurry=False)
    if can_cleave and "many_heads" in A and att.side == "player" and att.counters.get("heads_round") != combat.round and att.alive:
        others = [e for e in combat.enemies() if e is not dfn]
        if others:
            att.counters["heads_round"] = combat.round
            apply_damage(combat, att, min(others, key=lambda e: e.hp), A["many_heads"] / 100, "is struck by another head against", rng,
                         can_cleave=False, can_riposte=False, can_flurry=False, how="from the side, with another head of the beast (Many Heads)")
    if can_cleave and "follow_through" in A and not dfn.alive:
        others = [e for e in combat.foes_of(att) if e is not dfn and e.zone_id == att.zone_id]
        if others:
            from engine import battlefield as _bfc
            nxt = _bfc.closest(combat, att, others) or others[0]
            tell(combat, f"the blow that fells {who(dfn)} does not stop (Follow Through)")
            apply_damage(combat, att, nxt, multiplier * A["follow_through"] / 100, "carries on into", rng, can_cleave=False,
                         can_riposte=False)
    if can_cleave and "cleave" in A and att.reach in ("melee", "extended") and att.spell_kind != "spell":
        nxt = cleave_target(combat, att, dfn)             # Cleave (a weapon's power, f250): every melee blow carries into one more
        if nxt is not None:
            tell(combat, f"the blow carries through into {who(nxt)} (Cleave)")
            apply_damage(combat, att, nxt, multiplier * A["cleave"] / 100, "cleaves into", rng, can_cleave=False, can_riposte=False)
    return True


def enters(combat: Combat, f: Fighter) -> None:
    """A fighter joining mid-fight (a thrall raised, a wave arriving, a summon, a boss's guard) steps onto the field now: tied to
    nobody, placed fresh - in a side zone when they come from afar (starts_far), else with their side."""
    if f.quarry_ref and any(other.quarry_ref == f.quarry_ref for other in combat.fighters):
        f.quarry_ref = ""                            # (c114) a guard or thrall built from another fighter is its own individual
    combat.fighters.append(f)
    from engine import battlefield as _bf
    _bf.place_joiner(combat, f)
    from engine import facts
    facts.write(combat, "arrive", None, f, "arrived", figures={"to": f.zone_id} if f.zone_id else None)   # (f809) whoever joins


def raise_thrall(combat: Combat, dead: Fighter, reason: str = "") -> None:
    """The first enemy the wearer slays rises as it was in life and fights for them until the fight ends (or it falls again). Reap
    (f266) raises others the same way."""
    if not reason:
        combat.thrall_used = True
    t = dead.model_copy(deep=True)
    base = plain_name(dead.name)                             # (f696) a risen bounty is no "(bounty)"
    for article in ("the ", "a ", "an ", "one of "):
        if base.lower().startswith(article):
            base = base[len(article):]
    taken = {f.id for f in combat.fighters}
    t.id = "thrall" if "thrall" not in taken else next(f"thrall{n}" for n in range(2, 99) if f"thrall{n}" not in taken)
    t.side, t.name = "ally", f"the risen {base}"
    strength = 0.6 if dead.boss else 1.0
    t.max_hp = max(1, round(dead.max_hp * strength))
    t.hp, t.shield, t.fled = float(t.max_hp), 0.0, False
    t.effects, t.cooldowns, t.boss = [], {}, {}                  # (f507) no status, buff or curse rises with it
    t.rank, t.temperament, t.spawn = "normal", "aggressive", ""
    n0 = combat.fact_seq
    enters(combat, t)
    from engine import facts
    facts.words(combat, n0, "arrive", f"{dead.name} rises to fight for you", {"kind": "arrive", "on": t, "result": "arrived"}, on=t)   # (f817)
    tell(combat, f"{who(dead)} does not stay down: it rises again, as it was in life, and turns on its own side - {t.name} fights for you now, until this fight is over ({reason or 'Risen Thrall'})")


STATUS_WORDS = {
    "slowed": ("stagger, your limbs suddenly heavy", "staggers, suddenly sluggish"),
    "withered": ("feel something sour in your blood - wounds will not knit well", "is withered, its wounds souring"),
    "bleeding": ("are bleeding freely", "is bleeding freely"),
    "stunned": ("reel, stunned", "reels, stunned"),
    "brittle": ("feel the cold make you brittle", "is brittle with cold"),
    "shaky": ("feel your hands begin to shake", "is shaking, its aim gone"),
    "jittered": ("twitch with current", "is twitching with current"),
    "wasting": ("feel the sickness take hold", "is wasting"),
    "conductive": ("feel charge cling to you", "crackles with charge"),
    "superconductive": ("feel the ice hum with charge", "is sheathed in humming ice"),
    "frostwelded": ("find your feet frozen to the ground", "is frozen to the ground"),
    "numb_hands": ("lose all feeling in your hands", "cannot feel its hands"),
    "tangled": ("have your arms tangled in vines", "has its arms tangled in vines"),
    "humbled": ("feel the edge go out of your blows", "is humbled, the edge gone from its blows"),
    "scented": ("are marked by a scent every hunter can follow", "is marked by its scent"),
    "petrified": ("turn to stone", "turns to stone"),
    "prone": ("are knocked off your feet", "is knocked off its feet"),
    "frightened": ("falter, fear gripping you", "falters, gripped by fear"),
    "blinded": ("are blinded, the world gone to white", "is blinded and flails"),
    "poisoned": ("feel poison burning through your veins", "convulses as poison takes hold"),
    "burning": ("are set alight", "is set alight"),
    "weakened": ("feel your strength drain away", "wilts, its strength sapped"),
    "exposed": ("are left open, your guard stripped away", "is left open, its guard stripped away"),
    "marked": ("are marked out for destruction", "is marked out for destruction"),
    "befuddled": ("reel, your thoughts scattered", "reels, its thoughts scattered"),
    "grappled": ("are seized and held fast", "is seized and held fast"),
    "illuminated": ("are lit up in a hard glare - there is nowhere to hide", "is lit up in a hard glare, with nowhere to hide"),
    "unraveled": ("feel your body turn against its own mending", "is unraveled - any healing it gets will hurt it instead"),
}


def in_reach(att: Fighter, dfn: Fighter, reach: str | None = None) -> bool:
    """Pure reach, with no word on protection (battlefield.attack_access has that): melee reaches who it is tied up with, extended
    reaches its whole zone, ranged and area reach everywhere."""
    reach = reach or att.reach
    if reach in ("ranged", "area", "self"):
        return True
    if att.zone_id != dfn.zone_id:
        return False
    if reach == "extended":
        return True
    return dfn.id in att.engaged_with


def resolve_chance(power: float, wisdom: float, bonus_points: float = 0) -> float:
    """(c122) Resolve holds the same chance in a fight and at a door."""
    chance = 25 + 40 * (wisdom - power) / max(1, wisdom + power) + bonus_points
    return max(5, min(90, chance))


def opposed_resolve(att: Fighter, dfn: Fighter, attrs: list[str], combat: Combat | None, magical: bool) -> float:
    triggers = active_triggers(dfn, combat, att, incoming_magic=magical) if combat is not None else {"always"}
    return resolve_chance(att.best_attr(attrs), dfn.attrs.get("wisdom", 10), bonus(dfn, "resolve", triggers))


def contest(att: Fighter, dfn: Fighter, att_attrs: list[str], rng: random.Random, combat: Combat | None = None,
            *, magical: bool = False) -> str:
    """A control's graded contest: 'full', 'partial' (it would just have been resisted - it half-takes instead) or 'none'. Diminishing
    returns downgrade the result one step per time this target has already been controlled this fight (a boss counts as once already)."""
    chance = opposed_resolve(att, dfn, att_attrs, combat, magical)
    r = rng.uniform(0, 100)
    grade = "full" if r >= chance else ("partial" if r >= chance * RULES["control"]["resist_share"] else "none")
    prior = dfn.counters.get("controlled", 0) + (RULES["control"]["boss_prior"] if dfn.boss else 0)
    for _ in range(prior):
        grade = {"full": "partial", "partial": "none", "none": "none"}[grade]
    return grade


def resist(att: Fighter, dfn: Fighter, att_attrs: list[str], rng: random.Random, combat: Combat | None = None,
           *, magical: bool = False) -> bool:
    """True if the defender resists a control or influence effect (resolve vs the attacker)."""
    return rng.uniform(0, 100) < opposed_resolve(att, dfn, att_attrs, combat, magical)


# ---------- actions ----------

def cost_of(f: Fighter, move: Move, combat: Combat | None = None) -> int:
    if move.effect == "relic" or getattr(move, "martial_form", "") == "defer":
        return 0
    if move.resource == "mana" and not f.archmage_used and "archmage" in mechanics(f, combat):
        return 0
    if f.counters.get("free_fire") and getattr(move, "element", "") == "fire":
        return 0                                        # Phoenix Spark (f268): the next fire costs nothing
    if move.effect == "buff":
        from engine import spells
        cost = spells.buff_mana(f.level)                 # (f400) a buff: no tier, a flat cost by the rank the caster's level allows
    elif move.resource == "stamina":
        # Stamina is a rhythm: smaller flat costs (a share of a typical pool at your level), refilled by fighting
        pool = pools.reference_pool("stamina", f.level) if f.side == "player" else f.max_stamina
        cost = pool * (move.cost_percent or RULES["stamina_cost_percent"][move.tier]) / 100
    elif getattr(move, "rank", 0):
        from engine import spells
        cost = spells.mana(move)                         # (f397) a ranked spell: a flat cost, by its rank and form
    else:
        pool = pools.reference_mana(f.level) if f.side == "player" else f.max_mana     # a share of what a dedicated caster has
        cost = pool * (move.cost_percent or RULES["ability_cost_percent"][move.tier]) / 100
    unburdened = mechanics(f, combat).get("unburdened", 0)
    if unburdened:
        cost *= 1 - min(90, unburdened) / 100
    if move.shape == "overcharge":
        cost *= AT.SHAPES["overcharge"]["cost"]
    if move.channel:
        cost *= RULES["channel"]["cost"]                 # the mana half of a channeled strike (its stamina is stamina_part)
    from engine import combat_perks
    cost = combat_perks.cost(combat, f, move, cost)
    return max(1, math.ceil(cost)) if cost > 0 else 0


def stamina_part(f: Fighter, move: Move, combat: Combat | None = None) -> int:
    """The stamina a channeled strike costs on top of its mana (f260): a technique's full cost for its tier."""
    if not getattr(move, "channel", False) or move.resource != "mana":
        return 0
    pool = pools.reference_pool("stamina", f.level) if f.side == "player" else f.max_stamina
    cost = pool * RULES["stamina_cost_percent"][move.tier] / 100 * RULES["channel"]["stamina"]
    unburdened = mechanics(f, combat).get("unburdened", 0)
    if unburdened:
        cost *= 1 - min(90, unburdened) / 100
    return max(1, math.ceil(cost)) if cost > 0 else 0


def can_use(f: Fighter, move: Move, combat: Combat | None = None) -> str | None:
    from engine import martial
    if getattr(move, "martial_form", "") == "defer" and combat is not None and not can_defer(combat, f):
        return martial.FORMS["defer"]["whole_turn"]
    required = martial.required_weapon(move)
    if required and required not in f.weapon_tags:
        return f"{move.name} needs a {required} in hand."
    if move.effect == "damage" and move.reach in ("melee", "extended") and not getattr(move, "martial_form", "") == "counter" \
            and "bladeward" in mechanics(f, combat):
        return f"{move.name} is a melee attack, and Bladeward will not let a blade pass outward until it ends."
    from engine import spellcraft as _scu
    why_not = _scu.blocked_attack(f, move.reach) if move.effect == "damage" else ""
    if why_not:
        return f"{move.name} cannot be used right now: {why_not}."
    if getattr(move, "channel", False) and not (f.damage_type == "physical" and f.reach in ("melee", "extended")):
        return f"{move.name} needs a melee weapon, and you have none in hand."      # (f250: no longer cast bare)
    if move.effect == "relic" and move.uses and f.relic_uses.get(move.id, 0) >= move.uses:
        return f"{move.name} is used up for this fight."
    from engine import combat_perks
    if f.cooldowns.get(move.id, 0) > 0 and not combat_perks.may_overcast(combat, f, move):
        return f"{move.name} isn't ready yet ({f.cooldowns[move.id]} more round{'' if f.cooldowns[move.id] == 1 else 's'})."     # (f672)
    have = f.stamina if move.resource == "stamina" else f.mana
    if move.resource == "mana":
        blood = mechanics(f, combat).get("overchannel", 0)
        if blood:
            have += max(0.0, f.hp - f.max_hp * 0.1) / blood
    if have < cost_of(f, move, combat):
        return f"Not enough {move.resource} for {move.name}."
    if f.stamina < stamina_part(f, move, combat):
        return f"Not enough stamina for {move.name}."
    return None


def told_player(combat: Combat, att: Fighter, kind: str, **facts) -> None:
    """(f661) A line for the player of what the engine did beside what they asked, when the one acting is a player."""
    if att.side == "player":
        from engine import told
        combat.told.append(told.say(kind, combat.round, **facts))


@one_action
def act_attack(combat: Combat, att: Fighter, target: Fighter, rng: random.Random) -> None:
    from engine import battlefield as bf
    if att.side == "player" and target:
        combat.focus = target.id
    from engine import spellcraft as _sca
    why_not = _sca.blocked_attack(att, att.reach)
    from engine import facts
    if why_not:
        facts.write(combat, "turn_lost", att, target, "lost", why="cannot_attack", line=f"{att.name} cannot attack: {why_not}")   # (f817)
        tell(combat, f"{who(att)} {vb(att, 'cannot', 'cannot')} attack - {why_not}")
        return
    if att.reach in ("melee", "extended") and "bladeward" in mechanics(att, combat):
        facts.write(combat, "turn_lost", att, target, "lost", why="bladeward", line=f"{att.name} cannot strike in melee under Bladeward")
        tell(combat, f"the ward around {who(att)} will not let a blade pass outward - {who(att)} cannot strike in melee while Bladeward holds")
        return
    access = bf.attack_access(combat, att, target)
    if access.ok and att.reach not in ("ranged", "area") and att.zone_id == target.zone_id and not bf.engaged_pair(att, target):
        bf.engage(combat, att, target)                   # moving into the fight is easy: step in and strike in the same action
    if not access.ok:
        n0 = combat.fact_seq
        story = bf.approach(combat, att, target) if access.can_approach else ""
        approached(combat, att, target, n0, story, f"{att.name}: {access.why}" + (f"; {story}" if story else ""))   # (f816, f817) the step's words
        tell(combat, f"{who(att)} {vb(att, 'are', 'is')} {access.why}" + (f" - {who(att)} {story}" if story else ""))
        told_player(combat, att, "approach", foe=target.name)
        return                                           # getting there was the action: the blow comes next round
    att.counters.pop("tier_now", None)                   # a plain blow has no tier
    from engine import combat_perks
    held = (att.hit_element, att.weapon_damage, att.adaptive)
    if att.attuned and combat_perks.has(att, "attuned_edge", combat):
        att.hit_element = att.attuned                     # Attuned Edge: the weapon strikes as the last spell's element
    extra = combat_perks.feral(att, combat)
    if extra:
        att.weapon_damage += extra                        # Feral Form: the blessing's spell power rides the blow
        att.adaptive = True
        tell(combat, f"{whose(att)} blow carries the blessing's power with it {combat_perks.tag(att, 'feral_form')}")
    try:
        apply_damage(combat, att, target, RULES["damage"]["multiplier"]["basic"], f"attacks ({att.weapon_name})", rng)
    finally:
        att.hit_element, att.weapon_damage, att.adaptive = held
        from engine import movement as _mv
        _mv.reveal_after(att)


def cleave_target(combat: Combat, att: Fighter, t: Fighter):
    """The one other enemy a cleaving blow carries into: someone else engaged with the attacker, else someone engaged with the target
    in the same place - the closest. None if there is no one."""
    foes = [e for e in combat.foes_of(att) if e is not t]
    near = [e for e in foes if e.id in att.engaged_with] or [e for e in foes if e.zone_id == att.zone_id and e.id in t.engaged_with]
    if not near:
        return None
    from engine import battlefield as bf
    return bf.closest(combat, att, near) or near[0]


def flanked_now(combat: Combat, t: Fighter) -> bool:
    """(f815) Whether an ally has struck this foe this round or the last (the counter a Flanking blow reads, and the pane's mark)."""
    return combat.round - t.counters.get("flanked", -9) <= 1 and t.counters.get("flanked") is not None


def shaped_strike(combat: Combat, att: Fighter, t: Fighter, move: Move, mult: float, rng: random.Random) -> bool:
    """One single-target damage ability, delivered the way its shape says."""
    label, how = f"uses {move.name} on", f"with {move.name}"
    sh = AT.SHAPES.get(move.shape)
    if not sh:
        return apply_damage(combat, att, t, mult, label, rng, how=how)
    kind, frac = move.shape, t.hp / max(1, t.max_hp)
    if "parts" in sh:                                  # volley, double strike, barrage: several smaller hits
        landed = False
        for i in range(sh["parts"]):
            if not reaches(combat, t, by=att):
                break                                  # (f772) down, gone, or held by a floor at an earlier part: the parts are one blow
            landed |= apply_damage(combat, att, t, mult * sh["each"], label if i == 0 else "strikes again at", rng,
                                   how=how if i == 0 else f"as {move.name} keeps coming", can_cleave=(i == 0), can_flurry=(i == 0))
        return landed
    if kind == "sweeping":
        victims = [t] + [e for e in combat.enemies() if e is not t and e.alive and (e.id in att.engaged_with or
                         (e.zone_id == att.zone_id and e.id in t.engaged_with))]
        landed = False
        for i, v in enumerate(victims):
            if v.alive:
                landed |= apply_damage(combat, att, v, mult * sh["share"], label if i == 0 else "sweeps on into", rng,
                                       how=how if i == 0 else f"as {move.name} carries round", can_cleave=False, can_riposte=(i == 0))
        return landed
    steady = False
    if kind == "finisher":
        mult *= sh["low"] + (sh["high"] - sh["low"]) * (1 - frac)
    elif kind == "opener":
        mult *= sh["fresh"] if frac >= 0.9 else sh["worn"]
    elif kind == "overcharge":
        mult *= sh["damage"]
    elif kind == "desperate":
        mine = att.hp / max(1, att.max_hp)
        mult *= sh["low"] + (sh["high"] - sh["low"]) * (1 - mine)
    elif kind == "exploiting":
        mult *= sh["afflicted"] if t.statuses else sh["plain"]
    elif kind == "flank":
        if flanked_now(combat, t):
            mult *= sh["bonus"]
            tell(combat, f"{who(t)} is caught between {whose(att)} blow and the others")
    elif kind == "combo":
        key = f"combo:{t.id}"
        n = att.counters.get(key, 0)
        for k in [k for k in att.counters if k.startswith("combo:") and k != key]:
            att.counters.pop(k)
        mult *= 1 + sh["step"] * min(sh["cap"], n)
    elif kind == "reliable":
        steady = True
    landed = apply_damage(combat, att, t, mult, label, rng, how=how, reliable=steady)
    if kind == "combo":
        if landed:
            att.counters[f"combo:{t.id}"] = att.counters.get(f"combo:{t.id}", 0) + 1
        else:
            att.counters.pop(f"combo:{t.id}", None)
    if kind == "chain" and landed:
        others = [e for e in combat.enemies() if e is not t and e.alive]
        if others:
            from engine import battlefield as bf
            o = bf.closest(combat, att, others) or others[0]
            apply_damage(combat, att, o, mult * sh["side"], "arcs on to", rng, how=f"from {move.name}", can_cleave=False, can_riposte=False)
    elif kind == "cleave" and landed:                 # the blow carries through into one other enemy engaged with you (f250)
        o = cleave_target(combat, att, t)
        if o is not None:
            apply_damage(combat, att, o, mult * sh["share"], "cleaves on into", rng, how=f"from {move.name}", can_cleave=False, can_riposte=False)
    elif kind == "ricochet" and landed:
        last = t
        for share in sh["bounces"]:
            others = [e for e in combat.enemies() if e is not last and e.alive]
            if not others:
                break
            last = rng.choice(others)
            apply_damage(combat, att, last, mult * share, "ricochets into", rng, how=f"from {move.name}", can_cleave=False, can_riposte=False)
    elif kind == "packhunt" and landed and t.alive:
        for a in [a for a in combat.allies() if fights_for_you(a) and not _still(a)]:
            if t.alive:
                apply_damage(combat, a, t, sh["share"], "pounces on", rng, can_cleave=False, can_riposte=False, can_flurry=False,
                             how=f"as {whose(att)} {move.name} brings the pack in")
    return landed


def apply_rider(combat: Combat, att: Fighter, t: Fighter, move: Move, rng: random.Random) -> None:
    """What a rider adds after the ability lands (or takes hold): a status, a push or pull, a buff for companions. Siphon, thrift, seeker,
    sunder and penetrate act elsewhere."""
    r = AT.RIDERS.get(move.rider)
    if not r:
        return
    if move.rider == "rouse":                          # companions, not the target
        pack = [a for a in combat.allies() if fights_for_you(a)]
        for a in pack:
            _fx.put_buff(a, move.id, {"rounds": r["rounds"], "mech": {"press": AT.value(r["pct"], move.tier)}, "drain": 0,
                                      "collapse": "", "name": move.name, "kind": "rouse"})
        if pack:
            tell(combat, f"{who(att)} {vb(att, 'rouse', 'rouses')} {', '.join(a.name for a in pack)} to fight harder ({r['label']})")
        return
    if move.rider == "drain":
        if att.max_mana and att.alive:
            back = att.max_mana * AT.value(r["mana"], move.tier) / 100
            gain_mana(combat, att, back, "drain")                 # (f810)
            tell(combat, f"{move.name} pulls {round(back)} mana back into {who(att)} ({r['label']})")
        return
    if not t or not in_fight(combat, t):
        return                                         # (f763) nothing more lands on one who yielded or fled at this blow
    if "status" in r:
        if rng.uniform(0, 100) < AT.value(r["chance"], move.tier) and add_status(combat, t, r["status"], r["rounds"], att,
                                                                                                      line=f"{t.name} is {r['status']} ({r['label']})"):
            tell(combat, f"{who(t)} {STATUS_WORDS[r['status']][0 if t.side == 'player' else 1]} ({r['label']})")
            if r["status"] == "grappled":
                from engine import battlefield as bf
                bf.engage(combat, att, t)
    elif move.rider == "shove" and "grappled" not in t.statuses and not __import__("engine.combat_perks", fromlist=["unmovable"]).unmovable(combat, t):
        from engine import battlefield as bf
        bf.slip_away(combat, t)
        bf.gain(t, "exposed")
        from engine import facts
        facts.write(combat, "move", t, att, "fell_back", why="shoved", line=f"{t.name} is driven back")   # (f817) out of the press, in its zone
        tell(combat, f"{who(t)} {vb(t, 'are', 'is')} driven back by the force of it, out of the press ({r['label']})")
    elif move.rider == "hook":
        from engine import battlefield as bf
        if not bf.engaged_pair(att, t):
            n0 = combat.fact_seq
            if t.zone_id != att.zone_id:
                bf.enter_zone(combat, t, att.zone_id)
            elif t.row == "back":
                bf.to_row(combat, t, "loose")
            bf.engage(combat, att, t)
            approached(combat, t, att, n0, "", f"{t.name} is hauled closer", why="hooked")
            tell(combat, f"{who(t)} {vb(t, 'are', 'is')} hauled out of {'the back' if t.row != 'front' else 'position'} and into the fight ({r['label']})")


def refusal(combat: Combat, att: Fighter, move: Move, give: list[Fighter] | None = None, echo: bool = False,
            released: dict | None = None) -> str | None:
    """(f836) Why the fight will not take this ability from this fighter whoever it is aimed at, or None: can_use (unless it is a
    perk's repeat or a gathering's landing, asked already) and a blessing a Selfless fighter would keep (give: who it is put on)."""
    from engine import combat_perks
    problem = None if (echo or released is not None) else can_use(att, move, combat)
    if problem:
        return problem
    if move.effect == "buff" and move.buff != "manashield" and combat_perks.has(att, "selfless", combat) \
            and not [r for r in (give or []) if r is not att] and released is None:
        return f"{move.name} is for others: your blessings are not yours to keep (Selfless). Name who it is for."
    return None


@one_action
def act_ability(combat: Combat, att: Fighter, move: Move, target: Fighter | None, rng: random.Random,
                give: list[Fighter] | None = None, echo: bool = False, released: dict | None = None, zone: str = "") -> str | None:
    """One ability, resolved. An echo (engine/combat_perks.py) is the same ability happening again on a perk's account: nothing is
    paid or counted for it, and what it kills raises no further echoes. A landing (released: the gathering's row, from
    spellcraft.release) is a gathered ability going off: nothing asked or paid at its beginning is asked or paid again, and what
    that payment settled lands with it."""
    from engine import combat_perks
    again = echo or released is not None                # (f767) asked and paid already: a perk's repeat, or a gathering's landing
    problem = refusal(combat, att, move, give, echo, released)
    if problem:
        return problem
    if getattr(move, "martial_form", "") == "defer":
        if not again:
            from engine import facts
            att.extra_action = "next_turn"
            facts.write(combat, "ability", att, None, "used", what=move.id, why="defer", line=f"{att.name} skips this turn.")
            tell(combat, f"{who(att)} {vb(att, 'skip', 'skips')} this turn")
        return None
    from engine import martial
    if martial.ground_aim(move):
        problem = martial.ground_refusal(combat, att, zone)
        if problem:
            return problem
        target = None
    else:
        zone = ""
        named, target = target, aim(combat, att, move, target)
        if target is None and ((move.effect in FOE_EFFECTS and not combat.enemies()) or (echo and named is not None)):
            return f"You have no one left to aim {move.name} at."     # (f763) before the cost; a perk's repeat is dropped by it
    if move.effect == "summon" and not again:
        from engine import summons
        why = summons.refuse(combat, att, move)
        if why:
            return why
    if move.effect == "mobility" and not again:
        from engine import movement
        if move.movement == "shadowmark" and att.shadow:
            movement.shadow_return(combat, att, move, "called back")   # the return is free: the price was paid going in
            return None
        why = movement.refuse(combat, att, move, target, give)
        if why:
            return why
    if echo:
        att.counters["echo_cast"] = 1
    att.counters["tier_now"] = 0 if move.effect == "buff" else combat_perks.TIER_CODE.get(move.tier, 0)    # (f400) a buff has no tier
    att.counters["reach_now"] = {"ranged": 1, "melee": 2, "extended": 2, "area": 3}.get(move.reach, 0)
    try:
        return _act_ability(combat, att, move, target, rng, give, echo, released, zone)
    finally:
        from engine import movement as _mv
        _mv.reveal_after(att)
        att.counters.pop("tier_now", None)
        att.counters.pop("reach_now", None)
        att.counters.pop("blood_cast", None)
        if echo:
            att.counters.pop("echo_cast", None)


def _act_ability(combat: Combat, att: Fighter, move: Move, target: Fighter | None, rng: random.Random,
                 give: list[Fighter] | None, echo: bool, released: dict | None = None, zone: str = "") -> str | None:
    from engine import combat_perks
    from engine import spellcraft as _sc
    again = echo or released is not None                # (f767) a repeat or a landing: nothing is paid or counted again
    gathering = not again and _sc.cast_turns(move) > 1   # (f767) begun now, landing later: nothing lands or follows it yet
    if (move.effect != "buff" and move.effect != "healing") or (move.effect == "buff" and not AT.BUFFS.get(move.buff, {}).get("allies", True)):
        give = None                                    # only a blessing or a heal can go on someone else; a mana shield is your own
    if give:
        give = give[:1]                                # a blessing falls on one at a time (f217)
    if att.side == "player" and target and is_foe(target):
        combat.focus = target.id
    if move.effect == "relic":
        from engine import relics
        return relics.use(combat, att, move, target, rng)
    if move.effect == "damage" and move.reach != "area" and getattr(move, "spell_form", "") not in ("blast", "burst") \
            and move.martial_form != "counter" and not zone:
        aim = target or (combat.enemies()[0] if not is_foe(att) and combat.enemies() else None)
        if move.rider == "seeker" and not is_foe(att) and combat.enemies():
            aim = min(combat.enemies(), key=lambda e: e.hp / max(1, e.max_hp))
        from engine import battlefield as bf
        access = bf.attack_access(combat, att, aim, move.reach) if aim else None
        if aim and not access.ok and move.resource == "mana":
            from engine import combat_perks as _cp
            eyes = _cp.familiar_access(combat, att, aim, move)
            if eyes is not None:
                access = eyes                              # Familiar's Eyes: cast from where the summon stands
        if aim and not access.ok and aim.alive and "lightning_step" in (getattr(move, "expressions", None) or []):
            if aim.zone_id != att.zone_id:
                bf.enter_zone(combat, att, aim.zone_id)   # Lightning Step (f268): there in a flash, then the blow
            if move.reach in ("melee", "extended"):
                bf.engage(combat, att, aim)
            tell(combat, f"{who(att)} {vb(att, 'are', 'is')} across the field in a streak of light, on {who(aim)} before {vb(aim, 'you', 'it')} can move (Lightning Step)")
            access = bf.attack_access(combat, att, aim, move.reach)
        if aim and access.ok and move.reach not in ("ranged", "area") and att.zone_id == aim.zone_id:
            bf.engage(combat, att, aim)                   # stepping into the fight comes free with the strike
        if aim and not access.ok:                         # the action is spent getting there, and the ability is kept
            story = bf.approach(combat, att, aim) if access.can_approach else ""
            from engine import facts
            facts.write(combat, "ability", att, aim, "kept", what=move.id, why="out_of_reach",                # (f810) kept, not paid
                        line=f"{att.name}: {access.why} ({move.name} is kept)")
            tell(combat, f"{who(att)} {vb(att, 'are', 'is')} {access.why}" + (f" - {who(att)} {story}" if story else ""))   # (f419) what is kept is the log's
            told_player(combat, att, "approach", foe=aim.name)
            return None
    from engine import facts
    act = facts.later(combat, att, target, move.id, "echo" if echo else "release") if again else \
        facts.write(combat, "ability", att, target, "used", what=move.id)   # (f810) its fact, then what it cost; (f817) a repeat's words, an effect
    paid0 = (att.mana, att.stamina, att.hp)
    if zone:
        facts.add_figures(act, {"zone": zone})
        facts.say(combat, act, f"{att.name} uses {move.name} on {combat.battlefield.zones[zone].name}")
    cost = cost_of(att, move, combat) if not again else 0
    body = stamina_part(att, move, combat) if not again else 0   # a channeled strike's stamina (f260)
    att.stamina -= body
    am = mechanics(att, combat)
    free_cast = move.resource == "mana" and not att.archmage_used and "archmage" in am and not again
    if att.cooldowns.get(move.id, 0) > 0 and not again:
        att.counters["overcasting"] = 1                  # Overcast: the cooldown is bought through (cost_of doubled it)
    if move.resource == "stamina":
        att.stamina -= cost
    elif cost > att.mana and "overchannel" in am:
        owed = cost - att.mana
        att.mana = 0
        att.hp = max(1, att.hp - owed * am["overchannel"])
        att.counters["blood_cast"] = 1
        facts.say(combat, act, f"{att.name} pays {owed:.0f} mana in blood (Overchannel)")
        tell(combat, f"{who(att)} {vb(att, 'have', 'has')} nothing left to give, so {vb(att, 'pay', 'pays')} in blood"
             + (", and the spell burns the hotter for it" if "overchannel" in att.mech_names else "") + " (Overchannel)")
    else:
        att.mana -= cost
    if att.counters.get("free_fire") and getattr(move, "element", "") == "fire" and not again:
        att.counters.pop("free_fire", None)
    combat_perks.on_cast(combat, att, move, again, cost)
    if released is not None:
        _sc.carry(att, released)
    if move.rider == "thrift":
        back = cost * AT.value(AT.RIDERS["thrift"]["refund"], move.tier) / 100
        if move.resource == "stamina":
            att.stamina = min(att.max_stamina, att.stamina + back)
        else:
            att.mana = min(att.max_mana, att.mana + back)
    if move.resource == "mana" and not again:
        att.spells_cast += 1
        if "arcane_recall" in am:
            for k in list(att.cooldowns):
                if k != move.id and att.cooldowns[k] > 0:
                    att.cooldowns[k] = max(0, att.cooldowns[k] - int(am["arcane_recall"]))
    if "echoing" in am and not att.counters.get("echoed") and not again:
        att.counters["echoed"] = 1
        att.stamina = max(att.stamina, paid0[1])
        att.mana = max(att.mana, paid0[0])                # (c135) return what Echoing's owner spent, including a channel's stamina
        tell(combat, f"the first working costs {who(att)} nothing - the effort echoes back (Echoing)")
    if move.cooldown and not again:
        att.cooldowns[move.id] = move.cooldown + 1
    if getattr(move, "cooldown_days", 0) and not again:
        att.cooldowns[move.id] = 10 ** 6                     # (f397) a named spell: once this fight, and the day is kept (spells.day_cast)
        att.counters["day_cast"] = list(att.counters.get("day_cast", [])) + [move.id]
    facts.add_figures(act, {k: v for k, v in zip(("paid_mana", "paid_stamina", "paid_hp"), (att.mana - paid0[0], att.stamina - paid0[1],
                                                                             att.hp - paid0[2])) if abs(v) >= 0.005})
    ranked = bool(getattr(move, "rank", 0)) and move.effect == "damage"
    if ranked:
        from engine import spells
        mult = spells.power(move) * att.spell_share                         # (f397) a ranked spell: its form's power (f400: a hire's share)
    else:
        mult = move.power or RULES["damage"]["multiplier"][move.tier]          # an ability's own power, or its tier's
    if move.effect == "damage" and not move.rider and not move.shape and not move.expressions and not move.maneuver \
            and move.martial_form in ("", "strike"):
        mult *= 1 + AT.T["plain_damage"]                  # Honed: a plain damage ability is never strictly worse than a decorated one
    if free_cast:
        att.archmage_used = True
        mult *= 1 + am["archmage"] / 100
        tell(combat, f"{who(att)} {vb(att, 'let', 'lets')} the first spell go without a breath of effort (Archmage's Focus)")
    elif released is not None and released.get("archmage"):
        mult *= 1 + released["archmage"] / 100            # (f767) the first spell's share, settled when it was begun
    enemies = combat.enemies()
    focus_share = am["archmage"] if free_cast else 0

    if move.effect != "damage" and gathering:                # gathered over turns, whatever it does
        _sc.wind_up(combat, att, move, target or (enemies[0] if enemies else None), give, focus_share)
    elif move.effect == "damage":
        spell = move.resource == "mana"
        saved = (att.weapon_attrs, att.damage_type, att.weapon_damage, att.adaptive)
        att.hit_element = move.element
        if spell:
            cast_attr = move.attribute or "intelligence"
            att.spell_mult = 1 + att.attrs.get(cast_attr, 10) / RULES["spell_attribute"]
            gear_power = att.offhand_spell + flat_bonus(att, "spell_power", {"always"})
        if spell and move.channel and att.damage_type == "physical" and att.reach in ("melee", "extended"):
            bonus_part = RULES["channel"]["bonus"] * (RULES["spell_base_damage"] * growth(att.level) + gear_power) * att.spell_mult
            att.spell_kind, att.spell_parts = "channel", [["weapon", att.weapon_damage], ["spell", bonus_part]]
            att.weapon_damage += bonus_part
            att.adaptive = True                              # struck as physical or magic, whichever the target resists less
        elif spell:
            att.weapon_attrs = [cast_attr]
            focus = (att.weapon_damage if att.damage_type == "magical" else 0) + gear_power
            att.damage_type = "magical"
            if ranked:                                   # (f397) the rank's base, and the form's share of the caster's spell power
                base_part, focus = spells.base(move.rank), focus * spells.coefficient(move)
                att.spell_kind, att.spell_parts = "spell", [[f"rank {spells.numeral(move.rank)}", base_part]] + ([["spell power", focus]] if focus else [])
            else:
                base_part = RULES["spell_base_damage"] * growth(att.level)
                att.spell_kind, att.spell_parts = "spell", [["spell base", base_part]] + ([["spell power", focus]] if focus else [])
            att.weapon_damage = focus + base_part
        from engine import spellcraft
        form = spellcraft.form_of(move)
        area = form in ("blast", "burst")
        from engine import martial
        mform = "" if spell else move.martial_form                   # a technique's form (engine/martial.py)
        if zone:
            from engine import battlefield as bf
            spellcraft.on_attack(combat, att)                    # (c114) drawing the bow is one attack, even on empty ground
            targets = bf.standing(combat, zone) if att.alive else []
            share, area = martial.FORMS[mform]["share"], True
            if not targets and att.alive:
                tell(combat, f"{who(att)} {vb(att, 'use', 'uses')} {move.name} on {combat.battlefield.zones[zone].name}")
        elif mform == "sweep":
            targets = martial.sweep_targets(combat, att, target or (enemies[0] if enemies else None))
            share, area = martial.FORMS["sweep"]["share"], True
        else:
            targets, share = spellcraft.targets(combat, att, move, target, enemies)
        if gathering:
            spellcraft.wind_up(combat, att, move, targets[0] if targets else None, give, focus_share)
            targets = []
        elif form == "charged" and not ranked:
            mult *= spellcraft.FORMS["charged"]["mult"]       # a ranked spell's power is all in its form
        elif mform == "windup":
            mult *= martial.FORMS["windup"]["mult"]
        if mform == "counter":
            martial.ready_counter(combat, att, move)
            targets = []
        if move.rider == "seeker" and not area and enemies:
            targets = [min(enemies, key=lambda e: e.hp / max(1, e.max_hp))]
            combat.focus = targets[0].id
        held_pierce, held_wb = att.armor_pierce, att.legendary.get("wardbreaker", 0)
        held_pen = att.legendary.get("penetrating")
        if move.rider == "penetrate":
            att.legendary["penetrating"] = 1
        if move.rider == "sunder":
            cut = AT.value(AT.RIDERS["sunder"]["pierce"], move.tier)
            att.armor_pierce += cut
            att.legendary["wardbreaker"] = held_wb + cut
        landed = False
        spellcraft.begin(att, move)
        try:                                                   # (f455) ended whatever way the cast ends: a failed
            for t in targets:
                if not area and not in_reach(att, t, move.reach) \
                        and not (spell and combat_perks.familiar_access(combat, att, t, move, quiet=True) is not None):
                    from engine import battlefield as bf
                    n0 = combat.fact_seq
                    approached(combat, att, t, n0, bf.approach(combat, att, t), f"{att.name} closes in on {t.name}")
                    tell(combat, f"{who(att)} {vb(att, 'close', 'closes')} the distance to {who(t)}")
                    continue
                before = t.hp
                if form == "curse":
                    spellcraft.lay_curse(combat, att, t, move, mult, rng)
                    landed = True
                    continue
                if area:
                    att.counters["area_hit"] = 1
                    try:
                        hit = apply_damage(combat, att, t, mult * share, f"uses {move.name} on", rng, how=f"with {move.name}",
                                           can_cleave=not zone, can_flurry=not zone)
                    finally:
                        att.counters.pop("area_hit", None)
                elif mform == "flurry":
                    hit = martial.flurry(combat, att, t, move, mult, rng)
                else:
                    hit = shaped_strike(combat, att, t, move, mult, rng)
                landed |= hit
                if hit and move.maneuver:
                    martial.maneuver(combat, att, t, move, rng)          # what the technique does besides damage, by size
                if move.rider:
                    if move.rider == "siphon" and att.alive:
                        gain = round(max(0.0, before - t.hp) * AT.value(AT.RIDERS["siphon"]["heal"], move.tier) / 100)
                        if gain:
                            restore(combat, att, gain)
                            tell(combat, f"{move.name} draws {gain} health back into {who(att)} ({AT.RIDERS['siphon']['label']})")
                    if move.rider not in ("drain", "rouse") or before > t.hp:
                        apply_rider(combat, att, t, move, rng)
        finally:                                               # cast left a dead key behind before
            spellcraft.end(att)
        att.armor_pierce = held_pierce
        if held_pen:
            att.legendary["penetrating"] = held_pen
        else:
            att.legendary.pop("penetrating", None)
        if move.rider == "sunder":
            if held_wb:
                att.legendary["wardbreaker"] = held_wb
            else:
                att.legendary.pop("wardbreaker", None)
        att.weapon_attrs, att.damage_type, att.weapon_damage, att.adaptive = saved
        att.spell_kind, att.spell_parts, att.spell_mult = "", [], 1.0
        att.hit_element = ""
    elif move.effect == "control" and move.maneuver:
        from engine import martial
        martial.control(combat, att, move, target, rng, act)         # a maneuver, contested (engine/martial.py)
    elif move.effect == "control" and move.expressions:
        from engine import spellcraft
        spellcraft.control(combat, att, move, target, rng, act)     # what the element does, and no damage (engine/spellcraft.py)
    elif move.effect in ("control", "influence"):
        t = target or (enemies[0] if enemies else None)
        if t:
            power = [move.attribute] if move.resource == "mana" and move.attribute else \
                (["charisma", "strength"] if move.effect == "influence" else att.weapon_attrs)
            grade = contest(att, t, power, rng, combat, magical=move.resource == "mana")
            if grade == "none":
                facts.settle(combat, act, "resisted", f"{att.name} uses {move.name} on {t.name}: resisted")
                tell(combat, f"{who(att)} {vb(att, 'turn', 'turns')} {move.name} on {who(t)}, but {vb(t, 'you shake', 'it shakes')} it off"
                     + (" - it has been worn down against them" if t.counters.get("controlled") or t.boss else ""))
            else:
                status = ("frightened" if move.effect == "influence" else
                          {"light": "slowed", "moderate": "prone", "heavy": "stunned"}[move.tier])
                rounds = 2 if move.tier != "heavy" else 1
                if grade == "partial":
                    status = {"stunned": "slowed", "prone": "slowed"}.get(status, status)
                    rounds = 1
                if add_status(combat, t, status, rounds, att):
                    t.counters["controlled"] = t.counters.get("controlled", 0) + 1
                    facts.settle(combat, act, "partial" if grade == "partial" else "used",
                                 f"{att.name} uses {move.name} on {t.name}: {status}" + (" (partial)" if grade == "partial" else ""))
                    tell(combat, f"{who(att)} {vb(att, 'unleash', 'unleashes')} {move.name} on {who(t)}, and "
                         + (f"{who(t)} half shakes it off, but " if grade == "partial" else "") + f"{who(t)} "
                         f"{STATUS_WORDS[status][0 if t.side == 'player' else 1]}")
                else:
                    facts.settle(combat, act, "refused")                 # (f810) paid for, and turned aside (its stage's fact says how)
                if move.rider:
                    apply_rider(combat, att, t, move, rng)
    elif move.effect == "buff":
        on = list(give or [att])
        if combat_perks.has(att, "twin_benediction", combat) and any(r is not att for r in on) and att not in on:
            on.append(att)                            # Twin Benediction: a blessing on an ally falls on you as well
            tell(combat, f"the blessing falls on {who(att)} too {combat_perks.tag(att, 'twin_benediction')}")
        if not AT.BUFFS.get(move.buff, {}).get("allies", True):
            on = [att]                                # a buff that is only ever your own
        for r in on:
            mech = AT.buff_mech(move.buff)            # one strength (f235)
            rounds = AT.buff_rounds(move.buff)
            if r is not att and combat_perks.has(att, "selfless", combat):
                rounds += 2                           # Selfless: what you give away lasts longer
            for k, b in list(r.buffs.items()):
                if b.get("kind") == move.buff:
                    _fx.end_buff(r, k)                # one of each kind: a new casting replaces the old
            _fx.put_buff(r, move.id, {"rounds": rounds + (1 if r is not att else 0), "mech": dict(mech), "drain": 0, "collapse": "",
                                      "name": move.name, "kind": move.buff, "element": move.element or "fire", "from": att.id,
                                      "exprs": list(move.expressions) if move.buff == "imbue" else [], "etier": AT.imbue_strength()})
            if move.buff == "stoneform":
                _fx.put_raw(combat, r, "slowed", max(r.statuses.get("slowed", 0), rounds + (1 if r is not att else 0)), att, "stoneform")   # the price of stone
        text = AT.ability_buff_text(move)
        others = [r for r in (give or []) if r is not att]
        if not others:
            facts.say(combat, act, f"{att.name} uses {move.name}: {text}")
            tell(combat, f"{who(att)} {vb(att, 'wrap', 'wraps')} {'yourself' if att.side == 'player' else 'itself'} in {move.name}: {text}")
        else:
            names = " and ".join(who(r) for r in others) if len(others) <= 2 else f"{who(others[0])} and {len(others) - 1} more"
            facts.say(combat, act, f"{att.name} uses {move.name} on {', '.join(r.name for r in (give or []))}: {text}")
            tell(combat, f"{who(att)} {vb(att, 'wrap', 'wraps')} {names}{' and yourself' if att in (give or []) and att.side == 'player' else ''} in "
                         f"{move.name}: {text}")
    elif move.effect == "defense":
        S_ = RULES["stance"]
        for k, b in list(att.buffs.items()):
            if b.get("kind") == "stance":
                _fx.end_buff(att, k)                       # one stance at a time
        mech = {"stance": S_["percent"][move.tier]}
        if S_.get("counter", {}).get(move.tier):
            mech["riposte"] = S_["counter"][move.tier]
        _fx.put_buff(att, move.id, {"rounds": S_["rounds"][move.tier], "mech": mech, "drain": 0, "collapse": "",
                                    "name": move.name, "kind": "stance"})
        facts.say(combat, act, f"{att.name} takes the {move.name} stance ({mech['stance']:.0f}% less damage, {S_['rounds'][move.tier]} rounds)")
        tell(combat, f"{who(att)} {vb(att, 'settle', 'settles')} into {move.name}: a guard {who(att)} {vb(att, 'can fight', 'can fight')} from"
             + (", answering any blow that misses" if "riposte" in mech else ""))
    elif move.effect == "mobility":
        from engine import movement
        movement.resolve(combat, att, move, target, rng, give, act)   # only movement: no blow, no effect (engine/movement.py)
    elif move.effect == "healing":
        from engine import healing
        healing.cast(combat, att, move, (give or [None])[0], rng, act)
    elif move.effect == "summon":
        from engine import summons
        if summons.form_of(move) != "bound" and not summons.mine(combat, att) and combat_perks.blood_summon(combat, att, move, rng):
            pass                                        # called in blood: a striker a tier stronger, for this whole fight
        else:
            summons.cast(combat, att, move, rng, act)
    elif move.effect == "command":
        if target:
            combat.focus = target.id
        allies = combat.allies()
        pack = [a for a in allies if fights_for_you(a)]
        kind = move.command or "focus"
        spec = AT.COMMANDS[kind]
        if not allies:
            tell(combat, f"{who(att)} {vb(att, 'give', 'gives')} the command, but no companion is there to obey")
        elif kind == "focus":
            for a in allies:
                if combat.enemies() and not _still(a):
                    tgt = next((e for e in combat.enemies() if e.id == combat.focus), combat.enemies()[0])
                    apply_damage(combat, a, tgt, AT.value(spec["strike"], move.tier), "strikes on command at", rng,
                                 how=f"at {whose(att)} command")
        elif kind == "distract":
            _fx.put_buff(att, move.id, {"rounds": AT.value(spec["rounds"], move.tier), "mech": {"taunt": 1}, "drain": 0,
                                        "collapse": "", "name": move.name, "kind": "distract"})
            tell(combat, f"{who(att)} {vb(att, 'draw', 'draws')} every eye in the fight - {AT.command_text(kind, move.tier)}")
        elif not pack:
            tell(combat, f"{who(att)} {vb(att, 'give', 'gives')} the command, but no companion answers it")
        else:
            rounds = AT.value(spec["rounds"], move.tier)
            if kind == "guard":
                _fx.put_buff(att, move.id, {"rounds": rounds, "mech": {"guarded": AT.value(spec["share"], move.tier)}, "drain": 0,
                                            "collapse": "", "name": move.name, "kind": "guard"})
            else:
                mech = {"press": AT.value(spec["pct"], move.tier)} if kind == "press" else {"stoneskin": AT.value(spec["pct"], move.tier)}
                for a in pack:
                    _fx.put_buff(a, move.id, {"rounds": rounds, "mech": mech, "drain": 0, "collapse": "", "name": move.name, "kind": kind})
            tell(combat, f"{who(att)} {vb(att, 'give', 'gives')} the order - {AT.command_text(kind, move.tier)}")
        facts.say(combat, act, f"{att.name} uses {move.name}: {spec['label'].lower()}")
    else:
        facts.settle(combat, act, "no_effect", f"{att.name} uses {move.name}: no clear effect in the fight")
        tell(combat, f"{who(att)} {vb(att, 'try', 'tries')} {move.name}, but it changes little in the heat of the fight")
    if "attunement" in am and not again:
        att.counters["attune"] = min(5, att.counters.get("attune", 0) + 1)
    if move.resource == "mana" and "starfall" in am and att.spells_cast % 4 == 0 and att.alive and not again:
        base = RULES["spell_base_damage"] * growth(att.level) * am["starfall"] / 100
        tell(combat, "the sky answers the fourth spell, and stars fall (Starfall)")
        for e in combat.enemies():
            dealt, _ = mitigate(e, base, "magical", att.level, combat, att)
            side_damage(combat, e, dealt, att, rng, "magical", logged=lambda d: f"starfall hits {e.name}: {d} damage")
    if att.alive and not gathering:                       # (f767) what follows an ability follows its landing, once
        combat_perks.after_cast(combat, att, move, target, rng, give, echo, cost, zone=zone)
    return None


def act_defend(combat: Combat, f: Fighter) -> None:
    f.defending = RULES["defend_percent"]["basic"]
    from engine import facts
    facts.write(combat, "guard", f, None, "defend", figures={"cut": f.defending}, line=f"{f.name} defends")    # (f810)
    tell(combat, f"{who(f)} {vb(f, 'set', 'sets')} {whose(f)} guard and {vb(f, 'wait', 'waits')}")


@one_action
def retreat(combat: Combat, f: Fighter, rng: random.Random) -> str:
    """Backing away from the fight, priced (the movement law): free and clean behind your own working line; otherwise it costs the
    action, everyone on you gets a parting blow as you pull away, and the fast simply follow. Returns the story."""
    from engine import battlefield as bf
    from engine import ways
    leave = ways.leaving(combat, f.id)                   # (f814) who strikes as they go is the move's rule
    on_me = [combat.get(i) for i in leave.on_me]
    parting_blows(combat, f, leave.parting, rng)
    followers = [e for e in on_me if ways.chases(e)]
    story = bf.withdraw(combat, f) or "can fall back no further"
    for e in followers:
        how = ways.follows(combat, e.id, f.zone_id)      # (f815) who follows, and how: the pane's Near reads it too
        if f.alive and how == "step":
            bf.engage(combat, e, f)
            tell(combat, f"{who(e)} follows {who(f)} step for step - there is no outrunning it")
        elif f.alive and how == "cross":
            bf.enter_zone(combat, e, f.zone_id)
            bf.engage(combat, e, f)
            tell(combat, f"{who(e)} comes after {who(f)}, fast and low")
    return story


def parting_blows(combat: Combat, f: Fighter, by: tuple, rng: random.Random) -> None:
    """(f828) Each of these strikes at the fighter as it pulls away, while it stands: a fall back's, and a move to a named zone's."""
    for e in [combat.get(i) for i in by]:
        if f.alive:
            tell(combat, f"{who(e)} {vb(e, 'strike', 'strikes')} at {who(f)} as {vb(f, 'you pull', 'they pull')} away (a parting blow)")
            apply_damage(combat, e, f, RULES["damage"]["multiplier"]["basic"], "cuts at the retreating", rng,
                         can_cleave=False, can_riposte=False, can_flurry=False)


def advance_step(combat: Combat, f: Fighter, target: Fighter | None) -> str:
    """The free step toward the fight that comes with an action (the movement law). The slow have no free step: for them, moving is
    the action (the caller checks). Returns the story, '' when there was nothing to close."""
    from engine import battlefield as bf
    from engine import ways
    if target is None or ways.advance(combat, f.id) != "step":       # (f814) the step's rule: none in slow armor or pinned
        return ""
    before = f.zone_id
    story = bf.approach(combat, f, target, hard_ok=False)
    return story if (story or f.zone_id != before) else ""


def ride_step(combat: Combat, p: Fighter, step: str, target: Fighter | None, rng: random.Random) -> bool:
    """The step that rides along with an action (advance or withdraw), priced by the movement law (engine/ways.py step_way): toward
    the fight is free; away costs the round (parting blows and all) unless your own line covers you; in heavy armor, moving is the
    round's work either way. Returns True when the step consumed the action. (f815) The engine's, so the pane plays the same step."""
    from engine import battlefield as bf
    from engine import ways
    before = p.zone_id
    if step == "advance":
        w = ways.step_way(combat, p.id, "advance", target.id if target is not None else "")
        if target is not None and w.why == "in_reach":
            return False                                  # (f670) already in reach: no step to take, and the round is the blow's
        if w.cost == "action":                            # (f814) the step's rule
            story = (bf.approach(combat, p, target) if target else "") or "moves up"
            stepped(combat, p, target, before, "closed_in", f"{p.name} {story}")
            tell(combat, f"in that armor, moving is the work of the round: you {story} and ready yourself")
            return True
        story = advance_step(combat, p, target)
        if story:
            stepped(combat, p, target, before, "closed_in", f"{p.name} {story}")
            tell(combat, f"you {story}")
        return False
    if ways.step_way(combat, p.id, "withdraw").cost == "free":    # (f814) the step back's rule: free behind a line of its own side
        story = bf.withdraw(combat, p)
        stepped(combat, p, None, before, "frozen" if story == bf.FROZEN else "fell_back", f"{p.name} {story}")
        tell(combat, f"you {story}")
        return False
    story = retreat(combat, p, rng)
    stepped(combat, p, None, before, "frozen" if story == bf.FROZEN else "fell_back", f"{p.name} {story}")
    tell(combat, f"backing away is the work of the round: you {story}")
    return True


def stepped(combat: Combat, p: Fighter, target: Fighter | None, before: str, result: str, line: str) -> None:
    """(f814) A step's fact, with the words the log has always had: what it came to, frozen when the fighter did not move."""
    from engine import facts, ways
    if result == "frozen" or ways.stood(combat, p.id, before, target.id if target is not None else ""):
        facts.write(combat, "move", p, target, "frozen", figures={"from": before, "to": p.zone_id}, line=line)
    else:
        facts.write(combat, "move", p, target, result, figures={"to": p.zone_id}, line=line)


def no_high_ground(f: Fighter) -> str:
    """(f814) The words for high ground asked for where there is none: the round's telling, and the refusal before a round."""
    return f"{who(f)} {vb(f, 'look', 'looks')} for higher ground, but this place offers none"


@one_action
def act_move(combat: Combat, f: Fighter, how: str, target: Fighter | None, zone: str = "") -> None:
    from engine import battlefield as bf
    f.move_round = combat.round
    if zone and zone != f.zone_id:                       # (f828) a named zone: its short form when one reaches it, else the way there
        from engine import ways
        w = ways.way(combat, f.id, zone, target.id if target is not None else "")
        if w.form:
            how = w.form
        elif w.ok:
            went(combat, f, w)
            return
        else:
            unmade(combat, f, zone, w.why)
            return
    if how == "high_ground":
        from engine import facts, ways
        high = ways.high_ground(combat, f.id)            # (f814) where high ground is: the move's rule
        if high and high == f.zone_id:
            bf.gain(f, "elevated")
            facts.write(combat, "move", f, None, "high_ground", figures={"to": f.zone_id}, line=f"{f.name} takes the high ground")
        elif high:
            before = f.zone_id
            bf.enter_zone(combat, f, high)
            facts.write(combat, "move", f, None, "frozen" if f.zone_id == before else "high_ground",    # (f814) a climb frozen in place
                        figures={"from": before, "to": f.zone_id} if f.zone_id == before else {"to": f.zone_id},
                        line=f"{f.name} takes the high ground")
        else:
            facts.write(combat, "move", f, None, "none_here", line=f"{f.name} looks for high ground, but there is none here")   # (f810)
            tell(combat, no_high_ground(f))
            return
        tell(combat, f"{who(f)} {vb(f, 'scramble', 'scrambles')} up to higher ground")
    elif how == "back":
        story = retreat(combat, f, streams.keyed("retreat", f.id, combat.serial, combat.round))   # (f501) its own die, never seeded by what was logged
        from engine import facts
        held = story == bf.FROZEN                        # (f814) frozen: it did not move
        facts.write(combat, "move", f, None, "frozen" if held else "fell_back",
                    figures={"from": f.zone_id, "to": f.zone_id} if held else {"to": f.zone_id}, line=f"{f.name} falls back")    # (f810)
        tell(combat, f"{who(f)} {story}")
    else:
        tgt = target or (bf.closest(combat, f, combat.enemies()) if combat.enemies() else None)
        if tgt is not None:
            before = f.zone_id
            story = bf.approach(combat, f, tgt) or "presses in"
            from engine import facts, ways
            held = ways.stood(combat, f.id, before, tgt.id)     # (f814) frozen: a crossing that did not happen
            facts.write(combat, "move", f, tgt, "frozen" if held else "closed_in",
                        figures={"from": before, "to": f.zone_id} if held else {"to": f.zone_id}, line=f"{f.name} closes in")    # (f810)
            tell(combat, f"{who(f)} {story}")


def unmade(combat: Combat, f: Fighter, zone: str, why: str) -> None:
    """(f828) A named zone the fighter cannot go to, met here (the refusal before the round should have caught it): no move, never
    another one; said as a refusal is, and kept as the game's own fault."""
    from engine import battlefield as bf
    from engine import crashlog, facts, features, told
    z = combat.battlefield.zones.get(zone) if combat.battlefield is not None else None
    words = f"{who(f)} {bf.FROZEN}" if why == "frozen" else (told.say("zone_not_near", combat.round, zone=z.name) if z is not None
                                                             else features.F["refused"]["unknown"])
    facts.write(combat, "move", f, None, "frozen" if why == "frozen" else "none_here", what=zone,
                figures={"from": f.zone_id, "to": f.zone_id} if why == "frozen" else None, line=f"{f.name}: {words}")
    tell(combat, words)
    crashlog.record(LookupError(f"a move named the zone {zone!r}, which {f.id} cannot go to ({why}), past the refusal before the round"),
                    "fight named zone")


def went(combat: Combat, f: Fighter, w) -> None:
    """(f828) A move to a joined zone no short form reaches, as the move's rule says (engine/ways.py way): the action spent, whoever it
    says strikes as the fighter leaves, then the crossing."""
    from engine import battlefield as bf
    from engine import facts
    parting_blows(combat, f, w.parting, streams.keyed("retreat", f.id, combat.serial, combat.round))
    if not f.alive:
        return
    name = combat.battlefield.zones[w.to].name
    bf.enter_zone(combat, f, w.to)
    facts.write(combat, "move", f, None, "went", figures={"to": f.zone_id}, line=f"{f.name} goes to {name}")
    tell(combat, f"{who(f)} {vb(f, 'struggle', 'struggles') if w.by == 'hard' else vb(f, 'cross', 'crosses')} "
         f"{'across ' if w.by == 'hard' else ''}to {name}")


WAYS_OUT = ("flee", "talk")                  # (f847) the ways out a fight may forbid: running, and talking the foes down


def way_barred(combat: Combat, kind: str) -> bool:
    """(f847) The one place that says whether this fight forbids a way out, a rule of the fight known before it is tried: her fights,
    the first hunt and the troll, forbid a flight and words at the foes (the owner: her tutorial goes through the motions). The pane
    says the flight's, the scene refuses either when typed, and the service never runs one."""
    return kind in WAYS_OUT and bool(combat.mentor or combat.mentor_troll)


def flee_chance(combat: Combat, p: Fighter) -> float:
    """(f809) The odds that this player fighter gets away."""
    fr = RULES["flee"]
    enemies = combat.enemies()
    if not enemies:
        return 100
    from engine import battlefield as bf
    pressed = "engaged" if bf.engaged(combat, p) else ("near" if any(e.zone_id == p.zone_id for e in enemies) else "far")
    their_dex = sum(e.attrs.get("dexterity", 10) for e in enemies) / len(enemies)
    mine = p.attrs.get("dexterity", 10)
    chance = fr["base"] + fr["band"][pressed] + fr["dexterity_spread"] * (mine - their_dex) / max(1, mine + their_dex)
    if not combat.player_acted:
        first = fr.get("first_action_engaged" if pressed == "engaged" else "first_action", chance)
        chance = max(chance, first)
    chance += bonus(p, "movement", active_triggers(p, combat))   # (c134) movement is measured in points on the escape roll
    pm = mechanics(p, combat)
    if "lightfoot" in pm:
        chance += 30
    if "shadowmantle" in pm:
        if not bf.engaged(combat, p):
            return 95
        chance += pm["shadowmantle"]
    return max(5, min(95, chance))


def act_flee_blocked(combat: Combat, why: str, who: Fighter) -> None:
    """A flight that cannot work (the scripted troll): the attempt is made and costs the round, and fails. (f809) who: the player
    fighter who tried."""
    from engine import facts
    facts.write(combat, "flight", who, None, "blocked", line=f"{who.name} tries to flee but cannot get away")
    tell(combat, why)


def act_flee(combat: Combat, rng: random.Random, who: Fighter) -> bool:
    """A player fighter's flight. (f809) who: the one fleeing; the whole fight is over as fled when they get away (one player today)."""
    from engine import facts
    if "frostwelded" in who.statuses:
        facts.write(combat, "flight", who, None, "frozen", line=f"{who.name} cannot flee: frozen to the ground")
        tell(combat, "your feet are frozen to the ground - there is no running")
        return False
    chance = flee_chance(combat, who)
    from engine import told
    told_player(combat, who, "flight_odds", odds=told.odds(chance))     # (f661) how likely it was, in words
    if rng.uniform(0, 100) < chance:
        from engine import battlefield as bf
        bf.release(combat, who)
        facts.write(combat, "flight", who, None, "escaped", figures={"chance": chance},
                    line=f"{who.name} breaks away and escapes")
        tell(combat, "you break away and run, and this time nothing catches you")
        combat.set_over("fled")
        return True
    facts.write(combat, "flight", who, None, "cut_off", figures={"chance": chance}, line=f"{who.name} tries to flee but is cut off")
    tell(combat, "you try to break away, but you are cut off")
    return False


def mentor_script(combat: Combat, rng: random.Random) -> None:
    """(f1057) The troll's fight at the end of each round, until she ends it (mentor_strikes). The first round its blow lands on her: a
    recorded blow that takes so much of her health (troll_combat.takes). From the second she has it held, and waits for a word
    (waits_on_word), unless nobody is in her way."""
    from engine import battlefield as bf
    from engine import facts, mentor
    if not combat.mentor_troll or combat.mentor_struck:
        return
    m, troll = combat.mentor_ally, next(iter(combat.enemies()), None)
    if m is None or troll is None or not in_fight(combat, m):
        return
    if combat.mentor_phase == 0:
        combat.mentor_phase = 1
        probe = raw_damage(troll, 1.0, active_triggers(troll, combat, m), random.Random(0), steady=True)   # a constant, steady: no die (the DICE fence names it)
        one, _ = mitigate(m, probe, troll.damage_type, troll.level, combat, troll)
        held, troll.always_miss = troll.always_miss, False
        impact = combat.mentor_hurt_line or f"{who(troll)}'s blow lands on {m.name}, not on you."
        apply_damage(combat, troll, m, max(0.1, m.max_hp * mentor.M["troll_combat"]["takes"] / 100 / max(1.0, one)), "smashes", rng,
                     can_cleave=False, can_riposte=False, can_flurry=False, reliable=True, impact=impact)
        troll.always_miss = held
        return
    if combat.waits_on_word:
        combat.mentor_stalls += 1
    else:
        combat.mentor_phase = 2
        bf.enter_zone(combat, m, troll.zone_id)
        bf.release(combat, troll)                         # held, it is on nobody else, and strikes at no one who steps away
        bf.engage(combat, m, troll)
        if not in_the_way(combat):
            mentor_strikes(combat, rng)
            return
    facts.write(combat, "turn_lost", m, troll, "lost", why="holding", line=f"{m.name} holds {who(troll)}")            # (f817) waiting on a word
    tell(combat, combat.mentor_guard_line or f"{m.name} has {who(troll)} held, and cannot swing with you so close")


def in_the_way(combat: Combat) -> list[Fighter]:
    """(f1057, f1107) Each character who is still in the way of her sword: one who stands where the held one is, has not said that they are clear
    (mentor_clear), and has not got out of every foe's reach since it was first held. One of them clear does not clear another."""
    from engine import battlefield as bf
    from engine import facts
    held = next((x for x in combat.facts if x.kind == "turn_lost" and x.by == combat.mentor_ally.id and x.why == "holding"), None)      # (f1122) the first of them, however many rounds she has held it
    stepped = {x.by for x in facts.since(combat, held.n) if x.kind == "move" and x.result in ("fell_back", "went", "high_ground")} if held else ()
    return [p for p in combat.player_fighters() if in_fight(combat, p) and p.zone_id == combat.mentor_ally.zone_id and p.id not in combat.mentor_clear
            and not (p.id in stepped and not bf.engaged(combat, p))]


def clear_to_strike(combat: Combat) -> bool:
    """(f1057) Whether the one who has it held may strike: nobody is in the way."""
    return not in_the_way(combat)


@one_action
def mentor_strikes(combat: Combat, rng: random.Random) -> None:
    """(f1057) Her blow, at the start of the round's end and so before the troll can act: once they are clear (clear_to_strike), else once
    she has held it for troll_combat.waits rounds, shoving them clear. A real blow, rolled and recorded like any other, that never misses;
    she swings again if the first somehow leaves it standing."""
    if not combat.waits_on_word:
        return
    from engine import mentor
    m, clear = combat.mentor_ally, clear_to_strike(combat)
    if not clear and combat.mentor_stalls < mentor.M["troll_combat"]["waits"]:
        return
    combat.mentor_struck = True
    line = combat.mentor_strike_line if clear else combat.mentor_shove_line
    if line:
        tell(combat, line)
    for e in combat.enemies():
        e.always_miss = False
        for _ in range(8):
            apply_damage(combat, m, e, 1.0, "strikes", rng, reliable=True)
            if not e.alive:
                break


def bring_allies(combat: Combat) -> None:
    """A party that held back reaches the fight."""
    if not combat.ally_reserves or combat.round < combat.ally_arrive:
        return
    came = combat.ally_reserves
    combat.ally_reserves = []
    n0 = combat.fact_seq
    for a in came:
        enters(combat, a)
    names = ", ".join(a.name for a in came)
    from engine import facts
    facts.words(combat, n0, "arrive", f"the party arrives: {names}", {"kind": "arrive", "on": came[-1], "result": "arrived"})   # (f817)
    tell(combat, f"{names} burst{'s' if len(came) == 1 else ''} in from outside, answering the alarm")


def foes_standing(combat: Combat, but: Fighter | None = None) -> list[Fighter]:
    """(f774) The foes' side as it stands: the foes still in the fight (Combat.enemies()) but the one named and those whose break is
    held to the end of the action in progress (held), for every way a held break settles ends that foe as no foe of its side (fled,
    yielded, cut down, or turned). A death's rout rolls among them (behaviors.morale_on_death, morale), and the side is gone when
    none of them stands and no wave waits (foes_gone)."""
    return [e for e in combat.enemies() if e is not but and not held(combat, e)]


def foes_gone(combat: Combat, but: Fighter | None = None) -> bool:
    """(f774) Whether the foes' side is gone: none of it stands (foes_standing, but the one named) and no wave waits to come. The
    turning law (combat_perks.turn_foe and through it Dread Regent), the settling of the turned and the won fight ask it, and the
    rout reads the same side, so a foe held to break is gone to all of them."""
    return not foes_standing(combat, but) and not combat.reserves


def won(combat: Combat) -> bool:
    """(f774) Whether the fight is won: the foes' side gone (foes_gone; while it is not and none of it stands, the next wave comes
    up), and the turned settled first (combat_perks.settle_turned), so a foe turned for a time is a foe again and the fight goes
    on. Every check of a won fight asks it."""
    if not foes_gone(combat):
        if not foes_standing(combat):
            muster(combat)
        return False
    from engine import combat_perks
    combat_perks.settle_turned(combat)
    return foes_gone(combat)


def muster(combat: Combat) -> bool:
    """Bring up the next wave from the reserves, at a distance. Returns True if anyone came."""
    if not combat.reserves:
        return False
    wave = [combat.reserves.pop(0) for _ in range(min(combat.reinforce_count, len(combat.reserves)))]
    n0 = combat.fact_seq
    for f in wave:
        f.starts_far = True
        enters(combat, f)
    names = ", ".join(f.name for f in wave)
    from engine import facts
    facts.words(combat, n0, "arrive", f"reinforcements: {names}", {"kind": "arrive", "on": wave[-1], "result": "arrived"})   # (f817)
    tell(combat, f"{len(wave)} more come running from the rest of the camp, drawn by the noise ({names})"
         + (f"; {len(combat.reserves)} still to come" if combat.reserves else ""))
    return True


# ---------- turn order and AI ----------

def actions_left(combat: Combat, fighter: Fighter) -> int:
    """(c118) The action budget on this fighter's own turn, before its normal start-of-turn effects."""
    if combat.over or not takes_turn(combat, fighter) or combat.waiting_for() not in ("", fighter.id):
        return 0
    return 2 if fighter.extra_action == "next_turn" else 1


def can_defer(combat: Combat, fighter: Fighter) -> bool:
    return (bool(actions_left(combat, fighter)) and fighter.extra_action != "remaining"
            and all(fighter.counters.get(key) != combat.round for key in ("moved_round", "items_round", "free_round")))


def note_free_action(combat: Combat, fighter: Fighter | None) -> None:
    """(c118) A fighter who can skip a whole turn remembers their own free order or parley."""
    if fighter is not None and any(getattr(move, "martial_form", "") == "defer" for move in fighter.moves):
        fighter.counters["free_round"] = combat.round


@one_action
def start_turn(f: Fighter, combat: Combat | None = None, rng: random.Random | None = None) -> bool:
    """Tick statuses at the start of a fighter's turn. Returns False if they lose the turn, or have none (takes_turn)."""
    if not takes_turn(combat, f):
        return False                                    # (f768, f769) one down or gone has no turn: nothing ticks, is told or is paid again
    fm = mechanics(f, combat)
    f.attacked_since_turn = False
    if (f.defending or f.covering) and combat is not None:
        from engine import facts
        facts.write(combat, "guard", f, f.covering or None, "spent")      # (f810) a guard lasts until its own next turn
    f.defending = 0
    if f.counter_move and combat is not None:
        from engine import facts
        facts.write(combat, "counter", f, None, "lapsed", what=f.counter_move.get("id", ""))   # (f810) it met no blow before this turn
    f.counter_move = {}                                 # a readied counter lasts until your own next turn
    f.covering = ""
    if f.shadow and combat is not None:
        from engine import movement
        movement.on_turn_start(combat, f)               # Shadowmark: the shadow pulls its owner home when the time is up
    if combat is not None:
        from engine import combat_perks as _cp
        _cp.on_turn_start(combat, f)
    if "exposed" in f.position_tags:
        f.position_tags.remove("exposed")
    if f.side == "player" and f.alive and f.max_stamina and combat is not None and combat.round > 1:
        gain_stamina(combat, f, pools.reference_pool("stamina", f.level) * RULES["momentum"]["round"] / 100, "momentum")   # (f810)
    if f.buffs and combat is not None:
        for bid, b in list(f.buffs.items()):
            if b.get("kind") != "stance":
                continue
            if "stancework" in fm:
                continue                                   # trained stancework: holding it costs nothing
            pool = pools.reference_pool("stamina", f.level) if f.side == "player" else max(1, f.max_stamina)
            keep = pool * RULES["stance"]["upkeep_percent"] / 100
            if f.stamina < keep:
                _fx.end_buff(f, bid)
                from engine import facts
                facts.write(combat, "effect", f, f, "ended", what=bid, why="upkeep", line=f"{f.name}'s {b['name']} falters: no stamina left to hold it")   # (f817)
                tell(combat, f"{whose(f)} {b['name']} falters - there is nothing left to hold it with")
            else:
                stamina0 = f.stamina
                f.stamina -= keep
                paid(combat, f, f.hp, f.mana, "stance_upkeep", f, stamina0=stamina0)                     # (f810)
        from engine import relics
        from engine import healing as _heal
        _heal.on_turn_start(combat, f)
        relics.tick(combat, f)
    if "unyielding" in fm:
        _fx.lose(combat, f, "stunned", "unyielding")
        _fx.lose(combat, f, "prone", "unyielding")
    if "regeneration" in fm and f.alive:                 # unraveled, it hurts instead (restore, f263)
        withered = 0.5 if "withered" in f.statuses else 1.0           # necrotic harm sours regeneration too (engine/healing.py)
        restore(combat, f, max(1, round(f.max_hp * fm["regeneration"] / 100 * withered)))
    from engine import combat_perks
    from engine import afflictions
    if combat is not None:
        from engine import spellcraft
        spellcraft.zone_turn(combat, f, rng)              # burning, charged or poisoned ground (engine/spellcraft.py)
        if f.curses:
            spellcraft.curse_turn(combat, f, rng)
    if not takes_turn(combat, f):
        return False                                    # (f772) fallen or yielded to the ground or a curse: nothing more of its turn lands
    if combat is not None:
        if f.charging and spellcraft.release(combat, f, rng):
            f.counters["cast_turn"] = 1                   # the charged spell was this whole turn (released, or broken)
    if combat is not None and in_fight(combat, f):
        from engine import spellcraft as _sct
        _sct.turn_effects(combat, f, rng)                 # frostbite, creeping corrosion, a seed about to burst (f268)
    for dot in RULES["ticks"]:                           # (f768) the statuses that tick, each with its words (combat.yaml ticks); an open
        if dot in f.statuses and in_fight(combat, f):    # wound does nothing by itself: blows make it bleed (engine/afflictions.py)
            from engine import damage, spellcraft as _sck
            amount = combat_perks.dot_damage(f, dot, round(afflictions.tick(f, dot) * _sck.tick_mult(f, dot)))
            laid = combat.get(f.status_from.get(dot, "")) if combat is not None else None     # (f768) its death is the layer's kill
            damage.resolve("dot_tick", combat, f, amount, None, rng, dot=dot, cause=laid)     # (f505) the tick's path: the floors
            #                               (stages.yaml floors), the health, the fall, what rides on it
    if not takes_turn(combat, f):
        return False                                    # (f768, f769) fallen or yielded at its turn's start (a curse): the turn is gone
    skip = "stunned" in f.statuses or "petrified" in f.statuses or bool(f.counters.get("cast_turn"))
    if "prone" in f.statuses and not skip:
        _fx.lose(combat, f, "prone", "stood_up")
        skip = True
    for s in list(f.statuses):
        if combat is not None and combat_perks.withering_holds(combat, f, s):
            continue                                     # Withering: it does not wear off while its maker stands near
        if _fx.tick_status(f, s) <= 0:
            if s == "poisoned" and f.poison_fixed:        # Persistent Toxin (f268): the timed stacks fade, the fixed ones stay
                _fx.put_status(f, s, 1)
                _fx.set_strength(f, s, [])
                continue
            _fx.lose(combat, f, s, "worn_off")
            combat_perks.on_status_end(f, s, combat)
    for k in list(f.cooldowns):
        f.cooldowns[k] -= 1
        if f.cooldowns[k] <= 0:
            f.cooldowns.pop(k)
    return f.alive and not skip


FLEE_CHANCE_PASSIVE = {"engaged": 0.2, "near": 0.4, "far": 0.6}   # startled animals don't run in the first round


def _pressed(combat: Combat, e: Fighter) -> str:
    """How hard this fighter is pressed: engaged, near (hostiles in their zone) or far."""
    from engine import battlefield as bf
    if bf.engaged(combat, e):
        return "engaged"
    return "near" if any(bf.hostile(e, o) for o in bf.standing(combat, e.zone_id)) else "far"


def enemy_target(combat: Combat, targets: list[Fighter], rng: random.Random) -> Fighter:
    first = targets[0]
    protectors = set()
    for candidate in targets:
        if candidate.side == "player":
            active = mechanics(candidate, combat)
            if "taunt" in active:
                return candidate
            if "bulwark" in active:
                protectors.add(candidate.id)
    guarded = {}
    if protectors:
        for t in targets:
            keeper = keeper_of(combat, t)
            if keeper and keeper.id in protectors:
                guarded[t.id] = keeper
        if first.id in protectors and all(guarded.get(t.id) is first for t in targets[1:]):
            return first
    target = first if rng.random() < 0.7 or len(targets) == 1 else rng.choice(targets[1:])
    return guarded.get(target.id, target)


@one_action
def enemy_turn(combat: Combat, e: Fighter, rng: random.Random) -> None:
    if not takes_turn(combat, e):
        return                                         # (f769) down or gone since the round's order was made: no turn, and no line of one
    from engine import battlefield as bf
    from engine import combat_perks
    combat_perks.turn_back(combat, e, due=True)        # Dominate (f268) wears off
    if "numb_hands" in e.statuses and e.reach == "ranged":
        held_reach = e.reach
        e.reach = "melee"                              # Numb Hands (f268): it cannot draw or throw, so it comes in swinging
        try:
            return enemy_turn(combat, e, rng)
        finally:
            e.reach = held_reach
    if bf.turned(e):                                 # Dread Regent, Dominate: it fights its old side now
        if start_turn(e, combat, rng):
            combat_perks.turned_turn(combat, e, rng)
        return
    if "unaware" in e.statuses:                      # caught by surprise: the first round is the player's alone
        from engine import facts
        _fx.lose(combat, e, "unaware", "spent")
        facts.write(combat, "turn_lost", e, None, "lost", why="unaware", line=f"{e.name} is caught unaware")    # (f810)
        tell(combat, f"{who(e)} has not yet understood what is happening")
        return
    if e.boss:
        from engine import bosses
        bosses.refresh(e)
    if not start_turn(e, combat, rng):
        if takes_turn(combat, e) and not e.counters.pop("cast_turn", None):
            from engine import facts
            facts.write(combat, "turn_lost", e, None, "lost", why=next((s for s in ("stunned", "petrified") if s in e.statuses), "prone"),
                        line=f"{e.name} loses its turn")                                                       # (f810)
            tell(combat, f"{who(e)} reels, unable to act")
        return
    pinned = {"slowed", "stunned", "prone", "grappled"} & set(e.statuses)
    if e.temperament == "passive" and combat.round > 1 and not pinned and not combat.gentle and \
            rng.random() < FLEE_CHANCE_PASSIVE.get(_pressed(combat, e), 0.4):
        leave(combat, e, "fled", line=f"{e.name} bolts and escapes", why="passive")
        tell(combat, f"{who(e)} bolts for the trees and is gone")
        return
    if e.winding:
        resolve_telegraph(combat, e, rng)
        return
    targets = [t for t in combat.foes_of(e) if reaches(combat, t, by=e)]   # (f774) whom a foe may strike: never one out of the fight
    if not targets:
        return
    target = enemy_target(combat, targets, rng)
    from engine import healing as _heal
    decided = combat_perks.pick_target(combat, e, targets, rng)             # a perk may decide it outright (Provoke, Pack Alpha)
    target = decided or _heal.attention_target(combat, e, rng) or target    # else healing draws the eye
    guards = [g for g in guards_of(combat, target) if g in targets]
    if guards and rng.random() < GUARD_CHANCE:
        meant = target
        target = rng.choice(guards)
        from engine import facts
        facts.write(combat, "guard", target, meant, "steps_in", line=f"{target.name} steps in front of {meant.name}")    # (f810)
        tell(combat, f"{who(target)} {vb(target, 'step', 'steps')} into the blow meant for " + ("you" if meant is combat.player else who(meant)))
    from engine import summons as _sm
    if target is combat.player and "concealed" in target.position_tags:
        seen = [t for t in targets[1:] if t.alive]
        if seen:
            target = rng.choice(seen)                     # hidden: they go for someone they can see
        elif target.counters.get("vanished_round") == combat.round:
            from engine import facts
            facts.write(combat, "turn_lost", e, target, "lost", why="unseen", line=f"{e.name} searches but cannot find {target.name}")   # (f810)
            tell(combat, f"{who(e)} {vb(e, 'cast', 'casts')} about for you, but you are nowhere to be seen")   # the vanish buys one clean turn
            return
    target = _sm.redirect(combat, e, target, rng)          # a decoy draws the eye; a sentinel takes its caster's blows
    cover = coverer_for(combat, target)
    if cover is not None:
        tell(combat, f"{who(cover)} {vb(cover, 'take', 'takes')} the blow meant for {who(target)}")
        target = cover
    if "befuddled" in e.statuses:                    # its attack goes wide: at a random fighter, friend or foe
        n0 = combat.fact_seq
        _fx.lose(combat, e, "befuddled", "spent")
        mix = [f for f in combat.fighters if f is not e and in_fight(combat, f)]
        if mix:
            target = rng.choice(mix)
            from engine import facts
            facts.words(combat, n0, "status", f"{e.name} is befuddled and turns on {target.name}",              # (f817) on the befuddlement spent
                        {"kind": "status", "on": e, "result": "lost", "what": "befuddled"}, on=e, results=("lost",))
            tell(combat, f"{who(e)} lashes out blindly at {who(target)}")
            if not hostile(e, target):
                apply_damage(combat, e, target, 1.0, f"attacks ({e.weapon_name})", rng)
                return
    if "frightened" in e.statuses and _pressed(combat, e) != "engaged" and "grappled" not in e.statuses:
        from engine import facts
        facts.write(combat, "turn_lost", e, None, "lost", why="afraid", line=f"{e.name} hangs back, afraid")        # (f810)
        tell(combat, f"{who(e)} hangs back, afraid to come closer")
        return
    from engine import behaviors
    if behaviors.pre_turn(combat, e, target, rng):
        behaviors.after_turn(combat, e, rng)
        return
    from engine import battlefield as bfd
    mult, why = behaviors.attack_mult(combat, e, target)
    access = bfd.attack_access(combat, e, target)
    if access.ok and e.reach not in ("ranged", "area") and e.zone_id == target.zone_id:
        bfd.engage(combat, e, target)
    if not access.ok:
        if not access.can_approach:
            fallback = next((t for t in targets if bfd.attack_access(combat, e, t).ok), None)
            if fallback is None:
                from engine import facts
                facts.write(combat, "turn_lost", e, target, "lost", why="out_of_reach", line=f"{e.name} is {access.why}")   # (f810)
                tell(combat, f"{who(e)} {vb(e, 'are', 'is')} {access.why}")
                return
            target = fallback                             # held at the line: it turns on whoever holds it
            if e.reach not in ("ranged", "area"):
                bfd.engage(combat, e, target)
        else:
            before = e.zone_id
            from engine import combat_perks as _cp
            n0 = combat.fact_seq
            story = ("" if _cp.pinned(combat, e) else bfd.approach(combat, e, target, hard_ok=False)) or ""   # the free step (none when pinned)
            crossed = e.zone_id != before
            if not story and not crossed:
                n0 = combat.fact_seq
                step = bfd.approach(combat, e, target)                     # then the action itself goes to covering ground
                story = step or "closes in"
                approached(combat, e, target, n0, step, f"{e.name} {story}")   # (f817) the fact from the step itself, not its fallback words
                tell(combat, f"{who(e)} {story}")
                return
            approached(combat, e, target, n0, story, f"{e.name} {story}")
            tell(combat, f"{who(e)} {story}")
            if story == bfd.BREACH:                                        # slipping the line is the action: the blow waits
                return
            if not bfd.attack_access(combat, e, target).ok:
                if e.pace != "slow":
                    n0 = combat.fact_seq
                    more = bfd.approach(combat, e, target)                 # the free step and the action both go to covering ground
                    if more:
                        approached(combat, e, target, n0, more, f"{e.name} keeps coming")
                        tell(combat, f"{who(e)} keeps coming" + (f" - {more}" if more != bfd.BREACH else ", and slips past the line"))
                return
            if e.pace == "slow" and crossed:                               # the slow arrive, and the blow waits for the next round
                return
            if e.reach not in ("ranged", "area"):
                bfd.engage(combat, e, target)
            if crossed and behaviors.closes_and_strikes(e):
                mult *= behaviors.charge_bonus(e)
                tell(combat, f"{who(e)} does not slow, and strikes as it arrives")
    if behaviors.sweeps(combat, e, rng):
        return
    if telegraphs(e) and bfd.attack_access(combat, e, target).ok and \
            rng.random() < (1.0 if behaviors.beh(e, "relentless") else RULES["telegraph"]["chance"]):
        e.winding = {"target": target.id, "round": combat.round}
        from engine import facts
        facts.write(combat, "winding", e, target, "begun", line=f"{e.name} winds up a great blow at {target.name}")      # (f810)
        tell(combat, f"{who(e)} {vb(e, 'draw', 'draws')} back for a crushing blow at {who(target)} - it lands next round unless something answers it")
        return
    if why:
        tell(combat, f"{who(e)} " + ", ".join(why))
    from engine import spellcraft as _sce
    if _sce.blocked_attack(e, e.reach):
        act_defend(combat, e)                          # Tangled Arms (f268): it cannot swing, so it guards
        tell(combat, f"{who(e)} cannot bring its arms to bear, and guards instead")
        behaviors.after_turn(combat, e, rng)
        return
    apply_damage(combat, e, target, mult, f"attacks ({e.weapon_name})", rng,
                 riders=lambda hit: behaviors.after_hit(combat, e, target, hit, rng))     # (f772) its venom rides the blow
    if not in_fight(combat, e):
        return                                         # (f772) fallen or yielded at its own blow (a riposte, thorns): its turn is over
    behaviors.after_turn(combat, e, rng)
    if e.boss and combat.player.alive:
        from engine import bosses
        bosses.own_turn(combat, e, target if target.alive else combat.player, rng)


def telegraphs(e: Fighter) -> bool:
    """Heavy hitters wind up their big blow a round early: elites and anything Huge and up. Set-piece bosses have their own legendary
    actions and do not use this."""
    return not e.boss and (e.rank == "elite" or e.size in ("Huge", "Gargantuan"))


def coverer_for(combat: Combat, target: Fighter) -> Fighter | None:
    """Whoever has put themselves between this fighter and the blow (interpose), standing and in the same zone."""
    return next((x for x in combat.player_side()
                 if x.covering == target.id and x is not target and x.alive and x.zone_id == target.zone_id
                 and not ({"stunned", "prone"} & set(x.statuses))), None)


class WindUp(NamedTuple):
    """(f814) A stored wind-up as its rule reads it now. meant: the one it was aimed at; taker: who it falls on (the coverer when one
    stands in meant's zone, else meant; '' when meant is gone); cover: that coverer ('' none); lands_round: the round it comes down;
    now: what it would do were it resolved now (landed, taken, moved, out_of_reach, gone); dodge: the taker's moving this round while
    not engaged with the winder makes it miss (slow armor cannot, unless read_the_wind)."""
    by: str
    meant: str
    taker: str
    cover: str
    lands_round: int
    now: str
    dodge: bool


def wind_up(combat: Combat, by_id: str) -> WindUp | None:
    """(f814) The wind-up's rule: what resolve_telegraph decides, and what the pane's "Coming" says. None when it holds none."""
    from engine import battlefield as bf
    e = combat.get(by_id)
    wound = e.winding if e is not None else None
    if not wound:
        return None
    meant, at = wound.get("target", ""), wound.get("round", -9)
    t = combat.get(meant)
    if t is None or not in_fight(combat, t):
        return WindUp(e.id, meant, "", "", at + 1, "gone", False)
    cover = coverer_for(combat, t)
    taker = cover or t
    dodge = taker.pace != "slow" or "read_the_wind" in mechanics(taker, combat)
    if taker.move_round >= at and taker.id not in e.engaged_with and dodge:
        now = "moved"
    elif not bf.attack_access(combat, e, taker).ok:
        now = "out_of_reach"
    else:
        now = "taken" if taker is not t else "landed"
    return WindUp(e.id, meant, taker.id, cover.id if cover is not None else "", at + 1, now, dodge)


def resolve_telegraph(combat: Combat, e: Fighter, rng: random.Random) -> None:
    """The wound-up blow lands, or finds air: gone if the target is down or out of reach (they read it and were not there - the brute
    is left open), taken by whoever interposed, otherwise it falls at full weight. (f814) What it does is wind_up's to say."""
    from engine import battlefield as bf
    from engine import facts
    w = wind_up(combat, e.id)
    e.winding = {}
    t = combat.get(w.meant)
    if w.now == "gone":
        leave_open(combat, e)
        facts.write(combat, "winding", e, t, "missed", why="gone", line=f"{e.name}'s great blow finds nothing")      # (f810)
        tell(combat, f"the blow {who(e)} wound up falls on empty ground - {who(e)} {vb(e, 'are', 'is')} left open")
        return
    meant = t
    if w.cover:
        cover = combat.get(w.cover)
        tell(combat, f"{who(cover)} {vb(cover, 'step', 'steps')} into the blow meant for {who(t)}")
        t = cover
    if w.now in ("moved", "out_of_reach"):
        leave_open(combat, e)
        facts.write(combat, "winding", e, t, "missed", why=w.now,                                                  # (f810)
                    line=f"{e.name}'s great blow finds air: {t.name} is not there")
        tell(combat, f"the great blow falls where {who(t)} stood a moment ago and finds air - {who(e)} {vb(e, 'are', 'is')} wide open")
        return
    if e.reach not in ("ranged", "area"):
        bf.engage(combat, e, t)
    facts.write(combat, "winding", e, t, "taken" if t is not meant else "landed", what=meant.id if t is not meant else "")   # (f810)
    tell(combat, f"the wound-up blow comes down on {who(t)} with everything behind it")
    apply_damage(combat, e, t, RULES["telegraph"]["multiplier"], "brings the great blow down on", rng, can_cleave=False)


def can_shield(f: Fighter, ally: Fighter | None) -> bool:
    """(f838) Whether this fighter can stand between a threat and this ally: the interpose's test, and its refusal before the round."""
    return ally is not None and ally is not f and ally.zone_id == f.zone_id


def act_interpose(combat: Combat, f: Fighter, ally: Fighter | None) -> None:
    """Stand between a declared threat and an ally: until your next turn, blows aimed at them land on you, through your stance."""
    from engine import battlefield as bf
    from engine import facts
    if not can_shield(f, ally):
        facts.write(combat, "guard", f, None, "no_one", line=f"{f.name} looks to cover someone, but there is nobody there to cover")   # (f810)
        tell(combat, f"{who(f)} {vb(f, 'move', 'moves')} to shield an ally, but there is no one in reach to shield")
        return
    f.covering = ally.id
    facts.write(combat, "guard", f, ally, "interpose", line=f"{f.name} interposes: blows meant for {ally.name} land on them")   # (f810)
    tell(combat, f"{who(f)} {vb(f, 'plant', 'plants')} {'yourself' if f.side == 'player' else 'itself'} between {who(ally)} and whatever comes")


ORDERS = ("focus", "guard", "hold", "heal", "back")     # (f406) back: behind the player, in the back row, acting from there


def guards_of(combat: Combat, target: Fighter) -> list:
    """(f649) The allies told to guard this fighter, standing: the companion a guard order named, or the player when it named no one
    on the player's side."""
    side = {x.id for x in combat.player_side() if x is not combat.player}
    charge = lambda g: g.order_target if g.order_target in side and g.order_target != g.id else combat.player.id
    return [g for g in combat.allies() if g.order == "guard" and g.alive and g is not target and charge(g) == target.id]
GUARD_CHANCE = 0.4          # an enemy that would strike the one guarded (the player, or the ally named) strikes the guard instead this often


MENTOR = "maren"            # (f853) the mentor's fighter id (engine/mentor.py maren_fighter): her key in Combat.known_as


def floor_by(combat: Combat) -> str:
    """(f1056) Who catches a character's killing blow in this fight now, by their id, or '' for no one: its floor_holder, standing by it
    or still in it. One who is down catches no one, and one who leaves is its holder no more (leave)."""
    at = fighter_for(combat, combat.floor_holder)
    return combat.floor_holder if at is None or in_fight(combat, at) else ""


def holds_floor(combat: Combat, person: str) -> bool:
    """(f863) Whether this person (an NPC's id) holds the fight's floor now (floor_by)."""
    return bool(person) and floor_by(combat) == person


def fighter_for(combat: Combat, person: str, name: str = "") -> Fighter | None:
    """(f863) The fighter of this fight that a person of the world (an NPC's id and name) is: the ally made of them (events.recruit_allies'
    ally_npc_<id>, or the id itself, as the mentor's is), else the one bearing their name; None for one who is no fighter of it."""
    low = (name or "").lower()
    return (next((x for x in combat.fighters if x.id in (person, f"ally_npc_{person}")), None)
            or next((x for x in combat.fighters if low and x.name.lower() == low), None))


def fights_in(combat: Combat, person: str, name: str = "") -> bool:
    """(f863) Whether a person of the world is one of this fight's: a fighter of it (fighter_for), or one waiting to come in bears
    their name. Anyone else here stands by."""
    low = (name or "").lower()
    return fighter_for(combat, person, name) is not None or bool(low and any(x.name.lower() == low for x in [*combat.reserves, *combat.ally_reserves]))


def label_of(combat: Combat, by: str, ally: Fighter) -> str:
    """(f853) What the character behind the player fighter `by` knows this ally as (Combat.known_as); the ally's name when the fight
    holds nothing else for them."""
    return (combat.known_as.get(by) or {}).get(ally.id) or ally.name


def called(combat: Combat, by: str, ally: Fighter, short: bool = False, head: bool = False) -> str:
    """(f853) The ally as a line names them to the character behind `by`: the name (its first word when short) when that is what they
    know, else the look, its article lowered in the middle of a line and raised at its head."""
    label = label_of(combat, by, ally)
    if label == ally.name:
        return ally.name.split()[0] if short and ally.name else ally.name
    label = re.sub(r"^(The|An|A)\b", lambda m: m.group(1).lower(), label)
    return label[:1].upper() + label[1:] if head else label


def give_order(combat: Combat, ally: Fighter, kind: str, target_id: str = "", same_command: bool = False, by: str = "") -> str:
    """The player's one free order a turn to an ally. '' if given; else why not. (f383) The same allies told again this turn is a
    correction and replaces the order (a misread order could not be put right); another ally waits for the next turn. same_command: the
    rest of the party given one order together. (f853) by: the ordering character's fighter, whose knowing of the ally a refusal names."""
    if kind not in ORDERS:
        return "That is not an order they know."
    if not ally.alive or ally.fled or ally not in combat.fighters:
        return f"{called(combat, by, ally, head=True)} is not in the fight."
    if combat.order_round != combat.round:
        combat.ordered = []
    if combat.order_round == combat.round and combat.round and ally.id not in combat.ordered and not same_command:
        return "You have already given an order this turn."
    if kind == "heal" and not (ally.ally_role == "priest" or ally.can_heal):
        return f"{called(combat, by, ally, head=True)} has no healing to give."
    if kind in ("hold", "back") and ally.ally_role == "mentor":       # (f1057) nor let go of what she has held
        return f"{called(combat, by, ally, head=True)} is not about to stand back from that."
    if kind == "focus":
        t = next((e for e in combat.enemies() if e.id == target_id), None)
        if not t:
            return "There's no one there for them to attack."
        ally.order_target = t.id
    elif kind == "heal":
        ally.order_target = target_id if target_id == "self" or any(x.id == target_id for x in combat.allies()) else ""
    elif kind == "guard":                                # (f649) whom to guard: a companion named, else the player ("")
        ally.order_target = target_id if any(x.id == target_id and x is not ally for x in combat.allies()) else ""
    elif kind == "back":                                 # (f406) "get behind me": out of the press, into the back row
        from engine import battlefield as bf
        bf.release(combat, ally)
        bf.to_row(combat, ally, "back")
    ally.order = kind
    combat.order_round = combat.round
    issuer = combat.get(by) if by else next(iter(combat.player_fighters()), None)
    note_free_action(combat, issuer)
    if ally.id not in combat.ordered:
        combat.ordered.append(ally.id)
    return ""


@one_action
def ally_turn(combat: Combat, a: Fighter, rng: random.Random) -> None:
    from engine import combat_perks
    if not takes_turn(combat, a):
        return                                   # (f769) down or gone since the round's order was made: no turn
    if a.ally_role == "mentor" and combat.mentor_troll and not combat.mentor_struck:
        return                                   # she is in the scripted fight and acts only as the script says
    if not start_turn(a, combat, rng):
        a.counters.pop("cast_turn", None)
        return
    if a.summon_form:
        from engine import summons
        if summons.turn(combat, a, rng):
            return                                        # its form took the turn (a totem's pulse, a decoy, its time running out)
    if a.order == "hold":
        from engine import facts
        facts.write(combat, "turn_lost", a, None, "lost", why="holding", line=f"{a.name} holds back")      # (f810)
        tell(combat, f"{who(a)} {vb(a, 'hold', 'holds')} back, as told")
        return
    if a.flaw == "fair_weather" and not a.flaw_used and a.hp < a.max_hp * 0.5 and any(e.level >= combat.player.level for e in combat.enemies()):
        from engine import quirks
        F = quirks.Q["flaws"]["fair_weather"]
        if rng.randrange(100) < F["chance"]:
            a.flaw_used = True
            from engine import facts
            facts.write(combat, "turn_lost", a, None, "lost", why="fair_weather", line=f"{a.name} hangs back")      # (f810)
            tell(combat, F["line"].format(name=a.name.split()[0]))
            return
    from engine import techniques
    if a.order == "heal":
        whom = a if a.order_target == "self" else next((x for x in combat.allies() if x.id == a.order_target and x.alive), combat.player)
        hurt = whom if whom.alive and whom.hp < whom.max_hp else None          # (f406) "heal yourself", "heal Bryn": the one named
        kit_heal = techniques.healing(a.ally_role)
        if hurt and kit_heal:                                      # (f396) told to heal: their own heal, every turn they are told to
            m = techniques.spell(a, kit_heal)
            if m is not None:
                a.cooldowns.pop(m.id, None)                        # (f400) told to: every turn, for as long as their mana lasts
            if techniques.cast_heal(combat, a, kit_heal, hurt, rng):
                return
        if hurt and (a.ally_role == "priest" or a.can_heal):
            amount = hurt.max_hp * RULES["ally_heal"]["pct"] / 100 * 1.5
            n0 = combat.fact_seq
            amount, _ = combat_perks.mend(combat, a, hurt, amount)        # one path for every heal: withering and perks apply
            a.counters["healed_round"] = combat.round              # healing draws the eye
            from engine import facts
            facts.words(combat, n0, "heal", f"{a.name} heals {hurt.name} for {round(amount)}", {"kind": "heal", "by": a, "on": hurt, "result": "restored"}, on=hurt, first=True)   # (f817)
            tell(combat, f"{who(a)} {vb(a, 'tend', 'tends')} {who(hurt)}, and the wounds close")
            return
    if techniques.kit(a.ally_role) and a.order != "focus" and techniques.support(combat, a, rng):
        return                                                     # (f396) a heal, a blessing or a shield, on their own judgement
    if a.ally_role == "priest" and "heal" not in a.cooldowns and not techniques.healing(a.ally_role):
        hurt = [f for f in combat.player_side() if f.alive and f.hp < f.max_hp * RULES["ally_heal"]["below"]]
        if hurt:
            t = min(hurt, key=lambda f: f.hp / f.max_hp)
            amount = t.max_hp * RULES["ally_heal"]["pct"] / 100
            n0 = combat.fact_seq
            amount, _ = combat_perks.mend(combat, a, t, amount)        # one path for every heal: withering and perks apply
            a.counters["healed_round"] = combat.round              # healing draws the eye
            a.cooldowns["heal"] = RULES["ally_heal"]["cooldown"] + 1
            from engine import facts
            facts.words(combat, n0, "heal", f"{a.name} heals {t.name} for {round(amount)}", {"kind": "heal", "by": a, "on": t, "result": "restored"}, on=t, first=True)   # (f817)
            tell(combat, f"{who(a)} {vb(a, 'lay', 'lays')} hands on {who(t)}, and the wounds close a little")
            return
    enemies = combat.enemies()
    if enemies:
        ordered = next((e for e in enemies if e.id == a.order_target), None) if a.order == "focus" else None
        target = ordered or next((e for e in enemies if e.id == combat.focus), None) or min(enemies, key=lambda e: e.hp)
        from engine import battlefield as bf
        access = bf.attack_access(combat, a, target)
        if a.order == "back":                                      # (f406) told to keep behind the player: they go to no one
            near = [e for e in enemies if e.id in a.engaged_with] or [e for e in enemies if bf.attack_access(combat, a, e).ok
                                                                       and a.reach in ("ranged", "area")]
            if not near:
                from engine import facts
                facts.write(combat, "turn_lost", a, None, "lost", why="keeping_back", line=f"{a.name} keeps behind {combat.player.name}")  # (f810)
                tell(combat, f"{who(a)} {vb(a, 'keep', 'keeps')} behind {who(combat.player)}, as told")
                return
            target, access = near[0], bf.attack_access(combat, a, near[0])
        if not access.ok:
            reachable = next((e for e in enemies if bf.attack_access(combat, a, e).ok), None)
            if reachable is None and access.can_approach:
                n0 = combat.fact_seq
                step = bf.approach(combat, a, target)
                story = step or "closes in"
                approached(combat, a, target, n0, step, f"{a.name} {story}")    # (f817) the fact from the step itself, not its fallback words
                tell(combat, f"{who(a)} {story}")
                return
            target = reachable or target
        if a.reach not in ("ranged", "area") and a.zone_id == target.zone_id and a.order != "back":
            bf.engage(combat, a, target)
        inspire = mechanics(combat.player, combat).get("inspire", 0)
        if techniques.offence(combat, a, target, 1.0 + inspire / 100, rng):
            return                                                 # (f396) a technique of their own at the foe in reach
        apply_damage(combat, a, target, 1.0 + inspire / 100, "attacks", rng)


def _legendary(combat: Combat, rng: random.Random) -> None:
    if combat.player.alive and any(e.boss for e in combat.enemies()):
        from engine import bosses
        bosses.legendary(combat, rng)


def turn_in_round(combat: Combat, f: Fighter, rng: random.Random, had: set[str]) -> None:
    """A fighter's place in the round's order: its turn, unless it has had it this round (`had`, the ids that have, filled here).
    Whether it has a turn at all, enemy_turn and ally_turn ask (takes_turn)."""
    if f.id in had:
        return
    had.add(f.id)
    (ally_turn if f.side == "ally" else enemy_turn)(combat, f, rng)


def round_order(combat: Combat):
    """(f815) Who acts after the player fighters' turns, in order, each with its phase: the allies, the foes by speed, then those
    turned against their own side (against_own). Each phase's list is read when it is reached, as finish_round plays it; read
    without playing, the order as it stands."""
    from engine import battlefield as bf
    for a in combat.allies():
        yield a, "ally"
    for e in sorted(combat.enemies(), key=lambda x: -x.attrs.get("dexterity", 10)):
        yield e, "foe"
    for e in [f for f in combat.fighters if bf.turned(f)]:
        yield e, "against_own"


def covers_lapsing(combat: Combat, winder_id: str) -> tuple[str, ...]:
    """(f815) Who holds a cover now and has a turn before this fighter's this round: a guard lasts until its holder's own next
    turn (start_turn), so those covers are gone before its blow comes down unless their holders cover again."""
    before = []
    for x, _phase in round_order(combat):
        if x.id == winder_id:
            return tuple(i for i in before if (g := combat.get(i)) is not None and g.covering)
        before.append(x.id)
    return ()


def uncovered(combat: Combat, ids: tuple[str, ...]) -> Combat:
    """(f815) A copy of the fight with these fighters' covers gone, as they will be once their own turns begin."""
    c = copy.deepcopy(combat, {id(combat.facts): []})
    c.record = False
    for i in ids:
        g = c.get(i)
        if g is not None:
            g.covering = ""
    return c


def finish_round(combat: Combat, rng: random.Random) -> None:
    """Everyone except the player acts, then the round advances: the allies, the foes by speed, then the foes turned against their
    own side. One turn a fighter a round (turn_in_round), asked as each turn comes, so one turned in mid phase acts once."""
    if combat.duel and combat.over:
        combat.round += 1
        return
    mentor_strikes(combat, rng)
    _legendary(combat, rng)                    # a boss acts at the end of the player's turn
    had: set[str] = set()                      # (f769) who has had a turn this round, kept for this round only
    for x, phase in round_order(combat):       # (f815) the order the pane's Coming reads too
        if phase == "foe" and not (combat.player.alive and not (combat.duel and combat.over)):
            continue
        turn_in_round(combat, x, rng, had)     # the turned: Dread Regent, Dominate, fighting their old side
        if phase != "against_own":
            _legendary(combat, rng)
    mentor_script(combat, rng)
    bring_allies(combat)
    p = combat.player
    if p.alive and combat.reserves and combat.round >= combat.reinforce_from and combat.round % combat.reinforce_every == 0:
        muster(combat)
    for f in combat.fighters:
        if f.unconscious_round and (combat.round + 1 - f.unconscious_round) * RULES["round_seconds"] >= RULES["hunters_mercy"]["minutes"] * 60:
            wake(combat, f)
    if not p.alive:
        combat.set_over("defeat")
    elif won(combat):
        combat.set_over("victory")
    combat.round += 1


def player_ai(combat: Combat, rng: random.Random) -> None:
    """A sensible automatic player, used by the danger estimate and the balance simulator."""
    p = combat.player
    if not start_turn(p, combat, rng):
        p.counters.pop("cast_turn", None)
        return
    enemies = combat.enemies()
    from engine import battlefield as bf
    target = min(enemies, key=lambda e: (0 if bf.attack_access(combat, p, e).ok else 1,
                                         combat.battlefield.steps(p.zone_id, e.zone_id) if combat.battlefield else 0, e.hp))
    from engine import martial
    usable = [m for m in p.moves if m.effect == "damage" and not can_use(p, m, combat)
              and (not martial.ground_aim(m) or (martial.in_bowshot(combat, p, target.zone_id) and
                   all(hostile(p, f) for f in bf.standing(combat, target.zone_id))))]
    usable.sort(key=lambda m: -RULES["damage"]["multiplier"][m.tier])
    if usable and (in_reach(p, target, usable[0].reach) or usable[0].reach == "area"):
        act_ability(combat, p, usable[0], target, rng, zone=target.zone_id if martial.ground_aim(usable[0]) else "")
    else:
        act_attack(combat, p, target, rng)
    if won(combat):
        combat.set_over("victory")


def ensure_field(fight: Combat) -> None:
    """A fight that was built bare (a danger estimate, a tool, a practice bout) gets plain ground, so the same spatial law runs
    everywhere and an estimate can never disagree with the fight it estimates."""
    if fight.battlefield is None:
        from engine import battlefield_builder
        from engine import battlefield as bf
        fight.battlefield = battlefield_builder.duel_ground()
        bf.place_fighters(fight)


def turn_lost(combat: Combat, f: Fighter) -> str:
    """(f815) Why a turn whose start returned False is lost: charged (a charged spell was the turn), down (fallen, fled or gone), else
    what holds it (stunned, petrified, prone). The round's turn_lost fact and the pane's Ground read it."""
    if f.counters.get("cast_turn"):
        return "charged"
    if not takes_turn(combat, f):
        return "down"
    return next((s for s in ("stunned", "petrified") if s in f.statuses), "prone")


class TurnAhead(NamedTuple):
    """(f815) This fighter's turn as it will begin, its start played on a copy (turn_begun's). fight: the copy (None for a fighter not
    in it); lost: '' when a move follows, else why not (turn_lost's, over, not_in_fight); sure: False when the start drew from a die,
    whose draw the round's will not repeat (the fight's die is reseeded at each input); die: the copy's die where the start left it;
    played: False when no start was played (a movement on its own came first)."""
    fight: Combat | None
    lost: str
    sure: bool
    die: random.Random
    played: bool


def turn_ahead(combat: Combat, fid: str, rng: random.Random, again: bool = False) -> TurnAhead:
    """(f815) The fight as this fighter's turn will find it, its start played on a copy with the turn's own die (copied: the live
    die and the game's streams are as they were); what refuses a move before the round and what the pane's Ground reads."""
    held = streams.snapshot()
    try:
        c = copy.deepcopy(combat, {id(combat.facts): []})
        c.record = False
        die = copy.deepcopy(rng)                          # the turn's own die, its next rolls, drawn on the copy alone
        f = c.get(fid)
        if f is None:
            return TurnAhead(None, "not_in_fight", True, die, False)
        state = die.getstate()
        started = again or start_turn(f, c, die)
        after = streams.snapshot()[1:3]
        streams.restore(held)                             # a stream first made in the start comes back as made: it differs only if drawn
        sure = die.getstate() == state and streams.snapshot()[1:3] == after     # (f815) a draw at the start is the die's, not a promise
        if not started:
            return TurnAhead(c, turn_lost(c, f), sure, die, True)
        return TurnAhead(c, "over" if c.over else ("down" if not f.alive or f.fled else ""), sure, die, not again)
    finally:
        streams.restore(held)


def turn_begun(combat: Combat, fid: str, rng: random.Random, again: bool = False) -> Combat | None:
    """(f814) The fight as this fighter's turn will find it, its start played on a copy with the turn's own die; None if no move follows."""
    ahead = turn_ahead(combat, fid, rng, again)
    return ahead.fight if not ahead.lost else None


def tried(combat: Combat, fid: str, ask: str, toward: str, zone: str, rng: random.Random) -> Combat:
    """(f815) A copy of the fight with this fighter's ask played on it by the round's own function (engine/ways.py ASKS): a move
    (act_move: closer toward a foe, back, high_ground, a named zone), or a step, as the round plays one (ride_step, aimed as the
    round aims it: the foe named, else the closest), read with a guard after the step when it did not take the action.
    The live fight, its die and the game's streams are untouched."""
    from engine import battlefield as bf
    held = streams.snapshot()
    try:
        c = copy.deepcopy(combat, {id(combat.facts): []})
        c.record = True                                   # (f815) drawn as the round's own fight draws (it records its blows)
        die = copy.deepcopy(rng)
        f = c.get(fid)
        aim = c.get(toward) if toward else None
        aim = aim if aim is not None and any(e is aim for e in c.enemies()) else bf.closest(c, f, c.enemies())
        if ask in ("advance_step", "withdraw_step"):
            if not ride_step(c, f, ask.split("_")[0], aim, die):
                act_defend(c, f)                          # (f815) the step is the ask; a blow's outcome would be this copy's die
        else:
            act_move(c, f, "closer" if ask == "zone" else ask, aim, zone=zone if ask == "zone" else "")
        return c
    finally:
        streams.restore(held)


def simulate(combat: Combat, rng: random.Random, max_rounds: int = 60) -> Combat:
    c = copy.deepcopy(combat, {id(combat.facts): []})   # (f809) the copy writes no fact, so it takes none
    c.record = False                   # (f500) an estimate's copy keeps no breakdown of its blows: new_hit and new_heal return before any draw,
    ensure_field(c)                    # and the copy's effects are its own (a deep copy): nothing of the estimate reaches the live fight
    if not c.opened:
        opening(c, rng)
    while not c.over and c.round <= max_rounds:
        player_ai(c, rng)
        if not c.over:
            finish_round(c, rng)
    if not c.over:
        c.set_over("stalemate")
    return c


def danger(combat: Combat, runs: int = 80, seed: int = 0) -> tuple[str, float]:
    """Estimate the fight by simulating it. Returns (label, win rate)."""
    rng = random.Random(seed)                          # a scratch estimate's own die, never the fight's (the DICE fence names it)
    alone = combat.model_copy(update={"floor_holder": ""})       # (f1056) the odds are the character's own: nobody catches them
    wins = sum(simulate(alone, rng).over == "victory" for _ in range(runs))
    rate = wins / runs
    if rate >= 0.97:
        label = "trivial"
    elif rate >= 0.8:
        label = "favorable"
    elif rate >= 0.55:
        label = "even"
    elif rate >= 0.25:
        label = "dangerous"
    else:
        label = "deadly"
    return label, rate


def prebuff(combat: Combat, ids: list[str], rng: random.Random) -> list[str]:
    """A fight the player starts themselves: the combat buffs they chose (#prebuff) go up before the first blow - paid for in full,
    on cooldown as usual, and one round shorter for the time it took. Returns the notes for the player."""
    p, notes = combat.player, []
    for mid in ids or []:
        move = next((m for m in p.moves if m.id == mid and m.effect == "buff"), None)
        if move is None:
            continue
        why = can_use(p, move, combat)
        if why:
            notes.append(f"No time for {move.name}: {why}")
            continue
        _act_ability(combat, p, move, None, rng, None, False)
        b = p.buffs.get(move.id)
        if b:
            b["rounds"] = max(1, b["rounds"] - 1)
        notes.append(f"Before the first blow you cast {move.name}.")
    return notes


def can_surprise(f) -> bool:
    """Whether this fighter can be caught unaware at all: a boss never is."""
    return not f.boss and f.rank != "boss"


def surprise(combat: Combat) -> list:
    """The player got close unseen: every enemy that can be surprised is caught unaware. Returns those caught."""
    caught = [e for e in combat.enemies() if can_surprise(e)]
    for e in caught:
        _fx.put_raw(combat, e, "unaware", 1, why="surprise")
    return caught


def opening(combat: Combat, rng: random.Random) -> None:
    """Everything that happens as a fight begins: barriers, rallies, war cries, dread."""
    combat.opened = True
    p = combat.player
    for e in combat.enemies():
        if "unaware" in e.statuses and not can_surprise(e):      # a boss is never caught off its guard (f248)
            _fx.lose(combat, e, "unaware", "never_off_guard")
            tell(combat, f"{who(e)} was never off its guard")
    pm = mechanics(p, combat)
    if "barrier" in pm:
        p.shield += p.max_hp * pm["barrier"] / 100
        tell(combat, "a barrier shimmers into being around you (Barrier)")
    if "rally" in pm:
        for f in [p] + combat.allies():
            f.shield += p.max_hp * pm["rally"] / 100
        tell(combat, "your voice steels you" + (" and your companions" if combat.allies() else "") + " for what comes (Rally)")
    if any(e.boss for e in combat.enemies()):
        from engine import bosses
        bosses.intro(combat, rng)
    for e in combat.enemies():
        if "fearsome" in pm and e.level < p.level and not resist(p, e, ["charisma", "strength"], rng, combat):
            if add_status(combat, e, "frightened", 2, line=f"{e.name} quails before you (Fearsome)"):
                tell(combat, f"{who(e)} quails at the sight of you (Fearsome)")
        elif "battle_cry" in pm and rng.uniform(0, 100) < pm["battle_cry"]:
            if add_status(combat, e, "frightened", 2, line=f"{e.name} is shaken by your war cry"):
                tell(combat, f"your war cry rolls over {who(e)}, and it falters (Battle Cry)")

