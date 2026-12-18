"""(f806) The purse check reads what came and what left from the input's own rows (docs/design/38_one_purse.md f806; docs/design/40 step 0;
the owner on 2026-11-22: "Yes keep the facts half"). f797 compared the purse with what it was when the input began, so a line that sold
for a silver and bought for a silver read as one in which no coin moved, and its passage was read and could be sent back; and a passage
asked outside its operation (a frame after a gift) was read after the stand-down had put the coin back. Since every coin move is a row
(f802 to f805), the input's rows say what came and what left. Reading each direction in the prose was set aside (doc 40).
Held here: the rows give what came and what left, by each row's kind for its reason (a wager won comes in, one lost goes out; a thing
handed over is no coin); a line in which coin moved either way is not read, even when what came and what left are equal; a line in
which none moved is read as f797 read it; only the input's own rows count, of the character acting (rows from before it, another's,
and a rolled-back operation's do not), a whole rollback leaves no count past the rows, and a typed line's turn reads its own
record from its first row; a call asked outside its operation is read against the coin its operation moved.
Run: python tools/sim/coin_direction_806_test.py"""
import json
import sys
import types
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
import ui.console as uc
uc.put("ledger", lambda *a, **k: None)
from engine import ledger, purse

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


# ---- what the rows say came and left
ROWS = [{"kind": "paid", "why": "price", "amount": 120, "of": "player"},
        {"kind": "received", "why": "sale", "amount": 45, "of": "player"},
        {"kind": "given", "to": "m", "say": "The player has handed Wenna the coat; it is theirs now."},   # a thing: no coin
        {"kind": "gained", "item": "x"}]
check("the rows give what came and what left", purse.flows(ROWS) == (45, 120), purse.flows(ROWS))
check("a wager won comes in, one lost goes out", purse.flows([{"kind": "received", "why": "wager", "amount": 60},
                                                             {"kind": "paid", "why": "wager", "amount": 25}]) == (60, 25), "")
check("no rows, nothing either way", purse.flows([]) == (0, 0), purse.flows([]))

# ---- the passage against them, through the gateway
from llm import gateway                                          # noqa: E402
from llm.contracts import Narration                              # noqa: E402
SEEN, ANSWERS = [], []


def answer(**k):
    SEEN.append(k)
    text = ANSWERS.pop(0) if ANSWERS else "You stand in the hall."
    return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=json.dumps({"text": text})))


held = simlib.stand_in(chat=answer)
FLOWS = {"by": (0, 0)}
purse.use(lambda: FLOWS["by"])
PLAIN = "You look round the room."
HAND = "You hand over a silver, and she presses a silver back into your palm with a wink."


def told(text, flows, task="narrate"):
    SEEN.clear()
    ANSWERS[:] = [text, PLAIN]
    FLOWS["by"] = flows
    got = gateway.generate(task, "You narrate.", "GAME EVENT: a bargain.", Narration, retries=2).text
    return "sent back" if got == PLAIN and len(SEEN) == 2 else "stands" if got == text and len(SEEN) == 1 else (got, len(SEEN))


check("a line that sold for a silver and bought for a silver is one in which coin moved: not read", told(HAND, (100, 100)) == "stands", "")
check("...where f797's purse, the same at both ends, read it", told(HAND, (0, 0)) == "sent back", "")
check("a line in which coin moved one way only is not read", told("You pocket three silver.", (0, 50)) == "stands", "")
purse.use(lambda: None)
check("outside an input nothing is read", told("You pocket three silver.", (0, 0)) == "stands", "")
purse.use(lambda: FLOWS["by"])
FLOWS["by"] = (0, 0)
check("a call made with the purse as its operation found it is read against that",
      purse.held((0, 200), lambda: told("You pocket three silver.", (0, 0))) == "stands", "")
check("...and the reading is put back after it", purse.reading() == (0, 0), purse.reading())
import threading                                                 # noqa: E402
OTHER = []
purse.held((0, 200), lambda: (t := threading.Thread(target=lambda: OTHER.append(purse.reading())), t.start(), t.join()))
check("...and another thread's call, made meanwhile, reads its own", OTHER == [(0, 0)], OTHER)
held()

# ---- the scene's own reading: this input's rows, of the one acting
g = simlib.campaign("coin_direction_806", seed=3, location="trading_square")
ws = g.scene
ws.enter("tilted_plough")
c = ws.player.character
c.coins = 10 ** 4
purse.use(ws.purse_moved)
check("outside an input, no reading", ws.purse_moved() is None, ws.purse_moved())
ledger.begin()
purse.move(c, -100, "price", say="")                              # (a command's row, left in the record: not the next input's)
with ws.input("#buy loaf", "command"):
    opening = c.coins
    check("...and a row from before the input is not this input's", ws.purse_moved() == (0, 0), ws.purse_moved())
    purse.move(c, 45, "sale", say="")
    purse.move(c, -20, "fee", say="")
    check("what came and what left in the input", ws.purse_moved() == (45, 20), ws.purse_moved())
    ledger.add("paid", amount=500, why="price", of="somebody_else", say="")
    check("...another's purse is not the acting character's", ws.purse_moved() == (45, 20), ws.purse_moved())
    ledger.rollback()                                             # a whole rollback: every row of the record goes
    c.coins = opening                                             # (c317) The fixture must undo the coin moves with their rows.
    check("...and after a whole rollback, fewer rows than the count found: read from the first", ws.purse_moved() == (0, 0),
          ws.purse_moved())
check("...and none after it", ws.purse_moved() is None, ws.purse_moved())
# a pane command leaves its rows; a typed line's turn begins its record, and every row of it is the line's
with ws.input("#buy loaf", "command"):
    for _ in range(3):
        purse.move(c, -5, "price", say="")
ws.store.save_player(ws.player_of(ws.acting))  # (c325) The pane's charges stand before the typed line begins.
SAW = []
real_take_up = ws.take_up_acts


def take_up(text):                                                # the first thing turn() does after its record begins
    purse.move(c, 30, "find", say="")
    SAW.append(ws.purse_moved())
    return real_take_up(text)


ws.take_up_acts = take_up
try:
    ws.turn("I look round.")
finally:
    ws.take_up_acts = real_take_up
check("a line's turn: its record begun, the line's first row is read, the command's rows before it are not", SAW[:1] == [(30, 0)], SAW)
with ws.input("I look round.", "line"):
    ledger.begin()
    ws._purse_at = 0
    with ws.operation("action:find", "I look round."):            # (c318) The find stands even if the purchase rolls back.
        purse.move(c, 30, "find", say="")
    try:
        with ws.operation("action:buy", "I buy a lamp."):
            purse.move(c, -10, "price", say="")
            raise RuntimeError("a step that does not stand")
    except RuntimeError:
        pass
    check("a step that is rolled back is not counted", ws.purse_moved() == (30, 0), ws.purse_moved())

# ---- a frame asked outside its operation, after a gift in it: read against the gift, not the rows its stand-down took back
held = simlib.stand_in(chat=answer)
GIFT = "You press two silver into her hand, and she nods her thanks."
with ws.input("I give her two silver.", "line"):
    ledger.begin()
    ws._purse_at = 0

    def body(op):
        # (c319) Rollback replaces the character, including between attempts.
        purse.move(ws.player_of(ws.acting).character, -200, "gift", say="")
        return gateway.generate("dialogue_frame", "You frame the talk.", "GAME EVENT: a gift.", Narration, retries=2).text
    SEEN.clear()
    ANSWERS[:] = [GIFT, PLAIN]
    op, got = ws.asked_operation("action:give", "I give her two silver.", body)
check("a frame asked outside its operation, after the gift's coin moved in it, stands as told", got == GIFT and len(SEEN) == 1,
      (got, len(SEEN), op.state))
held()
purse.use(None)

check("purse.yaml is whole", purse.problems() == [], purse.problems())
if bad:
    print(f"\nFAILED: {len(bad)}")
    sys.exit(1)
print("\nALL PASS")
