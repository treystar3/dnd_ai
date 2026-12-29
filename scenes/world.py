"""The free-action loop: the player lives in the world.

Each input:
  1. interpret - the LLM reads it into an ActionIntent
  2. engine    - this class decides what actually happens and updates saved state
  3. voice     - the narrator describes places; NPCs speak for themselves

The engine fully understands move, look and talk. Anything else is narrated as an
attempt with no consequences, until the systems that can resolve it exist.
"""

import re
import config
import json
import random
from contextlib import contextmanager, nullcontext, suppress

from character.kit import give_starting_kit
from core.models import Companion
from engine import faith as faith_mod
from scenes.orenna_actions import OrennaActions
from scenes.exit_actions import ExitActions
from scenes.company_actions import CompanyActions
from scenes.mentor_actions import MentorActions
from scenes.stats_actions import StatsActions
from scenes.banter_actions import BanterActions
from scenes.quirk_actions import QuirkActions
from engine import arcs, encounter_prose, encounters
from engine import regard                                   # (f480) what each person makes of each character
from core.interrupts import Interrupt                      # (f449) stopped on purpose: let through, never rolled back as a fault


class _Void(Exception):
    """(f470) Raised inside an operation that took nothing (op.void): its transaction is rolled back with nothing in it, no record is
    written, nothing it held is shown; it is neither a failure nor a commit."""
from engine.combat import RULES as COMBAT_RULES
from scenes import combat_prompts as cp
from scenes.combat_scene import CombatScene
from scenes.voice import fresh
from scenes.inventory_actions import InventoryActions
from scenes.shop_actions import ShopActions
from scenes import trade_narration
from engine import deed_history, passage_facts
from scenes.gear_actions import GearActions
from scenes.check_actions import CheckActions
from scenes.work_actions import WorkActions, settled as fair_offer
from scenes.guild_actions import GuildActions
from scenes.hunt_actions import HuntActions
from scenes.encounter_watch import EncounterWatch
from scenes.training_actions import TrainingActions
from scenes.dungeon_actions import DungeonActions
from scenes.road_actions import RoadActions
from scenes.explore_actions import ExploreActions
from scenes.property_actions import PropertyActions
from scenes.mount_actions import MountActions
from scenes.arc_actions import ArcActions
from scenes.camp_actions import CampActions
from scenes.party_actions import PartyActions
from scenes.trial_actions import TrialActions
from scenes.passive_hooks import PassiveHooks
from scenes.field_actions import FieldActions
from scenes.audit_actions import AuditActions
from scenes.standing_actions import StandingActions
from scenes.law_actions import LawActions
from scenes.pastime_actions import PastimeActions
from scenes import plan_repairs
from scenes.plan_repairs import PlanRepairs
from scenes.part_actions import PartActions
from scenes.listening import Listening
from scenes.spell_actions import SpellActions
from scenes import markup
from engine import company, entities, failures, features, hygiene, ledger, mapview, mentor, needs, pulse, pulselog, questions, quests, roads, turnlog
from engine import telling
from engine import inventory as inv
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written
from engine import crafting
from engine import clock, equipment, items, leveling, money, pools, voice_rules, weather
from llm.contracts import ActionIntent, ActionPlan, DialogueFrame, EncounterPlan, Narration
from llm.gateway import LLMError, generate
from npc import authored, backfill, life
from npc.life import converse, has_parting, manner, populate_place, promote
from npc.models import Memory, NPC
from npc.traits import TraitCatalog
from scenes import world_prompts as wp
from storage.campaign import CampaignStore, PlayerState, RowLost, StalePlayer
from storage.playerstable import FIRST
from ui import console
from world.loader import World

from core.typed import QUIT_WORDS, gameplay, help_question
NEGATED = re.compile(r"\b(don'?t|do not|won'?t|will not|can'?t|cannot|not|never|refuse|decline|later)\b")     # "I don't want to join" is not joining
UNPAID = re.compile(r"\b(without pay(ing)?|for free|no fee|steal|snatch|forge|by force|force my|swipe)\b")      # (f384) taking it, not joining
PAST = re.compile(r"\b(paid|gave|yesterday|last (week|night|time)|already|before)\b")                        # "the 2 silver I paid you" is no offer
from engine.actions import TIME_COST                 # how long each kind of action takes: declared with the action (engine/actions.py)
from engine import streams
from engine import actor                                    # (f631, f632) the scene's actor and the turn's context
SEARCH = encounters.E


def _coin_row(row: dict) -> bool:
    """(f875) A row purse.move wrote: its kind is the one its reason names (data/rules/purse.yaml whys)."""
    from engine import purse
    return row.get("kind") in ((purse.P.get("whys") or {}).get(row.get("why")) or {}).values()


class WorldScene(ExitActions, InventoryActions, ShopActions, GearActions, CheckActions, WorkActions, GuildActions, TrainingActions, DungeonActions,
                 RoadActions, ExploreActions, PropertyActions, MountActions, ArcActions, CampActions, PartyActions, TrialActions, PassiveHooks, FieldActions, AuditActions, LawActions, StandingActions, OrennaActions, MentorActions, CompanyActions, StatsActions, BanterActions, QuirkActions,
                 PastimeActions, PlanRepairs, PartActions, Listening, SpellActions, HuntActions, EncounterWatch):
    def __init__(self, store: CampaignStore, world, catalog: TraitCatalog, player: PlayerState, session=None, *, context=None):
        from engine.session import CampaignSession
        self.session = session or CampaignSession.adopt(store, world)   # (f453) built the old way (a test, a harness): a session of its own over
        self.store = self.session.store                                  # what it was given; (f451) a bare World is wrapped there: one writer
        self.world = self.session.world
        self.catalog = catalog
        if context is not None:
            self.actor = context
        self.player = player
        self.session.attach_scene(self)
        self.residents: list[NPC] = []
        self.present: list[NPC] = []
        self.partner: NPC | None = None
        self.last_spoken: str | None = None
        self.convo: list[tuple[str, str]] = []
        self.moves: list[str] = []    # (f724) the moves of this talk's last replies (engine/reply.py), no more than the table's run
        self.decision = None          # ...and what the engine decided for this line's reply (the turn's: a new line has none)
        saved = store.load_talk()             # (f485) a save opened mid-talk: put back once the one spoken with is here (restore_talk)
        self._talk_saved = {**saved, "at": self.player_of(self.acting).location} if saved else None   # (f759) where it was, not after a walk
        self.visitors = [tuple(v) for v in store.load_visitors()]   # (f759) who came looking is still in the room after a close
        telling.restore(self)         # (f761) the telling's row, back before any operation can commit over the saved one
        self.to_menu = False          # (f345) #menu: the run loop ends and main.py shows the home page
        self.lost_row = False         # (f921) the character's save row was taken over elsewhere: told once, nothing more written
        self.last_crash = False       # (f449) the last turn rolled back on the game's own fault (logs/crash.log), not the model's
        self.broken: dict[str, int] = {}     # (f449) lines that failed that way, and how often: the second time, the player is told to leave it
        self.recent_narration: list[str] = []
        self.last_text = ""
        self.buffering = False        # several actions in one message: narrate them together
        self.pending = []
        self.halted = False           # an action failed or the situation changed: stop the chain
        self.line_ops: list = []      # (f463) the operations of the line being played that committed, in order
        self.line_failed: list = []   # (f463) ...and the one that did not, if any
        self.line_world_failed: list = []   # (f466) the world's own operations of the line that did not stand: rolled back alone, the player told nothing
        self.passages: list = []      # (f464) the passages the line's operations queued: [kind, fn, standin, the lines held after their marker, the operation's id]
        self.line_untold: list = []   # (f464) the passage operations of the line that did not stand and were told by a stand-in
        self.unshown_ops: dict = {}   # (f464) operations whose later lines wait on a passage: id -> segments still to release
        self.waiting: list = []       # (f722) what waits behind the line's one passage, in the order said: entries shaped as a passage's
        self.collecting = False       # (f464) the line's actions are running: a narration is a passage operation of its own, after them
        self.line_plan: list = []     # (f715) every step the line was read as, begun or not
        self.accepted_deeds = []
        self.own_steps = False        # (f715) a passage asked for now is the line's own, not the world's
        self.silent = False           # (f721) the line showed the player nothing: its close says so
        self.stood = None             # (f721) how the input stood, once settled: True, "part" or False
        self.input_count = None       # (f753) the count new_input gave the input open now: a failed operation does not take it back
        self.remarks: list = []       # (f850) what someone here is to say at the input's end (remark_due)
        self.crash_after_commit = ""  # (f467) the suite's injection (simlib.Game.crash_after_commit): the game stops right after this kind's commit
        self.last_budget: dict = {}   # (f468) the last input's budget, closed: what it estimated, deferred, dropped, stood in for (the turn log's)
        self.recovered_at_load = 0    # (f471) outcomes told at this load (recover_unshown): the first row after it says so, the night tool too
        self._recovered_told = False  # (f1043) whether any of it was told in words: a passage or a line said, more than a note or a roll
        self.combat: CombatScene | None = None
        self.wildlife = None
        self.wildlife_at = None                # (f700) the minute it was seen
        from engine import quarry_evidence
        quarry_evidence.restore_view(self, self.acting)
        from engine import phantoms
        active_scene = self.session.acting_scene
        phantoms.use(lambda: active_scene().creatures_here(), lambda text: active_scene().named_elsewhere(text))
        from engine import purse
        purse.use(lambda: active_scene().purse_moved())
        self._purse_at = None
        self.sneaking, self.queued_buffs, self.fight_text = False, [], ""     # a fight the player starts this turn (f248)
        self.recently_fled = False
        self.rng = streams.get("scene")  # (f439) reseeded at every input
        self.last_failure = ""        # (f437) why the last turn the game could not take was rolled back, for the turn log
        pools.fill_missing(self.player.character)
        self.session.bus.journal_everything()   # (f454) every event a row in this campaign's event log, on this campaign's bus
        self.name_ids()               # the journal and the stable ids are bound from the start, not only from the first turn
        from engine import reactions
        reactions.register(self)      # the world's reactions to the player's deeds, bound to this scene (engine/reactions.py)

    def npc_by_id(self, nid: str):
        """The person with this id as this scene holds them (present or resident here): the same object the scene saves at the end of the
        turn, so a change made through it is not overwritten by that save. Anyone else is loaded from the store. None if there is no one."""
        if not nid:
            return None
        held = self.__dict__.get("_live") or {}
        if nid in held:
            return held[nid]
        for n in self.present + self.residents:
            if n.id == nid:
                return n
        return self.store.load_npc(nid) if self.store.npc_exists(nid) else None

    def lying_here(self) -> list[str]:
        """(f592) The things lying where the player stands that the place's marks do not tell (one set down here), for the narrator."""
        from engine import mercy, objects
        fallen = [f"{mercy.label(self, self.acting, ref, row)} lies unconscious"
                  for ref, row in mercy.here(self, self.acting).items()]
        return objects.lying_unmarked(self.store, self.player_of(self.acting).location, self.minutes) + fallen

    def carried_things(self) -> list:
        """(f592) The things in the world the acting character carries in hand (engine/objects.py), for the inventory."""
        from engine import objects
        return objects.carried(self.store, self.acting)

    @property
    def acting(self) -> str:
        """(f480) The id of the character whose line is being played. What a person makes of "the player" is what they make of this
        character (engine/regard.py): the one place the scene says which character that is (one today; tools/sim/regard_480_test.py
        names the call sites that read it)."""
        return actor.actor_of(self).character_id

    @property
    def player(self):
        """(f632) The acting character's record: the actor's (engine/actor.py), so a record put in its place here is the one the
        party's service and the fight's read next."""
        return actor.actor_of(self).player

    @player.setter
    def player(self, record) -> None:
        actor.actor_of(self).player = record

    def opening_trust(self, npc) -> int:
        """(f480) What a first meeting adds to a person's trust in the acting character: their name here, their deeds, their heat and
        their standing. (f797) One sum for talk and for a gift decided before the talk."""
        from engine import pulse
        rep = self.player_of(self.acting).reputation.get(self.standing_account(pulse.town_of(self.world, npc.location)), 0)
        return (round(rep * pulse.P["reputation"]["trust_per_point"]) + self.first_meeting_trust(npc) + self.heat_trust()
                + self.standing_trust(npc))

    def purse_moved(self) -> tuple[int, int] | None:
        """(f806) What came to the acting character's purse and what left it in the input under way, from the rows it wrote (copper);
        None outside one. The input's rows are those after the count it found (a number, so a rollback's copy of it is the same)."""
        if self._purse_at is None:
            return None
        from engine import purse
        of, rows = self.player_of(self.acting).character.id, ledger.this_turn()
        start = self._purse_at if self._purse_at <= len(rows) else 0        # a whole rollback cleared the rows the count was of
        return purse.flows([r for r in rows[start:] if r.get("of") == of])

    def player_of(self, actor_id: str):
        """(f630) The record of a character in this scene, by id: where they stand, their sheet, their party. Code handed an id asks
        here, never the scene's player; an id the scene holds no character for is refused."""
        if actor_id != self.acting:                      # one character a scene until multiplayer M1
            raise ValueError(f"this scene holds no character {actor_id!r}")
        return self.player

    def live_rows(self) -> list:
        """(f925) The character records this scene holds in memory, for a writer that would otherwise edit a saved row behind them."""
        return [self.player_of(self.acting)]

    @actor.bound
    def notice(self, event, *people) -> None:
        """The world notices a deed of the player's (engine/reactions.py). `people` are the records this code holds for anyone in it, so
        that the reactions change the very objects it will save, whether or not they stand in `present` right now."""
        self._live = {n.id: n for n in people if n is not None}
        from engine import domain_events as _de
        if isinstance(event, _de.Deed):
            import dataclasses
            from engine import public_identity
            who = event.by or self.acting
            face = public_identity.visible_ref(self.player_of(who), who) if who == self.acting else who
            if not event.by or face != who:
                event = dataclasses.replace(event, by=who, public_subject=face if face != who else "")
        try:
            self.session.bus.publish(event)                 # (f454) this campaign's bus, whichever is current
        finally:
            self._live = {}

    @property
    def party_service(self):
        """The party's mechanics (services/party.py), over the actor's record as it stands when asked (a rollback reloads it)."""
        from services.party import PartyService
        return PartyService(self.actor, lambda: self.minutes, self.store.meta.seed, bus=self.session.bus)   # (f454)

    @property
    def place(self):
        return self.world.places[self.player.location]

    @property
    def minutes(self) -> int:
        return actor.actor_of(self).clock.minutes

    def time_label(self) -> str:
        light = " (dark)" if clock.is_dark(self.minutes) else ""
        from engine import battlefield_builder
        if self.place.type in battlefield_builder.UNDER:
            return f"{clock.period(self.minutes)}{light}, under the ground"   # (f665) no weather with no open sky (Q14)
        _, sky = weather.describe(self.store.meta.seed, self.minutes)
        return f"{clock.period(self.minutes)}{light}, weather: {sky.lower()}"           # (f423) no "day N": a passage wrote "on day 42"

    def place_lines(self) -> tuple[str, str]:
        here = self.place
        parent = self.world.places.get(here.parent) if here.parent else None
        outer = parent.name if parent else self.world.regions[here.region].name
        return here.name, f"{outer} — {here.name}"

    def conditions(self) -> set[str]:
        """Triggers that are true because of where and when the player is."""
        from core.rules import TRIGGERS
        found = {"at_night" if clock.is_dark(self.minutes) else "in_daylight"}
        sky = weather.condition(self.store.meta.seed, self.minutes)["id"]
        if sky in ("rain", "storm"):
            found.add("in_bad_weather")
        if sky == "storm":
            found.add("in_storm")                          # the storm itself, for those chosen by it (engine/combat_perks.py)
        parent = self.world.places.get(self.place.parent) if self.place.parent else None
        biome = self.place.biome or (parent.biome if parent else None)
        found.add("in_settlements" if biome == "urban" or (not biome and not self.place.danger) else "in_wilderness")
        if self.place.type == "dungeon":
            found.add("underground")                       # no open sky down here (Sunlit Growth, f268)
        if biome and f"in_{biome}" in TRIGGERS:
            found.add(f"in_{biome}")
        if self.player.character.companions:
            found.add("with_companion_present")
        return found

    def advance_quiet(self, minutes: int) -> None:
        self.advance(minutes)

    def dies(self, actor_id: str) -> None:
        """(f623) A death outside a fight: the same price and the same Threshold as a death in one (engine/death.py)."""
        from engine import death
        from engine.domain_events import PlayerFell
        fallen = self.player_of(actor_id)
        summary = death.die(fallen.character)
        self.notice(PlayerFell(minute=self.minutes, place=fallen.location, deaths=summary["deaths"]))
        self.threshold(summary, actor_id)

    def threshold(self, summary: dict, actor_id: str) -> None:
        """(f623) What follows any death of the character, in a fight or out of one: the goddess, the days, waking at the last rest."""
        from engine import stay
        ws = self
        fallen = self.player_of(actor_id)                    # (f736) the character who fell
        c = fallen.character
        lost = [f"half their gold ({summary['coins']} gone, {summary['kept']} kept)" if summary['coins_raw'] else "nothing - their purse was spared"]
        if ws.captives_lost("got away while their captor lay dead"):                 # (f392) nobody waits bound beside a corpse
            lost.append("the captives they held, who got away")
        console.note("You have died.")
        console.wait("Darkness. Then the sourceless light of the Threshold, dimmer than you remember.")
        said = list(getattr(fallen, "goddess_said", []))                           # (f349) she remembers what she said on earlier returns
        event = cp.THRESHOLD_EVENT.format(deaths=c.deaths, losses="; ".join(lost))
        if said:
            event += (" She remembers every earlier return and what she said then (below, as RECENT CONVERSATION): this time she begins"
                      " elsewhere, on a different image, and never repeats an opening.")
        ws.mark_passage("goddess", lambda: self.goddess_now(said, event), failures.goddess_silent)   # (f464) her words, an operation of their own: the death stands either way
        console.ledger("Lost: " + " · ".join(lost))
        days = COMBAT_RULES["death"]["days_pass"]
        pulse.days_lost(ws.store, actor_id, days, ws.npc_by_id)              # (f1058) before the clock passes them
        ws.advance_quiet(days * clock.MINUTES_PER_DAY)
        pools.fill_missing(c)
        fallen.delve = None              # waking at the Threshold, never inside a dungeon
        ws.party_disband(None, "you fell")
        ws.enter(self.waking_place(actor_id))
        ws.narrate(f"{days} days have passed in the world. The player wakes {stay.inside(ws) or 'here'}, alive again, "   # (f995)
                   + ("a lighter purse and nothing else lost. " if summary["coins_raw"] else "nothing lost. ") +   # (f805) only what was lost
                   "They are thrown back by the goddess's failing light and wake with a sharp breath. Describe waking, stark: the first "
                   "breath, said only once in the whole passage, then what they see.")
        ws.show_exits()

    def waking_place(self, actor_id: str, record=None) -> str:
        """(f736) Where this character wakes after a death: where the world starts if they have never rested, their last rest while it
        is on the map and no road stop (a stop leaves the map when the walk goes on), else the town behind them, else the start."""
        rec = self.player_of(actor_id) if record is None else record     # (f736) a saved character's record: the open reads every one
        rest = rec.character.last_rest
        if rest in self.world.places and not roads.is_stop(self.world, rest):
            return rest
        return (self.town_behind(actor_id, rec) if rest else "") or self.world.start_location

    def goddess_now(self, said: list, event: str) -> None:
        """(f464) The goddess at a death: her words from the model, remembered against her next return; a passage operation of its own,
        goddess_silent in its place when they cannot be written."""
        from llm.contracts import GoddessLine
        from scenes import goddess_prompts as gp
        ws = self
        line = generate("goddess_line", gp.goddess_system(ws.goddess_knowledge()),
                        gp.narration_request("death", event, [("Orenna, on an earlier return", s) for s in said[-4:]]),
                        GoddessLine, temperature=0.9, validation_context={"said": said})
        ws.player.goddess_said = (said + [line.speech])[-8:]
        ws.store.save_player(ws.player)
        console.say(line.speech, "The Goddess")

    def goddess_knowledge(self) -> dict:
        return json.loads((__import__("core.paths", fromlist=["BUNDLE"]).BUNDLE / "data" / "goddess_knowledge.json").read_text(encoding="utf-8"))

    def gear_line(self) -> str:
        c = self.player.character
        worn = [i.name for s, i in c.equipment.items() if s != "main_hand"]
        held = c.equipment.get("main_hand")
        parts = [f"wearing {', '.join(worn)}" if worn else "no armor, only plain clothes"]
        parts.append(f"carrying {held.name}" if held else "empty-handed")
        if (things := self.carried_things()):                # (f592) things in the world carried in hand
            parts.append(f"holding {', '.join(o.name for o in things)}")
        if getattr(c, "look_text", ""):                    # (f388) how they look, as they chose at the Threshold
            parts.insert(0, c.look_text.rstrip("."))
        return "; ".join(parts)

    def remember_narration(self, text: str, shown: dict | None = None) -> None:
        """Keep what the model should remember, and what the player saw (as pieces, so a reload draws it the same way)."""
        from engine import hygiene
        text = hygiene.undash(hygiene.unstage(hygiene.unnote(text)))   # (f396) what the narrator is shown of itself carries no dashes to copy; (f404) no notes; (f449) no stage directions
        if shown:
            shown = {k: hygiene.undash(hygiene.unstage(hygiene.unnote(v))) if k in ("text", "before", "after") and isinstance(v, str) else v for k, v in shown.items()}
        if text.strip():
            self.recent_narration = (self.recent_narration + [text])[-6:]
            self.store.save_story(self.recent_narration, shown or {"type": "narration", "text": text})
            self.hear_names(f"{text} {(shown or {}).get('speech', '')}")   # (f1061) a place the story names, or who speaks in it, is heard of
        self.note_worn(text, shown)

    def remember_receipt(self, shown: dict) -> None:
        self.store.save_story(self.recent_narration, shown)
        if shown.get("type") == "narration":
            self.hear_names(shown["text"])                              # (f1061)
        from engine import operation
        op = operation.current()
        mark = self.line_mark(op) if op else None
        if mark is not None:
            # (c154) This note will be displayed after the earlier passage now waiting to be written.
            op.held[mark][1][0][5] = shown

    # ---- (f349) the worn-word watch: which words the writing has leaned on lately (engine/worn.py)

    def note_worn(self, text: str, shown: dict | None = None) -> None:
        """Every passage feeds the prose watch; every line of speech feeds the speech watch; a frame feeds both."""
        from engine import worn
        w = self.__dict__.setdefault("_worn", {"prose": worn.Watch(), "speech": worn.Watch()})
        if shown and shown.get("speech"):
            w["speech"].add(shown["speech"])
            w["prose"].add(" ".join(x for x in (shown.get("before", ""), shown.get("after", "")) if x))
        else:
            w["prose"].add(text)
        telling.noted(self)                                      # (f761) the watches are kept in the save's telling row

    def narration_pool(self) -> str:
        """(f583) Which pool a passage's exemplars are drawn from, by what the engine knows: a death this line, a place newly reached,
        the dark, a roof; else the general mix (data/rules/voice.yaml exemplars narration)."""
        from engine import stay
        if getattr(self, "line_losses", 0) or self.died_this_line():
            return "grief"
        came = getattr(self, "line_from", self.player.location)
        if came != self.player.location and pulse.town_of(self.world, came) != pulse.town_of(self.world, self.player.location):
            return "arrival"                                     # a new town or the wild reached; a step into the inn is not one
        if clock.is_dark(self.minutes):
            return "night"
        if stay.indoors(self.place):
            return "interior"
        return "general"

    def died_this_line(self) -> bool:
        """(f583) Someone the acting character has met died since the line began, in this town (engine/pulse.py remove_npc's journal
        row): a death far off is news, not grief in the passage."""
        from engine import regard
        mark = getattr(self, "line_log", None)
        if mark is None:
            return False
        town = pulse.town_of(self.world, self.player.location)
        for row in self.store.journal_tail(10, kind="npc_gone"):
            if row["seq"] <= mark or not row["data"].get("dead") or not self.store.npc_exists(row["target"]):
                continue
            if pulse.town_of(self.world, row["data"].get("place") or "") == town and regard.of(self.store.load_npc(row["target"]), self.acting).met:
                return True
        return False

    def speech_pool(self, npc, stance: str, news: list[str], who: str | None = None) -> str:
        """(f583) Which pool a person's exemplars are drawn from: refusal when they are wary or busy or trust the one speaking little,
        gossip when their brief carries news, else small talk. Never by what the model will say. (f850) who: the character spoken to."""
        from engine import regard, voice_rules as vr
        if vr.stance_kind(stance) in ("wary", "busy") or regard.of(npc, who or self.acting).trust < int(vr.V["exemplars"]["refusal_trust"]):
            return "refusal"
        return "gossip" if news else "small_talk"

    def exemplars(self, kind: str, name: str = "") -> str:
        """(f583) This call's lines of how the moment sounds, for the end of its request: drawn from the input's dice and a count kept
        on the scene (an underscore cache: a failed operation takes it back, so its attempt run again draws the same), never the same
        lines as the pool's last draw."""
        from engine import voice_rules as vr
        name = name or ("general" if kind == "fight" else self.narration_pool() if kind == "narration" else "small_talk")
        held = self.__dict__.setdefault("_exemplars", {})
        key = f"{kind}:{name}"
        n = held.get(f"n:{key}", 0)
        picked = vr.draw(vr.pool(kind, name), streams.keyed("exemplars", kind, name, n), held.get(f"last:{key}", ()))
        held[f"n:{key}"], held[f"last:{key}"] = n + 1, picked
        telling.noted(self)                                      # (f761) the draws are kept in the save's telling row
        return vr.exemplar_block(kind, picked)

    def worn_words(self, kind: str = "prose") -> list[str]:
        """The words to hand over as WORDS YOU HAVE WORN OUT, less the nouns of this scene (names, labels, the place)."""
        w = self.__dict__.get("_worn")
        if not w:
            return []
        keep = [self.place.name] + [l for l, _, _ in self.people_view()] + [m.get("name", "") for m in self.player.party]
        return w[kind].worn(keep)

    def narrate_with(self, system: str, event: str) -> None:
        from engine import observation_answers, outcome_prose
        event = hygiene.undash(event)                                    # (f413) no dashes to copy (f403)
        self.flush(self.last_text)
        beat = observation_answers.for_step(self, "special")
        if beat:
            observation_answers.publish(self, beat)
            return
        site = self.store.load_place(self.player_of(self.acting).location)
        facts = outcome_prose.read(self, self.acting, site)
        if facts.encounter:
            event += " " + facts.encounter.for_narrator()
        earlier, receipts = self.earlier_for_passage(), []
        result = fresh("narrate", system,
                       wp.narration_request(self.time_label(), self.place, self.people_view(), event, self.last_text,
                                            self.recent_narration, self.gear_line(),
                                            site.marks, ground=self.lying_here(),
                                            told=ledger.told(receipts=receipts),
                                            exemplars=self.exemplars("narration"), in_view=self.in_view(),
                                            earlier=[say for _, say, _ in earlier]),
                       Narration, self.recent_narration, outcome_feedback=facts.feedback)
        if self.show_conflict(facts, result.text):
            return
        shown = self.complete_observation(facts, result.text)
        console.narrate(shown)
        self.told_earlier(earlier, receipts)
        facts.mark_encounter_told()
        self.remember_narration(shown)
        self._wrote_turn = True                                                                  # (f351) the narrator wrote this turn

    def opening_telling(self, event: str, scene, observed=None, wait_row=None):
        """(f498) The fight's opening as a telling of its own (scenes/combat_scene.py begin marks it a passage): the request is built now,
        as narrate_with built it where the fight began (the hour, the place, who is here, the recent passages, the turn's rows as the
        narrator is given them, ledger.told), so the operation that tells it, run once the fight's commit stands and again when it stands
        down to ask (combat_opening is asked outside, data/rules/budget.yaml), asks in the same words. What is read of the opening is noted
        on the fight as it stands when it is told (note_fight_shown finds the live scene). Returns what mark_passage runs."""
        event = hygiene.undash(event)                                    # (f413) no dashes to copy (f403)
        system = cp.HUNT_START_SYSTEM if observed and "BOSS ENTRANCE" not in event else cp.START_SYSTEM
        if observed:
            event += " " + observed.directions()
        self.flush(self.last_text)
        earlier, receipts = [], []
        if wait_row is None:
            earlier = self.earlier_for_passage()
            request = wp.narration_request(self.time_label(), self.place, self.people_view(), event, self.last_text,
                                           self.recent_narration, self.gear_line(),
                                           self.store.load_place(self.player.location).marks, ground=self.lying_here(),
                                           told=ledger.told(receipts=receipts),
                                           exemplars=self.exemplars("fight"), earlier=[say for _, say, _ in earlier])
            recent = list(self.recent_narration)

        def tell():
            stood_in = True
            if wait_row is None:
                result = fresh("combat_opening", system, request, Narration, recent, outcome_feedback=observed.feedback if observed else None)
                stood_in = bool(observed and observed.feedback(result.text))
                shown = observed.fallback() if stood_in else result.text
            else:
                shown = wait_row["wait_opening"]
            console.narrate(shown)
            if not stood_in:
                self.told_earlier(earlier, receipts)
            self.remember_narration(shown)
            if wait_row is not None:
                ledger.mark_wait_shown(wait_row)
            self._wrote_turn = True                                                              # (f351) the narrator wrote this turn
            scene.note_fight_shown(shown)                                                        # (f349) the opening passage is read
            scene.note_ground_told(opening=True)                                                         # (f571) and the ground it was given is told
        return tell

    def has(self, mechanic: str) -> float | None:
        from engine import presence
        actor = self.player_of(self.acting)
        return pools.mechanic(actor.character, mechanic, companions=presence.companions_here(actor))

    def deterred(self, creature, high: int | None = None) -> bool:
        """Outlaws leave anyone who far outlevels the land alone: they weigh the odds and let you pass."""
        if creature.category != "hostile people":
            return False
        if high is None:
            high = self.place.danger[1] if self.place.danger else None
        if not high:
            return False
        from engine import roads
        d = roads.R["bandits"]["deterrence"]
        return self.player.character.level >= max(high * d["ratio"], high + d["margin"])

    def temperament(self, creature, high: int | None = None) -> str:
        if self.has("beast_friend") is not None and creature.category in ("beast", "swarm"):
            return "passive"
        if self.owns("pale_company") and creature.category in __import__("engine.world_perks", fromlist=["P"]).P["pale_company"]["categories"]:
            return "passive"
        if self.deterred(creature, high):
            return "passive"
        return creature.temperament

    def maybe_encounter(self, chance: float, how: str, seek: str = "", on_sight=None) -> bool:
        if self.combat or self.recently_fled:
            self.recently_fled = False
            return False
        if self.mentor_wood(self.acting):
            return False                      # (f1056) the first contract's wood holds what the contract is about, found by searching for it
        if self.shadow_active() and not self.dungeon_here() and self.place.danger and not self.player.delve:
            self.use_shadow()
            console.note("Something stirs nearby, but it doesn't see you and moves on.")
            return False
        chance = min(0.95, chance * pulse.danger_factor(self.store, self.player.location, self.minutes)
                     * self.danger_multiplier(self.player.location, not getattr(self, "first_arrival", True)))
        me = self.player_of(self.acting)
        from engine import quarry_evidence
        forced = quarry_evidence.sought_kind(self, self.acting, seek)
        if forced:
            seek = self.world.bestiary[forced].name
        scope = encounters.hunt_scope(self.world, seek)
        sight = on_sight or self.sight_quarry
        trail = self.fresh_trail() if seek else None
        if trail and trail.get("foes") and encounters.quarry_kinds(self.world, [trail["creature"]], seek, scope):
            if self.rng.random() < chance:
                dest = trail.get("destination")
                if dest and dest != me.spot and (part := self.store.load_entity(dest)) and part.state != "gone" and part.place == me.location:
                    arrival = self.walk_to_part(part)
                    if not arrival:
                        return False
                    how = f"{arrival.rstrip()} {how}"
                from engine import observation_answers
                creature, foes = self.quarry_group(trail)
                if on_sight is None and observation_answers.mode() in ("engine", "composed") and all(f.story_id for f in foes):
                    self.sight_quarry(self.acting, creature, foes, how, followed=True)
                else:
                    sight(self.acting, creature, foes, how)
            return False
        hit = encounters.roll(self.store, self.world, me.location, chance, self.rng, seek, contracts=me.quests, **({"force": forced} if forced else {}))
        if not hit:
            return False
        creature, enemies = hit
        quarry_evidence.encountered(self, self.acting, enemies, sought=seek)
        console.debug(f"encounter: {len(enemies)} x {creature.id} (levels {[e.level for e in enemies]})")
        if self.beasts_calm(creature):
            quarry_evidence.dispersed(self, enemies)
            console.note(f"A {creature.name.lower()} comes close, takes you for a friend, and wanders off.")
            return False
        if encounters.quarry_kinds(self.world, [creature.id], seek, scope) and not any(e.spawn for e in enemies):
            sight(self.acting, creature, enemies, how)
            return False
        if self.temperament(creature) == "passive":
            self.keep_quarry(self.acting, "sight", creature, enemies)
            from engine.combat import plain_name
            names = ", ".join(plain_name(e.name) for e in enemies)          # (f696) never the game's tag
            self.narrate_with(cp.START_SYSTEM, f"{how} the player spots {names}, keeping its distance. It is not hostile.")
            return False
        if creature.temperament == "territorial" or self.sees_far():
            for e in enemies:
                e.starts_far = True
        self.forget_quarry(self.acting)
        self.combat = CombatScene.begin(self, creature, enemies, how)
        return True

    def safe_to_rest(self) -> bool:
        return bool(self.camp_active() or not self.place.danger)

    def advance(self, minutes: int, exert: bool = False, wait: str = "", observing: bool = False) -> None:
        """Time passes. exert: travelling, working or fighting. wait: 'rest' or 'sleep' - health comes back, and a sleep clears fatigue."""
        before = clock.period(self.minutes)
        from engine import court, invitations
        in_audience = self.partner and court.is_gated(self.world, self.partner) and court.admitted(self, self.partner.location)
        if self.wildlife and getattr(self, "wildlife_at", None) is None:
            self.wildlife_at = self.minutes
        self.actor.clock.advance(minutes)                  # (f632) the minute and the day: the clock is their one writer
        invitations.expire(self)
        if observing and self.wildlife:
            self.wildlife_at = self.minutes
            if lead := self.player_of(self.acting).hunt:
                lead["minutes"] = self.minutes
        elif self.wildlife and self.observation_expired(self.acting):
            from engine import quarry_evidence
            quarry_evidence.dispersed(self, self.wildlife[1])
            self.forget_quarry(self.acting)
        c = self.player.character
        was = needs.marks(c)
        needs.tick(c, minutes, exertion=exert, sleeping=wait == "sleep", resting=wait == "rest")
        for line in needs.voice(was, needs.marks(c)):
            self.time_note(line)
        rest = needs.N["rest_heal_per_hour"]["safe" if self.safe_to_rest() else "rough"] if wait else 0.0
        pools.recover(c, minutes, conditions=self.conditions(), rest=rest)
        self.refresh_present()
        if self.partner and self.partner not in self.present:
            if in_audience and not court.admitted(self, self.partner.location):
                self.time_note(f"Your audience with {self.partner.label(self.acting)} has ended.")
            else:
                self.time_note(f"{self.partner.label(self.acting)} heads off for the day.")
            self.end_conversation()
        if clock.period(self.minutes) != before:
            console.debug(f"time of day is now {clock.period(self.minutes)}")

    def time_note(self, line: str) -> None:
        """(f418) A note that time raised in the middle of a line (someone gone for the day, hunger, weariness) is printed after the
        line's passage, not above it: 'the clerk heads off for the day' was printed before an hour of helping that same clerk with his
        ledger. The owner's decision (GOALS.md, review Q36)."""
        if self.step is not None or self.buffering:
            self.__dict__.setdefault("_time_notes", []).append(line)
        else:
            console.note(line)

    def release_time_notes(self) -> None:
        for line in self.__dict__.pop("_time_notes", []):
            console.note(line)

    def visit(self, npc, until: int) -> None:
        """(f317) Someone from elsewhere in town is here for a while - they came looking for the player."""
        self.visitors = [v for v in getattr(self, "visitors", []) if v[0] != npc.id] + [(npc.id, until, self.player.location)]
        self.refresh_present()

    def streets_now(self) -> tuple[dict | None, dict]:
        """(f357) What the running situations have the streets doing here, and where they have placed their cast; read once a minute."""
        from engine import threads
        key = (self.player.location, self.minutes)
        cache = self.__dict__.get("_streets_cache")
        if not cache or cache[0] != key:
            state = self.store.load_world_state() or {}
            cache = (key, threads.street_now(state, self.world, self.player.location, self.minutes))
            self.__dict__["_streets_cache"] = cache
        return cache[1]

    def refresh_present(self, assign: bool = True) -> None:
        """Who is here now, from the rows. (f497) assign=False reads and never writes: a give-back (give_back) reloads the present as the
        operation found them and leaves their doings to the next operation, since assigning them saves the row (engine/doings.py), a write
        outside any operation with the fence armed, and a doing changed between the attempt that stood down and its re-run is a drift."""
        from engine import arrival_people, presence, routines
        state = self.player_of(self.acting)
        street, cast = self.streets_now()
        key = (state.location, clock.day(self.minutes), clock.period(self.minutes))
        cache = self.__dict__.setdefault("_routine_cache", {})
        if key not in cache or cache.get("_cast") != cast:
            cache.clear()
            cache["_cast"] = cast
            cache[key] = routines.visitor_ids(self.store, self.world, self.store.meta.seed, state.location, self.minutes, cast)
        self.visitors = arrival_people.current_visitors(self, assign)
        asleep = presence.sleeping_people(self)
        self.present, self._routine_here = presence.townsfolk(self, self.acting, self.residents, self.visitors, cast, cache[key], asleep)
        if self.partner and self.partner.id in asleep:
            self.end_conversation()
        if self.__dict__.get("_talk_saved"):
            self.restore_talk()                       # (f759) once everyone here is: the routine's, a captive, who came looking
        if self._routine_here and self.__dict__.get("_routine_marked") != key:
            self.__dict__["_routine_marked"] = key
            pulselog.mark("routine", f"{len(self._routine_here)} here on their routine", self.minutes, place=self.player.location)   # (f355)
        if getattr(self, "partner", None):          # residents are reloaded from disk each turn: keep pointing at the same person's fresh copy
            fresh_copy = next((n for n in self.present if n.id == self.partner.id), None)
            if fresh_copy:
                self.partner = fresh_copy
        if not assign:
            return
        from engine import doings, moments, road_rescue                                       # (f348) what each of them is doing now: the engine's
        self._held_doings = {**road_rescue.held_doings(self, self.acting, state.location), **self.mentor_doing()}
        self._doing_changes = doings.assign(self.store, self.present, self.minutes, moments.active(self.store, self.player.location, self.minutes) or street,
                                            visiting=self._routine_here, place_type=self.place.type if self.player.location in self.world.places else "",
                                            held=self._held_doings)

    def take_up_acts(self, text: str) -> None:
        """(f596) The oldest act this character left waiting for its ruling, ruled on before the new line is read, in an operation of its
        own whose call is asked outside the transaction (engine/act.py take_up); told, then the line plays. Nothing when none waits."""
        from engine import act
        if self.combat or not act.waiting(self, self.acting):
            return                                         # never in a fight: an act outside combat waits for the fight to end
        said = act.waiting(self, self.acting)[0]["text"]
        op, _ = self.asked_operation("act:waiting", said, lambda op: act.take_up(self, self.acting, text), world=True)
        if op.state != "committed":                        # its operation failed for any reason: one of its tries spent, apart
            with self.operation("act:waiting:missed", said, world=True):
                act.missed(self, self.acting)
        self.run_passages()

    def take_up_rulings(self, text: str) -> None:
        """(f597) The oldest deed left waiting on a situation for room in a turn's budget, ruled on after the line, as a birth is: a world
        operation of its own, its call asked outside the transaction, with what time the turn has left. Never in a fight."""
        from engine import events
        if self.combat or not events.waiting(self.store.load_world_state() or {}):
            return
        self.asked_operation("situation:waiting", text, lambda op: events.take_up_waiting(self), world=True)
        self.run_passages()

    def situation_births(self, text: str) -> None:
        """(f546) After the tail, apart from it, and only when something waits (so an input with nothing born commits what it always did):
        the oldest birth due asks for its parts outside any transaction (engine/situation_parts.py birth), the people here read again
        inside it (f546's second review: every write within an operation); a birth that took none, or whose operation failed for any
        reason but the turn's budget, spends one of its tries in an operation of its own (f546's review), so none is asked forever; then
        the situations with no parts to adopt (one past its tries among them) take the engine's own, in an operation with no call.
        (f599) The nearest birth a character can meet comes first; one with no room this turn waits, met, and spends no try."""
        from engine import situation_parts
        from engine.budget import BudgetError
        th = situation_parts.due(self.store.load_world_state() or {}, self.world, [self.player.location])   # (f599) where they stand
        if th is not None:
            tid, why = th["id"], {}

            def _born(op):
                try:
                    if situation_parts.birth(self, tid):
                        self.reread_here()
                except BudgetError:
                    why["budget"] = True                   # (f599) no room this turn: it waits, met, and spends no try
                    situation_parts.wait_for_room(self, tid)
                except LLMError as e:
                    why["it"] = str(e) or "the model gave nothing usable"
                    raise
            op, _ = self.asked_operation("parts", text, _born, world=True)
            if op.state != "committed" and not why.get("budget"):
                with self.operation("parts:missed", text, world=True):
                    situation_parts.missed(self, tid, why.get("it") or "its operation did not stand")
        if situation_parts.adoptable(self.store.load_world_state() or {}):
            with self.operation("parts:adopt", text, world=True):
                situation_parts.adopt_all(self)

    def reread_here(self) -> None:
        """(f546) The people here read again from the save, as after the pulse: within an operation, since placing them may save one."""
        here = self.store.load_place(self.player.location)
        if here.populated:
            self.residents = [n for n in (self.store.load_npc(i) for i in here.residents) if not n.gone]
            self.refresh_present()

    def see_off(self, on_road: str = "") -> None:
        """(f1058) Whoever's stay in a town has ended by now has left it (engine/pulse.py end_stays), before a place is left or an arrival
        told: the pulse itself runs only after the line. `on_road`: the character who walked these hours away."""
        if pulse.end_stays(self.store, self.world, self.minutes, live=self.live_rows(), on_road=on_road):
            self.reread_here()

    @actor.bound
    def run_pulse(self) -> None:
        """Let the world move on, then see who is still here. (f466) The pulse may write the player through the save (engine/pulse.py
        remove_npc ties off the quests and commissions of someone gone); when it has, the scene takes the saved player before the drift is
        applied, so the operation's commit of the scene's copy keeps what the pulse did instead of writing over it."""
        from engine import drift, events
        before = self.store.player_text()
        deltas = pulse.catch_up(self.store, self.world, self.catalog, self.minutes) or {}
        if self.store.player_text() != before:
            self.player = self.store.load_player()
            pools.fill_missing(self.player.character)
        drift.apply_player(self.player, deltas)                                                 # (f331) what the drift owes the record this scene holds
        from engine import town_memory
        town_memory.sweep(self.store, self.world, self.player.location, self.minutes)        # (f484) past their term; a settled matter leaves its mark
        self.__dict__.pop("_streets_cache", None)                                           # (f357) the world may have moved: read the streets afresh
        events.apply_player_events(self)
        events.read_ends(self)                                                                # (f598) what the pulse's hours ended, read from the world
        self.arc_tick()
        here = self.store.load_place(self.player.location)
        if here.populated:
            self.residents = [n for n in (self.store.load_npc(i) for i in here.residents) if not n.gone]
            self.refresh_present()
        from engine import moments
        moments.tick(self)                                                                    # (f348) a moment that has run its minutes ends

    def pulse_data(self) -> dict:
        """The debug pane: the pulse log of this session, newest first, and what is live now."""
        st = self.store.load_world_state() or {}
        last = st.get("last", 0)
        rows = []
        for r in reversed(pulselog.LOG):
            when = lambda t: f"day {clock.day(t)} {clock.clock_time(t)}"
            if r["kind"] == "quiet":
                text = f"{r['count']} quiet pulse{'s' if r['count'] != 1 else ''}, nothing happened"
                rows.append({"when": when(r["t"]) + ("" if r["count"] == 1 else f" - {when(r['to'])}"), "kind": "quiet", "text": text, "effects": []})
            else:
                rows.append({"when": when(r["t"]), "kind": r["kind"], "text": r["text"], "effects": list(r["effects"])})
        threads = [f"[{t['tier']}{', engine-built' + (', re-told' if t.get('told') else '') if t.get('made_by') == 'engine' else ''}] {t['title']} - stage {t['stage'] + 1}/{len(t['stages'])} at {self.where_name(t['place'])}, ends day {clock.day(t['times'][-1])}"
                   + (f"; door {t['door']}{' (hidden)' if t.get('hidden') else ''}, clues found {sum(1 for c in t.get('clues', []) if c['found'])}/{len(t.get('clues', []))}, paths {len(t.get('paths') or [])}" if t.get("door") else "")
                   for t in st.get("threads", []) if t["status"] == "active"]
        live = [f"{e['kind']} {e.get('value', '')} at {self.where_name(e['place'])} until day {clock.day(e['until'])}"
                for e in st.get("effects", []) if e["until"] > self.minutes]
        return {"rows": rows, "now": f"day {clock.day(self.minutes)} {clock.clock_time(self.minutes)}",
                "last": f"day {clock.day(last)} {clock.clock_time(last)}" if last else "never",
                "next_in": max(0, last + pulse.INTERVAL - self.minutes) if last else 0, "interval": pulse.INTERVAL,
                "threads": threads, "effects": live}

    def show_pulse(self) -> None:
        if not actor.prefs().debug:
            console.note("#pulse is a debug pane (run the game with --debug).")
            return
        data = self.pulse_data()
        if console.panel("pulse", data):
            return
        console.note(f"PULSE - now {data['now']}, last {data['last']}, next in {data['next_in']} min")
        for r in data["rows"][:25]:
            console.note(f"  {r['when']}  {r['kind']}: {r['text']}")
            for e in r["effects"]:
                console.note(f"      {e['result']}: {e['text']}")

    def show_world_state(self) -> None:
        st = self.store.load_world_state()
        console.note(f"WORLD - {clock.season(self.minutes)}, day {clock.day(self.minutes)}. Last pulse: day "
                     f"{clock.day(st.get('last', 0))}. Campaign event: "
                     f"{next((t['title'] for t in st.get('threads', []) if t['id'] == st.get('campaign')), 'none')}")
        for t in [x for x in st.get("threads", []) if x["status"] == "active"]:
            console.note(f"  [{t['tier']}] {t['title']} @ {t['place']} - stage {t['stage'] + 1}/{len(t['stages'])}, "
                         f"ends day {clock.day(t['times'][-1])}")
        movers = self.store.npc_rows(motive=True, gone=False)
        for n in movers:
            console.note(f"  motive: {n.name} - {n.motive}" + (f" (mood: {n.mood})" if n.mood else ""))
        for e in [x for x in st.get("effects", []) if x["until"] > self.minutes]:
            console.note(f"  effect: {e['kind']} {e.get('value', '')} @ {e['place']} until day {clock.day(e['until'])}")
        for h in st.get("history", [])[-5:]:
            console.note(f"  history: day {clock.day(h['minute'])} - {h['text']}")
        console.note(f"  news items: {len(st.get('news', []))} | reputation: {self.player.reputation or 'none yet'}")

    def reputation_change(self, key: str, place_id: str | None = None) -> None:
        town = pulse.town_of(self.world, place_id or self.player.location)
        if self.world.places[town].danger:
            return
        amount = pulse.P["reputation"][key]
        if key == "threat" and self.has("dread_name") is not None:
            return
        if amount > 0 and self.has("town_defender"):
            amount = round(amount * (1 + self.has("town_defender") / 100))
        state = self.player_of(self.acting)
        key = self.standing_account(town)
        state.reputation[key] = max(-100, min(100, state.reputation.get(key, 0) + amount))

    def reputation_words(self, town: str) -> str:
        r = self.player_of(self.acting).reputation.get(self.standing_account(town), 0)
        return ("unknown - just a stranger" if -5 < r < 5 else "well liked" if r >= 30 else "liked" if r >= 10
                else "known, and thought decent" if r > 0 else "distrusted" if r <= -30 else "viewed warily")

    def end_contexts(self, place_id: str) -> None:
        """(f392) What the game believes about where the player is belongs to that place, and ends when they leave it: a delve is its
        dungeon's, the party holding back is the approach's. A night's run walked out of a dungeon with its delve still set; from then on
        every 'move out' was refused as 'You're not down in a dungeon' (46 times), and no companion spoke again, because talk waits
        while a delve is on. Another held its party back at a camp and never called them, so they fought but never spoke."""
        if self.player.delve:
            d = next((x for x in self.store.load_dungeons() if x["id"] == self.player.delve.get("dungeon")), None)
            if d is None or place_id != d["entrance"]:
                self.player.delve = None
        self.party_falls_in(place_id)
        self.mentor_left(self.acting, place_id)

    def enter(self, place_id: str) -> None:
        if self.player_of(self.acting).location != place_id:
            self.forget_quarry(self.acting)
            self.see_off(on_road=self.acting)                                     # (f1058) who left in the hours of the way, before the arrival is told
        new_town, old_town = pulse.town_of(self.world, place_id), pulse.town_of(self.world, self.player.location)
        if new_town != old_town:
            self.__dict__.setdefault("_happenings_seen", set()).clear()           # (f323) a new town: its happenings are new to the eye
            self.__dict__.pop("_crowd_told", None)                                # (f385) ...and its crowd
            self._framed_hires = set()                                            # (f347) a hire's first words in a new town earn a frame; each shop in it does not
            telling.noted(self)
            from engine import ambient
            if self.world.peoples_at(old_town) and old_town in self.world.places and not self.world.places[old_town].danger:
                self.player.last_in[old_town] = self.minutes                       # (f331) when the player last left a town
            self._arrival_lines = ambient.since(self.store, self.world, new_town, self.player.last_in.get(new_town), self.minutes)
        self.leave_road(place_id)
        self.__dict__.pop("_streets_cache", None)                                           # (f357) a new place: read the streets afresh
        self.end_contexts(place_id)
        same_place = place_id == self.player.location
        if not same_place:
            self._hire_last = None
            self.end_company(self.acting)                                # (f1103) however they went: nobody is left sitting there
            self.answered_by_deed(self.acting, "move", *self.present)
            if inv.RULES["bind_typed_trades"]:
                from scenes import typed_market
                typed_market.close_quotes(self, self.acting, "left_place")
            getattr(self, "_shop_offers", {}).pop(self.acting, None)    # (c131) a pane left behind cannot authorize a later purchase
            self.leave_deals(self.acting)                                # (f900) a card stands only where it was offered: never again on return
            self.player_of(self.acting).field.pop("approach", None)
            from engine import act as _act
            _act.left(self, self.acting)                                 # (f623) a warning of a deadly drop is of the place left
        self.revisit = self.store.load_place(place_id).populated
        self.player.location = place_id
        self.note_town(place_id)
        self.standing_arrive()
        self.first_arrival = place_id not in self.player.visited
        self._framed_here, self._shown_here = set(), {}                    # (f347) a new place: nothing read about it yet, nobody framed
        if self.first_arrival:
            self.player.visited.append(place_id)
            p = self.world.places[place_id]
            from engine import first_sight
            if first_sight.earned(p):                                    # (f347) a town or the open country earns a first sight; a shop inside a town does not
                self.weight_hint = "major" if p.type == "city" else "rich"
        elif self.revisit:
            self.weight_hint = "brief"                                   # (f347) seen before: what has changed
        self.people_of(place_id)
        if self.revisit and not self.first_arrival:                                           # (f348) who has moved on to something else since: true change for the narrator
            from engine import doings
            self.__dict__.setdefault("_arrival_lines", []).extend(doings.changed_lines(getattr(self, "_doing_changes", []), who=self.acting))
        from engine import moments
        moments.on_enter(self)                                                                # (f348) a possibility: something going on as they walk in
        self.home_arrival()
        self.arc_enter(place_id)
        self.arrive_parts(place_id, same_place)                             # (f394) its parts, and where in it the player stands
        self.bring_prisoners(self.acting, place_id)
        self.party_notice()
        self.trial_notice(on_arrival=True)
        from engine import stay
        stay.reset(self)                                                                      # (f351) the stay starts here

    def people_of(self, place_id: str) -> None:
        """The place's people from their rows, written first if it was never peopled, and who of them is here now. Outside a line a
        place whose people cannot be written keeps whom it has, and is asked again at the next input's edge (f525's review)."""
        try:
            self.residents = populate_place(self.store, self.world, place_id, self.catalog, first_batch=life.FIRST_BATCH)
        except LLMError:
            from engine import operation as _op
            if _op.current() is not None:
                raise                                    # inside a line: the operation rolls back, as before
            self.residents = [n for n in self.store.load_npcs(list(self.store.load_place(place_id).residents or [])) if not n.gone]
            self._people_missing = place_id              # (f525's review) asked again at the next input's edge while the player is here
            console.debug(f"(f525) the people of {place_id} could not be written; the next input asks again")
        self.refresh_present()

    def restore(self, place_id: str) -> None:
        """(f764) The scene put back over the save where the character already stands, as the game opens: an opening is no arrival.
        The people and who is here, a moment still on carried on and one that ended closed, the place's parts and the spot they stand
        at, and the visit's marks fresh; the door reads no arrival on the next line. Nothing of enter() that only an arrival does: no
        period's moment rolled, no garden or hearth, no tales landing, no contact's or hall's notice, no stay begun."""
        self.__dict__.pop("_streets_cache", None)
        self.revisit = self.store.load_place(place_id).populated
        self.first_arrival = False
        self._framed_here, self._shown_here = set(), {}
        self.people_of(place_id)
        from engine import moments
        moments.carry_on(self)
        self.arrive_parts(place_id, True)
        self._door_loc = place_id                                            # (f764) matters.on_arrival: they did not just walk in

    def repopulate(self) -> None:
        """(f525's review) A place whose people could not be written at an entry made outside a line is asked again at each input's edge
        while the player is still there, never left empty for the whole visit; still failing, it is asked at the next edge."""
        place_id = self.__dict__.pop("_people_missing", None)
        if place_id is None or place_id != self.player.location:
            return
        try:
            self.residents = populate_place(self.store, self.world, place_id, self.catalog, first_batch=life.FIRST_BATCH)
        except LLMError:
            self._people_missing = place_id
            return
        self.refresh_present()

    def start_backfill(self) -> None:
        """The scene is on screen and the player is reading: make the rest of this place's people in the background."""
        if life.FIRST_BATCH and not self.combat:
            backfill.start(self.store, self.world, self.catalog, self.player.location)

    def apply_backfill(self) -> None:
        """Add any people the background job has finished to the scene."""
        if not backfill.pending(store=self.store):
            return
        if self.player.location in backfill.collect(self.store, self.world, self.catalog, wait_all=streams.STRICT):   # (f439)
            here = self.store.load_place(self.player.location)
            self.residents = [n for n in (self.store.load_npc(i) for i in here.residents) if not n.gone]
            self.refresh_present()

    def quiet_return(self, log=(), text: str = "") -> bool:
        """(f349) Back somewhere already peopled with nothing new to tell: nobody has moved on to something else, nothing is happening here
        the player has not read, no news has come, nothing was met on the way and the player asked nothing. Then the engine says so in a
        line and the narrator is not called: a passage that says nothing has changed is worse than none."""
        if not getattr(self, "revisit", False) or getattr(self, "first_arrival", False) or log or "?" in (text or ""):
            return False
        if self.__dict__.get("_arrival_lines"):
            return False
        from engine import truth
        here = truth.scene_of(self).view(truth.NARRATOR, "narrator")
        seen = self.__dict__.setdefault("_happenings_seen", set())
        if any((self.player.location, h) not in seen for h in here.lines("happenings")):
            return False
        news_seen = self.__dict__.setdefault("_news_seen", set())
        return not any(h not in news_seen for h in here.lines("news")[:3])

    def stay_tick(self) -> None:
        """(f351) The room changes while the player is in it: one line for the one change worth telling (engine/stay.py)."""
        from engine import stay
        line = stay.tick(self, narrated=getattr(self, "_wrote_turn", False), rng=self.rng)
        if line:
            console.narrate(line)
            self.remember_narration(line)
            pulselog.mark("stay", line, self.minutes, place=self.player.location)                      # (f355)

    def brevity(self) -> str:
        if getattr(self, "revisit", False) and not getattr(self, "first_arrival", False):    # (f943) a place peopled before is still new to a character who has not been here
            return (" The player has been here before: the place and its people have been seen. Say what the "
                    "GAME STATE shows has changed since; if nothing has, say only that they are back, and never invent a change.")
        return ""

    # ---- (f347) what the player has read about this place this visit, so the narrator and the frames say what is new

    def note_shown(self, text: str, *, described_place: bool = True) -> None:
        """Record what a passage printed here gave the player: the place itself, the weather, each present person it described."""
        if not (text or "").strip():
            return
        if described_place:
            from engine import markers
            markers.observed(self, self.acting, text)
        s = self.__dict__.setdefault("_shown_here", {})
        s.setdefault("people", set())
        if described_place:
            s["place"] = True
        low = text.lower()
        if any(re.search(rf"\b{w}\w*", low) for w in voice_rules.V.get("weather_words", [])):
            s["weather"] = True
        paused = bool(voice_rules.PAUSE.search(low))
        for label, _desc, doing in self.people_view():
            key = re.sub(r"^(the|a|an) ", "", label.lower()).strip()
            head = key.split()[-1] if key else ""
            work = [w for w in re.findall(r"[a-z]{7,}", (doing or "").lower())]
            if key and (key in low or (len(head) >= 4 and re.search(rf"\b{re.escape(head)}s?\b", low)) or any(w in low for w in work)):
                s["people"].add(label)                   # the narrator paraphrases an epithet ('a muscular guard'): the noun or their work is enough
                if paused:
                    s.setdefault("paused", set()).add(label)     # (f349) they stopped what they were doing on the page: that is shown once a visit

    def shown_lines(self) -> list[str]:
        """The ALREADY SHOWN THIS VISIT list for the prompts, as plain lines."""
        s = self.__dict__.get("_shown_here") or {}
        out = []
        if s.get("place"):
            out.append(f"the place itself: {self.place.name} has been described; name only what changes")
        if s.get("weather"):
            out.append("the weather and the light")
        out += [f"{p}, and what they are doing" for p in sorted(s.get("people", ()))]
        out += [f"{p} pausing their work to speak: shown once already; from now on the words come while the hands keep at it"
                for p in sorted(s.get("paused", ()))]
        return out

    def restore_map(self) -> None:
        """(f733) The campaign's own places put back on the map from the save, at every open whatever its count of inputs (world:open
        runs once for each count), wherever the scene is made over the save (engine/session.py scene): every character's homes and
        the road's stop they stand at, then what was found (a place found from inside a house hangs from the house), then each
        dungeon's entrance and its way (a dungeon may lie beneath a found place). It reads the save and writes nothing to it.
        (f734) Last, each stop keeps only its ways to places now on the map."""
        records = self.store.characters()
        for record in records:
            self.ensure_homes(record)
        for record in records:
            self.ensure_road_place(record)
        from scenes import shared_road
        shared_road.restore(self)                    # (c198) Turning off enrollment must not erase a saved place.
        self.ensure_discoveries()
        self.place_dungeons(self.store.load_dungeons())
        for record in records:
            self.mend_road_place(record)

    def off_map(self) -> list[tuple]:
        """(f736) Every character the save holds (store.characters()) whom it stands at a place no longer on the map, with where they
        would wake, read from their saved record: (id, the place gone, where they go, the record). Reads; writes nothing."""
        return [(r.character.id, r.location, self.waking_place(r.character.id, r), r) for r in self.store.characters()
                if r.location not in self.world.places]

    def stand_read(self) -> None:
        """(f736) The reading half, where every scene is built (engine/session.py scene, after restore_map): the scene's own character,
        whom the save stands off the map, stands where they would wake, in memory, never inside a dungeon, so nothing that reads where
        they stand meets a place off the map. It writes nothing: the opening writes it (stand_on_map)."""
        for cid, lost, at, _ in self.off_map():
            rec = self.player_of(cid) if cid == self.acting else None
            if rec is not None and rec.location not in self.world.places:
                rec.location, rec.delve = at, None

    def stand_on_map(self) -> None:
        """(f736) The writing half, inside the opening's operation: each character the save stands off the map (off_map) is saved where
        they would wake, the scene's own as the scene stands them. What the crash log and the scene's own character are told is kept
        for open_world, which writes and returns it once the operation stands: a failed opening gives all of it back."""
        from engine import told
        stood = []
        for cid, lost, at, rec in self.off_map():
            own = cid == self.acting
            rec = self.player_of(cid) if own else rec
            if rec.location not in self.world.places:
                rec.location, rec.delve = at, None                          # (f736) stood where they would wake, never inside a dungeon
            if own:
                self.store.save_player(rec)
            else:
                self.store.save_player(rec, cid)                             # (f736) another character the save holds, under their own id
            stood.append((cid, lost, rec.location, told.say("place_gone", self.store.meta.turn, place=self.world.places[rec.location].name)
                          if own else ""))
        if stood:
            self._stood = stood                                              # (f736) a `_` name: the operation's rollback takes it back

    @actor.bound
    def open_world(self) -> list[str]:
        """(f466) What the world owes the save as the game opens (the dungeons made or remade, the field's uses kept whole, and the
        pulse up to now), as one world operation, world:open, under the "#start" dice (f439). Its id is drawn before it opens and
        repeats at the same count of inputs: an open stopped in the middle of it finds nothing committed and runs it again; an open
        after a stood one finds its record and runs nothing, so the load-time pulse never runs twice (survey 12.1). Its failure is the
        world's: rolled back alone, written to logs/crash.log, the player told nothing. (f733) The map it opens on is the save's
        already (restore_map), so a skipped opening loses nothing of it. (f736) First it writes who the save stands off the map
        (stand_on_map); an opening that did not (it stood at an open before, or did not stand now) leaves them to an operation of the
        opening's own, and if that fails too they stand where they would wake for this sitting alone. Returns the lines that tell the
        scene's own character, for run() to show after the passage read last."""
        from engine import crashlog, operation as _op
        streams.begin(self.store.meta.seed, self.store.meta.steps, "#start")    # (f439) what happens as the game opens is decided too
        op_id = streams.new_id(_op.ID_DIGITS, stream="ops")
        if self.store.find_operation(op_id) is not None:
            console.debug("the world's opening stands from the last open: not run again")
        else:
            with self.input("#start", "opening"), self.operation("world:open", "#start", world=True, op_id=op_id) as opening:
                if config.SHARED_CONSEQUENCES and opening.steps == 0:
                    from scenes import shared_road
                    shared_road.enroll(self)
                self.stand_on_map()                                          # (f736) first: the pulse may read the record again
                self.ensure_dungeons()
                self.ensure_field_uses()
                self.run_pulse()
        if self.off_map():
            with self.input("#start", "opening"), self.operation("world:open", "#start", world=True):
                self.stand_on_map()                                          # (f736) the moves alone, the opening's work not run twice
        if mentor.record_owed(self.store):                                   # (f857) her record, once per campaign; a save from before gets it here
            with self.input("#start", "opening"), self.operation("world:open", "#start", world=True):
                self.store.save_npc(authored.make(mentor.M["npc"], self.world))
        self.stand_read()                                                    # (f736) a failed operation gave the record back from the save
        lines = []
        for cid, lost, at, line in self.__dict__.pop("_stood", ()):
            crashlog.record(RuntimeError(f"stood at '{lost}', which is not on the map: stood at '{at}' instead"), "a save opened",
                            place=lost, character=cid)
            lines += [line] if line else []
        return lines

    def recover_unshown(self) -> bool:
        """(f467) What stood before the game last closed and was never shown (the operations whose presentation entries are still in the
        save: committed, then the game died before their telling, Bundle C decision 8): shown once, now, oldest first, through the
        installed bindings (the recorder, the turn log and the gate see it as they see any line), after one line that says it is of
        before (engine/failures.py shown_later). Each entry's held calls are made again, mended under this load's cast (engine/names.py
        mend_pronouns); an entry with no held lines, or whose passage was never written (a marker), is followed by plain lines of what
        its rows record, filled from their facts (failures.stood_lines). Then its entry goes (mark_shown): nothing waits past one load.
        No model call is made. True when something was recovered."""
        from engine import names, operation as _op
        pending = self.store.unshown()
        if pending:
            # (c154) Legacy entries without a recipient belong to the original character.
            legacy = self.store.load_player(FIRST).character.id if any(not e.get("actor") for e in pending.values()) else None
            pending = {key: entry for key, entry in pending.items() if (entry.get("actor") or legacy) == self.acting}
        if not pending:
            return False
        records = self.store.load_operations()["ops"]
        order = {o["id"]: i for i, o in enumerate(records)}
        delivered_waits = {r["wait_shown"] for o in records for r in o.get("rows", ()) if "wait_shown" in r}
        ids = sorted(pending, key=lambda i: (pending[i].get("steps", 0), order.get(i, -1)))

        def shared(op_id):
            entry = pending[op_id]
            if not entry.get("actor"):
                return False
            if "local_only" in entry:
                return not entry["local_only"]
            record = records[order[op_id]] if op_id in order else {}
            return bool(record.get("actor") == self.acting and gameplay(record.get("text", "")))

        def mended(x):
            return names.mend_pronouns(x) if isinstance(x, str) else x

        told = {i for e in pending.values() for c in (e.get("calls") or []) if c[0] == "waited" for i in c[1]}   # (f722) told by a telling that stood
        headed = self._recovered_told = False

        def head():                                                        # (f1043) said before the first thing shown, never over nothing
            nonlocal headed
            if not headed:
                headed = True
                with actor.input_origin(actor.actor_of(self), None if any(shared(i) for i in ids) else ""):
                    console.narrate(failures.shown_later(self.rng))

        for op_id in ids:
            with actor.input_origin(actor.actor_of(self), None if shared(op_id) else ""):
                entry = pending[op_id]
                excerpts = []

                def publish(name, *args, **kwargs):
                    head()
                    fn = getattr(console, name)
                    if name in {"narrate", "say", "npc_says", "dialogue", "ledger"}:
                        self._recovered_told |= name != "ledger"
                        from engine import interpreter_context
                        with interpreter_context.published_output(name) as delivered:
                            fn(*args, **kwargs)
                        excerpts.extend(delivered)
                    else:
                        fn(*args, **kwargs)
                        if name == "note" and op_id in order:
                            from engine import interpreter_context
                            record = records[order[op_id]]
                            proof = record.get("purchase_authority") or {}
                            support_note = record.get("support_note") if record.get("actor") == self.acting else ""
                            excerpts.extend(interpreter_context.page([(name, args, kwargs)], price_note=proof.get("price_note"),
                                                                      support_note=mended(support_note)))

                calls = entry.get("calls")
                if calls is None:                                          # an entry from before the calls were kept: its lines, as narration
                    calls = [["narrate", [line], {}] for line in entry.get("lines", [])]
                untold = not calls or any(c[0] == "marker" and not c[2].get("receipts")
                                          and not (c[1] and op_id in told) for c in calls)
                for name, a, k in calls:
                    if name == "marker" and k.get("receipts") and not k.get("told_by") and not (a and op_id in told):
                        for receipt in k["receipts"]:
                            line = mended(trade_narration.recovered(receipt, self.minutes))
                            publish("narrate", line)
                    fn = getattr(console, name, None) if name not in ("marker", "waited") else None
                    if fn is not None and entry.get("gated"):
                        args = tuple(mended(x) for x in a)
                        kwargs = {kk: mended(v) for kk, v in k.items()}
                        with console.passed():                     # (f848) shown as it was held: gated once, a gesture kept
                            publish(name, *args, **kwargs)
                    elif fn is not None:
                        publish(name, *[mended(x) for x in a], **{kk: mended(v) for kk, v in k.items()})
                if untold:
                    rec = self.store.find_operation(op_id) or {}
                    rows = [r for r in rec.get("rows", []) if r.get("facts") and not r.get("shown")
                            and not (r.get("wait_line") and op_id in delivered_waits)]
                    for line in failures.stood_lines(rows, self.rng) if rows else []:
                        publish("narrate", mended(line))
                self.store.mark_shown(op_id, recovered_excerpts=excerpts)
            _op.present(op_id, "recovered")
        self.recovered_at_load = self.__dict__["_recovered_unreported"] = len(ids)
        return True

    @actor.bound
    def run(self) -> None:
        # (c132) Opening, work between prompts and closing all belong to the active customer's row.
        with self.customer_rows(self.acting, "sitting") as present:
            if not present:
                if self.row_gone(self.acting, self.player_of(self.acting)):
                    self.row_lost()                                             # (f921) taken over before the sitting began
                return
            self.opening()
            if self.lost_row:
                return
            while True:
                telling.save(self)                                              # (f761) what was noted outside any operation, before a close can come
                self.start_backfill()
                text = console.ask(main=True)
                while self.show_private_help(text):
                    text = console.ask(main=True)
                self.apply_backfill()
                self.repopulate()                                               # (f525's review) people an entry could not write, asked again
                if not text or isinstance(text, str) and text.lower() in QUIT_WORDS:
                    with self.received_input(text, loop_control=True) as admitted:
                        if not admitted or not text:
                            continue
                        if self.save_character(self.acting):
                            console.note("Saved. Run main.py again to continue.")
                        return
                if not self.play(text):                                         # (f721) one path for a typed line and a pane's command
                    if not self.lost_row:
                        telling.save(self)                                      # (f761) the menu closes the sitting too: nothing noted is lost
                    return

    @actor.bound
    def opening(self) -> None:
        """(f751) All an open does before its first prompt, one path for the game, simlib's reopen and the acceptance tool."""
        with self.customer_rows(self.acting, "sitting") as present:
            if not present:
                if self.row_gone(self.acting, self.player_of(self.acting)):
                    self.row_lost()
                return
            try:
                self._open_character()
            except RowLost:
                self.row_lost()                                             # (f921) an operation of the opening found the row taken over
            except StalePlayer:
                # (f921) a save of the opening met a newer row of this character: what changed is taken, and the opening runs again once
                self.store.refresh_player(self.player_of(self.acting))
                self._open_character()

    def _open_character(self) -> None:
        moved = self.open_world()                                           # (f736) and the lines that tell who it stood elsewhere
        recovered = self.recover_unshown()                                  # (f467) first: what stood before the game last closed, never shown
        told = recovered and self._recovered_told
        # (f949) a first line recovered at this open: no waking written over it; (f1042) nor over a game played by its panes, whose steps no turn counts
        first_time = self.store.meta.turn == 0 and self.store.meta.steps == 0 and not told
        me = self.player_of(self.acting)
        if me.location in me.visited:
            self.restore(me.location)                                       # (f764) stood here before: put back, never arrived at again
        else:
            self.enter(me.location)                                         # a new game's first waking, or a save set down where never entered
        self._quirk_loc = me.location                                       # (f1046) the first walk from here is an arrival like any other
        self.restore_quarry(self.acting)
        if not self.save_character(self.acting):                            # (f720) where the opening stands them is the save's, for a first operation that fails
            return
        self.weight_hint = "major" if first_time else None                 # a reload narrates nothing on entering; the next passage is weighed on its own
        kit_text = ""
        c = self.player.character
        if not c.kit_given:
            kit_text = give_starting_kit(c, f"{c.custom_class} ({c.archetype.value}): {c.class_summary}", c.uses_companions, self.world,
                                         streams.fixed(self.store.meta.seed, "kit", self.acting))    # (f745) outside any input: the campaign's die
            self.store.save_player(self.player)
            console.debug(f"starting kit: {kit_text}")
        if not self.present and self.residents:
            console.debug("residents are home at this hour")
        if first_time:
            self.opening_passage(
                "The player has just woken here, lying on the ground, returned from death. "
                f"They remember the Threshold only faintly. {kit_text} Their first breath tears in. "
                "Open with that single breath, described once (mention the gasp only once in the whole passage), "
                "then describe what they see."
            )
        else:
            saved, shown = self.store.load_story()
            if shown:
                self.recent_narration = saved[-6:]
            if told or recovered and self.store.load_combat():             # (f1043) a fight goes on: its own lines come next, never a calm scene
                pass                                                       # (f467) the remembered passage is of before what was just told: not shown again (owner question 12)
            elif not shown or recovered:                                   # (f1043) what stood had no words of its own: the scene is told as it now is
                from engine import stay
                self.opening_passage(f"The player is {stay.inside(self) or 'here'}, picking up where they left off. Describe the scene, "   # (f995)
                                     "mentioning at most two of the people present.")            # (f413) no length (f375)
            elif shown.get("type") == "dialogue":
                console.dialogue(shown.get("before", ""), shown.get("speaker", ""), shown.get("speech", ""), shown.get("after", ""))
            elif shown.get("type") == "says":
                console.npc_says(shown.get("speaker", ""), shown.get("speech", ""), shown.get("gesture", ""))
            elif shown.get("type") == "note":
                console.note(shown["text"])
            elif shown.get("type") == "ledger":
                console.ledger(shown["text"])
            elif shown.get("speaker"):
                console.narrate(shown.get("text", ""), speaker=shown["speaker"])     # (f1051) a passage they speak in
            else:
                console.narrate(shown.get("text", ""))
            if kit_text:
                c = self.player.character
                held = [i.name for i in [*c.equipment.values(), *c.inventory]] + [f"{m.name} ({m.description})" for m in c.companions]
                console.note(f"Checking your belongings, you find: {', '.join(held + [money.fmt(c.coins)])}.")
        for line in moved:
            console.note(line)                                              # (f736) after what was read last, which was of before
        self.show_exits()
        from services.fight import FightService
        let_go = self.store.take_notice("fight_let_go")                     # (f507) a migration let a saved fight go: told once, here
        lost = FightService.purpose_of(let_go)                             # (f765) ...with what it was for, when its row said it
        saved_fight = self.store.load_combat()
        if saved_fight:
            self.combat = CombatScene.resume(self, saved_fight)     # (f503) None for a row that cannot be read: the fight is let go, not the game
            if self.combat is not None:
                console.note("You are still in the middle of a fight!")
                self.combat.show()
            else:
                lost = FightService.purpose_of(saved_fight)
                self.store.save_combat(None)                        # (f507) the row goes with the fight, and the player hears of it once
                let_go = True
        self.let_go_purpose(lost)
        if let_go:
            console.narrate(failures.fight_let_go(self.rng))
        self.show_header()
        self.let_go_unread(self.acting)                                     # (f936) a question no reader switched on can take is never asked again
        self.ask_again(self.store.load_question(self.acting))                # (f460) the world was waiting on an answer when the save closed: ask again, once

    def ask_again(self, asked: dict | None) -> None:
        """(f460) A question kept in the save asked again, as it was asked: when a save opens on it, and (f846) when a line ran beside it
        and left it standing."""
        if asked and asked.get("question"):
            if asked.get("speaker"):
                console.say(asked["question"], asked["speaker"])             # (f461) in the voice it was asked in
            else:
                console.note(asked["question"])

    def let_go_row(self) -> dict:
        """(f846) What the line's row says of the question it met: let_go when the question went (the line let it go and it no longer
        stands), kept when it stands still (a command ran beside it, or the line was not taken)."""
        if not self.let_go:
            return {}
        stands = (self.store.load_question(self.acting) or {}).get("kind") == self.let_go
        return {"kept": self.let_go} if stands else {"let_go": self.let_go}

    def line_here(self, what: str, words: str) -> bool:
        """(f846) What a typed line's words name here, by the engine's own readings, for the question rule (engine/questions.py anchored),
        of the acting character: `exit` a way out of here (engine/exits.py match); `place` a place the engine knows other than
        here (goes_to_place, or a building of this town by its kind, truth.yaml building_words); `present` someone here (mentor.addresses)
        or a thing lying here; `carried` a thing carried or worn (named as listening.said names one). Reads only."""
        from engine import exits, mapview, mentor as _mentor, truth
        from engine import inventory as _inv
        from scenes.listening import said
        low = " ".join((words or "").lower().split())
        me = self.player_of(self.acting)
        if what == "exit":                               # (f846) compared whole: every word one of the way out's own
            top = self.here_top()
            if not top or me.delve or exits.match(self.world, top, f"go {low}")[0] is None:
                return False
            own = {"the", "out", "of", "by", "through", "along", *exits.ROAD_WORDS, *(w for ws in exits.SECTOR_WORDS.values() for w in ws)}
            own |= {w for gp in exits.groups(self.world, top) for m in gp["members"] for w in re.findall(r"[a-z']+", (m["name"] or "").lower())}
            return all(w in own for w in re.findall(r"[a-z']+", low))
        if what == "place":                              # (f846) compared whole: a place's name, or a building of this town by its kind
            name = re.sub(r"^(?:(?:to|toward|towards|into|for|at|in)\s+)?(?:the\s+)?", "", low).strip(" .!,")
            top = mapview.top_of(self.world, me.location)
            for pid, p in self.world.places.items():
                if p.type == "road" or pid == me.location or mapview.top_of(self.world, pid) not in (pid, top):
                    continue
                if name and name == re.sub(r"^the\s+", "", p.name.lower()):
                    return True
            kinds = {k for k, ws in truth.T["building_words"].items() if name in {w.lower() for w in ws}}
            return any(p.type in kinds and pid != me.location and mapview.top_of(self.world, pid) == top for pid, p in self.world.places.items())
        if what == "present":
            return any(_mentor.addresses(low, n) for n in self.present) or any(said(_inv.label(i), low) for i in self.ground_here())
        if what == "carried":
            c = me.character
            return any(said(_inv.label(i), low) for i in [*c.inventory, *[x for x in (c.equipment or {}).values() if x]])
        return False

    def let_go_purpose(self, purpose) -> None:
        """(f765) A saved fight let go of at load hands what it was for to its kind's let-go entry (scenes/combat_scene.py PURPOSES: the
        gate's town is rolled for as if no fight had begun), as an operation of the opening's own; a kind with no entry, or a fight for
        nothing beyond itself, hands on nothing."""
        from scenes.combat_scene import PURPOSES
        kind = PURPOSES.get(purpose.kind) if purpose is not None else None
        if kind is None or kind.let_go is None:
            return
        with self.input("#start", "opening"), self.operation("world:open", "#start", world=True):
            kind.let_go(self, dict(purpose.data))

    @contextmanager
    def input(self, text: str, kind: str):
        """(f721) An input is opened and closed here and nowhere else: a typed line ("line"), a pane's command ("command"), and what
        the world owes the save as the game opens ("opening"). Opened: the line's fields start fresh and the write fence is armed
        for its life (begin_line), and no question is read inside it (f461). A line and a command are typed, so each is counted and
        its dice and its budget begin (new_input, f439, f468), and (f464, f498) a telling asked for inside an operation is a passage
        operation after it; the opening is not typed: its dice are its caller's ("#start"), and it has no count and no budget.
        Closed whatever happens: nothing collecting, the fence down, a typed input's count given back when nothing of it stood, and
        its budget closed with the stand-ins it showed.
        Then, for a typed input that ran to its end, its one closing line (closing_line), so whoever played it reads it."""
        typed, ended = kind != "opening", False
        with actor.check_turn(self, live=True) if typed else nullcontext():
            self.begin_line()
            self._purse_at = len(ledger.this_turn()) if typed else None   # (f806) how many rows the input found: the rest are its own
            try:
                scope = kind == "command" and not (text[1:].strip().lower() in self.SHOP_VIEWS and self.shop_window_trial())
                with (console.scope(text) if scope else nullcontext()), questions.fence():
                    if typed:
                        self.new_input(text, story=(kind == "line"))
                        self.collecting = True
                    yield
                    if typed:
                        self.collecting = False
                        self.carry_out(text)                        # (f875) last, after every passage and remark: untold now is untold
                    ended = True
            finally:
                self.collecting = False
                self._purse_at = None
                self.store.arm(False)
                if typed:
                    if not self.line_ops:
                        self.store.reload_meta()            # (f753) nothing of it stood: its count is given back, so typed again it meets the same dice
                    self.input_count = None
                    from engine import budget
                    self.last_budget = budget.close(stand_ins=[o.kind for o in self.line_untold])
            if typed and ended:
                self.show_waiting()                                 # (f722) nothing said is lost: what still waited is read before the close
            line = self.closing_line(text) if typed and ended else None
            if line:
                console.note(line)
            if ended:
                self.show_last_notes()                              # (f1058) the game's note is the last thing on the page
            self.watch_fight(text)                                  # (f760) the suite's check: the fight is its row as an input ends

    MENU_COMMANDS = ("menu", "mainmenu", "saves")
    ROW_LOST = "This character's save was changed somewhere else while you were playing. Nothing was written over it. Back to the main menu."

    def row_gone(self, actor_id: str, record) -> bool:
        """(f921) The character's save row holds another character now, or none: what `record` read of it is lost (c329's test)."""
        with self.store.character_rows(actor_id) as saved:
            return not saved and not (self.store.active_player_slot == FIRST and self.store.player_row_current(record))

    def row_lost(self) -> None:
        """(f921) The sitting ends at the main menu with one plain line, and nothing more is written to the character's row."""
        if not self.lost_row:
            self.lost_row = True
            console.note(self.ROW_LOST)
        self.to_menu = True

    def save_character(self, actor_id: str) -> bool:
        """(f921) A save outside any operation (the opening, quit, the menu): what another writer changed of the same character is taken
        first (c198), and a row that holds another character is never written. False when the row is lost."""
        with self.store.transaction(), self.store.character_rows(actor_id) as saved:
            me = self.player_of(actor_id)
            read = me._host_row is not None                         # (f921) a record that never read a row is written as it was, if none is there
            if not saved and self.row_gone(actor_id, me) and (read or self.store.player_text() is not None):
                self.row_lost()
                return False
            if read:
                self.store.refresh_player(me)
            self.store.save_player(me, current=read)
        return True

    def customer_rows(self, actor_id: str, command: str):
        if command == "useitem":
            return self.store.character_rows(actor_id)
        if self.store.versioned_actor_rows or config.INVESTIGATION_EVIDENCE or (actor_id != FIRST and self.store.player_text(actor_id) is not None):
            return self.store.character_rows(actor_id)
        if inv.RULES["verify_purchase_authority"] or inv.RULES["bind_typed_trades"] or (inv.RULES["bind_shop_clicks"] and
                command in (*self.SHOP_VIEWS, "shopbuy", "shopsell", "deal", *self.MENU_COMMANDS, "quit")):
            return self.store.character_rows(actor_id)
        return nullcontext(True)

    @contextmanager
    def received_input(self, text: str | dict, *, loop_control: bool = False):
        """(c138) Only an input that reaches its normal close has a terminal receipt."""
        request_id = getattr(text, "request_id", None)
        owner = actor.actor_of(self)
        who = self.acting
        if request_id is not None and not self.store.input_outcomes.start(who, request_id, getattr(text, "payload", text)):
            yield False
            return
        previous, owner.input_request = owner.input_request, request_id
        try:
            with actor.check_turn(self), actor.input_origin(owner, text):
                yield True
            if request_id is not None:
                state = "complete" if loop_control else {True: "complete", False: "failed", "part": "partial"}[self.stood]
                self.store.input_outcomes.finish(who, request_id, state)
        finally:
            owner.input_request = previous

    def show_private_help(self, text: str | dict) -> bool:
        question = help_question(text)
        if question is None:
            return False
        from ui import help_reference
        with console.scope("#help"):
            console.show_help(help_reference.answer(question, debug=actor.prefs().debug, disguise=self.can_choose_disguise()))
        return True

    @actor.bound
    def play(self, text: str | dict) -> bool:
        """(f721) One input of the game's loop by one path: the log's row is opened (f385: a button that does something is a row
        too), the input is played (a typed line: turn; a pane's command: command_input), and its row and the header are written
        once (close_input). False when the loop ends (the menu was asked for)."""
        if self.show_private_help(text):
            return True
        from core.typed import is_pane_action
        from engine import observation_answers
        from scenes import character_controls
        pane = isinstance(text, dict)
        if pane and not is_pane_action(text):
            raise ValueError("Invalid pane action")
        name = text["action"] if pane else (text[1:].lower().split(maxsplit=1) or [""])[0] if text.startswith("#") else ""
        try:
            with self.received_input(text) as admitted:
                if not admitted:
                    return True
                with self.customer_rows(self.acting, name) as present:
                    if not present:
                        if self.store.row_taken_over(self.player_of(self.acting)):
                            raise RowLost("the character's save row is unavailable")
                        self.stood = False
                        console.note(self.STALE_OFFER)
                        return name not in self.MENU_COMMANDS
                    with self.store.character_rows(self.acting) as saved:   # (f925) every input reads its row first, as turn() does
                        if saved:
                            self.store.refresh_player(self.player_of(self.acting))
                    selected = None
                    if pane:
                        if name == "use_ability":
                            selected = character_controls.choices(self, self.acting).get(text["choice"])
                        line = selected[0] if selected else ("Use ability" if name == "use_ability" else "Mark quarry")
                    else:
                        line = str(text)
                    command = selected is None and (pane or line.startswith("#"))
                    before = self.player_of(self.acting).location if command else ""
                    bar = self.header_key() if command else None
                    turnlog.begin(taps=True)
                    observation_answers.position(self, "before")
                    if selected:
                        self.turn(line, selected=selected[1])
                        with console.scope("#character"):
                            self.command("#character")
                    elif pane:
                        self.command_input(line, pane_action=text)
                    elif command:
                        self.command_input(line)
                    else:
                        self.turn(line)
                    observation_answers.position(self, "after")
                    return self.close_input(line, command, before, bar)
        except RowLost:
            self.row_lost()                                                 # (f921) operation() handles every other StalePlayer
            return False

    def command_input(self, text: str, *, pane_action: dict | None = None) -> bool:
        """(f463) A pane's command is a whole operation too: all of it, or none of it. (f498) A telling it asks for (a fight begun
        from the pack's button, a draught's passage) is a passage operation after it, told once it stands. True when it stood."""
        from core.typed import command_name, disguise_choice
        name = pane_action["action"] if pane_action else command_name(text)
        op = None
        submitted = text
        if name == "shopbuy":
            text = self.shop_input(submitted)
        elif name in ("gearequip", "gearunequip", "correct") and len(submitted.split()) > 2:
            text = " ".join(submitted.split()[:2])  # (c141) A row precondition does not change the action's dice.
        elif name == "disguise" and (choice := disguise_choice(submitted)) and choice[2]:
            text = f"#disguise {choice[1]} as {choice[3]}"
        with actor.check_turn(self), self.input(text, "command"):
            def _command(op):
                if name == "shopbuy" and inv.RULES["verify_purchase_authority"]:
                    self.authorize_shop_selection(op, submitted)
                if pane_action:
                    if pane_action["action"] == "mark_quarry":
                        got = self.mark_quarry(self.acting, pane_action["choice"])
                    else:
                        got = console.action_result("That choice is no longer available.", facts={"available": False, "refused": True})
                    with console.scope("#character"):
                        self.command("#character")
                else:
                    got = self.command(submitted)
                self.turn_notes()
                return got
            op, refresh = self.asked_operation(f"command:{name}", text, _command, where="command")
            if refresh is not None and op is not None and op.state == "committed":
                with console.scope(submitted if name in self.SHOP_VIEWS else "#shop"):
                    self.show(refresh)
            self.run_passages()
            self.say_remarks(text)                         # (f850) a remark a pane's command made due is said at its end, as a line's is
            self.stood = op is not None and op.state == "committed"
        return self.stood

    def turn_notes(self) -> None:
        """(f854) The first-time notes hung on the turn's end (engine/notes.py), for the acting character, outside a fight: inside the
        operation that ends the input; (f1058) what it notes is told after a remark."""
        if not self.combat:
            from engine import notes
            notes.at_turn_end(self, self.acting)

    SILENT = "Nothing comes of that here. Try it another way, or say plainly what you want to happen."   # (f391) in the world's words

    def closing_line(self, text: str) -> str | None:
        """(f721) The one line that closes an input, chosen here and nowhere else, by how it stood: it was not taken (f437, f449:
        in the narrator's words, never the machinery); it stood in part (f463: which part, and that the rest did not); it showed
        the player nothing at all (f385, marked by the tail); or there is none."""
        if self.stood is False:
            return self.failed_line(text)
        if self.stood == "part":
            return self.part_line()
        return self.SILENT if self.silent else None

    def close_input(self, text: str, command: bool, before: str = "", bar=None) -> bool:
        """(f721) The loop's one close of an input: the log's row and the header. `before` and `bar` are a pane command's: where
        its character stood and what the top bar showed. False when the loop ends."""
        stood = self.stood
        rolled = stood is False
        if not command:
            row = {"deeds": self.deed_outcomes(), "failure": "" if stood is True or self.last_crash else self.last_failure,
                   "crash": self.last_failure if stood is not True and self.last_crash else "",
                   "stood": {True: "all", False: "none"}.get(stood, "part"), "stand_in": bool(self.line_untold),
                   **self.let_go_row()}                                # (f833) every row of the line says which question it let go
            leaving = False
        else:
            leaving = self.to_menu
            if not leaving:
                self.pane_arrival(before)
            crashed = rolled and self.last_crash
            row = {"command": self.command_row(text, before, bar), "failure": self.last_failure if rolled and not crashed else "",
                   "crash": self.last_failure if crashed else ""}
        if not leaving:
            row.update(world_failed=self.world_failures(), budget=self.last_budget, ops=self.line_record(), recovered=self.take_recovered())
        else:
            with console.scope(text):                                    # (f921) "Saved." once the row is written, in the command's scope
                if self.save_character(self.acting):
                    console.note("Saved.")
        turnlog.end(rolled, **row)
        if leaving:
            return False
        if not command or self.header_key() != bar:                      # (f372) a hire, a sale or a walk from a pane moves the coin, the clock or the place
            self.show_header()
        return True

    def failed_line(self, text: str) -> str:
        """(f437) What the player reads when the turn could not be taken. (f449) A line that has now failed twice running on the game's own
        fault (logs/crash.log has it) is told to be left: saying it a third time will not help. The count is by the line's words, kept
        small. (f644) A deed taken back because the spoken reply to it could not be written is told as that."""
        if not self.last_crash:
            unsaid = bool(self.line_failed) and self.line_failed[-1].speech
            return (failures.reply_not_come(self.rng) if unsaid else None) or failures.not_taken(self.rng)
        key = " ".join(text.lower().split())[:120]
        n = self.broken.get(key, 0) + 1
        self.broken[key] = n
        while len(self.broken) > 50:
            self.broken.pop(next(iter(self.broken)))
        return failures.not_possible(self.rng) if n >= 2 else failures.not_taken(self.rng)

    def command_row(self, text: str, before: str, bar) -> dict:
        """(f385) A # command's row: what it changed (the place, the clock, the coin: the top bar), and whether it is only a view."""
        from ui.gui.bridge import VIEWS
        changed = (["place"] if self.player.location != before else []) + (["clock or coin"] if self.header_key() != bar else [])
        from core.typed import command_name
        name = command_name(text)
        return {"text": text, "turn": self.store.meta.turn, "changed": changed, "view": text.startswith("#") and name in VIEWS}

    def name_ids(self) -> None:
        """Who is who, for anything kept under a stable id instead of a name (engine/canon.py opinions): the hires, Maren, the player."""
        from engine import canon, mentor
        canon.set_ids({**{m["name"]: m["id"] for m in self.player.party if m.get("name") and m.get("id")}, mentor.NAME: "maren",
                       self.player.character.name: self.player.character.id})      # (f480) the character by their id ("player" with one)
        canon.bind_journal(lambda kind, actor, target, text, data: self.store.journal(self.minutes, kind, actor, target, text, data, self.last_text[:80]))
        from engine import names, party as rules                # (f412) each companion's pronoun, for what reaches the screen
        names.set_cast({m["name"].split()[0]: rules.pronoun_of(m) for m in self.player.party if m.get("name") and m.get("permanent")})

    def new_input(self, text: str, story: bool) -> None:
        """(f439) A new input, a typed line or a pane's command: the campaign counts it, inside the turn's transaction (a turn rolled back
        takes its count back with it, so the line tried again meets the same dice), and every stream of dice starts again from the seed,
        a count and the line (engine/streams.py). (f639) A line of the story starts from the count of story inputs, so a pane looked at
        between two lines moves none of the story's dice; a command starts from the count of every input, which no line's key can be.
        (A session that must replay exactly, streams.STRICT, takes in the residents made in the background at the input's edge before
        this, outside the transaction: apply_backfill in run().)"""
        meta = self.store.meta
        meta.steps += 1                                             # (f753) saved with the player at every commit: the first that stands saves it
        if story:
            meta.story_steps += 1
        self.input_count = (meta.steps, meta.story_steps)
        streams.begin(meta.seed, meta.story_steps if story else meta.steps, text)
        from engine import budget
        budget.open()                                               # (f468) the input's minute of model time begins; closed when the line is done

    HELD = ("narrate", "say", "npc_says", "dialogue", "note", "wait", "ledger", "combat_numbers", "legendary_reveal",   # (f463) the story bindings an operation holds
            "combat_state", "combat_panel", "inventory_observation")     # (c190) Publish the actor's inventory view only after its operation stands.
    PANE = ("combat_state", "combat_panel")     # (f497) held, but no lines of the page: load re-shows the pane from the row (enter), so they are
    #                                             kept off the record's presentation entry and the turn log's lines
    FIRST = ("combat_state",)   # (f790) the engine's outcome first: the window's pane shows a committed state before the passage is told
    REVEAL = ("opening",)       # (f790) ...except behind a fight's opening: its first sight is told before the pane shows it (the owner)
    ROLLED = tuple(actor.HOMES)     # (f720) what a failed operation puts back: declared in engine/actor.py (FIELDS, ATTRS), read by the session

    def begin_line(self) -> None:
        """(f463) A line begins: nothing of the last one's operations is kept, and the write fence is armed for its life."""
        tail = self.store.journal_tail(1)                  # (f631) the line's fields start fresh on the turn's context (engine/actor.py)
        actor.turn_of(self).begin_line(line_from=self.player.location, line_log=tail[-1]["seq"] if tail else 0)
        self.store.arm(True)

    def flush_prepared_records(self):
        # (c182) Restocking during interpretation has a separate world cause and revision before terms are bound.
        if self.store._later:
            with self.operation("world:prepared_records", world=True):
                pass

    @contextmanager
    def operation(self, kind: str, text: str = "", where: str = "turn", world: bool = False, op_id: str = ""):
        """(f463) One operation of the line: all of it stands or none of it does, with its record in the save (engine/operation.py,
        storage/campaign.py commit_operation). Inside: the store counts an operation open (the write fence lets its writes through), one
        transaction, the session's snapshot of what the database does not hold (f455), and the hold over the story bindings: what the body
        would show is kept on the operation and released, in order, once it has committed, so nothing the player reads is ever of an
        operation that did not stand; the record's presentation entry keeps the lines until they are shown (mark_shown), for a game
        closed in between (f467). On the model's failure (LLMError) or the game's own fault (any other exception, written to logs/crash.log
        as f449 did for the turn) the operation is rolled back through the session, the store is reloaded, the held lines are dropped,
        and the line goes on or stops as turn() decides; an Interrupt passes out untouched. Nothing is caught for the caller to see but
        `op.state`: committed or rolled_back.
        (f466) `world`: one of the world's own operations (the pulse, the arrival, the law, the tail, the game's opening), apart from the
        player's: its failure is rolled back alone and written to logs/crash.log, it halts nothing, and the player is told nothing of it
        (Bundle C, owner question 4); the line's outcome is of the player's operations alone (line_failed), the world's failures kept
        beside it (line_world_failed) for the turn log. `op_id`: an id drawn beforehand, when the caller looked for its record first."""
        from engine import asked as _asked, operation as _op, road_aid_writes
        from storage import material_writes
        watching = inv.RULES.get("verify_purchase_authority") and (
            kind.startswith("action:") or kind == "command:shopbuy")
        if watching:
            self.flush_prepared_records()
        index = len(self.line_ops) + len(self.line_failed) + len(self.line_world_failed)
        pending0 = list(self.pending)                # (f493) the line's held narration as this operation found it, to put back whole
        fight0 = self.fight_memory()                 # (f496) what the player has read of the fight, and who was tamed, as it found them
        mover = self.acting
        watch_aid = road_aid_writes.watches(self, mover, kind)
        place0 = self.player_of(mover).location
        minutes0 = self.minutes
        if world and where == "turn":
            where = "world"
        op = None
        real: dict = {}
        writes0 = self.store._writes
        try:
            with self.store.in_operation(), material_writes.observe(self.store, watching or watch_aid) as writes, self.store.transaction():
                # (c329) Check the saved owner before the body can write. A renamed host keeps the first slot.
                slot = self.store.active_player_slot
                owns_row = slot == mover
                if mover != FIRST or self.store.row_taken_over(self.player_of(mover)):     # (f935) the first character's lost row too, whatever the setting
                    with self.store.character_rows(mover) as saved:
                        if not saved and self.row_gone(mover, self.player_of(mover)):
                            raise RowLost("the character's save row is unavailable")
                        owns_row = self.store.active_player_slot == slot
                self.session.begin_turn(self)                  # (f455) the map's additions and the scene's caches, to give back on a rollback
                if _op.current() is not None:
                    _op.end("rolled_back")                      # one left open by an Interrupt that passed through: closed, never joined
                op = _op.begin(kind, self.store.meta.steps, index, self.store.revision(), text, op_id=op_id)
                op.move_origin = (id(self), slot)
                if watch_aid:
                    op.road_permissions = road_aid_writes.Permissions()
                if watching:
                    op.material_baseline = dict(events=list(self.session.bus.recent), later=list(self.store._later),
                                                campaign=self.store.meta.model_dump(mode="json"), talk=self.talk_record(),
                                                visitors=[list(v) for v in self.visitors])
                if not world and self.active_deed and op.actor == mover:
                    submission, occurrence, role = self.active_deed
                    op.deed = dict(actor=mover, submission=submission, occurrence=occurrence, role=role)
                    if not any(prior.deed_plan for prior in self.line_ops):
                        op.deed_plan = self.accepted_deeds
                op.pack_row_current = self.store.player_row_current(self.player_of(mover))
                self.store.flush_later()                       # (f470) what a read filled in outside any operation is saved first
                real = self.hold(op)
                try:
                    yield op
                finally:
                    self.unhold(real)                          # symmetric: the real bindings are back before anything is shown or dropped
                if not owns_row or self.store.active_player_slot != slot or self.acting != mover:
                    raise StalePlayer("the operation must own the character's save row")
                if op.void and (op.given_back or self.store._writes == writes0):
                    raise _Void()                              # (f470) nothing took the line and nothing was written: no record, nothing kept
                here = self.player_of(mover).location
                if not op.did and not world and here != place0:           # (f644) it moved its character and said nothing else: the walk
                    op.did.append(failures.walked(self.world.places[here].name if here in self.world.places else here.replace("_", " ")))
                if op.verify_move_row:
                    from engine import holding
                    holding.verify_move_row(self, op)
                self.save_talk()                               # (f485) the conversation, with the operation that moved it
                self.save_visitors()                           # (f759) who came looking, with the operation that changed them
                self.save_fight()                              # (f760) and the fight: memory and row never part at a commit
                self.save_receipt_facts(op)
                self.store.save_player(self.player)            # (f464) what the operation changed of the player is its to keep: a later
                if kind == "clarify":
                    op.submitted = self.last_text
                if op.decision and (kind == "action:wait" or op.decision.get("approach") == "shadow") and _op.stood(op) and self.minutes > minutes0:
                    op.decision["elapsed"] = self.minutes - minutes0
                elif op.decision and op.decision.get("approach") == "attentive_watch":
                    row = next((r for r in op.rows if r.get("activity") == "attentive_watch"), None)
                    if row is not None:
                        op.decision["elapsed"] = row["elapsed_minutes"]
                expected = getattr(op, "purchase_expected", None)
                rule = getattr(op, "purchase_rule", None)
                if expected:
                    from engine import purchase_writes
                    self.store.flush_later()
                    if rule is None:
                        purchase_writes.verify_without_transfer(self, op, expected, writes)
                        writes.rows.clear()
                if rule:
                    op.purchase = rule.verify(self, writes)
                    del op.purchase_rule
                    writes.rows.clear()
                if expected:
                    purchase_writes.save_telling(self, writes)
                else:
                    telling.save(self)
                if rule and rule.page:
                    # (c182) Reopening should show the same verified till receipt the buyer received.
                    with self.store.character_rows(mover):
                        recent, _ = self.store.load_story()
                        self.store.save_story(recent, rule.page)
                self.store.commit_operation(op)
                request_id = actor.actor_of(self).input_request
                if request_id is not None:
                    self.store.input_outcomes.progress(mover, request_id, op, world=world)
                if watch_aid:
                    road_aid_writes.verify(self, op, writes)
                if expected:
                    from engine.purchase_writes import require
                    receipts = {("kv", "operations"), ("kv", "presentation"), ("input_outcomes", mover, request_id)}
                    if rule and rule.page:
                        with self.store.character_rows(mover):
                            receipts.add(("kv", self.store.character_key("story")))
                            require(self.store.load_story() == (recent, rule.page), "purchase page differs from its receipt")
                    require(not self.store._later and not writes.overflow and writes.rows.keys() <= receipts,
                            "purchase changed material state while saving its receipt")
            op.__dict__.pop("material_baseline", None)
            _op.end("committed")
            if request_id is not None:
                self.store.input_outcomes.published(mover, request_id)
            if self.crash_after_commit == kind:                   # (f467) the game dies between the commit and its telling: the next load tells it
                self.crash_after_commit = ""
                raise Interrupt(f"stopped after the commit of {kind}, before it was shown")
            self.line_ops.append(op)
            waiting = self.release(op, own=not world)
            _op.present(op.id, "shown")                           # (f467) what it held reached the page (its later lines after their passages)
            if waiting:
                self.unshown_ops[op.id] = waiting              # (f464) marked shown once the passages its later lines wait on have run
            else:
                self.store.mark_shown(op.id)
        except _asked.NeedAnswer as e:
            self.give_back(op, pending0, fight0, mover)           # (f485) stood down to ask the model outside: nothing kept, nothing
            op.need = e                                           # counted as failed, nothing halted; asked_operation asks and runs it again
        except _Void:
            if op.given_back:
                self.give_back(op, pending0, fight0, mover)       # (f850) what it wrote goes, as a stand-down's: no record, nothing counted
            else:
                _op.end("void")                                   # (f470) ended without a record and not counted; what the scene changed in
                self.passages = [p for p in self.passages if p[4] != op.id]    # memory (a yielded foe let go) stands, nothing was written, and
                self.release(op, own=not world)                   # what it said reaches the page
        except Interrupt:
            raise                                                 # (f449) stopped on purpose (a replay parted): never a rolled-back fault
        except StalePlayer as e:
            if op is None:
                raise
            self.abandon(op, pending0, mover, world=world, fight0=fight0)
            self.last_failure = str(e)
            op.failure = self.last_failure
        except LLMError as e:
            self.abandon(op, pending0, mover, world=world, fight0=fight0)
            console.debug(f"operation {kind} rolled back: {e}")
            self.last_failure = str(e) or type(e).__name__       # (f437) the turn log keeps why, as a model failure
            if op is not None:
                op.failure, op.speech = self.last_failure, bool(getattr(e, "speech", False))
        except (Exception, _asked.Drift) as e:
            # (f449) The game's own fault, not the model's: the operation is rolled back, the fault goes to logs/crash.log with the line and
            # the place, and the player reads a line in the narrator's words (run()). What stood before it stands. (f466) A world
            # operation's fault is written there as the world's, and the player reads nothing of it.
            self.abandon(op, pending0, mover, world=world, fight0=fight0)
            from engine import crashlog
            crashlog.record(e, where, text=text, place=self.player.location, turn=self.store.meta.turn, operation=kind)
            console.debug(f"operation {kind} crashed and rolled back: {type(e).__name__}: {e}")
            self.last_failure = f"{type(e).__name__}: {e}"[:200]
            self.last_crash = True
            if op is not None:
                op.failure, op.crashed = self.last_failure, True
        finally:
            if op is not None and op.state == "open":              # an Interrupt passed through: the operation is rolled back all the same
                self.abandon(op, pending0, mover, world=world, fight0=fight0)

    def hold(self, op) -> tuple:
        """(f463) The story's outputs answered by ones that keep each call on the operation, for release at its commit. (f635) On the
        channel in use, and no other: it is returned with what answered there before, to be put back by unhold whatever happens."""
        ch, real = console.channel(), {}
        for name in self.HELD:
            real[name] = ch.get(name)

            def held(*a, _name=name, **k):
                marker = None
                if _name == "ledger" and op.first_next:
                    op.first_next = False
                    marker = self.first_marker(op)
                call = (_name, a, k)
                if marker is None:
                    op.held.append(call)
                else:
                    op.held.insert(marker, call)
                op.repairs.update(console.take_tally())            # (f848) counted when it reaches the page, never if rolled back
                if _name in self.PANE:                             # (f497) pane calls keep their live return value without adding a page line
                    return ch.windowed if _name == "combat_state" else None
                text = turnlog._shown_text(_name, a, k) if _name in turnlog.SHOWN_KINDS else " ".join(str(x) for x in a)
                if marker is None:
                    op.lines.append(text)
                else:
                    op.lines.insert(self.lines_before(op, marker), text)
            ch.set(name, held)
        if self.collecting and self.pending:
            self.owe_place(op)                                     # (f722) an earlier step's passage is still to tell: this one's lines follow it
        return ch, real

    @staticmethod
    def first_marker(op) -> int | None:
        return next((i for i, (name, _, _) in enumerate(op.held) if name == "marker"), None)

    def lines_before(self, op, marker: int) -> int:
        return sum(name not in ("marker", "waited", *self.PANE) for name, _, _ in op.held[:marker])

    @staticmethod
    def line_mark(op) -> int | None:
        """(f722) Where, in what `op` holds, the line's one passage is to be told; None when it owes it no place."""
        return next((i for i, (name, a, k) in enumerate(op.held) if name == "marker" and a[0][0] == "line"), None)

    def owe_place(self, op) -> None:
        """(f722) The one passage of a line of several actions has a place on the page, as a single action's passage has (f464): here,
        in what `op` holds, the first time an event is held back for it (narrate) or, for a later operation, before anything it says
        (hold). What the operation says after this place waits behind the passage (release, flush)."""
        if op is not None and self.line_mark(op) is None:
            op.held.append(("marker", (["line", None, None, [], op.id, None],), {}))

    @staticmethod
    def unhold(held: tuple) -> None:
        ch, real = held
        for name, fn in real.items():
            ch.set(name, fn)

    def release(self, op, own: bool = False) -> int:
        """(f463) The operation committed: what it held reaches the page, in the order it was said, through the real bindings. (f464) Up to
        its first marker: what follows a marker waits behind that passage and is shown after it (run_passages), so the page reads as it did
        when the passage was written in the middle of the action. (f790) A new state of the window's pane is shown at once even behind a
        marker, but not behind a fight's opening (REVEAL), and never its close: those keep their place, and so does any pane after them,
        across the line, so the pane neither shows a fight before its first sight is told nor ends before the last blow is. How many
        segments wait. (f821) `own`: one of the player's operations, whose first result shown stamps the input (engine/turnlog.py)."""
        segments, current, kind = 0, None, ""
        behind = [c for e in self.waiting for c in e[3]] + [c for e in self.passages for c in e[3]]
        closed = any(n in self.FIRST for n, aa, kk in behind)          # (f790) a pane still to show waits, and those after it with it
        for call in op.held:
            name, a, k = call
            if any(call is x for x in getattr(op, "last", ())) and self.input_count is not None:     # (f1058)
                self.last_notes.append(("last", None, None, [call], op.id, None))
                segments += 1
            elif name == "marker":
                current, kind = a[0][3], a[0][0]
                segments += 1
                if a[0][0] == "line":
                    self.waiting.append(a[0])              # (f722) behind the line's one passage, shown once it is told (flush, show_waiting)
            elif current is not None and name in self.FIRST and not closed and kind not in self.REVEAL and a and a[0] is not None:
                turnlog.result_shown(name, a, own)         # (f821) stamped as it is handed
                self.show([(name, a, k)], op.id)
            elif current is not None:
                closed = closed or name in self.FIRST
                current.append((name, a, k))
            else:
                turnlog.result_shown(name, a, own)         # (f821) stamped as it is handed
                self.show([(name, a, k)], op.id)
        op.held = []
        hygiene.book(op.repairs)                            # (f848) what the gate mended in its lines, counted once they are shown
        op.repairs.clear()
        return segments

    def show_last_notes(self) -> None:
        """(f1058) The notes the input's operations left for last, in the order they came due."""
        entries, self.last_notes = self.last_notes, []
        for entry in entries:
            self.show_after(entry)

    def show(self, calls, owner=None) -> None:
        """(f722) Held calls reach the page through the real bindings, in the order they were said; what waited behind the line's
        passage and was taken up by the operation that told it (flush) among them."""
        for name, a, k in calls:
            if name == "waited":
                for entry in a[0]:
                    self.show_after(entry)
            else:
                with console.passed():                     # (f848) gated as it was said and held: not gated twice
                    getattr(console, name)(*a, **k)
                if owner and self.input_count:
                    from engine import interpreter_context
                    price_note = support_note = ""
                    if name == "note":
                        op = next((entry for entry in reversed(self.line_ops) if entry.id == owner), None)
                        if op:
                            price_note = (op.purchase_authority or {}).get("price_note", "")
                            support_note = op.support_note if op.actor == self.acting else ""
                    excerpts = interpreter_context.page([(name, a, k)], price_note=price_note, support_note=support_note)
                    if excerpts:
                        self.store.remember_publication(self.acting, self.input_count[0], owner, excerpts)

    def show_after(self, entry) -> None:
        """(f464) The lines that waited behind a passage, now that it is told or stood in for; (f467) the operation whose lines they
        were is marked shown once the last of them has reached the page."""
        owner = entry[4]
        self.show(entry[3], owner)
        if owner in self.unshown_ops:
            self.unshown_ops[owner] -= 1
            if self.unshown_ops[owner] <= 0:
                del self.unshown_ops[owner]
                self.store.mark_shown(owner)

    def show_waiting(self, op=None) -> None:
        """(f722) The line's passage is told, or stood in for: what waited behind it follows. Told inside an operation (`op`), it is
        that operation's to show when it commits and goes with it when it does not stand (the wait is put back by the rollback)."""
        entries, self.waiting = self.waiting, []
        if entries and op is not None:
            for entry in reversed(entries):
                if entry[5]:
                    self.store.save_story(self.recent_narration, entry[5])
                    break
            op.held.append(("waited", (entries,), {}))
        else:
            for entry in entries:
                self.show_after(entry)

    def earlier_lines(self, who: str) -> list[tuple[str, str, list | None]]:
        """(f875) The facts no passage has told this character yet (their record's `carried`), of the town they stand in: (id, say,
        visible_to or None)."""
        try:
            me = self.player_of(who)
        except ValueError:
            return []                                          # (f875) a character this scene holds no record for: none to read
        town = mapview.top_of(self.world, me.location)
        before = self.carry_at_input(who, self.line_ops, me.carried) if self.input_count is not None else me.carried
        return [(e["id"], e["say"], e.get("visible_to")) for e in before if e.get("town") == town]

    def earlier_for_passage(self) -> list[tuple[str, str, list | None]]:
        """(f875) earlier_lines for a narrator's request: only inside an operation of a typed input, whose end (carry_out) drops what
        the operation that showed the passage recorded (told_earlier); less what a passage of this input has told already."""
        from engine import operation as _op
        op = _op.current()
        if op is None or self.input_count is None:
            return []
        told = {i for o in [*self.line_ops, op] for i in o.earlier}          # (f875) once within the input too
        return [line for line in self.earlier_lines(self.acting) if line[0] not in told]

    @staticmethod
    def told_earlier(lines, receipts=()) -> None:
        """Record the earlier facts and receipt rows supplied to this accepted passage."""
        from engine import operation as _op
        op = _op.current()
        if op is not None:
            op.earlier.extend(i for i, _, _ in lines)
        for row in receipts:
            row["told"] = True

    @staticmethod
    def carry_at_input(who, ops, current):
        return next((op.carry_before[who] for op in reversed(ops) if who in getattr(op, "carry_before", ())), current)

    def carry_rows(self, who: str, ops=None) -> list[tuple[str, dict]]:
        """(f875) What this input's committed operations owe a passage of `who`'s and none told: each coin row and each row written
        with carry=True, with a say, untold, read from the turn's rows (a typed line's have moved to ledger.last()); with the id of its
        entry, its operation's id and its place there, never a draw."""
        live = {id(r) for r in ledger.this_turn() + ledger.last()}
        ops = self.line_ops if ops is None else ops
        return [(f"{op.id}:{i}", r) for op in ops for i, r in enumerate(op.rows)
                if id(r) in live and r.get("of") == who and r.get("say") and not r.get("told") and (r.get("carry") or _coin_row(r))]

    def carry_plan(self, who: str, *, committing=None) -> list | None:
        """(f875) What `who`'s record is to carry once this input ends, or None when it carries that already: what it carried, less
        what a committed passage of the input told and what is of another town than the one they stand in, then the input's own
        untold facts, the newest purse.yaml carried_kept of them. Reads only."""
        from engine import purse
        me = self.player_of(who)
        town = mapview.top_of(self.world, me.location)
        ops = self.line_ops if committing is None else committing
        before = self.carry_at_input(who, ops, me.carried)
        told = {i for op in ops for i in op.earlier}
        # (c272) Legacy facts settle at input end, even when a receipt commits partway through a journey.
        kept = [e for e in before if (committing is not None and not e.get("receipt"))
                or (e.get("town") == town and e["id"] not in told)]
        local_receipts = {e["id"] for e in me.carried if e.get("receipt") and e.get("town") == town}
        if committing:
            current = committing[-1]
            local_receipts.update(f"{current.id}:{i}" for i, row in enumerate(current.rows) if row.get("shown"))
        new = []
        for key, row in self.carry_rows(who, ops):
            if row.get("shown"):
                if key not in local_receipts:
                    continue                                      # (c268) a receipt dropped on departure stays in its town of origin
            elif committing is not None:
                continue
            entry = {"id": key, "say": row["say"], "town": town}
            if row.get("shown"):
                entry["receipt"] = True
            if _coin_row(row):
                entry["coin"] = {"why": row["why"], "amount": int(row.get("amount") or 0)}
            if row.get("visible_to") is not None:
                entry["visible_to"] = list(row["visible_to"])
            new.append(entry)
        plan = (kept + new)[-int(purse.P["carried_kept"]):]
        return plan if plan != me.carried or (committing is None and plan != before) else None

    def save_receipt_facts(self, op) -> None:
        # (c268) Commit a receipt's narrator obligation with the action, including its eventual discharge.
        if op.kind == "carry":
            return
        previous = self.line_ops if self.input_count is not None or self.collecting else ()
        watching = {who for prior in previous for who in getattr(prior, "carry_before", ())}
        owners = {r["of"] for r in op.rows if r.get("shown") and r.get("of") and r.get("say")
                  and (r.get("carry") or _coin_row(r))}
        mover = self.player_of(self.acting)
        if any(e.get("receipt") and (e["id"] in op.earlier or e.get("town") != mapview.top_of(self.world, mover.location))
               for e in mover.carried):
            owners.add(self.acting)
        for who in sorted(watching | owners):
            try:
                me = self.player_of(who)
            except ValueError:
                continue
            before = self.carry_at_input(who, previous, me.carried)
            town = mapview.top_of(self.world, me.location)
            surviving = [e for e in before if not e.get("receipt") or e.get("town") == town]
            if who not in watching or len(surviving) != len(before):
                op.carry_before[who] = surviving
            plan = self.carry_plan(who, committing=[*previous, op])
            if plan is not None:
                me.carried = plan
                if who != self.acting:
                    self.store.save_player(me, who)

    def carry_out(self, text: str) -> None:
        """(f875) A typed input's end: each character whose record carry_plan changes (the acting one, and each one the input's
        committed rows are of whom this scene holds) has it saved, in one operation of the world's opened only then; once that stands,
        the rows it carried are marked told, so no later passage, stand-in or command tells them as new."""
        if not self.line_ops:
            return
        plans = {}
        for who in dict.fromkeys(filter(None, [self.acting, *(r.get("of") for op in self.line_ops for r in op.rows)])):
            try:
                self.player_of(who)
            except ValueError:
                continue                                       # (f875) a character this scene holds no record for keeps nothing here
            if (plan := self.carry_plan(who)) is not None:
                plans[who] = plan
        if not plans:
            return
        rows = [r for who in plans for _, r in self.carry_rows(who)]
        with self.operation("carry", text, world=True) as op:
            for who, plan in plans.items():
                me = self.player_of(who)
                me.carried = plan
                self.store.save_player(me, None if who == self.acting else who)     # (f875) the acting one's own row, renamed or not
        if op.state == "committed":
            for r in rows:
                r["told"] = True

    def mark_passage(self, kind: str, fn, standin=None, *, observation="") -> None:
        """(f464) Here goes a passage: a narration, a fight round's telling, the aftermath of a win, the goddess's words. Inside an
        operation of a line it is queued to run as an operation of its own once this one has committed (run_passages), at this place in
        what the player reads: what this operation says after this point waits to be shown after it. Its failure shows `standin` (a line or
        lines in the narrator's words, from engine/failures.py) and undoes nothing: what it would have told stands (Bundle C decision 1,
        the rebuild's rule 3). With no operation open, or outside a line, it runs now."""
        from engine import operation as _op
        op = _op.current()
        if op is None or not self.collecting:
            fn()
            return
        entry = [kind, fn, standin, [], op.id]
        if observation:
            entry.append((sum(name == "marker" for name, _, _ in op.held), observation))
        op.held.append(("marker", (entry,), {}))
        self.passages.append(entry)

    def run_passages(self) -> None:
        """(f464) The passages the last operation queued, in order, each an operation of its own: told, or told by its stand-in when its
        telling could not be written; then the lines that waited behind it; and the operation whose lines they were is marked shown once
        the last of them has reached the page."""
        from engine import operation as _op
        while self.passages and not (self.buffering and self.pending):     # (f722) behind the line's one passage while it is still to tell
            entry = self.passages.pop(0)
            kind, fn, standin, after, owner = entry[:5]
            observation = entry[5] if len(entry) > 5 else None
            halted = self.halted
            def tell(op):
                op.passage_source = owner
                op.observation_marker = observation
                return fn()
            op, _ = self.asked_operation(kind, self.last_text, tell)
            self.halted = halted                                   # outside it; a telling that did not stand halts nothing: the facts stand
            if op.state != "committed":
                if op in self.line_failed:
                    self.line_failed.remove(op)
                self.line_untold.append(op)                        # (f720) the rows it took to tell are untold again: the rollback's
                lines = standin(self.rng) if standin else []
                lines = [lines] if isinstance(lines, str) else lines
                self.show_standin(op, lines, observation=observation if observation and lines == [observation[1]] else None)
                _op.present(op.id, "stand_in")                     # (f467) told by a stand-in
            self.show_after(entry)

    def show_standin(self, op, lines, *, observation=None):
        from engine import interpreter_context
        with interpreter_context.published_output("narrate") as shown:
            for line in lines:
                if line:
                    console.narrate(line)
        if shown:
            self.store.remember_publication(self.acting, op.steps, op.id, shown,
                                            observation=(op.passage_source, observation) if observation else None)

    def stood_standin(self, rng, *, plain=True) -> list[str]:
        """Show outstanding rows plainly when a passage fails. A complete receipt can stand alone."""
        rows = ledger.this_turn()
        mixed = any(r.get("shown") and r.get("of") == self.acting for r in rows)
        # (f923) a shop's own receipt reads in a lost passage as it does alone: an unrelated receipt changes nothing
        pending = [r for r in rows if not r.get("told") and r.get("facts")]
        if not pending:
            return [failures.stood_any(rng)] if plain else []
        lines = []
        for row in pending:
            if row.get("shown"):
                continue
            line, specific = failures.stood_line(row, rng)
            lines.append(line)
            if specific or not mixed:
                row["told"] = True          # (f711, c272) read plainly now, unless a generic line stood beside a receipt that must carry it
        return lines

    def abandon(self, op, pending0: list, mover: str, world: bool = False, fight0=None) -> None:
        """(f463) An operation did not stand: its rows go (the rest of the line's stay), the session gives back what the database never
        held, the store is reloaded, the narration it queued for the passage is dropped, its held lines with it, and the line is halted:
        what came before it stands, nothing after it is done. (f466) A world operation's failure halts nothing: the world's operations
        after it run all the same, each apart."""
        if op is not None:
            (self.line_world_failed if world else self.line_failed).append(op)
        self.give_back(op, pending0, fight0, mover)
        if not world:
            self.halted = True


    def asked_operation(self, kind: str, text: str, body, world: bool = False, keep=None, where: str = "turn"):
        """(f485, engine/asked.py) An operation that may need the model: run as a restartable attempt. When its body reaches a call asked
        outside, the operation stands down (give_back), the call is made with no operation open, and the operation runs again from its
        start, the dice, the plan's steps and what reads had filled in put back as they were, the answer (or its failure) given at the same
        point. Returns (op, what the body returned) for the attempt that ended, committed or not. (f498) `where`: the pane command's,
        for logs/crash.log. The ledger rows an attempt took to tell (ledger.told) are untold again when it stands down: the attempt that
        stands tells them, in the same words (the aftermath's request names them)."""
        import copy
        from engine import asked, pulselog, refusals
        serve = asked._Serving()
        plan0 = [copy.deepcopy(x) for x in keep] if keep is not None else None
        later0 = list(self.store._later)
        marks0 = (len(refusals.SESSION), len(pulselog.LOG))
        cap = asked.most()                               # (f489) budget.yaml asked_max
        for _ in range(cap):
            snap = streams.snapshot()
            held = {id(x): x for x in [*self.residents, *self.present, self.partner, self.player] if x is not None}
            states = {k: x.model_copy(deep=True) for k, x in held.items()}       # who is here and who acts, as found: put back in place,
            lists = (list(self.residents), list(self.present), self.partner, self.player)   # the same objects, so a holder sees the re-run
            meta = self.store.meta.model_copy()          # the clock and the input's count as they stand in memory (a give-back reloads the save's)
            asked.begin(serve)
            result = None
            try:
                with self.operation(kind, text, where=where, world=world) as op:
                    if self.store.versioned_actor_rows:
                        self.store.require_current_player(self.player_of(self.acting), self.store.active_player_slot)
                    result = body(op)
            finally:
                asked.end()
            need = op.__dict__.pop("need", None)
            if need is None:
                if held := getattr(op, "custody_instead", None):
                    from scenes import custody_return
                    with self.operation(kind, text) as settled:
                        self.pending_clarify = None
                        settled.aim, settled.decision = op.aim, op.decision
                        custody_return.execute(self, held)
                    return settled, None
                if entry := getattr(op, "keeper_journal", None):
                    with self.operation("line", text) as shown:
                        self.pending_clarify = None
                        console.ledger(entry)
                        self.remember_receipt({"type": "ledger", "text": entry})
                    return shown, None
                return op, result
            streams.restore(snap)                        # the attempt that stood down drew nothing that counts
            for k, x in held.items():
                x.__dict__.update(states[k].__dict__)
            self.residents, self.present, self.partner, self.player = list(lists[0]), list(lists[1]), lists[2], lists[3]
            self.store.meta = meta
            if keep is not None:
                keep[:] = [copy.deepcopy(x) for x in plan0]
            self.store._later = list(later0)
            for log, n in ((refusals.SESSION, marks0[0]), (pulselog.LOG, marks0[1])):     # what the attempt noted goes with it
                while len(log) > n:
                    log.pop()
            try:
                serve.answers.append((need.key, need.ask(), None))
            except Interrupt:
                raise
            except Exception as e:                       # the model's failure, or the game's own in the call: the body is given it
                serve.answers.append((need.key, None, e))
        raise RuntimeError(f"{kind}: more than {cap} model calls asked for one operation")

    def deed_outcomes(self):
        ops = sorted([*self.line_ops, *self.line_failed], key=lambda op: op.index)
        receipts = [(op.id, deed_history.receipt(op)) for op in ops if op.deed]
        return deed_history.outcomes(getattr(self, "accepted_deeds", []), receipts, finished=True)

    def execute_deed(self, i, plan, text):
        key = plan[i]._deed_key
        def resolve(op):
            if inv.RULES.get("verify_purchase_authority"):
                from scenes import purchase_declaration
                purchase_declaration.bind_prepared(self, plan[i], plan)
            if i == 0:
                self._wrote_turn = False
                self.pending_clarify = None
            self.run_step(i, plan, text)

        try:
            self.active_deed = (*key, "prepare") if key else None
            if not self.prepare_step(i, plan, text):
                return False
            self.active_deed = (*key, "resolve") if key else None
            op, _ = self.asked_operation(f"action:{plan[i].kind}", text, resolve, keep=plan)
            return op.state == "committed"
        finally:
            self.active_deed = None

    def prepare_step(self, i: int, plan: list, text: str) -> bool:
        """(f485) Before a step's operation, its prepare if its kind has one (prepare_<kind>): what the step would do first that is its own
        thing (a walk, a hand-in), each an operation of its own. False when one of those did not stand: the step is not done."""
        from scenes import material_declaration
        if getattr(plan[i], "road_option", ""):
            return True  # (c210) A misread choice must not run another rule's preparation.
        if config.LOCAL_JOURNEY_AUTHORITY and plan[i].kind == "move":
            from scenes import local_journey
            local_journey.bind_dispatch(self, i, plan, text)
            if getattr(plan[i], "_local_route_blocked", False):
                return True
        if getattr(plan[i], "_support_choice", None) or material_declaration.blocked(self, plan[i]):
            return True
        if getattr(plan[i], "_named", "") is None:
            plan[i]._named = plan[i].target or ""          # (f824) before a prepare fills one in (a hand-in's payer), as run_step does
        if getattr(plan[i], "_work_bargain", None):
            return True
        if inv.RULES.get("verify_purchase_authority") and not getattr(plan[i], "_private_delivery", None):
            from scenes import counter_occurrence
            plan[i]._purchase_declaration = counter_occurrence.prepare(self, plan[i], plan, text)
            if plan[i]._purchase_declaration and plan[i]._purchase_declaration.mode != "reference":
                return True
        if getattr(self, "dropped_steps", []):
            text = self.line_text or text
        text = getattr(plan[i], "_source_clause", "") or text
        fn = getattr(self, f"prepare_{plan[i].kind}", None)
        if fn is None:
            return True
        failed = len(self.line_failed)
        try:
            fn(plan[i], text)                            # reads only, outside any operation: the write fence is armed
        except Interrupt:
            raise
        except Exception as e:                           # a write there, or any fault: the game's own (logs/crash.log), the step not done
            from engine import crashlog
            crashlog.record(e, "turn", text=text, place=self.player.location, turn=self.store.meta.turn, operation=f"prepare_{plan[i].kind}")
            self.last_failure, self.last_crash = f"{type(e).__name__}: {e}"[:200], True
            return False
        return len(self.line_failed) == failed and not self.halted

    def prepare_talk(self, intent, text: str) -> None:
        """(f485) Before the talk's own operation: the walk to someone of this town who is elsewhere (action:go) and the work handed in by
        speaking to who pays it (action:handin), each its own operation, so a reply that fails leaves them standing. The talk itself then
        finds them here, with what was handed in (on_talk)."""
        if getattr(intent, "_private_delivery", None):
            return                                      # (c162) An addressed message cannot walk to a payer or hand in their work.
        from llm.observation_reading import unaddressed
        if unaddressed(intent, self.acting):
            return
        arrived = self.bind_arrival_listener(self.acting, intent, text)
        if arrived and not intent.target:
            return
        if self.hire_by_id(intent.target):
            return
        from scenes import custody_return
        intent._custody_partner = self.partner.id if self.partner else ""
        if held := custody_return.prepare(self, intent, text):
            intent._custody_return = held
            return
        target_id = intent.target if intent.target not in ("", "none", "null") else ""
        if target_id and not any(n.id == target_id for n in self.present) and not self.store.npc_exists(target_id):
            target_id = ""
        payer = self.payer_for_handin(intent, text)
        if payer:
            intent.target = target_id = payer                            # (f691) work handed in goes to the one here who pays for it
        target_id = target_id or (self.partner.id if self.partner else "") or (self.last_spoken or "")
        if not target_id:
            return
        if not arrived and not any(n.id == target_id for n in self.present) and not any(n.id == target_id for n in self.residents) and self.store.npc_exists(target_id):
            away = self.store.load_npc(target_id)
            from engine import mapview
            if (away.location in self.world.places and away.location != self.player.location
                    and mapview.top_of(self.world, away.location) == mapview.top_of(self.world, self.player.location)
                    and not self.world.places[away.location].danger and away.away_until <= self.minutes):
                self.asked_operation("action:go", text, lambda op: self.travel_route(away.location, text))
                if self.halted:
                    return
        npc = next((n for n in self.present if n.id == target_id), None)
        if npc is None or not self.player_of(self.acting).quests:
            return

        def _handin(op):
            was, self.buffering = self.buffering, True                  # (f384) two jobs handed in are told in one passage
            try:
                handed = self.spoken_turn_in(npc.id, intent, text)
            finally:
                self.buffering = was
            self._handed_in = (npc.id, handed)
            op.void = not handed
        self.asked_operation("action:handin", text, _handin)

    def characters(self) -> list:
        """(f485) The characters in this scene: the one player's today (engine/presence.py reads it)."""
        return [self.player.character]

    def talk_record(self) -> dict:
        """(f485) The conversation as the save keeps it (kv talk): who is spoken with, how they are this talk, its lines, who spoke last.
        Written with each operation's commit, so it rolls back with the operation and is there when the save is opened again. (f759)
        And the hire who spoke last, by id, while a line could still go on with them (hire_followup: their turn is this one or the last)."""
        from engine import presence
        lines = [list(x) for x in presence.kept(self.convo)]
        rec = {"speaker": self.partner.id if self.partner else "", "stance": getattr(self, "stance", "") or "", "lines": lines,
               "last_spoken": self.last_spoken or "", **({"moves": list(self.moves)} if self.moves else {})}     # (f724)
        origin = getattr(self, "_conversation_origin", None)
        if origin and origin[2] == rec["speaker"]:
            rec["conversation_origin"] = list(origin)
        last = self.__dict__.get("_hire_last")
        if last and last[1] >= self.store.meta.turn - 1:
            m = next((m for m in self.player_of(self.acting).party if m.get("permanent") and m.get("name") == last[0] and m.get("id")), None)
            if m is not None:
                rec["hire"] = {"id": str(m["id"]), "turn": int(last[1])}
        return rec

    def save_talk(self) -> None:
        rec = self.talk_record()
        pending = self.__dict__.get("_talk_saved")
        if pending:
            if not rec["speaker"] and not rec["lines"]:    # (f759) a talk still to be put back stays in the save as it was,
                kept = self.store.load_talk()              # but for the hire who spoke last since it was first tried
                row = {k: v for k, v in (kept or {}).items() if k != "hire"} | ({"hire": rec["hire"]} if "hire" in rec else {})
                if kept and "last_spoken" not in pending and row != kept:
                    self.store.save_talk(row)
                return
            self.__dict__.pop("_talk_saved")               # ...until another is begun
        if not rec["speaker"] and not rec["lines"] and not rec["last_spoken"] and "hire" not in rec:
            if self.store.load_talk() is not None:
                self.store.clear_talk()
            return
        if self.store.load_talk() != rec:
            self.store.save_talk(rec)

    def save_visitors(self) -> None:
        """(f759) Who came looking (visit), until when and where, written with each operation's commit when it changed, so it rolls back
        with the operation and they are still in the room when the save is opened again. refresh_present prunes the list and never writes."""
        rows = [list(v) for v in getattr(self, "visitors", [])]
        if self.store.load_visitors() != rows:
            self.store.save_visitors(rows)

    def save_fight(self) -> None:
        """(f760) The fight's row, written with the operation that moved the fight, as the conversation is: the next line (give_back
        resumes the fight from its row) and a reopen find the fight as the operation left it. Compared with the row stored now, never a
        copy kept from the last write, which a rollback would make untrue. A fight that ended in the operation dropped its row there."""
        if self.combat is None:
            return
        self.combat.service.know(self.combat.fight)     # (f853) the row holds who each ally is to each as it stands: a resume changes nothing
        row = self.combat.to_json()
        if self.store.load_combat() != row:
            self.store.save_combat(row)

    def fight_out_of_step(self) -> list[str]:
        """(f760) Where the fight in memory and its row differ, as a few paths into the row; [] when they agree or no fight is on (as
        the game opens, the row waits for the entry to resume it). The one comparison: the watch at an input's end reads it, and so
        may a test."""
        from services.fight import FightService
        if self.combat is None:
            return []
        return FightService.apart(self.combat.to_json(), self.store.load_combat())

    FIGHT_WATCH_KEPT = 5            # (f760) the watch keeps the last few notes, never a growing log

    def watch_fight(self, text: str) -> None:
        """(f760) Under the suite's and the night's watch (storage/worldrow.py WATCH_STALE): a fight out of step with its row as an
        input ends is counted on the store, the last few kept with where it differs. Shipped play reads nothing here."""
        from storage import worldrow
        if not worldrow.WATCH_STALE:
            return
        apart = self.fight_out_of_step()
        if apart:
            w = self.store.fight_watch
            w["count"] += 1
            w["last"] = (w["last"] + [{"input": text[:80], "who": self.acting, "apart": apart}])[-self.FIGHT_WATCH_KEPT:]

    def restore_talk(self) -> None:
        """(f485) A save opened mid-talk: the conversation as it was, once the one spoken with is here. (f759) Who spoke last, and the
        hire who did, are put back at the first try; the talk waits (and stays in the save, save_talk) until its speaker is here, their
        record says they are gone, the character stands somewhere else, or a talk is begun with someone else."""
        rec = self.__dict__.get("_talk_saved")
        if not rec:
            self.__dict__.pop("_talk_saved", None)
            return
        if "last_spoken" in rec:                           # the first try: what needs no one here
            self.last_spoken = rec.get("last_spoken") or None
            hire = rec.get("hire") or {}
            m = next((m for m in self.player_of(self.acting).party if hire and m.get("permanent") and str(m.get("id")) == hire.get("id")), None)
            if m is not None:
                self._hire_last = (m.get("name"), int(hire.get("turn", 0)))
            rec = self.__dict__["_talk_saved"] = {k: v for k, v in rec.items() if k not in ("last_spoken", "hire")}
        speaker, here = rec.get("speaker") or "", self.player_of(self.acting).location
        who = next((n for n in self.present if n.id == speaker), None)
        begun = self.partner is not None or bool(self.convo)
        if who is not None and not begun:
            self.partner, self.stance = who, rec.get("stance", "")
            self.convo = [tuple(x) for x in rec.get("lines") or []]
            self._conversation_origin = tuple(rec.get("conversation_origin") or ())
            from engine import reply as reply_rules
            self.moves = [str(m) for m in rec.get("moves") or []][-int(reply_rules.R["moves"]["running"]):]
        elif (who is None and not begun and speaker and rec.get("at", here) == here and self.store.npc_exists(speaker)
              and not self.store.load_npc(speaker).gone):
            return                                         # not here yet: still waiting
        self.__dict__.pop("_talk_saved", None)

    def fight_memory(self):
        """(f496) What the fight's scene keeps outside the save (what the player has read of this fight, who was tamed) and which fight it is
        (the serial, "" until its first blow): taken as an operation opens, put back on the resumed scene by give_back. None with no fight."""
        if self.combat is None:
            return None
        return (list(self.combat.fight.shown), list(self.combat.fight.tamed), self.combat.fight.serial,     # (f499) the fight's own
                dict(self.combat.fight.ground_told))                                                      # (f571) and the ground it was told

    def give_back(self, op, pending0: list, fight0=None, mover: str = "") -> None:
        """(f463) What an operation that did not stand gives back: its record, the session's snapshot of what the database never held, the
        store reloaded, the narration it queued and its held lines. (f485) Alone, for an operation that stood down to ask the model
        outside its transaction: nothing of it is counted, nothing halted."""
        from engine import operation as _op
        _op.end("rolled_back")
        if op is not None:
            if baseline := op.__dict__.pop("material_baseline", None):
                # (c182) The event cache and deferred storage writes must agree with the rolled-back database.
                self.store._later = baseline["later"]
                self.session.bus.recent.clear()
                self.session.bus.recent.extend(baseline["events"])
                op.__dict__.pop("purchase_rule", None)
                op.purchase = None
            op.held = []
            self.passages = [p for p in self.passages if p[4] != op.id]      # (f464) the passages it queued go with it
        self.session.rollback(self, op.id if op is not None else "")
        self.store.reload_meta()                           # the clock the operation advanced goes back with it
        if self.input_count is not None:                   # (f753) the clock goes back but the open input's count stays: the line may go on, and its dice were drawn at that count
            self.store.meta.steps, self.store.meta.story_steps = self.input_count
        # (c329) A retry must reload the character that entered the operation, even if the body changed its ID.
        owner = mover or self.acting
        slot = self.store.active_player_slot
        # (f935) the slot's own row is checked too (a row emptied included): never load another character
        with (self.store.character_rows(owner) if owner != slot else
              nullcontext(not self.store.row_taken_over(self.player_of(self.acting)))) as saved:
            if not saved and self.row_gone(owner, self.player_of(self.acting)):
                raise RowLost("the character's save row is unavailable")
            loaded = self.store.load_player()
            if self.store.row_taken_over(self.player_of(self.acting)):
                raise RowLost("the character's save row is unavailable")    # (f935) taken between the check and the read: the scene keeps its record
            self.player = loaded
            pools.fill_missing(self.player.character)
            saved_fight = self.store.load_combat()
            self.combat = CombatScene.resume(self, saved_fight) if saved_fight else None
            if fight0 is not None and self.combat is not None and self.combat.fight.serial == fight0[2]:
                self.combat.fight.ground_told = dict(fight0[3]) if len(fight0) > 3 else {}             # (f571) the same way
                self.combat.fight.shown, self.combat.fight.tamed = list(fight0[0]), list(fight0[1])     # (f496) the resumed fight remembers what the
                # player has read of it and who was tamed, as the operation found them: shown-memory, not state (Bundle C), kept on the scene
                # and lost with it when the row was resumed, so a round run again for its answer told the ground and the light a second time
            here = self.store.load_place(self.player.location)
            if here.populated:
                self.residents = [n for n in (self.store.load_npc(i) for i in here.residents) if not n.gone]
            self.refresh_present(assign=False)                # (f497) read, never written: their doings wait for an operation (the fence is armed)
        self.partner = next((n for n in self.present if self.partner and n.id == self.partner.id), None)
        self.pending = list(pending0)                     # (f493) as the operation found it: what it added goes, and what it flushed of an
                                                          # earlier operation's comes back (a hand-in's passage, flushed by the talk
                                                          # that stood down, was missing from its re-run: the post-D night's Drift)
        self.step = None

    def defer(self, kind: str, data: dict) -> None:
        """(f469) An optional call the budget deferred (engine/budget.py Deferred, the table's `later: deferred`): queued in the save,
        with the line of the story it came from, for a later turn's tail (run_deferred). Called inside the operation whose call it was, so
        a rollback takes the entry with it; one deferred again from the queue keeps its first age. (f639) Its age is in lines of the
        story: a pane looked at ages nothing."""
        rows = self.store.load_deferred()
        rows.append({"kind": kind, "data": data, "from_steps": int(self.__dict__.get("_deferred_from", self.store.meta.story_steps))})
        self.store.save_deferred(rows)

    def run_deferred(self) -> None:
        """(f469) The tail's turn for what earlier inputs deferred (decisions 4 and 10): each entry runs once as this input's optional
        work, under this input's dice and allowed by its budget again (deferred again, it waits on with its first age; dropped, it is
        gone); an entry older than retention.deferred_turns (data/rules/budget.yaml) goes untried; while a fight is on the queue waits,
        and ages. The queue is taken up whole before anything runs, so what defers itself again queues anew."""
        rows = self.store.load_deferred()
        if not rows:
            return
        from engine import operation as _op
        keep = int(_op.RETENTION.get("deferred_turns") or 3)
        steps = self.store.meta.story_steps
        live = [r for r in rows if steps - int(r.get("from_steps", steps)) <= keep]
        if self.combat:
            if live != rows:
                self.store.save_deferred(live)
            return
        self.store.save_deferred([])
        for r in live:
            self.__dict__["_deferred_from"] = int(r.get("from_steps", steps))
            try:
                self.run_deferred_one(r.get("kind", ""), r.get("data") or {})
            finally:
                self.__dict__.pop("_deferred_from", None)

    def run_deferred_one(self, kind: str, data: dict) -> None:
        """(f469) One deferred entry, by kind: the party's exchange (party_banter, without the roll that first brought it up), a hire's
        personal details (persona_details), an arc's dressing (redress_arc). A kind nobody knows is dropped."""
        if kind == "banter":
            wanted = set(data.get("crew") or [])
            crew = [m for m in self.banter_crew() if m.get("id") in wanted]
            if crew:
                self.party_banter(crew, data.get("why") or "travel")
        elif kind == "persona":
            m = next((x for x in self.player.party if x.get("id") == data.get("member")), None)
            if m is not None and not m.get("details"):
                m["details"] = self.persona_details(m)
        elif kind == "arc":
            self.redress_arc(data.get("arc", ""))

    def understood(self, text: str):
        """(f470) understand(), its failures taken as the line's own, as operation() takes an operation's: the model's (the line is not
        taken) or the game's (logs/crash.log, the player told so). False then; else the plan, or None when the world asked instead."""
        try:
            plan = self.understand(text)
        except Interrupt:
            raise
        except LLMError as e:
            console.debug(f"the understanding failed: {e}")
            self.last_failure = str(e) or type(e).__name__
            plan = False
        except Exception as e:
            from engine import crashlog
            crashlog.record(e, "turn", text=text, place=self.player.location, turn=self.store.meta.turn, operation="understanding")
            console.debug(f"the understanding crashed: {type(e).__name__}: {e}")
            self.last_failure = f"{type(e).__name__}: {e}"[:200]
            self.last_crash = True
            plan = False
        return plan

    def line_record(self) -> list:
        """(f471) The line's operations for the turn log: id, kind, index and how each ended (stood; rolled_back, the player's or the
        world's; stand_in, a telling stood in for), in the order they ran: the key that joins the row to the save's record (kv
        operations) and to the audit log's blocks."""
        rows = [{"id": o.id, "kind": o.kind, "index": o.index, "state": "stood"} for o in self.line_ops]
        rows += [{"id": o.id, "kind": o.kind, "index": o.index, "state": "rolled_back"} for o in self.line_failed + self.line_world_failed]
        rows += [{"id": o.id, "kind": o.kind, "index": o.index, "state": "stand_in"} for o in self.line_untold]
        return sorted(rows, key=lambda r: (r["index"], r["state"] != "stood"))

    def line_standin(self, rng) -> list[str]:
        """(f715) The line's own passage lost: when a step of the line also failed, the part line says what stood and what did not, and
        is the one line; else as any passage."""
        return self.stood_standin(rng, plain=not self.line_failed)

    def aim_of(self, intent) -> str:
        """(f715) What a step set out to do, as a clause after "you never got to": its kind's words (failures.yaml missed) with who, where
        and what as the player knows them."""
        return failures.missed_clause(intent.kind, self.step_facts(intent))

    def done_of(self, intent) -> str:
        """(f715) What a step did, as a clause after "you" (failures.yaml done)."""
        return failures.done_clause(intent.kind, self.step_facts(intent))

    def step_facts(self, intent) -> dict:
        from engine import truth
        who = next((n.label(self.acting) for n in self.present if n.id == getattr(intent, "target", "")), "") or \
            next((p.label for p in truth.scene_of(self).present_people() if p.id == getattr(intent, "target", "")), "")
        dest = getattr(intent, "destination", "") or ""
        where = self.world.places[dest].name if dest in self.world.places else (self.place.name if intent.kind == "search" else "")
        ability = getattr(intent, "ability", "") or ""
        if intent.kind == "ability":
            # (c171) A selected ability can carry a private target or place token in its item field.
            char = self.player_of(self.acting).character
            what = next((a.name for a in char.actives if a.id == ability), "") or next(
                (p.name for p in char.passives if ability in (p.id, p.mechanic)), "")
        elif ability:
            ability = next((a.name for a in getattr(self.player_of(self.acting).character, "actives", []) or [] if a.id == ability), ability.replace("_", " "))
            what = self.thing_named(intent) or ability
        else:
            what = self.thing_named(intent) or getattr(intent, "seek", "") or ""
        return {"who": who, "where": where, "what": what, "act": self.act_words(intent)}

    def thing_named(self, intent) -> str:
        """(f715) The ware or the carried thing a step names, by its name, never its id."""
        ware, item = getattr(intent, "ware", "") or "", getattr(intent, "item", "") or ""
        if ware:
            seller = next((n for n in self.present if n.id == getattr(intent, "target", "")), None)
            found = self.ware_asked(self.wares_of(seller), ware) if seller is not None else None
            return found.name if found is not None else inv.good_name(ware)
        if item:
            found = inv.find(self.player_of(self.acting).character.inventory, item)
            return items.display_name(found) if found is not None else item.replace("_", " ")
        return ""

    def act_words(self, intent) -> str:
        """(f715) An improvised act's own words as a clause after "to" ("scramble up the crag"), or "" when its summary is no such clause
        (it opens on someone, by a word of interpret.yaml not_act_openers or a name of the party or the people present, or on a third
        person verb)."""
        if intent.kind != "other":
            return ""
        from engine import candidates
        I = candidates.I
        words = " ".join((getattr(intent, "summary", "") or "").split()).strip().rstrip(".!").split()
        if words and words[0].lower() in ("i", "we", "you"):
            words = words[1:]
        lead = next((n for n in (len(l.split()) for l in I["act_lead_ins"]) if " ".join(words[:n]).lower() in I["act_lead_ins"]), 0)
        words = [I["act_person_swap"].get(w.lower(), w) for w in words[lead:]]
        me = self.player_of(self.acting)
        names = [me.character.name] + [m.get("name", "") for m in me.party] + [getattr(p, "name", "") for p in self.present]
        openers = {w.lower() for w in I["not_act_openers"]} | {w.lower() for n in names for w in (n or "").split()}
        first = (words or [""])[0].lower()
        if not words or first in openers or re.match(I["not_act_first"], first):
            return ""
        return " ".join([first] + words[1:])

    def part_line(self) -> str:
        """(f715) The one line for a line that stood in part: what did not happen, by what its failed steps set out to do."""
        begun = {o.aim for o in list(self.line_ops) + list(self.line_failed) if getattr(o, "aim", "")}
        aims = [o.aim for o in self.line_failed if getattr(o, "aim", "")]
        aims += [a for a in (self.aim_of(s) for s in self.line_plan) if a and a not in begun]   # never begun
        aims = list(dict.fromkeys(aims)) or [str(((failures.F.get("missed") or {}).get("default") or [""])[0])]
        missed = (", ".join(aims[:-1]) + " or " + aims[-1]) if len(aims) > 1 else aims[0]
        did = list(dict.fromkeys(self.line_stood()))
        return failures.part_stood(", then ".join(did), missed, self.rng)

    def line_stood(self) -> list[str]:
        """(f644) What the line's operations that stood did, in order, each as the operation said of itself (engine/operation.py
        `did`): read from what was committed, never from a list of steps."""
        return [d for o in self.line_ops for d in o.did]

    def line_outcome(self, taken: bool = True):
        """(f644) How the line stood, by its operations: True, every one of the player's; "part", one did not and another had done
        something; False, nothing of it was done. `taken`: False for a line that was never understood or whose first deed did not
        stand."""
        self.stood = True if taken and not self.line_failed else "part" if self.line_stood() else False   # (f721) read by its close
        return self.stood

    def take_recovered(self) -> int:
        """(f471) The outcomes told at the last load, reported once, on the first row after it."""
        return int(self.__dict__.pop("_recovered_unreported", 0) or 0)

    def world_failures(self) -> list:
        """(f466) The world's own operations of the line that did not stand, for the turn log and the night's counts: which, why, and
        whether it was the game's own fault (logs/crash.log) or the model's."""
        return [{"kind": o.kind, "error": o.failure, "crash": o.crashed} for o in self.line_world_failed]

    @actor.bound
    def turn(self, text: str, *, selected=None):
        """(f463) One typed line, as operations: the understanding and the first action (or the whole of an intercepted line, an answer, a
        fight's round) first, then each later step of the plan, then its passage (f464), then (f466) the world's own operations, apart:
        the world (the pulse), the arrival (a moment walked into, someone come looking), the law, and the tail, each all-or-nothing with
        its record, each failing alone and silently (world_failures). True when every operation of the player's stood; False when the
        first did not (the line is not taken: nothing happened, nothing is lost, as before); "part" when some stood and a later one did
        not: what stood stands, nothing after it is done, and the player reads which part (run()). The write fence is armed for the life
        of the line; no question is read inside it (f461)."""
        with self.store.character_rows(self.acting) as saved:
            if saved:
                self.store.refresh_player(self.player_of(self.acting))
        self.name_ids()
        turnlog.tap()
        shown = turnlog.shown_count()
        with actor.check_turn(self), self.input(text, "line"):
            ledger.begin()                             # (f394) the turn's record
            self._purse_at = 0                         # (f806) ...which begins empty: every row of it is the line's
            self.ran = []
            plan = None
            self.own_steps = True                      # (f715) a passage asked for now is the line's own
            self.take_up_acts(text)
            def _line(op):                             # (f470) the line taken whole (an answer, a fight's round, an intercept), or void
                self._wrote_turn = False               # (f351) the narrator's mark is a flag, not a turn number; set inside the operation, so a rollback takes it back
                if selected is None:
                    got = self.take_line(text)
                elif self.combat:
                    got = self.take_fight_line(text, selected)
                else:
                    got = None
                if inv.RULES["bind_typed_trades"] and got is not None:
                    from scenes import typed_market
                    typed_market.close_quotes(self, self.acting, "interrupted")
                if got is None:
                    op.void = True
                return got
            op, taken = self.asked_operation("line", text, _line)
            if op.state == "rolled_back":
                return self.line_outcome(False)
            if not taken:                              # (f470) the understanding outside any transaction: the interpreter and the audit read
                if selected is None:
                    plan = self.understood(text)
                else:
                    # (c122) A pane selection starts a new action even when the previous one was refused.
                    self.pending, self.halted = [], False
                    self.sneaking, self.queued_buffs, self.fight_text = False, [], text
                    self.line_text = text
                    plan = [selected]
                    self.line_read_steps = len(plan)
                if plan is False:
                    return self.line_outcome(False)
                if plan is not None:
                    if not self.accepted_deeds:
                        self.accepted_deeds = deed_history.accept(plan, self.acting, self.input_count[0])
                    self.line_plan = list(plan)        # (f715) every step it was read as, begun or not
                    before = len(self.line_ops)
                    stood = self.execute_deed(0, plan, text)
                    prepared = any(o.kind in ("action:go", "action:handin") for o in self.line_ops[before:])
                    if not stood and not prepared:
                        return self.line_outcome(False)     # the first action did not stand: the line is not taken (a board refresh aside)
                    if not stood:                      # (f485) its prepare's own operation stood (the walk, the hand-in): what stood stands
                        plan = plan[:1]
            self.run_passages()
            if plan is not None:
                for i in range(1, len(plan)):
                    if self.combat or self.halted:
                        console.debug(f"stopping after {i} of {len(plan)} actions")
                        break
                    stood = self.execute_deed(i, plan, text)
                    self.run_passages()
                    if not stood:
                        break                              # what stood stands; the rest of the line is not done
                if self.pending:                           # (f464) several actions: their one passage, an operation after them all and before the pulse
                    from engine import observation_answers
                    if observation_answers.mode() == "composed" and any(
                        isinstance(beat, observation_answers.Beat) and beat.writer_clauses for beat in self.pending
                    ):
                        # (c126) A buffered trail passage prepares its writer just as a single deed does.
                        op, _ = self.asked_operation("passage", text, lambda _: self.passage(text))
                    else:
                        with self.operation("passage", text) as op:
                            self.passage(text)
                    if op.state != "committed":
                        self.line_failed.remove(op)
                        self.line_untold.append(op)
                        self.show_standin(op, self.line_standin(self.rng))
                        self.pending = []
                        from engine import operation as _op
                        _op.present(op.id, "stand_in")         # (f467)
                self.show_waiting()                        # (f722) behind a stand-in as behind the passage: what waited for it
                self.run_passages()                        # (f722) ...then a later step's own passage, which waited for the line's
                from engine import budget
                self.own_steps = False                     # (f715) from here, the world's passages
                budget.passage_shown()                     # (f468) the required path is told: the optional calls after it keep no reserve
                self.after_steps(text)                     # (f466) outside any operation: the step is over, and what the line did not do is said
                with self.operation("world", text, world=True):      # (f466) the world's own operations, apart: each stands or falls alone
                    self.world_tick()
                self.run_passages()
                with self.operation("arrival", text, world=True):
                    self.arrival()
                self.run_passages()
                with self.operation("law", text, world=True):
                    self.law_check()
                self.run_passages()
            from engine import budget
            budget.passage_shown()                         # (f468) a fight's round or an answer: told; the tail's calls keep no reserve
            def _tail(op):                             # (f489) restartable: the party's talk it asks for is asked outside it
                op.deed_outcomes = self.deed_outcomes()
                if plan is not None:
                    self.store.meta.turn += 1              # (f466) the line counted, with its tail
                self.turn_ticks(text, shown)
                self.turn_notes()
            self.asked_operation("tail", text, _tail, world=True)
            self.run_passages()                            # (f498) the tail collects too: a road fight walked into as it resumes the
            if not self.combat:
                self.take_up_rulings(text)                 # (f597) a deed left waiting on a situation, after the line, as births are
                self.situation_births(text)                # (f546) a situation born given its parts, each in operations of its own
            self.say_remarks(text)                         # (f850) last, a fight's round too: what someone here says of what just happened
            self.mentor_letter(text)                       # (f1058) ...or has left here for them
            self.collecting = False                        # road (resume_road) begins committed, its opening a passage told after it
            ledger.end()                                   # (f633) its rows are the last turn's now
            return self.line_outcome()                     # (f644) by what its operations committed

    def turn_ticks(self, text: str, shown: int) -> None:
        """(f463) What follows every line, however it was read: the road walked on, the hires' words marked, the quest and the mentor and
        the companions given their turn, the day's wear, what was heard of, and the save."""
        self.release_time_notes()                  # (f418) whatever way the line ended
        if self.walk_due():
            self.resume_road()                     # (f417) a won road fight walks on once the player has said what becomes of who yielded
        heard = self.hire_said_marks()
        self.sync_heard()
        self.orenna_tick()
        self.mentor_tick()
        self.quirk_tick()
        self.run_deferred()                        # (f469) what earlier turns deferred, before the party's own talk of this one
        self.banter_tick()
        self.note_hire_spoke(heard)
        self.collapse_check()
        self.stay_tick()                           # (f351) one change in the room since last turn, if the narrator did not write
        from engine import operation as _op
        held_now = (len(_op.current().lines) + sum(1 for h in _op.current().held if h[0] == "marker" and h[1][0][0] != "line")
                    if _op.current() is not None else 0)     # (f463) what this operation holds, not yet released; (f498) a passage it queued
        if not self.to_menu and (turnlog.shown_count() + held_now == shown or ledger.untold_deeds()):
            self.said_nothing(text)                # (f692) a quiet line in the tail is no answer to a deed only a passage tells
        self.heard_flush()                         # the places first heard of this turn, in one quiet line
        self.store.save_player(self.player)

    def said_nothing(self, text: str) -> None:
        """(f385) The turn showed the player nothing at all: no passage, no line, no note. That is never the answer to something typed.
        (f416) When the engine did something all the same (a contract taken from the board, and the clerk's words never came), that is
        told, in the world; only a turn that did nothing says so, and the refusal log keeps what ran, so the handler that went quiet can
        be found and given its own reason."""
        from engine import refusals
        if ledger.untold():
            self._narrate_now("Tell what the game did this turn, as the player would see it, and nothing more.", text)
            return
        ran = ", ".join(getattr(self, "ran", []) or []) or "nothing"
        self.silent = True                         # (f721) said by the close, when the line has no other closing line
        refusals.note("silent", text, f"the turn showed nothing; actions run: {ran}", self.player.location, self.store.meta.turn)

    WALKS = ("move", "delve", "leave_dungeon", "explore", "look", "wait")      # (f662) the steps that go on, needing nothing picked up

    def refuse(self, say: str, needed_by_rest: bool | None = None) -> None:
        """(f416) The game says no to a step. The player reads why; the turn's record keeps what did not happen, so the passage that tells
        the rest of the line never shows it done (a whetstone the player did not have rasped along their blade, a dungeon they were not
        at was walked into); the refusal log keeps it, so the night's count of refusals is every one the page shows; and the steps after
        it are not done only when they rest on this one (engine/actions.py needed_by_rest), unless the handler says otherwise."""
        self.refuse_for(self.acting, say, needed_by_rest)

    def refuse_for(self, actor_id: str, say: str, needed_by_rest: bool | None = None, shown: bool = True, *,
                   private: bool = False, narrator_reason: str = "") -> None:
        """(f839) refuse() for this character's step: its row keeps what the step was after and whose it was (engine/act.py reads them);
        `shown` False when the page has already been told why, so the reason is not read twice: a ledger row alone, never the refusal log
        (which keeps the refusals the page shows)."""
        from engine import actions, refusals
        st = self.step
        kind = getattr(st, "kind", "") if st is not None else ""
        what = (getattr(st, "summary", "") or "").strip() if st is not None else ""
        reason = hygiene.undash(" ".join(say.split())).rstrip(".")
        # (c273) A list of choices on the page can report the single unresolved action to the narrator.
        fact = narrator_reason or reason
        ledger.add("refused", step=kind, what=what, why=reason, after=self.after_of(st), of=actor_id,
                   **({"visible_to": [f"character:{actor_id}"]} if private else {}),
                   say=(f"NOT DONE, never show it done: {what} ({fact})." if what else f"NOT DONE, never show it done: {fact}."))
        if shown:
            console.note(say)
            refusals.note("refused", self.last_text or "", f"{kind or 'outside a plan'}: {reason}", self.player_of(actor_id).location,
                          self.store.meta.turn)
        if needed_by_rest is None:
            needed_by_rest = actions.BY_KIND[kind].needed_by_rest if kind in actions.BY_KIND else True
        plan = list(self.plan_now or ())
        after = plan[plan.index(st) + 1:] if st is not None and any(p is st for p in plan) else []
        if needed_by_rest and kind == "pick_up" and after and all(a.kind in self.WALKS for a in after):
            needed_by_rest = False                      # (f662) a walk on never needs a thing not picked up
        if needed_by_rest:
            self.halted = True

    @staticmethod
    def after_of(step) -> dict:
        """(f839) What a step was after, as the step holds it: its item or ware; its target only when it was after no item and no ware
        (a theft's, a sale's or a gift's target holds the thing, and is not what was sought). Kept on its row when it is refused or
        fails, so nothing later in the line makes it (engine/act.py)."""
        held = {k: v.strip() for k in ("item", "ware", "target") if (v := getattr(step, k, "") or "") and isinstance(v, str) and v.strip()} \
            if step is not None else {}
        return {k: v for k, v in held.items() if k != "target"} if ("item" in held or "ware" in held) else held

    def failed(self, actor_id: str, step=None, after: dict | None = None, why: str = "", *, proposed: bool = False) -> None:
        """(f839) This character's step tried for a thing and did not get it, with no refusal: its mark on the turn's record beside
        refuse_for's, with what it was after. No telling of its own: the handler that ran it has told it. `step`: the live one when
        not given. (f878) `proposed`: the step waits on a deal card, so nothing changed hands, and no reader of failures takes it for one
        (engine/act.py earlier, engine/interpreter_context.py)."""
        st = step if step is not None else self.step
        ledger.add("failed", step=getattr(st, "kind", "") if st is not None else "",
                   what=(getattr(st, "summary", "") or "").strip() if st is not None else "", why=why,
                   after=after if after is not None else self.after_of(st), of=actor_id, **({"proposed": True} if proposed else {}))

    def reload_after_rollback(self) -> None:
        """The database was rolled back to before the turn; what the scene holds in memory must match it again. (f455) First the session
        gives back what the database never held: the map's additions, the scene's caches, the ledger's rows, the casting cache."""
        self.session.rollback(self)
        self.store.reload_meta()                           # the clock the turn advanced goes back with it
        self.player = self.store.load_player()
        pools.fill_missing(self.player.character)
        saved_fight = self.store.load_combat()
        self.combat = CombatScene.resume(self, saved_fight) if saved_fight else None
        here = self.store.load_place(self.player.location)
        if here.populated:
            self.residents = [n for n in (self.store.load_npc(i) for i in here.residents) if not n.gone]
        self.refresh_present()
        self.partner = next((n for n in self.present if self.partner and n.id == self.partner.id), None)
        self.pending, self.buffering, self.halted, self.step = [], False, False, None

    def pane_arrival(self, before: str) -> None:
        """Arriving by a pane button (the map, the places list) counts like arriving by a typed line: what is due on arrival happens now,
        as the world's tail operation (f466): rolled back alone and silently when a call fails; (f1056) then what somebody here has to say
        of it, as at a line's end."""
        if self.player.location == before or self.combat:
            return
        self.store.arm(True)
        text = f"arrival at {self.player.location}"
        try:
            with questions.fence():
                with self.operation("tail", text, world=True):   # (f463) rolled back on its own when a call fails
                    self.sync_heard()
                    self.orenna_tick()
                    self.mentor_tick(approach=False)        # (f859) she comes over at a typed line's end, its passage asked outside the operation
                    self.quirk_tick()
                    self.banter_tick()
                    self.heard_flush()
                    self.store.save_player(self.player)
                self.say_remarks(text)
                self.mentor_letter(text)
        finally:
            self.store.arm(False)

    def collapse_check(self) -> None:
        """Past the limit of fatigue you fall asleep where you stand: eight hours, with the dangers of the place."""
        c = self.player.character
        if not needs.collapsing(c) or self.combat:
            return
        console.note("You can't stay on your feet. Your legs give out and you sleep where you fall.")
        self.on_wait(ActionIntent(kind="wait"), "I collapse from exhaustion", length=needs.N["collapse_hours"] * 60, how="sleep")   # (f844) the engine's own
        if needs.collapsing(c):                       # nowhere safe to fall: you wake at once, barely upright
            c.fatigue = needs.N["collapse_unslept"]

    def enchant_command(self, args: str, quote: dict | None = None) -> None:
        from engine import enchanting
        player = self.player_of(self.acting)
        c = player.character
        enchanting.set_discount(self.has("arcane_appraiser") or 0)
        enchanter = next((n for n in self.present if n.role == "enchanter"), None)
        own_hands = self.owns("enchanter") and bool(self.place.stations)
        if not enchanter and not own_hands and not actor.prefs().debug:
            console.note("There's no enchanter here. Look for one somewhere magic is welcome."
                         + (" Or a workshop: you can do the work yourself." if self.owns("enchanter") else ""))
            return
        if not enchanter and own_hands:
            enchanting.set_discount(100)                # Enchanter: your own hands at a workshop, no fee
            console.note("No enchanter here, but a workshop and your own hands will do (Enchanter).")
        gear = list(c.equipment.values()) + [i for i in c.inventory if items.base_of(i).slot != "none"]
        if not args:
            console.note("Your gear and its enchantment slots:")
            for n, it in enumerate(gear, 1):
                used, total = len(it.enchantments), enchanting.slots(it)
                console.note(f"  {n}. {items.display_name(it)} - {used}/{total} enchantments")
            console.note("Pick one: #enchant <number>")
            return
        parts = args.split()
        if not parts[0].isdigit() or not 1 <= int(parts[0]) <= len(gear):
            console.note("Choose an item by number. Type #enchant to see the list.")
            return
        item = gear[int(parts[0]) - 1]
        options = enchanting.available(c, item)
        if len(parts) == 1:
            console.note(f"{items.display_name(item)}: {len(item.enchantments)}/{enchanting.slots(item)} enchantments, "
                         f"{enchanting.success_chance(item)}% chance of success.")
            for n, o in enumerate(options, 1):
                fx = [items._describe_effect(e, item) for e in items.to_flat(
                    [items.Effect(modifies=e.modifies, trigger=e.trigger, magnitude=e.magnitude)
                                       for e in enchanting.usable_effects(c, item, o)], item.item_level)]
                fx += [items.FLAG_TEXT[k].format(v=v) for k, v in enchanting.usable_flags(item, o).items()]
                fx = "; ".join(fx)
                need = f" + raw {items.MATERIALS[o.reagent].name}" if o.reagent else ""
                console.note(f"  {n:>2}. {o.name} ({o.suffix}) - {fx} · {money.fmt(enchanting.fee(item, o))}{need}")
            if not options:
                console.note("Nothing you can afford or have the materials for. Creature materials unlock more.")
            else:
                console.note(f"Enchant with: #enchant {parts[0]} <option number>")
            return
        if not parts[1].isdigit() or not 1 <= int(parts[1]) <= len(options):
            console.action_result("Choose an enchantment by number.")
            return
        option = options[int(parts[1]) - 1]
        problem = enchanting.check(c, item, option)
        if problem:
            console.action_result(problem)
            return
        target = items.display_name(item) if item.title else f"the {items.display_name(item)}"
        terms = {"buyer": c.id, "item": item.uid, "option": option.id, "fee": enchanting.fee(item, option),
                 "chance": enchanting.success_chance(item)}
        if quote is None:
            self.ask_next("enchant", f"Bind {option.name} into {target} for {money.fmt(terms['fee'])}"
                          f"{' and a raw ' + items.MATERIALS[option.reagent].name if option.reagent else ''}? "
                          f"{terms['chance']}% chance of success. (y/n)", args=args, quote=terms)
            return
        if quote != terms:                                 # (c133) menu positions may move between the offer and its answer.
            console.note("Cancelled.")
            return
        ok, message = enchanting.enchant(c, item, option, self.rng)
        console.action_result(message)
        self.store.save_player(player)

    def on_answer_enchant(self, asked: dict, text: str):
        """(f460) The answer to #enchant's question: yes binds it (the command runs again, confirmed, so what it checked is checked
        again), no cancels, anything else lets the question go."""
        yes = questions.yes_no(text)
        if yes is None:
            return None
        if not yes:
            console.action_result("Cancelled.")
            return True
        data = asked["data"]
        if data.get("quote"):
            self.enchant_command(data["args"], quote=data["quote"])
        else:
            self.enchant_command("")
        return True

    def equip_command(self, query: str) -> None:
        c = self.player_of(self.acting).character
        if not query:
            console.action_result("Equip what? Use #inventory to see your items, then e.g. #equip 1 or #equip spear")
            return
        item = equipment.find(c, query, "inventory")
        if not item:
            worn = equipment.find(c, query, "equipment") or next((i for i in c.equipment.values() if query.strip().lower()
                                                                  in (items.base_of(i).name.lower(), items.base_of(i).slot.replace("_", " "))), None)
            if worn is None and re.search(r"\b(blade|weapon|steel|arms|sword)\b", query.lower()):
                worn = c.equipment.get("main_hand")                   # (f429) "I draw my blade" with a mace in hand: the mace
            if worn:                                                  # (f420) already in hand: that is a yes, quietly, never "not carrying"
                console.action_result(f"{cap_first(items.display_name(worn))} is already {'in hand' if items.base_of(worn).slot in ('main_hand', 'off_hand') else 'on'}.")
                return
            console.action_result(f"You aren't carrying anything matching '{query}'.")
            return
        with self.outfit_change(self.acting):
            console.action_result(equipment.equip(c, item))

    def unequip_command(self, query: str) -> None:
        c = self.player_of(self.acting).character
        slot = query.strip().lower().replace(" ", "_")
        if slot not in c.equipment:
            item = equipment.find(c, query, "equipped")
            slot = equipment.slot_of(c, item) if item else slot
        with self.outfit_change(self.acting):
            console.action_result(equipment.unequip(c, slot))

    def attribute_click(self, attr: str) -> None:
        """The Character pane's + button: one point into one attribute, then the pane is drawn again."""
        c = self.player.character
        spend = {attr: 1}
        error = None if attr in leveling.ATTRIBUTES else "That is not an attribute."
        error = error or leveling.check_allocation(c, spend)
        if error:
            console.action_result(error)
        else:
            leveling.allocate(c, spend)
            console.action_result(facts={"attributes": {attr: getattr(c.attributes, attr)}, "unspent_points": c.unspent_points})
            if self.combat:
                self.combat.refresh_player()
            self.store.save_player(self.player)
            self.show_header()
        with console.scope("#character"):
            self.command("#character")

    NOTE_TRUST_SHIFT = 15           # a note is rewritten after trust moves this far, or after two or more new memories
    NOTE_NEW_MEMORIES = 2

    def note_due(self, npc) -> bool:
        seen = regard.of(npc, self.acting)                   # (f480) the note is the acting character's, about this person
        if not seen.name_known or npc.id == mentor.M["npc"]["id"]:      # (f986) her journal line is written already (journal_line)
            return False
        if not seen.journal_note:
            return True
        return abs(seen.trust - seen.note_trust) >= self.NOTE_TRUST_SHIFT or npc.memory_total - seen.note_mem >= self.NOTE_NEW_MEMORIES

    def journal_line(self, n, town: str) -> str:
        """One sentence about a person you know by name: their own note when they have written one, a plain line from what is known until then."""
        import re as _re
        if n.id == mentor.M["npc"]["id"]:                    # (f986) before any note an older reply of hers left
            return mentor.journal_text(self.player_of(self.acting))      # (f859) the viewer's own lesson chooses the line
        note = regard.of(n, self.acting).journal_note        # (f480)
        if note and not ("[" in note or _re.search(r"\b(I|I'm|I've|my|me)\b", note)):
            return note                                      # (f299) a note written in their own voice, from an older save, is passed over
        role = n.role.replace("_", " ")
        first = (n.description or "").split(". ")[0].strip().rstrip(".")
        return f"{role.capitalize()} of {town or 'the road'}" + (f" - {first[0].lower() + first[1:]}." if len(first) > 12 else ".")

    def journal_data(self) -> dict:
        """People you know by name, by town (this town first, then the last one you stood in), what you have learned, what you have let go."""
        here = pulse.town_of(self.world, self.player.location)
        last = self.town_behind(self.acting)
        groups: dict[str, list] = {}
        for n in self.store.load_npcs([r.id for r in self.store.npc_rows(met_player=True) if r.name_known_to_player
                                       and not authored.in_no_place(r)]):     # (f859) one in no place stands in no town's list
            if not (regard.of(n, self.acting).met and regard.of(n, self.acting).name_known):
                continue                                     # (f480) known by name to another character, not to this one
            town = pulse.town_of(self.world, n.location) if n.location in self.world.places else ""
            groups.setdefault(town, []).append(n)

        def rank(t):
            return (0 if t == here else 1 if t == last else 3 if not t else 2, self.where_name(t).lower())
        out = []
        crew = [m for m in self.player.party if m.get("permanent")]
        if crew:                                             # (f299) the people travelling with you, first
            out.append({"town": "Travelling with you", "tag": "", "people": [
                {"name": m["name"], "role": f"hired {m.get('role', '')}", "place": "with you",
                 "line": f"{(m.get('people') or 'human').replace('_', '-').capitalize()} {m.get('role', '')}, rank {m.get('rank', 'F')}, level {m.get('level', 1)}: "
                         f"{m.get('blurb', '')}; {self.temper_text(m)}."} for m in sorted(crew, key=lambda x: x['name'].lower())]})
        for t in sorted(groups, key=rank):
            tag = "here" if t == here else "last visited" if t == last else ""
            people = []
            for n in sorted(groups[t], key=lambda x: (x["name"] if isinstance(x, dict) else x.name).lower()):
                if isinstance(n, dict):
                    people.append(n)
                    continue
                people.append({"name": n.name, "role": n.role.replace("_", " "), "place": self.where_name(n.location),
                               "line": self.journal_line(n, self.where_name(t) if t else "")})
            out.append({"town": self.where_name(t) if t else "On the road", "tag": tag, "people": people})
        heard = [{"name": n.name, "by": seen.heard_of["by"], "line": seen.heard_of["line"]}       # (f480) what this character heard
                 for n in sorted(self.store.load_npcs([r.id for r in self.store.npc_rows(heard_of=True)]), key=lambda x: x.name.lower())
                 for seen in [regard.of(n, self.acting)] if seen.heard_of and not (seen.met and seen.name_known)]
        known = self.player.character.knowledge
        from engine import matters
        found = [self.journal_clue(e.name, e.place, text)
                 for e, text in features.journal_clues(self.store, self.acting, self.minutes)]
        return {"groups": out, "heard": heard, "facts": [self.world.lore[f].text for f in known if f in self.world.lore] + found,
                "history": list(self.player.character.item_history), "matters": matters.journal(self)}

    def journal_clue(self, name, place, account):
        return f"{cap_first(name)}, {self.where_name(place)}: {account}"

    def prebuff_command(self, rest: str) -> None:
        """#prebuff <names>: the combat buffs you cast as the opening of a fight you start yourself (f247). #prebuff alone shows them;
        #prebuff none clears them. Only buffs you bring (your loadout) can be chosen."""
        from engine import loadout
        c = self.player.character
        buffs = [a for a in loadout.prepared(c) if a.effect.value == "buff" and a.context.value != "out_of_combat"]
        if rest.strip().lower() in ("none", "clear", "off"):
            c.prebuffs = []
            self.store.save_player(self.player)
            console.action_result("You will start your fights without casting first.")
            return
        if rest.strip():
            want = [w.strip().lower() for w in rest.replace(";", ",").split(",") if w.strip()]
            picked = [a for a in buffs if any(w in a.name.lower() or w == a.id.lower() for w in want)]
            if not picked:
                console.action_result("None of those is a combat buff you bring. " + (f"You can choose from: {', '.join(a.name for a in buffs)}." if buffs
                                                                               else "You bring no combat buffs."))
                return
            c.prebuffs = [a.id for a in picked]
            self.store.save_player(self.player)
        chosen = [a.name for a in buffs if a.id in c.prebuffs]
        console.action_result(("When you start a fight yourself, you first cast: " + ", ".join(chosen) + ". Each costs its mana and starts a round shorter."
                      if chosen else "You start your fights without casting first.")
                     + (f" Your combat buffs: {', '.join(a.name for a in buffs)}. Choose with #prebuff <names, separated by commas>." if buffs else ""))

    def show_journal(self) -> None:
        data = self.journal_data()
        if console.panel("journal", data):
            return
        people = [f"{x['name']} - {x['line']}" for g in data["groups"] for x in g["people"]]
        people += [f"{x['name']} (heard of) - {x['by']}: \"{x['line']}\"" for x in data["heard"]]
        console.show_journal(data["facts"], people, data["history"])

    def allocate(self, args: str, confirmed: bool = False) -> None:
        c = self.player.character
        if not args:
            sheet = "  ".join(f"{a[:3].upper()} {getattr(c.attributes, a)}" for a in leveling.ATTRIBUTES)
            console.note(f"{c.unspent_points} points to spend. Now: {sheet}")
            if c.primary_attributes:
                console.note(f"Main attributes for your class: {', '.join(c.primary_attributes)}")
            if c.unspent_points:
                console.note("Example: #allocate str 3 dex 2")
            return
        spend, error = leveling.parse_allocation(args)
        error = error or leveling.check_allocation(c, spend)
        if error:
            console.action_result(error)
            return
        changes = ", ".join(f"{a[:3].upper()} {getattr(c.attributes, a)} -> {getattr(c.attributes, a) + n}"
                            for a, n in spend.items())
        if not confirmed:                                               # (f460) the question ends the turn; the next line answers it (on_answer_allocate)
            self.ask_next("allocate", f"{changes}. This is permanent. Confirm? (y/n)", args=args)
            return
        leveling.allocate(c, spend)
        if self.combat:
            self.combat.refresh_player()
        self.store.save_player(self.player)
        console.action_result(f"Done. {c.unspent_points} points left.",
                              facts={"attributes": {a: getattr(c.attributes, a) for a in spend}, "unspent_points": c.unspent_points})
        self.show_header()

    def on_answer_allocate(self, asked: dict, text: str):
        """(f460) The answer to #allocate's question: yes spends the points (the command runs again, confirmed), no cancels, anything
        else lets the question go."""
        yes = questions.yes_no(text)
        if yes is None:
            return None
        if not yes:
            console.action_result("Cancelled.")
            return True
        self.allocate(asked["data"]["args"], confirmed=True)
        return True

    def header_key(self) -> tuple:
        """(f372) Everything the top bar shows, so a pane button that changed any of it redraws the bar."""
        c = self.player.character
        base = (self.player.location, self.minutes, c.coins, c.xp, c.level, c.unspent_points,
                tuple(round(pools.current(c, p)) for p in pools.POOLS), tuple(pools.maximum(c, p) for p in pools.POOLS),
                len(self.standing_deals(self.acting)))      # (f878) the Shop button's count: a card opened or closed redraws the bar
        if self.player_of(self.acting).quarry_ref:
            from engine import quarry
            return (*base, quarry.bearing(self, self.acting))
        return base

    def show_header(self) -> None:
        c = self.player.character
        m = self.minutes
        when = f"{clock.ordinal(clock.day(m))} Day {clock.clock_time(m)} ({clock.period(m).capitalize()})"
        emoji, sky = weather.describe(self.store.meta.seed, m)
        place_line, spot_line = self.place_lines()
        if self.player_of(self.acting).quarry_ref:
            from engine import quarry
            direction = quarry.bearing(self, self.acting)
            if direction:
                spot_line += f" · Quarry · {direction}"
        vitals = {p: (pools.current(c, p), pools.maximum(c, p)) for p in pools.POOLS}
        console.status_block(when, f"{emoji} {sky}", place_line, spot_line, vitals,
                             c.level, c.unspent_points, c.coins, (c.xp, leveling.xp_to_next(c.level)),
                             deals=len(self.standing_deals(self.acting)))      # (f878) the deal cards that stand, for the Shop mark

    def handled(self, text: str, by: str, **fields) -> None:
        """The typed line went to `by` (an intercept's name, 'combat', or 'interpret'): one row in the turn log (engine/turnlog.py)."""
        from engine import turnlog
        turnlog.record(self.store.meta.turn, text, by, place=self.player.location, **fields)

    def took(self, text: str, by: str) -> None:
        """An intercept took the line before the model saw it: logged under its name, and the turn passes. A question the world had
        asked (f321) is spent too: the next line is not glued to a question the player has moved past."""
        self.handled(text, by)
        self.pending_clarify = None
        self.store.meta.turn += 1

    def ask_next(self, kind: str, question: str, show: bool = True, speaker: str = "", data: dict | None = None, **more) -> None:
        """(f460) The world asks the player something, and the question ends the line: nothing more of the line is done (halted), the
        question is kept in the save (storage/campaign.py save_question: a rollback takes it back, a save closed on it asks again when it
        opens, a #command typed meanwhile runs and leaves it standing), and the next line typed answers it: handle() hands that line to
        on_answer_<kind>(asked, text) before anything else reads it. A handler returns True when the line was the answer (the turn is
        spent on it), False when it was not and the handler has said so in the world's words, None when it was not and nothing was said
        (handle() lets the question go with a line from data/rules/questions.yaml); either way the line is then read as new. `data` is
        what the handler needs to finish, JSON only: ids and names, never objects. `show` False when the site has spoken the question
        itself (in someone's voice); the question is kept for the re-ask at open either way. engine/questions.py has the whole of it."""
        if show:
            console.note(question)
        self.store.save_question({"kind": kind, "question": question, "speaker": speaker, "turn": self.store.meta.turn,     # (f461) speaker: whose voice it is re-asked in
                                  "data": {**(data or {}), **more}}, self.acting)
        self.halted = True

    @property
    def pending_clarify(self) -> dict | None:
        """(f321) The question the world asked about a line it could not read, with that line (and (f428) the far place it named).
        (f460) Kept in the save with the other questions, under the kind "clarify"; handle() reads it as before, after the intercepts."""
        asked = self.store.load_question(self.acting)
        return asked["data"] if asked and asked.get("kind") == "clarify" else None

    @pending_clarify.setter
    def pending_clarify(self, value) -> None:
        if value:
            self.ask_next("clarify", value.get("question", ""), show=False, data=dict(value))
        elif self.pending_clarify is not None:
            self.store.clear_question(self.acting)

    def unread_question(self, asked: dict | None) -> bool:
        """(f936) A kept clarification nothing switched on can read: its data lacks the earlier line and the question an ordinary answer
        is read with (`text`, `question`), and no trial reader that is on knows any of its keys. Reads only."""
        if not asked or asked.get("kind") != "clarify":
            return False
        data = asked.get("data")
        if not isinstance(data, dict):
            return True
        if isinstance(data.get("text"), str) and isinstance(data.get("question"), str):
            return False
        readers = {                                         # (f936) the trial readers with their switches; only shrinks as Stage 0 cuts each trial
            "purchase_choice": bool(inv.RULES.get("verify_purchase_authority")),
        }
        return not any(on and key in data for key, on in readers.items())

    def let_go_unread(self, who: str) -> bool:
        """(f936) The character's kept question let go when no reader can take it (unread_question): cleared from the save, nothing
        shown, so the next line is read as an ordinary line. True when one went."""
        asked = self.store.load_question(who)
        if not self.unread_question(asked):
            return False
        data = asked.get("data")
        console.debug(f"question: {sorted(data) if isinstance(data, dict) else type(data).__name__} has no reader switched on, let go")
        self.store.clear_question(who)
        return True

    @actor.bound
    @actor.checked_raw_input
    def handle(self, text: str) -> None:
        """The whole of a line, in one piece and with no operation around it (the tests' way in; the game's is turn(), f463)."""
        plan = self.read_line(text)
        if plan is None:
            return
        for i in range(len(plan)):
            if i and (self.combat or self.halted):
                console.debug(f"stopping after {i} of {len(plan)} actions")
                break
            self.run_step(i, plan, text)
        self.passage(text)
        self.after_steps(text)
        self.world_tick()
        self.settle_line()

    def read_line(self, text: str):
        """(f463) The line read: an answer to the world's question, a fight's round, an intercept, or the interpreter's plan after repair
        and audit. None when the line was taken whole here (or the world asked a question instead); else the plan to run, step by step.
        (f470) Two halves: take_line (the line taken whole, inside the line's operation) and understand (the interpreter and the audit,
        outside any transaction); this is their composition for handle() and the tests. turn() runs them apart."""
        if self.take_line(text):
            return None
        plan = self.understand(text)
        if plan is not None:
            self.pending_clarify = None                 # (f321) read, whether first time or as the answer to a question
        return plan

    def take_fight_line(self, text, selected=None):
        if selected is None:
            self.combat.turn(text)
        else:
            self.combat.turn(text, forced=selected, who=self.acting)
        self.seal_ask()
        self.took(text, "combat")
        if self.walk_due():
            self.resume_road()
        return True

    def take_line(self, text: str):
        """(f470) The line taken whole, inside the line's operation: an answer to the world's question, a fight's round, or an intercept.
        True when it was; None when nothing here touched it (the operation is void) and False when something was said or written of it
        (a question let go) but the interpreter must still read it (understand)."""
        touched = False
        self.last_text = text
        self.interpret_calls = []                           # every interpreter call made for this line, kept for the turn log
        from llm import audit
        audit.note_turn(self.store.meta.turn, text)         # the model calls that follow are filed under this turn (f314)
        self.let_go = ""                                    # (f833) begin_line resets it too; handle() reaches here without one
        asked = self.store.load_question(self.acting)
        if self.let_go_unread(self.acting):                 # (f936) before any reader: gone with the line's operation, the line read as new
            touched, asked = True, None
        if asked and (choice := asked.get("data", {}).get("purchase_choice")):
            from scenes import purchase_declaration
            answer = purchase_declaration.answer_to_choice(text, asked["data"])
            if inv.RULES.get("verify_purchase_authority") and answer == "repeat" and choice["actor"] == self.acting:
                self.handled(text, "answer:clarify")
                self.ask_again(asked)
                return True
            if inv.RULES.get("verify_purchase_authority") and answer in (True, "service") and choice["actor"] == self.acting:
                return None
            self.store.clear_question(self.acting)
            touched, asked = True, None
            if answer is False:
                self.took(text, "answer:clarify")
                return True
        if asked and (selection := (asked.get("data") or {}).get("place_effect")):
            from engine import world_improv
            self.store.clear_question(self.acting)
            if world_improv.answer_effect(self, self.acting, selection, text):
                self.took(text, "answer:clarify")
                return True
            self.let_go, touched, asked = "clarify", True, None
        if asked and asked.get("kind") != "clarify":                   # (f460) the world asked something last turn: this line answers it, before anything else reads it
            self.store.clear_question(self.acting)
            claims = getattr(self, f"claims_{asked['kind']}", None)    # (f833) the kind's own claim on a line comes before the rule
            again = int((asked.get("data") or {}).get("again") or 0)   # (f990) what is taken for good waits for a plain yes: any other is asked again
            unsure = asked["kind"] in questions.PLAIN_ONLY and bool(questions.yes_no(text)) and not questions.plain_yes(asked, text)
            if unsure and again + 1 < questions.TRIES:
                self.ask_again(asked)
                self.ask_next(asked["kind"], asked["question"], show=False, speaker=asked.get("speaker", ""),
                              data={**(asked.get("data") or {}), "again": again + 1})
                self.took(text, f"answer:{asked['kind']}")
                return True
            if unsure or questions.lets_go(asked, text, self.acting, claims, self.line_here):   # (f833) where the row lets the line go: read as new
                taken = None
            else:
                handler = getattr(self, f"on_answer_{asked.get('kind', '')}", None)
                taken = handler(asked, text) if handler else None
            if taken is None:
                console.note(questions.dropped(self.rng, open_=unsure or questions.is_open(asked.get("kind", ""))))   # (f845) let go: a line of its kind; (f990) a yes with a doubt was no "neither"
            if taken:
                self.took(text, f"answer:{asked['kind']}")
                return True
            self.let_go = asked.get("kind", "")                        # (f833) the question this line left unanswered, by the rule or its handler
            touched = True                                             # (f470) the question cleared, or let go: the operation commits that
        if self.combat:
            return self.take_fight_line(text)
        from engine import candidates as cand
        aside = _intercepts.ASIDE if cand.I.get("exit_shortcut_aside") else ()     # (f884) only the reader can tell a line's acts apart
        for ic in self.INTERCEPT_TABLE:                     # the intercepts, in their declared order (scenes/intercepts.py)
            if ic.name in aside:
                continue
            if getattr(self, ic.method)(text, **dict(ic.kw)):
                if ic.after:
                    getattr(self, ic.after)()
                console.debug(f"intercept: {ic.name} took the line")
                self.took(text, ic.name)
                return True
        return False if touched else None

    def understand(self, text: str):
        """(f470) The interpreter and the audit: model calls that read committed state and write nothing (the write fence says so),
        outside any transaction when turn() runs them. The plan to run, or None when the world asked a question instead (a `clarify`
        operation of its own, ask_back); a board refresh the interpreter's read brings due is a `board` operation of its own
        (scenes/guild_actions.py ensure_board)."""
        self.dropped_steps = []
        self.line_text = ""
        self.line_read_steps = 0
        question = self.store.load_question(self.acting)
        if (inv.RULES.get("verify_purchase_authority") and question and
                (choice := question.get("data", {}).get("purchase_choice"))):
            from scenes import purchase_declaration
            if choice["actor"] == self.acting:
                answer = purchase_declaration.answer_to_choice(text, question["data"])
                if answer in (True, "service"):
                    fee = question["data"]["payment_focus"]["words"] if answer == "service" else ""
                    ref = question["data"].get("payment_focus", {}).get("offer_ref", "")
                    return purchase_declaration.selected_choice(self, choice, fee, ref)
        asked = getattr(self, "pending_clarify", None)
        inputs = None
        if asked and "material_actor" in asked:
            from scenes import material_declaration
            if (asked["material_actor"] == self.acting and not questions.own_deed(text)
                    and not questions.command(text) and not markup.has_markup(text) and not material_declaration.conditional(text)):
                self.ask_back("material_scope", text, "Ask for the player's complete intended action.")
                return None
            asked = None
        if asked and "inspection_actor" in asked:
            # (c161) A new declaration supplies its own subject and scope after an unresolved inspection.
            from scenes.part_actions import _inspection_request
            if (asked["inspection_actor"] == self.acting and not _inspection_request(text).subject
                    and not (questions.own_deed(text) or questions.command(text) or markup.has_markup(text))):
                self.ask_inspection(text)
                return None
            asked = None
        if asked and "witness_words" in asked:
            from scenes import investigation
            resolved = investigation.answered_recipient(self, self.acting, text, asked)
            if resolved == "" or (resolved is None and not questions.own_deed(text) and not markup.has_markup(text)):
                self._question_let_go = False
                self.ask_back("talk_whom", text, "The player must restate what they wish to say and to whom.", witness_words="")
                return None
            text, asked = resolved or text, None
        self._question_let_go = bool(asked and questions.own_deed(text))
        if self._question_let_go:                                     # (f713) a deed of the player's own, pointing at nothing asked: a new line
            console.debug("clarify: the line is a deed of its own; read alone, the question let go")
            self.let_go = "clarify"                                   # (f833) ...and the turn log's row says so
            asked = None
        if asked:                                                       # (f321) they were asked a question: this line answers it
            hint = (f"The game asked the player a question about their earlier line \"{asked['text']}\": \"{asked['question']}\". "
                    f"What they have typed now answers it. Read the earlier line and this answer together as one intention, and plan that.")
            from engine import observation_answers
            if observation_answers.mode() in ("engine", "composed"):
                inputs = (asked["text"], text)
                plan = self.interpret(text, hint, inputs=inputs)
            else:
                plan = self.interpret(text, hint)
            text = f"{asked['text']} - {text}"
            self._asked_place = asked.get("place", "")         # (f428) a far place the question named: the answer may go there
        else:
            pack = None
            if config.PACK_OBSERVATION:
                from scenes import pack_observation
                pack = pack_observation.whole(self, text)
            plan = pack or self.interpret(text)
            self._asked_place = ""
        if not plan:
            from engine import observation_answers
            if (self.interpret_calls and self.interpret_calls[-1].get("unresolved_repeat")
                    or observation_answers.mode() in ("engine", "composed")):
                self.ask_back("audit_unsure", text, "The reading found no action the player chose to carry out now.")
                return None
        from llm.observation_reading import AttentiveStep
        watches = [s.choice.effects() for s in plan if isinstance(s, AttentiveStep)]
        raw_plan = [a.model_dump(exclude_defaults=True) for a in plan]
        self.line_read_steps = len(raw_plan)
        from engine import markers
        self.pending, self.halted = [], False
        if self.conditional_inspection(text):
            self.handled(text, "interpret", raw=raw_plan, final=[], audit="inspection_condition", interpreter=list(self.interpret_calls))
            self.ask_inspection(text, conditional=True)
            return None
        from scenes import inference_trial
        counter = None
        posted = None
        if inv.RULES.get("verify_purchase_authority") and not (asked or self.dropped_steps or self.let_go):
            from scenes import counter_occurrence
            trial = inference_trial.current(self, text)
            if trial and trial.posted_checkout:
                posted = trial.posted_checkout(self, text, plan)
            counter = posted or counter_occurrence.coalesce(self, text, plan)
        pack_read = len(plan) == 1 and getattr(plan[0], "_pack_viewer", None) == self.acting
        material = plan if pack_read else counter
        support = None
        from scenes import shared_road
        if shared_road.active(self) and material is None and not (asked or self.dropped_steps or self.let_go):
            from scenes import support_actions
            support = support_actions.prepare(self, text, plan)
            material = support
        journey = None
        if (config.LOCAL_JOURNEY_AUTHORITY or config.SCOPED_JOURNEYS) and material is None and not asked:
            from scenes import local_journey
            trial = inference_trial.current(self, text)
            if config.SCOPED_JOURNEYS and not config.LOCAL_JOURNEY_AUTHORITY:
                from scenes import scoped_journey
                journey = scoped_journey.prepare(self, text, plan, trial)
            elif trial and trial.journey:
                journey = trial.journey(self, text, plan)
            if journey is None and config.LOCAL_JOURNEY_AUTHORITY:
                journey = local_journey.prepare(self, text, plan)
            if journey == []:
                self.handled(text, "interpret", raw=raw_plan, final=[], audit="local_journey_unresolved",
                             interpreter=list(self.interpret_calls))
                self.ask_back("audit_unsure", text, "Ask which local journey or conversation the player wants now.")
                return None
            if journey is not None:
                material = journey
        if material == []:
            self.handled(text, "interpret", raw=raw_plan, final=[], audit="material_unresolved", interpreter=list(self.interpret_calls))
            self.ask_back("material_scope", text, "Ask about the unresolved condition, action or listener. Do not perform any proposed step.")
            return None
        if material is None and len(plan) == 1 and getattr(plan[0], "_witness_question", None) is not None:
            # (c158) Clarify before a proposed listener can move the actor, take work or hear the account.
            self.ask_back("talk_whom", text, "Ask which visible person the player wants to speak to.", witness_words=plan[0]._witness_question)
            return None
        if material is None and len(plan) == 1 and getattr(plan[0], "_witness_listening", False):
            text = plan[0]._source_clause
        if material is not None:
            plan = material
            self.handled(text, "interpret", raw=raw_plan, final=[s.model_dump(exclude_defaults=True) for s in plan],
                         audit=("support" if support is not None else "pack_observation" if pack_read else "posted_checkout" if posted else "counter_occurrence"
                                if counter else "local_journey" if journey is not None else "material_clauses"),
                         clauses=[getattr(s, "_source_clause", "") for s in plan],
                         interpreter=list(self.interpret_calls))
        else:
            plan = self.repair(self.line_text or text, plan)     # (f333) every repair the scene declares, in its declared order
            bound_parts = len(plan) > 1 and any(getattr(s, "_focused_inspection", None) for s in plan)
            focused = None if bound_parts else self.focused_inspection(text, plan)
            if focused is False:
                self.ask_inspection(text)
                return None
            if focused:
                inspected_slots = (plan[0].seek, plan[0].target, plan[0].item, plan[0].destination, plan[0].speech)
            self.buffering = len(plan) > 1
            plan = self.audit_plan(text, plan, raw_plan, inputs=inputs) if inputs else self.audit_plan(text, plan, raw_plan)
            if plan is None:                            # the audit could not make sense of it: nothing happens, no time passes; the world has asked (f321)
                self.buffering = False
                return None
            if focused:
                if (len(plan) != 1 or plan[0].kind not in {"look", "search", "other"} or plan[0].force or plan[0].mark
                        or (plan[0].seek, plan[0].target, plan[0].item, plan[0].destination, plan[0].speech) != inspected_slots):
                    self.ask_inspection(text)
                    return None
                plan[0]._focused_inspection = focused
        trial = inference_trial.current(self, text)
        if trial and trial.final_scope and (reason := trial.final_scope(plan)):
            self.buffering = False
            self.ask_back("material_scope", text, reason)
            return None
        self.buffering = len(plan) > 1
        text = self.line_text or text
        if material is None:
            markers.bind_step(text, plan)
        if watches and [s.choice.effects() for s in plan if isinstance(s, AttentiveStep) and s.kind == "look" and not s.mark] != watches:
            self.buffering = False
            self.ask_back("audit_unsure", text, "The final plan changed an attentive observation the player chose.")
            return None
        self.sneaking, self.queued_buffs, self.fight_text = False, [], text      # what a fight the player starts this turn opens with (f248)
        if inv.RULES["bind_typed_trades"] and not self.let_go and material is None:
            from scenes import typed_market, work_barter
            if self.input_count:
                self.accepted_deeds = deed_history.accept(plan, self.acting, self.input_count[0])
            plan = typed_market.conditional_plan(text, plan) or typed_market.bound_steps(
                self, text, work_barter.prepare(self, self.acting, text, plan))
            sources = {step._deed_key: step._source_clause for step in plan if step._deed_key and getattr(step, "_source_clause", "")}
            for entry in self.accepted_deeds:
                if source := sources.get((entry["submission"], entry["occurrence"])):
                    entry["source"] = source
            self.buffering = len(plan) > 1
        elif (inv.RULES.get("verify_purchase_authority") and len(plan) > 1 and material is None
              and any(s.kind in {"buy", "haggle"} for s in plan)):
            from scenes import typed_market
            typed_market.scope_independent_deeds(self, text, plan)
        self.line_text = text                       # (f463) the line as the steps read it (an answer joined to its question)
        if config.PACK_OBSERVATION and not asked:
            from scenes import pack_observation
            pack_observation.mixed(self, text, plan)
        if self.dropped_steps:
            # (c159) Every passage can see which requested deeds were withheld before any step speaks.
            ledger.add("not_done", steps=self.dropped_steps,
                       say="NOT DONE this turn, never show them done: " + "; ".join(self.dropped_steps))
        for step in plan[1:]:
            if step.kind == "talk":
                step._read_at = self.player_of(self.acting).location
        return plan

    def run_step(self, i: int, plan: list, text: str) -> None:
        """(f463) One step of the plan: its checks, its action, what follows it (a stop on the road, a forced hand, its beats, its mark, the
        commissions and quests it touched, its time)."""
        intent = plan[i]
        text = getattr(intent, "_source_clause", "") or getattr(self, "line_text", text) or text
        console.debug(f"intent {i + 1}/{len(plan)}: {intent.model_dump(exclude_defaults=True)}")
        from engine import operation as _op0
        if _op0.current() is not None:
            from engine import interpreter_context
            _op0.current().aim = self.aim_of(intent)                 # (f715) named if this step does not stand
            _op0.current().decision = interpreter_context.decision_of(intent, self.player_of(self.acting).location)
        self.pending_check, self.pending_beats = "", []
        self.step = intent                                 # (f416) what a refusal says did not happen
        self.plan_now = plan
        if getattr(intent, "road_option", ""):
            from engine import act, act_outcome, road_aid_writes
            from scenes import road_reading
            road_aid_writes.authorize_attempt(self, self.acting)
            if not road_reading.fits(self, self.acting, intent, text):
                act_outcome.unsupported(self, self.acting, None, [])
                return
        if getattr(intent, "_support_choice", None):
            from scenes import support_actions
            support_actions.execute(self, intent)
            return
        if getattr(intent, "_pack_viewer", None) == self.acting:
            from scenes import pack_observation
            pack_observation.show(self, self.acting)
            actor.turn_of(self).add("ran", intent.kind)
            return
        if getattr(intent, "_local_route_blocked", False):
            from scenes import local_journey
            local_journey.withhold(self, intent, text)
            return
        if held := getattr(intent, "_custody_return", None):
            from scenes import custody_return
            custody_return.execute(self, held)
            return
        from scenes import material_declaration
        if reason := material_declaration.blocked(self, intent):
            material_declaration.withhold(self, intent, reason)
            return
        if getattr(intent, "_unconfirmed_placement", False):
            from engine import markers
            self.refuse_for(self.acting, markers.words("unconfirmed"), needed_by_rest=False)
            return
        if getattr(intent, "_named", "") is None:
            intent._named = intent.target or ""            # (f824) a step the repairs never saw (the audit's): its target before any handler fills one in
        focused = getattr(intent, "_focused_inspection", None)
        if getattr(intent, "_purchase_declaration", None):
            from scenes import purchase_declaration
            if purchase_declaration.resolve(self, intent):
                actor.turn_of(self).add("ran", intent.kind)
                # (c182) The market rule owns elapsed time even when the reader called the selection talk.
                return
        if (not focused or focused.action == "other") and not getattr(intent, "_private_delivery", None) and inv.RULES["bind_typed_trades"]:
            market_handled = False
            from scenes import typed_market
            if bargain := getattr(intent, "_work_bargain", None):
                from scenes import work_barter
                typed_market.close_quotes(self, self.acting, "interrupted")
                work_barter.handle(self, self.acting, bargain, text)
                return
            if intent.kind in ("buy", "haggle", "talk", "give", "look", "other"):
                market_handled = typed_market.handle(self, self.acting, intent, text,
                                                     inferred_purchase=intent.kind in ("buy", "haggle"))
            if market_handled:
                actor.turn_of(self).add("ran", intent.kind)
                if intent.kind in TIME_COST:
                    self.advance(TIME_COST[intent.kind])
                return
            typed_market.close_quotes(self, self.acting, "interrupted")
            if intent.kind in ("give", "sell") and self.market_transfer_blocked(intent, text):
                return
        # (c158) The record decides what can be read before a perception roll or place mark can make it public.
        if focused and focused.action == "other":
            record_inspection = False
        elif focused:
            record_inspection = self.inspect_focused(focused, intent, text)
            if not record_inspection:
                return
        else:
            record_inspection = intent.kind in ("search", "look", "other") and self.inspect_private_record(intent, text)
            if record_inspection is None:
                return
        if not focused and (sought := self.looked_for_signs(intent)):      # (f1121) a search from here on, its time and all
            intent = plan[i] = self.step = intent.model_copy(update={"kind": "search", "seek": sought})
        step_minutes = TIME_COST.get(intent.kind)
        watching = getattr(intent, "approach", "") and intent.kind in ("look", "wait", "other", "search", "move")
        if record_inspection:
            actor.turn_of(self).add("ran", intent.kind)
        elif watching:
            if intent.approach == "attentive_watch":
                choice = intent.choice
                me = self.player_of(self.acting)
                hunt = me.hunt or {}
                if (intent._viewer != self.acting or me.location != intent._place or
                        choice.quarry and intent._subjects != self.watch_subjects(hunt)):
                    self.refuse(encounters.CREATURE_RULES["observation"]["lost_tracks"] if intent._trail else encounter_prose.lost_line(len(intent._subjects), intent._person), needed_by_rest=True)
                    return
                duration = getattr(intent, "_repeat_minutes", None)
                if duration is None:
                    duration = clock.sourced_wait(choice.duration_source, choice.duration_source, self.minutes)
                self.attentive_watch(self.acting, text, duration, quarry=choice.quarry,
                                     concealed=bool(choice.concealment_source), until_rest=choice.until_rest)
            elif intent.approach == "inspect_quarry":
                self.inspect_quarry(self.acting, text)
            else:
                duration = getattr(intent, "_repeat_minutes", None)
                if duration is None and intent.approach == "shadow" and clock.backs(text) == "length":
                    duration = self.wait_length(intent, text)
                self.watch_quarry(self.acting, intent.approach, text, intent.destination, duration)
            actor.turn_of(self).add("ran", intent.kind)
        elif intent.kind == "search" and self.search_quest_site(intent, text):
            actor.turn_of(self).add("ran", intent.kind)
        elif not self.run_checks(intent, text):
            from engine import actions
            if intent.kind not in actions.BY_KIND:
                console.debug(f"no such action kind: {intent.kind}")
                self.halted = True
                return
            actor.turn_of(self).add("ran", intent.kind)
            self.company_step(intent, text)
            refused_before = sum(1 for r in ledger.this_turn() if r.get("kind") == "refused")
            if intent.kind == "other" and (aid_minutes := self.perform_road_aid(self.acting, intent, text)) is not None:
                intent._improv_outcome_checked = True
                step_minutes = aid_minutes
            else:
                if getattr(intent, "road_option", ""):
                    # (c210) The ruling judges the player's whole line; the reader's copy only shows the option was read from it.
                    # (f885) act numbers and marks this step like any ruled step of the line: harmless, its words are the line's.
                    degree = act.act(self, self.acting, text, text, giver=self.acting)   # (f893) the give path pays from the acting purse
                    if not degree:
                        return  # (c210) A held or refused selection spends nothing through the generic action tail.
                else:
                    asked = self.asked_to_stay(answered=True)
                    getattr(self, f"on_{intent.kind}")(intent, text)
                    if intent.kind == "talk":
                        self.company_said(intent, text, asked)      # (f1092) sat down as they spoke, or said yes to staying
                        self.going_said(intent, text)               # (f1138) or proposed that they go
                    else:
                        self.company_also(intent, text)             # (f1102) or as they looked about, or stretched their legs
                if getattr(intent, "_improv_unsettled", False):
                    return  # (c201) An ungrounded ruling grants no time charge, mark or secondary consequence.
                if self.player.road:
                    self.stop_step(intent, sum(1 for r in ledger.this_turn() if r.get("kind") == "refused") > refused_before)
                if intent.force and intent.kind != "attack":
                    self.after_force(intent, text)
            if self.pending_beats:
                self.narrate(" ".join(self.pending_beats), text)
        if not record_inspection and not getattr(intent, "_improv_outcome_checked", False) and intent.mark.strip():
            self.add_mark(intent.mark.strip())
        if self.player.commissions:
            self.collect_commissions()
        # (c273) A pack gift has already settled or refused its own exact delivery.
        if self.player_of(self.acting).quests and not getattr(intent, "_stock_gift", False):
            if intent.kind in ("give", "show") and intent.target:        # (f378) handing the work over is handing it in; talk does it in on_talk
                self.spoken_turn_in(intent.target, intent, text)
        if not watching and step_minutes is not None and not getattr(focused, "settles_time", False):
            self.advance(step_minutes)
        from engine import operation as _op
        op = _op.current()
        if op is not None and _op.stood(op):
            _op.did(self.done_of(intent))                                          # (f715) a finished clause, never the summary

    def after_steps(self, text: str) -> None:
        """(f463) After the plan's steps, (f466) outside any operation: the step is over and the line's buffering with it, the notes time
        raised in the middle of the line are shown (f418: after the passage), and what was not done is said. These are the line's own,
        not any one operation's to hold or roll back, and nothing is written."""
        self.step = None
        undone = self.__dict__.pop("dropped_steps", [])
        if undone:
            from engine import candidates, interpreter_context, refusals
            limit = candidates.I["actions_per_line"]
            rest = "; ".join(undone)
            ending = "" if rest.endswith((".", "?", "!")) else "."
            with interpreter_context.published_output("note") as shown:
                console.note(f"{limit} things at a time. Left undone: {rest}{ending} Say them again when you're ready.")
            if self.input_count and shown:
                self.store.remember_publication(self.acting, self.input_count[0], "", shown)
            refusals.note("undone", text, f"more than {limit} actions in one line: " + "; ".join(undone),
                          self.player_of(self.acting).location, self.store.meta.turn)
        self.release_time_notes()                               # (f418) after the passage
        if self.buffering and self.exits_due and not self.combat:
            self.show_exits(force=True)
        self.buffering = False

    def world_tick(self) -> None:
        """(f466) The world operation's body, after the line's actions and their passage: the dungeons kept whole and the pulse (the world
        moving on, the drift, the notices owed the player: its lines are this operation's, shown at its commit, after the passage, GOALS.md
        review Q36; a narration it asks for is a passage operation after it). It fails apart: a fault in the pulse rolls back the pulse
        alone, and what the player did stands."""
        self.ensure_dungeons()
        self.run_pulse()
        from engine import obligations
        obligations.lapse(self)                                  # (f481) work offers that no longer stand, withdrawn for their reason

    def passage(self, text: str) -> None:
        """(f463) The passage of a line of several actions, held back until here (flush). (f464) An operation of its own, before the pulse:
        the line's required call before the world's optional ones."""
        text = getattr(self, "line_text", text) or text
        self.flush(text)

    def arrival(self) -> None:
        """(f466) The arrival operation's body: a moment walked into, or someone come looking (engine/matters.py on_arrival, f317, after the
        line's own passage). What it stamps on the world (a situation told in the world's words, told_at) commits with it; the narrations
        it asks for are passage operations after its commit, so a telling that cannot be written undoes nothing of what was walked into."""
        from engine import matters
        matters.on_arrival(self)

    def settle_line(self) -> None:
        """(f463) The end of an interpreted line, in one piece (handle(), the tests' way in): the arrival, the law, and the turn counted.
        The game's turn() runs each as a world operation of its own (f466)."""
        self.arrival()
        self.law_check()
        self.store.meta.turn += 1

    REPAIRS = (
        plan_repairs.Repair("settle_targets", 12, "settle_targets", "a target written near enough to someone here is them: a tag like (elite), a stray space, a slip of the pen (f386)"),
        plan_repairs.Repair("scrub_markup", 10, "scrub_markup", "words in *asterisks* are never speech; a talk left wordless by that goes"),
        plan_repairs.Repair("wordless_talk", 20, "wordless_talk", "a second, wordless talk to the one the line already spoke to adds nothing (f299)"),
        plan_repairs.Repair("walk_after_word", 25, "walk_after_word", "a word, then a walk to the one it was said to: an acknowledgement on the way goes, else the walk does (f373)"),
        plan_repairs.Repair("move_to_present", 30, "move_to_present", "a move before a word or a deal with someone already here is no journey - unless the line names the place"),
        plan_repairs.Repair("party_word", 35, "party_word", "the same words to each of the party are one talk; a proposal to go or search, read as talk to them, is doing it (f386)"),
        plan_repairs.Repair("narrated_talk", 40, "drop_narrated_talk", "a talk whose words narrate another step is not speech; the one it named gets the deed (f333)"),
        plan_repairs.Repair("local_building", 50, "local_building", "'the inn' with no town named is this town's inn, not a far one (f333)"),
        plan_repairs.Repair("join_guild", 150, "join_guild_rewrite", "paying or asking to join, said to the clerk, is joining - once (f271, f282)"),
        plan_repairs.Repair("coin_offered", 160, "coin_offered", "coin offered to someone here is a give, whatever it was read as; coin to nobody goes to the one named"),
        plan_repairs.Repair("one_harvest", 170, "one_harvest", "skinning and harvesting is one action: a second step restating it goes"),
    )

    def scrub_markup(self, text: str, plan: list) -> list | None:
        if not markup.has_markup(text):
            return None
        emptied = set()
        for a in plan:
            if a.speech:
                had = a.speech.strip()
                a.speech = markup.scrub_speech(a.speech, text)
                if had and not a.speech and a.kind == "talk":
                    emptied.add(id(a))          # (f915) only a talk the scrub emptied goes; one read wordless is markup.spoken's to word
        return [a for a in plan if id(a) not in emptied] or plan

    @staticmethod
    def wordless_talk(text: str, plan: list) -> list:
        """(f299) "...and I talk to the clerk": a wordless talk to whoever the line already spoke to adds nothing; and a wordless talk
        beside a deed, saying the deed's summary over again or aimed at the one the deed is for, is the deed's own narration."""
        def norm(s): return re.sub(r"\W+", " ", (s or "").lower()).strip()
        kept = []
        for k, a in enumerate(plan):
            if a.kind == "talk" and not (a.speech or "").strip() and len(plan) > 1:
                if any(b.kind == "talk" and b.target == a.target for b in plan[:k]):
                    continue
                others = [b for b in plan if b is not a and b.kind != "talk"]
                if others and any(norm(b.summary) == norm(a.summary) and a.summary.strip() or (a.target and b.target == a.target) for b in others):
                    continue
            kept.append(a)
        return kept or plan

    FILLER = re.compile(r"^\W*(?:u+h+|u+m+|h+m+|a+h+|o+h+|okay|ok|right|alright|all right|fine|sure|yeah|yes|well|so|i see)"
                        r"(?:[\s,.!]+(?:okay|ok|then|so|right|sure|fine|well|i see))*[\s.!]*$")

    def walk_after_word(self, text: str, plan: list) -> list | None:
        """(f373) 'uhh okay then, I head to the clerk at the desk' was read as words to the clerk, then a walk to her: she answered 'uhh okay
        then' with a recital of the rank rules before the player had reached her desk. When the words are only an acknowledgement (said to
        whoever spoke last), the walk is the step and the words go; when they are real words, the player is already speaking to them and
        the walk goes."""
        here = {n.id for n in self.present}
        out = list(plan)
        for k, a in enumerate(plan):
            if a.kind != "talk" or a.target not in here:
                continue
            walk = next((b for b in plan[k + 1:] if b.kind == "move" and b.destination == a.target), None)
            if walk is None:
                continue
            gone = a if self.FILLER.match(a.speech or "") else walk
            if gone in out:
                out.remove(gone)
        return out if len(out) != len(plan) and out else None

    def move_to_present(self, text: str, plan: list) -> list:
        here_ids = {n.id for n in self.present}
        said = {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 3}
        norm = lambda s: " ".join(re.findall(r"[a-z]+", (s or "").lower()))
        echo = lambda b: b.kind == "talk" and norm(b.speech) and norm(b.speech) in norm(text) \
            and len(norm(b.speech).split()) >= 0.8 * len(norm(text).split())              # the whole line, not words quoted in it
        if re.match(r"^\s*(?:i\s+)?(?:go|head|walk|run|hurry|travel|make my way|set off|take me)\b", text.lower()) and any(echo(b) for b in plan):
            return [a for a in plan if not echo(a)] or plan          # (f384) "go to smith": a journey; the talk was the line itself, put in a mouth

        def named(dest: str) -> bool:                              # (f342) "to the trading square": the player named where; the move stands
            pl = self.world.places.get(dest)
            return bool(pl) and bool({w for w in re.findall(r"[a-z]+", pl.name.lower()) if len(w) > 3 and w not in ("the", "and")} & said)
        quoted = self.rule_walked(text)                             # (f992) such a line was the exit rule's: no walk of its to a way out is dropped here
        return [a for k, a in enumerate(plan)
                if not (a.kind == "move" and not named(a.destination) and not (quoted and self.way_chosen(a.destination, text))
                        and any(b.kind in ("talk", "give", "show", "buy", "sell", "commission") and b.target in here_ids for b in plan[k + 1:]))] or plan

    def join_guild_rewrite(self, text: str, plan: list) -> list | None:
        """Paying or asking to join the guild, said to the clerk, is joining - and only once."""
        if self.rank or not self.clerk_here() or NEGATED.search(text.lower()) or UNPAID.search(text.lower()):
            return None
        asking = text.strip().lower().startswith(("how", "what", "where", "can ", "could ", "do ", "does ", "is ", "are ")) or "?" in text
        for a in plan:
            low = f"{text} {a.summary}".lower()
            # (f859) at the desk at `met`, as at `sign` before it: paying the clerk can only mean one thing (f271, f282)
            at_desk = (mentor.stage(self.player_of(self.acting)) == "met"
                       and a.target in ("", self.clerk_here().id))   # (f859) aimed at the clerk or at nobody: `met` lasts to the badge
            about_guild = at_desk or any(w in low for w in ("guild", "registry", "register", "registration", "membership"))
            if about_guild and (at_desk or a.kind in ("talk", "buy", "give", "other")) and not asking \
                    and (any(w in low for w in ("join", "fee", "pay", "sign", "enrol", "enroll", "register"))
                         or (at_desk and (a.kind == "give" or any(w in low for w in ("hand", "give", "silver", "coin"))))):   # at the desk, handing the coin over is paying (f282)
                a.kind, a.target, a.ware, a.item = "join_guild", "", "", ""
        seen_join = False
        kept = []
        for a in plan:
            if a.kind == "join_guild":
                if seen_join:
                    continue
                seen_join = True
            kept.append(a)
        return kept

    def coin_offered(self, text: str, plan: list) -> None:
        """"I offer the guard 5 silver to look the other way" is giving coin, whatever it was read as; coin handed to nobody in
        particular goes to the one the line names (f333)."""
        here_ids = {n.id for n in self.present}
        coin_given = any(b.kind == "give" and self.coin_amount(b.item or "") for b in plan)
        for a in plan:
            if a.kind in ("talk", "other") and a.target in here_ids and self.coin_amount(text) and not coin_given \
                    and not NEGATED.search(text.lower()) and not PAST.search(text.lower()) \
                    and any(w in f"{text} {a.summary}".lower() for w in self.BRIBE_WORDS):
                m = re.search(r"(?:\d+|[a-z]+)\s+(?:gold|silver|copper)(?:\s+(?:and\s+)?(?:\d+|[a-z]+)\s+(?:gold|silver|copper))*", text.lower())
                a.kind, a.item = "give", (m.group(0) if m else "coins")
                coin_given = True
            if a.kind == "give" and not a.target and self.coin_amount(a.item or ""):
                a.target = self.named_here(text) or (self.partner.id if self.partner else "") or (self.present[0].id if len(self.present) == 1 else "")

    HARVEST_WORDS = ("harvest", "skin", "butcher", "gut", "carcass", "hide", "meat", "parts", "gather")

    def one_harvest(self, text: str, plan: list) -> list:
        return [a for k, a in enumerate(plan)       # skinning and harvesting is one action: a second "other" restating it is dropped
                if not (a.kind in ("other", "harvest") and k and any(b.kind == "harvest" for b in plan[:k])
                        and any(w in f"{a.summary} {a.item}".lower() for w in self.HARVEST_WORDS))] or plan

    def settle_targets(self, text: str, plan: list) -> list:
        """(f386) The plan repair that puts a step on the one it means. A night's runs had 'wildlife:hippogriff (elite)', 'wildlife: raven',
        'bixdie_wigglewick' and a prisoner at the player's side all ruled 'not here', and the questions asked back made it worse."""
        from engine.actions import TARGETED
        from engine import arrival_people
        activity_target = arrival_people.addressed(self, text) if len(plan) == 1 and plan[0].kind == "talk" else ""
        for a in plan:
            if activity_target:
                a.target = activity_target
            elif a.kind in TARGETED and a.target:
                a.target = self.settle_target(a.target)
        return plan

    def settle_target(self, target: str) -> str:
        """The id of the one here a written target means: the id itself; without a tag in brackets or a stray space; 'wildlife:...' when
        a creature is about; by name or by how the player knows them; or by a near spelling of any of those. Else as it was written."""
        import difflib
        from engine import truth
        present = truth.scene_of(self).present_people()
        ids = {p.id.lower(): p.id for p in present}
        t = re.sub(r"\s*:\s*", ":", (target or "").strip().lower())
        t = re.sub(r"\s*\([^)]*\)", "", t).strip()
        if t in ids:
            return ids[t]
        if t.split(":", 1)[0] == "wildlife" and "wildlife" in ids:
            return ids["wildlife"]
        plain = lambda s: re.sub(r"^the\s+", "", re.sub(r"\s*\([^)]*\)", "", (s or "").strip().lower().replace("_", " ")))
        bare = plain(t.split(":", 1)[-1])
        pool = {}
        for p in present:
            for k in (p.id.lower(), plain(p.name), plain(p.label)):
                if k:
                    pool.setdefault(k, p.id)
        if bare in pool:
            return pool[bare]
        near = difflib.get_close_matches(t, list(pool), n=1, cutoff=0.85) or difflib.get_close_matches(bare, list(pool), n=1, cutoff=0.85)
        return pool[near[0]] if near else target

    def drop_narrated_talk(self, text: str, plan: list) -> list:
        """(f333) A talk step whose 'speech' is the player describing an action the plan already has ("I give Bram a healing draught" beside
        a give) is not words said: it is dropped, and the person it named is given to the deed when that lacks one. Spoken words in quotes
        are never touched, and a talk that is the only step stays. When every step was handed the whole line as its speech and the line
        has as many clauses as the plan has steps, each step's words are its own clause ("I buy a meal, then ask Hollis about the roads")."""
        from engine import actions
        if len(plan) < 2 or markup.has_markup(text) or '"' in text:
            return plan
        whole = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()
        clauses = [c.strip() for c in re.split(r",?\s+(?:and then|then|and)\s+|;\s*", text.strip()) if c.strip()]
        kept, lost = [], []
        for k, a in enumerate(plan):
            if a.kind == "talk" and a.speech.strip():
                speech = a.speech.strip()
                same = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", speech.lower())).strip() == whole
                if same and len(clauses) == len(plan) > 1:
                    speech = a.speech = clauses[k]
                    same = False
                said = re.sub(r"^\W*(?:i|we)\s+(?:try to |go to |will |'ll )?", "", speech.lower())
                verbs = {w for b in plan if b is not a and b.kind != "talk" for w in actions.BY_KIND[b.kind].verbs + actions.BY_KIND[b.kind].words}
                lead = re.findall(r"[a-z']+", said)[:2]                  # "give bram", "throw dice", "offer the": the action is in the first two words
                narrated = any(w in verbs for w in lead) or any(" ".join(lead).startswith(v + " ") for v in verbs if " " in v)
                here = any(n.id == a.target for n in self.present)
                first_person = actions.first_person_action(speech, here) and any(b.kind != "talk" for b in plan)   # (f420) the one definition
                to_someone = re.search(r"\b(you|your|yours|you're|you've|you'll|please|thanks|thank you)\b", speech.lower()) is not None
                if narrated or (same and first_person and not to_someone):   # the whole line, told in the first person to nobody, is the player narrating
                    console.debug(f"dropped a talk narrating the {[b.kind for b in plan if b is not a]} step: {a.speech[:60]!r}")
                    lost.append(a.target)
                    continue
            kept.append(a)
        for t in [t for t in lost if t]:                                 # the one the talk named is who the deed is for
            for b in kept:
                if b.kind in actions.TARGETED and not b.target:
                    b.target = t
        return kept or plan

    def named_here(self, text: str) -> str:
        """The id of the one person here the line names, by name or by trade ("the guard", "Bram"); '' when none or several. A hire in
        the party counts as here."""
        hits = self.those_named(text)
        return hits[0] if len(hits) == 1 else ""

    def rest_of_plan(self) -> list:
        """(f645) The line's other steps, while one is being done: a handler that reads the whole line's words for a name asks here
        whether that name is there for another step."""
        plan = self.plan_now or ()
        return [p for p in plan if p is not self.step] if any(p is self.step for p in plan) else []

    def name_forms(self, n) -> set[str]:
        """(f822) The words a line names this person by: their trade, "the" and its last word, and their first name once the player knows it."""
        role = n.role.replace("_", " ")
        return {role, f"the {role.split()[-1]}"} | ({n.name.split()[0].lower()} if regard.of(n, self.acting).name_known and n.name else set())

    def those_named(self, text: str) -> list[str]:
        """(f645) The ids of everyone here the line names, by name or by trade, the party's hires among them."""
        low = text.lower()
        hits = []
        for n in self.present:
            if any(re.search(rf"\b{re.escape(w.lower())}\b", low) for w in self.name_forms(n) if w):          # (f658) "the clerk" is the guild clerk
                hits.append(n.id)
        for m in self.player.party:
            if m.get("permanent") and m.get("name") and re.search(rf"\b{re.escape(m['name'].split()[0].lower())}\b", low):
                hits.append(f"hire:{m['id']}")
        return hits

    def local_building(self, text: str, plan: list) -> None:
        """(f333) "Let's head to the inn": a building named by its kind, with no town named, is this town's when it has one; the model is
        shown the nearest of that kind in other towns too, and sometimes picks one of those."""
        from engine import mapview, truth
        low = text.lower()
        here_top = mapview.top_of(self.world, self.player.location)
        kinds = {kind for kind, words in truth.T["building_words"].items() if any(re.search(rf"\b{re.escape(w)}\b", low) for w in words)}
        if not kinds:
            return
        for a in plan:
            if a.kind != "move" or a.destination not in self.world.places:
                continue
            dest = self.world.places[a.destination]
            if dest.type not in kinds or mapview.top_of(self.world, a.destination) == here_top:
                continue
            far_town = self.world.places.get(mapview.top_of(self.world, a.destination))
            if far_town is not None and re.search(rf"\b{re.escape(far_town.name.lower().removeprefix('the '))}\b", low):
                continue                                              # they named that town: they mean its inn
            local = next((pid for pid, p in self.world.places.items() if p.type == dest.type and mapview.top_of(self.world, pid) == here_top and pid != self.player.location), None)
            if local:
                console.debug(f"destination {a.destination} ({dest.type}) read as this town's: {local}")
                a.destination = local

    def flush(self, player_text: str = "") -> None:
        """Narrate everything held back so far, as one passage."""
        if not self.pending:
            return
        from engine import operation as _op
        op = _op.current()
        place = self.line_mark(op) if op is not None else None
        after = []
        last_receipt = None
        if place is not None:                                    # (f722) told at its place: what this operation said after it follows it
            last_receipt = op.held[place][1][0][5]
            after = op.held[place + 1:]
            del op.held[place:]
        events, self.pending = self.pending, []
        from engine import observation_answers
        from itertools import groupby
        # (c152) A passage with its own evidence must reach the writer with that evidence.
        for protected, group in groupby(events, key=lambda e: object() if isinstance(e, (passage_facts.Passage, observation_answers.Beat))
                                      else isinstance(e, trade_narration.ActionOutcome)):
            group = list(group)
            if len(group) == 1:
                event = group[0]
            elif protected:
                event = trade_narration.ActionOutcome.together(group)
            else:
                event = ("The player does several things in order. Narrate them as one flowing passage, in that order, "
                         "giving each its due but no more: " + " THEN: ".join(f"({n}) {e}" for n, e in enumerate(group, 1)))
            if isinstance(event, observation_answers.Beat):
                observation_answers.publish(self, event)
            else:
                self._narrate_now(event, player_text)
        self.show_waiting(op)                                    # (f722) then what earlier operations said after it, then this one's
        if op is not None:
            op.held.extend(after)
        if last_receipt:
            self.store.save_story(self.recent_narration, last_receipt)

    def add_mark(self, mark: str) -> None:
        state = self.store.load_place(self.player.location)
        if mark.lower() not in (m.lower() for m in state.marks):
            state.marks = (state.marks + [mark])[-12:]
            self.store.save_place(state)
            console.ledger(f"Remembered here: {mark}")

    FIGHT_LOCKED = ("goto", "goroad", "maproad", "mapgo", "shopbuy", "shopsell", "deal", "boardaccept", "boardabandon", "boardrequest", "boardjoin", "boardhire")

    @actor.bound
    @actor.checked_raw_input
    def command(self, text: str) -> list | None:
        name = text[1:].strip().lower()
        if self.combat and name.split()[0] in self.FIGHT_LOCKED:      # a pane button cannot walk, shop or sign up in the middle of a fight
            console.note("Not in the middle of a fight.")
            return
        if name == "stats":
            self.show_stats()
        elif name.split()[0] == "events":                   # the event log (storage event_log): what happened, in order; '#events <id>' for one person
            who = name[6:].strip()
            rows = self.store.journal_tail(25, actor=who) if who else self.store.journal_tail(25)
            console.note("Nothing has happened yet." if not rows else "\n".join(
                f"  day {clock.day(r['minute'])}: [{r['kind']}] {r['text']}" + (f"  ({r['actor']} -> {r['target']})" if r['actor'] or r['target'] else "") for r in rows))
        elif name == "check":                               # is the campaign consistent as a world (storage/invariants.py)? Repairs nothing.
            from storage import invariants
            problems = invariants.validate_campaign(self.store, self.world)
            console.note("The campaign checks out: nothing inconsistent found." if not problems else
                         f"{len(problems)} problem{'s' if len(problems) != 1 else ''} found:\n" + "\n".join(f"  - {p}" for p in problems[:40]))
        elif name.split()[0] == "pronoun":                  # (f386) how the people of the world see the player: '#pronoun she|he|they'
            from engine import truth
            want = (name.split() + [""])[1]
            if want in truth.SEEN_AS:
                self.player.character.pronoun = want
                self.store.save_player(self.player)
            console.action_result(f"People see you as {'someone they cannot place' if truth.player_pronoun(self.player.character) == 'they' else truth.SEEN_AS[truth.player_pronoun(self.player.character)][3:]}"
                         " (#pronoun she, #pronoun he or #pronoun they to change it).")
        elif name == "resetlayout":
            console.note("#resetlayout puts the info pane's buttons back in their original order. It works in the game window, where you can drag the buttons.")
        elif name in ("system", "sys", "character"):
            c = self.player.character
            vitals = [(p, round(pools.current(c, p)), pools.maximum(c, p)) for p in pools.POOLS]
            extras = {"quarry": self.quarry_data(self.acting)} if self.quarry_perks() else {}
            from scenes import character_controls
            if buttons := character_controls.buttons(self, self.acting):
                extras["actions"] = buttons
            console.show_player_block(c, self.place.name,
                                      clock.header(self.minutes, self.place.name).rsplit(" · ", 1)[0], vitals, **extras)
        elif name in ("exits", "where", "places"):
            self.show_exits(asked=True)
        elif name == "map":
            self.show_map()
        elif name == "party":
            self.show_party()
        elif name.split()[0] == "useitem":
            from llm.contracts import ActionIntent, CombatIntent
            from urllib.parse import unquote
            words = text.strip().split(maxsplit=1)
            what = words[1] if len(words) == 2 else ""
            parts = what.split()
            selected = None
            if parts and parts[0].casefold() == "@lot":
                # (c273) Resolve the button's original holder and opaque lot inside this action.
                player = self.player_of(self.acting)
                self.store.refresh_player(player)
                selected = unquote(parts[2]) if len(parts) == 3 and unquote(parts[1]) == self.acting else ""
                if not selected or inv.by_uid(player.character.inventory, selected) is None:
                    with console.scope("#inventory"):
                        console.show_inventory(player.character, self.carried_things())
                    return
                what = ""
            if not self.combat:
                self.on_use(ActionIntent(kind="use", item=what), what, lot_uid=selected, item_words=True)
                with console.scope("#inventory"):
                    console.show_inventory(self.player_of(self.acting).character, self.carried_things())
                self.show_header()
            else:
                self.combat.free_item(CombatIntent(kind="item", item=what), "", lot_uid=selected)
        elif name.split()[0] in ("compname", "name"):
            self.rename_companion(text)
        elif name in ("journal", "j"):
            self.show_journal()
        elif name.split()[0] in ("prebuff", "opener"):
            self.prebuff_command(text.strip().split(maxsplit=1)[1] if " " in text.strip() else "")
        elif name.split()[0] in ("book", "spellbook", "loadout", "prepared"):
            from engine import loadout
            console.note("\n".join(loadout.lines(self.player.character, clock.day(self.minutes), bool(self.combat))))
        elif name.split()[0] in ("prepare", "bring"):
            from engine import loadout
            rest = text.strip().split(maxsplit=1)[1] if " " in text.strip() else ""
            tokens = [t for t in rest.replace(";", ",").split(",")] if "," in rest or ";" in rest else rest.split() if all(x.isdigit() for x in rest.split()) else [rest]
            c = self.player.character
            console.action_result(loadout.change(c, loadout.by_number(c, tokens), clock.day(self.minutes), bool(self.combat)))
            self.store.save_player(self.player)
            console.note("\n".join(loadout.lines(c, clock.day(self.minutes), bool(self.combat))))
        elif name in self.MENU_COMMANDS:
            if self.combat:                                         # (f345) a fight is saved every round, but it is not left mid-blow
                console.note("Not in the middle of a fight. Finish it, or flee, first.")
            else:
                self.to_menu = True                                 # (f921) "Saved." is said by close_input, once the save stood
        elif name.split()[0] == "attradd":
            self.attribute_click(name.split()[1] if len(name.split()) > 1 else "")
        elif name.split()[0] in ("allocate", "alloc", "assign"):
            self.allocate(name.split(maxsplit=1)[1] if " " in name else "")
        elif name.split()[0] in ("inventory", "inv", "i"):
            c = self.player.character
            console.show_inventory(c, self.carried_things())
        elif name.split()[0] in ("equip", "wield", "wear"):
            self.equip_command(name.split(maxsplit=1)[1] if " " in name else "")
        elif name.split()[0] in ("unequip", "remove"):
            self.unequip_command(name.split(maxsplit=1)[1] if " " in name else "")
        elif name.split()[0] == "disguise" and self.can_choose_disguise():
            self.disguise_command(text)
        elif name.split()[0] == "enchant":
            self.enchant_command(name.split(maxsplit=1)[1] if " " in name else "")
        elif name in ("board", "contracts"):
            self.show_board()
        elif name == "standing":
            self.show_standing()
        elif name == "rumors":
            self.show_rumors()
        elif name.split()[0] == "correct":
            self.correct_rumor(name.split(maxsplit=1)[1] if " " in name else "")
        elif name == "pulse":
            self.show_pulse()
        elif name == "audit":                              # where this session's record of every model call is (f314)
            from llm import audit
            console.note(f"Audit log: {audit.summary()}")
        elif name == "refusals":                           # the lines the game could not act on this session (f321)
            from engine import refusals
            console.note(refusals.summary())
        elif name == "world":
            if not actor.prefs().debug:
                console.note("#world is a debug command (run with --debug).")
            else:
                self.show_world_state()
        elif name in ("dungeon", "map", "floors"):
            self.show_dungeon()
        elif name in ("quests", "quest", "jobs"):
            self.show_quests()
        elif name in ("arc", "story", "trail", "clues"):
            self.show_arc()
        elif name in ("arc search", "arc legwork"):
            self.site_command(legwork=name == "arc legwork")
        elif name in ("home", "house", "property", "homes"):
            self.show_home()
        elif name.split()[0] in ("mount", "mounts", "ride", "stable", "stables"):
            self.mount_command(name.split(maxsplit=1)[1] if " " in name else "")
        elif name.split()[0] in ("shopbuy", "shopsell", "deal"):          # (f878) a deal card's buttons are the pane's too
            return self.shop_click(text)
        elif name.split()[0] == "goroad":
            self.goroad_click(text)
        elif name.split()[0] == "maproad":
            self.goroad_click(text.replace("#maproad", "#goroad", 1), back_to="map")
        elif name.split()[0] == "goto":
            self.places_click(text)
        elif name.split()[0] == "mapgo":
            self.places_click(text.replace("#mapgo", "#goto", 1), back_to="map")
        elif name.split()[0] in ("boardaccept", "boardabandon", "questabandon", "boardrequest", "boardjoin", "boardhire"):
            self.board_click(text)
        elif name.split()[0] in ("gearequip", "gearunequip"):
            self.gear_click(text)
        elif name in ("gear", "equipment", "worn"):
            self.show_gear()
        elif name in self.SHOP_VIEWS:
            return self.refresh_shop()
        elif name in ("stash", "box", "itembox"):
            here = "here" if self.can_store() else "not reachable here - find an inn with storage"
            if console.panel("stash", {"reachable": self.can_store(), "where": self.place.name, "count": len(self.player.stash), "cap": self.stash_cap(),
                                       "items": console.item_rows(self.player.stash)}):
                return
            console.note(f"Item box ({here}): {len(self.player.stash)}/{self.stash_cap()} slots")
            for i in self.player.stash:
                console.note(f"  {inv.label(i)}")
        elif name == "dialogue":                            # (f636) the three preferences are the player's whose turn it is
            mine = actor.prefs()
            mine.dialogue = not mine.dialogue
            console.note(f"Conversations {'narrated' if mine.dialogue else 'shown as plain dialogue'}.")
        elif name == "numbers":
            mine = actor.prefs()
            mine.numbers = not mine.numbers
            console.note(f"Combat numbers {'shown' if mine.numbers else 'hidden'}.")
        elif name == "debug":
            mine = actor.prefs()
            mine.debug = not mine.debug
            console.note(f"Debug mode {'on' if mine.debug else 'off'}.")
        elif name.split()[0] == "levelup" and actor.prefs().debug:
            c = self.player.character
            count = int(name.split()[1]) if len(name.split()) > 1 and name.split()[1].isdigit() else 1
            leveling.level_up(c, count)
            self.store.save_player(self.player)
            console.note(f"[debug] Now level {c.level}. {c.unspent_points} points to spend.")
        elif name == "report" or name.startswith("report "):
            self.report_content(text.split(" ", 1)[1].strip() if " " in text else "")      # (f364) what the player just saw, kept with the calls behind it
        elif name == "credits":
            from core import credits
            console.credits(credits.text())                    # (f848) authored, shown as written
        elif name in ("help", "h", "?"):
            console.show_help()
            if self.can_choose_disguise():
                console.note(console.DISGUISE_COMMAND)
        else:
            console.note(f"Unknown command '{text}'. Type #help for the list.")

    def save(self) -> None:
        self.store.save_player(self.player)
        self.store.save_meta()

    def creatures_here(self) -> list[str]:
        """(f701) The creatures the acting character's place can hold (its roster, read and never written)."""
        place = self.player_of(self.acting).location
        return encounters.roster_of(self.store, self.world, place) if place in self.world.places else []

    def named_elsewhere(self, text: str) -> list[str]:
        """(f1058) Whom a text names of the people the acting character knows by name and who are not here."""
        from engine import retrieval
        here = {n.id for n in self.present}
        return [n.name for n in retrieval.named_in(self.store, text) if n.id not in here and n.label(self.acting) == n.name]

    def in_view(self) -> list[str]:
        """(f700) The creature the game holds in view here, as the scene's one list of who is present names it, for every passage while
        it stays: told once, it was lost."""
        from engine import truth
        return [f"{p.label} ({p.doing})" if p.doing else p.label for p in truth.scene_of(self).present_people() if p.kind == "wildlife"]

    def people_view(self) -> list[tuple[str, str, str]]:
        """Who is here, as the player knows them, for the narrator (engine/truth.py, f313). The hires travelling with the player are not
        scenery (f349): they are left out, and the narrator hears of one only when the GAME EVENT has them act (companions_in)."""
        from engine import truth
        from engine import recognition
        by_id = {n.id: n for n in self.present}
        return [(p.label, (f"{work}. " if (work := truth.their_work(p.label, p.role)) else "") + p.desc
                 + ((" " + knows) if (knows := recognition.seen(by_id[p.id], self.minutes, self.acting) if p.id in by_id else "") else ""), p.doing)   # (f378) work; (f382) knows you
                for p in truth.scene_of(self).present_people() if p.kind not in ("wildlife", "hire", "companion")]

    FIRST_SEEN = 2

    def first_seen(self, people: list[tuple[str, str, str]]) -> tuple[list[tuple[str, str, str]], int]:
        """(f380) Walking in, the people the eye falls on first, and how many more there are. With no length to hold it (f375) an arrival
        walked the room one person at a time: ten at the guild hall, each with a look and a doing, though the narrator was told 'the place
        and one person'. So the engine chooses: those the player knows by name, then whoever the place is kept by (its first role: the
        clerk at the hall, the keeper of an inn), then by chance; the rest are a number until the player looks."""
        from engine import truth
        ps = [p for p in truth.scene_of(self).present_people() if p.kind not in ("wildlife", "hire", "companion")]
        if len(people) <= self.FIRST_SEEN:
            return people, 0
        kept_by = next(iter(self.place.residents or {}), "")
        rng = random.Random(f"{self.store.meta.seed}:first_seen:{self.player.location}:{self.minutes // 60}")
        order = sorted(ps, key=lambda p: (0 if p.name and p.label == p.name else 1 if p.role and p.role == kept_by else 2,
                                          rng.random()))
        first = {p.label for p in order[:self.FIRST_SEEN]}
        shown = [t for t in people if t[0] in first]
        return shown, len(people) - len(shown)

    def seen_as(self, n) -> str:
        """(f378) A townsperson as the narrator's frames list them: how the player knows them, and their work when that does not say it."""
        from engine import truth
        work = truth.their_work(n.label(self.acting), n.role)
        return f"{n.label(self.acting)}, {work}" if work else n.label(self.acting)

    def companions_in(self, event: str) -> list[str]:
        """(f349) The hires the GAME EVENT names, so the narrator may show what one of them does; the rest go unmentioned."""
        low = (event or "").lower()
        return [m["name"] for m in self.player.party if m.get("permanent") and m.get("name")
                and re.search(rf"\b{re.escape(m['name'].split()[0].lower())}\b", low)]

    def opening_passage(self, event: str) -> None:
        """(f525) The game's opening passage (the first waking, or where a loaded game left off). When it cannot be written the narrator's
        plain line stands in, picked from the scene's stream so the seed decides it, and the game reaches its first line all the same;
        until the owner's lines are in, the failure goes on up as before."""
        import copy
        told = ("_arrival_lines", "_happenings_seen", "_news_seen", "_crowd_told")    # (f525's review) what the passage tells once
        kept = {k: copy.deepcopy(self.__dict__[k]) for k in told if k in self.__dict__}
        try:
            self.narrate(event)
        except LLMError as e:
            for k in told:                               # the passage was never written: what it would have told is still to tell
                if k in kept:
                    self.__dict__[k] = kept[k]
                else:
                    self.__dict__.pop(k, None)
            line = failures.opening_untold(self.rng)
            if line is None:
                raise
            console.debug(str(e))
            console.narrate(line)
        self.heard_flush()                               # (f1061) no turn's end follows the opening: what it named is told and kept now
        self.save_character(self.acting)

    def narrate(self, event: str, player_text: str = "") -> None:
        """A passage the narrator is asked for. Several actions in one line: held back and told together at the end (flush, the passage
        operation). (f464) Inside an operation of a line: a passage operation of its own, run once this one has committed, shown at this
        place in what the player reads (mark_passage); its failure shows what stood in the narrator's plain words and undoes nothing.
        Outside a line (the game opening, a test's handle()): now."""
        from engine import observation_answers, operation as _op
        beat = observation_answers.for_step(self, "world")
        if sight := getattr(getattr(self, "step", None), "_placement_sight", ""):
            event = passage_facts.bind(event)
            event.sight_words = sight                            # (c151) a buffered look keeps its own clause apart from a proposed deed
        observation = getattr(event, "observation", None)
        receipt = None
        if observation:
            receipt = observation["observed"]
        elif isinstance(event, trade_narration.ActionOutcome):
            receipt = trade_narration.recovery_receipt(event)
        if self.buffering:
            self.pending.append(beat or event)
            if self.collecting:
                op = _op.current()
                self.owe_place(op)
                if op is not None and receipt:
                    op.held[self.line_mark(op)][2].setdefault("receipts", []).append(receipt)
            return
        tell = (lambda: observation_answers.publish(self, beat)) if beat else (lambda: self._narrate_now(event, player_text))
        if self.collecting and _op.current() is not None:
            standin = self.line_standin if self.own_steps else self.stood_standin
            if observation:
                def standin(rng):
                    return [receipt]
            self.mark_passage("passage", tell, standin,
                              observation=receipt if observation else "")
            if receipt:
                _op.current().held[-1][2]["receipts"] = [receipt]
            return
        tell()

    weight_hint = None
    last_social = None

    def place_passage_request(self, event: str, player_text: str, exemplars: str, when: str = "", *, roster=False, earlier=(), receipts=None) -> str:
        if receipts is None:
            receipts = []                                        # (c268) a request can be prepared without a passage ever accepting it
        marks = self.store.load_place(self.player.location).marks
        from engine import truth
        here = truth.scene_of(self).view(truth.NARRATOR, "narrator")
        prof = self.world.town(self.player.location)
        seen = self.__dict__.setdefault("_happenings_seen", set())
        unseen = [h for h in here.lines("happenings") if (self.player.location, h) not in seen]    # (f323) told once, and again when it changes
        seen.update((self.player.location, h) for h in unseen)
        unseen = self.__dict__.pop("_arrival_lines", []) + unseen                                  # (f331) what changed here while the player was away, once
        self.__dict__.setdefault("_news_seen", set()).update(here.lines("news")[:3])              # (f349) news the narrator has been handed once
        streets = here.streets()
        if roster:
            ambient = {f.text for f in here.scene.facts("here") if f.id in ("crowd", "guard")}
            streets = [s for s in streets if s not in ambient]
        crowd = [f.text for f in here.scene.facts("here") if f.id == "crowd" and f.text in streets]
        told = self.__dict__.setdefault("_crowd_told", {})                                         # (f385) the crowd once a visit to the town,
        town = pulse.town_of(self.world, self.player.location)                                      # and again only when it changes: "cart drivers
        streets = [s for s in streets if not (s in crowd and told.get(town) == s)]                 # eating in the inn" came back as drivers in
        for s in crowd:                                                                             # passage after passage
            told[town] = s
        people, unlooked = self.people_view(), 0
        if not self.__dict__.pop("_looking", False) and not (self.__dict__.get("_shown_here") or {}).get("place"):
            people, unlooked = self.first_seen(people)                                       # (f380) walking in: who the eye falls on first
        from scenes import road_reading
        place, event = road_reading.narrator_scene(self, self.acting, self.place, event)
        return wp.narration_request(when or self.time_label(), place, people, event, player_text,
                                       self.recent_narration, self.gear_line(), marks,
                                       [inv.label(i) for i in self.ground_here()] + self.lying_here(),
                                       unseen, streets=streets,
                                       town=" ".join(prof.character.split()) if prof and not self.place.danger else "",
                                       news=here.lines("news")[:3],                                 # (f331) the narrator hears what the town is talking about
                                       already=self.shown_lines(),                                  # (f347) ...and what the player has read here already
                                       companions=self.companions_in(event),                        # (f349) ...and of a companion only when the event has them act
                                       worn=self.worn_words("prose"),                               # (f349) ...and which words it has worn out lately
                                       unlooked=unlooked,
                                       who=entities.who_is_who(self),                               # (f392) who is who, never guessed at
                                       fallen=here.lines("fallen"),                                 # ...and who fell, never seen alive again
                                       parts=features.lines(self),                                  # (f394) the parts of this place, real
                                       told=ledger.told(receipts=receipts),
                                       in_view=self.in_view(),                                      # (f700) ...and the creature still in view
                                       habits=self.arrival_habits() + self.habits_due("rest"),      # (f412) ...and the companions' habits, to fold in
                                       exemplars=exemplars,                                         # (f583) how this kind of moment sounds
                                       earlier=earlier)                                             # (f875) ...and what no passage told yet

    def observation_lines(self, facts, observation: str, passage: str = "") -> str:
        if facts.arrived and facts.arrived.casefold().removeprefix("the ") not in passage.casefold():
            draw = streams.fixed(self.store.meta.seed, "observed_arrival", self.acting, self.minutes, facts.arrived)
            arrival, = failures.stood_lines([{"kind": "moved", "facts": {"what": facts.arrived}}], draw)
            return f"{arrival} {observation}"
        return observation

    def complete_observation(self, facts, passage: str) -> str:
        if not facts.encounter or not facts.encounter.changed:
            return passage
        passage = facts.visible_passage(passage)
        observation = facts.encounter.completion(passage)
        if observation:
            return facts.visible_passage(" ".join((passage, self.observation_lines(facts, observation, passage))))
        return passage

    def show_conflict(self, facts, passage: str, *, failed_attempt: bool = False) -> bool:
        """(c102) Show the known result and any gain whose only telling was the rejected passage."""
        conflict = ("attempt", "") if failed_attempt else facts.conflict(passage)
        if not conflict:
            return False
        kind, what = conflict
        console.debug("narration contradicts the engine result")
        facts.untell_rejected()
        if kind == "encounter":
            line = self.observation_lines(facts, facts.encounter.summary())
            console.narrate(line)
            facts.mark_encounter_told()
            self.remember_narration(line)
            self._wrote_turn = True
        elif kind == "lock" and what not in facts.failed_locks:
            console.note(f"{cap_first(what)} is locked.")
        elif kind != "lock" and not facts.untold and not facts.shown_success():
            console.narrate(voice_rules.ATTEMPT_ONLY)
        for row in facts.untold:
            line, specific = failures.stood_line(row, self.rng)
            console.narrate(line)
            if specific:
                row["told"] = True             # (c272, f923) The fallback itself told this fact, with a say or without.
        return True

    def _narrate_now(self, event: str, player_text: str = "") -> None:
        observation = getattr(event, "observation", None)
        focused_page = config.INVESTIGATION_EVIDENCE and observation and (
            observation.get("inspected_in_place") or observation.get("unestablished") or observation.get("followup_question"))
        if observation and (focused_page or config.OBSERVATION_PAGE_TRIAL):
            from scenes import witness_publication
            shown = witness_publication.observed_page(self, observation, player_text)
            console.narrate(shown)
            self.note_shown(shown)
            self.remember_narration(shown)
            self._wrote_turn = True
            return
        outcome = isinstance(event, trade_narration.ActionOutcome)
        self.weight_hint = None
        strict = voice_rules.NOTHING in event
        earlier, receipts, told = self.earlier_for_passage(), [], False
        if outcome:
            rows = [r for r in ledger.this_turn() if r.get("say") and not r.get("told")
                    and (not r.get("shown") or r.get("of") == self.acting)]
            facts = [row["say"] for row in rows]
            request = trade_narration.outcome_request(hygiene.undash(event), facts, earlier=[say for _, say, _ in earlier])
            try:
                result = generate("narrate", trade_narration.OUTCOME_SYSTEM, request, trade_narration.writer_contract(),
                                  max_tokens=config.PROSE_MAX_TOKENS, temperature=0.9)
                draft = self.unnamed(result.text)
                accepted, gesture = trade_narration.read_candidates(event, draft, result.gesture, facts,
                                                                    self.recent_narration)
            except LLMError:
                accepted, gesture = False, ""
            if accepted:
                shown, told = draft, True
                ledger.told(receipts=receipts)
            else:
                receipt = self.unnamed(trade_narration.receipt_with_rows(event, rows, self.rng))
                shown = " ".join(part for part in (gesture, receipt) if part)
        else:
            checks = getattr(event, "checks", ())
            when = getattr(event, "when", "")
            player_text = getattr(event, "sight_words", player_text)
            event = hygiene.undash(event)
            from engine import outcome_prose
            site = self.store.load_place(self.player_of(self.acting).location)
            observed = outcome_prose.read(self, self.acting, site)
            if observed.encounter:
                event += " " + observed.encounter.for_narrator()
            scoped_strict = strict and (observed.failed_locks or observed.transfers)

            def outcome_feedback(draft):
                return observed.feedback(draft) or (voice_rules.NOTHING if scoped_strict and voice_rules.contradicts_nothing(draft) else "")

            system = wp.NARRATOR_SYSTEM
            from engine import arrival_people
            roster = any(isinstance(getattr(check, "__self__", None), arrival_people.Arrival) for check in checks)
            request = self.place_passage_request(event, player_text, self.exemplars("narration"), when, **({"roster": True} if roster else {}),
                                                 earlier=[say for _, say, _ in earlier], receipts=receipts)
            result = fresh("narrate", system, request, Narration, self.recent_narration, max_tokens=config.PROSE_MAX_TOKENS,
                           temperature=0.9, worn=self.worn_words("prose"), said=player_text or "",
                           outcome_feedback=outcome_feedback,
                           **({"context": {"passage_check": checks}} if checks else {}))
            shown, told = self.unnamed(result.text), True
            if self.show_conflict(observed, shown):
                return
        if not outcome and strict and voice_rules.contradicts_nothing(shown):
            if not scoped_strict:
                console.debug("narration claimed a gain the engine did not give - rewriting once")
                retry = generate("narrate", system,
                                 request + "\n\nYOUR DRAFT CLAIMED SOMETHING WAS GAINED, MADE OR FINISHED. Nothing was. Rewrite it so the player only "
                                           "tries: no coins, no objects appearing, no work completed, no change to their purse or pack.",
                                 Narration, temperature=0.2, max_tokens=config.PROSE_MAX_TOKENS,
                                 **({"validation_context": {"passage_check": checks}} if checks else {}))
                shown = self.unnamed(retry.text)
                if self.show_conflict(observed, shown):
                    return
            if voice_rules.contradicts_nothing(shown):
                if observed.receipt_passage:
                    self.show_conflict(observed, shown, failed_attempt=True)
                    return
                shown, told = voice_rules.ATTEMPT_ONLY, False      # (f875) a stand-in tells no carried fact
        if "gasp" in event or "breath" in event:
            shown = voice_rules.mention_once(shown, ("gasp", "gasped", "gasping"))
        if not outcome:
            shown = self.complete_observation(observed, shown)
            observed.mark_encounter_told()
        console.narrate(shown)
        if told:
            self.told_earlier(earlier, receipts)
        self.note_shown(shown, described_place=not outcome)
        self.remember_narration(shown)
        self.adopt_from_passage(shown)                                                           # (f394) what it named is real now
        self._wrote_turn = True                                                                  # (f351) the narrator wrote this turn: its passage is the room's update

    exits_due = False

    def show_exits(self, force: bool = False, asked: bool = False) -> None:
        """The list of places reachable from here, shown only when the player asks for it (#exits)."""
        self.exits_due = False
        if not asked:
            return
        self.show_places()

    def places_data(self) -> dict:
        """Where the player can go from here, as plain data: the places in this town with their walking times, then the
        towns and roads they know of, nearest first."""
        from engine import mapview
        w = self.world
        here = self.player.location if self.player.location in w.places else next(
            (v for v in reversed(self.player.visited) if v in w.places), "")
        if not here:
            return {"here": "", "town": "", "local": [], "far": []}
        top = mapview.top_of(w, here)

        shut = self.shut_roads()

        def row(pid: str, state: str) -> dict | None:
            found = w.path(here, pid)
            if not found:
                return None
            pl = w.places[pid]
            away = clock.describe_duration(found[1])
            if shut and self.shut_on(found[0]):                                 # (f541's review) the walk that can be made, not the shut one
                around = self.route_round(here, pid)
                found, away = (around, f"{clock.describe_duration(around[1])}, the long way round") if around else \
                    (found, f"{away}, but the road is shut")
            return {"id": pid, "name": pl.name, "type": pl.type, "minutes": found[1], "away": away, "state": state}
        local = [r for pid, pl in w.places.items() if pid != here and mapview.top_of(w, pid) == top and pl.id != top
                 for r in [row(pid, "here")] if r]
        if here != top and top != here:
            r = row(top, "here")
            if r:
                local.append(r)
        been, heard = mapview.known(w, self.player.visited, here, self.player.heard)
        far = [r for pid in (been | heard) if pid != top for r in [row(pid, "visited" if pid in been else "heard")] if r]
        key = lambda r: (r["minutes"], r["name"])
        sights = []                                                             # (f702) what was seen on the roads, kept where it was
        for m in reversed(self.landmarks()):
            way = self.landmark_way(m)
            if way:
                sights.append({"id": m["id"], "name": f"{m['title']}, on {m['road'] or 'the road'}", "type": "sight", "minutes": way[1],
                               "away": clock.describe_duration(way[1]), "state": "visited"})
        return {"here": here, "town": w.places[top].name, "here_name": w.places[here].name,
                "local": sorted(local, key=key), "far": sorted(far, key=key), "roads": self.road_rows(), "sights": sights}

    def show_places(self) -> None:
        data = self.places_data()
        if console.panel("places", data):                  # the window draws this one with Go buttons
            return
        if not data["here"]:
            console.note("You don't know your way anywhere from here.")
            return
        console.note(f"From {data['here_name']} in {data['town']}:")
        for r in data["local"]:
            console.note(f"  {r['name']} - {r['away']}")
        for r in data["far"]:
            console.note(f"  {r['name']}{'' if r['state'] == 'visited' else ' (heard of)'} - {r['away']}")
        for r in data.get("roads", []):
            console.note(f"  Road {r['dir']}: {r['name'].lower()} - leads somewhere you have not been")

    def places_click(self, text: str, back_to: str = "places") -> None:
        """The pane's hidden command:  #goto <place id>  (#mapgo from the map pane, which redraws the map instead of the places list).
        (f734) Walked by walk_to, as a walk taken up after a road fight is: a sight kept on a road (f702) as one, a place as any walk."""
        parts = text.split()
        dest = parts[1] if len(parts) > 1 else ""
        start = self.player_of(self.acting).location
        if dest in self.world.places and not any(r["id"] == dest for r in self.places_data()["local"] + self.places_data()["far"]):
            console.action_result("You don't know a way there from here.")
        elif self.walk_to(dest, "", f"I go to {self.world.places[dest].name}." if dest in self.world.places else ""):
            self.halted = False
            self.travel_action_result(start, destination=dest)
        else:
            console.action_result("You don't know a way there.")
        if not self.combat:
            if back_to == "map":
                with console.scope("#map"):
                    self.show_map()
            else:
                with console.scope("#exits"):
                    self.show_places()

    def show_map(self) -> None:
        """The map pane: the places you have been and the ones you have heard of, and how far each is from here."""
        data = mapview.view(self.world, self.player.visited, self.player.location, clock.describe_duration, self.player.heard)
        if console.panel("map", data):
            return
        here = self.world.places[data["here"]]
        console.note(f"You are {'on the road, last in' if data.get('on_road') else 'in'} {here.name} ({self.world.regions[here.region].name if here.region in self.world.regions else here.region}).")
        for n in sorted(data["nodes"], key=lambda n: n["away"] == "", reverse=True):
            if n["state"] != "here":
                console.note(f"  {n['name']}{'' if n['state'] == 'visited' else ' (heard of)'} - {n['away']} away")

    def where_name(self, place_id: str) -> str:
        p = self.world.places.get(place_id)
        r = self.world.roads.get(place_id) if p is None else None             # (f540) a road a situation lies on, by its name
        return p.name if p else r.name if r else "somewhere on the road"

    def people_elsewhere(self) -> list:
        """Everyone the player has met who is not here: from the index, not the records (storage.campaign.NPCRow)."""
        from engine import retrieval
        return retrieval.met_elsewhere(self.store, [n.id for n in self.present])

    @staticmethod
    def watch_subjects(hunt):
        return tuple(sorted(f.get("identity", {}).get("story_id", "") for f in hunt.get("foes", ())))

    def last_talked(self) -> str | None:
        """(f1055) Back in a room, a line that names nobody is for the one there the acting character last talked with; None when they have
        talked with nobody there."""
        from engine import entities
        beside = {e.links.get("npc", "") for e in entities.walking(self.store)}
        talked = {n.id: regard.of(n, self.acting).last_talk_at for n in self.present if n.id not in beside}
        latest = max(talked, key=talked.get, default=None)
        return latest if talked.get(latest, -1) >= 0 else None

    def interpret(self, text: str, hint: str = "", *, inputs=None) -> list[ActionIntent]:
        """What the player typed, read into actions. The interpreter is shown only what the words could be about (engine/candidates.py):
        this town and its ways out plus any place named or close in meaning, the people met who are named, and a catalogue (wares, the
        pack, abilities...) only when the words are about that kind of thing."""
        from engine import candidates as cand
        me = self.player_of(self.acting)
        here = me.location
        parts = features.offered(self, here)
        places = features.candidates(self, parts) + cand.places(self.world, here, text, ways=self.ways_shown(text))     # (f881, f992)
        spot, permissions = features.reader_position(self, self.acting, parts)
        from engine import truth
        _sc = truth.scene_of(self)
        people = [(p.id, p.label, f"{p.role}. {p.plain} {p.doing}" + (f" {p.note}" if p.note else "")) for p in _sc.present_people() if p.kind == "npc"]
        away_rows = self.people_elsewhere()
        away_rows = away_rows + self.town_people_named(text, {n.id for n in away_rows} | {n.id for n in self.present})   # (f342)
        shown_away = cand.people_elsewhere(away_rows, text)
        left = next((n for n in away_rows if n.id == self.last_spoken and n.location == self.player.location and n.away_until > self.minutes), None)
        if left is not None and all(n.id != left.id for n in shown_away):
            shown_away.append(left)                       # the one who just walked off is always listed: "wait for them" must resolve
        elsewhere = [(n.id, f"{n.label(self.acting)} ({n.role.replace('_', ' ')})",
                      "just walked away from here and can't be spoken to for a short while"
                      if n.location == self.player.location and n.away_until > self.minutes else self.where_name(n.location))
                     for n in shown_away]
        last = self.last_spoken if left or any(n.id == self.last_spoken for n in self.present) else None
        hl = getattr(self, "_hire_last", None)
        if last is None and hl and hl[1] == self.store.meta.turn - 1:     # (f708) a reply that falls through still finds the hire who spoke
            last = next((p.id for p in _sc.present_people() if p.kind == "hire" and p.name == hl[0]), None)
        last = last or (None if hl else self.last_talked())
        people = people + [(p.id, f"{p.label} ({p.note})", f"{p.desc} {p.doing}.") for p in _sc.present_people() if p.kind in ("hire", "companion")]
        people = people + [(p.id, p.label, p.desc) for p in _sc.present_people() if p.kind in ("wildlife", "fallen")]
        short = cand.I["always_if_short"]
        wares_all = [f"{w.id}: {w.name} - {money.words(self.quote_ware(n, w).price)} (sold by {n.label(self.acting)}, id {n.id})"   # (f333) the id alone first: the model copies
                     for n in self.present for w in self.wares_of(n)] \
            + [f"{i.name}: {i.rarity}, level {i.item_level} - {money.words(p)} (stock of {n.label(self.acting)}, id {n.id})" for n, i, p in self.stock_here()]
        from engine import loadout
        abilities_all = [f"{a.id}: {a.name} ({a.field_use or a.effect.value}{', in a fight' if a.context.value == 'combat' else ''})"
                         for a in loadout.prepared(self.player.character)]
        pack_all = [inv.label(i) for i in self.pack]
        recipes_all = [inv.GOODS[next(iter(r.makes))].name for r in inv.RECIPES.values()]
        buyers_all = [f"{n.id} ({n.label(self.acting)}) buys {', '.join(self.world.roles[n.role].buys)}" for n in self.present if self.world.roles[n.role].buys]
        stash_all = [inv.label(i) for i in self.player.stash] if self.can_store() else None
        shown = {"wares": cand.catalogue(text, "wares", wares_all, short), "abilities": cand.catalogue(text, "abilities", abilities_all, short),
                 "pack": cand.catalogue(text, "pack", pack_all, short), "recipes": cand.catalogue(text, "recipes", recipes_all, short),
                 "buyers": cand.catalogue(text, "buyers", buyers_all, short),
                 "stash": cand.catalogue(text, "stash", stash_all, short) if stash_all is not None else None}
        left_out = [k for k, full in (("wares", wares_all), ("abilities", abilities_all), ("pack", pack_all), ("recipes", recipes_all),
                                      ("buyers", buyers_all), ("stash", stash_all or [])) if full and not shown[k]]
        quarry_labels = self.offer_quarry(text, shown["abilities"], cand.I["most_people"])
        self.offer_invitations(shown["abilities"])
        door_hint, door_ids = self.offer_crossings(places, shown["abilities"])
        from engine import mapview as _mv
        here_top = _mv.top_of(self.world, self.player.location)
        shown_places = []
        for pid, name in places:                                      # (f333) the kind of place, and whose town when it is not this one
            if pid not in self.world.places:                          # (f394) a part of this place: already said as one
                shown_places.append((pid, name))
                continue
            p_ = self.world.places[pid]
            top_ = _mv.top_of(self.world, pid)
            tag = p_.type if p_.type not in ("town", "city", "village") else ""
            if top_ != here_top and top_ != pid and top_ in self.world.places:
                tag = (tag + ", " if tag else "") + f"in {self.world.places[top_].name}"
            shown_places.append((pid, f"{name} ({tag})" if tag else name))
        history = self.store.recent_inputs(self.acting, self.input_count[0] if self.input_count else None, decisions=True)
        arguments = (self.time_label(), self.place.name, shown_places, people, elsewhere,
                     self.partner.id if self.partner else None, last, text, shown["wares"], shown["abilities"], shown["pack"],
                     [inv.label(i) for i in self.ground_here()] + self.lying_here(), shown["stash"] if stash_all is not None else None,
                     shown["buyers"], shown["recipes"], [k.name for k in self.player.character.key_items],
                     markup.describe(text) if markup.has_markup(text) else "")
        offers = self.board_data() if self.clerk_here() else {}
        board = [f"{b['n']}. [{b['letter']}] {b['title']}" for key in ("postings", "requests") for b in offers.get(key, ())]
        trail = self.fresh_trail()
        visible = self.wildlife[0].name if self.wildlife else ""
        lost = next((row["species"] for row in reversed(ledger.last()) if row.get("quarry_stage") in ("lost", "lost_tracks")
                     and row.get("of") == self.acting and row.get("place") == here), "")
        sign = self.world.bestiary[trail["creature"]].name if trail and not visible else ""
        species = visible or sign or lost
        contracts = [f"[{q['letter']}] {q['title']}" for q in self.player_of(self.acting).quests]
        extra = self.site_reading(self.acting)
        from scenes import shared_road
        if shared_road.active(self):
            from engine import shared_support
            from scenes import support_actions
            if support_site := shared_support.site_at(self.store, here):
                extra += support_actions.instructions(support_site)
        if any(self.acting in n.known_givers or self.acting in n.possession_givers.values()
               for n in self.present if not n.gone):
            extra += "\nFor talk about returning a possession, including a reported or conditional return, copy the item as named."
        schema = EncounterPlan if species else ActionPlan
        interpreter_system = wp.interpret_system(encounter=bool(species))     # (f886) chosen by forage_seek_told at request time
        from engine import observation_answers
        answer_questions = observation_answers.mode() in ("engine", "composed")
        if answer_questions:
            from llm import observation_reading
            schema = observation_reading.ObservedEncounterPlan if species else observation_reading.ObservedActionPlan
            interpreter_system += observation_reading.DIRECTIONS
        if door_hint:
            extra += "\n" + door_hint
        from scenes import investigation
        observations = investigation.sources(self, self.acting, shown_away)
        if observations:
            extra += investigation.instructions(observations)
            schema = investigation.contract(schema, observations)
        from engine import road_rescue
        from scenes import road_reading
        road_option = road_rescue.option(self, self.acting)
        if road_option and not road_option["helped"]:
            extra += road_reading.instructions(road_option, road_rescue.holder_label(self, self.acting, road_option))
            schema = road_reading.contract(schema)
        from engine import interpreter_context
        from scenes import inference_trial

        def parse(recent, note, contract, instruction=""):
            req = wp.interpret_request(*arguments, hint=note, board=board, contracts=contracts, left_out=left_out,
                                       encounter=visible, trail=sign, lost=lost, recent=recent, spot=spot, permissions=permissions) + extra + instruction
            self.last_interpret = {"chars": len(interpreter_system) + len(req), "places": len(places), "people_away": len(elsewhere),
                                   "of_places": len(self.world.places) - 1, "of_people_away": len(away_rows), "left_out": left_out}
            log = {"hint": note, "place": here, "place_name": self.place.name, "roles": {p.id: p.role for p in _sc.present_people() if p.kind == "npc"},
                   "partner": self.partner.id if self.partner else "", "last_spoken": last or "", "places": [pid for pid, _ in places],
                   "people": [p[0] for p in people], "elsewhere": [e[0] for e in elsewhere],
                   "shown": {k: v for k, v in shown.items() if v}, "left_out": left_out, "chars": self.last_interpret["chars"],
                   "request": req, "plan": []}
            actor.turn_of(self).add("interpret_calls", log)
            try:
                trial = inference_trial.current(self, text)
                read_plan = trial.primary if trial else generate
                result = read_plan("interpret_action", interpreter_system, req, contract, temperature=0.2,
                                  max_tokens=cand.I["plan_answer_tokens"], validation_context={"player_line": text})
            except LLMError as error:
                log["failed"] = str(error)
                raise
            log["plan"] = [a.model_dump(exclude_defaults=True) for a in result.actions]
            if result.dropped:
                log["dropped"] = [a.model_dump(exclude_defaults=True) for a in result.dropped]
            if observations:
                log["evidence"] = [r.model_dump() for r in result.evidence]
            return result, log

        def mechanical_plan(reading):
            # (c172) Corroborate and execute the same actions so a verified duration or count stays on its step.
            source = reading.kept_input or (" - ".join(inputs) if inputs else text)
            if answer_questions:
                authorized = observation_reading.authorized_steps(reading, source, inputs=None if reading.kept_input else inputs, quarry=visible)
                reading = reading.model_copy(update={"actions": authorized})
            if isinstance(reading, EncounterPlan):
                actions = self.quarry_plan(reading, species, bool(visible), source)
                reading = reading.model_copy(update={"actions": actions})
            return reading

        read, initial = parse([{k: v for k, v in turn.items() if k != "decisions"} for turn in history], hint, schema)
        mechanical_read = mechanical_plan(read)
        repeated = interpreter_context.repeats_choice(mechanical_read, history, here, text, self.minutes)
        watch = interpreter_context.last_watch(history) if answer_questions else None
        unresolved_repeat = False
        if repeated or watch or interpreter_context.copied(read, history, text):
            initial["corroboration"] = "repeated mechanical choice" if repeated or watch else "copied wording"
            initial["selected"] = False
            check, independent = parse(None, "", interpreter_context.independent_contract(schema),
                                       "\nRead only this submission. Fill repeat_clause with the entire current input verbatim ONLY if "
                                       "its sole request unconditionally instructs the character to repeat or continue their immediately "
                                       "preceding action. Leave it empty for questions, qualifications, reports, object references or "
                                       "any additional action. Interpret the current words into actions normally. In references, identify "
                                       "a slot only if a deed is requested now and the player points back to something without naming it. "
                                       "Copy those current words into words and the unresolved slot. Give the one-based step number. "
                                       "Use [] for named things or a deed the player merely mentions.")
            candidate = mechanical_read
            delegated = check.repeat_clause.strip() == text.strip()
            if watch and delegated and len(read.actions) == 1 and not read.dropped:
                subjects = self.watch_subjects(self.player_of(self.acting).hunt or {})
                step = observation_reading.repeated_watch(watch, text, subjects)
                candidate = read.model_copy(update={"actions": [step]})
            repeat = interpreter_context.repeat_of_last(candidate, history, text, check, here)
            if repeat:
                mechanical_read = candidate
            initial["selected"], independent["selected"] = repeat, not repeat
            independent["repeat_clause"] = getattr(check, "repeat_clause", "")
            if repeat and getattr(mechanical_read.actions[0], "_repeat_minutes", None):
                independent["repeat_minutes"] = mechanical_read.actions[0]._repeat_minutes
            if not repeat:
                independent["references"] = [ref.model_dump() for ref in getattr(check, "references", ())]
                bound = interpreter_context.bind_references(read, check, text, history, independent["request"])
                if bound:
                    independent["bound_references"] = bound
                read = check
                mechanical_read = mechanical_plan(read)
                # (c172) A repeat with no usable antecedent cannot spend a turn as an improvised action.
                unresolved_repeat = delegated and len(check.actions) == 1 and check.actions[0].kind == "other"
                if unresolved_repeat:
                    independent["unresolved_repeat"] = True
        self.line_text = read.kept_input
        source_line = read.kept_input or (" - ".join(inputs) if inputs else text)
        if unresolved_repeat:
            actions = []
        else:
            actions = mechanical_read.actions
            if answer_questions:
                actions = observation_reading.bind_actions(actions, self.acting, source_line, quarry=species, bestiary=self.world.bestiary)
                for step in actions:
                    if isinstance(step, observation_reading.AttentiveStep):
                        me = self.player_of(self.acting)
                        step._place = me.location
                        step._subjects = self.watch_subjects(me.hunt or {})
                        step._trail = bool(sign)
                        step._person = getattr(self.world.bestiary.get((me.hunt or {}).get("creature")), "category", "") in arcs.A["people_categories"]  # (f917)
                        duration = step.choice.duration_source
                        if duration and clock.sourced_wait(duration, duration, self.minutes) is None:
                            actions = []
                            break
        if isinstance(read, EncounterPlan):
            selected = initial if initial.get("selected", True) else independent
            selected["steps_read"] = [a.model_dump(exclude_defaults=True) for a in read.actions]
            selected["plan"] = [a.model_dump(exclude_defaults=True) for a in actions]
        if observations:
            investigation.bind(actions, read.evidence, observations, read.kept_input or text, self.acting, self.partner.id if self.partner else "")
            cited = tuple(dict.fromkeys(r.source for r in read.evidence if r.source in observations and observations[r.source].terms))
            for step in actions:
                if step.kind == "talk" and cited:
                    step._witness_cited_sources = cited
        self.dropped_steps = read.dropped_words
        if road_option and not road_option["helped"]:
            road_reading.bind(actions, self.acting, road_option, text)
        from engine import quarry
        for step in actions:
            if step.kind == "ability" and step.ability in quarry.PERKS:
                step.item = self.quarry_read_item(step, quarry_labels)
            if step.kind == "move" and step.destination in door_ids:
                step.item, step.destination = step.destination, "chalk door"
        return actions

    def end_conversation(self) -> None:
        self.partner = None
        self.__dict__.pop("_conversation_origin", None)
        self.convo = []
        self.stance = ""
        self.moves = []                 # (f724) the talk's; the decision is the line's

    def address_person(self, npc):
        from engine import public_identity
        face = public_identity.visible_ref(self.player_of(self.acting), self.acting)
        if not self.partner or self.partner.id != npc.id:
            self.end_conversation()
            self.partner = npc
            self.stance = voice_rules.roll_stance(npc, self.minutes, streams.keyed("stance", npc.id, f"{npc.id}:{self.minutes}"),
                                                  who=face)
            if self.stance:
                console.debug(f"{npc.name} is, this talk: {self.stance}")
        self.last_spoken = npc.id

    @staticmethod
    def looks_like_exploring(dest: str, text: str) -> bool:
        t = f"{dest} {text}".lower()
        return any(w in t for w in ("follow", "shortcut", "short cut", "trail", "track", "path", "explore", "find a way",
                                    "see where", "wander", "look for a way", "cut through", "hidden"))

    GENERIC_WORDS = __import__("engine.candidates", fromlist=["GENERIC"]).GENERIC     # (f420) the one list, in interpret.yaml generic_words

    BUILDING_TYPES = ("shop", "inn", "temple", "guild", "workshop", "smithy", "yard", "guardpost")
    # who works in a kind of building: in a town with no such building, "go to the smithy" means walk over to them
    ROLES_OF = {"smithy": ("smith",), "inn": ("innkeeper", "server", "cook"), "temple": ("priest", "acolyte"),
                "guild": ("guild_clerk", "guild_master", "guild_contractor"), "guardpost": ("watch_captain", "guard"),
                "shop": ("merchant", "chandler", "herbalist", "baker", "butcher", "quartermaster"),
                "workshop": ("tinker", "engineer", "enchanter"), "yard": ("caravan_master",)}

    def local_person(self, dest: str, kind: str = ""):
        """Someone here who is what the player means: a person's id, a role word ('the smith'), or whoever works in that kind of building."""
        d = dest.lower().strip().replace("the ", "", 1).replace(" ", "_")
        for n in self.present if d else ():
            if n.id == dest or n.role == d or d in n.label(self.acting).lower().replace(" ", "_"):
                return n
        for role in self.ROLES_OF.get(kind, ()):
            for n in self.present:
                if n.role == role:
                    return n
        return None

    def ask_landmark(self, m: dict) -> None:
        """(f428) A sight kept on a road, half named: asked about before a long walk, by its name, its road and how far."""
        way = self.landmark_way(m)
        self.refuse(f"Do you mean {m['title'][:1].lower() + m['title'][1:]}, on {m['road'] or 'the road'} "
                    f"({clock.walk_words(way[1]) if way else 'a way off'})? Name it, or pick it under Places.")

    def no_such_place(self, dest: str) -> str:
        """(f418) The answer to a walk somewhere the game does not know, in the world's words and with the ways that are real: 'There's
        no such place.' read as the innkeeper's answer to 'I head up to our rooms', four times a night. (Rooms, doors and the party as
        places to go come with the work on places within places.)"""
        known = self.known_places()
        near = [self.world.places[p].name for p in self.world.neighbors(self.player.location) if p in known and p in self.world.places][:4]
        words = " ".join(dest.replace("_", " ").split()) or "that"
        return (f"You look about for {words}, but nothing here goes by that name."
                + (f" From here the ways you know lead to {', '.join(near[:-1]) + ' and ' + near[-1] if len(near) > 1 else near[0]}." if near else ""))

    def walk_over(self, npc) -> None:
        self.end_conversation()
        self.last_spoken = npc.id
        console.note(f"You walk over to {npc.label(self.acting)}.")
        self.halted = False

    @staticmethod
    def names_person(text: str, row) -> bool:
        """Do the words name this person: their name, their epithet, or their trade ('the smith', 'the blacksmith', 'smithy')?"""
        said = {w for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) >= 4}
        role = row.role.replace("_", " ")
        theirs = {w for w in re.findall(r"[a-z]+", f"{row.name} {row.epithet or ''} {role}".lower()) if len(w) >= 4}
        return any(w == v or w.endswith(v) or (w.startswith(v) and len(w) - len(v) <= 2) or (v.endswith(w) and len(w) >= 5)
                   for w in said for v in theirs) or row.id in (text or "").lower().split()             # blacksmith, smithy, smiths

    def town_people_named(self, text: str, exclude: set) -> list:
        """(f342) People of this town, wherever in it they work, whom the words name - met or not. The smith of Parth works in the
        streets, not in the square; a player who saw her at the gate and asks for 'the smith' from the square means her."""
        from engine import mapview, retrieval
        top = mapview.top_of(self.world, self.player.location)
        if not top or self.world.places[top].danger:
            return []
        rows = retrieval.people_in_town(self.store, self.world, top)
        return [r for r in rows if r.id not in exclude and r.location != self.player.location and self.names_person(text, r)]

    def town_person(self, dest: str = "", kind: str = ""):
        """(f342) Someone of this town, not here, who is what the player means: a trade word ('the smith'), or whoever works in that
        kind of building ('the smithy' in a town that has a smith but no smithy). The nearest first."""
        from engine import mapview, retrieval
        top = mapview.top_of(self.world, self.player.location)
        if not top or self.world.places[top].danger:
            return None
        here = {n.id for n in self.present}
        rows = [r for r in retrieval.people_in_town(self.store, self.world, top) if r.id not in here and r.location != self.player.location]
        wanted = [r for r in rows if dest and self.names_person(dest, r)] or [r for r in rows if kind and r.role in self.ROLES_OF.get(kind, ())]
        if not wanted:
            return None
        def walk(r):
            found = self.world.path(self.player.location, r.location)
            return found[1] if found else 10 ** 9
        return min(wanted, key=walk)

    def go_to_person(self, row, text: str) -> None:
        """(f342) Walk to where someone of this town is (their work, or their routine place at this hour, f352) and over to them; when they
        are not about at this hour, say so, and where they usually are."""
        from engine import routines
        dest = routines.where_now(self.world, self.store.meta.seed, row, self.minutes, self.streets_now()[1])
        if dest != self.player.location:
            self.travel_route(dest, text)
            if self.halted:
                return
        npc = next((n for n in self.present if n.id == row.id), None)
        if npc:
            self.walk_over(npc)
        else:
            usual = routines.usual_line(self.world, self.store.meta.seed, row)
            self.refuse(f"{row.label(self.acting)} works here, but is not about at this hour." + (f" You might find them {usual}." if usual else ""))

    def names_far_place(self, dest: str, text: str) -> bool:
        """Do the player's own words name this place (or its town)? A bare noun like 'the smithy' does not."""
        from engine import mapview
        w = self.world
        said = set(re.findall(r"[a-z]+", text.lower()))
        target = w.places[dest]
        town = w.places.get(mapview.top_of(w, dest))
        words = {t for t in re.findall(r"[a-z]+", f"{target.name} {town.name if town else ''}".lower()) if len(t) > 3 and t not in self.GENERIC_WORDS}
        return bool(words & said)

    def nearest_alike(self, dest: str, text: str) -> str:
        """A bare "the guildhall" means the nearest one. The place the interpreter picked stands if it is in this town (f988) or the
        player's words name it (its own name or its town); otherwise the nearest place of the same kind, in this town first, is used."""
        from engine import mapview
        w = self.world
        target = w.places[dest]
        if not text.strip():                                    # a pane button names its place exactly
            return dest
        said = set(re.findall(r"[a-z]+", text.lower()))
        own = {t for t in re.findall(r"[a-z]+", target.name.lower()) if len(t) > 3 and t not in self.GENERIC_WORDS}
        if target.type not in self.BUILDING_TYPES:
            return dest
        town = w.places.get(mapview.top_of(w, dest))
        own |= {t for t in re.findall(r"[a-z]+", town.name.lower()) if town and len(t) > 3 and t not in self.GENERIC_WORDS}
        if own & said or dest == self.player.location:
            return dest
        here_top = mapview.top_of(w, self.player.location)
        if mapview.top_of(w, dest) == here_top:                 # (f988) curios, herbs and stores are all "shop": a pick here stands
            return dest
        best, cost = dest, None
        for pid, pl in w.places.items():
            if pl.type != target.type or pid == self.player.location:
                continue
            found = w.path(self.player.location, pid)
            if not found:
                continue
            walk = found[1] - (1 if mapview.top_of(w, pid) == here_top else 0) * 100000    # this town's own place beats anything on the road
            if cost is None or walk < cost:
                best, cost = pid, walk
        if best != dest:
            console.debug(f"'{target.name}' read as the nearest {target.type}: {w.places[best].name}")
        return best

    def on_move(self, intent: ActionIntent, text: str) -> None:
        dest = intent.destination.strip()
        if dest.casefold() in ("chalk door", "the chalk door"):
            self.cross_chalk_door(self.acting, intent.item,
                                  (intent.target or "").removeprefix("hire:").removeprefix("companion:"), intent.seek)
            return
        here_names = {self.player.location, self.place.name.lower(), self.place.name.lower().replace("the ", "")}
        if dest in self.world.places and dest == self.player.location or dest.lower() in here_names:
            console.debug("move within the current place - nothing to travel")
            return
        if dest not in self.world.places:
            on_trail = self.fresh_trail() and self.toward_trail(dest, text)
            if on_trail:
                self._following = True
            try:
                if self.part_move(dest, text, before_others=True):                     # (f394) a part of this place, or further in
                    if on_trail and not self.halted:
                        intent.seek = ""
                        self.on_search(intent, text)
                    return
            finally:
                self.__dict__.pop("_following", None)
        if dest.startswith("feature:"):                                   # (f812) a road's or a dungeon's only: elsewhere part_move answered it
            dest = dest.split(":")[-1].replace("_", " ")
        if dest not in self.world.places:
            person = self.local_person(dest)
            if person:
                self.walk_over(person)
                return
            row = self.town_person(dest)                                # (f342) 'the smith', who works across town
            if row:
                self.go_to_person(row, text)
                return
            if self.leave_named_way(dest, text):                        # (f880) a way out of here: left by it, never a walk in town
                return
            if not any(dest.lower() in pl.name.lower() or dest == pl.id for pl in self.world.places.values()):
                if not features.grows_here(self.place) and self.part_move(dest, text):  # (f812) where nothing grows, a known part's name before any search
                    return
                if self.fresh_trail() and self.toward_trail(dest, text):                 # (f381) going where the signs led
                    self._following = True
                    intent.seek = ""
                    self.on_search(intent, text)
                    return
                named = self.landmark_named(f"{dest} {text}")                           # (f702, f709) back to a sight kept on a road, by what was seen
                if named is not None and named[1]:
                    self.go_landmark(named[0], text)
                    return
                titled = self.landmark_named(f"{dest} {text}", seen=False)
                if titled is not None:                                                  # half named by its title: a long walk is asked first (f428)
                    self.ask_landmark(titled[0])
                    return
                if self.part_move(dest, text, adopt=True):                              # (f394) a part a place like this would have
                    return
                if self.part_of_here(dest):                                             # (f381) a spot inside this place
                    self.within_place(dest, text)
                    return
                if self.place.danger or self.place.type in ("hut", "camp", "grove", "spring", "shrine", "ford", "cabin", "cave",
                                                            "ruin", "hollow", "overlook") or self.looks_like_exploring(dest, text):
                    intent.seek = intent.seek or dest
                    self.on_explore(intent, text)
                    return
                if named is not None:                                                   # (f709) half named by what was seen: asked, once nothing here fits
                    self.ask_landmark(named[0])
                    return
                console.debug(f"'{dest}' is not a place - stopping the action chain")
                self.refuse(self.no_such_place(dest))
                return
        if dest in self.world.places:
            from engine import mapview
            dest = self.nearest_alike(dest, text)
            far = mapview.top_of(self.world, dest) != mapview.top_of(self.world, self.player.location)
            if far and text.strip() and self.world.places[dest].type in self.BUILDING_TYPES and not self.names_far_place(dest, text):
                here_town = self.world.places[mapview.top_of(self.world, self.player.location)].name
                person = self.local_person("", self.world.places[dest].type)
                if person:                                         # this town has no such building, but it has the person who would work in one
                    self.walk_over(person)
                    return
                row = self.town_person(dest, self.world.places[dest].type)      # (f342) ...or has them somewhere else in town
                if row:
                    self.go_to_person(row, text)
                    return
                tgt = self.world.places[dest]
                found = self.world.path(self.player.location, dest)
                away = f", {clock.describe_duration(found[1])} away" if found else ""
                self.refuse(f"There is no {tgt.type} in {here_town}. The nearest is {tgt.name} in "
                             f"{self.world.places[mapview.top_of(self.world, dest)].name}{away}. Name it if you want to head there.")
                return
            if self.far_unnamed(dest, text):
                return
        self.travel_route(dest, text)

    def far_unnamed(self, dest: str, text: str) -> bool:
        """(f428, the owner's review Q17) A far place the player's words do not name is never walked to on a guess: "For major cities
        they need to say it exactly but for places off a road or locations it can ask." A city or town not named is no move, and the
        ways from here are said; any other far place is asked about. The f425 night: "along the shoreline" walked a party 85 hours to
        the drowned shore, "along the ridge" toward Windbreak Ridge, "toward the stone steps" to another crypt, "the exit" to the next
        town - three of four runs, two deaths. True when it answered instead of walking."""
        I = __import__("engine.candidates", fromlist=["I"]).I
        if not text.strip() or dest == getattr(self, "_asked_place", ""):
            return False
        road = self.player.road or {}
        if dest in (road.get("bound"), road.get("resume")) or (road.get("id") == self.player.location
                                                               and dest in self.world.places[road["id"]].connects):
            return False                                    # walking on from a stop: the way the journey was going
        found = self.world.path(self.player.location, dest)
        if not found or found[1] <= I["far_walk_minutes"] or self.names_place(dest, text):
            return False
        tgt = self.world.places[dest]
        away = clock.describe_duration(found[1])
        if tgt.type in I["say_exactly_types"]:
            self.refuse(f"Where to? {tgt.name} is {away} from here: name it to set out for it.")
            return True
        self.ask_back("far_place", text, f"the words do not name a place; the nearest that might be meant is {tgt.name}, {away} away",
                      place=dest)
        return True

    def names_place(self, dest: str, text: str) -> bool:
        """(f428) Do the player's words name this place by a word of its own: not a word for what kind of place it is ('the shore', 'the
        ridge', 'the crypt'), which names any of them."""
        from engine import mapview
        I = __import__("engine.candidates", fromlist=["I"]).I
        w = self.world
        said = set(re.findall(r"[a-z]+", text.lower()))
        top = w.places.get(mapview.top_of(w, dest))
        common = set(self.GENERIC_WORDS) | set(I["landform_words"])
        names = [w.places[dest].name] + ([top.name] if top is not None and top.id != dest else [])
        own = {t for n in names for t in re.findall(r"[a-z]+", n.lower()) if len(t) > 3 and t not in common}
        if not own:                                         # a name made only of common words names itself whole
            own = {t for n in names for t in re.findall(r"[a-z]+", n.lower()) if len(t) > 3}
        return bool(own & said)

    def travel_route(self, dest: str, text: str, already: int = 0, events: int = 0, goal: str = "") -> None:
        """Walk the quickest way to dest. `already` is time already spent on the way (a fork's shared stretch), taken off the walk.
        `goal` (f734): where the walk is bound when dest is a stop made for it (a kept sight's), named by a stop made on the way."""
        found = self.world.path(self.player.location, dest) if dest in self.world.places else None
        if not found:
            self.refuse("You don't know a way there from here.")
            self.show_exits()
            return
        route, walk = found
        barrier = self.shut_on(route)                                           # (f541) a road a situation has shut, on the way
        if barrier:
            B = roads.R["barrier"]
            r_ = self.world.roads[barrier[1]]
            say = {"road": r_.name[:1].upper() + r_.name[1:], "why": barrier[2].rstrip("."), "dest": self.world.places[dest].name}
            if (self.here_stop() or {}).get("barrier") == barrier[1] and not self.met_closure(barrier[1]):
                self.meet_closure(barrier[1])                                    # (f541's review) met where they stand: never a barrier further on
            if self.has("wayfinder") is not None:
                console.note(B["wayfinder"].format(**say))
                barrier = None
            elif self.met_closure(barrier[1]):                                   # met already: the long way round, or not at all
                around = self.route_round(self.player.location, dest)
                if around is None:
                    self.refuse(B["refused"].format(**say))
                    return
                if around[1] > B["ask_ratio"] * max(1, walk) and not re.search(roads.R["hazard"]["around_words"], (text or "").lower()):
                    self.refuse(B["ask"].format(**say, time=clock.walk_words(around[1])))     # (f541's review) a long detour is asked for
                    return
                console.note(B["around"].format(**say))
                (route, walk), barrier, already = around, None, 0       # the walk out to a fork is not part of the way round
        passage = None
        from scenes import shared_road
        enrolled = shared_road.active(self)
        if enrolled:
            passage = shared_road.encounter(self, route)
            if passage and barrier:
                segment = roads.edges(self.world, route, walk)
                before = sum(m for _, _, m in segment[:passage.index]) + segment[passage.index][2] * passage.fraction
                if self.barrier_minutes(segment, barrier) <= before:
                    passage = None
            if passage and not passage.assessment.admitted:
                route, walk = shared_road.approach(self, route, passage)
                barrier = None
                if len(route) == 1:
                    shared_road.acknowledge(self, passage)
                    return
                goal = goal or dest
        free = pulse.way_out(self.world, self.player.location)                 # (f390) a closure never shuts in whoever is already there
        near = self.near_end(self.here_stop()) if self.here_stop() else ""
        if near:
            free |= pulse.way_out(self.world, near)                             # (f541's review) nor on a road whose barrier is ahead of them
        passed = [p for p in route[1:] if p in free and pulse.closed_reason(self.store, p, self.minutes)]
        blocked = next(((p, pulse.closed_reason(self.store, p, self.minutes)) for p in route[1:]
                        if p not in free and pulse.closed_reason(self.store, p, self.minutes)), None)
        if blocked and self.has("wayfinder") is not None:
            console.note(f"The way through {self.world.places[blocked[0]].name} is closed ({blocked[1]}), "
                         "but you know a way around.")
            blocked = None
        if blocked:
            left = pulse.closed_until(self.store, blocked[0], self.minutes) - self.minutes
            days, hours = round(left / 1440), max(1, round(left / 60))
            when = (" Nobody can say when it will open again." if not 0 < left <= 30 * 1440 else
                    f" It should open again in about {days} day{'s' if days != 1 else ''}." if days else
                    f" It should open again in about {hours} hour{'s' if hours != 1 else ''}.")
            self.refuse(f"The way through {self.world.places[blocked[0]].name} is closed: {blocked[1].rstrip('.')}.{when}")
            return
        if passed:
            console.note(f"The way through {self.world.places[passed[0]].name} is closed to anyone going in, but you are already "
                         "here, and nothing stops you leaving.")
        if self.mentor_troll_comes("leaving"):
            return
        if any(i.legendary_effect == "lightfoot" for i in self.player.character.equipment.values()):
            walk = max(1, round(walk * (1 - items.LEGENDARY["lightfoot"].value / 100)))
        if self.has("trailblazer"):
            walk = max(1, round(walk * (1 - self.has("trailblazer") / 100)))
        walk = self.travel_minutes(route, walk)
        mount = self.mount_info()
        if mount and walk >= 20:
            walk = max(1, round(walk * (1 - mount["speed"])))
            console.note(f"You ride {mount['name']}.")
        walk = max(1, walk - already)
        if barrier:                                                             # (f541's review) haste spent on the walk to the barrier
            upto = self.barrier_minutes(roads.edges(self.world, route, walk), barrier)
            hasted, fatigue_factor = self.take_haste(upto)
            walk = max(1, round(walk * hasted / upto)) if hasted != upto else walk
        else:
            walk, fatigue_factor = self.take_haste(walk)
        fatigue_factor *= self.take_swift(walk)
        if not enrolled:
            self.travel_fatigue(self.barrier_minutes(roads.edges(self.world, route, walk), barrier) if barrier else walk, fatigue_factor)
        self.leaving_stop(route, text)                      # (f427) the hazard ahead got past, and anyone in need walked past, seen
        self.see_off()                                      # (f1058) the hours spent here are asked of while they still stand here
        self.end_conversation()
        self.last_spoken = None
        console.debug(f"walking {walk} minutes: {' -> '.join(route)}" + (f" (to the barrier on {barrier[1]})" if barrier else ""))
        self.run_journey(route, walk, text, events, barrier=barrier, goal=goal,
                         fatigue_factor=fatigue_factor if enrolled else None, passage=passage)

    def looked_for_signs(self, intent: ActionIntent) -> str:
        """(f1114) What a look searches for, in the word a search is given: the quarry of a hunt held for this place, when it is that one's signs that are
        looked for and none is in sight or on a trail; "" for any other look."""
        quarry = "" if intent.kind != "look" or self.wildlife or self.fresh_trail() else encounters.hunted_here(self.world, self.player_of(self.acting))
        if not quarry or not encounters.signs_of(self.world, getattr(intent, "looks_for", "") or intent.seek, quarry):      # looks_for: f1052's slot, once it is here
            return ""
        from engine import notes
        return notes.quarry_word(self.world, quarry)

    def on_look(self, intent: ActionIntent, text: str) -> None:
        from engine import matters
        from engine import arrival_people, markers, stay
        text = getattr(intent, "_placement_sight", "") or text
        if markers.show_inspection(self, self.acting, text, intent):
            return
        if intent.seek and matters.try_find(self, text):          # (f317) looking for something, where a matter's find path points
            return
        self._looking = True                                                     # (f380) a look sees the whole room, an arrival or not
        room = (" The player has rented a small room upstairs here; if their words take them to it, describe the "
                "room - simple, private, theirs for the night. " if self.has_room() else "")
        within = f"is {stay.inside(self)} and " if stay.inside(self) else ""       # (f995)
        self.narrate(arrival_people.for_look(self, self.acting,
            room + f"The player {within}looks closely, focusing on what their words ask about. Answer that directly first, from what "
            "can actually be seen: if they ask about the people, describe their peoples, looks and manner. Mention only "
                "the people relevant to what they are looking at."), text)
        self.show_exits()

    def said_aloud(self, intent, text: str) -> str:
        """(f825) The words said aloud in this step (markup.spoken, decided once), "" when none, kept on the step's operation for what
        the talk writes after it (engine/operation.py wordless)."""
        from engine import operation
        return operation.spoke(self.words_said(intent, text))

    def words_said(self, intent, text: str) -> str:
        """(f915) markup.spoken for the step being done (rest_of_plan): a quoted span another step of the line says is that step's."""
        return markup.spoken(intent, text, [getattr(s, "speech", "") or "" for s in self.rest_of_plan()])

    def forced_talk(self, intent, text: str) -> None:
        """(f824) A talk that lays hands on someone is a deed: the act rules it and the law judges it from what the ruling did, before
        anyone answers; the words said, if any, are answered after, only when the deed was done (a partial is done, roughly: its telling
        lets them speak, a failure's does not) and did not halt the line, and the person is still here."""
        from engine import act, operation
        said = self.words_said(intent, text)
        here = any(n.id == intent.target for n in self.present)
        degree = act.act(self, self.acting, intent.summary or text, text, giver=self.acting)
        fought = self.after_force(intent, text)
        if not said or degree not in ("strong success", "success", "partial") or fought or self.halted or not operation.stood():
            return
        if here and not any(n.id == intent.target for n in self.present):
            return
        self.on_talk(intent.model_copy(update={"force": False, "speech": said}), text, did=said)   # (f824) the frame told the words, not the deed again

    def bind_arrival_listener(self, actor_id: str, intent, text: str) -> bool:
        """(c103) Bind speech after a move before it can start another walk or hand anything in."""
        origin = getattr(intent, "_read_at", "")
        if origin is None:
            return True
        location = self.player_of(actor_id).location
        if not origin or origin == location:
            return False
        from engine import addressing
        here = self.addressees_here(actor_id)
        forms = dict(here)
        people = {n.id: n for n in self.residents + self.present}
        if intent.target not in people and self.store.npc_exists(intent.target):
            people[intent.target] = self.store.load_npc(intent.target)
        for npc in people.values():
            role = npc.role.replace("_", " ")
            forms[npc.id] = [*here.get(npc.id, ()), f"the {role}", f"the {role.split()[-1]}", npc.label(actor_id)]
            if regard.of(npc, actor_id).name_known:
                forms[npc.id].append(npc.name.partition(" ")[0])
        # (c103) A request for an absent trade still names a listener, even when someone else is at the desk.
        registered = {word for names in forms.values() for word in names}
        role_names = {f"the {role.replace('_', ' ')}" for role in self.world.roles}
        role_names.update(f"the {role.split('_')[-1]}" for role in self.world.roles)
        forms[""] = sorted(role_names - registered)
        called = {pid for a in addressing.addressed(text, forms) for pid in a.who if pid in forms}
        if called:
            choices = called.intersection(here) or called
            target = next(iter(choices)) if len(choices) == 1 else ""
        elif intent.target in here:
            target = intent.target
        elif len(self.present) == 1:
            target = self.present[0].id
        else:
            roles = self.ROLES_OF.get(self.world.places[location].type, ())
            hosts = [n.id for n in self.present if roles and n.role == roles[0]]
            target = hosts[0] if len(hosts) == 1 else ""
        intent._named = target if called or target == intent.target else ""
        intent.target = target
        intent._read_at = None
        return True

    def establish_talk(self, npc, face, opening):
        """Apply the native first meeting or continuing company for the face this resident sees."""
        if opening:                                          # (f480) seeded from this character's standing: their name, their deeds
            regard.step(npc, face, self.opening_trust(npc), cause="first meeting", minute=self.minutes)
            if regard.of(npc, face).met_by_remark:
                regard.own(npc, face).met_by_remark = False
        else:
            self.easy_company(npc)
        if opening and self.has("oathbound") and set(self.world.roles[npc.role].knowledge_groups) & {"guards", "temple"}:
            regard.step(npc, face, round(self.has("oathbound")), cause="oathbound", minute=self.minutes)
        if opening and self.has("trusted_face"):
            regard.step(npc, face, round(self.has("trusted_face")), cause="trusted face", minute=self.minutes)
            console.debug(f"trusted face: {npc.name} starts at trust {regard.of(npc, face).trust}")

    def on_talk(self, intent: ActionIntent, text: str, did: str | None = None, answer_only: bool = False, *, shared=False) -> None:
        """(f847) answer_only (a person standing by in a fight): they answer, and nothing changes hands: no work handed in, no key
        item given, no secret given up (whose telling pays and moves the arc)."""
        from llm.observation_reading import unaddressed
        if voice := unaddressed(intent, self.acting):
            from engine import operation
            operation.spoke(voice.words)
            ledger.add("happened", of=self.acting, utterance=voice.words, recipient=voice.audience,
                       delivery=voice.delivery, speech_form=voice.form, occurrence=intent._speech_start)
            if voice.form == "direct":
                shown = voice_rules.V["observation_speech"][voice.audience][voice.delivery].format(words=voice.words)
                console.narrate(shown)
                self.remember_narration(shown)
            else:
                console.note(voice.source)
            self._wrote_turn = True
            return
        from engine import law
        private = getattr(intent, "_private_delivery", None)
        if private:
            from scenes import investigation
            if not investigation.private_here(self, self.acting, private):
                from engine import operation
                operation.not_done("the addressed listener is no longer available")
                return
            if private.audience:
                from dataclasses import replace
                for listener, recipient in ((private.listener, private.recipient), *private.audience):
                    addressed = intent.model_copy(update={"target": listener})
                    addressed._private_delivery = replace(private, listener=listener, recipient=recipient, audience=())
                    self.on_talk(addressed, private.source, did=did, shared=True)
                self.__dict__.pop("_conversation_origin", None)  # (c162) The shared audience is no single person's antecedent.
                return
            intent.target, intent.speech, text = private.listener, private.speech, private.source
        answer_only = answer_only or bool(private) or getattr(intent, "_market_question", False)
        if intent.target.startswith("fallen:"):
            from engine import mercy
            if intent.target[7:] in mercy.here(self, self.acting):
                self.refuse("They are unconscious and cannot answer.")
            else:
                self.refuse("There is no unconscious creature here by that name.")
            return
        arrived = False if private else self.bind_arrival_listener(self.acting, intent, text)
        if intent.kind == "talk" and getattr(intent, "force", False) and law.assault_needs_effect() and (
                not arrived or any(n.id == intent._named for n in self.present)):
            self.forced_talk(intent, text)                 # (f824) the deed ruled first; no conversation for a line that said nothing
            return
        said = self.said_aloud(intent, text)
        words = said or text                               # (f824) what they are asked to answer: the line when nothing was said
        hire = self.hire_by_id(intent.target)
        if hire:                                           # (f840) the hire the reader names
            if private:
                self.hire_talk(hire, words, audience=(private.listener,), recipients=(private.listener,))
            else:
                self.hire_talk(hire, words, tended=self.tend_when_asked(hire, words))    # (f911) a heal asked through the talk step is done too
            return
        target_id = intent.target if intent.target not in ("", "none", "null") else ""
        if target_id and not any(n.id == target_id for n in self.present) and not self.store.npc_exists(target_id):
            console.debug(f"'{target_id}' isn't a person - choosing someone present")
            target_id = ""
        elif target_id and not any(n.id == target_id for n in self.present) and authored.in_no_place(self.store.load_npc(target_id)):
            console.debug(f"'{target_id}' is in no place - choosing someone present")
            target_id = ""                                 # (f857) a person in no place: as an unknown id
        if not arrived:
            target_id = target_id or (self.partner.id if self.partner else "") or (self.last_spoken or "")
            if not target_id and self.present:
                target_id = self.last_talked() or self.present[0].id
        npc = next((n for n in self.present if n.id == target_id), None)
        resident = next((n for n in self.residents if n.id == target_id), None)
        if not npc and resident:
            from engine import court
            if court.is_gated(self.world, resident) and not court.admitted(self, resident.location):
                self.refuse(court.absent_line(self, resident))                  # (f320) behind a door that has not opened to them
            elif resident.away_until > self.minutes:
                self.refuse(f"{resident.label(self.acting)} has stepped away. Give it a little while.")
            else:
                self.refuse(f"{resident.label(self.acting)} isn't here at this hour.")
            return
        if not npc and self.store.npc_exists(target_id):
            away = self.store.load_npc(target_id)
            if arrived or not self.in_this_town(away):
                console.note(f"{away.label(self.acting)} isn't here. You last saw them at {self.where_name(away.location)}.")
                from engine import operation
                operation.not_done("the one spoken to is not here")      # (f824) the talk did not happen
                self.failed(self.acting, intent, after={"target": away.id}, why="not here")   # (f839) never made to appear later
                return
            self.travel_route(away.location, text)                 # (f342) someone of this town: walk to where they work
            if self.halted:
                return
            npc = next((n for n in self.present if n.id == target_id), None)
            if not npc:
                self.refuse(f"{away.label(self.acting)} is not about at this hour.")
                return
        if not npc and not self.present:
            self.narrate("The player says or thinks this aloud, but no one is here to answer. Reflect the silence "
                         "of the place back at them.", text)
            return
        if not npc:
            here = ", ".join(n.label(self.acting) for n in self.present)
            self.ask_back("talk_whom", text, f"said to no one in particular; here: {here}")          # (f321) the world asks who they mean
            self.halted = True
            return
        from engine import obligations, public_identity
        acting_state = self.player_of(self.acting)
        face = public_identity.visible_ref(acting_state, self.acting)
        self.address_person(npc)
        promote(npc, self.store, self.world, self.catalog)

        speech = words
        label_before = npc.label(self.acting)
        first_time = not regard.of(npc, face).met
        opening = first_time or regard.of(npc, face).met_by_remark
        continuing = self.convo or getattr(self, "_conversation_origin", ()) == (self.acting, self.player_of(self.acting).location, npc.id)
        if not continuing:                                       # (f481) a new conversation: a request left without a yes in the last is let go
            asked = obligations.presented(self.store, "request", npc, self.acting, face)
            if asked is not None and asked.since < self.minutes:       # (the owner, 2026-11-03) a situation's request as any other:
                obligations.close(self.store, asked, "released", "no_answer", self.minutes, npc=npc)   # and not asked again (ask)
                if (asked.data.get("terms") or {}).get("part"):
                    from engine import situation_parts
                    situation_parts.decline(self.store, asked.data["terms"]["part"], self.acting)
        from engine import recognition
        back = "" if first_time or continuing else recognition.line(public_identity.conversation_view(npc, acting_state, self.acting),
                                                                     self.minutes, self.acting)
        self._back = npc.id if back else None
        self.establish_talk(npc, face, opening)
        check_note = getattr(self, "pending_check", "")
        self.pending_check = ""
        pre = self.__dict__.pop("_handed_in", None)
        if answer_only:
            handed = []
        elif pre is not None and pre[0] == npc.id:
            handed = pre[1]
        else:
            was, self.buffering = self.buffering, True                          # (f384) two jobs handed in are told in one passage
            handed = self.spoken_turn_in(npc.id, intent, text) if self.player_of(self.acting).quests else []
            self.buffering = was
        if handed:
            check_note = (check_note + " [THE GAME HAS DECIDED: the stranger has handed in " + "; ".join(handed)
                          + ". It is done, recorded and paid; you may say so in your own way, without the figures.]").strip()
        from engine import told
        untaken: dict[tuple, list[str]] = {}
        for title, *payer in () if answer_only else self.handin_untaken(intent, npc.id):
            untaken.setdefault(tuple(payer), []).append(f'"{title}"')
        for (who, here, when), titles in untaken.items():
            titles = " and ".join(titles)
            console.note(told.say("handin_other" if here else "handin_shut" if when else "handin_away", self.store.meta.turn, titles=titles, who=who, when=when))
            absent = "" if here else f", who is not here before {when}" if when else ", who is not here"
            check_note = (check_note + f" [THE GAME HAS DECIDED: nothing is handed in to you or paid by you for {titles}: the one who pays"
                          f" for that is {who}{absent}. You cannot take the work or pay for it.]").strip()
        from engine import matters, court, stakes
        matters.bind_for(self.store, self.world, npc)                    # (f317) a clue written for their role settles on them
        from engine import situation_parts
        situation_parts.ask(self, npc)                                   # (f545) what they need of their situation, asked of this character
        asks = self.talk_asks(npc, said)                                 # (f850) here, not in the request: asked in words, the door may open
        if destination := getattr(intent, "_route_question", ""):
            from scenes import local_journey
            if route := local_journey.answer_brief(self, self.acting, npc, destination):
                asks.append(route)
        if getattr(intent, "_return_mentioned", False):
            asks.append("The speaker merely mentioned returning something. Nothing changes hands. Respond to the rest "
                        "of their words in character.")
        rulings = []
        turn_account = None
        keeper_reply = None
        journal_only = False
        conversation = self.convo
        from scenes import witness_confidence
        if (private or not answer_only) and getattr(intent, "_presented_observation", None):
            from scenes import investigation
            if account := investigation.address(self, self.acting, npc, intent, said, outcomes=rulings):
                asks.append(account)
        if private or not answer_only:
            witness_confidence.unchanged(self, self.acting, npc, rulings)
            standing = [row for row in rulings if row["outcome"] == "unchanged"]
            if standing:
                asks.append(witness_confidence.standing_brief(standing))
                claimed = (getattr(intent, "_work_bargain", None)
                           or getattr(intent, "_market_question", False) or len(standing) != len(rulings))
                source = None if claimed else witness_confidence.keeper_account(
                    self, self.acting, npc, said, standing, private=private, shared=shared)
                if source:
                    turn_account, keeper_reply, last_lines, journal_only = source
                    conversation = [*conversation, *last_lines]
                    asks.append("Source for your answer to this character: " + json.dumps(turn_account, ensure_ascii=False))
        other_records = witness_confidence.other_records(self, self.acting, npc, getattr(intent, "_witness_cited_sources", ()))
        if other_records:
            asks.append("Speak from what you personally know or heard. Refer questions about another person's permission "
                        "to that person. You can offer your own suggestions or opinions.")
        from engine import arrival_people
        if focus := arrival_people.question_focus(self, npc, text, said):
            asks.append(focus)                                           # (c150) what the question points at, apart from the words said
        note_due = self.note_due(npc)
        note = []
        if note_due:
            # (c122) The player's notebook can mention private dealings the other face had with this speaker.
            old_note = regard.of(npc, self.acting).journal_note if not acting_state.public_persona or public_identity.linked(npc, self.acting) else ""
            note = [("JOURNAL NOTE DUE: write journal_note now: one plain sentence, under 28 words, that the STRANGER writes in THEIR journal "
                          "about YOU: your role, where you are found, and what they have learned of you, with you in the third person by name "
                          '("Fenella Reeve, the guild clerk in Parth; fussy about her ledgers and anxious about mistakes"). Never your own '
                          'thought about the stranger, never in your voice, never "I" or "my".'      # (f486) the rule where it is used
                          + (f" The old note was: {old_note} - bring it up to date with what has happened since." if old_note else ""))]
        secret_lines, pending_secret = ([], None) if answer_only else self.secret_lines(npc, said)      # (f825) a deal is struck in words
        if npc.id in self.player.prisoners:
            self.player.prisoners[npc.id]["asked"] = self.player.prisoners[npc.id].get("asked", 0) + 1
        talk = self.talk_request(npc, self.acting, speech, convo=conversation, stance=getattr(self, "stance", ""), asks=asks, back=back,
                                 note=note, secret=secret_lines, pending_secret=pending_secret, check_note=check_note, said=said,
                                 noted=note_due)
        view, decision = talk.view, talk.decision
        console.debug(f"truth view for {npc.name}: " + ", ".join(f"{h.split(' (')[0].lower()} {len(l)}" for h, l in view.sections()))
        from engine import reply as reply_rules
        drawn = lambda d: self.exemplars("speech", self.speech_pool(npc, getattr(self, "stance", "") or "",      # (f726) drawn once decided:
                                                                    [c.text for c in d.candidates if c.kind == "news" and c.id in d.shares]))   # the sound of news only when it is told
        a = dict(talk.args)
        page_review = None
        if rulings or other_records:
            from scenes.witness_publication import WitnessPage
            character = self.player_of(self.acting).character
            before_items = {key.name.lower() for key in character.key_items}

            def delivery(gift, intent):
                item = reply_rules.gift(gift, intent, self.story_object)
                return self.offered_key_item(self.acting, item, npc) if item and not answer_only and not keeper_reply else None

            page_review = WitnessPage(rulings, delivery, lambda proposed: self.speech_gesture(proposed, npc),
                                      heard=said, other_records=other_records, turn_account=turn_account)
            a["page_review"] = page_review
        seller_publication = None
        if inv.RULES.get("verify_purchase_authority") and not (private or keeper_reply or page_review):
            from scenes import typed_market
            seller_publication = typed_market.SellerPublication(self, npc, said)
            a["seller_publication"] = seller_publication
        a["voice"] = self.voice_for(npc, self.acting, talk, said, answer_only=answer_only, private=private, page_review=page_review,      # (f1033)
                                    seller_publication=seller_publication, decision=decision,
                                    decided=self.voice_decided(npc, said, check_note, pending_secret))
        from scenes.witness_publication import KeeperDraftsRejected
        try:
            if journal_only:
                raise KeeperDraftsRejected("The question refers to the named entry, but its source selection is uncertain.")
            reply, revealed = converse(npc, self.store, self.world, self.catalog, a.pop("convo"), a.pop("player_text"), a.pop("extra"), **a,
                                       exemplars=drawn if decision is not None else self.exemplars("speech", talk.pool))
        except KeeperDraftsRejected:
            from engine import operation
            op = operation.current()
            entry = self.store.load_entity(keeper_reply["record"]).data["readings"][self.acting]
            op.keeper_journal = self.journal_clue(entry["name"], entry["place"], features.account_line(entry))
            # (c164) Roll back the unsaid reply before showing the reader's own existing journal line.
            op.given_back = True
            raise _Void()
        if intent.kind == "talk" and reply.gives and not private and not answer_only:
            from engine import operation
            from scenes import custody_return
            op = operation.current()
            if op and (held := custody_return.prepare(self, intent, text, proposed=True)):
                # (c169) Retract the draft and its remembered claims before settling a request about a real possession.
                op.custody_instead, op.given_back = held, True
                raise _Void()
        if decision is not None:
            self.decision = decision
            self.moves = (self.moves + [decision.move])[-int(reply_rules.R["moves"]["running"]):]
            console.debug(f"{npc.name} decided: {decision.line()}")
        from engine import presence, voices
        if not private and not keeper_reply:                                       # (f485) what was said aloud reaches those standing by
            voices.heard(self, talk.town, npc.id, reply.speech)
            claimed = (getattr(reply, "learned_player_name", "") or "").strip()
            if claimed and claimed.lower() in said.lower():                       # (f825) a name given in the words said, never in a deed
                presence.overheard_name(self, npc, face, claimed)
            presence.hears_told(self, npc, life.told_in(a["voice"], reply))      # (f1107) and (f1123) again, when the one who asked had heard it before
            told = [f for f in (self.world.lore.get(r) for r in revealed if not str(r).startswith("clue:")) if f is not None]
            if told:
                presence.overheard_facts(self, npc, told)
        if reply.intent == "leave" and not has_parting(reply.speech):
            reply.intent = "small_talk"            # nobody walks off without a word: no goodbye or dismissal in the speech, no leaving
        if not keeper_reply:
            self.convo = presence.kept([*self.convo, ("Stranger", speech), (npc.name, reply.speech)])      # (f1115)
            self.player_of(self.acting).took_up = []                                                       # (f1120) said now, it may be asked again
        if keeper_reply or seller_publication or config.INVESTIGATION_EVIDENCE or config.SPOKEN_DESTINATIONS or config.SCOPED_JOURNEYS:
            self._conversation_origin = (self.acting, self.player_of(self.acting).location, npc.id)
        if note_due and reply.journal_note.strip():
            kept = self.store.load_npc(npc.id)            # (f986) the reply is saved already: only the note is added to the saved person
            for one in (npc, kept):
                seen = regard.own(one, self.acting)
                seen.journal_note = " ".join(reply.journal_note.split())[:240]
                seen.note_trust, seen.note_mem = seen.trust, kept.memory_total
            self.store.save_npc(kept)
        if reply.they_are_clear:                                             # (f1057) the word they waited on in the fight: the round is the scene's
            self.combat.fight.mentor_clear.append(self.combat.fighter_in(self.acting)[1].id)
        self.orenna_named(said)                                              # (f825) her name said aloud
        self.hear_names(reply.speech)
        if not keeper_reply:
            if reply.offers_work and (offer := self.spoken_offer(reply.offers_work, reply.speech, said)):
                self.record_work_offer(offer, npc, reply.speech)
            elif reply.offers_quest and reply.offers_quest.what.strip() and not self.request_of(npc):
                self.record_quest_offer(reply.offers_quest, npc)
            elif not obligations.presented(self.store, "work", npc, self.acting, face) and not (
                    reply.offers_quest and reply.offers_quest.what.strip()) and self.promises_pay(reply.speech):
                offer = self.inferred_offer(npc, reply.speech)
                if offer and (agreed := self.spoken_offer(offer, reply.speech, said)):
                    self.record_work_offer(agreed, npc, reply.speech)
        if not answer_only and reply_rules.gift(reply.gives, reply.intent, self.story_object) is not None:   # (f725) the one rule of what may be given
            self.receive_key_item(reply.gives, npc)
        elif reply.gives:
            console.debug(f"ignored gift '{reply.gives.name}' - not a story object, or offered for sale")
        speaker = npc.label(self.acting) if reply.told_own_name else label_before
        self.flush(text)
        if actor.prefs().dialogue and not private and not (seller_publication and seller_publication.decision):
            checked = {}
            if page_review:
                delivered = next((key.name for key in character.key_items if key.name.lower() not in before_items), None)
                checked = {"page_review": page_review, "new_item": delivered, "keeper_reply": keeper_reply}
            self.narrate_dialogue(npc, label_before, speaker, text if did is None else did, reply, first_time,   # (f824) a deed's words alone
                                  reasons=self.frame_reasons(npc, reply, revealed, check_note), **checked)     # (f347) the engine decides if there is a frame
        else:
            self.show_speech(speaker, reply, npc, keeper_reply=keeper_reply)

        if (not seller_publication and reply.speech and inv.RULES.get("verify_purchase_authority")
                and not private and not keeper_reply):
            from scenes import typed_market
            typed_market.remember_spoken_price(self, npc, said, reply.speech)

        if reply.intent == "lie" and self.has("lie_sense") is not None:
            gift = next((i for i in self.player.character.equipment.values() if "lie_sense" in (i.trait or {}).get("world", {})), None)
            console.note(f"{gift.name if gift else 'Your relic'} turns cold against your skin. {npc.label(self.acting)} just lied to you.")
        known = self.player.character.knowledge
        for fact_id in revealed:
            if fact_id not in known and not fact_id.startswith("clue:"):
                known.append(fact_id)
                console.debug(f"player learned: {fact_id}")
        for clue in matters.mark_found(self, npc, revealed):              # (f317) a clue carried by their words is found: the matter is in the journal
            console.ledger(f"Noted: {clue}")
        matters.spoke(self, npc)
        from engine import situation_parts
        situation_parts.heard(self, npc, said)                           # (f545) a clue told them, or their trust earned, may meet their terms; (f825) told in words
        self.secret_after(npc, pending_secret)
        if reply.intent == "leave" and reply.speech.rstrip().rstrip('"\'').endswith("?"):
            reply.intent = "small_talk"            # someone who has just asked a question has not walked away
        if reply.intent == "leave" and npc.role in ("guild_clerk",):
            reply.intent = "small_talk"            # the clerk stays at the desk: the guild must stay reachable
        if reply.intent == "leave" and npc.id not in self.player.prisoners:
            console.narrate(f"{cap_first(npc.label(self.acting))} lets the talk end there and steps away.")        # (f325) fiction, not a system note
            npc.away_until = self.minutes + 30
            self.store.save_npc(npc)
            self.end_conversation()
            self.refresh_present()

    def talk_asks(self, npc, said: str) -> list[str]:
        """(f850) What they want of the character and have asked, for their request: a summons they sent, the door they keep (asked
        in words, the game's answer is given here and the door opens), the audience, the job they put on the board."""
        from engine import court, matters, stakes
        return (matters.talk_lines(self, npc)
                + court.keeper_lines(self, npc, said) + court.gated_lines(self, npc)    # (f320) the door, and what is behind it; (f825) asked in words
                + stakes.talk_lines(self, npc))                                         # (f322) the job they put on the board

    def voice_for(self, npc, who: str, talk, said: str, *, answer_only, private, page_review, seller_publication, decision,
                  decided: bool = False):
        """(f1033) What this person's reply to the character `who` is written as a passage from (npc/voiced.py): who they are, what is
        in reach, and whom the town has for a need, taken while the parts are apart (`talk`, talk_request's). None for a reply that keeps today's path.
        What was asked of them, a shut secret, a motive, a clue or a matter's worry is in none of it. (f1055) One written in data with a voice of
        their own has it here too, from what they know (talk.own), and where they stand by a fight, in words alone."""
        import dataclasses
        from engine import reach
        from npc import unasked, voiced
        own, beside = authored.own_of(npc.id), self.beside_fight(npc)
        said = re.sub(r"\s*\(said in parting[^)]*\)", "", said)
        if (not voiced.on() or private or page_review or seller_publication or decision is not None or not said.strip()
                or (self.combat or answer_only and not own) and not (own and beside)
                or not own and (authored.written_as(npc.id)[0] is not None or (npc.speech or {}).get("own_voice"))
                or npc.id in self.player_of(who).prisoners):
            return None
        args = talk.args
        voice = self.voice_of(npc, who, args["stance"], args["convo"])
        doing = markup.hide_names(f"Just now: {npc.activity.rstrip('.')}.", [npc], who) if npc.activity and not beside else ""
        others = [n for n in self.present if n.id != npc.id]
        sights = [" ".join(v.split()) for v in self.place.visible] + [markup.hide_names(f"{n.label(who)}: {n.activity}", others, who) for n in others if n.activity]
        return dataclasses.replace(voice, said=said, doing=doing, stands=" ".join(talk.own.stands),
                                   around=reach.about(self.place.type, self.place.id, self.player_of(who).spot or "") if voice.own else self.reach_of(npc)[0],
                                   here=self.on_the_ground(who) if voice.own else [], sights=sights,
                                   helpers=self.voice_helpers(npc, args["given_also"], [w for _, w in voice.talk]),
                                   decided=decided, things=[w.name for w in self.wares_of(npc)] + [re.split(r"[:(]", x)[0] for x in args["wares"] or () if not x.startswith("commissions:")],
                                   gift=self.voice_gift(npc), asked=talk.own.asked, brings=talk.own.brings, says=talk.own.says, marks=talk.own.marks, shape=(unasked.ALONE,) if beside else (),
                                   know=(*talk.own.rows, *((("", unasked.standing_by(beside[0], npc.gender)),) if beside else ())),
                                   awaits=unasked.open_to(regard.of(args.get("perceived") or npc, who), self.minutes).get("what", ""))

    def voice_of(self, npc, who: str, stance: str, convo):
        """(f1054) What this person speaks to the character `who` from, in a reply (voice_for) or unasked (unasked_passage): who they are,
        as they are written in data (npc/authored.py own_of) or as a townsperson is told, how they stand to that character, the hour, and
        this talk so far, a line of theirs that answered nobody with "" before it. (f1033) What touches a motive of theirs stays out."""
        from engine import entities, public_identity, relevance
        from npc import unasked, voiced
        T, label, own = voiced.V, npc.label(who), authored.own_of(npc.id)
        view = regard.of(public_identity.conversation_view(npc, public_identity.state_for(self, who), who), who)
        if own:
            head, nature = unasked.fill(own["who"], {"who": label}), ""
        else:
            town = self.world.places[pulse.town_of(self.world, npc.location)].name
            head = (f"{cap_first(label)}, a {npc.people.replace('_', '-')} {npc.role.replace('_', ' ')} in {town}"
                    + (f", {T['gender'][npc.gender]}." if npc.gender in T["gender"] else "."))
            stems = lambda t: {relevance.stem(w) for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in relevance.STOP}
            driven = stems(npc.motive)
            nature = markup.hide_names(" ".join(x for x in voiced.sentences(npc.personality) if not stems(x) & driven), [npc], who)
        state = [T["stances"].get(voice_rules.stance_kind(stance or ""), ""),
                 T["trust"]["high"]["line"] if view.trust >= T["trust"]["high"]["from"] else T["trust"]["low"]["line"] if view.trust < T["trust"]["low"]["below"] else "",
                 T["called"].format(name=view.knows_as) if view.met and view.knows_as else "", f"{cap_first(self.time_label())}."]
        talk = [(re.sub(r"\s*\[[^\]]*\]", "", said).strip() if by == "Stranger" else "", theirs)
                for (by, said), (whose, theirs) in zip([("", ""), *convo], convo) if whose == npc.name]
        return voiced.Voice(label=label, head=head, nature=nature, state=" ".join(x for x in state if x), calls=view.knows_as if view.met else "",
                            talk=talk, shown=list(self.recent_narration), pronoun=entities.GENDER.get(npc.gender, "they"), theirs=next((c.pronoun for c in self.characters() if c.id == who), ""), own=own,
                            beside=self.beside_fight(npc))

    def beside_fight(self, npc) -> tuple[str, ...]:
        """(f1055) What this person does in the fight they stand by (combat_scene.part_of), then the words for the kinds it is fought against; ()
        for one with no fight beside them, or in it."""
        from engine import combat
        part = self.combat.part_of(npc.id, npc.name) if self.combat else ""
        kinds = sorted({combat.kind_word(self.world.bestiary, e) for e in self.combat.fight.enemies()} - {""}) if part else []
        return (part, *kinds, *map(quests.plural, kinds)) if part else ()

    def stood_by(self, npc, moment):
        """(f1054) A moment (npc/unasked.py) as this person has it where they stand by a fight: they know that they only speak in it, and with no
        shape of its own it is of words alone (f863). As it was, for anyone else."""
        import dataclasses
        from npc import unasked
        if not (beside := self.beside_fight(npc)):
            return moment
        return dataclasses.replace(moment, shape=moment.shape or (unasked.ALONE,), know=(*moment.know, unasked.standing_by(beside[0], npc.gender)))

    def voice_decided(self, npc, said: str, check_note: str, secret) -> bool:
        """(f1033) Whether the game decided anything of the reply asked for now: an outcome under THE GAME HAS DECIDED, a secret opened, a
        clue they came to say, an audience answered. A standing line of theirs (a job they posted) decides no answer."""
        from engine import court, matters
        return bool(check_note or (secret or {}).get("open") or matters.talk_lines(self, npc)
                    or court.is_keeper(self.world, npc) and court.asks_audience(said))

    def voice_gift(self, npc):
        """(f1033) What of a reply's gift is handed over: the one rule of what may be given, less what the acting character holds already."""
        from engine import reply as reply_rules

        def gift(gives, intent):
            it = reply_rules.gift(gives, intent, self.story_object)
            return it if it is not None and self.offered_key_item(self.acting, it, npc) else None
        return gift

    def voice_helpers(self, npc, town_lines, told) -> dict[str, list[str]]:
        """(f1033) Who this town has for each need (voiced.yaml needs), from its own list, less one they have named in this talk."""
        from npc import voiced
        out, said = {}, " ".join(told)
        for need, trades in voiced.V["needs"].items():
            heads = {t.replace("_", " ") for t in trades}
            if npc.role in trades:
                out[need] = [voiced.V["own_trade"].format(role=npc.role.replace("_", " "))]
                continue
            rows = [x.replace(", not yet met", "").split(": ", 1) for x in town_lines if x.split(": ", 1)[0] in heads]
            out[need] = [": ".join(r) for r in rows if len(r) == 2 and r[1].split(" (")[0] not in said]
        return out

    def talk_request(self, npc, who: str, speech: str, *, convo, stance, asks=(), back: str = "", note=(), secret=(), pending_secret=None,
                     check_note: str = "", said: str | None = None, noted: bool = False):
        """(f850) What a townsperson is asked to speak from, for the character `who`: what they know and how they stand (with `asks`,
        `back`, the `note` due and the `secret` lines the caller made), what the turn has decided, the truth's view as `speech` asks it,
        how they talk. It only reads: it writes, shows and draws nothing. Returns args (npc/life.py converse takes them, with this call's
        exemplars), the view, the engine's decision when it decides first, the pool the exemplars are drawn from, and (f1055) what one
        written in data has of their own to answer with, for the face `who` shows (npc/authored.py lines_for)."""
        import types
        from engine import brief, public_identity, truth
        from engine import reply as reply_rules
        from npc import prompts
        state = public_identity.state_for(self, who)
        own = authored.lines_for(npc, speech, state, regard.of(npc, public_identity.visible_ref(state, who)), self.world, self.minutes,
                                 beside=self.combat and self.combat.fighter_in(who), posted=self.posted_for(who) if authored.own_of(npc.id) else (),
                                 talk=[said for _, said in convo], here=self.names_by(who, npc.id))
        core, bears = self.npc_context_parts(npc, who)
        core = prompts.written_rows(npc, own) + core
        if config.SELLER_PRODUCT_FACTS and npc.location == self.player_of(who).location:
            from scenes import seller_product
            core = [*core, *seller_product.catalog_descriptions(self.wares_of(npc))]
        standing = self.combat.standing_by(npc.id, who).lines if self.combat else []   # (f863) the fight they stand by, as it is for `who`
        core, bears = core + standing, bears + standing
        observed = public_identity.conversation_view(npc, state, who)
        if state is not None and state.public_persona and public_identity.linked(npc, who):
            names = public_identity.known_names(self, npc, who, public_identity.alias_ref(who))
            core.append("You saw this person change disguise. You recognize them with or without it."
                        + (f" You know them in disguise as {names[0]}." if names else ""))
        places = self.local_knowledge(npc)
        front = [back] if back else []
        ctx = front + core + places + list(asks) + list(note) + list(secret)
        bearing = front + bears + list(asks) + list(secret)               # (f725) the lines that bear on what they do: the reading's
        knows = front + core + places + list(asks) + list(secret)         # (f726) the speaker's, the decision made: the note is the reading's
        if decided := ledger.decided(f"npc:{npc.id}"):                   # (c157) A private inspection supplies no facts to a bystander.
            ctx = ctx + ["WHAT THE GAME HAS DECIDED THIS TURN (true; say nothing against it): " + " ".join(decided)]
            bearing, knows = bearing + ctx[-1:], knows + ctx[-1:]
        if heard := [say for _, say, seen in self.earlier_lines(who) if (seen is None or f"npc:{npc.id}" in seen) and say not in decided]:
            from engine import purse                                     # (f875) what no passage told `who` yet, as decided() filters, once
            ctx = ctx + [purse.P["earlier_heard"] + " ".join(heard)]
            bearing, knows = bearing + ctx[-1:], knows + ctx[-1:]
        from engine import owed
        between = owed.lines(self, who, npc)                             # (f910) what is still owed between them, and what this turn did not do
        ctx, bearing, knows = ctx + between, bearing + between, knows + between
        town = pulse.town_of(self.world, self.player.location)
        view = truth.scene_of(self).view(truth.viewer_for_npc(npc, self.world), "townsfolk").asking(speech)      # (f375) the streets when asked
        checks = self.speech_checks(npc, who, view)                     # (f486) the town's list and the board in full only when the line is
        view.drop |= {f for f in ("town", "board") if not brief.asked(f, speech, npc.role)}     # about them; the checks read the list always
        decision = None
        if reply_rules.on():                                            # (f724) what the engine settles before they are asked to speak
            opened = bool((pending_secret or {}).get("open"))
            decision = reply_rules.Decision(npc.id, who, stance=voice_rules.stance_kind(stance or ""),
                                            last=tuple(self.moves), forced=reply_rules.must_say([check_note, *ctx]), around=reply_rules.pieces(view, speech),
                                            candidates=reply_rules.secret(pending_secret, self.secret_text(pending_secret["secret"]) if opened else ""),
                                            given=tuple(bearing), note=note[0] if note else "")
            view.hide |= {str(f.id) for part in decision.around for f in part       # (f726) a piece of the town's is told only as decided;
                          if reply_rules.kind_of(f) != "board"}                     # a posting hangs where anyone reads it
        args = dict(convo=convo, player_text=f"{speech} {check_note}".strip(), extra=ctx if decision is None else knows, truth_text=view.text(),
                    stance=stance, rng=streams.keyed("voice", npc.id, f"{npc.id}", len(convo)), pronoun=brief.pronoun(self, who), **checks,
                    wares=self.wares_said(npc), who=who,                     # (f418) at the prices the game charges; (f480) to whom
                    decision=decision, story=self.story_object, fair=fair_offer, noted=noted,   # (f808)
                    said=said,                                               # (f825) what a claim is read from
                    beside=self.beside_fight(npc))                           # (f1055) what their words may promise
        if state is not None and state.public_persona:
            args.update(perceived=observed, face=public_identity.visible_ref(state, who))
        pool = (self.speech_pool(npc, stance or "", view.lines("news") if "news" in view.facets() else [], who)
                if decision is None else None)                       # (f726) decided first, the pool waits for what is told
        return types.SimpleNamespace(args=args, view=view, decision=decision, pool=pool, town=town, own=own)

    def speech_checks(self, npc, who: str, view) -> dict:
        """(f1054) What the words of this person to the character `who` are held to, a reply's (talk_request) or what they say unasked: the
        names they may say, the town's list, the words worn out, and what everyone else here has been saying (f350)."""
        from engine import voices
        return dict(known=view.scene.known_words(npc, who), given_also=view.lines("town"), worn=self.worn_words("speech"),
                    house=voices.house_phrases(self, self.town_here(), npc.id))

    def remark_due(self, speaker: str, moment, *, of: str, gives_name: bool = False, also=()) -> None:
        """(f850) A person present is to say something about what has just happened, last in the turn (say_remarks): `speaker` their
        id, `moment` (f1054, npc/unasked.py Moment) what happened and what they are to tell and ask, `of` the id of the character it is
        said to, `gives_name` the engine's decision that they give their name, `also` (f859) the ids of the others present it is said to
        as well: asked once, for `of`, and marked for each. (f1056) One of a speaker's for a character an input: a later one takes the
        earlier's place. The turn's own (engine/actor.py `remarks`): an operation that notes one and does not stand takes it back."""
        if not of:
            raise ValueError("a remark is said to a character: name them by id")
        mine = {c.id for c in self.characters()}
        if any(a not in mine for a in also):
            raise ValueError(f"a remark is said to the scene's characters: {[a for a in also if a not in mine]} are none of them")   # (f859)
        self.remarks = [r for r in self.remarks if (r["speaker"], r["of"]) != (speaker, of)] + [
            {"speaker": speaker, "moment": moment, "of": of, "gives_name": bool(gives_name),
             **({"also": [a for a in also if a and a != of]} if also else {})}]

    def bring_over(self, npc_id: str, who: str, *, brief: str, moment, say: str, gives_name: bool = False, also=()) -> None:
        """(f859) A person comes over to the character `who` at the end of a turn, inside its operation: their record placed where that
        character stands and the people here read again, a row of the turn's record (`say`, its {label} as that character knows them,
        told plainly if the passage is lost), one passage from `brief`, and what they say of the `moment` (remark_due, with `gives_name`
        and the `also` it is said to as well). Who may be approached, and when, is the caller's."""
        npc = self.store.load_npc(npc_id)
        at = self.player_of(who).location
        if npc.location != at:
            pulse.move_npc(self.store, npc, at)
        self.reread_here()
        label = npc.label(who)
        ledger.add("arrived", facts={"who": label}, say=say.format(label=cap_first(label)), of=who)
        self.narrate(brief)
        self.remark_due(npc_id, moment, of=who, gives_name=gives_name, also=also)

    def say_remarks(self, text: str) -> None:
        """(f850) The remarks due, last in the input, in the order noted and no more than reply.yaml remark.per_turn (the rest are not
        said, nor kept for a later turn): each an operation of its own, its call asked outside the transaction."""
        from engine import reply as reply_rules
        due, self.remarks = list(self.remarks), []
        for r in due[:int(reply_rules.R["remark"]["per_turn"])]:
            self.asked_operation("remark", text, lambda op, r=r: self.remark(r, op), world=True)
            self.run_passages()

    def unasked_passage(self, npc, who: str, moment, stance: str, convo) -> str:
        """(f1054) What this person says to the character `who` of the moment, and does beside it (npc/unasked.py passage)."""
        from engine import truth
        from npc import unasked
        view = truth.scene_of(self).view(truth.viewer_for_npc(npc, self.world), "townsfolk")
        checks = {**self.speech_checks(npc, who, view), "recent": [] if self.combat else npc.said[-6:], "last": npc.said[-1] if npc.said else ""}
        return unasked.passage(npc, self.stood_by(npc, moment), self.voice_of(npc, who, stance, convo), checks)

    def letter_of(self, npc, who: str, letter) -> str:
        """(f1058) This person's letter to the character `who` (npc/letters.py), in their own voice, or its lines as they are written when no
        call answers."""
        from engine import truth
        from npc import letters
        voice, view = self.voice_of(npc, who, "", []), truth.scene_of(self).view(truth.viewer_for_npc(npc, self.world), "townsfolk")
        try:
            return letters.write(npc, letter, voice, self.speech_checks(npc, who, view))
        except LLMError:
            return letters.as_written(npc, letter, voice)

    def remark(self, r: dict, op) -> None:
        """(f850) One remark, inside its operation: what the speaker, if still here, says of the moment they were handed (f1054), or its
        written lines when no call answers. The words said are kept as a reply's are: who spoke last and the conversation they begin,
        their said and heard, their meeting of `of` (and the name, when given and said), their memory of saying it. No trust moves.
        No answer, and nothing written: `op` is void and gives back what it wrote (the profile among it), counted as no failure."""
        import types
        from engine import memory, partings, presence, public_identity, voices
        from engine import reply as reply_rules
        from llm.contracts import says_name
        from npc import unasked, voiced
        npc = next((n for n in self.present if n.id == r["speaker"]), None)
        if npc is None:
            return
        of, moment = r["of"], r["moment"]
        with suppress(LLMError):                                      # (f1054) no profile yet is no reason to lose what they were to tell
            promote(npc, self.store, self.world, self.catalog)
        begun = not self.partner or self.partner.id != npc.id         # (f850) the request is built before anything is written (asked.py Drift)
        stance = (voice_rules.roll_stance(npc, self.minutes, streams.keyed("stance", npc.id, f"{npc.id}:{self.minutes}"), who=of)
                  if begun else getattr(self, "stance", ""))
        try:
            passage = self.unasked_passage(npc, of, moment, stance, [] if begun else self.convo)
        except LLMError:
            if not (lines := unasked.lines_of(moment)):
                op.void = op.given_back = True                         # (f850) nothing said: nothing kept, and no failure (an optional call)
                return
            passage = f'"{lines}"'
        passage = console.as_shown("narrate", passage)
        shown = voiced.words(passage)
        if begun:
            self.end_conversation()
            self.partner, self.stance = npc, stance
        self.last_spoken = npc.id
        self.convo = presence.kept([*self.convo, (npc.name, shown)])
        partings.remember(npc, moment.happened, shown)
        voices.heard(self, self.town_here(), npc.id, shown)           # (f850) said aloud here: the town's way of talking hears it, as a reply's
        for to in [of, *r.get("also", ())]:                           # (f859) one remark for the scene, marked for each it was said to
            presented = public_identity.visible_ref(public_identity.state_for(self, to), to)
            first = not regard.of(npc, presented).met
            mine = regard.meet(npc, presented, self.minutes)
            if first:
                mine.met_by_remark = True                              # (f850) until their first reply to this character opens their trust
            once = moment.id if not moment.lets_out else "" if unasked.left_out(moment, passage) else moment.lets_out        # (f1095) one that lets a thing out may again
            mine.told = list(dict.fromkeys([*mine.told, *([once] if once else [])]))         # (f1054) once said, not picked again (npc/unasked.py pick)
            mine.asked = unasked.question(moment, passage, self.minutes) or mine.asked       # (f1055) open to them until they answer it
            if r["gives_name"] and says_name(shown, npc.name):
                regard.own(npc, to).name_known = True
        most = int(reply_rules.R["remark"]["memory_chars"])
        kept = shown if len(shown) <= most else shown[:most].rsplit(" ", 1)[0].rstrip(",;:") + "..."
        memory.keep(npc, f'I said to {{them}}: "{kept}"', day=clock.day(self.minutes), turn=self.store.meta.turn,
                    subject=public_identity.visible_ref(public_identity.state_for(self, of), of), minute=self.minutes)
        self.store.save_npc(npc)
        self.__dict__.setdefault("_framed_here", set()).add(npc.id)   # (f850) their first words here this visit are said
        self.show_passage(npc.label(self.acting), types.SimpleNamespace(passage=passage, speech=shown), npc)
        for to in dict.fromkeys([of, *r.get("also", ())]):
            self.fight_notes(npc, to)                                 # (f1110) what the game says of it itself, under theirs, to each it was said to

    def unnamed(self, text: str, *extra) -> str:
        """The text with the real name of anyone the player has not been told hidden behind how the player knows them."""
        people = list(self.present) + ([self.partner] if getattr(self, "partner", None) else []) + [x for x in extra if x]
        return markup.hide_names(text, people, self.acting)

    def on_the_ground(self, who: str) -> list[str]:
        """(f1091) What the game holds to be on the ground where the character `who` stands: the fallen, counted, and the things set down."""
        from engine import figures, objects
        at = self.store.load_place(self.player_of(who).location)
        fallen = [f"dead {self.world.bestiary[b['creature']].name.lower()}" for b in self.keep_bodies(at.bodies) if b["creature"] in self.world.bestiary]
        return [*([figures.things(fallen)] if fallen else []), *(inv.label(i) for i in inv.ground_items(at, self.minutes)),
                *objects.lying_unmarked(self.store, at.id, self.minutes)]

    def reach_of(self, npc) -> tuple[list[str], str]:
        """(f344) What this townsperson can lay hands on now, and how tense the moment is (engine/reach.py)."""
        from engine import law, reach
        role = self.world.roles.get(npc.role)
        wares = [w.name for w in self.wares_of(npc)] if role else []
        wares += [i.name for n, i, _ in self.stock_here() if n.id == npc.id]
        try:
            ground = [inv.label(i) for i in self.ground_here()]
        except Exception:
            ground = []
        try:
            heat = law.tier(self.heat_here())
        except Exception:
            heat = ""
        carries = (authored.own_of(npc.id) or {}).get("carries")       # (f1055) one written in data has their own in their hands
        return (reach.within(npc.role, self.place.type, carries, wares=wares, ground=ground),
                reach.moment(npc.role, regard.of(npc, self.acting).trust, heat, fight=bool(self.combat)))    # (f480)

    def frame_reasons(self, npc, reply, revealed=(), note: str = "") -> list[str]:
        """(f347) Why this line of speech earns the narrator's frame, as the engine sees it: the first words between them this visit, trust
        that moved by two or more, a clue given, a refusal or threat, a gift, a leaving, an attempt the game has judged. Empty for an
        ordinary line (most of them), which is then printed as the words alone. data/rules/voice.yaml frame_when holds the wording the
        frame is given."""
        W = voice_rules.V["frame_when"]
        out = []
        if npc.id not in self.__dict__.setdefault("_framed_here", set()):
            out.append(W["first"])
        if abs(getattr(reply, "trust_change", 0) or 0) >= 2:                  # a nudge of one is the model being polite, not a moment
            out.append(W["trust"])
        if any(str(r).startswith("clue:") for r in revealed):                   # a clue to a matter; an ordinary fact of the town is not a moment
            out.append(W["reveal"])
        intent = getattr(reply, "intent", "")
        if intent == "threaten" or (intent == "refuse" and voice_rules.refuses(getattr(reply, "speech", ""))):
            out.append(W["refuse"])                                              # the model marks 'refuse' on most answers; the words decide
        gift = getattr(reply, "gives", None)
        if gift is not None and getattr(gift, "name", "").strip():
            out.append(W["gift"])
        if intent == "leave":
            out.append(W["leave"])
        if note:
            out.append(W["decided"])
        if self.__dict__.pop("_back", None) == npc.id:                          # (f382) someone who knows them, after a while
            out.append(W["back"])
        return out

    def other_names(self, who=None) -> list[str]:
        """(f347) Everyone present but `who` (an NPC record or a hire's name), by name and as the player knows them: a frame must not open
        on one of them."""
        skip = {getattr(who, "id", None), who if isinstance(who, str) else None}
        out = [x for n in self.present if n.id not in skip for x in (n.name, n.label(self.acting))]
        out += [m["name"] for m in self.player.party if m.get("name") and m["name"] not in skip]
        if getattr(self, "partner", None) and self.partner.id not in skip:
            out += [self.partner.name, self.partner.label(self.acting)]
        return out

    def speech_gesture(self, reply, npc):
        from engine import quirks
        from llm.contracts import NO_WORDS
        gesture = self.unnamed(getattr(reply, "gesture", "") or "", npc)
        if NO_WORDS.fullmatch(reply.speech or ""):
            return gesture.strip()
        return voice_rules.short_gesture(quirks.bare_gesture(gesture, npc.name))

    def show_passage(self, speaker: str, reply, npc) -> None:
        """(f1033) A reply written as a passage, shown as one block, (f1051) in the speech card, and kept with its words, so a reload
        shows it again. What they do names nobody the player has not been told of; what they say is theirs to say."""
        from npc import voiced
        text = voiced.named(voiced.around_words(reply.passage, lambda t: self.unnamed(t, npc)), speaker, npc.gender)
        console.narrate(text, speaker=speaker)
        self.note_shown(voiced.action(text), described_place=False)
        self.remember_narration(text, {"type": "narration", "text": text, "speaker": speaker, "speech": reply.speech})

    def show_speech(self, speaker: str, reply, npc, stood_in: bool = False, *, keeper_reply=None) -> None:
        """(f347) The words alone, with the person's own gesture when it is short enough to read as one (voice_rules.short_gesture).
        (f485) `stood_in`: the narrator's frame was dropped or failed: with no gesture of their own, one from data (voice.yaml
        frame_stand_in), drawn for this speaker; never the same machinery line twice running."""
        gesture = self.speech_gesture(reply, npc)   # no 'Rossy gives...': the label is printed
        if stood_in and not gesture:
            gesture = streams.keyed("frame_stand_in", npc.id, "", self.store.meta.story_steps).choice(voice_rules.V["frame_stand_in"])
        from llm.contracts import NO_WORDS
        if NO_WORDS.fullmatch(reply.speech or ""):                     # (f422) no words: what they do, and no name over an empty line
            done = self.unnamed(getattr(reply, "gesture", "") or "", npc).strip()
            silent = streams.keyed("no_words", npc.id, "", self.store.meta.story_steps).choice(voice_rules.V["no_words"]).format(speaker=speaker)
            line = f"{speaker} {done}" if done and not done.lower().startswith(speaker.lower()) else (done or silent)
            text = cap_first(line.rstrip(".") + ".")
            console.narrate(text)
            if keeper_reply:
                self.remember_receipt({"type": "narration", "text": text, "keeper_reply": keeper_reply})
            else:
                self.remember_narration(line)
            return
        console.npc_says(speaker, reply.speech, gesture)
        shown = {"type": "says", "speaker": speaker, "speech": reply.speech, "gesture": gesture}
        if keeper_reply:
            self.remember_receipt({**shown, "keeper_reply": keeper_reply})
        else:
            self.remember_narration(f'{speaker}: "{reply.speech}"', shown)

    def narrate_dialogue(self, npc, known_as: str, speaker: str, player_did: str, reply, first: bool, reasons: list[str] | None = None,
                         *, page_review=None, new_item=None, keeper_reply=None) -> None:
        """(f347) The words on the page. The narrator frames them only when the engine has a reason to (frame_reasons); every other line
        is the words alone with the person's own short gesture. A frame is told why it is there and what the player has already read here,
        so it writes to the moment rather than re-placing the whetstone."""
        if reasons is None:
            reasons = self.frame_reasons(npc, reply)
        self.__dict__.setdefault("_framed_here", set()).add(npc.id)
        if getattr(reply, "passage", ""):                               # (f1033) words and movement are one already: no frame is asked
            self.show_passage(speaker, reply, npc)
            return
        if not reasons:
            self.show_speech(speaker, reply, npc, keeper_reply=keeper_reply)
            return
        others = [self.unnamed(f"{self.seen_as(n)}: {n.activity}", npc) for n in self.present if n.id != npc.id][:5]
        manner = self.unnamed(f"{npc.personality} {npc.voice}".strip(), npc) or "unknown yet"
        within, moment = self.reach_of(npc)
        try:
            frame = fresh(
                "dialogue_frame", wp.DIALOGUE_SYSTEM,
                wp.dialogue_request(self.time_label(), self.place, others, known_as, self.unnamed(npc.description, npc), self.unnamed(npc.activity, npc),
                                    manner, first, player_did, reply.speech, self.unnamed(reply.gesture, npc),
                                    getattr(reply, "intent", "") == "leave", self.recent_narration,
                                    reach=within, moment=moment,
                                    why=[*reasons, json.dumps(page_review.turn_account, ensure_ascii=False)] if keeper_reply else reasons,
                                    already=self.shown_lines(), worn=self.worn_words("prose"),
                                    who_is=entities.who_is_who(self, also=[npc.id]),                  # (f392)
                                    in_view=self.in_view(),                                            # (f700)
                                    exemplars=self.exemplars("narration")),
                DialogueFrame, self.recent_narration, fields=("before", "after"), max_tokens=config.PROSE_MAX_TOKENS,
                context={"speaker": [npc.name, known_as, speaker], "others": self.other_names(npc), "speech": reply.speech}, worn=self.worn_words("prose"),
            )
            before, after = self.unnamed(frame.before, npc), self.unnamed(frame.after, npc)
            if page_review and not page_review.accepts(reply.speech, before=before, after=after, new_item=new_item):
                self.show_speech(speaker, reply, npc, keeper_reply=keeper_reply)
                return
        except LLMError:
            self.show_speech(speaker, reply, npc, stood_in=page_review is None, keeper_reply=keeper_reply)
            return
        console.dialogue(before, speaker, reply.speech, after)
        shown = {"type": "dialogue", "before": before, "speaker": speaker, "speech": reply.speech, "after": after}
        if keeper_reply:
            self.remember_receipt({**shown, "keeper_reply": keeper_reply})
            return
        self.note_shown(f"{before} {after}")
        self.remember_narration(" ".join(t for t in (before, after) if t.strip()), shown)

    from scenes.intercepts import Intercept as _I
    INTERCEPTS = (_I("farewell", 85, "farewell_intercept", "a plain goodbye to the person they are talking with: one short parting line, no frame"),)

    def farewell_intercept(self, text: str) -> bool:
        """(f347) A line that is nothing but a goodbye to the person they are talking with is answered with one short parting line through a
        small call (engine/partings.py), with no frame, and the talk ends; the interpreter never sees it."""
        npc = self.partner
        if not npc or not self.parts_in_a_word(npc, text):
            return False
        self.part_from(npc, text)
        return True

    def parts_in_a_word(self, npc, text: str) -> bool:
        """(f347) Whether a line is a plain goodbye to this person, answered in a word; (f1055) one with a voice of their own answers it in that."""
        from engine import partings
        return not authored.own_of(npc.id) and partings.is_goodbye(text, (npc.name, npc.label(self.acting)))

    def part_from(self, npc, text: str) -> None:
        """(f347) The player's goodbye: a word's worth of time passes, the person answers with one short parting line (a written one if
        the model fails), the words are printed alone, and the talk ends."""
        from engine import partings, presence
        self.advance(clock.TALK_MINUTES)
        self.last_spoken = npc.id
        speech, gesture = partings.line(self, npc, text)
        self.convo = presence.kept([*self.convo, ("Stranger", text), (npc.name, speech)])
        partings.remember(npc, text, speech)
        self.store.save_npc(npc)
        self.hear_names(speech)
        speaker = npc.label(self.acting)
        import types
        self.show_speech(speaker, types.SimpleNamespace(speech=speech, gesture=gesture), npc)
        console.narrate(f"You step away from {speaker}.")
        self.end_conversation()
        self.end_company(self.acting)                      # (f1103)

    def on_leave_conversation(self, intent: ActionIntent, text: str) -> None:
        if self.partner and intent.speech.strip() and self.parts_in_a_word(self.partner, intent.speech):
            self.part_from(self.partner, intent.speech.strip())            # (f347) a goodbye read by the interpreter is still a goodbye: two words back
            return
        if self.partner and intent.speech.strip():
            partner = self.partner
            intent.target = partner.id
            intent.speech = f"{intent.speech.strip()} (said in parting - they are about to leave)"
            self.on_talk(intent, text)
            if self.partner:
                console.narrate(f"You step away from {partner.label(self.acting)}.")
            self.end_conversation()
            return
        if self.partner:
            console.note(f"You step away from {self.partner.label(self.acting)}.")
        self.end_conversation()

    def has_room(self) -> bool:
        return (self.player.room == self.player.location and self.player.room_until > self.minutes) or \
            (self.place.type == "home" and not self.home_ruined())

    def on_buy(self, intent: ActionIntent, text: str) -> None:
        if inv.RULES["bind_typed_trades"]:
            from scenes import typed_market
            typed_market.handle(self, self.acting, intent, text, inferred_purchase=True)
            return
        chosen = self.seller_of(self.acting, intent.ware, intent.target, intent.item, text, self.target_hint(intent))   # (f845) one choice
        if inv.RULES.get("verify_purchase_authority") and (chosen.stock or chosen.ware and chosen.ware.kind in {"item", "material"}):
            # (c182) A legacy redirection cannot authorize a different payment after the declaration was prepared.
            self.refuse_for(self.acting, trade_narration.unsettled().public, needed_by_rest=False)
            return
        if not chosen.settled:                           # (f845) the person named, or the step's own ware, before a mount or a house
            if self.mount_buy(intent, text):
                return
            if self.property_buy(intent, text):
                return
        if self.buy_from_stock(intent, text, chosen):
            return
        if chosen.npc is None:
            self.refuse(chosen.why)
            return
        seller, ware = chosen.npc, chosen.ware
        bought = self.buy_ware(seller, ware, text, count=self.count_asked(intent))
        from engine import world_improv
        if bought and ware.kind == "room" and world_improv.is_rest(text) and not any(a.kind == "wait" for a in (self.plan_now or ())):
            self.rest(text)                                 # (f656) the buy claims the sleep: the room bought to sleep in is slept in

    def named_ability(self, abilities, text, ability_id=""):
        return next((ability for ability in abilities if ability.id == ability_id or ability.name.lower() in text.lower()), None)

    def brought_ability(self, actor_id: str, intent: ActionIntent, text: str) -> tuple:
        """(f916) The ability a step names among those this character brought, for every handler that takes one, as (ability, left,
        why): the ability found; else the one left in the book, with why it is refused; else why a name they do not have is refused;
        (None, None, "") when the step names none of theirs."""
        from engine import loadout
        c = self.player_of(actor_id).character
        brought = loadout.prepared(c)
        ability = next((a for a in brought if a.id == intent.ability), None) or self.named_ability(brought, text)
        if ability:
            return ability, None, ""
        left = self.named_ability(loadout.book(c), text, intent.ability)
        if left is not None:
            return None, left, f"{left.name} is in your book, but you did not bring it. (#book to see what you bring; #prepare to change it, out of a fight, once a day.)"
        named = (intent.ability or "").strip()
        if named and not any(named.lower() in (a.name.lower(), a.id.lower()) for a in c.actives):
            return None, None, f"You don't have an ability called '{named}'."
        return None, None, ""

    def ready_buff(self, actor_id: str, ability) -> None:
        """(f916) A fighting buff named before a fight: it goes up as the fight this character starts begins (f248)."""
        if ability.id not in self.queued_buffs:
            self.queued_buffs.append(ability.id)
        lead = self.player_of(actor_id).hunt
        if lead and lead["stage"] == "sight" and ability.id not in lead.setdefault("buffs", []):
            lead["buffs"].append(ability.id)

    def on_ability(self, intent: ActionIntent, text: str) -> None:
        from engine import quarry
        if intent.ability in quarry.PERKS:
            self.on_quarry_read(intent)
            return
        me = self.player_of(self.acting)
        c = me.character
        from engine import field
        ability, _, why = self.brought_ability(self.acting, intent, text)
        if why:
            self.refuse(why)
            return
        if not ability:
            self.on_other(intent, text)
            return
        craft_words = ("craft", "forge", "smith", "make", "brew", "temper", "work the", "hammer", "sew", "tan", "cook")
        if ability.effect.value == "crafting" and ability.name.lower() not in text.lower() \
                and not any(w in text.lower() for w in craft_words):
            console.debug(f"{ability.name} is a crafting ability and they aren't crafting - looking instead")
            self.on_look(intent, text)
            return
        lure = getattr(intent, "approach", "") == "draw_closer"
        if lure:
            if ability.context.value != "combat":
                self.ensure_field_uses()
            if not self.wildlife or not field.can_lure(ability, self.wildlife[0]):
                self.narrate(f"{ability.name} cannot draw the requested quarry closer here. The ability was not used, "
                             "nothing was spent, and nobody changed position.", text)
                self.halted = True
                return
        if ability.context.value == "combat" and not lure:
            if self.wildlife and ability.effect.value == "buff":       # it goes up as the fight they start this turn begins (f248)
                self.ready_buff(self.acting, ability)
                console.note(f"You ready {ability.name}. It takes effect the moment you strike.")
                return
            if self.wildlife:                                        # a fighting ability turned on something hostile starts the fight with it
                self.on_attack(intent, text, opener=ability.id)
                return
            if ability.effect.value in ("damage", "control") and self.hunt_named(intent, text, opener=ability.id):
                return
            self.refuse(f"{ability.name} is a fighting technique, so save it for a fight"
                         + (" (name it as you start one, or set it with #prebuff)." if ability.effect.value == "buff" else "."))
            return
        if not lure:
            self.ensure_field_uses()
        if ability.field_use or lure:
            refusal = self.field_precheck(ability, intent, text, lure=lure)
            if refusal:
                self.refuse(refusal)
                return
        pool = ability.resource.value
        table = "ability_cost_percent" if pool == "mana" else "stamina_cost_percent"
        cost = pools.reference_pool(pool, c.level) * COMBAT_RULES[table][ability.tier.value] / 100
        if getattr(ability, "rank", 0):
            from engine import spells
            cost = spells.mana(ability)                 # (f397) a ranked spell's flat cost
        if not lure and self.mends_nothing(c, ability, cost) and not intent.target.startswith("fallen:"):
            from engine import told                     # (f890) reckoned, not yet taken: a heal that would mend nothing spends nothing
            self.refuse(told.say("heal_does_nothing", self.store.meta.turn, ability=ability.name))
            return
        if pools.current(c, pool) < cost:
            self.narrate(f"The player tries to use {ability.name}, but they are too drained - not enough {pool}. "
                         "Describe the attempt faltering.", text)
            self.halted = True
            return
        healed_quarry = ""
        if (ability.effect.value == "healing" or ability.field_use == "treat") and intent.target.startswith("fallen:"):
            from engine import healing, mercy
            from engine import field
            percent = (field.tier_value(field.F["treat"]["heal_percent"], ability.tier) if ability.field_use == "treat"
                       else healing.pct_of(ability, outside=True))
            healed_quarry = mercy.heal(self, self.acting, intent.target, percent)
            if not healed_quarry:
                self.refuse("There is no unconscious creature here by that name.")
                return
        setattr(c, pool, pools.current(c, pool) - cost)
        if lure:
            self.watch_quarry(self.acting, "draw_closer", text, "")
            self.field_cooldown_start(ability)
            self.store.save_player(me)
            return
        self.advance(clock.OTHER_MINUTES)
        effect = ability.effect.value
        described = True
        if effect == "summon" and ability.summon_form == "bound":
            from engine import summons
            result = summons.form_outside(c, ability)        # makes the Bound summon anew, or switches the bond to this one
        elif effect == "summon":
            setattr(c, pool, pools.current(c, pool) + cost)
            result = "There is nothing to fight here; what it makes lasts only a few moments in a fight. Describe it flickering and fading."
        elif effect == "crafting":
            self.craft_boost = {"light": 8, "moderate": 15, "heavy": 25}[ability.tier.value]
            result = "Their next piece of work will be better for it."
        elif healed_quarry:
            if ability.field_use == "treat":
                self.advance(field.F["treat"]["minutes"])
                self.field_cooldown_start(ability)
            result = f"{cap_first(healed_quarry)} wakes as the wound closes."
            console.note(result)
        elif effect == "healing":
            top = pools.maximum(c, "health")
            from engine import healing as _heal
            gain = top * _heal.pct_of(ability, outside=True) / 100        # (f399) a ranked heal's share by rank
            before = pools.current(c, "health")
            c.health = min(top, before + gain)
            result = pools.told_restored(c, {"health": {"before": before, "after": c.health}}) + "."
            described = False                                  # (f889) measured: the narrator is told the change, not the description
        elif ability.field_use:
            result = self.field_apply(ability, intent, text)
            if result is None:      # nothing came of it: no cost
                setattr(c, pool, pools.current(c, pool) + cost)
                self.halted = True
                return
            described = ability.field_use != "treat"           # (f890) a treatment's words are measured (f889's rule)
        else:
            result = ("The ability works as described, but nothing in the world changes because of it yet - describe "
                      "what they experience without inventing discoveries, information or outcomes.")
        if effect in ("healing", "crafting"):
            self.field_cooldown_start(ability)
        self.store.save_player(self.player)
        self.narrate(f"Outside of any fight, the player uses {ability.name}: " + (f"{ability.description} " if described else "") + result, text)

    def npc_context_parts(self, npc, who: str) -> tuple[list[str], list[str]]:
        """(f725) (every line, those of them that bear on what they do with a reply): how they stand with this character, what
        they want and have asked, how they have been. The rest is what they know, for the speech alone. What is read here is still the
        scene's character's, but for what they have asked of `who`."""
        lines, bears = [], []

        def bear(line: str) -> None:
            lines.append(line)
            bears.append(line)
        if npc.role == "guild_clerk":
            status = f"a guild member of rank {self.rank}" if self.rank else \
                f"not a guild member - joining costs {money.words(quests.G['joining_fee'])}, paid through the game"
            bear(f"The person in front of you is {status}.")
            lines.append("Ranks run F (lowest) to S. Members take contracts of their letter and below; promotion needs "
                         "both a level and enough completed contracts.")
        if npc.role == "guild_contractor":
            import zlib
            letter = getattr(npc, "rank", "") or "FFFEED"[zlib.crc32(npc.id.encode()) % 6]        # (f374) Maren is A rank, not a drawn F
            lines.append(f"You are a rank-{letter} member of the adventurers' guild, between contracts. You know the "
                         "Greywood and its dangers from your own jobs, and you size up newcomers.")
        if (asked := self.request_of(npc, who)):
            bear(f"You have asked them to: {asked['title']}, and are waiting for their answer.")
        if npc.mood and (npc.mood_until <= 0 or npc.mood_until > self.minutes):     # (f486) a mood past its time is no longer theirs
            bear(f"How you've been lately: {npc.mood}")
        if npc.motive:
            bear(f"What you're working toward (private - share it only if it comes up naturally): {npc.motive}")
        feelings = pulse.relations_text(self.store, npc)
        if feelings:
            lines.append(f"How you feel about people you know: {feelings}")
        if self.owns("gossips_ear"):                        # (f313) the news itself is in the truth view (NEWS THAT HAS REACHED HERE)
            bear("You like passing on news to the stranger - tell them what you've heard without being asked.")
        own = [m.text for m in npc.memories if m.kind == "own_life"][-2:]          # (f478) their own life, by kind
        if own:
            lines.append("What has happened in your own life since you last saw the stranger: " + " ".join(own))
        town = pulse.town_of(self.world, npc.location)
        if not self.world.places[town].danger:
            bear(f"How people around here regard the stranger: {self.reputation_words(town)}.")
            group_line = self.standing_line(npc)
            if group_line:
                bear(group_line)
        faith = faith_mod.line(self.world, npc)
        if faith:
            lines.append(faith)
        if "orenna_name" in self.player.character.knowledge and "orenna" in (self.last_text or "").lower():   # (f486) only when it is said
            bear("No one living has ever heard the name Orenna. If the stranger says it, it means nothing to you; you do not "
                 "recognise it, and you do not pretend to.")
        lines += self.guild_knowledge(npc)
        lines.append(f"The season is {clock.season(self.minutes)}.")
        return lines, bears

    def in_this_town(self, away) -> bool:
        """A person of the acting character's town, elsewhere in it and about (not in danger, not stepped away): talking to them is a
        walk to where they are."""
        from engine import mapview
        at = self.player_of(self.acting).location
        return (away.location in self.world.places and away.location != at
                and mapview.top_of(self.world, away.location) == mapview.top_of(self.world, at)
                and not self.world.places[away.location].danger and away.away_until <= self.minutes)

    def seek_person(self, seek: str, text: str) -> bool:
        """(f404) 'I look for Brokur Durdal': someone the player names is found, or said to be elsewhere. A night's play had the player
        look for the smith they had been told of, standing ten paces off as 'the soot-stained smith', and get a search for wild game
        instead: the narrator, told there was none, described a woman scraping mud from a boot, and the player went to ask her."""
        from engine import retrieval
        rows = retrieval.named_in(self.store, seek)
        if len(rows) != 1:
            return False
        here = next((n for n in self.present if n.id == rows[0].id), None)
        if here is not None:
            look = here.label(self.acting)
            if not regard.of(here, self.acting).name_known:
                regard.own(here, self.acting).name_known = True   # asked after by name and pointed out: they are known by it now
                self.store.save_npc(here)
            self.advance(2)
            self.narrate(f"The player looks for {here.name} and finds them here: {look}"
                         + (f", {here.activity}" if here.activity else "") + f". That is {here.name}. Show the player picking "
                         f"{here.name} out (someone points, or a name called and answered); add no one else.", text)
            return True
        o = self.store.load_npc(rows[0].id)
        seen = regard.of(o, self.acting)
        if not (seen.met or seen.heard_of or seen.name_known):
            return False                                          # a name the player has no way to know: an ordinary search
        if o.location == self.player.location:
            console.note(f"{o.name} isn't about just now. Try again later in the day.")
        else:
            console.note(f"{o.name} isn't here. " + (f"You can find {o.name.split()[0]} at {self.where_name(o.location)}." if o.location
                                                      else "Nobody here knows where to find them."))
        self.failed(self.acting, after={"target": o.id}, why="not here")   # (f839) the one sought, not found
        self.halted = True
        return True

    def on_search(self, intent: ActionIntent, text: str, on_sight=None) -> None:
        from engine import markers
        text = getattr(intent, "_placement_sight", "") or text
        if markers.show_inspection(self, self.acting, text, intent) or self.search_spared_camp(intent.seek):
            return
        if self.mentor_search():
            return
        if self.place.type == "dungeon" and self.player.delve:
            self.dungeon_search(text)
            return
        if self.search_part(intent, text):                       # (f394) what the part the player stands at holds
            return
        from engine import matters
        if matters.try_find(self, text):                          # (f317) a matter's find path points here
            return
        if self.plant_sought(intent.seek):                        # (f381) looking for silverleaf is foraging, not hunting
            self.on_forage(intent, text)
            return
        if intent.seek and self.seek_person(intent.seek, text):  # (f404) looking for someone by name
            return
        if not self.place.danger:
            if intent.seek and self.forage_knows(intent.seek):
                self.on_forage(intent, text)                      # (f882) herbs or plants in a safe place: foraged for
                return
            if intent.seek:
                self.rule_on_sought(intent, text)                 # (f882) a safe place has no hunt to swap in: the subject is ruled on
                return
            self.narrate("The player searches the area. There is no wild game or danger here. Describe the search "
                         "and what ordinary things they notice instead.", text)
            return
        seek = encounters.search_subject(intent.seek, text)
        scope = encounters.hunt_scope(self.world, seek)
        if self.wildlife:
            seen = self.wildlife[0]
            if encounters.quarry_kinds(self.world, [seen.id], seek, scope):
                self.narrate(f"The {seen.name.lower()} they are looking for is right here, keeping its distance. "
                             "Remind them.", text)
                return
            self.forget_quarry(self.acting)
            console.debug(f"moving on from the {seen.name.lower()} in view")
        chance = SEARCH["chance_on_search"] + (SEARCH["tracker_bonus"] if self.has("tracker") is not None else 0)
        chance += (self.mech("patient_watch") + (self.mech("sniffer") if self.companion_here() else 0)) / 100
        trail = self.fresh_trail()
        me = self.player_of(self.acting)
        roster = encounters.ensure_roster(self.store, self.world, me.location)
        wanted = encounters.quarry_kinds(self.world, roster, seek, scope)
        following = self.__dict__.pop("_following", False)
        following = trail and (following or seek.lower() in ("", "it", "them", trail.get("sought"))
                               or encounters.quarry_kinds(self.world, [trail["creature"]], seek, scope))
        started = self.minutes
        self.advance(SEARCH["search_minutes"])
        if following:
            if not self.fresh_trail():
                from engine import observation_answers
                lost = self.forget_quarry(self.acting)
                if lost and observation_answers.mode() in ("engine", "composed"):
                    lost.update(activity="follow_trail", elapsed_minutes=self.minutes - started)
                self.narrate(f"The old signs of {self.world.bestiary[trail['creature']].name} have faded. The search loses the trail.", text)
                return
            intent.seek = self.world.bestiary[trail["creature"]].name
            chance += SEARCH.get("trail", {}).get("bonus", 0)
        elif self.bounty_encounter(seek):
            return
        quarry = next((q for q in me.quests if q["kind"] in ("hunt", "bounty") and q.get("place") ==
                       me.location and q["progress"] < q["count"]), None) if not following and self.owns("game_warden") else None
        if quarry:
            name = self.world.bestiary[quarry["creature"]].name
            for _ in range(6):
                hit = encounters.roll(self.store, self.world, me.location, 1.0, self.rng, name, contracts=me.quests)
                if hit and hit[0].id == quarry["creature"]:
                    break
            else:
                hit = None
            if hit:
                creature, enemies = hit
                (on_sight or self.sight_quarry)(self.acting, creature, enemies, "You find the trail of your quarry:")
                return
        if self.maybe_encounter(min(0.95, chance), "You follow the signs:" if trail and intent.seek else "Your search pays off:",
                                intent.seek if following else seek, on_sight):
            self._trail = None
            return
        if self.wildlife or self.halted:
            return
        if following and trail.get("foes"):
            pick = trail["creature"]
            from engine import observation_answers
            if observation_answers.mode() in ("engine", "composed"):
                # (c125) Following without a sighting confirms the original trail without renewing its age.
                ledger.add("found", of=self.acting, place=me.location, quarry_stage="tracks",
                           species=self.world.bestiary[pick].name, count=len(trail["foes"]),
                           activity="follow_trail", elapsed_minutes=self.minutes - started)
        else:
            candidates = wanted if scope else wanted or roster
            pick = self.rng.choice(candidates) if candidates else ""
            if pick:
                creature = self.world.bestiary[pick]
                lead = self.keep_quarry(self.acting, "tracks", creature, encounters.group(self.place, creature, self.rng, me.quests))
                lead["sought"] = seek.lower()
        if scope and not pick:
            self.narrate("A search of the area finds no signs of the quarry sought.", text)
            return
        clue = self.world.bestiary[pick].name.lower() if pick else ""
        self.narrate(f"The player spends {clue and 'a while '}searching but finds no creature this time. They do find "
                     f"fresh signs of {clue or 'nothing'}: tracks, droppings, or marks"
                     f"{f'; the {clue} itself is not here and is not seen' if clue else ''}. Describe the search and the sign."   # (f700)
                     f"{' The creature they were looking for is not known to live here.' if intent.seek and not wanted and not following else ''}",
                     text)

    TRAIL_WORDS = re.compile(r"\b(tracks?|trail|signs?|prints?|spoor|droppings|marks|it|them|the beast|the creature)\b", re.I)

    def fresh_trail(self) -> dict | None:
        """(f381) The signs the last search here turned up, while they are fresh: {place, creature, minutes} or None."""
        from engine import quarry_evidence
        signed = quarry_evidence.fresh_trail(self, self.acting)
        t = self.__dict__.get("_trail")
        if signed and (not t or t.get("ref") != signed["ref"]):
            return signed
        if t and t["place"] == self.player.location and self.minutes - t["minutes"] <= SEARCH.get("trail", {}).get("fresh_minutes", 120):
            return t
        return None

    def toward_trail(self, dest: str, text: str) -> bool:
        """(f381) Going where the signs lead: the place named is in the passage that told of them, or the line says to follow them."""
        last = (self.recent_narration[-1] if self.recent_narration else "").lower()
        words = [w for w in re.findall(r"[a-z]+", dest.lower()) if len(w) >= 4]
        return any(re.search(rf"\b{re.escape(w)}", last) for w in words) or bool(re.search(r"\bfollow", text.lower())
                                                                                   and self.TRAIL_WORDS.search(f"{dest} {text}"))

    def fight_buffs(self) -> list[str]:
        """The combat buffs the player named as they started a fight this turn - readied by name, or named in what they wrote (f248)."""
        from engine import loadout
        text = (getattr(self, "fight_text", "") or "").lower()
        ids = list(getattr(self, "queued_buffs", None) or [])
        for a in loadout.prepared(self.player.character):
            if a.effect.value == "buff" and a.context.value == "combat" and a.name.lower() in text and a.id not in ids:
                ids.append(a.id)
        return ids

    def attack_opener(self, actor_id: str, intent: ActionIntent, opener: str, text: str) -> str | None:
        """(f916) The first blow of a fight an attack is about to start: the opener given, else from the ability the reading names, found
        as the ability path finds it. A fighting ability's id (one used in and out of a fight only when it strikes); "" for none named, a
        buff (readied to go up as the fight begins), or a name no fight of theirs opens with (left unused: the attack is what was asked);
        None when the ability is left in the book, refused and said, so no fight begins."""
        if opener or not (intent.ability or "").strip():
            return opener
        from engine import quarry
        if intent.ability in quarry.PERKS:
            console.debug(f"the attack names {intent.ability}, a quarry perk and no ability: the attack goes ahead without it")
            return ""
        ability, left, why = self.brought_ability(actor_id, intent, text)
        named = (intent.ability or "").strip().lower()
        if left is not None and named in (left.id.lower(), left.name.lower()):     # (f916) only the one the reading names; any other is a plain attack (owner, 2026-12-15)
            self.refuse(why)
            return None
        if ability is None or ability.context.value == "out_of_combat":
            console.debug(f"the attack names {intent.ability}, no fighting ability brought: the attack goes ahead without it")
            return ""
        if ability.effect.value == "buff":
            self.ready_buff(actor_id, ability)
            return ""
        if ability.context.value == "both" and ability.effect.value not in ("damage", "control"):
            console.debug(f"the attack names {ability.name}, used in and out of a fight and no blow: the attack goes ahead without it")
            return ""                                           # (f916) only a striking one is a fighting ability given a field use
        return ability.id

    def on_attack(self, intent: ActionIntent, text: str, opener: str = "", how: str = "You attack") -> None:
        prisoner = self.prisoner_here(intent)
        # (f978) the captive the target names is the one struck, a creature in view or not; an ability's opening blow is the creature's
        named = prisoner is not None and intent.target == prisoner.id
        if self.wildlife and (opener or not named):
            opener = self.attack_opener(self.acting, intent, opener, text)    # (f916) an attack that names an ability opens the fight with it
            if opener is None:
                return
            creature, enemies = self.wildlife
            lead = self.player_of(self.acting).hunt or {}
            self.queued_buffs = list(dict.fromkeys(self.queued_buffs + lead.get("buffs", [])))
            self.combat = CombatScene.begin(self, creature, enemies, how, initiated=True,
                                            from_cover=getattr(intent, "approach", "") == "from_cover")
            if opener and self.combat is not None and not self.combat.fight.over:      # the ability they named is the first blow
                from llm.contracts import CombatIntent
                self.combat.turn(text, forced=CombatIntent(kind="ability", ability=opener))
            return
        if named:
            self.execute_prisoner(prisoner, text)
            return
        if self.hunt_named(intent, text, opener=opener):
            return
        from engine import truth
        # (f1040) no one here was named: a death is never guessed
        if not any(p.id == intent.target for p in truth.scene_of(self).present_people()) and self.ask_which_captive():
            return
        if self.present:
            console.note("You can't pick a fight with the people here.")
        else:
            console.note("There's nothing here to fight.")

    def hunt_named(self, intent: ActionIntent, text: str, opener: str = "") -> bool:
        """(f449) "attack swarm of ravens" with none in view, where ravens live: the owner's log read "There's nothing here to fight" a turn
        after Beast-Breaker's Eye had listed them among the things that live here (pillar 1: what is shown can be acted on). A creature of
        this place's roster that the player names is sought the way a search seeks it, the same roll and the same minutes, and the fight
        begins if it is found; the player is told first that none is at hand. Nothing named, or a place with nothing dangerous: False."""
        if not self.place.danger:
            return False
        roster = encounters.ensure_roster(self.store, self.world, self.player.location)
        words = (intent.target or intent.seek or "").strip()
        found = encounters.matching(self.world, roster, words) if roster and words else []
        if not found and not any(n.id == intent.target for n in self.present):
            found = self.creature_named(roster, text)                    # (f685) the line's own words, when the target is no one here
        if not found:
            return False
        opener = self.attack_opener(self.acting, intent, opener, text)      # (f916) settled before the search spends any time
        if opener is None:
            return True
        name = self.world.bestiary[found[0]].name
        console.note(f"No {name.lower()} is within reach just now, though they are about these parts. You go looking.")
        approach = ""

        def sight_before_attack(who, creature, foes, how):
            nonlocal approach
            if creature.id in found:
                self.keep_quarry(who, "sight", creature, foes)
                approach = how  # (c112) The fight opening also tells how the target was found.
            else:
                self.sight_quarry(who, creature, foes, how)

        search = ActionIntent(kind="search", seek=name, summary=f"hunting {name}")
        self.on_search(search, search.summary, on_sight=sight_before_attack)  # (c112) An unfound target has not been attacked.
        if self.wildlife and self.wildlife[0].id in found:
            self.on_attack(intent, text, opener=opener, how=f"{approach} You attack".strip())
        elif opener and self.combat and not self.combat.fight.over and any(e.creature in found for e in self.combat.fight.enemies()):
            from llm.contracts import CombatIntent
            self.combat.turn(text, forced=CombatIntent(kind="ability", ability=opener))
        return True

    def creature_named(self, roster: list, text: str) -> list:
        """(f685) The creature of the roster a line names by whole words: its whole name first ("awakened tree"), else the word it is
        ("tree", "ogres"), each word as one of its kind. Never a part of a word ("the" is no panther)."""
        from engine import inventory as inv
        said = {inv._stem(w) for w in re.findall(r"[a-z]+", (text or "").lower())}
        named = [(cid, [inv._stem(w) for w in re.findall(r"[a-z]+", self.world.bestiary[cid].name.lower()) if w not in ("of", "the")])
                 for cid in roster if cid in self.world.bestiary]
        whole = [cid for cid, ws_ in named if ws_ and all(w in said for w in ws_)]
        return whole or [cid for cid, ws_ in named if ws_ and ws_[-1] in said][:1]

    def open_with(self, ability_id: str, text: str) -> None:
        """(f685) The fight a hunt just found begins with the ability the player named: in view and wary, it starts the fight; already on
        them, it is the first blow."""
        if self.wildlife:
            self.on_attack(ActionIntent(kind="attack"), text, opener=ability_id)
        elif self.combat is not None and not self.combat.fight.over:
            from llm.contracts import CombatIntent
            self.combat.turn(text, forced=CombatIntent(kind="ability", ability=ability_id))

    def rest_barred(self) -> bool:
        """(f1058) Whether the acting character may not rest where they stand: inside a dungeon, away from a quiet chamber."""
        me = self.player_of(self.acting)
        if self.place.type != "dungeon" or not me.delve or me.delve.get("rest") or self.camp_active() or self.has("safe_camp") is not None:
            return False
        return not ((self.dungeon_here() or {}).get("theme") == "barrow" and self.owns("tomb_sleeper"))

    def on_wait(self, intent: ActionIntent, text: str, length: int | None = None, how: str = "") -> None:
        """A wait, a rest or a sleep of the acting character. (f844) `length`: minutes the engine has decided (a rest the line asks
        for, a collapse, an answer to the wait's own question), never read again; else the line's (wait_length). Over the longest it
        is refused; a length the game could not read asks "How many hours?"; a long one by a line that does not say sleep asks "Sleep
        or wait?" (`how`, once answered: "sleep" or "wait", awake for the whole span). Each question is the acting character's."""
        camped = self.camp_active()
        if self.rest_barred():
            self.refuse("It's too dangerous to rest here. Find a quiet chamber, or climb back out.")
            return
        from engine import world_improv
        if length is None:
            length = getattr(intent, "_repeat_minutes", None)
        beside = intent._beside if intent._beside in self.company_here(self.acting) else ""        # (f1092) time kept with somebody
        if length is None and beside and not clock.backs(text):
            length = self.company_minutes(beside)
        minutes = self.wait_length(intent, text) if length is None else length
        turn = self.store.meta.turn
        if minutes is None:                                # (f844) a length the game could not read: asked, nothing happens yet
            self.ask_next("wait_hours", questions.wait_line("how_long", turn), actor=self.acting, text=text, beside=beside)
            return
        if minutes > clock.wait_rule("longest_minutes"):   # (f844) never cut to fit: refused, and no time passes
            self.refuse(questions.wait_line("too_long", turn, max=clock.wait_rule("longest_minutes") // 60))
            return
        minutes = max(1, minutes)
        asks = int(needs.N["sleep_after_minutes"])
        if not how and minutes >= asks and not world_improv.is_rest(text):   # (f844) a long wait is a sleep only when the player says so
            self.ask_next("wait_long", questions.wait_line("asks", turn, hours=round(minutes / 60)), actor=self.acting, minutes=minutes,
                          text=text, beside=beside)
            return
        if self.camp_asked(text):
            self.make_plain_camp()                                 # (f716) the camp the line asks for, anyone's to make; the wait is measured after it
            camped = True
        sleeping = how == "sleep" or (not how and minutes >= asks)
        if sleeping and not self.has_room() and not camped and world_improv.asks_room(text):     # (f695) the room the sleep asks for
            seller = next((n for n in self.present if any(w.kind == "room" for w in self.wares_of(n))), None)
            if seller is not None:
                self.__dict__.setdefault("repairs", []).append({"rule": "room_for_sleep", "before": "wait", "after": "buy room, wait"})
                console.debug("room_for_sleep: the sleep asks for a room; one is taken first")
                if inv.RULES["bind_typed_trades"]:
                    self.refuse(self.STALE_OFFER)
                    return
                self.buy_ware(seller, next(w for w in self.wares_of(seller) if w.kind == "room"), text, quiet=True)   # no coin: told
        plain = camped and self.plain_camped()
        if sleeping and self.owns("restless"):
            minutes = max(180, minutes // 2)
        if self.mentor_troll_comes("resting"):
            return
        beside = "" if sleeping else beside
        if beside:
            self.answered_by_deed(self.acting, "wait", *(n for n in self.present if n.id == beside))      # (f1120) as they sit down, however long they stay
            self.take_up(beside)
        if not beside or not self.partner or self.partner.id != beside:
            self.end_conversation()
        before = {n.id: n.label(self.acting) for n in self.present}
        c0 = self.player.character
        hp0, hp_top0, fat0 = pools.current(c0, "health"), pools.maximum(c0, "health"), c0.fatigue
        started = self.minutes
        waited, hit = 0, None
        while waited < minutes:
            step = min(60, minutes - waited)
            self.advance(step, wait="sleep" if sleeping else "rest")
            waited += step
            hit = self.waiting_hazard(self.acting, step, camped, plain)
            if hit:
                break
        minutes = waited
        if getattr(intent, "_sequence_interval", False):
            from engine import operation
            if op := operation.current():
                op.result_facts["waited_minutes"] = waited
        bed = ""
        if not hit and sleeping:
            c = self.player.character
            if not roads.is_stop(self.world, self.place.id):          # (f736) a stop leaves the map when the walk goes on: no last rest
                c.last_rest = self.place.id
            wake = self.world.places[self.waking_place(self.acting)].name
            rough = self.place.danger and self.owns("campaigner")
            temple = self.place.type == "temple" and (self.owns("sanctuary") or self.owns("pious_path"))
            if self.place.type == "temple" and self.owns("pious_path"):
                self.pious_hospitality()
            if camped:
                for pool in ("health", "stamina", "mana"):
                    setattr(c, pool, pools.maximum(c, pool))
                console.note(f"You slept safely in your camp and woke fully rested. If you die, you will wake at {wake}.")
                bed = " They sleep in their camp."
            elif self.has_room():
                for pool in ("health", "stamina", "mana"):
                    setattr(c, pool, pools.maximum(c, pool))
                console.note(f"You slept in your room and woke fully rested. If you die, you will wake at {wake}.")
                bed = " They sleep in their own room, in a bed."
            elif rough or temple:
                for pool in ("health", "stamina", "mana"):
                    setattr(c, pool, pools.maximum(c, pool))
                console.note("You slept well and woke fully rested" + (" in the temple's quiet." if temple else
                             ", as a soldier learns to on hard ground.") + f" If you die, you will wake at {wake}.")
                bed = " They sleep in the temple's quiet." if temple else " They sleep on hard ground, as a soldier does."
            else:
                console.note(f"You rested here. If you die, you will wake at {wake}.")
                self.told("rest_no_bed")
                bed = " They have no room and no bed here, and do not sleep in one."
        arrived = [n.label(self.acting) for n in self.present if n.id not in before]
        left = [n.label(self.acting) for n in self.residents if n.id in before and n not in self.present]
        changes = ""
        if arrived:
            changes += f" Arrived meanwhile: {', '.join(arrived)}."
        if left:
            changes += f" Gone home meanwhile: {', '.join(left)}."
        console.debug(f"waited {minutes} minutes")
        beside = beside if beside in self.company_here(self.acting) else ""
        how = "sleeps" if sleeping else f"keeps {self.company_label(self.acting, beside)} company" if beside else "rests"
        elapsed = (f"The player {how} at {self.place.name} for {clock.describe_duration(minutes)}.{bed} "
                   f"It is now {clock.period(self.minutes)}.{changes}")
        from engine import observation_answers
        wait_row = None
        if observation_answers.mode() in ("engine", "composed"):
            actual = self.minutes - started
            wait_row = ledger.add("happened", of=self.acting, place=self.player_of(self.acting).location,
                                  elapsed_minutes=actual, sleeping=sleeping, interrupted=bool(hit),
                                  wait_line=clock.wait_receipt(actual, sleeping, bool(hit)), facts={"amount": actual})
        if hit:
            # (c112) The fight opening tells the interrupted wait and its cause together.
            creature, enemies = hit
            if creature.temperament == "territorial" or self.sees_far():
                for e in enemies:
                    e.starts_far = True
            self.combat = CombatScene.begin(self, creature, enemies, elapsed + " The rest is interrupted by", wait_row=wait_row)
            return
        c1 = self.player_of(self.acting).character
        healed = (pools.current(c1, "health") - hp0) / max(1.0, hp_top0)
        eased = fat0 - c1.fatigue
        body = []
        health_result = ""
        if healed >= 0.6:
            body.append("their wounds close and their strength returns almost completely")
            health_result = "health_most"
        elif healed >= 0.15:
            body.append("their hurts ease and some of their strength returns")
            health_result = "health_some"
        elif healed >= 0.03:
            body.append("they recover a little")
            health_result = "health_little"
        if sleeping and (eased >= 20 or not needs.on()):
            body.append("they wake rested, their head clear")
        elif eased >= 5:
            body.append("their tiredness lifts a little")
        if wait_row is not None:
            # (c125) On waking, the character knows who is visible and how they feel, even if they missed a person's arrival.
            words = clock.time_words()["wait_receipt"]
            details = [words[health_result]] if health_result else []
            if eased >= 5:
                details.append(words["fatigue"])
            if clock.period(started) != clock.period(self.minutes):
                details.append(words["period"].format(period=clock.period(self.minutes)))
            visible = {n.label(self.acting) for n in self.present}
            noticed = [words["present"].format(person=name) for name in dict.fromkeys(arrived) if name not in before.values()]
            noticed.extend(words["absent"].format(person=name) for name in dict.fromkeys(left) if name not in visible)
            wait_row["wait_line"] = " ".join([wait_row["wait_line"], *details, *noticed[:2]])
        feel = f" While they rest, {' and '.join(body)} (say so in the story; no numbers)." if body else ""
        self.habits("rest")                                    # (f412) told in the rest's passage, not after it
        if beside:                                             # (f1092)
            self.keep_company(self.acting, beside, quiet=self.nothing_said(text, intent))
            self.refresh_present()                             # what they are at, now that the character is with them
            at = next((n.activity.rstrip(".") for n in self.present if n.id == beside), "")
            self.narrate(f"{elapsed}{feel} Tell the quiet the two of them share: where they are, and what {self.company_label(self.acting, beside)} does "
                         f"with it{f' (now: {at})' if at else ''}. Nobody speaks.", text)
        else:
            self.narrate(f"{elapsed}{feel} Describe the player resting and the passing of time, then the scene now, "
                         "mentioning at most two of the people present.", text)
        if sleeping:
            self.after_sleep()
        self.rest_quirks(sleeping)
        if self.player_of(self.acting).party and not beside:       # (f1108) a quiet kept with somebody is not talked through by the rest
            self._banter_due = "rest"
        if beside:
            self.company_quiet(self.acting, text, intent)

    def wait_length(self, intent: ActionIntent, text: str) -> int | None:
        """(f844) A wait's length in minutes from the reader's step, used only as far as the line's own words back it (clock.backs):
        a clock hour named is waited to (f687); a length stated, the reader's (a note when the engine values the words otherwise, never
        in their place), or the engine's own value of them when the reader gave none; a wait until something that is no length, None
        (asked). No length stated: a line that only sleeps sleeps until morning at evening or night, and by day is asked how long; any
        other wait is the default, whatever the reader said."""
        from engine import observation_answers, world_improv
        if observation_answers.mode() in ("engine", "composed") and hasattr(intent, "wait_source"):
            source = intent.wait_source.strip()
            result = clock.sourced_wait(text, source, self.minutes)
            if result is not None:
                return result
            if source or intent.wait_minutes or intent.wait_until or clock.backs(text):
                return None
        named = clock.hour_named(text)
        if named:                                          # (f687) "until eight in the morning": the hour named, not the period's start
            return clock.minutes_until_hour(self.minutes, *named)
        kind = clock.backs(text)
        if kind == "until":
            return None
        if kind == "length":
            given = clock.minutes_until(self.minutes, intent.wait_until) if intent.wait_until else int(intent.wait_minutes or 0)
            own = clock.exact(text, self.minutes)
            if given > 0 and own is not None and own != given:   # (f844) counted later, never put in the reader's place
                note = {"rule": "length_read_otherwise", "before": f"reader {given}", "after": f"words {own}"}
                self.__dict__.setdefault("repairs", []).append(note)
                turnlog.repair_noted(note)
            return given if given > 0 else clock.stated(text, self.minutes)
        if world_improv.is_rest(text):
            late = clock.period(self.minutes) in ("evening", "night", "deep night")
            return clock.minutes_until(self.minutes, "morning") if late else None       # (f844) a sleep by day: asked how long
        return clock.wait_rule("default_minutes")

    def rest_length(self, text: str) -> int:
        """(f844) The engine's own length of a rest a line asks for, as f656 had it (rest_asked): until the hour or the time of day it
        names, else at night until morning, else time_words.yaml wait rest_minutes; at most the longest wait, as before."""
        named = clock.hour_named(text)
        if named:
            got = clock.minutes_until_hour(self.minutes, *named)
        else:
            asked = self.rest_asked(text)
            got = clock.minutes_until(self.minutes, asked.wait_until) if asked.wait_until else asked.wait_minutes
        return max(1, min(got, clock.wait_rule("longest_minutes")))

    def rest(self, text: str) -> None:
        """(f844) The rest a line asks for, read as an act of its own or claimed by a room bought (f656): the engine's length, as before."""
        self.on_wait(ActionIntent(kind="wait"), text, length=self.rest_length(text))

    def answered_wait(self, asked: dict, length: int, how: str = "") -> bool:
        """(f844) The wait the question was about, run once answered, as a step of its own (what a refusal names)."""
        step = ActionIntent(kind="wait", summary="wait", target=asked["data"].get("beside") or "")
        step._beside = step.target                         # (f1103) the person it was to be spent with
        self.step, self.plan_now = step, [step]
        try:
            self.on_wait(step, asked["data"].get("text") or "", length=length, how=how)
        finally:
            self.step = None
        return True

    def hours_answered(self, text: str) -> int | None:
        """(f844) The length a line gives "How many hours?": a bare answer ("three hours, I guess", "until dawn", "1.5"), or a line
        that opens on a wait or a sleep and states one ("I wait three hours", "I'll sleep until dawn"). None for anything else."""
        got = clock.said_hours(text, self.minutes)
        return got if got is not None or not questions.opens_on_wait(text) else clock.stated(text, self.minutes)

    def no_length_wait(self, text: str) -> bool:
        """(f844) A line that only waits or sleeps and gives no length ("I sleep", "I go upstairs to sleep"): at "How many hours?" it
        keeps the question as it is, asked once, rather than letting it go and asking it again."""
        from engine import actions, world_improv
        before, to, purpose = text.lower().rpartition(" to ")
        deed = questions.told_now(before) if to else None
        going_to_bed = deed and deed[0] in actions.BY_KIND["move"].words and questions.opens_on_wait(purpose) and world_improv.is_rest(purpose)
        return self.hours_answered(text) is None and (questions.opens_on_wait(text) or going_to_bed) \
            and clock.backs(text) != "length"

    def claims_wait_hours(self, asked: dict, text: str) -> bool:
        """(f844) The question's own claim before f833's rule: a line that answers it (hours_answered), or a wait or a sleep with no
        length (no_length_wait). Every other line, a deed that names a length among them ("I walk for three hours"), is the rule's."""
        return self.hours_answered(text) is not None or self.no_length_wait(text)

    def claims_wait_long(self, asked: dict, text: str) -> bool:
        """(f844) A line that only sleeps or waits ("I'll sleep", "I'll stay up") answers "Sleep or wait?" before f833's rule reads it
        as a deed of its own."""
        return bool(questions.wait_answer(text))

    def on_answer_wait_hours(self, asked: dict, text: str):
        """(f844) The answer to "How many hours?": a figure or a counting word, alone or with a unit, or a length the line states
        (clock.said_hours); the wait then meets its bounds and its own question. Anything else is no answer: let go, read as new."""
        if asked["data"].get("actor") != self.acting:
            return None
        minutes = self.hours_answered(text)
        if minutes is None and self.no_length_wait(text):    # (f844) the same question, asked once: no let-go line before it
            self.ask_next("wait_hours", asked.get("question") or questions.wait_line("how_long", self.store.meta.turn), data=asked["data"])
            return True
        return None if minutes is None else self.answered_wait(asked, minutes)

    def on_answer_wait_long(self, asked: dict, text: str):
        """(f844) The answer to "Sleep or wait?": a word of sleep sleeps the span, a word of waiting waits it awake (questions.py
        wait_answer); anything else is no answer: let go, read as new."""
        d = asked["data"]
        if d.get("actor") != self.acting:
            return None
        how = questions.wait_answer(text)
        return self.answered_wait(asked, int(d["minutes"]), how) if how else None

    def told(self, kind: str, **facts) -> None:
        """(f661) A line for the player of what the engine decided beside what they asked (engine/told.py), drawn by the turn."""
        from engine import told
        console.note(told.say(kind, self.store.meta.turn, **facts))

    def rest_asked(self, text: str) -> ActionIntent:
        """(f656) The rest a line asks for: until the time of day it names, else at night until morning, else (f844) an hour's rest by day (time_words.yaml wait rest_minutes)."""
        labels = sorted({label for _, label in clock.PERIODS}, key=len, reverse=True)
        m = re.search(r"\b(?:until|till|til)\s+(?:the\s+)?(" + "|".join(map(re.escape, labels)) + r")\b", (text or "").lower())
        if m:
            return ActionIntent(kind="wait", wait_until=m.group(1))
        late = clock.period(self.minutes) in ("evening", "night", "deep night")
        return ActionIntent(kind="wait", wait_until="morning" if late else "", wait_minutes=0 if late else clock.wait_rule("rest_minutes"))

    def on_other(self, intent: ActionIntent, text: str) -> None:
        """(f321) What the interpreter could not name is an improvisation: read for what it is after, rolled, and made true either way."""
        from engine import world_improv
        if self.camp_asked(text) and not world_improv.is_rest(text):
            self.make_plain_camp()                         # (f716) "We make camp.": anyone's to make in the wilds, never a gamble
            return
        if self.camp_asked(text):
            self.rest(text)                                # (f716) "...and sleep": the sleep makes the camp first
            return
        if world_improv.is_rest(text) and len(re.findall(r"[a-z']+", text.lower())) <= 12:
            self.rest(text)
            return                                          # (f386) a line that only goes to sleep is a rest, not a gamble rolled as hiding
        spot = features.spot_of(self)
        if spot is not None and features.can_read(spot, self.acting) and \
                any(w in f"{intent.summary} {text}".lower().split() for w in self.CLUE_WORDS) and self.search_part(intent, text, reading=True):
            return                                          # (f395) reading the marks where the player stands: what the part holds
        from engine import act
        act.act(self, self.acting, intent.summary or text, text, giver=self.acting)   # (f603) the one ruling outside combat

    def rule_on_sought(self, intent: ActionIntent, text: str) -> str:
        """(f882) A search or a forage whose subject no rule of theirs covers goes to the act's one ruling, as on_other's line does.
        Returns the act's degree, "" when it was not made (refused, warned or waiting)."""
        from engine import act
        degree = act.act(self, self.acting, intent.summary or text, text, giver=self.acting)
        if not getattr(intent, "_improv_unsettled", False) and getattr(intent, "kind", "") not in TIME_COST:
            self.advance(TIME_COST["other"])               # (f882) what the turn's dispatch charges the same act as "other"
        return degree


from scenes import intercepts as _intercepts                                     # noqa: E402
WorldScene.INTERCEPT_TABLE = _intercepts.gather(WorldScene)                     # declared by the mixins, run in order by handle()
WorldScene.REPAIR_TABLE = plan_repairs.gather(WorldScene)                        # the plan repairs, declared the same way, run in order by repair()
actor.install(WorldScene)                                                        # (f631) its names for the fields of the turn's context
