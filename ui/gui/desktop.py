"""(c140) A loopback window can reclaim the desktop seat without giving its other tabs control."""
import hmac
import secrets
from dataclasses import asdict

from ui.gui.handoff import Ticket


class DesktopScreens:
    def __init__(self, bridge):
        self.bridge = bridge
        self._key = secrets.token_bytes(32)
        self._selected = None

    def _signature(self, nonce):
        return hmac.digest(self._key, nonce.encode("ascii"), "sha256").hex()

    def open(self):
        nonce = secrets.token_hex(16)
        window = nonce + "." + self._signature(nonce)
        with self.bridge.lock:
            if self._selected is None:
                self._selected = window
        return window

    def known(self, window):
        if not isinstance(window, str) or len(window) != 97 or not window.isascii():
            return False
        nonce, sep, signature = window.partition(".")
        return bool(sep) and len(nonce) == 32 and hmac.compare_digest(signature, self._signature(nonce))

    def active(self, window):
        with self.bridge.lock:
            seat = self.bridge.desktop_seat
            return seat is None or (window == self._selected and seat.desktop_active())

    def proof(self, window, ticket):
        if window is None or not (ticket.generation or ticket.connection):
            return None
        identity = f"{window}:{ticket.epoch}:{ticket.generation}:{ticket.connection}"
        return self._signature(identity)

    def permits_input(self, window, supplied):
        with self.bridge.lock:
            if not self.active(window):
                return False
            seat = self.bridge.desktop_seat
            expected = self.proof(window, seat.state()) if seat else None
            return expected is None or (isinstance(supplied, str) and supplied.isascii() and hmac.compare_digest(expected, supplied))

    def status(self, window):
        with self.bridge.lock:
            seat = self.bridge.desktop_seat
            if seat is None:
                return {"active": True, "control": None}
            control = asdict(seat.state())
            active = self.active(window)
            if not active:
                control.update(prompt=None, request_id=None)
            return {"active": active, "control": control}

    def reclaim(self, window, control, request):
        if (not self.known(window) or not isinstance(control, dict) or not isinstance(request, str)
                or not 0 < len(request) <= 128):
            return False
        with self.bridge.lock:
            seat = self.bridge.desktop_seat
            if seat is None:
                return False
            current = self.status(window)["control"]
            if control.keys() != current.keys() or any(type(control[k]) is not type(v) for k, v in current.items()):
                return False
            observed = Ticket(**control)
            claimed = seat.claim(seat.desktop, observed, window + ":" + request)
            if claimed is None or claimed.generation != seat.state().generation:
                return False
            self._selected = window
            return True
