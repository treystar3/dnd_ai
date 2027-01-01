"""(c140) Two local windows have distinct control when either can hand the game to a phone."""
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def launch_probe():
    _, _, frozen, flag = sys.argv
    profile = Path(os.environ["MERAVIA_PHONE_PROFILE"]).resolve()   # as profile_dir() gives it
    installed = profile.parent / "installed"
    if frozen == "built":
        installed.mkdir(exist_ok=True)
        sys.frozen, sys._MEIPASS, sys.executable = True, str(ROOT), str(installed / "Meravia.exe")
    ordinary_saves = Path(os.environ["MERAVIA_SAVES"])
    ordinary_logs = installed / "logs" if frozen == "built" else Path(os.environ["MERAVIA_LOGS"])
    trial = flag == "--phone-trial"
    from core import paths
    from engine.session import CampaignSession
    from ui import gui

    def at_window(game, title):
        from storage import saves
        expected = profile / "trials" if trial else ordinary_saves
        assert saves.folder_of() == expected and gui.server.prefs_path().parent == expected
        assert paths.written("logs/turns.jsonl").parent == (profile / "logs" if trial else ordinary_logs)

    sys.argv = [str(ROOT / "main.py"), flag]
    with patch.object(gui, "launch", side_effect=at_window) as window, patch.object(CampaignSession, "open") as opened:
        runpy.run_path(sys.argv[0], run_name="__main__")
        window.assert_called_once()
        opened.assert_not_called()


if sys.argv[1:2] == ["--probe-launch"]:
    launch_probe()
    sys.exit(0)

from ui.gui.bridge import Bridge
from core.typed import LINE_MAX
from ui.gui.desktop import DesktopScreens
from ui.gui import server


def check(message, value):
    if not value:
        raise AssertionError(message)
    print("ok   " + message)


bridge = Bridge()
windows = DesktopScreens(bridge)
one, two = windows.open(), windows.open()
with bridge.campaign("trial", "first"):
    seat = bridge.seat("first")
    seat.open_prompt(main=True, menu=False)
    original = seat.state()
    check("opening a second PC window leaves the first in control",
          windows.active(one) and not windows.active(two))
    check("an unstamped browser cannot answer for either window", not windows.active(None))
    # (c140) The phone handoff can race the most recent status seen at the PC.
    phone = seat.grant()
    assert seat.claim(phone, original, "phone")
    check("both local windows park on a phone takeover", not windows.active(one) and not windows.active(two))
    check("an older reclaim cannot take control", not windows.reclaim(two, asdict(original), "old"))
    observed = windows.status(two)["control"]
    check("a parked window sees no prompt or submission id", observed["prompt"] is None and observed["request_id"] is None)
    check("an explicit PC reclaim selects just that window", windows.reclaim(two, observed, "pc")
          and windows.active(two) and not windows.active(one))
    check("the old desktop window has no live submission stamp", windows.status(one)["control"]["request_id"] is None)


def through_loopback():
    bridge = Bridge()
    srv = server.make_server(bridge)
    server.serve(srv)
    origin = srv.url.split("/?")[0]

    def window():
        with urllib.request.urlopen(srv.url, timeout=4) as res:
            return re.search(r'DESKTOP_SCREEN = "([^"]+)"', res.read().decode()).group(1)

    def post(path, tab, body, proof=None):
        headers = {"X-Token": srv.token, "X-Screen": tab, "Content-Type": "application/json"}
        if proof:
            headers["X-View"] = proof
        request = urllib.request.Request(origin + path, json.dumps(body).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=4) as res:
                return res.status, json.load(res)
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.load(error)

    def event(tab):
        with urllib.request.urlopen(f"{origin}/events?t={srv.token}&screen={tab}", timeout=4) as stream:
            for line in stream:
                if line.startswith(b"data: "):
                    return json.loads(line[6:])
        raise AssertionError("stream ended before delivery")

    try:
        first, second = window(), window()
        long_line = "a" * LINE_MAX + "b" * 600
        with patch.object(bridge, "submit", return_value=True) as submit:
            check("the local window caps typed input before admission",
                  post("/input", first, {"text": long_line})[0] == 200)
            submit.assert_called_once_with(long_line[:LINE_MAX])
        with bridge.campaign("trial", "first"):
            seat = bridge.desktop_seat
            seat.open_prompt(main=True, menu=False)
            original = asdict(seat.state())
            parked = event(second)
            check("a second browser receives only availability", parked["k"] == "screen"
                  and not parked["active"] and parked["control"]["prompt"] is None)
            check("copying the selected browser's prompt cannot submit from its sibling",
                  post("/input", second, {"text": "wait", "control": original})[0] == 409)
            status, result = post("/phone/reclaim", second, {"control": parked["control"], "request_id": "explicit"})
            active = result["screen"]["control"]
            check("a fresh desktop claim waits for its game view", status == 200
                  and post("/input", second, {"text": "wait", "control": active})[0] == 409)
            snapshot = event(second)
            proof = snapshot["view"]["ready"]
            check("the snapshot contains the unanswered question and the old window is parked",
                  snapshot["k"] == "takeover" and snapshot["view"]["prompt"]["control"] == active
                  and not event(first)["active"])
            check("only the window that received the view can answer",
                  post("/input", first, {"text": "old", "control": active}, proof)[0] == 409
                  and post("/input", second, {"text": long_line, "control": active}, proof)[0] == 200
                  and seat.read()[0] == long_line[:LINE_MAX])
    finally:
        bridge.close()
        srv.shutdown()
        srv.server_close()


through_loopback()
with tempfile.TemporaryDirectory(prefix="meravia-launch-") as temp:
    root = Path(temp)
    env = dict(os.environ, MERAVIA_PHONE_PROFILE=str(root / "profile"), MERAVIA_SAVES=str(root / "ordinary-saves"),
               MERAVIA_LOGS=str(root / "ordinary-logs"), MERAVIA_NO_SERVER="1", DND_BACKEND="llama")
    for mode in ("source", "built"):
        for flag in ("--gui", "--phone-trial"):
            subprocess.run([sys.executable, str(Path(__file__).resolve()), "--probe-launch", mode, flag],
                           cwd=root, env=env, check=True, timeout=30)
            print(f"ok   {mode} {flag} chooses its own save and log folders before opening a campaign")
print("ALL PASS")
