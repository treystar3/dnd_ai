"""(c137) A character's accepted input belongs to one screen across a handoff."""
import json
import os
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import Future
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

scratch = tempfile.TemporaryDirectory(prefix="meravia-handoff-")
os.environ.setdefault("MERAVIA_SAVES", str(Path(scratch.name) / "saves"))
os.environ.setdefault("MERAVIA_LOGS", str(Path(scratch.name) / "logs"))
os.environ["MERAVIA_NO_SERVER"] = "1"

import simlib
from ui.gui import server
from ui.gui.bridge import Bridge, Closed


def check(description, result):
    if not result:
        raise AssertionError(description)
    print("ok   " + description, file=sys.__stdout__)


def background(fn, *args, **kwargs):
    result = Future()

    def run():
        try:
            result.set_result(fn(*args, **kwargs))
        except BaseException as error:
            result.set_exception(error)

    threading.Thread(target=run, daemon=True).start()
    return result


def prompt(seat, after=None, worker=None):
    end = time.monotonic() + 20
    while time.monotonic() < end:
        ticket = seat.state()
        if ticket.prompt is not None and ticket.prompt != after:
            return ticket
        if worker is not None and worker.done():
            worker.result()
            raise AssertionError("the game exited before the next prompt")
        time.sleep(0.005)
    raise AssertionError("the game did not open the expected prompt")


def transfers():
    bridge = Bridge()
    bridge.pinned = None
    try:
        with bridge.campaign("campaign", "first"):
            seat = bridge.seat("first")
            phone = seat.grant()
            reader = background(bridge.ask, main=True)
            original = prompt(seat)
            check("a campaign input always identifies its opening and prompt", not bridge.submit("delayed input"))
            check("ordinary desktop input reaches the waiting engine",
                  bridge.submit("  open pack  ", control=asdict(original)) and reader.result(2) == "open pack")
            reader = background(bridge.ask, main=True)
            original = prompt(seat, original.prompt)
            held = seat.claim(phone, original, "to phone")
            check("taking control keeps the open engine prompt", held is not None and held.prompt == original.prompt)
            check("a former holder cannot answer after takeover",
                  not bridge.submit("old desktop") and not seat.submit(seat.desktop, original, "late"))
            check("the phone answers that same game prompt once",
                  seat.submit(phone, held, "hello") and not seat.submit(phone, held, "again"))
            returned = seat.claim(seat.desktop, seat.state(), "back to desktop")
            check("an accepted action survives handoff", returned is not None and reader.result(2) == "hello")
            check("repeating an earlier winning claim returns its result without stealing control",
                  seat.claim(phone, original, "to phone") == held and seat.state() == returned)
            reader = background(bridge.ask, main=True)
            current = prompt(seat, held.prompt)
            check("a late unstamped desktop send cannot become current again",
                  not bridge.submit("delayed original") and seat.submit(seat.desktop, current, "current"))
            check("the engine gets the freshly authorized line", reader.result(2) == "current")
    finally:
        bridge.close()


def race(*calls):
    start = threading.Barrier(len(calls))

    def contender(fn):
        start.wait(timeout=3)
        return fn()

    jobs = [background(contender, fn) for fn in calls]
    return [job.result(4) for job in jobs]


def two_characters():
    bridge = Bridge()
    bridge.pinned = None
    try:
        with bridge.campaign("campaign", "first"):
            first = bridge.seat("first")
            other = bridge.seat("other")
            first_reader = background(bridge.ask, main=True)
            other_reader = background(bridge.ask, character_id="other", menu=True)
            first_prompt = prompt(first)
            other_prompt = prompt(other)
            a, b = other.grant(), other.grant()
            claims = race(lambda: other.claim(a, other_prompt, "tab a"),
                          lambda: other.claim(b, other_prompt, "tab b"))
            check("two tabs claiming one generation have one winner",
                  sum(ticket is not None for ticket in claims) == 1)
            tab, held, request = (a, claims[0], "tab a") if claims[0] is not None else (b, claims[1], "tab b")
            check("a repeated claim returns its first grant", other.claim(tab, other_prompt, request) == held)
            check("the other character's takeover leaves the first prompt and authority alone",
                  first.state() == first_prompt and not first.submit(tab, held, "wrong seat"))
            sends = race(lambda: other.submit(tab, held, "north"), lambda: other.submit(tab, held, "south"))
            check("one concurrent send reaches the engine for the other character",
                  sum(sends) == 1 and other_reader.result(2) == ("north" if sends[0] else "south"))
            check("the first character can still answer their original prompt",
                  not first_reader.done() and first.submit(first.desktop, first_prompt, "first answer")
                  and first_reader.result(2) == "first answer")

            reader = background(bridge.ask, character_id="other", main=True)
            next_prompt = prompt(other, held.prompt)
            desktop, accepted = race(lambda: other.claim(other.desktop, next_prompt, "reclaim"),
                                     lambda: other.submit(tab, next_prompt, "last phone line"))
            check("desktop reclaim completes in either ordering", desktop is not None)
            if accepted:
                check("a send that won the race finishes under the new holder", reader.result(2) == "last phone line")
            else:
                check("a transfer that won the race leaves the new holder the open prompt",
                      other.submit(other.desktop, other.state(), "desktop answer") and reader.result(2) == "desktop answer")
        with bridge.campaign("campaign", "first"):
            reopened = bridge.seat("other")
            new_tab = reopened.grant()
            final_reader = background(bridge.ask, character_id="other", menu=True)
            fresh = prompt(reopened)
            check("the old and new claims observe the same initial generation", fresh.generation == other_prompt.generation)
            check("reopening the same campaign rejects old claims even with a current grant",
                  reopened.claim(new_tab, other_prompt, "old opening") is None)
            check("the old claim left the new opening's prompt intact",
                  reopened.submit(reopened.desktop, fresh, "new opening") and final_reader.result(2) == "new opening")
    finally:
        bridge.close()


def disconnects():
    bridge = Bridge()
    bridge.pinned = None
    try:
        with bridge.campaign("campaign", "first"):
            seat = bridge.seat("first")
            phone = seat.grant()
            read = background(bridge.ask)
            held = seat.claim(phone, prompt(seat), "take")
            check("detaching keeps the nested question open", seat.detach(phone, held, resume_until=time.monotonic() + 60)
                  and not seat.submit(phone, held, "from detached phone") and not read.done())
            resumed = seat.resume(phone, held)
            check("resuming replaces the connection while ownership and the question remain current",
                  resumed is not None and resumed.generation == held.generation and resumed.prompt == held.prompt
                  and not seat.submit(phone, held, "old connection") and not seat.detach(phone, held, resume_until=time.monotonic()))
            check("a replaced connection cannot issue itself new authority",
                  seat.claim(phone, held, "old connection claiming again") is None and seat.state() == resumed)
            check("local reclaim works while the phone is offline", seat.detach(phone, resumed, resume_until=time.monotonic() + 60)
                  and seat.claim(seat.desktop, held, "offline reclaim") is not None)
            check("reconnecting cannot take back a superseded lease", seat.resume(phone, resumed) is None)
            held = seat.claim(phone, seat.state(), "take again")
            seat.revoke(phone)
            check("revocation disables submission and future claims immediately",
                  not seat.submit(phone, held, "revoked") and seat.claim(phone, seat.state(), "after revoke") is None)
            bridge.close()
            try:
                read.result(2)
            except Closed:
                check("explicit host shutdown wakes a nested prompt", True)
            else:
                raise AssertionError("shutdown of a nested question did not report Closed")
    finally:
        bridge.close()


def desktop_http():
    bridge = Bridge()
    bridge.pinned = None
    srv = server.make_server(bridge)
    server.serve(srv)
    origin = srv.url.split("/?")[0]

    def post(data):
        req = urllib.request.Request(origin + "/input", data=json.dumps(data).encode(),
                                     headers={"X-Token": srv.token, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=3) as response:
                return response.status
        except urllib.error.HTTPError as error:
            with error:
                return error.code

    def next_prompt(after):
        url = f"{origin}/events?t={srv.token}&after={after}"
        with urllib.request.urlopen(url, timeout=3) as feed:
            line = feed.readline()
            while line:
                if line.startswith(b"id: "):
                    after = int(line[4:])
                if line.startswith(b"data: "):
                    event = json.loads(line[6:])
                    if event["k"] == "prompt":
                        return after, event
                line = feed.readline()
        raise AssertionError("the desktop event stream ended before the prompt")

    try:
        with bridge.campaign("campaign", "first"):
            seat = bridge.seat("first")
            reader = background(bridge.ask, main=True)
            cursor, first = next_prompt(0)
            second_seat = bridge.seat("other")
            second_reader = background(bridge.ask, character_id="other", menu=True)
            second_ticket = prompt(second_seat)
            check("a second character asking leaves the desktop's displayed prompt intact",
                  not any(ev["k"] == "prompt" for _, ev in bridge.since(cursor, timeout=0)))
            check("the second question can be answered independently",
                  second_seat.submit(second_seat.desktop, second_ticket, "their answer") and second_reader.result(2) == "their answer")
            check("the desktop route rejects missing and null stamps during a campaign",
                  post({"text": "no stamp"}) == 409 and post({"text": "null stamp", "control": None}) == 409)
            check("the desktop submits the control stamp delivered in its prompt",
                  post({"text": "first answer", "control": first["control"]}) == 200 and reader.result(2) == "first answer")
            reader = background(bridge.ask)
            cursor, second = next_prompt(cursor)
            check("a stale stamped send cannot answer a newer question",
                  post({"text": "late", "control": first["control"]}) == 409)
            phone = seat.grant()
            held = seat.claim(phone, seat.state(), "to phone")
            check("a desktop prompt delivered before takeover cannot be answered after it",
                  held is not None and post({"text": "late", "control": second["control"]}) == 409)
            check("the current phone still has that nested question",
                  seat.submit(phone, held, "phone answer") and reader.result(2) == "phone answer")
        reader = background(bridge.ask)
        _, home = next_prompt(cursor)
        check("returning home accepts the ordinary unscoped desktop input",
              "control" not in home and post({"text": "home"}) == 200 and reader.result(2) == "home")
    finally:
        bridge.finished.set()
        bridge.close()
        srv.shutdown()
        srv.server_close()


def guild_pin():
    stub = simlib.Stub("warrior", 7)
    stub.plan = [{"kind": "wait", "summary": "waiting a minute"}]
    with simlib.install(stub):
        game = simlib.campaign("screen_handoff_c137", seed=7, location="guild_house")
        ws = game.scene
        simlib.notes_seen(ws, ws.acting)
        bridge = Bridge()
        bridge.pinned = "#board"
        bridge.dirty = False
        bridge.install()
        worker = None
        try:
            with bridge.campaign(game.name, ws.acting):
                seat = bridge.seat(ws.acting)
                phone = seat.grant()
                worker = background(ws.run)
                first = prompt(seat, worker=worker)
                board = game.store.load_place("guild_house")
                board.board_day = -1
                game.store.save_place(board)
                held = seat.claim(phone, first, "play on phone")
                check("phone can send an ordinary turn in the guild",
                      held is not None and seat.submit(phone, held, "I wait for one minute."))
                again = prompt(seat, after=first.prompt, worker=worker)
                check("a story input rearms the desktop pin without posting the guild board from the phone",
                      bridge.dirty and game.store.load_place("guild_house").board_day == -1)
                desktop = seat.claim(seat.desktop, again, "read on desktop")
                check("a fresh desktop input is admitted on reclaim",
                      desktop is not None and seat.submit(seat.desktop, desktop, "#inventory"))
                now = prompt(seat, after=again.prompt, worker=worker)
                posted = game.store.load_place("guild_house")
                check("the ordinary game loop refreshes and saves the dirty board for the active desktop",
                      posted.board_day >= 0 and bool(posted.board) and not bridge.dirty)
                check("the desktop can end this session", seat.submit(seat.desktop, now, "quit"))
                worker.result(10)
        finally:
            bridge.close()
            try:
                if worker is not None:
                    worker.result(10)
            finally:
                bridge.uninstall()
                game.close()


if __name__ == "__main__":
    try:
        transfers()
        two_characters()
        disconnects()
        desktop_http()
        guild_pin()
        print("ALL PASS")
    finally:
        scratch.cleanup()
