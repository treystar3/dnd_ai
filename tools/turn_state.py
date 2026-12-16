"""Test and replay assertions over a completed Meravia input (c306)."""
import os
import sys
from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

from engine import actor


_checking = ContextVar("checked_turn_stores", default=())


class TurnStateError(AssertionError):
    pass


def _inspect(faults, subject, read, *args, **kwargs):
    try:
        return read(*args, **kwargs)
    except Exception as error:
        # (c306) An unreadable record must survive a caller's catch and leave independent checks running.
        faults.append(f"could not inspect {subject} ({type(error).__name__})")
        return None


@contextmanager
def check_world(scene, *, strict=False, live=False):
    """Inspect the outermost input on this store, after its operations commit or roll back."""
    store = scene.store
    active = _checking.get()
    if store in active:
        yield
        return

    from tools import turn_items, turn_purse
    who = scene.acting
    player = scene.player_of(who)
    faults, warnings = [], []
    duplicate_ids = {}
    opening_items = _inspect(faults, "opening holdings", turn_items.item_problems, store,
                             live_player=player if live else None, duplicate_ids=duplicate_ids)
    opening_faults = Counter(duplicate_ids.get(fault, fault) for fault in opening_items or ())
    before = _inspect(faults, "opening purses", turn_purse.start, store, registers=actor.registers(), character=player.character)
    token = _checking.set((*active, store))
    interrupted = None
    try:
        yield
    except BaseException as error:
        interrupted = error
        raise
    finally:
        _checking.reset(token)
        player = scene.player_of(who) if live else None
        closing_items = _inspect(faults, "closing holdings", turn_items.item_problems, store,
                                 live_player=player, duplicate_ids=duplicate_ids)
        for fault in closing_items or ():
            key = duplicate_ids.get(fault, fault)
            if opening_items is None:
                faults.append(f"present after input with unknown opening state: {fault}")
            elif opening_faults[key]:
                opening_faults[key] -= 1
                warnings.append(fault)
            else:
                faults.append(f"first seen after input: {fault}")
        if before is not None:
            purses = _inspect(faults, "closing purses and receipts", turn_purse.purse_problems, store, before,
                              line_ops=scene.line_ops, live_character=player.character if live else None, opening_gaps=warnings)
            faults.extend(f"first seen after input: {fault}" for fault in purses or ())
        if warnings or faults:
            label = f"{store.root.name}, input {store.meta.steps}, actor {who}"
            prior = [f"WARN (c306) {label}: present before input: {fault}" for fault in warnings]
            errors = [f"FAIL (c306) {label}: {fault}" for fault in faults]
            message = "\n".join(prior + errors)
            report = os.environ.get("MERAVIA_CHECK_TURNS")
            collecting = bool(report and report != "1")
            if collecting:
                with Path(report).open("a", encoding="utf-8") as out:
                    out.write(message + "\n")
            elif prior:
                print("\n".join(prior), file=sys.stderr)
            if interrupted is not None:
                interrupted.add_note(message)
            elif errors and (strict or not collecting):
                raise TurnStateError("\n".join(errors))
