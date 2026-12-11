"""(c140) One explicitly enabled HTTPS listener for the active home-trial character."""
import secrets
import sqlite3
import threading
import time
from dataclasses import asdict, dataclass, replace
from functools import partial
from pathlib import Path

from core.typed import LINE_MAX, whole
from ui.gui.handoff import Ticket
from ui.gui.phone_http import Listener, PhoneError
from ui.gui.phone_profile import Settings, profile_dir


def _secret():
    return secrets.token_urlsafe(32)


def _ticket(raw):
    if not isinstance(raw, dict):
        raise PhoneError(400, "control")
    try:
        ticket = Ticket(**raw)
    except TypeError:
        raise PhoneError(400, "control") from None
    if (set(raw) != set(asdict(ticket)) or
            any(type(raw[name]) is not str for name in ("campaign_id", "character_id", "epoch")) or
            any(type(raw[name]) is not int for name in ("generation", "connection")) or
            (ticket.prompt is not None and type(ticket.prompt) is not int) or
            (ticket.request_id is not None and type(ticket.request_id) is not str)):
        raise PhoneError(400, "control")
    return ticket


@dataclass
class Tab:
    device: str
    screen: object
    touched: float
    last: Ticket
    detached: bool = False
    ready: str | None = None
    ready_for: Ticket | None = None
    cursor: int | None = None

    def forget_view(self):
        self.ready = self.ready_for = self.cursor = None


class PhoneHost:
    def __init__(self, bridge, profile=None, *, clock=time.monotonic):
        self.bridge = bridge
        self.profile = Path(profile or profile_dir()).resolve()
        self.clock = clock
        self.listener = None
        self.seat = None
        self.grants = None
        self.invitation = None
        self.pending = None
        self.tabs = {}
        self.challenges = {}

    def _scope(self):
        store = getattr(self.bridge._outcomes, "store", None)
        trial_id = getattr(store, "phone_trial_id", None)
        if not trial_id or self.bridge.closed or self.bridge.local_input_only or store.root.resolve().parent != self.profile / "trials":
            return None
        return trial_id, self.bridge.desktop_seat.state().character_id

    def _current(self):
        return (self.listener is not None and self.seat is self.bridge.desktop_seat
                and self.grants.scope == self._scope())

    def status(self):
        with self.bridge.lock:
            current = self._current()
            if current:
                self._expire()
            seat = self.bridge.desktop_seat
            return {"eligible": self._scope() is not None, "configured": (self.profile / "lan.json").is_file(),
                    "enabled": current, "parked": not seat.desktop_active() if current else False,
                    "control": asdict(seat.state()) if current else None,
                    "pending": [{"device": self.pending[0]}] if current and self.pending else [],
                    "devices": self.grants.devices() if current else []}

    def enable(self):
        with self.bridge.lock:
            scope = self._scope()
            if scope is None or (self.listener is not None and not self._current()):
                raise PhoneError(409, "campaign")
            if self.listener is not None:
                return self.status()
            try:
                from ui.gui.phone_keys import Grants
                settings = Settings.load(self.profile)
                listener = Listener(self, settings)
            except (ImportError, OSError, ValueError, KeyError, TypeError):
                raise PhoneError(409, "setup") from None
            try:
                grants = Grants(self.profile, scope)
            except (OSError, sqlite3.Error):
                listener.server_close()
                raise PhoneError(503, "storage") from None
            self.seat, self.grants, self.listener = self.bridge.desktop_seat, grants, listener
            threading.Thread(target=listener.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True, name="phone-lan").start()
            return self.status()

    def _expire(self):
        now, limits = self.clock(), self.listener.settings.limits
        if self.invitation and now >= self.invitation[1]:
            self.invitation = None
        if self.pending and now >= self.pending[2]:
            self.pending = None
        for token, (_, end) in list(self.challenges.items()):
            if now >= end:
                del self.challenges[token]
        for token, tab in list(self.tabs.items()):
            idle = now - tab.touched
            if idle >= limits["idle_tab_seconds"]:
                self.seat.revoke(tab.screen)
                del self.tabs[token]
            elif not tab.detached and idle >= limits["disconnect_seconds"] and self.seat.active_for(tab.screen, tab.last):
                deadline = tab.touched + limits["disconnect_seconds"] + limits["resume_seconds"]
                tab.detached = self.seat.detach(tab.screen, tab.last, deadline)
                tab.forget_view()

    def _enabled(self):
        if not self._current():
            raise PhoneError(409, "campaign")
        self._expire()

    def invite(self):
        import segno
        with self.bridge.lock:
            self._enabled()
            code = _secret()
            self.invitation = code, self.clock() + self.listener.settings.limits["invite_seconds"]
            self.pending = None
            url = f"{self.listener.settings.origin}/#invite={code}&host={self.grants.host}"
            return {"url": url, "qr": segno.make_qr(url).svg_data_uri(scale=5, light="white")}

    def approve(self, device):
        with self.bridge.lock:
            self._enabled()
            if not self.pending or device != self.pending[0]:
                raise PhoneError(409, "pending")
            if not self.grants.approve(device, self.pending[1], self.listener.settings.limits["grants"]):
                raise PhoneError(409, "limit")
            self.pending = None
            return self.status()

    def revoke(self, device):
        with self.bridge.lock:
            self._enabled()
            if not isinstance(device, str):
                raise PhoneError(400, "device")
            self.grants.revoke(device)
            if self.pending and self.pending[0] == device:
                self.pending = None
            for key, tab in list(self.tabs.items()):
                if tab.device == device:
                    self.seat.revoke(tab.screen)
                    del self.tabs[key]
            self.challenges = {k: v for k, v in self.challenges.items() if v[0] != device}
            return self.status()

    def reclaim(self, control, request_id):
        with self.bridge.lock:
            self._enabled()
            if not self.seat.claim(self.seat.desktop, _ticket(control), request_id):
                raise PhoneError(409, "control")
            return self.status()

    def disable(self):
        with self.bridge.lock:
            listener = self.listener
            if listener is not None:
                for tab in self.tabs.values():
                    self.seat.revoke(tab.screen)
                if self._current() and not self.seat.desktop_active():
                    self.seat.claim(self.seat.desktop, self.seat.state(), _secret())
                self.listener = self.seat = None
                self.grants.db.close()
                self.grants = self.invitation = self.pending = None
                self.tabs.clear()
                self.challenges.clear()
        if listener is not None:
            listener.shutdown()
            listener.server_close()
        return self.status()

    def close(self):
        self.disable()

    def _access(self, route, data):
        from ui.gui.phone_keys import browser_key, proves
        limits = self.listener.settings.limits
        if route == "/pair":
            if not self.invitation or data.get("invite") != self.invitation[0]:
                raise PhoneError(409, "invite")
            device, jwk, _ = browser_key(data.get("device"))
            self.pending = device, jwk, self.invitation[1]
            self.invitation = None
            return {"device": device, "host": self.grants.host}
        device = data.get("device")
        if not isinstance(device, str) or len(device) != 43:
            raise PhoneError(403, "grant")
        key = self.grants.key(device)
        if key is None:
            raise PhoneError(403, "pending" if self.pending and self.pending[0] == device else "grant")
        if route == "/challenge":
            if len(self.challenges) >= limits["challenges"]:
                raise PhoneError(429, "limit")
            challenge = _secret()
            self.challenges[challenge] = device, self.clock() + limits["challenge_seconds"]
            return {"challenge": challenge, "host": self.grants.host}
        challenge = data.get("challenge")
        proof = self.challenges.pop(challenge, None) if isinstance(challenge, str) else None
        if not proof or proof[0] != device or not proves(key, challenge, data.get("signature")):
            raise PhoneError(403, "proof")
        if len(self.tabs) >= limits["tabs"]:
            raise PhoneError(429, "limit")
        token = _secret()
        tab = Tab(device, self.seat.grant(), self.clock(), self.seat.state())
        self.tabs[token] = tab
        return {**self._state(tab), "tab": token}

    def _state(self, tab):
        ticket = self.seat.state()
        active = self.seat.active_for(tab.screen, tab.last)
        if not active:
            ticket = replace(ticket, prompt=None, request_id=None)
        return {"active": active, "detached": tab.detached, "control": asdict(ticket), "host": self.grants.host}

    def request(self, listener, route, data, bearer):
        with self.bridge.lock:
            if listener is not self.listener:
                raise PhoneError(403, "tab")
            self._enabled()
            if route in ("/pair", "/challenge", "/open"):
                return self._access(route, data)
            tab = self.tabs.get(bearer)
            if tab is None:
                raise PhoneError(403, "tab")
            tab.touched = self.clock()
            if route == "/state":
                return self._state(tab)
            ticket = _ticket(data.get("control"))
            if route == "/claim":
                claim_id = data.get("request_id")
                if not isinstance(claim_id, str) or not 0 < len(claim_id) <= 128:
                    raise PhoneError(400, "request")
                result = self.seat.claim(tab.screen, ticket, claim_id)
                if result is None:
                    raise PhoneError(409, "control")
                if (result.generation, result.connection) != (tab.last.generation, tab.last.connection):
                    tab.forget_view()
                tab.last, tab.detached = result, False
                return self._state(tab)
            if route == "/detach":
                if not self.seat.detach(tab.screen, ticket, self.clock() + listener.settings.limits["resume_seconds"]):
                    raise PhoneError(409, "control")
                tab.last, tab.detached = ticket, True
                tab.forget_view()
                return self._state(tab)
            if route == "/resume":
                result = self.seat.resume(tab.screen, ticket)
                if result is None:
                    raise PhoneError(409, "control")
                del self.tabs[bearer]
                token = _secret()
                self.tabs[token] = tab
                tab.last, tab.detached = result, False
                tab.forget_view()
                return {**self._state(tab), "tab": token}
            if route == "/view":
                after = data.get("after")
                if after is not None and (type(after) is not int or after < 0):
                    raise PhoneError(400, "cursor")
                if tab.cursor is None or (after is not None and after > tab.cursor):
                    after = None
                view = self.bridge.screen_view(tab.screen, ticket, after=after)
                if not view["active"]:
                    tab.forget_view()
                    return self._state(tab)
                latest = _ticket(view["control"])
                if latest != tab.ready_for:
                    tab.ready = _secret()
                    tab.ready_for = latest
                tab.last, tab.cursor = latest, view["cursor"]
                return {**view, "ready": tab.ready, "host": self.grants.host}
            if route != "/input":
                raise PhoneError(404, "route")
            from ui.gui.projection import game_command
            text = data.get("text")
            playable = whole(text[:LINE_MAX]).strip() if isinstance(text, str) else ""
            seat = self.seat
            if (not tab.ready or data.get("ready") != tab.ready or tab.ready_for != ticket
                    or not seat.active_for(tab.screen, ticket) or ticket != seat.state()):
                raise PhoneError(409, "view")
            source = data.get("pane")
            pane_check = None
            if source is not None:
                action = playable if isinstance(text, str) else text
                pane_check = partial(self.bridge._views[ticket.character_id].current_pane, source, action)
                if not seat.at_main or not pane_check():
                    raise PhoneError(409, "pane")
            # (c141) The Character and disguise controls must have been offered to this player.
            scoped = isinstance(text, dict) or playable.lower().startswith("#disguise ")
            playable_input = pane_check is not None if scoped else game_command(playable)
            if not playable_input or (not seat.at_main and playable.startswith("#")):
                raise PhoneError(403, "command")
        # (c140) The game owner must acquire the gate to durably accept this line.
        if not seat.submit(tab.screen, ticket, text, request_id=data.get("request_id"), pane_check=pane_check):
            raise PhoneError(409, "prompt")
        return {"ok": True}
