"""A selected road option binds when its method is a run of the player's own words, not only a copy of the whole line (c210 fix 1).

Live Gemma's second reading copied the method without the leading "I" and the full stop, and the binder refused it. The rows here are
on another need and holder than the beam (the snapped axle and a farmer): what binds, what is still refused, one played turn per
arm with a shortened copy, and a native turn whose line qualifies the copied words: the ruling judges the whole line."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402

WORDS = "I lift the axle off the carter."
COPY = "lift the axle off the carter"
IF_PAID = "If the carter pays me, I lift the axle off the carter."
FAILS = []

# (input, the reader's copy, binds?, what the row shows)
ROWS = [
    (WORDS, WORDS, True, "the whole line, verbatim"),
    (WORDS, COPY, True, "the copy without the leading I and the full stop"),
    (WORDS, "LIFT  the Axle off  the CARTER", True, "different case and doubled spaces"),
    ("I set my pack down and lift the axle off the carter.", COPY, True, "a clause of a longer input"),
    ("Carefully, I lift the axle off the carter.", "Carefully I lift the axle off the carter", True,
     "a comma in the input the copy lacks at a word's edge"),
    ("I lift the carter\u2019s axle.", "lift the carter's axle", True, "a typographic apostrophe in the input, a plain one in the copy"),
    # (round two) Anything not a letter, number or mark separates words, inside a token as at its edge.
    ("I lift\u2014carefully\u2014the axle.", "lift - carefully - the axle", True, "dashes joining words in the input, spaced in the copy"),
    ("I lift the axle...and wait.", "lift the axle", True, "an ellipsis joining two words of the input"),
    ("I lift the axle~", "lift the axle", True, "a symbol at the end of the input's last word"),
    ("I lift the 10 foot pole.", "lift the 10-foot pole", True, "a hyphen in the copy where the input has a space"),
    ("I lift the caf\u00e9 sign.", "lift the cafe\u0301 sign", True, "the copy decomposed (NFD), the input composed (NFC)"),
    ("I lift the carter's axle.", "lift the carter\u02bcs axle", True, "a modifier letter apostrophe (U+02BC) in the copy"),
    (WORDS, "I watch.", False, "a copy that is not in the input"),
    (WORDS, "the axle lift off the carter", False, "the input's words out of order"),
    (WORDS, "lift axle off the carter", False, "words with a gap between them"),
    (WORDS, "lif", False, "part of a word"),
    (WORDS, "lift the axle off the cart", False, "a word cut short at the end of the copy"),
    (WORDS, "", False, "an empty copy"),
    (WORDS, " .,! ", False, "a copy of punctuation only"),
]

# The binder checks the words are the player's, not what they mean; the reader's choice, the audit and the ruling carry the meaning.
QUALIFIED = ["I won't lift the axle off the carter.", IF_PAID, 'I tell the carter "I will lift the axle off the carter tomorrow."']


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def stop(arm, name):
    return (patch.object(controlled, "RescueModel", axle.AxleModel), patch.object(controlled, "NEED", axle.NEED),
            patch.object(controlled, "TITLE", axle.TITLE), controlled.open_stop(arm, name))


def option_step(who, copy):
    from llm.contracts import ActionIntent
    from scenes import road_reading
    return road_reading.step_type(ActionIntent).model_validate(
        dict(kind="other", target=who, summary=copy, road_option="attempt_aid", road_method="plain", method_source=copy))


def direct(arm):
    """The real binder on each row: the reader's step bound to the line as the turn binds it, then asked whether it fits."""
    from engine import road_rescue
    from scenes import road_reading
    where = "conditions" if arm else "native"
    axle.AxleModel.needs = [[]]
    a, b, c, d = stop(arm, "quoted_direct")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        offered = road_rescue.option(ws, ws.acting)
        who = offered["holder"]
        for text, copy, want, what in ROWS:
            step = option_step(who, copy)
            road_reading.bind([step], ws.acting, offered, text)
            got = road_reading.fits(ws, ws.acting, step, text)
            check(got == want, f"{where}: {'binds' if want else 'refused'}: {what}: {copy!r} of {text!r} (got {got})")
        # The binding still holds the submitted line: a step bound to one line does not fit another.
        step = option_step(who, COPY)
        road_reading.bind([step], ws.acting, offered, WORDS)
        other = "I set my pack down and lift the axle off the carter."
        check(not road_reading.fits(ws, ws.acting, step, other), f"{where}: refused: a step bound to one line, asked about another")


def qualified():
    from scenes import road_reading
    for line in QUALIFIED:
        check(road_reading.quoted(COPY, line), f"quoted: the copy {COPY!r} is the player's words in {line!r}")


def played(arm):
    """One turn per arm with the shortened copy: it gets past the binder and on to the arm's own rule."""
    where = "conditions" if arm else "native"
    axle.AxleModel.needs = [[]]
    a, b, c, d = stop(arm, "quoted_played")
    with a, b, c, d as (game, stub, shown):
        who = controlled.state(game)["aid"]["who"]
        step = dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary=COPY, method_source=COPY)
        turn = controlled.play(game, stub, shown, "quoted_" + where, WORDS, step, "success")
        tasks = turn["tasks"]
        rows = [r for op in turn["receipt"]["operations"] for r in op["rows"]]
        if arm:
            need_check = [r for r in rows if r.get("activity") == "need_check"]
            check(not tasks.get("act_ruling") and len(need_check) == 1 and turn["rolls"],
                  f"{where}: the shortened copy settles by the need's own die, no ruling ({tasks}, {len(need_check)} need checks)")
            check(bool(turn["after"]["aid"].get("helped")) and turn["after"]["aid"]["condition"].get("removed"),
                  f"{where}: the fixed success relieves the need ({turn['after']['aid'].get('helped')})")
        else:
            rulings = controlled.messages(turn, "act_ruling")
            check(tasks.get("act_ruling") == 1, f"{where}: a bound attempt goes on to the open ruling ({tasks})")
            check(f"THE PLAYER TRIES: {WORDS}\n" in rulings and f'THEIR WORDS: "{WORDS}"' in rulings,
                  f"{where}: the ruling is shown the whole line as what the player tries")


def conditional():
    """(round two) A copy that leaves out the line's condition binds; the ruling, and an attempt left waiting, carry the whole line."""
    from engine import act, world_improv
    from llm.gateway import LLMError
    axle.AxleModel.needs = [[]]
    a, b, c, d = stop(False, "quoted_conditional")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        step = dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary=COPY, method_source=COPY)
        turn = controlled.play(game, stub, shown, "quoted_if_paid", IF_PAID, step, allow_crash=True)
        rulings = controlled.messages(turn, "act_ruling")
        check(turn["tasks"].get("act_ruling") == 1 and f"THE PLAYER TRIES: {IF_PAID}\n" in rulings,
              f"native conditional: the ruling is shown the whole line as what the player tries ({turn['tasks']})")

    def broken(request, args):
        raise LLMError("the model is down")
    a, b, c, d = stop(False, "quoted_conditional_wait")
    with a, b, c, d as (game, stub, shown):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        stub.a_ActRuling = broken
        step = dict(kind="other", target=who, road_option="attempt_aid", road_method="plain", summary=COPY, method_source=COPY)
        turn = controlled.play(game, stub, shown, "quoted_if_paid_wait", IF_PAID, step, allow_crash=True)
        pending = act.waiting(ws, ws.acting)
        told = controlled.messages(turn, "narrate")
        check([w["words"] for w in pending] == [IF_PAID] and [w["text"] for w in pending] == [IF_PAID],
              f"native conditional, no ruling: the waiting act keeps the whole line as its words ({[w['words'] for w in pending]})")
        check(f"the player begins what they attempt ({world_improv.what_of(IF_PAID)})" in told,
              "native conditional, no ruling: what the wait tells carries the whole line")


def main():
    controlled.verify_profile()
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    qualified()
    for arm in (False, True):
        direct(arm)
        played(arm)
    conditional()
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
