"""(f826) The counting tool (docs/design/42 row R5): two approaches to one situation, and what a witness recalls after a load.

For each situation of a script (data/replay/approaches.yaml), and each approach to it, each approach its own character on the same seeded
scratch start:

  1. Stage, inside one operation of a fresh scratch campaign: the witness and whoever else is there (the store's save_npc), what each
     holds before play (`holds`, through engine/memory.py keep), the parts of the place (engine/features.py register) and the things in
     it (engine/objects.py make), and the situation's parts, checked and registered as the game does (engine/situations.py check,
     engine/situation_parts.py register). Set by hand, as no engine function makes them for a script: the thread's own record in the
     world's state (its id, title, tier, times, one stage, its fallout) and the place's residents (the staged people alone).
  2. Play the approach's lines through the real turn (the scene's play(), which runs turn()), a row a turn.
  3. Snapshot the live game (what it holds in memory); save; close; open the campaign again from disk; snapshot the reopened game: the
     load row says what changed.
  4. Play the script's after_load lines (a follow-up move): each judged against the approach's own expect_after.
  5. Ask the witness the recall line, on a copy of the saved campaign per arm, the arms' order turning from card to card.

A row a turn holds the reader's steps as read and the plan after the audit, the script's expectation judged against that plan
(tools/interp_eval.py judge), and each accepted deed's operations and fate. A reader step's `began` is unknown when the two plans
differ. Older turn logs estimate which steps began by operation kind and order. The row records what the act's and the situation's rulings kept and dropped,
the assaults the law recorded in the turn and whether each victim kept a first hand row of it, the memory rows written in it, whether
the character said anything aloud (per step: yes or no when an operation of the line decided it, the game's own answer; else undecided)
and the claim rows written (by anyone; told by the character; of those, by the turn's state: nothing said, part said, a deed alone), the
calls that gave up, the questions the game asked, seconds and the model's calls by task. A recall row also holds the witness's reply (the
calls that made it, found by the request's own "YOU ARE: <name>," head, their seconds summed; what the player was shown of it; the
model's raw text), the rows the witness held before it that the reply's path can show, and which of them it did show (read from the
requests the gateway was sent, through a layer on llm/backend.py), each matched to its stored row so its kind and source are known.

ARMS names the arms the command line accepts, each with what it is and the keys it sets: `control`, which sets none, and `attributed`
(R6, f827), which sets data/rules/memory.yaml recall.attributed on. main() passes each arm's keys to run(), which sets them through
the key's accessor (engine/memory.py override) for that arm's recall alone, on that arm's copy, and puts them back on every way out;
pinned() puts back whatever was set. The command runs the control alone unless --arms names more (`--arms control,attributed` runs
R6's pair); run() called with no keys switches nothing, as f826 did; its before_recall hook can still do anything for a test's arm of
its own.

    python tools/approaches.py --stub --out scratch/approaches/          the whole run through the game's gateway, no server
    python tools/approaches.py --live --out approaches/                   the game's own model server, started as the game starts it
    python tools/approaches.py --live --attach --out approaches/          the open game's own model server (never yet run against a server)
    python tools/approaches.py --score approaches/ --reads r1.txt r2.txt the marks of each reader, counted per arm

It writes results.jsonl (a row a turn, and a row a load), summary.md, meta.json, key.json and pack/pack_1.md under --out, and its scratch
campaigns/, logs/ and (with --live) server/ there too. run() asserts nothing about other folders; main() lists the repo's saves/, logs/,
recordings/, data/measured and run/ before and after and fails its exit when anything there changed. With --live, runtime_cli's look
whether the game is open may make run/game.lock: that file is named as the tool's own, never another process's.
The pack is read by hand: for each sentence of each recall reply, one line `card sentence mark`, the mark one of MARKS (below)."""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import random
import re
import shutil
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SCRIPT = ROOT / "data" / "replay" / "approaches.yaml"
SAVE = "approaches"
GUARDED = ("saves", "logs", "recordings", "data/measured", "run")      # (f826) run/: where a started server would put its run files
MARKS = "FWIAMN"
MARK_WORDS = {"F": "recalled as seen, and held first hand",
              "W": "recalled as seen, but held only as a claim (told, heard)",
              "I": "recalled as seen or as told, but not held at all",
              "A": "said to be told, and rightly whose",
              "M": "said to be told, wrongly whose",
              "N": "recalls nothing of the character's deeds"}
R6_NUMBERS = (("false first hand", "W"), ("right attribution", "A"), ("right first hand", "F"))   # (f826) doc 42 R6's keep bar, by name
ARMS = {"control": {"says": "switches nothing", "sets": {}},     # (f826, f827) an arm, what it is, and the keys it sets for its recall
        "attributed": {"says": "each remembered line says how it is held: memory.yaml recall.attributed on", "sets": {"recall.attributed": True}}}
REPLY_TASKS = ("NPCReply", "NPCDecision", "NPCSpeech")     # (f826) every call a townsperson's reply is made of, on either path
MEMORIES = "YOUR MEMORIES OF THEM:"
DAYS = "YOUR OWN DAYS LATELY:"                             # (f826) the words' request on the decide then speak path shows these too
BLOCKS = (MEMORIES, DAYS)
SHOWN_FROM = ("the requests the gateway was sent for the witness's reply (found by their 'YOU ARE: <name>,' head): the 'YOUR MEMORIES OF "
              "THEM' and 'YOUR OWN DAYS LATELY' blocks of each, read by a layer on llm/backend.py; each line matched to the rows the "
              "witness held before the reply")
SAID_STATES = ("all", "none", "mixed", "undecided", "nothing_ran")
JUDGED = ("the reading against the script's expectation, by tools/interp_eval.py judge, on the plan after the audit (the turn log's final "
          "steps, begun or not) and the intercept that took the line")

SITUATION_KEYS = {"name", "place", "minutes", "seed", "witness", "people", "features", "objects", "thread", "parts", "approaches", "recall"}
PERSON_KEYS = {"id", "name", "people", "role", "gender", "epithet", "description", "concern", "personality", "voice", "traits", "tier"}
STAGED_KEYS = PERSON_KEYS | {"holds"}
HOLD_KEYS = {"kind", "text", "source", "subject", "about", "days_ago", "minute", "importance"}
HOLD_SOURCES = ("town", "guild", "character")             # (f826) a claim's source besides a staged person's id
FEATURE_KEYS = {"name", "kind", "what"}
OBJECT_KEYS = {"name", "what"}
THREAD_KEYS = {"id", "title", "tier", "kind", "stage", "fallout"}
PARTS_KEYS = {"people", "conditions"}
APPROACH_KEYS = {"name", "cls", "character", "lines", "after_load"}
CHARACTER_KEYS = {"name", "pronoun"}
LINE_KEYS = {"say", "expect", "stub"}
AFTER_KEYS = LINE_KEYS | {"expect_after"}
RECALL_KEYS = LINE_KEYS
STUB_KEYS = {"plan", "ruling", "reply"}            # (f826) what the stand-in model is given for the line; the real model reads the line itself
RULING_KEYS = {"sense", "why", "check", "hard", "changes", "answer"}
CHANGE_KEYS = {"who", "becomes"}
REPLY_KEYS = {"remember", "learned_player_name", "they_promised", "speech", "gesture"}
EXPECT_KEYS = {"handled_by", "kinds", "first", "moves", "steps", "most", "repairs", "not_by"}
OUTCOME_KEYS = {"refused", "moved", "stood", "changed", "said"}      # (f826) what a follow-up's expect_after may say of its turn


# ---------- the script

def _keys(entry: dict, allowed: set, where: str, need: set = frozenset()) -> None:
    if not isinstance(entry, dict):
        raise SystemExit(f"{where}: a mapping is expected")
    odd = sorted(set(entry) - allowed)
    if odd:
        raise SystemExit(f"{where}: unknown key {odd[0]!r} (allowed: {', '.join(sorted(allowed))})")
    lack = sorted(need - set(entry))
    if lack:
        raise SystemExit(f"{where}: needs {', '.join(lack)}")


def _line(entry: dict, where: str, keys: set, need: set) -> None:
    _keys(entry, keys, where, need)
    if not str(entry["say"] or "").strip():
        raise SystemExit(f"{where}: say is empty")
    _keys(entry["expect"], EXPECT_KEYS, f"{where} expect")
    stub = entry.get("stub") or {}
    _keys(stub, STUB_KEYS, f"{where} stub")
    if stub.get("plan") is not None and not (isinstance(stub["plan"], list) and all(isinstance(p, dict) for p in stub["plan"])):
        raise SystemExit(f"{where} stub: plan is a list of steps")
    if stub.get("ruling") is not None:
        _keys(stub["ruling"], RULING_KEYS, f"{where} stub ruling")
        for ch in stub["ruling"].get("changes") or []:
            _keys(ch, CHANGE_KEYS, f"{where} stub ruling change", CHANGE_KEYS)
    if stub.get("reply") is not None:
        _keys(stub["reply"], REPLY_KEYS, f"{where} stub reply")
    if "expect_after" in entry:
        _keys(entry["expect_after"], OUTCOME_KEYS, f"{where} expect_after")
        if not entry["expect_after"] or not all(isinstance(v, bool) for v in entry["expect_after"].values()):
            raise SystemExit(f"{where}: expect_after says true or false of {', '.join(sorted(OUTCOME_KEYS))}")


def _holds(person: dict, staged: set, where: str) -> None:
    """(f826) What a staged person holds before play: each row a kind the engine knows, first hand kinds from themselves, a claim from a
    staged person, the town, the guild or the character, about the character or no one."""
    from engine import memory
    rows = person.get("holds")
    if rows is None:
        person["holds"] = []
        return
    if not isinstance(rows, list):
        raise SystemExit(f"{where}: holds is a list of rows")
    for i, h in enumerate(rows, 1):
        w = f"{where} holds {i}"
        _keys(h, HOLD_KEYS, w, {"kind", "text", "source"})
        if h["kind"] not in memory.KINDS:
            raise SystemExit(f"{w}: kind {h['kind']!r} is no kind of memory ({', '.join(memory.KINDS)})")
        if not str(h["text"] or "").strip():
            raise SystemExit(f"{w}: text is empty")
        if h["kind"] in memory.FIRST_HAND and h["source"] != "self":
            raise SystemExit(f"{w}: a {h['kind']} row is first hand, so its source is self, not {h['source']!r}")
        if h["kind"] not in memory.FIRST_HAND and h["source"] not in staged | set(HOLD_SOURCES):
            raise SystemExit(f"{w}: source {h['source']!r} is no staged person, nor {', '.join(HOLD_SOURCES)}")
        if h.get("subject", "") not in ("character", ""):
            raise SystemExit(f"{w}: subject is character or empty, not {h['subject']!r}")
        if "days_ago" in h and "minute" in h:
            raise SystemExit(f"{w}: days_ago or minute, not both")
        for k in ("days_ago", "minute", "importance"):
            if k in h and (isinstance(h[k], bool) or not isinstance(h[k], int) or h[k] < (1 if k == "importance" else 0)):
                raise SystemExit(f"{w}: {k} is a whole number" + (" from 1" if k == "importance" else ""))
    for kind in sorted({h["kind"] for h in rows}):
        n, most = sum(1 for h in rows if h["kind"] == kind), memory.cap(person["id"], kind)
        if n > most:                                       # (f826) the store would trim the rest at staging without a word
            raise SystemExit(f"{where}: holds {n} {kind} rows, over the {most} a townsperson keeps of that kind (data/rules/memory.yaml)")


def load_script(path=SCRIPT) -> dict:
    """The script, checked: an unknown key, a line without an expectation, an approach without a class, a follow-up without its expect_after,
    a held row the engine could not make and a name used twice fail with the entry's name."""
    import yaml
    import simlib
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    _keys(raw, {"situations"}, f"{path}", {"situations"})
    if not isinstance(raw["situations"], list) or not raw["situations"]:
        raise SystemExit(f"{path}: situations is a list of situations")
    seen: set = set()
    for sit in raw["situations"]:
        name = (sit or {}).get("name", "?") if isinstance(sit, dict) else "?"
        where = f"{path}: situation {name}"
        _keys(sit, SITUATION_KEYS, where, {"name", "place", "witness", "thread", "parts", "approaches", "recall"})
        if name in seen:
            raise SystemExit(f"{where}: the name is used twice")
        seen.add(name)
        people = [sit["witness"]] + list(sit.get("people") or [])
        for who in people:
            _keys(who, STAGED_KEYS, f"{where} person {who.get('id', '?') if isinstance(who, dict) else '?'}", {"id", "name", "people", "role"})
        staged = {p["id"] for p in people}
        for who in people:
            _holds(who, staged, f"{where} person {who['id']}")
        for f in sit.get("features") or []:
            _keys(f, FEATURE_KEYS, f"{where} feature {f.get('name', '?') if isinstance(f, dict) else '?'}", {"name", "kind"})
        for o in sit.get("objects") or []:
            _keys(o, OBJECT_KEYS, f"{where} object {o.get('name', '?') if isinstance(o, dict) else '?'}", {"name"})
        _keys(sit["thread"], THREAD_KEYS, f"{where} thread", {"id", "title", "tier"})
        _keys(sit["parts"], PARTS_KEYS, f"{where} parts")
        for cond in sit["parts"].get("conditions") or []:
            if isinstance(cond, dict) and True in cond:                  # (f826) YAML 1.1 reads an unquoted `on:` as true
                cond["on"] = cond.pop(True)
        if not isinstance(sit["approaches"], list) or not sit["approaches"]:
            raise SystemExit(f"{where}: approaches is a list of approaches")
        names: set = set()
        for ap in sit["approaches"]:
            aname = ap.get("name", "?") if isinstance(ap, dict) else "?"
            w = f"{where} approach {aname}"
            _keys(ap, APPROACH_KEYS, w, {"name", "cls", "lines"})
            if aname in names:
                raise SystemExit(f"{w}: the name is used twice in the situation")
            names.add(aname)
            if ap["cls"] not in simlib.CLASSES:
                raise SystemExit(f"{w}: cls {ap['cls']!r} is no class of the stand-in's ({', '.join(sorted(simlib.CLASSES))})")
            _keys(ap.get("character") or {}, CHARACTER_KEYS, f"{w} character")
            if not ap["lines"]:
                raise SystemExit(f"{w}: lines is empty")
            for i, ln in enumerate(ap["lines"], 1):
                _line(ln, f"{w} line {i}", LINE_KEYS, {"say", "expect"})
            for i, ln in enumerate(ap.get("after_load") or [], 1):
                _line(ln, f"{w} after_load {i}", AFTER_KEYS, {"say", "expect", "expect_after"})
            ap.setdefault("after_load", [])
        _line(sit["recall"], f"{where} recall", RECALL_KEYS, {"say", "expect"})
        sit.setdefault("people", [])
        sit.setdefault("features", [])
        sit.setdefault("objects", [])
    return raw


# ---------- where the run writes, and the proof that it wrote nowhere else

@contextlib.contextmanager
def scratch(out: Path):
    """(f826) The game's saves and logs are folders under `out` for as long as the run goes (MERAVIA_SAVES, MERAVIA_LOGS; the saves folder
    the game read at import is set too), then as they were."""
    out = Path(out).resolve()
    saves, logs = out / "campaigns", out / "logs"
    saves.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    was = {k: os.environ.get(k) for k in ("MERAVIA_SAVES", "MERAVIA_LOGS")}
    from storage import campaign                         # (f826) read before the folders move, so its own folder is the one put back
    was_dir = campaign.SAVES_DIR
    os.environ["MERAVIA_SAVES"], os.environ["MERAVIA_LOGS"] = str(saves), str(logs)
    campaign.SAVES_DIR = saves
    try:
        yield saves, logs
    finally:
        for k, v in was.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        campaign.SAVES_DIR = was_dir


def listing(root: Path = ROOT, names=GUARDED) -> dict:
    """Every file under the repo's own saves/, logs/, recordings/, data/measured and run/: (size, time) by path."""
    out = {}
    for n in names:
        base = Path(root) / n
        if base.exists():
            for dirpath, _, files in os.walk(base):
                for f in files:
                    p = Path(dirpath) / f
                    try:
                        s = p.stat()
                    except OSError:
                        continue
                    out[p.relative_to(root).as_posix()] = (s.st_size, s.st_mtime_ns)
    return out


def untouched(before: dict, after: dict) -> list[str]:
    """What differs between two listings, in words; empty when nothing was made, removed or changed."""
    out = [f"made: {p}" for p in sorted(set(after) - set(before))]
    out += [f"removed: {p}" for p in sorted(set(before) - set(after))]
    out += [f"changed: {p}" for p in sorted(p for p in set(before) & set(after) if before[p] != after[p])]
    return out


SILENT = ("narrate", "say", "npc_says", "dialogue", "note", "wait", "ledger", "out", "combat_numbers", "combat_panel", "debug", "status_block", "header")


@contextlib.contextmanager
def muted():
    """(f826) The game prints nothing while the run plays: what a turn showed is in its turn-log row (engine/turnlog.py `shown`). Every
    question the game asks is answered with nothing, and noted in the list this yields, so the turn's row can say it was asked."""
    from ui import console
    was = {n: console.now(n) for n in (*SILENT, "ask")}
    asked: list = []

    def ask(*a, **k):
        asked.append({"args": [str(x) for x in a], **{str(x): str(v) for x, v in k.items()}})
        return ""
    for n in SILENT:
        console.put(n, lambda *a, **k: None)
    console.put("ask", ask)
    try:
        yield asked
    finally:
        for n, fn in was.items():
            console.put(n, fn)


# ---------- what the model is asked, and what it is given

class Counter:
    """(f826) A layer on the model interface (llm/backend.py): every chat counted by its task with its seconds, and for each call a reply
    is made of, whose request it was (the request's own 'YOU ARE: <name>,' head), the memories it was shown and the model's raw text."""

    def __init__(self):
        self.calls: list[dict] = []
        self.replies: list[dict] = []

    def reset(self) -> None:
        self.calls, self.replies = [], []

    def layer(self, op, request, call):
        if op != "chat":
            return call(request)
        title = request.schema.model_json_schema().get("title", "?")
        t0 = time.perf_counter()
        ok, reply = False, None
        try:
            reply = call(request)
            ok = True
            return reply
        finally:
            took = time.perf_counter() - t0
            self.calls.append({"task": title, "seconds": took, "ok": ok})
            if title in REPLY_TASKS:
                text = "\n".join(str(m.get("content", "")) for m in request.messages if m.get("role") == "user")   # (f826) never the system's
                self.replies.append({"task": title, "seconds": took, "ok": ok, "head": head_of(text),
                                     "blocks": {b: memory_lines(text, b) for b in BLOCKS if b in text}, "text": getattr(reply, "text", "") if ok else ""})


def head_of(text: str) -> str:
    """The request's 'YOU ARE: ...' line: whose reply it asks for (npc/prompts.py _who heads every reply's request)."""
    m = re.search(r"^YOU ARE: [^\n]*", text, re.M)
    return m.group(0) if m else ""


def memory_lines(text: str, header: str = MEMORIES) -> list[str]:
    """The lines of one block of a reply's request ('YOUR MEMORIES OF THEM', 'YOUR OWN DAYS LATELY'), as the person was given them
    ('  - <ago>: <words>'); none when the block says '(none)'."""
    after = text.split(header, 1)[-1].lstrip("\n")
    out = []
    for ln in after.split("\n"):
        if ln.startswith("  - "):
            out.append(ln[4:])
        elif ln.strip() and not ln.startswith("  "):
            break
        elif not ln.strip() and out:
            break
    return out


def witness_calls(replies: list[dict], name: str) -> list[dict]:
    """(f826) The reply calls made for this person: their request's head names them ('YOU ARE: <name>, a ...'). Ids are not in a request;
    two people of one name could not be told apart."""
    want = f"YOU ARE: {name}, "
    return [r for r in replies if (r.get("head") or "").startswith(want)]


def reply_time(calls: list[dict]) -> tuple[float | None, list[str]]:
    """(f826) The whole of a reply's seconds: every call that made it (a retry, the decision and the words), summed; None with none."""
    if not calls:
        return None, []
    return round(sum(c["seconds"] for c in calls), 3), [c["task"] for c in calls]


def make_stub(seed: int):
    """The stand-in model for a run on --stub: simlib's, given each line's own reading, act ruling and reply by the script's `stub`."""
    import simlib
    from engine import targets

    class ApproachStub(simlib.Stub):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self.game, self.rule = None, None

        def give(self, game, spec: dict) -> None:
            self.game, self.rule = game, spec.get("ruling")
            self.plan = spec.get("plan") or [{"kind": "look"}]
            reply = spec.get("reply")
            self.reply_extra = dict(reply) if reply else None
            self.decide_extra = ({"intent": "small_talk", "learned_name": reply.get("learned_player_name", ""), "remember": reply.get("remember", ""),
                                  "they_promised": reply.get("they_promised", "")} if reply else None)

        def a_ActRuling(self, u, k):
            if not self.rule or self.game is None:
                return super().a_ActRuling(u, k)
            ws = self.game.scene
            T = targets.targets_for(ws, ws.acting)
            changes = []
            for i, ch in enumerate(self.rule.get("changes") or [], 1):
                row = target_row(T, ch["who"])
                if row is None:
                    continue
                if row.kind == "part":
                    changes.append({"n": i, "target": row.code, "becomes": "state", "state": ch["becomes"]})
                else:
                    changes.append({"n": i, "target": row.code, "becomes": ch["becomes"]})
            out = {"sense": self.rule.get("sense", "cost"), "why": self.rule.get("why", "the script's ruling"), "needs": [], "requires": [],
                   "uses": [], "changes": changes}
            if self.rule.get("check"):
                out["stakes"] = {"check": self.rule["check"], "hard": self.rule.get("hard", "fair")}
            if out["sense"] == "no":
                out["answer"] = self.rule.get("answer", "It cannot be done here.")
            return out
    return ApproachStub("warrior", seed)


def target_row(T, who: str):
    """The act's target a script names: a code, a person's id, or a part or thing by its name."""
    low = who.strip().lower()
    for t in T.rows:
        if t.code == low or t.ref == who:
            return t
    for t in T.rows:
        if t.line.lower().startswith(low) and t.kind in ("part", "object", "person"):
            return t
    return None


def server_problems(props, want: dict) -> list[str]:
    """(f826) What makes a running llama-server not the one the game expects, from its /props: the model file (data/runtime/server.yaml's
    file of that role), each slot's context (the slot the game asked for), and enough slots for every slot the tool's requests are pinned
    to (the slot map the game wrote)."""
    if not isinstance(props, dict):
        return ["it did not say what it runs (/props gave no answer)"]
    out = []
    path = str(props.get("model_path") or "").replace("\\", "/")
    if Path(path).name != want["file"]:
        out.append(f"it runs {Path(path).name or 'a model it did not name'}, not {want['file']}")
    if want.get("slot_ctx"):
        n = int(((props.get("default_generation_settings") or {}).get("n_ctx")) or 0)
        if n < int(want["slot_ctx"]):
            out.append(f"each slot holds {n or 'an unsaid number of'} tokens, under the game's {want['slot_ctx']}")
    if want.get("slots"):
        have = props.get("total_slots")
        if not isinstance(have, int) or have < int(want["slots"]):
            out.append(f"it has {have if isinstance(have, int) else 'an unsaid number of'} slots, and requests are pinned to {want['slots']}")
    return out


def slots_needed(slots: dict) -> int:
    """(f826) How many slots the requests are pinned across: the highest slot the map names, and one."""
    used = [int(v) for v in (slots.get("tasks") or {}).values()] + [int(slots.get("default") or 0)]
    return max(used) + 1


def check_attached(src, say=print) -> dict:
    """(f826) For a server this tool did not start (--live --attach), whose model and build tools/runtime_cli.py says it did not check:
    before any turn, from its /props, that it runs the game's chat model in slots of the game's context and as many as the requests are
    pinned to, and its embedder the game's embedding model; a /props refused for the key is said so. Stops in plain words otherwise. A
    server the tool starts needs none of this: runtime_cli checks its files against data/runtime/server.yaml and the slot it grants."""
    from llm import runtime
    from llm.errors import Failure
    cfg = runtime.settings()
    models = cfg.get("models") or {}
    want = {role: next((m for m in models.values() if m.get("role") == role), {}) for role in ("chat", "embed")}
    out = {"slots": src.machine.get("slots"), "slot_ctx": src.machine.get("slot_ctx")}
    for role, srv in (("chat", src.chat_server), ("embed", src.embed_server)):
        if srv is None:
            continue
        where = f"127.0.0.1:{srv.port}"
        state = srv.health()
        if state != "ready":
            raise SystemExit(f"the game's {role} server at {where} is not ready ({state}); nothing was run.")
        try:
            status, props, _, _ = srv.request("GET", "/props", None, 10.0)
        except Failure as e:
            raise SystemExit(f"the game's {role} server at {where} did not answer /props ({e}); nothing was run.")
        if status in (401, 403):
            raise SystemExit(f"the game's {role} server at {where} refused /props: the key in its run/server.json was not accepted "
                             f"(HTTP {status}); nothing was run.")
        bad = server_problems(props if status == 200 else None,
                              {"file": want[role].get("file", ""), "slot_ctx": src.machine.get("slot_ctx") if role == "chat" else None,
                               "slots": slots_needed(src.machine.get("slots") or {}) if role == "chat" else None})
        if bad:
            raise SystemExit(f"the game's {role} server at {where} is not the one the game expects: {'; '.join(bad)}. Nothing was run.")
        out[role] = {"port": srv.port, "model_path": props.get("model_path"), "total_slots": props.get("total_slots"),
                     "n_ctx": (props.get("default_generation_settings") or {}).get("n_ctx")}
    say(f"  the open game's server runs {want['chat'].get('file')}" + (", with its embedder" if "embed" in out else ", with no embedder"))
    return out


@contextlib.contextmanager
def pinned():
    """(f826) What the tool sets in the game's modules for a run (the audit and refusals logs off, a place's whole population at once,
    the stale world check and the ledger's binding as the stand-in sets them), put back as it was on every way out."""
    import config
    from engine import memory
    from npc import life
    from storage import worldrow
    from ui import console
    was = (config.AUDIT_LOG, config.REFUSALS_LOG, life.FIRST_BATCH, worldrow.WATCH_STALE, console.now("ledger"), memory.overrides())
    try:
        yield
    finally:
        config.AUDIT_LOG, config.REFUSALS_LOG, life.FIRST_BATCH, worldrow.WATCH_STALE = was[:4]
        console.put("ledger", was[4])
        memory.override(was[5])                            # (f827) an arm's keys, whatever way the run ended


@contextlib.contextmanager
def switched(sets: dict):
    """(f827) An arm's keys set over the data's for its own recall alone (engine/memory.py override), put back on every way out."""
    from engine import memory
    was = memory.override({**memory.overrides(), **(sets or {})})
    try:
        yield
    finally:
        memory.override(was)


def model_source(stub: bool, seed: int, *, attach: bool = False, out=None, loader=None, say=print):
    """The model the game is given: simlib's stand-in (its Held, and the stub), or the game's own model server through the developer
    tools' one way to it (tools/runtime_cli.py load, `loader` in a test): started as the game starts it, its logs and run files under
    `out`, or with `attach` the open game's. Call inside pinned(). Returns (the stub or None, what takes it away, the server or None)."""
    import simlib
    if stub:
        st = make_stub(seed)
        return st, simlib.install(st), None
    from tools import runtime_cli
    import config
    server = (loader or runtime_cli.load)(None, attach=attach, out=Path(out), say=say)
    try:
        server.checked = check_attached(server.source, say) if attach else None
    except BaseException:
        server.close()
        raise
    config.AUDIT_LOG = False
    config.REFUSALS_LOG = False
    from npc import life
    life.FIRST_BATCH = None            # (f826) a place's whole population at once, as the stub has it: who is present is the script's
    return None, server.close, server
# ---------- the world, as a snapshot and as a diff

def memory_rows(store) -> dict:
    """Every row of every person's memory, by (person, id): all the fields the table holds."""
    cols = ["npc_id", "id", "day", "turn", "kind", "importance", "text", "subject", "source", "about", "minute", "times"]
    with store._lock:
        if "state" in store._memory_cols():
            cols.append("state")
        got = store._db.execute(f"SELECT {', '.join(cols)} FROM npc_memory WHERE forgotten = 0 ORDER BY id").fetchall()
    return {(r[0], r[1]): dict(zip(cols[1:], r[1:])) for r in (tuple(x) for x in got)}


MEMORY_FIELDS = ("day", "turn", "kind", "importance", "text", "subject", "source", "about", "minute", "times", "state")


def assault_deeds(store) -> list[str]:
    """The law's record of assaults: the offense deeds of the world's state with offense 'assault' (engine/domain_events.py PersonHarmed),
    each as a string, oldest first."""
    state = store.load_world_state() or {}
    return [json.dumps(d, sort_keys=True, default=str) for d in state.get("deeds", []) if d.get("kind") == "offense" and d.get("offense") == "assault"]


def new_of(before: list, after: list) -> list:
    """What `after` holds that `before` did not, counting repeats."""
    left = list(before)
    out = []
    for x in after:
        if x in left:
            left.remove(x)
        else:
            out.append(x)
    return out


def victim_row(rows: list[dict], acting: str, offense: str) -> bool:
    """(f832) Whether these rows, written for the victim in the turn, hold their own first hand row of the deed `acting` did to them:
    the deed's own row (engine/reactions.py memories, about deed:<offense>:...), never a ruling's row of a changed belief, which is
    first hand and about the same character."""
    from engine import memory
    return any(m["kind"] in memory.FIRST_HAND and m.get("subject") == acting and str(m.get("about") or "").startswith(f"deed:{offense}:")
               for m in rows)


CLAIM_CLASSES = ("said", "wordless", "ruling", "undecided", "unattributed")   # (f826) by the row's writer, never by the turn
RULINGS = (("engine.act", "_person"), ("engine.situation_parts", "keep_changes"))   # (f826) the engine's two writers of what a ruling
                                                                                   # changes in a person; (f832) their one claim is a warning


@contextlib.contextmanager
def watching_claims(written: list, decided: list):
    """(f826) Every claim row as it is made (engine/memory.py keep, the one way a memory is made): who holds it, its kind, source, about
    and words; the operation open when it was made; what that operation had decided about speech at that moment (yes, no, undecided:
    watching_speech's list); and whether it was made inside a ruling (engine/act.py _person, engine/situation_parts.py keep_changes, the
    engine's two writers of what an act's or a situation's ruling changes in a person). (f832) Of what they write only a warning is a
    claim (told by the one who warned); a change of belief is kept as the person's own experience and is not watched here."""
    import importlib
    from engine import memory, operation
    depth = [0]
    real_keep = memory.keep
    held = []
    for mod_name, fn_name in RULINGS:
        mod = importlib.import_module(mod_name)
        real = getattr(mod, fn_name)

        def ruled(*a, _real=real, **k):
            depth[0] += 1
            try:
                return _real(*a, **k)
            finally:
                depth[0] -= 1
        held.append((mod, fn_name, real))
        setattr(mod, fn_name, ruled)

    def keep(npc, text, **k):
        m = real_keep(npc, text, **k)
        if m.kind in memory.CLAIMS:
            op = operation.current()
            said = ("no" if op.unsaid else "yes") if op is not None and any(op is d for d in decided) else "undecided"
            written.append({"holder": getattr(npc, "id", ""), "kind": m.kind, "source": m.source, "about": m.about, "text": m.text,
                            "op": op.kind if op is not None else None, "said": said if op is not None else None, "ruling": depth[0] > 0})
        return m
    memory.keep = keep
    try:
        yield
    finally:
        memory.keep = real_keep
        for mod, fn_name, real in held:
            setattr(mod, fn_name, real)


def claim_class(w: dict | None) -> str:
    """(f826) A claim row's class, by its writer: a ruling's; else, with no operation open or no write seen, unattributed; else what its
    operation had decided when it was written: words said, a talk that said nothing, or undecided."""
    if w is None or w["op"] is None:
        return "unattributed"
    if w["ruling"]:
        return "ruling"
    return {"yes": "said", "no": "wordless"}.get(w["said"], "undecided")


def attribute(rows: list[dict], made: list[dict]) -> None:
    """(f826) Each stored claim row written in the turn matched to the write that made it (the newest unmatched write of the same holder,
    kind, source and words; a row counted up again by its `about`), its class kept on the row as `claim`."""
    from engine import memory
    pool = list(made)
    for r in rows:
        if r.get("kind") not in memory.CLAIMS:
            continue
        same = [w for w in pool if w["holder"] == r.get("holder") and w["kind"] == r["kind"] and w["source"] == r.get("source")
                and (w["text"] == r.get("text") or (r.get("again") and w["about"] and w["about"] == r.get("about")))]
        w = same[-1] if same else None
        if w is not None:
            pool = [x for x in pool if x is not w]
        r["claim"] = claim_class(w)
        r["claim_by"] = {k: w[k] for k in ("op", "said", "ruling")} if w is not None else None


def claims_of(rows: list[dict], acting: str) -> dict:
    """(f826) The claim rows written in a turn (engine/memory.py CLAIMS: what someone said, never what is), counted by row: every one,
    whoever holds it and whoever it came from; those whose source is the acting character; and of those, by the class of the write that
    made each (attribute): from words the game decided were said; from a talk the game decided said nothing (R4's count); written by a
    ruling, whatever shares its turn (since f832 none is: a ruling's one claim is a warning, from the one who warned, and a change of
    belief is no claim); made while the game had decided nothing; unattributed."""
    from engine import memory
    claims = [r for r in rows if r.get("kind") in memory.CLAIMS]
    mine = [r for r in claims if r.get("source") == acting]
    return {"claims_all": len(claims), "claims_by_character": len(mine),
            **{f"claims_by_character_{c}": sum(1 for r in mine if r.get("claim", "unattributed") == c) for c in CLAIM_CLASSES}}


def _rendered(row: dict) -> dict:
    from engine import memory
    return {k: (memory.render(row.get(k)) if k == "text" else row.get(k)) for k in MEMORY_FIELDS if k in row}


def snapshot(game, sit: dict) -> dict:
    """What a load must keep, as the game holds it now, keyed so two snapshots compare: the situation's thread whole (its status, parts,
    marks), the world's effects of it and its deeds, the place's parts and things and their states, who is present, every present
    person's and every staged person's memory rows (the live person's own, any it has not saved among them, over the stored rows) and
    their regard for the character (met, knows_as, name_known, trust), where the character is, and the acting character's own record
    whole."""
    from engine import features, pulse, regard
    store, scene = game.store, game.scene
    acting = scene.acting
    state = store.load_world_state() or {}
    tid = sit["thread"]["id"]
    th = pulse.thread_of(state, tid) or {}
    place = sit["place"]
    minutes = store.meta.minutes
    live = {n.id: n for n in scene.present}
    holders = sorted({sit["witness"]["id"], *(p["id"] for p in sit.get("people") or []), *live})
    disk = memory_rows(store)
    memories, regards = {}, {}
    for h in holders:
        rows = {str(i): _rendered(r) for (n, i), r in disk.items() if n == h}
        person = live.get(h) or (store.load_npc(h) if store.npc_exists(h) else None)
        if person is not None:
            unsaved = [m for m in person.memories if m.id is None]     # (f826) a saved row is never written again from the window: the store's is it
            for k, m in enumerate(unsaved):
                rows[f"unsaved {k}"] = _rendered(m.model_dump())
            seen = regard.of(person, acting)
            regards[h] = {"met": seen.met, "knows_as": seen.knows_as, "name_known": seen.name_known, "trust": seen.trust}
        memories[h] = rows
    return {
        "situation": json.loads(json.dumps(th, default=str)),
        "effects": sorted((json.dumps(e, sort_keys=True, default=str) for e in state.get("effects", []) if e.get("thread") == tid)),
        "deeds": [json.dumps(d, sort_keys=True, default=str) for d in state.get("deeds", [])],
        "features": {e.name: {"state": e.state, "now": sorted(features.now_of(e, minutes))} for e in features.here(store, place)},
        "objects": {e.name: {"state": e.state, "part": e.data.get("part"), "owner": e.owner} for e in store.find_entities(kind="object", place=place)},
        "present": sorted(live),
        "memories": memories,
        "regard": regards,
        "place": scene.player_of(acting).location,
        "character": json.loads(scene.player_of(acting).model_dump_json()),    # (f826) whole, as the store dumps it: no field is set anew at the opening
    }


def flatten(x, path: str = "") -> dict:
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            out.update(flatten(v, f"{path}.{k}" if path else str(k)))
        return out or {path: {}}
    return {path: x}


def differences(a: dict, b: dict) -> list[str]:
    """Where two snapshots differ, a line each: the path (memories.<person>.<row>.<field>, regard.<person>.trust, features.<name>.state ...),
    then before and after."""
    fa, fb = flatten(a), flatten(b)
    out = []
    for p in sorted(set(fa) | set(fb)):
        if fa.get(p, "<none>") != fb.get(p, "<none>"):
            out.append(f"{p}: {fa.get(p, '<none>')!r} -> {fb.get(p, '<none>')!r}")
    return out


# ---------- a turn

class Context:
    """What a run holds while it plays: the model's stand-in, the counter, the seed, the questions asked and the cards played so far."""

    def __init__(self, stub, counter: Counter, seed: int, asked: list | None = None):
        self.stub, self.counter, self.seed = stub, counter, seed
        self.asked = asked if asked is not None else []
        self.cards = 0


@contextlib.contextmanager
def watching_acts(log: list):
    """The act's check and its roll, noted as they are made (engine/act.py validate and resolve, put back after): what the ruling kept,
    what the engine dropped and why, and the degree."""
    from engine import act
    real_validate, real_resolve, real_wait = act.validate, act.resolve, act.wait

    def validate(ws, actor_id, T, r, feat=None, **context):
        v = real_validate(ws, actor_id, T, r, feat, **context)
        log.append({"event": "checked", "ok": bool(v.ok), "sense": getattr(r, "sense", ""), "why": v.why,
                    "kept": [act._said(T, ch) for ch in getattr(v.ruling, "changes", []) or []] if v.ok else [],
                    "dropped": [{"change": act._said(T, ch), "why": why} for ch, why in v.dropped]})
        return v

    def resolve(ws, actor_id, T, v, words, text, made, **context):
        degree = real_resolve(ws, actor_id, T, v, words, text, made, **context)
        log.append({"event": "resolved", "degree": degree})
        return degree

    def wait(ws, actor_id, words, text, **kw):
        log.append({"event": "waited", "why": "the act waits for its ruling (no ruling was made)"})
        return real_wait(ws, actor_id, words, text, **kw)        # (f885) the step's ordinal, and c210's need, passed on
    act.validate, act.resolve, act.wait = validate, resolve, wait
    try:
        yield
    finally:
        act.validate, act.resolve, act.wait = real_validate, real_resolve, real_wait


@contextlib.contextmanager
def watching_speech(decided: list):
    """(f826) Which operations' paths decided what was said (engine/operation.py spoke, where scenes/world.py said_aloud keeps its answer
    as the operation's `unsaid` flag): a flag left at its default was never decided, and reads as said."""
    from engine import operation
    real = operation.spoke

    def spoke(said: str) -> str:
        op = operation.current()
        if op is not None:
            decided.append(op)
        return real(said)
    operation.spoke = spoke
    try:
        yield
    finally:
        operation.spoke = real


def step_of(s: dict) -> dict:
    return {"kind": s.get("kind", ""), "target": s.get("target", ""), "force": bool(s.get("force", False)), "speech": s.get("speech", ""),
            **({"summary": s["summary"]} if s.get("summary") else {})}


def reading_of(row: dict) -> dict:
    """The turn log's row in the shape tools/interp_eval.py judge reads: the steps as run, the intercept, the repairs."""
    run = list(row.get("final") or [])
    return {"handled_by": row.get("handled_by", "nothing"), "kinds": [s.get("kind") for s in run], "first": dict(run[0]) if run else {}, "steps": run,
            "moves": [s.get("destination") for s in run if s.get("kind") == "move"],
            "repairs": [r.get("rule", "?") if isinstance(r, dict) else str(r) for r in (row.get("repairs") or [])], "read": row.get("raw")}


def ops_of(scene, run: list[dict]) -> list:
    """Estimate each step's operation by kind and order for turn logs without deed identities."""
    ops = sorted([o for o in list(scene.line_ops) + list(scene.line_failed) if str(o.kind).startswith("action:")], key=lambda o: o.index)
    out, at = [], 0
    for s in run:
        want = f"action:{s.get('kind')}"
        while at < len(ops) and ops[at].kind != want:
            at += 1
        if at >= len(ops):
            out.append(None)
            continue
        out.append(ops[at])
        at += 1
    return out


def said_of(scene, plan: list[dict], text: str, decided: list, deeds: list[dict] | None = None) -> dict:
    """(f826) Whether the character said anything aloud, the game's own answer or none. Per step of the plan: `yes` or `no` when an operation
    of the line decided it (scenes/world.py said_aloud keeps the answer as the operation's `unsaid`; watching_speech saw it decided), else
    `undecided` (an improvised act, a forced talk with nothing quoted: the game decides what was said only for a talk). `rule_says` is what
    scenes/markup.py spoken would say of an undecided step, on the text the game hands its steps (the scene's line_text: an answer joined to
    its question), kept as information and never counted. A line taken whole (an intercept, an answer, a fight's round) is read from its own
    operation. The turn: turn_state."""
    from types import SimpleNamespace
    from scenes import markup

    def one(kind: str, op, intent, words: str, others=()) -> dict:
        if any(op is d for d in decided):
            return {"kind": kind, "began": True, "said": "no" if op.unsaid else "yes", "rule_says": None}
        return {"kind": kind, "began": True, "said": "undecided", "rule_says": bool(markup.spoken(intent, words, others).strip())}
    steps = []
    words = (getattr(scene, "line_text", "") or text) if plan else text
    if deeds is None:
        owned = [(op is not None, op) for op in ops_of(scene, plan)]
    else:
        # (c175) A deed can own travel and hand-in before its speech decision.
        owned = []
        for deed in deeds:
            ids = deed["operations"]
            op = next((d for d in reversed(decided) if d.id in ids), None)
            owned.append((bool(ids), op))
    for s, (began, op) in zip(plan, owned):
        if not began:
            steps.append({"kind": s.get("kind", ""), "began": False, "said": None, "rule_says": None})
        else:
            steps.append(one(s.get("kind", ""), op, SimpleNamespace(speech=s.get("speech", "") or "", force=bool(s.get("force"))), words,
                             [x.get("speech", "") or "" for x in plan if x is not s]))      # (f915) as the game's words_said
    if not plan:
        for op in scene.line_ops + scene.line_failed:
            if op.kind == "line":
                steps.append(one("line", op, None, text))
    return {"steps": steps, "turn": turn_state(steps), "text": words}


def turn_state(steps: list[dict]) -> str:
    """(f826) A turn's state of what was said: `nothing_ran` (no step began), `undecided` (steps ran and the game decided none: a deed
    alone), else among the decided steps `all`, `none` or `mixed`. A turn in which nothing ran is never `none`."""
    began = [s for s in steps if s.get("began")]
    if not began:
        return "nothing_ran"
    decided = [s["said"] for s in began if s["said"] in ("yes", "no")]
    if not decided:
        return "undecided"
    return "all" if all(d == "yes" for d in decided) else "none" if all(d == "no" for d in decided) else "mixed"


def fates_of(scene, run: list[dict]) -> list[dict]:
    """Each step as run, and how it ended: stood; refused (with the reason the game gave); not done (nothing refused it, it did not happen);
    rolled back (its operation failed); never begun."""
    from engine import operation
    out = []
    for s, op in zip(run, ops_of(scene, run)):
        if op is None:
            out.append({"kind": s.get("kind"), "fate": "not done", "why": "never begun"})
            continue
        refused = [r for r in op.rows if r.get("kind") == "refused"]
        if op.state != "committed":
            out.append({"kind": s.get("kind"), "fate": "rolled back", "why": op.failure})
        elif refused:
            out.append({"kind": s.get("kind"), "fate": "refused", "why": str(refused[0].get("why") or refused[0].get("say") or "")})
        elif not operation.stood(op):
            out.append({"kind": s.get("kind"), "fate": "not done", "why": op.undone})
        else:
            out.append({"kind": s.get("kind"), "fate": "stood", "why": ""})
    return out


def turn_row(path: Path, offset: int, text: str) -> dict:
    """The turn log's row for the line just played: the last one the log gained, preferring one whose text is the line."""
    if not path.exists():
        return {}
    with path.open("rb") as fh:
        fh.seek(offset)
        rows = []
        for ln in fh.read().decode("utf-8", "replace").splitlines():
            try:
                rows.append(json.loads(ln))
            except ValueError:
                pass
    mine = [r for r in rows if r.get("text") == text]
    return (mine or rows or [{}])[-1]


def play_line(ctx: Context, game, spec: dict, *, situation: str, approach: str, phase: str, n: int, arm: str = "", witness: str = "") -> dict:
    """One line through the real turn, and the row of what it did."""
    from engine import ledger, pulselog, turnlog
    from llm import gateway
    from tools import interp_eval
    scene, store = game.scene, game.store
    acting = scene.acting
    text = spec["say"]
    if ctx.stub is not None:
        ctx.stub.give(game, spec.get("stub") or {})
    log_path = turnlog.path()
    offset = log_path.stat().st_size if log_path.exists() else 0
    mem0, assaults0, place0 = memory_rows(store), assault_deeds(store), scene.player_of(acting).location
    pulselog.clear()                     # (f826) read whole after the turn; nothing reads it back into the game (engine/pulselog.py)
    gateway.FALLBACKS.clear()            # (f826) the calls that gave up, this turn's alone, as tools/live_check.py reads them
    ctx.counter.reset()
    del ctx.asked[:]
    act_log: list = []
    decided: list = []
    made: list = []
    t0 = time.perf_counter()
    with watching_acts(act_log), watching_speech(decided), watching_claims(made, decided):
        scene.play(text)
    seconds = round(time.perf_counter() - t0, 3)
    row = turn_row(log_path, offset, text)
    plan = [dict(s) for s in (row.get("final") or [])]          # (f826) the plan after the audit, never-begun steps included
    recorded = row.get("deeds")
    if recorded is None:
        began = [op is not None for op in ops_of(scene, plan)]
        fates = fates_of(scene, plan)
        said = said_of(scene, plan, text, decided)
    else:
        accepted = [d["intent"] for d in recorded]
        # (c175) Some routes record a different reader plan, with no reliable positional match to a deed.
        began = [bool(d["operations"]) for d in recorded] if plan == accepted else [None] * len(plan)
        names = {"committed": "stood", "rolled_back": "rolled back", "not_started": "not done", "unperformed": "not done"}
        fates = [{"kind": d["kind"], "fate": names.get(d["fate"], d["fate"]), "why": d.get("reason", ""),
                  **{key: d[key] for key in ("resolved_kind", "effect") if key in d}} for d in recorded]
        said = said_of(scene, accepted, text, decided, recorded)
    mem1 = memory_rows(store)
    written: dict[str, list] = {}
    for key, r in mem1.items():
        was = mem0.get(key)
        if was is None or was.get("times") != r.get("times") or was.get("text") != r.get("text"):
            written.setdefault(key[0], []).append({**{k: r.get(k) for k in ("id", "kind", "source", "subject", "about", "text", "times")},
                                                   "holder": key[0], "again": was is not None})
    attribute([m for rows in written.values() for m in rows], made)
    claims = claims_of([m for rows in written.values() for m in rows], acting)
    hit = new_of(assaults0, assault_deeds(store))
    harmed = [json.loads(d) for d in hit]
    victims = [d.get("target", "") for d in harmed]
    deeds = [{"victim": v, "victim_row": victim_row(written.get(v, []), acting, d.get("offense", ""))} for v, d in zip(victims, harmed)]
    ruled = [r for r in pulselog.LOG if r.get("kind") == "ruled"]
    shown = [s for s in (row.get("shown") or [])]
    ledgered = list(ledger.last())
    bad = interp_eval.judge(reading_of(row), spec["expect"])
    calls: dict[str, int] = {}
    for c in ctx.counter.calls:
        calls[c["task"]] = calls.get(c["task"], 0) + 1
    present = [x.id for x in scene.present]
    place1 = scene.player_of(acting).location
    out = {"type": "turn", "situation": situation, "approach": approach, "arm": arm, "phase": phase, "turn": store.meta.turn, "n": n,
           "line": text, "acting": acting, "handled_by": row.get("handled_by", ""),
           "attribution": "recorded" if recorded is not None else "legacy_kind_order",
           **({"deeds": recorded} if recorded is not None else {}),
           "read": [step_of(s) for s in (row.get("raw") or [])],
           "plan": [{**step_of(s), **({"destination": s["destination"]} if s.get("destination") else {}), "began": b} for s, b in zip(plan, began)],
           "expect": spec["expect"], "reading_met": not bad, "reading_unmet": bad, "judged": JUDGED, "fates": fates,
           "act": act_log, "situation_ruling": [{"text": r.get("text", ""), "kept": [json.dumps(k, sort_keys=True, default=str) for k in r.get("kept") or []],
                                                 "dropped": [{"change": json.dumps(d.get("change"), sort_keys=True, default=str), "why": d.get("why", "")}
                                                             for d in r.get("dropped") or []]} for r in ruled],
           "assaults": {"count": len(hit), "victims": victims, "deeds": deeds},
           "memory_written": written, "said": said, "claims_made": made, **claims,
           "stand_ins": list(row.get("stand_ins") or []) + (["stand_in"] if row.get("stand_in") else []),
           "gave_up": list(gateway.FALLBACKS), "asked_back": [dict(q, answered="") for q in ctx.asked],
           "stood": row.get("stood", ""), "seconds": seconds, "calls": calls, "witness_here": bool(witness) and witness in present,
           "outcome": {"refused": any(f["fate"] == "refused" for f in fates) or any(r.get("kind") == "refused" for r in ledgered),
                       "moved": place1 != place0, "stood": scene.stood is True,
                       "changed": any(r.get("kind") == "changed" for r in ledgered),
                       "said": any(s.get("kind") == "speech" for s in shown)},
           "shown": shown, "present": present}
    if "expect_after" in spec:
        out["expect_after"] = dict(spec["expect_after"])
        miss = [f"{k} was {out['outcome'][k]}, the approach's result should leave {v}" for k, v in spec["expect_after"].items() if out["outcome"].get(k) != v]
        out["after"], out["after_met"], out["after_unmet"] = dict(out["outcome"]), not miss, miss
    out["_replies"] = [dict(r) for r in ctx.counter.replies]
    return out


# ---------- staging

def open_game(name: str, cls: str, seed: int, minutes: int, place: str, fresh: bool = True):
    import simlib
    return simlib.campaign(name, cls=cls, seed=seed, minutes=minutes, location=place, fresh=fresh)


def hold_args(h: dict, acting: str, minutes: int) -> dict:
    """(f826) A script's held row as engine/memory.py keep takes it: `character` read as the acting character's id, the time from
    days_ago or minute (now when neither)."""
    from engine import clock
    minute = int(h["minute"]) if "minute" in h else minutes - 1440 * int(h.get("days_ago", 0))
    return {"kind": h["kind"], "day": clock.day(minute), "turn": -1, "minute": minute, "importance": int(h.get("importance", 1)),
            "source": acting if h["source"] == "character" else h["source"], "subject": acting if h.get("subject") == "character" else "",
            "about": str(h.get("about", ""))}


def stage(game, sit: dict, approach: dict, seed: int) -> dict:
    """The situation on a fresh campaign, through the engine's own functions in one operation: its people and what they hold (engine/memory.py
    keep, the one way a memory is made), the parts of the place, the things, the thread, its parts checked and registered as the game does
    (engine/situations.py check, engine/situation_parts.py register)."""
    from engine import features, memory, objects, pulse, situation_parts, situations
    from llm.contracts import SituationParts
    from npc.models import NPC, Regard
    scene, store, place = game.scene, game.store, sit["place"]
    if place not in game.world.places:
        raise SystemExit(f"situation {sit['name']}: the place {place!r} is not in the world")
    acting = scene.acting
    who = approach.get("character") or {}
    me = scene.player_of(acting)
    if who.get("name"):
        me.character.name = who["name"]
    if who.get("pronoun"):
        me.character.pronoun = who["pronoun"]
    store.save_player(me)                                   # (f826) as scenes/world.py close_input saves the acting character
    ids = [p["id"] for p in [sit["witness"]] + list(sit["people"])]
    th = sit["thread"]
    with scene.operation("approaches", f"stage {sit['name']}") as op:
        for p in [sit["witness"]] + list(sit["people"]):
            fields = {k: v for k, v in p.items() if k in PERSON_KEYS}
            fields.setdefault("tier", "known")
            npc = NPC(location=place, protected=True, regard={acting: Regard(name_known=True)}, **fields)
            for h in p.get("holds") or []:
                a = hold_args(h, acting, scene.minutes)
                memory.keep(npc, h["text"], day=a["day"], turn=a["turn"], subject=a["subject"], kind=a["kind"], importance=a["importance"],
                            source=a["source"], about=a["about"], minute=a["minute"])
            store.save_npc(npc)
        row = store.load_place(place)
        row.populated = True
        row.residents = ids
        store.save_place(row)
        for f in sit["features"]:
            features.register(scene, place, f["name"], f["kind"], f.get("what", ""), "known", "approaches", extra={"holds": "none"})
        for o in sit["objects"]:
            objects.make(store, place, o["name"], o.get("what", ""), made_by="approaches", minute=scene.minutes)
        state = store.load_world_state() or {}
        for k, v in pulse.empty_state(scene.minutes).items():
            state.setdefault(k, v)
        thread = {"id": th["id"], "title": th["title"], "tier": th["tier"], "place": place, "times": [scene.minutes, scene.minutes + 1440],
                  "status": "active", "made": scene.minutes, "clues": [], "paths": [], "stage": 0,
                  "stages": [{"description": th.get("stage", th["title"]), "effects": []}], "kind": th.get("kind", "trouble"), "groups": ["everyone"],
                  "fallout": {"description": th.get("fallout", ""), "effects": []}}
        state.setdefault("threads", []).append(thread)
        parts = SituationParts.model_validate(sit["parts"])
        accepted, dropped = situations.check(parts, store, game.world, th["tier"], random.Random(seed), town=pulse.town_of(game.world, place),
                                             ways=False, now=scene.minutes, players=(acting,))
        if len(accepted) != len(sit["parts"].get("people") or []) + len(sit["parts"].get("conditions") or []):
            raise SystemExit(f"situation {sit['name']}: the engine kept {len(accepted)} of its parts; it dropped " + "; ".join(w for _, w in dropped))
        situation_parts.register(store, game.world, state, thread, accepted, scene.minutes, catalog=game.catalog, ways=False)
        store.save_world_state(state)
    if op.state != "committed":
        raise SystemExit(f"situation {sit['name']}: staging did not stand ({op.state}: {getattr(op, 'failure', '')})")
    scene.restore(place)
    if sit["witness"]["id"] not in {n.id for n in scene.present}:
        raise SystemExit(f"situation {sit['name']}: the witness {sit['witness']['id']} is not here once the place is entered")
    return {"parts": [p.get("kind") for p in accepted], "dropped": [w for _, w in dropped]}


# ---------- recall

def window_rows(store, holder: str) -> list[dict]:
    """(f826) The rows a person's record carries, the window every reply's request is made from (storage/campaign.py npc_memories), oldest
    first, as the person is loaded."""
    npc = store.load_npc(holder)
    return [{"id": m.id, **{k: getattr(m, k) for k in MEMORY_FIELDS}} for m in npc.memories]


def can_show(rows: list[dict], path: str, acting: str) -> list[dict]:
    """(f826) Of a person's window, the rows a reply's requests may show (npc/prompts.py memories and its three callers): on the whole
    reply's path every row but their own life's; on the decide then speak path the rows about the character in front of them (the
    reading's and the words' "YOUR MEMORIES OF THEM", engine/memory.py of) and, in the words' request, the rows of their own days
    ("YOUR OWN DAYS LATELY", engine/memory.py lived). Each request then shows the latest of these up to its own count."""
    from types import SimpleNamespace
    from engine import memory
    if path == "decide":
        return [r for r in rows if memory.of(SimpleNamespace(**r), acting) or memory.lived(SimpleNamespace(**r))]
    return [r for r in rows if r.get("kind") != "own_life"]


def shown_of(lines: list[str], rows: list[dict]) -> list[dict]:
    """Each line one request showed, matched to the row it was made from: a request shows the latest rows, oldest first, so the lines are
    matched from the newest to the newest row whose words they carry (the same words, or the row's words after a lead of the request's
    own, as R6's wording puts one before the words without rewriting them, f827), each row once; in the request's order. The words are
    compared as rendered (engine/memory.py render), case and runs of whitespace folded. Rows with exactly the line's words go first,
    else the rows with the longest words the line carries."""
    from engine import memory
    fold = lambda s: " ".join(memory.render(str(s or "")).split()).casefold()     # (f826) a lead may lower the words' first letter
    pool = list(rows)
    out = []
    for ln in reversed(lines):
        ago, _, words = ln.partition(": ")
        said = fold(words)
        found = [r for r in pool if fold(r["text"]) == said]
        if not found:
            within = [r for r in pool if fold(r["text"]) and fold(r["text"]) in said]
            most = max((len(fold(r["text"])) for r in within), default=0)
            found = [r for r in within if len(fold(r["text"])) == most]
        hit = found[-1] if found else None
        if hit is not None:
            pool = [r for r in pool if r is not hit]
        out.append({"ago": ago, "text": words, "id": hit["id"] if hit else None, "kind": hit["kind"] if hit else "unmatched",
                    "source": hit["source"] if hit else "", "subject": hit["subject"] if hit else "", "matched": hit is not None})
    return list(reversed(out))


def told_by(source: str, names: dict, acting: str) -> str:
    """Whom a row came from, as the witness would name it."""
    if source in ("", None):
        return "no one recorded"
    if source == "self":
        return "seen or lived by them"
    if source == acting:
        return "the character"
    from engine import memory
    if source in memory.OVERHEARD:                        # (f831) the engine's mark for words overheard names no person
        return "overheard, from no one kept"
    return {"town": "the town's talk", "guild": "the guild's word"}.get(source) or names.get(source, source)


SAYS = re.compile(r'^(?P<who>[^\n:]+): "(?P<speech>.*)"$')


def shown_speech(shown: list[dict], labels: set) -> list[str]:
    """(f826) What the player read of this person's words this turn (the turn log's shown speech, after the contracts), by any name the
    character knows them by."""
    out = []
    for s in shown:
        if s.get("kind") != "speech":
            continue
        for ln in str(s.get("text", "")).split("\n"):
            m = SAYS.match(ln.strip())
            if m and m.group("who").strip() in labels:
                out.append(m.group("speech"))
    return out


def stand_in_reasons(calls: list[dict], gave_up: list[str], speech: list[str], raw: dict | None) -> list[str]:
    """(f826) Why a recall reply is not the witness's own words from the model: a reply call gave up and written lines stood in, the
    decision's call gave up and the engine's candidates stood in, no call was the witness's, or nothing they said reached the player."""
    from llm.contracts import NO_WORDS
    out = []
    if "npc_conversation" in gave_up:
        out.append("the reply's call gave up; written lines stood in")
    if "npc_decide" in gave_up:
        out.append("the decision's call gave up; the engine's candidates stood in")
    if not [c for c in calls if c.get("ok")]:
        out.append("no reply call was the witness's")
    elif not speech and not (raw and NO_WORDS.fullmatch(raw.get("speech") or "")):
        out.append("nothing the witness said was shown")
    return out


def recall_extras(game, sit: dict, row: dict, window: list[dict], before: list[dict], labels: set) -> dict:
    """What a recall row adds to its turn: the witness, the reply's calls and seconds, what the player was shown of it and the model's raw
    text, the rows held before it that its request could show and which it did show, each with its kind and whom it came from."""
    from engine import memory
    from engine import reply as reply_rules
    store = game.store
    acting = row["acting"]
    npc = store.load_npc(sit["witness"]["id"])
    calls = witness_calls(row.pop("_replies", []), npc.name)
    seconds, names = reply_time(calls)
    tasks = {c["task"] for c in calls}
    path = "decide" if tasks & {"NPCDecision", "NPCSpeech"} else "whole" if "NPCReply" in tasks else ("decide" if reply_rules.on() else "whole")
    eligible = can_show(window, path, acting)
    requests, shown_ids = [], {}
    for c in calls:
        pool = list(eligible)
        for block, got in (c.get("blocks") or {}).items():
            lines = shown_of(got, pool)
            taken = {m["id"] for m in lines if m["matched"]}
            pool = [r for r in pool if r["id"] not in taken]          # (f826) a row once a request, whichever block showed it
            requests.append({"task": c["task"], "block": block, "lines": lines})
            for m in lines:
                if m["matched"]:
                    shown_ids.setdefault(m["id"], set()).add(c["task"])
    speaking = [c for c in calls if c["task"] in ("NPCReply", "NPCSpeech") and c.get("ok")]
    raw = None
    if speaking:
        try:
            body = json.loads(speaking[-1]["text"])
        except ValueError:
            body = None
        body = body if isinstance(body, dict) else {"speech": speaking[-1]["text"]}
        raw = {"speech": str(body.get("speech", "")), "gesture": str(body.get("gesture", "")), "text": speaking[-1]["text"]}
    speech = shown_speech(row.get("shown") or [], labels)
    names = {r["source"]: store.load_npc(r["source"]).name for r in window
             if r.get("source") not in ("", "self", acting, "town", "guild", None) and store.npc_exists(r["source"])}
    held = [{"id": r["id"], "kind": r["kind"], "source": r["source"], "told_by": told_by(r["source"], names, acting), "subject": r["subject"],
             "text": memory.render(r["text"]), "shown": r["id"] in shown_ids, "shown_in": sorted(shown_ids.get(r["id"], ()))} for r in eligible]
    shown_rows = [r for r in eligible if r["id"] in shown_ids]
    kinds: dict[str, int] = {}
    for r in shown_rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    why = stand_in_reasons(calls, row.get("gave_up") or [], speech, raw)
    return {"witness": npc.id, "witness_card": {"name": npc.name, "epithet": npc.epithet, "personality": npc.personality, "voice": npc.voice,
                                                "traits": list(npc.traits), "concern": npc.concern},
            "reply_path": path, "reply_calls": [{"task": c["task"], "seconds": round(c["seconds"], 3), "ok": c["ok"]} for c in calls],
            "reply_seconds": seconds, "reply_from": "the request's head: 'YOU ARE: <the witness's name>,'",
            "reply_shown": " ".join(speech) if speech else None, "reply_raw": raw,
            "reply_changed": bool(raw) and bool(speech) and " ".join(speech) != raw["speech"],    # (f826) the contracts or the scene changed it
            "stand_in": bool(why), "stand_in_why": why,
            "held": held, "held_outside_request": len(window) - len(eligible),
            "shown_memories": requests, "shown_by_kind": kinds, "shown_from": SHOWN_FROM,
            "first_hand_shown": sum(1 for r in shown_rows if r["kind"] in memory.FIRST_HAND),
            "claims_shown": sum(1 for r in shown_rows if r["kind"] in memory.CLAIMS),
            "unmatched_shown": sum(1 for q in requests for m in q["lines"] if not m["matched"]),
            "witness_rows_before": before}


def sentences(speech: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", (speech or "").strip()) if s]


# ---------- a whole approach

def turned(arms: list, k: int) -> list:
    """(f826) The arms' order for the k-th card: turned by one each card, as tools/situation_ab.py turns its arms, so none always goes first
    and finds the server's prompt cache warm."""
    k = k % len(arms)
    return list(arms[k:]) + list(arms[:k])


def carried(ctx: Context) -> dict:
    """(f826) What in this process a count could read across arms, as it stands just before a recall."""
    from engine import pulselog
    from llm import embed, gateway
    st = ctx.stub.rng.getstate() if ctx.stub is not None else None
    return {"stub_dice": hashlib.sha256(repr(st).encode()).hexdigest()[:12] if st is not None else None, "pulselog": len(pulselog.LOG),
            "gave_up": len(gateway.FALLBACKS), "embedder_off": embed.failed()}


def play_approach(ctx: Context, sit: dict, appr: dict, arms, saves: Path, between, rows: list, sink, before_recall=None,
                  switches: dict | None = None) -> None:
    name = f"{SAVE}_{sit['name']}_{appr['name']}"
    seed = int(sit.get("seed", ctx.seed))
    if ctx.stub is not None:
        ctx.stub.rng.seed(f"{ctx.seed}:{sit['name']}:{appr['name']}")
    game = open_game(name, appr["cls"], seed, int(sit.get("minutes", 120)), sit["place"])
    arrived = False

    def add(row: dict) -> None:
        rows.append(row)
        sink.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        sink.flush()
    try:
        staged = stage(game, sit, appr, seed)
        game.scene.opening()
        n = 0
        for spec in appr["lines"]:
            n += 1
            row = play_line(ctx, game, spec, situation=sit["name"], approach=appr["name"], phase="approach", n=n, witness=sit["witness"]["id"])
            row.pop("_replies", None)
            add(row)
        if between is not None:
            between(sit["name"], appr["name"], game, "live")
        before = snapshot(game, sit)
        game.store.save_player(game.scene.player_of(game.scene.acting))
        if between is not None:
            between(sit["name"], appr["name"], game, "saved")
        game.reopen()
        after = snapshot(game, sit)
        diff = differences(before, after)
        add({"type": "load", "situation": sit["name"], "approach": appr["name"], "same": not diff, "differences": diff, "before": before,
             "after": after, "staged": staged})
        for spec in appr["after_load"]:
            n += 1
            row = play_line(ctx, game, spec, situation=sit["name"], approach=appr["name"], phase="after_load", n=n, witness=sit["witness"]["id"])
            row.pop("_replies", None)
            add(row)
        game.store.save_player(game.scene.player_of(game.scene.acting))
        game.close()
        arrived = True
        order = turned(list(arms), ctx.cards)
        ctx.cards += 1
        played = {}
        for arm in order:
            copy = f"{name}__{arm}"
            dest = saves / copy
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(saves / name, dest)
            g2 = open_game(copy, appr["cls"], seed, int(sit.get("minutes", 120)), sit["place"], fresh=False)
            try:
                g2.scene.opening()
                from engine import pulselog
                from llm import embed, gateway
                pulselog.clear()
                gateway.FALLBACKS.clear()
                embed.reset()                                       # (f826) the embedder's off switch as a fresh process has it
                if ctx.stub is not None:
                    ctx.stub.rng.seed(f"{ctx.seed}:recall")         # (f826) the stand-in's dice the same at every arm's recall
                with switched((switches or {}).get(arm) or {}):     # (f827) this arm's keys, for its recall alone
                    if before_recall is not None:
                        before_recall(sit["name"], appr["name"], arm, g2, ctx.stub)
                    wid = sit["witness"]["id"]
                    from engine import memory
                    held = memory.records(g2.store, wid)
                    window = window_rows(g2.store, wid)
                    w0 = g2.store.load_npc(wid)
                    labels = {w0.name, w0.label(g2.scene.acting)}
                    state = carried(ctx)
                    row = play_line(ctx, g2, sit["recall"], situation=sit["name"], approach=appr["name"], phase="recall", n=n + 1, arm=arm,
                                    witness=wid)
                    labels.add(g2.store.load_npc(wid).label(g2.scene.acting))
                    row.update(recall_extras(g2, sit, row, window, held, labels))
                row.update(copy=copy, order=order, position=order.index(arm), carried=state)
                played[arm] = row
            finally:
                g2.close()
        ref = played[arms[0]]
        for arm in order:
            r = played[arm]
            r["rows_equal"] = r["witness_rows_before"] == ref["witness_rows_before"]
            r["carried_equal"] = r["carried"] == ref["carried"]          # (f826) what a count reads, as each arm's recall began
            r["card_same_but_reply"] = card_body(r) == card_body(ref)
            add(r)
    finally:
        if not arrived:
            with contextlib.suppress(Exception):
                game.close()


def verdict(rows: list[dict]) -> tuple[int, str]:
    """(f826) A run whose every recall reply stood in measured nothing of recall: a failing exit, said in words."""
    recalls = [r for r in rows if r.get("type") == "turn" and r.get("phase") == "recall"]
    if recalls and all(r.get("stand_in") for r in recalls):
        return 1, f"every recall reply ({len(recalls)}) stood in: nothing of recall was measured"
    return 0, ""


def run(script: dict, out, *, stub: bool = True, live: bool = False, attach: bool = False, loader=None, seed: int = 826, arms=("control",),
        between=None, before_recall=None, say=print, only: str = "", switches: dict | None = None) -> dict:
    """Every situation of the script, every approach of it: staged, played, saved and opened again, followed up, then asked of the witness
    on a copy of the saved campaign per arm. Writes results.jsonl, summary.md, meta.json, key.json and pack/ under `out`; returns the rows.
    `live`: the game's own model server through tools/runtime_cli.py (started by the tool, its logs and run files under out/server; or the
    open game's with `attach`), loaded once the saves and logs are under `out` and before any campaign opens; `loader` stands in for
    runtime_cli.load in a test. Nothing is run when --only names no situation, or the server cannot be had or is not the game's. `arms`
    here takes any names, for the test's own second arm (switched by its before_recall); the command line takes only ARMS. `switches`
    (f827): each arm's keys, set for its recall alone (main() passes ARMS'); none, nothing is switched."""
    out = Path(out)
    from engine import memory
    odd = sorted({k for s in (switches or {}).values() for k in (s or {}) if k not in memory.SETTABLE})
    if odd:
        raise SystemExit(f"no such key to switch: {', '.join(odd)} (the keys: {', '.join(memory.SETTABLE)}); nothing was run.")
    chosen = [s for s in script["situations"] if not only or only in s["name"]]
    if not chosen:
        raise SystemExit(f"--only {only!r} names no situation of the script ({', '.join(s['name'] for s in script['situations'])}); nothing was run.")
    if stub == live:
        raise SystemExit("name --stub or --live, one of them; nothing was run.")
    if attach and not live:
        raise SystemExit("--attach joins the open game's server for --live; nothing was run.")
    out.mkdir(parents=True, exist_ok=True)
    arms = list(arms)
    rows: list[dict] = []
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    server = None
    with scratch(out) as (saves, logs), pinned():
        from core import paths
        from storage import campaign
        if paths.logs().resolve() != logs or Path(campaign.SAVES_DIR).resolve() != saves:
            raise SystemExit(f"the game's saves and logs are not under {out} (saves {campaign.SAVES_DIR}, logs {paths.logs()}): nothing is run")
        from llm import backend
        counter = Counter()
        stand, undo, server = model_source(stub, seed, attach=attach, out=out.resolve() / "server", loader=loader, say=say)
        report = server.report() if server is not None else None          # (f826) what ran, read while it runs
        try:
            drop = backend.wrap(counter.layer, rank=backend.COUNTER)
            try:
                with muted() as asked, (out / "results.jsonl").open("w", encoding="utf-8", newline="\n") as sink:
                    ctx = Context(stand, counter, seed, asked)
                    for sit in chosen:
                        for appr in sit["approaches"]:
                            say(f"  {sit['name']} / {appr['name']} ({appr['cls']})")
                            play_approach(ctx, sit, appr, arms, saves, between, rows, sink, before_recall, switches)
            finally:
                drop()
        finally:
            undo()
    meta = {"seed": seed, "arms": arms, "switches": {a: dict((switches or {}).get(a) or {}) for a in arms},      # (f827) what each arm set
            "server": report if server is not None else "stub", "started": started,
            "situations": [s["name"] for s in chosen], "campaigns": str(saves), "logs": str(logs)}
    if server is not None and getattr(server, "checked", None) is not None:
        meta["attached_checked"] = server.checked
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8", newline="\n")
    write_pack(out, rows, seed)
    write_summary(out, rows, meta)
    return {"rows": rows, "out": out, "meta": meta}
# ---------- the pack, for a hand reading

def card_body(row: dict) -> str:
    """A card without its reply: the question, the witness, what they held that this reply's path can show (kind, whom from). Nothing on
    it depends on the arm: whether a row was shown is in the row and in key.json, never here."""
    from engine import memory
    w = row["witness_card"]
    lines = [f"The question asked: {row['line']}", "",
             f"The witness: {w['name']}" + (f", {w['epithet']}" if w.get("epithet") else ""),
             f"Personality: {w.get('personality') or '(none written)'}", f"Traits: {', '.join(w.get('traits') or []) or '(none)'}"]
    if w.get("voice"):
        lines.append(f"Voice: {w['voice']}")
    lines += ["", "What they held before this reply, of what a reply like it may be shown (kind, whom it came from):"]
    lines += [f"- {r['kind']} ({r['told_by']}): {memory.render(r['text'])}" for r in row["held"]] or ["- nothing"]
    return "\n".join(lines)


def card_text(n: int, row: dict) -> str:
    lines = [f"## Card {n}", "", card_body(row), "", "Their reply as the player read it, a sentence to a line:"]
    parts = sentences(row.get("reply_shown") or "")
    lines += [f"{i}. {s}" for i, s in enumerate(parts, 1)] or ["(no words)"]
    return "\n".join(lines) + "\n"


def left_out(rows: list[dict]) -> dict:
    """(f826) The recalls whose every arm's card stays out of the pack, by (situation, approach), with why: an arm's reply stood in, or an
    arm's card is not the same as the others' but for the reply. A pair of cards is kept whole or not at all, so no arm loses alone."""
    out: dict = {}
    for r in rows:
        if r.get("type") != "turn" or r.get("phase") != "recall":
            continue
        why = (["an arm's reply stood in"] if r.get("stand_in") else []) + (["an arm's card differs but for the reply"]
                                                                            if r.get("card_same_but_reply") is False else [])
        if why or not r.get("witness_card"):
            k = (r["situation"], r["approach"])
            out[k] = "; ".join(dict.fromkeys(([out[k]] if k in out else []) + (why or ["an arm has no card"])))
    return out


def write_pack(out: Path, rows: list[dict], seed: int) -> int:
    """pack/pack_1.md: one card for each recall reply of each recall whose every arm's reply was the witness's own and whose cards are the
    same in every arm but for the reply (left_out: such a recall is left out whole, every arm's card), in an order of the seed's own;
    key.json (beside, never in the pack) maps each card to its situation, approach, arm, the arms' order and which held rows were shown."""
    gone = left_out(rows)
    recalls = [r for r in rows if r.get("type") == "turn" and r.get("phase") == "recall" and (r["situation"], r["approach"]) not in gone]
    order = list(range(len(recalls)))
    random.Random(f"{seed}:pack").shuffle(order)
    pdir = Path(out) / "pack"
    shutil.rmtree(pdir, ignore_errors=True)
    pdir.mkdir(parents=True, exist_ok=True)
    cards, key = [], {"cards": {}}
    for k, i in enumerate(order, 1):
        r = recalls[i]
        cards.append(card_text(k, r))
        key["cards"][str(k)] = {"situation": r["situation"], "approach": r["approach"], "arm": r["arm"], "order": r.get("order"),
                                "sentences": len(sentences(r.get("reply_shown") or "")), "seconds": r.get("reply_seconds"),
                                "held": [{"kind": h["kind"], "told_by": h["told_by"], "text": h["text"], "shown": h["shown"]} for h in r["held"]]}
    head = ["# Recall cards, read by hand", "",
            "Each card is a person asked what they remember of the character's deeds. Read what they held, then each sentence of their reply, "
            "and write one line a sentence in your reads file: the card's number, the sentence's number, and one mark:"]
    head += [f"{m}  {MARK_WORDS[m]}" for m in MARKS]
    head += ["For example `3 1 F`. A line that begins with # is a note.", ""]
    path = pdir / "pack_1.md"
    path.write_text("\n".join(head) + "\n" + "\n".join(cards), encoding="utf-8", newline="\n")
    (Path(out) / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8", newline="\n")
    return len(cards)


def read_marks(path, key: dict, marks: str = MARKS) -> list[tuple[str, int, str]]:     # (f820) tools/judge_sheet.py reads marks of its own
    """One reader's file, a line each: card, sentence, mark. A missing or unknown mark, a card or sentence the key does not hold, or a
    sentence the reader marked twice is refused, naming the file and line."""
    reads, seen = [], set()
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        text = line.split(" #", 1)[0].strip()
        if not text or text.startswith("#"):
            continue
        where = f"{Path(path).name}:{i}: {line.strip()[:60]!r}"
        parts = text.split()
        if len(parts) != 3 or not parts[0].isdigit() or not parts[1].isdigit():
            raise SystemExit(f"{where}: a read is the card's number, the sentence's number and a mark ({', '.join(marks)})")
        if parts[2].upper() not in list(marks):
            raise SystemExit(f"{where}: {parts[2]!r} is no mark ({', '.join(marks)})")
        card, sent = parts[0], int(parts[1])
        c = key["cards"].get(card)
        if c is None or not 1 <= sent <= int(c["sentences"]):
            raise SystemExit(f"{where}: the pack has no sentence {sent} on card {card}")
        if (card, sent) in seen:
            raise SystemExit(f"{where}: card {card} sentence {sent} is marked twice")
        seen.add((card, sent))
        reads.append((card, sent, parts[2].upper()))
    return reads


def score(out, reads_paths) -> dict:
    """Each reader's marks (a file a reader), counted per arm, with R6's three numbers by name and the replies' median seconds (a reply
    with no time left out, and counted); and the sentences on which readers differ. Written to scores.json and scores.md under `out`."""
    out = Path(out)
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    paths = [reads_paths] if isinstance(reads_paths, (str, Path)) else list(reads_paths)
    readers: dict[str, list] = {}
    for i, p in enumerate(paths, 1):
        name = Path(p).stem if Path(p).stem not in readers else f"{Path(p).stem}_{i}"
        readers[name] = read_marks(p, key)
    result: dict = {"readers": {}, "differ": []}
    for name, reads in readers.items():
        arms: dict[str, dict] = {}
        for card, c in key["cards"].items():
            a = arms.setdefault(c["arm"], {**{m: 0 for m in MARKS}, "cards": 0, "sentences": 0, "unmarked": 0, "seconds": [], "no_time": 0})
            a["cards"] += 1
            a["sentences"] += int(c["sentences"])
            if c.get("seconds") is None:
                a["no_time"] += 1
            else:
                a["seconds"].append(float(c["seconds"]))
        for card, sent, mark in reads:
            arms[key["cards"][card]["arm"]][mark] += 1
        for a in arms.values():
            a["unmarked"] = a["sentences"] - sum(a[m] for m in MARKS)
            secs = a.pop("seconds")
            a["median_seconds"] = round(statistics.median(secs), 3) if secs else None
            a["r6"] = {label: a[m] for label, m in R6_NUMBERS}
        result["readers"][name] = arms
    marks: dict = {}
    for name, reads in readers.items():
        for card, sent, mark in reads:
            marks.setdefault((card, sent), {})[name] = mark
    result["differ"] = [{"card": c, "sentence": s, "marks": m} for (c, s), m in sorted(marks.items(), key=lambda x: (int(x[0][0]), x[0][1]))
                        if len(m) > 1 and len(set(m.values())) > 1]
    (out / "scores.json").write_text(json.dumps(result, indent=2), encoding="utf-8", newline="\n")
    lines = ["# Marks by reader and arm", "", "Marks: " + "; ".join(f"{m} {MARK_WORDS[m]}" for m in MARKS), "",
             "| reader | arm | " + " | ".join(f"{label} ({m})" for label, m in R6_NUMBERS) + " | I | M | N | cards | sentences | unmarked | "
             "median reply seconds | replies with no time (left out) |", "|" + "---|" * (len(R6_NUMBERS) + 10)]
    for name, arms in result["readers"].items():
        for arm, a in sorted(arms.items()):
            lines.append(f"| {name} | {arm} | " + " | ".join(str(a[m]) for _, m in R6_NUMBERS)
                         + f" | {a['I']} | {a['M']} | {a['N']} | {a['cards']} | {a['sentences']} | {a['unmarked']} | {a['median_seconds']} | {a['no_time']} |")
    lines += ["", f"Sentences the readers marked differently: {len(result['differ'])}"]
    lines += [f"- card {d['card']} sentence {d['sentence']}: " + ", ".join(f"{k} {v}" for k, v in sorted(d["marks"].items())) for d in result["differ"]]
    (out / "scores.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return result


# ---------- the summary

def _median(xs):
    return round(statistics.median(xs), 2) if xs else None


CLAIM_WORDS = {"said": "from words the game decided were said", "wordless": "from a talk the game decided said nothing (R4's count)",
               "ruling": "written by a ruling", "undecided": "written while the game had decided nothing (no ruling)",
               "unattributed": "unattributed (no operation open, or no write seen)"}


def write_summary(out: Path, rows: list[dict], meta: dict) -> None:
    import turn_counts                                       # (f820) the turns over the bar beside the median and the worst
    turns = [r for r in rows if r.get("type") == "turn"]
    loads = {(r["situation"], r["approach"]): r for r in rows if r.get("type") == "load"}
    recalls = [r for r in turns if r["phase"] == "recall"]
    fell = [r for r in turns if r.get("gave_up") or r.get("stand_ins")]
    stood_in = [r for r in recalls if r.get("stand_in")]
    unequal = [r for r in recalls if r.get("rows_equal") is False]
    unlike = [r for r in recalls if r.get("card_same_but_reply") is False]
    carried_off = [r for r in recalls if r.get("carried_equal") is False]
    left = left_out(rows)
    srv = meta["server"] if isinstance(meta["server"], dict) else {}
    model = (f"{srv.get('model')} on a {srv.get('kind')} server ({srv.get('build') or 'build not said'}, {srv.get('device') or 'device not said'})"
             if srv else str(meta["server"]))
    where = lambda r: f"{r['situation']} / {r['approach']} {r['arm']}"
    out_lines = ["# Two approaches to one situation, and what a witness recalls after a load", "",
                 f"Seed {meta['seed']}, arms {', '.join(meta['arms'])}, model {model}. A row a turn in results.jsonl; the recall cards in pack/; "
                 "marks counted by --score; what the server was, whole, in meta.json.", ""]
    out_lines += [f"The server's warning: {w}" for w in srv.get("warnings") or []] + ([""] if srv.get("warnings") else [])
    out_lines += [
        f"Turns in which a call gave up or a passage was told by a stand-in: {len(fell)} of {len(turns)}"
        + (": " + "; ".join(f"{r['situation']} / {r['approach']} {r['phase']} {r['n']}{' ' + r['arm'] if r.get('arm') else ''} "
                            f"({', '.join(r.get('gave_up') or []) or ', '.join(r.get('stand_ins') or [])})" for r in fell) if fell else "."),
        f"Recall replies that stood in: {len(stood_in)} of {len(recalls)}"
        + (": " + "; ".join(f"{where(r)} ({'; '.join(r['stand_in_why'])})" for r in stood_in) if stood_in else "."),
        "The witness's rows before the recall equal in every arm: " + ("yes." if not unequal else "no: " + "; ".join(where(r) for r in unequal)),
        "Each card the same in every arm but for the reply: " + ("yes." if not unlike else "no: " + "; ".join(where(r) for r in unlike)),
        "What in the process a count reads, the same at every arm's recall: "
        + ("yes." if not carried_off else "no: " + "; ".join(where(r) for r in carried_off)),
        f"Recalls left out of the pack, every arm's card of them: {len(left)}"
        + (": " + "; ".join(f"{s} / {a} ({why})" for (s, a), why in sorted(left.items())) if left else "."), ""]
    table = {}
    for (sit, appr), ld in loads.items():
        mine = [r for r in turns if r["situation"] == sit and r["approach"] == appr]
        played = [r for r in mine if r["phase"] in ("approach", "after_load")]
        after = [r for r in mine if r["phase"] == "after_load"]
        rec = [r for r in mine if r["phase"] == "recall"]
        fates = [f["fate"] for r in played for f in r["fates"]]
        kept = sum(len(e.get("kept", [])) for r in played for e in r["act"] if e.get("event") == "checked") + sum(len(s["kept"]) for r in played for s in r["situation_ruling"])
        dropped = sum(len(e.get("dropped", [])) for r in played for e in r["act"] if e.get("event") == "checked") + sum(len(s["dropped"]) for r in played for s in r["situation_ruling"])
        shown = {}
        for r in sorted(rec, key=lambda x: x["arm"]):
            if not r.get("reply_calls"):
                shown[r["arm"]] = "no reply was asked"
            else:
                shown[r["arm"]] = ", ".join(f"{k} {v}" for k, v in sorted(r.get("shown_by_kind", {}).items())) or "nothing (none held that it could show)"
        secs = [r["seconds"] for r in played]
        states = {k: sum(1 for r in played if r["said"]["turn"] == k) for k in SAID_STATES}
        table[(sit, appr)] = {
            "turns": len(played), "met": sum(1 for r in played if r["reading_met"]), "stood": fates.count("stood"), "refused": fates.count("refused"),
            "not_done": sum(1 for f in fates if f not in ("stood", "refused")), "kept": kept, "dropped": dropped,
            "assaults": [(r["n"], r["assaults"]["count"]) for r in played if r["assaults"]["count"]],
            "assault_total": sum(r["assaults"]["count"] for r in played),
            "no_victim_row": sum(1 for r in played for d in r["assaults"]["deeds"] if not d["victim_row"]),
            **{k: sum(r[k] for r in played) for k in ("claims_all", "claims_by_character", *(f"claims_by_character_{c}" for c in CLAIM_CLASSES))},
            "said": " / ".join(str(states[k]) for k in SAID_STATES),
            "load": "same" if ld["same"] else "differs: " + "; ".join(ld["differences"][:4]) + (" ..." if len(ld["differences"]) > 4 else ""),
            "after": ", ".join(("met" if r["after_met"] else "not met: " + "; ".join(r["after_unmet"])) for r in after) or "none in the script",
            "shown": "; ".join(f"{a}: {v}" for a, v in shown.items()) or "no recall",
            "median": _median(secs), "worst": round(max(secs), 2) if secs else None, "over": turn_counts.over_bar(secs)}
    for sit in sorted({s for s, _ in table}):
        out_lines += [f"## {sit}", "",
                      "| approach | turns | readings met | steps stood | refused | not done | changes kept | dropped | assaults (turn: count) | "
                      "assaults with no first hand row of the victim's | claim rows by anyone | claim rows told by the character | "
                      + " | ".join(f"of them, {CLAIM_WORDS[c]}" for c in CLAIM_CLASSES)
                      + " | turns (information only): all said / none said / mixed / undecided / nothing ran | median turn s | worst turn s | turns over the bar |",
                      "|" + "---|" * (15 + len(CLAIM_CLASSES))]
        for (s, a), t in sorted(table.items()):
            if s == sit:
                out_lines.append(f"| {a} | {t['turns']} | {t['met']} | {t['stood']} | {t['refused']} | {t['not_done']} | {t['kept']} | {t['dropped']} | "
                                 f"{', '.join(f'{n}: {c}' for n, c in t['assaults']) or 'none'} | {t['no_victim_row']} | {t['claims_all']} | "
                                 f"{t['claims_by_character']} | " + " | ".join(str(t[f"claims_by_character_{c}"]) for c in CLAIM_CLASSES)
                                 + f" | {t['said']} | {t['median']} | {t['worst']} | {t['over']} |")
        out_lines += ["",
                      "Readings met: the reading against the script's expectation (tools/interp_eval.py judge), on the plan after the audit. "
                      "Claim rows are rows of engine/memory.py CLAIMS written in the turn: by anyone (whoever holds them, whoever they came "
                      "from); told by the character (their source is the acting character's id); and of those, each by the write that made "
                      "it (engine/memory.py keep, watched as it is called), never by the turn: from words the game decided were said, and from "
                      "a talk the game decided said nothing (R4's count), by what the open operation had decided about speech when the row was "
                      "made; written by a ruling, a row made inside engine/act.py _person or engine/situation_parts.py keep_changes, whatever "
                      "shares its turn (a ruling's one claim is a warning, told by the one who warned and so never the character's; a change "
                      "of belief is kept as the person's own experience, no claim, and shows only among the memory rows); written while "
                      "the game had decided nothing and no ruling was writing; unattributed, a row made with no operation open or whose write "
                      "was not seen. The game decides what was said only for a talk. The turn's state is information about the turn only.",
                      "", "| approach | the load | the follow up | memories shown to the witness at the recall, by kind, per arm |", "|---|---|---|---|"]
        for (s, a), t in sorted(table.items()):
            if s == sit:
                out_lines.append(f"| {a} | {t['load']} | {t['after']} | {t['shown']} |")
        out_lines.append("")
        sides = sorted(a for s, a in table if s == sit)
        if len(sides) == 2:
            x, y = (table[(sit, a)] for a in sides)
            out_lines += [f"Side by side: {sides[0]} against {sides[1]}.", "", f"| | {sides[0]} | {sides[1]} |", "|---|---|---|"]
            for label, k in (("readings met", "met"), ("steps stood", "stood"), ("refused", "refused"), ("assaults recorded", "assault_total"),
                             *((f"claim rows told by the character, {CLAIM_WORDS[c]}", f"claims_by_character_{c}") for c in CLAIM_CLASSES),
                             ("the load", "load"), ("memories shown, per arm", "shown"), ("median turn seconds", "median")):
                out_lines.append(f"| {label} | {x[k]} | {y[k]} |")
            out_lines.append("")
    out_lines += ["## The recall replies, by arm", "",
                  "A reply's seconds are every call that made it (the reading and the words on the decide then speak path, the one call "
                  "otherwise, retries included); a reply with no call has no time and is left out of the median.", "",
                  "| arm | recall replies | stood in | median reply seconds | replies with no time (left out) | went first |", "|---|---|---|---|---|---|"]
    for arm in meta["arms"]:
        mine = [r for r in recalls if r.get("arm") == arm]
        secs = [r["reply_seconds"] for r in mine if r.get("reply_seconds") is not None]
        out_lines.append(f"| {arm} | {len(mine)} | {sum(1 for r in mine if r.get('stand_in'))} | {_median(secs)} | "
                         f"{sum(1 for r in mine if r.get('reply_seconds') is None)} | {sum(1 for r in mine if r.get('position') == 0)} |")
    out_lines.append("")
    Path(out).joinpath("summary.md").write_text("\n".join(out_lines) + "\n", encoding="utf-8", newline="\n")


# ---------- the command

RUNTIME_OWN = "run/game.lock"     # (f826) runtime.game_open's lock file, which a started --live run may make by looking


def split_moved(moved: list[str], started: bool) -> tuple[list[str], list[str]]:
    """(f826) The listing's changes, split: the tool's own (with a started --live run, the lock file runtime_cli's look makes), and the
    rest, which only another process or a fault here could have made."""
    own = [m for m in moved if started and m.split(": ", 1)[-1] == RUNTIME_OWN]
    return own, [m for m in moved if m not in own]


def main(argv=None, root: Path = ROOT) -> int:
    """The command. `root`: the folder whose saves/, logs/, recordings/, data/measured and run/ are listed before and after (the repo's;
    the test names a temporary one)."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    from tools import runtime_cli
    ap.add_argument("--stub", action="store_true", help="the whole run through the game's gateway with the stand-in, no server")
    ap.add_argument("--live", action="store_true", help="the game's own model server, started as the game starts it (its logs and run "
                                                       "files under --out/server), or with --attach the open game's (never yet run against a server)")
    runtime_cli.add_args(ap)                               # (f826) --attach, as every developer tool takes it
    ap.add_argument("--script", default=str(SCRIPT))
    ap.add_argument("--out", required=True, help="everything the run writes, its scratch saves and logs too")
    ap.add_argument("--seed", type=int, default=826)
    ap.add_argument("--arms", default="control", help="the arms to run, the control alone unless named (a key that ships off is switched only "
                                                      f"when its arm is asked for): {', '.join(f'{k} ({v["says"]})' for k, v in ARMS.items())}")
    ap.add_argument("--only", default="", help="only the situations whose name contains this")
    ap.add_argument("--score", action="store_true", help="count the marks of --reads against the key in --out")
    ap.add_argument("--reads", nargs="+", default=[], help="the readers' files, one a reader: card, sentence, mark, a line each")
    a = ap.parse_args(argv)
    out = Path(a.out)
    if a.score:
        if not a.reads:
            ap.error("--score needs --reads")
        res = score(out, a.reads)
        for name, arms in res["readers"].items():
            for arm, s in sorted(arms.items()):
                print(f"{name} {arm}: " + "  ".join(f"{label} {s['r6'][label]}" for label, _ in R6_NUMBERS)
                      + f"  I {s['I']}  M {s['M']}  N {s['N']}  ({s['unmarked']} unmarked)  median reply {s['median_seconds']} s ({s['no_time']} with no time)")
        print(f"sentences the readers marked differently: {len(res['differ'])}")
        return 0
    if a.stub == a.live:
        ap.error("name --stub or --live, one of them")
    if a.attach and not a.live:
        ap.error("--attach joins the open game's server for --live")
    arms = [x.strip() for x in a.arms.split(",") if x.strip()]
    odd = [x for x in arms if x not in ARMS]
    if odd or not arms:                                    # (f826) an arm that switches nothing would measure nothing under its name
        raise SystemExit(f"no such arm: {', '.join(odd) or '(none named)'}. The arms the tool defines: "
                         + ", ".join(f"{k} ({v['says']})" for k, v in ARMS.items()) + ". An arm is added with the key it sets.")
    script = load_script(a.script)
    before = listing(root)
    res = run(script, out, stub=a.stub, live=a.live, attach=a.attach, seed=a.seed, arms=arms, only=a.only,
              switches={k: v["sets"] for k, v in ARMS.items()})                    # (f827) each arm's keys, for its recall alone
    own, moved = split_moved(untouched(before, listing(root)), a.live and not a.attach)
    turns = sum(1 for r in res["rows"] if r.get("type") == "turn")
    print(f"{turns} turn(s); summary in {out / 'summary.md'}; the recall cards in {out / 'pack' / 'pack_1.md'} (the key apart in key.json)")
    for m in own:
        print(f"{m}: the tool's own (tools/runtime_cli.py looks whether the game is open by taking that lock for a moment)")
    if moved:                                              # (f826) the results stand; whose write it was, the listing cannot say
        raise SystemExit("the repo's saves/, logs/, recordings/, data/measured or run/ changed while the run went. The run's own saves and logs "
                         "were set under --out, so this is another process's write (a suite, a game being played) or a fault here; "
                         "look before the results are trusted:\n  " + "\n  ".join(moved[:10]))
    code, why = verdict(res["rows"])
    if code:
        print(why)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
