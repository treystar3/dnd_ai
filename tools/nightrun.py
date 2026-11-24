"""Plays a campaign with the real model for hours and logs what every turn cost: a run for a machine left on overnight.

    python tools/nightrun.py [--hours 6] [--turns 0] [--class warrior] [--level 13] [--seed 1] [--out DIR] [--stub]
    nightrun.bat --hours 6                 (Windows: the same, through the game's own Python environment)
    nightrun.bat --runs 4 --hours 2        a night of four runs one after another, each its own process, seed and class (f361)
    nightrun.bat --start veteran            begin as someone with a past (f367, data/rules/starts.yaml); a night rotates through them
    nightrun.bat --persona hunter           play as one kind of player (f368, tools/nightbot.py PERSONAS); a night rotates through them too
    nightrun.bat --runs 6 --parallel 3      three runs at once on a card with the memory for them (f370; a rented one: tools/HOSTED.md)

A bot plays the way a player plays (tools/nightbot.py, f368): with goals it keeps across turns (a contract taken, done and reported;
a situation the world brought to it followed to one of its endings; a place it has not seen), a persona that weights what it cares
about (--persona; a night rotates through them), a level band it keeps to on roads as well as in the wild, and lines the model writes
from what the game just said, so a conversation's second line answers the first. The real model reads them. summary.md ends with
the measures of how player-like the run was: distinct lines, lines picking up the passage before, contracts finished, situations
followed and ended by the player, deaths above the band. The run keeps
every log in full under logs/nightrun/<when>/: every model call with the server's own counts (tokens read and written, the time each
took, model loads), every turn with its wall time, the time to its first word, the calls and retries it took, and a transcript.
At the end tools/latency.py writes summary.md there; it can be run again on the folder at any time.

The character starts past Maren's tutorial (--level 13, in a save of its own that the home page never lists), so the run is
ordinary play: towns, roads, talk, fights; --level 1 plays the tutorial too, though the bot does not know her script and may wander. --stub plays with the stand-in model instead (the test suite uses it) and measures
nothing real. (f529) A run starts the game's own model server as the game does (tools/runtime_cli.py: runtime/ and models/, fetched
by tools/fetch_runtime.py) and stops it at its end, so what it measures is what a player gets; --attach uses the open game's server
instead. Runs at once (--parallel) are as many servers, one a process. The run stops on its own if the server fails twice.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import random
import subprocess
import sys
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from nightbot import ROTATION as PERSONAS, Bot, persona_for      # (f368) the player with goals; Bot stays importable from here (tools/eventrun.py)
import turn_counts                                               # (f820) the send-backs a turn's row carries, counted in one place for both runners

from engine import failures as _failures
HESITATIONS = tuple(_failures.lines())               # (f437) what the game says when a turn's model call failed and was rolled back


def die(message: str) -> None:
    print(message)
    sys.exit(1)


def server_back(seconds: int = 600, every: int = 5, state=None, sleep=time.sleep) -> bool:
    """(f529) The game's own server restarts itself once when it dies (llm/runtime.py _died); a run that met the death waits for it to be
    ready again, up to `seconds`, and says whether it is. A server that has failed for good is not waited for. `state` and `sleep` are
    for the test."""
    from llm import backend
    state = state or backend.state
    waited = 0
    while True:
        now = state()
        if now == "ready":
            return True
        if now == "failed" or waited >= seconds:
            return False
        sleep(every)
        waited += every


def town_around(ws) -> dict:
    """(f723) The town's news, its happenings and the board's postings as they stand, each a list of lines: what a reply to a line
    about something else should not be bringing up (tools/live_gate.py leaks). Read only: the facts are the truth layer's own, from
    a scene of its own that the game never sees; the board is the one last posted, never posted anew here (a refresh is the
    game's, inside a turn); the ordinary day anyone can see (the ambient lines) is no news."""
    from engine import truth
    scene = truth.Scene(ws)
    gid = ws.hall_here()
    posted = ws.store.load_place(gid).board if gid else []
    return {"news": [f.text for f in scene.facts("news")],
            "happenings": [f.text for f in scene.facts("happenings") if f.facet == "happenings"],
            "board": [str(q.get("title") or "") for q in posted if q.get("title")]}


class Run:
    """The harness: the console hooks that record the transcript and the time to the first word, the wrapped model client that counts
    every call, and the turn rows."""

    def __init__(self, out: Path, hours: float, turns: int, live: bool):
        self.out, self.hours, self.max_turns, self.live = out, hours, turns, live
        self.started = time.time()
        self.rows: list[dict] = []
        self.turn_file = (out / "turns.jsonl").open("a", encoding="utf-8", newline="\n")
        self.transcript = (out / "transcript.md").open("a", encoding="utf-8", newline="\n")
        self.errors = (out / "errors.log").open("a", encoding="utf-8", newline="\n")
        self.current: dict | None = None             # the turn being played
        self.t_line = 0.0
        self.first_word: float | None = None
        self.calls: list[dict] = []
        self.sub_answers = 0
        self.hesitations = 0                         # turns in a row the model failed
        self.crash_streak = 0                        # (f492) of those, the turns the game failed on its own fault (crash.log)
        self.reason = ""
        self.stop_when = None                        # a run with a goal (tools/eventrun.py) says when it is reached
        self.passage: list[str] = []                 # (f368) everything the game said since the last line: what the bot's next line answers
        self.turn_notes: list[str] = []              # (f391) the notes the game showed this turn (refusals among them), kept in the turn row
        self.keep_told = False                       # (f719) a scripted run keeps each passage the narrator showed in its turn's row
        self.turn_told: list[str] = []
        self.turn_said: list[list[str]] = []         # (f723) ...and each thing said aloud, [who, the words alone], in order
        self.cast: dict[str, dict] = {}              # (f391) everyone who travelled with the player, as the game knew them: for the summary's checks

    # ---- the console: everything the game prints goes to the transcript, and the first story line stamps the time
    def install_console(self) -> None:
        from ui import console
        self.real = {k: console.now(k) for k in ("narrate", "say", "npc_says", "dialogue", "note", "wait", "ledger", "out",
                                                     "combat_numbers", "combat_panel", "debug", "ask", "status_block", "header")}
        console.put("narrate", lambda text: self.seen("", text))
        console.put("say", lambda text, speaker="": self.seen(speaker or "says", text, text))
        console.put("npc_says", lambda label, speech, gesture="": self.seen(label, speech + (f" ({gesture})" if gesture else ""), speech))
        console.put("dialogue", lambda before, speaker, speech, after: self.seen(speaker, " ".join(x for x in (before, f'"{speech}"', after) if x), speech))
        console.put("note", lambda message, *a, **k: self.noted(str(message)))
        console.put("wait", lambda message: self.noted(str(message)))
        console.put("ledger", lambda message: self.noted(str(message)))
        console.put("out", lambda text="": self.noted(str(text)))
        console.put("combat_numbers", lambda lines: self.noted("\n".join(f"    {l}" for l in lines)))
        console.put("combat_panel", lambda lines: None)
        console.put("status_block", lambda *a, **k: None)
        console.put("header", lambda text: None)
        console.put("debug", lambda message: None)
        console.put("ask", self.ask)
        console.guard_outputs()                      # (f391) the transcript gets what the player would see, through the output gate

    def seen(self, who: str, text: str, words: str = "") -> None:
        if self.first_word is None and self.current is not None:
            self.first_word = time.time() - self.t_line
        if not who:
            self.turn_told.append(text.strip())
        else:
            self.turn_said.append([who, str(words or text).strip()])
        self.passage.append((f"{who}: " if who else "") + text.strip())
        self.transcript.write((f"**{who}:** " if who else "") + text.strip() + "\n\n")

    def noted(self, text: str) -> None:
        if any(h in text for h in HESITATIONS):
            self.hesitations += 1
            if self.current is not None:
                self.current["hesitated"] = True
        self.passage.append(text.strip())
        self.turn_notes.append(text.strip()[:200])
        self.transcript.write(f"_{text.strip()}_\n\n")

    # ---- the model client: every call counted against the turn it served
    def install_client(self):
        """(f517) The night's counter, a layer of the model interface (llm/backend.py, rank COUNTER, inside the recorder as when both
        patched the client): every chat and embed the game makes, counted against the turn it served. `main` is still the main thread,
        where the harness plays the game (R2): the people written behind the scenes run on their own threads. The model's warm-up at
        the home page is not the game's and is not counted. Returns the handle that takes it off."""
        from llm import backend
        main = threading.main_thread()

        def layer(op, request, call):
            if op not in ("chat", "embed"):
                return call(request)
            t0 = time.perf_counter()
            ok = True
            try:
                return call(request)
            except Exception:
                ok = False
                raise
            finally:
                if op == "chat":
                    self.calls.append({"kind": "chat", "schema": request.schema.model_json_schema().get("title", "?"),
                                       "seconds": time.perf_counter() - t0, "retry": len(request.messages or []) > 2, "ok": ok,
                                       "main": threading.current_thread() is main})
                else:
                    self.calls.append({"kind": "embed", "schema": "", "seconds": time.perf_counter() - t0, "retry": False, "ok": True,
                                       "main": threading.current_thread() is main, "texts": len(request or [])})

        self.unwrap = backend.wrap(layer, rank=backend.COUNTER)
        return self.unwrap

    # ---- the prompt: the bot answers; the harness times the turn around it
    def ask(self, main: bool = False, menu: bool = False) -> str:
        if not main:                                  # a yes/no the bot's own line brought up: agree a couple of times, then stop
            self.sub_answers += 1
            return "yes" if self.sub_answers <= 2 else "no"
        self.close_turn()
        reason = self.done()
        if reason:
            self.reason = reason
            return "quit"
        text, kind = self.bot.decide()
        self.passage = []
        self.turn_notes = []
        self.turn_told = []
        self.turn_said = []
        self.sub_answers = 0
        self.current = {"n": len(self.rows) + 1, "time": datetime.now().isoformat(timespec="seconds"), "kind": kind, "text": text,
                        "where": self.bot.where(), "turn": self.bot.ws.store.meta.turn, "level": self.bot.c.level,
                        "hp": round(self.bot.hp(), 2), "combat": bool(self.bot.ws.combat),
                        **{k: v for k, v in (getattr(self.bot, "meta", None) or {}).items() if not k.startswith("_")}}   # (f368) goal, persona, source, refers
        self.transcript.write(f"### {self.current['n']} · {self.current['time'][11:]} · {self.current['where']}\n\n> {text}\n\n")
        self.transcript.flush()
        self.first_word, self.calls = None, []
        self.marked = getattr(self, "marked", None) or turn_counts.mark()                  # (f820) the first turn's window begins here; a later one where the last ended
        self.t_line = time.time()
        return text

    def close_turn(self) -> None:
        if self.current is None:
            return
        row = self.current
        chats = [c for c in self.calls if c["kind"] == "chat"]
        embeds = [c for c in self.calls if c["kind"] == "embed"]
        row.update(seconds=round(time.time() - self.t_line, 2), first_word=None if self.first_word is None else round(self.first_word, 2),
                   chat_calls=sum(1 for c in chats if c["main"]), chat_seconds=round(sum(c["seconds"] for c in chats if c["main"]), 2),
                   retries=sum(1 for c in chats if c["retry"]), failed_calls=sum(1 for c in chats if not c["ok"]),
                   background_calls=sum(1 for c in chats if not c["main"]),
                   embed_calls=sum(1 for c in embeds if c["main"]), embed_seconds=round(sum(c["seconds"] for c in embeds if c["main"]), 2),
                   schemas=dict(collections.Counter(c["schema"] for c in chats if c["main"])),
                   hesitated=row.get("hesitated", False), level_after=self.bot.c.level, deaths=self.bot.c.deaths,
                   notes=self.turn_notes[-8:], state=self.state_now(),
                   outcomes=[{k: (str(v)[:160] if isinstance(v, str) else v) for k, v in o.items()} for o in self.last_outcomes()])
        from engine import actor as _actor, turnlog as _turnlog                            # (f821) the first result, from first_word's zero
        ws = getattr(self.bot, "ws", None)
        row.update(_turnlog.result_fields(self.t_line, _actor.actor_of(ws) if ws is not None else None))
        from engine import budget as _budget                                               # (f468) the budget's own measures, apart from hesitations
        spent = _budget.last()
        row.update(budget_seconds=int(spent.get("estimated") or 0), required_seconds=spent.get("required") or 0,
                   budget_cached=bool(_budget.CACHED),                     # (f538) priced without the prompt the server reused
                   deferred=list(spent.get("deferred") or []), dropped=list(spent.get("dropped") or []),
                   stand_ins=list(spent.get("stand_ins") or []),
                   recovered=int(getattr(getattr(self.bot, "ws", None), "recovered_at_load", 0) or 0) if row["n"] == 1 else 0)   # (f471)
        if self.keep_told:
            row["told"] = list(self.turn_told)
            row["said"] = list(self.turn_said)
            if self.turn_said:
                try:
                    row["around"] = town_around(self.bot.ws)
                except Exception as e:
                    self.errors.write(f"town_around: {type(e).__name__}: {e}\n")
        row["sent_back"], self.marked = turn_counts.evidence(getattr(self, "marked", None)), turn_counts.mark()   # (f820) what the turn sent back; the next window begins here
        row["crashed"] = bool(row["hesitated"] and getattr(getattr(self.bot, "ws", None), "last_crash", False))   # (f492) the game's fault
        self.crash_streak = self.crash_streak + 1 if row["crashed"] else 0 if not row["hesitated"] else self.crash_streak
        if not row["hesitated"]:
            self.hesitations = 0
        self.rows.append(row)
        self.turn_file.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.turn_file.flush()
        print(f"#{row['n']:<4} {row['seconds']:6.1f}s  {row['kind']:<8} {row['text'][:60]:<60}  "
              f"{row['chat_calls']} calls {row['chat_seconds']:.1f}s" + (f"  first result {row['first_result']}s ({row.get('first_result_by')})" if row.get("first_result") is not None else "")
              + (f"  first word {row['first_word']}s" if row["first_word"] else "")
              + ("  (model failed)" if row["hesitated"] else ""), flush=True)
        self.current = None

    def last_outcomes(self) -> list[dict]:
        """(f394) The turn's record (engine/ledger.py): what the engine did, as typed rows."""
        try:
            from engine import ledger
            return list(ledger.last())
        except Exception:
            return []

    def state_now(self) -> dict:
        """(f391) The state the summary's consistency checks read, as the turn ends: where the player is and what the game believes about
        it (a dungeon, the party's mode), who travels with them, the captives held."""
        try:
            from engine import clock, party
            ws = self.bot.ws
            p = ws.player
            for m in p.party:
                if m.get("name"):
                    who = self.cast.setdefault(m["name"], {"kind": "hire", "pronoun": party.pronoun_of(m), "people": m.get("people", ""),
                                                           "first_turn": ws.store.meta.turn})
                    who["last_turn"] = ws.store.meta.turn
            for comp in getattr(p.character, "companions", []) or []:
                who = self.cast.setdefault(comp.name, {"kind": "companion", "pronoun": party.companion_pronoun(comp), "people": comp.creature,
                                                       "first_turn": ws.store.meta.turn})
                who["last_turn"] = ws.store.meta.turn
            from engine import entities                     # (f414) and the captives and townsfolk met, so the page's pronoun count covers them
            for e in ws.store.find_entities(kind="captive"):
                if e.name:
                    self.cast.setdefault(e.name, {"kind": "captive", "pronoun": e.pronoun, "people": e.people, "first_turn": ws.store.meta.turn})
            for n in list(getattr(ws, "present", []) or []):
                if getattr(n, "name", "") and entities.GENDER.get(getattr(n, "gender", "")) and n.name not in self.cast:
                    self.cast[n.name] = {"kind": "townsfolk", "pronoun": entities.GENDER[n.gender], "people": getattr(n, "people", ""),
                                         "first_turn": ws.store.meta.turn}
            today = clock.day(ws.minutes)
            held = [today - int(v.get("day", today)) for v in (p.prisoners or {}).values()]
            return {"place": p.location, "spot": getattr(p, "spot", ""), "minutes": ws.minutes, "delve": bool(p.delve), "at_dungeon": ws.dungeon_here() is not None,
                    "party_mode": getattr(p, "party_mode", "with"), "party": [m.get("name", "") for m in p.party],
                    "prisoners": len(held), "prisoner_days": max(held, default=0),
                    "foes": [e.level for e in ws.combat.fight.enemies()] if getattr(ws, "combat", None) else [],   # (f414) for the page's level-gap count
                    **self.continuity_state(ws)}                                                               # (f473)
        except Exception as e:
            return {"error": str(e)[:120]}

    def continuity_state(self, ws) -> dict:
        """(f473) The truth the page's continuity counts (tools/page_measures.py continuity) are read against: who is here and what each
        knows of the player, the one being talked to, what is owed (contracts held, offers and requests standing) and the hires'
        commitments, and the deeds this turn recorded with who saw them. Keyed by id; small and flat."""
        try:
            from scenes.work_actions import offer_open
            p = ws.player
            present = list(getattr(ws, "present", []) or [])
            from engine import regard                                # (f480) the playing character's view, under the keys the measures read
            talk = {n.id: {"label": n.label(ws.acting), "met": regard.of(n, ws.acting).met, "last_talk_at": regard.of(n, ws.acting).last_talk_at,
                           "known_as": regard.of(n, ws.acting).knows_as, "trust": regard.of(n, ws.acting).trust} for n in present[:12]}
            from engine import obligations                         # (f481) what is owed, from the registry, under the ids the measures read
            owed = [o for o in obligations.for_state(ws.store, ws.acting, p.quests) if o["kind"] not in ("work", "request")
                    or o["holder"] in {n.id for n in present}]
            ended = obligations.closed_since(ws.store, 0)            # (f481) what closed since the last turn read, each with its reason
            seen = self.__dict__.get("_closed_seen")
            closed = [] if seen is None else [{k: c[k] for k in ("id", "state", "reason", "cause")} for c in ended if c["ref"] not in seen]
            self._closed_seen = {c["ref"] for c in ended}
            deeds = []
            rows = ws.store.journal_tail(30)
            last = self.__dict__.get("_deed_seq")
            if last is not None:
                for r in rows:
                    w = (r.get("data") or {}).get("witnesses") if isinstance(r.get("data"), dict) else None
                    if r["seq"] > last and w is not None:
                        deeds.append({"kind": r.get("kind", ""), "minute": r.get("minute"), "place": (r.get("data") or {}).get("place", ""),
                                      "target": r.get("target", ""), "witnesses": list(w)[:12], "text": str(r.get("text", ""))[:120]})
            self._deed_seq = max([r["seq"] for r in rows], default=last or 0)
            open_talk = ws.store.load_talk() or {}                                       # (f485) the open conversation, as the save keeps it
            return {"partner": open_talk.get("speaker", "") or getattr(getattr(ws, "partner", None), "id", "") or "", "talk": talk, "owed": owed, "closed": closed,
                    "commitments": sum(1 for m in p.party for c in (m.get("commitments") or []) if c.get("state", "active") == "active"),   # (f481) held
                    "deeds": deeds}
        except Exception as e:
            return {"continuity_error": str(e)[:120]}

    def done(self) -> str:
        if self.stop_when is not None:
            why = self.stop_when()
            if why:
                return why
        if self.max_turns and len(self.rows) >= self.max_turns:
            return f"turn limit ({self.max_turns})"
        if time.time() - self.started >= self.hours * 3600:
            return f"time limit ({self.hours:g} hours)"
        if self.hesitations >= 12:                                           # (f492) a fault of the game's own is named as one
            if self.crash_streak >= self.hesitations:
                return "the game failed 12 turns in a row on its own fault (crash.log)"
            if self.crash_streak:
                return f"12 turns failed in a row ({self.crash_streak} of them the game's own fault, crash.log)"
            return "the model stopped answering (12 turns failed in a row)"
        if self.live and self.hesitations >= 3:
            from llm import backend
            if backend.state() == "failed":                                   # (f529) the game's own server died twice (llm/runtime.py)
                return "the model server failed"
        return ""

    def finish(self, extra: dict) -> None:
        self.close_turn()
        for f in (self.turn_file, self.transcript, self.errors):
            f.close()
        from engine import hygiene, names
        info = {"ended": datetime.now().isoformat(timespec="seconds"), "turns": len(self.rows), "reason": self.reason,
                "hours": round((time.time() - self.started) / 3600, 2), "cast": self.cast, "hygiene": dict(hygiene.REPAIRS),
                "stale_world_saves": list(getattr(getattr(self.bot.ws.store, "_world", None), "stale", None) or []),   # (f589) for the owner to rule on
                "fight_out_of_step": dict(getattr(self.bot.ws.store, "fight_watch", None) or {}),     # (f760) inputs that ended with the fight apart from its row
                "name_repairs": dict(names.BY_TASK), "sampling_arm": __import__("config").SAMPLING_ARM, **extra}       # (f587) for A1
        (self.out / "run.json").write_text(json.dumps(info, indent=1), encoding="utf-8", newline="\n")


def ended_by_player(path: Path) -> int:
    """(f368) Situations the player ended, from the run's own world log."""
    n = 0
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("kind") == "end" and r.get("how") == "player":
                    n += 1
    except OSError:
        pass
    return n


def spend_points(c, spec) -> None:
    """Spend the levels' points the way the balance bots do: by the class's per-level weights, checked by the engine."""
    from engine import leveling
    names = list(spec["per_level"])
    spend: dict[str, int] = {}
    left = c.unspent_points
    while left > 0:
        for a in names:
            give = min(spec["per_level"][a], left)
            if give:
                spend[a] = spend.get(a, 0) + give
                left -= give
    if not leveling.check_allocation(c, spend):
        leveling.allocate(c, spend)


def outfit(c, spec: dict, level: int, rng: random.Random) -> None:
    """Gear and supplies for a character of this level, as one who reached it would carry: the class's weapon and armour at the level,
    a piece for the other slots, a stack of healing draughts and coin for rooms. The test helper's character has a level-one kit."""
    from engine import inventory, items, loot

    def piece(base_id: str, rarity: str):
        it = items.make(base_id, rarity, level, rng=rng)
        loot.roll_gear(it, rng)
        return it

    c.equipment["main_hand"] = piece(spec["weapon"], "epic")
    if spec.get("armor"):
        c.equipment[spec["armor"][1]] = piece(spec["armor"][0], "epic")
    for slot in ("head", "hands", "feet"):
        bases = [b for b in items.CATALOG.values() if b.slot == slot and b.min_level <= level]
        if bases and slot not in c.equipment:
            c.equipment[slot] = piece(rng.choice(bases).id, "rare")
    inventory.add(c.inventory, inventory.make_good("healing_draught", 8), 99)
    c.coins = max(c.coins, level * 2000)


def hire_party(ws, n: int) -> list[dict]:
    """Take on `n` adventurers from the home hall's roster, as a player of this level would have before setting out: the fee paid,
    the quirks rolled, the mix of roles the hall offers. Nothing is written by the model until they speak."""
    if n <= 0:
        return []
    from engine import party as rules
    hall = ws.guild_place_id()
    if not hall:
        return []
    c = ws.player.character
    was = ws.player.location
    ws.player.location = hall                        # the roster is the hall's
    try:
        offers = ws.party_roster()
    finally:
        ws.player.location = was
    picks, roles = [], set()
    for m in offers:                                 # one of each role first, then whoever is left
        if m["role"] not in roles:
            picks.append(m); roles.add(m["role"])
    picks += [m for m in offers if m not in picks]
    picks = picks[:min(n, rules.P["max_party"])]
    c.coins += sum(m["fee"] for m in picks)          # their fees are the player's past earnings, not this character's purse
    svc = ws.party_service
    with ws.store.transaction():
        for m in picks:
            svc.hire(m, c.level)
    from engine import ledger
    ledger.begin()                                   # (f804) the fees are the past, before any turn: their rows are told to nobody
    ws.store.save_player(ws.player)
    return [{"name": m["name"], "role": m["role"], "level": m["level"], "people": m.get("people", "")} for m in ws.player.party]


def batch(args) -> None:
    """(f361) Several runs one after another, each a process of its own (a fresh game, a fresh save, nothing carried over in memory), the
    seed counting up from --seed and the class rotating through --classes (default: every class, from --class on). A run that dies does
    not end the night: the next starts. Each run's logs are a folder of their own under the out folder, named by when it started, its
    class and its seed, so tools/lora_dataset.py --runs-dir reads the whole night; batch_<when>.md there lists the runs when it is over."""
    import simlib
    classes = [c.strip() for c in args.classes.split(",") if c.strip()] or list(simlib.CLASSES)
    unknown = [c for c in classes if c not in simlib.CLASSES]
    if unknown:
        die(f"--classes must be of: {', '.join(simlib.CLASSES)} (not {', '.join(unknown)})")
    if not args.classes and args.cls in classes:
        classes = classes[classes.index(args.cls):] + classes[:classes.index(args.cls)]
    from engine import starts as _starts
    points = [s.strip() for s in args.starts.split(",") if s.strip()] or _starts.rotation()      # (f367) a night begins its runs at different points
    unknown = [s for s in points if s not in _starts.names()]
    if unknown:
        die(f"--starts must be of: {', '.join(_starts.names())} (not {', '.join(unknown)})")
    personas = [s.strip() for s in args.personas.split(",") if s.strip()] or list(PERSONAS)      # (f368) ...and as different kinds of player
    unknown = [s for s in personas if s not in PERSONAS]
    if unknown:
        die(f"--personas must be of: {', '.join(PERSONAS)} (not {', '.join(unknown)})")
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    from core import paths
    base = Path(args.out).resolve() if args.out else paths.written("logs/nightrun")     # (f779) in the one logs folder
    base.mkdir(parents=True, exist_ok=True)
    plan = [(classes[i % len(classes)], args.seed + i, points[i % len(points)], personas[i % len(personas)]) for i in range(args.runs)]
    from storage import saves
    for cls, seed, _start, _persona in plan:              # (f743) every run's save made before the first starts: a refused name stops no run midway
        saves.scratch(f"{args.save or 'nightrun_' + stamp}_{cls}_{seed}", typed=bool(args.save))
    print(f"A night of {args.runs} runs, {args.hours:g} hours each ({args.runs * args.hours:g} in all): "
          + ", ".join(f"{c} seed {s} ({st}, {pe})" for c, s, st, pe in plan), flush=True)
    rows, stopped = [], False
    width = max(1, int(getattr(args, "parallel", 1) or 1))              # (f370) runs at once: a rented card with the memory for them
    queue = list(enumerate(plan, 1))
    running: list[tuple[subprocess.Popen, dict]] = []

    def launch(i: int, cls: str, seed: int, start: str, persona: str) -> tuple[subprocess.Popen, dict]:
        when = datetime.now().strftime("%Y%m%d_%H%M")
        out = base / f"{when}_{cls}_{seed}"
        save = f"{args.save or 'nightrun_' + stamp}_{cls}_{seed}"
        cmd = [sys.executable, str(Path(__file__).resolve()), "--hours", str(args.hours), "--turns", str(args.turns), "--class", cls, "--level", str(args.level),
               "--seed", str(seed), "--party", str(args.party), "--out", str(out), "--save", save, "--start", start, "--persona", persona] \
            + (["--stub"] if args.stub else []) + (["--record"] if args.record and i == 1 else [])    # (f529) one run a night is recorded, the
        cmd += ["--attach"] if getattr(args, "attach", False) else []                               # measuring runs play unrecorded (owner, 5 Nov)
        cmd += ["--no-continuity"] if args.no_continuity else []                                  # (f473)
        print(f"\n=== run {i} of {args.runs}: {cls}, seed {seed}, starting as {start}, playing as {persona} -> {out}", flush=True)
        return subprocess.Popen(cmd), {"cls": cls, "seed": seed, "start": start, "persona": persona, "out": out, "started": time.time()}

    def collect(r: dict, code: int) -> None:
        info = {}
        try:
            info = json.loads((r["out"] / "run.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        bot = info.get("bot") or {}
        rows.append({"run": r["out"].name, "class": r["cls"], "seed": r["seed"], "start": r["start"], "persona": r["persona"], "exit": code,
                     "minutes": round((time.time() - r["started"]) / 60, 1),
                     "distinct": f"{round(100 * info['distinct'])}%" if isinstance(info.get("distinct"), (int, float)) else "",
                     "done": bot.get("contracts_done", ""), "ended": info.get("ended_by_player", ""),
                     **{k: info.get(k, "") for k in ("turns", "hours", "level", "deaths", "reason")}})

    try:
        while queue or running:
            while queue and len(running) < width:
                i, (cls, seed, start, persona) = queue.pop(0)
                running.append(launch(i, cls, seed, start, persona))
            for proc, r in list(running):
                code = proc.poll()
                if code is not None:
                    running.remove((proc, r))
                    collect(r, code)
            if running:
                time.sleep(2)
    except KeyboardInterrupt:                                         # the runs have it too, and write their summaries before they go
        print("\nstopping after the running run(s) write their logs...", flush=True)
        stopped = True
        queue.clear()
        for proc, r in running:
            try:
                code = proc.wait(timeout=180)
            except Exception:
                proc.kill()
                code = -1
            collect(r, code)
        running = []
    rows.sort(key=lambda r: r["seed"])
    lines = [f"# A night of {len(rows)} run(s), started {stamp}" + (f", {width} at a time" if width > 1 else "") + ("; stopped by hand" if stopped else ""), "",
             "| Run | Class | Seed | Start | Persona | Turns | Hours | Level | Deaths | Distinct lines | Contracts done | Ended by player | Stopped | Exit |",
             "| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |"]
    for r in rows:
        lines.append(f"| {r['run']} | {r['class']} | {r['seed']} | {r['start']} | {r['persona']} | {r['turns']} | {r['hours']} | {r['level']} | {r['deaths']} | "
                     f"{r['distinct']} | {r['done']} | {r['ended']} | {r['reason']} | {r['exit']} |")
    text = "\n".join(lines) + "\n"
    (base / f"batch_{stamp}.md").write_text(text, encoding="utf-8", newline="\n")
    print("\n" + text)
    print(f"Logs: {base.resolve()}  (every folder above is a run; tools/lora_dataset.py --runs-dir {base} reads them all)")


def made_through_outage(make, rng, tries: int = 3, wait=None, stub: bool = False):
    """(f525, f525's review) The night's character, through an outage while it is made: each try starts the seed's stream where the first
    did, so a night with an outage makes the same character as one without, and the stream goes on from the same place; the waiting is
    said before it begins."""
    start = rng.getstate()
    for attempt in range(tries):
        rng.setstate(start)
        try:
            return make(rng)
        except Exception as e:
            from llm.gateway import LLMError
            if stub or not isinstance(e, (LLMError, ConnectionError)) or attempt == tries - 1:
                raise
            print(f"The character could not be made ({type(e).__name__}): waiting for the server and trying again.", flush=True)
            if not (wait or server_back)():
                raise


def begin_player(session, cls: str, seed: int, rng, level: int, point: dict | None, stub: bool, turn: int = 1):
    """(f819) A new campaign's character, the one way a tool makes one: the seed, the turn and the clock, the character through an outage, a
    look of its own, the levels a start past level 1 has lived (gear, spells, rank), saved as the player. Returns (character, its class's
    spec, the player). The night run begins at turn 1 and a character of its start's level; the hour's runner (tools/hour_run.py) at turn 0
    and level 1, as a new game wakes."""
    import simlib
    from engine import leveling, look, quests
    from storage.campaign import PlayerState
    store, world = session.store, session.world
    store.meta.seed, store.meta.turn, store.meta.minutes = seed, turn, 8 * 60
    store.save_meta()
    char, spec = made_through_outage(lambda r: simlib.make_character(cls, r, perks=True), rng, stub=stub)
    seen = look.surprise(random.Random(f"{seed}:{cls}:look"))                                   # (f388) a look of its own, seeded, as a player chooses one first
    char.pronoun, char.people, char.look, char.look_text = seen["pronoun"], seen["people"], {k: seen[k] for k in ("look", "flags", "extra")}, look.describe(seen)
    if level > 1:
        leveling.level_up(char, level - 1)
        spend_points(char, spec)
        outfit(char, spec, level, rng)
        from engine import spells
        spells.catch_up(char)                                           # (f397) the spell ranks they would have learned on the way
    player = PlayerState(character=char, location=world.start_location)
    if level > 1:
        player.guild_rank = (point or {}).get("rank") or quests.letter_for_level(level)   # (f366) past the tutorial means a member: the board, contracts and the hall's notice are play
    store.save_player(player)
    return char, spec, player


def own_logs(out: Path):
    """(f819) This run's logs are the folder `out`: every path the game writes a log to, kept whole (the game's trimming never touches them).
    Returns the function that puts every one back, for a tool that plays more than one run in a process (tools/hour_run.py)."""
    import config
    from llm import audit
    from storage import worldrow
    names = ("LOG_PATH", "PULSE_LOG_PATH", "TURN_LOG_PATH", "SESSION_STATS_PATH", "REFUSALS_LOG_PATH", "CRASH_LOG_PATH", "LOG_MAX_MB", "LOG_FULL_PROMPTS")
    was = {n: getattr(config, n) for n in names}
    was_audit, was_stale = audit.FOLDER, worldrow.WATCH_STALE
    config.LOG_PATH = str(out / "llm_calls.jsonl")          # the run's own logs, kept whole: the game's trimming never touches them
    config.PULSE_LOG_PATH = str(out / "pulse.jsonl")        # (f355) what the world did, and what of it the player met
    config.TURN_LOG_PATH = str(out / "turns_game.jsonl")
    config.SESSION_STATS_PATH = str(out / "sessions.jsonl")
    config.REFUSALS_LOG_PATH = str(out / "refusals.jsonl")
    config.CRASH_LOG_PATH = str(out / "crash.log")            # (f492) each run's faults in its own folder: runs on one card never interleave
    audit.FOLDER = out / "audit"                             # (f779) its audit too: a night's runs never use up the window kept for play
    config.LOG_MAX_MB = 10 ** 6
    config.LOG_FULL_PROMPTS = True                           # (f361) every system prompt whole: a run's log is training data (tools/lora_dataset.py)
    worldrow.WATCH_STALE = True                              # (f589) a world state saved over a newer one is noted in run.json

    def undo() -> None:
        for n, v in was.items():
            setattr(config, n, v)
        audit.FOLDER, worldrow.WATCH_STALE = was_audit, was_stale
    return undo


def main() -> None:
    ap = argparse.ArgumentParser(description="Play a campaign with the real model for hours and log what every turn cost.")
    ap.add_argument("--hours", type=float, default=6.0, help="stop after this many hours (default 6)")
    ap.add_argument("--turns", type=int, default=0, help="stop after this many turns (default: no limit)")
    ap.add_argument("--class", dest="cls", default="warrior", help="the character's class (a key of simlib.CLASSES; default warrior)")
    ap.add_argument("--level", type=int, default=13, help="the character's starting level (default 13, past the tutorial; 1 plays it)")
    ap.add_argument("--seed", type=int, default=1, help="the campaign's seed and the bot's")
    ap.add_argument("--party", type=int, default=3, help="adventurers hired from the home hall before setting out (default 3, a full party; 0 for none)")
    ap.add_argument("--out", default="", help="where the logs go (default logs/nightrun/<when>)")
    ap.add_argument("--save", default="", help="the save folder's name (default nightrun_<when>; never listed on the home page): a scratch "
                    "save, cleared at the start; a game, or a folder no tool made, is refused")
    ap.add_argument("--stub", action="store_true", help="play with the stand-in model (measures nothing real; for the test suite)")
    ap.add_argument("--record", action="store_true", help="(f442) keep a recording of the run in <out>/recording (engine/recording.py), for "
                    "tools/rerun.py and the real-card timing; the run is strict, so background people are waited for at each line")
    ap.add_argument("--runs", type=int, default=1, help="(f361) play this many runs one after another, each its own process with the seed counting up from --seed "
                                                        "and the class rotating; --hours is per run. A night left alone (default 1)")
    ap.add_argument("--classes", default="", help="with --runs: the classes to rotate through, comma-separated (default: every class, from --class on)")
    ap.add_argument("--script", default="", help="(f719) play this file's typed lines in order in place of the bot (tools/live_gate.py); "
                    "--turns cuts it short")
    ap.add_argument("--start", default="green", help="(f367) the starting point (data/rules/starts.yaml): green, known, veteran, scarred, legend")
    ap.add_argument("--starts", default="", help="with --runs: the starting points to rotate through, comma-separated (default: the file's rotation)")
    ap.add_argument("--persona", default="", help=f"(f368) the kind of player the bot is: {', '.join(PERSONAS)} (default: by the seed, in that order)")
    ap.add_argument("--no-continuity", action="store_true", help="(f473) leave out the bot's continuity steps (promises, a lie set straight, "
                    "people gone back to, offers taken, contracts given up, issuers visited), which a night plays by default")
    ap.add_argument("--personas", default="", help="with --runs: the personas to rotate through, comma-separated (default: all, in order)")
    ap.add_argument("--parallel", type=int, default=1, help="(f370) with --runs: play this many runs at once, for a card with the memory for them ((f529) each "
                                                             "run starts a model server of its own, as the game ships: tools/HOSTED.md)")
    import runtime_cli
    runtime_cli.add_args(ap)                                                                    # (f529) --attach: the open game's server
    args = ap.parse_args()
    if args.runs > 1:
        if args.script:
            die("--script plays one run: leave --runs out")
        batch(args)
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    save = args.save or f"nightrun_{stamp}"
    from storage import saves
    saves.scratch(save, typed=bool(args.save))           # (f743) before anything is made or opened: a game, or a folder no tool made, is refused
    from core import paths
    out = Path(args.out).resolve() if args.out else paths.written(f"logs/nightrun/{stamp}")   # (f779) absolute, in the one logs folder
    out.mkdir(parents=True, exist_ok=True)

    import config
    own_logs(out)

    import simlib
    if args.cls not in simlib.CLASSES:
        die(f"--class must be one of: {', '.join(simlib.CLASSES)}")
    stub = None
    server = None
    if args.stub:
        stub = simlib.Stub(args.cls, args.seed)
        simlib.install(stub)
    else:
        import runtime_cli                                                   # (f529) the game's own server, started as the game starts it
        server = runtime_cli.load(args, out=out, say=lambda m: print(m, flush=True))

    from engine import data_check, leveling
    problems = data_check.check()
    if problems:
        die("The game's data has problems:\n" + "\n".join(f"  - {p}" for p in problems))
    from engine.session import CampaignSession
    from npc.traits import load_traits
    from storage.campaign import PlayerState
    from engine import turnlog

    rng = random.Random(args.seed)
    session = CampaignSession.open(save)                                 # (f457) the campaign's session, as main.py opens it
    store, world = session.store, session.world
    from engine import starts
    if args.start not in starts.names():
        die(f"--start must be one of: {', '.join(starts.names())}")
    point = starts.spec(args.start)
    persona = args.persona or persona_for(args.seed)                        # (f368) the kind of player
    if persona not in PERSONAS:
        die(f"--persona must be one of: {', '.join(PERSONAS)}")
    level = int(point.get("level") or args.level)                       # (f367) the starting point's level, else --level
    char, spec, player = begin_player(session, args.cls, args.seed, rng, level, point, args.stub)           # (f819) shared with tools/hour_run.py
    catalog = load_traits()
    began = starts.apply(store, world, catalog, player, args.start, rng, char.name)     # (f367) the clock, the record, the town's memory of them
    ws = session.scene(catalog, store.load_player())
    ws.player.mentor["never"] = True
    party = hire_party(ws, args.party)

    run = Run(out, args.hours, args.turns, live=not args.stub)
    if args.script:                                                  # (f719) the gate's lines, typed as written
        import live_gate
        from nightbot import Scripted
        typed = live_gate.load_script(Path(args.script))["lines"]
        run.max_turns = min(args.turns or len(typed), len(typed))
        run.keep_told = True
        bot = Scripted(typed, ws, world, random.Random(args.seed * 7 + 1), stub, persona=persona, run=run, continuity=False)
    else:
        bot = Bot(ws, world, random.Random(args.seed * 7 + 1), stub, persona=persona, run=run, continuity=not args.no_continuity)   # (f473)
    run.bot = bot
    if stub is not None:
        stub.bot = bot
    run.install_console()
    run.install_client()
    if args.record:                                                  # (f442) after the run's own setup; (f517) the layers nest by rank, the recorder outermost
        store.save_player(ws.player)                                 # what the run set up in memory (the party, Maren left out) opens the recording
        session.record(apart=True, folder=Path(out) / "recording")   # the bot's reads never change the save; closed first when the session closes
    print(f"Night run: {char.name}, {spec['name']}, level {char.level}, seed {args.seed}, playing as {persona}, starting as {args.start} ({point.get('text', '')}; "
          f"{began['met']} met, {len(began['situations'])} past situations), with " + (", ".join(f"{m['name']} the {m['role']}" for m in party) or "nobody") + f"; logs in {out}; "
          f"stops after {args.hours:g} h" + (f" or {args.turns} turns" if args.turns else "") + ". Ctrl+C stops it early.", flush=True)

    restarts = 0
    try:
        while True:
            try:
                ws.run()
                break
            except KeyboardInterrupt:
                run.reason = "stopped by hand"
                break
            except Exception as e:
                restarts += 1
                run.errors.write(f"--- turn {len(run.rows) + 1}: {type(e).__name__}: {e}\n{traceback.format_exc()}\n")
                run.errors.flush()
                print(f"error: {type(e).__name__}: {str(e)[:100]} (restart {restarts})", flush=True)
                if run.current is not None:
                    run.current["error"] = f"{type(e).__name__}: {str(e)[:200]}"
                    run.close_turn()
                if restarts >= 20:
                    run.reason = "too many errors (20)"
                    break
                ws.combat = None
                try:
                    ws.reload_after_rollback()
                except Exception:
                    pass
    finally:
        try:
            store.save_player(ws.player)
        except Exception:
            pass
        session.close()                                                  # (f457) the recording's last row, the background work, the save
        turnlog.write_session_stats()
        texts = [r.get("text", "") for r in run.rows]
        about = {}
        if server is not None:
            try:
                about = server.report()                                  # (f529) the build, the device, the class, the model's sha, its warnings
            except Exception as e:
                about = {"error": str(e)[:120]}
        from llm import sampling as _sampling
        run.finish({"character": char.name, "class": spec["name"], "level": ws.player.character.level, "deaths": ws.player.character.deaths, "seed": args.seed, "party": party,
                    "start": args.start, "start_days": began["days"], "past": began["situations"], "met_at_start": began["met"],
                    "persona": persona, "bot": bot.report(), "distinct": round(len(set(texts)) / len(texts), 3) if texts else 0,      # (f368)
                    "ended_by_player": ended_by_player(Path(config.PULSE_LOG_PATH)),
                    "save": save, "restarts": restarts, "stub": args.stub, "model": config.MODEL,
                    "checked": dict(__import__("llm.gateway", fromlist=["CHECKED"]).CHECKED),          # (f719) for the live gate
                    "sampling": {"temp_add": config.TEMP_ADD, "repeat_add": config.REPEAT_ADD,          # (f387) which voice this night tried
                                 "think_tasks": sorted(getattr(config, "THINK_TASKS", ())), "think_room": getattr(config, "THINK_ROOM", None),   # (f533)
                                 "base": dict(_sampling.BASE), "table": {k: dict(v) for k, v in (getattr(config, "SAMPLING", {}) or {}).items()}},
                    "server": about})                                    # (f529) the table resolved under every request, as data has it
        if server is not None:
            server.close()                                               # (f529) this run's own server, never a sibling's
    import latency
    summary = latency.summarise(out)
    try:
        import world_report                                     # (f355) the world's side of the run, appended to summary.md
        world = world_report.summarise(out / "pulse.jsonl")
        if world:
            (out / "summary.md").write_text(summary + "\n" + world, encoding="utf-8", newline="\n")
            summary += "\n" + world
    except Exception as e:                                      # the summary is a convenience; a missing world log never fails the run
        print(f"world report skipped: {e}")
    print()
    print(summary)
    print(f"\nLogs: {out.resolve()}")


if __name__ == "__main__":
    main()
