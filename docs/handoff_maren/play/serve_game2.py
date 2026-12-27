"""Harness (pod): one new game, or a copy of a kept one, served for line by line play through the game's own window bridge.
Run from a checkout's root:
  python serve_game.py --name t1 --port 7101 --dir /workspace/play/t1 --run /workspace/run/a [--cls warrior --seed 11 --char '{"name":"Rook"}'] [--from save.db]
Then POST /say {"text": "..."} on 127.0.0.1:PORT answers with what the page shows until the next prompt. Nothing in the game's code is changed."""
import argparse, json, os, random, shutil, sys, threading, time, traceback
from dataclasses import asdict
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True); ap.add_argument("--port", type=int, required=True); ap.add_argument("--dir", required=True)
ap.add_argument("--run", required=True, help="the keeper's run folder: its server.json is attached to")
ap.add_argument("--cls", default="warrior"); ap.add_argument("--seed", type=int, default=11)
ap.add_argument("--char", default="{}", help="JSON of the character's own fields to set (name, pronoun, people, custom_class, backstory ...)")
ap.add_argument("--from", dest="frm", default="", help="a kept campaign.db to begin from")
a = ap.parse_args()
D = Path(a.dir).resolve(); (D / "logs").mkdir(parents=True, exist_ok=True)
os.environ.update(MERAVIA_SAVES=str(D / "campaigns"), MERAVIA_LOGS=str(D / "logs"), MERAVIA_RUN=str(Path(a.run).resolve()), PYTHONUTF8="1")
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tools")]
import nightrun, runtime_cli                                                     # noqa: E402  (nightrun sets the working folder)
nightrun.own_logs(D / "logs")
server = runtime_cli.load(None, attach=True, out=D / "logs", say=lambda m: print(m, flush=True))
from engine import data_check                                                    # noqa: E402
problems = data_check.check()
if problems:
    print("DATA PROBLEMS\n" + "\n".join(problems), flush=True)
    if not os.environ.get("ANYWAY"):
        sys.exit(1)
from engine.session import CampaignSession                                       # noqa: E402
from npc.traits import load_traits                                               # noqa: E402
from storage import saves                                                        # noqa: E402
from ui.gui.bridge import Bridge                                                 # noqa: E402

real_out = sys.stdout
folder = saves.scratch(a.name)
if a.frm:
    shutil.copyfile(a.frm, Path(folder) / "campaign.db")
session = CampaignSession.open(a.name)
if a.frm:
    player = session.store.load_player()
else:
    char, spec, player = nightrun.begin_player(session, a.cls, a.seed, random.Random(a.seed), 1, None, False, turn=0)
    for k, v in json.loads(a.char).items():
        setattr(player.character, k, v)
    session.store.save_player(player)
scene = session.scene(load_traits(), session.store.load_player())

bridge = Bridge(); bridge.pinned = None
bridge.install()
T = (D / "transcript.md").open("a", encoding="utf-8")
STATE = {"cursor": 0, "n": 0, "done": False, "error": ""}


def game():
    try:
        with bridge.campaign(a.name, scene.acting, outcomes=session.store.input_outcomes):
            scene.run()
    except SystemExit:
        pass
    except BaseException:
        STATE["error"] = traceback.format_exc()
        print(STATE["error"], file=real_out, flush=True)
    finally:
        STATE["done"] = True
        bridge.flush_text(); bridge.emit(k="ended"); bridge.closed = True
        with bridge.cv:
            bridge.cv.notify_all()


def foe(x):
    marks = [f"{n} {r}" if r < 99 else str(n) for n, r in (x.get("statuses") or []) + (x.get("buffs") or [])] + list(x.get("mark_lines") or [])
    return f"{x.get('name')} (lv {x.get('level')}) {x.get('where', '')} {x.get('hp')}/{x.get('max_hp')}" + (f" [{', '.join(marks)}]" if marks else "")


def fight_text(d):
    you = d.get("you") or {}
    out = [f"[fight pane] You: health {you.get('hp')}/{you.get('max_hp')}, stamina {you.get('stamina')}/{you.get('max_stamina')}, mana {you.get('mana')}/{you.get('max_mana')}"]
    for key in ("allies", "foes", "enemies"):
        if d.get(key):
            out.append(f"[fight pane] {key}: " + "; ".join(foe(x) for x in d[key]))
    for key in ("moves", "actions", "abilities"):
        if d.get(key):
            out.append(f"[fight pane] {key}: " + "; ".join(str(m.get("name") if isinstance(m, dict) else m) for m in d[key]))
    return "\n".join(out)


def render(events):
    """What the page shows for these events, as text; the last fight pane and status line only."""
    out, side, fight, status, prompt = [], None, None, None, None
    for ev in events:
        k = ev["k"]
        if k == "text":
            if ev["kind"] == "debug":
                continue
            line = ev["text"]
            if ev.get("pane") == "side":
                (side if side is not None else out).append(line)
            elif ev["kind"] == "ledger":
                out.append(f"[small line at the side] {line.strip()}\n")
            else:
                out.append(line)
        elif k == "side_begin":
            side = []
        elif k == "panel" and side is not None:
            side.append(json.dumps(ev["data"], ensure_ascii=False)[:6000] + "\n")
        elif k == "side_end":
            out.append("[side pane]\n" + "".join(side or [])); side = None
        elif k == "combat":
            fight = ev["data"]
        elif k == "combat_end":
            fight = {"ended": True}
        elif k == "status":
            status = ev
        elif k == "prompt":
            prompt = ev
    text = "".join(out).strip()
    if fight:
        text += "\n\n" + ("[the fight pane closes]" if fight.get("ended") else fight_text(fight))
    if status:
        v = status["vitals"]
        text += "\n\n[" + " | ".join(str(x) for x in (status["when"], status["weather"], status["place"], status["spot"],
                                                          " ".join(f"{k} {n}/{m}" for k, (n, m) in v.items()), f"level {status['level']}",
                                                          f"xp {status['xp'][0]}/{status['xp'][1]}", f"purse {status['coins']}") if x) + "]"
    if prompt is not None and not prompt.get("main"):
        text += "\n[the game waits for an answer]"
    return text


def collect(timeout=900):
    """Every event until the game asks again (or has ended)."""
    got, end = [], time.time() + timeout
    while time.time() < end:
        evs = bridge.since(STATE["cursor"], timeout=1)
        for i, ev in evs:
            STATE["cursor"] = i
            got.append(ev)
        if got and got[-1]["k"] in ("prompt", "ended"):
            time.sleep(0.05)
            if not bridge.since(STATE["cursor"], timeout=0.05):
                break
        if STATE["done"] and not evs:
            break
    return got


LOCK = threading.Lock()


def say(text):
    with LOCK:
        t0 = time.time()
        for _ in range(50):
            seat = bridge.desktop_seat
            ticket = seat.state() if seat else None
            if ticket and ticket.prompt is not None:
                break
            if STATE["done"]:
                return {"text": "[the game has ended] " + STATE["error"], "seconds": 0, "done": True}
            time.sleep(0.1)
        kw = dict(control=asdict(ticket), request_id=ticket.request_id or uuid4().hex)
        if not bridge.submit(text, **kw):
            return {"text": "[not accepted: the game was not waiting]", "seconds": 0}
        got = render(collect())
        secs = round(time.time() - t0, 1)
        if not text.startswith("#"):
            STATE["n"] += 1
        T.write(f"\n### {STATE['n']} · {datetime.now():%H:%M:%S} · {secs}s\n\n> {text}\n\n{got}\n"); T.flush()
        return {"text": got, "seconds": secs, "n": STATE["n"], "done": STATE["done"]}


def peek():
    """The state between turns, for a bot that plays a route (read only)."""
    p = scene.player_of(scene.acting)
    c = p.character
    f = scene.combat.fight if scene.combat else None
    st = {"stage": p.mentor.get("stage", ""), "mentor": {k: v for k, v in p.mentor.items() if isinstance(v, (bool, int, str))}, "at": p.location,
          "rank": p.guild_rank, "quests": [{"title": q.get("title"), "mentor": bool(q.get("mentor")), "progress": q.get("progress"), "count": q.get("count")} for q in p.quests],
          "pack": [f"{i.name} x{i.quantity}" for i in c.inventory], "hp": c.health, "level": c.level, "coins": c.coins, "deaths": c.deaths,
          "actives": [a.name for a in c.actives], "present": [n.label(scene.acting) for n in scene.present], "partner": getattr(scene.partner, "name", ""),
          "question": (session.store.load_question() or {}).get("kind", ""), "minutes": scene.minutes, "n": STATE["n"]}
    try:                                                              # of the new flow: what she asked, what she has said, how long she stays
        from engine import regard
        her = session.store.load_npc("maren")
        r = regard.of(her, scene.acting)
        st["her"] = {"at": her.location, "gone": her.gone, "asked": getattr(r, "asked", {}), "told": list(getattr(r, "told", []) or []), "trust": r.trust,
                     "answers": {k: v.get("words") for k, v in (getattr(r, "answers", {}) or {}).items()}, "stays_until": getattr(her, "stays_until", 0),
                     "given": p.mentor.get("given"), "keepsake": p.mentor.get("keepsake", ""), "calls": r.knows_as}
    except Exception as e:
        st["her"] = {"error": str(e)}
    if f:
        me = f.player
        st["fight"] = {"waits": bool(getattr(f, "waits_on_word", False)), "word": bool(getattr(f, "mentor_word", False)), "round": f.round, "over": f.over, "hp": me.hp, "max": me.max_hp, "stamina": me.stamina, "foes": [[e.name, e.hp, e.max_hp] for e in f.enemies()],
                       "mentor": bool(f.mentor), "troll": bool(f.mentor_troll), "cooldowns": dict(getattr(me, "cooldowns", {}) or {}),
                       "moves": [[m.name, m.resource, getattr(m, "tier", ""), getattr(m, "effect", "")] for m in me.moves]}
    return st


class H(BaseHTTPRequestHandler):
    def log_message(self, *x):
        pass

    def _json(self, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path == "/first":
            return self._json({"text": STATE.get("first", ""), "ready": "first" in STATE, "done": STATE["done"], "error": STATE["error"]})
        if self.path == "/keep":                                      # copy the save as it stands, between turns
            with LOCK:
                import sqlite3
                out = D / f"keep_{STATE['n']:03}.db"
                src = sqlite3.connect(Path(folder) / "campaign.db"); dst = sqlite3.connect(out)
                src.backup(dst); dst.close(); src.close()
            return self._json({"kept": str(out)})
        if self.path == "/state":
            return self._json(peek())
        self._json({"n": STATE["n"], "done": STATE["done"], "error": STATE["error"]})

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path == "/say":
            return self._json(say(str(data.get("text", ""))))
        if self.path == "/quit":
            self._json({"ok": True}); threading.Thread(target=lambda: (say("quit"), time.sleep(1), os._exit(0)), daemon=True).start(); return
        self._json({"error": "unknown"})


threading.Thread(target=game, daemon=True, name="game").start()
srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
STATE["first"] = render(collect())
T.write(f"# {a.name} · {a.cls} seed {a.seed} · {a.char} · from {a.frm or 'a new game'}\n\n{STATE['first']}\n"); T.flush()
print("READY", a.port, file=real_out, flush=True)
while not STATE["done"]:
    time.sleep(1)
time.sleep(3)
session.close()
