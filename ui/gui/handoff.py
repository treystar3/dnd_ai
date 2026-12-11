"""(c137) The host orders a character's screen changes and answers under the same lock."""

import math
import queue
import sqlite3
import time
from collections.abc import Callable
from concurrent.futures import Future
from dataclasses import dataclass, replace
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class Ticket:
    campaign_id: str
    character_id: str
    epoch: str
    generation: int
    prompt: int | None
    connection: int = 0
    request_id: str | None = None


@dataclass(frozen=True, slots=True)
class _Claim:
    request_id: str
    observed: Ticket
    result: Ticket


class Screen:
    def __init__(self, authority: object):
        self._authority = authority
        self._last_claim: _Claim | None = None


@dataclass
class _Proposal:
    screen: Screen
    ticket: Ticket
    text: str | dict
    request_id: str
    admitted: Future
    pane_check: Callable[[], bool] | None


_RESERVE = object()


class AcceptedInput(str):
    def __new__(cls, text, request_id, payload):
        line = super().__new__(cls, text)
        line.request_id = request_id
        line.payload = payload
        return line


class AcceptedPaneAction(dict):
    def __init__(self, choice, request_id):
        super().__init__(choice)
        self.request_id = request_id
        self.payload = dict(choice)


@dataclass(frozen=True)
class DesktopHelp:
    text: str
    ticket: Ticket


class ScreenGate:
    def __init__(self, campaign_id: str, character_id: str, epoch: str, lock, outcomes=None, *, on_change=None):
        self._lock = lock
        self._authority = object()
        self._ticket = Ticket(campaign_id, character_id, epoch, 0, None)
        self.desktop = Screen(self._authority)
        self._holder: Screen | None = self.desktop
        self._resume_until: float | None = None
        self._prompt_number = 0
        self._reading = False
        self._closed = False
        self.at_main = False
        self.at_menu = False
        self.inbox = queue.Queue()
        self._outcomes = outcomes
        self._proposal: _Proposal | None = None
        self._wake_queued = False
        self._on_change = on_change

    def _changed(self, transfer=False, admitted=None):
        if self._on_change is not None:
            self._on_change(self, transfer, admitted)

    def _cancel_proposal(self) -> None:
        if self._proposal is not None:
            self._proposal.admitted.set_result(False)
            self._proposal = None

    def _transfer(self, holder: Screen | None) -> Ticket:
        self._cancel_proposal()
        self._holder = holder
        self._resume_until = None
        self._ticket = replace(self._ticket, generation=self._ticket.generation + 1, connection=0)
        self._changed(transfer=True)
        return self._ticket

    def _expire(self) -> None:
        if self._resume_until is not None and time.monotonic() >= self._resume_until:
            self._transfer(None)

    def _same_control(self, observed: Ticket) -> bool:
        # (c137) Reconnecting or answering a prompt leaves an observed takeover valid.
        return (isinstance(observed, Ticket)
                and replace(observed, connection=self._ticket.connection, prompt=self._ticket.prompt,
                            request_id=self._ticket.request_id) == self._ticket)

    def _granted(self, screen: Screen) -> bool:
        return not self._closed and isinstance(screen, Screen) and screen._authority is self._authority

    def _holds(self, screen: Screen, observed: Ticket) -> bool:
        return (self._holder is not None and self._holder is screen and self._same_control(observed)
                and observed.connection == self._ticket.connection)

    def state(self) -> Ticket:
        with self._lock:
            self._expire()
            return self._ticket

    def desktop_active(self) -> bool:
        with self._lock:
            self._expire()
            return self._holder is self.desktop and self._resume_until is None

    def active_for(self, screen: Screen, observed: Ticket) -> bool:
        with self._lock:
            self._expire()
            return self._holds(screen, observed) and self._granted(screen) and self._resume_until is None

    def grant(self) -> Screen | None:
        with self._lock:
            return None if self._closed else Screen(self._authority)

    def claim(self, screen: Screen, observed: Ticket, request_id: str) -> Ticket | None:
        with self._lock:
            self._expire()
            if not self._granted(screen) or not isinstance(request_id, str) or not request_id:
                return None
            previous = screen._last_claim
            if previous is not None and previous.request_id == request_id:
                return previous.result if observed == previous.observed else None
            if not self._same_control(observed):
                return None
            if self._holder is screen and (self._resume_until is not None or observed.connection != self._ticket.connection):
                return None
            result = self._transfer(screen)
            screen._last_claim = _Claim(request_id, observed, result)
            return result

    def _can_answer(self, screen: Screen, observed: Ticket) -> bool:
        self._expire()
        return (self._holder is screen and self._granted(screen) and self._resume_until is None
                and self._ticket.prompt is not None and observed == self._ticket)

    def submit(self, screen: Screen, observed: Ticket, text: str | dict, *, request_id: str | None = None, pane_check=None) -> bool:
        from core.typed import help_question, is_pane_action
        with self._lock:
            if not self._can_answer(screen, observed):
                return False
            if pane_check is not None and (not self.at_main or not pane_check()):
                return False
            if not isinstance(text, str) and not ((screen is self.desktop or pane_check is not None) and self.at_main and is_pane_action(text)):
                return False
            tracked = self._outcomes is not None and self.at_main
            if tracked and (self._proposal is not None or request_id is None or request_id != self._ticket.request_id):
                return False
            private_help = self.at_main and help_question(text) is not None
            if private_help and screen is not self.desktop:
                return False
            if private_help or not tracked:
                self._ticket = replace(self._ticket, prompt=None, request_id=None)
                # (c207) Only the requesting desktop can see the answer, and the campaign needs no receipt.
                self.inbox.put_nowait(DesktopHelp(text, observed) if private_help else text)
                return True
            proposal = _Proposal(screen, observed, text, request_id, Future(), pane_check)
            self._proposal = proposal
            if not self._wake_queued:
                self._wake_queued = True
                self.inbox.put_nowait(_RESERVE)
        return proposal.admitted.result()

    def read(self) -> tuple[str | dict | DesktopHelp | None, str | None]:
        while True:
            wake = self.inbox.get()
            if wake is not _RESERVE:
                return wake, None
            with self._lock:
                self._wake_queued = False
                item, self._proposal = self._proposal, None
                if item is None:
                    continue
                accepted = False
                try:
                    # (c138) Only the waiting game thread writes the reservation, ordered against takeover.
                    if self._can_answer(item.screen, item.ticket) and (item.pane_check is None or item.pane_check()):
                        from core.typed import gameplay
                        audience = {} if gameplay(item.text) else {"local_only": True}
                        accepted = self._outcomes.reserve(item.ticket.character_id, item.request_id, item.text, **audience) == "accepted"
                    if accepted:
                        self._ticket = replace(self._ticket, prompt=None, request_id=None)
                        self._changed(admitted=item.request_id if not audience else None)
                        return item.text, item.request_id
                except (sqlite3.Error, OSError) as error:
                    from engine import crashlog
                    crashlog.record(error, "reserving a screen input")
                finally:
                    item.admitted.set_result(accepted)

    def detach(self, screen: Screen, observed: Ticket, resume_until: float) -> bool:
        with self._lock:
            self._expire()
            if self._resume_until is not None or not self._holds(screen, observed):
                return False
            if not isinstance(resume_until, (int, float)) or not math.isfinite(resume_until):
                return False
            self._cancel_proposal()
            self._resume_until = resume_until
            self._changed(transfer=True)
            return True

    def resume(self, screen: Screen, observed: Ticket) -> Ticket | None:
        with self._lock:
            self._expire()
            if not self._holds(screen, observed):
                return None
            self._cancel_proposal()
            self._resume_until = None
            self._ticket = replace(self._ticket, connection=self._ticket.connection + 1)
            self._changed(transfer=True)
            return self._ticket

    def revoke(self, screen: Screen) -> bool:
        with self._lock:
            if screen is self.desktop or not self._granted(screen):
                return False
            screen._authority = None
            screen._last_claim = None
            if self._holder is screen:
                self._transfer(None)
            return True

    def open_prompt(self, main: bool, menu: bool) -> int | None:
        with self._lock:
            if self._closed:
                return None
            if self._reading:
                raise RuntimeError("a reader already waits for this character")
            self._reading = True
            self._prompt_number += 1
            request_id = uuid4().hex if main and self._outcomes is not None else None
            self._ticket = replace(self._ticket, prompt=self._prompt_number, request_id=request_id)
            self.at_main, self.at_menu = main, menu
            return self._prompt_number

    def finish_prompt(self) -> None:
        with self._lock:
            self._reading = False
            self._ticket = replace(self._ticket, prompt=None, request_id=None)

    def close(self) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            self._transfer(None)
            self.finish_prompt()
            self.inbox.put_nowait(None)
