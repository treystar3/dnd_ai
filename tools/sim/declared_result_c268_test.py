"""(c268) A result belongs to its operation and keeps its place in the live and recovered page."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.interrupts import Interrupt
from engine import ledger, operation
from engine.results import result
from llm.gateway import LLMError
from ui import console

stub = simlib.Stub("warrior", 4)
simlib.install(stub)
page = simlib.quiet_console()


def check(description, condition):
    assert condition, description
    print("ok  ", description)


def immediate(who):
    ledger.begin()
    page.clear()
    total = ledger.count("gained")
    for kind, options in (("gained", {"line": "Either", "note": "Or"}), ("bad_kind", {"line": "Never"})):
        try:
            result(kind, {"what": "cord"}, of=who, **options)
        except ValueError:
            pass
        else:
            raise AssertionError("an invalid declaration was accepted")
    check("invalid declarations leave no row or page", not page and not ledger.this_turn() and ledger.count("gained") == total)
    row = result("gained", {"what": "cord"}, of=who, line="Cord collected.", say="A cord was collected.", cause="found")
    note = result("left", {"what": "clasp"}, of=who, note="The clasp stays here.")
    silent = result("found", {"what": "track"}, of=who)
    check("a line and a note print immediately outside an operation, and a silent row prints neither",
          page == [("ledger", "Cord collected."), ("note", "The clasp stays here.")] and "shown" not in silent)
    check("the returned row is the owned ledger row, including its cause, facts and actual receipt",
          row is ledger.this_turn()[0] and row == {"kind": "gained", "of": who, "say": "A cord was collected.",
              "facts": {"what": "cord"}, "cause": "found", "shown": "Cord collected."} and note["shown"] == page[1][1])
    check("a shown fact is still handed to the narrator once", ledger.told() == ["A cord was collected."] and not ledger.told())
    ledger.end()


def rollback(ws):
    def unavailable(text):
        raise OSError("display unavailable")

    page.clear()
    ledger.begin()
    total = ledger.count("gained")
    ws.collecting = True
    try:
        with ws.operation("test", "Hold the page") as op:
            console.note("Before.")
            ws.waiting.append(["line", None, None, [], "previous", None])
            ws.show_waiting(op)
            console.combat_state(None)
            ws.mark_passage("aftermath", lambda: None)
            ws.owe_place(op)
            console.note("After.")
            result("gained", {"what": "cord"}, of=ws.acting, line="Cord.")
            result("gained", {"what": "clasp"}, of=ws.acting, line="Clasp.")
            result("found", {"what": "track"}, of=ws.acting, note="Track.")
            names = [name for name, args, kwargs in op.held]
            lines = op.lines.copy()
            held_ledger = console.now("ledger")
            console.put("ledger", unavailable)
            try:
                result("found", {"what": "buckle"}, of=ws.acting, line="Buckle.")
            except OSError:
                pass
            finally:
                console.put("ledger", held_ledger)
            receipt_flag = op.first_next
            failed_row = op.rows[-1]
            raise LLMError("rollback fixture")
    finally:
        ws.collecting = False
    check("receipts retain declaration order before the first marker of any kind",
          names == ["note", "waited", "combat_state", "ledger", "ledger", "marker", "marker", "note", "note"])
    check("waited entries and pane updates take no slot in the saved text",
          lines == ["Before.", "Cord.", "Clasp.", "After.", "Track."])
    check("a failed receipt leaves its row unshown and the next ledger call at its normal place",
          failed_row["facts"] == {"what": "buckle"} and "shown" not in failed_row and not receipt_flag)
    check("rollback discards all held receipts, rows, totals and the saved operation",
          op.state == "rolled_back" and not page and not ledger.this_turn() and ledger.count("gained") == total
          and ws.store.find_operation(op.id) is None)
    ledger.end()


def ordered_turn(ws):
    def first(intent, text):
        console.ledger("Earlier before.")
        ws.narrate("The player looks around.")
        console.ledger("Earlier late.")

    def second(intent, text):
        ws.narrate("The player waits.")
        result("found", {"what": "track"}, of=ws.acting, line="Track found.")
        result("left", {"what": "clasp"}, of=ws.acting, note="Clasp stays.")
        console.ledger("Legacy ledger.")

    ws.on_look, ws.on_wait = first, second
    stub.plan = [{"kind": "look"}, {"kind": "wait"}]
    page.clear()
    try:
        stood = ws.turn("I look around and wait.")
    finally:
        del ws.on_look, ws.on_wait
        stub.plan = None
    marks = {"Earlier before.", "Earlier late.", "Track found.", "Clasp stays.", "Legacy ledger."}
    ordered = [("passage" if kind == "narrate" else text) for kind, text in page if text in marks or kind == "narrate"]
    check("a later receipt precedes pending shared narration while older output and notes keep their order",
          stood is True and ordered[:6] == ["Earlier before.", "Track found.", "passage", "Earlier late.", "Clasp stays.", "Legacy ledger."]
          and ordered.count("Track found.") == 1)
    rows = [r for o in ws.store.load_operations()["ops"] for r in o["rows"] if r.get("shown") == "Track found."]
    check("the committed row records the shown receipt and its owner", len(rows) == 1 and rows[0]["of"] == ws.acting)
    held, lines = [], []

    def flush_then_declare(intent, text):
        ws.flush(text)
        ws.narrate("The player waits again.")
        console.note("After the next passage.")
        result("found", {"what": "pin"}, of=ws.acting, line="Pin found.")
        op = operation.current()
        held.extend(name for name, _, _ in op.held)
        lines.extend(op.lines)

    ws.on_look, ws.on_wait = first, flush_then_declare
    stub.plan = [{"kind": "look"}, {"kind": "wait"}]
    try:
        stood = ws.turn("I look around and wait.")
    finally:
        del ws.on_look, ws.on_wait
        stub.plan = None
    check("flushing an earlier passage leaves the next receipt between waited output and the next passage marker",
          stood is True and held.index("waited") < held.index("ledger") < held.index("marker")
          and lines[-2:] == ["Pin found.", "After the next passage."])
    ws.collecting = False
    page.clear()
    with ws.operation("test", "Immediate passage") as op:
        ws.narrate("The player looks at the sky.")
        result("found", {"what": "heron"}, of=ws.acting, line="A heron.")
    check("a receipt declared after immediate narration follows that narration",
          op.state == "committed" and [kind for kind, text in page][:2] == ["narrate", "ledger"])


def recovery(game):
    ws = game.scene
    def examine(intent, text):
        ws.narrate("The player examines the paving.")
        result("found", {"what": "tessera"}, of=ws.acting, line="A tessera.")
        ledger.add("gained", {"what": "engraved thimble"}, of=ws.acting)
    ws.on_look = examine
    stub.plan = [{"kind": "look"}, {"kind": "wait"}]
    page.clear()
    game.crash_after_commit("action:look")
    try:
        ws.turn("I look around and wait.")
    except Interrupt:
        pass
    else:
        raise AssertionError("the fixture missed the commit boundary")
    stub.plan = None
    pending, = game.store.unshown().values()
    check("the operation committed the receipt before showing it", pending["calls"][0][0] == "ledger"
          and any(c[0] == "marker" for c in pending["calls"]) and ("ledger", "A tessera.") not in page)
    ws = game.reopen(opening=False)
    page.clear()
    check("reopening replays exactly one protected receipt and still reports a different unshown row",
          ws.recover_unshown() and page.count(("ledger", "A tessera.")) == 1
          and sum("tessera" in t.lower() for k, t in page) == 1 and sum("engraved thimble" in t for k, t in page) == 1)
    ws = game.reopen(opening=False)
    page.clear()
    check("another reopening consumes no more output", not ws.recover_unshown() and not page)


for case in (rollback, ordered_turn, recovery):
    game = simlib.campaign(f"declared_result_{case.__name__}_c268", seed=4, location="trading_square")
    try:
        game.scene.enter("trading_square")
        if case is rollback:
            immediate(game.scene.acting)
        case(game if case is recovery else game.scene)
    finally:
        game.close()
print("ALL PASS")
