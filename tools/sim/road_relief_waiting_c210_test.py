"""A relief check that cannot be asked leaves the act waiting; every waiting row stores the real need; a waiting act taken up asks the
check on its stored words before any relief is offered (c210, trial 62 step S2b).

Rows are made on each route that reaches engine/act.py act (P3, P3 off, P4, P5) and taken up by a Look at the next input. The stubbed
ruling grants relief whenever it is offered one and the die would succeed, so a take-up that offers relief without a yes settles the
need and fails these checks.

Run: python tools/sim/road_relief_waiting_c210_test.py"""
import sys

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_relief_routes_c210_test as routes  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from engine import act, actor, road_rescue  # noqa: E402

check, asked, MODE, REACHABLE = routes.check, routes.asked, routes.MODE, routes.REACHABLE
LOOK = controlled.LOOK
NOT_YET = "THE GAME HAS NOT DECIDED YET"
COME_TO_NOTHING = "comes to nothing in the end"
STEP_ROUTES = ("P3", "P3 off", "P4", "P5")


def mode(verdict="yes", ruling="offered"):
    MODE.update(verdict=verdict, ruling=ruling)


def tellings(turn, words):
    return sum(words in x["user"] for x in turn["log"])


def look(game, stub, shown, degree="success"):
    """The next input: a Look, which takes up the oldest waiting act before it is read."""
    ws = game.scene
    stub.log.clear()
    routes.RUNS[0] += 1
    turn = controlled.play(game, stub, shown, f"look_{routes.RUNS[0]}", LOOK, dict(kind="look", summary=LOOK), degree, allow_crash=True)
    turn.update(log=list(stub.log), waiting=act.waiting(ws, ws.acting), option=road_rescue.option(ws, ws.acting))
    return turn


def real_row(where, route, turn):
    waits = turn["waiting"]
    if route in ("P3", "P3 off"):
        check(len(waits) == 1 and waits[0].get("road") == turn["option"] and bool(turn["option"]["condition"]),
              f"{where}: the row stores the real need, condition {turn['option']['condition']!r} intact ({waits})")
    else:
        check(len(waits) == 1 and waits[0].get("holder") == turn["option"]["holder"] and "road" not in waits[0],
              f"{where}: the row is aimed at the holder ({waits})")


def untouched(turn):
    b, a = turn["before"], turn["after"]
    return all(b[f] == a[f] for f in ("aid", "coins", "reputation"))


def leave_waiting(game, stub, shown, route, line, verdict="yes"):
    """A row made by a ruling that could not be made (with the check's verdict as given): it exists before and after this step."""
    mode(verdict, "down")
    try:
        return routes.one(game, stub, shown, route, line)
    finally:
        mode()


# ---------------------------------------------------------------- a check that cannot be asked, in act

def cannot_be_asked():
    for route in STEP_ROUTES:
        where = f"{route} check cannot be asked"
        mode("down")
        try:
            with routes.stop(True) as (game, stub, shown):
                turn = routes.one(game, stub, shown, route, controlled.METHOD)
        finally:
            mode()
        check(len(asked(turn, "ReliefCheck")) == 2 and not any(x["open"] for x in asked(turn, "ReliefCheck")),
              f"{where}: the check was tried (one retry), with no operation open")
        check(not asked(turn, "ActRuling") and not turn["rolls"], f"{where}: no ruling asked, nothing rolled ({turn['tasks']})")
        check(tellings(turn, NOT_YET) == 1, f"{where}: one telling of the waiting act ({tellings(turn, NOT_YET)})")
        real_row(where, route, turn)
        check(untouched(turn) and not turn["crash"], f"{where}: nothing else changed, no crash")
        where = f"{route} a no, then a ruling that could not be made"
        with routes.stop(True) as (game, stub, shown):
            turn = leave_waiting(game, stub, shown, route, controlled.METHOD, "no")
        real_row(where, route, turn)


# ---------------------------------------------------------------- taken up

def taken_up(route, verdict, *, made_with="yes", axle_stop=False):
    """A row left by a failed ruling, then a Look with the check's verdict at take-up."""
    line = axle.METHOD if axle_stop else controlled.METHOD
    at = "axle " if axle_stop else ""
    where = f"{at}{route} taken up, {verdict} (row made on a {made_with})"
    with routes.stop(True, axle_stop) as (game, stub, shown):
        made = leave_waiting(game, stub, shown, route, line, made_with)
        real_row(where, route, made)
        mode(verdict)
        try:
            turn = look(game, stub, shown)
        finally:
            mode()
    checks, rulings = asked(turn, "ReliefCheck"), asked(turn, "ActRuling")
    aid = turn["after"]["aid"]
    check(len(checks) == (2 if verdict == "down" else 1) and not any(x["open"] for x in checks)
          and all(x["user"].endswith("Player typed: " + line) for x in checks),
          f"{where}: the check asked with no operation open, on the stored line, never the new one ({len(checks)})")
    if verdict == "yes":
        check(len(rulings) == 1 and REACHABLE in rulings[0]["user"] and "remove_condition" in rulings[0]["schema"],
              f"{where}: the ruling is offered the relief")
        check(aid.get("helped") and aid["condition"].get("removed") and not turn["waiting"]
              and len([r for op in turn["receipt"]["operations"] for r in op["rows"] if r.get("why") == "reward"]) == 1,
              f"{where}: the success settles and pays once, the row gone")
        check(tellings(turn, "The attempt relieved the need.") >= 1, f"{where}: the relief is told")
        print(f"    {where}: 'the attempt they began' in a request: {tellings(turn, 'the attempt they began')}")
    elif verdict == "down":
        check(not rulings and not turn["rolls"] and len(turn["waiting"]) == 1 and turn["waiting"][0]["tries"] == 1 and untouched(turn),
              f"{where}: one try spent, no ruling, no die, the row stays, nothing moved ({turn['waiting']})")
    else:
        check(len(rulings) == 1 and REACHABLE not in rulings[0]["user"] and "remove_condition" not in rulings[0]["schema"],
              f"{where}: the ruling has no '{REACHABLE}' sentence and no relief answer")
        check(not aid.get("helped") and not aid["condition"].get("removed") and untouched(turn) and not turn["waiting"],
              f"{where}: nothing removed or paid, the row taken up")
    check(not turn["crash"], f"{where}: no crash ({turn['crash'][:100]!r})")
    return turn


def take_ups():
    for route in STEP_ROUTES:
        for verdict in ("yes", "no", "stray", "summary", "down"):
            taken_up(route, verdict)
    # A row made after a no in act and a ruling that could not be made: taken up with a no, it is still not offered relief.
    for route in STEP_ROUTES:
        taken_up(route, "no", made_with="no")
    for route in ("P3", "P4"):
        taken_up(route, "yes", axle_stop=True)
        taken_up(route, "no", axle_stop=True)


def run_out(route, verdict, ruling):
    """A row left waiting, then Looks until its tries are spent, with the check and the ruling scripted at take-up."""
    with routes.stop(True) as (game, stub, shown):
        leave_waiting(game, stub, shown, route, controlled.METHOD)
        turns = []
        mode(verdict, ruling)
        try:
            for _ in range(int(act.A["pending"]["tries"])):
                turns.append(look(game, stub, shown))
        finally:
            mode()
    return turns


def kept_after_no():
    """A ruling made at take-up with relief withheld is kept under the withheld need's key: the same words typed later with a yes
    are ruled afresh and offered relief, never served the kept ruling that had none."""
    from engine import targets
    for route in ("P3", "P4"):
        where = f"{route} taken up with a no, then the same words with a yes"
        with routes.stop(True) as (game, stub, shown):
            ws = game.scene
            me = ws.acting
            leave_waiting(game, stub, shown, route, controlled.METHOD)
            mode("no")
            try:
                took = look(game, stub, shown, "failure")
            finally:
                mode()
            option = road_rescue.option(ws, me)
            how = "road" if route == "P3" else "offered"
            blank_key = act.ruled_key(ws, me, controlled.METHOD, **{how: dict(option, condition="")})
            real_key = act.ruled_key(ws, me, controlled.METHOD, **{how: option})
            keys = [r["key"] for r in ws.store.load_act_rulings().get(me) or []]
            check(len(asked(took, "ActRuling")) == 1 and not took["waiting"] and blank_key in keys and real_key not in keys,
                  f"{where}: the take-up's ruling is kept under the withheld need's key, not the offered one")
            found = act.kept(ws, me, targets.targets_for(ws, me), controlled.METHOD, key=blank_key)
            check(found is not None, f"{where}: and is still found under that key ({type(found).__name__})")
            again = routes.one(game, stub, shown, route, controlled.METHOD, "success")
        rulings = asked(again, "ActRuling")
        check(len(rulings) == 1 and REACHABLE in rulings[0]["user"] and "remove_condition" in rulings[0]["schema"],
              f"{where}: a fresh ruling is asked and offered the relief ({again['tasks']})")
        aid = again["after"]["aid"]
        check(aid.get("helped") and aid["condition"].get("removed") and not again["crash"]
              and len([r for op in again["receipt"]["operations"] for r in op["rows"] if r.get("why") == "reward"]) == 1,
              f"{where}: the success settles and pays once")


def tries_run_out():
    for route in ("P3", "P4"):
        where = f"{route} taken up while the check cannot be asked, to the last try"
        turns = run_out(route, "down", "offered")
        today = run_out(route, "yes", "down")             # today's path: the check answers, the ruling cannot be made
        tries = [t["waiting"][0]["tries"] if t["waiting"] else None for t in turns]
        check(tries[:-1] == list(range(1, len(turns))) and turns[-1]["waiting"] == [],
              f"{where}: a try spent each time, the row let go after the last ({tries})")
        told = [x["title"] for x in turns[-1]["log"] if COME_TO_NOTHING in x["user"]]
        told_today = [x["title"] for x in today[-1]["log"] if COME_TO_NOTHING in x["user"]]
        check(told and told == told_today and [t["page"] for t in turns] == [t["page"] for t in today],
              f"{where}: after the last try it is told as come to nothing, the same requests and page as a ruling that could not "
              f"be made ({told}, {told_today})")
        check(all(not asked(t, "ActRuling") and not t["rolls"] and untouched(t) for t in turns),
              f"{where}: no ruling, no die, nothing removed or paid at any point")


def axle_cannot_then_yes():
    where = "axle P4: cannot be asked, then taken up with a yes"
    with routes.stop(True, True) as (game, stub, shown):
        mode("down")
        try:
            first = routes.one(game, stub, shown, "P4", axle.METHOD)
        finally:
            mode()
        real_row(where, "P4", first)
        turn = look(game, stub, shown)
    check(REACHABLE in "".join(x["user"] for x in asked(turn, "ActRuling")) and turn["after"]["aid"].get("helped"),
          f"{where}: offered relief and settled ({turn['tasks']})")


# ---------------------------------------------------------------- lapses and the holder's row

def changed_before():
    """A row whose need was relieved before the next input: the selected row lapses; the holder's row is ruled with no need. No check."""
    for route in ("P3", "P4"):
        where = f"{route} row, the need relieved before take-up"
        with routes.stop(True) as (game, stub, shown):
            leave_waiting(game, stub, shown, route, controlled.METHOD)
            ws = game.scene
            # Relieved behind the player's back (as another character could): an operation the road's write check does not watch.
            with actor.bind(ws.actor), ws.operation("test:relieve", "relieved elsewhere") as op:
                me = ws.player_of(ws.acting)
                me.road["aid"]["condition"]["removed"] = dict(kind="attempt", actor=ws.acting, operation=op.id)
                me.road["aid"]["helped"] = True
                ws.store.save_player(me, ws.acting)
            check(op.state == "committed" and road_rescue.option(ws, ws.acting)["helped"],
                  f"{where}: the need is relieved before the next input ({op.state}, {ws.last_failure[:80]!r})")
            turn = look(game, stub, shown)
        rulings = asked(turn, "ActRuling")
        check(not asked(turn, "ReliefCheck") and not turn["waiting"] and not turn["crash"],
              f"{where}: no check asked, the row ended ({turn['tasks']})")
        if route == "P3":
            check(not rulings and tellings(turn, "The earlier attempt has lapsed.") == 1, f"{where}: it lapses as today")
        else:
            check(len(rulings) == 1 and "ROAD NEED HERE" not in rulings[0]["user"] and REACHABLE not in rulings[0]["user"],
                  f"{where}: ruled as an ordinary act, no need told (today's behaviour)")


def interrupt():
    with routes.stop(True) as (game, stub, shown):
        leave_waiting(game, stub, shown, "P3", controlled.METHOD)
        ws = game.scene
        mode("interrupt")
        caught = None
        try:
            with actor.bind(ws.actor):
                ws.asked_operation("act:waiting", controlled.METHOD, lambda op: act.take_up(ws, ws.acting, LOOK), world=True)
        except routes.Parted as e:
            caught = e
        finally:
            mode()
    check(isinstance(caught, routes.Parted), f"take-up: an Interrupt raised from the check passes through ({caught!r})")


def main():
    controlled.verify_profile()
    role = axle.AxleModel.role
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    try:
        for name, fn in (("cannot be asked", cannot_be_asked), ("take-ups", take_ups), ("kept after a no", kept_after_no), ("tries", tries_run_out),
                         ("axle", axle_cannot_then_yes), ("changed", changed_before), ("interrupt", interrupt),
                         ("native take-up", routes.native_take_up)):
            try:
                fn()
            except Exception as e:
                import traceback
                traceback.print_exc()
                check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")
    finally:
        axle.AxleModel.role = role
        mode()
    print("FAIL" if routes.FAILS else "PASS", len(routes.FAILS), "failed" if routes.FAILS else "")
    sys.exit(1 if routes.FAILS else 0)


if __name__ == "__main__":
    main()
