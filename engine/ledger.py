"""(f394) The turn's record: what happened, as typed rows, in one place (BUILD_PLAN.md: KEEP and TELL).

The engine used to report each outcome twice, as text, to two readers who never compared notes: the player read the notes, the narrator
a loose description and the player's own words. A row here is what the engine did: `moved` to a part of a place, `found` a part,
`made` an addition to the world, `refused` an attempt it said no to, `changed` a part made different by an attempt (f395), and the rest
as later slices add them. The narrator is given the
turn's rows (told()); a night counts them (each turn row keeps this_turn()); the acceptance scenes count `made` (count()).

begin() opens a turn and end() closes it (the scene's turn does both); add() outside a turn still counts, and is told with the next.

(f416) Every writer reads the same rows. A narrator is told each row once (told() marks what it hands over, so a second passage in the
turn does not tell it again); a person answering the player reads all of the turn's rows so far, told or not (decided()), so they never
answer a deal or a refusal the engine has already settled the other way. The kinds are declared below, so a row of a kind nobody declared
is a bug caught at once. Rows live one turn.

(f633) The turn's rows, the last turn's and the totals are the turn's registers (engine/actor.py Registers)."""
from __future__ import annotations

from engine import actor

KINDS = {                                     # what each row means; add() refuses any other kind
    "made": "an addition to the world, real from now on",
    "refused": "a step the game said no to: what did not happen, and why",
    "failed": "(f839) a step that tried for a thing and did not get it: what it was after; told by its handler, so no telling of its own",
    "not_done": "steps the game did not get to this turn",
    "changed": "a part of the place made different by an attempt",
    "moved": "the player went to a part of the place",
    "found": "a part of the place, a clue, a cache or a resource found",
    "closed": "a way that is shut",
    "hurt": "the player hurt by the place",
    "end": "no way further in",
    "tended": "a companion saw to the player's wounds",
    "took": "a contract or request taken on",
    "gained": "a thing now in the player's pack",
    "arrived": "(f711) someone of the place has come looking for the player and is here",
    "happened": "(f711) something of a matter happened here, in front of the player",
    "carried": "a thing in the world the player carries in hand, no item of the pack",
    "spent": "a thing of the player's used up for good",
    "left": "a thing left lying here, not taken",
    "paid": "coin the player paid out",
    "given": "coin or a thing the player handed to someone (a companion; (f797) a gift taken)",
    "received": "coin paid to the player",
    "departed": "someone gone from the place",
    "worked": "work done for someone",
    "gathered": "herbs or materials gathered",
    "ended": "a matter brought to an end",
}


def begin() -> None:
    actor.registers().rows.clear()


def end() -> list[dict]:
    """The turn is over: its rows become the last turn's (last()), and are returned."""
    mine = actor.registers()
    mine.last = list(mine.rows)
    mine.rows.clear()
    return mine.last


def last() -> list[dict]:
    """The last turn's rows, once it has ended: what the recorder writes after an input, and a night's harness reads. The list
    itself, a new one at each turn's end."""
    return actor.registers().last


def totals() -> dict[str, int]:
    """How many rows of each kind stand, over the campaign so far."""
    return dict(actor.registers().totals)


def _take_back(mine, rows) -> None:
    for r in rows:
        mine.totals[r["kind"]] -= 1
        if mine.totals[r["kind"]] <= 0:
            del mine.totals[r["kind"]]


def rollback() -> None:
    """(f455) The turn rolled back: its rows are taken back and the totals with them. The last turn's stay those of the last turn that
    stood, which is what the recorder writes after an input and the replayer compares."""
    mine = actor.registers()
    _take_back(mine, mine.rows)
    mine.rows.clear()


def add(kind: str, facts: dict | None = None, **fields) -> dict:
    """A row of the turn's record. (f462) `facts` are the labels a stand-in line is filled from when the row's telling cannot be written
    (engine/failures.py stood_lines: what, who, amount), never ids; and when an operation is open (engine/operation.py) the row carries
    its id and the operation keeps the row, so a rollback of that one operation takes back its rows alone (rollback_op)."""
    if kind not in KINDS:
        raise ValueError(f"ledger row of an undeclared kind: {kind}")
    row = {"kind": kind, **fields}
    if facts:
        row["facts"] = {k: str(v) for k, v in facts.items() if v not in (None, "")}
    from engine import operation
    op = operation.current()
    if op is not None:
        row["op"] = op.id
        op.rows.append(row)
    mine = actor.registers()
    mine.rows.append(row)
    mine.totals[kind] += 1
    return row


def rollback_op(op_id: str) -> None:
    """(f462) One operation rolled back: its rows and their totals go; the rest of the turn's stay."""
    mine = actor.registers()
    _take_back(mine, [r for r in mine.rows if r.get("op") == op_id])
    mine.rows[:] = [r for r in mine.rows if r.get("op") != op_id]


def this_turn() -> list[dict]:
    """The turn's rows so far, in order: the rows themselves in a list of the caller's own."""
    return list(actor.registers().rows)


def mark_wait_shown(row: dict) -> None:
    # (c125) Recovery can join a committed telling to the exact wait it has already presented.
    if row.get("told"):
        return
    row["told"] = True
    if row.get("op"):
        add("happened", of=row["of"], wait_shown=row["op"])


def count(kind: str) -> int:
    return actor.registers().totals[kind]


def told(but: tuple[str, ...] = (), *, receipts: list[dict] | None = None, covered=()) -> list[str]:
    """The turn's rows as the narrator is given them: plain facts, the engine's, to tell and never contradict. Each is handed over once:
    (f416) a row told in one passage is not told again in the next. but: kinds the caller tells under heads of its own (the passage after
    a fight lists what was found and what was left), marked told and not returned. A passage may collect its receipt rows
    separately to mark them told on acceptance."""
    out = []
    for r in actor.registers().rows:
        if r.get("say") and not r.get("told"):
            if receipts is not None and r.get("shown"):
                # (c268) Preparing a request cannot discharge the owner's fact before its passage is shown.
                if actor.who() and r.get("of") != actor.who():
                    continue
                if r["kind"] in but:
                    if id(r) in covered:
                        receipts.append(r)      # (c272) The fight tells this particular find under its own heading.
                    continue
                receipts.append(r)
                out.append(r["say"])
                continue
            if r["kind"] not in but:
                out.append(r["say"])
            r["told"] = True
    return out


def told_marks() -> set[int]:
    """(f720) The rows told so far, by identity: what an operation found told when it began (engine/session.py begin_turn)."""
    return {id(r) for r in actor.registers().rows if r.get("told")}


def untell(found: set[int]) -> None:
    """(f720) An operation did not stand, so it told nothing: the rows it took to tell (told()) are untold again, for the stand-in
    or the next passage to tell. Part of every rollback of one operation (engine/session.py rollback)."""
    for r in actor.registers().rows:
        if r.get("told") and id(r) not in found:
            r.pop("told", None)


def untold() -> list[str]:
    """(f416) What the turn did that no passage has told yet, without marking it."""
    return [r["say"] for r in actor.registers().rows if r.get("say") and not r.get("told")]


def untold_deeds() -> list[str]:
    """(f692) What the turn did that only a passage shows (a row added with passage_only=True: no line of its own), and no passage has
    told yet."""
    return [r["say"] for r in actor.registers().rows if r.get("passage_only") and r.get("say") and not r.get("told")]


def decided(viewer: str | None = None) -> list[str]:
    """Facts settled this turn, limited to what the named viewer can know."""
    return [r["say"] for r in actor.registers().rows if r.get("say")
            and (viewer is None or "visible_to" not in r or viewer in r["visible_to"])]


actor.moved(__name__, {"ROWS": "ledger.this_turn()", "LAST": "ledger.last() (ledger.end() keeps it)", "TOTALS": "ledger.totals() or ledger.count(kind)"})
