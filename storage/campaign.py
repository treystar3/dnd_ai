"""Campaign persistence. Everything generated during play is written here and becomes canon.

One SQLite file per campaign, saves/<campaign>/campaign.db:
    kv      the small blobs, one row each: campaign (name, seed, clock), player, world_state, dungeons, arcs, discoveries,
            legendaries, combat, story
    places  one row per place the player has touched: id, json
    npcs    one row per person: id, json, and beside the json the few fields the game queries (name, role, location, tier,
            met_player, gone, motive, trust, mood, away_until...), so finding "everyone the player has met who is not here" is one
            indexed query instead of reading every file

Every record body is JSON in a text column, so a save stays readable with any SQLite browser (or export_json() writes it out as
files). Each save call is its own transaction; transaction() groups several. The schema has a version (PRAGMA user_version) and
storage/migrations.py carries it forward. A folder in the one-file-per-record layout from before the database is refused (OldLayout)
and left as it was.

The rest of the game only talks to CampaignStore."""

from __future__ import annotations

import contextvars
import hashlib
import json
import os
import random
import sqlite3
import threading
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field, PrivateAttr, model_validator

import config
from storage import input_outcomes
from storage.playerstable import FIRST, TablePlayers

from core.models import Item, Character, PublicPersona
from npc.models import NPC, Memory

# (f741) The one name of the saves folder, read when it is used. MERAVIA_SAVES names a test's own (a player never sets it)
SAVES_DIR = Path(os.environ.get("MERAVIA_SAVES") or "saves")
DB_NAME = "campaign.db"


class CampaignMeta(BaseModel):
    name: str
    seed: int
    day: int = 1
    turn: int = 0
    minutes: int = 0
    created: str
    steps: int = 0          # (f439) inputs taken, a pane's command with the rest: which input an operation is of, and a command's own dice
    story_steps: int = -1   # (f639) lines of the story taken: what a line's dice start from, so a pane looked at moves none of them

    @model_validator(mode="after")
    def _story_from_inputs(self):
        if self.story_steps < 0:                # (f639) a save from before goes on from its one count: no key it has had is met again
            self.story_steps = self.steps
        return self


class PlaceState(BaseModel):
    workshop_offcut_born: bool = Field(default=False, exclude_if=lambda value: not value)
    id: str
    chalk_doors: dict[str, dict] = Field(default_factory=dict, exclude_if=lambda value: not value)
    populated: bool = False
    roster: list[str] = []
    residents: list[str] = []
    first_visit_day: int | None = None
    marks: list[str] = []          # lasting changes the player made here (marked trees, a hidden cache...)
    ground: list[dict] = []        # items left here: {"item": Item data, "minute": when it was left}
    carcasses: list[dict] = []     # fallen creatures not yet skinned: {"creature", "level", "minute"}
    board: list[dict] = []         # guild contracts posted here
    extra_roles: dict[str, int] = {}  # people the world has brought here (arrivals), generated on the next visit
    hidden: list[dict] = []        # story objects the player went looking for here: {"name", "description", "worth", "taken"}
    locks: list[dict] = []         # locked rooms and containers here: {"id", "name", "quality", "owner", "state", "jam", "change_day"}
    bodies: list[dict] = []        # the fallen here, for Speak with a Corpse: {"creature", "name", "level", "category", "minute", "carried", "asked"}
    board_day: int = -1
    memory: list[dict] = []        # (f317) a town's memory of the matters that ended here: {"text", "minute"}; the truth layer gives it to every speaker
    moment: dict = {}              # (f348) something going on here now (engine/moments.py): {"id", "title", "since", "until", "line", "doings", "visitor", "end"}
    moment_last: int = -1          # (f348) the minute the last moment here began (the cooldown counts from it)
    moment_roll: str = ""          # (f348) "day:period" of the last roll here: stepping out and back in rolls nothing new


class PlayerState(BaseModel):
    _host_row: tuple[str, str] | None = PrivateAttr(default=None)
    character: Character
    location: str
    quarry_ref: str = Field(default="", exclude_if=lambda value: not value)
    mercy_ref: str = Field(default="", exclude_if=lambda value: not value)
    public_persona: PublicPersona | None = Field(default=None, exclude_if=lambda value: value is None)
    room: str = ""            # place id of a rented room
    room_until: int = -1      # game minute the rental ends
    stash: list[Item] = []    # the item box, reachable from any place with storage
    commissions: list[dict] = []   # gear ordered from crafters: {npc, npc_name, item, ready}
    guild_rank: str = ""           # "" until they join; then F, E, D, C, B, A or S
    guild_done: dict[str, int] = {}  # guild contracts completed, by letter
    quests: list[dict] = []        # contracts and personal requests taken on (see engine/quests.py)
    hunt: dict | None = None       # (c104) one encountered group, as tracks or in sight, for this character
    delve: dict | None = None      # inside a dungeon: {"dungeon", "floor", "chamber", "rest"}
    spot: str = ""                 # (f394) the part of the place the player stands at (a feature's ref, engine/features.py), or "" anywhere
    deed_arrival: tuple[str, str] | None = Field(default=None, exclude_if=lambda value: value is None)
    reputation: dict[str, int] = {}  # how each town regards the player, -100..100
    visited: list[str] = []        # places the player has been
    last_in: dict[str, int] = {}   # (f331) town id -> the game minute the player last left it, for "since you were last here"
    audiences: dict[str, int] = {}  # (f320) places whose door has been opened to the player: place -> game minute it shuts (engine/court.py)
    heard: list[str] = []          # places the player has heard of (named by someone, in a contract) without having been there
    free_room_day: int = -1        # Sing for Your Supper: a room is owed tonight
    outlaw_rep: int = 0            # how outlaws regard you (-100..100): what you do with those you beat
    prisoners: dict[str, dict] = {}  # captives you hold, by npc id: {"deal", "arc", "node", "tip", "asked"}
    homes: dict[str, dict] = {}    # houses bought, by town id: {"day", "upgrades": [...], "last_garden", "last_hearth"}
    relics_bought: list[str] = []  # named relics already bought (one of each exists)
    party: list[dict] = []         # hired adventurers with you: {"id", "name", "role", "level", "blurb", "arc"} (engine/party.py)
    party_mode: str = "with"       # "with" - they move and fight beside you; "hold" - they wait outside a camp and come when the alarm rings
    party_hold_at: str = ""        # (f392) where the party was told to hold back: they fall in again when the player leaves it
    owned: dict[str, list[str]] = {}   # (f392) what is someone's in this save, the dead's included: habit, target, detail, secret (engine/quirks.py)
    party_used: list[str] = []     # roster ids already hired or lost, so they do not reappear
    party_relations: dict = {}     # how two hires are with each other: "idA|idB" -> {"score", "dynamic", "day"} (engine/party.py)
    party_last_fight: dict = {}    # the last fight the party was in: {"minute", "won", "hard", "hurt": [names], "carried": [names]}
    titles: list[str] = []         # honorifics earned by ending campaigns and cataclysms
    goddess_said: list[str] = []   # (f349) what Orenna said on each return to the Threshold, so she never opens the same way twice
    mounts: list[dict] = []        # mounts owned: {"id", "name", "speed", "stamina"} (see data/rules/events.yaml)
    mount: str = ""                # id of the mount ridden, if any
    field: dict = {}               # field-ability state (scenes/field_actions.py): cd, camp, haste, edge, shadow, scouted, lit, shows
    heat: dict[str, dict] = {}     # how wanted you are, by town id: {"heat", "day"} (engine/law.py)
    standing: dict[str, dict] = {}   # how the groups of each town regard you, hidden: town -> group -> [value, day] (engine/standing.py)
    standing_told: dict[str, dict] = {}   # (f431) the word last said for each: town -> group -> word, so it is said again only when it changes
    orenna: dict = {}                    # progress of the quest Orenna (engine/orenna.py)
    mentor: dict = {}                    # progress of the mentor's first contract (engine/mentor.py)
    trial: dict = {}                     # the trial of rank (scenes/trial_actions.py): pending rank, examiner, tries, wait_until, told_day
    standing_seen: dict[str, dict] = {}  # deed news already felt in far towns: news id -> town -> {group: change}
    confronted: dict[str, int] = {}  # town id -> the last day guards stopped you there
    road: dict | None = None       # stopped on the road: {"id", "from", "to", "place", "log", "text", "resume", "won"}
    carried: list[dict] = Field(default_factory=list, exclude_if=lambda value: not value)   # (f875) facts no passage told yet: {id, say, town, coin, visible_to}


@dataclass
class NPCRow:
    """The few fields of a person the game looks people up by, read straight from the index columns: no file, no validation. Enough
    to list, filter and name someone; load_npc() for the whole record."""
    id: str
    name: str
    epithet: str
    name_known_to_player: bool
    role: str
    location: str
    tier: str
    met_player: bool
    gone: str
    motive: str
    trust: int
    mood: str
    away_until: int
    heard_of: bool
    protected: bool

    def label(self, who: str = "") -> str:
        """(f480) By the index alone: the name once any character knows it (the aggregate column), whoever `who` is. One of the call
        sites that read as though there were one player (tools/sim/regard_480_test.py names them); load_npc(...).label(who) for one
        character's view."""
        return self.name if self.name_known_to_player else (self.epithet or f"the {self.role.replace('_', ' ')}")


NPC_COLUMNS = ("name", "epithet", "name_known_to_player", "role", "location", "tier", "met_player", "gone", "motive", "trust", "mood",
               "away_until", "heard_of", "protected")


def _npc_index(npc: NPC) -> dict:
    """(f480) The index columns keep their names and hold the aggregate over every character's view (engine/regard.py aggregate): met by
    any, the highest trust, the name known to any, heard of by any. With one character, that character's view, as before."""
    from engine import regard
    agg = regard.aggregate(npc)
    return {"name": npc.name, "epithet": npc.epithet, "name_known_to_player": int(agg["name_known"]), "role": npc.role,
            "location": npc.location, "tier": npc.tier, "met_player": int(agg["met"]), "gone": npc.gone, "motive": npc.motive,
            "trust": agg["trust"], "mood": npc.mood, "away_until": npc.away_until, "heard_of": int(agg["heard_of"]),
            "protected": int(npc.protected)}


class SaveRefused(Exception):
    """(f640) The save is not opened, and its message is the line the player reads; the home page comes back."""


class SaveTooNew(SaveRefused):
    """The save was made by a newer build than this one: opening it here could misread or damage it."""


class SaveNotMigrated(SaveRefused):
    """(f640) A step that brings an older save forward failed: its writes were taken back, the steps before it stand, the file is
    closed. A copy from before this try's first step is in the save's backups."""


# (f640) what the player reads then
NOT_MIGRATED = ("This save could not be brought up to this version of the game, so it was not opened. A copy of it from before the "
                "attempt is in its backups folder. You can start a new game.")


class OldLayout(Exception):
    """(f744) A folder in the one-file-per-record layout from before the database: no step brings it forward, so it is not opened. Read
    by a developer: the home page lists only folders with a database."""


# (f744) what a save of that layout held, named as export_json names them: a folder with any of it and no database is refused
OLD_LAYOUT = ("campaign.json", "player.json", "world_state.json", "dungeons.json", "arcs.json", "discoveries.json", "legendaries.json",
              "combat.json", "story.json", "places", "npcs")


BACKUPS_KEPT = 3
JOURNAL_KEEP = 6000          # event_log rows kept: the oldest go once past this (the trail, not the state; checked every JOURNAL_CHECK rows)
JOURNAL_CHECK = 500
MEMORY_WINDOW = 24           # how many of a person's memories their record carries: every defining one (importance 3), then the newest
MEMORY_DEFINING = 3

SCHEMA_V2 = """
CREATE TABLE IF NOT EXISTS npc_memory (
    id INTEGER PRIMARY KEY, npc_id TEXT NOT NULL, day INTEGER NOT NULL, turn INTEGER NOT NULL DEFAULT -1,
    kind TEXT NOT NULL DEFAULT 'event', importance INTEGER NOT NULL DEFAULT 1, text TEXT NOT NULL, forgotten INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS npc_memory_who ON npc_memory (npc_id, day);
CREATE INDEX IF NOT EXISTS npc_memory_weight ON npc_memory (npc_id, importance);
CREATE TABLE IF NOT EXISTS event_log (
    seq INTEGER PRIMARY KEY, minute INTEGER NOT NULL, kind TEXT NOT NULL, actor TEXT NOT NULL DEFAULT '', target TEXT NOT NULL DEFAULT '',
    text TEXT NOT NULL DEFAULT '', data TEXT NOT NULL DEFAULT '{}', action TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS event_log_actor ON event_log (actor, seq);
CREATE INDEX IF NOT EXISTS event_log_target ON event_log (target, seq);
"""

SCHEMA_V3 = """
CREATE TABLE IF NOT EXISTS entities (
    ref TEXT PRIMARY KEY, kind TEXT NOT NULL, state TEXT NOT NULL DEFAULT '', place TEXT NOT NULL DEFAULT '',
    owner TEXT NOT NULL DEFAULT '', deadline INTEGER NOT NULL DEFAULT 0, json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS entities_kind ON entities (kind, state);
CREATE INDEX IF NOT EXISTS entities_owner ON entities (owner, state);
CREATE INDEX IF NOT EXISTS entities_place ON entities (place, state);
"""

SCHEMA_V1 = """
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, json TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS places (id TEXT PRIMARY KEY, json TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS npcs (
    id TEXT PRIMARY KEY, json TEXT NOT NULL,
    name TEXT NOT NULL DEFAULT '', epithet TEXT NOT NULL DEFAULT '', name_known_to_player INTEGER NOT NULL DEFAULT 0,
    role TEXT NOT NULL DEFAULT '', location TEXT NOT NULL DEFAULT '', tier TEXT NOT NULL DEFAULT 'background',
    met_player INTEGER NOT NULL DEFAULT 0, gone TEXT NOT NULL DEFAULT '', motive TEXT NOT NULL DEFAULT '',
    trust INTEGER NOT NULL DEFAULT 50, mood TEXT NOT NULL DEFAULT '', away_until INTEGER NOT NULL DEFAULT -1,
    heard_of INTEGER NOT NULL DEFAULT 0, protected INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS npcs_location ON npcs (location, gone);
CREATE INDEX IF NOT EXISTS npcs_met ON npcs (met_player, gone);
CREATE INDEX IF NOT EXISTS npcs_role ON npcs (role, gone);
"""


class StaleOperation(RuntimeError):
    """(f462) An operation tried to commit over a record revision it had not seen: another writer committed meanwhile."""


class StalePlayer(StaleOperation):
    """A prepared operation no longer owns the actor row it read."""


class RowLost(StalePlayer):
    """(f921) The character's save row now holds another character, or none: the sitting ends (scenes/world.py row_lost)."""


def _refresh_fields(live, old, new):
    # (c198) Rebase only fields another writer changed; preserve this scene's pending work on other fields.
    for name in type(old).model_fields:
        previous, updated, current = getattr(old, name), getattr(new, name), getattr(live, name)
        if previous == updated:
            continue
        if isinstance(previous, BaseModel) and type(previous) is type(updated) is type(current):
            _refresh_fields(current, previous, updated)
        else:
            setattr(live, name, updated)


class WriteOutsideOperation(RuntimeError):
    """(f462) With the write fence armed, a row was written outside any operation (CampaignStore.in_operation)."""


WRITES = ("INSERT", "UPDATE", "DELETE", "REPLACE")


class _Guarded:
    """(f462) The database handle behind the store, with the write fence on it: once armed (arm(True), by the executor for the life of a
    line, f463), a row written outside any operation (in_operation) is a fault, WriteOutsideOperation, except under exempt() (mark_shown:
    what is left to show is no state). Reads, BEGIN, COMMIT, ROLLBACK and DDL pass; everything else on the handle (backup, close) is the
    connection's own. Nothing arms it in this feature."""

    def __init__(self, db, store):
        self._db, self._store = db, store

    def execute(self, sql, *args):
        s = self._store
        if sql.lstrip().split(None, 1)[0].upper() in WRITES:
            if s._armed and s._in_operation == 0 and s._exempt == 0:
                raise WriteOutsideOperation(f"{sql.lstrip().split(None, 1)[0]} outside any operation, with the write fence armed")
            s._writes += 1                                     # (f470) counted: an operation that wrote nothing may end void
        return self._db.execute(sql, *args)

    def __getattr__(self, name):
        return getattr(self._db, name)


class CampaignStore:
    turn_check = None
    _purse_check = None
    _purse_transaction = None

    def __init__(self, root: Path, meta: CampaignMeta, db: sqlite3.Connection):
        self.root = root
        if os.environ.get("MERAVIA_CHECK_TURNS"):
            from tools.turn_purse import begin_transaction
            from tools.turn_state import check_world
            self.turn_check = check_world
            self._purse_check = begin_transaction
        self.shop_scope = hashlib.sha256(os.fsencode(os.path.normcase(root.resolve()))).hexdigest()  # (c131) a copied slot issues its own buttons
        self.meta = meta
        self._db = _Guarded(db, self)
        self._lock = threading.RLock()
        self._owner_lock = None
        self._depth = 0
        self._player_versions = {}     # (c198) A speculative save must give its actor's version back with a rolled-back row.
        self._shared_actor_rows = None
        self.contract_pilot = False
        self.contract_discovery = False
        self._armed = False            # (f462) the write fence
        self._in_operation = 0         # (f462) operations open (the executor's, f463)
        self._exempt = 0               # (f462) writes the fence lets through (mark_shown)
        self._writes = 0               # (f470) rows written since the store opened: an operation compares before and after
        self._later: list = []         # (f470) people a read filled in outside any operation, saved by the next (save_npc_later)
        from storage.worldtables import TableWorld
        self._world = TableWorld(self)   # (f589) the world's state behind one seam (engine/worldstate.py reads through it)
        self._players = TablePlayers(self)   # (f638) where the characters' records are kept (storage/playerstable.py)
        self._player_row = contextvars.ContextVar("campaign_player_row", default=FIRST)
        self.input_outcomes = input_outcomes.InputOutcomes(self)
        self.fight_watch = {"count": 0, "last": []}   # (f760) the suite's notes of a fight out of step with its row (scenes/world.py watch_fight)

    # ---------- opening ----------

    @classmethod
    def open_or_create(cls, name: str, saves_dir: Path | None = None, *, owner: bool = False) -> "CampaignStore":
        root = Path(saves_dir or SAVES_DIR) / name
        path = root / DB_NAME
        old = [] if path.exists() else [n for n in OLD_LAYOUT if (root / n).exists()]
        if old:                                           # (f744) before anything is made in it
            raise OldLayout(f"{root} holds a save in the file layout from before the database ({', '.join(old)}) and no {DB_NAME}. "
                            "This build does not read that layout, so the folder was left as it was.")
        lock = None
        if owner:
            from llm.runtime import ALREADY_OPEN, GameLock
            lock = GameLock(root)                              # (c138) Only a live campaign owner may reconcile unfinished inputs.
            if not lock.acquire():
                raise SaveRefused(ALREADY_OPEN)
        try:
            store = cls._open(name, root, owner)
        except BaseException:
            if lock is not None:
                lock.release()
            raise
        store._owner_lock = lock
        return store

    @classmethod
    def _open(cls, name: str, root: Path, owner: bool) -> "CampaignStore":
        path = root / DB_NAME
        root.mkdir(parents=True, exist_ok=True)
        fresh = not path.exists()
        db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)      # autocommit; transaction() groups writes
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL" if owner else "PRAGMA synchronous=NORMAL")
        store = cls(root, CampaignMeta(name=name, seed=0, created=""), db)
        from storage import migrations, playerstable, worldtables
        if fresh:                                         # a new database is created whole at the current schema and marked current;
            db.executescript(SCHEMA_V1)                   # an older one is brought forward step by step below (storage/migrations.py)
            db.executescript(SCHEMA_V2)
            db.executescript(SCHEMA_V3)
            db.executescript(worldtables.DDL + playerstable.DDL)   # (f640) the world's lists and the players, as v17 makes them
            input_outcomes.install(store)
            migrations.typed_memory(store)                # (f478) memories typed, as v10 makes them on an older save
            store.set_version(migrations.CURRENT)
        elif store.version > migrations.CURRENT:
            have = store.version
            db.close()
            raise SaveTooNew(f"This save was made by a newer version of the game (save v{have}, this build reads up to v{migrations.CURRENT}). "
                             "Update the game to play it.")
        row = store._kv("campaign")
        if row is None:
            store.meta = CampaignMeta(name=name, seed=random.SystemRandom().randrange(2**31), created=datetime.now(timezone.utc).isoformat())
            store.save_meta()
        else:
            store.meta = CampaignMeta.model_validate(row)
        try:
            migrations.run(store)                         # an older database is brought forward here, and only here (a backup is taken first)
            if db.execute("SELECT 1 FROM entities WHERE kind = 'feature' "
                          "AND json_extract(json, '$.data.interview_contact') IS NOT NULL LIMIT 1").fetchone():
                store._index_interview_sources()
            import config
            if fresh and config.ACTION_CONTRACT_PILOT:
                from storage import contract_pages
                with store.transaction():
                    contract_pages.install(store)
                    store._put("action_contract_version", "1")
                    store._put("action_contract_discovery", json.dumps(config.ACTION_CONTRACT_DISCOVERY))
            store.contract_pilot = store._kv("action_contract_version") == 1
            if store.contract_pilot:
                store.contract_discovery = store._kv("action_contract_discovery") is not False
                from storage import action_programs
                with store.transaction():
                    action_programs.install(store)
            if config.LODGING_AGREEMENTS:
                db.execute("CREATE INDEX IF NOT EXISTS agreement_object ON entities "
                           "(json_extract(json, '$.data.terms.objective.target_ref'), "
                           "json_extract(json, '$.data.terms.objective.incarnation')) WHERE state IN ('offered','active')")
        except migrations.StepFailed as e:                # (f640) the player is told; a fault that is no step's stays a fault
            db.close()
            raise SaveNotMigrated(NOT_MIGRATED) from e
        except Exception:
            db.close()
            raise
        return store

    def backup(self, label: str = "") -> Path:
        """A copy of the whole database as it is now, under backups/; the oldest beyond BACKUPS_KEPT are dropped."""
        folder = self.root / "backups"
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / f"campaign_{label or 'copy'}_{datetime.now(timezone.utc):%Y%m%d_%H%M%S}.db"
        with self._lock:
            out = sqlite3.connect(dest)
            try:
                self._db.backup(out)
            finally:
                out.close()
        old = sorted(folder.glob("campaign_*.db"), key=lambda p: p.stat().st_mtime)
        for p in old[:-BACKUPS_KEPT]:
            p.unlink(missing_ok=True)
        return dest

    def close(self) -> None:
        with self._lock:
            try:
                self._db.close()
            finally:
                if self._owner_lock is not None:
                    self._owner_lock.release()
                    self._owner_lock = None

    @property
    def version(self) -> int:
        return int(self._db.execute("PRAGMA user_version").fetchone()[0])

    def set_version(self, v: int) -> None:
        self._db.execute(f"PRAGMA user_version = {int(v)}")

    def execute(self, sql: str, args: tuple = ()) -> None:
        """For migrations: a statement run on the database as it is (a new table, an index, a column)."""
        with self._lock:
            self._db.execute(sql, args)

    @contextmanager
    def transaction(self):
        """Group several saves into one all-or-nothing write (a whole turn, say). Nested use joins the outer one."""
        with self._lock:
            if self._depth == 0:
                self._db.execute("BEGIN")
            self._depth += 1
            observed = None
            try:
                if self._depth == 1 and self._purse_check is not None:
                    observed = self._purse_transaction = self._purse_check(self)
                yield
                if observed is not None:
                    observed.seal(self)
            except BaseException:
                self._depth -= 1
                if self._depth == 0:
                    self._db.execute("ROLLBACK")
                    for player, version in self._player_versions.values():
                        player._host_row = version
                    self._player_versions.clear()
                raise
            else:
                self._depth -= 1
                if self._depth == 0:
                    self._db.execute("COMMIT")
                    self._player_versions.clear()
            finally:
                if observed is not None:
                    self._purse_transaction = None

    # ---------- the small blobs ----------

    def _kv(self, key: str):
        with self._lock:
            row = self._db.execute("SELECT json FROM kv WHERE key = ?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    def _kv_text(self, key: str) -> str | None:
        with self._lock:
            row = self._db.execute("SELECT json FROM kv WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def _put(self, key: str, text: str) -> None:
        with self._lock:
            self._db.execute("INSERT INTO kv (key, json) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET json = excluded.json", (key, text))

    def _drop(self, key: str) -> None:
        with self._lock:
            self._db.execute("DELETE FROM kv WHERE key = ?", (key,))

    def save_meta(self) -> None:
        self._put("campaign", self.meta.model_dump_json())

    def reload_meta(self) -> None:
        """The clock and turn count as the database has them: after a rollback, what the scene advanced in memory is taken back too."""
        text = self._kv_text("campaign")
        if text:
            self.meta = CampaignMeta.model_validate_json(text)

    # ---------- (f392) the registry: who someone is and what has become of them ----------

    def _index_interview_sources(self) -> None:
        # (c157) Index only a campaign containing a source, including sources from earlier pilot saves.
        self._db.execute("CREATE INDEX IF NOT EXISTS feature_interview_contact ON entities "
                         "(json_extract(json, '$.data.interview_contact')) WHERE kind = 'feature' "
                         "AND json_extract(json, '$.data.interview_contact') IS NOT NULL")

    def save_entity(self, e) -> None:
        with self._lock, self.transaction():
            if e.kind in {"shared_support", "folio_kit", "ferry"}:
                self._shared_actor_rows = None
            if e.kind == "feature" and e.data.get("interview_contact"):
                self._index_interview_sources()
            self._db.execute("INSERT INTO entities (ref, kind, state, place, owner, deadline, json) VALUES (?, ?, ?, ?, ?, ?, ?) "
                             "ON CONFLICT(ref) DO UPDATE SET kind = excluded.kind, state = excluded.state, place = excluded.place, "
                             "owner = excluded.owner, deadline = excluded.deadline, json = excluded.json",
                             (e.ref, e.kind, e.state, e.place, e.owner, int(e.deadline), e.model_dump_json()))

    def next_object_incarnation(self) -> int:
        """An immutable instance number allocated inside the binding offer's transaction (c155)."""
        with self._lock:
            if not self._depth:
                raise RuntimeError("binding an object requires an open transaction")
            return int(self._db.execute(
                "INSERT INTO kv(key, json) VALUES ('object_incarnation', '1') "
                "ON CONFLICT(key) DO UPDATE SET json = CAST(kv.json AS INTEGER) + 1 RETURNING json"
            ).fetchone()[0])

    def delete_entity(self, ref: str) -> None:
        """(f481) A registry row removed: a final offer or obligation past its keeping (engine/obligations.py trim)."""
        with self._lock, self.transaction():
            self._db.execute("DELETE FROM entities WHERE ref = ?", (ref,))

    def load_entity(self, ref: str):
        from core.models import Entity
        with self._lock:
            row = self._db.execute("SELECT json FROM entities WHERE ref = ?", (ref,)).fetchone()
        return Entity.model_validate_json(row[0]) if row else None

    def find_entities(self, kind: str = "", state: str | tuple = "", owner: str = "", place: str | tuple = "") -> list:
        """Entities by kind, state and place (one or several), and owner; any left empty is not a condition. Oldest first."""
        from core.models import Entity
        where, args = [], []
        by = "+" if place or owner else ""       # (f1003) a place or an owner is few rows: never the index by kind, the whole world's
        for col, val in ((by + "kind", kind), ("owner", owner)):
            if val:
                where.append(f"{col} = ?")
                args.append(val)
        for col, val in (("place", place), ("state", state)):
            if val:
                vals = (val,) if isinstance(val, str) else tuple(val)
                where.append(f"{col} IN ({', '.join('?' * len(vals))})")
                args += list(vals)
        sql = "SELECT json FROM entities" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY rowid"
        with self._lock:
            return [Entity.model_validate_json(r[0]) for r in self._db.execute(sql, args)]

    def interview_features(self, contacts) -> list:
        """Read the registered sources for the people actually present at this interview."""
        from core.models import Entity
        if not contacts:
            return []
        with self._lock:
            import config
            if not config.INVESTIGATION_EVIDENCE and not self._db.execute(
                    "SELECT 1 FROM sqlite_master WHERE type = 'index' AND name = 'feature_interview_contact'").fetchone():
                return []
            rows = self._db.execute(
                "SELECT json FROM entities WHERE kind = 'feature' AND json_extract(json, '$.data.interview_contact') IN ("
                + ", ".join("?" for _ in contacts) + ") ORDER BY ref", tuple(contacts))
            return [Entity.model_validate_json(row[0]) for row in rows]

    def agreements_on_object(self, ref: str, incarnation: int) -> list:
        """(c154) Removing an object releases its own agreements, wherever its workers have gone."""
        from core.models import Entity
        with self._lock:
            rows = self._db.execute("SELECT json FROM entities WHERE state IN ('offered','active') "
                                    "AND json_extract(json, '$.data.terms.objective.target_ref') = ? "
                                    "AND json_extract(json, '$.data.terms.objective.incarnation') = ?", (ref, incarnation))
            return [Entity.model_validate_json(row[0]) for row in rows]

    def load_world_state(self) -> dict:
        return self._world.load()

    def save_world_state(self, state: dict) -> None:
        self._world.save(state)

    def load_dungeons(self) -> list[dict]:
        return self._kv("dungeons") or []

    def save_dungeons(self, dungeons: list[dict]) -> None:
        self._put("dungeons", json.dumps(dungeons))

    def load_arcs(self) -> dict:
        base = {"arcs": [], "last_end": -10 ** 9}
        got = self._kv("arcs")
        return {**base, **got} if got else base

    def save_arcs(self, data: dict) -> None:
        self._put("arcs", json.dumps(data))

    def load_act_rulings(self) -> dict:
        """(f594) Each character's kept act rulings (engine/act.py), by character id."""
        return self._kv("act_rulings") or {}

    def save_act_rulings(self, data: dict) -> None:
        self._put("act_rulings", json.dumps(data))

    def load_act_pending(self) -> dict:
        """(f596) Each character's acts waiting for their ruling (engine/act.py), by character id."""
        return self._kv("act_pending") or {}

    def save_act_pending(self, data: dict) -> None:
        self._put("act_pending", json.dumps(data))

    def load_fall_warned(self) -> dict:
        """(f623) Where each character was warned a drop would kill them (engine/act.py), by character id: one place each."""
        return self._kv("fall_warned") or {}

    def save_fall_warned(self, data: dict) -> None:
        self._put("fall_warned", json.dumps(data))

    def load_notes_shown(self) -> dict:
        """(f851) The first-time notes each character has been shown (engine/notes.py), by character id: a list of the table's ids."""
        return self._kv("notes_shown") or {}

    def save_notes_shown(self, data: dict) -> None:
        self._put("notes_shown", json.dumps(data))

    def load_discoveries(self) -> dict:
        base = {"places": [], "tracks": [], "leads": []}
        got = self._kv("discoveries")
        return {**base, **got} if got else base

    def save_discoveries(self, data: dict) -> None:
        self._put("discoveries", json.dumps(data))

    def load_invitations(self) -> list:
        return self._kv("invitations") or []

    def save_invitations(self, rows: list) -> None:
        if rows:
            self._put("invitations", json.dumps(rows))
        else:
            self._drop("invitations")

    def load_quarry_evidence(self) -> dict | None:
        return self._kv("quarry_evidence")

    def save_quarry_evidence(self, evidence: dict) -> None:
        self._put("quarry_evidence", json.dumps(evidence))

    def player_exists(self) -> bool:
        return self._players.exists()

    @property
    def active_player_slot(self) -> str:
        """(c182) The physical row follows the bound character even if the first character was renamed."""
        return self._player_row.get()

    @contextmanager
    def character_rows(self, actor_id: str):
        # (c131) A renamed first character still owns the original slot; every other customer owns their own.
        row = actor_id
        record = self._players.text(actor_id)
        if record is None and actor_id != FIRST:
            row, record = FIRST, self._players.text(FIRST)
        if not record or json.loads(record)["character"].get("id", FIRST) != actor_id:
            yield False
            return
        token = self._player_row.set(row)
        try:
            yield True
        finally:
            self._player_row.reset(token)

    def player_text(self, who: str | None = None) -> str | None:
        """(f638) A character's record as it is stored, or None: for a caller that asks only whether it changed."""
        return self._players.text(self._player_row.get() if who is None else who)

    def characters(self) -> list[PlayerState]:
        """(f733) Every character's record the save holds, in the order they were first saved (the one player's today), as written: for
        what is read of them all at once, as the map an open puts back. The acting character's own is load_player's."""
        return [self._player_from_row(slot, raw) for slot in self._players.ids() if (raw := self._players.text(slot))]

    def item_uid_held(self, uid: str, live: list[PlayerState]) -> bool:
        """(c313) Another character can save independently, so both saved and pending items count."""
        from engine import inventory

        def held(player):
            char = player.character
            return any(it.uid == uid for stock in (char.inventory, char.equipment.values(), player.stash) for it in stock)

        with self._lock:
            if any(held(player) for player in live):
                return True
            for slot in self._players.ids():
                raw = self._players.text(slot)
                if raw and uid in raw and held(self._player_from_row(slot, raw)):
                    return True
            # (f1001) A thing left as part of a standing fact is held too.
            facts = self._db.execute("SELECT json FROM entities WHERE kind = 'fact' AND state = 'standing' AND instr(json, ?) > 0", (uid,))
            if any(it["uid"] == uid for (raw,) in facts for it in json.loads(raw)["data"]["items"]):
                return True
            rows = self._db.execute("SELECT json FROM places WHERE instr(json, ?) > 0", (uid,))
            return any(it.uid == uid for (raw,) in rows
                       for it in inventory.ground_items(PlaceState.model_validate_json(raw), self.meta.minutes))

    def other_warrant_heat(self, actor_id: str, alias_prefix: str, town: str, day: int) -> int:
        return self._players.other_warrant_heat(actor_id, alias_prefix, town, day)

    @property
    def versioned_actor_rows(self) -> bool:
        if self.contract_pilot:
            return True
        if self._shared_actor_rows is None:
            with self._lock:
                # (c198) Migration reads the character before it creates the entity registry.
                registry = self._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='entities'").fetchone()
                present = bool(registry and self._db.execute(
                    "SELECT 1 FROM entities WHERE kind IN ('shared_support','folio_kit','ferry') LIMIT 1").fetchone())
                if not self._depth:
                    self._shared_actor_rows = present
                return present
        return self._shared_actor_rows

    def _player_from_row(self, slot, raw):
        player = PlayerState.model_validate_json(raw)
        player._host_row = (slot, raw)  # (c269) a later move can verify the saved base without discarding local edits
        return player

    def load_player(self, who: str | None = None) -> PlayerState:
        slot = self.active_player_slot if who is None else who
        return self._with_hire_memories(self._player_from_row(slot, self.player_text(slot) or ""))

    def _with_hire_memories(self, player: PlayerState) -> PlayerState:
        if self._memory_typed():                     # (f479) each hire's window, from their rows
            from engine import memory
            for m in player.party:
                if m.get("id") and "memories" not in m:
                    m["memories"] = memory.hire_window(memory.records(self, f"hire:{m['id']}"))
        return player

    def player_row_current(self, player: PlayerState) -> bool:
        slot = self.active_player_slot
        return player._host_row == (slot, self.player_text(slot))

    def row_taken_over(self, player: PlayerState) -> bool:
        """(f921) The row this record read now holds another character, or none; False for a record that never read a row."""
        if player._host_row is None:
            return False
        slot, raw = player._host_row
        now = self.player_text(slot)
        return not now or json.loads(now)["character"].get("id", FIRST) != json.loads(raw)["character"].get("id", FIRST)

    def require_current_pack(self, player: PlayerState) -> None:
        from engine import operation
        op = operation.current()
        if op is not None and not op.pack_row_current:
            raise StalePlayer("The character's saved state changed while this action was being prepared.")
        self.require_current_player(player, self.active_player_slot)

    def require_current_player(self, player: PlayerState, slot: str, *, creating: bool = False) -> None:
        seen = player._host_row
        current = self.player_text(slot)
        if seen == (slot, current) or (creating and current is None and (seen is None or seen[0] != slot)):
            return
        raise StalePlayer("The character's saved state changed while this action was being prepared.")

    def refresh_player(self, player: PlayerState) -> None:
        """Read the acting slot before binding input. After binding, a changed row rejects the operation."""
        slot = self.active_player_slot
        with self._lock:
            raw = self.player_text(slot)
            if not raw or player._host_row == (slot, raw):
                return
            old = self._with_hire_memories(PlayerState.model_validate_json(player._host_row[1])) if player._host_row and player._host_row[0] == slot else player
            _refresh_fields(player, old, self.load_player(slot))
            player._host_row = (slot, raw)

    def save_player(self, player: PlayerState, who: str | None = None, *, current: bool = False) -> None:
        """The acting character's record, the first; (f736) another the save holds by its id (`who`), as characters() reads it."""
        with self.transaction():                     # the clock and turn count live beside the player; one without the other lost the time on reload
            slot = self.active_player_slot if who is None else who
            owner = player.character.id
            if self.versioned_actor_rows or current:   # (f921) a save outside any operation checks its row whatever the setting
                self.require_current_player(player, slot, creating=slot in {FIRST, owner})
            body = json.loads(player.model_dump_json())
            if body.get("hunt") is None:
                body.pop("hunt", None)
            from engine import quarry
            if any(p.mechanic in quarry.PERKS for p in player.character.passives):
                from engine import quarry_evidence
                quarry_evidence.keep_owner(self, owner, getattr(player, "quarry_ref", ""))
            if player.public_persona:
                warrants = [r for r in body["heat"].values() if r.get("issued") and r.get("open")]
                if warrants:
                    from engine import world_perks
                    day_only = world_perks.owns(player.character, "nobody")
                    for warrant in warrants:
                        if day_only:
                            warrant["day_only"] = True
                        else:
                            warrant.pop("day_only", None)
            if self._memory_typed():                 # (f479) a hire's memories are rows; the player's record carries none of them
                for m, out in zip(player.party, body.get("party") or []):
                    if m.get("id"):
                        self._save_hire_memories(m, owner)
                    out.pop("memories", None)
                    out.pop("memories_unsaved", None)
            written = self._players.put(body, slot)
            self.save_meta()
            self._player_versions.setdefault(id(player), (player, player._host_row))
            player._host_row = (slot, written)

    def _save_hire_memories(self, member: dict, owner: str) -> None:
        """(f479) A hire's new memories become rows under hire:<id> (the ones culled from the window before they were written too), the
        updated ones are updated in place, and every kind is held to the hire's cap."""
        from engine import memory
        from npc.models import Memory
        holder = f"hire:{member['id']}"
        kinds = set()
        for x in list(member.get("memories_unsaved") or []) + list(member.get("memories") or []):
            r = memory.hire_row(x, owner)
            if "id" not in x:
                m = Memory(**{k: r[k] for k in ("day", "turn", "kind", "importance", "text", "subject", "source", "minute", "times")})
                cur = self._db.execute("INSERT INTO npc_memory (npc_id, day, turn, kind, importance, text, subject, source, about, minute, times) "
                                       "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (holder, m.day, m.turn, m.kind, m.importance, m.text, m.subject,
                                                                                  m.source, r["about"], m.minute, m.times))
                x["id"] = int(cur.lastrowid)
                kinds.add(r["kind"])
            elif x.pop("dirty", False):
                self._db.execute("UPDATE npc_memory SET text = ?, day = ?, importance = ?, times = ? WHERE id = ?",
                                 (r["text"], r["day"], r["importance"], r["times"], int(x["id"])))
        member.pop("memories_unsaved", None)
        for kind in sorted(kinds):
            self._trim(holder, kind)

    # ---- (f460) the question the world is waiting on, if any: a kv row that is there only while one stands (engine/questions.py). In
    # the save rather than on the scene, so a rolled-back turn takes its question back with it and a save closed on a question asks it
    # again when it opens; a row rather than a field of the player, so a save with no question standing dumps as it did.
    # ---- (f485) the conversation under way (scenes/world.py talk_record): a kv row there only while one is, written with the operation
    # that moved it, so it rolls back with that operation and is there again when the save is opened.
    def load_talk(self) -> dict | None:
        return self._kv(self.character_key("talk"))

    def save_talk(self, rec: dict) -> None:
        with self.transaction():
            self._put(self.character_key("talk"), json.dumps(rec, ensure_ascii=False))

    def clear_talk(self) -> None:
        with self.transaction():
            self._drop(self.character_key("talk"))

    # ---- (f759) who came looking and stands in the room until their hour (scenes/world.py visit): a kv row there only while someone does
    def load_visitors(self) -> list:
        return self._kv("visitors") or []

    def save_visitors(self, rows: list) -> None:
        with self.transaction():
            if rows:
                self._put("visitors", json.dumps(rows, ensure_ascii=False))
            else:
                self._drop("visitors")

    # ---- (f761) what the checks and prompts remember of the telling (engine/telling.py): a kv row there only while something is,
    # written with the operation that added to it; not state (storage/statehash.py NOT_STATE_ROWS)
    def load_telling(self) -> dict | None:
        try:
            got = self._kv("telling")
        except ValueError:
            return None
        return got if isinstance(got, dict) else None

    def save_telling(self, rec: dict) -> None:
        with self.transaction():
            self._put("telling", json.dumps(rec, ensure_ascii=False))

    def clear_telling(self) -> None:
        with self.transaction():
            self._drop("telling")

    @staticmethod
    def _question_owner(question):
        data = (question or {}).get("data", {})
        return (data.get("compound") or {}).get("actor") or data.get("compound_restate") or (data.get("place_effect") or {}).get("actor")

    def _first_question_actor(self):
        # (c181) An untagged question in an older save belongs to the character in its first slot.
        record = self._players.text(FIRST)
        return json.loads(record)["character"].get("id", FIRST) if record else FIRST

    def load_question(self, who=None) -> dict | None:
        question = self._kv("question")
        if who is None:
            return question
        own = self._kv(f"pending_question:{who}")
        if own or not question:
            return own
        return question if (self._question_owner(question) or self._first_question_actor()) == who else None

    def save_question(self, question: dict, who=None) -> None:
        with self.transaction():
            key = "question"
            if who is not None:
                old_owner = self._question_owner(self._kv(key))
                if who != self._first_question_actor():
                    if old_owner == who:
                        self._drop(key)
                    key = f"pending_question:{who}"
                elif old_owner not in (None, who) or self._kv(f"pending_question:{who}"):
                    key = f"pending_question:{who}"
            self._put(key, json.dumps(question, ensure_ascii=False))

    def clear_question(self, who=None) -> None:
        with self.transaction():
            if who and self._kv(f"pending_question:{who}"):
                self._drop(f"pending_question:{who}")
            elif who is None:
                self._drop("question")
            else:
                question = self._kv("question")
                if question and (self._question_owner(question) or self._first_question_actor()) == who:
                    self._drop("question")

    # ---------- (f462) the operation record: the history of what committed, and what of it is left to show; outside the state digest ----------

    def load_deferred(self) -> list:
        """(f469) The optional calls the budget deferred to a later turn: [{kind, data, from_steps}], oldest first. State, in the digest:
        a replay must find the same queue (scenes/world.py defer, run_deferred)."""
        return self._kv("deferred") or []

    def save_deferred(self, rows: list) -> None:
        if rows:
            self._put("deferred", json.dumps(rows, ensure_ascii=False))
        else:
            self._drop("deferred")

    def load_operations(self) -> dict:
        """{"revision": n, "ops": [record, ...]}: the last RETENTION operations committed, oldest first (engine/operation.py)."""
        return self._kv("operations") or {"revision": 0, "ops": []}

    def deeds_for(self, actor_id: str, submission: int) -> list:
        """(c175) Read this actor's own recent action history, within the existing operation retention window."""
        from engine import deed_history
        return deed_history.recent(self.load_operations()["ops"], actor_id, submission)

    def recent_inputs(self, actor_id: str, current: int | None, *, decisions=False) -> list:
        from engine import interpreter_context
        with self.transaction():
            turns = interpreter_context.previous(self.load_operations(), actor_id)
            return interpreter_context.visible(turns, self.unshown(), current, decisions=decisions)

    def inspection_focus(self, actor_id: str, current: int | None) -> str:
        from engine import interpreter_context
        with self.transaction():
            turns = interpreter_context.previous(self.load_operations(), actor_id)
            return interpreter_context.inspection_focus(turns, self.unshown(), current)

    def revision(self) -> int:
        """The record's revision: what an operation reads when it opens, and must still find when it commits."""
        return int(self.load_operations().get("revision") or 0)

    def commit_operation(self, op, *, keep: int | None = None) -> dict:
        """Inside the caller's open transaction: the operation's record appended with the revision bumped, the record trimmed to `keep`
        (engine/operation.py RETENTION["operations"]), and the presentation entry of its held lines, cleared when they are shown
        (mark_shown). Raises StaleOperation, and writes nothing, when the record's revision is not the one the operation saw when it
        opened: another writer committed meanwhile.
        (f762) The meta is not written here: the operation's save_player writes it just before, at every commit."""
        from engine import operation as _op
        if self._depth == 0:
            raise RuntimeError("commit_operation: no transaction is open; an operation commits inside its own")
        rec = self.load_operations()
        at = int(rec.get("revision") or 0)
        if at != op.revision_seen:
            raise StaleOperation(f"operation {op.id} ({op.kind}) saw revision {op.revision_seen}; the record is at {at}")
        rec["revision"] = at + 1
        entry = {**op.record(), "revision": rec["revision"]}
        from engine import interpreter_context
        calls = op.presentation()
        projected = interpreter_context.committed(rec, entry, op.submitted, op.decision, op.passage_source)
        rec["ops"].append(entry)
        keep = int(_op.RETENTION.get("operations") or 200) if keep is None else keep
        if len(rec["ops"]) > keep:
            del rec["ops"][:len(rec["ops"]) - keep]
        self._put("operations", json.dumps(rec, ensure_ascii=False))
        pres = self._kv("presentation") or {}
        if op.observation_marker and interpreter_context.page([call for call in calls if call[0] == "narrate"]):
            self._settle_observation(pres, op.actor, op.steps, op.passage_source, op.observation_marker, op.id)
        pres[op.id] = {"lines": list(op.lines), "steps": op.steps, "kind": op.kind, "calls": calls,   # (f467) the calls, to make again
                       "actor": op.actor,                                                                          # (f629) and whose page they are for
                       "gated": True}       # (f848) its calls passed the screen's gate as they were held; an entry without it is gated at load
        if projected:
            pres[op.id]["reader_input"] = True
        from core.typed import gameplay
        from engine import actor
        origin = actor.current().input_line
        if origin is not None:
            pres[op.id]["local_only"] = not gameplay(origin)    # (c139) The original input owns its telling, even after a restart.
        self._put("presentation", json.dumps(pres, ensure_ascii=False))
        if self._purse_transaction is not None:
            self._purse_transaction.recorded(self, op, entry["revision"])
        return entry

    def find_operation(self, op_id: str) -> dict | None:
        return next((o for o in self.load_operations()["ops"] if o.get("id") == op_id), None)

    def unshown(self) -> dict:
        """The presentation entries of operations whose lines have not reached the page: op id -> {"lines", "steps", "kind"} (f467 tells
        them at the next load)."""
        return self._kv("presentation") or {}

    def mark_shown(self, op_id: str, recovered_excerpts=None) -> None:
        """The operation's lines reached the page: its presentation entry goes. Autocommit at depth 0, and exempt from the write fence: a
        change to what is left to show is no change of state (storage/statehash.py NOT_STATE_ROWS)."""
        with self.exempt(), self.transaction():
            pres = self._kv("presentation") or {}
            if op_id in pres:
                if recovered_excerpts:
                    from engine import interpreter_context
                    entry = pres[op_id]
                    record = self.load_operations()
                    if interpreter_context.recovered(record, op_id, entry, recovered_excerpts):
                        self._put("operations", json.dumps(record, ensure_ascii=False))
                del pres[op_id]
                if pres:
                    self._put("presentation", json.dumps(pres, ensure_ascii=False))
                else:
                    self._drop("presentation")

    @staticmethod
    def _settle_observation(pending, actor, steps, source, marker, told_by):
        # (c161) The committed page or its delivered factual stand-in replaces precisely its own pending receipt.
        parent = pending.get(source, {})
        if (parent.get("actor"), parent.get("steps")) != (actor, steps):
            return False
        index, receipt = marker
        markers = [kw for kind, _, kw in parent.get("calls", ()) if kind == "marker"]
        if 0 <= index < len(markers) and markers[index].get("receipts") == [receipt]:
            markers[index]["told_by"] = told_by
            return True
        return False

    def remember_publication(self, actor_id, steps, op_id, excerpts, *, replace=False, observation=None):
        """(c160) Delayed lines and stand-ins belong in the order the reader saw them."""
        from engine import interpreter_context
        with self.exempt(), self.transaction():
            record = self.load_operations()
            if observation:
                source, marker = observation
                pending = self.unshown()
                if self._settle_observation(pending, actor_id, steps, source, marker, op_id):
                    self._put("presentation", json.dumps(pending, ensure_ascii=False))
                    op_id = source
            if interpreter_context.published(record, actor_id, steps, op_id, excerpts, replace):
                self._put("operations", json.dumps(record, ensure_ascii=False))

    # ---------- (f462) the write fence ----------

    def writable(self) -> bool:
        """(f470) Whether a write would pass the fence now: not armed, or inside an operation, or exempt. A lazy fill a read makes (a
        manner rolled for an older save's person, npc/life.py manner; a merchant's stock laid out, scenes/inventory_actions.py
        ensure_stock) keeps its result in memory and hands the record to save_npc_later: the next operation saves it first thing."""
        return not self._armed or self._in_operation > 0 or self._exempt > 0

    def save_npc_later(self, npc, *, stock_only=False) -> None:
        """(f470) A person changed by a read outside any operation (a lazy fill): saved by the next operation (flush_later), so the save
        reads as it did when the fill was saved at once."""
        if all(saved is not npc or only != stock_only for saved, only in self._later):
            self._later.append((npc, stock_only))

    def flush_later(self) -> None:
        later, self._later = list(self._later), []
        for npc, stock_only in later:
            if stock_only:
                self.save_merchant_restock(npc)
            else:
                self.save_npc(npc)

    def arm(self, on: bool = True) -> None:
        """Armed, the store refuses a row written outside any operation (in_operation): the executor (f463) arms it for the life of a
        line, so no writer slips a change past the record. Off by default; nothing arms it in this feature."""
        self._armed = on

    @contextmanager
    def in_operation(self):
        """An operation is open: writes inside it pass the fence (every save_* opens a transaction of its own, so the fence counts
        operations, not transaction depth)."""
        self._in_operation += 1
        try:
            yield
        finally:
            self._in_operation -= 1

    @contextmanager
    def exempt(self):
        """A write the fence lets through outside any operation: the presentation entries (mark_shown)."""
        self._exempt += 1
        try:
            yield
        finally:
            self._exempt -= 1

    def legendary_names(self) -> list[str]:
        return self._kv("legendaries") or []

    def add_legendary_name(self, name: str) -> None:
        self._put("legendaries", json.dumps(self.legendary_names() + [name]))

    def drop_legendary_name(self, name: str) -> None:
        """(f502) The engine's own name for a find, let go once the naming operation gave it the model's: the taken list holds the name
        the item bears, and that alone."""
        self._put("legendaries", json.dumps([n for n in self.legendary_names() if n != name]))

    def save_combat(self, combat_json: str | None) -> None:
        if combat_json is None:
            self._drop("combat")
        else:
            self._put("combat", combat_json)

    def load_combat(self) -> str | None:
        return self._kv_text("combat")

    def leave_notice(self, key: str, text: str = "1") -> None:
        """(f507) Something the next load tells the player once (a migration let a saved fight go): a row until it is taken. (f765)
        `text`: what the load reads of it besides."""
        self._put(f"notice:{key}", text)

    def take_notice(self, key: str) -> str | None:
        """(f507) The notice of this kind, when one was left (its text); taking it drops it, so it is told once."""
        text = self._kv_text(f"notice:{key}")
        if text is not None:
            self._drop(f"notice:{key}")
        return text

    def let_fight_go(self) -> None:
        """(f507) A migration lets the saved fight go: its row dropped and a notice left that the next load tells once. (f765) When the
        row says what the fight was for, the notice keeps that alone, so the load hands it on (scenes/world.py let_go_purpose)."""
        raw = self.load_combat()
        if raw is None:
            return
        try:
            said = (json.loads(raw).get("fight") or {}).get("purpose")
        except (ValueError, AttributeError):
            said = None
        self.save_combat(None)
        self.leave_notice("fight_let_go", json.dumps({"fight": {"purpose": said}}) if said else "1")

    def character_key(self, name: str) -> str:
        # (c182) Story and dialogue resume for the shopper who actually heard them.
        row = self.active_player_slot
        return f"{name}:{row}" if row != FIRST else name

    def save_story(self, recent: list[str], shown: dict) -> None:
        self._put(self.character_key("story"), json.dumps({"recent": recent, "shown": shown}))

    def load_story(self) -> tuple[list[str], dict]:
        try:
            data = self._kv(self.character_key("story")) or {}
            recent = [t for t in data.get("recent", []) if isinstance(t, str)]
            shown = data.get("shown", {})
            if isinstance(shown, str):
                shown = {"type": "narration", "text": shown}
            return recent, shown if isinstance(shown, dict) else {}
        except (ValueError, AttributeError):
            return [], {}

    # ---------- places ----------

    def load_place(self, place_id: str) -> PlaceState:
        with self._lock:
            row = self._db.execute("SELECT json FROM places WHERE id = ?", (place_id,)).fetchone()
        return PlaceState.model_validate_json(row[0]) if row else PlaceState(id=place_id)

    def save_place(self, state: PlaceState) -> None:
        with self._lock:
            self._db.execute("INSERT INTO places (id, json) VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET json = excluded.json",
                             (state.id, state.model_dump_json()))

    def list_places(self) -> list[str]:
        with self._lock:
            return [r[0] for r in self._db.execute("SELECT id FROM places ORDER BY id")]

    # ---------- people ----------

    def npc_exists(self, npc_id: str) -> bool:
        with self._lock:
            return self._db.execute("SELECT 1 FROM npcs WHERE id = ?", (npc_id,)).fetchone() is not None

    def load_npc(self, npc_id: str) -> NPC:
        with self._lock:
            row = self._db.execute("SELECT json FROM npcs WHERE id = ?", (npc_id,)).fetchone()
        if row is None:
            raise FileNotFoundError(f"no such npc: {npc_id}")
        npc = NPC.model_validate_json(row[0])
        self._attach_memories(npc)
        return npc

    def speech_kits(self, ids: list[str]) -> list[dict]:
        """(f374) The voice kits of these people (engine/voices.py), read out of their records without parsing them: a kit is drawn to
        differ from these, and the index rows carry no speech."""
        ids, out = list(ids), []
        with self._lock:
            for k in range(0, len(ids), 500):
                chunk = ids[k:k + 500]
                for (j,) in self._db.execute(f"SELECT json_extract(json, '$.speech.kit') FROM npcs WHERE id IN ({','.join('?' * len(chunk))})", chunk):
                    if j:
                        out.append(json.loads(j))
        return out

    def load_npcs(self, ids: list[str]) -> list[NPC]:
        """Several at once, in the order asked for; ids that do not exist are skipped."""
        ids = list(ids)
        if not ids:
            return []
        out = {}
        with self._lock:
            for k in range(0, len(ids), 500):
                chunk = ids[k:k + 500]
                for i, j in self._db.execute(f"SELECT id, json FROM npcs WHERE id IN ({','.join('?' * len(chunk))})", chunk):
                    out[i] = j
        npcs = [NPC.model_validate_json(out[i]) for i in ids if i in out]
        for n in npcs:
            self._attach_memories(n)
        return npcs

    def refresh_merchant_stock(self, npc: NPC) -> bool:
        """(c179) Keep a newer restock being prepared, otherwise read the authoritative shelf."""
        with self._lock:
            row = self._db.execute("""SELECT json_extract(json, '$.stock_day'), json_extract(json, '$.stock')
                                      FROM npcs WHERE id = ? AND json_extract(json, '$.stock_day') >= ?""",
                                   (npc.id, max(0, npc.stock_day))).fetchone()
        if row is None:
            return False
        npc.stock_day, npc.stock = row[0], json.loads(row[1] or "[]")
        return True

    def save_merchant_restock(self, npc: NPC) -> None:
        """(c179) Lay out a newer shelf without replacing the seller's other changes."""
        if not self.writable():
            self.save_npc_later(npc, stock_only=True)
            return
        with self.transaction():
            changed = self._db.execute("""UPDATE npcs SET json = json_set(json, '$.stock', json(?), '$.stock_day', ?)
                                          WHERE id = ? AND coalesce(json_extract(json, '$.stock_day'), -1) < ?""",
                                       (json.dumps(npc.stock), npc.stock_day, npc.id, npc.stock_day)).rowcount
            if not changed and not self.refresh_merchant_stock(npc):
                self.save_npc(npc)

    def take_merchant_stock(self, npc: NPC, uid: str):
        """(c179) Remove one persisted gear lot in the transaction that pays for or takes it."""
        from core.models import Item
        with self.transaction():
            if not self.refresh_merchant_stock(npc):
                return None
            for index, item in enumerate(npc.stock):
                if item["uid"] == uid:
                    self._db.execute("UPDATE npcs SET json = json_remove(json, ?) WHERE id = ?",
                                     (f"$.stock[{index}]", npc.id))
                    return Item.model_validate(npc.stock.pop(index))
        return None

    def save_npc(self, npc: NPC) -> None:
        idx = _npc_index(npc)
        cols = ("id", "json") + NPC_COLUMNS
        sets = ", ".join(f"{c} = excluded.{c}" for c in NPC_COLUMNS)
        with self._lock, self.transaction():
            was = self._db.execute("SELECT location FROM npcs WHERE id = ?", (npc.id,)).fetchone() if npc.gone else None
            # (c179) Only an explicit stock write can publish a shelf, including one left in memory after rollback.
            self._db.execute(f"""INSERT INTO npcs ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})
                                 ON CONFLICT(id) DO UPDATE SET {sets}, json = json_set(excluded.json,
                                     '$.stock', json(coalesce(json_extract(npcs.json, '$.stock'), '[]')),
                                     '$.stock_day', coalesce(json_extract(npcs.json, '$.stock_day'), -1))""",
                             (npc.id, npc.model_dump_json(exclude={"memories", "memory_total"})) + tuple(idx[c] for c in NPC_COLUMNS))
            # (f1001) Every way out of the world is written here, so what stood on a person ends with them. A save before v9 has no registry.
            if npc.gone and self._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='entities'").fetchone():
                from engine import lasting
                lasting.person_gone(self, npc.id, npc.location or (was[0] if was else ""))
            kinds = set()
            for m in npc.memories:                        # a memory made this turn becomes a row; the ones already rows are left alone
                if m.id is None:
                    m.id = self._keep_row(npc.id, m)
                    kinds.add(m.kind)
            for kind in sorted(kinds):                    # (f478) every kind within its cap, in the same transaction as the write
                self._trim(npc.id, kind)

    def _memory_typed(self) -> bool:
        """(f478) Whether npc_memory has its typed columns (an older save on its way through its migrations does not yet)."""
        return "subject" in self._memory_cols()

    def _memory_cols(self) -> set[str]:
        return {r[1] for r in self._db.execute("PRAGMA table_info(npc_memory)").fetchall()}

    def set_memory_state(self, npc_id: str, kind: str, about: str, state: str) -> bool:
        """(f483) A row's state moved (a knows row held, then told to someone): the newest row of that kind and about. False for none."""
        with self._lock, self.transaction():
            got = self._db.execute("SELECT id FROM npc_memory WHERE npc_id = ? AND kind = ? AND about = ? AND forgotten = 0 ORDER BY id DESC LIMIT 1",
                                   (npc_id, kind, about)).fetchone()
            if got:
                self._db.execute("UPDATE npc_memory SET state = ? WHERE id = ?", (state, got[0]))
            return bool(got)

    def _keep_row(self, npc_id: str, m) -> int:
        """(f478) One memory as a row: the same thing again (its about, and whom it is about) counts up on the row it already has, else a new row."""
        if not self._memory_typed():                    # a migration before v10 saving a person: the row as that schema has it
            cur = self._db.execute("INSERT INTO npc_memory (npc_id, day, turn, kind, importance, text) VALUES (?, ?, ?, ?, ?, ?)",
                                   (npc_id, m.day, m.turn, "event", int(m.importance), m.text))
            return int(cur.lastrowid)
        if m.about:
            extra, identity = "", ()
            if m.subject:                                    # (f926) a memory counts up only on a row about the same one
                extra, identity = " AND subject = ?", (m.subject,)
            if m.about.startswith("deed:trade:"):
                from engine import inventory
                if inventory.RULES.get("verify_purchase_authority"):
                    # (c182) Only the same buyer's purchase on the same terms repeats a trade memory.
                    extra, identity = " AND subject = ? AND text = ?", (m.subject, m.text)
            got = self._db.execute(f"SELECT id FROM npc_memory WHERE npc_id = ? AND kind = ? AND about = ? "
                                   f"AND forgotten = 0{extra} ORDER BY id DESC LIMIT 1",
                                   (npc_id, m.kind, m.about, *identity)).fetchone()
            if got:
                self._db.execute("UPDATE npc_memory SET times = times + 1, day = ?, turn = ?, minute = ?, importance = MAX(importance, ?) WHERE id = ?",
                                 (m.day, m.turn, m.minute, int(m.importance), got[0]))
                return int(got[0])
        if "state" in self._memory_cols():                # (f483)
            cur = self._db.execute("INSERT INTO npc_memory (npc_id, day, turn, kind, importance, text, subject, source, about, minute, times, state) "
                                   "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                   (npc_id, m.day, m.turn, m.kind, int(m.importance), m.text, m.subject, m.source, m.about, int(m.minute), int(m.times),
                                    m.state))
            return int(cur.lastrowid)
        cur = self._db.execute("INSERT INTO npc_memory (npc_id, day, turn, kind, importance, text, subject, source, about, minute, times) "
                               "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                               (npc_id, m.day, m.turn, m.kind, int(m.importance), m.text, m.subject, m.source, m.about, int(m.minute), int(m.times)))
        return int(cur.lastrowid)

    def _trim(self, npc_id: str, kind: str) -> None:
        """(f478) A person keeps at most their cap of each kind (data/rules/memory.yaml). Past it, rows are deleted lowest importance first,
        then oldest: a defining memory (importance 3) goes last, but within the cap like any other, so no kind grows without bound on a
        long campaign. The journal keeps the trail of what happened."""
        from engine import memory
        cap = memory.cap(npc_id, kind)
        n = int(self._db.execute("SELECT COUNT(*) FROM npc_memory WHERE npc_id = ? AND kind = ? AND forgotten = 0", (npc_id, kind)).fetchone()[0])
        if n > cap:
            self._db.execute("DELETE FROM npc_memory WHERE id IN (SELECT id FROM npc_memory WHERE npc_id = ? AND kind = ? AND forgotten = 0 "
                             "ORDER BY importance ASC, minute ASC, id ASC LIMIT ?)", (npc_id, kind, n - cap))

    # ---------- what people remember: rows, with the record carrying a window ----------

    def _attach_memories(self, npc: NPC) -> None:
        npc.memories = self.npc_memories(npc.id)
        npc.memory_total = self.memory_count(npc.id)

    def npc_memories(self, npc_id: str, limit: int = MEMORY_WINDOW, min_importance: int = 1) -> list[Memory]:
        """What a person remembers, oldest first: every defining memory, then the newest of the rest up to the limit. Recency is not
        importance: a defining memory is never pushed out by routine ones."""
        with self._lock:
            have = self._memory_cols()
            typed, stated = "subject" in have, "state" in have
            cols = "id, day, turn, kind, importance, text" + (", subject, source, about, minute, times" if typed else "") + (", state" if stated else "")
            rows = self._db.execute(f"SELECT {cols} FROM npc_memory WHERE npc_id = ? AND forgotten = 0 AND importance >= ? "
                                    "ORDER BY (importance >= ?) DESC, id DESC LIMIT ?", (npc_id, int(min_importance), MEMORY_DEFINING, int(limit))).fetchall()
        rows.sort(key=lambda r: r[0])
        from engine import memory
        out = []
        for r in rows:
            extra = dict(zip(("subject", "source", "about", "minute", "times", "state") if stated else ("subject", "source", "about", "minute", "times"),
                             r[6:])) if typed else {}
            out.append(Memory(id=r[0], day=r[1], turn=r[2], kind=r[3], importance=r[4], text=memory.render(r[5]), **extra))   # (f478) {them} read
        return out

    def memory_count(self, npc_id: str) -> int:
        with self._lock:
            return int(self._db.execute("SELECT COUNT(*) FROM npc_memory WHERE npc_id = ? AND forgotten = 0", (npc_id,)).fetchone()[0])

    def forget_memory(self, memory_id: int) -> None:
        """Marked forgotten, never deleted: the history stays for the journal and for anyone debugging."""
        with self._lock:
            self._db.execute("UPDATE npc_memory SET forgotten = 1 WHERE id = ?", (int(memory_id),))

    # ---------- the event journal: what happened, in order, for anyone asking 'why does this person hate me?' ----------

    def journal(self, minute: int, kind: str, actor: str = "", target: str = "", text: str = "", data: dict | None = None, action: str = "") -> None:
        """One authoritative fact, appended. Not event sourcing: the game's state is still the rows above; this is the trail."""
        with self._lock:
            cur = self._db.execute("INSERT INTO event_log (minute, kind, actor, target, text, data, action) VALUES (?, ?, ?, ?, ?, ?, ?)",
                                   (int(minute), kind, actor or "", target or "", text or "", json.dumps(data or {}), action or ""))
            if cur.lastrowid and cur.lastrowid % JOURNAL_CHECK == 0:
                self.journal_trim()

    def journal_trim(self, keep: int = JOURNAL_KEEP) -> int:
        """Drop the oldest journal rows past `keep`. Returns how many went."""
        with self._lock:
            row = self._db.execute("SELECT seq FROM event_log ORDER BY seq DESC LIMIT 1 OFFSET ?", (int(keep),)).fetchone()
            if not row:
                return 0
            return self._db.execute("DELETE FROM event_log WHERE seq <= ?", (row[0],)).rowcount

    def journal_tail(self, n: int = 30, actor: str = "", target: str = "", kind: str = "") -> list[dict]:
        """The most recent entries, oldest first, for one actor, target or kind when given."""
        where, args = [], []
        if actor:
            where.append("(actor = ? OR target = ?)"); args += [actor, actor]
        if target:
            where.append("target = ?"); args.append(target)
        if kind:
            where.append("kind = ?"); args.append(kind)
        sql = "SELECT seq, minute, kind, actor, target, text, data, action FROM event_log" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY seq DESC LIMIT ?"
        with self._lock:
            rows = self._db.execute(sql, args + [int(n)]).fetchall()
        return [{"seq": r[0], "minute": r[1], "kind": r[2], "actor": r[3], "target": r[4], "text": r[5], "data": json.loads(r[6] or "{}"), "action": r[7]}
                for r in reversed(rows)]

    def list_npcs(self) -> list[str]:
        """Every person's id. Prefer npc_rows() with a filter: it reads only the index."""
        with self._lock:
            return [r[0] for r in self._db.execute("SELECT id FROM npcs ORDER BY id")]

    def npc_rows(self, *, gone: bool | None = None, met_player: bool | None = None, location: str | list[str] | None = None,
                 role: str | list[str] | None = None, tier: str | None = None, not_tier: str | None = None, motive: bool | None = None,
                 min_trust: int | None = None, exclude: list[str] | tuple = (), heard_of: bool | None = None,
                 called: str | None = None) -> list[NPCRow]:
        """The people matching a filter, from the index alone: no record is parsed. gone=False: still in the story; motive=True: has one;
        location and role take one value or several."""
        where, args = [], []
        if called is not None:
            # (c100) Fetch candidate rows by the first names in the request or its whole epithet.
            where.append("(instr(?, ' ' || lower(substr(name, 1, instr(name || ' ', ' ') - 1)) || ' ') > 0 "
                         "OR epithet COLLATE NOCASE IN (?, ?, ?, ?))")
            args.extend((" " + called.lower().replace(",", " ") + " ", called, "the " + called, "a " + called, "an " + called))
        if gone is not None:
            where.append("gone = ''" if not gone else "gone != ''")
        if met_player is not None:
            where.append("met_player = ?"); args.append(int(met_player))
        if heard_of is not None:
            where.append("heard_of = ?"); args.append(int(heard_of))
        if tier is not None:
            where.append("tier = ?"); args.append(tier)
        if not_tier is not None:
            where.append("tier != ?"); args.append(not_tier)
        if motive is not None:
            where.append("motive != ''" if motive else "motive = ''")
        if min_trust is not None:
            where.append("trust >= ?"); args.append(int(min_trust))
        for col, val in (("location", location), ("role", role)):
            if val is None:
                continue
            vals = [val] if isinstance(val, str) else list(val)
            if not vals:
                return []
            where.append(f"{col} IN ({','.join('?' * len(vals))})"); args.extend(vals)
        if exclude:
            ex = list(exclude)
            where.append(f"id NOT IN ({','.join('?' * len(ex))})"); args.extend(ex)
        sql = "SELECT id, " + ", ".join(NPC_COLUMNS) + " FROM npcs" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY id"
        with self._lock:
            rows = self._db.execute(sql, args).fetchall()
        out = []
        for r in rows:
            d = dict(zip(("id",) + NPC_COLUMNS, r))
            for b in ("name_known_to_player", "met_player", "heard_of", "protected"):
                d[b] = bool(d[b])
            out.append(NPCRow(**d))
        return out

    def npc_ids_after(self, after: str, limit: int) -> list[str]:
        """(f436) The ids of up to `limit` people still in the story whose id comes after `after`, in id order: one page of a round robin
        over everyone, read along the primary key, so its cost is the page and not the save."""
        with self._lock:
            return [r[0] for r in self._db.execute("SELECT id FROM npcs WHERE gone = '' AND id > ? ORDER BY id LIMIT ?",
                                                   (after or "", max(0, int(limit))))]

    def npc_names(self) -> list[str]:
        with self._lock:
            return [r[0] for r in self._db.execute("SELECT name FROM npcs ORDER BY id")]

    def reindex_npcs(self) -> None:
        """Rebuild the index columns from every record (after a migration that changes what they mean)."""
        with self.transaction():
            for i, j in self._db.execute("SELECT id, json FROM npcs").fetchall():
                self.save_npc(NPC.model_validate_json(j))

    def export_json(self, folder: Path) -> None:
        """Write the whole campaign out as readable files (for a look, or a bug report). The database stays the save."""
        folder.mkdir(parents=True, exist_ok=True)
        texts = {"player.json": self.player_text(),       # (f640) the player and the whole world, from where the store keeps them
                 "world_state.json": json.dumps(self.load_world_state()) if self._kv_text(self._world.KEY) is not None else None}
        for key, fn in (("campaign", "campaign.json"), ("dungeons", "dungeons.json"),
                        ("arcs", "arcs.json"), ("discoveries", "discoveries.json"), ("legendaries", "legendaries.json"), ("combat", "combat.json"),
                        ("story", "story.json")):
            texts[fn] = self._kv_text(key)
        for fn, t in texts.items():
            if t is not None:
                (folder / fn).write_text(json.dumps(json.loads(t), indent=2), encoding="utf-8")
        (folder / "places").mkdir(exist_ok=True)
        (folder / "npcs").mkdir(exist_ok=True)
        with self._lock:
            for i, j in self._db.execute("SELECT id, json FROM places"):
                (folder / "places" / f"{i}.json").write_text(json.dumps(json.loads(j), indent=2), encoding="utf-8")
            for i, j in self._db.execute("SELECT id, json FROM npcs").fetchall():
                body = json.loads(j)
                body["memories"] = [m.model_dump() for m in self.npc_memories(i, limit=10 ** 6)]
                (folder / "npcs" / f"{i}.json").write_text(json.dumps(body, indent=2), encoding="utf-8")
            (folder / "event_log.json").write_text(json.dumps(self.journal_tail(10 ** 6), indent=1), encoding="utf-8")
