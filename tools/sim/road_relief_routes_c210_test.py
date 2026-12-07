"""A ruling is offered a road need's relief only after the relief check said yes for that attempt (c210, trial 62 step S2).

Every route that reaches engine/act.py act in the conditions arm: a selected step read "unusual" (P3), a selected plain step with the
default check switched off (P3 off), an unselected act aimed at the holder (P4) and forced talk aimed at the holder (P5), with a kept
ruling used inside any of them. On a no, or a yes whose quote is not the line's words, the ruling is shown the need with its
condition blanked, as the native arm shows it; a check that could not be asked leaves the act waiting (S2b); the waiting row keeps the
real need. The stubbed ruling answers
relief whenever it is offered one and the die would succeed, so a leak settles the need and fails these checks.

Run: python tools/sim/road_relief_routes_c210_test.py [--quick]"""
import argparse
from contextlib import ExitStack, contextmanager
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from core.interrupts import Interrupt  # noqa: E402
from engine import act, actor, operation, road_rescue, roads  # noqa: E402
from scenes.road_reading import quoted  # noqa: E402

FAILS = []
RUNS = [0]
MODE = dict(verdict="yes", ruling="offered")
REACHABLE = "Reachable condition"
UNSETTLED = "Your action could not be settled. Nothing was spent or moved."
STRAY = "I conjure the obstacle away"          # a yes quoting words no line here holds
SUMMARY = "Free the person caught under the wreck"   # the reader's summary: `words`, never the typed line (`text`)
ROUTES = ("P3", "P3 off", "P4", "P5")
JACK = [dict(kind="feature", name="wagon jack", what="A jack wedged under the cart's bed.", where="under the tipped cart")]
TRIAL = Path("docs/measure/62_trial")
PROBES = json.loads((TRIAL / "r1d-probe-inputs.json").read_text(encoding="utf-8"))["wordings"]
WORDINGS = json.loads((TRIAL / "r1b-live-inputs.json").read_text(encoding="utf-8"))["wordings"]


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class Parted(Interrupt):
    """A harness's stop, raised from inside the check."""


def routed(base):
    """The stop's stub with the relief check and the ruling scripted by MODE; every call logged with whether an operation was open."""
    class Routed(base):
        def __init__(self):
            super().__init__()
            self.log = []

        def chat(self, **kwargs):
            title = kwargs["format"].get("title")
            self.log.append(dict(title=title, open=operation.current() is not None, user=kwargs["messages"][-1]["content"],
                                 schema=json.dumps(kwargs["format"], sort_keys=True)))
            if title == "ReliefCheck" and MODE["verdict"] == "down":
                raise ConnectionError("the model server cannot be reached")
            if title == "ReliefCheck" and MODE["verdict"] == "interrupt":
                raise Parted("a harness stop")
            return super().chat(**kwargs)

        def a_ReliefCheck(self, request, args):
            line = request.rpartition("Player typed: ")[2]
            if MODE["verdict"] == "no":
                return {"quote": line, "relieves": "no"}
            if MODE["verdict"] == "stray":
                return {"quote": STRAY, "relieves": "yes"}
            if MODE["verdict"] == "summary":
                return {"quote": SUMMARY, "relieves": "yes"}
            return super().a_ReliefCheck(request, args)        # the shared stub's yes, quoting the line

        def a_ActRuling(self, request, args):
            if MODE["ruling"] == "down":
                from llm.gateway import LLMError
                raise LLMError("the model is down")
            result = super().a_ActRuling(request, args)
            if self.condition and self.condition in request:
                # Relief whenever it is offered, a bare relief with nothing else in it.
                result.update(remove_condition=self.condition, sense="cost", stakes=dict(check="strength", hard="fair"),
                              changes=[], needs=[])
            elif self.condition and MODE["ruling"] == "always":
                result["remove_condition"] = self.condition     # a removal written though none was offered, beside the ordinary act
            return result
    return Routed


BEAM = routed(controlled.RescueModel)
AXLE = routed(axle.AxleModel)


@contextmanager
def stop(arm, axle_stop=False):
    RUNS[0] += 1
    with ExitStack() as s:
        if axle_stop:
            # An ordinary ruling has something to make, so it stands as native's does; the shared class is given back after.
            s.enter_context(patch.object(axle.AxleModel, "needs", [JACK]))
            for target, value in (("RescueModel", AXLE), ("NEED", axle.NEED), ("TITLE", axle.TITLE)):
                s.enter_context(patch.object(controlled, target, value))
        else:
            s.enter_context(patch.object(controlled, "RescueModel", BEAM))
        yield s.enter_context(controlled.open_stop(arm, f"routes_{RUNS[0]}"))


def step_for(route, game, line):
    who = controlled.state(game)["aid"]["who"]
    if route in ("P3", "P3 off"):
        return dict(kind="other", target=who, road_option="attempt_aid", road_method="unusual" if route == "P3" else "plain",
                    summary=SUMMARY, method_source=line)
    if route == "P4":
        return dict(kind="other", target=who, summary=SUMMARY)
    return dict(kind="talk", target=who, force=True, summary=SUMMARY)


def one(game, stub, shown, route, line, degree="success", key=None):
    """One typed line down a route at an open stop; its row (controlled.play) with the stub's log, the real need and the waiting rows."""
    ws = game.scene
    stub.log.clear()
    real = road_rescue.option(ws, ws.acting)
    RUNS[0] += 1
    with patch.dict(roads.R, condition_default_check=(route != "P3 off")):
        turn = controlled.play(game, stub, shown, key or f"line_{RUNS[0]}", line, step_for(route, game, line), degree, allow_crash=True)
    turn.update(log=list(stub.log), option=real, waiting=act.waiting(ws, ws.acting))
    return turn


def attempt(arm, route, line, verdict, *, ruling="offered", degree="success", axle_stop=False):
    MODE.update(verdict=verdict, ruling=ruling)
    try:
        with stop(arm, axle_stop) as (game, stub, shown):
            return one(game, stub, shown, route, line, degree)
    finally:
        MODE.update(verdict="yes", ruling="offered")


def asked(turn, title):
    return [x for x in turn["log"] if x["title"] == title]


def committed(turn):
    ops = [op for op in (turn["receipt"] or {}).get("operations", []) if op["kind"].startswith("action:")]
    return bool(ops) and all(op["stood"] for op in ops) and not turn["crash"]


def unchanged(turn):
    b, a = turn["before"], turn["after"]
    return all(b[f] == a[f] for f in ("aid", "coins", "reputation", "party"))


def withheld(where, turn, native=None, *, checks=1, ruled=True):
    """The assertions of a withheld attempt: the ruling shown no relief, the native arm's request where it also rules, nothing moved."""
    rulings, checked = asked(turn, "ActRuling"), asked(turn, "ReliefCheck")
    request = rulings[0]["user"] if rulings else ""
    schema = rulings[0]["schema"] if rulings else ""
    check(len(checked) == checks and not any(x["open"] for x in checked),
          f"{where}: the relief check was asked {checks} time(s), with no operation open ({[(x['title'], x['open']) for x in checked]})")
    check(all(x["user"].endswith("Player typed: " + turn["input"]) for x in checked),
          f"{where}: the check judged the typed line, never the reader's summary")
    if ruled:
        check(len(rulings) == 1 and not rulings[0]["open"], f"{where}: the ruling was asked once, with no operation open ({turn['tasks']})")
        check(bool(request) and REACHABLE not in request and "remove_condition" not in schema
              and len(json.loads(schema).get("anyOf", [])) == 2,
              f"{where}: the ruling's request has no '{REACHABLE}' sentence and its schema no relief answer")
    if native is not None:
        n = asked(native, "ActRuling")
        check(bool(n) and n[0]["user"] == request and n[0]["schema"] == schema,
              f"{where}: the request and schema equal the native arm's for the same step")
        check(not asked(native, "ReliefCheck"), f"{where}: the native arm asked the relief check zero times ({native['tasks']})")
    aid = turn["after"]["aid"]
    check(committed(turn) and "Drift" not in turn["crash"], f"{where}: the step committed, no crash, no drift ({turn['crash'][:120]!r})")
    check(unchanged(turn) and not aid.get("helped") and not (aid.get("condition") or {}).get("removed"),
          f"{where}: the condition is as it was, the need not helped, coins and standing unchanged")


def relieved(where, turn, *, narrated=True):
    """Today's outcome on a yes: relief offered, the success removes the condition, settles and pays once."""
    rulings, checked = asked(turn, "ActRuling"), asked(turn, "ReliefCheck")
    check(len(checked) == 1 and not checked[0]["open"] and checked[0]["user"].endswith("Player typed: " + turn["input"]),
          f"{where}: the relief check was asked once, outside, on the typed line")
    check(len(rulings) == 1 and REACHABLE in rulings[0]["user"] and "remove_condition" in rulings[0]["schema"],
          f"{where}: the ruling is offered the relief ({turn['tasks']})")
    try:
        controlled.verify_settlement(turn, True, narrated=narrated)
        why = ""
    except (AssertionError, KeyError, ValueError) as e:
        why = repr(e)[:160]
    check(not why and committed(turn), f"{where}: the success removes the condition, settles and pays once ({why})")


# ---------------------------------------------------------------- 1, 2, 3, 4, 7: each route

def routes(axle_stop=False, names=ROUTES):
    line = axle.METHOD if axle_stop else controlled.METHOD
    at = "axle " if axle_stop else ""
    for route in names:
        native = attempt(False, route, line, "no", axle_stop=axle_stop)
        turn = attempt(True, route, line, "no", axle_stop=axle_stop)
        withheld(f"{at}{route} no", turn, native)
        blank = dict(turn["option"], condition="")
        check(bool(turn["option"]["condition"]) and json.dumps(blank) == json.dumps(native["option"]),
              f"{at}{route} no: the need shown, its condition blanked, is byte for byte the native arm's option ({native['option']})")
        turn = attempt(True, route, line, "yes", axle_stop=axle_stop)
        relieved(f"{at}{route} yes", turn, narrated=not axle_stop and route != "P5")
        check(not quoted(STRAY, line) and not quoted(SUMMARY, line), "the stray quote and the summary are no run of the line's words")
        turn = attempt(True, route, line, "stray", axle_stop=axle_stop)
        withheld(f"{at}{route} yes quoting words not in the line", turn, native)
        turn = attempt(True, route, line, "summary", axle_stop=axle_stop)
        withheld(f"{at}{route} yes quoting only the reader's summary", turn, native)
        # (S2b) A check that could not be asked leaves the act waiting, the ruling not asked (road_relief_waiting_c210_test takes it up).
        turn = attempt(True, route, line, "down", axle_stop=axle_stop)
        waiting(f"{at}{route} check could not be asked", route, turn, checks=2)
        # A no, then a ruling that could not be made: the row holds the real need too.
        turn = attempt(True, route, line, "no", ruling="down", axle_stop=axle_stop)
        check(asked(turn, "ActRuling") and all(REACHABLE not in x["user"] for x in asked(turn, "ActRuling")),
              f"{at}{route} a no, then the ruling down: the ruling tried was withheld relief ({len(asked(turn, 'ActRuling'))} tries)")
        waiting(f"{at}{route} a no, then the ruling down", route, turn, checks=1)


def waiting(where, route, turn, *, checks):
    """The act waits: the check asked (`checks` times, a retry counted) outside any operation on the typed line, no ruling made, one
    row holding the real need, nothing moved, no drift."""
    checked = asked(turn, "ReliefCheck")
    check(len(checked) == checks and not any(x["open"] for x in checked)
          and all(x["user"].endswith("Player typed: " + turn["input"]) for x in checked),
          f"{where}: the check asked {checks} time(s), with no operation open, on the typed line ({len(checked)})")
    waits = turn["waiting"]
    if route in ("P3", "P3 off"):
        check(len(waits) == 1 and waits[0].get("road") == turn["option"] and bool(turn["option"]["condition"]),
              f"{where}: the waiting row stores the real need, condition {turn['option']['condition']!r} intact ({waits})")
    else:
        check(len(waits) == 1 and waits[0].get("holder") == turn["option"]["holder"] and "road" not in waits[0],
              f"{where}: the waiting row is aimed at the holder ({waits})")
    check(not turn["rolls"] and committed(turn) and unchanged(turn) and "Drift" not in turn["crash"],
          f"{where}: no die, committed, no drift, nothing moved ({turn['crash'][:80]!r})")


# ---------------------------------------------------------------- 5: kept rulings

def kept_rulings():
    from engine import targets
    for route, (first, then) in ((r, p) for r in ("P3", "P4") for p in (("yes", "no"), ("no", "yes"))):
        where = f"kept {route}: a ruling kept on a {first}, the same words on a {then}"
        MODE.update(verdict=first)
        with stop(True) as (game, stub, shown):
            ws = game.scene
            me = ws.acting
            start = one(game, stub, shown, route, controlled.METHOD, "failure")
            option = road_rescue.option(ws, me)
            shown_need = option if first == "yes" else dict(option, condition="")
            unshown = option if first == "no" else dict(option, condition="")
            T = targets.targets_for(ws, me)
            how = "road" if route == "P3" else "offered"
            key = act.ruled_key(ws, me, controlled.METHOD, **{how: shown_need})
            other = act.ruled_key(ws, me, controlled.METHOD, **{how: unshown})
            ws.step = SimpleNamespace(**step_for("P4", game, controlled.METHOD))
            here = {act.ruled_key(ws, me, controlled.METHOD, offered=x) for x in (option, dict(option, condition=""))}
            ws.step = None
            check(key != other and len(here) == 2, f"{where}: the key with relief offered differs from the key withheld, selected and here")
            check(len(asked(start, "ActRuling")) == 1 and (REACHABLE in asked(start, "ActRuling")[0]["user"]) == (first == "yes")
                  and not start["after"]["aid"].get("helped"),
                  f"{where}: the first attempt was ruled ({'with' if first == 'yes' else 'without'} relief) and failed its die")
            found = act.kept(ws, me, T, controlled.METHOD, key=key)
            check(found is not None and bool(getattr(found, "remove_condition", "")) == (first == "yes"),
                  f"{where}: that ruling is still found under its own key ({type(found).__name__})")
            MODE.update(verdict=then)
            turn = one(game, stub, shown, route, controlled.METHOD, "success")
            rulings = asked(turn, "ActRuling")
            check(len(rulings) == 1, f"{where}: the kept ruling is not used, a ruling is asked afresh ({turn['tasks']})")
            if then == "no":
                withheld(where, turn)
            else:
                relieved(where, turn)
    MODE.update(verdict="yes")


# ---------------------------------------------------------------- 6: a removal answered though none was offered

def removal_unoffered():
    from engine import targets
    for route in ("P3", "P4"):
        where = f"{route} no, the ruling answers a removal anyway"
        turn = attempt(True, route, controlled.METHOD, "no", ruling="always")
        withheld(where, turn)
        # A kept ruling carrying the removal, found under the withheld key: decide refuses it before any die or removal.
        MODE.update(verdict="no")
        with stop(True) as (game, stub, shown):
            ws = game.scene
            cond = road_rescue.option(ws, ws.acting)["condition"]
            keys, removes = [], []

            def planted(ws_, actor_id, T, text, *, key=None):
                keys.append(key)
                return act._from_refs(dict(sense="cost", stakes=dict(check="strength", hard="fair"), fail="time_lost",
                                           works="The traveler walks free.", remove_condition=cond), T, act.context(ws_, T))
            real_remove = road_rescue.remove
            with patch.object(act, "kept", planted), patch.object(road_rescue, "remove",
                                                                   lambda *a: removes.append(a) or real_remove(*a)):
                turn = one(game, stub, shown, route, controlled.METHOD, "success")
            option = turn["option"]
            blank = dict(option, condition="")
            with patch.object(ws, "step", SimpleNamespace(**step_for(route, game, controlled.METHOD))):
                want = act.ruled_key(ws, ws.acting, controlled.METHOD, **({"road": blank} if route == "P3" else {"offered": blank}))
            check(keys and keys[0] == want and not asked(turn, "ActRuling"),
                  f"{where} (kept): the kept ruling was looked up under the withheld key, no ruling asked")
            check(not turn["rolls"] and not removes and any(line["text"] == UNSETTLED for line in turn["page"]) and unchanged(turn),
                  f"{where} (kept): refused as unsettled, no die, no removal, nothing moved ({turn['rolls']}, {len(removes)} removals)")
        MODE.update(verdict="yes")


# ---------------------------------------------------------------- 9: an interrupt from the check

def interrupt():
    MODE.update(verdict="interrupt")
    try:
        with stop(True) as (game, stub, shown):
            ws = game.scene
            me = ws.acting
            ws.step = SimpleNamespace(**step_for("P3", game, controlled.METHOD))
            stub.log.clear()
            caught = None
            try:
                act.act(ws, me, controlled.METHOD, controlled.METHOD)
            except Parted as e:
                caught = e
            check(isinstance(caught, Parted) and not asked(dict(log=stub.log), "ActRuling"),
                  f"interrupt: raised from the check, it passes through act.act, no ruling asked ({caught!r})")
            caught = None
            ws.step = SimpleNamespace(**step_for("P4", game, controlled.METHOD))
            try:
                with actor.bind(ws.actor):
                    ws.asked_operation("action:other", controlled.METHOD,
                                       lambda op: act.act(ws, me, controlled.METHOD, controlled.METHOD))
            except Parted as e:
                caught = e
            check(isinstance(caught, Parted), f"interrupt: asked outside a restartable operation, it passes through too ({caught!r})")
    finally:
        MODE.update(verdict="yes")


# ---------------------------------------------------------------- 7: native, a waiting act taken up

ROW_KIND = {"P3": "a road with an empty condition", "P4": "aimed at the holder"}


def native_take_up():
    """The native arm: a waiting act, a selected one (its row a road with condition "") or one aimed at the holder, is taken up and
    ruled with the relief check asked zero times."""
    for route in ("P3", "P4"):
        where = f"native {route}: an act left waiting and taken up"
        MODE.update(ruling="down")
        try:
            with stop(False) as (game, stub, shown):
                ws = game.scene
                first = one(game, stub, shown, route, controlled.METHOD)
                rows = first["waiting"]
                kept_as = (rows[0].get("road") or {}).get("condition") if route == "P3" and rows else rows[0].get("holder") if rows else None
                check(len(rows) == 1 and not asked(first, "ReliefCheck") and (kept_as == "" if route == "P3" else bool(kept_as)),
                      f"{where}: no ruling, the act waits ({ROW_KIND[route]}), no check asked ({rows})")
                MODE.update(ruling="offered")
                stub.log.clear()
                RUNS[0] += 1
                later = controlled.play(game, stub, shown, f"look_{RUNS[0]}", controlled.LOOK, dict(kind="look", summary=controlled.LOOK),
                                        "success", allow_crash=True)
                later["log"] = list(stub.log)
                check(len(asked(later, "ActRuling")) == 1 and not asked(later, "ReliefCheck") and not act.waiting(ws, ws.acting),
                      f"{where}: taken up and ruled, the relief check asked zero times ({later['tasks']})")
        finally:
            MODE.update(verdict="yes", ruling="offered")


# ---------------------------------------------------------------- a two-step line, as it stands today

TWO = "I tell the merchant a joke, then lift the beam."


def two_steps():
    """RECORD, NOT ENDORSED: a line of two steps with no source clause, the first an act aimed at the holder, the second the selected
    attempt. Both are handed the whole line as `text`, so the check is asked on the whole line for each step that reaches act."""
    for degree in ("success", "failure"):
        where = f"RECORD, not endorsed, two steps on one line ({degree} die)"
        with stop(True) as (game, stub, shown):
            who = controlled.state(game)["aid"]["who"]
            first = dict(kind="other", target=who, summary="I tell the merchant a joke")
            second = dict(kind="other", target=who, road_option="attempt_aid", road_method="unusual", summary="lift the beam",
                          method_source="lift the beam")
            stub.a_ActionPlan = lambda u, k: {"actions": [dict(first), dict(second)]}
            stub.log.clear()
            RUNS[0] += 1
            turn = controlled.play(game, stub, shown, f"two_{RUNS[0]}", TWO, first, degree, allow_crash=True)
            turn["log"] = list(stub.log)
            checks = asked(turn, "ReliefCheck")
            rulings = asked(turn, "ActRuling")
            ops = [op for op in turn["receipt"]["operations"] if op["kind"].startswith("action:")]
            rewards = [r for op in turn["receipt"]["operations"] for r in op["rows"] if r.get("why") == "reward"]
            aid = turn["after"]["aid"]
            print(f"    {where}: {len(ops)} step operations {[op['stood'] for op in ops]}, {len(checks)} checks, "
                  f"{len(rulings)} rulings offered relief {[REACHABLE in r['user'] for r in rulings]}, helped {bool(aid.get('helped'))}, "
                  f"{len(rewards)} rewards, page {[x['text'][:50] for x in turn['page']][:4]}")
            RECORD_TWO[degree] = dict(ops=len(ops), checks=len(checks), offered=[REACHABLE in r["user"] for r in rulings],
                                      helped=bool(aid.get("helped")), rewards=len(rewards))
            want = TWO_TODAY[degree]
            check(len(ops) == 2 and not turn["crash"], f"{where}: two step operations, no crash ({len(ops)}, {turn['crash'][:80]!r})")
            check(all(c["user"].endswith("Player typed: " + TWO) for c in checks) and len(checks) == want["checks"],
                  f"{where}: the check asked {want['checks']} time(s), each on the whole line ({len(checks)})")
            check([REACHABLE in r["user"] for r in rulings] == want["offered"],
                  f"{where}: the rulings asked, in order, offered relief: {want['offered']}")
            check(bool(aid.get("helped")) == want["helped"] and len(rewards) == int(want["helped"]) <= 1,
                  f"{where}: relieved {int(want['helped'])} time(s), paid {int(want['helped'])} time(s), never more than once")


RECORD_TWO = {}
# What the game does today with the two-step line (a record for the live report, not an endorsement).
TWO_TODAY = {"success": dict(checks=1, offered=[True], helped=True),
             "failure": dict(checks=2, offered=[True, True], helped=False)}


# ---------------------------------------------------------------- 10: the trial's own live lines

# The lines the stub's reading cannot send down a ruling route offline, and why; each is checked to reach no reading, check or ruling.
UNDRIVEN = {"p7_kenomo": "taken as speech to the companion before any reading, as live R1d took it"}


def unasked_yes(ws, actor_id, option, text):
    """Today's outcome before the check (S2): relief offered with nothing asked. The yes is put on the operation as allowed puts it,
    since the write itself requires one (S4); no model call is made."""
    from engine import operation
    if option and option["condition"] and operation.current() is not None:
        operation.current().relief[(actor_id, option["condition"], text)] = True
    return True


def live_lines(quick):
    from engine import road_relief
    lines = PROBES + WORDINGS
    if quick:
        lines = lines[:2] + WORDINGS[:1]
    for row in lines:
        for route in ("P3 off" if row in PROBES else "P3", "P4"):
            where = f"live {row['id']} {route}"
            if row["id"] in UNDRIVEN:
                turn = attempt(True, route, row["text"], "yes")
                b, a = turn["before"], turn["after"]          # the companion spoken to remembers it; the need, coins and standing do not move
                check(not {"interpret_action", "relief_check", "act_ruling"} & set(turn["tasks"]) and not turn["crash"]
                      and all(b[f] == a[f] for f in ("aid", "coins", "reputation")),
                      f"{where}: {UNDRIVEN[row['id']]}: no reading, no check, no ruling, nothing moved ({turn['tasks']})")
                continue
            no = attempt(True, route, row["text"], "no")
            withheld(f"{where} no", no)
            yes = attempt(True, route, row["text"], "yes")
            # Today's outcome: the same line with relief offered and nothing asked first.
            with patch.object(road_relief, "allowed", unasked_yes):
                today = attempt(True, route, row["text"], "yes")
            asked_yes = asked(yes, "ReliefCheck")
            check(len(asked_yes) == 1 and not asked_yes[0]["open"] and asked_yes[0]["user"].endswith("Player typed: " + row["text"]),
                  f"{where} yes: the relief check asked once, outside, on the typed line")
            tasks = {k: v for k, v in yes["tasks"].items() if k != "relief_check"}
            same = (yes["after"] == today["after"] and yes["rolls"] == today["rolls"] and tasks == today["tasks"]
                    and [x["text"] for x in yes["page"]] == [x["text"] for x in today["page"]])
            print(f"    {where}: yes ends {'settled' if yes['after']['aid'].get('helped') else 'unsettled'}, "
                  f"{[r['degree'] for r in yes['rolls']]}, {yes['tasks']}")
            check(same, f"{where} yes: the outcome is today's (state, dice, tasks less the check, page)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="three of the live lines, not eighteen")
    args = parser.parse_args()
    controlled.verify_profile()
    role = axle.AxleModel.role
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    try:
        for name, fn in (("routes", routes), ("axle", lambda: routes(True, ("P3", "P4", "P5"))), ("kept", kept_rulings),
                         ("removal", removal_unoffered), ("interrupt", interrupt), ("native take-up", native_take_up),
                         ("two steps", two_steps), ("live", lambda: live_lines(args.quick))):
            try:
                fn()
            except Exception as e:
                import traceback
                traceback.print_exc()
                check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")
    finally:
        axle.AxleModel.role = role                 # the shared class as it was found
    check(axle.AxleModel.needs == [] and axle.AxleModel.role == role, "the shared stub classes are given back as found")
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
