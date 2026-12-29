"""(f503) The fight's mechanics in one place: who takes the field, the serial, the opening blows and the odds; a round (the player's
action and everyone else's, hires going down through the party service); orders, a draught drunk, the one Character -> Fighter path
(refresh) and the one Fighter -> Character path (sync); the end (the row dropped, the minutes passed, who fell, the companions, the
survivor who yields, the rewards under the engine's own names, the captives chosen, a death, a Phoenix). Every method returns facts;
the service writes nothing to the console, asks the model nothing and imports none of scenes, ui, llm.gateway or llm.embed (the
fence: tools/purity.py check_fight). The scene (scenes/combat_scene.py, the name CombatScene kept) reads the player's words and the
model's proposals, calls these steps in the order the page needs them, and tells the story of what came back: its lines fall between
the steps where they fell before, so a recorded session replays exactly (Bundle E decision 10: no number moves).

What it may change: the fight row (store.save_combat), the player's record (pools, coins, xp, spell_days, orenna_breath, party dicts,
companions, the bound summon, the field cooldowns), the place's bodies and carcasses (store.save_place), the taken legendary names;
entities through the party service. Its dice: the stream it is handed (the scene's streams.get("combat")), streams.keyed for the dice
that must hold across inputs (f501). `player` and `world` are the records and data it is handed, not dependencies it reaches for.

The precedent is services/party.py: the service holds no state of its own beyond the fight it is handed; what joining or dying means
is decided in one place, and whoever needs to know (the journal, the tests, later the director) subscribes to the typed events it
publishes (FightBegun, RoundFought, FightEnded, PlayerFell)."""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from typing import Callable

from core.models import Item
from engine import accessories, bosses, clock, combat, death, entities, inventory, items, leveling, loot, needs, pools, purse, spells, streams, summons, taming
from engine import asked, battlefield, combat_improv, combat_perks, martial, parley
from engine import effects, facts
from engine import field as field_rules
from engine import party as party_rules
from engine.domain_events import FightBegun, FightEnded, PlayerFell, RoundFought, current

DEPENDS = ("store", "bus", "party", "streams")


def whose_blow(by: str) -> str:
    """(f412) 'the third pirate's blow', 'your blow': the blow that put someone down, from who struck it."""
    return "your blow" if by == "you" else f"{by}'s blow"


ROLE_PROFILES = {
    "striker": {"strength": 14, "dexterity": 15, "constitution": 11, "intelligence": 6, "wisdom": 10, "charisma": 6},
    "guardian": {"strength": 15, "dexterity": 9, "constitution": 16, "intelligence": 6, "wisdom": 10, "charisma": 6},
    "rogue": {"strength": 10, "dexterity": 16, "constitution": 10, "intelligence": 8, "wisdom": 12, "charisma": 6},
    "healer": {"strength": 8, "dexterity": 11, "constitution": 12, "intelligence": 10, "wisdom": 16, "charisma": 10},
    "support": {"strength": 8, "dexterity": 12, "constitution": 11, "intelligence": 12, "wisdom": 14, "charisma": 12},
}


class _Shape:
    """A minimal creature-like stand-in for a companion whose kind is missing from the bestiary."""
    def __init__(self, comp):
        sizes = combat.RULES["creatures"].get("spirit", {}).get("size", {})
        self.id, self.name, self.size, self.category = comp.id, comp.name, sizes.get(getattr(comp, "tier", "light"), "Medium"), comp.kind or "spirit"
        self.profile = ROLE_PROFILES.get(comp.role, ROLE_PROFILES["striker"])
        self.attacks, self.temperament, self.group = ["strike"], "aggressive", (1, 1)


# ---------- the facts the methods take and return

@dataclass
class FightSpec:
    """A fight starting now, as the scene resolved it: the foes, the allies it mustered (allies()), the ground it built, the buffs the
    player readied and the stealth degree it rolled (an initiated fight), the camp's reserves and waves, a scripted setup."""
    creature: object
    enemies: list
    allies: list = field(default_factory=list)       # who starts beside the player
    later: list = field(default_factory=list)        # a party told to hold: it arrives on hold_arrival_round
    battlefield: object = None
    place: str = ""
    conditions: list = field(default_factory=list)
    reserves: list = field(default_factory=list)
    wave: tuple = (2, 2, 1)
    duel: bool = False
    prebuffs: list = field(default_factory=list)     # the combat buffs cast before the first blow (the player picked the moment)
    stealth: str = ""                                # the degree of the stealth check, when the player crept up; "" when they did not
    initiated: bool = False
    prepare: Callable | None = None                  # a scripted fight sets itself up after the estimate
    characters: list = field(default_factory=list)   # (f508) the characters who fight, one player fighter each; the service's own when empty
    purpose: combat.Purpose | None = None            # (f765) what it is for beyond itself, in its row from the first save
    posts: dict = field(default_factory=dict)        # (c105) named allies who took positions before this fight.
    floor_holder: str = ""                           # (f1056) who stands by and catches a character who would fall, by id


@dataclass
class Opening:
    """What the telling of a fight's start may tell: the odds (label and the rate behind it), the opening events (the story lines, their
    blow tags on), and the notes for the player (the buffs cast before the first blow)."""
    label: str
    rate: float
    events: list
    notes: list


@dataclass
class RoundIntent:
    """The validated form of the model's CombatIntent proposal (llm/contracts.py): the kind, a target id looked up in the fight (the
    closest foe when it names none that stands), an ability id looked up in the kit, the line's words, and an improvisation's effect as
    the scene read it. The actor is a fighter id; the player fighter when empty."""
    kind: str
    target: str = ""
    ability: str = ""
    move: str = ""
    step: str = ""
    movement: str = ""
    buff_for: str = ""
    summary: str = ""
    approach: str = ""
    words: str = ""
    effect: str = ""
    actor: str = ""
    zone: str = ""                  # (f828) the zone a move names (combat.yaml move_names_zone), "" for none
    merciful: bool = False

    @classmethod
    def of(cls, intent, words: str, effect: str = "") -> "RoundIntent":
        """From the model's proposal and the line it answered."""
        return cls(kind=intent.kind, target=intent.target or "", ability=intent.ability or "", move=intent.move or "",
                   step=intent.step or "", movement=intent.movement or "", buff_for=intent.buff_for or "",
                   summary=intent.summary or "", approach=intent.approach or "", words=words, effect=effect,
                   zone=getattr(intent, "zone", "") or "", merciful=getattr(intent, "seek", "") == "mercy")


@dataclass
class RoundOutcome:
    """kind: 'round' (a round fought to its end), 'free' (a movement used on its own: the action is still the player's to take, no round
    passed), 'talk' (words, a free action; `problem` says why they could not be tried), 'refused' (f814: a move the fighter cannot make,
    said in `notes`; no round played, nothing changed). `notes` are the lines for the player, in order;
    `killed` the hires who died this round, (member, by whose blow), their deaths decided and published already."""
    kind: str
    notes: list
    killed: list
    problem: str = ""
    over: str = ""


@dataclass
class Told:
    told: list
    problems: list
    stopped: bool = False           # an order already given this turn: nothing more is done with the line


@dataclass
class Ending:
    outcome: str
    minutes: int
    dead: list
    fallen: list                    # the allies down at the end (fighters)
    fallen_ids: list
    duel: bool = False
    notes: list = field(default_factory=list)


@dataclass
class Rewards:
    """A win's take, committed under the engine's own names (the naming operation after the win gives the model's, f502):
    to_name is (item, source, kind, boss) with kind '' | 'codex' | 'relic'."""
    xp: int
    coins: int
    found: list
    to_name: list
    skinnable: int


@dataclass
class Aftermath:
    """(f508) What a fight left on the party's record, told by the service (end): the notes in order, who came through (member, health
    fraction), whether any hire went down, whether the record changed, and the ids of the hires it buried or killed."""
    notes: list
    seen: list
    any_down: bool
    changed: bool
    died: list = field(default_factory=list)


@dataclass
class Captive:
    """A foe who yielded and is taken: the record make_prisoner takes (scenes/arc_actions.py), not the Fighter."""
    name: str
    kind: str
    level: int
    creature: str
    id: str
    tip: bool
    people: str = ""                     # (f746) decided with the name, so the name is built for them
    gender: str = ""
    quarry_ref: str = ""


class FightService:
    def __init__(self, store, bus, party, dice, actor, world, now: Callable[[], int], characters: list | None = None,
                 holder_label: Callable[[str, str], str] | None = None, ally_label: Callable[[str, combat.Fighter], str] | None = None):
        self.store = store
        self._bus = bus                      # the session's bus; the current one when none is given
        self.party = party                   # PartyService: a hire going down is its decision (decide_down)
        self.dice = dice                     # the fight's stream (streams.get("combat")), reseeded at every input
        self.actor = actor                   # (f632) who fights (engine/actor.py): their record is read when it is asked for
        self.world = world                   # read for the bestiary and a place's peoples
        self.now = now                       # the game's minute
        self.given = list(characters) if characters else None   # (f508) who fights as a player, when the caller or the fight's spec says
        self.holder_label = holder_label     # (f842, f1056) the floor's holder as a character knows them, by the character's id and theirs; '' for no record
        self.ally_label = ally_label         # (f853) an ally as a character knows them, by the character's id; '' for one with no person behind

    @property
    def player(self):
        return self.actor.player

    @property
    def characters(self) -> list:
        """(f508) Who fights as a player: one today (the actor's own character), several in shape."""
        if self.given is not None:
            return self.given
        return [self.player.character] if self.player is not None else []

    @characters.setter
    def characters(self, who: list) -> None:
        self.given = who

    def cast(self, fight: combat.Combat) -> list:
        """(f508) Each player fighter with its character, in order: the first is the player's own, id "player"; the rest bear their
        character's id."""
        fighters = {f.id: f for f in fight.player_fighters()}
        return [(c, f) for i, c in enumerate(self.characters) if (f := fighters.get("player" if i == 0 else c.id)) is not None]

    def fighter_of(self, fight: combat.Combat, character_id: str):
        """(f810) The player fighter of the character with this id, or None: what a fact names as the one acting."""
        return next((f for c, f in self.cast(fight) if getattr(c, "id", None) == character_id), None)

    def bind_keepers(self, fight: combat.Combat, *, starting: bool = False) -> None:
        players = fight.player_fighters()
        if len(players) < 2 and not starting:
            return
        cast = self.cast(fight)
        by_character = {c.id: f.id for c, f in cast}
        claimants: dict[str, set[str]] = {}
        for c, f in cast:
            for comp in c.companions:
                claimants.setdefault(f"ally_{comp.id}", set()).add(f.id)
        for ally in (*fight.fighters, *fight.ally_reserves):
            if not combat.is_companion(ally):
                continue
            if starting and ally.summon_owner in by_character:
                ally.summon_owner = by_character[ally.summon_owner] if len(players) > 1 else ""
            elif len(cast) == len(players) > 1 and not ally.summon_owner:
                owners = claimants.get(ally.id, set())
                if len(owners) == 1:                # (c136) old companion names can belong to two keepers.
                    ally.summon_owner = next(iter(owners))

    def mercy_target(self, character, *, one_strike: bool = False) -> str:
        if not any(p.mechanic == "hunters_mercy" for p in getattr(character, "passives", ())):
            return ""
        if character.id == self.actor.character_id:
            state = self.actor.player
        else:
            from storage.campaign import PlayerState
            raw = self.store.player_text(character.id) if self.store else None
            state = PlayerState.model_validate_json(raw) if raw else None
        return state.quarry_ref if state and (one_strike or state.mercy_ref == state.quarry_ref) else ""

    def merciful_strike(self, fight, attacker, intent, move):
        from engine import quarry, spellcraft
        character = next((c for c, f in self.cast(fight) if f is attacker), None)
        ref = self.mercy_target(character, one_strike=True)
        foes = fight.enemies()
        target = next((e for e in foes if ref and e.quarry_ref == ref), None)
        if (not target or intent.target and intent.target != target.id or not quarry.visible_fighter(fight, attacker, target)
                or target.category in combat.RULES["hunters_mercy"]["nonliving"]):
            return None, "Choose your living quarry for this strike."
        if intent.kind == "attack":
            return target, ""
        if intent.kind != "ability" or not move or move.effect != "damage" or move.martial_form == "counter" or spellcraft.cast_turns(move) > 1:
            return None, "Choose a weapon attack that strikes your quarry now."
        if move.resource == "mana" and not (move.channel and attacker.damage_type == "physical" and attacker.reach in ("melee", "extended")):
            return None, "Choose a weapon attack to take your quarry alive."
        if martial.ground_aim(move):
            if intent.zone != target.zone_id or not martial.in_bowshot(fight, attacker, intent.zone):
                return None, "Aim at the area your quarry is in."
        elif move.rider == "seeker" and min(foes, key=lambda e: e.hp / e.max_hp) is not target:
            return None, "That attack would seek a different foe."
        elif move.martial_form == "sweep":
            if target not in martial.sweep_targets(fight, attacker, target):
                return None, "Your quarry is outside the sweep."
        elif target not in spellcraft.targets(fight, attacker, move, target, foes)[0]:
            return None, "Your quarry is outside that attack."
        return target, ""

    def know(self, fight: combat.Combat) -> None:
        """(f853) What each character fighting knows each ally with a person behind them as (Combat.known_as), by the cast: whoever holds
        the fight's floor, fighting or standing by, as holder_label gives them (f1056), every other ally as ally_label does. Written at the
        fight's start and resume, at every round's door, and before an order or a draught is given, so a line names them as they are known now."""
        f, out = fight, {}
        for c, fi in self.cast(f):
            fi.mercy_ref = self.mercy_target(c)
            row = {}
            if f.floor_holder and self.holder_label is not None and (label := self.holder_label(c.id, f.floor_holder)):
                row[f.floor_holder] = label
            if self.ally_label is not None:
                for a in f.fighters:
                    if a.side == "ally" and a.id not in row and (label := self.ally_label(c.id, a)):
                        row[a.id] = label
            if row:
                out[fi.id] = row
        f.known_as = out

    def _publish(self, event):
        return (self._bus or current()).publish(event)

    # ---------- taking the field

    def companion_line(self, character) -> list:
        """The companions that take the field, also the ones the character can post in advance."""
        ready = []
        for comp in character.companions:
            if comp.active and party_rules.stationed_here(self.actor.player, comp.station):
                shape = self.world.bestiary.get(comp.creature) or _Shape(comp)
                ally = combat.companion_fighter(shape, character.level, f"ally_{comp.id}", comp.name, gift=comp.source == "gift")
                ally.summon_owner = character.id
                ready.append(ally)
        return taming.strongest(ready, character.level)

    def allies(self, hold: bool = False) -> tuple[list, list, list, bool]:
        """(allies who start in the fight, allies who arrive later, the notes for the player, whether the party formed up). Companions
        always start; a party told to hold arrives late."""
        c = self.player.character
        notes = []
        now = self.now()
        for comp in c.companions:
            if not party_rules.stationed_here(self.actor.player, comp.station):
                continue
            if comp.fallen and not comp.dead and now >= comp.recover_at:
                comp.fallen = False
                notes.append(f"{comp.name} is back on its feet.")
        near = self.companion_line(c)
        notes += party_rules.sync_levels(self.player.party, c.level)
        party = [m for m in self.actor.player.party if party_rules.stationed_here(self.actor.player, m.get("station"))]
        members = [party_rules.fighter(m, minutes=now) for m in party]
        formed = bool(members) and not (hold and self.player.party_mode == "hold")
        if hold and self.player.party_mode == "hold":
            return near, members, notes, formed
        if hold:                                          # (f651) at a camp, one held back alone arrives later with the reserves
            back = {f"ally_{m['id']}" for m in party if m.get("held_at")}
            return near + [f for f in members if f.id not in back], [f for f in members if f.id in back], notes, formed
        return near + members, [], notes, formed

    def begin(self, spec: FightSpec) -> tuple[combat.Combat, Opening]:
        """The fight built: the player's fighter from the character (a named spell cast within its days not ready), the allies and the
        foes, the serial drawn once (f500), the ground, the bound summon, everyone placed; the buffs readied before the first blow and
        the surprise a stealthy approach earns; the opening events; the odds (combat.danger, kept across a restart by asked.compute);
        a script's setup; the row saved. Returns the fight and the Opening the telling may tell."""
        if spec.characters:
            self.characters = list(spec.characters)
        c = self.characters[0]
        now = self.now()
        mes = []
        for i, ch in enumerate(self.characters):          # (f508) a player fighter a character; the first is "player"
            me = combat.fighter_from_character(ch, "player" if i == 0 else ch.id)
            me.mercy_ref = self.mercy_target(ch)
            spells.lock_days(me, ch, now)                 # (f397) a named spell cast within its days is not ready this fight
            mes.append(me)
        fight = combat.Combat(fighters=mes + list(spec.allies) + list(spec.enemies), players=[m.id for m in mes], place=spec.place,
                              conditions=list(spec.conditions), purpose=spec.purpose, floor_holder=spec.floor_holder)
        fight.record = True                 # keep a breakdown of every blow for the window's combat log
        combat.fight_key(fight)             # (f500) the fight's serial, drawn once here from the ids stream: never by an estimate's copy, never
        #                                     by a mark read before the first blow, so the dice after it are the same whatever is estimated
        fight.battlefield = spec.battlefield
        if spec.duel:
            fight.duel, fight.no_rewards = True, True
        for x in [x for x in fight.fighters if not combat.stands(fight, x)]:
            combat.leave(fight, x, "gone")   # (f771) the door: who may not stand in a trial of rank waits outside
        fight.ally_reserves = [a for a in spec.later if combat.stands(fight, a)]
        self.bind_keepers(fight, starting=True)
        fight.ally_arrive = party_rules.P["hold_arrival_round"]
        fight.gentle = pools.mechanic(c, "gentle_approach") is not None
        fight.reserves = list(spec.reserves or [])
        fight.reinforce_every, fight.reinforce_count, fight.reinforce_from = spec.wave
        summons.join_bound(fight, c)         # the Bound summon walks in with them, whole (unless it was unmade and not yet made again)
        battlefield.place_fighters(fight, spec.posts)
        notes = []
        if spec.initiated and not spec.duel:
            notes += combat.prebuff(fight, list(spec.prebuffs), self.dice)   # the player picked the moment: their buffs go up first (f247, f248)
            if spec.stealth:                 # they crept up on it: stealth decides surprise (a camp rolls its own)
                if spec.stealth in ("success", "strong success"):
                    caught = combat.surprise(fight)
                    if caught:
                        combat.tell(fight, ", ".join(combat.who(e) for e in caught) + (" never see" if len(caught) > 1 else " never sees")
                                    + " you coming - caught unaware")
                else:
                    combat.tell(fight, "they see you coming at the last moment - no surprise")
        combat.opening(fight, self.dice)
        events = list(fight.story)                        # the opening blows are logged, not narrated with figures
        fight.log, fight.story = [], []
        label, rate = asked.compute(f"danger:{fight.serial}", lambda: combat.danger(fight))   # (f500) eighty fights simulated once a line:
        if spec.prepare:                                                                       # an operation run again finds the estimate kept
            spec.prepare(fight)              # a scripted fight sets itself up after the estimate, so the estimate is of the fight as it looks
        fight.shown_from = fight.fact_seq    # (f817) the opening's and a prepare's facts keep their words; their log is never printed: no recap of them
        self.know(fight)                     # (f853) an order on the fight's first turn names its ally as known
        self.save(fight, spec.creature.name)
        self._publish(FightBegun(minute=now, serial=fight.serial, place=self.player.location,
                                 foes=tuple(e.name for e in spec.enemies), count=len(spec.enemies)))
        return fight, Opening(label, rate, events, notes)

    @staticmethod
    def row(fight: combat.Combat, creature: str) -> str:
        data = fight.model_dump(mode="json")                # (f497) by the fields' types:
        # a fighter's float left as the int it was given (bleed 0, armor 0) is written 0.0 live as it is resumed, so a round run again from
        # the resumed row saves the row its first attempt would have (the digests of a stood-down round and a straight one agree)
        if data.get("purpose") is None:
            data.pop("purpose", None)                       # (f765) a fight for nothing beyond itself writes the row it always wrote
        if not data.get("facts") and not data.get("fact_seq"):
            data.pop("facts", None)                         # (f809) and a fight with no fact yet, the row it wrote before facts
            data.pop("fact_seq", None)
        if not data.get("rounds_fought"):
            data.pop("rounds_fought", None)                 # (f813) and a fight not over, the row it wrote before the figure
        if not data.get("shown_from"):
            data.pop("shown_from", None)                    # (f817) and a fight with no opening fact, the row it wrote before
        if not data.get("known_as"):
            data.pop("known_as", None)                      # (f842, f853) and a fight with no one known by look or name, the row it wrote before
        if not data.get("floor_holder"):
            data.pop("floor_holder", None)                  # (f863) and a fight whose floor no one holds, the row it wrote before
        return json.dumps({"creature": creature, "fight": data})

    @staticmethod
    def purpose_of(raw: str | None) -> combat.Purpose | None:
        """(f765) What a saved fight was for, read from its row whatever the row's shape, so a fight let go of at load can hand it on;
        None when there is no row, the row says nothing of it (the bare notice "1"), or it does not read (a damaged row loses it with
        the fight). A row that is not JSON is CombatScene.resume's to write down; a purpose there that does not read is written here."""
        if not isinstance(raw, (str, bytes)) or not raw:
            return None
        try:
            row = json.loads(raw)
        except ValueError:
            return None
        fight = row.get("fight") if isinstance(row, dict) else None
        given = fight.get("purpose") if isinstance(fight, dict) else None
        if not given:
            return None
        from engine import crashlog
        with crashlog.carried("what a let-go fight was for (it does not read, and goes with the fight)"):   # (f781) lost, never silently
            return combat.Purpose.model_validate(given)
        return None

    @staticmethod
    def apart(row: str, stored: str | None, most: int = 8) -> list[str]:
        """(f760) Where a fight's row and the one stored differ, as paths into the row (".fight.shown"), the first `most`; [] when the two
        are the same text."""
        if row == stored:
            return []
        if stored is None:
            return ["a fight with no row"]
        out: list[str] = []

        def walk(a, b, path: str) -> None:
            if len(out) >= most:
                return
            if isinstance(a, dict) and isinstance(b, dict):
                for k in sorted(set(a) | set(b)):
                    walk(a.get(k), b.get(k), f"{path}.{k}")
            elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
                for i, (x, y) in enumerate(zip(a, b)):
                    walk(x, y, f"{path}[{i}]")
            elif a != b:
                out.append(path)
        try:
            walk(json.loads(row), json.loads(stored), "")
        except ValueError:
            return ["a row that does not read"]
        return out or ["the same fight, written otherwise"]

    def save(self, fight: combat.Combat, creature: str) -> None:
        self.store.save_combat(self.row(fight, creature))

    @staticmethod
    def resume(raw: str) -> tuple[combat.Combat | None, str, str]:
        """The fight from its saved row: (fight, the creature's name, ''), or (None, '', why) for a row that cannot be read, which the
        caller lets go of with its reason (the fight is lost, never the game)."""
        try:
            data = json.loads(raw)                         # (f499) what the fight remembers of itself (its marks, what was read, who was tamed) is in the row
            shape = data["fight"].get("version")
            if shape != combat.SHAPE:                      # (f507) an older or stranger shape is never read in part
                return None, "", f"a fight of another shape ({shape}; this game's is {combat.SHAPE})"
            row, old = data["fight"], data["fight"].pop("mentor_known", None)
            if old and not row.get("known_as"):             # (f853) a row from before the map: her names, read into it
                her = ((row.get("mentor_ally") or {}).get("identity") or {}).get("id") or combat.MENTOR
                row["known_as"] = {fid: {her: label} for fid, label in old.items()}
            if row.get("mentor") and not row.get("floor_holder"):     # (f863) a row from before the holder: the one floor there was is hers
                from engine import mentor
                row["floor_holder"] = mentor.M["npc"]["id"]
            for gone in ("mentor_in", "mentor_line", "mentor_saved"):     # (f1059) an older row still holds them; no fight does
                row.pop(gone, None)
            return combat.Combat(**row), data["creature"], ""
        except Exception as e:                             # a damaged row: a half-written save, a shape an older game wrote
            return None, "", f"{type(e).__name__}: {e}"

    # ---------- a round

    def orders(self, fight: combat.Combat, who: list, kind: str, target: str, by: str = "") -> Told:
        """An order to the party: one order a turn is one command, even to the whole party. Returns who was told and the problems, and
        whether the line stops there (an order already given this turn). (f853) by: the ordering character's fighter id."""
        told, problems = [], []
        self.know(fight)                                  # (f853) the line given names each ally as they are known now
        for a in who:
            problem = combat.give_order(fight, a, kind, target, same_command=bool(told), by=by)
            if problem:
                problems.append(problem)
                if "already given" in problem:
                    return Told(told, problems, True)
                continue
            told.append(a)
        return Told(told, problems)

    def round(self, fight: combat.Combat, intent: RoundIntent) -> RoundOutcome:
        """One player turn, and everyone else's when it ends the round: the action the intent names (a step or a movement alongside it,
        an ability, a move, a defence, an interposing, a flight, a taming, an improvisation, a plain attack), the round finished, the
        hires who went down decided. Words are a free action (kind 'talk'); so is a movement used on its own (kind 'free')."""
        f = fight
        p = f.get(intent.actor) if intent.actor else f.player
        if p is None or f.over or f.waiting_for() not in ("", p.id):
            return RoundOutcome("refused", [], [])
        move = next((m for m in p.moves if m.id == intent.ability), None) if intent.kind == "ability" else None
        deferring = move is not None and move.martial_form == "defer"
        if deferring and (not combat.can_defer(f, p) or intent.movement or intent.step):
            return RoundOutcome("refused", [martial.FORMS["defer"]["whole_turn"]], [])
        why = self.refused(f, intent)
        if why:                                           # (f814) a move the fighter cannot make: said, and no round is played
            return RoundOutcome("refused", [why], [])
        quarry = None
        if intent.merciful:
            quarry, why = self.merciful_strike(f, p, intent, move)
            if why:
                return RoundOutcome("refused", [why], [])
        if intent.kind in combat.WAYS_OUT and combat.way_barred(f, intent.kind):   # (f847) a way out the fight forbids is never tried
            from engine import ground_words                    # the flight's reason is the pane's line; words' is the scene's to say (hers)
            return RoundOutcome("refused", [ground_words.say("no_flight")] if intent.kind == "flee" else [], [])
        self.know(f)                                      # (f842, f853) every round's door: who each ally is to each one fighting, by the cast
        notes: list[str] = []
        f.log, f.story, f.told = [], [], []
        f.hits = [h for h in f.hits if h["round"] == f.round] if p.extra_action else []
        for hit in f.hits:
            hit["told"] = True                             # (c118) the recap keeps both choices; only new blows belong to this telling
        facts.trim(f)                                      # (f809) the fight's facts held to their cap, at the turn's start only
        target = quarry or f.get(intent.target)
        if intent.kind != "interpose" and (not target or not any(e is target for e in f.enemies())):     # (f774) never a foe turned
            target = battlefield.closest(f, p, f.enemies())
        if intent.kind == "talk":
            outcome = self._talk(f, p, target, intent)
            if not outcome.problem:
                combat.note_free_action(f, p)
            return outcome

        again = p.counters.pop("acting_again", None)       # a movement used on its own: this is the same turn's action
        if not again and not combat.start_turn(p, f, self.dice):
            p.extra_action = ""                            # (c118) a lost turn loses all its actions
            why = combat.turn_lost(f, p)                   # (f815) one reading of why, the pane's Ground's too
            p.counters.pop("cast_turn", None)              # a charged spell going off (or breaking) is the whole turn
            if why not in ("charged", "down"):             # (f768, f769) a fall is the fall step's to tell; one gone has no turn to lose
                facts.write(f, "turn_lost", p, None, "lost", why=why, line=f"{p.name} is unable to act")             # (f810)
                combat.tell(f, "you try to act, but your body will not answer")
        elif deferring:
            combat.act_ability(f, p, move, None, self.dice)
        elif self.alongside(f, p, intent, target, notes):
            pass                                          # the movement was the whole of what they did: the action is still to come
        elif not p.counters.get("moved_now") and self.apply_step(f, p, intent, target):
            pass                                          # the step took the whole round (the movement law); the action waits
        elif quarry is not None:
            previous = p.mercy_ref
            p.mercy_ref = quarry.quarry_ref
            try:
                if not combat.in_fight(f, quarry):
                    notes.append("Your quarry is already out of the fight.")
                elif move:
                    problem = combat.act_ability(f, p, move, quarry, self.dice, zone=intent.zone)
                    if problem:
                        notes.append(problem)
                else:
                    combat.act_attack(f, p, quarry, self.dice)
            finally:
                p.mercy_ref = previous
        elif intent.kind == "ability":
            binder = self.binding_ability(move)
            problem = None
            if binder:
                self.try_bind(f, move, binder, target, notes, p)
            else:
                give = self.buff_recipients(f, move, intent.buff_for, notes) if move and move.effect != "mobility" else \
                    ([a for a in [self.movement_ally(f, intent)] if a] or None)
                problem = combat.act_ability(f, p, move, target, self.dice, give=give, zone=intent.zone) if move else "You don't know that ability."
            if problem and martial.ground_aim(move):
                notes.append(problem)
            elif problem:
                notes.append(problem + " You attack instead.")
                combat.act_attack(f, p, target, self.dice)
        elif intent.kind == "move":
            combat.act_move(f, p, intent.move or "closer", target, zone=intent.zone)
        elif intent.kind == "defend":
            combat.act_defend(f, p)
        elif intent.kind == "interpose":
            combat.act_interpose(f, p, self.ward_for(f, intent, p))
        elif intent.kind == "flee":                       # (f847) a fight that forbids it never comes here (way_barred, above)
            combat.act_flee(f, self.dice, p)
        elif intent.kind == "tame":
            c = self.player.character
            binder = taming.binder(c) if not c.uses_companions else None
            move = next((m for m in p.moves if binder and m.id == binder.id), None)
            if move:
                self.try_bind(f, move, binder, target, notes, p)
            else:
                self.try_tame(f, target, notes, p)
        elif intent.kind == "other":
            combat_improv.resolve(f, p, target, intent.summary or intent.words, self.dice, intent.effect)
        else:
            combat.act_attack(f, p, target, self.dice)

        if intent.kind != "flee":
            f.player_acted = True
        if not f.over and combat.won(f):
            f.set_over("victory")
        p.counters.pop("moved_now", None)
        if p.counters.pop("free_action", None) and not f.over:   # a movement on its own did not use the action - the player acts again
            return RoundOutcome("free", notes + f.told, [])     # (f661) what the engine did beside what was asked, said to the player
        if not deferring and p.extra_action == "next_turn" and not f.over and combat.takes_turn(f, p):
            p.extra_action = "remaining"
            p.counters["acting_again"] = 1
            killed = self.hires_down(f)
            return RoundOutcome("free", [*notes, *f.told, martial.FORMS["defer"]["remaining"]], killed)
        if not deferring:
            p.extra_action = ""
        if not f.over:
            combat.finish_round(f, self.dice)
        if deferring and p.extra_action == "next_turn" and not f.over:
            notes.append(martial.FORMS["defer"]["earned"])
        notes += f.told                                   # (f661, f663) the round's lines for the player, the foes' turns among them
        killed = self.hires_down(f)
        self._publish(RoundFought(minute=self.now(), serial=f.serial, round=f.round, over=f.over))
        return RoundOutcome("round", notes, killed, over=f.over)

    @staticmethod
    def zones_for(f: combat.Combat, actor: str = "") -> list:
        """(f828) The zones the move's rule lets this fighter go to now (the intent's actor; the fight's first player fighter when none)."""
        from engine import ways
        p = (f.get(actor) if actor else None) or f.player
        return [w for w in ways.ways(f, p.id) if w.ok] if p is not None else []

    def turn_ahead(self, f: combat.Combat, fid: str) -> combat.TurnAhead:
        """(f815) This fighter's turn as it will begin, with this fight's die (engine/combat.py turn_ahead): the one copy refused()
        judges a move on and the pane's Ground reads."""
        p = f.get(fid)
        return combat.turn_ahead(f, fid, self.dice, again=bool(p is not None and p.counters.get("acting_again")))

    @staticmethod
    def ward_for(f: combat.Combat, intent: RoundIntent, p):
        """The ally fighter p's interpose is for: the one named, by id or name, wherever they stand; else the most hurt of those p can
        shield; None when there is none."""
        return next((a for a in f.allies() if a.id == intent.target), None) or \
            next((a for a in f.allies() if intent.target and intent.target.lower() in a.name.lower()), None) or \
            min((a for a in f.allies() if combat.can_shield(p, a)), key=lambda a: a.hp / max(1, a.max_hp), default=None)

    def unshielded(self, f: combat.Combat, intent: RoundIntent) -> str:
        """(f838) Why an interpose cannot be made, asked of the turn as it will begin (Shield Ally's words); '' when it can."""
        from engine import movement
        p = (f.get(intent.actor) if intent.actor else None) or f.player
        if p is None:
            return ""
        ahead = self.turn_ahead(f, p.id)
        begun = ahead.fight if not ahead.lost else None
        if begun is None:
            return ""
        me = begun.get(p.id)
        return "" if combat.can_shield(me, self.ward_for(begun, intent, me)) else movement.NO_ALLY_NEAR

    def refused(self, f: combat.Combat, intent: RoundIntent) -> str:
        """(f814) Why the acting fighter cannot make this move as its action, asked of the turn as it will begin; '' when it can or may."""
        from engine import martial, ways
        if intent.kind == "ability":
            p = (f.get(intent.actor) if intent.actor else None) or f.player
            move = next((m for m in p.moves if m.id == intent.ability), None) if p else None
            if martial.ground_aim(move):
                ahead = self.turn_ahead(f, p.id)
                if not ahead.lost:
                    begun = ahead.fight
                    by = begun.get(p.id)
                    return combat.can_use(by, move, begun) or martial.ground_refusal(begun, by, intent.zone)
            return ""
        if intent.kind == "interpose":
            return self.unshielded(f, intent)
        if intent.kind != "move" or intent.movement:
            return ""
        p = (f.get(intent.actor) if intent.actor else None) or f.player
        if p is None:
            return ""
        aim = f.get(intent.target) if intent.target else None
        if not aim or not any(e is aim for e in f.enemies()):
            aim = battlefield.closest(f, p, f.enemies())
        if not intent.zone and intent.move != "high_ground" and not ways.frozen(p) and not p.curses:
            return ""                                     # closing in or back fails only frozen, and only a curse's blow freezes at a turn's start
        ahead = self.turn_ahead(f, p.id)
        begun = ahead.fight if not ahead.lost else None
        if begun is None:
            return ""
        aim_id = aim.id if aim is not None else ""
        if intent.zone and intent.zone != begun.get(p.id).zone_id:      # (f828) a named zone, judged as act_move will judge it
            w = ways.way(begun, p.id, intent.zone, aim_id)
            if w.ok:
                return ""
            if w.why != "frozen":
                from engine import features, told
                zone = begun.battlefield.zones.get(intent.zone) if begun.battlefield is not None else None
                return told.say("zone_not_near", f.round, zone=zone.name) if zone is not None else features.F["refused"]["unknown"]
        else:
            w = ways.form_way(begun, p.id, intent.move or "closer", aim_id)
            if w.ok or w.why not in ("no_high_ground", "frozen"):
                return ""
        said = combat.no_high_ground(p) if w.why == "no_high_ground" else f"{combat.who(p)} {battlefield.FROZEN}"
        return said[:1].upper() + said[1:] + "."

    def _talk(self, f: combat.Combat, p, target, intent: RoundIntent) -> RoundOutcome:
        """Words are a free action: the fight waits for the player's real move afterwards. Challenger: the words were a call to single
        combat, and it was answered."""
        if combat_perks.challenge(f, intent.words, self.dice):
            return RoundOutcome("talk", [], [])
        problem = parley.attempt(f, target, intent.approach, self.player.character, self.dice, p)
        if problem:
            return RoundOutcome("talk", [], [], problem=problem)
        if combat.won(f):
            f.set_over("victory")
        return RoundOutcome("talk", [], [], over=f.over)

    def hires_down(self, fight: combat.Combat) -> list:
        """Hired companions who have just gone down: whether each is dead is decided now (kept on them until the fight is over), so the
        narration shows it as it happens and those who saw it can react at once. Returns (member, by whom) for those killed; the
        survivors keep who fell, where and by whose doing (engine/party.py mourn)."""
        f = fight
        killed = []
        for m in self.player.party:
            if not m.get("permanent") or m.get("npc"):
                continue
            a = f.get(f"ally_{m['id']}")
            if a is None:
                continue
            if a.alive:                                     # standing: any fate left from a fight that ended some other way is stale
                m.pop("down_fate", None)
                continue
            if m.get("down_fate"):                          # already decided when they went down
                continue
            by = f.felled_by.get(a.id, "")                  # (f412, f768) whoever caused the fall, as the story names them
            unstruck = a.counters.get("fell_to")            # (f768) a fall that was no blow on them: a poison, a burn, a share, a curse
            if self.party.decide_down(m, self.dice, in_fight=True) == "dead":
                a.counters["dead"] = 1                      # beyond any healing: a Rescue cannot raise the dead
                combat.tell(f, (f"{a.name} does not get up again: {a.name} is dead" if unstruck else
                                f"{a.name} takes a killing blow{' from ' + by if by else ''} and does not get up: {a.name} is dead")
                               + (f" (killed by {by}, not by you)" if by and by != "you" else ""))
                killed.append((m, by))
                place = getattr(f, "place", "")
                how = (f" by {by}" if by and by != "you" else "") + (f" at {place}" if place else "")
                party_rules.mourn(self.player.party, m, self.now(), self.player.location, how)
            else:
                combat.tell(f, entities.gendered((f"{a.name} goes down and lies still: alive, but " if unstruck else
                                                  f"{a.name} goes down hard{' under ' + whose_blow(by) if by else ''} and lies still: alive, but ")
                                                 + "out of the fight, and they will have to be carried",           # (f422) in their own pronoun
                                                 party_rules.pronoun_of(m, self.store.meta.seed, self.player.party_used)))
        return killed

    def buff_recipients(self, f: combat.Combat, move, wish: str, notes: list) -> list | None:
        """Who a blessing or a heal goes on: the player (default) or one ally - single-target (f217, f219). A Rescue may name a fallen
        ally: they are the one creature a heal can reach on the ground."""
        if move.effect not in ("buff", "healing") or not wish or wish == "self":
            return None
        allies = f.allies()
        if move.effect == "healing" and getattr(move, "heal_form", "") == "rescue":
            allies = allies + [a for a in f.fighters if a.side == "ally" and not a.alive and not a.counters.get("dead")]
        if wish == "all":
            notes.append(f"{move.name} falls on one at a time - name who it is for. You cast it on yourself.")
            return None
        one = next((a for a in allies if a.id == wish or a.name.lower() == wish.lower()), None)
        return [one] if one else None

    def binding_ability(self, move):
        """The character's Bind a Beast ability if this move is it."""
        if not move:
            return None
        return next((a for a in self.player.character.actives if a.id == move.id and a.field_use == "bind_beast"), None)

    def try_bind(self, f: combat.Combat, move, ability, target, notes: list, who=None) -> None:
        """Bind a Beast: a taught ability, once a day, odds set by the creature and the ability's tier; the bond is permanent."""
        c = self.player.character
        p = f.player
        creature = self.world.bestiary.get(target.creature)
        wait = field_rules.ready_in(self.player.field, ability, self.now())
        problem = taming.bind_check(c, target, creature) or combat.can_use(p, move, f) or \
            (f"{ability.name} needs {clock.describe_duration(wait)} more before you can do it again." if wait else "")
        if problem:
            notes.append(problem + " You attack instead.")
            combat.act_attack(f, p, target, self.dice)
            return
        cost = combat.cost_of(p, move, f)
        paid0 = (p.mana, p.stamina)
        if move.resource == "stamina":
            p.stamina -= cost
        else:
            p.mana -= cost
        act = facts.write(f, "ability", p, target, "used", what=move.id, why="bind",                   # (f810) the binding and its cost
                          figures={k: v for k, v in (("paid_mana", p.mana - paid0[0]), ("paid_stamina", p.stamina - paid0[1])) if v})
        field_rules.start_cooldown(self.player.field, ability, self.now())
        if self.dice.random() < taming.bind_chance(c, target, creature, ability.tier):
            comp = taming.bind(c, creature, target.name)
            from engine import quarry_evidence
            quarry_evidence.became_companion(self.store, c.id, target, comp)
            f.tamed.append(comp.name)
            combat.leave(f, target, "gone", by=who, why="bound",                  # (f809) the leaving's fact carries the line
                         line=f"{f.player.name} binds {target.name} with {ability.name}; it is now a companion")
            combat.tell(f, f"{target.name} stops fighting and settles beside you - it is yours now ({comp.name}, a new companion)")
            notes.append(f"{comp.name} is bound to you as a companion.")
        else:
            facts.settle(f, act, "resisted", f"{f.player.name} tries to bind {target.name} with {ability.name}, but it will not yield")
            combat.tell(f, f"you reach for {target.name} with {ability.name}, but it breaks free and snaps at you")

    def try_tame(self, f: combat.Combat, target, notes: list, who=None) -> None:
        c = self.player.character
        creature = self.world.bestiary.get(target.creature)
        problem = taming.check(c, target, creature)
        if problem:
            notes.append(problem + " You attack instead.")
            combat.act_attack(f, f.player, target, self.dice)
            return
        if self.dice.random() < taming.chance(c, target, creature):
            comp = taming.bind(c, creature, target.name)
            from engine import quarry_evidence
            quarry_evidence.became_companion(self.store, c.id, target, comp)
            f.tamed.append(comp.name)
            combat.leave(f, target, "gone", by=who, why="tamed",                  # (f809) the leaving's fact carries the line
                         line=f"{f.player.name} tames {target.name}; it is now a companion")
            combat.tell(f, f"{target.name} stops fighting and settles beside you - it is yours now ({comp.name}, a new companion)")
            notes.append(f"{comp.name} is bound to you as a companion.")
        else:
            facts.write(f, "ability", who, target, "resisted", why="tame",                                  # (f810)
                        line=f"{f.player.name} tries to tame {target.name}, but it will not yield")
            combat.tell(f, f"you reach for {target.name}, but it will not yield and snaps at you")

    def alongside(self, f: combat.Combat, p, intent: RoundIntent, target, notes: list) -> bool:
        """A movement ability used on the way (engine/movement.py): it resolves first, and the turn's action follows. Returns True when
        the movement was all the player did, so the action is still theirs to take (the round waits for it). A whole-turn movement
        is not handled here: it is the turn's ability."""
        from engine import movement
        mid = intent.movement or (intent.ability if intent.kind == "ability" else "")
        move = next((m for m in p.moves if m.id == mid and m.effect == "mobility"), None)
        if move is None or movement.whole_turn(move):
            return False
        alone = not intent.movement
        if move.movement == "shift":
            ranged = p.reach == "ranged" or (intent.kind == "ability" and any(m.id == intent.ability and m.reach in ("ranged", "area")
                                                                                for m in p.moves))
            if intent.step == "withdraw" or ranged:
                p.counters["shift_back"] = 1
        ally = self.movement_ally(f, intent)
        problem = combat.act_ability(f, p, move, target, self.dice, give=[ally] if ally else None)
        p.counters.pop("shift_back", None)
        if problem:
            notes.append(problem)
            return False if not alone else self.act_again(p)
        p.counters["moved_now"] = 1
        return self.act_again(p) if alone else False

    @staticmethod
    def act_again(p) -> bool:
        p.counters["free_action"] = 1
        p.counters["acting_again"] = 1
        return True

    @staticmethod
    def movement_ally(f: combat.Combat, intent: RoundIntent):
        for key in (intent.target, intent.buff_for):
            a = next((x for x in f.allies() if key and (x.id == key or key.lower() in x.name.lower())), None)
            if a is not None:
                return a
        return None

    def apply_step(self, f: combat.Combat, p, intent: RoundIntent, target) -> bool:
        """The step that rides along with an action, priced by the movement law: toward the fight is free; away costs the round
        (parting blows and all) unless your own line covers you; in heavy armor, moving is the round's work either way.
        Returns True when the step consumed the action."""
        if not intent.step or intent.kind in ("move", "flee", "talk"):
            return False
        return combat.ride_step(f, p, intent.step, target, self.dice)      # (f815) the engine's, so the pane plays the same step

    # ---------- a draught

    def item_for(self, fight: combat.Combat, name: str, target=None, *, lot_uid=None, clause=None) -> tuple[Item | None, str]:
        """The consumable a line names, usable in a fight, or why not. 'give Maren a healing draught': the whole line is the name."""
        c = self.player.character
        if lot_uid is not None:
            item = inventory.by_uid(c.inventory, lot_uid)
        else:
            choice = inventory.select_lot(c.inventory, name, clause=clause, world=self.world)
            if choice.item is None and not choice.refusal and not choice.unavailable and target is not None:
                # (c273) A request for aid may imply a healer, but its recipient cannot choose between distinct lots.
                if healer := inventory.fight_healer(c.inventory):
                    choice = inventory.select_lot(c.inventory, healer.name, clause=clause, world=self.world)
            if choice.refusal:
                return None, choice.refusal
            item = choice.item
        if not item or inventory.by_uid(c.inventory, item.uid) is None or not item.good or not inventory.GOODS[item.good].combat:
            return None, "You have nothing like that to use in a fight."
        return item, ""

    def use_item(self, fight: combat.Combat, item: Item, target=None, frugal: bool = False, who=None, *,
                 outcome: dict | None = None, exact=False) -> tuple[list, object]:
        """Use a consumable mid-fight, on yourself or on a party member; `frugal` keeps it (Frugal Hands, the scene's roll). Returns the
        figures of what it restored or cured (the records the window explains) and the good."""
        c, f = self.player.character, fight
        self.know(f)                                      # (f853) the line of the hand-over names its ally as they are known now
        p = target or f.player
        g = inventory.GOODS[item.good]
        used = item if frugal else inventory.take_item(c.inventory, item, 1, exact=exact)
        changes = {}
        shield_before = p.shield
        pools_now = {"health": ("hp", "max_hp"), "mana": ("mana", "max_mana"), "stamina": ("stamina", "max_stamina")}
        figures = []
        for pool, pct in g.restores.items():
            cur, top = pools_now[pool]
            before, maximum = getattr(p, cur), getattr(p, top)
            shielded = 0
            if pool == "health":
                gained, shielded = combat_perks.mend(f, f.player, p, maximum * pct / 100)
            else:
                setattr(p, cur, min(maximum, before + maximum * pct / 100))
                gained = round(getattr(p, cur) - before)
                if getattr(p, cur) != before:
                    facts.write(f, "heal", who, p, "restored", what=g.name, figures={pool: getattr(p, cur) - before})   # (f810)
            rec = combat.new_heal(f, p, f"uses {g.name} on", pool, gained, [
                [g.name, f"restores {pct:g}% of {'your' if p is f.player else p.name.split()[0] + chr(39) + 's'} maximum {pool} ({round(maximum)})"],
                [f"{pool} before and after", f"{round(before)} to {round(getattr(p, cur))}"]]
                + ([["barrier (Overabundance)", f"+{shielded}"]] if shielded else []))
            figures.append(rec or {"id": "", "figure": f"(+{gained} {pool})"})
            changes[pool] = {"before": before, "after": getattr(p, cur)}
        cured = [st for st in g.cures if st in p.statuses]
        for st in cured:
            effects.lose(f, p, st, "cured")
        if cured:
            rec = combat.new_heal(f, p, f"uses {g.name} on", "", 0, [[g.name, f"cures {', '.join(cured)}"]])
            if rec:
                rec["figure"] = f"(cured {', '.join(cured)})"
            figures.append(rec or {"id": "", "figure": f"(cured {', '.join(cured)})"})
        facts.write(f, "item", who, p, "used", what=g.name,                                                  # (f810) the draught's fact
                    line=f"{f.player.name} uses {g.name}" + ("" if p is f.player else f" on {p.name}"))
        if outcome is not None:
            outcome.update(item=used.uid, good=used.good, consumer=p.id, consumed=not frugal, pools=changes, cured=cured)
            if used.uid != item.uid:
                outcome["source_item"] = item.uid
            if p.shield != shield_before:
                outcome["shield"] = {"before": shield_before, "after": p.shield}
        return figures, g

    # ---------- the character and the fighter

    def refresh(self, fight: combat.Combat) -> str:
        """The character changed in the middle of a fight (an attribute point spent): each player fighter rebuilt from its character
        by the one Character -> Fighter step (combat.rebuild, f508), which keeps what the fight itself did. Returns sync's note."""
        for c, p in self.cast(fight):
            combat.rebuild(p, c)
        return self.sync(fight)

    def sync(self, fight: combat.Combat) -> str:
        """The one Fighter -> Character path, at a round's commit, for every player fighter (f508): the pools, a named spell's day (f397),
        the blessing spent. Returns the note for the player ('' when there is none)."""
        note = ""
        for c, p in self.cast(fight):
            c.health, c.stamina, c.mana = float(p.hp), float(p.stamina), float(p.mana)
            for mid in p.counters.pop("day_cast", []):      # (f397) a named spell cast: the day is kept, for its cooldown in days
                c.spell_days = {**c.spell_days, mid: self.now()}
            if c.orenna_breath and not p.breath:
                c.orenna_breath = False
                from engine import orenna
                note = note or orenna.O["blessing"]["spent"]
        return note

    # ---------- the end

    def close(self, fight: combat.Combat) -> Ending:
        """The fight is over: the row dropped, the minutes it took, who fell. A trial of rank (duel): nobody dies, the blades were pulled,
        the pools written back, and what it did to each character's Bound summon (companions_after). FightEnded published."""
        f = fight
        c = self.player.character
        if f.duel:
            for x in f.fighters:
                if x.alive and x.hp < 1:
                    hp0 = x.hp
                    x.hp = 1
                    facts.write(f, "heal", None, x, "restored", why="trial_called", figures={"hp": x.hp - hp0})   # (f810)
            note = self.sync(f)
            self.store.save_combat(None)
            minutes = max(1, math.ceil(f.round * combat.RULES["round_seconds"] / 60))
            self._publish(FightEnded(minute=self.now(), serial=f.serial, outcome=f.over, duel=True))
            notes = ([note] if note else []) + self.companions_after(f, set())    # (f771) summons stand in a trial: its end writes the bond
            return Ending(f.over, minutes, [], [], [], duel=True, notes=notes)
        needs.fight(c)
        self.store.save_combat(None)                        # (f499) what the fight remembered of itself goes with its row
        minutes = max(1, math.ceil(f.round * combat.RULES["round_seconds"] / 60))
        dead = [e for e in f.fighters if e.side == "enemy" and not e.alive]
        fallen = [a for a in f.fighters if a.side == "ally" and a.id.startswith("ally_") and not a.alive]
        self._publish(FightEnded(minute=self.now(), serial=f.serial, outcome=f.over, dead=tuple(combat.who(e) for e in dead),
                                 fallen=tuple(a.id for a in fallen)))
        return Ending(f.over, minutes, dead, fallen, [a.id for a in fallen])

    def end(self, fight: combat.Combat, fallen: list, won: bool, hard: bool) -> "Aftermath":
        """(f508) The one writer of what a fight leaves on the party's record: each hire who went down decided (carried out, buried or
        killed) and mourned, each survivor's wounds and mana remembered on their row (engine/party.py after_fight, mana_frac), the
        fights counted, the last fight kept for the talk after it; then the companions who fell and the bound summon
        (companions_after). The notes for the player, in the order they were told, and who came through, for the scene's own work
        (habits, banter, what the pair saw)."""
        party = self.player.party
        ids = {a.id for a in fallen}
        by_id = {a.id: a for a in fight.fighters}
        notes, seen, changed, died = [], [], False, []
        now = self.now()
        for m in list(party):
            if m.get("npc"):
                continue
            fid = f"ally_{m['id']}"
            if fid in ids:
                if m.get("permanent"):                           # decided the moment they went down (combat), else now, after the fact
                    fate = self.party.decide_down(m, self.dice, in_fight=False)
                    if fate == "carried":
                        m.pop("down_fate", None)
                        seen.append((m, 0.05))
                        notes.append(f"{m['name']} is carried out of the fight, badly hurt but alive.")
                        continue
                    party_rules.mourn(party, m, now, self.player.location, f" at {fight.place}" if fight.place else "")
                    self.party.bury(m)
                else:
                    self.party.kill(m)                           # an old-style hireling who went down does not get back up
                died.append(m["id"])
                notes.append(f"{m['name']} has fallen.")
                changed = True
            elif m.get("permanent") and fid in by_id:
                a = by_id[fid]
                seen.append((m, a.hp / a.max_hp if a.max_hp else 1.0))
                if getattr(a, "max_mana", 0):                    # (f400) a hire who casts carries what mana is left into the next fight
                    m["mana_frac"], m["mana_at"] = max(0.0, a.mana / a.max_mana), now
        notes += party_rules.after_fight(seen, won, hard, now)
        for m, _ in seen:
            m["fights_total"] = m.get("fights_total", 0) + 1
        if seen or ids:
            carried_ids = {f"ally_{m['id']}" for m, _ in seen}
            self.player.party_last_fight = {"minute": now, "won": won, "hard": hard,
                                            "hurt": [m["name"] for m, frac in seen if frac < 0.6], "carried": [m["name"] for m, frac in seen if frac <= 0.05],
                                            "hurt_ids": [m["id"] for m, frac in seen if frac < 0.6], "carried_ids": [m["id"] for m, frac in seen if frac <= 0.05],
                                            "fallen": [a.name for a in fallen if a.id.startswith("ally_") and a.id not in carried_ids],
                                            "fallen_ids": [a.id[len("ally_"):] for a in fallen if a.id.startswith("ally_") and a.id not in carried_ids]}
        if changed or seen:
            self.store.save_player(self.player)
        notes += self.companions_after(fight, {a.id for a in fallen if a.id.startswith("ally_")})
        return Aftermath(notes, seen, bool(ids), changed, died)

    def companions_after(self, fight: combat.Combat, fallen_ids: set) -> list:
        """A companion who went down is out for a day, and may not survive. What the fight did to each character's Bound summon is
        written back from that character's own fighter (engine/summons.py after_fight). Returns the notes for the player."""
        c = self.player.character
        notes = []
        for ch, me in self.cast(fight) if isinstance(fight, combat.Combat) else ():   # (f749) each bond from its own fighter; a stand-in has none
            note = summons.after_fight(ch, fight, me)
            if note:
                notes.append(note)
        if notes:
            self.store.save_player(self.player)
        rules = combat.RULES["creatures"]["companion_fall"]
        changed = False
        now = self.now()
        last = getattr(self.player, "party_last_fight", None)
        last = last if (last or {}).get("minute") == now else None
        for comp in c.companions:
            if f"ally_{comp.id}" not in fallen_ids or not comp.active:
                continue
            changed = True
            comp.fallen = True
            comp.recover_at = now + int(rules["recover_hours"] * 60)
            p = party_rules.companion_pronoun(comp)
            if self.dice.random() < rules["death_chance"]:
                comp.dead = True
                notes.append(f"{comp.name} is dead. {'It' if p == 'it' else p.capitalize()} fell protecting you.")
                if last is not None:                           # (f385) what the party will talk over: the player's own animal, by name
                    bestiary = self.world.bestiary
                    kind_of = bestiary[comp.creature].name.lower() if comp.creature in bestiary else (comp.kind or "animal")
                    last.setdefault("fallen_what", {})[comp.name] = f"the player's own {kind_of}"
            else:
                notes.append(f"{comp.name} is badly hurt and will need a day to recover.")
                if last is not None and comp.name in last.get("fallen", []):      # (f385) down, not dead: no wake is held for them
                    i = last["fallen"].index(comp.name)
                    last["fallen"].pop(i)
                    if i < len(last.get("fallen_ids", [])):
                        last["fallen_ids"].pop(i)
                    last.setdefault("hurt", []).append(comp.name)
        if changed:
            self.store.save_player(self.player)
        return notes

    def yields(self, fight: combat.Combat, allowed: bool = True, among: set | None = None) -> None:
        """(f392) A won fight against outlaws can leave one who lives and yields (arcs.yaml prisoner.chance): chosen here among the fallen,
        before the after-fight passage is written, so the story and the captive agree. It used to be rolled afterwards, among the dead:
        a night's run had an outlaw narrated dead and then throwing down his weapon. An arc's camp has its leader's own way, and a dungeon
        or the road none (`allowed` False)."""
        from engine.arcs import A as R
        f = fight
        if not allowed:
            return
        fallen = [e for e in f.fighters if e.side == "enemy" and not e.alive and e.category in R["people_categories"]
                  and (among is None or e.id in among)]           # (f663) among: those standing when the winning round began
        if not fallen or any(e.alive and e.surrendered for e in f.fighters if e.side == "enemy"):
            return
        PR = R["prisoner"]
        chance = max(PR["min_chance"], min(PR["max_chance"], PR["chance"] + self.player.outlaw_rep * PR["rep_chance_per_point"]))
        if streams.keyed("yield", f.serial).random() < chance:                                       # (f501) the fight's own die
            who = max(fallen, key=lambda e: e.level)
            who.hp, who.surrendered = 1, True
            facts.write(f, "leave", None, who, "yielded", why="spared", figures={"hp": 1.0})   # (f809) the one who lives and yields

    @staticmethod
    def fallen(fight: combat.Combat) -> list:
        """(f851) The foes' side's fallen, by what each came as: those a win's rewards are counted on."""
        return [e for e in fight.fighters if e.side == "enemy" and not e.alive]

    @staticmethod
    def workable(dead: list) -> list:
        """(f851) The fallen whose remains can be worked: what the rewards count as skinnable and the first-time note reads, one test."""
        return [e for e in dead if loot.has_remains(e)]

    def remains(self, dead: list, carried: dict | None = None, *, earned: bool = True) -> None:
        """(f1044) The fallen left where they fell, however the fight ended: a body each (with the piece they `carried`, by id), and a
        carcass for each that can be worked. (f1091) One this character did not earn (`earned`) lies there as well, and is not theirs to work."""
        me, now = self.actor.player, self.now()
        state = self.store.load_place(me.location)
        for e in self.workable(dead) if earned else ():
            state.carcasses.append({"creature": e.creature, "level": e.level, "minute": now})
        bodies = []
        for e in dead:
            body = {"creature": e.creature, "name": e.name, "level": e.level, "category": e.category, "rank": e.rank, "minute": now, "asked": False}
            if not earned and loot.has_remains(e):
                body["unearned"] = True                      # (f1109) somebody else's kill: there to be seen, and no hide of theirs
            if e.quarry_ref:
                body["quarry_ref"] = e.quarry_ref
            if carried and e.id in carried:
                body["carried"] = carried[e.id]
            bodies.append(body)
        state.bodies = field_rules.keep_bodies(state.bodies + bodies, now)
        self.store.save_place(state)

    def rewards(self, fight: combat.Combat, dead: list, yielded: list) -> Rewards:
        """A win's take: the experience the fallen and the yielded are worth, the coin and the drops (a boss's prizes, a codex, a relic;
        a spell book now and then), every piece committed under the engine's own name (fallback_name, spells.plain_codex: the naming
        operation after the win gives the model's, f502), the bodies and the carcasses written to the place. The coin is the raw take:
        what the player gets of it (a light-fingered hire) and the pack are the scene's; award() adds it and levels."""
        c = self.player.character
        pack = combat.RULES["creatures"].get("pack", {})
        pack_xp = (pack.get("health", 1) + pack.get("damage", 1)) / 2
        deaths_ledger = 1 + (pools.mechanic(c, "deaths_ledger") or 0) / 100
        bestiary = self.world.bestiary
        total_xp = round(sum(leveling.kill_xp(c.level, e.level, e.rank)
                             * (pack_xp if bestiary[e.creature].group[0] >= 2 else 1)
                             * (deaths_ledger if e.category == "undead" else 1) for e in dead))
        total_xp += round(sum(leveling.kill_xp(c.level, e.level, e.rank) for e in yielded) * combat.RULES["talk"]["surrender_reward"])
        coins, found, to_name = 0, [], []
        scavenger = pools.mechanic(c, "scavenger") or 0
        carried: dict[str, str] = {}
        for e in dead:
            if e.rank == "boss":
                gained, prizes = loot.boss_drops(e, self.dice, loot.keeps_companions(c))
                coins += gained
                for prize in prizes:
                    if prize.rarity in ("rare", "epic", "legendary"):
                        self.fallback_name(prize, e.name)                      # (f502) the engine's name now; the model's after the commit
                        to_name.append((prize, e.name, "", None))
                    found.append(prize)
                codex = spells.codex_drop(e.level, self.dice, e.element)          # (f397) now and then, a codex: a named spell
                if codex is not None:
                    spells.plain_codex(codex)                                      # (f502) likewise
                    to_name.append((codex, e.name, "codex", None))
                    found.append(codex)
                if prizes:
                    carried[e.id] = inventory.label(prizes[0])
                kit = (e.boss or {}).get("kit") or bosses.kit_for(e.category)
                tier = (e.boss or {}).get("tier") or "dungeon"
                if self.dice.random() < bosses.B["relic_chance"].get(tier, 0):
                    relic = accessories.boss_relic(kit, e.level, self.dice)
                    self.fallback_name(relic, e.name)                              # (f502) the story as the win found it: the naming asks in these words
                    to_name.append((relic, e.name, "relic", e.boss or {"kit": kit, "tier": tier}))
                    found.append(relic)
                continue
            gained, item = loot.drops(e, self.dice, loot.keeps_companions(c))
            plunder = (pools.mechanic(c, "last_possessions") or 0) if e.category in ("hostile people", "person template") else 0
            coins += round(gained * (1 + scavenger / 100) * (1 + plunder / 100))
            lucky = pools.mechanic(c, "lucky_find") or 0
            if not item and lucky and self.dice.random() < lucky / 100:
                item = loot.drops(e, self.dice, loot.keeps_companions(c))[1]
            if item:
                if item.rarity in ("rare", "epic", "legendary"):
                    self.fallback_name(item, e.name)                               # (f502)
                    to_name.append((item, e.name, "", None))
                found.append(item)
                carried[e.id] = inventory.label(item)
        for e in dead:
            book = spells.book_drop(e.level, e.rank, self.dice)               # (f397) now and then, a spell book of the rank its level allows
            if book is not None:
                found.append(book)
        self.remains(dead, carried)
        return Rewards(total_xp, coins, found, to_name, len(self.workable(dead)))

    def award(self, xp: int, coins: int) -> int:
        """The coin the player gets and the experience earned, once the finds are stowed. Returns the levels gained."""
        c = self.player.character
        purse.move(c, coins, "loot", say="")                         # (f803) told under the aftermath's own heads, and its stand-in's facts
        return leveling.gain_xp(c, xp)

    def captives(self, fight: combat.Combat, yielded: list, place: str, leader: str | None = None) -> list:
        """Foes who yielded and are taken: people can be bound and kept (questioned, let go, handed to the watch); the rest wait on the
        player (f385). (f392) No more than walk bound at once (lifecycles.yaml captive.most_escorted): the rest wait on the player's word
        like any foe who yields. An arc's camp leader is taken by the camp's own way (arc_actions.camp_fight_over). Returns the records,
        strongest first, each with a people (the one their kind names, else that of `place`, the id of the place the fight is in) and a
        name and gender built for it by npc/names.pick, apart from every name already in the save and from each other (f422)."""
        from engine import look
        from engine.arcs import A as R
        from npc import names
        present = tuple(entities.L["captive"]["present_with_player"])
        escorted = list(dict.fromkeys(e.links.get("npc", "") for e in self.store.find_entities(kind="captive", state=present, owner=self.actor.character_id)))   # (f951) the fighter's own column
        room = entities.L["captive"]["most_escorted"] - len(escorted)
        ppl = sorted([e for e in yielded if e.category in R["people_categories"] and e.name != leader], key=lambda e: -e.level)[:max(0, room)]
        if not ppl:
            return []
        rng = streams.keyed("surrender", fight.serial)                                               # (f501) the fight's own die
        peoples = self.world.peoples_at(place)
        taken = list(self.store.npc_names())
        out = []
        for i, e in enumerate(ppl):
            kind = re.sub(r" ?\d+$", "", re.sub(r"\s*\([^)]*\)", "", e.name)).strip()            # (f422) no "(bounty)" on what they are
            folk = look.people_named(f"{e.creature} {kind}", peoples)
            namer = streams.keyed("captive_name", fight.serial, n=i)                     # (f746) its own die: the tip's keep theirs
            name, gender = names.pick(folk, taken, namer)
            taken.append(name)
            out.append(Captive(name, kind, e.level, e.creature, e.id, rng.random() < R["prisoner"]["tip_chance"],
                               folk, gender, getattr(e, "quarry_ref", "")))
        return out

    FALLBACK_FIRST = ["Ashen", "Hollow", "Ember", "Gloam", "Thorn", "Dusk", "Varr", "Kestrel", "Wraith", "Sable", "Oath", "Rime"]
    FALLBACK_SECOND = ["fang", "bane", "ward", "song", "reach", "brand", "mourn", "keep", "bite", "light", "fall", "shard"]

    def fallback_name(self, item: Item, source: str) -> None:
        """The engine's own name for an item when the model cannot supply one. A failed naming must never cost the player the fight's rewards."""
        b = items.base_of(item)
        label = b.label or b.name
        if item.rarity != "legendary":
            item.name = f"{item.rarity.capitalize()} {label}"
            item.description = f"Taken from {source}."
            return
        taken = {t.lower() for t in self.store.legendary_names()}
        rng = streams.keyed("item_name", item.uid, len(taken))                                        # (f501) the find's own die
        for _ in range(200):
            name = rng.choice(self.FALLBACK_FIRST) + rng.choice(self.FALLBACK_SECOND)
            if name.lower() not in taken:
                break
        else:
            name = f"{label} {len(taken) + 1}"
        item.name = name
        item.title = f"the {label.title()} of {source}"
        item.description = f"A {label} of uncommon make, carried off from {source}. No song has been sung of it yet."
        self.store.add_legendary_name(item.name)

    def phoenix(self):
        """A Phoenix item turns one killing blow aside every few days: half health, nothing lost, the fight is over. Returns (the item,
        the days it waits) when it does, None when it cannot."""
        c = self.player.character
        item = next((i for i in c.equipment.values() if i.legendary_effect == "phoenix"), None)
        if not item:
            return None
        day = clock.day(self.now())
        wait = items.LEGENDARY["phoenix"].value
        if day - c.phoenix_day < wait:
            return None
        c.phoenix_day = day
        for pool in pools.POOLS:
            setattr(c, pool, float(pools.maximum(c, pool)) * (0.5 if pool == "health" else 1.0))
        return item, wait

    def fall(self, fight: combat.Combat) -> dict:
        """The player has died: the death's price (engine/death.py), PlayerFell published. Returns the summary the Threshold is told."""
        summary = death.die(self.player.character)
        self._publish(PlayerFell(minute=self.now(), serial=fight.serial, place=self.player.location, deaths=summary["deaths"]))
        return summary
