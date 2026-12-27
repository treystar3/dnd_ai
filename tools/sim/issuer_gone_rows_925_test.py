"""(f925) A job released when its giver leaves the story stays released: remove_npc edits the live record a scene holds instead of a
row saved behind it, writes any other character's row by its id, and every input of a scene reads its own row before it acts, so no
copy of a character left behind writes the job back (the identity audit's P4; plan: meravia-evidence/2026-12-21_five_features/
PLAN_P4_f925.md, section 6).

Each case is named by the fault it catches:
1. the audit's roadside case: a job taken, then the walk away from the stop; 15. the same with rows versioned, and with nothing held;
2. an edit of the same operation (a job, a line, a commission) survives the release; a delivery to the one who leaves (by to_id) goes
   with its parcel;
3-5. the same class through the other callers: a visitor whose stay ends, an ally who dies, the head of a war host (on_kills, and
   record_kills from the scene);
6. a second character holding a job from the same giver loses it with the history line; a third holding nothing keeps its bytes;
7-10. a guest scene (c329's shape) acts by # command, pane action, typed line and quit after the primary's release, and the primary
   after a guest's, with rows versioned and not: the job stays gone;
11. a rollback, and a NeedAnswer raised in a plain operation, of the primary's with a guest scene live: journal and contract still agree;
12. the non-acting character's hires' memories and warrants are unchanged by its row's save;
13. a live record with no saved row is edited and no row is made;
14. a rollback after the release, and an ask (asked outside) after it: one release, one history line;
16. the fence: live has no default, and every call of remove_npc or of what hands on to it (FENCED: on_kills, town_outcome, a stay's end)
   from a function with a scene in hand passes its live_rows() (one call in drop_prisoner, matched by its text, passes live=());
17. reopened between the release and a #quests look: the job is absent;
18. a situation lost whose fallout sends the giver away (read_ends -> lose -> apply_effects): live and reopened the job is gone, the
   release written once, for the acting character and a second one;
19. a delivery addressed by name only: released for the scene's own character as before f925, kept for a character elsewhere; a row
   that never names the one who leaves is never read whole.
Run: python tools/sim/issuer_gone_rows_925_test.py (--fence <root>: the fence alone over a copy of the tree)"""
import ast
import inspect
import io
import sys
import traceback
from contextlib import redirect_stdout
from pathlib import Path
from random import Random
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
STUB = simlib.Stub("warrior", 1)
simlib.install(STUB)
simlib.quiet_console(("note", "ledger", "narrate", "say", "npc_says", "dialogue"))
from core.models import KeyItem, PublicPersona
from engine import asked, events, memory, obligations, pulse, quests, roads
from npc.models import NPC
from storage.campaign import PlayerState
from ui import console

ROOT = Path(__file__).resolve().parents[2]
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def run(name, fn):
    """One case: a crash is a failed check of its own, and the other cases still run."""
    try:
        fn()
    except Exception:
        check(f"{name}: ran to its end", False, traceback.format_exc())


def game(name):
    STUB.plan = []
    g = simlib.campaign(f"f925_{name}")
    return g, g.scene


def play(s, words):
    with redirect_stdout(io.StringIO()):
        s.play(words)
    return list(s.line_failed), list(s.line_world_failed), s.last_failure


def person(s, name, here, nid=None, role="merchant"):
    npc = NPC(id=nid or name.lower(), name=name, people="human", role=role, location=here)
    s.store.save_npc(npc)
    place = s.store.load_place(here)
    place.populated = True
    place.residents.append(npc.id)
    s.store.save_place(place)
    s.present = s.residents = [npc]
    return npc


def second(g, who="guest", at=None):
    """A second character's saved row, by its own id."""
    other, _ = simlib.make_character("mage", Random(2))
    other.id = who
    row = PlayerState(character=other, location=at or g.player.location)
    row.mentor["never"] = True
    g.store.save_player(row, who)
    return g.store.load_player(who)


def held_job(store, npc, who, title, t, kind="hunt", issuer=None, **fields):
    """A job held by character `who`, its open contract held by its giver (`issuer`, else `npc`), as take_personal leaves them."""
    giver = issuer or npc
    q = quests._quest(kind, "F", title, t, False, **({"creature": "wolf"} if kind == "hunt" else {}), **fields)
    q.update(issuer=giver.id, issuer_name=giver.name)
    obligations.open_(store, "contract", giver.id, who, q["title"], t, terms={"quest": q["id"]}, key=str(q["id"]))
    return q


def at_stop(s, record):
    record.road = roads.make_stop(s.world, "parth", "greywood", .2, 30, "A cart waits.", "merchant", "A stop")
    if record.road["id"] not in s.world.places:
        s.ensure_road_place(record)
    record.location = record.road["id"]
    record.visited.extend(["parth", record.location])


def road_game(name):
    """The primary at a road stop with Ruth, her wolf hunt taken through play (the audit's own steps)."""
    g, s = game(name)
    p = s.player_of(s.acting)
    at_stop(s, p)
    n = person(s, "Ruth", p.location)
    q = quests._quest("hunt", "F", "Hunt a wolf", s.minutes, False, creature="wolf")
    q.update(issuer=n.id, issuer_name=n.name)
    obligations.open_(g.store, "request", n.id, s.acting, q["title"], s.minutes, terms=q)
    g.store.save_player(p)
    STUB.plan = [{"kind": "accept_quest", "target": n.id, "item": q["title"]}]
    play(s, "I accept Ruth's request to hunt a wolf.")
    return g, s, n, q


def from_(player, n):
    return [x["id"] for x in player.quests if x.get("issuer") == n.id or x.get("to_id") == n.id]


def state(g, contract):
    return g.store.load_entity(contract.ref).state


def stood(r):
    return not r[0] and not r[1]


# ---- 1, 15. the audit's roadside case ----------------------------------------------------------------------------------------------
def roadside(versioned):
    tag = "roadside" + (", versioned" if versioned else "")
    g, s, n, q = road_game("road" + ("_v" if versioned else ""))
    try:
        contract = obligations.find(g.store, q["id"])
        check(f"{tag}: the job is taken and its contract open", contract is not None and from_(s.player, n) == [q["id"]])
        if versioned:
            g.store._shared_actor_rows = True
        r = play(s, "#goto parth")
        live = s.player_of(s.acting)
        check(f"{tag}: the walk stands", stood(r) and live.location == "parth", (r, live.location))
        check(f"{tag}: live, the job is gone", not from_(live, n))
        check(f"{tag}: saved, the job is gone", not from_(g.store.load_player(), n))
        p = g.reopen(False).player
        check(f"{tag}: reopened, Ruth is gone and her contract released",
              g.store.load_npc(n.id).gone != "" and state(g, contract) == "released", state(g, contract))
        check(f"{tag}: reopened, the journal has no released job", not from_(p, n), [x["title"] for x in p.quests])
        check(f"{tag}: reopened, the history says it came to nothing",
              sum("Hunt a wolf" in h and "came to nothing" in h for h in p.character.item_history) == 1, p.character.item_history[-3:])
    finally:
        g.close()


def versioned_nothing_held():
    g, s = game("versioned_nothing")
    try:
        p = s.player_of(s.acting)
        at_stop(s, p)
        person(s, "Ruth", p.location)
        g.store.save_player(p)
        g.store._shared_actor_rows = True
        r = play(s, "#goto parth")
        check("versioned rows, nothing held from the stop's people: the walk stands", stood(r) and s.player.location == "parth",
              (r, s.player.location))
    finally:
        g.close()


# ---- 2. the same operation's own edits, a commission, a delivery to the one who leaves -----------------------------------------------
def same_operation():
    g, s, n, q = road_game("same_op")
    from engine import items
    try:
        boar = quests._quest("hunt", "F", "Hunt a boar", s.minutes, False, creature="boar")
        with s.operation("test:enter", "f925") as op:
            me = s.player_of(s.acting)
            me.character.item_history.append("UNSAVED-HISTORY")
            me.last_in["probe"] = 7
            me.quests.append(boar)
            me.commissions.append({"npc": n.id, "npc_name": n.name, "item": items.make("dagger").model_dump(), "ready": s.minutes + 9999})
            s.enter("parth")
        check("same operation: it commits", op.state == "committed", (op.state, s.last_failure))
        p = g.reopen(False).player
        check("same operation: Ruth's job and commission are gone",
              not from_(p, n) and not [o for o in p.commissions if o["npc"] == n.id])
        check("same operation: the job taken in it, its line and an untouched field are kept",
              boar["id"] in [x["id"] for x in p.quests] and "UNSAVED-HISTORY" in p.character.item_history and p.last_in.get("probe") == 7)
        check("same operation: both release lines written", any("came to nothing" in h for h in p.character.item_history)
              and any("never finished" in h for h in p.character.item_history), p.character.item_history[-4:])
    finally:
        g.close()


def delivery_to_the_one_who_leaves():
    g, s = game("delivery")
    try:
        p = s.player_of(s.acting)
        home = p.location
        mara = NPC(id="mara", name="Mara Venn", people="human", role="merchant", location=home)
        g.store.save_npc(mara)
        at_stop(s, p)
        ruth = person(s, "Ruth", p.location)
        q = held_job(g.store, ruth, s.acting, "Carry a letter to Ruth", s.minutes, kind="deliver", issuer=mara, to_id=ruth.id,
                     to_name="Ruth", item="a letter")
        p.quests.append(q)
        p.character.key_items.append(KeyItem(id=quests.parcel_id(q), name="a letter", kind="quest", source="Mara Venn", for_whom="Ruth"))
        g.store.save_player(p)
        contract = obligations.find(g.store, q["id"])
        r = play(s, "#goto parth")
        check("delivery to the one who leaves: the walk stands", stood(r), r)
        p = g.reopen(False).player
        check("delivery to the one who leaves: the job and its parcel are gone",
              not from_(p, ruth) and not [k for k in p.character.key_items if k.id == quests.parcel_id(q)],
              ([x["title"] for x in p.quests], [k.id for k in p.character.key_items]))
        check("delivery to the one who leaves: Mara's contract is released by the job's own close", state(g, contract) == "released",
              state(g, contract))
    finally:
        g.close()


# ---- 3-5. the other callers ---------------------------------------------------------------------------------------------------------
def visitor():
    from engine import arrival_people
    g, s = game("visitor")
    try:
        here = s.player_of(s.acting).location
        n = person(s, "Pip", here, nid="arrival:pip")
        q = held_job(g.store, n, s.acting, "Hunt a fox", s.minutes)
        s.player.quests.append(q)
        g.store.save_player(s.player)
        s.visitors = [("arrival:pip", s.minutes - 1, here)]
        with s.operation("test:visitors", "f925") as op:
            s.player_of(s.acting).character.item_history.append("UNSAVED-HISTORY")
            s.visitors = arrival_people.current_visitors(s, True)
        check("a visitor's stay ends: it commits and Pip is gone", op.state == "committed" and g.store.load_npc(n.id).gone != "",
              (op.state, s.last_failure))
        p = g.reopen(False).player
        check("a visitor's stay ends: reopened, the job is gone and the earlier line kept",
              not from_(p, n) and "UNSAVED-HISTORY" in p.character.item_history, [x["title"] for x in p.quests])
    finally:
        g.close()


def ally_dies():
    g, s = game("ally")
    old = events.E["allies"]["death_when_down"]
    try:
        n = person(s, "Brann", s.player.location, role="guard")
        q = held_job(g.store, n, s.acting, "Hunt a stag", s.minutes)
        s.player.quests.append(q)
        s.player.party.append({"id": "brann1", "name": "Brann", "role": "fighter", "level": 1, "npc": n.id})
        g.store.save_player(s.player)
        events.E["allies"]["death_when_down"] = 2.0
        with s.operation("test:ally", "f925") as op:
            events.fallen_allies(s, {"ally_brann1"})
        check("an ally dies: it commits and Brann is gone", op.state == "committed" and g.store.load_npc(n.id).gone != "",
              (op.state, s.last_failure))
        p = g.reopen(False).player
        check("an ally dies: reopened, the job is gone", not from_(p, n), [x["title"] for x in p.quests])
    finally:
        events.E["allies"]["death_when_down"] = old
        g.close()


def war_host(through_scene):
    tag = "the head of a war host" + (", by record_kills" if through_scene else ", by on_kills")
    g, s = game("war_host" + ("_scene" if through_scene else ""))
    try:
        n = person(s, "Varg", s.player.location, role="guard")
        q = held_job(g.store, n, s.acting, "Hunt a boar", s.minutes)
        s.player.quests.append(q)
        g.store.save_player(s.player)
        st = g.store.load_world_state() or pulse.empty_state(s.minutes)
        st.setdefault("spawns", []).append({"id": "sp925", "defeated": False, "kills": 0, "need": 1, "npc": n.id, "name": "the host",
                                            "boss": True})
        g.store.save_world_state(st)
        foe = SimpleNamespace(spawn="sp925", creature="bandit", level=1, rank="")
        with s.operation("test:kills", "f925") as op:
            s.player_of(s.acting).character.item_history.append("UNSAVED-HISTORY")
            if through_scene:
                s.record_kills([foe])
            else:
                events.on_kills(s.store, [foe], s.minutes, s.world, live=s.live_rows())
        check(f"{tag}: it commits and Varg is gone", op.state == "committed" and g.store.load_npc(n.id).gone != "",
              (op.state, s.last_failure))
        p = g.reopen(False).player
        check(f"{tag}: reopened, the job is gone and the earlier line kept",
              not from_(p, n) and "UNSAVED-HISTORY" in p.character.item_history, [x["title"] for x in p.quests])
    finally:
        g.close()


# ---- 6. a second character's journal (doc 45 rule 8) ---------------------------------------------------------------------------------
def second_character():
    g, s, n, q = road_game("second")
    try:
        other = second(g)
        gq = held_job(g.store, n, "guest", "Hunt a second wolf", s.minutes)
        other.quests.append(gq)
        g.store.save_player(other, "guest")
        second(g, "bystander")
        bystander = g.store.player_text("bystander")
        gc = obligations.find(g.store, gq["id"])
        r = play(s, "#goto parth")
        check("a second character: the walk stands", stood(r), r)
        g.reopen(False)
        o = g.store.load_player("guest")
        check("a second character: its contract is released and its journal holds no released job",
              state(g, gc) == "released" and not from_(o, n), [x["title"] for x in o.quests])
        check("a second character: its history says it came to nothing, once",
              sum("came to nothing" in h for h in o.character.item_history) == 1, o.character.item_history[-3:])
        check("a third character holding nothing from Ruth: its row byte for byte", g.store.player_text("bystander") == bystander)
    finally:
        g.close()


# ---- 7-10. a guest scene acting after another scene's release ------------------------------------------------------------------------
def neighbour(s, here):
    return next(x for x in s.world.neighbors(here) if x in s.world.places and not x.startswith("road"))


def act(sc, how):
    """One input of a scene: a # command, a pane action, a typed line, or quit's save (f921's save outside any operation)."""
    if how == "goto":
        return play(sc, f"#goto {neighbour(sc, sc.player_of(sc.acting).location)}")
    if how == "pane":
        return play(sc, {"pane": "character", "action": "mark_quarry", "choice": "0" * 24})
    if how == "line":
        return play(sc, "I look around.")
    with redirect_stdout(io.StringIO()):
        sc.save_character(sc.acting)
    return [], [], ""


def guest_after_primary(how, versioned):
    tag = f"a guest scene's {how} after the primary's release" + (", versioned" if versioned else "")
    g, s, n, q = road_game(f"gp_{how}{'_v' if versioned else ''}")
    try:
        other = second(g, at=s.world.start_location)
        gq = held_job(g.store, n, "guest", "Hunt a second wolf", s.minutes)
        other.quests.append(gq)
        g.store.save_player(other, "guest")
        gs = g.session.scene(g.catalog, g.store.load_player("guest"))
        gc = obligations.find(g.store, gq["id"])
        if versioned:
            g.store._shared_actor_rows = True
        r = play(s, "#goto parth")
        check(f"{tag}: the primary's walk stands and the guest's saved row lost the job",
              stood(r) and not from_(g.store.load_player("guest"), n), r)
        r = act(gs, how)
        check(f"{tag}: it stands", stood(r), r)
        check(f"{tag}: live and saved, the job stays gone",
              not from_(gs.player_of("guest"), n) and not from_(g.store.load_player("guest"), n),
              ([x["title"] for x in gs.player_of("guest").quests], [x["title"] for x in g.store.load_player("guest").quests]))
        g.reopen(False)
        check(f"{tag}: reopened, no released job and the contract released",
              not from_(g.store.load_player("guest"), n) and state(g, gc) == "released")
    finally:
        g.close()


def primary_after_guest(how, versioned):
    tag = f"the primary's {how} after a guest scene's release" + (", versioned" if versioned else "")
    g, s = game(f"pg_{how}{'_v' if versioned else ''}")
    try:
        other = second(g, at=s.world.start_location)
        at_stop(s, other)
        g.store.save_player(other, "guest")
        gs = g.session.scene(g.catalog, g.store.load_player("guest"))
        n = person(gs, "Ruth", other.location)
        q = held_job(g.store, n, s.acting, "Hunt a wolf", s.minutes)
        s.player.quests.append(q)
        g.store.save_player(s.player)
        pc = obligations.find(g.store, q["id"])
        if versioned:
            g.store._shared_actor_rows = True
        r = play(gs, "#goto parth")
        check(f"{tag}: the guest's walk stands and the primary's saved row lost the job", stood(r) and not from_(g.store.load_player(), n), r)
        r = act(s, how)
        check(f"{tag}: it stands", stood(r), r)
        check(f"{tag}: live and saved, the job stays gone", not from_(s.player_of(s.acting), n) and not from_(g.store.load_player(), n))
        p = g.reopen(False).player
        check(f"{tag}: reopened, no released job and the contract released", not from_(p, n) and state(g, pc) == "released")
    finally:
        g.close()


# ---- 11. the primary's operation does not stand, with a guest scene live -------------------------------------------------------------
def not_standing_with_guest(kind):
    tag = ("a rollback" if kind == "rollback" else "a NeedAnswer raised in a plain operation") + " after releasing a guest's job"
    g, s, n, q = road_game(f"standdown_{kind}")
    try:
        other = second(g, at=s.world.start_location)
        gq = held_job(g.store, n, "guest", "Hunt a second wolf", s.minutes)
        other.quests.append(gq)
        g.store.save_player(other, "guest")
        gs = g.session.scene(g.catalog, g.store.load_player("guest"))
        gc = obligations.find(g.store, gq["id"])
        with s.operation("test:enter-fails", "f925") as op:
            s.enter("parth")
            if kind == "rollback":
                raise RuntimeError("the operation fails after the release")
            raise asked.NeedAnswer("f925", lambda: None)
        check(f"{tag}: the primary's operation does not stand", op.state == "rolled_back", op.state)
        check(f"{tag}: the database and the guest scene still hold the job, its contract active",
              state(g, gc) == "active" and from_(g.store.load_player("guest"), n) == [gq["id"]]
              and from_(gs.player_of("guest"), n) == [gq["id"]])
        act(gs, "goto")
        g.reopen(False)
        check(f"{tag}: after the guest's next input, journal and contract agree",
              from_(g.store.load_player("guest"), n) == [gq["id"]] and state(g, gc) == "active", state(g, gc))
    finally:
        g.close()


# ---- 12. the non-acting character's hires and warrants --------------------------------------------------------------------------------
def hires_and_warrants():
    g, s, n, q = road_game("hires")
    try:
        other = second(g, at=s.world.start_location)
        other.quests.append(held_job(g.store, n, "guest", "Hunt a second wolf", s.minutes))
        other.party.append({"id": "hob1", "name": "Hob", "role": "fighter", "level": 1,
                            "memories": [{"day": 1, "text": "We met at the gate.", "weight": 3, "count": 1, "kind": "event"},
                                         {"day": 2, "text": "You told me of the wolf.", "weight": 2, "count": 2, "kind": "fact", "key": "wolf"}]})
        other.public_persona = PublicPersona(name="Gil", disguise="hood")
        other.heat = {"parth": {"heat": 40, "day": 1, "issued": True, "open": True}}
        g.store.save_player(other, "guest")
        mem0, heat0 = memory.records(g.store, "hire:hob1"), g.store.load_player("guest").heat
        party0 = [{k: v for k, v in m.items() if k != "memories"} for m in g.store.load_player("guest").party]
        r = play(s, "#goto parth")
        after = g.store.load_player("guest")
        check("the guest's row saved by the release: the walk stands and the job is gone", stood(r) and not from_(after, n), r)
        check("...its hire's memory rows, warrants and party are as they were",
              memory.records(g.store, "hire:hob1") == mem0 and after.heat == heat0
              and [{k: v for k, v in m.items() if k != "memories"} for m in after.party] == party0,
              (len(mem0), len(memory.records(g.store, "hire:hob1")), after.heat))
    finally:
        g.close()


# ---- 13. a live record with no saved row ----------------------------------------------------------------------------------------------
def live_record_no_row():
    g, s, n, q = road_game("no_row")
    try:
        ch, _ = simlib.make_character("mage", Random(3))
        ch.id = "ghost"
        ghost = PlayerState(character=ch, location=s.player.location)
        ghost.quests.append(held_job(g.store, n, "ghost", "Hunt a third wolf", s.minutes))
        with s.operation("test:ghost", "f925") as op:
            pulse.remove_npc(g.store, s.world, n, "moved on", s.minutes, dead=False, live=[ghost])
        check("a live record with no saved row: it commits", op.state == "committed", (op.state, s.last_failure))
        check("...the record lost the released job and no row was made for it",
              not from_(ghost, n) and g.store.player_text("ghost") is None, [x["title"] for x in ghost.quests])
    finally:
        g.close()


# ---- 14. a rollback after the release, and an ask after it ----------------------------------------------------------------------------
def rollback_then_walk():
    g, s, n, q = road_game("rollback")
    try:
        contract = obligations.find(g.store, q["id"])
        with s.operation("test:enter-fails", "f925") as op:
            s.enter("parth")
            raise RuntimeError("the operation fails after the release")
        live = s.player_of(s.acting)
        check("a rollback after the release: the job held, the contract active, Ruth here, the character on the stop",
              op.state == "rolled_back" and from_(live, n) == [q["id"]] and state(g, contract) == "active"
              and not g.store.load_npc(n.id).gone and live.road and live.location == live.road["id"],
              (op.state, state(g, contract), live.location))
        r = play(s, "#goto parth")
        p = g.reopen(False).player
        check("...then the walk: the job goes for good", stood(r) and not from_(p, n) and state(g, contract) == "released", r)
    finally:
        g.close()


def ask_after_release():
    g, s, n, q = road_game("asked")
    try:
        contract = obligations.find(g.store, q["id"])
        asks = []

        def body(op):
            s.enter("parth")
            return asked.call("f925", "f925-ask-after-release", lambda: asks.append(1) or "answered", outside=True)
        op, got = s.asked_operation("test:asked", "f925", body)
        live = s.player_of(s.acting)
        check("an ask after the release: asked once, then the attempt stands", op.state == "committed" and got == "answered"
              and asks == [1], (op.state, got, asks))
        p = g.reopen(False).player
        check("...live and reopened the job is gone, its contract released",
              not from_(live, n) and not from_(p, n) and state(g, contract) == "released")
        check("...and the release is written once", sum("came to nothing" in h for h in p.character.item_history) == 1,
              p.character.item_history[-3:])
    finally:
        g.close()


# ---- 18. a situation lost, its fallout sending the giver away (events.lose -> apply_effects -> apply_one -> remove_npc) ----------------
def situation_lost():
    from engine import situation_parts
    g, s = game("situation_lost")
    real = situation_parts.follow, situation_parts.touched, situation_parts.reading
    try:
        here = s.player_of(s.acting).location
        n = person(s, "Odo", here)
        q = held_job(g.store, n, s.acting, "Hunt a hare", s.minutes)
        s.player.quests.append(q)
        g.store.save_player(s.player)
        other = second(g, at=s.world.start_location)
        gq = held_job(g.store, n, "guest", "Hunt a second hare", s.minutes)
        other.quests.append(gq)
        g.store.save_player(other, "guest")
        pc, gc = obligations.find(g.store, q["id"]), obligations.find(g.store, gq["id"])
        st = g.store.load_world_state() or pulse.empty_state(s.minutes)
        st.setdefault("threads", []).append({
            "id": "th925", "title": "The hare trouble", "tier": "normal", "place": here, "status": "active", "made": s.minutes,
            "times": [s.minutes, s.minutes + 9 * 1440], "heart": {"threats": []}, "groups": ["everyone"], "clues": [], "paths": [],
            "stage": 0, "stages": [{"description": "Trouble.", "effects": []}],
            "fallout": {"description": "Odo gives up on the town.", "effects": [{"kind": "leave", "npc": n.id, "text": "left the town for good"}]}})
        g.store.save_world_state(st)
        situation_parts.follow = lambda *a, **k: []
        situation_parts.touched = lambda th: True
        situation_parts.reading = lambda *a, **k: SimpleNamespace(over=True, ending="lost", contributors=[])
        with s.operation("test:after-pulse", "f925") as op:
            s.player_of(s.acting).character.item_history.append("UNSAVED-HISTORY")
            events.read_ends(s)
        situation_parts.follow, situation_parts.touched, situation_parts.reading = real
        th = pulse.thread_of(g.store.load_world_state(), "th925")
        check("a situation lost: it commits, the situation ended lost and Odo gone by its fallout",
              op.state == "committed" and th["status"] == "ended" and g.store.load_npc(n.id).gone != "", (op.state, th["status"], s.last_failure))
        check("...live, the job is gone", not from_(s.player_of(s.acting), n), [x["title"] for x in s.player_of(s.acting).quests])
        p = g.reopen(False).player
        check("...reopened, the job is gone, its contract released and the earlier line kept",
              not from_(p, n) and state(g, pc) == "released" and "UNSAVED-HISTORY" in p.character.item_history,
              ([x["title"] for x in p.quests], state(g, pc)))
        check("...the release is written once", sum("Hunt a hare" in h and "came to nothing" in h for h in p.character.item_history) == 1,
              p.character.item_history[-3:])
        o = g.store.load_player("guest")
        check("...a second character's row: the job gone, its contract released, the release written once",
              not from_(o, n) and state(g, gc) == "released" and sum("came to nothing" in h for h in o.character.item_history) == 1,
              ([x["title"] for x in o.quests], state(g, gc), o.character.item_history[-3:]))
    finally:
        situation_parts.follow, situation_parts.touched, situation_parts.reading = real
        g.close()


# ---- 19. a delivery addressed by name only: the loose match is the scene's own character's; no row unnamed is read -----------------
def by_name_scope():
    g, s = game("by_name")
    try:
        p = s.player_of(s.acting)
        mara = NPC(id="mara", name="Mara Venn", people="human", role="merchant", location=p.location)
        g.store.save_npc(mara)
        at_stop(s, p)
        ruth = person(s, "Ruth", p.location, nid="npc_ruth925")
        mine = held_job(g.store, ruth, s.acting, "Carry a letter to Ruth Venn", s.minutes, kind="deliver", issuer=mara,
                        to_name="Ruth Venn", item="a letter")
        p.quests.append(mine)
        g.store.save_player(p)
        far = second(g, "far", at=s.world.start_location)
        far_hunt = held_job(g.store, ruth, "far", "Hunt a wolf for Ruth", s.minutes)
        theirs = held_job(g.store, ruth, "far", "Carry a parcel to Ruth Venn", s.minutes, kind="deliver", issuer=mara,
                          to_name="Ruth Venn", item="a parcel")
        far.quests.extend([far_hunt, theirs])
        g.store.save_player(far, "far")
        second(g, "bystander")
        mc, tc = obligations.find(g.store, mine["id"]), obligations.find(g.store, theirs["id"])
        parsed, real, remove = [], g.store._player_from_row, pulse.remove_npc

        def counted(*a, **k):
            g.store._player_from_row = lambda slot, raw: parsed.append(slot) or real(slot, raw)
            try:
                return remove(*a, **k)
            finally:
                g.store._player_from_row = real
        pulse.remove_npc = counted
        try:
            with s.operation("test:walk", "f925") as op:
                s.enter("parth")
        finally:
            pulse.remove_npc = remove
        check("by name: the walk commits", op.state == "committed", (op.state, s.last_failure))
        check("...a character elsewhere: its delivery to a longer name holding hers is kept, its contract active; its job from her goes",
              [x["id"] for x in g.store.load_player("far").quests] == [theirs["id"]] and state(g, tc) == "active",
              ([x["title"] for x in g.store.load_player("far").quests], state(g, tc)))
        p = g.reopen(False).player
        check("...the acting character's own delivery by name goes as before f925, its contract released",
              mine["id"] not in [x["id"] for x in p.quests] and state(g, mc) == "released"
              and sum("Carry a letter" in h and "came to nothing" in h for h in p.character.item_history) == 1,
              ([x["title"] for x in p.quests], state(g, mc)))
        check("...a row that never names her is never read whole", "bystander" not in parsed, parsed)
    finally:
        g.close()


# ---- 16. the fence --------------------------------------------------------------------------------------------------------------------
FENCED = {"remove_npc", "on_kills", "town_outcome", "_catch_people", "apply_effects", "apply_one", "leave_town", "end_stays", "moved_on"}
EXEMPT = ("scenes/arc_actions.py", 'pulse.remove_npc(self.store, self.world, npc, how, self.minutes, dead=state == "executed", '
          "mourned=False, live=())")       # (f925) saved just before and reloaded just after: no live copy to hand on


def fence_findings(root):
    """Every call of a fenced writer, from a function with a scene in hand (in scenes/, or with a parameter ws or scene, or a method of a
    class named as a scene), whose `live=` is missing or anything but a call of live_rows(); the one exemption by its call's text."""
    found = set()
    for path in simlib.game_files(ROOT, with_tools=True):
        rel = Path(path).as_posix()
        src = (Path(root) / path).read_text(encoding="utf-8")
        tree = ast.parse(src)
        held = set()
        for cls in [x for x in ast.walk(tree) if isinstance(x, ast.ClassDef) and x.name.endswith("Scene")]:
            held |= {id(fn) for fn in ast.walk(cls) if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for fn in [x for x in ast.walk(tree) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
            if not (rel.startswith("scenes/") or params & {"ws", "scene"} or id(fn) in held):
                continue
            for call in [x for x in ast.walk(fn) if isinstance(x, ast.Call)]:
                f = call.func
                if (f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else "") not in FENCED:
                    continue
                kw = next((k for k in call.keywords if k.arg == "live"), None)
                rows = (kw is not None and isinstance(kw.value, ast.Call) and isinstance(kw.value.func, ast.Attribute)
                        and kw.value.func.attr == "live_rows")
                text = " ".join(ast.get_source_segment(src, call).split()).replace("( ", "(")
                if not rows and (rel, text) != EXEMPT:
                    found.add(f"{rel}:{call.lineno} {fn.name} {'no live=' if kw is None else 'live=' + ast.unparse(kw.value)}")
    return sorted(found)


def fence():
    sig = inspect.signature(pulse.remove_npc).parameters.get("live")
    check("fence: remove_npc's live is required", sig is not None and sig.default is inspect.Parameter.empty,
          "absent" if sig is None else repr(sig.default))
    found = fence_findings(ROOT)
    check("fence: every call of a fenced writer with a scene in hand passes its live_rows() (drop_prisoner's one call excepted)",
          not found, "; ".join(found))


# ---- 17. reopened, then #quests ------------------------------------------------------------------------------------------------------
def quests_after_reopen():
    g, s, n, q = road_game("quests_look")
    try:
        keep = quests._quest("hunt", "F", "Hunt a boar", s.minutes, False, creature="boar")
        s.player.quests.append(keep)
        g.store.save_player(s.player)
        play(s, "#goto parth")
        r = g.reopen(False)
        shown = []
        console.put("panel", lambda name, data=None, *a, **k: shown.append((name, data)) or False)
        play(r, "#quests")
        rows = str([d for name, d in shown if name == "quests"])
        check("reopened, then #quests: the released job is absent and the kept one shown", "Hunt a boar" in rows and "Hunt a wolf" not in rows,
              rows[:300])
    finally:
        console.put("panel", lambda *a, **k: False)
        g.close()


if sys.argv[1:2] == ["--fence"]:                    # (f925) the fence alone, over a copy of the tree: for planting a fault in it
    _found = fence_findings(sys.argv[2])
    print("\n".join(_found) or "no findings", file=sys.__stdout__)
    sys.exit(1 if _found else 0)

run("roadside", lambda: roadside(False))
run("roadside versioned", lambda: roadside(True))
run("versioned, nothing held", versioned_nothing_held)
run("same operation", same_operation)
run("delivery", delivery_to_the_one_who_leaves)
run("visitor", visitor)
run("ally", ally_dies)
run("war host", lambda: war_host(False))
run("war host, record_kills", lambda: war_host(True))
run("second character", second_character)
for _how in ("goto", "pane", "line", "save"):
    for _v in (False, True):
        run(f"guest after primary {_how}", lambda h=_how, v=_v: guest_after_primary(h, v))
        run(f"primary after guest {_how}", lambda h=_how, v=_v: primary_after_guest(h, v))
run("rollback with a guest", lambda: not_standing_with_guest("rollback"))
run("a NeedAnswer in a plain operation with a guest", lambda: not_standing_with_guest("need-answer"))
run("hires and warrants", hires_and_warrants)
run("live record, no row", live_record_no_row)
run("rollback", rollback_then_walk)
run("ask after release", ask_after_release)
run("situation lost", situation_lost)
run("by name", by_name_scope)
run("fence", fence)
run("#quests after reopen", quests_after_reopen)

print("ALL PASS" if not bad else f"{len(bad)} FAILED", file=sys.__stdout__)
sys.exit(1 if bad else 0)
