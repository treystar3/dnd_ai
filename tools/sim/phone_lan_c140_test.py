"""(c140) A phone's invitation is single use and the desktop controls its grant."""
import base64
import datetime
import http.client
import json
import socket
import ssl
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ui.gui.bridge import Bridge
from ui.gui.phone import PhoneError, PhoneHost
from ui.gui.phone_profile import register_trial


def check(text, condition):
    assert condition, text
    print("ok   " + text)


def tls_fixture(profile, hostname="localhost"):
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    profile = Path(profile)
    profile.mkdir(exist_ok=True, parents=True)
    now = datetime.datetime.now(datetime.timezone.utc)
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, hostname)])
    cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(minutes=2))
            .not_valid_after(now + datetime.timedelta(days=2))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(hostname)]), critical=False)
            .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
            .sign(key, hashes.SHA256()))
    (profile / "test-cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    (profile / "test-key.pem").write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                             serialization.NoEncryption()))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    origin = f"https://{hostname}:{port}"
    (profile / "lan.json").write_text(json.dumps({"origin": origin, "bind": "127.0.0.1", "certfile": "test-cert.pem",
                                                 "keyfile": "test-key.pem"}), encoding="utf-8")
    return origin, profile / "test-cert.pem"


def refused(address):                                       # (f1236) another program asks for an address in use
    with socket.socket() as other:
        other.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            other.bind(address)
        except OSError:
            return True
    return False


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def run(profile):
    import time
    from urllib.parse import parse_qs, urlsplit
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    from storage.campaign import CampaignStore
    from engine.data_check import phone_problems
    from ui.gui import server as desktop

    bridge = Bridge()
    bridge.pinned = None
    host = PhoneHost(bridge, profile)
    check("a fresh profile exposes no LAN listener", not host.status()["enabled"])
    origin, cert = tls_fixture(profile)
    port = urlsplit(origin).port
    trust = ssl.create_default_context(cafile=str(cert))
    interface = "127.0.0.1"
    def call(route, body=None, token=None, *, refer=origin, authority=None):
        with closing(http.client.HTTPSConnection("localhost", port, context=trust, timeout=4)) as con:
            con._create_connection = lambda address, timeout, source: socket.create_connection((interface, port), timeout, source)
            headers = {"Content-Type": "application/json", "Origin": refer}
            if token:
                headers["Authorization"] = "Bearer " + token
            if authority:
                headers["Host"] = authority
            con.request("GET" if body is None else "POST", route, None if body is None else json.dumps(body), headers)
            response = con.getresponse()
            raw = response.read()
            return response.status, json.loads(raw) if response.getheader("Content-Type", "").startswith("application/json") else raw

    key = ec.generate_private_key(ec.SECP256R1())
    pub = key.public_key().public_numbers()
    jwk = {"kty": "EC", "crv": "P-256", "x": b64(pub.x.to_bytes(32)), "y": b64(pub.y.to_bytes(32))}

    def signed(challenge):
        der = key.sign(challenge.encode("ascii"), ec.ECDSA(hashes.SHA256()))
        r, s = utils.decode_dss_signature(der)
        return b64(r.to_bytes(32) + s.to_bytes(32))

    def open_tab(device):
        status, data = call("/challenge", {"device": device})
        check("an approved device obtains a single-use challenge", status == 200)
        challenge = data["challenge"]
        proof = {"device": device, "challenge": challenge, "signature": signed(challenge)}
        status, opened = call("/open", proof)
        check("the new tab opens parked", status == 200 and not opened["active"] and opened["control"]["prompt"] is None)
        check("a challenge cannot open a second tab", call("/open", proof)[0] == 403)
        return opened

    def rejects(fn, code):
        try:
            fn()
        except PhoneError as error:
            return error.code == code
        return False

    store = CampaignStore.open_or_create("trial", profile / "trials")
    register_trial(store, profile)
    first_id = store.phone_trial_id
    with closing(CampaignStore.open_or_create("owner", profile / "normal")) as ordinary:
        register_trial(ordinary, profile)
        with bridge.campaign("owner", "first", outcomes=ordinary.input_outcomes):
            check("a normal save cannot be shared even with a configured host", rejects(host.enable, "campaign"))

    local = desktop.make_server(bridge)
    desktop.serve(local)
    try:
        with bridge.campaign("trial", "first", outcomes=store.input_outcomes):
            check("explicit enable binds just the selected interface", host.enable()["enabled"] and host.listener.server_address[0] == "127.0.0.1")
            check("no other program can take the port while phone play is on", refused((interface, port)))
            with closing(http.client.HTTPConnection(*local.server_address, timeout=4)) as con:
                con.request("POST", "/input", body="{}", headers={"Content-Type": "application/json"})
                response = con.getresponse()
                check("the desktop listener still requires its own secret", response.status == 403)
                response.read()
            check("desktop administration is absent from the LAN listener",
                  all(call(path, {})[0] == 404 for path in ("/prefs", "/pin", "/update", "/events", "/phone/approve")))
            check("cross-origin and foreign-host requests are refused",
                  call("/pair", {}, refer="https://other.example")[0] == 403 and call("/pair", {}, authority="other.example")[0] == 403)
            old = parse_qs(urlsplit(host.invite()["url"]).fragment)["invite"][0]
            real_clock = host.clock
            host.clock = lambda: real_clock() + host.listener.settings.limits["invite_seconds"] + 1
            check("an expired invitation is refused", call("/pair", {"invite": old, "device": jwk})[0] == 409)
            host.clock = real_clock
            invite = host.invite()
            check("the QR uses the stable HTTPS origin and a fragment-only invitation",
                  invite["url"].startswith(origin + "/#") and invite["qr"].startswith("data:image/svg+xml"))
            secret = parse_qs(urlsplit(invite["url"]).fragment)["invite"][0]
            scan = {"invite": secret, "device": jwk}
            with ThreadPoolExecutor(2) as pool:
                scans = list(pool.map(lambda _: call("/pair", scan), range(2)))
            check("two simultaneous scans grant one pending request", sorted(x[0] for x in scans) == [200, 409])
            device = next(data["device"] for status, data in scans if status == 200)
            check("an unapproved phone cannot authenticate", call("/challenge", {"device": device}) == (403, {"error": "pending"}))
            host.approve(device)
            tab = open_tab(device)
            another = open_tab(device)
            token = tab["tab"]
            def await_prompt():
                until = time.monotonic() + 2
                while bridge.desktop_seat.state().prompt is None and time.monotonic() < until:
                    time.sleep(0.003)
                assert bridge.desktop_seat.state().prompt is not None
            with ThreadPoolExecutor(2) as pool:
                question = pool.submit(bridge.ask, main=True, character_id="first")
                try:
                    await_prompt()
                    _, claim = call("/claim", {"control": tab["control"], "request_id": "one"}, token)
                    current = claim["control"]
                    check("only the chosen tab can see this character", claim["active"] and not call("/state", {}, another["tab"])[1]["active"])
                    check("the desktop parks and a second tab cannot consume the current view",
                          host.status()["parked"] and not call("/view", {"control": current}, another["tab"])[1]["active"])
                    line = {"control": current, "request_id": current["request_id"], "text": "I look around"}
                    check("an input requires the returned current view", call("/input", line, token)[0] == 409)
                    _, view = call("/view", {"control": current, "after": 999999999}, token)
                    check("a fabricated cursor still receives the full snapshot", view["active"] and view["snapshot"] is not None)
                    line["ready"] = view["ready"]
                    check("Quit, menu, administration, and diagnostics stay on the PC",
                          all(call("/input", {**line, "text": t}, token)[0] == 403 for t in ("quit", "/exit", "#menu", "#report", "#debug")))
                    check("a disconnect keeps the same question open", call("/detach", {"control": current}, token)[0] == 200
                          and not question.done() and call("/input", line, token)[0] == 409)
                    status, resumed = call("/resume", {"control": current}, token)
                    check("same-tab resume replaces the old connection and its token", status == 200 and resumed["active"]
                          and resumed["tab"] != token and call("/state", {}, token)[0] == 403)
                    token, current = resumed["tab"], resumed["control"]
                    _, view = call("/view", {"control": current}, token)
                    line.update(control=current, ready=view["ready"])
                    check("a gameplay line reaches the actual durable game prompt once", call("/input", line, token)[0] == 200
                          and str(question.result(3)) == line["text"] and call("/input", line, token)[0] == 409)
                    receipts = store.input_outcomes
                    assert receipts.start("first", current["request_id"], line["text"])
                    receipts.finish("first", current["request_id"], "complete")
                    choice = {"pane": "character", "action": "use_ability", "choice": "1" * 24}
                    drawing = bridge._views["first"]
                    def show_choice(token):
                        drawing.pane("#character", [{"k": "side_begin", "cmd": "#character"},
                                     {"k": "panel", "name": "character", "data": {"actions": [{"token": token}]}},
                                     {"k": "side_end"}])
                    show_choice("2" * 24)
                    old = drawing.panes["#character"][0]["version"]
                    show_choice(choice["choice"])
                    question = pool.submit(bridge.ask, main=True, character_id="first")
                    await_prompt()
                    _, renewed = call("/view", {"control": current}, token)
                    ticket = renewed["control"]
                    source = {"cmd": "#character", "version": renewed["fresh_panes"]["#character"]}
                    tap = {"control": ticket, "ready": renewed["ready"], "request_id": ticket["request_id"], "text": choice}
                    check("a current phone prompt refuses an unoffered or replaced pane button",
                          call("/input", tap, token)[0] == 403
                          and call("/input", {**tap, "pane": {**source, "version": old}}, token)[0] == 409
                          and call("/input", {**tap, "pane": source, "text": {**choice, "choice": "2" * 24}}, token)[0] == 409
                          and not question.done())
                    check("only the offered Character action reaches its game thread exactly once",
                          call("/input", {**tap, "pane": source}, token)[0] == 200
                          and question.result(3) == choice and call("/input", {**tap, "pane": source}, token)[0] == 409)
                    assert receipts.start("first", ticket["request_id"], choice)
                    receipts.finish("first", ticket["request_id"], "complete")
                    worn = {"slot": "head", "item": {"uid": "first-hood"}, "can_disguise": True}
                    drawing.pane("#gear", [{"k": "side_begin", "cmd": "#gear"},
                                 {"k": "panel", "name": "gear", "data": {"slots": [worn]}}, {"k": "side_end"}])
                    question = pool.submit(bridge.ask, main=True, character_id="first")
                    await_prompt()
                    _, renewed = call("/view", {"control": ticket}, token)
                    ticket = renewed["control"]
                    source = {"cmd": "#gear", "version": renewed["fresh_panes"]["#gear"]}
                    mask = {"control": ticket, "ready": renewed["ready"], "request_id": ticket["request_id"],
                            "text": "  #disguise head@first-hood as Blue Rook "}
                    check("the disguise form needs the current eligible garment even when the input has whitespace",
                          call("/input", mask, token)[0] == 403
                          and call("/input", {**mask, "pane": source, "text": "  #disguise head@previous as Blue Rook "}, token)[0] == 409
                          and call("/input", {**mask, "pane": source}, token)[0] == 200
                          and str(question.result(3)) == mask["text"].strip())
                    host.reclaim(host.status()["control"], "desktop")
                    check("desktop reclaim parks the phone immediately", not call("/state", {}, token)[1]["active"])
                finally:
                    if not question.done():
                        bridge.close()
            host.disable()
            check("disabling phone play closes its socket", host.listener is None and not host.status()["enabled"])
            host.enable()
            fresh = open_tab(device)
            check("opening the saved page needs a new proof but no second scan", not fresh["active"])
            with ThreadPoolExecutor(1) as pool:
                nested = pool.submit(bridge.ask, character_id="first")
                try:
                    await_prompt()
                    token = fresh["tab"]
                    _, current = call("/claim", {"control": fresh["control"], "request_id": "nested"}, token)
                    _, view = call("/view", {"control": current["control"]}, token)
                    data = {"control": view["control"], "ready": view["ready"], "request_id": None}
                    check("a gameplay pane command cannot enter a nested question",
                          call("/input", {**data, "text": "#inventory"}, token)[0] == 403 and not nested.done())
                    check("a normal answer to the nested question is received",
                          call("/input", {**data, "text": "yes"}, token)[0] == 200 and nested.result(3) == "yes")
                finally:
                    if not nested.done():
                        bridge.close()
        with bridge.campaign("trial", "other", outcomes=store.input_outcomes):
            check("a campaign switch retires the old listener's scope even before the UI closes it",
                  call("/state", {}, token)[0] == 409 and not host.status()["enabled"])
            host.disable()
            host.enable()
            check("a device approved for the first character has no grant for the second",
                  call("/challenge", {"device": device})[0] == 403)
            host.disable()
    finally:
        host.close()
        bridge.close()
        local.shutdown()
        local.server_close()
        store.close()
    with closing(CampaignStore.open_or_create("trial", profile / "trials")) as same:
        register_trial(same, profile)
        check("a reopened save keeps the approved trial identity", same.phone_trial_id == first_id)
        interface = "127.0.0.2"
        config = profile / "lan.json"
        config.write_text(json.dumps({**json.loads(config.read_text(encoding="utf-8")), "bind": interface}), encoding="utf-8")
        with closing(Bridge()) as reopened_bridge, closing(PhoneHost(reopened_bridge, profile)) as reopened_host:
            with reopened_bridge.campaign("trial", "first", outcomes=same.input_outcomes):
                reopened_host.enable()
                fresh = open_tab(device)
                check("a different address at the same HTTPS origin reuses the phone's key after host restart",
                      fresh["host"] == tab["host"] and not fresh["active"])
                reopened_host.revoke(device)
                check("revocation invalidates both running tabs and future device proofs",
                      call("/state", {}, fresh["tab"])[0] == 403 and call("/challenge", {"device": device})[0] == 403)
                reopened_host.disable()
    from storage.campaign import DB_NAME
    db = profile / "trials" / "trial" / DB_NAME
    other = db.with_suffix(".previous")
    db.rename(other)
    with closing(CampaignStore.open_or_create("trial", profile / "trials")) as new:
        register_trial(new, profile)
        check("reusing the name for a replacement save does not inherit the grant", new.phone_trial_id != first_id)
    check("the shipped view and admission limits validate", phone_problems() == [])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="meravia-phone-") as work:
        run(Path(work))
    print("ALL PASS")
