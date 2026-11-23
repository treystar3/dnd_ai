"""(f807) A rewrite is optional: when the second call of voice.fresh fails, the checked draft stands.
fresh() asks for a rewrite only when a draft is stale, leans on worn words or puts words in someone's mouth. That call had no guard, so a
model that raised, a budget that refused, or an answer that failed its contract threw away a draft that had passed every check. Now every
failure of the rewrite (an LLMError of any kind, the budget's included) leaves the draft, files a turn-log rewrite row shown as 'draft',
and is no written fallback: nothing is added to FALLBACKS and no refusal says one was used. An Interrupt still passes through.
Covered by task name and contract: a narrator passage (narrate, combat_opening), a fight telling (combat_narrate), a frame
(dialogue_frame). combat_aftermath goes through the same fresh() and is not run on its own. The turn-log row says cause 'failed'; the
f384 case (a rewrite thrown away for losing a blow's marker) carries no cause."""
import json, sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 7))
simlib.quiet_console()
import config
from engine import budget, refusals, turnlog
from engine.budget import BudgetSpent
from llm import gateway as gw
from llm.errors import Cancelled, LLMError
from llm.contracts import DialogueFrame, Narration
from scenes import voice

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

STALE = "The air hangs heavy over the yard and a crow lifts from the wall."
GOOD = "A crow lifts from the wall as you cross the yard."
CALLS = []                                      # what each model call was asked and given


def model(script):
    """A chat function: each call takes the next step of the script, a dict (the answer) or an exception (raised)."""
    steps = list(script)
    def chat(**k):
        step = steps.pop(0) if steps else {"text": GOOD}
        CALLS.append(k["messages"][-1]["content"])
        if isinstance(step, BaseException):
            raise step
        import types
        body = step.get(k["plain"], "") if k.get("plain") else json.dumps(step)
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=body))
    return chat


def rows():
    out = []
    real = turnlog.rewrite
    turnlog.rewrite = lambda task, why, kept, cause="": out.append((task, kept, cause))
    return out, lambda: setattr(turnlog, "rewrite", real)


def run(label, task, schema, draft, script, fields=("text",), want=None, raises=None, before=None, **kw):
    gw.FALLBACKS.clear(); refusals.SESSION.clear(); CALLS.clear()
    held = simlib.stand_in(chat=model([draft] + script))
    filed, restore = rows()
    if before:
        before()
    got, err = None, None
    try:
        got = voice.fresh(task, "sys", "req", schema, [], fields=fields, worn=[], said=kw.get("said"))
    except BaseException as e:                  # an Interrupt is a BaseException too
        err = e
    finally:
        restore(); held()
        budget.allow = REAL_ALLOW
    if raises is not None:
        check(f"{label}: the error passes through", isinstance(err, raises), repr(err))
        return
    check(f"{label}: no error climbs out", err is None, repr(err))
    check(f"{label}: the draft is what is returned", got is not None and all(getattr(got, f) == draft.get(f, "") for f in fields),
          got)
    check(f"{label}: the turn log says the draft was read and the rewrite failed", filed == [(task, "draft", "failed")], filed)
    check(f"{label}: no written fallback was counted", gw.FALLBACKS == [], gw.FALLBACKS)
    check(f"{label}: no refusal says a fallback was used",
          not [r for r in refusals.SESSION if "fallback" in r.get("why", "")], refusals.SESSION)
    if "budget" not in label:
        check(f"{label}: the rewrite was asked", any("YOUR DRAFT" in c for c in CALLS), len(CALLS))


REAL_ALLOW = budget.allow
down = ConnectionError("the server fell over")

# every cause, on a passage that is stale
run("narrate, the call raises", "narrate", Narration, {"text": STALE}, [down, down, down])
run("narrate, the answer fails its contract", "narrate", Narration, {"text": STALE}, [{"nope": 1}, {"nope": 2}, {"nope": 3}])
run("combat_opening, the call raises", "combat_opening", Narration, {"text": STALE}, [down, down, down])


def spent():                                    # the budget lets the draft's call through and refuses the next
    n = {"n": 0}
    def allow(task, chars=0):
        n["n"] += 1
        if n["n"] > 1:
            raise BudgetSpent(task, "the turn's budget is spent")
    budget.allow = allow


run("combat_narrate, the budget refuses the rewrite", "combat_narrate", Narration, {"text": STALE}, [], before=spent)

# a frame: two fields, and the check on its answer
frame = {"before": "A crow lifts from the wall.", "after": "The air hangs heavy over the yard."}
head = {"before": "BEFORE: ALREADY SHOWN HERE", "after": "Quiet."}
run("dialogue_frame, the answer fails its contract", "dialogue_frame", DialogueFrame, frame, [head, head, head],
    fields=("before", "after"))
run("dialogue_frame, the call raises", "dialogue_frame", DialogueFrame, frame, [down, down, down], fields=("before", "after"))

# the other triggers of a rewrite, not only stale phrasing: words put in someone's mouth
said = {"text": 'The woodcutter looks up. "The wolves took three sheep last week," he says.'}
run("narrate, words in someone's mouth, the call raises", "narrate", Narration, said, [down, down, down], said="ask about the wolves")

# a rewrite that works still replaces the draft, and a draft with nothing to rewrite is untouched
gw.FALLBACKS.clear(); CALLS.clear()
held = simlib.stand_in(chat=model([{"text": STALE}, {"text": GOOD}]))
r = voice.fresh("narrate", "sys", "req", Narration, [], worn=[])
held()
check("a rewrite that succeeds is still the one shown", r.text == GOOD and len(CALLS) == 2, (r.text, len(CALLS)))
CALLS.clear()
held = simlib.stand_in(chat=model([{"text": GOOD}]))
r = voice.fresh("narrate", "sys", "req", Narration, [], worn=[])
held()
check("a clean draft is asked for once", r.text == GOOD and len(CALLS) == 1, len(CALLS))

# a stop on purpose is not a failed rewrite
run("narrate, an Interrupt out of the rewrite", "narrate", Narration, {"text": STALE}, [Cancelled("stopped")], raises=Cancelled)

# a failure of the draft itself is still the caller's to meet (nothing is checked yet, so there is no draft to keep)
gw.FALLBACKS.clear()
held = simlib.stand_in(chat=model([down, down, down]))
err = None
try:
    voice.fresh("narrate", "sys", "req", Narration, [], worn=[])
except LLMError as e:
    err = e
held()
check("a draft that fails still raises, and is a written fallback", err is not None and gw.FALLBACKS == ["narrate"], (err, gw.FALLBACKS))

print("\n%d failed" % len(bad) if bad else "\nall passed")
sys.exit(1 if bad else 0)
