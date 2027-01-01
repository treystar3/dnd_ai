"""Serve the ordinary solo window to one authenticated phone (f961)."""
from html import escape
import json
import os
import secrets
import threading
from urllib.parse import urlsplit,parse_qs

import config
from core.interrupts import Interrupt
from ui import console
from ui.gui import http_body,server
from ui.gui.bridge import Bridge,Closed
from core.version import VERSION


class SoloBridge(Bridge):
    revision = ""
    phase = ""
    issue = ""

    def _append(self, ev):
        kind = ev["k"]
        if kind == "home":
            # (f961) A new reader must never replay the previous character's transcript.
            self.log.clear()
            ev = dict(ev, data=dict(ev["data"],title="Meravia"),issue=self.issue)
            self.issue = ""
        if kind == "creation_end":
            # (f961) The cards have already shown the choices. Start the story at the sendoff.
            self.log.clear()
        if kind == "screen":
            return
        if kind=="creation" and ev["data"].get("step")=="name":
            # (f961) The desktop story column is covered by the name card on a phone.
            from scenes.goddess import OPENING_PATH
            beats=[dict(beat,text=console.told(beat["text"])) for beat in json.loads(OPENING_PATH.read_text(encoding="utf8"))]
            if beats and ev["data"].get("goddess")==beats[-1]["text"]:
                ev=dict(ev,data=dict(ev["data"],opening=beats[:-1]))
        if kind in ("home","home_end","creation","creation_end"):
            self.phase = kind
        if kind == "prompt":
            self.revision = str(self.next_id)
            ev = dict(ev,revision=self.revision)
        if kind in ("accepted","home","creation","home_end","creation_end"):
            self.revision = ""
        super()._append(ev)


class Window:
    def __init__(self, authority, owner, prepare):
        self.bridge = SoloBridge()
        self.bridge.pinned = server.load_prefs()["pinned"]
        self.authority,self.owner,self.prepare = authority,owner,prepare
        self.current = None
        self.worker = threading.Thread(target=self.run,name="Meravia solo",daemon=True)

    def load(self):
        self.bridge.emit(k="warming")
        self.bridge.issue = self.prepare() or ""   # (f961) asked at every opening: a model that failed since is loaded again
        return self.bridge.issue

    def play(self, world, catalog):
        import main
        try:
            main.campaigns(world,catalog,self.bridge,prepare=self.load)
        except (Interrupt,Closed):
            raise
        except (Exception,SystemExit) as e:
            from engine import crashlog
            crashlog.record(e,"on the phone, outside a turn")
            self.bridge.issue = "The game was interrupted. Check your last saved turn before continuing."
            self.bridge.finished.wait(1)           # (f961) a fault that comes back at once must not fill the logs

    def run(self):
        import main
        b = self.bridge
        b.install()
        try:
            world,catalog=main.authored(),main.load_traits()
            while not b.closed:
                try:
                    self.play(world,catalog)
                except Closed:
                    break
                except Interrupt:
                    pass                           # (f961) a call taken back: the home page again, unless the host is closing
        finally:
            b.close()
            b.uninstall()
            b.finished.set()

    def close(self):
        self.bridge.close()
        if self.worker.ident:
            self.worker.join()

    def known(self, screen):
        return bool(screen and screen == self.current)

    def permits_input(self, screen, proof):
        return self.known(screen)

    def submit(self, screen, revision, value, control):
        b = self.bridge
        with b.lock:
            if not self.known(screen) or not b.waiting or not b.revision or revision != b.revision:
                return 409,{"error":"The question has changed."}
            if isinstance(value,str):
                command=value.strip().lower()
                if b.phase=="home" and not (command in ("home:continue","home:new") or command.startswith("home:load:")):
                    return 403,{}
                if command in ("quit","exit","/quit","/exit","#quit"):
                    return 403,{}
            if not control and (question:=b.creation_question(value)) is not None:
                from ui import help_reference
                return 200,{"ok":True,"help_answer":help_reference.answer(question)}
            if control and not isinstance(control.get("control"),dict):
                return 400,{}
            # (f961) Reserve once, then let the game thread take the same lock to record the answer.
            b.revision = ""
        accepted = False
        try:
            accepted = b.submit(value,**control)
        finally:
            with b.lock:
                if not b.revision:
                    if accepted:
                        b.emit(k="accepted",revision=revision)
                    elif b.waiting:
                        b.revision=revision
        if accepted:
            return 200,{"ok":True}
        return 409,{"error":"Check the current question."}

    def page(self, token):
        with self.bridge.cv:
            self.current = secrets.token_urlsafe(32)
            screen = self.current
            self.bridge.cv.notify_all()
        html=(server.WEB/"index.html").read_text(encoding="utf8")
        for tag,word in [("__TITLE__","Meravia"),("__VERSION__",VERSION),("__SUBTITLE__",config.GAME_SUBTITLE)]:
            html=html.replace(tag,escape(word))
        start=html.index("<script>window.TOKEN")
        end=html.index("</script>",start)+len("</script>")
        html=html[:start]+f'<script src="/travel_link.js" data-token="{token}" data-screen="{screen}"></script>'+html[end:]
        return (html.replace("initial-scale=1","initial-scale=1,viewport-fit=cover")
                .replace(" autofocus","").replace("</head>",'<link rel="stylesheet" href="/travel.css"></head>')
                .replace("</body>",'<script src="/travel_touch.js"></script></body>')).encode("utf8")

    def handler(self, base, token):
        window,b=self,self.bridge
        extra={"/travel.css":"text/css","/travel_touch.js":"text/javascript","/travel_link.js":"text/javascript"}

        class Request(base):
            timeout=14

            def handle(self):
                try:
                    super().handle()
                except (ConnectionError,TimeoutError):
                    pass

            def end_headers(self):
                self.send_header("Referrer-Policy","same-origin")
                self.send_header("Content-Security-Policy","default-src 'self'; style-src 'self' 'unsafe-inline'; "
                                 "img-src 'self' data:; frame-ancestors 'none'; form-action 'none'; object-src 'none'; base-uri 'none'")
                self.send_header("X-Content-Type-Options","nosniff")
                self.send_header("Connection","close")
                self.close_connection=True
                super().end_headers()

            def one(self,name):
                values=self.headers.get_all(name,[])
                return values[0] if len(values)==1 else ("" if values else None)

            def _host_ok(self):
                return self.one("Host")==window.authority and self.one("Tailscale-User-Login")==window.owner

            def _authed(self,query):
                return self._host_ok() and self.one("X-Token")==token and window.known(self.one("X-Screen"))

            def check(self,post):
                self.unread=http_body.declared(self.headers)
                origin=self.one("Origin")
                if not self._host_ok() or (origin is not None or post) and origin!=window.origin:
                    return False
                if self.path=="/" and not post and self.one("Sec-Fetch-Dest")=="document":
                    return True
                return self.one("Sec-Fetch-Site") in (None,"none","same-origin")

            def do_GET(self):
                if not self.check(False) or self.unread!=0:
                    return self._json(403,{})
                if self.path=="/":
                    return self._send(200,window.page(token),"text/html; charset=utf-8")
                if self.path in extra:
                    return self._send(200,(server.WEB/self.path[1:]).read_bytes(),extra[self.path]+"; charset=utf-8")
                if self.path in server.STATIC or self.path=="/prefs":
                    return super().do_GET()
                if not self._authed({}) or not self.path.startswith("/turns?"):
                    return self._json(403,{})
                try:
                    last=int(parse_qs(urlsplit(self.path).query)["after"][0])
                except (ValueError,IndexError,KeyError):
                    return self._json(400,{})
                # (f961) Poll current state and the prompt together, even after a lost POST response.
                with b.cv:
                    if last and b.next_id==last+1 and not b.closed and "&now=1" not in self.path:
                        b.cv.wait(10)
                    if not window.known(self.one("X-Screen")):
                        status,reply=403,{}
                    else:
                        events=[e for _,e in b.since(last,timeout=0)]
                        if not last and b.phase in ("creation_end","home_end") and not any(e["k"]=="home_end" for e in events):
                            events.insert(0,{"k":"home_end"})
                        status,reply=200,dict(cursor=b.next_id-1,events=events,
                                              ready=b.revision if b.waiting else "",closed=b.closed)
                return self._json(status,reply)

            def do_POST(self):
                if (not self.check(True) or self.path not in ("/input","/prefs","/pin") or not self._authed({})
                        or not self.one("Content-Type") or self.headers.get_content_type()!="application/json"
                        or self.unread is None or not 0<self.unread<=server.MAX_BODY):
                    return self._json(403,{})
                super().do_POST()
        return Request


def serve(authority,owner,*,prepare,preview=False):
    if not owner or not authority or (preview and os.environ.get("MERAVIA_NO_SERVER")!="1"):
        raise ValueError("Missing private connection.")
    window=Window(authority,owner,prepare)
    srv=server.make_server(window.bridge,phone_host=window,travel=window)
    if preview:
        window.authority=f"127.0.0.1:{srv.server_port}"
    srv.origin=window.origin=("http://" if preview else "https://")+window.authority
    def close():
        srv.shutdown()
        srv.server_close()
    srv.close=close
    window.worker.start()
    threading.Thread(target=srv.serve_forever,args=(.1,),daemon=True).start()
    return srv
