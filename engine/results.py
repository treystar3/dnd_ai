"""(c268) Declare a ledger result and the engine line that presents it."""
from engine import ledger, operation
from ui import console


def result(kind: str, facts: dict, *, of: str, line: str = "", note: str = "", cause: str = "", **fields) -> dict:
    if line and note:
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
    elif note:
        console.note(note)
        row["shown"] = note
    return row
