"""(f849) The audit is shown the plan whole (docs/design/42 step 1h, row H7; the owner's decision of 2026-11-25).

data/rules/interpret.yaml audit_sees_whole_plan ships on: the compare call's request holds a step's speech and its summary uncut, where it
cut each at 80 characters. The key stays in the file (the control, off, is still to be measured in doc 42's session 1); set off by hand,
the request is cut as it was.
Held, through the real turn and the shipped data: a speech of over 80 characters reaches the request whole; a summary of over 80 does
too (a step of another kind); doc 46's own evidence shape, a line of over 80 characters of speech with a purchase in the same plan.
The bound, now that the cut is gone: the typed line is cut at 2000 characters, at the window's door and (f849) at the terminal's, from one
number (core/typed.py LINE_MAX); the plan and its reader have ceilings in interpret.yaml. The contract gives a step's speech and
summary no length. The world's repairs run BEFORE the audit and two fill an empty summary with the whole typed line
(scenes/plan_repairs.py, fishing and a climb), so each step can carry 2000 more characters. The key also lengthens two other
things, checked here: on a "no" the second reading's request carries `described` whole in its hint, and the turn log's `described`.
Each is priced with engine/budget.py estimate, the project's own measure, and must stay under the budget's floor_seconds.
Run: python tools/sim/whole_plan_849_test.py"""
import builtins
import json
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
import config
from pathlib import Path
from core import typed
from engine import budget, candidates, intent_audit as ia
import ui.console as console
from ui.gui import server
from llm import runtime
from llm.contracts import ActionIntent, ActionPlan
from scenes import audit_actions

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


KEY = "audit_sees_whole_plan"
SHIPPED = candidates.I.get(KEY)
check("the key is read as the data file ships it (no hand setting in the checks that follow)", SHIPPED is True and ia.sees_whole_plan() is True, SHIPPED)

SPEECH = ("Then amend it on your own authority. I walked past the Greywood edge this morning and counted tracks of at least nine "
          "wolves, not three. Raise the pay, and do it before the bell.")
TAIL = "do it before the bell."
SUMMARY = "Waiting here by the clerk's desk until the contract has been amended and the pay raised, as the wolves counted at the Greywood edge demand."
STAIL = "the wolves counted at the Greywood edge demand."
assert len(SPEECH) > 80 and len(SUMMARY) > 80 and TAIL not in SPEECH[:80] and STAIL not in SUMMARY[:80]

# ---------------------------------------------------------------- the turn, the reader and the audit's compare answered as scripted
ASKED: list = []
PLANS: list = []
real_plan = stub.a_ActionPlan
SEEN: list = []                                                     # the initial and audit-revised requests, system prompt included
READS: list = []                                                    # (c160) Track independent current-input checks separately.
VERDICT = [True, "it matches"]
MEANING = ["They want to do what they said."]


def a_plan(u, k):
    independent = "repeat_clause" in k["format"]["properties"]
    READS.append("current" if independent else "context")
    if not independent:
        SEEN.append(ws.last_interpret["chars"])
    index = len(SEEN) - 1
    return {"actions": PLANS[index]} if 0 <= index < len(PLANS) else real_plan(u, k)


stub.a_ActionPlan = a_plan
stub.a_AuditVerdict = lambda u, k: ASKED.append(u) or {"matches": VERDICT[0], "reason": VERDICT[1]}
stub.a_AuditMeaning = lambda u, k: {"meaning": MEANING[0]}
config.AUDIT_ENABLED = True
g = simlib.campaign("whole_plan_849", cls="warrior", seed=849, location="parth", minutes=1500)
ws = g.scene
ws.enter("parth")
config.TURN_LOG_PATH = str(simlib.saves_path("whole_plan_849", "turns.jsonl"))
herbalist = next(n for n in ws.present if n.role == "herbalist")
for n in ws.present:
    v = simlib.view(n)
    v.met, v.trust = True, 60


def request_of(text, plan, again=None):
    """The compare call's request for a typed line whose first reading is `plan` (and the second reading `again`, when the audit says no),
    and the turn row's `described`."""
    PLANS[:] = [plan] + ([again] if again else [])
    ASKED.clear()
    SEEN.clear()
    READS.clear()
    shown.clear()
    ws.pending_clarify = None
    ws.halted = False
    ws.player.character.coins = 5000
    ws.store.save_player(ws.player_of(ws.acting))  # (c328) The next audited line starts from this balance.
    ws.turn(text)
    check("the audit path makes the scripted readings and each independent check follows its own reading",
          READS.count("context") == len(PLANS) and all(i and READS[i - 1] == "context" for i, read in enumerate(READS) if read == "current"),
          READS)
    PLANS[:] = []
    rows = [json.loads(l) for l in open(config.TURN_LOG_PATH, encoding="utf-8")]
    row = next((r for r in reversed(rows) if r.get("text") == text and r.get("handled_by") == "interpret"), {})
    return (ASKED[0] if ASKED else ""), row.get("described") or ""


TALK_LINE = 'I tell the clerk, "' + SPEECH + '" and I wait for his answer.'
TALK_PLAN = [{"kind": "talk", "target": herbalist.id, "speech": SPEECH}, {"kind": "wait", "wait_minutes": 10}]
req, described = request_of(TALK_LINE, TALK_PLAN)
check("as shipped: a talk step's speech of over 80 characters reaches the audit's request whole, its last words included",
      f'saying "{SPEECH.rstrip(".")}"' in req and TAIL.rstrip(".") in req, req)   # (the world's repair drops the speech's last full stop)
check("...and the turn row's `described` is the same whole description", SPEECH.rstrip(".") in described, described)

SUMMARY_PLAN = [{"kind": "wait", "wait_minutes": 10, "summary": SUMMARY}, {"kind": "look", "summary": "looking about"}]
req, described = request_of("I sit by the desk and wait for the clerk to look it over, then look about.", SUMMARY_PLAN)
check("as shipped: a step of another kind whose summary is over 80 characters reaches the request whole", f"({SUMMARY})" in req and STAIL in req, req)

SAID = ("Good morning to you. I have been walking since before dawn and I will take two of your best healing draughts, whatever "
        "they cost, for the steward's sick page.")
assert len(SAID) > 80
BUY_LINE = f'"{SAID}" I tell the herbalist, and I buy two healing draughts.'
BUY_PLAN = [{"kind": "talk", "target": herbalist.id, "speech": SAID}, {"kind": "buy", "target": herbalist.id, "ware": "healing_draught", "count": 2}]
req, described = request_of(BUY_LINE, BUY_PLAN)
check("doc 46's evidence shape, over 80 characters of speech with a purchase in the plan: the request holds the speech whole and the buy",
      f'saying "{SAID.rstrip(".")}"' in req and "buy aimed at" in req and "healing_draught" in req and "steward's sick page" in req, req)

# ---------------------------------------------------------------- the key off by hand: the control still cuts at 80
candidates.I[KEY] = False
try:
    req, described = request_of(TALK_LINE, TALK_PLAN)
    check("key off by hand: the request holds the first 80 characters of the speech and not its last words",
          f'saying "{SPEECH[:80]}"' in req and f'saying "{SPEECH}"' not in req and TAIL not in req.split("PLAN:")[1], req)
    req, described = request_of("I sit by the desk and wait for the clerk to look it over, then look about.", SUMMARY_PLAN)
    check("...and the first 80 characters of the summary", f"({SUMMARY[:80]})" in req and f"({SUMMARY})" not in req, req)
finally:
    candidates.I[KEY] = SHIPPED
check("...and the key is back as shipped", ia.sees_whole_plan() is True)

# ---------------------------------------------------------------- the bound
check("the typed line is cut at one number, core/typed.py LINE_MAX, which the window's door and the terminal's ask both read",
      typed.LINE_MAX == 2000 and server.LINE_MAX is typed.LINE_MAX and console.LINE_MAX is typed.LINE_MAX, typed.LINE_MAX)
real_input = builtins.input
builtins.input = lambda prompt="": "x" * 2600
try:
    taken = console.Stdout().ask(main=True)
finally:
    builtins.input = real_input
check("...and the terminal cuts a longer line at it, as the window does (2600 typed, 2000 taken)", len(taken) == typed.LINE_MAX, len(taken))
TYPED_CAP = typed.LINE_MAX
STEP_LIMIT = candidates.I["actions_per_line"]
check("a plan keeps at most the configured number of steps", len(ActionPlan(actions=[ActionIntent(kind="look", summary=str(i)) for i in range(STEP_LIMIT + 1)]).actions) == STEP_LIMIT)
check("a step's speech and summary have no length of their own in the contract",
      all(not getattr(f, "metadata", None) for f in (ActionIntent.model_fields["speech"], ActionIntent.model_fields["summary"])))
READER_TOKENS = candidates.I["plan_answer_tokens"]
CPT = float(budget.B["chars_per_token"])
ROOM = int(READER_TOKENS * CPT)
check("the reader's answer is bounded within the supported slot", 0 < READER_TOKENS <= runtime.largest_answer())
FLOOR = budget.Budget().floor
MEANING_MAX = 120 * int(CPT)                                        # the meaning call's own answer cap (scenes/audit_actions.py)
WHY_MAX = 160 * int(CPT)                                            # the compare call's answer cap, the reason in the second reading's hint
check("the audit's two answers are capped too (meaning 120 tokens, compare 160)", "max_tokens=120" in Path("scenes/audit_actions.py").read_text(
    encoding="utf-8") and "max_tokens=160" in Path("scenes/audit_actions.py").read_text(encoding="utf-8"))
check("the audit's compare is a required task of the table: the budget gates it by seconds left, never by prompt size",
      budget.need("audit_compare") == "required")


def padded(steps: list, room: int) -> list:
    """The steps' own text fields (speech, summary) lengthened so the reader's whole answer, as JSON, is exactly `room` characters."""
    out = [dict(s) for s in steps]
    for _ in range(3):
        have = len(json.dumps(out, separators=(",", ":")))
        slots = [(s, f) for s in out for f in ("speech", "summary") if f in s]
        for s, f in slots:
            s[f] = s[f] + "." * ((room - have) // len(slots))
    last_s, last_f = [(s, f) for s in out for f in ("speech", "summary") if f in s][-1]
    last_s[last_f] += "." * (room - len(json.dumps(out, separators=(",", ":"))))
    return out


def priced(label, text, plan_dicts, verdict_why="w" * WHY_MAX):
    """Through the real turn: the first reading `plan_dicts` (the world's repairs run before the audit), the audit's 'no' with the longest
    reason, and a second reading. What the compare call and the second interpret request hold, priced with the budget's own estimate."""
    VERDICT[:] = [False, verdict_why]
    MEANING[0] = "m" * MEANING_MAX
    got, described = request_of(text, plan_dicts, again=[{"kind": "wait", "wait_minutes": 5}])
    VERDICT[:] = [True, "it matches"]
    MEANING[0] = "They want to do what they said."
    compare_chars = len(audit_actions.COMPARE_SYSTEM) + len(got)
    second_chars = SEEN[-1] if len(SEEN) > 1 else 0
    c1, c2 = budget.estimate("audit_compare", compare_chars), budget.estimate("interpret_action", second_chars)
    print(f"     {label}: typed {len(text)}, described {len(described)}; compare prompt {compare_chars} chars, {c1:.1f} s; second reading's request "
          f"{second_chars} chars (first reading's {SEEN[0]}), {c2:.1f} s; floor {FLOOR:.0f} s", file=sys.__stdout__)
    return got, described, compare_chars, second_chars, c1, c2


# The whole answer filled to its configured ceiling.
mine = herbalist.id
LINE = ("I tell the herbalist what I think of the wolves, and I look around. " * 40)[:TYPED_CAP]
READER = padded([{"kind": "talk", "target": mine, "speech": "s"}, {"kind": "look", "summary": "u"},
                 {"kind": "talk", "target": mine, "speech": "t", "summary": "v"}], ROOM)
check("the reader's longest answer fills the configured room", len(json.dumps(READER, separators=(",", ":"))) == ROOM,
      len(json.dumps(READER, separators=(",", ":"))))
got, described, cc, sc, c1, c2 = priced("the reader alone", LINE, READER)
check("the reader's longest answer is described whole through the real turn, and the audit's request and the second reading's both price "
      "under the floor", all(s[f] in got for s in READER for f in ("speech", "summary") if f in s and s[f].count(".") > 100) and max(c1, c2) < FLOOR,
      (cc, sc, c1, c2))

# the world's repairs fill an empty summary with the whole typed line (scenes/plan_repairs.py: fishing, and a climb to something high),
# before the audit is shown the plan: each step carries the line and the reader's tokens as well in its speech
FISH = ("I fish in the slow brown river for my supper, " * 60)[:TYPED_CAP]
assert len(FISH) == TYPED_CAP
FISH_PLAN = padded([{"kind": "search", "seek": "fish", "item": f"rod{i}", "speech": f"{i}"} for i in range(STEP_LIMIT)], ROOM)
real_repair = ws.repair
FILLED: list = []


def noting_repair(text, plan):
    out = real_repair(text, plan)
    FILLED.append([len(a.summary or "") for a in out])
    return out


ws.repair = noting_repair
got, described, cc, sc, c1, c2 = priced("repair-filled summaries", FISH, FISH_PLAN)
ws.repair = real_repair
lines = described.splitlines()
check("each distinct fishing step carries the whole typed line through its repair",
      FILLED and FILLED[0] == [TYPED_CAP] * STEP_LIMIT, FILLED)
check("the audit sees each individual speech and reconstructs every repaired summary exactly",
      len(lines) == STEP_LIMIT and lines[0].endswith(f"({FISH})") and all(line.endswith("(same summary as step 1)") for line in lines[1:])
      and all(s["speech"] in line for s, line in zip(FISH_PLAN, lines)), len(described))
check("...the compare request holds all of it whole, and is priced under the floor by the budget's own estimate", described in got and c1 < FLOOR, (cc, c1))
check("...the second reading's request (the hint carries `described` whole on a 'no') is priced under the floor, and is longer than the first reading's",
      0 < c2 < FLOOR and sc > SEEN[0], (sc, SEEN[0], c2))
check("...and the third-person description in the turn log matches what the audit saw", described == got.split("\nPLAN:\n")[1].split("\nTHINGS TO WATCH:")[0])

stub.a_ActionPlan = real_plan
print(f"\n{len(bad)} failed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
