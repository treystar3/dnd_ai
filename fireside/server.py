"""The page's side of the game: one local page, one player. The page sends what they do, one thing at a time, and hears everything
that happens over a single stream. While they read, the table goes on with the rest of the world; the next thing they do stops it."""
from __future__ import annotations

import json
import os
import queue
import threading
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fireside.mind import Mind, Stopped
from fireside.table import Table
from fireside.view import told, view
from fireside.world import World

PAGE = Path(__file__).with_name("page.html")


class Game:
    """The one game this server holds: its table, the thread that plays, and the pages that listen."""
    def __init__(self, world: World, mind: Mind):
        self.table = Table(world, mind, self.show)
        self.stakes: tuple[str, dict] | None = None        # what the player means to do, and the ruling on it, until they say roll
        self.todo: queue.Queue[dict] = queue.Queue()
        self.pages: list[queue.Queue] = []
        self.stands: dict[str, dict] = {}                  # the last word on each thing that lasts, for a page that comes late
        self.idle, self.lock = False, threading.Lock()
        self.show("world", **view(world))                  # before the story, which is scrolled to its end in the room that leaves
        self.show("story", turns=told(world))
        self.show("busy", busy=False)
        threading.Thread(target=self.play, daemon=True).start()

    def listen(self) -> queue.Queue:
        """Everything that happens from here on, beginning with how things stand."""
        page: queue.Queue = queue.Queue()
        with self.lock:
            for event in self.stands.values():
                page.put(event)
            self.pages.append(page)
        return page

    def show(self, kind: str, **what) -> None:
        event = {"kind": kind, **what}
        with self.lock:
            # what was being told is in the story now, and what came of the last thing they did is past once they do the next
            past = ("settled", "words") if kind == "story" else ("ideas", "lost", "yours") if what.get("busy") else ()
            self.stands = {k: e for k, e in self.stands.items() if k not in past}
            told = self.stands.get("words", {}).get("text", "") if kind == "words" else ""
            self.stands[kind] = {**event, "text": told + what["text"]} if kind == "words" else event
            for page in self.pages:
                page.put(event)

    def hear(self, asked: dict) -> None:
        """Something the player does. It waits for what they did before it, and for nothing else."""
        with self.lock:
            self.todo.put(asked)
            if self.idle:
                self.table.mind.break_off()

    def play(self) -> None:
        while True:
            self.rest()
            asked = self.todo.get()
            self.show("busy", busy=True)
            before, line = len(self.table.world.turns), asked["text"] if asked["what"] == "line" else self.stakes[0] if self.stakes else ""
            try:
                self.do(**asked)
            except Exception as e:                         # it never was
                traceback.print_exc()
                self.stakes = None
                why = e if type(e) is RuntimeError else "the window it was started from says more"
                self.show("lost", why=f"The table lost its thread, and nothing has changed: {why}.")
            if line and line not in (self.stakes or ()) and len(self.table.world.turns) <= before:
                self.show("yours", line=line)              # neither told nor waiting for the dice: they have their words back
            self.show("world", **view(self.table.world))
            self.show("story", turns=told(self.table.world))
            self.show("stakes", **({"line": self.stakes[0], **self.table.stakes(self.stakes[1])} if self.stakes else {}))
            self.show("busy", busy=False)

    def rest(self) -> None:
        """The world goes on by itself until there is nothing left to do in it, or the player does something. It waits while they make up
        their mind."""
        self.idle = True
        try:
            while self.todo.empty() and not self.stakes and self.table.elsewhere.goes_on():
                pass                                       # what came of it shows with the next turn: nothing moves while they read
        except Stopped:
            pass
        except Exception:
            traceback.print_exc()
        with self.lock:
            self.idle = False
            self.table.mind.stop.clear()

    def do(self, what: str, text: str = "", id: str = "", push: bool = False) -> None:
        table, stakes = self.table, self.stakes
        if what == "ideas":
            return self.show("ideas", ideas=table.ideas() if table.world.turns else [])
        self.stakes = None
        match what:
            case "begin" if not table.world.turns:
                table.begin(text)
            case "line" if table.world.turns:
                ruling = table.rule(text)
                if table.stakes(ruling):
                    self.stakes = text, ruling
                else:
                    table.turn(text, ruling)
            case "roll" if stakes:
                table.turn(*stakes, push)
            case "back" if not stakes:
                table.world.back()
            case "again" if len(table.world.turns) > 1:
                self.show("story", turns=told(table.world)[:-1])
                self.stakes = table.again()
            case "strike":
                table.strike(id, text)
            case "grow":
                table.grow(text)
        if stakes and not self.stakes and what in ("again", "strike", "grow"):      # what bears on it may be another thing now
            self.do("line", stakes[0])


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"                  # there it would let two games share one port


def serve(game: Game, port: int) -> None:
    class Page(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self) -> None:
            if self.path == "/events":
                self.stream()
            elif self.path == "/":
                self.answer(PAGE.read_bytes(), "text/html; charset=utf-8")
            else:
                self.send_error(404)

        def do_POST(self) -> None:
            if self.headers.get("Origin") not in (None, f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
                return self.send_error(403)       # only this game's own page may play it
            game.hear(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.answer(b"{}", "application/json")

        def stream(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            events = game.listen()
            try:
                while True:
                    self.wfile.write(f"data: {json.dumps(events.get())}\n\n".encode())
                    self.wfile.flush()
            except OSError:
                with game.lock:
                    game.pages.remove(events)

        def answer(self, body: bytes, kind: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_) -> None:
            pass

    try:
        server, address = Server(("127.0.0.1", port), Page), f"http://127.0.0.1:{port}"
    except OSError:
        raise SystemExit(f"Something is on port {port} already. Is fireside open in another window? With --port it takes another.") from None
    print(f"Open {address}   (Ctrl+C to stop)")
    webbrowser.open(address)
    server.serve_forever()
