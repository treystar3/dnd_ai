"""(c140) The opt-in LAN socket serves only the phone page and its gameplay API."""
import json
import os
import socket
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from core import paths
from ui.gui import http_body
from ui.gui.phone_profile import lan_address


class PhoneError(Exception):
    def __init__(self, status, code):
        super().__init__(code)
        self.status, self.code = status, code


FILES = {"/": ("phone.html", "text/html"), "/phone.js": ("phone.js", "text/javascript"), "/phone.css": ("phone.css", "text/css"),
         "/phone_panes.js": ("phone_panes.js", "text/javascript"), "/phone_outcomes.js": ("phone_outcomes.js", "text/javascript"), "/combat_hit.js": ("combat_hit.js", "text/javascript"),
         "/game_panes.js": ("game_panes.js", "text/javascript"), "/map.css": ("map.css", "text/css"), "/map.jpg": ("map.jpg", "image/jpeg")}
API = {"/pair", "/challenge", "/open", "/state", "/claim", "/view", "/input", "/detach", "/resume"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass   # (c140) No connection, invitation or game text enters HTTP access logs.

    def _send(self, status, data, mime="application/json"):
        raw = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=True).encode("ascii")
        if getattr(self, "unread", 0) != 0:
            http_body.settle(self, self.unread)                   # (f903) the reply is not lost to a body left unread
        self.send_response(status)
        self.send_header("Content-Type", mime if mime == "image/jpeg" else mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self.unread = http_body.declared(self.headers)
        if self.headers.get_all("Host") != [self.server.settings.authority]:
            return self._send(403, {"error": "host"})
        if self.path not in FILES:
            return self._send(404, {"error": "route"})
        filename, mime = FILES[self.path]
        try:
            data = (paths.BUNDLE / "ui/gui/web" / filename).read_bytes()
        except OSError:
            return self._send(503, {"error": "page"})
        self._send(200, data, mime)

    def do_POST(self):
        self.unread = http_body.declared(self.headers)
        settings = self.server.settings
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            return self._send(400, {"error": "json"})
        try:
            lengths = self.headers.get_all("Content-Length", [])
            size = int(lengths[0]) if len(lengths) == 1 else -1
            if not 0 < size <= 65536:
                return self._send(413, {"error": "length"})
            body = self.rfile.read(size)
            self.unread = 0
            if self.path not in API:
                return self._send(404, {"error": "route"})
            if self.headers.get_all("Host") != [settings.authority] or self.headers.get_all("Origin") != [settings.origin]:
                return self._send(403, {"error": "origin"})
            data = json.loads(body)
            if not isinstance(data, dict):
                raise ValueError("object required")
            bearer = self.headers.get("Authorization", "")
            token = bearer[7:] if bearer.startswith("Bearer ") else ""
            reply = self.server.host.request(self.server, self.path, data, token)
        except PhoneError as error:
            return self._send(error.status, {"error": error.code})
        except (ValueError, TypeError, KeyError, RecursionError):
            return self._send(400, {"error": "data"})
        self._send(200, reply)


class Listener(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"   # (f1009) on Windows the option lets a second program take the port; elsewhere it only frees a port just closed

    def __init__(self, host, settings):
        self.host, self.settings = host, settings
        self.slots = threading.BoundedSemaphore(settings.limits["connections"])
        super().__init__((settings.bind, settings.port), Handler)

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def verify_request(self, request, client_address):
        try:
            lan_address(client_address[0])
            return True
        except ValueError:
            return False

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            request.settimeout(self.settings.limits["socket_timeout_seconds"])
            with self.settings.tls.wrap_socket(request, server_side=True) as connection:
                self.finish_request(connection, client_address)
        except (OSError, ssl.SSLError):
            pass
        finally:
            self.shutdown_request(request)
            self.slots.release()
