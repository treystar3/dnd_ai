"""The stop's default check tells its result to the narrator (c210, trial 62 step S3b; the owner's D5).

A plain attempt answered yes rolls the stop's default check; its success, its partial and its failure are each told to the narrator
once, in the words a ruled attempt on the need uses (engine/act.py resolve, the road branch): the method as the player typed it, the
degree and the need's status. A strong success is told as a success, as a ruling tells it when nothing real enables it. No second
die is drawn. The passage is queued by the step's operation and asked after it commits, in an operation of its own; an attempt given
back takes its passage with it. The ruled path's own telling, and its Acted event, are unchanged.

Run: python tools/sim/road_default_told_c210_test.py"""
from contextlib import contextmanager
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_relief_plain_c210_test as plain  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
from engine import act, act_outcome, asked as asking, checks, operation, road_rescue  # noqa: E402
from engine.domain_events import Acted  # noqa: E402
from scenes.world import WorldScene  # noqa: E402

routes = plain.routes
check, asked, MODE, SUMMARY = routes.check, routes.asked, routes.MODE, routes.SUMMARY
HEAD = "METHOD ATTEMPTED (the player's words): "
RELIEVED, REMAINS = "The attempt relieved the need.", "The attempt did not relieve the need."
PAID = "has pressed "                         # the payout's own row (scenes/road_actions.py road_outcome)
# Test dice: each a die value the real checks.roll turns into this degree at the stop's odds, or None for the fixture's own die.
DICE = {"strong success": None, "success": 40, "partial": 70, "failure": None}


def event_of(request):
    """The GAME EVENT block of a narrator request, or ""."""
    return request.partition("GAME EVENT: ")[2].partition("\nRECENT NARRATION")[0] if "GAME EVENT: " in request else ""


def told_as(degree):
    """The degree a default check is told as: a strong success is told as a success, as a ruling tells one nothing enables."""
    return "success" if degree == "strong success" else degree


def expected(line, degree, cost=""):
    status = RELIEVED if degree in ("success", "strong success") else REMAINS
    return f"{HEAD}{line}\nOUTCOME OF THIS ATTEMPT: {degree}. {status}{cost}"


class _Fixed:
    def __init__(self, value):
        self.value = value

    def randint(self, a, b):
        return self.value


@contextmanager
def die(degree):
    """The real die, given the value that yields `degree`; the fixture's own die when DICE has none."""
    value = DICE[degree]
    if value is None:
        yield
        return
    real = checks.roll
    with patch.object(checks, "roll", lambda odds, rng=None, c=None: real(odds, _Fixed(value), c)):
        yield


def fixture_die(degree):
    """controlled.play's fixed die: 'success' gives the strong success, 'failure' the failure; a forced die runs under either."""
    return "failure" if degree == "failure" else "success"


def traced(fn):
    """Run fn with each attempt's start, each die, each telling and each Acted notice noted (with the operation open at the time), and
    each narrator request with the kind of the operation it was asked in. An operation keeps its id across the attempts it is re-run
    for, so the attempt that stood is the last run of the step's operation: its draws and tellings are those after its last start."""
    events, asks, notices = [], [], []
    real_roll, real_tell, real_begin, real_notice = checks.roll, act_outcome.tell, asking.begin, WorldScene.notice

    def begin(*a, **k):
        events.append(("begin",))
        return real_begin(*a, **k)

    def roll(*a, **k):
        result = real_roll(*a, **k)
        op = operation.current()
        events.append(("draw", op.id if op else None, result))
        return result

    def tell(ws, event):
        op = operation.current()
        events.append(("tell", op.id if op else None, op.kind if op else None, str(event)))
        return real_tell(ws, event)

    def notice(self, event, *people):
        if isinstance(event, Acted) and event.what in (RELIEVED, REMAINS):
            notices.append(dict(what=event.what, degree=event.degree, heat=event.heat))
        return real_notice(self, event, *people)
    real_chat = routes.BEAM.chat, routes.AXLE.chat

    def chat_of(real):
        def chat(self, **kwargs):
            if kwargs["format"].get("title") == "Narration":
                op = operation.current()
                asks.append((op.kind if op else None, kwargs["messages"][-1]["content"]))
            return real(self, **kwargs)
        return chat
    with (patch.object(checks, "roll", roll), patch.object(act_outcome, "tell", tell), patch.object(asking, "begin", begin),
          patch.object(WorldScene, "notice", notice),
          patch.object(routes.BEAM, "chat", chat_of(real_chat[0])), patch.object(routes.AXLE, "chat", chat_of(real_chat[1]))):
        turn = fn()
    stood = {op["id"] for op in (turn["receipt"] or {}).get("operations", []) if op["kind"].startswith("action:") and op["stood"]}
    mine = [i for i, e in enumerate(events) if e[0] != "begin" and e[1] in stood]
    start = max((i for i, e in enumerate(events[:mine[-1]]) if e[0] == "begin"), default=-1) if mine else len(events)
    last = [e for e in events[start + 1:] if e[0] != "begin" and e[1] in stood]
    draws = [e[1:] for e in events if e[0] == "draw"]
    tells = [e[1:] for e in events if e[0] == "tell"]
    turn.update(draws=draws, stood_draws=[e[1:] for e in last if e[0] == "draw"], tells=tells,
                stood_tells=[e[1:] for e in last if e[0] == "tell"], asks=asks, notices=notices)
    return turn


def told_requests(turn):
    return [(kind, r) for kind, r in turn["asks"] if HEAD in r]


def settled(turn, narrated):
    try:
        controlled.verify_settlement(turn, True, narrated=narrated)
        return ""
    except (AssertionError, KeyError, ValueError) as e:
        return repr(e)[:160]


def left(turn):
    aid = turn["after"]["aid"]
    return (routes.committed(turn) and routes.unchanged(turn) and not aid.get("helped") and not aid["condition"].get("removed")
            and not [r for _, r in turn["asks"] if PAID in r])


# ---------------------------------------------------------------- the default check's outcome, told once

def default_told():
    cases = [(on_axle, route, degree) for on_axle in (False, True) for route in ("P1", "P2")
             for degree in ("strong success", "success", "failure")]
    cases += [(False, route, "partial") for route in ("P1", "P2")]
    for on_axle, route, degree in cases:
        at = f"{'axle ' if on_axle else ''}{route} yes, {degree} die"
        with die(degree):
            turn = traced(lambda: plain.attempt(True, route, "yes", degree=fixture_die(degree), axle_stop=on_axle))
        line = turn["input"]
        rows = plain.need_checks(turn)
        rolled = rows[0]["degree"] if rows else ""
        told = told_requests(turn)
        check(rolled == degree and len(rows) == 1 and len(turn["stood_draws"]) == 1 and turn["stood_draws"][0][1][0] == rolled,
              f"{at}: one die drawn on the committed run, the degree the need_check row holds ({turn['stood_draws']}, {rolled})")
        check(len(told) == 1 and told[0][0] == "passage",
              f"{at}: the narrator is handed the outcome exactly once, in a passage operation of its own ({[k for k, _ in told]})")
        event = event_of(told[0][1]) if told else ""
        check(event == expected(line, told_as(rolled)), f"{at}: the fact is the ruled wording with the typed words, the degree told as "
                                                        f"{told_as(rolled)!r} and the need's status ({event!r})")
        check(SUMMARY not in event and HEAD + SUMMARY not in "".join(r for _, r in turn["asks"]),
              f"{at}: the fact holds the typed words, never the reader's summary")
        check(len(turn["stood_tells"]) == 1 and all(kind.startswith("action:") for _, kind, _ in turn["tells"]),
              f"{at}: told once by the attempt that stood, queued inside the step's operation ({len(turn['stood_tells'])})")
        if degree in ("strong success", "success"):
            why = settled(turn, not on_axle)
            check(not why and routes.committed(turn), f"{at}: the success settles and pays once ({why})")
            paid = [r for _, r in turn["asks"] if PAID in r]
            check(len(paid) == 1 and told and PAID in told[0][1], f"{at}: the payout's row is told once, in the outcome's own request "
                                                                  f"({len(paid)})")
        else:
            check(left(turn), f"{at}: the need is left, nothing removed, paid or told paid")
        if not on_axle and route == "P1":
            SEEN[degree] = (rolled, event)


SEEN = {}


# ---------------------------------------------------------------- an attempt given back after its telling was queued

def given_back():
    """After default_attempt has returned, its telling queued, a call asked outside the operation (the seam every such call uses)
    stands the operation down; it runs again, served the answer, and that attempt stands."""
    for route in ("P1", "P2"):
        for degree in ("strong success", "failure"):
            at = f"{route} {degree} die, given back after the telling was queued"
            real, ran = road_rescue.default_attempt, []

            def after_roll(ws, actor_id, option, text):
                out = real(ws, actor_id, option, text)
                ran.append(1)
                asking.call("test_outside", "after the default check", lambda: "served", outside=True)
                return out
            with die(degree), patch.object(road_rescue, "default_attempt", after_roll):
                turn = traced(lambda: plain.attempt(True, route, "yes", degree=fixture_die(degree)))
            rows = plain.need_checks(turn)
            rolled = rows[0]["degree"] if rows else ""
            told = told_requests(turn)
            event = event_of(told[0][1]) if told else ""
            check(len(turn["tells"]) == 2 and len(ran) == 2,
                  f"{at}: two tellings queued across the attempts, the first given back at the call ({len(turn['tells'])} tellings, "
                  f"{len(ran)} default check(s) returned before the call)")
            check(len(told) == 1 and len(rows) == 1 and event == expected(turn["input"], told_as(rolled)),
                  f"{at}: exactly one narrator request, telling the degree of the attempt that stood ({len(told)}, {rolled}, {event!r})")
            if degree == "strong success":
                why = settled(turn, True)
                paid = [r for _, r in turn["asks"] if PAID in r]
                check(not why and len(paid) == 1, f"{at}: the payout told once and paid once ({why}, {len(paid)})")
            else:
                check(left(turn), f"{at}: nothing removed, paid or told paid")


# ---------------------------------------------------------------- against a ruled attempt on the same need and words

def against_ruled():
    for on_axle in (False, True):
        line = axle.METHOD if on_axle else controlled.METHOD
        for degree in ("strong success", "success", "failure"):
            at = f"{'axle ' if on_axle else ''}{degree} die"
            with die(degree):
                ruled = traced(lambda: routes.attempt(True, "P3", line, "yes", degree=fixture_die(degree), axle_stop=on_axle))
                plain_turn = traced(lambda: plain.attempt(True, "P1", "yes", line=line, degree=fixture_die(degree), axle_stop=on_axle))
            r_told, p_told = told_requests(ruled), told_requests(plain_turn)
            r_event = event_of(r_told[0][1]) if r_told else ""
            p_event = event_of(p_told[0][1]) if p_told else ""
            r_degree = r_event.partition("OUTCOME OF THIS ATTEMPT: ")[2].partition(". ")[0]
            cost = r_event.partition(RELIEVED if r_degree == "success" else REMAINS)[2]
            check(len(r_told) == 1 and r_degree == told_as(degree) and r_event == expected(line, r_degree, cost)
                  and (cost == "") == (degree != "failure"), f"ruled {at}: the ruled path's fact is its own wording ({r_event!r})")
            check(bool(p_event) and p_event == expected(line, r_degree),
                  f"default {at}: the ruled fact part for part, the same degree told, without the ruled failure's cost, which the default "
                  f"check has none of ({p_event!r}, cost {cost!r})")
            print(f"    ruled  {at}: {r_event!r}")
            print(f"    default {at}: {p_event!r}")


def ruled_pins():
    """The ruled path: a partial is told as a partial, and its Acted event's `what` is the told status and its heat the fail row's
    (0.0 on a success or a partial). The ruling's failure here is one with heat (noise), so a heat dropped shows."""
    real_ruling = routes.BEAM.a_ActRuling

    def noisy(self, request, args):
        return {**real_ruling(self, request, args), "fail": "noise"}
    heat = float(act.A["fails"]["noise"].get("heat", 0) or 0)
    check(heat > 0, f"the noise fail row has heat ({heat})")
    for degree in ("success", "partial", "failure"):
        at = f"ruled P3, {degree} die"
        with die(degree), patch.object(routes.BEAM, "a_ActRuling", noisy):
            turn = traced(lambda: routes.attempt(True, "P3", controlled.METHOD, "yes", degree=fixture_die(degree)))
        told = told_requests(turn)
        event = event_of(told[0][1]) if told else ""
        status = RELIEVED if degree == "success" else REMAINS
        check(len(told) == 1 and event.startswith(expected(controlled.METHOD, degree)),
              f"{at}: told as {degree!r}, the need's status {status!r} ({event!r})")
        want = dict(what=status, degree=degree, heat=heat if degree == "failure" else 0.0)
        check(bool(turn["notices"]) and all(n == want for n in turn["notices"]),
              f"{at}: the Acted event names the told status and the fail row's heat ({turn['notices']} against {want})")
        if degree == "partial":
            check(left(turn), f"{at}: nothing removed or paid")


# ---------------------------------------------------------------- the routes that tell nothing new

def unchanged_routes():
    for verdict in ("no", "down"):
        turn = traced(lambda: plain.attempt(True, "P1", verdict))
        check(not told_requests(turn) and not turn["stood_draws"],
              f"P1 {verdict}: no outcome told, no die ({len(told_requests(turn))}, {turn['stood_draws']})")
    for route in ("P1", "P2"):
        turn = traced(lambda: plain.attempt(True, route, "yes", default_check=False))
        told = told_requests(turn)
        check(len(told) == 1 and not turn["defaults"] and not plain.need_checks(turn) and len(asked(turn, "ActRuling")) == 1,
              f"{route} with the default check off: default_attempt not reached; the one telling is the ruling's "
              f"({turn['defaults']}, {len(told)}, {turn['tasks']})")
    with routes.stop(False) as (game, stub, shown):
        turn = traced(lambda: plain.one(game, stub, shown, "P1", plain.help_line(game)))
    check("narrate" not in turn["tasks"] and not any(HEAD in x["user"] for x in turn["log"]) and not told_requests(turn)
          and not turn["draws"], f"native plain help: no narrator call, nothing told by the road, no die ({turn['tasks']})")


def main():
    controlled.verify_profile()
    role = axle.AxleModel.role
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    try:
        for name, fn in (("default told", default_told), ("given back", given_back), ("against ruled", against_ruled),
                         ("ruled pins", ruled_pins), ("unchanged", unchanged_routes)):
            try:
                fn()
            except Exception as e:
                import traceback
                traceback.print_exc()
                check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")
    finally:
        axle.AxleModel.role = role
        MODE.update(verdict="yes", ruling="offered")
    for degree, (rolled, event) in SEEN.items():
        print(f"    THE DEFAULT CHECK'S FACT, {degree} die ({rolled}):\n{event}")
    print("FAIL" if routes.FAILS else "PASS", len(routes.FAILS), "failed" if routes.FAILS else "")
    sys.exit(1 if routes.FAILS else 0)


if __name__ == "__main__":
    main()
