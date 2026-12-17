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


def _guest_view(store, who, player):
    # (c315) Apply independently saved fields to a copy, preserving the guest's other pending changes.
    with store.character_rows(who) as saved:
        if saved and not store.player_row_current(player):
            player = player.model_copy(deep=True)
            store.refresh_player(player)
    return player


@contextmanager
def check_world(scene, *, strict=False, live=False, who=""):
    """Inspect the outermost input on this store, after its operations commit or roll back."""
    store = scene.store
    active = _checking.get()
    if store in active:
        yield
        return

    from tools import turn_items, turn_purse
    # (c315) A shared fight can receive a line from a guest of the scene.
    who = who or scene.acting
    faults, warnings = [], []
    guest = live and who != scene.acting
    entered = _inspect(faults, "opening actor", scene.player_of, who)
    player = entered
    if guest and player is not None:
        player = _inspect(faults, "opening guest", _guest_view, store, who, player)
    duplicate_ids = {}
    opening_items = _inspect(faults, "opening holdings", turn_items.item_problems, store,
                             live_player=player if live else None, duplicate_ids=duplicate_ids)
    opening_faults = Counter(duplicate_ids.get(fault, fault) for fault in opening_items or ())
    before = _inspect(faults, "opening purses", turn_purse.start, store, registers=actor.registers(),
                      character=player.character if player is not None else None)
    token = _checking.set((*active, store))
    interrupted = None
    try:
        yield
    except BaseException as error:
        interrupted = error
        raise
    finally:
        _checking.reset(token)
        player = live_character = None
        if live:
            player = _inspect(faults, "closing actor", actor.participant, scene, who) or entered
            live_character = player.character if player is not None else None
            if guest and player is not None:
                player = _inspect(faults, "closing guest", _guest_view, store, who, player)
                if player is not None and player.character.coins != live_character.coins:
                    live_character = None  # (c315) This balance came from the saved row.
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
                              line_ops=scene.line_ops, live_character=live_character, opening_gaps=warnings)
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
