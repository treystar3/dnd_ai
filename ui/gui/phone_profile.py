"""(c140) The home trial belongs to one Windows profile and a separate campaign library."""

import hashlib
import json
import os
import socket
import ssl
from dataclasses import dataclass
from functools import cache
from ipaddress import IPv4Address, IPv4Network, ip_address
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from core import paths
from core import yamlio


@cache
def policy(section):
    return yamlio.safe_load((paths.BUNDLE / "data/runtime/phone.yaml").read_text(encoding="utf-8"))[section]


def profile_dir():
    override = os.environ.get("MERAVIA_PHONE_PROFILE")
    if override:
        return Path(override).resolve()
    return (Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share") / "Meravia" / "phone").resolve()


def register_trial(store, profile=None):
    from storage.campaign import DB_NAME
    profile = Path(profile or profile_dir()).resolve()
    root = store.root.resolve()
    store.phone_trial_id = None
    if root.parent != profile / "trials":
        return
    db = root / DB_NAME
    stat = db.stat()
    if db.resolve() != db or stat.st_nlink != 1 or not stat.st_ino:
        return
    # (c140) Restoring a copy or reusing a save name requires approval for the replacement database.
    with store.transaction():
        store.execute("CREATE TABLE IF NOT EXISTS phone_trial (singleton INTEGER PRIMARY KEY CHECK(singleton = 1), id TEXT NOT NULL)")
        store.execute("INSERT OR IGNORE INTO phone_trial VALUES (1, ?)", (uuid4().hex,))
        campaign_id, = store._db.execute("SELECT id FROM phone_trial WHERE singleton = 1").fetchone()
    physical = [campaign_id, os.path.normcase(str(root)), stat.st_dev, stat.st_ino, getattr(stat, "st_birthtime_ns", None)]
    store.phone_trial_id = hashlib.sha256(json.dumps(physical).encode()).hexdigest()


PRIVATE = tuple(IPv4Network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8"))


def lan_address(value):
    address = ip_address(value)
    if not isinstance(address, IPv4Address) or not any(address in net for net in PRIVATE):
        raise ValueError("LAN address required")
    return str(address)


@dataclass(frozen=True)
class Settings:
    origin: str
    authority: str
    bind: str
    port: int
    tls: ssl.SSLContext
    limits: dict

    @classmethod
    def load(cls, profile):
        data = json.loads((profile / "lan.json").read_text(encoding="utf-8"))
        origin = urlsplit(data["origin"])
        if (origin.scheme != "https" or not origin.hostname or origin.username is not None
                or origin.password is not None or origin.path not in ("", "/") or origin.query or origin.fragment):
            raise ValueError("a stable HTTPS origin is required")
        try:
            ip_address(origin.hostname)
        except ValueError:
            pass
        else:
            raise ValueError("a DNS name is required")
        port = origin.port or 443
        authority = origin.hostname if port == 443 else f"{origin.hostname}:{port}"
        bind = lan_address(data.get("bind") or socket.gethostbyname(origin.hostname))
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.minimum_version = ssl.TLSVersion.TLSv1_2
        tls.load_cert_chain(profile / data["certfile"], profile / data["keyfile"])
        return cls("https://" + authority, authority, bind, port, tls, policy("lan"))
