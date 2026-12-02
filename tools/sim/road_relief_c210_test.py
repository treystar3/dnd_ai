"""The relief check exists and gives an engine-checked verdict; only its listed call sites use it (c210, trial 62 steps S1, S2).

The task `relief_check` asks whether the player's words are an attempt that could relieve a road need, and quotes the words that do.
The engine counts a yes only when the quote is a run of the player's own words. It is asked outside the operation that needs it
(budget.yaml asked_outside), only inside a restartable operation, kept on that operation (Operation.relief, read by granted()), and a
model failure is "could not be asked" (None); the game's own faults pass through. Steps S2 and S2b made engine/act.py act and take_up its
callers (CALLERS); a use anywhere else fails."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_holder_c210_test as holder  # noqa: E402

import simlib  # noqa: E402
from core import yamlio  # noqa: E402
from core.interrupts import Interrupt  # noqa: E402
from engine import actor, operation, road_rescue  # noqa: E402
from storage import statehash  # noqa: E402

FAILS = []
LINE = controlled.METHOD        # "I wedge my shoulder beneath the timber and heave until the traveler can crawl clear."
RUN = "wedge my shoulder beneath the timber and heave"
OTHER = "I lift the timber off the traveler with both hands."
CAPS = yamlio.safe_load(Path("data/rules/road.yaml").read_text(encoding="utf-8"))["relief_check"]
QUOTE_CHARS = CAPS["quote_chars"]


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


try:
    from engine import road_relief
    from llm.contracts import ReliefCheck
except ImportError as e:
    road_relief = ReliefCheck = None
    check(False, f"engine/road_relief.py and llm/contracts.py ReliefCheck exist ({e})")


class Parted(Interrupt):
    """A harness's stop, raised from inside the check."""


def answer(relieves, quote):
    return ReliefCheck(quote=quote, relieves=relieves)


def copies_line(u, k):
    """The stub's answer: yes, quoting the typed line without its leading "I "."""
    return {"quote": u.rpartition("Player typed: ")[2][2:], "relieves": "yes"}


def verdicts():
    """allowed() is a yes only when the answer says yes and its quote is a run of the line's words."""
    option = {"id": "attempt_aid", "holder": "h", "stop": "s", "need": controlled.NEED, "condition": "need:s:h", "helped": False}
    cases = [
        ("a yes quoting a run of the line's words is a yes", answer("yes", RUN), True),
        ("a yes quoting the whole line is a yes", answer("yes", LINE), True),
        ("a yes with a paraphrase is a no", answer("yes", "I push the beam up with my shoulder"), False),
        ("a yes with one word changed is a no", answer("yes", "wedge my shoulder under the timber and heave"), False),
        ("a yes with an empty quote is a no", answer("yes", ""), False),
        ("a no quoting a run of the line's words is a no", answer("no", RUN), False),
        ("a no with an empty quote is a no", answer("no", ""), False),
        ("RECORDED, not endorsed: a yes quoting one single word of the line ('the') passes the engine's test today; the quote proves "
         "the model pointed at the player's words, not that they are a method", answer("yes", "the"), True),
        ("a check that could not be asked is None", None, None),
    ]
    for what, given, want in cases:
        with patch.object(road_relief, "ask", lambda ws, actor_id, option, text, _g=given: _g):
            got = road_relief.allowed(None, "player", option, LINE)
        check(got is want, f"verdict: {what} (got {got!r})")
    asked = []
    for blank in (None, {}, dict(option, condition="")):
        with patch.object(road_relief, "ask", lambda *a: asked.append(a) or answer("yes", RUN)):
            got = road_relief.allowed(None, "player", blank, LINE)
        check(got is None, f"verdict: an option with no condition ({blank!r:.40}) is None")
    check(not asked, f"...and asks nothing ({len(asked)} asks)")

    # A quote the grammar closed at its cap may end inside a word: that last partial word is dropped before the test.
    at = QUOTE_CHARS
    body = " ".join(["I brace the timber against my hip and lever the beam up slowly"] * 8) + "."
    long = next((lead + body for lead in ("", "Then ", "Slowly ", "Carefully ", "Then slowly ", "Very carefully ", "Without a word ")
                 if all(c.isalpha() for c in (lead + body)[at - 2:at + 1])), body)
    check(len(long) > at + 2 and all(c.isalpha() for c in long[at - 2:at + 1]),
          f"cap: the long line ({len(long)} chars) has a word running across character {at} ({long[at - 2:at + 1]!r})")
    for what, quote, want in ((f"a yes whose quote is the line's first {at} characters, cut mid-word by the cap, counts", long[:at], True),
                              (f"the same quote one character short of the cap, ending mid-word, does not", long[:at - 1], False)):
        with patch.object(road_relief, "ask", lambda ws, actor_id, option, text, _q=quote: answer("yes", _q)):
            got = road_relief.allowed(None, "player", option, long)
        check(got is want, f"cap: {what} (got {got!r})")


def request_shape():
    """The request is a plain function of five strings, in the bench's labels with the holder added."""
    text = road_relief.request("NEED", "HOLDER", "SCENE", "MEANS", "LINE")
    check(text == "Predicament: NEED\nWho is in it: HOLDER\nScene: SCENE\nCharacter: MEANS\nPlayer typed: LINE",
          f"request: five labelled lines in the bench's order with the holder added: {text!r}")
    check(road_relief.request("a", "b", "c", "d", "e") == road_relief.request("a", "b", "c", "d", "e"), "request: the same bytes built twice")


def system_prompt():
    from tools import relief_bench
    bench = relief_bench.VARIANTS["rules"]
    head, _, tail = bench.partition("First copy, word for word")
    added = ("- The character has only what the Character line lists, their own body and clothing, and the things the Predicament "
             "and Scene lines show.\n"
             "- An offer of help that names no method (\"I help him\") states ordinary effort: the character's own hands and strength "
             "put to the predicament. Judge that.\n")
    check(road_relief.SYSTEM == head + added + "First copy, word for word" + tail,
          "SYSTEM: the bench's rules prompt word for word, with exactly the two added rules before its last paragraph")
    check(not set("–—") & set(road_relief.SYSTEM), "SYSTEM: no en or em dash")


def spy(fail=None):
    """The model's source, over the stub: every call with the operation open at the time (prepared_470_test's spy)."""
    log = []
    real = simlib.below()

    def chat(**k):
        title = k["format"].get("title")
        log.append((title, operation.current().kind if operation.current() else None, k["messages"][-1]["content"]))
        if title == "ReliefCheck" and fail is not None:
            raise fail
        return real.chat(**k)
    return simlib.stand_in(chat=chat), log


def holds_no_id(user, ids, where):
    found = [x for x in ids if x and x in user]
    check(not found, f"{where}: the request holds none of the ids {sorted(i for i in ids if i)} ({found})")


def option_ids(option):
    return [option["holder"], option["stop"], option["condition"]]


def run(ws, body):
    with actor.bind(ws.actor):
        return ws.asked_operation("action:other", LINE, body)


def conditions_stop():
    """At a real stop with a condition: asked with no operation open, kept on the operation that stood, asked once per operation."""
    with controlled.open_stop(True, "relief_outside") as (game, stub, shown):
        ws = game.scene
        me = ws.acting
        stub.a_ReliefCheck = lambda u, k: {"quote": RUN, "relieves": "yes"}
        state = ws.player_of(me)
        option = road_rescue.option(ws, me)
        cond = option["condition"]
        label = road_rescue.holder_label(ws, me, option)
        mate = state.party[0]
        scenery = " ".join(state.road["place"]["visible"])
        means = road_relief.means(ws, me)
        check(mate["name"] in means and str(state.character.coins) in means and (mate.get("blurb") or "") in means,
              f"means: the companion {mate['name']!r} with their blurb and the coins {state.character.coins} are among them: {means!r}")
        check(means == road_relief.means(ws, me), "means: the same bytes written twice")
        check(road_relief.granted(me, cond) is False, "granted: with no operation open, nothing is granted")

        held, log = spy()
        ops, firsts, seconds, before_ask, after_ask = [], [], [], [], []

        def body(op):
            ops.append(op)
            before_ask.append(road_relief.granted(me, cond))
            firsts.append(road_relief.allowed(ws, me, option, LINE))
            seconds.append(road_relief.allowed(ws, me, option, LINE))
            after_ask.append(dict(any_words=road_relief.granted(me, cond), these_words=road_relief.granted(me, cond, LINE),
                                  other_words=road_relief.granted(me, cond, OTHER), other_condition=road_relief.granted(me, cond + "_2"),
                                  other_actor=road_relief.granted("someone_else", cond)))
        try:
            op, _ = run(ws, body)
        finally:
            held()
        asked = [x for x in log if x[0] == "ReliefCheck"]
        user = asked[0][2] if asked else ""
        print("    the request as asked:\n" + "\n".join("      " + x for x in user.splitlines()))
        check(len(asked) == 1 and asked[0][1] is None, f"outside: the check was asked once, with no operation open ({[x[:2] for x in asked]})")
        check(op.state == "committed" and len(ops) == 2 and ops[0] is not ops[1] and op is ops[1],
              f"outside: the operation stood down once and committed on its second attempt ({op.state}, {len(ops)} attempts)")
        check(firsts == [True] and seconds == [True], f"outside: the attempt that stood was given the yes, twice ({firsts}, {seconds})")
        check(op.relief == {(me, cond, LINE): True}, f"outside: the verdict is kept on the operation that stood ({op.relief})")
        check(ops[0].relief == {} and before_ask == [False, False], f"outside: the attempt that stood down kept nothing ({ops[0].relief}, {before_ask})")
        check(after_ask == [dict(any_words=True, these_words=True, other_words=False, other_condition=False, other_actor=False)],
              f"granted: a yes serves its own actor, condition and words only ({after_ask})")
        check(road_relief.granted(me, cond) is False, "granted: once the operation is over, nothing is granted")
        check(user == road_relief.request(option["need"], label, scenery, means, LINE),
              "request: the asked request is the five strings: the need, the holder's label, the arrival scenery, the means, the line")
        check(user == road_relief.prompt(ws, me, option, LINE) == road_relief.prompt(ws, me, option, LINE),
              "request: built again from the state, the same bytes")
        check(controlled.NEED in user and f"Who is in it: {label}\n" in user and scenery in user and means in user
              and user.endswith(f"Player typed: {LINE}"), "request: holds the need, the label, the scenery, the means and the line exactly")
        holds_no_id(user, option_ids(option) + [m["id"] for m in state.party], "beam")

        # Two calls asked outside in one step: three attempts, each call made with no operation open, both verdicts on the one that stood.
        stub.a_ReliefCheck = copies_line
        for second, name in ((lambda: road_relief.allowed(ws, me, option, OTHER), "a second check on other words"),
                             (lambda: canon(), "a second task asked outside (canon_check)")):
            held, log = spy()
            ops, got = [], []

            def body(op, _second=second):
                ops.append(op)
                got.append((road_relief.allowed(ws, me, option, LINE), _second()))
            try:
                op, _ = run(ws, body)
            finally:
                held()
            want = {(me, cond, LINE): True, (me, cond, OTHER): True} if "other words" in name else {(me, cond, LINE): True}
            check(op.state == "committed" and not op.crashed and not op.failure and len(ops) == 3 and len(log) == 2
                  and all(x[1] is None for x in log),
                  f"two outside calls ({name}): committed on the third attempt, no crash or drift, both calls with no operation open "
                  f"({op.state}, {len(ops)} attempts, {[x[:2] for x in log]}, {op.failure[:80]!r})")
            check(op.relief == want and got[-1][0] is True and ops[0].relief == {} and ops[1].relief == {(me, cond, LINE): True},
                  f"...the operation that stood holds every verdict, each attempt only what it was given ({op.relief}, {[o.relief for o in ops]})")

        # With no operation open it just asks, every time.
        held, log = spy()
        try:
            got = [road_relief.allowed(ws, me, option, LINE), road_relief.allowed(ws, me, option, LINE)]
        finally:
            held()
        check(got == [True, True] and [x[:2] for x in log] == [("ReliefCheck", None)] * 2,
              f"no operation: each call just asks ({[x[:2] for x in log]}, {got})")

        # Inside a plain operation it refuses loudly, asks nothing, and the operation commits nothing.
        before = statehash.digest(ws.store)
        held, log = spy()
        try:
            with actor.bind(ws.actor), ws.operation("action:other", LINE) as op:
                road_relief.allowed(ws, me, option, LINE)
        finally:
            held()
        check(op.state == "rolled_back" and op.crashed and "InsideTransaction" in op.failure and "restartable" in op.failure and not log
              and statehash.digest(ws.store) == before,
              f"plain operation: refused as a fault naming the rule, nothing asked or saved ({op.state}, {op.crashed}, "
              f"{op.failure[:160]!r}, {[x[:2] for x in log]})")

        # A no, then a model failure: False and None, neither granted.
        stub.a_ReliefCheck = lambda u, k: {"quote": RUN, "relieves": "no"}
        seen = []
        op, _ = run(ws, lambda op: seen.append((road_relief.allowed(ws, me, option, LINE), road_relief.granted(me, cond))))
        check(seen[-1] == (False, False) and op.relief == {(me, cond, LINE): False}, f"a no is False and grants nothing ({seen[-1]}, {op.relief})")

        before = statehash.digest(ws.store)
        aid = dict(ws.player_of(me).road["aid"])
        held, log = spy(ConnectionError("the model server cannot be reached"))
        try:
            op, _ = run(ws, lambda op: seen.append((road_relief.allowed(ws, me, option, LINE), road_relief.granted(me, cond))))
        finally:
            held()
        check(seen[-1] == (None, False) and op.state == "committed" and not op.crashed and op.relief == {(me, cond, LINE): None},
              f"a model failure is None and grants nothing, the operation not crashed ({seen[-1]}, {op.state}, {op.failure!r})")
        check(statehash.digest(ws.store) == before and ws.player_of(me).road["aid"] == aid, "...and nothing is saved")

        # The gateway counts any error the model's source raises as a failed try (f449), so it too is "could not be asked".
        held, log = spy(KeyError("raised by the model's source"))
        try:
            op, _ = run(ws, lambda op: seen.append(road_relief.allowed(ws, me, option, LINE)))
        finally:
            held()
        check(seen[-1] is None and op.state == "committed", f"an error inside the model's source is a failed try: None ({seen[-1]}, {op.state})")

        # The game's own faults, in the request or in the gateway itself, pass through allowed: the operation crashes, nothing granted.
        from llm import gateway
        for where, target, fault in (("the request", (road_relief, "means"), KeyError("party")),
                                     ("the gateway", (gateway, "generate"), ValueError("a fault in the game's own code"))):
            before = statehash.digest(ws.store)
            held, log = spy()
            ops = []

            def body(op):
                ops.append(op)
                seen.append(road_relief.allowed(ws, me, option, LINE))
            try:
                with patch.object(*target, side_effect=fault):
                    op, _ = run(ws, body)
            finally:
                held()
            check(op.state == "rolled_back" and op.crashed and op.failure.startswith(type(fault).__name__)
                  and op.relief == {} and not log and statehash.digest(ws.store) == before,
                  f"a fault in {where} passes through allowed: the operation crashed, nothing granted, asked or saved "
                  f"({op.state}, {op.crashed}, {op.failure[:100]!r}, {op.relief}, {[x[:2] for x in log]})")

        # An interrupt raised from the check passes through, and is never turned into None.
        held, log = spy(Parted("a replay parted"))
        caught = None
        try:
            road_relief.allowed(ws, me, option, LINE)
        except Parted as e:
            caught = e
        finally:
            held()
        check(isinstance(caught, Parted), f"an Interrupt raised from the check passes through allowed ({caught!r})")


def canon():
    from llm.contracts import CanonCheck
    from llm.gateway import generate
    return generate("canon_check", "Judge the claim.", "Claim: the beam is heavy.", CanonCheck, temperature=0.1, retries=1, max_tokens=40).verdict


def means_caps():
    """A character with more of each thing than the cap, and companions who are not with them."""
    from core.models import Companion
    from engine import inventory
    with controlled.open_stop(True, "relief_means") as (game, stub, shown):
        ws = game.scene
        me = ws.acting
        state = ws.player_of(me)
        cap = CAPS["list_items"]
        goods = sorted(inventory.GOODS)[:cap + 2]
        state.character.inventory = [inventory.make_good(g) for g in goods]
        labels = [inventory.label(i) for i in state.character.inventory]
        mate = state.party[0]
        away = [dict(mate, id="c210_fallen", name="Orrin Fallen", fallen=True),
                dict(mate, id="c210_posted", name="Posted Vell", station=["somewhere_else", ""])]
        state.party = state.party + away
        state.character.companions = [Companion(id="c210_wolf", name="Brindle", creature="wolf", kind="beast"),
                                       Companion(id="c210_down", name="Smudge", creature="wolf", kind="beast", fallen=True)]
        option = road_rescue.option(ws, me)
        means = road_relief.means(ws, me)
        pack = means.partition("in the pack ")[2].partition("; abilities")[0]
        check(pack == ", ".join(labels[:cap]) + ", and 2 more",
              f"caps: the pack lists its first {cap} things in their order, then 'and 2 more': {pack!r}")
        check(mate["name"] in means and "Brindle" in means, f"means: the hire and the animal with them are named: {means.partition('companions with them: ')[2]!r}")
        check(not any(n in means for n in ("Orrin Fallen", "Posted Vell", "Smudge")),
              "means: a fallen hire, a hire posted elsewhere and a fallen animal are not named")
        user = road_relief.prompt(ws, me, option, LINE)
        check(user == road_relief.prompt(ws, me, option, LINE), "caps: the capped request is the same bytes built twice")
        holds_no_id(user, option_ids(option) + [m["id"] for m in state.party] + [c.id for c in state.character.companions], "means")

        # A scenery longer than its cap is cut at a word boundary.
        long = "A fallen beam pins a traveler beside a broken wagon, its load of turnips spilled across the ruts. " * 12
        state.road["place"]["visible"] = [long.strip()]
        scene = road_relief.prompt(ws, me, option, LINE).partition("\nScene: ")[2].partition("\nCharacter: ")[0]
        whole = long.strip()
        check(0 < len(scene) <= CAPS["scenery_chars"] and whole.startswith(scene) and whole[len(scene)].isspace()
              and len(scene) > CAPS["scenery_chars"] - 20,
              f"caps: a long scenery ({len(whole)} chars) is cut at a word boundary within {CAPS['scenery_chars']}: ...{scene[-30:]!r}")


def native_stop():
    with controlled.open_stop(False, "relief_native") as (game, stub, shown):
        ws = game.scene
        option = road_rescue.option(ws, ws.acting)
        held, log = spy()
        try:
            got = road_relief.allowed(ws, ws.acting, option, LINE)
        finally:
            held()
        check(option and not option["condition"] and got is None and not [x for x in log if x[0] == "ReliefCheck"],
              f"native stop: the option has no condition, allowed is None and asks nothing ({option}, {got}, {[x[0] for x in log]})")


def axle_stop():
    """A second need: the snapped axle, held by someone whose name is not their id."""
    holder.AxleModel.role = holder.role_here()
    holder.AxleModel.needs = [[]]
    with (patch.object(controlled, "RescueModel", holder.AxleModel), patch.object(controlled, "NEED", holder.NEED),
          patch.object(controlled, "TITLE", holder.TITLE), controlled.open_stop(True, "relief_axle") as (game, stub, shown)):
        ws = game.scene
        me = ws.acting
        who = controlled.state(game)["aid"]["who"]
        holder.rename(ws, who)
        option = road_rescue.option(ws, me)
        label = road_rescue.holder_label(ws, me, option)
        user = road_relief.prompt(ws, me, option, holder.METHOD)
        print("    the axle request:\n" + "\n".join("      " + x for x in user.splitlines()))
        check(user.startswith(f"Predicament: {holder.NEED}\nWho is in it: {label}\nScene: ") and label
              and "snapped axle" in user.partition("Scene: ")[2] and user.endswith(f"Player typed: {holder.METHOD}"),
              f"axle: the request holds this need, its holder's label {label!r}, its scenery and the line")
        holds_no_id(user, option_ids(option) + [m["id"] for m in ws.player_of(me).party], "axle")
        check(user == road_relief.prompt(ws, me, option, holder.METHOD), "axle: the same bytes built twice")
        stub.a_ReliefCheck = lambda u, k: {"quote": "jam the wagon jack under the axle", "relieves": "yes"}
        got = []
        with actor.bind(ws.actor):
            op, _ = ws.asked_operation("action:other", holder.METHOD,
                                       lambda op: got.append((road_relief.allowed(ws, me, option, holder.METHOD),
                                                              road_relief.granted(me, option["condition"], holder.METHOD))))
        check(got == [(True, True)], f"axle: a quoted yes is allowed and granted ({got})")


def data():
    from engine import data_check, guard
    B = yamlio.safe_load(Path("data/rules/budget.yaml").read_text(encoding="utf-8"))
    G = yamlio.safe_load(Path("data/rules/guard.yaml").read_text(encoding="utf-8"))
    S = yamlio.safe_load(Path("data/rules/sampling.yaml").read_text(encoding="utf-8"))
    check("relief_check" in (B.get("asked_outside") or []) and (B["tasks"].get("relief_check") or {}).get("need") == "required",
          "data: relief_check is a required task asked outside its operation (budget.yaml)")
    check("relief_check" in (G.get("skip_tasks") or []) and not guard.guarded("relief_check"),
          "data: the content guard skips relief_check, whose quote copies the player's words (guard.yaml skip_tasks)")
    check((S["tasks"].get("relief_check") or {}).get("temperature") == 0.1, "data: sampling.yaml holds relief_check at 0.1, so a retry stays under 0.2")
    problems = data_check.check()
    check(not problems, f"data: the startup check is clean {problems[:4]}")
    if ReliefCheck is None:
        return
    from llm import gbnf
    shape = ReliefCheck.model_json_schema()
    check(list(shape["properties"]) == ["quote", "relieves"] and shape["properties"]["relieves"]["enum"] == ["no", "yes"]
          and shape["properties"]["quote"].get("maxLength") == QUOTE_CHARS and "pattern" not in shape["properties"]["quote"],
          f"contract: quote first, capped at road.yaml's {QUOTE_CHARS} with no pattern, then relieves with no first: {shape['properties']}")
    grammar = gbnf.grammar(shape)
    want = f'quote ::= "\\"" char{{0,{QUOTE_CHARS}}} "\\""'
    check(want in grammar and 'root ::= "{" space quote-kv "," space relieves-kv space "}"' in grammar,
          "contract: the quote's cap is in the grammar the server is sent, the quote first" + ("" if want in grammar else f"\n{grammar}"))
    check(not hasattr(ReliefCheck, "spoken") and not getattr(ReliefCheck, "REPLY", False) and not getattr(ReliefCheck, "SPEAKS", False),
          "contract: no spoken(), REPLY or SPEAKS: no speech checks run on it")
    default = simlib._fill(shape, shape)
    check(default.get("relieves") == "no", f"contract: an unscripted stub answers no ({default})")
    from engine.operation import Operation
    op = Operation("x", "action:other", 0, 0, 0)
    check(op.relief == {} and "relief" not in op.record() and "relief=" not in repr(op),
          "operation: relief is a declared field, empty by default, kept out of the record and the repr")


# The game's only callers of the relief check, each (module, function) calling road_relief.allowed exactly once: act (S2), take_up
# (S2b) and plain help (S3).
CALLERS = {("engine/act.py", "act"), ("engine/act.py", "take_up"), ("scenes/road_actions.py", "perform_road_aid")}
# The readers of a verdict already given (S4), which never ask: the three locks, each (module, function) -> the one function it reads.
READERS = {("engine/road_rescue.py", "remove"): "granted", ("engine/road_rescue.py", "default_attempt"): "granted",
           ("engine/act.py", "resolve"): "granted", ("engine/road_aid_writes.py", "verify"): "held"}


GAME = ("engine", "scenes", "services", "npc", "llm", "storage", "core", "ui", "character", "world", "data")


def game_sources():
    """Every module of the game's own code: its packages and the root modules. tools/ (with its tests) and docs/ are not game code."""
    files = [f for d in GAME for f in sorted(Path(d).rglob("*.py"))] + sorted(Path(".").glob("*.py"))
    return [f for f in files if "__pycache__" not in f.parts]


def stray_uses(source, path, callers=CALLERS, readers=READERS):
    """Every use of engine.road_relief in this module that is not an allowed site's one import and one call of allowed, or a reader's
    one import and calls of its one reading function, and every allowed site here that does not call allowed exactly once:
    (line, why)."""
    import ast
    tree = ast.parse(source)
    parent = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}

    def within(n):
        while n in parent:
            n = parent[n]
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return n.name
        return ""

    def use(n):
        return ((isinstance(n, ast.Import) and any(a.name.endswith("road_relief") for a in n.names))
                or (isinstance(n, ast.ImportFrom) and ((n.module or "").endswith("road_relief") or any(a.name == "road_relief" for a in n.names)))
                or (isinstance(n, ast.Name) and n.id == "road_relief")
                or (isinstance(n, ast.Constant) and n.value in ("engine.road_relief", "road_relief")))

    def the_call(n, name="allowed"):
        a = parent.get(n)
        return (isinstance(a, ast.Attribute) and a.attr == name and isinstance(parent.get(a), ast.Call) and parent[a].func is a)

    def the_import(n, among=False):
        names = [a.name for a in n.names] if isinstance(n, ast.ImportFrom) else []
        return (isinstance(n, ast.ImportFrom) and n.module == "engine" and (names == ["road_relief"] or among and "road_relief" in names)
                and not any(a.asname for a in n.names if a.name == "road_relief"))

    bad, calls = [], {}
    for n in ast.walk(tree):
        if not use(n):
            continue
        site = (path, within(n))
        if (site in callers and the_import(n)) or (site in readers and the_import(n, among=True)):
            continue
        if site in readers and the_call(n, readers[site]):
            continue
        if site in callers and the_call(n):
            calls[site] = calls.get(site, 0) + 1
            continue
        bad.append((n.lineno, f"{site[1] or 'module level'}: not an allowed call site"))
    bad += [(0, f"{fn}: calls road_relief.allowed {calls.get((p, fn), 0)} times, not once") for p, fn in callers
            if p == path and calls.get((p, fn), 0) != 1]
    return bad


def callers_only():
    """No game module uses engine.road_relief but the allowed call sites, each calling road_relief.allowed exactly once."""
    planted = ("from engine import road_relief\n", "import engine.road_relief\n", "from engine.road_relief import allowed\n",
               "x = __import__('engine.road_relief')\n")
    check(all(stray_uses(p, "engine/x.py") for p in planted) and not stray_uses('"""see engine/road_relief.py allowed"""\n', "engine/x.py"),
          "the scan finds every planted import, and not a docstring's mention")
    head = "def act(ws):\n    from engine import road_relief\n    a = road_relief.allowed(ws, 'p', {}, 't')\n"
    cases = (("the one import and one call in act", head, False),
             ("a second call in act", head + "    b = road_relief.allowed(ws, 'p', {}, 't')\n", True),
             ("no call in act", "def act(ws):\n    pass\n", True),
             ("another function of the module calling it", head + "def decide(ws):\n    from engine import road_relief\n"
                                                           "    road_relief.allowed(ws, 'p', {}, 't')\n", True),
             ("another use in act (granted)", head + "    road_relief.granted('p', 'c')\n", True),
             ("the call not made (allowed named, not called)", "def act(ws):\n    from engine import road_relief\n"
                                                               "    f = road_relief.allowed\n    f(ws, 'p', {}, 't')\n", True))
    reader = head + "def resolve(ws):\n    from engine import road_relief, road_rescue\n"
    cases += (("a reader's import and its one reading function (S4)", reader + "    road_relief.granted('p', 'c', 't')\n", False),
              ("a reader asking the check (S4)", reader + "    road_relief.allowed(ws, 'p', {}, 't')\n", True),
              ("a reader reading through another function (S4)", reader + "    road_relief.held(None, 'p', 'c')\n", True))
    for what, source, fails in cases:
        got = stray_uses(source, "engine/act.py", {("engine/act.py", "act")})
        check(bool(got) == fails, f"the scan, planted in engine/act.py: {what} {'fails' if fails else 'passes'} ({got})")
    users = []
    for f in game_sources():
        if f.as_posix() != "engine/road_relief.py":
            users += [f"{f.as_posix()}:{line} {why}" for line, why in stray_uses(f.read_text(encoding="utf-8"), f.as_posix())]
    check(not users, f"only {sorted(CALLERS)} use the relief check, each calling road_relief.allowed exactly once, and only the "
                     f"readers {sorted(READERS)} read a verdict given ({users})")


def guarded(name, fn):
    """A section that raises is one failed check, so the rest still run and report."""
    try:
        fn()
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(False, f"{name} ran to its end ({type(e).__name__}: {str(e)[:160]})")


def main():
    if road_relief is not None:
        controlled.verify_profile()
        controlled.prepare()
        for name, fn in (("verdicts", verdicts), ("request", request_shape), ("system", system_prompt), ("conditions", conditions_stop),
                         ("means", means_caps), ("native", native_stop), ("axle", axle_stop), ("scan", callers_only)):
            guarded(name, fn)
    guarded("data", data)
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
