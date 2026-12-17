"""Reconcile each purse with the receipts of one input, including direct simulation actions (c306)."""
import sqlite3
import threading
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from itertools import chain
from weakref import WeakValueDictionary

from engine import actor, operation, purse
from storage.campaign import DB_NAME
from storage.playerstable import FIRST, RowPlayers


class _Journal:
    def __init__(self):
        self.commits = {}


# (c306) Separate connections to the same scratch save share observations only while an input holds them.
_journals = WeakValueDictionary()
_lock = threading.Lock()


@dataclass
class Before:
    balances: dict[str, int]
    revision: int
    registers: actor.Registers
    loose_rows: tuple[dict, ...]
    live: tuple[str, int] | None
    source: tuple
    journal: _Journal


def _balances(store, db=None):
    db = store._db if db is None else db
    legacy = isinstance(store._players, RowPlayers)
    slot, source = ("key", "kv WHERE key = 'player'") if legacy else ("character_id", "players")
    balances = {}
    for key, who, coin_type, amount in db.execute(f"""SELECT {slot}, json_extract(json, '$.character.id'),
            json_type(json, '$.character.coins'), json_extract(json, '$.character.coins') FROM {source}"""):
        who = FIRST if who is None else who
        amount = 0 if coin_type is None else amount
        if not isinstance(who, str) or coin_type not in (None, "integer"):
            raise ValueError(f"saved purse in slot {key!r} has invalid character {who!r} or copper {amount!r}")
        balances[who] = amount
    return balances


def _scope(store):
    path = getattr(store, "_purse_path", None)
    if path is None:
        path = store._purse_path = (store.root / DB_NAME).resolve()
    return path


def _measure(store, *, committed=False):
    try:
        if committed:
            # (c306) Once the game owns SQLite's writer lock, a separate reader sees the actual pre-transaction image.
            with closing(sqlite3.connect(_scope(store).as_uri() + "?mode=ro", uri=True, timeout=0)) as reader:
                return _balances(store, reader)
        return _balances(store)
    except Exception:
        # (c306) A failed observation must never roll back a gameplay write.
        return None


class _Transaction:
    def __init__(self, store, journal):
        self.journal = journal
        self.source = (id(store), threading.get_ident(), id(actor.registers()))
        self.previous = None
        self.segments = []

    def recorded(self, store, op, revision):
        opened = self.previous if self.segments else _measure(store, committed=True)
        current = _measure(store)
        self.segments.append((op.id, revision, opened, current))
        self.previous = current

    def seal(self, store):
        if not self.segments:
            return
        # (c306) Include writes after the last record and match each observation to its durable ID and revision.
        op_id, rev, first, _ = self.segments[-1]
        self.segments[-1] = (op_id, rev, first, _measure(store))
        with _lock:
            commits = self.journal.commits
            for op_id, revision, opened, closed in self.segments:
                change = None
                if opened is not None and closed is not None:
                    change = {who: closed[who] - opened[who] for who in opened.keys() & closed.keys()
                              if closed[who] != opened[who]}
                commits[revision] = (op_id, self.source, change)
            while len(commits) > operation.RETENTION["operations"]:
                del commits[min(commits)]


def begin_transaction(store):
    if not store._in_operation and operation.current() is None:
        return None
    with _lock:
        journal = _journals.get(_scope(store))
    return _Transaction(store, journal) if journal is not None else None


def _loose_rows(registers):
    # (c306) A standalone combat input may leave real receipts outside an operation.
    return (row for row in chain(registers.last, registers.rows) if not row.get("op") and "amount" in row)


def start(store, *, registers=None, character=None):
    registers = actor.registers() if registers is None else registers
    store._purse_check = begin_transaction
    with _lock:
        scope = _scope(store)
        journal = _journals.get(scope)
        if journal is None:
            journal = _journals[scope] = _Journal()
    with store.transaction():
        live = (character.id, character.coins) if character is not None else None
        source = (id(store), threading.get_ident(), id(registers))
        return Before(_balances(store), store.revision(), registers, tuple(_loose_rows(registers)), live, source, journal)


def _fresh_loose(before):
    # (c306) Keep earlier row objects alive so a ledger reset cannot reuse their identities.
    old = Counter(id(row) for row in before.loose_rows)
    for row in _loose_rows(before.registers):
        key = id(row)
        if old[key]:
            old[key] -= 1
        else:
            yield row


def purse_problems(store, before, *, line_ops=(), live_character=None, opening_gaps=None):
    opening = before.balances
    live_owner = None
    problems = []
    with store.transaction():
        after = _balances(store)
        history = store.load_operations()
        loose = tuple(_fresh_loose(before))
        if live_character is not None:
            if before.live is None or before.live[0] != live_character.id:
                problems.append(f"purse history has no opening live balance for {live_character.id!r}")
            else:
                # (c306) A direct simulation handler can return before its caller saves the acting character.
                live_owner = live_character.id
                opening = {**opening, live_owner: before.live[1]}
                after[live_owner] = live_character.coins
    end = history["revision"]
    records = {}
    for op in history["ops"]:
        revision = op.get("revision")
        if type(revision) is int and before.revision < revision <= end:
            records[revision] = (op["id"], op["rows"])
    mine = {op.revision_seen + 1: op for op in line_ops if op.state == "committed" and before.revision <= op.revision_seen < end}
    if len(records) != end - before.revision:
        # (c306) A long input can evict its first committed operations from the save's history.
        for revision, op in mine.items():
            records.setdefault(revision, (op.id, op.rows))
        if len(records) != end - before.revision:
            return [*problems, f"purse history incomplete between revisions {before.revision} and {end}: "
                               f"found {len(records)} committed operations"]

    foreign = Counter()
    own_rows = []
    with _lock:
        for revision, (op_id, rows) in records.items():
            explicit = mine.get(revision)
            if explicit is None or explicit.id != op_id:
                measured = before.journal.commits.get(revision)
                if measured is None or measured[0] != op_id:
                    return [*problems, f"purse history cannot attribute operation {op_id!r} at revision {revision} to this input"]
                if measured[1] != before.source:
                    if measured[2] is None:
                        return [*problems, f"purse history has no balance measurement for external operation {op_id!r} at revision {revision}"]
                    foreign.update(measured[2])
                    continue
            own_rows.extend(rows)

    changes = Counter()
    for row in chain(own_rows, loose):
        why = row.get("why")
        if "amount" not in row or not isinstance(why, str) or row.get("kind") not in purse.P["whys"].get(why, {}).values():
            continue
        who, amount = row.get("of"), row["amount"]
        if type(amount) is not int or amount < 0:
            problems.append(f"purse {who!r} has an invalid {row['kind']} receipt amount {amount!r}")
            continue
        if not amount:
            continue
        if not isinstance(who, str) or (who not in opening and who not in after):
            problems.append(f"purse receipt for {who!r} has {amount} copper and no matching character")
        else:
            received, spent = purse.flows((row,))
            changes[who] += received - spent

    for who in sorted(opening.keys() & after.keys()):
        opened, closed = opening[who], after[who]
        outside = foreign[who] if who != live_owner else 0
        actual, receipted = closed - opened - outside, changes[who]
        if actual != receipted:
            source = "live purse" if who == live_owner else "purse"
            movement = f"{actual:+d} during this input, {outside:+d} from other inputs" if outside else f"{actual:+d}"
            message = (f"{source} {who!r} went from {opened} to {closed} copper ({movement}), "
                       f"receipts total {receipted:+d} copper")
            if before.live and before.live[0] == who and before.live[1] != opened:
                live = before.live[1]
                unexplained = closed - live - outside - receipted
                message += (f". On entry the live purse held {live} copper ({live - opened:+d} relative to the save). "
                            f"Unexplained change during this input is {unexplained:+d} copper")
                if opening_gaps is not None and not unexplained:
                    opening_gaps.append(message)
                    continue
            problems.append(message)
    return problems
