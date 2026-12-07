"""A switch turns off the conditions arm's default check, so a plain attempt goes on to the open ruling as an unusual one does (c210).

With road.yaml's condition_default_check false, a selected step read "plain" rolls no need check: the ruling is asked, offered the
condition, and a relief on a success settles and pays while a failure leaves the need; it asks and ends exactly as the same step read
"unusual" with the switch on. An unselected "help <holder>" step also goes to the ruling, told the need is here. With the shipped
value (true) a plain attempt still rolls the need's own check, and the native arm never reads the key. data_check refuses a missing or
non-bool value.

Run: python tools/sim/road_default_check_c210_test.py"""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from engine import roads  # noqa: E402

FAILS = []
ROW_IDS = ("id", "operation", "operation_id", "at", "save")       # what names one run's rows, not what they say
RUNS = [0]


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def need_checks(turn):
    return [r for op in turn["receipt"]["operations"] for r in op["rows"] if r.get("activity") == "need_check"]


def rulings(turn):
    return [m["content"] for c in turn["calls"] if c["task"] == "act_ruling" for m in c["messages"] if m["role"] == "user"]


def attempt(arm, default_check, form, degree, method="plain"):
    """One attempt from the controlled stop: a selected step with the beam method, or the unselected "help <holder>" form."""
    RUNS[0] += 1
    name = f"switch_{RUNS[0]}"
    with controlled.open_stop(arm, name) as (game, stub, shown):
        aid = controlled.state(game)["aid"]
        if form == "selected":
            words, step = controlled.METHOD, dict(controlled.method_step(game), road_method=method)
        else:
            words = f"I help {aid['name']}."
            step = dict(kind="other", target=aid["who"], summary=words)
        from engine import road_rescue
        real, defaults = road_rescue.default_attempt, []

        def counted(*args, **kw):
            defaults.append(1)
            return real(*args, **kw)
        with patch.dict(roads.R, condition_default_check=default_check), patch.object(road_rescue, "default_attempt", counted):
            turn = controlled.play(game, stub, shown, name, words, step, degree)
        turn["default_attempts"] = len(defaults)
        return turn, stub.condition


def settled(turn):
    try:
        controlled.verify_settlement(turn, True)
        return ""
    except (AssertionError, KeyError, ValueError) as e:
        return repr(e)[:160]


def unchanged(turn, *fields):
    return all(turn["before"][f] == turn["after"][f] for f in fields)


def selected_plain_off():
    for degree in ("success", "failure"):
        where = f"conditions, switch off, selected plain, {degree}"
        turn, condition = attempt(True, False, "selected", degree)
        asked = rulings(turn)
        check(not need_checks(turn) and not turn["default_attempts"],
              f"{where}: no default roll and no need_check row ({turn['default_attempts']} default rolls, {len(need_checks(turn))} rows)")
        check(len(asked) == 1 and "SELECTED ROAD NEED" in asked[0] and f"Reachable condition: {condition} (" in asked[0],
              f"{where}: the open ruling is asked once, told the selected need and offered the condition ({turn['tasks']})")
        aid = turn["after"]["aid"]
        if degree == "success":
            why = settled(turn)
            check(not why, f"{where}: the condition is removed, the need settles and pays ({why})")
        else:
            check(not aid.get("helped") and not aid["condition"].get("removed") and unchanged(turn, "coins", "reputation", "party"),
                  f"{where}: the need remains and nothing is paid")


def normal(value):
    """A turn's requests or end state as text, the reader's method value set aside."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False).replace('road_method\\": \\"plain', 'road_method\\": \\"unusual') \
        .replace('"road_method": "plain"', '"road_method": "unusual"')


def plain_as_unusual():
    where = "conditions, plain with the switch off against unusual with it on"
    for degree in ("success", "failure"):
        plain, _ = attempt(True, False, "selected", degree, "plain")
        unusual, _ = attempt(True, True, "selected", degree, "unusual")
        ask = lambda turn: [(c["task"], c["messages"]) for c in turn["calls"] if c["task"] != "interpret_action"]
        same_calls = normal(ask(plain)) == normal(ask(unusual)) and plain["tasks"] == unusual["tasks"]
        check(same_calls, f"{where}, {degree}: the same model requests after the reading ({plain['tasks']} against {unusual['tasks']})")
        check(normal(plain["after"]) == normal(unusual["after"]) and plain["rolls"] == unusual["rolls"],
              f"{where}, {degree}: the same end state and the same dice")
        check([x["text"] for x in plain["page"]] == [x["text"] for x in unusual["page"]], f"{where}, {degree}: the same page")
        rows = lambda turn: [[{k: v for k, v in r.items() if k not in ROW_IDS} for r in op["rows"]] for op in turn["receipt"]["operations"]]
        check(normal(rows(plain)) == normal(rows(unusual)), f"{where}, {degree}: the same rows in the turn's record")


def unselected_off():
    where = "conditions, switch off, unselected help <holder>"
    turn, condition = attempt(True, False, "help", "success")
    asked = rulings(turn)
    check(not need_checks(turn) and not turn["default_attempts"], f"{where}: no default roll and no need_check row ({turn['tasks']})")
    check(len(asked) == 1 and "ROAD NEED HERE" in asked[0] and "SELECTED ROAD NEED" not in asked[0]
          and f"Reachable condition: {condition} (" in asked[0],
          f"{where}: the ruling is asked once and told the need is here, offered the condition")


def selected_plain_on():
    where = "conditions, switch on (shipped), selected plain"
    check(roads.R.get("condition_default_check") is True, "road.yaml ships condition_default_check: true")
    turn, _ = attempt(True, True, "selected", "success")
    # A success reruns the operation after each model call asked outside it, so the default check is entered more than once.
    check(len(need_checks(turn)) == 1 and turn["default_attempts"] >= 1 and "act_ruling" not in turn["tasks"],
          f"{where}: the need's own check, one need_check row, no ruling ({turn['default_attempts']} default rolls, "
          f"{len(need_checks(turn))} rows, {turn['tasks']})")


def native():
    for form in ("selected", "help"):
        where = f"native, {form}: switch on against off"
        on, _ = attempt(False, True, form, "success")
        off, _ = attempt(False, False, form, "success")
        ask = lambda turn: [(c["task"], c["messages"]) for c in turn["calls"]]
        check(json.dumps(ask(on)) == json.dumps(ask(off)) and on["tasks"] == off["tasks"],
              f"{where}: identical requests ({on['tasks']})")
        check(on["after"] == off["after"] and on["rolls"] == off["rolls"], f"{where}: identical end state and dice")


def data_refusal():
    """The road check is inline in data_check.check(): run it whole with road.yaml's parsed value replaced."""
    from engine import data_check
    real = data_check._load
    shipped = real("data/rules/road.yaml")
    for label, value in (("missing", None), ("a string", "false"), ("a number", 0)):
        road = {k: v for k, v in shipped.items() if k != "condition_default_check"}
        if value is not None:
            road["condition_default_check"] = value
        with patch.object(data_check, "_load", lambda rel, _road=road: _road if str(rel).endswith("rules/road.yaml") else real(rel)):
            bad = data_check.check()
        check(any("condition_default_check" in b for b in bad), f"data_check refuses condition_default_check {label}")
    check(not any("condition_default_check" in b for b in data_check.check()), "data_check takes the shipped value")


def main():
    controlled.verify_profile()
    controlled.prepare()
    selected_plain_off()
    plain_as_unusual()
    unselected_off()
    selected_plain_on()
    native()
    data_refusal()
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
