"""(f903) A reply sent while the request's body is still unread reaches the client. Both local servers (the game window's,
ui/gui/server.py, and the phone listener's, ui/gui/phone_http.py) refuse some requests before reading their body: a missing or
wrong token, a length out of bounds, a wrong content type. On Windows such a reply could be lost: the client got "connection
aborted" instead of the answer (gui_test's oversize check failed about 1 run in 3), most often when other threads of the process
kept the client from reading at once. On the window's kept-alive connections the unread bytes were also read as the next request.
Every reply sent while a declared body is unread now first reads and throws that body away (ui/gui/http_body.settle, up to DRAIN
bytes, within WAIT seconds) and closes the connection after it. Held here, with two busy threads in the process (as the game's own
threads are in gui_test), each repeated check made through urllib, as gui_test makes its requests:
- the window's server: a body over its limit is answered 413 every time; a POST and a GET carrying a body without the token are
  answered 403 every time;
- that early reply closes the connection, so the body is never read as a second request (a raw socket reads what follows);
- a body declared but never sent: the 413 still comes, within the wait; a body declared over DRAIN: the server is not held
  reading it; a length written in other digits (a superscript two), or in 5000 digits, is answered, not dropped;
- an ordinary POST is still answered 200 and keeps its connection open for the next request;
- the phone listener's handler: a body over its limit is answered 413 every time, a body of the wrong type 400 every time, an
  ordinary request 200; and the real listener, over TLS as it runs, answers the oversize body 413 every time.
Run: python tools/sim/unread_body_903_test.py"""
import datetime
import json
import os
import socket
import ssl
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
os.chdir(tempfile.mkdtemp())
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


from ui.gui import http_body, phone_http, server   # noqa: E402
from ui.gui.bridge import Bridge                     # noqa: E402

REPEAT, MORE = 60, 30                                # requests for the case that found the fault; for each further case
busy = threading.Event()


def spin():
    while not busy.is_set():
        sum(range(20000))


def ask(url: str, body: bytes, headers: dict, method: str = "POST", context=None) -> int | str:
    r = urllib.request.Request(url, data=body, method=method, headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(r, timeout=10, context=context) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError as e:
        return type(e).__name__


def tally(times: int, want: int, *a, **k) -> tuple[bool, list]:
    out = [ask(*a, **k) for _ in range(times)]
    return out.count(want) == times, [o for o in out if o != want][:5]


def raw(port: int, head: bytes, body: bytes, wait: float = 10.0) -> tuple[int | str, dict, bytes]:
    """One request on a raw socket: the status, the headers, and whatever the server sent after the first reply."""
    s = socket.create_connection(("127.0.0.1", port), timeout=wait)
    try:
        s.sendall(head + body)
        data = b""
        while b"\r\n\r\n" not in data:
            got = s.recv(65536)
            if not got:
                return "closed before a reply", {}, b""
            data += got
        top, rest = data.split(b"\r\n\r\n", 1)
        lines = top.decode("latin-1").split("\r\n")
        headers = {k.strip().lower(): v.strip() for k, v in (line.split(":", 1) for line in lines[1:])}
        want = int(headers.get("content-length", "0"))
        while len(rest) < want:
            got = s.recv(65536)
            if not got:
                break
            rest += got
        after = rest[want:]
        s.settimeout(1.0)
        try:
            while True:
                got = s.recv(65536)
                if not got:
                    break
                after += got
        except OSError:
            pass
        return int(lines[0].split()[1]), headers, after
    except OSError as e:
        return type(e).__name__, {}, b""
    finally:
        s.close()


def reply(f) -> bytes:
    """One whole reply from a kept-alive connection's file: its head, with its body read to its Content-Length."""
    head = b""
    while not head.endswith(b"\r\n\r\n"):
        line = f.readline()
        if not line:
            break
        head += line
    length = next((int(x.split(b":", 1)[1]) for x in head.split(b"\r\n") if x.lower().startswith(b"content-length:")), 0)
    f.read(length)
    return head


for _ in range(2):
    threading.Thread(target=spin, daemon=True).start()

# ---------------------------------------------------------------- the game window's server
srv = server.make_server(Bridge())
server.serve(srv)
base = srv.url.split("/?")[0]
port = int(base.rsplit(":", 1)[1])
tok = srv.token
big = json.dumps({"theme": "dark", "pad": "x" * 70000}).encode()
mid = json.dumps({"theme": "dark", "pad": "x" * 30000}).encode()


def window_head(length, token=tok) -> bytes:
    return (f"POST /prefs HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nContent-Type: application/json\r\nX-Token: {token}\r\n"
            f"Content-Length: {length}\r\n\r\n").encode("latin-1")


ok, other = tally(REPEAT, 413, base + "/prefs", big, {"X-Token": tok})
check(f"1. the window's server: a body over its limit is answered 413 on every one of {REPEAT} requests", ok, other)
ok, other = tally(MORE, 403, base + "/prefs", mid, {"X-Token": "nope"})
check(f"...a POST carrying a body without the right token is answered 403 on every one of {MORE}", ok, other)
ok, other = tally(MORE, 403, base + "/prefs", mid, {"X-Token": "nope"}, method="GET")
check(f"...a GET carrying a body without the right token is answered 403 on every one of {MORE}", ok, other)

small = b'{"theme":"dark"}\r\n'
status, headers, after = raw(port, window_head(len(small), token="nope"), small)
check("2. that early reply closes the connection, so the body is never read as a second request",
      status == 403 and headers.get("connection", "").lower() == "close" and after == b"", (status, headers, after[:80]))

t0 = time.time()
status, _, _ = raw(port, window_head(70000), b"x" * 1000)
took = time.time() - t0
check(f"3. a body declared but never sent: the 413 still comes, within the wait ({http_body.WAIT} s)",
      status == 413 and took < http_body.WAIT + 3, (status, round(took, 2)))
t0 = time.time()
status, _, _ = raw(port, window_head(http_body.DRAIN + 1), b"x" * 1000, wait=5)
took = time.time() - t0
check(f"...a body declared over DRAIN ({http_body.DRAIN} bytes): the server is not held reading it",
      took < http_body.WAIT / 2, (status, round(took, 2)))
status, _, _ = raw(port, window_head("\xb2"), b"{}")
check("...a length written in other digits (a superscript two) is answered 400, not dropped", status == 400, status)
status, _, _ = raw(port, window_head("9" * 5000), b"{}")
check("...and a length of 5000 digits, too long for a number, is answered too", isinstance(status, int) and status in (400, 413),
      status)

ok_body = b'{"theme":"dark"}'
s = socket.create_connection(("127.0.0.1", port), timeout=5)
f = s.makefile("rb")
s.sendall(window_head(len(ok_body)) + ok_body)
first = reply(f)
s.sendall(f"GET /prefs HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nX-Token: {tok}\r\n\r\n".encode("ascii"))
second = reply(f)
f.close()
s.close()
check("4. an ordinary POST is still answered 200 and keeps its connection open for the next request",
      first.startswith(b"HTTP/1.1 200") and b"connection: close" not in first.lower() and second.startswith(b"HTTP/1.1 200"),
      (first[:60], second[:60]))


# ---------------------------------------------------------------- the phone listener's handler, over plain HTTP
class Plain(ThreadingHTTPServer):
    daemon_threads = True


class Host:
    def request(self, server_, path, data, token):
        return {"ok": True}


ph = Plain(("127.0.0.1", 0), phone_http.Handler)
pport = ph.server_address[1]
ph.settings = SimpleNamespace(authority=f"127.0.0.1:{pport}", origin=f"http://127.0.0.1:{pport}")
ph.host = Host()
threading.Thread(target=ph.serve_forever, daemon=True).start()
purl, origin = f"http://127.0.0.1:{pport}/state", {"Origin": f"http://127.0.0.1:{pport}"}
ok, other = tally(REPEAT, 413, purl, big, origin)
check(f"5. the phone listener's handler: a body over its limit is answered 413 on every one of {REPEAT} requests", ok, other)
ok, other = tally(MORE, 400, purl, mid, {**origin, "Content-Type": "text/plain"})
check(f"...a body of the wrong type is answered 400 on every one of {MORE}", ok, other)
check("...and an ordinary request is still answered 200", ask(purl, b'{"a": 1}', origin) == 200)
status, _, _ = raw(pport, (f"POST /state HTTP/1.1\r\nHost: 127.0.0.1:{pport}\r\nOrigin: http://127.0.0.1:{pport}\r\n"
                           "Content-Type: application/json\r\nContent-Length: \xb2\r\n\r\n").encode("latin-1"), b"{}")
check("...a length written in other digits is answered, not dropped", isinstance(status, int) and status in (400, 413), status)
status, _, _ = raw(pport, (f"POST /state HTTP/1.1\r\nHost: 127.0.0.1:{pport}\r\nOrigin: http://127.0.0.1:{pport}\r\n"
                           f"Content-Type: application/json\r\nContent-Length: {'9' * 5000}\r\n\r\n").encode("latin-1"), b"{}")
check("...and a length of 5000 digits is answered, not dropped", isinstance(status, int) and status in (400, 413), status)
ph.shutdown()

# ---------------------------------------------------------------- the real phone listener, over TLS as it runs
from cryptography import x509                                                        # noqa: E402
from cryptography.hazmat.primitives import hashes, serialization                     # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec                             # noqa: E402
from cryptography.x509.oid import NameOID                                            # noqa: E402

folder = Path(tempfile.mkdtemp())
now = datetime.datetime.now(datetime.timezone.utc)
key = ec.generate_private_key(ec.SECP256R1())
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
        .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(minutes=2))
        .not_valid_after(now + datetime.timedelta(days=1)).sign(key, hashes.SHA256()))
(folder / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
(folder / "key.pem").write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                   serialization.NoEncryption()))
tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
tls.load_cert_chain(folder / "cert.pem", folder / "key.pem")
settings = SimpleNamespace(bind="127.0.0.1", port=0, tls=tls, limits={"connections": 8, "socket_timeout_seconds": 5})
listener = phone_http.Listener(Host(), settings)
lport = listener.server_address[1]
settings.authority, settings.origin = f"127.0.0.1:{lport}", f"https://127.0.0.1:{lport}"
threading.Thread(target=listener.serve_forever, daemon=True).start()
trust = ssl.create_default_context()
trust.check_hostname, trust.verify_mode = False, ssl.CERT_NONE                       # the test's own certificate
ok, other = tally(MORE, 413, f"https://127.0.0.1:{lport}/state", big, {"Origin": settings.origin}, context=trust)
check(f"6. the real phone listener, over TLS: a body over its limit is answered 413 on every one of {MORE} requests", ok, other)
check("...and an ordinary request is still answered 200",
      ask(f"https://127.0.0.1:{lport}/state", b'{"a": 1}', {"Origin": settings.origin}, context=trust) == 200)
listener.shutdown()

busy.set()
os.chdir(ROOT)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
