"""(f961) The private phone host plays main's own game: its launcher, its private door, and a whole character from the Threshold on.
No model, no Tailscale and no graphics card are used: each is a stand-in. Held here:
- the launcher: none of the owner's DND_ trial settings reach the game, and its saves, logs and run files are its own;
- the PC's Tailscale identity is pinned at the first start, and a change of account, machine or address is refused;
- a Tailscale service that is already there is never replaced; the private route is made again after a drop, an unreadable answer or
  a start that failed, and closed at the end; only what the owner must put right closes the host;
- the model is loaded only when the card is free and no other model server runs, and once only; one that failed since is loaded
  again at the next opening, and by the very call that finds it gone, which then goes on;
- a second start while a host runs says so, and leaves the running host's status and stop files alone;
- the door: another host name, account, origin or an old page is refused, and so are quitting, deleting, updating and pairing;
- a fault that ends a game is written to the crash log and told on the home page, and the next game opens;
- creation, a reload in the middle of it, the first turns, the menu and the saved game reopened, in main's own solo loop;
- a line sent for a question already answered is refused, so a retry never plays twice;
- the desktop window's page carries none of the phone's files.
Run: python tools/sim/travel_host_961_test.py"""
from contextlib import ExitStack
import http.client
import json
import os
from pathlib import Path
import random
import re
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
scratch = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
folder = Path(scratch.name)
os.environ.update(MERAVIA_SAVES=str(folder / "campaigns"), MERAVIA_LOGS=str(folder / "reports"),
                  MERAVIA_RUN=str(folder / "run"), MERAVIA_NO_SERVER="1")
import simlib                                      # noqa: E402
from character import creation                     # noqa: E402
from llm.contracts import ClassInterpretation      # noqa: E402
from llm.errors import Cancelled, Failure                     # noqa: E402
from storage import saves                          # noqa: E402
from tools import play_travel as trip              # noqa: E402
from ui.gui import server, travel                  # noqa: E402

HOST = "phone.test.ts.net"
OWNER = "owner@example.test"


def online():
    return dict(BackendState="Running", Self=dict(UserID=9, DNSName="pc.test.ts.net.", Online=True, ID="node"),
                User={"9": dict(LoginName=OWNER)})


class Launcher(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_settings_are_mains_own(self):
        with patch.dict(os.environ, DND_PHYSICAL_PLACEMENT="1", DND_ACTION_CONTRACT_PILOT="1"):
            env = trip.settings(self.folder)
        self.assertEqual([k for k in env if k.startswith("DND_")], [])
        for name, sub in [("MERAVIA_SAVES", "campaigns"), ("MERAVIA_LOGS", "reports"), ("MERAVIA_RUN", "run")]:
            self.assertEqual(Path(env[name]), self.folder / "main" / sub)
        self.assertEqual(Path(env["MERAVIA_MODELS"]).name, "models")
        self.assertEqual(Path(env["MERAVIA_MODELS"]).parent, Path(env["MERAVIA_RUNTIME"]).parent)

    def test_identity_is_pinned(self):
        self.assertEqual(("pc.test.ts.net", OWNER), trip.identity(online(), self.folder))
        for change in ({"Online": False}, {"ID": "different"}, {"UserID": 10}, {"DNSName": "elsewhere.test.ts.net."}):
            state = online()
            state["Self"].update(change)
            with self.assertRaises(ValueError):
                trip.identity(state, self.folder)
        self.assertEqual(("pc.test.ts.net", OWNER), trip.identity(online(), self.folder))

    def test_damaged_pin_is_told(self):
        (self.folder / "computer.json").write_text("", encoding="utf8")
        with self.assertRaisesRegex(trip.Refused, "damaged"):
            trip.identity(online(), self.folder)

    def test_a_log_held_elsewhere_does_not_stop_the_start(self):
        home = self.folder / "Meravia" / "Travel"
        home.mkdir(parents=True)
        (home / "host.log").write_bytes(b"x" * (trip.LOG_KIB * 1024 + 1))
        self.enterContext(patch.dict(os.environ, LOCALAPPDATA=str(self.folder)))
        with patch.object(trip, "host") as host, patch.object(Path, "replace", side_effect=PermissionError("held")):
            self.assertEqual(trip.main([]), 0)
        host.assert_called_once()
        self.assertIn("stopped", (home / "Status.txt").read_text(encoding="utf8"))
        with patch.object(trip, "host"):
            self.assertEqual(trip.main([]), 0)
        self.assertTrue((home / "host.log.1").exists())
        self.assertLess((home / "host.log").stat().st_size, 1024)

    def test_offline_pins_nothing(self):
        state = online()
        state["Self"]["Online"] = False
        with self.assertRaises(trip.Offline):
            trip.identity(state, self.folder)
        self.assertFalse((self.folder / "computer.json").exists())

    def test_route(self):
        url = "pc.test.ts.net"
        active = {"Web": {url + ":443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:41234"}}}}}
        self.assertFalse(trip.attached({}, url, 41234))
        self.assertFalse(trip.attached(active, url, 45222))
        self.assertTrue(trip.attached(active, url, 41234))
        self.assertTrue(trip.attached({"Foreground": {"session": active}}, url, 41234))
        self.assertEqual(trip.route({}, 41234), ["serve", "--https=443", "http://127.0.0.1:41234"])
        for other in ({"Web": {"abc": {}}}, {"Foreground": {"other": {}}}, {"AllowFunnel": {"pc": True}}, None):
            with self.assertRaises(ValueError):
                trip.route(other, 41234)

    def test_host_retries_and_shuts_down(self):
        state = online()
        state["CertDomains"] = ["pc.test.ts.net"]
        route = {"Web": {"pc.test.ts.net:443": {"Handlers": {"/": {"Proxy": "http://127.0.0.1:41234"}}}}}
        offline = dict(User=None, Self=None, BackendState="Stopped")
        # up; the route drops and is still listed; an unreadable answer; a start that fails; up again
        stream = [offline, state, {}, route, state, route, "not json", state, {}, state, {}, route]
        self.enterContext(patch.dict(os.environ, ProgramFiles=str(self.folder)))
        self.enterContext(patch.object(trip, "output", lambda *a: (lambda x: x if isinstance(x, str) else json.dumps(x))(stream.pop(0))))
        self.enterContext(patch.object(trip.time, "sleep"))
        for name, result in [("llm.runtime.no_server", False), ("engine.data_check.check", []),
                             ("llm.runtime.runtime_problems", [])]:
            self.enterContext(patch(name, return_value=result))
        serve = self.enterContext(patch("ui.gui.travel.serve"))
        serve.return_value.server_port = 41234
        start = self.enterContext(patch("llm.runtime.spawner")).return_value.start
        gone, proc = Mock(), Mock()
        gone.poll.side_effect = [None, 1, 1, 1]
        proc.poll.return_value = None
        start.side_effect = [gone, Failure("unreachable", "planted"), proc]
        stop = self.enterContext(patch("llm.runtime.stop_for_game"))
        notes = []

        def report(message):
            notes.append(message)
            if len(notes) >= 4:
                (self.folder / "stop").touch()
        with patch("llm.runtime.wake_again", return_value=True) as waking, patch("llm.runtime.start_for_game") as begin:
            trip.host(self.folder, report, None)
            serve.call_args.kwargs["prepare"].start()
            again = begin.call_args.kwargs["on_failed"]
            self.assertFalse(again())                                 # the host is closing: no new load is begun
            waking.assert_not_called()
            (self.folder / "stop").unlink()
            self.assertTrue(again())
        self.assertIn("reconnect", notes[0])
        self.assertIn("https://pc.test.ts.net/", notes[1])
        self.assertEqual(notes[:2], notes[2:4])
        self.assertEqual((start.call_count, stream), (3, []))
        gone.terminate.assert_not_called()
        proc.terminate.assert_called_once()
        serve.return_value.close.assert_called_once()
        stop.assert_called_once()

    def test_what_the_owner_must_mend_closes_the_host(self):
        other = online()
        other["Self"]["UserID"] = 10
        other["User"]["10"] = dict(LoginName="someone@example.test")
        for answers in ([online(), {"Web": {"abc": {}}}], [other]):
            stream = list(answers)
            with (patch.dict(os.environ, ProgramFiles=str(self.folder)), patch.object(trip.time, "sleep"),
                  patch.object(trip, "output", lambda *a: json.dumps(stream.pop(0))),
                  patch("llm.runtime.no_server", return_value=False), patch("engine.data_check.check", return_value=[]),
                  patch("llm.runtime.runtime_problems", return_value=[]), patch("ui.gui.travel.serve") as serve,
                  patch("llm.runtime.spawner") as spawner, patch("llm.runtime.stop_for_game") as stop):
                with self.assertRaises(trip.Refused):
                    trip.host(self.folder, lambda m: None, None)
                spawner.assert_not_called()
                self.assertEqual(serve.return_value.close.call_count, serve.call_count)
                stop.assert_called_once()

    def test_failed_model_is_loaded_by_the_call_that_finds_it(self):
        from llm import runtime
        rt = runtime.Runtime()
        rt.state, rt.on_failed = "failed", runtime.wake_again
        answer = Mock()
        loads = []

        def load():
            loads.append(1)
            if len(loads) == 1:
                raise Failure("unreachable", "planted")
            rt.state, rt.source, rt.chat = "ready", answer, Mock()
        with patch.dict(runtime._GAME, rt=rt), patch.object(rt, "load", load):
            with self.assertRaises(Failure):                          # the reload failed too: this call is a failed try, no more
                rt.chat_call("asked")
            self.assertIs(rt.chat_call("asked"), answer.chat.return_value)
            self.assertTrue(runtime.wake_again())
        self.assertEqual(len(loads), 2)
        self.assertFalse(runtime.wake_again())                        # with no game's server there is nothing to wake

    def test_model_waits_for_the_card(self):
        start = Mock(side_effect=[False, True])
        gpu = Mock(side_effect=[(False, 6300), (True, 14000), (False, 14000), (False, 14000)])
        again = Mock(side_effect=[True, False])
        model = trip.Model(start, again, gpu)
        self.assertIn("graphics", model())
        self.assertIn("another", model().lower())
        start.assert_not_called()
        self.assertIn("model", model())
        self.assertFalse(model())
        self.assertFalse(model())
        self.assertIn("host.log", model())
        self.assertEqual(start.call_count, 2)
        self.assertEqual(gpu.call_count, 4)

    def test_second_start_says_so(self):
        from llm import runtime
        home = self.folder / "Meravia" / "Travel"
        home.mkdir(parents=True)
        (home / "Status.txt").write_text("running", encoding="utf8")
        held = runtime.GameLock(home / "host")
        self.assertTrue(held.acquire())
        self.addCleanup(held.release)
        self.enterContext(patch.dict(os.environ, LOCALAPPDATA=str(self.folder)))
        self.addCleanup(os.chdir, os.getcwd())
        tell = self.enterContext(patch.object(trip, "tell"))
        host = self.enterContext(patch.object(trip, "host"))
        self.assertEqual(trip.main([]), 0)
        tell.assert_called_once()
        host.assert_not_called()
        self.assertEqual((home / "Status.txt").read_text(encoding="utf8"), "running")
        self.assertFalse((home / "stop").exists())
        self.assertEqual(trip.main(["--stop"]), 0)
        self.assertTrue((home / "stop").exists())
        self.assertEqual(trip.main(["--other"]), 2)


def standin(stack):
    stack.enter_context(simlib.install(simlib.Stub("warrior", 5)))
    interp = ClassInterpretation(archetype="warrior", custom_class="Keeper of the Ford",
                                 combat_identity="Heavy hammer and shield", themes=["Smithing"], families=["warrior", "guardian"],
                                 primary_attributes=["strength", "constitution"], summary="A smith who guards the crossing.")
    pool = []
    for kind in ("warrior", "priest", "ranger", "mage", "bard"):
        pool += simlib.make_character(kind, random.Random(1))[0].actives
    stack.enter_context(patch.object(creation, "interpret_concept", return_value=interp))
    stack.enter_context(patch.object(creation, "generate_actives", return_value=pool))


class Phone(unittest.TestCase):
    def setUp(self):
        standin(self.enterContext(ExitStack()))
        self.busy = ""
        self.host = travel.serve(HOST, OWNER, prepare=lambda: self.busy)
        self.addCleanup(self.host.close)
        self.screen = self.revision = ""
        self.cursor = 0

    def call(self, path, data=None, status=200, **extra):
        headers = {"Host": HOST, "Origin": "https://" + HOST, "Tailscale-User-Login": OWNER, "Content-Type": "application/json",
                   "X-Screen": self.screen, "X-Prompt": self.revision, "X-Token": self.host.token}
        headers.update(extra)
        c = http.client.HTTPConnection(*self.host.server_address, timeout=35)
        try:
            c.request("GET" if data is None else "POST", path, None if data is None else json.dumps(data), headers)
            r = c.getresponse()
            raw = r.read()
            self.assertEqual(r.status, status, path)
            if status != 200:
                return None
            return json.loads(raw) if r.getheader("Content-Type").startswith("application/json") else raw
        finally:
            c.close()

    def open_page(self):
        html = self.call("/").decode()
        self.assertIn("crcard", html)
        self.assertIn("homebtns", html)
        self.assertIn("/travel_link.js", html)
        self.screen = re.search(r'data-screen="([^"]+)"', html)[1]
        self.cursor = 0
        return self.read()

    def read(self):
        events = []
        limit = time.monotonic() + 45
        while time.monotonic() < limit:
            reply = self.call("/turns?after=" + str(self.cursor))
            self.cursor = reply["cursor"]
            events.extend(reply["events"])
            if reply["ready"]:
                self.revision = str(reply["ready"])
                self.question = next(e for e in reversed(events) if e["k"] == "prompt")
                return events
        self.fail("No prompt. Last events " + str([e["k"] for e in events[-8:]]))

    def say(self, text):
        data = {"text": text}
        if "control" in self.question:
            control = self.question["control"]
            data.update(control=control, request_id=control["request_id"])
        self.call("/input", data)
        return self.read()

    def step(self, events):
        return next(e["data"] for e in reversed(events) if e["k"] == "creation")

    def test_private_door(self):
        self.open_page()
        for field, value in [("Host", "wrong.test"), ("Tailscale-User-Login", "other@example.test"), ("Origin", "null")]:
            self.call("/input", dict(text="home:new"), 403, **{field: value})
        self.call("/", status=403, **{"Tailscale-User-Login": ""})
        self.call("/turns?after=0", status=403, **{"X-Token": "old"})
        for path in ("/phone/enable", "/update", "/open"):
            self.call(path, {}, 403)
        for text in ("home:quit", "home:delete:game", "quit"):
            self.call("/input", {"text": text}, 403)
        self.assertTrue(self.call("/home_bg.jpg"))

    def test_busy_card_is_told_on_the_home_page(self):
        self.open_page()
        self.busy = "The graphics card is busy."
        events = self.say("home:new")
        self.assertIn("The graphics card is busy.", [e.get("issue") for e in events if e["k"] == "home"])
        self.assertFalse([e for e in events if e["k"] == "creation"])
        self.busy = ""
        self.assertEqual(self.step(self.say("home:new"))["step"], "who")

    def test_fault_is_written_down_and_told(self):
        import main
        from engine import crashlog
        self.open_page()
        with patch.object(main, "CampaignSession") as session:
            session.open.side_effect = RuntimeError("planted")
            events = self.say("home:new")
        self.assertTrue([e for e in events if e["k"] == "home" and "interrupted" in (e.get("issue") or "")])
        self.assertIn("planted", crashlog.SESSION[-1]["error"])
        self.assertIn("planted", crashlog.path().read_text(encoding="utf8"))
        self.assertTrue(crashlog.path().resolve().is_relative_to(folder.resolve()))
        with patch.object(main, "CampaignSession") as session:
            session.open.side_effect = Cancelled("planted")
            before = len(crashlog.SESSION)
            self.assertIn("home", [e["k"] for e in self.say("home:new")])   # a call taken back: the home page, and no fault written
        self.assertEqual(len(crashlog.SESSION), before)
        self.assertEqual(self.step(self.say("home:new"))["step"], "who")

    def test_whole_character(self):
        self.assertIn("home", [e["k"] for e in self.open_page()])
        old = self.revision
        who = self.step(self.say("home:new"))
        self.assertEqual(who["step"], "who")
        self.call("/input", {"text": "home:new"}, 409, **{"X-Prompt": old})
        self.say("create:who " + json.dumps(who["who"]["default"]))
        original = self.screen
        page = self.step(self.open_page())                       # the page opened again in the middle of creation
        self.assertEqual(page["step"], "name")
        from scenes.goddess import OPENING_PATH
        beats = json.loads(OPENING_PATH.read_text(encoding="utf8"))
        self.assertEqual(page["opening"], beats[:-1])
        self.assertEqual(page["goddess"], beats[-1]["text"])
        self.call("/input", {"text": "create:name Wrong"}, 403, **{"X-Screen": original})
        self.say("create:name Oswin")
        self.say("create:calling a smith with a hammer guarding a ford")
        cards = self.step(self.say("create:confirm"))
        self.assertEqual(len(cards["cards"]), 15)
        first = cards["cards"][0]["name"]
        self.assertGreaterEqual(len(self.step(self.say("create:picks 1 4 6"))["cards"]), 3)
        body = self.step(self.say("create:picks 1 2 3"))["body"]
        events = self.say("create:stats " + json.dumps(dict(body["suggested"], skip=True)))
        self.assertTrue(any(e["k"] == "creation_end" for e in events))
        self.assertTrue(self.question.get("main"))
        self.assertTrue(any(e["k"] == "status" for e in events))
        self.say("Look around.")
        game = self.open_page()
        self.assertIn("Look around.", [e.get("text") for e in game if e["k"] == "echo"])
        self.assertFalse(any(e["k"] == "creation" for e in game))
        with patch("ui.gui.bridge.LOG_CAP", 20):
            self.say("Look around once more.")
            self.assertIn("home_end", [e["k"] for e in self.open_page()])
        for pane in ("#character", "#inventory", "#map"):
            self.assertTrue([e for e in self.say(pane) if e["k"] == "side_begin"], pane)
        self.say("#menu")
        record = next(r for r in saves.list_saves() if r["character"] == "Oswin")
        self.assertEqual(record["class"], "Keeper of the Ford")
        from storage.campaign import CampaignStore
        db = CampaignStore.open_or_create(record["name"])
        try:
            saved = db.load_player()
            self.assertTrue(saved.mentor["skipped"])
            self.assertEqual(saved.character.actives[0].name, first)
            self.assertEqual(len(saved.character.passives), 3)
            place = saved.location
        finally:
            db.close()
        events = self.say("home:continue")
        self.assertTrue(self.question.get("main"))
        self.assertTrue(any(e["k"] == "status" for e in events))
        self.say("#menu")
        db = CampaignStore.open_or_create(record["name"])
        try:
            self.assertEqual(db.load_player().location, place)
        finally:
            db.close()


class Page(unittest.TestCase):
    WEB = Path(server.WEB)

    def test_desktop_page_has_no_phone_files(self):
        self.assertNotIn("travel", (self.WEB / "index.html").read_text(encoding="utf8"))
        self.assertFalse([p for p in server.STATIC if "travel" in p])

    def test_phone_scripts_name_parts_the_page_has(self):
        """The phone layer drives the window's own page: a part renamed there would break it with no other test to say so."""
        html = (self.WEB / "index.html").read_text(encoding="utf8")
        app = (self.WEB / "app.js").read_text(encoding="utf8")
        phone = "".join((self.WEB / f).read_text(encoding="utf8") for f in ("travel_link.js", "travel_touch.js"))
        made = set(re.findall(r'\.id = "([\w-]+)"', phone)) | {"travel-menu", "travel-back", "travel-close"}
        names = set(re.findall(r'\$\("([\w-]+)"\)', phone))
        self.assertGreater(len(names), 10)
        self.assertEqual([n for n in sorted(names - made) if f'id="{n}"' not in html], [])
        for name in ("updateInput", "showCreation", "hideCreation", "clearGameView", "handle", "isViewCmd", "labelOf", "crSend",
                     "el", "hitLines"):
            self.assertRegex(app + "".join((self.WEB / f).read_text(encoding="utf8") for f in ("combat_hit.js", "game_panes.js")),
                             r"(function " + name + r"\(|const " + name + r" =)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
