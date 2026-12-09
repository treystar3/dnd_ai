"""(f892) A stand-in line tells an act, never a holding or a presence that may have ended (docs/design/77_engine_fault_fixes.md, fault 6,
f892; the owner's Q33 and Q35, 2026-12-07). A stand-in (engine/failures.py stood_lines) is shown in place of a passage that was lost, after
a passage the engine judged to contradict a refused transfer, at the next load for an operation never shown, and in a trade's receipt:
each moment a claim that something is held, here or so now may already be false ("You're carrying the lantern now. You set down the
lantern.").
Held here:
- the shown kinds: a scan of the game's files for every ledger.add with facts, every purse.move with facts (its kind read from
  purse.yaml's whys), every operation.transfer with a row, and the kinds drawn directly (stood_lines given a row written in place);
  that set equals this test's list, so a writer that starts showing a new kind fails here until its lines pass; a call the scan cannot
  read (a ** splat of a name or an attribute) is listed by name;
- every line of a shown kind holds none of the words of a present claim (placeholders aside; "that's" in two lines, by name);
- failures.py's own checks pass, line_voice_712 passes, every filled line starts with a capital (a lower-case {who} included), and a
  done clause stays lower case inside a part_stood line;
- through the real paths: "pick up the lantern and set it down" with the line's passage lost, a pick-up whose later step is refused
  (show_conflict), the next load's recovery of an arrival and a matter's moment, a court messenger's arrival, and stub_short's moved line.
Run: python tools/sim/stood_acts_892_test.py"""
import ast
import re
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import yaml
import simlib

stub = simlib.Stub("warrior", 892)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False
from engine import actor, failures, ledger, objects
from game_files import game_files

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


# ---------------------------------------------------------------- the shown kinds, by a scan
FACT_KINDS = ["arrived", "carried", "changed", "found", "gained", "happened", "left", "paid", "put_away"]   # written with facts, shown at any moment
DIRECT_KINDS = ["moved", "not_done"]                                     # drawn from a row written in place, shown only at the moment
KINDS = sorted(FACT_KINDS + DIRECT_KINDS)
# calls the scan cannot read: a ** splat of a name or an attribute may carry `facts`; each is read by hand and carries none
UNREADABLE = {
    ("engine/observation_answers.py", "happened"): "**beat.sighting: a sighting's own fields, no facts",
    ("engine/results.py", "?"): "(c268) the declared result's own helper: its kind is its caller's, read where results.result is called",
    ("scenes/inventory_actions.py", "gained"): "**fields: the lots of a gain, no facts (its stand-in comes by the transfer's row)",
    ("scenes/inventory_actions.py", "given"): "**receipt: the item and its count, no facts",
    ("scenes/part_actions.py", "found"): "**audience: who may see a clue, no facts",
    ("scenes/party_actions.py", "tended"): "**receipt: the healer, no facts",
}
WHYS = yaml.safe_load(Path("data/rules/purse.yaml").read_text(encoding="utf-8"))["whys"]


def const(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def readable_splat(node):
    """A ** splat the scan can read: a dict written out, or one chosen between dicts written out."""
    if isinstance(node, ast.Dict):
        return not any(k is None for k in node.keys)
    if isinstance(node, ast.IfExp):
        return readable_splat(node.body) and readable_splat(node.orelse)
    return False


def row_kind(fn, name):
    """The kind of the row a name is given in its own function (`row = ledger.add("carried", ...)`), or None."""
    for n in ast.walk(fn) if fn is not None else ():
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets) \
                and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) == "ledger.add" and n.value.args:
            return const(n.value.args[0])
    return None


def scan(sources):
    """(kinds, unreadable, direct): the kinds a stand-in can be drawn for, by ledger.add with facts, purse.move with facts and
    operation.transfer with a row; the calls not readable as (path, kind); and the kinds drawn directly from a row written in place."""
    kinds, unread, direct = set(), set(), set()
    for path, src in sources.items():
        tree = ast.parse(src)
        parents = {}
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(fn):
                    parents[id(n)] = fn                      # the innermost function wins: ast.walk goes outside in
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            callee, kw = ast.unparse(n.func), {k.arg: k.value for k in n.keywords if k.arg}
            if (callee.endswith("ledger.add") or callee.endswith("results.result")) and n.args:
                kind = const(n.args[0])
                if len(n.args) > 1 or "facts" in kw:
                    if kind:
                        kinds.add(kind)
                    elif path != "engine/purse.py":
                        unread.add((path, "?"))
                elif kind and any(k.arg is None and not readable_splat(k.value) for k in n.keywords):
                    unread.add((path, kind))
            elif callee == "purse.move" and "facts" in kw:
                why = const(n.args[2]) if len(n.args) > 2 else None
                if why in WHYS:
                    kinds.update(WHYS[why].values())
                else:
                    unread.add((path, "paid?"))
            elif callee.endswith("operation.transfer"):
                row = n.args[3] if len(n.args) > 3 else kw.get("row")
                if row is not None:
                    kind = row_kind(parents.get(id(n)), row.id) if isinstance(row, ast.Name) else None
                    if kind:
                        kinds.add(kind)
                    else:
                        unread.add((path, "transfer"))
            elif callee.endswith("stood_lines") and n.args and isinstance(n.args[0], ast.List):
                for d in n.args[0].elts:
                    if isinstance(d, ast.Dict):
                        for k, v in zip(d.keys, d.values):
                            if const(k) == "kind" and const(v):
                                direct.add((path, const(v)))
    return kinds, unread, direct


EXAMPLE = '''
def f(ledger, purse, operation, x):
    ledger.add("a_kind", {"what": x}, say="s")
    ledger.add("b_kind", facts={"what": x})
    ledger.add("c_kind", say="no facts", **x.fields)
    ledger.add("d_kind", say="no facts", **({"of": x} if x else {}))
    purse.move(x, 1, "price", facts={"who": x})
    row = ledger.add("e_kind", say="s")
    operation.transfer(x, "in", "y", row)
    failures.stood_lines([{"kind": "f_kind", "facts": {"what": x}}])
    results.result("g_kind", {"what": x}, of=x)
'''
ex_kinds, ex_unread, ex_direct = scan({"ex.py": EXAMPLE})
check("the scan reads a facts argument (positional or keyword), a purse.move's kind from the whys, a transfer's row, a row written in place and a declared result's kind (c268); "
      "and names a splat it cannot read", ex_kinds == {"a_kind", "b_kind", "paid", "e_kind", "g_kind"} and ex_unread == {("ex.py", "c_kind")}
      and ex_direct == {("ex.py", "f_kind")}, (ex_kinds, ex_unread, ex_direct))

GAME = {p.as_posix(): p.read_text(encoding="utf-8") for p in game_files()}
found, unread, direct = scan(GAME)
check("the kinds written with facts, by the scan of the game's files, are this test's list (a new one fails until its lines are checked)",
      sorted(found) == FACT_KINDS, (sorted(found), sorted(set(found) ^ set(FACT_KINDS))))
check("...the kinds drawn directly are a sighting's moved and the work refusal's not_done",
      sorted(direct) == [("scenes/work_actions.py", "not_done"), ("scenes/world.py", "moved")]
      and sorted({k for _, k in direct}) == DIRECT_KINDS, sorted(direct))
check("...and each call the scan cannot read is listed by name, none dead",
      unread == set(UNREADABLE), (sorted(unread ^ set(UNREADABLE))))
check("...every shown kind has lines in failures.yaml", all(k in failures.F["stood"] for k in KINDS), [k for k in KINDS if k not in failures.F["stood"]])

# ---------------------------------------------------------------- the words
BANNED = re.compile(r"\b(?:is|are|isn't|aren't|now|here|there's|here's|it's|that's|something's|you're|you've|you have|yours|"
                    r"in (?:your )?hands?|keep\b.*\bclose|has come|has gone|has been)\b", re.I)
ALLOWED = {("paid", "That's {amount} gone, paid to {who}."), ("changed", "That's {what} changed.")}


def claims(kind, line):
    """The words of a present claim in a line (its placeholders aside), unless the line is one allowed by name."""
    if (kind, line) in ALLOWED:
        return []
    return BANNED.findall(failures.PLACEHOLDER.sub(" ", line))


off = [(k, l, claims(k, l)) for k in KINDS for l in failures.F["stood"][k] if claims(k, l)]
check("no line of a shown kind holds a word of a present claim (is, are, now, here, it's, you're, in hand, has come ...)", not off, off)
for k, l in ALLOWED:
    check(f"...the allowed line is there, in {k}: {l}", l in failures.F["stood"][k], failures.F["stood"][k])
check("the lines of the fence's own check hold: a present claim is found", claims("carried", "You're carrying {what} now.") == ["You're", "now"]
      and claims("paid", "That's {amount} gone, paid to {who}.") == [] and claims("moved", "You make it to {what}.") == []
      and claims("carried", "In your hands: {what}.") and claims("carried", "You keep {what} close.") and claims("carried", "You've got {what} in hand now."))
check("failures.py's own checks pass (six lines each, all different, known placeholders, no dash)", failures.problems() == [] and failures.clause_problems() == [],
      (failures.problems(), failures.clause_problems()))
check("...six lines and the same placeholders in each shown kind, and arrived keeps three with only {who}",
      all(len(failures.F["stood"][k]) == 6 for k in KINDS) and sum(failures._placeholders(l) == {"who"} for l in failures.F["stood"]["arrived"]) >= 3,
      {k: len(failures.F["stood"][k]) for k in KINDS})
out = subprocess.run([sys.executable, "tools/sim/line_voice_712_test.py"], capture_output=True, text=True, encoding="utf-8",
                     env={**__import__("os").environ, "PYTHONUTF8": "1"})
check("line_voice_712 passes (no semicolon, no word of the telling)", out.returncode == 0, out.stdout[-600:])

# ---------------------------------------------------------------- the capital letter
PICK = [0]


def pinned(key, lines_, rng):
    """failures._pick_from pinned: the PICK[0]th line of the list (so each line of a kind is drawn in turn)."""
    return lines_[PICK[0] % len(lines_)]


real_pick = failures._pick_from
failures._pick_from = pinned
FACT_SETS = [{"what": "the lantern", "who": "a messenger from Varn", "amount": "12 copper"}, {"what": "a rope", "who": "the smith", "amount": "3 silver"}]
low, drawn = [], set()
for key, lines_ in {**{f"stood.{k}": v for k, v in failures.F["stood"].items()}, **{k: failures.F[k] for k in failures.STAND_INS}}.items():
    allowed = failures.STOOD_PLACEHOLDERS if key.startswith("stood.") else failures.STAND_INS[key]
    for i in range(6):
        PICK[0] = i
        for f in FACT_SETS:
            given = f if key.startswith("stood.") else {**failures.FACTS, **f}
            got = failures._fill(key, [l for l in lines_ if failures._placeholders(l) <= set(given)], given, None)
            drawn.add(key) if got else None
            if got and not got[:1].isupper():
                low.append((key, got))
check("every filled line starts with a capital, a lower-case {who} ('a messenger from Varn') included", not low, sorted(set(low))[:6])
check("...and every list was drawn from (each stand-in list, each kind)", drawn == {f"stood.{k}" for k in failures.F["stood"]} | set(failures.STAND_INS),
      sorted(({f"stood.{k}" for k in failures.F["stood"]} | set(failures.STAND_INS)) - drawn))
PICK[0] = 0
did = [failures.done_clause(k, {"who": "the clerk", "what": "a rope", "where": "the hall", "act": "sing"}) for k in failures.F["done"]]
miss = [failures.missed_clause(k, {"who": "the clerk", "what": "a rope", "where": "the hall", "act": "sing"}) for k in failures.F["missed"]]
check("the done and missed clauses stay lower case (they are spliced after 'you' and joined by ', then ')",
      all(c and c[:1].islower() for c in did + miss), [c for c in did + miss if not c or not c[:1].islower()])
line = failures.part_stood("walked to the hall, then looked around", "speak with the clerk", None)
check("...a done clause stays lower case inside a part_stood line, whole", "walked to the hall, then looked around" in line and "speak with the clerk" in line, line)
failures._pick_from = real_pick

# ---------------------------------------------------------------- the real paths
g = simlib.campaign("stood_acts_892", seed=892, location="parth", minutes=600)
ws, store = g.scene, g.store
ws.enter("parth")
ws.wildlife = None
ws.maybe_encounter = lambda *a, **k: False
real_chat = simlib.below().chat
LOST = {"on": False}


def chat(**k):
    if LOST["on"] and k["format"].get("title") == "Narration":
        raise ConnectionError("the model server cannot be reached")
    return real_chat(**k)


held = simlib.stand_in(chat=chat, embed=None)


def narrated():
    return [t for k, t in SHOWN if k == "narrate"]


def draws(i):
    PICK[0] = i
    failures._pick_from = pinned


def undraw():
    failures._pick_from = real_pick


# ---- "pick up the lantern and set it down", the line's passage lost
here = ws.player.location
seen_c, seen_l, both = [], [], True
for i in range(6):
    with ws.operation("test", "a lantern"):
        objects.make(store, here, "a lantern", "", minute=ws.minutes)
    stub.plan = [{"kind": "pick_up", "item": "lantern"}, {"kind": "drop", "item": "lantern"}]
    LOST["on"] = True
    draws(i)
    del SHOWN[:]
    ok = ws.turn("I pick up the lantern and set it down.")
    undraw()
    LOST["on"] = False
    lines = narrated()
    carried = [failures.F["stood"]["carried"][i].format(what="the lantern")]
    left = [failures.F["stood"]["left"][i].format(what="the lantern")]
    seen_c.append(carried[0] in lines)
    seen_l.append(left[0] in lines)
    wrong = [t for t in lines if BANNED.search(t) and "lantern" in t]
    check(f"pick up the lantern and set it down, passage lost, line {i + 1}: the carried and the left line are shown, none with the lantern in hand",
          ok is True and carried[0] in lines and left[0] in lines and not wrong, (ok, lines, wrong))
    stub.plan = None
    for e in objects.here(store, here):
        if "lantern" in e.name:
            objects.change(store, e, "gone", ws.minutes, "tidied")

# ---- a pick-up from the ground whose later step is refused: show_conflict shows a gained line, in the new words
from engine import inventory as inv
real_narr = stub.a_Narration
steal_claim = "You hand the brass brooch to the guard."
stub.a_Narration = lambda u, k: {"text": steal_claim}
real_conflict, conflicts = ws.show_conflict, []


def counted(facts, passage):
    hit = real_conflict(facts, passage)
    conflicts.append(hit)
    return hit


ws.show_conflict = counted
for i in range(6):
    site = store.load_place(here)
    inv.leave_on_ground(site, inv.make_good("silverleaf"), ws.minutes)
    store.save_place(site)
    stub.plan = [{"kind": "pick_up", "item": "silverleaf", "summary": "pick up the silverleaf"},
                 {"kind": "give", "item": "brass brooch", "summary": "give the brass brooch to the guard"}]
    draws(i)
    del SHOWN[:]
    del conflicts[:]
    ws.turn("I pick up the silverleaf and give my brass brooch to the guard.")
    undraw()
    lines = narrated()
    want = failures.F["stood"]["gained"][i].format(what="silverleaf")
    wrong = [t for t in lines if "silverleaf" in t.lower() and BANNED.search(t)]
    check(f"a pick-up whose later step is refused, line {i + 1}: show_conflict shows the gained line, none that has it in the pack now",
          True in conflicts and want in lines and steal_claim not in lines and not wrong, (conflicts, lines, want, wrong))
    stub.plan = None
    ws.player.character.inventory = [x for x in ws.player.character.inventory if x.good != "silverleaf"]
    store.save_player(ws.player)

ws.show_conflict = real_conflict

# ---- the next load: an arrival and a matter's moment, as acts
from core.interrupts import Interrupt
from engine import court
stub.a_Narration = real_narr


def with_rows(intent, text):
    ledger.add("arrived", facts={"who": "a messenger from Varn"}, of=ws.acting, say="A messenger from Varn found the player.")
    ledger.add("happened", facts={"what": "The market at Parth"}, of=ws.acting, say="Something of The market at Parth happened at Parth, in front of the player.")


real_look = ws.on_look
recovered = []
for i in range(6):
    ws.on_look = with_rows
    stub.plan = [{"kind": "look"}]
    ws.crash_after_commit = "action:look"
    try:
        ws.turn("I look around.")
    except Interrupt:
        pass
    ws.on_look = real_look
    stub.plan = None
    ws.crash_after_commit = None
    owed = len(store.unshown())
    del SHOWN[:]
    draws(i)
    ws.recover_unshown()
    undraw()
    lines = narrated()
    fit = [l for l in failures.F["stood"]["arrived"] if failures._placeholders(l) <= {"who"}]
    arrival = fit[i % len(fit)]
    moment = failures.F["stood"]["happened"][i]
    said = arrival.format(who="a messenger from Varn")
    want_a, want_h = said[:1].upper() + said[1:], moment.format(what="The market at Parth")
    check(f"the next load shows an arrival and a matter's moment as acts, line {i + 1}",
          owed and want_a in lines and want_a[:1].isupper() and want_h in lines and not claims("arrived", arrival) and not claims("happened", moment),
          (owed, lines, want_a, want_h))

# ---- a court messenger's arrival line starts with a capital
from engine import pulse
ws.enter("lethoria")
ws.enter("lethoria_palace")
monarch = next((n for n in ws.residents if n.role == "monarch"), None)
ledger.begin()
sent = court.summon(ws, monarch, {"title": "The silver-wire shortage"}) if monarch else None
row = [r for r in ledger.this_turn() if r["kind"] == "arrived"]
drew = []
for i in range(6):
    draws(i)
    drew += failures.stood_lines(row[-1:]) if row else []
    undraw()
check("a court messenger's arrival, drawn through stood_lines line by line, starts with a capital (who is 'a messenger from ...')",
      sent and row and row[-1]["facts"]["who"].startswith("a messenger from") and len(drew) == 6
      and all(l[:1].isupper() and "messenger from" in l for l in drew), (sent, row[-1:] if row else row, drew))

# ---- stub_short's recorded moved line is unchanged
golden = Path("data/replay/sessions/stub_short/turns.jsonl").read_text(encoding="utf-8")
check("stub_short's recorded moved line is still the second line of moved, unchanged", "You make your way to the deep hollow." in golden
      and failures.F["stood"]["moved"][1].format(what="the deep hollow") == "You make your way to the deep hollow.",
      failures.F["stood"]["moved"])
held()
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), bad if bad else "", file=sys.__stdout__)
sys.exit(1 if bad else 0)
