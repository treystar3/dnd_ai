"""(f453) One campaign's session: born when the save opens, closing everything it owns.

The rebuild's Stage 2 as the owner decided it for Bundle B: the session is born when the save opens (CampaignStore.open_or_create runs
inside it, the migrations and the save's creation included), and nothing of one campaign reaches the next in the same process. Before
this, main.py opened the store, made the world, built the scene and installed the recorder one by one and closed two of them; a dozen
module bindings the scene had set (the journal, the stable ids, the companions' pronouns, the ledger's rows and totals, the dice's key,
the open turn, the casting cache, the planned anchors, the world's reactions) stayed as the last save left them for the next to find;
and a creation call or a backfill still running when the save closed ran on, so that had the next session's recorder been installed,
its answer would have been written down as that session's.

- CampaignSession.open(name) resets what it owns, opens the store (a save refused propagates to the caller, who tells the player)
  and presents the map: a CampaignWorld over the one authored World (world/campaign.py). (f633) What it owns is declared in
  engine/owned.py STATE, the one table of every piece of state outside a save: the rows that say how they are put back (the turn's
  registers, the acting character's caches, the campaign's) are reset at open (a session never closed, after a crash, leaves
  nothing behind) and at close, never at adopt.
- adopt(store, world) wraps a store and a world a scene was built on the old way (a test's fixture, a harness, the hundred and twenty
  constructor sites the ratchet of f450 counts down): every scene has a session either way, and nothing is reset under the test's feet.
- scene(catalog, player) builds the WorldScene on the session's store and world, (f733) with the save's own places put back on its map;
  record() installs the recorder, which close() closes first, so the last input's state is written before the store goes.
- (f454) The session owns the event bus (engine/domain_events.py Bus) and makes it current while it plays: the scene's reactions and the
  journal subscribe on it, the scene's deeds and the party's changes are published on it, and close() clears it and leaves an IdleBus
  behind, which delivers to nobody and counts. A closed campaign's listeners never hear the next campaign's events.
- own(thread) hands the session a thread to wait for at close: the creation's background call (scenes/goddess.py), beside the save's own
  backfill jobs (npc/backfill.py threads). close() joins them all within config.CLOSE_WAIT_SECONDS and leaves the survivors in
  recording.ORPHANS: their answers go nowhere (backfill.drop forgot their jobs) and the recorder passes their calls through unrecorded,
  so a thread of save A is never written down as save B's. Then the store closes and OWNED is reset.

- (f455) begin_turn(scene) at the start of every turn and pane command, inside the transaction, keeps what a rollback cannot get from the
  database: the campaign's additions to the map (world.snapshot()) and the scene's private caches (its `_` attributes, deep-copied; the
  truth scene is rebuilt instead). rollback(scene) puts them back, takes the ledger's rows back with their totals, and clears the casting
  cache, before the scene reloads the rest from the rolled-back store. The owner's decision: a rolled-back turn takes back the world's
  additions, the ledger rows and every cache written mid-turn.

residue() names every owned binding not at its initial value: {} after a clean close, which the tests assert (simlib.residue). A new
module name the game writes is declared in engine/owned.py, or tools/sim/owned_state_633_test.py fails on it."""
from __future__ import annotations

import contextlib
import copy
import json
import threading
import time
import weakref
from typing import Callable

import config

UNSEEDED = "unseeded"
_active = None  # (c313) Item creation can run between turns, without an actor bound.


def item_uid_held(uid: str) -> bool:
    from engine import actor
    context = actor.current()
    scene = context.scene_ref() if context.scene_ref else None
    session = scene.session if scene is not None else _active and _active()
    if session is None or session.closed:
        return False
    primary = session._primary_scene() if session._primary_scene else None
    live = [guest.player for guest in session._guests.values()]
    if primary is not None:
        live.append(primary.player_of(primary.acting))
    if scene is not None and scene is not primary:
        live.append(scene.player_of(scene.acting))
    return session.store.item_uid_held(uid, live)


def _owned() -> list[tuple[str, Callable[[], None], Callable[[], bool], Callable[[], str]]]:
    """What a campaign leaves in the process and the session puts back: (name, put back, clean?, what it holds), the rows of the
    one table (engine/owned.py STATE) that say how."""
    from engine import owned
    return [(owned.label(key), row.put_back, row.clean, row.what) for key, row in owned.STATE.items() if row.put_back is not None]


def reset() -> None:
    """Every owned binding put back to its initial value: a campaign is opening or has closed. (f783) Each is put back whatever the
    one before it did, and the first error is raised once the last is back (crashlog.run_every)."""
    from engine import crashlog
    crashlog.run_every("putting back the owned state", *[(name, put_back) for name, put_back, _, _ in _owned()])


def residue() -> dict[str, str]:
    """Every owned binding not at its initial value, by name, with what it holds: {} after a clean close."""
    return {name: what() for name, _, clean, what in _owned() if not clean()}


class CampaignSession:
    def __init__(self, store, world, adopted: bool = False):
        from engine.domain_events import Bus, use
        from world.campaign import CampaignWorld
        self.store = store
        self.world = world if isinstance(world, CampaignWorld) else CampaignWorld(world)   # (f451) a bare World is wrapped: one writer
        self.adopted = adopted
        self.bus = Bus()                                   # (f454) this campaign's events, and who listens: current while it plays
        use(self.bus)
        from llm import backend
        backend.reopen_session(str(getattr(store, "root", "") or ""))   # (f523) a save opened again may run its background calls
        self.recorder = None
        self.closed = False
        self._threads: list[threading.Thread] = []
        self.story_reading: dict[str, dict] = {}       # (f1219) each character's last passages, being read (engine/story_count.py)
        self._first_character = None
        self._primary_scene = None
        self._guests = weakref.WeakValueDictionary()   # (c178) Closed guest scenes do not accumulate in a long-lived campaign.

    @classmethod
    def open(cls, name: str, saves_dir=None) -> "CampaignSession":
        """The session of the save of this name, made if there is none: the one way the game opens a campaign (main.py, tools/rerun.py,
        simlib.campaign). Nothing of a session before this one in the process, closed or not, reaches it."""
        global _active
        from storage.campaign import SAVES_DIR, CampaignStore, SaveRefused
        from world.campaign import CampaignWorld
        from world.loader import authored
        try:
            store = CampaignStore.open_or_create(name, saves_dir or SAVES_DIR, owner=True)
        except SaveRefused as e:                           # the caller tells the player; (f640) why a step failed is kept for the logs
            if e.__cause__ is not None:
                from engine import crashlog
                crashlog.record(e.__cause__, "a save not brought up to this version", save=name)
            raise
        try:
            reset()
            store.input_outcomes.reconcile()                    # (c138) A new game owner settles requests left by the previous sitting.
            session = cls(store, CampaignWorld(authored()))
            _active = weakref.ref(session)
            return session
        except BaseException:
            store.close()
            raise

    @classmethod
    def adopt(cls, store, world) -> "CampaignSession":
        """A session over a store and a world a scene was handed the old way (WorldScene(store, world, catalog, player)): the scene has
        a session, and what the test or the harness set up around it stands."""
        return cls(store, world, adopted=True)

    def scene(self, catalog, player, *, out=None):
        from engine import actor
        from scenes.world import WorldScene
        from storage.playerstable import FIRST
        from ui import console

        who = player.character.id
        if self._first_character is None:
            first = self.store.player_text(FIRST) if who != FIRST else None
            self._first_character = json.loads(first)["character"].get("id", FIRST) if first else who

        def build(context=None):
            with self.store.character_rows(who) as present:
                if not present and who != self._first_character:
                    raise ValueError(f"No campaign character for {who!r}")
                made = WorldScene(self.store, self.world, catalog, player, session=self, context=context)
                made.restore_map()
                made.stand_read()
            return made

        if who == self._first_character:
            if out is None and actor.current() is actor.PROCESS:
                return build()
            context = actor.ActorContext(player=player, clock=actor.Clock(self.store), out=out)
        else:
            previous = self._guests.get(who)
            if out is None and actor.current() is actor.PROCESS:
                out = console.scoped_channel()
            if out is None:
                out = previous.out if previous is not None else console.Unattached()
            context = actor.ActorContext.for_guest(player, actor.Clock(self.store), out, previous)
        with actor.bind(context):
            scene = build(context)
        if who != self._first_character:
            self._guests[who] = context
        return scene

    def attach_scene(self, scene):
        from engine import actor
        ref = weakref.ref(scene)
        actor.actor_of(scene).scene_ref = ref
        if self._first_character is None:
            self._first_character = scene.acting
        if scene.acting == self._first_character:
            self._primary_scene = ref

    def acting_scene(self):
        from engine import actor
        context = actor.current()
        ref = self._primary_scene if context is actor.PROCESS else context.scene_ref
        scene = ref() if ref else None
        if scene is None or scene.session is not self:
            raise RuntimeError("No acting scene for this campaign")
        return scene

    def record(self, apart: bool = False, folder=None, rows: bool = False):
        """(f440) Record this session, so the real turn can replay it (tools/rerun.py); closed first when the session closes. (f476) `rows`:
        each input's row also names the rows and keys it changed, for a kept recording's re-bless."""
        from engine import recording
        if self.recorder is None:
            self.recorder = recording.Recorder(self.store, folder=folder, rows=rows).install(apart=apart)
        return self.recorder

    def own(self, thread: threading.Thread | None) -> threading.Thread | None:
        """A background thread of this campaign's (the creation's call for the passives), waited for at close."""
        if thread is not None:
            self._threads.append(thread)
            for t in [t for t in self._threads if t.ident is not None and not t.is_alive()]:      # (f1219) one an input: the ended ones go
                with contextlib.suppress(ValueError):                                             # (f1226) another character's input took it out
                    self._threads.remove(t)
        return thread

    def threads(self) -> list[threading.Thread]:
        """This campaign's background threads still running: the ones handed over, and the save's backfill jobs."""
        from npc import backfill
        return [t for t in self._threads + backfill.threads(self.store) if t.is_alive()]

    def close(self) -> None:
        """The campaign ends in this process: the recorder is closed, the background calls are cancelled, the threads are waited for
        (config.CLOSE_WAIT_SECONDS in all) and what is still running is orphaned, the save's jobs are forgotten, the store is closed, the
        bus is left idle and every owned binding is put back. (f783) Each stage runs whatever the one before it did, and the first error
        is raised once the last has run (crashlog.run_every): a stage that fails never leaves the store open, a call running or the
        recorder installed for the next campaign. Closing twice does nothing the second time, a close that raised included."""
        if self.closed:
            return
        self.closed = True
        from engine import crashlog, recording, story_count
        from llm import backend
        from npc import backfill

        def recorder() -> None:
            rec, self.recorder = self.recorder, None
            if rec is not None:
                rec.close()

        def calls() -> None:
            backend.cancel_session(str(getattr(self.store, "root", "") or ""))   # (f523) its background calls end now, not after the wait
            story_count.stop(self)

        def threads() -> None:
            deadline = time.monotonic() + float(getattr(config, "CLOSE_WAIT_SECONDS", 2))
            for t in self.threads():
                t.join(max(0.0, deadline - time.monotonic()))
            recording.orphan(self.threads())              # the survivors: their answers go nowhere, their calls are never the next save's
            self._threads.clear()

        def jobs() -> None:
            backfill.drop(self.store)

        def bus() -> None:
            from engine.domain_events import IdleBus, use
            use(IdleBus())                                 # (f454) between campaigns, nobody listens
            self.bus.clear()                               # ...and its listeners hear nothing more
        crashlog.run_every("closing a campaign", ("the recorder", recorder), ("its background calls", calls), ("its threads", threads),
                           ("its jobs", jobs), ("the store", self.store.close), ("the bus", bus), ("the owned state", reset))

    # ---- (f455) a rolled-back turn takes back everything

    def begin_turn(self, scene) -> None:
        """The turn (or the pane command) begins, inside its transaction: the map's additions and the scene's private caches as they
        stand, so a rollback can put back what the database's rollback cannot. The truth scene (`_truth`) is left out: the next read
        builds it again from the restored state. (f493) And it is dropped here, as every operation opens: each attempt of an operation
        reads the scene of the state it starts from. Its key (engine/truth.py Scene.key) does not see the townsfolk a place's population
        writes, so a scene built before a tail's populate_place was read by the first attempt of the next talk and rebuilt for its re-run,
        with two more of the town's people in it: the post-D night's hire_chat Drift."""
        scene.__dict__.pop("_truth", None)
        from engine import crashlog
        held = {}
        for k, v in scene.__dict__.items():
            if not k.startswith("_") or k == "_truth":
                continue
            held[k] = v                                # a cache that cannot be copied is kept by reference: the turn may change it in place
            with crashlog.carried(f"a scene cache copied for the rollback (kept by reference): {k}"):   # (f781) written down, each cache
                held[k] = copy.deepcopy(v)
        from engine import actor
        turn = actor.turn_of(scene)                    # (f631) the turn's own fields live on its context, the rest on the scene
        rolled = {}                                    # (f465) the scene's declared state (WorldScene.ROLLED), as it stands
        for k in getattr(scene, "ROLLED", ()):
            home = turn.values if k in actor.FIELDS else scene.__dict__
            if k in home:
                rolled[k] = home[k]                    # (f781) kept by reference when it cannot be copied, and written down, each state
                with crashlog.carried(f"a scene's declared state copied for the rollback (kept by reference): {k}"):
                    rolled[k] = copy.deepcopy(home[k])
        from engine import ledger                      # (f499) the fight's marks are its row's: the transaction takes them back
        turn.snapshot = (self.world.snapshot(), held, rolled, ledger.told_marks())   # (f720) ...and which of the turn's rows were told already

    def rollback(self, scene, op_id: str = "") -> None:
        """The turn rolled back (scenes/world.py reload_after_rollback, first thing): the map's additions, the scene's private caches,
        the ledger's rows and totals and the casting cache go back to the turn's start. The store's reload follows. (f463) With op_id,
        one operation of the line rolled back: that operation's ledger rows alone go (engine/ledger.py rollback_op); the rest stand,
        (f720) untold again where this operation took them to tell."""
        from engine import ledger
        if op_id:
            ledger.rollback_op(op_id)
        else:
            ledger.rollback()
        from engine import actor
        turn = actor.turn_of(scene)
        if turn.snapshot is None:
            return
        snap, held, rolled, told = turn.snapshot
        turn.snapshot = None
        ledger.untell(told)                            # (f720) rows of the line that this operation took to tell are untold again
        self.world.restore(snap)
        for k in [k for k in scene.__dict__ if k.startswith("_")]:
            del scene.__dict__[k]
        scene.__dict__.update(held)
        for k in getattr(scene, "ROLLED", ()):       # (f465) the declared state goes back to the operation's start; what it set anew is unset
            home = turn.values if k in actor.FIELDS else scene.__dict__
            if k in rolled:
                home[k] = rolled[k]
            else:
                home.pop(k, None)

    def __repr__(self) -> str:
        return f"CampaignSession({self.store.meta.name!r}{', adopted' if self.adopted else ''}{', closed' if self.closed else ''})"
