"""Plain help asks the relief check first (c210, trial 62 step S3).

The two routes that reach the stop's default check in the conditions arm: P1, the reader selected the need and its method is anything
but "unusual"; P2, not selected, but the line is plain help of the holder (names_road_aid). A yes rolls the default check as before; a
no, or a yes whose quote is not a run of the line, is handed to the narrator as one fact and nothing is ruled, rolled, removed or paid,
while the default check's minutes are spent; a check that cannot be asked leaves the act waiting through the ruling's path. With the
default check off, and in the native arm, perform_road_aid asks nothing. The step summaries differ from the typed line on purpose.

Run: python tools/sim/road_relief_plain_c210_test.py [--quick]"""
import argparse
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_relief_routes_c210_test as routes  # noqa: E402
from tools.sim import road_relief_waiting_c210_test as waiting  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from engine import act, actor, road_relief, road_rescue, roads, world_improv  # noqa: E402

check, asked, MODE, REACHABLE, SUMMARY = routes.check, routes.asked, routes.MODE, routes.REACHABLE, routes.SUMMARY
NOT_YET = "THE GAME HAS NOT DECIDED YET"
DECIDED = "THE GAME HAS DECIDED: the player attempts this ("
CALLERS = []                                  # the function that called road_relief.allowed, per call


def fact(line, need):
    """The one fact a no hands the narrator; the wording follows the plan's D1."""
    return (f"THE GAME HAS DECIDED: the player attempts this ({world_improv.what_of(line)}). It does nothing for the need here "
            f"({need.removesuffix('.')}), which remains as it was. Show the attempt as it would be seen, and nothing it would change.")


def default_minutes():
    return roads.R["aid_weights"]["need"]["default_overcome"]["minutes"]


def step_for(route, game):
    who = controlled.state(game)["aid"]["who"]
    if route == "P1":
        return lambda line: dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary=SUMMARY,
                                 method_source=line)
    if route == "P1 unclassified":
        return lambda line: dict(kind="other", target=who, road_option="attempt_aid", summary=SUMMARY, method_source=line)
    if route == "P4":
        return lambda line: dict(kind="other", target=who, summary=SUMMARY)
    if route == "P2 empty":
        return lambda line: dict(kind="other", target="", summary=SUMMARY)     # plain help of the holder, the reader naming no one
    return lambda line: dict(kind="other", target=who, summary=SUMMARY)          # P2: the line itself is plain help of the holder


def help_line(game):
    return f"I help {controlled.state(game)['aid']['name']}."


def line_for(route, game, axle_stop=False):
    if route in ("P2", "P2 empty", "P1 unclassified"):             # a selected step with no method class binds only plain help (the binder)
        return help_line(game)
    return axle.METHOD if axle_stop else controlled.METHOD


def one(game, stub, shown, route, line, degree="success", default_check=True, minutes=None):
    """One typed line down a plain route at an open stop: controlled.play's row with the stub's log, the real need and its holder's
    label, the waiting rows, each default attempt, the callers of road_relief.allowed, each fact handed ws.narrate with its typed line,
    the step's aim as its operation recorded it, and the step as it stood at the end. `minutes`: the default check's, patched in memory."""
    ws = game.scene
    stub.log.clear()
    CALLERS.clear()
    real = road_rescue.option(ws, ws.acting)
    label = road_rescue.holder_label(ws, ws.acting, real) if real else ""
    defaults, narrated, aims = [], [], []
    real_default, real_allowed, real_narrate, real_aim = road_rescue.default_attempt, road_relief.allowed, ws.narrate, ws.aim_of

    def narrate(event, player_text=""):
        if isinstance(event, str) and DECIDED in event:
            narrated.append((event, player_text))
        return real_narrate(event, player_text)

    def aim_of(intent):
        aims.append(real_aim(intent))
        return aims[-1]

    def counted(*a, **k):
        defaults.append(1)
        return real_default(*a, **k)

    def spied(*a, **k):
        CALLERS.append(sys._getframe(1).f_code.co_name)
        return real_allowed(*a, **k)
    routes.RUNS[0] += 1
    weights = roads.R["aid_weights"]["need"]["default_overcome"]
    with (patch.dict(roads.R, condition_default_check=default_check), patch.object(road_rescue, "default_attempt", counted),
          patch.object(road_relief, "allowed", spied), patch.object(ws, "narrate", narrate), patch.object(ws, "aim_of", aim_of),
          patch.dict(weights, minutes=weights["minutes"] if minutes is None else minutes)):
        turn = controlled.play(game, stub, shown, f"plain_{routes.RUNS[0]}", line, step_for(route, game)(line), degree, allow_crash=True)
    step = (getattr(ws, "plan_now", None) or [None])[0]
    turn.update(log=list(stub.log), option=real, label=label, waiting=act.waiting(ws, ws.acting), defaults=len(defaults),
                callers=list(CALLERS), narrated=narrated, aims=aims,
                step=dict(target=getattr(step, "target", None), named=getattr(step, "_named", None)))
    return turn


def attempt(arm, route, verdict, *, line=None, degree="success", default_check=True, axle_stop=False, ruling="offered"):
    MODE.update(verdict=verdict, ruling=ruling)
    try:
        with routes.stop(arm, axle_stop) as (game, stub, shown):
            return one(game, stub, shown, route, line or line_for(route, game, axle_stop), degree, default_check)
    finally:
        MODE.update(verdict="yes", ruling="offered")


def need_checks(turn):
    return [r for op in (turn["receipt"] or {}).get("operations", []) for r in op["rows"] if r.get("activity") == "need_check"]


def told(turn, words):
    return sum(words in x["user"] for x in turn["log"] if x["title"] != "ReliefCheck")


def judged(turn, request):
    """The check's request names the real need and its holder as the scene names them, and ends with the typed line."""
    return (request.startswith(f"Predicament: {turn['option']['need']}\nWho is in it: {turn['label']}\n") and bool(turn["label"])
            and request.endswith("Player typed: " + turn["input"]))


def asked_once_outside(where, turn, first="perform_road_aid"):
    checked = asked(turn, "ReliefCheck")
    check(len(checked) == 1 and not checked[0]["open"] and judged(turn, checked[0]["user"]),
          f"{where}: the relief check was asked once, with no operation open, on the real need, its holder and the typed line "
          f"({len(checked)})")
    check(bool(turn["callers"]) and turn["callers"][0] == first, f"{where}: first asked from {first} ({turn['callers']})")


def refused(where, turn, need, minutes=None):
    """The no: committed, the default minutes spent, no die, no ruling, the fact told once, nothing moved."""
    minutes = default_minutes() if minutes is None else minutes
    asked_once_outside(where, turn)
    b, a = turn["before"], turn["after"]
    check(routes.committed(turn) and "Drift" not in turn["crash"], f"{where}: the step committed, no crash ({turn['crash'][:100]!r})")
    check(a["minute"] - b["minute"] == minutes, f"{where}: the default check's {minutes} minutes were spent ({a['minute'] - b['minute']})")
    check(bool(turn["narrated"]) and all(said == turn["input"] for _, said in turn["narrated"]),
          f"{where}: the fact's passage is tied to the typed line ({[said for _, said in turn['narrated']]})")
    check(not turn["rolls"] and not turn["defaults"] and not need_checks(turn),
          f"{where}: no die drawn, no default attempt, no need_check row ({turn['rolls']}, {turn['defaults']})")
    check(not asked(turn, "ActRuling") and "act_ruling" not in turn["tasks"], f"{where}: no ruling was asked ({turn['tasks']})")
    want = fact(turn["input"], need)
    passages = [x["user"] for x in turn["log"] if x["title"] != "ReliefCheck" and DECIDED in x["user"]]
    check(told(turn, want) == 1 and len(passages) == 1, f"{where}: the narrator was handed the fact exactly once "
                                                         f"({told(turn, want)} exact, {len(passages)} with its head)")
    check(world_improv.what_of(turn["input"]) in want and need.removesuffix(".") in want
          and not any(w in want.lower() for w in ("success", "failure", "pass", "fail", "strength")),
          f"{where}: the fact holds the typed words and the need, and no word of pass or fail")
    lines = [x["text"] for x in turn["page"] if "Resolved the earlier need" in x["text"] or "The need remains" in x["text"]]
    check(lines == [f"The need remains: “{need}”"], f"{where}: the need's status on the page once, for that need (c210 S3c) ({lines})")
    aid = a["aid"]
    check(routes.unchanged(turn) and not aid.get("helped") and not (aid.get("condition") or {}).get("removed") and not turn["waiting"],
          f"{where}: the condition is as it was, the need not helped, coins and standing unchanged, nothing waiting")


def rolled(where, turn, degree):
    """The yes: today's outcome, one default roll; a success settles and pays once, a failure leaves the need."""
    asked_once_outside(where, turn)
    dice = {(r["die"], r["degree"]) for r in turn["rolls"]}
    check(len(need_checks(turn)) == 1 and len(dice) == 1 and not asked(turn, "ActRuling") and told(turn, DECIDED) == 0,
          f"{where}: one default roll, one need_check row, no ruling, no fact of a no ({turn['rolls']}, {turn['tasks']})")
    if degree == "success":
        try:
            controlled.verify_settlement(turn, True, narrated=False)
            why = ""
        except (AssertionError, KeyError, ValueError) as e:
            why = repr(e)[:160]
        check(not why and routes.committed(turn), f"{where}: the success settles and pays once ({why})")
    else:
        aid = turn["after"]["aid"]
        check(routes.committed(turn) and routes.unchanged(turn) and not aid.get("helped") and not aid["condition"].get("removed"),
              f"{where}: the failure leaves the need, nothing paid")


# ---------------------------------------------------------------- no, yes, a stray quote, the summary's words

def verdicts(quick):
    cases = [(r, False) for r in ("P1", "P2", "P1 unclassified")] + [("P1", True), ("P2", True)]
    if quick:
        cases = cases[:2]
    for route, on_axle in cases:
        at = f"axle {route}" if on_axle else route
        need = axle.NEED if on_axle else controlled.NEED
        for verdict in ("no", "stray", "summary"):
            refused(f"{at} {verdict}", attempt(True, route, verdict, axle_stop=on_axle), need)
        for degree in ("success", "failure"):
            rolled(f"{at} yes, {degree} die", attempt(True, route, "yes", degree=degree, axle_stop=on_axle), degree)


# ---------------------------------------------------------------- the default check's own minutes

def own_minutes():
    """A no spends the default check's minutes, not an ordinary act's: patched in memory to a number no other charge has."""
    other = __import__("engine.actions", fromlist=["TIME_COST"]).TIME_COST["other"]
    minutes = other + 7
    for route in ("P1", "P2"):
        MODE.update(verdict="no")
        try:
            with routes.stop(True) as (game, stub, shown):
                turn = one(game, stub, shown, route, line_for(route, game), minutes=minutes)
        finally:
            MODE.update(verdict="yes")
        refused(f"{route} no, the default check's minutes set to {minutes}", turn, controlled.NEED, minutes)


# ---------------------------------------------------------------- P2 with the reader's target empty

def empty_target():
    """Plain help of the holder that the reader aimed at no one: a check that cannot be asked leaves it waiting as aimed at the holder;
    a yes or a no leaves the step's target as the reader gave it; the step's recorded aim is the reader's throughout."""
    for on_axle in (False, True):
        at = "axle " if on_axle else ""
        reader_aims = {}
        for verdict in ("yes", "no"):
            where = f"{at}P2, target empty, {verdict}"
            turn = attempt(True, "P2 empty", verdict, axle_stop=on_axle)
            (rolled if verdict == "yes" else lambda w, t, d: refused(w, t, axle.NEED if on_axle else controlled.NEED))(where, turn, "success")
            check(turn["step"] == dict(target="", named=""), f"{where}: the step's target stays as the reader gave it, empty ({turn['step']})")
            reader_aims[verdict] = set(turn["aims"])
        check(len(reader_aims["yes"]) == 1 and reader_aims["yes"] == reader_aims["no"],
              f"{at}P2, target empty: one aim recorded, the same on a yes and a no ({reader_aims})")
        for then in ("yes", "no"):
            where = f"{at}P2, target empty, check cannot be asked, taken up with a {then}"
            with routes.stop(True, on_axle) as (game, stub, shown):
                MODE.update(verdict="down")
                try:
                    turn = one(game, stub, shown, "P2 empty", line_for("P2 empty", game))
                finally:
                    MODE.update(verdict="yes")
                waits, option = turn["waiting"], turn["option"]
                check(len(asked(turn, "ReliefCheck")) == 2 and turn["callers"][:1] == ["perform_road_aid"]
                      and not any(x["open"] for x in asked(turn, "ReliefCheck")),
                      f"{where}: the check tried (one retry) from perform_road_aid, with no operation open ({turn['callers']})")
                check(len(waits) == 1 and waits[0].get("holder") == option["holder"] and "road" not in waits[0],
                      f"{where}: one waiting row, kept as aimed at the holder ({waits})")
                check(told(turn, NOT_YET) == 1 and not asked(turn, "ActRuling") and not turn["rolls"] and not turn["defaults"],
                      f"{where}: one telling, no ruling asked, no die ({turn['tasks']}, {turn['rolls']})")
                check(routes.committed(turn) and routes.unchanged(turn), f"{where}: committed, nothing moved ({turn['crash'][:80]!r})")
                check(turn["step"]["named"] == "" and set(turn["aims"]) == reader_aims["yes"],
                      f"{where}: the turn's record of the step's aim is the reader's ({turn['step']}, {set(turn['aims'])})")
                MODE.update(verdict=then)
                try:
                    later = waiting.look(game, stub, shown)
                finally:
                    MODE.update(verdict="yes")
            rulings = asked(later, "ActRuling")
            aid = later["after"]["aid"]
            check(len(asked(later, "ReliefCheck")) == 1 and len(rulings) == 1 and not later["waiting"],
                  f"{where}: at take-up the check is asked and the act is ruled ({later['tasks']})")
            if then == "yes":
                rewards = [r for op in later["receipt"]["operations"] for r in op["rows"] if r.get("why") == "reward"]
                check(bool(rulings) and REACHABLE in rulings[0]["user"] and aid.get("helped") and aid["condition"].get("removed") and len(rewards) == 1,
                      f"{where}: the ruling is offered the relief and the success settles once")
            else:
                check(bool(rulings) and REACHABLE not in rulings[0]["user"] and not aid.get("helped") and not aid["condition"].get("removed")
                      and waiting.untouched(later), f"{where}: ruled without relief, nothing removed or paid")


# ---------------------------------------------------------------- cannot be asked, then taken up

def cannot_be_asked():
    with routes.stop(True) as (game, stub, shown):
        today = None
        MODE.update(verdict="down")
        try:
            today = one(game, stub, shown, "P4", controlled.METHOD)      # what waiting does today, on an act aimed at the holder
        finally:
            MODE.update(verdict="yes")
    for route in ("P1", "P2"):
        for then in ("yes", "no"):
            where = f"{route} check cannot be asked, taken up with a {then}"
            with routes.stop(True) as (game, stub, shown):
                MODE.update(verdict="down")
                try:
                    turn = one(game, stub, shown, route, line_for(route, game))
                finally:
                    MODE.update(verdict="yes")
                checked = asked(turn, "ReliefCheck")
                check(len(checked) == 2 and not any(x["open"] for x in checked) and turn["callers"][:1] == ["perform_road_aid"],
                      f"{where}: the check tried (one retry) from perform_road_aid, with no operation open ({len(checked)}, {turn['callers']})")
                check(not turn["rolls"] and not turn["defaults"] and not asked(turn, "ActRuling"),
                      f"{where}: no die, no default attempt, no ruling ({turn['tasks']})")
                check(told(turn, NOT_YET) == 1 and told(turn, DECIDED) == 0, f"{where}: one telling of the waiting act, no fact of a no")
                waits, option = turn["waiting"], turn["option"]
                if route == "P1":
                    check(len(waits) == 1 and waits[0].get("road") == option and bool(option["condition"]),
                          f"{where}: one waiting row, storing the real need with its condition ({waits})")
                    spent = turn["after"]["minute"] - turn["before"]["minute"]
                    check(spent == 0, f"{where}: no time spent, as a selected act that waits today ({spent})")
                else:
                    check(len(waits) == 1 and waits[0].get("holder") == option["holder"] and "road" not in waits[0],
                          f"{where}: one waiting row, kept as aimed at the holder ({waits})")
                    spent = turn["after"]["minute"] - turn["before"]["minute"]
                    want = today["after"]["minute"] - today["before"]["minute"]
                    check(spent == want, f"{where}: the time an act aimed at the holder spends waiting today ({spent} against {want})")
                check(routes.committed(turn) and routes.unchanged(turn), f"{where}: committed, nothing moved ({turn['crash'][:80]!r})")
                MODE.update(verdict=then)
                try:
                    later = waiting.look(game, stub, shown)
                finally:
                    MODE.update(verdict="yes")
            rulings = asked(later, "ActRuling")
            aid = later["after"]["aid"]
            check(len(asked(later, "ReliefCheck")) == 1 and asked(later, "ReliefCheck")[0]["user"].endswith("Player typed: " + turn["input"])
                  and len(rulings) == 1 and not later["waiting"],
                  f"{where}: at take-up the check is asked on the stored words and the act is ruled ({later['tasks']})")
            if then == "yes":
                rewards = [r for op in later["receipt"]["operations"] for r in op["rows"] if r.get("why") == "reward"]
                check(bool(rulings) and REACHABLE in rulings[0]["user"] and aid.get("helped") and aid["condition"].get("removed") and len(rewards) == 1,
                      f"{where}: the ruling is offered the relief and the success settles once")
            else:
                check(bool(rulings) and REACHABLE not in rulings[0]["user"] and not aid.get("helped") and not aid["condition"].get("removed")
                      and waiting.untouched(later), f"{where}: ruled without relief, nothing removed or paid")


# ---------------------------------------------------------------- the default check off, and the native arm

def default_off():
    for route, head in (("P1", "SELECTED ROAD NEED"), ("P2", "ROAD NEED HERE")):
        where = f"{route} with the default check off"
        turn = attempt(True, route, "yes", default_check=False)
        rulings = asked(turn, "ActRuling")
        check("perform_road_aid" not in turn["callers"] and turn["callers"][:1] == ["act"],
              f"{where}: perform_road_aid asks nothing, the ruling's path asks ({turn['callers']})")
        check(len(asked(turn, "ReliefCheck")) == 1 and len(rulings) == 1 and head in rulings[0]["user"]
              and REACHABLE in rulings[0]["user"] and not turn["defaults"],
              f"{where}: the check asked once, the ruling asked once and offered the relief, no default roll ({turn['tasks']})")


def native():
    for route in ("P1", "P2"):
        where = f"native {route}, plain help"
        with routes.stop(False) as (game, stub, shown):
            turn = one(game, stub, shown, route, help_line(game))
        check(not asked(turn, "ReliefCheck") and not turn["callers"] and told(turn, DECIDED) == 0,
              f"native {route}: zero checks on plain help ({turn['callers']}, {turn['tasks']})")
        try:
            controlled.verify_settlement(turn, False, narrated=False)
            why = ""
        except (AssertionError, KeyError, ValueError) as e:
            why = repr(e)[:160]
        check(not why and not turn["rolls"], f"{where}: it settles as today, no die ({why})")


# ---------------------------------------------------------------- an interrupt from the check

def interrupt():
    MODE.update(verdict="interrupt")
    try:
        for route in ("P1", "P2"):
            with routes.stop(True) as (game, stub, shown):
                ws = game.scene
                me = ws.acting
                line = line_for(route, game)
                intent = SimpleNamespace(**{"road_option": "", "road_method": "", **step_for(route, game)(line)})
                ws.step = intent
                for how in ("with no operation open", "inside a restartable operation"):
                    stub.log.clear()
                    caught = None
                    try:
                        if how.startswith("with"):
                            ws.perform_road_aid(me, intent, line)
                        else:
                            with actor.bind(ws.actor):
                                ws.asked_operation("action:other", line, lambda op: ws.perform_road_aid(me, intent, line))
                    except routes.Parted as e:
                        caught = e
                    check(isinstance(caught, routes.Parted) and not asked(dict(log=stub.log), "ActRuling"),
                          f"{route} interrupt {how}: raised from the check, it passes through perform_road_aid ({caught!r})")
    finally:
        MODE.update(verdict="yes")


# ---------------------------------------------------------------- the trial's own lines

def live_lines(quick):
    wordings, probes = routes.WORDINGS, routes.PROBES
    if quick:
        wordings, probes = wordings[:1], probes[:1]
    for row in wordings:
        where = f"live {row['id']} P1 yes"
        yes = attempt(True, "P1", "yes", line=row["text"])
        with patch.object(road_relief, "allowed", routes.unasked_yes):
            today = attempt(True, "P1", "yes", line=row["text"])
        asked_once_outside(where, yes)
        tasks = {k: v for k, v in yes["tasks"].items() if k != "relief_check"}
        same = (yes["after"] == today["after"] and yes["rolls"] == today["rolls"] and tasks == today["tasks"]
                and [x["text"] for x in yes["page"]] == [x["text"] for x in today["page"]])
        print(f"    {where}: ends {'settled' if yes['after']['aid'].get('helped') else 'unsettled'}, "
              f"{[r['degree'] for r in yes['rolls']]}, {yes['tasks']}")
        check(same and len(need_checks(yes)) == 1, f"{where}: the outcome is today's, one default roll (state, dice, tasks less the check, page)")
    for row in probes:
        where = f"live {row['id']} P1 no"
        if row["id"] in routes.UNDRIVEN:
            turn = attempt(True, "P1", "no", line=row["text"])
            check(not {"relief_check", "act_ruling"} & set(turn["tasks"]) and not turn["rolls"] and not turn["crash"],
                  f"{where}: {routes.UNDRIVEN[row['id']]}: no check, no ruling, no die ({turn['tasks']})")
            continue
        refused(where, attempt(True, "P1", "no", line=row["text"]), controlled.NEED)


# ---------------------------------------------------------------- a line of two steps, the first plain help answered no

def two_steps():
    """RECORD, NOT ENDORSED: the first step plain help answered no, the second an ordinary look. Each step is its own operation."""
    MODE.update(verdict="no")
    try:
        with routes.stop(True) as (game, stub, shown):
            who = controlled.state(game)["aid"]["who"]
            line = "I lift the timber, then I look around."
            first = dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary="lift the timber",
                         method_source="I lift the timber")
            second = dict(kind="look", summary="look around")
            stub.a_ActionPlan = lambda u, k: {"actions": [dict(first), dict(second)]}
            stub.log.clear()
            routes.RUNS[0] += 1
            turn = controlled.play(game, stub, shown, f"two_{routes.RUNS[0]}", line, first, "success", allow_crash=True)
            turn["log"] = list(stub.log)
    finally:
        MODE.update(verdict="yes")
    ops = [op for op in turn["receipt"]["operations"] if op["kind"].startswith("action:")]
    print(f"    two steps: operations {[(op['kind'], op['stood']) for op in ops]}, tasks {turn['tasks']}, "
          f"fact told {told(turn, DECIDED)}, page {[x['text'][:40] for x in turn['page']][:4]}")
    check(len(ops) == 2 and all(op["stood"] for op in ops) and told(turn, DECIDED) == 1 and not turn["rolls"],
          "RECORD, not endorsed, two steps: the first (a no) committed and told once, the second step still ran and stood")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="two routes and one of each live list")
    args = parser.parse_args()
    controlled.verify_profile()
    role = axle.AxleModel.role
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    try:
        for name, fn in (("verdicts", lambda: verdicts(args.quick)), ("own minutes", own_minutes), ("empty target", empty_target),
                         ("cannot be asked", cannot_be_asked), ("default off", default_off),
                         ("native", native), ("interrupt", interrupt), ("live", lambda: live_lines(args.quick)),
                         ("two steps", two_steps)):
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
