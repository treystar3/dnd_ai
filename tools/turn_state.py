"""Test and replay assertions over a completed Meravia input (c306)."""
import os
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
    faults = []
    opening_items = _inspect(faults, "opening holdings", turn_items.item_problems, store, live_player=player if live else None)
    opening_faults = Counter(opening_items or ())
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
        closing_items = _inspect(faults, "closing holdings", turn_items.item_problems, store, live_player=player)
        for fault in closing_items or ():
            if opening_items is None:
                when = "present after input with unknown opening state"
            elif opening_faults[fault]:
                opening_faults[fault] -= 1
                when = "present before input"
            else:
                when = "first seen after input"
            faults.append(f"{when}: {fault}")
        if before is not None:
            purses = _inspect(faults, "closing purses and receipts", turn_purse.purse_problems, store, before,
                              line_ops=scene.line_ops, live_character=player.character if live else None)
            faults.extend(purses or ())
        if faults:
            label = f"{store.root.name}, input {store.meta.steps}, actor {who}"
            message = "\n".join(f"FAIL (c306) {label}: {fault}" for fault in faults)
            report = os.environ.get("MERAVIA_CHECK_TURNS")
            collecting = bool(report and report != "1")
            if collecting:
                with Path(report).open("a", encoding="utf-8") as out:
                    out.write(message + "\n")
            if interrupted is not None:
                interrupted.add_note(message)
            elif strict or not collecting:
                raise TurnStateError(message)
