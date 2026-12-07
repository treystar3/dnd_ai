"""(c140) A remembered browser proves possession of its P-256 private key at every tab opening."""
import base64
import binascii
import hashlib
import json
import sqlite3
from uuid import uuid4

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils


def _decode(text, size):
    if not isinstance(text, str) or len(text) != (size * 8 + 5) // 6:
        raise ValueError("invalid key encoding")
    raw = base64.b64decode(text + "=" * (-len(text) % 4), altchars=b"-_", validate=True)
    if len(raw) != size or _encode(raw) != text:
        raise ValueError("invalid key encoding")
    return raw


def _encode(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def browser_key(jwk):
    if not isinstance(jwk, dict) or jwk.get("kty") != "EC" or jwk.get("crv") != "P-256" or "d" in jwk:
        raise ValueError("a P-256 public key is required")
    x, y = (_decode(jwk.get(axis), 32) for axis in ("x", "y"))
    key = ec.EllipticCurvePublicNumbers(int.from_bytes(x, "big"), int.from_bytes(y, "big"), ec.SECP256R1()).public_key()
    canonical = json.dumps({f: jwk[f] for f in ("crv", "kty", "x", "y")}, separators=(",", ":"))
    device = _encode(hashlib.sha256(canonical.encode("ascii")).digest())
    return device, canonical, key


def proves(public_json, challenge, signature):
    try:
        _, _, key = browser_key(json.loads(public_json))
        raw = _decode(signature, 64)
        der = utils.encode_dss_signature(int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big"))
        key.verify(der, challenge.encode("ascii"), ec.ECDSA(hashes.SHA256()))
        return True
    except (ValueError, InvalidSignature, TypeError, binascii.Error):
        return False


class Grants:
    def __init__(self, profile, scope):
        self.db = sqlite3.connect(profile / "devices.db", check_same_thread=False)
        self.scope = scope
        try:
            with self.db:
                self.db.execute("CREATE TABLE IF NOT EXISTS host (singleton INTEGER PRIMARY KEY CHECK(singleton=1), id TEXT NOT NULL)")
                self.db.execute("INSERT OR IGNORE INTO host VALUES (1,?)", (uuid4().hex,))
                self.host, = self.db.execute("SELECT id FROM host WHERE singleton=1").fetchone()
                self.db.execute("""CREATE TABLE IF NOT EXISTS grants (
                    campaign TEXT NOT NULL, actor TEXT NOT NULL, device TEXT NOT NULL, public TEXT NOT NULL,
                    PRIMARY KEY(campaign,actor,device))""")
        except BaseException:
            self.db.close()
            raise

    def key(self, device):
        row = self.db.execute("SELECT public FROM grants WHERE campaign=? AND actor=? AND device=?", (*self.scope, device)).fetchone()
        return row[0] if row else None

    def devices(self):
        return [{"device": row[0]} for row in self.db.execute("SELECT device FROM grants WHERE campaign=? AND actor=? ORDER BY device", self.scope)]

    def approve(self, device, key, cap):
        with self.db:
            if self.key(device) is None and self.db.execute("SELECT COUNT(*) FROM grants").fetchone()[0] >= cap:
                return False
            self.db.execute("INSERT OR IGNORE INTO grants VALUES (?,?,?,?)", (*self.scope, device, key))
        return True

    def revoke(self, device):
        with self.db:
            self.db.execute("DELETE FROM grants WHERE campaign=? AND actor=? AND device=?", (*self.scope, device))
