"""The bridge between the game and the window.

The game keeps printing and asking exactly as it does in the terminal. In GUI mode this module swaps the few console hooks
(ask, scope, status_block) and sys.stdout for versions that turn everything into small events, kept in a log the page reads
over a one-way stream. Typed lines come back through a queue that console.ask() waits on, so the engine never knows the difference.

Events (all dicts with "k"):  text{pane,kind,text}  echo{text}  side_begin{cmd}  side_end  status{...}  prompt{main}  busy{on,text}  panel{name,data}  combat{data}  combat_end
                              ended  fatal{text}
"""

import bisect
import contextlib
import sys
import threading
from dataclasses import asdict, dataclass
from uuid import uuid4

from core.typed import GAME_VIEWS, LINE_MAX, disguise_choice, gameplay, help_question, is_pane_action, whole
from ui import console
from ui.gui.handoff import AcceptedInput, AcceptedPaneAction, DesktopHelp, ScreenGate, Ticket
from ui.gui.projection import CharacterView, public_receipts

LOG_CAP = 6000
VIEWS = GAME_VIEWS | {"help", "h", "?", "world", "pulse"}
DEFAULT_PIN = "#character"
PINNABLE = {"#character", "#stats", "#inventory", "#gear", "#journal", "#quests", "#map", "#places", "#exits", "#party", "#standing", "#arc",
            "#dungeon", "#home", "#shop", "#stash", "#board", "#help", "#pulse", "#book"}     # read-only views: a pin runs again after every turn
HIDDEN = ("#shopbuy", "#shopsell", "#deal", "#gearequip", "#gearunequip", "#attradd", "#compname", "#boardaccept", "#boardabandon", "#boardrequest", "#boardjoin", "#boardhire", "#goto", "#mapgo", "#goroad", "#maproad",
          "#useitem", "#correct", "#questabandon", "home:")      # the panes' buttons and the home page's: run like commands, never echoed
MENU = ("#menu", "#mainmenu", "#saves")     # back to the main menu: taken at the game loop, and at a prompt that allows it (ask(menu=True))
WRAP_WIDTH = 2000


def is_view(text: str) -> bool:
    return text.startswith("#") and text[1:].strip().lower() in VIEWS


SAID = ("create:name", "create:calling")     # (f671) the player's own words sent by a creation page's box: shown as said, without the prefix


def echoed(text: str) -> str:
    """(f671) What the page shows of a line sent: '' for a view, a pane's button or any machinery (HIDDEN, the creation pages' choices);
    the player's own words from a creation box without their prefix; else the line as typed."""
    low = text.lower()
    head = next((s for s in SAID if low.startswith(s)), "")
    if head:
        return text[len(head):].strip()
    if low.startswith("#disguise ") and (choice := disguise_choice(text)) and choice[2]:
        return ""
    if is_view(text) or help_question(text) is not None or low.startswith(HIDDEN) or low.startswith("create:"):
        return ""
    return text


class Closed(SystemExit):
    """Raised inside the game when the window is gone and a sub-prompt would otherwise wait forever."""


class _Out:
    encoding = "utf-8"
    errors = "replace"

    def __init__(self, bridge):
        self.b = bridge

    def write(self, s):
        self.b.write(str(s))
        return len(s)

    def flush(self):
        self.b.flush_text()

    def isatty(self):
        return False


@dataclass
class _Output:
    route: str = "main"
    kind: str = "plain"
    buf: str = ""
    shareable: bool = True
    passage: list | None = None
    pane: list | None = None
    help_screen: Ticket | None = None


class Page(console.Stdout):
    """(f635) The window as the console's channel. Its text goes where sys.stdout points, which is the window's own while it is up
    (install), and every name of the seam is answered by the bridge's method of that name."""

    width = WRAP_WIDTH              # the page wraps text to its own width, so the game must not wrap it first
    windowed = True

    def __init__(self, bridge) -> None:
        self.bridge = bridge
        self.collect = bridge.page_text
        for name in console.SEAM:
            setattr(self, name, getattr(bridge, name))
        rendered = ("note", "wait", "ledger", "show_actives", "show_lessons", "show_passives", "show_stat_rules", "show_sheet",
                    "header", "show_player_block", "show_inventory", "legendary_reveal", "show_journal", "combat_panel", "combat_numbers")
        for name in (*console.STORY, *rendered):
            setattr(self, name, self._story(self.get(name)))

    def _story(self, render):
        def passage(*args, **kwargs):
            with self.bridge.passage():
                return render(*args, **kwargs)
        return passage

class Bridge:
    def __init__(self):
        self.lock = threading.RLock()
        self.cv = threading.Condition(self.lock)
        self.log: list[tuple[int, dict]] = []
        self.next_id = 1
        self._local = ScreenGate("", "", uuid4().hex, self.lock)
        self._desktop_seat = self._local
        self._seats: dict[str, ScreenGate] = {}
        self._outcomes = None
        self._views = {}
        self._epoch = None
        self._outputs = threading.local()
        self.update_info: dict | None = None
        self.pinned: str | None = DEFAULT_PIN
        self.dirty = True            # a turn has passed since the pinned view was last refreshed
        self.in_combat = False       # the combat pane owns the side pane until the fight ends
        self._creation_page = False
        self.closed = False
        self.failed = False
        self.finished = threading.Event()
        self.saved = {}
        self.depth = 0
        self.page = Page(self)       # (f635) this window as the console's channel

    # ---------- events ----------
    @property
    def desktop_seat(self):
        with self.lock:
            return None if self._desktop_seat is self._local else self._desktop_seat

    def _output(self):
        from engine import actor
        local = self._outputs
        if not hasattr(local, "styles") or local.epoch != self._epoch:
            local.styles, local.epoch = {}, self._epoch
        who = actor.who()
        if who not in local.styles:
            local.styles[who] = _Output()
        return local.styles[who]

    @property
    def cur_kind(self):
        return self._output().kind

    def _view(self, character_id=None):
        from engine import actor
        who = actor.who() if character_id is None else character_id
        command = actor.current().input_line
        if self._epoch is None or not who or (command is not None and not gameplay(command)):
            return None
        self.seat(who)
        return self._views[who]

    def _append(self, ev):
        self.log.append((self.next_id, ev))
        self.next_id += 1
        if len(self.log) > LOG_CAP:
            del self.log[:len(self.log) - LOG_CAP]
        self.cv.notify_all()

    def _desktop_group(self, events):
        # (c139) Publish completed, already rendered words at one desktop cursor boundary.
        for event in events:
            kind = event["k"]
            if kind == "text":
                self.emit(k="text", pane=event["pane"], kind=event["kind"], text=event["text"])
            elif kind == "panel":
                self.emit(k="panel", name=event["name"], data=event["data"])
            elif kind == "side_begin":
                self.emit(k="side_begin", cmd=event["cmd"])
            elif kind == "side_end":
                self.emit(k="side_end")
            else:
                raise ValueError("unknown captured display event")

    def emit(self, **ev) -> None:
        from engine import actor
        with self.cv:
            if ev["k"] in ("home", "creation", "creation_end"):
                self._creation_page = ev["k"] == "creation" and bool(ev["data"].get("step"))
            seat = self.desktop_seat
            if seat and ev["k"] not in ("home", "home_end", "creation", "creation_end", "update", "update_progress",
                                        "setup_progress", "ended", "fatal"):
                ticket = seat.state()
                if (actor.who() and actor.who() != ticket.character_id) or not seat.desktop_active():
                    return
                source = self._output().help_screen
                if source is not None and not seat.active_for(seat.desktop, source):
                    return
                ev["screen"] = {"epoch": ticket.epoch, "generation": ticket.generation, "connection": ticket.connection}
            self._append(ev)

    def _record(self, event, character_id=None):
        with self.cv:
            view = self._view(character_id)
            if view is not None and self._output().shareable:
                view.record(event)
                self.cv.notify_all()

    def _seat_changed(self, seat, transfer, admitted):
        if admitted:
            who = seat.state().character_id
            view = self._views[who]
            view.receipts([{"character_id": who, "request_id": admitted, "state": "reserved", "operations": []}, *view.outcomes])
        if transfer and seat is self._desktop_seat and not self.closed:
            self.log[:] = [(i, ev) for i, ev in self.log if "screen" not in ev and ev["k"] != "screen"]
            control = asdict(seat.state())
            active = seat.desktop_active()
            if not active:
                control.update(prompt=None, request_id=None)
            self._append({"k": "screen", "active": active, "control": control})
        self.cv.notify_all()

    def screen_view(self, screen, ticket, *, after=None, timeout=0):
        with self.cv:
            if not isinstance(ticket, Ticket):
                return {"active": False}
            seat = self._seats.get(ticket.character_id)
            if seat is None or not seat.active_for(screen, ticket):
                return {"active": False}
            view = self._views[ticket.character_id]
            if isinstance(after, dict):
                scope = (ticket.campaign_id, ticket.character_id, ticket.epoch)
                bound = (after.get("campaign_id"), after.get("character_id"), after.get("epoch"))
                after = after.get("event_id") if scope == bound else None
            if timeout and type(after) is int and after == view.cursor:
                self.cv.wait_for(lambda: not seat.active_for(screen, ticket) or view.cursor != after
                                 or seat.state().prompt != ticket.prompt, timeout)
            if not seat.active_for(screen, ticket):
                return {"active": False}
            result = view.read(after)
            state = seat.state()
            control = asdict(state)
            prompt = {"k": "prompt", "main": seat.at_main, "menu": seat.at_menu, "control": control} if state.prompt is not None else None
            result.update(active=True, control=control, prompt=prompt, max_hits=view.hit_limit)
            result["oldest_anchor"] = view.passages[0][0]["id"] if view.passages else view.cursor
            if screen is seat.desktop:
                result["desktop_cursor"] = self.next_id - 1
            return result

    def since(self, last: int, timeout: float = 15.0) -> list[tuple[int, dict]]:
        with self.cv:
            if not any(i > last for i, _ in self.log[-1:]) and not self.closed:
                self.cv.wait(timeout)
            if not self.log or self.log[-1][0] <= last:
                return []
            # (f539) by id, not by position: setup_progress replaces the log's last progress event, so the ids have gaps, and a page
            # that had read the one replaced was handed nothing (the window's load bar never rose past its first figure)
            return self.log[bisect.bisect_right(self.log, last, key=lambda e: e[0]):]

    # ---------- output ----------
    def write(self, s: str) -> None:
        with self.lock:
            out = self._output()
            out.buf += s
            if "\n" in out.buf:
                head, _, out.buf = out.buf.rpartition("\n")
                self.emit(k="text", pane=out.route, kind=out.kind, text=head + "\n")

    def flush_text(self) -> None:
        with self.lock:
            out = self._output()
            if out.buf:
                text, out.buf = out.buf, ""
                self.emit(k="text", pane=out.route, kind=out.kind, text=text)

    def page_text(self, text):
        with self.cv:
            view = self._view()
            out = self._output()
            if view is None or not out.shareable or out.kind == "debug":
                return
            event = {"k": "text", "pane": out.route, "kind": out.kind, "text": text}
            if out.pane is not None:
                out.pane.append(event)
                return True
            elif out.passage is not None:
                out.passage.append(event)
                return True
            elif out.kind in ("narration", "speech", "note", "wait", "ledger", "combat"):
                view.passage([event])
                self._desktop_group([event])
                self.cv.notify_all()
                return True

    @contextlib.contextmanager
    def passage(self):
        out = self._output()
        if out.passage is not None:
            yield
            return
        out.passage = []
        completed = False
        try:
            yield
            completed = True
        finally:
            with self.cv:
                events, out.passage = out.passage, None
                view = self._view()
                if completed and view is not None and events:
                    view.passage(events)
                    self._desktop_group(events)
                    self.cv.notify_all()

    @contextlib.contextmanager
    def kind(self, name: str):
        self.flush_text()
        out = self._output()
        before, out.kind = out.kind, name
        try:
            yield
        finally:
            self.flush_text()
            out.kind = before

    def combat_state(self, data) -> bool:
        """The fight as data for the combat pane; None says the fight is over."""
        from engine import actor
        seat = self.desktop_seat
        if seat is None or actor.who() == seat.state().character_id:
            self.in_combat = data is not None
        event = {"k": "combat_end"} if data is None else {"k": "combat", "data": data}
        with self.lock:
            self._record(event)
            if data is None:
                self.emit(k="combat_end")
            else:
                self.emit(k="combat", data=data)
        return True

    def update_found(self, info: dict) -> None:
        self.update_info = info
        self.emit(k="update", data=info)

    def setup_progress(self, frac: float, text: str) -> None:
        with self.cv:
            if self.log and self.log[-1][1].get("k") == "setup_progress":
                self.log.pop()                       # only the latest figure matters: do not fill the log with them
        self.emit(k="setup_progress", frac=round(frac, 3), text=text)

    def home(self, data: dict) -> bool:
        """(f345) The home page, drawn by the page itself (web/app.js showHome)."""
        self.emit(k="home", data=data)
        return True

    def creation(self, data: dict) -> bool:
        """(f388) A step of character creation, drawn by the page itself (web/app.js showCreation)."""
        self.flush_text()
        self.emit(k="creation", data=data)
        return True

    def creation_done(self) -> None:
        self.flush_text()
        self.emit(k="creation_end")

    def home_done(self) -> None:
        """A game is opening: the page hides the home page and clears the story of whatever was played before; the pinned view runs
        again at the first prompt, for the new character."""
        self.emit(k="home_end")
        self.dirty = True

    def panel(self, name: str, data: dict) -> bool:
        """Structured data for the side pane (the shop). Only meaningful while a view is routed to the side."""
        out = self._output()
        if out.route != "side":
            return False
        with self.lock:
            if self._view() is not None and out.shareable and out.pane is not None:
                out.pane.append({"k": "panel", "name": name, "data": data})
            else:
                self.emit(k="panel", name=name, data=data)
        return True

    @contextlib.contextmanager
    def scope(self, command: str):
        out = self._output()
        visible, out.shareable = out.shareable, out.shareable and gameplay(command)
        if not is_view(command):
            try:
                yield
            finally:
                out.shareable = visible
            return
        self.flush_text()
        cmd = "#" + command[1:].strip().lower()
        first = {"k": "side_begin", "cmd": cmd}
        old_route, old_pane = out.route, out.pane
        out.route, out.pane = "side", [first]
        completed = False
        with self.lock:
            grouped = out.shareable and self._view() is not None
            if not grouped:
                self.emit(k="side_begin", cmd=cmd)
        try:
            yield
            completed = True
        finally:
            self.flush_text()
            with self.cv:
                view = self._view()
                if grouped and completed and view is not None:
                    group = [*out.pane, {"k": "side_end"}]
                    view.pane(cmd, group)
                    self._desktop_group(group)
                    self.cv.notify_all()
            out.route, out.pane, out.shareable = old_route, old_pane, visible
            if not grouped:
                self.emit(k="side_end")

    def status_block(self, when, weather, place_line, spot_line, vitals, level, points, coins, xp=(0, 0), needs=None, deals=0) -> None:
        from engine import actor, money
        fields = dict(debug=bool(actor.prefs().debug), when=when, weather=weather, place=place_line, spot=spot_line,
                  vitals={k: [round(v[0]), v[1]] for k, v in vitals.items()}, level=level, points=points,
                  coins=money.fmt(coins), xp=list(xp), needs=needs or {}, deals=int(deals))     # (f878) the count the Shop button marks
        with self.lock:
            self._record({"k": "status", **fields})
            self.emit(k="status", **fields)

    # ---------- input ----------
    @contextlib.contextmanager
    def campaign(self, campaign_id: str, character_id: str, *, outcomes=None):
        from ui.gui.phone_profile import policy
        receipts = ({who: public_receipts(outcomes.recent(who), who) for who in outcomes.recent_characters()}
                    if outcomes is not None else {})
        with self.lock:
            if self.closed:
                raise Closed()
            if self._seats or not campaign_id or not character_id:
                raise ValueError("a new campaign input scope requires a campaign and character")
            self._outcomes = outcomes
            self._epoch = uuid4().hex
            epoch = self._epoch
            self._view_limits = policy("view")
            self._views[character_id] = CharacterView(self._view_limits)
            self._desktop_seat = ScreenGate(campaign_id, character_id, self._epoch, self.lock, outcomes, on_change=self._seat_changed)
            self._seats[character_id] = self._desktop_seat
            for who, rows in receipts.items():
                self.seat(who)
                self._views[who].outcomes = rows

        def committed(row, keep):
            who, request = row["character_id"], row["request_id"]
            visible = public_receipts([row], who)
            with self.cv:
                if self.closed or epoch != self._epoch or who not in self._views:
                    return
                view = self._views[who]
                others = [r for r in view.outcomes if r["request_id"] != request]
                limit = keep + int(row["state"] in ("reserved", "running"))
                view.receipts((visible + others)[:limit])
                self.cv.notify_all()

        try:
            with (outcomes.observe(committed) if outcomes is not None else contextlib.nullcontext()):
                yield
        finally:
            with self.lock:
                for seat in self._seats.values():
                    seat.close()
                self._seats.clear()
                self._desktop_seat = self._local
                self._outcomes = None
                self._epoch = None
                self._views.clear()

    def seat(self, character_id: str) -> ScreenGate:
        with self.lock:
            if not self._seats or not character_id or self.closed:
                raise ValueError("character input requires an open campaign")
            if character_id not in self._seats:
                active = self._desktop_seat.state()
                self._views[character_id] = CharacterView(self._view_limits)
                self._seats[character_id] = ScreenGate(active.campaign_id, character_id, active.epoch, self.lock, self._outcomes,
                                                        on_change=self._seat_changed)
            return self._seats[character_id]

    @property
    def local_input_only(self):
        return self._desktop_seat is self._local

    @property
    def inbox(self):
        return self._desktop_seat.inbox

    @property
    def waiting(self):
        return self._desktop_seat.state().prompt is not None

    @property
    def at_main(self):
        return self._desktop_seat.at_main

    @property
    def at_menu(self):
        return self._desktop_seat.at_menu

    def creation_question(self, text: str | dict) -> str | None:
        with self.lock:
            if not self.closed and self._creation_page and self.local_input_only and self.at_menu and not self.at_main and self.waiting:
                return help_question(text)
            return None

    def set_pin(self, command: str | None) -> None:
        with self.lock:
            self.pinned = command
            self.dirty = not self._desktop_seat.desktop_active()

    def ask(self, main: bool = False, menu: bool = False, *, character_id: str | None = None) -> str | dict:
        from engine import actor
        if character_id is None:
            character_id = actor.who()
        with self.lock:
            outcomes = self._outcomes
            who = character_id or self._desktop_seat.state().character_id
        receipts = public_receipts(outcomes.recent(who), who) if outcomes is not None else []
        self.flush_text()
        self._output().help_screen = None
        with self.lock:
            seat = self.seat(character_id) if character_id and self._seats and not self.closed else self._desktop_seat
            if who in self._views:
                self._views[who].receipts(receipts)
            if (main and not self.closed and seat is self._desktop_seat and seat.desktop_active()
                    and self.pinned in PINNABLE and self.dirty and not self.in_combat):
                self.dirty = False
                return self.pinned       # (c137) Only the active desktop may run its pinned command.
            if self.closed or seat.open_prompt(main, menu) is None:
                if main:
                    return "quit"
                raise Closed()
            if seat is self._desktop_seat:
                fields = {"control": asdict(seat.state())} if seat is not self._local else {}
                self.emit(k="prompt", main=main, menu=menu, **fields)
            if who in self._views:
                self._views[who].record({"k": "prompt", "main": main, "menu": menu})
                self.cv.notify_all()
        payload, request_id = seat.read()
        seat.finish_prompt()
        if payload is None:
            if main:
                return "quit"
            raise Closed()
        if isinstance(payload, dict):
            return AcceptedPaneAction(payload, request_id) if request_id else payload
        if isinstance(payload, DesktopHelp):
            self._output().help_screen = payload.ticket
            payload = payload.text
        text = whole(payload[:LINE_MAX]).strip()       # (f781) the page's JSON can carry half a surrogate pair
        shown = echoed(text)
        if shown:
            with self.cv:
                if seat is self._desktop_seat:
                    self.emit(k="echo", text=shown)
                if who in self._views and gameplay(text):
                    self._views[who].passage([{"k": "echo", "text": shown}])
                    self.cv.notify_all()
        with self.lock:
            if not text.startswith("#") and seat is self._desktop_seat:
                self.dirty = True
        return AcceptedInput(text, request_id, payload) if request_id is not None else text

    def submit(self, text: str | dict, *, control: dict | None = None, request_id: str | None = None) -> bool:
        with self.lock:
            seat = self._desktop_seat
            ticket = seat.state()
            pane = is_pane_action(text)
            if self.closed or not (isinstance(text, str) or pane) or (control is None and not self.local_input_only):
                return False
            if pane and not seat.at_main:
                return False
            command = "" if pane else whole(text[:LINE_MAX]).strip().lower()
            if command.startswith("#") and not seat.at_main and not (seat.at_menu and command in MENU):
                return False
            if control is not None:
                expected = asdict(ticket)
                if not isinstance(control, dict) or control != expected:
                    return False
                if any(type(control[key]) is not type(value) for key, value in expected.items()):
                    return False
        return seat.submit(seat.desktop, ticket, text, request_id=request_id)

    def close(self) -> None:
        with self.lock:
            self.closed = True
            self._local.close()
            for seat in self._seats.values():
                seat.close()
        with self.cv:
            self.cv.notify_all()

    # ---------- wiring ----------
    def busy(self, on: bool) -> None:
        self.emit(k="busy", on=on, text=getattr(self, "busy_label", "") if on else "")
        if not on:
            self.busy_label = ""

    def busy_text(self, message: str) -> None:
        """(f423) The waiting indicator's words for the wait that follows."""
        self.busy_label = message

    def busy_layer(self, op, request, call):
        """(f517) The waiting indicator as a layer of the model interface (llm/backend.py, rank BUSY): lit while a chat, or the model's
        warm-up at the home page, is on its way in the foreground lane, as it was when it patched the client's chat. An embedding never
        lit it and does not now; a call in the background lane (f523 names the lanes: the people written behind the scenes, creation's
        passives) does not light it, so it never shows while the player is only reading."""
        from llm import backend
        if op == "embed" or backend.current_lane() != "foreground":
            return call(request)
        with self.lock:
            self.depth += 1
            if self.depth == 1:
                self.busy(True)
        try:
            return call(request)
        finally:
            with self.lock:
                self.depth -= 1
                if self.depth == 0:
                    self.busy(False)

    def install(self) -> None:
        """(f635) The window's page is the process's channel while it is up, and stdout is the window's; both are put back as found."""
        from llm import backend
        self.saved = {"stdout": sys.stdout, "channel": console.install(self.page),
                      "unwrap": backend.wrap(self.busy_layer, rank=backend.BUSY)}         # (f517) a layer, no longer a patch on the client
        sys.stdout = _Out(self)

    def uninstall(self) -> None:
        s = self.saved
        if not s:
            return
        self.flush_text()
        sys.stdout = s["stdout"]
        console.install(s["channel"])
        s["unwrap"]()                   # (f517) the busy light's layer, and only it, off the interface
        self.saved = {}
