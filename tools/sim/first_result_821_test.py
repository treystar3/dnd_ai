"""(f821) When the player first learns what happened, stamped by the turn (docs/design/42 row 3e). The console cannot tell a result line
from any other note, and a harness sees no pane, so release() stamps the first thing a committed operation of the player's line hands to
the page before any prose: a result line, a refusal's note, a question, the fight pane's state. The stamp is a time in the turn's
registers (engine/actor.py Registers), the bound character's; a harness reads it with turnlog.result_fields(since, mine) into its own
row as `first_result`, from the same zero as `first_word`, with `first_result_by` saying what it was, and for the pane whether the
channel drew it (pane_drawn) or it was only handed (pane_handed). `first_word` stays the first prose. Nothing stamps when the line shows
no result before its prose, when it was not taken (its failure note is no result of a turn that happened), or from the world's own
operations.
The case that found it: a buy, its purse line before the passage. Second cases of the kind: a refusal; a question asked back; a fight's
round in the window and in the terminal; a killing blow; a line not taken; an operation that held a result and was rolled back; a line
that stood in part; an operation that asked the model outside and ran again; a pane command; the world's operations; prose first, empty
prose too; the fight's opening (the reveal); a stamp older than the harness's zero; a fault in the stamp; the readers (nightrun's row,
tools/latency.py); and a played line with the stamp and without it, the same in state and on the page.
Run: python tools/sim/first_result_821_test.py"""
import collections
import io
import sys
import time
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}   # (f845) the stand-in agrees: its default no to every plan now stands on a repeated purchase
import ui.console as uc
ORDER = []                                               # what reached the page, in order: (output, text, time handed)
PROSE = ("narrate", "say", "npc_says", "dialogue")
for _name in PROSE + ("note", "ledger", "wait", "combat_numbers", "combat_panel"):
    uc.put(_name, lambda *a, _n=_name, **k: ORDER.append((_n, (str(a[0]) if a else ""), time.time())))
DRAWS = {"pane": False}                                  # what the channel answers for the pane: drawn (a window) or not (a terminal)
uc.put("combat_state", lambda d: (ORDER.append(("combat_state", "open" if d else "close", time.time())), DRAWS["pane"])[1])
uc.put("status_block", lambda *a, **k: None)
sys.stdout = io.StringIO()
from engine import actor, combat, leveling, operation, turnlog
from scenes.combat_scene import CombatScene
from scenes.world import WorldScene

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


ASKED = []                                               # when the narrator was asked for a telling
_narr = stub.a_Narration
stub.a_Narration = lambda u, k: (ASKED.append(time.time()), _narr(u, k))[1]
FIELDS = getattr(turnlog, "result_fields", None)


def stamp():
    return getattr(actor.registers(), "first_result", None)


def fields(since, mine=None):
    return FIELDS(since, mine) if FIELDS else {}


g = simlib.campaign("first_result_821", seed=5, location="greywood", minutes=420)
ws = g.scene
leveling.level_up(ws.player.character, 5)
ws.enter("greywood")
g.store.save_player(ws.player)
MINE = actor.actor_of(ws)


BOTH = []                                                # (line, first_result, first_word as a harness would stamp it)


def played(line, plan=None):
    if plan is not None:
        stub.plan = plan
    ORDER.clear(); ASKED.clear()
    since = time.time()
    ws.play(line)
    got = fields(since, MINE)
    prose = first_prose()
    BOTH.append((line, got.get("first_result"), None if prose is None else round(prose - since, 2)))
    return since, got


def first_prose():
    return next((t for n, x, t in ORDER if n in PROSE), None)


# ---- the names the readers take
check("the row's field is named first_result, and what it was first_result_by", getattr(turnlog, "FIRST_RESULT", None) == "first_result"
      and getattr(turnlog, "FIRST_RESULT_BY", None) == "first_result_by", (getattr(turnlog, "FIRST_RESULT", None), getattr(turnlog, "FIRST_RESULT_BY", None)))
check("...and a pane is said apart as drawn by the channel or only handed to it", getattr(turnlog, "PANE_DRAWN", None) == "pane_drawn"
      and getattr(turnlog, "PANE_HANDED", None) == "pane_handed")

# ---- the case that found it: a buy, its purse line before the passage
from npc.models import NPC
herb = NPC(id="herb1", name="Tam Reed", people="human", role="herbalist", location="parth", traits=[], trust=50)
ws.store.save_npc(herb)
ws.enter("parth")
ws.present, ws.residents = [herb], [herb]
ws.player.character.coins = 100000
ws.store.save_player(ws.player)
BUY = [{"kind": "buy", "ware": "healing draught", "target": herb.id}]
since, got = played("I buy a healing draught from the herbalist.", BUY)
mark = stamp()
check("a buy: its purse line is the first result, by ledger", got.get("first_result_by") == "ledger" and isinstance(got.get("first_result"), float)
      and got["first_result"] >= 0, (got, [o[:2] for o in ORDER]))
check("...from the zero the harness gives (the line handed over), as first_word is", bool(mark) and got.get("first_result") == round(mark["at"] - since, 2),
      (mark, since, got))
check("...stamped as the line is handed, before the passage reached the page and before the narrator was asked for it",
      bool(mark) and ASKED and first_prose() is not None and mark["at"] <= ASKED[0] <= first_prose(), (mark, ASKED[:1], first_prose()))

check("a stamp older than the harness's zero (an input that never reached play) is no first result of the next line",
      fields(time.time() + 0.5, MINE) == {"first_result": None, "first_result_by": None}, fields(time.time() + 0.5, MINE))

# ---- a fault in the stamp is carried: the buy stands, the fault is written down
from engine import crashlog
real_results = turnlog.RESULTS


class Broken:
    def __contains__(self, x):
        raise RuntimeError("the stamp's table is broken")


turnlog.RESULTS = Broken()
coins0 = ws.player.character.coins
ws.present, ws.residents = [herb], [herb]
try:
    since, got = played("I buy a healing draught from the herbalist.", BUY)
finally:
    turnlog.RESULTS = real_results
check("a stamp that raises never undoes the commit that stood: the buy stands and its line is shown",
      ws.stood is True and ws.player.character.coins < coins0 and any(n == "ledger" for n, x, t in ORDER), (ws.stood, coins0, [o[:2] for o in ORDER]))
check("...the field is empty, and the fault is written down under the stamp's name", got.get("first_result") is None
      and any(e.get("where") == "turnlog.first_result" for e in crashlog.SESSION), [e.get("where") for e in crashlog.SESSION][-3:])

# ---- second case: a refusal, its reason before the passage
ws.present, ws.residents = [herb], [herb]
since, got = played("I drop the golden crown.", [{"kind": "drop", "item": "golden crown"}])
check("a refusal: its note is the first result", got.get("first_result_by") == "note" and got.get("first_result") is not None,
      (got, [o[:2] for o in ORDER]))

# ---- turns that show no result before their prose
since, got = played("I look around.", [{"kind": "look"}])
check("a line told only: no stamp, the field empty", got == {"first_result": None, "first_result_by": None} and first_prose() is not None,
      (got, [o[:2] for o in ORDER]))
ws.present, ws.residents = [herb], [herb]
since, got = played("I ask the herbalist about the road.", [{"kind": "talk", "target": herb.id}])
check("talk: the reply is prose, no stamp", got.get("first_result") is None and "first_result" in got, (got, [o[:2] for o in ORDER]))

# ---- a line not taken: its failure note is shown, and no result of a turn that did not happen
since, got = played("I drink the elixir of ages.", [{"kind": "use_item", "item": "elixir of ages"}])
check("a line not taken: its note shows, the stamp does not", ws.stood is False and any(n == "note" for n, x, t in ORDER)
      and got.get("first_result") is None and "first_result" in got, (ws.stood, got, [o[:2] for o in ORDER]))

# ---- an operation that held a result and did not stand: a crash, and the model's failure
from llm.errors import LLMError
for why in (RuntimeError("the step breaks"), LLMError("the model failed")):
    ORDER.clear()
    turnlog.begin(taps=True)
    with actor.bind(MINE), ws.input("I test a rollback.", "line"):
        with ws.operation("action:test", "I test a rollback.") as op:
            uc.note("A result that will not stand.")
            raise why
    turnlog.end()
    check(f"an operation that held a result and was rolled back ({type(why).__name__}): nothing of it shown, nothing stamped",
          op.state == "rolled_back" and stamp() is None and not any("will not stand" in x for n, x, t in ORDER), (op.state, stamp(), [o[:2] for o in ORDER]))

# ---- a void operation: nothing took the line and nothing was written, but what it said is shown, and stamps
ORDER.clear()
turnlog.begin(taps=True)
with actor.bind(MINE), ws.input("I test a void line.", "line"):
    with ws.operation("line", "I test a void line.") as op:
        uc.ledger("A result said by an operation that wrote nothing.")
        op.void = True
turnlog.end()
check("a void operation's own lines are released, and the first of them stamps by its kind", op.state == "void"
      and any("wrote nothing" in x for n, x, t in ORDER) and (stamp() or {}).get("by") == "ledger", (op.state, stamp(), [o[:2] for o in ORDER]))

# ---- a line that stood in part: the stamp of the operation that stood stands
ws.present, ws.residents = [herb], [herb]
real_step = ws.run_step


def broken_step(i, plan, text):
    if i == 1:
        raise RuntimeError("the second step breaks")
    return real_step(i, plan, text)


ws.run_step = broken_step
since, got = played("I buy a healing draught and look around.", BUY + [{"kind": "look"}])
del ws.run_step
check("a line that stood in part: the buy stood, and its purse line stays the first result", ws.stood == "part"
      and got.get("first_result_by") == "ledger", (ws.stood, got, [o[:2] for o in ORDER]))

# ---- a fight's round: the pane's state, drawn by a window or only handed to a terminal
ws.enter("greywood")
beast = ws.world.bestiary["wolf"]


def wolf(hp):
    ws.combat = CombatScene.begin(ws, beast, [combat.fighter_from_creature(beast, 2, "normal", "e1", "wolf 1", "near")], "In the trees,")
    ws.combat.fight.get("e1").hp = hp
    ws.store.save_combat(ws.combat.to_json())


stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
wolf(400)
uc.channel().windowed, DRAWS["pane"] = True, True
since, got = played("I strike at the wolf.")
mark = stamp()
check("a round in the window: the pane's new state is the first result, drawn", got.get("first_result_by") == "pane_drawn", (got, [o[:2] for o in ORDER]))
check("...stamped before the narrator was asked for the round's telling", bool(mark) and ASKED and mark["at"] <= ASKED[0], (mark, ASKED[:1]))
wolf(1)
for _ in range(6):                                       # a blow may miss: struck until the one that kills
    since, got = played("I strike at the wolf.")
    if ws.combat is None:
        break
check("a killing blow in the window: its last state first, drawn", got.get("first_result_by") == "pane_drawn" and ws.combat is None,
      (got, [o[:2] for o in ORDER]))
uc.channel().windowed, DRAWS["pane"] = False, False
wolf(400)
since, got = played("I strike at the wolf.")
check("a round in the terminal: the pane's state was handed, not drawn, and the row says so", got.get("first_result_by") == "pane_handed"
      and got.get("first_result") is not None, (got, [o[:2] for o in ORDER]))
ws.combat = None
ws.store.save_combat(None)

# ---- a pane command is an input of its own; the next line starts with none
since, got = played("#check")
check("a pane command that shows a note stamps its own input", got.get("first_result_by") == "note", (got, [o[:2] for o in ORDER]))
since, got = played("I look around.", [{"kind": "look"}])
check("...and the next typed line begins with none of it", got.get("first_result") is None and "first_result" in got, got)

# ---- a question asked back through a held note (ask_next) stamps, by note
ws.player.character.unspent_points = max(2, ws.player.character.unspent_points)
ws.store.save_player(ws.player)
since, got = played("#allocate con 1")
check("a question asked back is the first thing shown, a note, and it stamps", got.get("first_result_by") == "note"
      and any("Confirm?" in x for n, x, t in ORDER) and (ws.store.load_question() or {}).get("kind") == "allocate", (got, [o[:2] for o in ORDER]))
played("no")

# ---- an operation that asked the model outside and ran again: stamped once, by the attempt that stood
from engine import asked
TASK = sorted(asked.tasks())[0]
CALLED = []


def body(op):
    uc.note("A result line before the call.")
    return asked.call(TASK, "f821-key", lambda: CALLED.append(time.time()) or "answer")


ORDER.clear()
turnlog.begin(taps=True)
with actor.bind(MINE), ws.input("I test the asked path.", "line"):
    op, out = ws.asked_operation("action:test", "I test the asked path.", body)
turnlog.end()
mark = stamp()
check("asked outside: the attempt that stood down showed nothing, the one that stood showed its line once",
      op.state == "committed" and out == "answer" and [n for n, x, t in ORDER].count("note") == 1, (op.state, out, [o[:2] for o in ORDER]))
check("...and stamped it after the call was made outside, never at the attempt that stood down", bool(mark) and CALLED and mark["at"] >= CALLED[0]
      and mark.get("by") == "note", (mark, CALLED))

# ---- at release itself: the world's operations, prose first, set once, a pane's close, a pause line, the reveal
def scene():
    out = []
    return types.SimpleNamespace(waiting=[], passages=[], FIRST=WorldScene.FIRST, REVEAL=WorldScene.REVEAL,
                                 show=lambda calls: out.extend(n for n, a, k in calls)), out


def held(*calls):
    return types.SimpleNamespace(held=list(calls), repairs=collections.Counter())     # (f848) an operation keeps its lines' mends


def release(op, own):
    sc, out = scene()
    try:
        WorldScene.release(sc, op, own=own)
    except TypeError as e:
        return repr(e)
    return out


turnlog.begin()
release(held(("note", ("the pulse's notice",), {})), False)
check("a world operation's note is no result of the line", stamp() is None, stamp())
release(held(("wait", ("She considers.",), {})), True)
check("...nor a pause before a call", stamp() is None, stamp())
release(held(("combat_state", (None,), {})), True)
check("...nor a pane's close", stamp() is None, stamp())
release(held(("marker", (["opening", None, None, [], 1],), {}), ("combat_state", ({"round": 0},), {})), True)
check("...nor a fight's opening, whose pane waits behind its first sight (the reveal)", stamp() is None, stamp())
out = release(held(("note", ("You pay.",), {}), ("ledger", ("Paid.",), {})), True)
first = stamp()
release(held(("ledger", ("Later.",), {})), True)
check("the player's note is stamped, once: a later line moves nothing", out == ["note", "ledger"] and first and first.get("by") == "note"
      and stamp() == first, (out, first, stamp()))
turnlog.end()
turnlog.begin()
turnlog.shown("narration", "The passage came first.")
release(held(("note", ("A note after it.",), {})), True)
check("prose first: the field stays empty", stamp() is None, stamp())
turnlog.end()
turnlog.begin(taps=True)
uc.narrate("")
release(held(("note", ("A note after empty words.",), {})), True)
check("...and prose with no words, which a harness counts as its first word, blocks it too", stamp() is None, stamp())
turnlog.end()
turnlog.begin()
check("a new input begins with none", stamp() is None, stamp())
turnlog.end()

# ---- read from the registers of the actor given (today every actor shares the process's one set)
turnlog.begin()
release(held(("note", ("Mine.",), {})), True)
other = actor.ActorContext(registers=actor.Registers())
check("result_fields reads the registers of the actor it is given: the scene's actor has the stamp, an actor with registers of its own none",
      fields(0.0, MINE).get("first_result_by") == "note" and fields(0.0, other) == {"first_result": None, "first_result_by": None},
      (fields(0.0, MINE), fields(0.0, other)))
turnlog.end()

check("in every line played here, the first result is never later than the first word a harness would stamp",
      all(r <= w for line_, r, w in BOTH if r is not None and w is not None) and any(r is not None and w is not None for line_, r, w in BOTH),
      [b for b in BOTH if b[1] is not None and b[2] is not None and b[1] > b[2]])

# ---- the readers: the night's row and tools/latency.py
sys.path.insert(0, "tools")
import inspect
import nightrun
src = inspect.getsource(nightrun.Run.close_turn)
check("the night's row takes the stamp from turnlog, from its own zero, for the character it plays", "result_fields(self.t_line" in src, "")
import latency
rows = [{"kind": "buy", "seconds": 9.0, "first_word": 6.0, "first_result": 0.5, "first_result_by": "ledger"},
        {"kind": "buy", "seconds": 8.0, "first_word": 5.0, "first_result": 1.5, "first_result_by": "pane_drawn"},
        {"kind": "buy", "seconds": 7.0, "first_word": 4.0, "first_result": 2.5, "first_result_by": "pane_handed"},
        {"kind": "buy", "seconds": 6.0, "first_word": 3.0, "first_result": None, "first_result_by": None},
        {"kind": "talk", "seconds": 2.0, "first_word": None, "first_result": None, "first_result_by": None, "hesitated": True}]
table = "\n".join(latency.turns_table(rows))
head = table.splitlines()[0]
line = next((l for l in table.splitlines() if l.startswith("| buy |")), "")
cells = [c.strip() for c in line.strip("|").split("|")]
cols = [c.strip() for c in head.strip("|").split("|")]
at = {c: cells[i] for i, c in enumerate(cols) if i < len(cells)}
WITH = "First result, with a pane handed to a runner or a terminal counted as drawn, p50"
check("latency's table: the first result's median over what was seen (result lines and drawn panes), beside the first word's",
      at.get("First result p50") == "0.5" and at.get("First word p50") == "5.0", (cols, cells))
check("...and beside it the same with a handed pane counted as drawn, its header saying so", at.get(WITH) == "1.5", at)
check("...the panes drawn and handed and the turns with no result first, counted", at.get("Panes drawn / handed / no result first / failed") == "1 / 1 / 1 / 0", at)
fl = next((l for l in table.splitlines() if l.startswith("| talk |")), "")
fcells = [c.strip() for c in fl.strip("|").split("|")]
fat = {c: fcells[i] for i, c in enumerate(cols) if i < len(fcells)}
check("...and a failed turn (the model failed) is counted as failed, never as a turn with no result first",
      fat.get("Panes drawn / handed / no result first / failed") == "0 / 0 / 0 / 1", fat)

# ---- a played line with the stamp and without it: the same state, the same record of what reached the page, the same words shown
from storage import statehash
g.close()


def bought(stamping: bool):
    g2 = simlib.campaign("first_result_821_twice", seed=5, location="parth", minutes=420)
    w2 = g2.scene
    w2.store.save_npc(herb)
    w2.enter("parth")
    w2.present, w2.residents = [herb], [herb]
    w2.player.character.coins = 100000
    w2.store.save_player(w2.player)
    stub.plan = BUY
    simlib.NARR_COUNTER[0] = 100
    stub.rng.seed(5)
    real = turnlog.result_shown
    if not stamping:
        turnlog.result_shown = lambda *a, **k: None
    ORDER.clear()
    operation.take_presented()
    try:
        w2.play("I buy a healing draught from the herbalist.")
    finally:
        turnlog.result_shown = real
    out = (statehash.digest(w2.store), operation.take_presented(), [(n, x) for n, x, t in ORDER], stamp())
    g2.close()
    return out


on, off = bought(True), bought(False)
check("a line played with the stamp and without it: the stamp was set in one and not the other", on[3] is not None and off[3] is None, (on[3], off[3]))
check("...the save's fingerprint the same", on[0] == off[0], (on[0], off[0]))
check("...what reached the page as recorded (operations and how) the same", on[1] == off[1] and on[1], (on[1], off[1]))
check("...and every line shown the same, in the same order", on[2] == off[2] and on[2], (on[2], off[2]))

print(("FAILED: " + ", ".join(bad)) if bad else "all ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
