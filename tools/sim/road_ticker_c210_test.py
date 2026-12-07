"""The road's lines in the ticker state the need's status and never the die (c210, trial 62 step S3c; the owner's D5).

An attempt that removed a road need puts `Resolved the earlier need: “<need>”` in the ticker; every other attempt on it, a plain one
the relief check did not count included, puts `The need remains: “<need>”`. Each exactly once for the attempt that stood, a re-run
operation included, for the beam and for the axle: plain help on P1 and P2, a ruled attempt with relief on P3, P4 and P5, and a
waiting act taken up and ruled. The turn's ticker is pinned as an exact list (a success: the payout's line, then the status line;
anything else: the status line alone; a check that could not be asked: nothing), the status line is a ledger line and comes before
the passage, and no page line of a road path holds a degree word, the check's name, "Attempt:" or a number. The native arm's ticker
is as it was. The need_check row keeps its check and degree: the die stays on record for the tools.

Run: python tools/sim/road_ticker_c210_test.py"""
import re
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_relief_plain_c210_test as plain  # noqa: E402
from tools.sim import road_relief_waiting_c210_test as waiting  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from tools.sim import road_default_told_c210_test as told  # noqa: E402
from engine import asked as asking, road_rescue, roads  # noqa: E402

routes = plain.routes
check, MODE = routes.check, routes.MODE
RESOLVED, REMAINS = "Resolved the earlier need", "The need remains"
PAID = "You're paid for your trouble, and word of your help gets around."
DEFAULT = roads.R["aid_weights"]["need"]["default_overcome"]["check"]
RULED = "strength"                              # the stub ruling's own check (road_rescue_c210_test RescueModel)
DIE_WORDS = re.compile(rf"\b(success|failure|partial|strong|{DEFAULT}|{RULED})\b|Attempt:|\d", re.I)


def status(need, relieved):
    return f"{RESOLVED if relieved else REMAINS}: “{need}”"


def road_lines(turn):
    """Every page line that reads as a road need's status line, for any need, of any kind."""
    return [x for x in turn["page"] if RESOLVED in x["text"] or REMAINS in x["text"]]


def ticker(turn):
    return [x["text"] for x in turn["page"] if x["kind"] == "ledger"]


def die_shown(turn):
    return [x["text"] for x in turn["page"] if DIE_WORDS.search(x["text"])]


def page(where, turn, need, relieved):
    """`relieved` True or False: the status line for `need` exactly once, a ledger line, before the passage, and the ticker exactly
    the payout's line (on a relief) and the status line; None: no status line and an empty ticker. No note, and never a die word,
    the check's name, "Attempt:" or a number on the page."""
    want = [] if relieved is None else [status(need, relieved)]
    lines = road_lines(turn)
    check([x["text"] for x in lines] == want, f"{where}: the page's status lines are {want} ({[x['text'] for x in lines]})")
    check(all(x["kind"] == "ledger" for x in lines), f"{where}: the status line is in the ticker, a ledger line "
                                                      f"({[x['kind'] for x in lines]})")
    expected = ([PAID] if relieved else []) + want
    check(ticker(turn) == expected, f"{where}: the ticker is exactly {expected} ({ticker(turn)})")
    notes = [x["text"] for x in turn["page"] if x["kind"] == "note"]
    check(not notes, f"{where}: no note on the page ({notes})")
    check(not die_shown(turn), f"{where}: no page line names a degree, the check, 'Attempt:' or a number ({die_shown(turn)})")
    kinds = [x["kind"] for x in turn["page"]]
    if want and "narrate" in kinds:
        at = turn["page"].index(lines[0]) if lines else -1
        check(0 <= at < len(kinds) - 1 - kinds[::-1].index("narrate"),
              f"{where}: the status line comes before the passage ({list(zip(kinds, [x['text'] for x in turn['page']]))})")


def in_place(where, turn, need):
    """A success keeps today's order: the payout's line, the companion's remark, the status line, then the passage."""
    texts = [x["text"] for x in turn["page"]]
    kinds = [x["kind"] for x in turn["page"]]
    line = status(need, True)
    at = texts.index(line) if line in texts else -1
    said = [i for i, k in enumerate(kinds) if k == "dialogue"]
    told_at = [i for i, k in enumerate(kinds) if k == "narrate"]
    check(PAID in texts and said and told_at and texts.index(PAID) < said[0] < at < told_at[-1],
          f"{where}: payout, remark, status line, passage, in that order ({list(zip(kinds, texts))})")


def degree_of(turn):
    """The one degree every draw of the turn gave (a re-run draws again on the same fixed die), or ''."""
    seen = {r["degree"] for r in turn["rolls"]}
    return seen.pop() if len(seen) == 1 else ""


def row_kept(where, turn, degree):
    rows = plain.need_checks(turn)
    kept = [(r.get("check"), r.get("degree")) for r in rows]
    check(kept == [(DEFAULT, degree)], f"{where}: the need_check row keeps check {DEFAULT!r} and degree {degree!r} ({kept})")


def need_of(on_axle):
    return axle.NEED if on_axle else controlled.NEED


def line_of(on_axle):
    return axle.METHOD if on_axle else controlled.METHOD


# ---------------------------------------------------------------- a plain attempt answered yes, both routes, both needs

def plain_yes():
    cases = [(on_axle, route, degree) for on_axle in (False, True) for route in ("P1", "P2")
             for degree in ("success", "partial", "failure")]
    cases += [(on_axle, "P1", "strong success") for on_axle in (False, True)]
    for on_axle, route, degree in cases:
        at = f"{'axle ' if on_axle else ''}{route} plain yes, {degree} die"
        with told.die(degree):
            turn = plain.attempt(True, route, "yes", degree=told.fixture_die(degree), axle_stop=on_axle)
        rolled = degree_of(turn)
        check(rolled == degree, f"{at}: the die gave {degree!r} ({rolled!r})")
        relieved = degree in ("success", "strong success")
        check(bool(turn["after"]["aid"].get("helped")) == relieved, f"{at}: the need {'relieved' if relieved else 'left'}")
        page(at, turn, need_of(on_axle), relieved)
        row_kept(at, turn, degree)
        if relieved:
            in_place(at, turn, need_of(on_axle))
        PRINTED.setdefault(f"plain yes, {degree}", ticker(turn))


# ---------------------------------------------------------------- a ruled attempt on the need, relief offered and taken

def ruled():
    cases = [(on_axle, "P3", degree) for on_axle in (False, True) for degree in ("success", "partial", "failure")]
    cases += [(on_axle, route, degree) for on_axle in (False, True) for route in ("P4", "P5") for degree in ("success", "failure")]
    for on_axle, route, degree in cases:
        at = f"{'axle ' if on_axle else ''}{route} ruled with relief, {degree} die"
        with told.die(degree):
            turn = routes.attempt(True, route, line_of(on_axle), "yes", degree=told.fixture_die(degree), axle_stop=on_axle)
        rolled = degree_of(turn)
        rulings = routes.asked(turn, "ActRuling")
        check(rolled == degree and len(rulings) == 1 and routes.REACHABLE in rulings[0]["user"],
              f"{at}: ruled with relief offered, the die gave {degree!r} ({rolled!r}, {turn['tasks']})")
        relieved = degree == "success"
        check(bool(turn["after"]["aid"].get("helped")) == relieved, f"{at}: the need {'relieved' if relieved else 'left'}")
        page(at, turn, need_of(on_axle), relieved)
        if relieved and route == "P3":
            in_place(at, turn, need_of(on_axle))
            # (c210) a ruled success runs its operation again after the calls asked outside it: the page keeps one status line
            check(len(turn["rolls"]) > 1 and len(road_lines(turn)) == 1,
                  f"{at}, its operation run again: drawn {len(turn['rolls'])} times, the status line shown once")
        PRINTED.setdefault(f"ruled {route}, {degree}", ticker(turn))


# ---------------------------------------------------------------- a waiting act taken up at the next input and ruled with relief

def taken_up():
    """An act left waiting, by a check that could not be asked or by a ruling that could not be made, is taken up by the next input
    (a Look), ruled with relief and rolled: the turn that waits shows no status line, the turn that takes it up shows one."""
    cases = [(on_axle, "P3", way, degree) for on_axle in (False, True) for way in ("check down", "ruling down")
             for degree in ("success", "failure")]
    cases += [(False, "P4", way, degree) for way in ("check down", "ruling down") for degree in ("success", "failure")]
    for on_axle, route, way, degree in cases:
        at = f"{'axle ' if on_axle else ''}{route} left waiting ({way}), taken up with a {degree} die"
        with routes.stop(True, on_axle) as (game, stub, shown):
            if way == "check down":
                MODE.update(verdict="down")
                try:
                    first = routes.one(game, stub, shown, route, line_of(on_axle))
                finally:
                    MODE.update(verdict="yes", ruling="offered")
            else:
                first = waiting.leave_waiting(game, stub, shown, route, line_of(on_axle))
            later = waiting.look(game, stub, shown, degree)
        check(len(first["waiting"]) == 1 and not first["rolls"], f"{at}: the first turn leaves it waiting, no die")
        page(f"{at}, the turn it waits", first, need_of(on_axle), None)
        rulings = routes.asked(later, "ActRuling")
        relieved = degree == "success"
        check(not later["waiting"] and len(rulings) == 1 and routes.REACHABLE in rulings[0]["user"] and later["rolls"]
              and bool(later["after"]["aid"].get("helped")) == relieved,
              f"{at}: taken up, ruled with relief, rolled, the need {'relieved' if relieved else 'left'} ({later['tasks']})")
        page(f"{at}, the turn it is taken up", later, need_of(on_axle), relieved)
        PRINTED.setdefault(f"taken up, {degree}", ticker(later))


# ---------------------------------------------------------------- a plain attempt answered no, and a check not asked

def refused():
    for on_axle in (False, True):
        for route in ("P1", "P2"):
            at = f"{'axle ' if on_axle else ''}{route} plain, answered no"
            turn = plain.attempt(True, route, "no", axle_stop=on_axle)
            check(not turn["rolls"] and not plain.need_checks(turn) and not turn["after"]["aid"].get("helped"),
                  f"{at}: no die, no need_check row, nothing helped")
            page(at, turn, need_of(on_axle), False)
            check("narrate" in [x["kind"] for x in turn["page"]], f"{at}: the refusal's passage is on the page")
            PRINTED.setdefault("plain no", ticker(turn))


def not_asked():
    for route in ("P1", "P2"):
        at = f"{route} plain, the check could not be asked"
        turn = plain.attempt(True, route, "down")
        check(len(turn["waiting"]) == 1 and not turn["rolls"], f"{at}: the act waits, no die ({turn['waiting']})")
        page(at, turn, controlled.NEED, None)
    at = "P3 ruled, the check could not be asked"
    turn = routes.attempt(True, "P3", controlled.METHOD, "down")
    check(len(turn["waiting"]) == 1 and not turn["rolls"], f"{at}: the act waits, no die")
    page(at, turn, controlled.NEED, None)


# ---------------------------------------------------------------- the attempt that stood is given back once and run again

def given_back():
    """A call asked outside the operation after the attempt returned stands it down; it runs again and that run stands. The page
    holds the status line once, for the run that stood."""
    for verdict, degree, target in (("yes", "strong success", "default_attempt"), ("yes", "failure", "default_attempt"),
                                    ("no", "", "unrelieved")):
        for route in ("P1", "P2"):
            at = f"{route} {verdict}{', ' + degree + ' die' if degree else ''}, given back after {target} returned"
            real, ran = getattr(road_rescue, target), []

            def after(ws, actor_id, option, text, _real=real, _ran=ran):
                out = _real(ws, actor_id, option, text)
                _ran.append(1)
                asking.call("test_outside", "after the attempt", lambda: "served", outside=True)
                return out
            with told.die(degree or "failure"), patch.object(road_rescue, target, after):
                turn = plain.attempt(True, route, verdict, degree=told.fixture_die(degree or "failure"))
            check(len(ran) == 2, f"{at}: the attempt ran twice, the first given back ({len(ran)})")
            page(at, turn, controlled.NEED, degree == "strong success")


# ---------------------------------------------------------------- the native arm: its ticker as it was

NATIVE = {"plain help": [PAID], "P3 success": [], "P3 failure": ["Attempt: failure"]}   # the ticker before this step


def native():
    with routes.stop(False) as (game, stub, shown):
        turns = {"plain help": plain.one(game, stub, shown, "P1", plain.help_line(game))}
    for degree in ("success", "failure"):
        turns[f"P3 {degree}"] = routes.attempt(False, "P3", controlled.METHOD, "yes", degree=degree)
    for name, turn in turns.items():
        check(ticker(turn) == NATIVE[name] and not road_lines(turn), f"native {name}: the ticker is as it was ({ticker(turn)})")
    with routes.stop(False, True) as (game, stub, shown):
        turn = plain.one(game, stub, shown, "P1", plain.help_line(game))
    check(not road_lines(turn) and ticker(turn) == [PAID], f"native axle plain help: the ticker is as it was ({turn['page']})")


PRINTED = {}


def main():
    controlled.verify_profile()
    role = axle.AxleModel.role
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    try:
        for name, fn in (("plain yes", plain_yes), ("ruled", ruled), ("taken up", taken_up), ("refused", refused),
                         ("not asked", not_asked), ("given back", given_back), ("native", native)):
            try:
                fn()
            except Exception as e:
                import traceback
                traceback.print_exc()
                check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")
    finally:
        axle.AxleModel.role = role
        MODE.update(verdict="yes", ruling="offered")
    for name, line in PRINTED.items():
        print(f"    TICKER, {name}: {line}")
    print("FAIL" if routes.FAILS else "PASS", len(routes.FAILS), "failed" if routes.FAILS else "")
    sys.exit(1 if routes.FAILS else 0)


if __name__ == "__main__":
    main()
