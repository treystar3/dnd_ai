"""(c268) Declare a ledger result and the engine line that presents it."""
from engine import ledger, operation
from ui import console


def result(kind: str, facts: dict, *, of: str, line: str = "", note: str = "", late: str = "", cause: str = "", **fields) -> dict:
    """The row, shown by its `line` ahead of the prose, by a `note`, or (f1021) by a `late` line where the page now is."""
    if sum(map(bool, (line, note, late))) > 1:
        raise ValueError("a result can have only one receipt")
    row = ledger.add(kind, facts, of=of, **fields)
    if cause:
        row["cause"] = cause
    if line:
        op = operation.current()
        if op is not None:
            op.first_next = True
        try:
            console.ledger(line)
        finally:
            if op is not None:
                op.first_next = False
        row["shown"] = line
    elif late:
        console.ledger(late)
        row["shown"] = late
    elif note:
        console.note(note)
        row["shown"] = note
    return row
