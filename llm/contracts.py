"""Shapes the LLM is allowed to return. These are proposals, never state.

Set-level validators enforce the composition rules. Their error messages are
sent back to the model on retry, so they are written as instructions.
Per-request rules (reserved names, companion classes) arrive through the
validation context passed to llm.gateway.generate.
"""

import re
from typing import ClassVar, Literal

from pydantic import ConfigDict, BaseModel, Field, ValidationInfo, field_validator, model_validator, PrivateAttr
from pydantic.json_schema import SkipJsonSchema

from core.models import (
    COMPANION_TARGETS,
    NONCOMBAT_TARGETS,
    NONCOMBAT_TRIGGERS,
    POOL_TARGETS,
    Archetype,
    Effect,
    ModifierTarget,
    PowerTier,
    Reach,
    Trigger,
    UseContext,
)


def _ctx(info: ValidationInfo) -> dict:
    return info.context or {}


def _check_names(items, reserved: list[str], taken_by: str = "active abilities") -> None:
    names = [i.name.strip().lower() for i in items]
    dupes = sorted({n for n in names if names.count(n) > 1})
    if dupes:
        raise ValueError(f"names must be unique; repeated: {', '.join(dupes)}")
    taken = {r.strip().lower() for r in reserved}
    clashes = sorted(set(names) & taken)
    if clashes:
        raise ValueError(f"these names are already used by {taken_by}, choose different ones: {', '.join(clashes)}")


class ClassInterpretation(BaseModel):
    archetype: Archetype
    custom_class: str
    combat_identity: str
    themes: list[str]
    summary: str
    focus: Literal["combat", "balanced", "social"] = "balanced"
    constraints: list[str] = []
    uses_companions: bool = False      # relies on tamed, living creatures (companions)
    summoner: bool = False             # makes summons with magic - never companions
    families: list[str] = []
    primary_attributes: list[Literal["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]] = []
    casting_attribute: Literal["", "intelligence", "wisdom", "charisma"] = ""
    elements: list[Literal["fire", "cold", "lightning", "poison", "acid", "necrotic", "radiant", "nature"]] = []   # the concept's named magic, if any
    adapted: str = ""          # set when the concept needed something this world lacks: what was asked and what it was made into

    @model_validator(mode="after")
    def known_families(self):
        self.primary_attributes = list(dict.fromkeys(self.primary_attributes))[:3]
        import re as _re
        if _re.fullmatch(r"\W*(none|n/?a|nothing|no|null|nil|not applicable|not adapted|no adaptation|unchanged)?\W*", self.adapted.strip().lower()):
            self.adapted = ""                       # "none", 'none",  ', "n/a" or only stray punctuation: nothing was adapted, and it stays hidden
        from core.rules import FAMILIES
        unknown = [f for f in self.families if f not in FAMILIES]
        if unknown:
            raise ValueError(f"unknown families {', '.join(unknown)}; choose from: {', '.join(FAMILIES)}")
        if len(self.families) > 3:
            raise ValueError("choose at most 3 families")
        return self


class AskedInterpretation(ClassInterpretation):
    """The classification as the model is asked for it: families and primary attributes are required, so a structured answer cannot
    leave them out (a Paladin left unclassified gets no paladin magic, no healing and the wrong casting attribute)."""
    families: list[str] = Field(min_length=1, max_length=3)
    primary_attributes: list[Literal["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]] = Field(min_length=1, max_length=3)
    uses_companions: bool          # (f260) answered every time: a Lich King that commands the dead makes summons
    summoner: bool
    elements: list[Literal["fire", "cold", "lightning", "poison", "acid", "necrotic", "radiant", "nature"]]


class SummonProposal(BaseModel):
    """The model's part of a summon: what the summoned being is called and looks like. Its form, size and element are the engine's."""
    name: str
    description: str = ""


from engine.field import FUNCTIONS as _FIELD_FUNCTIONS  # noqa: E402
from engine import ability_traits as _AT  # noqa: E402

FieldUse = Literal[tuple([""] + list(_FIELD_FUNCTIONS))]    # what an ability does outside combat (data/rules/field.yaml)


class ActiveProposal(BaseModel):
    name: str
    description: str
    effect: Effect
    tier: PowerTier
    reach: Reach
    resource: Literal["stamina", "mana"]
    context: UseContext
    summons: SummonProposal | None = None
    summon_form: str = ""      # for a summon: the engine-planned form (data/rules/summons.yaml); the model never chooses it
    tags: list[str] = []
    rider: Literal[tuple([""] + list(_AT.RIDERS))] = ""
    shape: Literal[tuple([""] + list(_AT.SHAPES))] = ""
    buff: Literal[tuple([""] + list(_AT.BUFFS))] = ""
    movement: str = ""
    heal_form: str = ""        # for healing: the engine-planned form (data/rules/healing.yaml); the model never chooses it
    expressions: list[str] = []  # what its element does (data/rules/spellcraft.yaml), engine-planned; the model never chooses it
    power: float = 0           # engine-set numbers of its own (0 = its tier's); the model never chooses them
    cost_percent: float = 0
    cast_turns: int = 0
    martial_form: str = ""     # a technique's form, its flurry hits and its maneuver - engine-planned (data/rules/martial.yaml)
    hits: int = 0
    maneuver: str = ""
    spell_form: str = ""       # a mana damage spell's form (data/rules/spells.yaml forms), engine-planned
    rank: int = 0              # (f397) a spell's rank, engine-planned (0: the first, or the tier for anything that is not a spell)
    element: str = ""          # the engine-planned element (data/rules/elements.yaml); the model never chooses it
    buff_stat: Literal["", "armor", "ward", "both"] = ""
    command: Literal["", "focus", "guard", "press", "hold", "distract"] = ""
    field_use: FieldUse = ""
    channel: bool = False

    @model_validator(mode="after")
    def summon_shape(self):
        from engine import ability_traits as AT
        if self.effect == Effect.BUFF and not self.buff and not self.buff_stat and self.field_use:
            self.effect = Effect.UTILITY               # a buff with a world function and no combat buff is that world function (a blessing, a mount)
            self.context = UseContext.OUT_OF_COMBAT
        if self.effect == Effect.BUFF:
            self.buff_stat = ""                        # (f235) no buff has a stat; a missing buff is settled against the offer (ActiveSet)
            self.resource = type(self.resource)("mana")   # (f238) every buff is magic: it costs mana
            self.context = UseContext.COMBAT
            self.reach = Reach.SELF
        else:
            self.buff = self.buff_stat = ""
        if self.effect == Effect.COMMAND:
            self.command = self.command or "focus"
        else:
            self.command = ""
        if self.effect == Effect.SUMMON and self.summons is None and self.field_use:
            self.effect = Effect.UTILITY               # "call a phantom steed" is a world function, not a companion that fights
            self.context = UseContext.OUT_OF_COMBAT
        if self.effect not in (Effect.DAMAGE, Effect.CONTROL) or (self.rider and self.effect.value not in AT.RIDERS[self.rider]["applies"]):
            self.rider = ""
        if self.effect != Effect.DAMAGE or self.reach == Reach.AREA:
            self.shape = ""
        if self.effect == Effect.UTILITY:
            self.context = UseContext.OUT_OF_COMBAT   # a utility ability does nothing in a fight
        if self.effect in (Effect.HEALING, Effect.CRAFTING, Effect.SUMMON):
            self.field_use = ""
        elif self.effect == Effect.INFLUENCE and self.context != UseContext.COMBAT and not self.field_use:
            self.field_use = "influence"
        if self.context == UseContext.COMBAT:
            self.field_use = ""
        if self.effect == Effect.SUMMON and self.summons is None:
            raise ValueError(f"'{self.name}' is a summon ability and must include summons naming and describing what it makes")
        if self.effect != Effect.SUMMON:
            self.summons = None
        return self


class FieldAssignment(BaseModel):
    name: str
    function: FieldUse


class FieldAssignments(BaseModel):
    abilities: list[FieldAssignment]


class ActiveSet(BaseModel):
    skills: list[ActiveProposal] = Field(min_length=15, max_length=15)

    @model_validator(mode="after")
    def composition(self, info: ValidationInfo):
        ctx = _ctx(info)
        _check_names(self.skills, [])
        from engine import ability_traits as _T
        if not ctx.get("planned"):
            _T.repair_buffs(self.skills, (ctx.get("offers") or {}).get("buffs"))
        effects = [s.effect for s in self.skills]
        if ctx.get("summoner") and effects.count(Effect.SUMMON) < 1:
            raise ValueError("this class makes summons: include at least 1 summon ability")
        offered = ctx.get("offers")
        planned = bool(ctx.get("planned"))         # slot-based creation (f249): the engine's plan decided every trait - nothing is added or demanded
        if offered and not planned:
            from engine import ability_traits as AT
            for x in self.skills:                                  # a trait that was not on offer goes (the fill below replaces it)
                if x.rider and x.rider not in offered["riders"]:
                    x.rider = ""
                if x.shape and x.shape not in offered["shapes"]:
                    x.shape = ""
            AT.repair_shapes(self.skills, offered["shapes"])
            AT.dedupe_traits(self.skills)
            AT.fill_traits(self.skills, offered)
            for key, attr, label in (("riders", "rider", "rider"), ("shapes", "shape", "shape")):
                used = [getattr(x, attr) for x in self.skills if getattr(x, attr)]
                stray = [u for u in used if u not in offered[key]]
                if stray:
                    raise ValueError(f"{label} '{stray[0]}' was not on offer - use only: {', '.join(offered[key])}")
                need = min(AT.T["need"][key], len(offered[key]))
                if len(set(used)) < need:
                    raise ValueError(f"use at least {need} different {key} from those on offer ({', '.join(offered[key])}), "
                                     f"one per ability, on abilities they suit")
        if offered:
            from engine import ability_traits as AT
            cmds = [x.command for x in self.skills if x.effect == Effect.COMMAND]
            if len(set(cmds)) < len(cmds):
                raise ValueError("every command ability must use a different command from those on offer: " + ", ".join(offered.get("commands", [])))
            if any(c not in offered.get("commands", []) for c in cmds) and offered.get("commands"):
                raise ValueError("command abilities may only use: " + ", ".join(offered["commands"]))
            buffs = [x.buff for x in self.skills if x.effect == Effect.BUFF]
            if any(b not in offered["buffs"] for b in buffs):
                raise ValueError(f"buff abilities may only use: {', '.join(offered['buffs'])}")
            if offered["buffs"] and not buffs:
                raise ValueError(f"include at least {min(AT.T['need']['buffs'], len(offered['buffs']))} buff ability (effect buff) from those on offer")
            if len(buffs) > AT.T["max_buffs"]:
                raise ValueError(f"no more than {AT.T['max_buffs']} buff abilities")
            if not planned and sum(1 for x in self.skills if x.rider or x.shape) > AT.T["max_decorated"]:
                raise ValueError(f"at most {AT.T['max_decorated']} abilities may carry a rider or a shape - leave several plain")
        functions = (offered or {}).get("functions") if offered else None
        if functions:
            from engine import field
            field.repair(self.skills, functions)
        required = ctx.get("min_noncombat", 3)
        if functions:
            from engine import field
            field.fill(self.skills, functions, required)
        selfish = (Effect.HEALING, Effect.CRAFTING, Effect.SUMMON)
        usable_outside = sum(bool(s.context != UseContext.COMBAT and (s.effect in selfish or s.field_use)) for s in self.skills)
        if usable_outside < required:
            raise ValueError(f"only {usable_outside} abilities are usable outside combat; at least {required} must have context out_of_combat AND "
                             f"a field_use taken from the functions on offer, a different one for each (healing, crafting and summon abilities need none)"
                             + (f". Functions on offer: {', '.join(functions)}" if functions else ""))
        return self


class SlotText(BaseModel):
    slot: int
    name: str
    description: str
    summons: SummonProposal | None = None


def _slot_text_problems(skills, ctx) -> list[str]:
    """What is wrong with the model's names and descriptions for a set of planned slots (empty if nothing)."""
    slots = ctx.get("slots")
    if not slots:
        return []
    from engine import ability_slots as AS
    by_n = {s["n"]: s for s in slots}
    problems = []
    seen = [x.slot for x in skills]
    if sorted(seen) != sorted(by_n):
        raise ValueError(f"give exactly one entry for each number 1 to {len(by_n)}, each with its own slot number")
    for x in skills:
        s = by_n[x.slot]
        passive = s.get("type") == "passive"
        word = "passive trait" if passive else "ability"
        x.name, x.description = x.name.strip(), x.description.strip()
        if not x.name or not x.description:
            problems.append(f"{word} {x.slot} needs a name and a description")
            continue
        if x.name.lower().startswith("command:") or len(x.name) > 40:
            problems.append(f"{word} {x.slot}: the name must be a short evocative title, not '{x.name}'")
        if any(ch.isdigit() for ch in x.description):
            problems.append(f"{word} {x.slot}: no numbers in the description")
        if passive:
            continue
        if s["effect"] == "summon" and x.summons is None:
            problems.append(f"ability {x.slot} is a summon: name and describe what it makes in summons")
        if ctx.get("strict", True):
            why = AS.text_problem(s, x.name, x.description)
            if why:
                problems.append(why)
    try:
        _check_names(skills, ctx.get("reserved_names", []), "things they already know")
    except ValueError as e:
        problems.append(str(e))
    return problems


class SlotNames(BaseModel):
    """The model's part of slot-based creation: a name and a description for each of the 15 planned abilities."""
    skills: list[SlotText] = Field(min_length=15, max_length=15)

    @model_validator(mode="after")
    def composition(self, info: ValidationInfo):
        problems = _slot_text_problems(self.skills, _ctx(info))
        if problems:
            raise ValueError("; ".join(problems[:6]))
        return self

    def proposals(self, slots: list[dict]) -> list["ActiveProposal"]:
        by_n = {x.slot: x for x in self.skills}
        out = []
        for s in sorted(slots, key=lambda s: s["n"]):
            x = by_n[s["n"]]
            out.append(ActiveProposal(
                name=x.name, description=x.description, effect=s["effect"], tier=s["tier"], reach=s["reach"],
                resource=s["resource"], context=s["context"], summons=x.summons if s["effect"] == "summon" else None,
                rider=s["rider"], shape=s["shape"], buff=s["buff"], buff_stat=s["buff_stat"], command=s["command"],
                field_use=s["field_use"], channel=bool(s.get("channel")), movement=s.get("movement", ""),
                heal_form=s.get("heal_form", ""), element=s.get("element", ""), summon_form=s.get("summon_form", ""),
                expressions=list(s.get("expressions") or []), spell_form=s.get("spell_form", ""),
                power=s.get("power", 0), cost_percent=s.get("cost_percent", 0), cast_turns=s.get("cast_turns", 0),
                martial_form=s.get("martial_form", ""), hits=s.get("hits", 0), maneuver=s.get("maneuver", ""),
                rank=int(s.get("rank") or 0)))
        return out


class SpellRankName(BaseModel):
    """(f397) The name of a spell's new rank (scenes/spell_actions.py): a name of its own, grander than the rank below, with no numeral
    and no other game's naming; and how it looks when cast."""
    name: str
    description: str = ""

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        ctx = _ctx(info)
        self.name = " ".join((self.name or "").split()).strip(" .\"'")
        if not self.name or len(self.name) > 40 or len(self.name.split()) > 5:
            raise ValueError("name: a spell's name, two to four words")
        if re.search(r"(?:^|\s)[IVX]+$|\d", self.name):
            raise ValueError("name: no numeral - a name of its own")
        if re.search(r"\b(fira|firaga|firaja|blizzara|blizzaga|blizzaja|thundara|thundaga|thundaja|aerora|aeroga|watera|waterga|"
                     r"stonera|stonega|cura|curaga|curaja)\b", self.name, re.I):
            raise ValueError("name: not another game's spell names - a name of its own")
        if self.name.lower() in {t.lower() for t in ctx.get("taken") or []}:
            raise ValueError("name: that is already the name of one of their spells - a new one")
        self.description = " ".join((self.description or "").split())[:300]
        return self


class PassiveProposal(BaseModel):
    name: str
    description: str
    kind: Literal["stat", "mechanic"] = "stat"
    modifies: ModifierTarget | None = None
    trigger: Trigger | None = None
    mechanic: str = ""             # for kind mechanic: the id of one of the OFFERED MECHANICS (o1, o2, ...)
    tier: Literal["light", "moderate"]
    tags: list[str] = []

    @model_validator(mode="after")
    def shape(self):
        if self.kind == "stat" and self.mechanic and self.modifies is None:
            self.kind = "mechanic"
        if self.kind == "stat" and (self.modifies is None or self.trigger is None):
            raise ValueError(f"'{self.name}' is a stat passive and needs modifies and trigger")
        if self.kind == "mechanic" and not self.mechanic:
            raise ValueError(f"'{self.name}' is a mechanic passive and needs a mechanic id")
        return self


StatName = Literal["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]


class StatValues(BaseModel):
    strength: int
    dexterity: int
    constitution: int
    intelligence: int
    wisdom: int
    charisma: int


class PlayerTurn(BaseModel):
    """How the interpreter reads one thing the player typed. The engine decides what it means."""
    kind: Literal["answer", "question", "confirm", "decline", "other"]
    text: str = ""
    picks: list[int] = []
    stats: StatValues | None = None
    priorities: list[StatName] = []
    question: str = ""


class GoddessLine(BaseModel):
    speech: str

    @model_validator(mode="after")
    def not_as_before(self, info: ValidationInfo):
        """(f349) She has said things on earlier returns (the context's `said`): this line opens on none of their openings. Four of five
        deaths in one run began 'Again...'."""
        from engine import quirks
        if quirks.acts_in(self.speech):                       # (f848) a bracketed paragraph is read as what she does, never said
            raise ValueError(bracket_reason(GoddessLine))
        said = [s for s in (_ctx(info).get("said") or []) if s]
        if not said:
            return self
        def head(t: str) -> str:
            return " ".join(re.findall(r"[a-z']+", (t or "").lower())[:3])
        mine = head(self.speech)
        first = mine.split()[:1]
        if any(mine and mine == head(s) for s in said) or (first and first[0] in ("again", "so", "back") and any(head(s).split()[:1] == first for s in said)):
            raise ValueError("you have opened that way on an earlier return; she remembers every one, and this time begins elsewhere")
        return self


PLACEHOLDERS = {"", "none", "null", "n/a", "na", "nil", "nothing", "unknown", "undefined", "-", "--", "no one", "nobody"}
PART_PLACEHOLDERS = PLACEHOLDERS | {"empty", "blank"}   # (f545) a situation part's field the prompt says to "leave blank" is sometimes
                                                        # answered with the word; elsewhere "Empty." and "Blank." are things said


def blank_placeholders(*fields: str, words: set = PLACEHOLDERS):
    """A before-validator: a model that fills an optional text field with 'none', 'n/a' or 'null' means it left it empty."""
    def clean(cls, data):
        if isinstance(data, dict):
            data = dict(data)
            for f in fields:
                v = data.get(f)
                if isinstance(v, str) and v.strip().strip(".\"'").lower() in words:
                    data[f] = ""
        return data
    return model_validator(mode="before")(classmethod(clean))


def promise_field():
    """(f493) A before-validator for they_promised: a contract that does not ask for it keeps none (the field is out of its schema, so
    only a stub or a hand-made answer can carry one); one that asks keeps what came back only as a promise in a few words
    (engine/brief.py promise_kept), never the model's note to itself."""
    def clean(cls, data):
        if isinstance(data, dict) and "they_promised" in data:
            data = dict(data)
            asked = getattr(cls, "ASKS_PROMISE", False)
            data["they_promised"] = __import__("engine.brief", fromlist=["promise_kept"]).promise_kept(data["they_promised"]) if asked else ""
        return data
    return model_validator(mode="before")(classmethod(clean))


def note_field():
    """(f808) A before-validator for journal_note: a contract that does not ask for it (reply_contract, no note due) keeps none, as
    promise_field keeps no promise it did not ask for; the reply stands."""
    def clean(cls, data):
        if isinstance(data, dict) and "journal_note" in data and not getattr(cls, "ASKS_NOTE", True):
            data = dict(data)
            data["journal_note"] = ""
        return data
    return model_validator(mode="before")(classmethod(clean))


_PROMISE_CHARS = int(((__import__("engine.brief", fromlist=["rules"]).rules().get("promise") or {}).get("max_chars")) or 120)   # (f493) brief.yaml


def as_lists(*fields: str):
    """A before-validator: a list field given as one string, or as null, is read as a list of that string, or an empty list."""
    def clean(cls, data):
        if isinstance(data, dict):
            data = dict(data)
            for f in fields:
                v = data.get(f)
                if v is None and f in data:
                    data[f] = []
                elif isinstance(v, str):
                    data[f] = [] if v.strip().strip(".\"'").lower() in PLACEHOLDERS or not v.strip() else [v]
                elif isinstance(v, list):
                    data[f] = [str(x) for x in v if x is not None]
        return data
    return model_validator(mode="before")(classmethod(clean))


from engine.actions import KINDS as _ACTION_KINDS, QUARRY_ACTIONS, QUARRY_STOPS  # noqa: E402

class ActionIntent(BaseModel):
    """How the interpreter reads one free-form player input in the world."""
    kind: Literal[_ACTION_KINDS]                        # every kind the game has (engine/actions.py), declared once there
    destination: str = ""
    target: str = ""
    speech: str = ""
    seek: str = ""
    ware: str = ""
    ability: str = ""
    item: str = ""
    count: int = 1
    mark: str = ""
    checks: list[str] = []



    force: bool = False         # they put hands on someone: grab, shove, pin, strike (not a fight; a fight is attack)

    wait_minutes: int = 0
    wait_until: Literal["", "before dawn", "dawn", "morning", "midday", "afternoon", "evening", "night", "deep night"] = ""
    summary: str = ""
    _deed_key: tuple[int, int] | None = PrivateAttr(default=None)  # (c175) Preserve identity across preparation and retries.
    _named: str | None = PrivateAttr(default=None)      # (f824) the target as read, before the game filled any in: the law's victim
    _read_item: str | None = PrivateAttr(default=None)  # (f878) the item as read, before a repair rewrote it: a sale's simple test
    _read_at: str | None = PrivateAttr(default="")      # (c103) a later talk's starting place, None once bound at its destination

    _blank = blank_placeholders("destination", "target", "seek", "ware", "ability", "item", "mark")



class ObjectVerdict(BaseModel):
    """Whether a person or place plausibly holds something the player went looking for, and what exactly it is."""
    plausible: bool
    name: str = ""
    description: str = ""
    worth: Literal["trinket", "ordinary", "valuable", "priceless"] = "ordinary"
    reason: str = ""
    locked: bool = False       # the thing is kept behind a lock (a strongbox, a back room)
    behind: str = ""           # what is locked: "the back room", "a strongbox" (also set for a key: what it opens)
    is_key: bool = False       # the thing the player wants is the key to `behind`


class Clarify(BaseModel):
    """(f321) When a line cannot be read, the world asks one short question in character instead of a system note. speaker is the id of
    someone present (the one being spoken to, when there is one), or 'narrator' for a beat with nobody addressing the player."""
    speaker: str = "narrator"
    line: str = ""

    _blank = blank_placeholders("line")

    @model_validator(mode="after")
    def in_the_world(self):
        """(f422) The question is asked in the world, never in the game's words: 'end the current quest' reached the page."""
        from engine import mentor
        low = (self.line or "").lower()
        hit = sorted(set(re.findall(r"[a-z]+", low)) & (mentor.BANNED_WORDS | {"quest", "action", "command", "input", "intent"}))
        if hit or re.search(r"(current|active) (quest|task|contract)", low):
            raise ValueError(f"ask it as someone in the world would, in plain words: no '{(hit or ['quest'])[0]}'")
        return self


class Need(BaseModel):
    """(f395) Something the world must hold for an attempt, that it does not hold yet: a part of the place, a person, a thing, a way."""
    kind: Literal["feature", "person", "thing", "way"] = "feature"
    name: str = ""
    what: str = ""
    where: str = ""
    role: str = ""


class Stakes(BaseModel):
    check: str = ""
    hard: Literal["", "easy", "fair", "hard"] = ""


class ActStakes(Stakes):
    """(f613) The act's ruling may say an attempt is beyond anyone with what they have; the engine makes that a no."""
    hard: Literal["", "easy", "fair", "hard", "beyond"] = ""


class Change(BaseModel):
    """(f395) What an attempt, if it works, makes different about a part of the place: its name (empty: where the player stands), and
    what it becomes (features.yaml becomes)."""
    part: str = ""
    becomes: str = ""


class Ruling(BaseModel):
    """(f395) The dungeon master's ruling on one thing the player tries (engine/ruling.py; GOAL.md). sense: yes (it makes sense here and
    they can simply do it), cost (it makes sense, at a cost: time, effort, a check, a risk), no (it does not make sense in this world, or
    for this character). needs: what the world must hold for it that it does not hold yet. requires: what it needs beyond the ordinary,
    from CAPABILITIES, whether or not the player has it (the game checks). For a no, answer: what happens instead, in the world."""
    sense: Literal["yes", "cost", "no"]
    why: str = ""
    needs: list[Need] = []
    requires: list[str] = []
    stakes: Stakes = Stakes()
    changes: list[Change] = []
    answer: str = ""
    instead: list[str] = []

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        ctx = _ctx(info)
        caps = ctx.get("capabilities") or []
        self.requires = [r.strip().lower() for r in self.requires if r and r.strip()]
        checks = ctx.get("checks") or []
        moved = [r for r in self.requires if r in checks and r not in caps]
        if moved:                                  # (f421) a check named where a capability goes is the check: moved, not sent back
            self.stakes.check = self.stakes.check or moved[0]
            self.requires = [r for r in self.requires if r not in moved]
        wrong = [r for r in self.requires if caps and r not in caps]
        if wrong:
            raise ValueError(f"requires lists only names from CAPABILITIES ({', '.join(caps)}), not {', '.join(wrong)}")
        if self.sense == "no" and not self.answer.strip():
            raise ValueError("a no needs `answer`: what happens instead, in the world, as the player would see it")     # (f421) no length
        if len(self.needs) > 2:
            raise ValueError("at most two needs: only what the attempt cannot happen without")
        if any(not n.name.strip() for n in self.needs):
            raise ValueError("every need has a short name ('the high ledge', 'the hermit')")
        if self.stakes.check and ctx.get("checks") and self.stakes.check not in ctx["checks"]:
            self.stakes.check = ""
        roles = ctx.get("roles") or []
        for n in self.needs:
            if n.kind == "person" and roles and n.role not in roles:
                n.role = ""
        self.instead = [i for i in self.instead if i and i.strip()][:2]
        becomes = ctx.get("becomes") or []
        for ch in self.changes:
            ch.becomes = (ch.becomes or "").strip().lower()
        wrong = [ch.becomes for ch in self.changes if becomes and ch.becomes not in becomes]
        if wrong:
            raise ValueError(f"changes: becomes is one of BECOMES ({', '.join(becomes)}), not {', '.join(wrong)}")
        if len(self.changes) > 2:
            raise ValueError("at most two changes: only what lasts")
        if self.sense == "no":
            self.changes = []
        return self


class PlayerLine(BaseModel):
    """(f368) What the night bot types next (tools/nightbot.py): one line as a player would type it, from the scene, the goal and what
    the game just said. The names the goal turns on (must_name in the context: a place, a person, a creature) must be in it, or the
    game would read the line as something else."""
    line: str = ""

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        self.line = " ".join(self.line.split())
        if not self.line:
            raise ValueError("write the one line the player types")
        if len(self.line) > 240 or len(self.line.split()) > 45:
            raise ValueError("one or two short sentences: under 240 characters")
        low = self.line.lower()
        if low.startswith(("the player", "you ", "the game", "as the player", "narrator")):
            raise ValueError("write it in the first person, as the player types it: 'I ...', or the words they say")
        for name in _ctx(info).get("must_name") or []:
            if name and name.lower() not in low:
                raise ValueError(f"the line must name {name}")
        return self


class AuditMeaning(BaseModel):
    """One plain sentence: what the player wants to do."""
    meaning: str


class AuditVerdict(BaseModel):
    """Whether a described plan does what the player meant."""
    matches: bool
    reason: str = ""


class CampIntent(BaseModel):
    """What the player means to do near an enemy camp they have not yet fought."""
    kind: Literal["scout", "sneak", "ambush", "bluff", "scare", "charge", "shadow", "await_rest", "close_in", "withdraw", "none"]
    movement: Literal["", "hold", "closer", "away"] = ""
    attention: Literal["", "layout", "activity", "speech", "rest"] = ""
    target: str = ""
    method: list[Literal["cover", "darkness", "distraction", "patience", "disguise"]] = []
    summary: str = ""


class PartyIntent(BaseModel):
    """What the player means to do about hiring or directing adventurers who travel with them."""
    kind: Literal["list", "hire", "promote", "dismiss", "hold", "with", "status", "none"]
    target: str = ""
    summary: str = ""


class ActionPlan(BaseModel):
    """All actions the player requests, in order, including any the engine will leave undone."""
    actions: list[ActionIntent]
    _dropped: list = PrivateAttr(default_factory=list)
    _kept_input: str = PrivateAttr(default="")

    def distinct_actions(self, player_line=""):
        seen, kept = set(), []
        for a in self.actions:                      # (f386) One address to the party counts once.
            key = " ".join(re.sub(r"[^a-z0-9 ]+", " ", (a.speech or "").lower()).split()) if a.kind == "talk" else ""
            if getattr(a, "utterance", None):
                key = ""  # (c125) Distinct sourced utterances are validated against their own occurrence.
            target = a.target or ""
            if target.startswith(("hire:", "companion:")) or target == "maren":
                source = " ".join(re.sub(r"[^a-z0-9 ]+", " ", player_line.lower()).split())
                if key and source.count(key) < 2:
                    target = "party"
            address = (key, target)
            if key and address in seen:
                continue
            seen.add(address)
            kept.append(a)
        return kept

    @model_validator(mode="after")
    def limit_actions(self, info: ValidationInfo):
        from engine import candidates
        if not self.actions:
            raise ValueError("give at least one action")
        limit = candidates.I["actions_per_line"]
        actions = self.distinct_actions(_ctx(info).get("player_line") or "")
        self.actions, self._dropped = actions[:limit], actions[limit:] + self._dropped
        if self._dropped and (raw := _ctx(info).get("player_line")):
            self._kept_input = self.prefix_before_overflow(raw)
        return self

    @property
    def dropped(self) -> list:
        return list(self._dropped)


    @property
    def dropped_words(self) -> list[str]:
        return [getattr(step, "source", "").strip() or step.summary.strip() or step.kind for step in self._dropped]

    def prefix_before_overflow(self, raw: str) -> str:
        """(c159) Ground the excluded suffix before any rule parses a duration, price or target from the input."""
        # (c159) A sourced reader can locate the boundary even when the player uses no punctuation.
        sources = [getattr(step, "source", "").strip() for step in self.actions]
        if all(sources):
            kept = r"\s*".join(map(re.escape, sources))
            withheld = r"\s*".join(map(re.escape, self.dropped_words))
            if full := re.fullmatch(rf"\s*({kept})\s*{withheld}\s*", raw):
                return full[1]
        prefix = raw.rstrip()
        for words in reversed(self.dropped_words):
            clause = words.strip().rstrip(".,;:!?")
            suffix = re.search(r"(?<!\w)" + re.escape(clause) + r"[.,;:!?\s]*\Z", prefix, re.I) if clause else None
            if suffix:
                before = prefix[:suffix.start()]
                edge = re.search(r"(?P<stop>[.,;:!?\n])\s*(?:(?:and then|and|then)\s+)?(?:I\s+)?\Z"
                                 r"|\s+(?:and then|and|then)\s+(?:I\s+)?\Z", before, re.I)
                if edge:
                    prefix = before[:edge.start()].rstrip() + (edge["stop"] or "")
                    continue
                if re.match(r"(?:and|then)\b|[.,;:!?]", clause, re.I) and before.strip():
                    prefix = before.rstrip()
                    continue
            raise ValueError("Copy each action beyond the limit verbatim into its summary, including the words that introduce it and all qualifications.")
        return prefix.strip()

    @property
    def kept_input(self) -> str:
        return self._kept_input


class EncounterStep(ActionIntent):
    approach: Literal["", "shadow", "await_rest", "close_in", "draw_closer", "withdraw", "inspect_quarry", "from_cover", "need_sight"] = ""


_OBSERVING_KINDS = ("observe_the_group_from_here", "follow_the_groups_tracks", "shadow_the_group")
_ENCOUNTER_KINDS = tuple(kind for kind in QUARRY_ACTIONS if kind not in _OBSERVING_KINDS)
_OTHER_WORLD_KINDS = tuple(kind for kind in _ACTION_KINDS if kind != "wait")
_QUARRY_STOPS = tuple(QUARRY_STOPS)


class QuarrySubject(BaseModel):
    summary: str
    subject: Literal["current_quarry"]


class OtherSubject(BaseModel):
    summary: str
    subject: Literal["wider_world"]


class QuarryWatch(ActionIntent, QuarrySubject):
    summary: str
    kind: Literal[_OBSERVING_KINDS]
    stop: Literal[_QUARRY_STOPS]


class QuarryAction(ActionIntent, QuarrySubject):
    summary: str
    kind: Literal[_ENCOUNTER_KINDS]


class OtherWorldAction(ActionIntent, OtherSubject):
    summary: str
    kind: Literal[_OTHER_WORLD_KINDS]


class IndependentWait(ActionIntent, OtherSubject):
    summary: str
    kind: Literal["wait"]
    purpose: Literal["deliberately_pass_time", "hold_position_during_another_deed"]


class EncounterPlan(ActionPlan):
    actions: list[QuarryWatch | QuarryAction | IndependentWait | OtherWorldAction]


class MomentDoing(BaseModel):
    who: str                        # a role present ("innkeeper"), or "everyone"
    doing: str                      # a short phrase with no subject: "pulling ale as fast as the mugs come back"


def _like_seen(line: str, seen: list[str]) -> str:
    """A past moment this line is too like, by meaning when the helper model is there (config.SIM_RESTATE), else by a shared run of
    five words; or ''."""
    seen = [s for s in seen if s and s.strip()]
    if not seen:
        return ""
    import config
    from llm import embed
    sims = embed.whole(line, seen)
    if sims is not None:
        best = max(range(len(sims)), key=lambda i: sims[i]) if sims else None
        return seen[best] if best is not None and sims[best] >= config.SIM_RESTATE else ""
    from engine import banter
    mine = banter.grams(line, 5)
    for old in seen:
        if mine & banter.grams(old, 5):
            return old
    return ""


class MomentProposal(BaseModel):
    """(f348) A moment as the model writes it (engine/moments.py): the engine has set the shape, the place, the people and whether
    anyone comes with it; the model makes it particular, and never like one this playthrough has seen (the context's `seen`)."""
    title: str
    line: str
    doings: list[MomentDoing] = []
    visitor_epithet: str = ""
    visitor_look: str = ""
    visitor_doing: str = ""
    mishap: str = ""
    memory: str

    _blank = blank_placeholders("visitor_epithet", "visitor_look", "visitor_doing", "mishap")

    @model_validator(mode="after")
    def particular(self, info: ValidationInfo):
        ctx = _ctx(info)
        if not 1 <= len(self.title.split()) <= 8:
            raise ValueError("title: two to six words, the way the town will name it")
        if not self.line.strip() or len(self.line.split()) > 70:
            raise ValueError("line: one or two sentences, under about sixty words")
        if not self.memory.strip():
            raise ValueError("memory: one line the town will keep of it")
        if re.search(r"\d", self.title + self.line + self.memory):
            raise ValueError("no figures: say it in words, or leave the number out")
        from scenes.voice import STALE
        low = self.line.lower()
        worn = next((s for s in STALE if s in low), "")
        if worn:
            raise ValueError(f"'{worn}' is a stock phrase: say what is actually there")
        roles = set(ctx.get("roles") or []) | {"everyone"}
        labels = {str(k).lower(): v for k, v in (ctx.get("labels") or {}).items()}          # how each is known -> their role
        for d in self.doings:
            w = d.who.strip().lower().replace(" ", "_")
            if w not in roles:
                plain = re.sub(r"^(the|a|an)[ _]", "", w).replace("_", " ")
                found = next((role for lab, role in labels.items() if re.sub(r"^(the|a|an) ", "", lab) == plain), "")
                if not found and plain:                                                 # 'herbalist' for 'the wiry herbalist': the one it can mean
                    near = [role for lab, role in labels.items() if lab.endswith(" " + plain) or plain in lab.split()]
                    found = near[0] if len(near) == 1 else ""
                if not found:
                    raise ValueError(f"doings.who '{d.who}' is nobody here: one of {', '.join(sorted(roles))}")
                w = found
            d.who = w
            if not d.doing.strip() or len(d.doing.split()) > 14:
                raise ValueError("a doing is a short phrase, under fourteen words")
            if re.match(r"^(he|she|they|the|a|an|i|we|you)\b", d.doing.strip(), re.I):
                raise ValueError("a doing has no subject: 'pulling ale as fast as the mugs come back', not 'the innkeeper pulls ale'")
        if ctx.get("visitor"):
            if not (self.visitor_epithet.strip() and self.visitor_look.strip() and self.visitor_doing.strip()):
                raise ValueError("the visitor needs an epithet, a look and a doing")
            if len(self.visitor_epithet.split()) > 5:
                raise ValueError("visitor_epithet: two to four words, how the player would name them before learning their name")
        elif self.visitor_epithet.strip() or self.visitor_look.strip() or self.visitor_doing.strip():
            raise ValueError("no visitor comes with this: leave visitor_epithet, visitor_look and visitor_doing empty")
        if ctx.get("mishap") and not self.mishap.strip():
            raise ValueError("say how the player is caught in it as they come in (mishap)")
        if self.title.strip().lower() in {t.strip().lower() for t in ctx.get("titles") or []}:
            raise ValueError(f"'{self.title}' has been seen in this game already: something new")
        hit = _like_seen(self.line, list(ctx.get("seen") or []))
        if hit:
            raise ValueError(f"too like a moment this game has seen already ('{hit[:80]}'): something new, of a different kind")
        from engine import truth
        for text in (self.title, self.line, self.memory, self.visitor_look, self.visitor_doing, self.mishap):
            run = truth.coined(text, ctx.get("given", ""), ctx.get("known", frozenset()))
            if run:
                raise ValueError(f"'{run}' is no one and nowhere you were given: name only the people and places given, and describe anyone else without a name")
        return self


class ResidentProposal(BaseModel):
    slot: int
    name: str
    epithet: str
    description: str
    activity: str = ""              # (f348) ignored: the engine decides what they are doing (engine/doings.py)


class ResidentSet(BaseModel):
    residents: list[ResidentProposal]

    @model_validator(mode="after")
    def composition(self, info: ValidationInfo):
        ctx = _ctx(info)
        slots = ctx.get("slots", len(self.residents))
        if sorted(r.slot for r in self.residents) != list(range(1, slots + 1)):
            raise ValueError(f"give exactly one resident for each slot from 1 to {slots}")
        _check_names(self.residents, ctx.get("taken_names", []), "other people in this world")
        return self


class MentorReply(BaseModel):
    REPLY: ClassVar[bool] = True         # (f644) someone's spoken answer to the player: when it cannot be written, a reply did not come
    speech: str
    gesture: str = ""
    moves_on: bool = False          # the player was saying they are ready to go on or get moving, not asking or telling her something

    _blank = blank_placeholders("gesture")

    def spoken(self):
        return [("", self.speech)]

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        from engine import banter, quirks
        self.speech = " ".join(self.speech.split())
        if not self.speech or len(self.speech) > 900:
            raise ValueError("answer in one to four short sentences")
        hit = banter.repeats(self.speech, _ctx(info).get("recent", []))
        if hit:
            raise ValueError(f"you have said something very like '{hit}' lately: say it differently, or say something else")
        self.gesture = quirks.keep_gesture(self.gesture, _ctx(info).get("gesture_state", {}), "Maren Holt")
        return self


def misaddressed(speech: str, others: list[str], said: str = "") -> str:
    """(f385) Someone else here spoken to by name in a reply meant for the player ('..., Salith.' or 'Salith, ...'), when the player's
    own words did not bring them up: the model has mixed up who it is talking to. The other's full name, or ''."""
    for o in others:
        first = (o or "").split()[0] if (o or "").split() else ""
        if len(first) < 3 or re.search(rf"\b{re.escape(first)}\b", said or "", re.I):
            continue
        f = re.escape(first)
        if re.search(rf"(^|[.!?]\s+){f}\s*,|,\s*{f}\s*(?:[.!?]|$)", speech or ""):
            return o
    return ""


class CompanionReply(BaseModel):
    """A hired adventurer answering the player: what they say, what they do, and anything from this exchange worth keeping."""
    REPLY: ClassVar[bool] = True
    speech: str = ""
    gesture: str = ""
    remember: str = ""
    impression: str = ""
    they_promised: str = ""             # (f488, G4) a promise the one who hired them made in this exchange, in a few words; else empty

    _blank = blank_placeholders("speech", "gesture", "remember", "impression", "they_promised")

    def spoken(self):
        return [("", self.speech)] if self.speech else []

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        from engine import banter
        self.speech = " ".join(self.speech.split()).strip('"\u201c\u201d')
        self.gesture = " ".join(self.gesture.split())
        quiet = bool(_ctx(info).get("silent_ok"))           # hit hard enough that silence is an answer (engine/severity.py)
        if re.fullmatch(r"[(\[]?\s*(silence|silent|says nothing|nothing|no (verbal )?(response|reply|answer))\s*[)\]]?\.?", self.speech, re.I) or \
                (self.speech and not re.search(r"[A-Za-z]", self.speech)):
            self.speech = ""
        if not self.speech and not self.gesture and not quiet:
            raise ValueError("give speech, or a gesture if they say nothing")
        if "*" in self.speech or '"' in self.speech:
            raise ValueError("speech is plain words: no asterisks or quotation marks")
        from engine import quirks
        member = _ctx(info).get("member") or {}
        if self.speech:
            _no_tics(self.speech, (member.get("said") or [""])[-1])          # (f349) no opener twice running, one trailing-off at most
        st = _ctx(info).get("gesture_state", {})
        kept = quirks.keep_gesture(self.gesture, dict(st, gesture_now=True) if (quiet and not self.speech) else st, member.get("name", ""))
        if self.gesture and not kept and not self.speech and not quiet:
            raise ValueError("say something: that gesture was just made, or cannot be shown now")
        self.gesture = kept
        if len(self.remember.split()) > 30:
            raise ValueError("remember is one short sentence")
        if len(self.impression.split()) > 25:
            raise ValueError("impression is one short line")
        ctx = _ctx(info)
        hit = banter.repeats(self.speech, ctx.get("recent", []))
        if hit:
            raise ValueError(f"you have said something very like '{hit}' lately: say it differently, or say something else")
        hit = banter.echoes(self.speech, ctx.get("heard", []))          # (f382) another companion just said it
        if hit:
            raise ValueError(f"someone else has just said '{hit}': answer in your own words")
        held = banter.holding_talk(self.speech, ctx.get("said") or "")
        if held:                                                         # (f386) "I have my staff gripped tight", five turns running
            raise ValueError(f"you tell what you are holding ('{held}'): nobody asked. Say something else; a gesture may show it if it matters")
        wrong = misaddressed(self.speech, ctx.get("others") or [], ctx.get("said") or "")
        if wrong:                                                        # (f385) "He isn't looking for company, Salith." to Bumbo
            raise ValueError(f"you are answering {ctx.get('player') or 'the player'}; {wrong} is someone else here. Do not call the player "
                             f"{wrong.split()[0]}: use their name, {ctx.get('player') or 'the player'}, or none")
        if ctx.get("member"):
            from engine import quirks, voices
            why = quirks.voice_check(ctx["member"], self.speech, ctx.get("player", ""), ctx.get("recent", [])) or \
                ("" if ctx.get("kit") is False else voices.check_member(ctx["member"], self.speech))     # (f350) their kit; let go on the relaxed pass
            if why:
                raise ValueError(why)
        from engine import worn as _worn
        lean = _worn.leaned_on(self.speech, list(ctx.get("worn") or [])) if len(self.speech.split()) >= 12 else []
        if len(lean) >= 2:                                               # (f582) checked as well as shown, as a townsperson's is
            raise ValueError(f"'{lean[0]}' and '{lean[1]}' are words everyone here has worn out lately; find other words")
        why = answers_first(self.speech, ctx.get("answer_to"))
        if why:
            raise ValueError(why)
        retell = ctx.get("retell")
        if retell:
            why = retells(self.speech, retell)
            if why:
                raise ValueError(why)
        else:
            for w in ctx.get("must", []):
                if w.lower() not in self.speech.lower():
                    raise ValueError(f"keep the word '{w}': it is the same thing being told")
        return self


def _first_sentence(text: str) -> str:
    import re
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return parts[0] if parts else text


def answers_first(speech: str, answer_to: dict | None) -> str:
    """When the player has told them something that matters: the reply's opening must be about that, closer in meaning to what the player
    said than to anything else in the scene (the weather, the place, the fight). Judged by the helper model; without it, not judged."""
    if not answer_to or not speech:
        return ""
    from llm import embed
    import config
    scene = [s for s in answer_to.get("scene", []) if s]
    near = embed.whole(answer_to["said"], scene) if scene else []
    if near is None:
        return ""
    scene = [s for s, v in zip(scene, near) if v < config.SIM_RELEVANT]      # a scene line about the same thing the player said is not 'elsewhere'
    sims = embed.whole(_first_sentence(speech), [answer_to["said"]] + scene)
    if not sims or not scene:
        return ""
    if max(sims[1:]) - sims[0] > config.SIM_ANSWER_MARGIN:
        return "the player just told you something that matters to them: your first words answer that, before anything about where you are"
    return ""


def retells(speech: str, retell: dict) -> str:
    """A secret retold must be that secret, in their own words: closer in meaning to it than to anything else of theirs (their other secret,
    their details). Judged by the helper model; without it, by its rarest words (must, in the context)."""
    from llm import embed
    others = [o for o in retell.get("others", []) if o and o != retell["text"]]
    sims = embed.whole(speech, [retell["text"]] + others)
    if sims is None:
        from engine import quirks
        for w in quirks.must_words(retell["text"]):
            if w.lower() not in speech.lower():
                return f"keep the word '{w}': it is the same thing being told"
        return ""
    import config
    if (others and sims[0] < max(sims[1:])) or (not others and sims[0] < config.SIM_RELEVANT):
        return "tell the thing you decided to tell, in your own words: " + retell["text"]
    return ""


def _no_acted_quote(paragraphs: list[str], contract) -> None:
    """(f848) A paragraph wholly a quotation is said under Maren's name; one whose words are all in brackets would be read as a deed."""
    from engine import quirks
    for p in paragraphs:
        m = re.fullmatch(r'["\u201c](.+)["\u201d]', (p or "").strip())
        if m and quirks.acts_in(m.group(1)):
            raise ValueError(bracket_reason(contract))


class MentorLines(BaseModel):
    lines: list[str]
    reply: str = ""

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        from engine import mentor
        self.lines = [" ".join(x.split()) for x in self.lines]
        self.reply = " ".join(self.reply.split())
        _no_acted_quote(self.lines + [self.reply], MentorLines)
        ctx = _ctx(info)
        if ctx.get("source") is not None:
            why = mentor.check_voice(ctx["source"], self.lines)
            if why:
                raise ValueError(why)
        if ctx.get("want_reply"):
            why = mentor.check_reply(self.reply)
            if why:
                raise ValueError(why)
        return self


class MentorSpeech(BaseModel):
    paragraphs: list[str]

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        from engine import mentor
        self.paragraphs = [" ".join(x.split()) for x in self.paragraphs if x and x.strip()]
        _no_acted_quote(self.paragraphs, MentorSpeech)
        why = mentor.check_speech(self.paragraphs, _ctx(info))
        if why:
            raise ValueError(why)
        return self


class NPCProfile(BaseModel):
    personality: str
    voice: str = ""                 # (f350) unused now: how they talk is the engine's voice kit
    concern: str
    motive: str = ""


class GiftProposal(BaseModel):
    name: str
    description: str = ""
    kind: Literal["key", "quest"] = "key"
    for_whom: str = ""

    _blank = blank_placeholders("name", "description", "for_whom")


class BarterWorkDecision(BaseModel):
    willing: bool


class WorkOffer(BaseModel):
    task: str
    pay: int = 0            # copper
    minutes: int = 60

    _blank = blank_placeholders("task")


class QuestOffer(BaseModel):
    kind: Literal["hunt", "gather", "deliver"]
    what: str                 # the creature to hunt, or the thing to bring
    count: int = 1
    to: str = ""              # for deliver: who it goes to (a name or role)
    item: str = ""            # for deliver: what is carried

    _blank = blank_placeholders("what", "to", "item")


def _not_said_again(speech: str, info: ValidationInfo) -> None:
    """(f347) A townsperson does not say the same thing twice. The context's `recent` holds their last few replies (less any drawn by the
    same question, which may fairly get much the same answer); a reply that means what one of them meant is sent back. By meaning when the
    helper model is there (engine/banter.repeats), else by a shared run of words. A reply of a few words ('Aye.') is let be."""
    recent = _ctx(info).get("recent") or []
    if not recent or len((speech or "").split()) < 5:
        return
    from engine import banter
    hit = banter.repeats(speech, list(recent))
    if hit:
        raise ValueError(f"you have said something very like '{hit}' lately; say something new, or say less")


_OPENERS = ("well", "oh", "ah", "aye", "hm", "hmm", "hmph", "right", "now", "look", "see", "ha", "heh", "so", "listen", "mm", "mhm", "eh", "huh")


def opener_of(speech: str) -> str:
    """(f349) The stock word a line opens on ('Well, ...', 'Well now, ...', 'Oh. ...', 'Aye, ...'), or '' when it opens on its matter. A
    plain yes or no is an answer, not a tic."""
    low = re.sub(r"^[\s\"\u201c']+", "", (speech or "").lower())
    m = re.match(r"([a-z]+)\b[\s,.!?;:-]", low + " ")
    return m.group(1) if m and m.group(1) in _OPENERS else ""


def _no_tics(speech: str, last: str = "") -> None:
    """(f349) A speaker does not open two lines running on the same stock word, and trails off at most once in a line: the five-hour run
    had one mouth in five opening 'Well...' twice running, and a reply in four with the dots doing the work the words should. `last` is
    the line they said before this one."""
    if (speech or "").count("...") + (speech or "").count("\u2026") >= 2:
        raise ValueError("at most one trailing-off in a reply: say the rest in words, or end the sentence")
    o = opener_of(speech)
    if o and last and opener_of(last) == o:
        raise ValueError(f"you opened your last line on '{o.capitalize()}' too; open this one on what you have to say")


NO_WORDS = re.compile(r"\W*(?:none|n/?a|nothing|silence|no reply|no answer|\.\.\.)?\W*", re.I)      # (f422) speech that says nothing


def _clean_note(note: str) -> str:
    """(f299) A journal note is the player's line about this person. One written in the speaker's own voice ("I must...") or carrying
    stray instructions ("[THE GAME HAS DECIDED...]") is dropped: the plain line from what is known stands until a good one comes."""
    n = " ".join((note or "").split())
    return "" if "[" in n or "]" in n or re.search(r"\b(I|I'm|I've|I'll|my|me|myself)\b", n) else n


SPEECH_IS_WORDS = "say something: speech is the words they say aloud; for an answer with no words, put what they do in gesture"
BRACKETED = "speech is only the words said aloud, with no paragraph wholly in brackets"     # (f848) the page reads one as a deed


def bracket_reason(contract) -> str:
    """(f848) Why words said aloud were sent back for a paragraph wholly in brackets, naming a gesture field only where the contract has one."""
    schema = contract.model_json_schema()
    fields = set(schema.get("properties") or {}) | {k for d in (schema.get("$defs") or {}).values() for k in (d.get("properties") or {})}
    return f"{BRACKETED}: what they do goes in gesture" if "gesture" in fields else BRACKETED


def _speech_checks(speech: str, gesture: str, info: ValidationInfo, work=None) -> None:
    """What a townsperson says aloud, checked: for a whole reply (NPCReply) and (f726) for the words alone (NPCSpeech)."""
    if NO_WORDS.fullmatch(speech or "") and not (gesture or "").strip():                      # (f422) "None." was printed under their name
        raise ValueError(SPEECH_IS_WORDS)
    if "*" in speech or "_" in speech:
        raise ValueError("plain speech only: no asterisks, underscores or markdown in what is said")
    context = _ctx(info)
    if "wage_minute" in context:
        from engine import wages
        wages.check_speech(speech, context["wage_minute"], work.task if work else context.get("wage_task", ""))
    _no_tics(speech, _ctx(info).get("last") or "")
    from engine import voices
    why = voices.check(_ctx(info).get("kit") or {}, speech)                                  # (f350) their own way of talking
    if why:
        raise ValueError(why)
    hit = voices.house_hit(speech, _ctx(info).get("house") or ())
    if hit:
        raise ValueError(f"'{hit}' is how everyone in this town has been talking lately; say it your own way")
    from engine import worn as _worn
    lean = _worn.leaned_on(speech, list(_ctx(info).get("worn") or [])) if len(speech.split()) >= 12 else []
    if len(lean) >= 2:                                                                       # (f349) the worn words are heard, not only told
        raise ValueError(f"'{lean[0]}' and '{lean[1]}' are words everyone here has worn out lately; find other words")
    _not_said_again(speech, info)


class NPCAnswer(BaseModel):
    """(f487) What one reply means for one of the characters spoken to: their own trust, the name they gave, what to remember of them,
    what they promised, the note, the work or the request or the thing offered to them."""
    to: str = ""
    trust_change: int = 0
    learned_name: str = ""
    remember: str = ""
    they_promised: SkipJsonSchema[str] = ""        # (f493) asked for only in NPCAnswerPromised: here no field the server lets the model fill
    journal_note: str = ""
    offers_work: WorkOffer | None = None
    offers_quest: QuestOffer | None = None
    gives: GiftProposal | None = None

    _blank = blank_placeholders("learned_name", "remember", "they_promised", "journal_note")
    _promise = promise_field()


class NPCAnswerPromised(NPCAnswer):
    """(f493) A block that may say what was promised: asked for only when what was said may promise something (engine/brief.py promised)."""
    model_config = ConfigDict(title="NPCAnswer")
    ASKS_PROMISE: ClassVar[bool] = True
    they_promised: str = Field("", json_schema_extra={"maxLength": _PROMISE_CHARS})


# (f1021) What an exchange leaves, in the words measured live (npc/prompts.py LEAVES_ASK): only the last of AFTER keeps anything.
AFTER = ("nothing new", "only talked of, not settled", "something is now so")
LEFT_KINDS = ("they told you something about themselves or the world", "they promised you something", "they threatened you",
              "you promised them something", "you agreed to keep or do something for them", "you let them use something here")
WHO_OWES = ("nobody", "they", "you")
_ALWAYS_WRITTEN = ("speech", "intent", "reveals", "trust_change", "told_own_name", "learned_player_name", "remember", "journal_note", "they_promised")


class NPCReply(BaseModel):
    REPLY: ClassVar[bool] = True
    speech: str
    gesture: str = ""
    intent: Literal["small_talk", "share", "withhold", "lie", "bargain", "help", "refuse", "threaten", "leave"]
    reveals: list[str] = []
    trust_change: int = 0
    told_own_name: bool = False
    learned_player_name: str = ""
    remember: str = ""
    gives: GiftProposal | None = None
    offers_work: WorkOffer | None = None
    offers_quest: QuestOffer | None = None
    journal_note: str = ""
    they_promised: SkipJsonSchema[str] = ""     # (f486, G4) a promise the one in front of you made you; (f493) asked for only in NPCReplyPromised
    after: SkipJsonSchema[str] = ""             # (f1021) one of AFTER, asked for only by _leaving; a prose field by its name (hygiene.yaml), of fixed words
    kind: SkipJsonSchema[str] = ""              # with the last of AFTER alone: one of LEFT_KINDS,
    what: SkipJsonSchema[str] = ""              # the sentence of it,
    who_owes: SkipJsonSchema[str] = ""          # and one of WHO_OWES

    _blank = blank_placeholders("gesture", "remember", "learned_player_name", "journal_note", "they_promised")
    _promise = promise_field()
    _note = note_field()

    def spoken(self):
        return [("", self.speech)]

    @model_validator(mode="after")
    def what_it_leaves(self):
        """(f1021) Anything short of the whole keeps nothing, and the reply stands: a talk's reply is the page."""
        if not (getattr(self, "ASKS_LEAVES", False) and self.after == AFTER[-1] and self.kind in LEFT_KINDS and self.who_owes in WHO_OWES):
            self.after = self.kind = self.what = self.who_owes = ""
        return self

    def answers(self, to: str = "") -> list[NPCAnswer]:
        """(f487) The one block of a reply to one character, for the one commit path (npc/life.py apply_answer). (f1021) A reply that says
        what the exchange leaves carries no promise beside it: the standing fact is its record (engine/said.py)."""
        made = NPCAnswerPromised if getattr(self, "ASKS_PROMISE", False) else NPCAnswer        # (f493) a promise asked for is carried
        return [made(to=to, trust_change=self.trust_change, learned_name=self.learned_player_name, remember=self.remember,
                          they_promised="" if getattr(self, "ASKS_LEAVES", False) else self.they_promised, journal_note=self.journal_note,
                          offers_work=self.offers_work, offers_quest=self.offers_quest, gives=self.gives)]

    @model_validator(mode="after")
    def clean_note(self):
        self.journal_note = _clean_note(self.journal_note)
        return self

    @model_validator(mode="after")
    def said_again(self, info: ValidationInfo):
        _speech_checks(self.speech, self.gesture, info, self.offers_work)
        return self


class NPCSpeech(BaseModel):
    """(f726) What a townsperson says, the decision made (npc/life.py speak; docs/design/28_phase4_plan.md A4): the words and a
    gesture, nothing else. What the reply means is the decision's (engine/reply.py). Its speech is held to the checks a reply's
    is."""
    REPLY: ClassVar[bool] = True
    speech: str
    gesture: str = ""

    _blank = blank_placeholders("gesture")

    def spoken(self):
        return [("", self.speech)]

    @model_validator(mode="after")
    def said_again(self, info: ValidationInfo):
        _speech_checks(self.speech, self.gesture, info)
        return self


def says_name(text: str, name: str) -> bool:
    """(f850) Whether words give this name: its first word, as a word, case not counting (the gateway's name check, and a remark's)."""
    first = (str(name or "").split() or [""])[0]
    return bool(first) and bool(re.search(rf"(?<![A-Za-z]){re.escape(first)}(?![A-Za-z])", str(text or ""), re.I))


class NPCRemark(BaseModel):
    """(f850) What a person present says of what has just happened (scenes/world.py remark): the words and a gesture, held to the
    checks a reply's speech is. No reply to a line typed (SPEAKS, not REPLY), and nothing in it is read by the engine."""
    SPEAKS: ClassVar[bool] = True
    speech: str
    gesture: str = ""

    _blank = blank_placeholders("gesture")

    def spoken(self):
        return [("", self.speech)]

    @model_validator(mode="after")
    def said_again(self, info: ValidationInfo):
        _speech_checks(self.speech, self.gesture, info)
        return self


_PARTING_STOP = {"you", "then", "the", "a", "and", "to", "of", "your", "on", "in", "now", "well", "right", "good", "day", "go", "be", "it", "that",
                 "with", "for", "there", "out", "off", "all", "so", "do", "my", "me", "i"}


def _parting_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z']+", (text or "").lower()) if w not in _PARTING_STOP and len(w) > 2}


def parting_like(speech: str, heard: list[str]) -> str:
    """(f347) A parting heard lately in this town that this one is the same as: two content words shared, or all of this one's inside
    it ('Safe travels.' after 'Safe travels, friend.'). The ordinary repeat guard skips lines this short, and the chorus was across people."""
    mine = _parting_words(speech)
    if not mine:
        return ""
    for old in heard:
        theirs = _parting_words(old)
        if theirs and (len(mine & theirs) >= 2 or mine <= theirs):
            return old
    return ""


class Parting(BaseModel):
    """(f347) One short line said by the person the player is leaving, in answer to a goodbye. No frame follows it. The context's
    `heard` holds the partings said lately by anyone in this town: a chorus of 'safe travels' across people is sent back."""
    REPLY: ClassVar[bool] = True
    speech: str
    gesture: str = ""

    _blank = blank_placeholders("gesture")

    def spoken(self):
        return [("", self.speech)]

    @model_validator(mode="after")
    def short_and_new(self, info: ValidationInfo):
        if not self.speech.strip():
            raise ValueError("say something, even a word")
        if "*" in self.speech or "_" in self.speech:
            raise ValueError("plain speech only: no asterisks, underscores or markdown in what is said")
        _not_said_again(self.speech, info)
        hit = parting_like(self.speech, list(_ctx(info).get("heard") or []))
        if hit:
            raise ValueError(f"someone here said much the same when the player left lately ('{hit}'): part your own way, in other words, or with only a nod")
        return self


class Narration(BaseModel):
    PLAIN: ClassVar[str] = "text"                   # (f793) its one prose field, for a plain answer (data/rules/prose.yaml)
    text: str


class TradeGesture(BaseModel):
    verb: str
    continuation: str = Field(description="Only the words after that verb. Use an empty string if the verb stands alone.")

    def phrase(self):
        return (self.verb + " " + self.continuation).strip()


class TradePassage(BaseModel):
    """Two independently publishable pieces of a narration about public trade terms."""
    text: str
    gesture: TradeGesture | None = None


class OutcomeReading(BaseModel):
    """What another reading of the proposed page establishes before publication."""
    sequence: list[Literal["purchase", "bid", "quote", "unsettled", "work_offer", "work_done", "unknown"]]
    covers_every_fact: bool
    invented_or_reversed: bool
    gesture_safe: bool


class StartingKit(BaseModel):
    """The model picks from lists the engine provides; the engine builds the actual items."""
    weapon: str = ""
    companion: str = ""
    companion_name: str = ""

    @model_validator(mode="after")
    def from_lists(self, info: ValidationInfo):
        ctx = _ctx(info)
        if ctx.get("weapons") and self.weapon not in ctx["weapons"]:
            raise ValueError("weapon must be one of the ids listed under WEAPON OPTIONS")
        if ctx.get("needs_companion"):
            if self.companion not in ctx.get("companions", []):
                raise ValueError("companion must be one of the ids listed under COMPANION OPTIONS")
            if not self.companion_name.strip():
                raise ValueError("give the companion a name")
            self.weapon = ""                                       # (f389) the companion is asked for alone; the weapon on its own
        elif self.weapon not in ctx.get("weapons", []):
            raise ValueError("weapon must be one of the ids listed under WEAPON OPTIONS")
        return self


class CombatIntent(BaseModel):
    kind: Literal["attack", "ability", "item", "move", "defend", "interpose", "flee", "tame", "talk", "other"]
    approach: Literal["", "intimidate", "persuade", "deceive"] = ""      # for talk
    target: str = ""
    ability: str = ""
    item: str = ""
    move: Literal["", "closer", "back", "high_ground"] = ""
    step: Literal["", "advance", "withdraw"] = ""     # movement that rides along with another action ("fall back and shoot")
    movement: str = ""        # a movement ability (its id) used on the way, alongside the action (engine/movement.py)
    buff_for: str = ""        # a buff or heal ability's recipient: "" or "self" (the player), or one id from ALLIES (single-target)
    summary: str = ""


def fight_intent_contract(zones: list[str] | None = None, *, quarry: bool = False, mercy: bool = False):
    from pydantic import create_model
    fields = {}
    if zones is not None:
        fields["zone"] = (Literal[("", *zones)], "")
    if mercy:
        fields["seek"] = (Literal["", "bearing", "mercy", "lethal"], "")
    elif quarry:
        fields["seek"] = (Literal["", "bearing"], "")
    return create_model("CombatIntent", __base__=CombatIntent, **fields) if fields else CombatIntent


class LootName(BaseModel):
    name: str
    description: str


class AccessoryName(BaseModel):
    """A ring or amulet named from the story around it. power_name names its power, if it has one."""
    name: str
    title: str = ""
    lore: str
    power_name: str = ""

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        ctx = _ctx(info)
        if self.name.strip().lower() in {t.lower() for t in ctx.get("taken", [])}:
            raise ValueError(f"the name '{self.name}' already belongs to another item; choose a new one")
        if ctx.get("need_title") and not self.title.strip():
            raise ValueError("give the item a title")
        if ctx.get("need_power") and not self.power_name.strip():
            raise ValueError("name the power: two to four words, lore-appropriate, no numbers")
        return self


class LegendaryName(BaseModel):
    name: str
    title: str
    lore: str

    @model_validator(mode="after")
    def unique(self, info: ValidationInfo):
        taken = {t.lower() for t in _ctx(info).get("taken", [])}
        if self.name.strip().lower() in taken:
            raise ValueError(f"the name '{self.name}' already belongs to another legendary item; choose a new one")
        if not self.title.strip():
            raise ValueError("give the item a title")
        return self


_BACK_TO_WORK = re.compile(r"\b(returns?|returning|turns? back|turning back|goes back|going back|gets? back|getting back|resum\w*|"
                           r"picks? up (?:the|his|her|their) \w+ again|back to (?:his|her|their|the) (?:work|task|tasks|ledger|net|nets|forge|anvil|"
                           r"whetstone|pot|stew|polishing|sharpening|sweeping|mending|counter|parchment|bench)|"
                           r"continues? (?:his|her|their) (?:work|sharpening|polishing|sweeping|mending|scrubbing))\b", re.I)


class DialogueFrame(BaseModel):
    """Narration around one line of NPC speech. The speech itself is printed by the engine, unchanged. (f347) Two things the model
    will not hold to when merely told: the frame never shows the character going back to what they were doing, and it never opens on
    another person's name (the context's `speaker` are the speaker's names; `others`, everyone else present)."""
    before: str = ""
    after: str = ""

    @model_validator(mode="after")
    def about_them_and_not_their_work(self, info: ValidationInfo):
        m = _BACK_TO_WORK.search(self.after or "")
        if m:
            raise ValueError(f"after shows them going back to what they were doing ('{m.group(0)}'): end on what the words changed, "
                             "or leave after empty")
        for field in (self.before, self.after):                     # (f384) 'BEFORE: ALREADY SHOWN THIS VISIT' was printed as the frame
            caps = re.search(r"\b[A-Z]{3,}(?:\s+[A-Z]{2,}){1,}\b", field or "")
            if caps:
                raise ValueError(f"'{caps.group(0)}' is a heading of the request, not prose: write what is seen, or leave it empty")
        ctx = _ctx(info)
        mine = {str(s).split()[0].lower() for s in ctx.get("speaker", ()) if str(s).strip()}
        theirs = {str(o).split()[0].lower(): str(o) for o in ctx.get("others", ()) if str(o).strip()}
        for field in (self.before, self.after):
            first = (field or "").strip().split(" ")[0].strip(",.;:'\"").lower()
            first = re.sub(r"['’]s$", "", first)
            if first in theirs and first not in mine and first not in ("the", "a", "an"):
                who = ctx.get("speaker", ["the speaker"])[0]
                raise ValueError(f"the frame is about {who}, but it opens on {theirs[first]}: write it about {who}, by name or as they are known")
        said = re.findall(r"[a-z']+", str(ctx.get("speech") or "").lower())       # (f422) the words are printed between the parts, once
        if len(said) >= 4:
            runs = {" ".join(said[i:i + 4]) for i in range(len(said) - 3)}
            for field in (self.before, self.after):
                mine_ = re.findall(r"[a-z']+", (field or "").lower())
                if any(" ".join(mine_[i:i + 4]) in runs for i in range(len(mine_) - 3)):
                    raise ValueError("the frame repeats the words said; they are printed between before and after: never quote or retell them")
        return self


class MechanicChoice(BaseModel):
    option_id: str = Field(description="The id of one of the OFFERED MECHANICS, like o4")
    name: str
    description: str
    tier: Literal["light", "moderate"]


class MechanicSet(BaseModel):
    """Step one of passives: choose and theme mechanics from the offered list."""
    passives: list[MechanicChoice]

    @model_validator(mode="after")
    def valid(self, info: ValidationInfo):
        ctx = _ctx(info)
        offered: dict[str, str] = ctx.get("offered", {})          # option id -> mechanic id
        by_mechanic = {}
        for oid, mid in offered.items():
            by_mechanic.setdefault(mid, oid)
        for p in self.passives:
            raw = p.option_id.strip().lower()
            if raw in offered:
                p.option_id = raw
            elif raw.replace(" ", "_") in by_mechanic:
                p.option_id = by_mechanic[raw.replace(" ", "_")]
            elif raw.isdigit() and f"o{raw}" in offered:
                p.option_id = f"o{raw}"
        bad = sorted({p.option_id for p in self.passives if p.option_id not in offered})
        if bad:
            raise ValueError(f"option_id must be one of {', '.join(offered)}; these are not: {', '.join(bad)}")
        need = ctx.get("count", 8)
        if len(self.passives) != need:
            raise ValueError(f"choose exactly {need} offered mechanics, not {len(self.passives)}")
        ids = [p.option_id for p in self.passives]
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        if dupes:
            raise ValueError(f"each offered mechanic may be chosen only once: {', '.join(dupes)}")
        _check_names(self.passives, ctx.get("reserved_names", []))
        world = set(ctx.get("world_options", []))
        need_world = ctx.get("min_world", 0)
        if need_world and sum(i in world for i in ids) < need_world:
            raise ValueError(f"choose at least {need_world} of the offered mechanics marked world")
        companion = set(ctx.get("companion_options", []))
        need_companion = ctx.get("min_companion", 0)
        if need_companion and sum(i in companion for i in ids) < need_companion:
            raise ValueError(f"choose at least {need_companion} of the offered mechanics marked (companions)")
        return self


class StatPassive(BaseModel):
    name: str
    description: str
    modifies: ModifierTarget
    trigger: Trigger
    tier: Literal["light", "moderate"]


class StatPassiveSet(BaseModel):
    """Step two of passives: steady stat edges."""
    passives: list[StatPassive]

    @model_validator(mode="after")
    def valid(self, info: ValidationInfo):
        ctx = _ctx(info)
        ps = self.passives
        need = ctx.get("count", 7)
        if len(ps) != need:
            raise ValueError(f"write exactly {need} stat passives, not {len(ps)}")
        _check_names(ps, ctx.get("reserved_names", []), "other abilities and passives")
        banned = set(ctx.get("unavailable", []))
        used_banned = sorted({p.modifies.value for p in ps if p.modifies.value in banned}
                             | {p.trigger.value for p in ps if p.trigger.value in banned})
        if used_banned:
            raise ValueError(f"not available for this class, replace them: {', '.join(used_banned)}")
        if sum(p.modifies in POOL_TARGETS for p in ps) > 1:
            raise ValueError("at most 1 passive may modify max_health, max_stamina or max_mana")
        always_on = sum(p.trigger == Trigger.ALWAYS or p.modifies in POOL_TARGETS for p in ps)
        max_always = ctx.get("max_always", 3)
        if always_on > max_always:
            raise ValueError(f"{always_on} passives use trigger always; at most {max_always} may - give the rest a "
                             "fitting condition such as in_conversation, out_of_combat or in_settlements")
        required = ctx.get("min_noncombat", 0)
        noncombat = sum(p.modifies in NONCOMBAT_TARGETS or p.trigger in NONCOMBAT_TRIGGERS for p in ps)
        if noncombat < required:
            raise ValueError(f"only {noncombat} matter outside combat; at least {required} must. Change one or more of "
                             "the others to modify insight, persuasion, intimidation, deception, stealth, lore or "
                             "performance, or use trigger in_conversation, in_settlements, in_wilderness or out_of_combat")
        companion_needed = ctx.get("min_companion", 0)
        if companion_needed:
            companion = sum(p.modifies in COMPANION_TARGETS or p.trigger == Trigger.WITH_COMPANION_PRESENT for p in ps)
            if companion < companion_needed:
                raise ValueError(f"at least {companion_needed} must modify companion_damage or companion_durability, "
                                 "or use trigger with_companion_present")
        return self


class LessonWant(BaseModel):
    """What a player's request for a lesson is after, read by a small model call (the engine has a word list as a fallback)."""
    kind: Literal["active", "passive", "either"] = "either"
    effect: str = ""            # damage, control, defense, mobility, healing, buff, utility, influence, summon or crafting
    stat: str = ""              # a passive stat the request names (stealth, perception, ...)
    element: Literal["", "fire", "cold", "lightning", "poison", "acid", "necrotic", "radiant", "nature"] = ""   # the element the request names


class LessonNames(BaseModel):
    """The model's part of a lesson: a name and a description for each planned lesson (ability or passive trait)."""
    skills: list[SlotText] = Field(min_length=1, max_length=6)

    @model_validator(mode="after")
    def composition(self, info: ValidationInfo):
        problems = _slot_text_problems(self.skills, _ctx(info))
        if problems:
            raise ValueError("; ".join(problems[:6]))
        return self


# ---------- the pulse: the world moving on its own ----------

class WorldEffect(BaseModel):
    """One mechanical change the engine knows how to make. Unknown references are dropped by the engine."""
    kind: Literal["relation", "mood", "move", "leave", "arrive", "trait", "prices", "danger", "closed", "mark",
                  "loot", "fact", "lead", "spawn", "camp", "seal"]
    npc: str = ""          # a person id from PEOPLE
    other: str = ""        # relation: the other person's id
    place: str = ""        # a place id from PLACES
    text: str = ""         # mood / leave reason / mark / fact text / closed reason
    value: int = 0         # relation change, prices or danger percent
    days: int = 0          # how long a temporary effect lasts
    role: str = ""         # arrive: the role of whoever arrives
    add: str = ""          # trait: trait id to add
    remove: str = ""       # trait: trait id to remove
    groups: list[str] = []  # fact: who knows it
    creature: str = ""     # spawn: a creature id from CREATURES that now haunts the place
    boss: bool = False     # spawn: one dangerous named creature (true) or a few ordinary ones (false)


# ---------- (f542) the parts of a situation: typed, proposed by the model, checked part by part by the engine (engine/situations.py) ----------
# The closed lists are data/rules/situations.yaml's, held equal to these Literals both ways at startup (engine/data_check.py), so the
# grammar refuses any word outside them. No part is prose a player reads: a label is a few words for the engine's own record.

class PartPerson(BaseModel):
    """Someone with a part in the situation: an existing person by their id from PEOPLE, or a role from ROLES for one the engine will
    find in the town or make and name. Never the player."""
    who: str
    stake: Literal["gains", "harmed", "can_fix", "blocks", "knows"]
    want: Literal["coin", "road_open", "goods_moved", "safety", "believed", "left_alone", "rid_of_rival"]
    condition: Literal["", "paid", "protected", "given", "trusted", "told"] = ""   # what they need before helping; "" helps freely
    holds: str = ""        # a good's id from GOODS they hold, if any
    label: str = ""        # a few words on their part
    _blank = blank_placeholders("condition", "holds", "label", words=PART_PLACEHOLDERS)


class PartResource(BaseModel):
    """A good the trouble turns on: its id from GOODS, who holds it (a person's `who` from the parts, or none) and how it stands; (f545)
    for a wanted good, who wants it."""
    good: str
    state: Literal["scarce", "stranded", "wanted"]
    holder: str = ""
    wanted_by: str = ""
    label: str = ""
    _blank = blank_placeholders("holder", "wanted_by", "label", words=PART_PLACEHOLDERS)


class PartTie(BaseModel):
    """How two people of the parts stand to each other, each by their `who`."""
    a: str
    b: str
    tie: Literal["rival", "owes", "kin", "employs", "fears"]


class PartCondition(BaseModel):
    """What the situation lays on a place (an id from PLACES) or a road (an id from ROADS); (f546) and who or what imposes it and could
    lift it: one of the people's `who` (by_kind person), or a few plain words for a group of people, a creature, a mechanism or nature."""
    on: str
    kind: Literal["closed", "danger", "prices", "mark"]
    label: str = ""
    by: str = ""
    by_kind: Literal["", "person", "group", "creature", "mechanism", "nature"] = ""
    _blank = blank_placeholders("label", "by", words=PART_PLACEHOLDERS)


class PartEvidence(BaseModel):
    """A piece of evidence: a few words of what it is, who holds it (a person's `who`, or the id of the place where it lies), what it
    points to (a person's `who`, or a place or road id) and how sure its holder is. Whether it is true is the engine's to decide."""
    label: str
    holder: str
    points_to: str
    certainty: Literal["sure", "they say", "hearsay"]
    _blank = blank_placeholders("label", "holder", "points_to", words=PART_PLACEHOLDERS)   # (f545's review) "empty" is no evidence


class SituationParts(BaseModel):
    """(f542) The cast and the angles around a situation's engine-set core: who is in it and how, the goods it turns on, how its people
    stand to each other, what it lays on places and roads, and the evidence of what is behind it. The engine checks each part and drops
    what fails, one part at a time."""
    people: list[PartPerson] = []
    resources: list[PartResource] = []
    ties: list[PartTie] = []
    conditions: list[PartCondition] = []
    evidence: list[PartEvidence] = []

    @model_validator(mode="after")
    def some(self):
        for f in ("people", "resources", "ties", "conditions", "evidence"):
            setattr(self, f, getattr(self, f)[:8])            # shape only: the caps by tier are the engine's (data/rules/situations.yaml)
        if not (self.people or self.resources or self.ties or self.conditions or self.evidence):
            raise ValueError("propose at least one part: a person, a good, a tie, a place's condition or a piece of evidence")
        return self


class StageProposal(BaseModel):
    description: str       # what is happening now, as it would be seen and heard
    effects: list[WorldEffect] = []


class PathProposal(BaseModel):
    """One way the adventurers could end a situation. The engine checks `kind` and `target` against the real world."""
    name: str                       # a short name for the way ("Slay the horror")
    how: str = ""                   # one sentence on what it takes
    kind: Literal["kill", "persuade", "clear", "contract", "find"] = "kill"
    target: str = ""                # kill: a creature id from CREATURES. persuade: a person id from PEOPLE.
                                    # clear: a dungeon place id. contract: empty. find: a place id from PLACES (f317)


class ClueProposal(BaseModel):
    """(f317) One thing someone of the place knows about the situation, in their own words - what they would say if asked, or let slip.
    holder is a person id from PEOPLE, or a role (innkeeper, shepherd) when the right person is not yet made."""
    text: str
    holder: str = ""

    _blank = blank_placeholders("holder")


class MoreBehind(BaseModel):
    """(f322) What a plain-looking job turns out to be the edge of."""
    truth: str = ""
    reveal: str = ""
    clue: str = ""
    path: PathProposal | None = None

    _blank = blank_placeholders("truth", "reveal", "clue")


class PostingStakes(BaseModel):
    id: str
    reason: str
    result: str = ""
    more: MoreBehind | None = None

    _blank = blank_placeholders("result")


class BoardStakes(BaseModel):
    """(f322) The reasons and results for a board's new postings, one entry per posting id given."""
    postings: list[PostingStakes]

    @model_validator(mode="after")
    def known_ids(self, info: ValidationInfo):
        ids = set(_ctx(info).get("ids", []))
        if ids:
            self.postings = [p for p in self.postings if p.id in ids]
            if not self.postings:
                raise ValueError("write one entry per posting, with the posting's id as given")
        return self


class BossLines(BaseModel):
    """What a set-piece boss says, in its own voice, tied to the story that led here. One short spoken sentence or two each."""
    intro: str = ""         # as the fight begins: the last speech, the challenge
    bloodied: str = ""      # when it is first badly hurt
    last_stand: str = ""    # when it should have died and refuses to
    fall: str = ""          # its last words
    captain_intro: str = ""  # (a war leader only) what its war captains cry as they close in


class ThreadProposal(BaseModel):
    title: str
    place: str
    kind: Literal["threat", "social", "economic", "natural", "nature", "trade", "work", "politics", "mystery", "fortune"] = "social"   # (f323) what sort of thing it is
    news: str              # what people are saying about it
    groups: list[str] = []  # who hears first (knowledge groups)
    stages: list[StageProposal]
    fallout: StageProposal  # what it leaves behind if no one deals with it (or how it simply ends)
    resolution: str = ""   # what would resolve it
    contract: QuestOffer | None = None   # a job the guild would post about it, if any
    paths: list[PathProposal] = []       # real ways to end it (the engine drops any that cannot work); every tier (f317)
    triumph: StageProposal | None = None  # rare and campaign events: how the place is left if the adventurers end it
    boss_lines: BossLines | None = None   # campaign events with a boss spawn: what that boss says in the final fight
    truth: str = ""                       # (f317) what is really going on, which the people may not know in full
    clues: list[ClueProposal] = []        # (f317) what one to three people know, in their words
    reveal: str = ""                      # (f317) with a contract: what the one who finishes it finds that the job did not say

    @model_validator(mode="after")
    def staged(self, info: ValidationInfo):
        need = _ctx(info).get("stages")
        if need and len(self.stages) != need:
            raise ValueError(f"write exactly {need} stages, not {len(self.stages)}")
        self.clues = [c for c in self.clues if c.text.strip()][:3]
        return self

    def spoken(self):
        """(f323) Everything the writer says that the world will repeat, checked like speech: nothing named that was not given."""
        out = [("news", self.news), ("truth", self.truth), ("reveal", self.reveal), ("fallout", self.fallout.description)]      # the title is a name, written in capitals
        out += [(f"stage {i + 1}", st.description) for i, st in enumerate(self.stages)]
        out += [(f"clue {i + 1}", c.text) for i, c in enumerate(self.clues)]
        if self.triumph:
            out.append(("triumph", self.triumph.description))
        return [(k, t) for k, t in out if t]


class ThreadTelling(BaseModel):
    """(f331) A situation the engine built, re-told in the world's own words when the player comes where it is (engine/threads.py tell).
    The facts are the engine's and stay: the same place, the same creature, the same people by their trades, the same outcome. Only the
    lines nothing has copied yet are given, numbered, and each comes back re-told in its place; an empty string keeps the line as it was."""
    stages: list[str]               # one per STAGE given, in order (required: the model left it out every time it was optional)
    fallout: str = ""
    truth: str = ""
    clues: list[str]                # one per CLUE given, in order, in that person's own words to a stranger who asked
    reveal: str = ""
    resolution: str = ""

    _blank = blank_placeholders("fallout", "truth", "reveal", "resolution")

    @model_validator(mode="after")
    def counted(self, info: ValidationInfo):
        ctx = _ctx(info)
        need_s, need_c = ctx.get("stages"), ctx.get("clues")
        if need_s == 0:
            self.stages = []                       # nothing was asked for: the model writes one anyway, and that is not a reason to refuse the rest (f369)
        elif need_s is not None and len(self.stages) != need_s:
            raise ValueError(f"write exactly {need_s} stages, one for each STAGE given, in order (an empty string keeps one as it is)")
        if need_c == 0:
            self.clues = []
        elif need_c is not None and len(self.clues) != need_c:
            raise ValueError(f"write exactly {need_c} clues, one for each CLUE given, in order (an empty string keeps one as it is)")
        return self

    def spoken(self):
        out = [("fallout", self.fallout), ("truth", self.truth), ("reveal", self.reveal), ("resolution", self.resolution)]
        out += [(f"stage {i + 1}", t) for i, t in enumerate(self.stages)] + [(f"clue {i + 1}", t) for i, t in enumerate(self.clues)]
        return [(k, t) for k, t in out if t]


class CataclysmStage(BaseModel):
    name: str              # a short name for this stage ("The Ash-Cloud Rise")
    description: str       # what is happening by then, concrete, two sentences at most
    signs: str = ""        # what ordinary people notice and say, one sentence


class CataclysmPath(BaseModel):
    id: str                # one of the path ids the engine gave (PATHS)
    name: str
    how: str = ""


class CataclysmProposal(BaseModel):
    """The telling of a cataclysm. The engine has already decided WHERE it goes, WHEN, who is at risk and what the boss is."""
    title: str
    news: str              # the first rumour, one sentence
    antagonist: str = ""   # the name of the power behind it (a dragon's name, a warlord, a plague-queen...)
    stages: list[CataclysmStage]
    paths: list[CataclysmPath] = []
    triumph: str = ""      # how the world looks if the adventurers end it, two sentences
    ignored: str = ""      # how the world looks if nobody does, two sentences
    keepsake: str = ""     # a name for the thing survivors give the hero (an heirloom's name)
    boss_lines: BossLines | None = None          # the BOSS, if there is one
    side_lines: list[BossLines] = []             # one per war leader, in the order LEADERS were listed

    def spoken(self):
        """(f324) Everything the telling says that the world will repeat, checked like speech."""
        out = [("news", self.news), ("triumph", self.triumph), ("ignored", self.ignored)]
        out += [(f"stage {i + 1}", st.description) for i, st in enumerate(self.stages)] + [(f"signs {i + 1}", st.signs) for i, st in enumerate(self.stages)]
        return [(k, t) for k, t in out if t]

    @model_validator(mode="after")
    def staged(self, info: ValidationInfo):
        need = _ctx(info).get("stages")
        if need and len(self.stages) != need:
            raise ValueError(f"write exactly {need} stages, not {len(self.stages)}")
        return self


class FeatReading(BaseModel):
    """(f627) What an attempt asks of the body, read in a call of its own (engine/body.py attempt): a kind of the body's table with
    the thing it is done to, or no feat. The context holds the table's `kinds` and the words that mean no feat (`blank`)."""
    kind: str = "none"
    thing: str = ""

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        ctx = info.context or {}
        self.kind = (self.kind or "").strip().lower() or "none"
        self.thing = (self.thing or "").strip()
        if self.kind in (ctx.get("blank") or ["none"]):
            self.thing = ""
            return self
        if self.kind not in (ctx.get("kinds") or []):
            raise ValueError(f"kind is one of {', '.join(list(ctx.get('blank') or ['none']) + list(ctx.get('kinds') or []))}")
        if not self.thing or len(self.thing) > (ctx.get("thing_chars") or len(self.thing)):
            raise ValueError("a feat names the thing it is done to, in a few words")
        return self


class FeatSize(BaseModel):
    """(f627) How big the thing a feat is done to is, one whole number in its kind's unit (engine/body.py attempt)."""
    size: int = Field(ge=1)

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        most = (info.context or {}).get("most")
        if most and self.size > most:
            raise ValueError(f"size is a whole number from 1 to {most}")
        return self


def _numbered(changes: list) -> None:
    """(f625) A ruling's changes numbered by the engine, each by its place in the list (the first is 1): a number the engine can
    count is not the model's to write, and `needs` names earlier changes by their place. A list in which every change was written
    a number of its own, no two alike (a ruling kept in a save from before, a recorded or a test's ruling), has each need carried
    over to the new places; a need naming no number there is becomes 0, which is no place. A need of anything but an earlier change is
    sent back."""
    given = [ch.n for ch in changes]
    own = all("n" in ch.model_fields_set for ch in changes) and len(set(given)) == len(given)
    place = {n: i for i, n in enumerate(given, 1)} if own else {}
    for i, ch in enumerate(changes, 1):
        ch.needs = [place.get(m, 0) for m in ch.needs] if place else list(ch.needs)
        ch.n = i
    if any(not 0 < m < ch.n for ch in changes for m in ch.needs):     # (f823) one check for the act's ruling and a situation's
        raise ValueError("changes: needs names only earlier changes, each by its place in the list (1 for the first)")


class ActChange(BaseModel):
    """(f594) One change an act makes if it works (docs/design/02 section 3, outside combat): to the target coded `target` in TARGETS
    ("o1", "f2", "p1", "s1.2"), a change named from CHANGES. `state`: for a change of state, what the part becomes (BECOMES); for
    access, open, closed or hidden. `to`: for a thing moved, the code of the part of this place it goes to. `who`: for a situation's
    person moved by their own doing, their code (else empty: the act itself). `about`: for believes or doubts, the code of the
    evidence it is about; for warns, the code of the one warned. `because`: what it rests on; `needs`: the earlier changes it
    cannot stand without, each by its place in the list. `label`: a few words for it, for the telling only."""
    n: SkipJsonSchema[int] = 0                     # (f625) its place in the list, the first 1: the engine's to count
    target: str
    becomes: str
    state: str = ""
    to: str = ""
    who: str = ""
    about: str = ""
    because: Literal["words", "coin", "goods", "force", "evidence", "earlier", "skill"] = "skill"
    needs: list[int] = []
    label: str = ""


class PlaceEffect(BaseModel):
    effect: Literal["block", "climb", "rig", "signal"]
    target: str
    subject: str
    source: str
    eligibility: Literal["unconditional", "conditional", "incidental", "negated", "unconfirmed"]


class ActRuling(BaseModel):
    """(f594) The dungeon master's ruling on one act, and the changes it makes if it works, in one answer (docs/design/02 section 3;
    engine/act.py). sense, why, needs, requires, stakes, answer and instead as a Ruling. uses: the TARGETS the act relies on ("o1",
    "f2: the brazier"); a thing to hide behind, a rope to climb. changes: what it makes different if it works. fail: what a failure costs
    (FAIL). works: a yes's or a cost's success, as it would be seen; the narrator is told no more (f609)."""
    sense: Literal["yes", "cost", "no"]
    why: str = ""
    answer: str = ""
    works: str = ""
    instead: list[str] = []
    uses: list[str] = []
    needs: list[Need] = []
    requires: list[str] = []
    stakes: ActStakes = ActStakes()
    changes: list[ActChange] = []
    place_effect: PlaceEffect | None = Field(default=None, exclude_if=lambda value: value is None)
    fail: str = ""

    @field_validator("place_effect", mode="before")
    @classmethod
    def optional_effect(cls, value):
        try:
            return PlaceEffect.model_validate(value) if value is not None else None
        except ValueError:
            return None

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        ctx = _ctx(info)
        caps = ctx.get("capabilities") or []
        self.requires = [r.strip().lower() for r in self.requires if r and r.strip()]
        checks = ctx.get("checks") or []
        moved = [r for r in self.requires if r in checks and r not in caps]
        if moved:                                  # a check named where a capability goes is the check, as for a Ruling
            self.stakes.check = self.stakes.check or moved[0]
            self.requires = [r for r in self.requires if r not in moved]
        wrong = [r for r in self.requires if caps and r not in caps]
        if wrong:
            raise ValueError(f"requires lists only names from CAPABILITIES ({', '.join(caps)}), not {', '.join(wrong)}")
        if self.sense == "no" and not self.answer.strip():
            raise ValueError("a no needs `answer`: what happens instead, in the world, as the player would see it")
        if len(self.needs) > 2:
            raise ValueError("at most two needs: only what the attempt cannot happen without")
        if any(not n.name.strip() for n in self.needs):
            raise ValueError("every need has a short name ('the high ledge', 'the hermit')")
        if self.stakes.check and checks and self.stakes.check not in checks:
            self.stakes.check = ""
        roles = ctx.get("roles") or []
        for n in self.needs:
            if n.kind == "person" and roles and n.role not in roles:
                n.role = ""
        self.instead = [i for i in self.instead if i and i.strip()][:2]
        codes = {c.lower() for c in ctx.get("codes") or []}
        self.uses = [u.strip() for u in self.uses if u and u.strip()]
        code = lambda s: (s or "").strip().split(":", 1)[0].strip().lower()
        bad = [u for u in self.uses if codes and code(u) not in codes]
        if bad:
            raise ValueError(f"uses names only codes from TARGETS ({', '.join(sorted(codes)[:12])}...), not {', '.join(bad)}")
        names = ctx.get("changes") or []
        for ch in self.changes:
            ch.becomes = (ch.becomes or "").strip().lower()
            ch.target = code(ch.target)
            ch.who, ch.about, ch.to = code(ch.who), code(ch.about), code(ch.to)
        wrong = [ch.becomes for ch in self.changes if names and ch.becomes not in names]
        if wrong:
            raise ValueError(f"changes: becomes is one of CHANGES ({', '.join(names)}), not {', '.join(wrong)}")
        missing = [x for ch in self.changes for x in (ch.target, ch.who, ch.about, ch.to) if codes and x and x not in codes]
        if missing or any(not ch.target for ch in self.changes):
            raise ValueError(f"changes: target, who, about and to are codes from TARGETS, not {', '.join(missing) or 'nothing'}")
        _numbered(self.changes)
        most = int(ctx["most"])
        if len(self.changes) > most:
            raise ValueError(f"at most {most} changes: only what the act makes lastingly different")
        fails = ctx.get("fails") or []
        if self.fail not in fails:
            self.fail = fails[0] if fails else ""
        if self.sense == "no":
            self.changes = []                        # a no changes nothing; what it rested on (uses) is kept, for the reuse rule
        return self


class OvercomeRuling(ActRuling):
    # (c210) A proposal can only be written on an ordinary ruling given a reachable condition.
    remove_condition: str = Field(default="", exclude_if=lambda value: not value)


class LeftCoin(BaseModel):
    """(f1016) A count of the character's own coin that stays somewhere; 0 is none."""
    count: int = Field(0, ge=0)
    unit: str = ""


class Leave(BaseModel):
    """(f1002) One thing an act leaves true if it works: of what (`on`, a code or "here"), where in words, the sentence of how it now
    stands, and what stays there as part of it: the character's own things (`which`), a loose thing of the place (`puts_there`, f1016)
    and a count of their coin."""
    on: str
    at: str = ""
    what: str
    own_things: Literal["none", "left there"] = "none"
    which: list[str] = []
    puts_there: str = "none"
    coin: LeftCoin = LeftCoin()
    blocks: bool = False
    secret: bool = False
    called: str = ""


class ActRuling3(ActRuling):
    """(f1002) The act's ruling where standing facts are in play (engine/act.py protocol 3): what was read, whether it is done now or
    only asked about, what the act uses up, takes along, where it ends and how long it takes (f1016), what each standing fact comes to,
    and what the act leaves. The context's `strict` sends a sentence and its things
    that disagree back once; without it the leave keeps only what can stand."""
    reads: str
    doing: str                                     # one of the context's `doing` (engine/act.py DOES, DOES_ASKS, ASKS)
    spends: list[str] = []                         # codes of their things, never the purse's
    takes: list[str] = []                          # a loose thing's code, or a small thing's name
    ends_at: str = ""                              # a part's code, or the context's `stays`
    took: str = ""                                 # one of the context's `took`
    standing: dict[str, Literal["unchanged", "gone"]] = {}
    lasting: Literal["no", "yes"] = "no"
    leaves: list[Leave] = []
    unmoved: list[str] = []                        # (f1016) the contract's own, in no schema: things listed as left that no kept leave holds

    @model_validator(mode="after")
    def what_it_leaves(self, info: ValidationInfo):
        ctx = _ctx(info)
        if self.doing not in ctx["doing"]:
            raise ValueError(f"doing: one of {', '.join(ctx['doing'])}")
        if self.sense == "no":
            self.standing, self.lasting, self.leaves = {}, "no", []
            self.spends, self.takes, self.ends_at, self.took, self.unmoved = [], [], "", "", []
            return self
        if ctx.get("strict") and self.doing != ctx["doing"][-1] and (missing := [c for c in self.requires if c in ctx.get("lacked", ())]):
            # (f1022) the instructions call that a no; a line that only asks is answered either way
            raise ValueError(f"requires: they do not have {', '.join(missing)}. If the act is that power itself, sense is \"no\". If it is what anyone could "
                             "try with hands, voice and wits, requires is empty, and works gives nothing that only that power could (a beast is not "
                             "understood, a mind is not read)")
        self.ends_at, self.took = self.ends_at or ctx["stays"], self.took or ctx["took"][0]
        for name, given, known in (("spends", self.spends, ctx["spendable"]), ("ends_at", [self.ends_at], [ctx["stays"], *ctx["parts"]]),
                                   ("took", [self.took], ctx["took"]), ("puts_there", [x.puts_there for x in self.leaves], ["none", *ctx["loose"]]),
                                   ("coin", [x.coin.unit for x in self.leaves if x.coin.count], ctx["units"])):
            if other := [x for x in given if x not in known]:
                raise ValueError(f"{name}: {', '.join(other)} is none of {', '.join(known) or 'nothing'}")
        if any(x.coin.count > ctx["coin_most"] for x in self.leaves):      # (f844) its bound is data's, refused past it and never cut
            raise ValueError(f"coin: a count is at most {ctx['coin_most']}")
        facts, things, places = ctx["facts"], ctx["things"], ctx["anchors"]
        if set(self.standing) != set(facts):
            raise ValueError(f"standing: one entry for each code in STANDING ({', '.join(facts) or 'none'}) and no other")
        if (self.lasting == "yes") != bool(self.leaves):
            raise ValueError("leaves: written when lasting is \"yes\", and only then")
        unknown = [c for x in self.leaves for c in ([x.on] if x.on not in places else []) + [w for w in x.which if w not in things]]
        if unknown:
            raise ValueError(f"leaves: on is a code from TARGETS or \"here\", which lists codes from YOUR THINGS, not {', '.join(unknown)}")
        kept, listed, put, told, wrong = [], set(), set(), set(), []
        said_left = [*self.unmoved, *(c for x in self.leaves if x.own_things == "left there" for c in x.which)]      # a kept ruling's too
        for x in self.leaves:
            which = [c for c in dict.fromkeys(x.which) if x.own_things == "left there"]
            unnamed = [things[c] for c in which if not ctx["named"](c, x.what)]
            if unnamed:
                wrong.append(f"what does not name {', '.join(unnamed)}: name each thing left there, or own_things is \"none\"")
            if listed & set(which):
                wrong.append("which: one thing is left in one place only")
            x.which = [c for c in which if things[c] not in unnamed and c not in listed]
            listed.update(x.which)
            x.own_things = "left there" if x.which else "none"
            if x.puts_there == x.on and (x.which or x.coin.count):
                wrong.append("puts_there names the thing this entry is on: if that thing itself is moved, `on` is where it now is; "
                             "if something is only left on it, puts_there is \"none\"")
                if x.which:
                    x.puts_there = "none"              # (f1016) a thing is left on what lies there; coin is in what is moved with it
            if x.puts_there in put:
                wrong.append("puts_there: one thing is put in one place only")
                x.puts_there = "none"
            put.update({x.puts_there} - {"none"})
            if ctx["nameless"](x):
                wrong.append("what does not name the coin left there: name it, or its count is 0")
            for k in ("what", "at", "called"):
                if (getattr(x, k) or k == "what") and (why := ctx["unsayable"](getattr(x, k))):
                    wrong.append(f"{k}: {why}")
                    setattr(x, k, ctx["mended"](getattr(x, k)))
            residue = x.on in {facts[k] for k, how in self.standing.items() if how == "gone"} and not (
                x.which or x.blocks or x.puts_there != "none" or x.coin.count)
            if x.what in told:
                wrong.append("two entries of leaves say the same thing: say each thing once")
            if x.what and x.what not in told and not residue:       # what an ended fact was on needs no fact to say that it ended
                kept.append(x)
                told.add(x.what)
        if ctx["unpaid"](kept):
            wrong.append("coin: more than their purse holds")
        if wrong and ctx.get("strict"):
            raise ValueError("leaves: " + "; ".join(dict.fromkeys(wrong)))
        self.leaves, self.lasting = kept, "yes" if kept else "no"
        held = {c for x in kept for c in x.which}
        self.unmoved = [c for c in dict.fromkeys(said_left) if c in things and c not in held]
        self.spends = [c for c in dict.fromkeys(self.spends) if c not in held]       # (f1016) what is left or put somewhere is not used up or carried off
        named = [x if x in ctx["loose"] or not ctx["unsayable"](x) else ctx["mended"](x) for x in dict.fromkeys(self.takes)]
        self.takes = [x for x in named if x and x not in {leave.puts_there for leave in kept}]
        self.uses = list(dict.fromkeys([x.on for x in kept if x.on != "here"] + [ch.target for ch in self.changes]))
        return self


_MOST_RULED = 12                                   # shape only: the data's rulings.most is the engine's


class RulingChange(BaseModel):
    """(f547) One change an act made in a situation: to the part numbered `part` in PARTS, done by `who` (0: the act itself; else the
    number of a person in PARTS, by their own doing), resting on `because` (what was said, coin handed over, goods given, force, a
    found piece of evidence shown, or an earlier change) and on the earlier changes `needs` names by their place. `about`: for believes or
    doubts, the piece of evidence it is about (0: what the act claimed); for warns, the person warned. The engine checks each against
    the world and drops one that does not hold, with every change that needs it (data/rules/situations.yaml rulings)."""
    n: SkipJsonSchema[int] = 0                     # (f625) its place in the list, the first 1: the engine's to count
    part: int
    who: int = 0
    becomes: Literal["believes", "doubts", "warmer", "colder", "afraid", "angry", "grateful", "open", "wary", "hostile", "refusing",
                     "terrified", "committed", "flees", "surrenders", "joins", "warns", "safe", "lifted", "moved", "given_up", "lost",
                     "broken", "mended", "tested", "found", "destroyed"]
    because: Literal["words", "coin", "goods", "force", "evidence", "earlier"] = "words"
    about: int = 0
    needs: list[int] = Field([], json_schema_extra={"items": {"type": "integer", "minimum": 1, "maximum": _MOST_RULED}})   # (f625) a place


class JudgeVerdict(BaseModel):
    """Did the player's deeds end an event? Decided from the ledger of deeds only. (f547) For a situation with parts, the changes the
    act made, part by part; whether the situation is over is never the model's to say there (f549 reads it from the world)."""
    verdict: Literal["resolved", "partial", "no"]
    reason: str            # one sentence naming which deeds did it (or why not)
    ending: Literal["victory", "truce", "sealed", "evacuated", "other"] = "other"
    changes: list[RulingChange] = []

    @model_validator(mode="after")
    def capped(self):
        self.changes = self.changes[:_MOST_RULED]
        _numbered(self.changes)
        return self


class MotiveStep(BaseModel):
    happened: str          # what they did or what happened to them, off-screen
    effects: list[WorldEffect] = []
    status: Literal["continuing", "achieved", "abandoned"] = "continuing"
    next_motive: str = ""  # their goal now, if it continues or changes
    gossip: str = ""       # what others might say about it, if anything


def _journey_required(schema: dict, model) -> None:
    """(f411) The model writes the walk before a road's happening: an optional field is one it leaves out."""
    if "journey" in schema.get("properties", {}) and "journey" not in schema.setdefault("required", []):
        schema["required"].insert(1, "journey")


WALK_COUNT = re.compile(r"\s*(?:for (?:over |nearly |almost |more than )?(?:\w+ )?hours?,? )?you(?:'ve| have) been\s+"
                        r"(?:walking|traveling|travelling|trekking|marching|moving|on the road|on foot|riding)\b", re.I)


class RoadEvent(BaseModel):
    """Something that happens on the road. The model describes it; the engine rolls any check, loot or fight."""
    model_config = ConfigDict(json_schema_extra=_journey_required)
    title: str
    journey: str = ""              # (f408) the walk before it: setting out, the road, the company, the time on it; never the happening
    scene: str                     # what the player sees and hears, two or three sentences, second person
    kind: Literal["find", "meeting", "hazard", "sight", "aid", "ambush"]
    detail: str = ""               # find: what is found. hazard: the obstacle. meeting/aid: who, and what they say or need
    meets_role: str = ""           # a person who is here, as a role id from ROLES (only given when the event stops the player)
    news: str = ""                 # one sentence of word the player picks up, now known in the world
    effects: list[WorldEffect] = []

    @model_validator(mode="after")
    def valid(self, info: ValidationInfo):
        ctx = _ctx(info)
        if ctx.get("hostile") and self.kind != "ambush":
            raise ValueError("this event is a hostile encounter: kind must be ambush")
        if ctx.get("kind") and self.kind != ctx["kind"]:
            raise ValueError(f"this event is a {ctx['kind']}: kind must be {ctx['kind']}")
        if ctx.get("want_journey") and not self.journey.strip():
            raise ValueError("write the journey: the walk before the happening, in the second person")
        if WALK_COUNT.match(self.journey):                     # (f431) 98 of 270 walks on the f425 night opened the same way
            raise ValueError("open the walk on the road, the land, the light or the company, never on how long they have been walking")
        if not ctx.get("hostile") and self.kind == "ambush":
            raise ValueError("this event is NOT a fight: pick find, meeting, hazard, sight or aid")
        if ctx.get("stops") and self.kind in ("aid", "meeting") and ctx.get("roles") and self.meets_role not in ctx["roles"]:
            raise ValueError("someone is here: meets_role is who they are, one role id from ROLES")      # (f427) the one the player can help
        return self


class RoadAidEvent(RoadEvent):
    """The stop writer can identify a visible predicament of the traveler in its own description."""
    model_config = ConfigDict(title="RoadEvent")
    aid_condition: str = ""


class DiscoveryProposal(BaseModel):
    """Something found off the map: a small place, or a shorter way between two known places."""
    found: bool                        # false if, honestly, there is nothing here to find
    kind: Literal["place", "track"] = "place"
    name: str = ""                     # "the hunters' hollow", "the smugglers' steps"
    place_type: str = ""               # place: one of the PLACE TYPES
    description: str = ""              # place: what can be seen there. track: what the way is like. Two or three sentences
    to: str = ""                       # track: the place id it leads to, from REACHABLE
    residents: list[str] = []          # place: up to two role ids from ROLES who live or work there, if anyone does
    news: str = ""                     # one sentence of what locals might say about it

    @model_validator(mode="after")
    def valid(self, info: ValidationInfo):
        ctx = _ctx(info)
        if not self.found:
            return self
        if not self.name.strip() or not self.description.strip():
            raise ValueError("a find needs a name and a description")
        if self.kind == "place" and self.place_type not in ctx.get("types", []):
            raise ValueError(f"place_type must be one of: {', '.join(ctx.get('types', []))}")
        if self.kind == "track" and self.to not in ctx.get("reachable", []):
            raise ValueError(f"a track must lead to one of: {', '.join(ctx.get('reachable', []))}")
        bad = [r for r in self.residents if r not in ctx.get("roles", [])]
        if bad:
            raise ValueError(f"unknown roles: {', '.join(bad)}")
        return self


class ArcNodeStory(BaseModel):
    id: str
    title: str = ""            # a short name for this step ("The Gull and Anchor")
    clue: str = ""             # what the player learns here, one or two sentences, pointing at the next place and nothing further
    npc_name: str = ""         # contact: the person's name. lair or boss: the leader's name
    npc_looks: str = ""        # one sentence of appearance
    npc_manner: str = ""       # one sentence of how they speak and carry themselves


class ArcStory(BaseModel):
    """The story the engine's skeleton is dressed in. Written once; the engine never lets it grow."""
    hook_title: str            # what the contract said: "Find Mira, the miller's daughter"
    title: str                 # what the story is called once its size is revealed: "The Ring Along the Roads"
    victim_name: str
    victim_looks: str = ""
    premise: str               # two sentences: what was really going on, as the player will learn it at the end
    nodes: list[ArcNodeStory]

    @model_validator(mode="after")
    def valid(self, info: ValidationInfo):
        ctx = _ctx(info)
        want = ctx.get("nodes", [])
        if want:
            if [n.id for n in self.nodes] != want:
                raise ValueError(f"nodes must be exactly these ids, in this order: {', '.join(want)}")
            named = set(ctx.get("named", want))
            for n in self.nodes:
                if not n.clue.strip() or (n.id in named and not n.npc_name.strip()):
                    raise ValueError(f"node {n.id} needs a clue" + (" and an npc_name" if n.id in named else ""))
            names = [n.npc_name.strip().lower() for n in self.nodes if n.npc_name.strip()] + [self.victim_name.strip().lower()]
            if len(set(names)) != len(names):
                raise ValueError("every name must be different")
            taken = {t.lower() for t in ctx.get("taken", [])}
            if any(n in taken for n in names):
                raise ValueError("a name is already taken: pick different names")
        return self


class ExchangeLine(BaseModel):
    speaker: str
    text: str = ""                # empty: they say nothing (allowed only for those the moment hit hard enough: engine/severity.py)
    gesture: str = ""

    _blank = blank_placeholders("text", "gesture")


class Exchange(BaseModel):
    """People of the world talking to each other: who may speak, how many lines, and no facts that were not given."""
    SPEAKS: ClassVar[bool] = True        # (f714) people talking: checked for stiff speech, as every REPLY is
    lines: list[ExchangeLine]

    def spoken(self):
        return [(l.speaker, l.text) for l in self.lines]

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        from engine import banter
        why = banter.check_exchange(self, _ctx(info))
        if why:
            raise ValueError(why)
        return self


class PairDynamic(BaseModel):
    """One line on how two hired adventurers are with each other, what each tends to want from the other, and what each privately thinks of
    the other (their view, in their own head: it may not be fair, and the two need not agree)."""
    dynamic: str
    first_wants: str = ""
    second_wants: str = ""
    first_thinks: str = ""
    second_thinks: str = ""

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        import re as _re
        from engine import mentor
        self.dynamic = " ".join(self.dynamic.split()).strip('"\u201c\u201d')
        self.first_wants = " ".join(self.first_wants.split())[:100]
        self.second_wants = " ".join(self.second_wants.split())[:100]
        self.first_thinks = " ".join(self.first_thinks.split()).strip('"\u201c\u201d')
        self.second_thinks = " ".join(self.second_thinks.split()).strip('"\u201c\u201d')
        if not self.first_thinks or not self.second_thinks:
            raise ValueError("for each of them, one short line on what they privately think of the other")
        for t in (self.first_thinks, self.second_thinks):
            if len(t.split()) > 25 or _re.search(r"\d", t) or "*" in t:
                raise ValueError("each view is one short line, at most twenty-five words, with no numbers")
            if set(_re.findall(r"[a-z]+", t.lower())) & mentor.BANNED_WORDS:
                raise ValueError("do not talk about a game or its parts")
        n = len(self.dynamic.split())
        if not 8 <= n <= 45:
            raise ValueError("one or two sentences, 8 to 45 words")
        if _re.search(r"\d", self.dynamic) or "*" in self.dynamic or '"' in self.dynamic:
            raise ValueError("plain words: no numbers, asterisks or quotation marks")
        if set(_re.findall(r"[a-z]+", self.dynamic.lower())) & mentor.BANNED_WORDS:
            raise ValueError("do not talk about a game or its parts")
        for name in _ctx(info).get("names", []):
            if name.split()[0].lower() not in self.dynamic.lower():
                raise ValueError(f"name both of them: {', '.join(_ctx(info).get('names', []))}")
        return self


class Overheard(BaseModel):
    """What the player's words to one companion mean for the others listening: whom of them they are about, whether they concern the whole
    party, how heavy they are."""
    about: list[str] = []
    party: bool = False
    weight: Literal["light", "personal", "heavy"] = "light"

    @model_validator(mode="before")
    @classmethod
    def _loose(cls, data):
        if isinstance(data, dict):
            g = str(data.get("weight", "") or "").lower().strip()
            data["weight"] = g if g in ("light", "personal", "heavy") else "light"
            a = data.get("about") or []
            data["about"] = [a] if isinstance(a, str) else [str(x) for x in a if x]
            p = data.get("party")
            data["party"] = p if isinstance(p, bool) else str(p).lower().strip() in ("true", "yes", "1")
        return data

    @model_validator(mode="after")
    def _known(self, info: ValidationInfo):
        names = (info.context or {}).get("names") or []
        out = []
        for a in self.about:                               # a first name, or the full one: only those listening count
            hit = [n for n in names if a.strip().lower() in (n.lower(), n.split()[0].lower())]
            if hit and hit[0] not in out:
                out.append(hit[0])
        self.about = out
        return self


class ExtractedFact(BaseModel):
    """One claim from what was said: who said it, whom it is about (subject), what kind of fact, the claim, how heavy it is to talk about,
    how long it stays true (lasts: years - their past, family, a lasting trait or conviction; while - weeks: a plan, a debt, an ongoing
    situation; now - only here and today: where they are, what they are doing) and whether it is common knowledge anyone would know.
    subject is 'self' (the speaker), 'player', 'world', or the name of someone else."""
    speaker: str
    subject: str = "self"
    kind: Literal["backstory", "trait", "possession", "intention", "commitment", "kept", "moment", "world"] = "backstory"   # (f481) kept: a promise settled
    text: str
    weight: Literal["light", "personal", "heavy"] = "personal"
    lasts: Literal["years", "while", "now"] = "years"
    common: bool = False

    @model_validator(mode="before")
    @classmethod
    def older_kinds(cls, data):
        if isinstance(data, dict):
            data = dict(data)
            k = str(data.get("kind", "") or "").lower().strip()
            k = {"life": "backstory", "now": "moment", "self": "backstory", "past": "backstory", "history": "backstory", "possessions": "possession",
                 "intentions": "intention", "plan": "intention", "promise": "commitment", "debt": "commitment", "state": "moment",
                 "settled": "kept", "paid": "kept", "fulfilled": "kept", "done": "kept"}.get(k, k)
            if data.get("about") == "world":
                k = "world"
            data["kind"] = k if k in ("backstory", "trait", "possession", "intention", "commitment", "kept", "moment", "world") else "backstory"
            g = str(data.get("weight", "") or "").lower().strip()
            data["weight"] = g if g in ("light", "personal", "heavy") else "personal"
            if "text" not in data and "claim" in data:          # the schema calls it claim
                data["text"] = data["claim"]
            subj = " ".join(str(data.get("subject", "self") or "self").split())
            low = subj.lower()
            if low in ("self", "me", "myself", "speaker", "themselves", "themself") or low == str(data.get("speaker", "")).lower():
                subj = "self"
            elif low in ("player", "you", "the player"):
                subj = "player"
            elif low in ("world", "the world", "place", "people", "general"):
                subj = "world"
            data["subject"] = subj
            if subj == "world":
                data["kind"] = "world"
            l = str(data.get("lasts", "") or "").lower().strip()
            l = {"lasting": "years", "forever": "years", "always": "years", "long": "years", "weeks": "while", "days": "while", "season": "while",
                 "today": "now", "moment": "now", "current": "now", "temporary": "while"}.get(l, l)
            data["lasts"] = l if l in ("years", "while", "now") else ("now" if data["kind"] == "moment" else "years")
            cm = data.get("common")
            data["common"] = cm if isinstance(cm, bool) else str(cm).lower().strip() in ("true", "yes", "1")
        return data


class Extracted(BaseModel):
    """New, specific facts someone just stated, by speaker; usually none."""
    facts: list[ExtractedFact] = []

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        names = _ctx(info).get("speakers", [])
        if names:
            by_first = {n.split()[0].lower(): n for n in names}
            for f in self.facts:
                f.speaker = by_first.get(f.speaker.split()[0].lower() if f.speaker.split() else "", f.speaker)
            self.facts = [f for f in self.facts if f.speaker in names]
        self.facts = self.facts[:4]
        return self


_RELIEF_QUOTE_CHARS = int(((__import__("engine.roads", fromlist=["R"]).R.get("relief_check") or {}).get("quote_chars")) or 300)


class ReliefCheck(BaseModel):
    """(c210) Whether the player's line could relieve a road need: first the words of the line that act on it, then yes or no. The engine
    counts a yes only when the quote is a run of the line's own words (engine/road_relief.py allowed); a bad quote is a no, never a retry."""
    quote: str = Field(json_schema_extra={"maxLength": _RELIEF_QUOTE_CHARS})   # (c210) road.yaml relief_check, held by the grammar
    relieves: Literal["no", "yes"]


class CanonCheck(BaseModel):
    """A new statement against what is already true of a person: the same fact again, a contradiction, or something new; which listed fact
    (1-based) it repeats or contradicts, 0 if none. (f519) The verdict has no default: an empty answer is no verdict, so it is refused
    and the check, failing every try, reads the claim as unverified (engine/canon.py judge), never as new: f435's canon fails closed."""
    verdict: Literal["same", "contradicts", "new"]
    which: int = 0


def _one_off(a: str, b: str) -> bool:
    """One letter added, dropped or changed, or two side by side swapped (a misspelling, not another word)."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def mend_names(text: str, names: list[str]) -> str:
    """A capitalised word one letter off a name they were given ('Rimlands' for 'Rimelands') is that name, misspelt: put right, not refused.
    Only words of five letters or more, so a short real word is never turned into a name."""
    import re as _re
    given = [n for n in names if len(n) >= 5]
    def fix(m):
        w = m.group(0)
        hit = next((n for n in given if _one_off(w.lower(), n.lower())), None)
        return hit or w
    return _re.sub(r"\b[A-Z][a-z]{4,}\b", fix, text)


class PersonaDetails(BaseModel):
    """Five small personal details for a hire, and their two secrets, written once together: no names of people, no numbers."""
    details: list[str]
    secrets: list[str] = []
    weights: list[str] = []          # how heavy each detail is to talk about, as written (engine/gravity.py); the subject's weight if missing

    @model_validator(mode="after")
    def check(self, info: ValidationInfo):
        import re as _re
        from engine import mentor
        w = [str(x or "").lower().strip() for x in (self.weights or [])]
        self.weights = w if len(w) == len(self.details) and all(x in ("light", "personal", "heavy") for x in w) else []
        allowed = set(_ctx(info).get("names", [])) | {"I", "He", "She", "They", "His", "Her", "Their", "It", "A", "An", "The", "When", "As", "On",
                                                      "In", "At", "Every", "Once", "After", "Before", "If"}
        names = list(_ctx(info).get("names", []))
        self.details = [mend_names(" ".join(d.split()).strip('"'), names) for d in self.details if d and d.strip()]
        if len(self.details) != 5:
            raise ValueError("write exactly five details, one sentence each, one for each subject")
        for d in self.details:
            if len(d.split()) > 30:
                raise ValueError("each detail is one short sentence")
            if _re.search(r"\d", d):
                raise ValueError("no numbers")
            caps = [w for w in _re.findall(r"(?<![.!?]\s)(?<!^)\b[A-Z][a-z]+", d) if w not in allowed]
            if caps:
                raise ValueError(f"no names of people or places ('{caps[0]}'): describe them instead")
            meta = set(_re.findall(r"[a-z]+", d.lower())) & (mentor.BANNED_WORDS - {"game", "model", "engine", "player"})
            if meta:                                       # a game of dice, a carved model, a lute player are all of the world
                raise ValueError(f"no words about the game itself ('{sorted(meta)[0]}')")
        want = _ctx(info).get("secrets", 0)
        self.secrets = [mend_names(" ".join(x.split()).strip('"'), names) for x in self.secrets if x and x.strip()][:want]
        if want and len(self.secrets) != want:
            raise ValueError(f"write {want} secrets, one for each secret theme, in the first person")
        for x in self.secrets:
            if len(x.split()) > 45 or _re.search(r"\d", x):
                raise ValueError("each secret is one or two sentences, with no numbers")
            from engine import quirks
            if quirks.acts_in(x):                                  # (f848) a secret is said aloud when it is told (scenes/quirk_actions.py secrets)
                raise ValueError(bracket_reason(PersonaDetails))
            caps = [w for w in _re.findall(r"(?<![.!?]\s)(?<!^)\b[A-Z][a-z]+", x) if w not in allowed]
            if caps:
                raise ValueError(f"no names of people in a secret ('{caps[0]}')")
        return self



class NPCReplyPromised(NPCReply):
    """(f493) A townsperson's reply that may say what was promised them, asked for only when what was said may promise something
    (engine/brief.py promised). The field is held to brief.yaml promise.max_chars by the server's grammar, and what comes back is kept
    only as a promise in a few words (promise_field). The same title as NPCReply: the same contract to the stub and the recordings."""
    model_config = ConfigDict(title="NPCReply")
    ASKS_PROMISE: ClassVar[bool] = True
    they_promised: str = Field("", json_schema_extra={"maxLength": _PROMISE_CHARS})


def _leaving(base):
    """(f1021) A reply's contract that also says what the exchange leaves, in the shape measured live: the fields a reply always carries, then
    `after`, and only with its last value what is kept; all required, so they are written in this order, the rest after them."""
    import copy
    shown = base.model_json_schema()
    props = shown["properties"]
    first = [k for k in _ALWAYS_WRITTEN if k in props]
    kept = {"kind": {"enum": list(LEFT_KINDS)}, "what": {"type": "string", "minLength": 12, "maxLength": 200}, "who_owes": {"enum": list(WHO_OWES)}}

    def variant(after, more):
        new = {"after": {"enum": list(after)}, **more}
        return {"type": "object", "properties": {**{k: props[k] for k in first}, **new, **{k: v for k, v in props.items() if k not in first}},
                "required": [*first, *new]}
    schema = {"title": shown["title"], "anyOf": [variant(AFTER[:-1], {}), variant(AFTER[-1:], kept)], **({"$defs": shown["$defs"]} if "$defs" in shown else {})}

    class Leaving(base):
        ASKS_LEAVES: ClassVar[bool] = True

        @classmethod
        def model_json_schema(cls, *a, **k) -> dict:
            return copy.deepcopy(schema)
    Leaving.__name__ = Leaving.__qualname__ = base.__name__
    return Leaving


def reply_contract(promised: bool = False, noted: bool = True, leaves: bool = False):
    """(f808) The contract for one townsperson's reply, made for the call as decision_contract is (f726): today's reply, or the
    promised one; with no note due (noted False) the same under the same name and title, journal_note skipped from its schema and
    grammar and any that comes back dropped (note_field). (f1021) `leaves`: it also says what the exchange leaves (_leaving)."""
    from pydantic import create_model
    if leaves:
        return _leaving(reply_contract(promised, noted))
    base = NPCReplyPromised if promised else NPCReply
    if noted:
        return base
    return create_model(base.__name__, __base__=base, journal_note=(SkipJsonSchema[str], ""), ASKS_NOTE=(ClassVar[bool], False))


class NPCReplyManyBase(BaseModel):
    """(f487) A townsperson answering two or more characters at once: what is said aloud comes once (the speech, the gesture, the intent,
    the facts it carries, whether it gives their name); then one block for each character spoken to, each with what it means for them.
    Made per call by many_reply(ids): the server's grammar holds the number of blocks and the ids they may carry; this checks that each
    character has exactly one block and that a name is learned only from that character's own words."""
    REPLY: ClassVar[bool] = True
    speech: str
    gesture: str = ""
    intent: Literal["small_talk", "share", "withhold", "lie", "bargain", "help", "refuse", "threaten", "leave"]
    reveals: list[str] = []
    told_own_name: bool = False
    answers: list[NPCAnswer]

    _blank = blank_placeholders("gesture")

    def spoken(self):
        return [("", self.speech)]

    @model_validator(mode="after")
    def one_each(self, info: ValidationInfo):
        ctx = info.context or {}
        want = list(ctx.get("to") or [])
        if not want:
            return self
        got = [a.to for a in self.answers]
        stray = [t for t in got if t not in want]
        if stray:
            raise ValueError(f"a block for {stray[0]}, who did not speak to you: one block for each of {', '.join(want)}, and no other")
        doubled = sorted({t for t in got if got.count(t) > 1})
        if doubled:
            raise ValueError(f"two blocks for {doubled[0]}: one block for each of them")
        missing = [t for t in want if t not in got]
        if missing:
            raise ValueError(f"no block for {missing[0]}: one block for each of {', '.join(want)}")
        words = ctx.get("words") or {}
        for a in self.answers:
            n = (a.learned_name or "").strip()
            if n and n.lower() not in str(words.get(a.to, "")).lower():
                raise ValueError(f"the name '{n}' is not in what {a.to} said: a name is learned only from the one who gave it")
        from engine import worn as _worn
        lean = _worn.leaned_on(self.speech, list(ctx.get("worn") or [])) if len(self.speech.split()) >= 12 else []
        if len(lean) >= 2:                                               # (f582) checked as well as shown, as one reply's is
            raise ValueError(f"'{lean[0]}' and '{lean[1]}' are words everyone here has worn out lately; find other words")
        return self


class NPCDecision(BaseModel):
    """(f725) What only reading the line can settle before a townsperson speaks (npc/life.py decide; docs/design/28_phase4_plan.md
    A3): what they do with the reply, which of the things they could tell they tell, a name given, what is offered or handed
    over, what to keep of it. No words of theirs: those are asked for afterwards. Made per call by decision_contract(ids, most):
    the server's grammar holds the ids and how many; the engine checks them again (engine/reply.py take)."""
    intent: Literal["small_talk", "share", "withhold", "lie", "bargain", "help", "refuse", "threaten", "leave"]
    shares: SkipJsonSchema[list[str]] = []
    trust_change: int = 0
    told_own_name: bool = False
    learned_name: str = ""
    remember: str = ""
    gives: GiftProposal | None = None
    offers_work: WorkOffer | None = None
    offers_quest: QuestOffer | None = None
    they_promised: SkipJsonSchema[str] = ""
    journal_note: SkipJsonSchema[str] = ""        # (f726) asked for only when a note is due (decision_contract noted)

    _blank = blank_placeholders("learned_name", "remember", "they_promised", "journal_note")
    _promise = promise_field()

    @model_validator(mode="after")
    def clean_note(self):
        self.journal_note = _clean_note(self.journal_note)
        return self

    def answers(self, to: str = "") -> list[NPCAnswer]:
        """The one block of what it means for the one spoken to, for the one commit path (npc/life.py apply_answer)."""
        made = NPCAnswerPromised if getattr(self, "ASKS_PROMISE", False) else NPCAnswer
        return [made(to=to, trust_change=self.trust_change, learned_name=self.learned_name, remember=self.remember,
                     they_promised=self.they_promised, journal_note=self.journal_note, offers_work=self.offers_work,
                     offers_quest=self.offers_quest, gives=self.gives)]


class NPCDecisionPromised(NPCDecision):
    """(f725) The reading when what was said may promise them something (engine/brief.py promised), as NPCReplyPromised is."""
    model_config = ConfigDict(title="NPCDecision")
    ASKS_PROMISE: ClassVar[bool] = True
    they_promised: str = Field("", json_schema_extra={"maxLength": _PROMISE_CHARS})


def decision_contract(ids: list[str], most: int, promised: bool = False, noted: bool = False):
    """(f725) The contract for one reading: `shares` may name only these ids, and no more than `most` of them. With nothing
    offered, or a move that tells nothing, the answer has no place for an id. (f726) noted: a journal note is due, and the
    answer has a place for it."""
    from pydantic import create_model
    base = NPCDecisionPromised if promised else NPCDecision
    more = {}
    if ids and most >= 1:
        more["shares"] = (list[str], Field(default_factory=list, json_schema_extra={"items": {"type": "string", "enum": list(ids)},
                                                                                    "maxItems": int(most)}))
    if noted:
        more["journal_note"] = (str, "")
    return create_model("NPCDecision", __base__=base, **more) if more else base


def many_reply(ids: list[str], promised: bool = False):
    """(f487) The contract for one reply to these characters: as many blocks as there are of them, each `to` one of their ids. (f493)
    Each block may say what was promised only when what was said may promise something."""
    from typing import Literal as _L
    from pydantic import Field, create_model
    To = _L[tuple(ids)]
    Answer = create_model("NPCAnswer", __base__=NPCAnswerPromised if promised else NPCAnswer, to=(To, ...))
    return create_model("NPCReplyMany", __base__=NPCReplyManyBase,
                        answers=(list[Answer], Field(min_length=len(ids), max_length=len(ids))))
