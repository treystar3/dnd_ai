"""A removal with no yes of the relief check for that condition is refused, at the write and before any die (c210, trial 62 step S4).

Three locks, each tested on the beam and on the snapped axle of road_holder_c210_test:
- engine/road_rescue.py remove refuses (False, nothing written) unless the operation open now holds a yes of the relief check for this
  actor, this condition's id and these exact words; in an operation the road write check watches and in one it does not.
- Before any die: default_attempt raises before its roll, and the ruling's road resolution (engine/act.py resolve) gives the refusal
  act_outcome.unsupported gives, before its roll, when no yes is held.
- At commit: engine/road_aid_writes.py verify requires the yes again for any removal it finds, read from the operation it verifies.
Each lock is keyed on the actor, the condition's id and (before the commit) the words; a refusal spends nothing (no time, no row
but what a refusal leaves, no deed, no passage, no ticker line, the character's record unchanged). The yes routes still remove and
pay once, charging the minutes they charge today (P1, P2, P3, P6 and a success given back and run again). Scans over every module of
the game's code pin who may remove a need, settle one, write a condition's `removed`, or write an operation's relief verdicts.

Run: python tools/sim/road_relief_write_c210_test.py"""
import ast
from contextlib import contextmanager
from copy import deepcopy
import inspect
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_relief_routes_c210_test as routes  # noqa: E402
from tools.sim import road_relief_plain_c210_test as plain  # noqa: E402
from tools.sim import road_relief_waiting_c210_test as waiting  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from tools.sim import road_relief_c210_test as relief_scan  # noqa: E402
from engine import act, act_outcome, actor, asked as asking, checks, operation, road_aid_writes, road_relief, road_rescue, roads  # noqa: E402
from engine.domain_events import Deed  # noqa: E402
from scenes.world import WorldScene  # noqa: E402
from storage import statehash  # noqa: E402

check, asked, MODE = routes.check, routes.asked, routes.MODE
OTHER = "I sing to the traveler until the sun goes down."      # other words, judged on their own
ELSE = "someone_else"                                         # another actor's id
NEEDS = (("beam", False), ("axle", True))
WATCHED, UNWATCHED = "action:other", "test:remove"           # the road write check watches the first only
CHANGED = "The road need changed during its check"
STATUS = ("Resolved the earlier need", "The need remains")
LOCK = "Road aid write check: removal has no yes of the relief check"


def line_of(on_axle):
    return axle.METHOD if on_axle else controlled.METHOD


def status_lines(page):
    return [x["text"] for x in page if x["text"].startswith(STATUS)]


def remove(ws, me, condition_id, text):
    """road_rescue.remove with the words, or without them where the code under test does not take them yet (the test is written
    first: against the old signature it shows the removal the clause forbids, not a TypeError)."""
    if len(inspect.signature(road_rescue.remove).parameters) >= 4:
        return road_rescue.remove(ws, me, condition_id, text)
    return road_rescue.remove(ws, me, condition_id)


def saved(ws, me):
    """What the save holds of the character's need, purse and standing, and the state's digest."""
    p = ws.store.load_player(me)
    return dict(digest=statehash.digest(ws.store), aid=deepcopy(p.road["aid"]), coins=p.character.coins,
                reputation=dict(p.reputation))


def held(ws, me):
    p = ws.player_of(me)
    return dict(aid=deepcopy(p.road["aid"]), coins=p.character.coins, reputation=dict(p.reputation))


def player_record(ws, me):
    """The character's whole record as the game holds it (the save's copy may lack fields the game fills in when it loads)."""
    return ws.player_of(me).model_dump(mode="json")


@contextmanager
def spending(ws, me):
    """What a refusal must not spend, noted while it runs: every deed noticed and every passage queued (in any attempt of the
    operation), and the clock and the character's whole saved record (purse, stamina, health, standing, party, need) before and
    after."""
    seen = dict(deeds=[], tells=[], clock=ws.minutes, record=player_record(ws, me))
    real_notice, real_tell = WorldScene.notice, act_outcome.tell

    def notice(self, event, *people):
        if isinstance(event, Deed):
            seen["deeds"].append(type(event).__name__)
        return real_notice(self, event, *people)

    def tell(ws_, event):
        seen["tells"].append(str(event)[:80])
        return real_tell(ws_, event)
    try:
        with patch.object(WorldScene, "notice", notice), patch.object(act_outcome, "tell", tell):
            yield seen
    finally:
        seen.update(clock_after=ws.minutes, record_after=player_record(ws, me))


def differences(a, b, at=""):
    """The paths at which two saved records differ, with the two values at each leaf."""
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted(set(a) | set(b), key=str) for d in differences(a.get(k), b.get(k), f"{at}.{k}" if at else str(k))]
    return [] if a == b else [f"{at}: {str(a)[:60]} -> {str(b)[:60]}"]


def nothing_spent(where, seen, page, rows=None, want_rows=(), idle=()):
    """The refusal spent nothing: the clock where it was, no deed noticed, no passage queued, no ticker line, the character's record
    as before (or changed only as a turn that does nothing changes it: `idle`), and (where given) the operation's rows exactly what
    a refusal leaves."""
    check(seen["clock_after"] == seen["clock"], f"{where}: the clock where it was ({seen['clock']} -> {seen['clock_after']})")
    check(not seen["deeds"] and not seen["tells"], f"{where}: no deed noticed and no passage queued ({seen['deeds']}, {seen['tells']})")
    ticker = [x["text"] for x in page if x["kind"] == "ledger"]
    check(not ticker, f"{where}: no ticker line ({ticker})")
    changed = differences(seen["record"], seen["record_after"])
    check(changed == list(idle), f"{where}: the character's record as before, stamina, health and purse among it"
                                 f"{', but for what a Look changes' if idle else ''} ({changed})")
    if rows is not None:
        check(list(rows) == list(want_rows), f"{where}: the operation's rows are exactly {list(want_rows)} ({list(rows)})")


def with_mode(verdict, fn):
    MODE.update(verdict=verdict)
    try:
        return fn()
    finally:
        MODE.update(verdict="yes")


# ---------------------------------------------------------------- 1: remove refuses with no yes for this actor, condition and words

def verdict_setups(me, option):
    """Each way the operation can hold no yes for (me, this condition, these words), set up the way the game does it: through
    road_relief.allowed with the stub's answer."""
    real_prompt = road_relief.prompt

    def another_actor(ws, line):
        # The check's request is built from the acting character's state; the verdict is filed under the other id.
        with patch.object(road_relief, "prompt", lambda ws_, a, o, t: real_prompt(ws_, me, o, t)):
            road_relief.allowed(ws, ELSE, option, line)
    return (
        ("no verdict on the operation", "yes", lambda ws, line: None),
        ("a no", "no", lambda ws, line: road_relief.allowed(ws, me, option, line)),
        ("a check that could not be asked", "down", lambda ws, line: road_relief.allowed(ws, me, option, line)),
        ("a yes for another condition's id", "yes",
         lambda ws, line: road_relief.allowed(ws, me, dict(option, condition=option["condition"] + ":another"), line)),
        ("a yes for another actor", "yes", another_actor),
        ("a yes for other words", "yes", lambda ws, line: road_relief.allowed(ws, me, option, OTHER)),
        # (round two) the right yes held for the line, and remove handed no words at all
        (LEFT_OUT, "yes", lambda ws, line: road_relief.allowed(ws, me, option, line)),
    )


LEFT_OUT = "the words left out (text=None), a right yes held for the line"


def remove_in(game, kind, setup, line, words=None):
    """remove called inside a restartable operation of `kind`, after the road write is authorized as take_up and the default check
    authorize it (before the verdict is known) and after `setup` has asked the check. `words`: what remove is handed (the line by
    default; LEFT_OUT hands it None)."""
    ws = game.scene
    me = ws.acting
    option = road_rescue.option(ws, me)
    out = {}
    handed = None if words == LEFT_OUT else line

    def body(op):
        out.clear()
        road_aid_writes.authorize_attempt(ws, me)
        setup(ws, line)
        out.update(watched=getattr(op, "road_permissions", None) is not None, relief=dict(op.relief))
        out["removed"] = remove(ws, me, option["condition"], handed)
    with actor.bind(ws.actor):
        op, _ = ws.asked_operation(kind, line, body)
    out.update(op=op)
    return out


def remove_refused():
    for need, on_axle in NEEDS:
        line = line_of(on_axle)
        for kind in (WATCHED, UNWATCHED):
            watched = kind == WATCHED
            how = "watched" if watched else "unwatched"
            for what, verdict, _ in verdict_setups("", None):
                where = f"{need}, {how} operation, remove with {what}"
                with routes.stop(True, on_axle) as (game, stub, shown):
                    ws = game.scene
                    me = ws.acting
                    cases = dict((w, s) for w, _, s in verdict_setups(me, road_rescue.option(ws, me)))
                    before, memory = saved(ws, me), held(ws, me)
                    shown.clear()
                    with spending(ws, me) as seen:
                        out = with_mode(verdict, lambda: remove_in(game, kind, cases[what], line,
                                                                   LEFT_OUT if what == LEFT_OUT else None))
                    op = out["op"]
                    nothing_spent(where, seen, shown, op.rows, [])
                    check(out.get("watched") == watched and op.state == "committed" and not op.crashed,
                          f"{where}: the operation ({'' if watched else 'not '}watched) committed, no crash "
                          f"({op.state}, {op.failure[:100]!r})")
                    check(out.get("removed") is False, f"{where}: refused, remove returned False ({out.get('removed')!r}, {out.get('relief')})")
                    aid = ws.player_of(me).road["aid"]
                    check(saved(ws, me) == before and held(ws, me) == memory and not aid.get("helped")
                          and not aid["condition"].get("removed"),
                          f"{where}: the condition as it was, the need not helped, coins and standing unchanged, nothing saved")
                    check(not status_lines(shown), f"{where}: no status line printed ({status_lines(shown)})")
            where = f"{need}, {how} operation, remove with the right yes"
            with routes.stop(True, on_axle) as (game, stub, shown):
                ws = game.scene
                me = ws.acting
                option = road_rescue.option(ws, me)
                before, clock = saved(ws, me), ws.minutes
                out = remove_in(game, kind, lambda ws_, line_: road_relief.allowed(ws_, me, option, line_), line)
                op = out["op"]
                after = saved(ws, me)
                check(ws.minutes == clock, f"{where}: remove itself charges no time, as today ({clock} -> {ws.minutes})")
                rewards = [r for r in op.rows if r.get("why") == "reward"]
                check(op.state == "committed" and not op.crashed and out.get("removed") is True,
                      f"{where}: removed, the operation committed ({op.state}, {op.failure[:100]!r})")
                check(after["aid"].get("helped") and after["aid"]["condition"].get("removed") == dict(kind="attempt", actor=me, operation=op.id)
                      and after["coins"] > before["coins"] and after["reputation"] != before["reputation"] and len(rewards) == 1
                      and rewards[0]["amount"] == after["coins"] - before["coins"],
                      f"{where}: settled and paid once, as today ({len(rewards)} rewards)")


# ---------------------------------------------------------------- 2: default_attempt fails before its die with no yes

def default_in(game, setup, line, *, kind=WATCHED, open_op=True):
    """default_attempt reached after `setup`, with every die drawn noted and the scene's stream compared around it."""
    ws = game.scene
    me = ws.acting
    option = road_rescue.option(ws, me)
    rolls, out = [], {}
    real = checks.roll

    def spy(*a, **k):
        rolls.append(a)
        return real(*a, **k)

    def attempt():
        state, clock = ws.rng.getstate(), ws.minutes
        try:
            out["minutes"] = road_rescue.default_attempt(ws, me, option, line)
        except ValueError as e:
            out["error"] = str(e)
            raise
        finally:
            out.update(same_stream=ws.rng.getstate() == state, advanced=ws.minutes - clock)

    def body(op):
        out.clear()
        rolls.clear()                  # each attempt of the operation counts its own dice: the one that stands is the last
        setup(ws, line)
        out["rows_before"] = list(op.rows)
        attempt()
        out["rows"] = list(op.rows)
    with patch.object(checks, "roll", spy), actor.bind(ws.actor):
        if open_op:
            op, _ = ws.asked_operation(kind, line, body)
        else:
            op = None
            try:
                attempt()
            except ValueError:
                pass
    out.update(op=op, rolls=rolls)
    return out


def default_before_die():
    for need, on_axle in NEEDS:
        line = line_of(on_axle)
        cases = (("no verdict on the operation", "yes", None), ("a no", "no", "mine"),
                 ("a yes for other words", "yes", "other words"), ("no operation open", "yes", "no operation"))
        for what, verdict, how in cases:
            where = f"{need}, default_attempt reached with {what}"
            with routes.stop(True, on_axle) as (game, stub, shown):
                ws = game.scene
                me = ws.acting
                option = road_rescue.option(ws, me)
                setup = {None: lambda ws_, l_: None, "no operation": lambda ws_, l_: None,
                         "mine": lambda ws_, l_: road_relief.allowed(ws_, me, option, l_),
                         "other words": lambda ws_, l_: road_relief.allowed(ws_, me, option, OTHER)}[how]
                before, memory = saved(ws, me), held(ws, me)
                shown.clear()
                with spending(ws, me) as seen:
                    out = with_mode(verdict, lambda: default_in(game, setup, line, open_op=how != "no operation"))
                op = out["op"]
                print(f"    {where}: {out.get('error')!r}")
                nothing_spent(where, seen, shown, op.rows if op is not None else None, [])
                check(out.get("advanced") == 0, f"{where}: no time charged inside default_attempt ({out.get('advanced')})")
                check(CHANGED in out.get("error", "") and "relief check" in out.get("error", ""),
                      f"{where}: it raises the error remove's refusal raises, naming what is missing ({out.get('error')!r})")
                check(not out["rolls"] and out.get("same_stream") is True,
                      f"{where}: no die drawn ({len(out['rolls'])} rolls) and the scene's random stream where it was")
                if op is not None:
                    check(op.state == "rolled_back" and op.crashed and CHANGED in op.failure,
                          f"{where}: the operation fails and is rolled back ({op.state}, {op.failure[:100]!r})")
                check(saved(ws, me) == before and held(ws, me) == memory, f"{where}: nothing written or saved")
                check(not status_lines(shown), f"{where}: no status line printed ({status_lines(shown)})")
        # The control: with the right yes the die is drawn from the scene's stream, so the two proofs above can see a draw.
        where = f"{need}, default_attempt with the right yes (the control)"
        with routes.stop(True, on_axle) as (game, stub, shown):
            ws = game.scene
            me = ws.acting
            option = road_rescue.option(ws, me)
            out = default_in(game, lambda ws_, l_: road_relief.allowed(ws_, me, option, l_), line)
            check(len(out["rolls"]) == 1 and out.get("same_stream") is False and out["op"].state == "committed" and "error" not in out,
                  f"{where}: one die drawn from the scene's stream, the operation committed ({len(out['rolls'])}, {out.get('error')!r})")
            minutes = roads.R["aid_weights"]["need"]["default_overcome"]["minutes"]
            check(out.get("minutes") == minutes and out.get("advanced") == 0,
                  f"{where}: it charges exactly the default check's {minutes} minutes, returned to its caller, as today "
                  f"({out.get('minutes')}, {out.get('advanced')} advanced inside)")


# ---------------------------------------------------------------- 3: a ruling's relief resolved with no yes is refused before its die

def resolving(fn):
    """Run fn with every call of act.resolve noted: the road it resolved, what it returned, and whether the scene's stream moved."""
    calls = []
    real = act.resolve

    def spy(ws, actor_id, T, v, words, text, made, **k):
        state = ws.rng.getstate()
        out = real(ws, actor_id, T, v, words, text, made, **k)
        calls.append(dict(road=k.get("road"), out=out, same_stream=ws.rng.getstate() == state))
        return out
    with patch.object(act, "resolve", spy):
        turn = fn()
    turn["resolved"] = calls
    return turn


def taken_off(real):
    """The seam 'verdict taken off the operation after the ruling was asked': decide is handed the ruling with the operation's
    verdicts cleared."""
    def decide(*a, **k):
        operation.current().relief.clear()
        return real(*a, **k)
    return decide


def misfiled(kind):
    """(round two) allowed answering True and putting on the operation a yes for something else only: other words, another
    condition's id, or another actor."""
    def allowed(ws, actor_id, option, text):
        key = {"words": (actor_id, option["condition"], OTHER), "condition": (actor_id, option["condition"] + ":another", text),
               "actor": (ELSE, option["condition"], text)}[kind]
        operation.current().relief[key] = True
        return True
    return allowed


def ruled_minutes(degree, fail="time_lost"):
    """The minutes a turn with a ruled attempt on the need charges today: the step's own (actions TIME_COST, an `other` step) and the
    outcome's by its degree (act.yaml; the stub's ruling fails as time_lost)."""
    from engine.actions import TIME_COST
    if degree in ("success", "strong success"):
        outcome = act.A["success_minutes"]
    else:
        outcome = act.A["partial"]["minutes"] if degree == "partial" else act.A["fails"][fail]["minutes"]
    return int(outcome) + int(TIME_COST["other"])


def resolve_before_die():
    seams = (("allowed answers True without recording a verdict", lambda: patch.object(road_relief, "allowed", lambda *a, **k: True)),
             ("the verdict taken off the operation after the ruling was asked", lambda: patch.object(act, "decide", taken_off(act.decide))),
             ("a yes on the operation for other words only", lambda: patch.object(road_relief, "allowed", misfiled("words"))),
             ("a yes on the operation for another condition's id only", lambda: patch.object(road_relief, "allowed", misfiled("condition"))),
             ("a yes on the operation for another actor only", lambda: patch.object(road_relief, "allowed", misfiled("actor"))))
    for need, on_axle in NEEDS:
        line = line_of(on_axle)
        # A first full turn fills in what the game derives when it is played (the ability book seen, the prepared loadout, the
        # pronoun): a Look at a fresh stop shows that change, and a refused turn may change no more than it.
        with routes.stop(True, on_axle) as (game, stub, shown):
            with spending(game.scene, game.scene.acting) as idle:
                waiting.look(game, stub, shown)
        idle = differences(idle["record"], idle["record_after"])
        print(f"    {need}: what a Look changes in the character's record: {idle}")
        for route in ("P3", "P4"):
            for seam, patched in seams:
                where = f"{need} {route}, relief resolved with no yes ({seam})"
                with routes.stop(True, on_axle) as (game, stub, shown):
                    with patched(), spending(game.scene, game.scene.acting) as seen:
                        turn = resolving(lambda: routes.one(game, stub, shown, route, line, degree=None))
                steps = [op for op in (turn["receipt"] or {}).get("operations", []) if op["kind"].startswith("action:")]
                nothing_spent(where, seen, turn["page"], [r["kind"] for op in steps for r in op["rows"]], ["refused"], idle)
                check(turn["after"]["minute"] == turn["before"]["minute"],
                      f"{where}: the turn's clock where it was ({turn['before']['minute']} -> {turn['after']['minute']})")
                rulings = asked(turn, "ActRuling")
                road = [c for c in turn["resolved"] if c["road"]]
                aid = turn["after"]["aid"]
                check(len(rulings) == 1 and routes.REACHABLE in rulings[0]["user"] and len(road) == 1,
                      f"{where}: the ruling was offered the relief and its road resolution was reached ({turn['tasks']}, {len(road)})")
                check(not turn["rolls"] and bool(road) and road[0]["same_stream"],
                      f"{where}: no die drawn ({turn['rolls']}) and the scene's stream where it was")
                check(bool(road) and road[0]["out"] == "" and any(x["text"] == routes.UNSETTLED for x in turn["page"])
                      and not status_lines(turn["page"]),
                      f"{where}: the refusal unsupported gives, and no status line ({[x['text'][:60] for x in turn['page']]})")
                ops = [op for op in (turn["receipt"] or {}).get("operations", []) if op["kind"].startswith("action:")]
                check(bool(ops) and not turn["crash"], f"{where}: the operation committed cleanly ({turn['crash'][:100]!r})")
                check(routes.unchanged(turn) and not aid.get("helped") and not aid["condition"].get("removed")
                      and not [r for op in ops for r in op["rows"] if r.get("why") == "reward"],
                      f"{where}: nothing removed or paid, coins and standing unchanged")
        # The control: with the real yes the die is drawn from the scene's stream.
        where = f"{need} P3, relief resolved with the yes (the control)"
        with routes.stop(True, on_axle) as (game, stub, shown):
            turn = resolving(lambda: routes.one(game, stub, shown, "P3", line, degree=None))
        road = [c for c in turn["resolved"] if c["road"]]
        check(bool(turn["rolls"]) and bool(road) and not road[-1]["same_stream"],
              f"{where}: the attempt that stood drew its die from the scene's stream ({turn['rolls']})")
        degree = turn["rolls"][-1]["degree"] if turn["rolls"] else ""
        spent = turn["after"]["minute"] - turn["before"]["minute"]
        check(bool(degree) and spent == ruled_minutes(degree),
              f"{where}: a {degree} charges exactly the {ruled_minutes(degree) if degree else '?'} minutes it charges today ({spent})")


# ---------------------------------------------------------------- 4: the second lock, at commit

def second_lock():
    """remove's own guard (and the ones before the dice) bypassed by a patched granted; the check unrecorded. The watched operation
    must fail at commit with the write check's error, rolled back, nothing saved."""
    for need, on_axle in NEEDS:
        line = line_of(on_axle)
        for route in ("P1", "P3"):
            where = f"{need} {route}, remove's guard bypassed"
            with routes.stop(True, on_axle) as (game, stub, shown):
                ws = game.scene
                with (patch.object(road_relief, "allowed", lambda *a, **k: True), patch.object(road_relief, "granted", lambda *a, **k: True)):
                    if route == "P1":
                        turn = plain.one(game, stub, shown, "P1", line)
                    else:
                        turn = routes.one(game, stub, shown, "P3", line)
                reason = ws.last_failure or ""
                print(f"    {where}: {reason[:160]!r}")
                check(bool(turn["rolls"]) and LOCK in reason and bool(turn["crash"]),
                      f"{where}: the die was drawn and the success removed, and the commit failed with the write check's error")
                check(turn["before"] == turn["after"], f"{where}: rolled back, the state as before")
                ws = game.reopen(opening=False)
                person = ws.store.load_player(ws.acting)
                check(person.road["aid"] == turn["before"]["aid"] and person.character.coins == turn["before"]["coins"]
                      and person.reputation == turn["before"]["reputation"], f"{where}: nothing saved, read again from the save")
                check(not any(r.get("why") == "reward" for op in ws.store.load_operations()["ops"] for r in op.get("rows", [])),
                      f"{where}: no reward in any committed operation")


def verify_reads_its_operation():
    """The commit check reads the yes from the operation it verifies, not from the one open at the time (in the game they are the
    same operation; here they are made to differ)."""
    with routes.stop(True) as (game, stub, shown):
        ws = game.scene
        me = ws.acting
        cond = road_rescue.option(ws, me)["condition"]
        line = controlled.METHOD
        nothing = SimpleNamespace(overflow=False, changes=lambda: [])
        for what, verified_yes, open_yes in (("the verified operation holds the yes, the open one none", True, False),
                                             ("the open operation holds the yes, the verified one none", False, True)):
            verified = operation.Operation("verified", WATCHED, 0, 0, 0, actor=me)
            verified.road_permissions = road_aid_writes.Permissions(attempted=True, removal={"id": cond})
            verified.relief = {(me, cond, line): True} if verified_yes else {}
            error = ""
            with actor.bind(ws.actor):
                opened = operation.begin("test:open", 0, 0, 0)
                opened.relief = {(me, cond, line): True} if open_yes else {}
                try:
                    road_aid_writes.verify(ws, verified, nothing)
                except ValueError as e:
                    error = str(e)
                finally:
                    operation.end("rolled_back")
            print(f"    verify, {what}: {error!r}")
            check((LOCK in error) == (not verified_yes),
                  f"verify, {what}: the relief lock {'fires' if not verified_yes else 'does not fire'} ({error!r})")
        # (round two) The lock is keyed on the actor and the condition: a yes for either other one does not serve.
        for what, key in (("its only yes for another condition's id", (me, cond + ":another", line)),
                          ("its only yes for another actor", (ELSE, cond, line))):
            verified = operation.Operation("verified", WATCHED, 0, 0, 0, actor=me)
            verified.road_permissions = road_aid_writes.Permissions(attempted=True, removal={"id": cond})
            verified.relief = {key: True}
            error = ""
            try:
                road_aid_writes.verify(ws, verified, nothing)
            except ValueError as e:
                error = str(e)
            print(f"    verify, {what}: {error!r}")
            check(error == LOCK + " for this need", f"verify handed an operation with {what}: it fails with the lock's own error ({error!r})")


# ---------------------------------------------------------------- 5: the yes routes, end to end, on both needs

def spied_removes():
    calls = []
    real = road_rescue.remove

    def spy(*a, **k):
        out = real(*a, **k)
        calls.append((a, out))
        return out
    return calls, patch.object(road_rescue, "remove", spy)


def rewards(turn):
    return [r for op in (turn["receipt"] or {}).get("operations", []) for r in op["rows"] if r.get("why") == "reward"]


def removed_on(where, calls, line, times=1):
    check(len(calls) == times and all(out is True and a[-1] == line for a, out in calls),
          f"{where}: removed {times} time(s), each on the judged words ({[(a[-1][:30], out) for a, out in calls]})")


def yes_routes():
    for need, on_axle in NEEDS:
        line = line_of(on_axle)
        for route in ("P1", "P2"):
            where = f"{need} {route} yes, success die"
            calls, spy = spied_removes()
            with spy:
                turn = plain.attempt(True, route, "yes", degree="success", axle_stop=on_axle)
            plain.rolled(where, turn, "success")
            removed_on(where, calls, turn["input"])
            spent, minutes = turn["after"]["minute"] - turn["before"]["minute"], plain.default_minutes()
            check(spent == minutes, f"{where}: it charges exactly the default check's {minutes} minutes, as today ({spent})")
        where = f"{need} P3 yes"
        calls, spy = spied_removes()
        with spy:
            turn = routes.attempt(True, "P3", line, "yes", axle_stop=on_axle)
        routes.relieved(where, turn, narrated=not on_axle)
        removed_on(where, calls, line)
        spent = turn["after"]["minute"] - turn["before"]["minute"]
        check(spent == ruled_minutes("success"), f"{where}: it charges exactly the {ruled_minutes('success')} minutes of a success, "
                                                 f"as today ({spent})")
        for route in ("P3", "P4"):
            where = f"{need} P6, a {route} act left waiting, taken up with a yes"
            calls, spy = spied_removes()
            with spy:
                turn = waiting.taken_up(route, "yes", axle_stop=on_axle)
            check(turn["input"] == controlled.LOOK != line, f"{where}: the take-up's own line is another ({turn['input']!r})")
            removed_on(f"{where}, on the stored words", calls, line)
        given_back(need, on_axle, line)


def given_back(need, on_axle, line):
    """A success whose operation is given back for a call asked outside after the removal, and run again: the yes is recorded again
    on the attempt that stands, which removes, settles and pays once."""
    for route, target in (("P1", (road_rescue, "default_attempt")), ("P3", (act, "resolve"))):
        where = f"{need} {route} yes, success given back and run again"
        real = getattr(*target)

        def after(*a, _real=real, **k):
            out = _real(*a, **k)
            asking.call("test_outside", "after the removal", lambda: "served", outside=True)
            return out
        calls, spy = spied_removes()
        with spy, patch.object(*target, after):
            if route == "P1":
                turn = plain.attempt(True, "P1", "yes", degree="success", axle_stop=on_axle)
            else:
                turn = routes.attempt(True, "P3", line, "yes", axle_stop=on_axle)
        removed_on(where, calls, turn["input"], times=2)
        aid = turn["after"]["aid"]
        check(routes.committed(turn) and aid.get("helped") and aid["condition"].get("removed") and len(rewards(turn)) == 1,
              f"{where}: the attempt that stood settled and paid once ({len(rewards(turn))} rewards, {turn['crash'][:80]!r})")


# ---------------------------------------------------------------- 6: the scans (over every module of the game's own code)

def parents(tree):
    return {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}


def within(n, parent):
    while n in parent:
        n = parent[n]
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return n.name
    return ""


def guard_of(n, parent):
    """The test of the nearest `if` the node sits in the body of, as source."""
    while n in parent:
        p = parent[n]
        if isinstance(p, ast.If) and n in p.body:
            return ast.unparse(p.test)
        n = p
    return ""


def scan(source, path):
    """(removers, settlers, removed writes) in one module: each a list of (path, function, detail)."""
    tree = ast.parse(source)
    parent = parents(tree)
    removers, settlers, writes = [], [], []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            if ((isinstance(f, ast.Attribute) and f.attr == "remove" and isinstance(f.value, ast.Name) and f.value.id == "road_rescue")
                    or (path == "engine/road_rescue.py" and isinstance(f, ast.Name) and f.id == "remove")):
                removers.append((path, within(n, parent), ""))
        if isinstance(n, ast.ImportFrom) and (n.module or "").endswith("road_rescue") and any(a.name == "remove" for a in n.names):
            removers.append((path, within(n, parent), "imported by name"))
        if isinstance(n, ast.Attribute) and n.attr == "settle_road_aid":
            called = isinstance(parent.get(n), ast.Call) and parent[n].func is n
            settlers.append((path, within(n, parent), guard_of(n, parent) if called else "named, not called"))
        targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign)) else []
        for t in targets:
            if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "removed":
                writes.append((path, within(n, parent), ast.unparse(t.value)))
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("update", "setdefault", "__setitem__")
                and (any(isinstance(a, ast.Constant) and a.value == "removed" for a in n.args)
                     or any(k.arg == "removed" for k in n.keywords))):
            writes.append((path, within(n, parent), ast.unparse(n.func.value) + "." + n.func.attr))
    return removers, settlers, writes


REMOVERS = {("engine/act.py", "resolve", ""), ("engine/road_rescue.py", "default_attempt", "")}
SETTLERS = {("engine/road_rescue.py", "remove", ""), ("scenes/road_actions.py", "perform_road_aid", "not offered"),
            ("scenes/road_actions.py", "stop_step", "aid and (not aid.get('condition')) and (not aid.get('helped')) and "
                                                    "(intent.kind in ('give', 'use', 'ability')) and (intent.target == aid['who'])")}
# Every write of a `removed` key: the condition's, in remove; and two that are no condition (named, with what they are).
WRITES = {("engine/road_rescue.py", "remove", "condition"): "the need's condition",
          ("engine/road_aid_writes.py", "check_condition", "expected"): "a deep copy the commit check compares the save with",
          ("scenes/camp_actions.py", "camp_sneak", "camp"): "a camp's count of guards taken, no condition"}


def the_scan():
    planted = (("a third caller of remove", "def other(ws):\n    road_rescue.remove(ws, 'p', 'c', 't')\n", 0),
               ("remove imported by name", "from engine.road_rescue import remove\n", 0),
               ("another settler", "def other(self):\n    self.settle_road_aid(road, aid)\n", 1),
               ("a settler passed on, not called", "def other(self):\n    f = self.settle_road_aid\n", 1),
               ("another write of a condition's removed", "def other(aid):\n    aid['condition']['removed'] = {}\n", 2),
               ("an update writing removed", "def other(c):\n    c.update(removed={})\n", 2))
    for what, source, part in planted:
        found = scan(source, "engine/x.py")[part]
        check(len(found) == 1 and found[0][0] == "engine/x.py", f"the scan finds a planted {what} ({found})")
    removers, settlers, writes = [], [], []
    for f in relief_scan.game_sources():
        r, s, w = scan(f.read_text(encoding="utf-8"), f.as_posix())
        removers, settlers, writes = removers + r, settlers + s, writes + w
    print("    callers of road_rescue.remove: " + "; ".join(f"{p} {fn}" for p, fn, _ in removers))
    print("    callers of settle_road_aid: " + "; ".join(f"{p} {fn} (if {g})" if g else f"{p} {fn}" for p, fn, g in settlers))
    print("    writes of a 'removed' key: " + "; ".join(f"{p} {fn} on {on}" for p, fn, on in writes))
    check(set(removers) == REMOVERS and len(removers) == len(REMOVERS),
          f"the callers of road_rescue.remove are exactly resolve and default_attempt ({removers})")
    check(set(settlers) == SETTLERS and len(settlers) == len(SETTLERS),
          f"the callers of settle_road_aid are exactly remove, perform_road_aid when no condition was offered and stop_step when the aid "
          f"has no condition ({settlers})")
    check(set(writes) == set(WRITES) and len(writes) == len(WRITES),
          f"a condition's 'removed' is written only in remove; the other writes of that key: "
          f"{'; '.join(f'{fn} on {on}: {why}' for (_, fn, on), why in WRITES.items() if fn != 'remove')} ({writes})")
    # perform_road_aid settles only when `offered` is None, and it is None only when the aid has no condition.
    source = Path("scenes/road_actions.py").read_text(encoding="utf-8")
    body = ast.get_source_segment(source, next(n for n in ast.walk(ast.parse(source))
                                                if isinstance(n, ast.FunctionDef) and n.name == "perform_road_aid"))
    check("offered = None" in body and "if aid.get(\"condition\"):\n            offered = road_rescue.option(self, actor_id)\n"
          "            if not offered or not offered[\"condition\"]:\n                return None" in body,
          "perform_road_aid: `offered` is set, with a condition, whenever the aid has one; else it returns before settling")


MUTATORS = ("update", "setdefault", "__setitem__", "__delitem__", "pop", "popitem", "clear", "__ior__")


def is_relief(n):
    return isinstance(n, ast.Attribute) and n.attr == "relief"


def relief_writes(source, path):
    """(round two) Every write to an operation's `relief` in one module: a subscript stored or deleted, an augmented or plain
    assignment to the attribute, a mutating method called on it, setattr with the name, a `relief` key written into an object's
    __dict__ or vars(), and a class field declared with the name. Each (path, enclosing function or class, kind)."""
    tree = ast.parse(source)
    parent = parents(tree)

    def site(n):
        while n in parent:
            n = parent[n]
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                return n.name
        return ""
    found = []
    for n in ast.walk(tree):
        targets = (n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign))
                   else [])
        for t in targets:
            if isinstance(t, ast.Subscript) and is_relief(t.value):
                found.append((path, site(n), "deleted key" if isinstance(n, ast.Delete) else "subscript"))
            elif is_relief(t):
                found.append((path, site(n), "|=" if isinstance(n, ast.AugAssign) else "rebound"))
            elif (isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "relief"
                  and (ast.unparse(t.value).endswith("__dict__") or ast.unparse(t.value).startswith("vars("))):
                found.append((path, site(n), "__dict__ key"))
            elif (isinstance(n, ast.AnnAssign) and isinstance(t, ast.Name) and t.id == "relief"
                  and isinstance(parent.get(n), ast.ClassDef)):
                found.append((path, site(n), "field"))
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr in MUTATORS and is_relief(f.value):
                found.append((path, site(n), f.attr))
            if (isinstance(f, ast.Name) and f.id == "setattr" and len(n.args) >= 2 and isinstance(n.args[1], ast.Constant)
                    and n.args[1].value == "relief"):
                found.append((path, site(n), "setattr"))
    return found


# The only writes allowed: the operation's own field (engine/operation.py), and allowed keeping its verdict.
RELIEF_WRITERS = {("engine/operation.py", "Operation", "field"), ("engine/road_relief.py", "allowed", "subscript")}


def relief_writers():
    planted = (("a subscript write", "def f(op):\n    op.relief[('a', 'c', 't')] = True\n"),
               ("an update", "def f(op):\n    op.relief.update({('a', 'c', 't'): True})\n"),
               ("a setdefault", "def f(op):\n    op.relief.setdefault(('a', 'c', 't'), True)\n"),
               ("an |=", "def f(op):\n    op.relief |= {('a', 'c', 't'): True}\n"),
               ("the attribute rebound", "def f(op):\n    op.relief = {('a', 'c', 't'): True}\n"),
               ("a setattr", "def f(op):\n    setattr(op, 'relief', {})\n"),
               ("a __dict__ key", "def f(op):\n    op.__dict__['relief'] = {}\n"),
               ("a key deleted", "def f(op):\n    del op.relief[('a', 'c', 't')]\n"),
               ("a clear", "def f(op):\n    op.relief.clear()\n"),
               ("a write through operation.current()", "def f():\n    operation.current().relief[('a', 'c', 't')] = True\n"))
    for what, source in planted:
        for where in ("engine/x.py", "core/x.py", "x.py"):
            found = relief_writes(source, where)
            check(len(found) == 1 and (found[0][0], found[0][1], found[0][2]) not in RELIEF_WRITERS,
                  f"the relief-writer scan finds a planted {what} in {where} ({found})")
    sources = relief_scan.game_sources()
    folders = {f.parts[0] if len(f.parts) > 1 else "<root>" for f in sources}
    packages = {d.name for d in Path(".").iterdir() if (d / "__init__.py").is_file() and d.name not in ("tools", "docs")}   # (f871) every package there is
    check(packages <= folders and "<root>" in folders and len(packages) >= 8
          and not any(f.parts[0] in ("tools", "docs") for f in sources),
          f"the scans read every package of the game's code and the root modules, and nothing under tools/ or docs/ ({sorted(folders)})")
    found = [w for f in sources for w in relief_writes(f.read_text(encoding="utf-8"), f.as_posix())]
    print("    writes of an operation's relief: " + "; ".join(f"{p} {fn} ({kind})" for p, fn, kind in found))
    check(set(found) == RELIEF_WRITERS and len(found) == len(RELIEF_WRITERS),
          f"only the operation's own field and road_relief.allowed write an operation's relief ({found})")


def main():
    controlled.verify_profile()
    role = axle.AxleModel.role
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    try:
        for name, fn in (("remove refused", remove_refused), ("default before its die", default_before_die),
                         ("resolve before its die", resolve_before_die), ("second lock", second_lock),
                         ("verify reads its operation", verify_reads_its_operation), ("yes routes", yes_routes), ("scan", the_scan),
                         ("relief writers", relief_writers)):
            try:
                fn()
            except Exception as e:
                import traceback
                traceback.print_exc()
                check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")
    finally:
        axle.AxleModel.role = role
        MODE.update(verdict="yes", ruling="offered")
    print("FAIL" if routes.FAILS else "PASS", len(routes.FAILS), "failed" if routes.FAILS else "")
    sys.exit(1 if routes.FAILS else 0)


if __name__ == "__main__":
    main()
