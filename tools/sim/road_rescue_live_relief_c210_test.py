"""The live tool records the relief check, the route and the plan of each attempt, from real turns, offline (c210 step S5a).

Each case plays one typed line at the controlled stop through the game's own turn with the shared stub as the model, wrapped by the
live tool's own Trace.observe and measure. The turn's row must hold what the check said and what the game then did, evaluate() must
read it, and the game's outcome must be the same with the tool's relief wrappers as without them (the wrappers only look).

Run: python tools/sim/road_rescue_live_relief_c210_test.py"""
from contextlib import contextmanager
from copy import deepcopy
import importlib.util
import json
import random
import re
import sys
import tempfile
from contextlib import ExitStack, redirect_stdout
import io
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_relief_routes_c210_test as routes  # noqa: E402
from tools import road_rescue_live as live  # noqa: E402
from tools.road_rescue_live_report import evaluate, summarize  # noqa: E402
from engine import budget, checks, road_relief  # noqa: E402
from llm import backend  # noqa: E402
from ui.gui.handoff import AcceptedInput  # noqa: E402

check = routes.check
LINE = "I lift the timber."
STRAY = routes.STRAY
BASE_RULING = controlled.RescueModel.a_ActRuling          # the shared stub's own ruling, taken before a stop swaps the class
TWO = "I lift the timber. I splint his leg."
ROWS = []                                        # every observed turn of this run, for the table script's check


def aid_step(game, method="plain", line=LINE):
    who = controlled.state(game)["aid"]["who"]
    return dict(kind="other", target=who, road_option="attempt_aid", road_method=method, summary=routes.SUMMARY, method_source=line)


def two_steps(game):
    return [dict(kind="pick_up", item="rope", summary="take the rope"), aid_step(game)]


def fingerprint(row):
    """What the game did, whatever the tool saw: state, page, dice, the tasks asked, the receipt. Operation ids differ run to run."""
    kept = dict(after=row["after"], page=[(p["kind"], p["text"]) for p in row["page"]], rolls=[(r["degree"], r["die"]) for r in row["rolls"]],
                tasks=[c["task"] for c in row["calls"]], receipt=row["receipt"], crash=row["crash"])
    return re.sub(r"\b[0-9a-f]{12}\b", "<id>", json.dumps(kept, sort_keys=True, default=str)) + (fingerprint(row["later"]) if "later" in row else "")


def play(arm, steps, line, *, verdict="yes", ruling="offered", degree="success", observed=True, spent=False, words=None, later=None,
         answers=None):
    """One typed line at a fresh controlled stop, measured as the tool measures it; the turn's row, with the budget and the plan's fates.
    `answers`: the relief check's answers in order ("yes", "no", or "down" for a model error); `later` may bring its own."""
    routes.MODE.update(verdict=verdict, ruling=ruling)
    real_roll, real_allow = checks.roll, budget.Budget.allow
    queue, dice = list(answers or []), dict(degree=degree)

    def scripted(self, request, args):
        said = queue.pop(0) if queue else "yes"
        if said == "down":
            raise ConnectionError("the model server cannot be reached")
        return {"quote": request.rpartition("Player typed: ")[2], "relieves": said}

    def roll(odds, rng=None, c=None):
        return real_roll(odds, random.Random(2 if dice["degree"] == "success" else 23), c)

    def allow(self, task, chars):
        if spent and task == "relief_check":                           # the turn's budget has nothing left for a required call
            with patch.object(budget.Budget, "remaining", lambda _self: 0.0):
                return real_allow(self, task, chars)
        return real_allow(self, task, chars)
    try:
        with routes.stop(arm) as (game, stub, shown), ExitStack() as stack:
            ws = game.scene
            trace = live.Trace(backend.source())
            stack.enter_context(patch.object(checks, "roll", roll))
            stack.enter_context(patch.object(budget.Budget, "allow", allow))
            if answers is not None:
                stack.enter_context(patch.object(routes.BEAM, "a_ReliefCheck", scripted))
            stack.callback(backend.wrap(trace.backend, backend.RECORDER))
            if not observed:
                stack.enter_context(patch.object(live.Trace, "observe_relief", lambda self, *a, **k: None))
            trace.observe(stack, ws)
            page = live.page_recorder()
            stub.audit_words = words or line
            stub.plan = steps(game)

            def action():
                key = "relief_case"
                assert ws.store.input_outcomes.reserve(ws.acting, key, words or line) == "accepted"
                ws.play(AcceptedInput(words or line, key, words or line))
            row = live.measure(trace, game, controlled.state(game)["aid"]["who"], page, "attempt", action, words or line, "relief_case")
            row["stub_log"] = list(stub.log)
            if later:
                # the next input: a look, which takes up an act left waiting; its own row, as the tool measures a look
                routes.MODE.update(verdict=later.get("verdict", "yes"))
                queue[:] = later.get("answers", [])
                dice["degree"] = later.get("degree", degree)
                stub.audit_words, stub.plan = later["line"], [dict(kind="look", summary=later["line"])]

                def look():
                    assert ws.store.input_outcomes.reserve(ws.acting, "relief_look", later["line"]) == "accepted"
                    ws.play(AcceptedInput(later["line"], "relief_look", later["line"]))
                row["later"] = live.measure(trace, game, controlled.state(game)["aid"]["who"], page, "look", look, later["line"], "relief_look")
            return row
    finally:
        routes.MODE.update(verdict="yes", ruling="offered")


def sites(row, site):
    return [d for d in row["decisions"] if d["site"] == site]


def done(row, site):
    """The rows of a site that ran to a result. An operation the game asks a question of is run again with the answer, so the run that
    asked leaves a row that ended in the asked machinery's signal; those are kept and marked, and the attempt that stood has the rest."""
    return [d for d in sites(row, site) if "exception" not in d]


def relief_calls(row):
    return [c for c in row["calls"] if c.get("task") == "relief_check" and c.get("op") == "chat"]


def same_game(where, case):
    """The case played again with no relief wrappers: what the game did is byte for byte the same."""
    watched, plain = play(**case), play(**dict(case, observed=False))
    again = play(**dict(case, observed=False))
    check(fingerprint(plain) == fingerprint(again), f"{where}: the game plays the same twice without the wrappers (the comparison is steady)")
    check(fingerprint(watched) == fingerprint(plain), f"{where}: the game's state, page, dice, tasks and receipt are the same with the wrappers")
    check(not sites(plain, "relief") and not sites(plain, "default") and not sites(plain, "unrelieved"),
          f"{where}: without the wrappers no relief, default or unrelieved row is recorded")
    return watched


def case(arm=True, line=LINE, **kw):
    step = kw.pop("step", {})
    return dict(arm=arm, steps=lambda game: [aid_step(game, **step)], line=line, **kw)


def plain_help():
    # yes with a success die, and with a failure die
    for degree in ("success", "failure"):
        where = f"plain help, yes, {degree} die"
        row = same_game(where, case(degree=degree))
        rows = done(row, "relief")
        # The operation is run again with the answer, so more than one run's row can hold the yes; all are the one step's operation.
        check(rows and {d["result"] for d in rows} == {"yes"} and len({d["operation_id"] for d in rows}) == 1 and not rows[-1]["kept"]
              and all(d["operation_open"] and d["words"] == LINE and d["condition"] and d["operation_kind"] == "action:other" for d in rows),
              f"{where}: the relief rows that ran to a result are yes, in the step's one operation, on the typed words ({len(rows)} rows)")
        check({d.get("exception") for d in sites(row, "relief") if "exception" in d} <= {"NeedAnswer"},
              f"{where}: a call that left through the asked machinery's signal is recorded by its class, and only that")
        defaults = done(row, "default")
        check(len(defaults) == 1 and defaults[0].get("operation_id") and not done(row, "unrelieved"),
              f"{where}: the default check ran once, in an operation, and nothing was told as unrelieved ({defaults})")
        check(evaluate(row)["checks"][0]["kept_reads"] == 0, f"{where}: no read of a kept verdict")
        check(len(relief_calls(row)) == 1 and "operation_id" not in relief_calls(row)[0] and row["budget"]["refused"] == []
              and not sites(row, "wait"), f"{where}: one model call for the check, made with no operation open, nothing refused by the budget")
        e = evaluate(row)
        r = e["relief"]
        want = "settled" if degree == "success" else "attempt_failure"
        check(r["asked"] and r["calls"] == 1 and r["verdict"] == "yes" and r["relieves"] == "yes" and r["quote"] == LINE
              and r["not_asked_why"] is None and r["seconds"] > 0 and r["tokens"]["prompt"] >= 0,
              f"{where}: the report reads the check: asked once, yes, the model's quote, seconds ({r})")
        check(e["route"] == "default_overcome" and e["submitted_to_engine"]["outcome"] == want and e["ruling_relief"] is None,
              f"{where}: the route is the default check, the outcome {want} ({e['route']}, {e['submitted_to_engine']['outcome']})")
        p = e["plan"]
        check(p["steps"] == 1 and p["need_step"] == 0 and p["items"][0]["fate"] == "committed" and p["fate_source"] == "deeds"
              and p["stopped_by"] is None and p["items"][0]["kind"] == "other",
              f"{where}: the plan is one step, the need's, committed ({p})")
        ROWS.append((where, row))
    # no: told as unrelieved, no die, nothing ruled
    where = "plain help, no"
    row = same_game(where, case(verdict="no"))
    e = evaluate(row)
    check([d["result"] for d in done(row, "relief")] == ["no"] and len(done(row, "unrelieved")) == 1 and not done(row, "default")
          and not row["rolls"], f"{where}: a no, unrelieved ran once, no default check, no die")
    check(e["route"] == "told_unrelieved" and e["relief"]["verdict"] == "no" and e["relief"]["relieves"] == "no"
          and e["submitted_to_engine"]["outcome"] == "other_action", f"{where}: the report calls it told_unrelieved ({e['route']})")
    ROWS.append((where, row))
    # a yes whose quote is not a run of the line: the model said yes, the game said no
    where = "plain help, a yes quoting words the line does not hold"
    row = same_game(where, case(verdict="stray"))
    e = evaluate(row)
    check(done(row, "relief")[0]["result"] == "no" and e["relief"]["verdict"] == "no" and e["relief"]["relieves"] == "yes"
          and e["relief"]["quote"] == STRAY and e["route"] == "told_unrelieved",
          f"{where}: the verdict is the game's no, the model's own answer is shown beside it ({e['relief']})")
    ROWS.append((where, row))


def cannot_be_asked():
    where = "the check fails as a model error"
    row = same_game(where, case(verdict="down"))
    e = evaluate(row)
    r = e["relief"]
    check({d["result"] for d in done(row, "relief")} == {"could_not_be_asked"} and len(relief_calls(row)) == 2
          and all(c.get("error") for c in relief_calls(row)), f"{where}: could_not_be_asked, two failed calls (one retry)")
    check(r["verdict"] == "could_not_be_asked" and r["not_asked_why"] == "model_failed" and r["error_kind"] == relief_calls(row)[-1]["error_kind"]
          and r["calls"] == 2 and e["route"] == "waiting_check_not_asked" and e["submitted_to_engine"]["outcome"] == "waiting_for_ruling",
          f"{where}: model_failed with the call's kind, left waiting because the check could not be asked ({r['not_asked_why']}, {e['route']})")
    check(not done(row, "default") and not done(row, "unrelieved") and not row["rolls"], f"{where}: nothing was rolled or told")
    check(evaluate(row)["checks"][0]["kept_reads"] == 1 and evaluate(row)["checks"][0]["then"] == "waiting",
          f"{where}: the operation run again read the kept verdict once, no call made for it; what followed was the wait")
    ROWS.append((where, row))
    where = "the check is refused by a spent budget"
    row = same_game(where, case(spent=True))
    e = evaluate(row)
    r = e["relief"]
    check(not relief_calls(row) and "relief_check" in row["budget"]["refused"] and {d["result"] for d in done(row, "relief")} == {"could_not_be_asked"},
          f"{where}: no model call, the turn's budget lists the check as refused, one row could_not_be_asked ({row['budget']['refused']})")
    check(e["checks"][0]["kept_reads"] == 1 and e["checks"][0]["calls"] == 0, f"{where}: a kept read is no call")
    check(r["not_asked_why"] == "budget_spent" and r["asked"] is False and r["calls"] == 0 and r["seconds"] is None
          and e["route"] == "waiting_check_not_asked", f"{where}: budget_spent, not asked ({r['not_asked_why']}, {e['route']})")
    ROWS.append((where, row))
    where = "the check's answer is refused"
    with patch.object(routes.BEAM, "a_ReliefCheck", lambda self, request, args: {"quote": "x", "relieves": "perhaps"}):
        row = same_game(where, case())
    r = evaluate(row)["relief"]
    check(r["verdict"] == "could_not_be_asked" and r["not_asked_why"] == "answer_rejected" and r["error_kind"] is None and r["calls"] >= 1,
          f"{where}: answer_rejected ({r['not_asked_why']}, {r['calls']} calls)")
    ROWS.append((where, row))


def rulings():
    # a ruling with relief offered and taken
    where = "a ruling, relief offered and taken"
    row = same_game(where, case(step=dict(method="unusual")))
    e = evaluate(row)
    rows = done(row, "relief")
    check(any(d["result"] == "yes" for d in rows) and not done(row, "default") and not done(row, "unrelieved"),
          f"{where}: the check said yes and no default check ran ({[d['result'] for d in rows]})")
    check(e["route"] == "fresh_open_ruling" and e["ruling_relief"] == "offered" and e["relief"]["verdict"] == "yes",
          f"{where}: a fresh ruling, relief offered ({e['route']}, {e['ruling_relief']})")
    check([d.get("exception") for d in sites(row, "relief") if "exception" in d] == ["NeedAnswer"],
          f"{where}: the run that asked left through the asked machinery's signal, recorded by its class, then the run that stood")
    check(e["submitted_to_engine"]["settled"] and e["plan"]["items"][0]["fate"] == "committed", f"{where}: the need was settled")
    ROWS.append((where, row))
    # relief withheld: the ruling is made without the offer
    where = "a ruling, relief withheld"
    row = same_game(where, case(step=dict(method="unusual"), verdict="no"))
    e = evaluate(row)
    check(e["route"] == "fresh_open_ruling" and e["ruling_relief"] == "withheld" and e["relief"]["verdict"] == "no"
          and not e["submitted_to_engine"]["settled"], f"{where}: a fresh ruling, relief withheld, not settled ({e['route']}, {e['ruling_relief']})")
    ROWS.append((where, row))


def split_line():
    where = "a line read as two steps, the first refused"
    row = same_game(where, dict(arm=True, steps=two_steps, line="I take the rope. I lift the timber."))
    e = evaluate(row)
    p = e["plan"]
    check(p["steps"] == 2 and [i["kind"] for i in p["items"]] == ["pick_up", "other"] and p["need_step"] == 1,
          f"{where}: two steps, the need's is the second, not the first ({[(i['kind'], i['need']) for i in p['items']]})")
    check([i["fate"] for i in p["items"]] == ["refused", "not_started"] and p["stopped_by"] == 0 and p["items"][0]["reason"],
          f"{where}: the first was refused and stopped the rest ({[i['fate'] for i in p['items']]}, stopped by {p['stopped_by']})")
    check(not done(row, "relief") and e["relief"] is None, f"{where}: the check was never asked, nothing recorded about it")
    ROWS.append((where, row))


def native_arm():
    where = "the same plain line on the native arm"
    # the native arm settles plain help of the holder by the old pattern ("I help X"), as road_relief_plain_c210_test's native case does
    plain = "I help the merchant."
    row = same_game(where, dict(arm=False, line=plain, steps=lambda game: [dict(kind="other", target=controlled.state(game)["aid"]["who"],
                                                                                summary=routes.SUMMARY)]))
    e = evaluate(row)
    check(not done(row, "relief") and not relief_calls(row) and not done(row, "default") and not done(row, "unrelieved") and e["relief"] is None,
          f"{where}: no check was asked and none is reported")
    check(e["route"] == "native_settlement" and e["plan"]["items"][0]["fate"] == "committed" and e["ruling_relief"] is None,
          f"{where}: settled as the native arm settles ({e['route']})")
    ROWS.append((where, row))


def ruled_aimed():
    """(A2) An act aimed at the holder with no road option selected (P4): the need is offered to the ruling, not selected for it. The
    ruling's relief is read as offered and taken on a yes, and as withheld on a no."""
    def aimed(game):
        return [dict(kind="other", target=controlled.state(game)["aid"]["who"], summary=routes.SUMMARY, method_source=LINE)]
    for verdict, shown, taken in (("yes", "offered", True), ("no", "withheld", False)):
        where = f"P4, an act aimed at the holder, the check says {verdict}"
        row = same_game(where, dict(arm=True, steps=aimed, line=LINE, verdict=verdict))
        e = evaluate(row)
        decided = done(row, "decide")
        check(bool(decided) and all(d["shown"] == "offered" for d in decided) and
              all(d["condition"] == "" for d in decided),
              f"{where}: the ruling row has no road condition, the relief came in as offered ({[(d['shown'], d['shown_condition']) for d in decided]})")
        check(e["ruling_relief"] == shown and e["ruling_taken"] is taken and e["relief"]["verdict"] == verdict,
              f"{where}: the report reads the ruling's relief as {shown}, taken {taken} ({e['ruling_relief']}, {e['ruling_taken']})")
        check(e["checks"][0]["then"] == ("ruling_offered" if verdict == "yes" else "ruling_withheld") and e["plan"]["need_step"] == 0,
              f"{where}: the check was followed by the ruling with the relief {shown}, the need's step is the one aimed at the holder")
        check(e["submitted_to_engine"]["settled"] is taken, f"{where}: settled only when taken")
        ROWS.append((where, row))
    # (N4) the ruling's die is an attempt on the need when the need was shown and taken, whatever the route: failure or settled
    for degree, want in (("failure", "attempt_failure"), ("success", "settled")):
        where = f"P4, check yes, ruled and taken, a {degree} die"
        row = same_game(where, dict(arm=True, steps=aimed, line=LINE, degree=degree))
        e = evaluate(row)
        check(e["route"] == "fresh_open_ruling" and e["ruling_taken"] is True and e["submitted_to_engine"]["outcome"] == want,
              f"{where}: the outcome is {want} ({e['route']}, {e['submitted_to_engine']['outcome']})")
        ROWS.append((where, row))
    # offered and not taken: the ruling made an ordinary act, whatever its die says
    where = "P4, check yes, the ruling does not take the relief, a failure die"
    def unrelieving(self, request, args):
        result = BASE_RULING(self, request, args)
        result.pop("remove_condition", None)                        # the need is offered in the request and the ruling does not take it
        result["needs"] = [dict(kind="feature", name="fallen beam", what="The fallen wagon timber.", where="beside the traveler")]
        return result
    with patch.object(routes.BEAM, "a_ActRuling", unrelieving):
        row = same_game(where, dict(arm=True, steps=aimed, line=LINE, degree="failure"))
    e, decided = evaluate(row), done(row, "decide")
    check(decided and all(d["shown"] == "offered" and d["taken"] is False for d in decided) and row["rolls"],
          f"{where}: the relief was offered, not taken, and a die was drawn ({[(d['shown'], d['taken']) for d in decided]})")
    check(e["ruling_relief"] == "offered" and e["ruling_taken"] is False and e["submitted_to_engine"]["outcome"] == "other_action",
          f"{where}: the outcome is an ordinary act, not an attempt on the need ({e['submitted_to_engine']['outcome']})")
    ROWS.append((where, row))


def two_step_turn(where, order, degree, second=None):
    """One real line of two steps (plain help, then an act aimed at the holder, or `second`) with the check answering `order` in turn."""
    def answer(self, request, args):
        line = request.rpartition("Player typed: ")[2]
        self.asked_n = getattr(self, "asked_n", 0) + 1          # this stop's own count: each step's operation asks once
        return {"quote": line, "relieves": order[min(self.asked_n, 2) - 1]}

    def steps(game):
        who = controlled.state(game)["aid"]["who"]
        return [aid_step(game, line="I lift the timber."),
                second(game) if second else dict(kind="other", target=who, summary="splint his leg", method_source="I splint his leg.")]
    with patch.object(routes.BEAM, "a_ReliefCheck", answer):
        return same_game(where, dict(arm=True, steps=steps, line=TWO, degree=degree))


def two_checks():
    """(N1, N2) A turn with two checks: each check carries its own verdict, route, die and removal, and the table's turn row holds only
    what belongs to the whole turn."""
    spec = importlib.util.spec_from_file_location("relief_table", Path("docs/measure/62_trial/scripts/relief_table.py"))
    table = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(table)
    where = "a line of two steps, the first answered no and the second yes, a success die"
    row = two_step_turn(where, ("no", "yes"), "success")
    first, second = evaluate(row)["checks"]
    check(first["verdict"] == "no" and first["removed"] is False and second["verdict"] == "yes" and second["removed"] is True,
          f"{where}: only the check that was answered yes and rolled a success removed the need ({first['removed']}, {second['removed']})")
    check(first["ruling_relief"] is None and second["ruling_relief"] == "offered" and second["ruling_taken"] is True,
          f"{where}: each check's own ruling relief ({first['ruling_relief']}, {second['ruling_relief']})")
    ROWS.append((where, row))
    lines, _ = table.turn_rows(dict(arm="conditions", wording_id="x"), row)
    turn_row, one, two = lines
    check(turn_row[5] == "2 checks, see steps" and [turn_row[i] for i in (6, 7, 8, 9, 10)] == [""] * 5 and turn_row[11] == "+114",
          f"{where}: the turn's row names the number of checks and prints nothing a single step owns, only the coins ({turn_row[5:12]})")
    check([one[5], one[7], one[8], one[9], one[10]] == ["no", "", "unrelieved", "none", "no"],
          f"{where}: step 0 line is its own: no, nothing ruled, told unrelieved, no die, nothing removed ({one[5:12]})")
    check(two[5] == "yes" and two[7] == "offered, taken" and two[8] == "ruling_offered" and two[9] == "strong success" and two[10] == "yes",
          f"{where}: step 1 line is its own: yes, relief offered and taken, then the ruling, its die and the removal ({two[5:12]})")
    where = "a line of two steps, the first answered yes and the second no, a failure die"
    row = two_step_turn(where, ("yes", "no"), "failure")
    first, second = evaluate(row)["checks"]
    check(first["removed"] is False and second["removed"] is False and first["verdict"] == "yes" and second["verdict"] == "no",
          f"{where}: neither check removed the need ({first['removed']}, {second['removed']})")
    ROWS.append((where, row))
    lines, _ = table.turn_rows(dict(arm="conditions", wording_id="x"), row)
    turn_row, one, two = lines
    check(turn_row[5] == "2 checks, see steps" and [turn_row[i] for i in (6, 7, 8, 9, 10)] == [""] * 5 and turn_row[11] == "+0",
          f"{where}: the turn's row prints nothing a single step owns ({turn_row[5:12]})")
    check(one[5] == "yes" and one[7] == "" and one[8] == "default" and one[9] == "failure" and one[10] == "no"
          and two[5] == "no" and two[7] == "withheld" and two[8] == "ruling_withheld" and two[9] == "failure" and two[10] == "no",
          f"{where}: each step line carries its own verdict, ruling, route, die and removal ({one[5:11]}, {two[5:11]})")
    where = "a line of two steps, the first answered yes and removed the need, a success die"
    row = two_step_turn(where, ("yes", "no"), "success")
    checked = evaluate(row)["checks"]
    check(len(checked) == 1 and checked[0]["verdict"] == "yes" and checked[0]["removed"] is True,
          f"{where}: the second step had no need left to check, the one check removed it ({[(c['verdict'], c['removed']) for c in checked]})")
    ROWS.append((where, row))
    # (N6) one check in a line of two steps: the row is that check's own, never the other step's ruling or die
    lines, _ = table.turn_rows(dict(arm="conditions", wording_id="x"), row)
    cells = lines[0]
    check(len(lines) == 1 and cells[4] == "2: other, other; check at step 0" and cells[5] == "yes" and cells[7] == "" and cells[8] == "default"
          and cells[9] == checked[0]["die"] and cells[10] == "yes" and "withheld" not in cells,
          f"{where}: the row is the one check's own, with no ruling relief of the second step ({cells[4:11]})")
    where = "a line of two steps, the first answered no and the second an ordinary act that rolled a success"
    row = two_step_turn(where, ("no", "no"), "success", second=lambda game: dict(kind="other", summary="whistle a tune", method_source="I whistle a tune."))
    e = evaluate(row)
    check(len(e["checks"]) == 1 and e["checks"][0]["verdict"] == "no" and row["rolls"] and row["rolls"][-1]["degree"] != "failure",
          f"{where}: one check, a no, and a success die belongs to the other step ({[c['verdict'] for c in e['checks']]}, {[r['degree'] for r in row['rolls']]})")
    ROWS.append((where, row))
    lines, _ = table.turn_rows(dict(arm="conditions", wording_id="x"), row)
    cells = lines[0]
    check(len(lines) == 1 and cells[4].endswith("check at step 0") and cells[5] == "no" and cells[8] == "unrelieved" and cells[9] == "none"
          and cells[10] == "no", f"{where}: the row reads no, unrelieved, no die, not removed ({cells[4:11]})")


def two_operations():
    """(A1) A line read as two steps, each reaching the check: plain help answered yes (the default check, a failure die) then an act
    aimed at the holder answered no. Each step's check is shown with its own die; the turn's is the need step's; nothing without a yes."""
    where = "a line of two steps, the first answered yes and the second no"
    row = two_step_turn(where, ("yes", "no"), "failure")
    e = evaluate(row)
    first, second = e["checks"]
    check(len(e["checks"]) == 2 and first["operation_id"] != second["operation_id"] and first["stood"] and second["stood"],
          f"{where}: two checks, one per operation, both stood ({[(c['operation_id'], c['stood']) for c in e['checks']]})")
    check(first["verdict"] == "yes" and first["then"] == "default" and first["die"] == "failure" and first["step"] == 0
          and first["words"] == TWO and first["quote"] == TWO,
          f"{where}: the first check is its own: yes, then the default check, a failure die ({first})")
    check(second["verdict"] == "no" and second["then"] == "ruling_withheld" and second["ruling_taken"] is False and second["die"] == "failure" and second["removed"] is False and second["step"] == 1
          and second["words"] == TWO and second["relieves"] == "no", f"{where}: the second is its own: no, ruled with the relief withheld, its own die, nothing removed ({second})")
    check(e["relief"]["verdict"] == "yes" and e["relief"]["others"] == 1 and e["relief"]["operation_id"] == first["operation_id"],
          f"{where}: the turn's check is the need step's (yes), the other counted ({e['relief']['verdict']}, others {e['relief']['others']})")
    check(e["relief_without_yes"] == [] and e["route"] == "default_overcome", f"{where}: nothing ran without a yes ({e['relief_without_yes']})")
    ROWS.append((where, row))


def taken_up():
    """(A4) An attempt left waiting because the check could not be asked, then `I look around.`: the look's own row shows the take-up's
    check, die and removal, and the summary counts the wait and its take-up."""
    where = "an attempt left waiting, then a look that takes it up"
    row = same_game(where, case(verdict="down", later=dict(verdict="yes", line="I look around.")))
    e, look = evaluate(row), evaluate(row["later"])
    check(e["route"] == "waiting_check_not_asked" and e["relief"]["not_asked_why"] == "model_failed",
          f"{where}: the attempt was left waiting, the check could not be asked ({e['route']})")
    c = look["checks"][0] if look["checks"] else {}
    check(len(look["checks"]) == 1 and c["kind"] == "act:waiting" and c["stood"] and c["verdict"] == "yes" and c["words"] == LINE
          and c["die"] is not None and c["removed"] is True and look["relief"]["verdict"] == "yes",
          f"{where}: the look turn shows the take-up's check (yes, on the stored words), its die and the removal ({c})")
    run = dict(arm="conditions", wording_id="waited", issues=[], turns=[dict(row, phase="attempt", elapsed_seconds=1), dict(row["later"], phase="look", elapsed_seconds=1)])
    section = summarize([run])["relief_primary"]["conditions"]
    counted = {k: section[k] for k in ("left_waiting", "tried_again", "tried_again_answered", "tried_again_ruled", "removed_after_take_up")}
    check(section["attempts"] == 1 and counted == dict(left_waiting=1, tried_again=1, tried_again_answered=1, tried_again_ruled=1, removed_after_take_up=1)
          and "taken_up" not in section, f"{where}: the summary counts one left waiting, tried again, answered, ruled and removed ({counted})")
    check(look["submitted_to_engine"]["outcome"] == "settled" and look["submitted_to_engine"]["settled"],
          f"{where}: the look turn of a take-up that removed the need reads settled ({look['submitted_to_engine']['outcome']})")
    ROWS.append((where, row))
    # (N3) the check fails at the attempt and fails again at the look: a try was spent and nothing was answered, ruled or removed
    where = "an attempt left waiting, then a look whose check fails again"
    row = same_game(where, case(verdict="down", later=dict(verdict="down", line="I look around.")))
    look = evaluate(row["later"])
    c = look["checks"][0] if look["checks"] else {}
    check(len(look["checks"]) == 1 and c["kind"] == "act:waiting" and c["stood"] and c["verdict"] == "could_not_be_asked" and c["removed"] is False,
          f"{where}: the look turn's take-up check could not be asked again ({c.get('verdict')})")
    run = dict(arm="conditions", wording_id="waited_twice", issues=[], turns=[dict(row, phase="attempt", elapsed_seconds=1), dict(row["later"], phase="look", elapsed_seconds=1)])
    section = summarize([run])["relief_primary"]["conditions"]
    counted = {k: section[k] for k in ("left_waiting", "tried_again", "tried_again_answered", "tried_again_ruled", "removed_after_take_up")}
    check(counted == dict(left_waiting=1, tried_again=1, tried_again_answered=0, tried_again_ruled=0, removed_after_take_up=0),
          f"{where}: left waiting 1, tried again 1, none answered, ruled or removed ({counted})")
    ROWS.append((where, row))


def load_table():
    spec = importlib.util.spec_from_file_location("relief_table", Path("docs/measure/62_trial/scripts/relief_table.py"))
    table = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(table)
    return table


def only_run(arm, wid, row, **extra):
    turns = [dict(row, phase="attempt")] + ([dict(row["later"], phase="look")] if "later" in row else [])
    return dict(arm="conditions" if arm else "native", wording_id=wid, issues=[], turns=turns, **extra)


def native_ruled():
    """(F1) On the native arm a step the reader selected for the aid, ruled, reads an attempt by its die, as the branch head's report reads
    it; the two arms then pair on equal outcomes."""
    who = lambda game: controlled.state(game)["aid"]["who"]
    help_step = lambda game: [dict(kind="other", target=who(game), summary=routes.SUMMARY)]
    stretch = lambda game: [dict(kind="other", summary="stretch", method_source="I stretch my back")]
    # (c210) The wanted pairs are what the report at the branch head reads of these same native turns (run once on them).
    for where, steps, line, degree, want in (
            ("native, plain help that settles", help_step, "I help the merchant.", "success", ("native_settlement", "settled")),
            ("native, the selected step ruled, a failure die", lambda game: [aid_step(game)], LINE, "failure", ("fresh_open_ruling", "attempt_failure")),
            ("native, the selected step ruled, a success die", lambda game: [aid_step(game)], LINE, "success", ("fresh_open_ruling", "attempt_success")),
            ("native, a control line", stretch, "I stretch my back and look up the road.", "success", ("fresh_open_ruling", "other_action"))):
        row = same_game(where, dict(arm=False, steps=steps, line=line, degree=degree))
        e = evaluate(row)
        check((e["route"], e["submitted_to_engine"]["outcome"]) == want and e["ruling_relief"] is None,
              f"{where}: the route and outcome are {want}, and no relief to show on this arm ({e['route']}, {e['submitted_to_engine']['outcome']}, {e['ruling_relief']})")
        ROWS.append((where, row))
    # the two arms on one line: the native ruled failure pairs with the conditions arm's default check failure, and the timing line holds
    runs = []
    for wid, degree in (("lift_f", "failure"), ("lift_s", "success")):
        for arm in (False, True):
            runs.append(only_run(arm, wid, play(**case(arm=arm, degree=degree))))
    s = summarize(runs)
    pairs = [(p["wording_id"], p["native_outcome"], p["conditions_outcome"], p["matched"]) for p in s["pairs_primary"]]
    check(pairs == [("lift_f", "attempt_failure", "attempt_failure", True), ("lift_s", "attempt_success", "settled", False)],
          f"native against conditions: the failures pair, the success does not ({pairs})")
    check(s["matched_conditions_over_native_median"]["wall_seconds"] is not None and
          s["timing_primary"]["native"]["matched_primary"]["wall_seconds"]["available"] == 1,
          f"native against conditions: the matched pair gives a timing ratio ({s['matched_conditions_over_native_median']})")


def waits_two_steps():
    """(F2) An attempt left waiting is counted from its own checks: on a line of two steps where the other step was ruled, the wait and
    what came after it are counted as on a line of one step. (R1) The per-arm count over the checks of the attempt turns."""
    D2 = ["down", "down"]
    who = lambda game: controlled.state(game)["aid"]["who"]
    whistle = dict(kind="other", summary="whistle a tune", method_source="I whistle a tune.")
    splint = lambda game: dict(kind="other", target=who(game), summary="splint his leg", method_source="I splint his leg.")
    look = dict(verdict="yes", line="I look around.", answers=["yes"], degree="success")
    runs = []
    for where, steps, line, answers, degree in (
            ("a wait, the other step ruled", lambda game: [aid_step(game), whistle], "I lift the timber. I whistle a tune.", D2, "success"),
            ("the other step ruled, then a wait", lambda game: [whistle, aid_step(game)], "I whistle a tune. I lift the timber.", D2, "success"),
            ("a wait, then a second check that says yes", lambda game: [aid_step(game), splint(game)], TWO, D2 + ["yes"], "failure")):
        row = same_game(where, dict(arm=True, steps=steps, line=line, degree=degree, answers=answers, later=dict(look, answers=["yes"])))
        e = evaluate(row)
        check(any(c["then"] == "waiting" and c["stood"] for c in e["checks"]), f"{where}: one check was left waiting ({[(c['verdict'], c['then']) for c in e['checks']]})")
        section = summarize([only_run(True, "w", row)])["relief_primary"]["conditions"]
        counted = tuple(section[k] for k in ("left_waiting", "tried_again", "tried_again_answered", "tried_again_ruled", "removed_after_take_up"))
        check(counted == (1, 1, 1, 1, 1), f"{where}: left waiting, tried again, answered, ruled and removed are each 1 ({counted})")
        runs.append(only_run(True, where, row))
        ROWS.append((where, row))
    # (R1) a line whose first step was told unrelieved and whose other step was ruled: the turn's route says ruled, the check's own count says unrelieved
    where = "plain help told no, the other step ruled"
    row = same_game(where, dict(arm=True, steps=lambda game: [aid_step(game), whistle], line="I lift the timber. I whistle a tune.", answers=["no"]))
    ROWS.append((where, row))
    runs.append(only_run(True, where, row))
    mine = summarize(runs)["relief_primary"]["conditions"]
    check(mine["check_counts"] == {"could_not_be_asked, waiting": 3, "yes, ruling_offered": 1, "no, unrelieved": 1}
          and mine["route_counts"].get("fresh_open_ruling", 0) >= 1,
          f"per-arm counts over the checks: plain help told no in a ruled line is its own check count, whatever the route ({mine['check_counts']}, {mine['route_counts']})")
    check(sum(mine["check_counts"].values()) == 5 and mine["attempts"] == 4,
          "per-arm counts over the checks: counted per stood check of the attempt turns, not per turn")


def ruled_not_taken():
    """(F3) On the selected step a ruling that was shown the relief and did not take it still reads an attempt by its die (as the native
    arm's same behaviour does), and the ruling relief cell says it was not taken."""
    def unrelieving(self, request, args):
        result = BASE_RULING(self, request, args)
        result.pop("remove_condition", None)
        result["needs"] = [dict(kind="feature", name="fallen beam", what="The fallen wagon timber.", where="beside the traveler")]
        return result
    where = "the selected step ruled, the relief shown and not taken, a success die"
    with patch.object(routes.BEAM, "a_ActRuling", unrelieving):
        row = same_game(where, case(step=dict(method="unusual"), degree="success"))
    e, decided = evaluate(row), done(row, "decide")
    check(decided and all(d["shown"] == "road" and d["taken"] is False for d in decided),
          f"{where}: the relief came in on the road and the ruling did not take it ({[(d['shown'], d['taken']) for d in decided]})")
    lines, _ = load_table().turn_rows(dict(arm="conditions", wording_id="x"), row)
    cells = lines[0]
    check(e["submitted_to_engine"]["outcome"] == "attempt_success" and cells[7] == "offered, not taken" and cells[10] == "no",
          f"{where}: it reads attempt_success, ruling relief offered, not taken, the need not removed ({e['submitted_to_engine']['outcome']}, {cells[7]!r}, {cells[10]!r})")
    ROWS.append((where, row))


def table_cells():
    """(R2 to R6) Each cell of a row is its own check's, a ruling with no check is not shown, a taken-up act is marked, the cost of every
    check call is counted, and a step index that is not in the plan does not stop the table."""
    table = load_table()
    arm = dict(arm="conditions", wording_id="x")
    # (R2) one check in a line of one step: the die, the removal and the ruling relief are that check's, never another operation's
    where = "one check in one step, another operation's die, removal and ruling in the same turn"
    row = deepcopy(play(**case(degree="failure")))
    cond = ((row["before"].get("aid") or {}).get("condition") or {}).get("id")
    row["rolls"].append(dict(odds=.5, degree="success", die=1, operation_id="zz"))
    row["after"]["aid"]["condition"]["removed"] = dict(kind="attempt", actor=row["before"]["actor"], operation="zz")
    row["decisions"].append(dict(site="decide", road_holder=None, condition="", shown="offered", shown_condition=cond, taken=True, fresh=True,
                                 refused=False, result="success", operation_id="zz"))
    cells = table.turn_rows(arm, row)[0][0]
    check(len(evaluate(row)["checks"]) == 1 and cells[9] == "failure" and cells[10] == "no" and cells[7] == "" and cells[8] == "default_overcome",
          f"{where}: the die, the removal and the ruling relief are the check's own, the route is the turn's ({cells[7:11]})")
    # (R3) a ruling made with no check in its operation was not withheld from, it was not shown anything
    who = lambda game: controlled.state(game)["aid"]["who"]
    where = "a control line on the conditions arm, ruled with no check"
    row = same_game(where, dict(arm=True, steps=lambda game: [dict(kind="other", summary="stretch", method_source="I stretch my back")],
                                line="I stretch my back and look up the road."))
    e = evaluate(row)
    cells = table.turn_rows(arm, row)[0][0]
    check(not e["checks"] and e["ruling_relief"] == "not_shown" and cells[5] == "not asked" and cells[7] == "not shown",
          f"{where}: the ruling relief reads not_shown, the cell says not shown ({e['ruling_relief']}, {cells[5]!r}, {cells[7]!r})")
    ROWS.append((where, row))
    # (R4, R5) a wait taken up at a look: its row says the check is a taken-up act's; and every check call of a turn is counted apart
    where = "a wait taken up at a look"
    row = same_game(where, case(verdict="down", later=dict(verdict="yes", line="I look around.")))
    cells = table.turn_rows(arm, dict(row["later"], phase="look"))[0][0]
    check(cells[4].endswith("; check at a taken-up act") and cells[4].startswith("1: look"),
          f"{where}: the plan cell says the check belongs to a taken-up act, on a one-step line ({cells[4]!r})")
    ROWS.append((where, row))
    where = "a line of two checks"
    row = two_step_turn(where, ("yes", "no"), "failure")
    e = evaluate(row)
    sec = [c["seconds"] for c in relief_calls(row)]
    check(len(e["checks"]) == 2 and abs(e["relief_all_seconds"] - sum(sec)) < 1e-9 and e["relief"]["seconds"] < e["relief_all_seconds"],
          f"{where}: the need step's check seconds and the seconds of every check call are two numbers ({e['relief']['seconds']}, {e['relief_all_seconds']})")
    section = summarize([only_run(True, "w", row)])["relief_primary"]["conditions"]
    check(section["all_checks_seconds"]["median"] == e["relief_all_seconds"] and section["check_seconds"]["median"] == e["relief"]["seconds"]
          and section["all_checks_share_of_wall"]["available"] == 1,
          f"{where}: the per-arm counts keep both ({section['all_checks_seconds']['median']}, {section['check_seconds']['median']})")
    # (R6) a check whose step is not in the plan prints the step number without a kind
    mixed = deepcopy(row)
    mixed["deeds"] = [dict(fate="committed", operations=[])] + mixed["deeds"]
    lines, _ = table.turn_rows(arm, mixed)
    check(len(lines) == 3 and lines[2][4].strip() == "step 2" and lines[1][4].strip() == "step 1 (other)",
          f"{where}: a step number past the plan prints as a number alone ({[l[4] for l in lines]})")


def trial_config():
    """(B7) The config conditions of require_trial_config, each with its own message, and verify_prepared checks the pin first."""
    import config
    from tools import relief_game_check as tool
    manifest = dict(disabled_switches=["SHARED_CONSEQUENCES"])
    switches, sampling = "Unexpected active trial switches", "Trial requires the pin's default sampling and thinking settings"
    check(live.require_trial_config(manifest) is None, "config: the trial's own settings pass")
    for name, value, said in (("AUDIT_ENABLED", False, switches), ("DECLARATION_READING", True, switches), ("SUPPORT_READING", True, switches),
                              ("SHARED_CONSEQUENCES", True, switches), ("SAMPLING_ARM", "x", sampling), ("THINK_TASKS", {"relief_check"}, sampling),
                              ("THINK", True, sampling), ("TEMP_ADD", 0.3, sampling), ("REPEAT_ADD", 0.2, sampling)):
        with patch.object(config, name, value):
            try:
                live.require_trial_config(manifest)
                got = None
            except ValueError as exc:
                got = str(exc)
        check(got == said, f"config: {name} changed is refused with '{said}' ({got!r})")
    # a folder wrong in both is refused for the pin, which comes first
    with patch.object(live, "manifest_inputs", lambda m: (None, None, Path("x"))), patch.object(live, "pin", lambda inputs: "now"), \
            patch.object(config, "THINK", True):
        try:
            tool.verify_prepared(dict(version=1, setup="controlled", pin="then", disabled_switches=[]))
            got = None
        except ValueError as exc:
            got = str(exc)
    check(got == "Prepared game, source code, measurement protocol or data changed", f"verify_prepared: the pin is checked before the config ({got!r})")


@contextmanager
def watching(replacement):
    """A stop where road_relief.allowed is `replacement` and the tool's wrappers are laid over it; the wrappers come off first."""
    with routes.stop(True) as (game, stub, shown), patch.object(road_relief, "allowed", replacement), ExitStack() as stack:
        ws = game.scene
        trace = live.Trace(backend.source())
        trace.observe(stack, ws)
        trace.turn = dict(calls=[], rolls=[], decisions=[], routes=[], reads=[], gateway_attempts=[])
        yield ws, trace


def exceptions():
    """The wrapper lets every exception through untouched, the game's signals included."""
    from engine import asked
    option = dict(id="attempt_aid", condition="need:x", need="n", holder="h", stop="s", helped=False)
    for what, exc in (("an interrupt", routes.Parted("a harness stop")), ("the restart signal", asked.NeedAnswer.__new__(asked.NeedAnswer)),
                      ("a fault", RuntimeError("a fault"))):
        def boom(*a, **k):
            raise exc
        with watching(boom) as (ws, trace):
            caught = None
            try:
                road_relief.allowed(ws, ws.acting, option, LINE)
            except BaseException as e:      # noqa: BLE001  (the point is what comes out)
                caught = e
            rows = sites(trace.turn, "relief")
        check(caught is exc and len(rows) == 1 and rows[0].get("exception") == type(exc).__name__ and "result" not in rows[0],
              f"{what} passes through the wrapper as the very object raised, recorded by its class ({caught!r}, {rows})")
    # arguments and return value are untouched; an option with no condition is "not offered"
    seen = []

    def spy(*a, **k):
        seen.append((a, k))
        return {"yes": True}.get(a[3])
    with watching(spy) as (ws, trace):
        out = road_relief.allowed(ws, ws.acting, dict(id="attempt_aid", condition="", need="n", holder="h"), LINE)
        none = road_relief.allowed(ws, ws.acting, None, LINE)
        yes = road_relief.allowed(ws, ws.acting, option, "yes")
        held = trace.turn
        trace.turn = None                                   # no measured turn open: nothing is recorded, the call passes through
        after = road_relief.allowed(ws, ws.acting, option, "yes")
        rows = sites(held, "relief")
    check(out is None and none is None and yes is True and after is True and len(seen) == 4 and seen[0][0][3] == LINE and seen[0][1] == {},
          f"same arguments, same return, with and without a measured turn ({out}, {none}, {yes}, {after})")
    check([r["result"] for r in rows] == ["not_offered", "not_offered", "yes"] and len(rows) == 3,
          f"an option with no condition is not_offered; a call outside a measured turn records nothing ({[r['result'] for r in rows]})")


def table_script():
    """The table script reads the rows the cases made: a row per typed turn that has something to show, a line per check under a turn
    with two, the game's verdict (not the model's), retries as retries, controls marked, a run with no attempt listed; it scores nothing."""
    spec = importlib.util.spec_from_file_location("relief_table", Path("docs/measure/62_trial/scripts/relief_table.py"))
    table = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(table)
    runs, expected = [], 0
    for i, (where, row) in enumerate(ROWS):
        arm = "native" if "native" in where else "conditions"
        turns = [dict(row, phase="attempt", elapsed_seconds=row["elapsed_seconds"])]
        if "later" in row:
            turns.append(dict(row["later"], phase="look", elapsed_seconds=row["later"]["elapsed_seconds"]))
        expected += len(turns)
        runs.append(dict(arm=arm, wording_id=f"case_{i}", turns=turns, issues=[],
                         **({"group": "unqualified_help"} if where.startswith("plain help") else {})))
    plain = next(row for where, row in ROWS if where == "plain help, yes, failure die")
    runs.append(dict(arm="conditions", wording_id="retried", issues=[], turns=[dict(plain, phase="attempt", elapsed_seconds=1),
                                                                               dict(plain, phase="retry", elapsed_seconds=1)]))
    # (N5) a control run whose default roll sits beside a no: the table's count leaves controls out, as the report's does
    faulty = deepcopy(plain)
    for d in faulty["decisions"]:
        if d["site"] == "relief":
            d["result"] = "no"
    check(evaluate(faulty)["relief_without_yes"], "table: the control's turn does hold a default roll beside a no (the fixture of the count)")
    runs.append(dict(arm="conditions", wording_id="a_control", control=True, issues=[], turns=[dict(faulty, phase="attempt", elapsed_seconds=1)]))
    runs.append(dict(arm="native", wording_id="stopped_early", issues=["opening: lost the attached game model"],
                     turns=[dict(plain, phase="opening", receipt=None, elapsed_seconds=1)]))
    runs.append(dict(arm="native", wording_id="no_receipt", issues=["attempt: the game stopped"],
                     turns=[dict(plain, phase="opening", elapsed_seconds=1), dict(plain, phase="attempt", receipt=None, elapsed_seconds=1)]))
    expected += 3
    for where, row in ROWS:
        if len(evaluate(row)["checks"]) > 1:
            expected += len(evaluate(row)["checks"])                           # a line under the row for each of its checks
    out = Path(tempfile.mkdtemp(prefix="c210_table_"))
    try:
        live.write_json(out / "runs.json", runs)
        live.write_json(out / "report.json", summarize(runs, measured_on=None, source="unverified"))
        text = table.render(out)
        lines = text.splitlines()
        body = [l for l in lines if l.startswith("| ") and not l.startswith("| arm") and not l.startswith("| ---")]
        check(len(body) == expected, f"table: a row per typed turn with something to show, a line per check of a two-check turn ({len(body)} of {expected})")
        check(all(len(l.split("|")) >= 14 for l in body), "table: every row has all its columns")
        check("told_unrelieved" in text and "default_overcome" in text and "waiting_check_not_asked" in text, "table: the routes are named in it")
        check("| retry |" in text and text.count("| retried |") == 2, "table: a retry is a retry row, not a second attempt of the wording")
        check("| look |" in text, "table: a look that took up a wait is a row, where the take-up happened")
        check("| control |" in text and "a_control" in text, "table: a control run is marked")
        check("Runs with no attempt turn" in text and "stopped_early (native)" in text and "lost the attached game model" in text,
              "table: a run with no attempt turn is listed with its reason, not dropped")
        check("not asked: model failed (" in text and "not asked: the turn's budget was spent" in text and "(rejected answer: relieves perhaps" in text,
              "table: the three reasons a check could not be asked are shown, a rejected answer as rejected")
        check("no (model said yes)" in text and "yes (model said" not in text and "| no (model said no)" not in text,
              "table: the cell is the game's verdict, the model's own answer only where it differs")
        check("| offered, taken |" in text and "| withheld |" in text, "table: the ruling's relief has a cell (offered and taken, withheld)")
        check("coins (net)" in text and "+103" in text and "| +0 |" in text, "table: coins are the net change, signed")
        check("step 0 (other)" in text and "step 1 (other)" in text, "table: a turn with two checks has a line for each, the step named")
        check("Typed turns with a default roll" in text and ": 0 (report count" in text,
              "table: the without-a-yes count has its own line and leaves control runs out, as the report's does")
        check("2 checks, see steps" in text, "table: a turn with more than one check names the number of checks in its own row")
        check("no_receipt (native): the attempt turn has no receipt" in text and "no attempt turn; phases run: opening, attempt" not in text
              and "stopped_early (native): no attempt turn" in text, "table: an attempt turn with no receipt is said to have none")
        check("Per arm" in text and "verdicts" in text and "left waiting" in text, "table: the per-arm counts follow the rows")
        check("`attempt_<degree>` on a selected step means the step was ruled and rolled; whether the ruling took the relief is in the ruling relief cell."
              in text and text.index("attempt_<degree>") > text.rindex("\n| ") and text.index("attempt_<degree>") < text.index("Per arm"),
              "table: one legend line under the rows says what attempt_<degree> on a selected step means")
        check("stood checks of attempt turns (verdict, what followed)" in text and '"could_not_be_asked, waiting": ' in text
              and "every relief check call" in text, "table: the per-arm line over the checks, and the seconds of every check call, are printed")
        printed = io.StringIO()
        with redirect_stdout(printed):
            table.main([str(out)])
        check(printed.getvalue().strip() == text.strip(), "table: main prints what render returns")
        print(text)
        # and on the trimmed real R1 record, which has no check in it: it prints, saying "not recorded"
        import gzip
        with gzip.open(Path(__file__).parent / "fixtures" / "road_rescue_r1d_turns.json.gz", "rt", encoding="utf-8") as stream:
            old = json.load(stream)
        (out / "old").mkdir()
        live.write_json(out / "old" / "runs.json", old["runs"])
        live.write_json(out / "old" / "report.json", summarize(old["runs"], measured_on=None, source="unverified"))
        said = table.render(out / "old")
        check(said.count("not recorded") >= 14 and said.count("\n| ") >= 7 and "p5_wait" in said,
              "table: the trimmed R1 record (no relief rows) prints one row per attempt, the check not recorded")
        check("offered, removal proposed" in said and "offered, taken" not in said and "offered, not taken" not in said,
              "table: on a record that did not say what the ruling was shown, 'taken' is a proposed removal, not a removal")
        check("expected 0" not in said and ": not recorded (report count per arm: " in said,
              "table: an old record's without-a-yes count reads 'not recorded', not 0")
    finally:
        import shutil
        shutil.rmtree(out, ignore_errors=True)


def main():
    controlled.verify_profile()
    controlled.prepare()
    for name, fn in (("plain help", plain_help), ("cannot be asked", cannot_be_asked), ("rulings", rulings), ("ruled aimed", ruled_aimed),
                     ("split line", split_line), ("two checks", two_checks), ("two operations", two_operations), ("taken up", taken_up), ("native arm", native_arm),
                     ("native ruled", native_ruled), ("waits in two steps", waits_two_steps), ("ruled, not taken", ruled_not_taken),
                     ("table cells", table_cells), ("config", trial_config), ("exceptions", exceptions), ("table", table_script)):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")
    print("FAIL" if routes.FAILS else "PASS", len(routes.FAILS), "failed" if routes.FAILS else "")
    sys.exit(1 if routes.FAILS else 0)


if __name__ == "__main__":
    main()
