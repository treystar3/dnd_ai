"""(f819) The hour's runner: a script of typed lines played through the real turn, in segments, each from its own start, for the measures of
docs/design/42 ("The hour's test", "How the AI runs are set up"). Pillar 2 (a line the game fails to act on is a bug, counted: the misreads by kind).

    python tools/hour_run.py SCRIPT --out DIR [--kept DIR] [--pairs N] [--only a,b] [--keep] [--live]
    python tools/hour_run.py SCRIPT --check [--no-saves-check]        read the script, say what is wrong with it, play nothing

Not a second turn driver: the lines are typed by tools/nightrun.py's Run (the console, the turn rows, the times) and its scripted player
(tools/nightbot.py Scripted), the turn is WorldScene.run(), a line's reading is judged by tools/interp_eval.py's own judge (the corpus's
`expect`), a state is hashed by storage/statehash.py. On the stand-in model unless --live (the real model, the game's own server, as the
night run starts it). (f830) On the stand-in the command line answers each scripted line with that line's own expected reading (follow_script), so the
run walks and fights as scripted; its records say reading_from "script" and its summary and report say misreads are not counted: it measures nothing about the reader.

A script (YAML; every file and key is checked when it is read, in words):
    name, seed (the stand-in's and a save start's seed, default 719)
    switches:  name: {where: "engine.combat:RULES", key: move_names_zone, off: false, on: true}     a data key, flipped in memory for an arm
    segments:  - id, start, lines, keep (a name: this segment's end state is kept as a save), pair (a switch's name)
      start    {seed: 719, cls: warrior, tutorial: true}      a level 1 start, Maren's tutorial played (tutorial: false leaves her out)
               {save: after_fields}                           a kept save (<kept>/<name>.db), copied to a scratch of the arm's own
               facts: {place, level, party, fight, round}     the state it must begin from; hash: a 64 hex state hash, or kept (the save's own)
      lines    - say (as typed), expect (the corpus's grammar: handled_by, kinds, first, steps, moves, most, not_by, repairs),
                 who (a character id; the acting character if none), after (facts that must hold after the line: place, level, party,
                 fight, round, present), answers (what the line answers if it brings up a question, in order: a question with no answer
                 here, or an answer left unused, is a route break; the game asks by leaving a question open that the next line answers, so the
                 runner types each answer as that next line), written (true: not a line a player typed), source (where it was typed)

A run is thrown out, and said to be, when it did not begin from the expected state (the facts, or the state hash; a start that checks
nothing is refused when the script is read) or its save was never kept, or left the route (after a line, a fact that does not hold, a
question nobody answered), or stopped with lines unplayed (the time limit, the model failing), or the line is for a character the scene is
not acting as: the lines after the break are not played or counted. A pair is one segment played with its switch off and then on (off, on, off, on); a pair with an arm thrown out is rejected and its
lines are in no count; so is a pair whose two arms began from different states. A kept save is kept once, from the control arm of the first
pair that stands, never over another, and --keep needs a folder named with --kept. Each arm has saves and logs of its own under --out, and an output folder inside the repository's saves/, logs/ or
data/measured is refused. The record of an arm is <out>/<segment>/<arm>/record.jsonl (rows: run, line, end), and --out/summary.json holds
the counts by kind (the misreads), the pairs and where each rejected one left the route. The first-result stamp (row 3e) is read from the turn's
row tools/nightrun.py's close_turn fills through turnlog.result_fields: each line's record row and each answer's row carry FIRST_RESULT and
FIRST_RESULT_BY (None for both when the turn showed no result before its prose), and the summary and the report give it by arm, over what was
seen apart from the same with a pane handed to the runner counted as drawn, and the turns that failed apart from those with no result.
Each row carries `sent_back` (tools/turn_counts.py: what the turn's checks sent back, as the code recorded it); an answer typed to a question is
a turn too and has a row of its own (`answer`). The summary holds the turns' seconds by shape and by segment, per arm, with the turns over the
bar beside the median and 90th percentile, and the send-backs by check and ending; the judge's sheet is tools/judge_sheet.py (row 3c)."""
from __future__ import annotations

import argparse
import contextlib
import copy
import datetime
import importlib
import json
import os
import random
import re
import shutil
import sqlite3
import sys
import typing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import yaml

import nightrun                                         # sets the working directory; the run's console, rows and times are its own
import turn_counts                                      # (f820) the send-backs and the turns over the bar, counted for this runner and the night run alike

KEPT = ROOT / "data" / "replay" / "hour_saves"          # a kept save: <name>.db (an sqlite backup, as data/replay keeps a start) and <name>.json
PLAIN = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_-]*$")
NOT_READ = ("orders", "refused", "harmed")             # a fight case's judgments of what the bench staged: no played turn leaves them to read
from engine.turnlog import FIRST_RESULT, FIRST_RESULT_BY, PANE_HANDED   # (f821) row 3e's stamp, by turnlog's own names, as nightrun's row holds it
SEGMENT_HOURS = 1.0                                     # (f819) an arm's wall-clock limit (Run's hours): a segment is minutes of play (a turn is 7 to 13 s on the owner's card), so an hour is a stuck run, said as one
UNSPOKEN = ("summary", "speech")
OWNER = ("saves", "logs", "data/measured")             # the owner's own folders in the repository: a run writes to none of them


class ScriptError(ValueError):
    """The script has problems; the message lists each in words."""


class Refused(RuntimeError):
    """An output, saves or kept folder the runner will not write to."""


def refuses(path) -> str:
    """Why a folder may not be written to (inside the repository's saves/, logs/ or data/measured: the owner's), or ''."""
    p = Path(path).resolve()
    for sub in OWNER:
        base = (ROOT / sub).resolve()
        if p == base or base in p.parents:
            return f"{p} is inside the repository's {sub}/, which a run never writes to: name a folder outside it"
    return ""


# ------------------------------------------------------------------ the facts a state is held to
def _party(ws, who) -> list[str]:
    p = ws.player_of(who)
    names = [str(m.get("name", "")) for m in p.party] + [str(getattr(c, "name", "")) for c in getattr(p.character, "companions", []) or []]
    return sorted(n for n in names if n)


def _present(ws, who) -> list[str]:
    seen = set()
    for n in getattr(ws, "present", []) or []:
        seen.add(str(n.id).lower())
        seen.add(str(getattr(n, "name", "") or n.id).lower())
    return sorted(seen)


# name -> (what it is read from, how it is compared, the type of its value in a script)
FACTS = {
    "place": ("is", str), "level": ("is", int), "party": ("list", list), "fight": ("is", bool), "round": ("is", int), "present": ("has", list),
}
AT_START = ("place", "level", "party", "fight", "round")      # who is present is read when the scene has opened: after a line only


def facts_now(ws, store, who: str) -> dict:
    """(f819) The facts the script names, as the scene stands for the character `who`: a fight is the scene's, or the save's own row before
    the scene has opened (a start in a fight)."""
    p = ws.player_of(who)
    fight = getattr(ws, "combat", None)
    row = None
    if fight is None and store is not None:
        try:
            row = store.load_combat()
        except Exception:
            row = None
    return {"place": p.location, "level": int(p.character.level), "party": _party(ws, who), "fight": bool(fight or row),
            "round": int(fight.fight.round) if fight else int((row or {}).get("round") or 0) if isinstance(row, dict) else 0,
            "present": _present(ws, who)}


def holds(name: str, want, got) -> bool:
    """Whether the fact `name` as the script wants it is the fact as found: a list of people is the same people, who is present has them
    all (by name or id), the rest are equal."""
    mode = FACTS[name][0]
    low = lambda xs: sorted(str(x).lower() for x in (xs if isinstance(xs, (list, tuple, set)) else [xs]))
    if mode == "has":
        return set(low(want)) <= set(low(got))
    if mode == "list":
        return low(want) == low(got)
    return str(want).lower() == str(got).lower()


def fact_problem(name, value, where: str, start: bool = False) -> str:
    if name not in FACTS:
        return f"{where}: the fact {name!r} is not one the runner reads ({', '.join(FACTS)})"
    if start and name not in AT_START:
        return f"{where}: the fact {name!r} is read after a line, not at a start (a start's: {', '.join(AT_START)})"
    kind = FACTS[name][1]
    ok = (isinstance(value, bool) if kind is bool else isinstance(value, int) and not isinstance(value, bool) if kind is int
          else isinstance(value, str) and bool(value.strip()) if kind is str else isinstance(value, list) and all(isinstance(x, str) for x in value))
    return "" if ok else f"{where}: the fact {name!r} is a {kind.__name__}, not {value!r}"


# ------------------------------------------------------------------ a data key flipped in memory, for an arm
def holder_of(sw: dict) -> dict:
    """The dict the game holds a data file's rules in, as the switch names it (module:attribute)."""
    mod, _, attr = str(sw["where"]).partition(":")
    return getattr(importlib.import_module(mod), attr)


def _walk(holder: dict, key: str):
    """(the dict that holds the key's last part, the last part): KeyError when the key is not in the data."""
    *path, last = str(key).split(".")
    node = holder
    for part in path:
        node = node[part]
    if not isinstance(node, dict) or last not in node:
        raise KeyError(key)
    return node, last


def reads_of(sw: dict):
    """The game's own accessor for a switch's key (reads: "module:function"), the one thing that says what the game now holds."""
    mod, _, fn = str(sw["reads"]).partition(":")
    return getattr(importlib.import_module(mod), fn)


def problems_of_switch(name: str, sw) -> list[str]:
    if not isinstance(sw, dict):
        return [f"switch {name!r}: a mapping with where, key, off and on"]
    out = [f"switch {name!r}: unknown key {k!r}" for k in sw if k not in ("where", "key", "off", "on", "reads", "note")]
    if sw.get("reads"):
        try:
            if not callable(reads_of(sw)):
                raise TypeError("not callable")
        except Exception as e:
            out.append(f"switch {name!r}: reads {sw['reads']!r} is no function the game has ({type(e).__name__}: {e})")
    if not all(k in sw for k in ("where", "key", "off", "on")):
        return out + [f"switch {name!r}: where, key, off and on are all needed"]
    try:
        holder = holder_of(sw)
        parent, last = _walk(holder, sw["key"])
    except KeyError:
        return out + [f"switch {name!r}: unknown switch key {sw['key']!r}: not in {sw['where']} (the data the game holds)"]
    except Exception as e:
        return out + [f"switch {name!r}: {sw['where']} cannot be read ({type(e).__name__}: {e})"]
    now = parent[last]
    if sw["off"] == sw["on"] or not (type(sw["off"]) is type(sw["on"]) is type(now)):
        out.append(f"switch {name!r}: off and on are two values of the key's own kind ({type(now).__name__}), not {sw['off']!r} and {sw['on']!r}")
    return out


@contextlib.contextmanager
def flipped(sw: dict, value):
    """(f819) The switch's data key set to `value` in memory for the block (no file is written), and put back as it was, whatever the block did."""
    parent, last = _walk(holder_of(sw), sw["key"])
    was = parent[last]
    parent[last] = value
    try:
        yield
    finally:
        parent[last] = was


# ------------------------------------------------------------------ the script, read
EXPECT = {"handled_by": str, "kinds": list, "first": dict, "steps": list, "moves": list, "most": int, "not_by": list, "repairs": list}
START = {"seed": ("seed", "cls", "tutorial", "level", "facts", "hash"), "save": ("save", "facts", "hash")}
SEGMENT_KEYS = ("id", "start", "lines", "keep", "pair", "note")
LINE_KEYS = ("say", "who", "expect", "after", "answers", "written", "source", "note")


def known_names() -> tuple[set, set, set]:
    """(f819) The kinds a reading may have and the names a line may be taken by, from the code's own lists: the actions' kinds, the fight
    reader's kinds, the intercepts of the scene (and the two readers)."""
    from engine import actions
    from llm.contracts import CombatIntent
    from scenes.world import WorldScene
    kinds = set(actions.KINDS) | set(typing.get_args(CombatIntent.model_fields["kind"].annotation))
    return kinds, {"interpret", "fight"} | {i.name for i in WorldScene.INTERCEPT_TABLE}, {i.name for i in WorldScene.INTERCEPT_TABLE} | {r.name for r in WorldScene.REPAIR_TABLE}


def _expect_problems(expect, where: str) -> list[str]:
    if not isinstance(expect, dict) or not expect:
        return [f"{where}: no expected reading (what the line should be read as, in the corpus's expect grammar)"]
    out = []
    kinds, handlers, rules = known_names()
    named = list(expect.get("kinds") or []) if isinstance(expect.get("kinds"), list) else []
    named += [s.get("kind") for s in (expect.get("steps") or []) if isinstance(s, dict) and s.get("kind")] if isinstance(expect.get("steps"), list) else []
    named += [expect["first"]["kind"]] if isinstance(expect.get("first"), dict) and expect["first"].get("kind") else []
    out += [f"{where}: expect names the kind {k!r}, which the game has no action or fight reading for" for k in dict.fromkeys(named) if k not in kinds]
    for key in ("not_by", "repairs"):
        out += [f"{where}: expect.{key} names {n!r}, which is no intercept or plan repair of the scene" for n in (expect.get(key) or []) if isinstance(expect.get(key), list) and n not in rules]
    by = expect.get("handled_by")
    if isinstance(by, str) and by not in handlers and not by.startswith("answer:"):
        out.append(f"{where}: expect.handled_by {by!r} is no intercept of the scene (interpret, fight, or one of: {', '.join(sorted(handlers - {'interpret', 'fight'}))})")
    for k, v in expect.items():
        if k in NOT_READ:
            out.append(f"{where}: expect.{k} cannot be read from a played turn (a fight case's bench stages it); leave it out")
        elif k not in EXPECT:
            out.append(f"{where}: expect.{k} is not in the corpus's grammar ({', '.join(EXPECT)})")
        elif not isinstance(v, EXPECT[k]) or isinstance(v, bool):
            out.append(f"{where}: expect.{k} is a {EXPECT[k].__name__}")
    return out


def _plain_keys(raw):
    """YAML 1.1 reads a bare `off:` and `on:` as the booleans: a switch written so has its two values under their own names."""
    raw = copy.deepcopy(raw)
    if isinstance(raw, dict) and isinstance(raw.get("switches"), dict):
        for sw in raw["switches"].values():
            if isinstance(sw, dict):
                if False in sw and "off" not in sw:
                    sw["off"] = sw.pop(False)
                if True in sw and "on" not in sw:
                    sw["on"] = sw.pop(True)
    return raw


def script_problems(raw, kept: Path = KEPT, check_saves: bool = True, only=None) -> list[str]:
    """Everything wrong with a script, in words, none missed for another's sake. A save the script's own earlier segment keeps exists.
    (f830) `only` names the segments to run: those alone are read, a save another segment needs is not asked for, and a name the script
    does not have is a problem."""
    raw = _plain_keys(raw)
    if not isinstance(raw, dict):
        return ["a script is a mapping with segments"]
    out = [f"unknown key {k!r} at the top (name, note, seed, switches, segments)" for k in raw if k not in ("name", "note", "seed", "switches", "segments")]
    if "seed" in raw and (not isinstance(raw["seed"], int) or isinstance(raw["seed"], bool)):
        out.append("seed is a whole number")
    switches = raw.get("switches") or {}
    if not isinstance(switches, dict):
        return out + ["switches is a mapping of names to switches"]
    for name, sw in switches.items():
        out += problems_of_switch(name, sw)
    segs = raw.get("segments")
    if not isinstance(segs, list) or not segs:
        return out + ["no segments: a script is a list of segments, each with a start and lines"]
    if only:
        have = [s.get("id") for s in segs if isinstance(s, dict)]
        out += [f"--only names the segment {n!r}, which the script does not have (it has: {', '.join(str(h) for h in have)})" for n in only if n not in have]
        segs = [s for s in segs if isinstance(s, dict) and s.get("id") in only]
        if not segs:
            return out
    ids, keeps, made = set(), {}, set()
    import simlib
    for k, seg in enumerate(segs, 1):
        sid = seg.get("id") if isinstance(seg, dict) else None
        here = f"segment {sid!r}" if sid else f"segment #{k}"
        if not isinstance(seg, dict):
            out.append(f"{here}: a mapping with id, start and lines")
            continue
        out += [f"{here}: unknown key {x!r}" for x in seg if x not in SEGMENT_KEYS]
        if not isinstance(sid, str) or not PLAIN.match(sid):
            out.append(f"{here}: an id of letters, digits, _ and - is needed")
        elif sid in ids:
            out.append(f"{here} is named twice")
        ids.add(str(sid))
        st = seg.get("start")
        if not isinstance(st, dict):
            out.append(f"{here}: a start is a mapping (a seed, or a save)")
            st = {}
        has_seed, has_save = "seed" in st, "save" in st
        if not has_seed and not has_save:
            out.append(f"{here} has neither a seed start nor a save: it cannot begin")
        elif has_seed and has_save:
            out.append(f"{here} has both a seed and a save: one start only")
        else:
            kind = "seed" if has_seed else "save"
            out += [f"{here}: start has no key {x!r} ({', '.join(START[kind])})" for x in st if x not in START[kind]]
            if has_seed:
                if not isinstance(st["seed"], int) or isinstance(st["seed"], bool):
                    out.append(f"{here}: the seed is a whole number")
                if st.get("cls", "warrior") not in simlib.CLASSES:
                    out.append(f"{here}: cls {st.get('cls')!r} is not a class ({', '.join(simlib.CLASSES)})")
                if st.get("level", 1) != 1:
                    out.append(f"{here}: a seed start is a level 1 start, not level {st.get('level')!r} (a later level starts from a kept save)")
                if "tutorial" in st and not isinstance(st["tutorial"], bool):
                    out.append(f"{here}: tutorial is true or false")
                if not (st.get("facts") or st.get("hash")):
                    out.append(f"{here}: a seed start checks nothing: name the facts it begins from (place, level, party) or a state hash")
            else:
                name = st["save"]
                if not isinstance(name, str) or not PLAIN.match(name):
                    out.append(f"{here}: the save is a plain name")
                elif check_saves and name not in made and not (Path(kept) / f"{name}.db").is_file():
                    out.append(f"{here}: its save {name!r} does not exist ({Path(kept) / (name + '.db')} is not there, and no earlier segment keeps it)")
                elif check_saves and name not in made and st.get("hash") in (None, "", "kept") and not (Path(kept) / f"{name}.json").is_file():
                    out.append(f"{here}: nothing says what state {name!r} should be in: {name}.json (the state it was kept in) is not beside the save, and the script gives no hash")
        for f, v in (st.get("facts") or {}).items() if isinstance(st.get("facts") or {}, dict) else []:
            msg = fact_problem(f, v, f"{here}: start facts", start=True)
            if msg:
                out.append(msg)
        h = st.get("hash")
        if h is not None and not (h == "kept" or (isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h))):
            out.append(f"{here}: hash is a 64 hex state hash, or kept")
        keep = seg.get("keep")
        if keep:
            if not isinstance(keep, str) or not PLAIN.match(keep):
                out.append(f"{here}: keep is a plain name")
            elif keep in keeps:
                out.append(f"{here}: keep {keep!r} is made twice (also by segment {keeps[keep]!r})")
            elif keep == st.get("save"):
                out.append(f"{here}: keeps the save it starts from")
            else:
                keeps[keep] = sid
        pair = seg.get("pair")
        if pair is not None and pair not in switches:
            out.append(f"{here}: pair {pair!r} is a switch the script does not name (it names {', '.join(switches) or 'nothing'})")
        lines = seg.get("lines")
        if not isinstance(lines, list) or not lines:
            out.append(f"{here}: no lines")
            lines = []
        for n, line in enumerate(lines, 1):
            at = f"{here}, line {n}"
            if not isinstance(line, dict):
                out.append(f"{at}: a mapping with say and expect")
                continue
            out += [f"{at}: unknown key {x!r} ({', '.join(LINE_KEYS)})" for x in line if x not in LINE_KEYS]
            if not isinstance(line.get("say"), str) or not line["say"].strip():
                out.append(f"{at} says nothing")
            out += _expect_problems(line.get("expect"), at)
            if "who" in line and (not isinstance(line["who"], str) or not line["who"].strip()):
                out.append(f"{at}: who is a character id")
            if not isinstance(line.get("after") or {}, dict):
                out.append(f"{at}: after is a mapping of facts")
            else:
                out += [m for m in (fact_problem(f, v, f"{at}: after") for f, v in (line.get("after") or {}).items()) if m]
            if "answers" in line and not (isinstance(line["answers"], list) and line["answers"] and all(isinstance(a, str) and a.strip() for a in line["answers"])):
                out.append(f"{at}: answers is a list of what the line answers, in order, each a word")
            if "written" in line and not isinstance(line["written"], bool):
                out.append(f"{at}: written is true or false")
        if keep and isinstance(keep, str):
            made.add(keep)
    return out


def normalized(raw, kept: Path = KEPT, check_saves: bool = True, only=None) -> dict:
    """The script as the runner plays it, or ScriptError with every problem. (f830) With `only`, the named segments alone."""
    found = script_problems(raw, kept, check_saves, only)
    if found:
        raise ScriptError(f"{len(found)} problem(s) in the script:\n" + "\n".join(f"  - {p}" for p in found))
    out = _plain_keys(raw)
    out.setdefault("seed", 719)
    out["switches"] = out.get("switches") or {}
    if only:
        out["segments"] = [s for s in out["segments"] if s["id"] in only]
    for seg in out["segments"]:
        seg["keep"] = seg.get("keep") or ""
    return out


def load_script(path, kept: Path = KEPT, check_saves: bool = True, only=None) -> dict:
    path = Path(path)
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as e:
        raise ScriptError(f"{path.name}: cannot be read ({e})") from None
    try:
        return normalized(raw, kept, check_saves, only)
    except ScriptError as e:
        raise ScriptError(f"{path.name}: {e}") from None


# ------------------------------------------------------------------ the stand-in that follows the script (f830)
class Unanswerable(ValueError):
    """An expected reading the stand-in cannot turn into an answer without guessing a field the script leaves open."""


def model_read(expect: dict) -> bool:
    """Whether a line is read by the model (or the fight's reader) at all: an intercept takes the others before any reader is asked."""
    return expect.get("handled_by") in (None, "interpret", "fight")


def _why(e) -> str:
    err = e.errors()[0]
    return f"{'.'.join(str(x) for x in err['loc']) or 'reading'}: {err['msg']}"


def _strict(cls):
    """A copy of the reader's own contract that refuses a field it has not: made at check time, from the class the reader uses, so the stand-in cannot
    invent what the real contract would drop."""
    from pydantic import ConfigDict
    return type("Strict" + cls.__name__, (cls,), {"model_config": ConfigDict(extra="forbid")})


def stand_in_reading(expect: dict):
    """(f830) The answer the stand-in gives a line whose expected reading is `expect` (the corpus's grammar): (the reading, what it could not give).
    The reading is a list of steps for the interpreter, or one intent for the fight's reader: what the expect states and no more. A fight move's zone is
    the contract's only with the zone key on (combat.yaml move_names_zone: llm/contracts.py fight_intent_contract); with it off the reader has no zone to
    return, so the reading is given without it and the zone is named as not given. Unanswerable when the expect states no reading, or the reader's own
    contract, extra fields refused, refuses what it states. A target the scene does not hold is the game's to refuse, not the contract's."""
    from pydantic import ValidationError
    from engine import combat
    from llm.contracts import ActionIntent, CombatIntent, fight_intent_contract
    kinds = list(expect.get("kinds") or [])
    if expect.get("handled_by") == "fight":
        step, dropped = dict(expect.get("first") or {}), {}
        step.setdefault("kind", kinds[0] if kinds else "")
        if not step["kind"]:
            raise Unanswerable("the expected reading names no kind")
        if step.get("zone"):
            if combat.move_names_zone():
                contract = fight_intent_contract([step["zone"]])
            else:
                dropped["zone"] = step.pop("zone")
                contract = CombatIntent
        else:
            contract = CombatIntent
        try:
            _strict(contract)(**step)
        except ValidationError as e:
            raise Unanswerable(f"the fight reader's contract refuses it ({_why(e)})") from None
        return step, dropped
    given = [{k: v for k, v in dict(s).items() if not str(k).endswith("!")} for s in expect.get("steps") or []]
    if not (kinds or given):
        raise Unanswerable("the expected reading names no kind")
    moves, steps = list(expect.get("moves") or []), []
    for i in range(max(len(kinds), len(given))):
        s = given[i] if i < len(given) else {}
        if i == 0:
            s = {**{k: v for k, v in (expect.get("first") or {}).items() if not str(k).endswith("!")}, **s}
        if not s.get("kind") and i < len(kinds):
            s["kind"] = kinds[i]
        if not s.get("kind"):
            raise Unanswerable(f"step {i + 1} names no kind")
        if s["kind"] == "move" and not s.get("destination") and moves:
            s["destination"] = moves.pop(0)
        try:
            _strict(ActionIntent)(**s)
        except ValidationError as e:
            raise Unanswerable(f"the interpreter's contract refuses step {i + 1} ({_why(e)})") from None
        steps.append(s)
    return steps, {}


def reading_source(by: str, scripted: bool, stand_in: bool, given: bool = True) -> str:
    """(f830) Where a line's reading came from, by what took the line (the turn's own handled_by): a reader (interpret, the fight's) read it, and the
    reading is the script's on a stand-in that follows it, the stand-in's own on one that does not, the model's on a live run; an intercept or an
    answer took it and no reader was asked; no row, no source. The names are the scene's own (known_names). `given`: the script gave the reader that
    reading; where it did not (a line scripted as an intercept's that the reader read), the reading is the stand-in's own."""
    readers = ("interpret", "fight")
    if by in readers:
        return "script" if scripted and given else ("stand-in" if stand_in else "model")
    if str(by).startswith("answer:"):
        return "answer"
    return "intercept" if by in known_names()[1] else "none"


def follow_script(stub):
    """(f830) The stand-in the tests already pass in (simlib.Stub), set to answer each scripted line with that line's own expected reading: the
    runner sets `reading` or `fight_reading` as each line is typed. A line with none (an answer, an intercept's) gets what the stand-in answers
    by itself. A run so read measures nothing about the reader, and says so."""
    stub.follows_script, stub.reading, stub.fight_reading = True, None, None
    stub.a_ActionPlan = lambda u, k: {"actions": stub.reading or stub.plan or [{"kind": "look"}]}
    own = stub.a_CombatIntent
    stub.a_CombatIntent = lambda u, k: dict(stub.fight_reading) if stub.fight_reading else own(u, k)
    return stub


def unanswerable(seg: dict) -> dict | None:
    """The first scripted line the stand-in cannot answer from its expect, as a thrown-out run, or None."""
    for n, line in enumerate(seg["lines"], 1):
        if model_read(line["expect"]):
            try:
                stand_in_reading(line["expect"])
            except Unanswerable as e:
                return thrown("unanswerable", seg["id"], n, line["say"], {"expect": line["expect"]}, {}, f"segment {seg['id']!r} line {n} ({line['say']!r}) cannot be answered by the stand-in from its expect: {e}")
    return None


def scripted_counts(counts: dict) -> dict:
    """The counts of a run whose readings were the script's own: the lines and their kinds, with no right or misread to be read as none."""
    return {**{k: v for k, v in counts.items() if k not in ("right", "misread", "by_kind")},
            "by_kind": {k: {f: n for f, n in row.items() if f not in ("right", "misread")} for k, row in counts["by_kind"].items()}}


# ------------------------------------------------------------------ one line's reading, from the turn's own row
def _trim(step: dict) -> dict:
    return {k: v for k, v in dict(step).items() if v not in ("", None, [], False) and k not in UNSPOKEN}


def reading_of(row: dict | None, replies: list) -> dict:
    """What a typed line was read as, in the terms the corpus's expect is judged in (tools/interp_eval.py judge): a line the model read is
    the plan that ran (the turn's `final`); a line an intercept took is the intercept; a fight's line leaves no reading in its row, so it is
    the intent the fight's reader returned, validated (`replies`: those of the line, the last one standing: what tools/interp_eval.py judges)."""
    by = (row or {}).get("handled_by", "nothing")
    steps, repairs = [], []
    if by == "combat":
        by = "fight"
        mine = [r for t, r in replies if t == "CombatIntent"]
        steps = [_trim(mine[-1])] if mine else []
    elif by == "interpret":
        steps = [dict(s) for s in row.get("final") or []]
        repairs = [r.get("rule", "?") for r in row.get("repairs") or []]
    return {"handled_by": by, "kinds": [s.get("kind", "") for s in steps], "first": steps[0] if steps else {}, "steps": steps,
            "moves": [s.get("destination", "") for s in steps if s.get("kind") == "move"], "repairs": repairs}


def kind_of(expect: dict) -> str:
    """The kind a line is counted under: the corpus's own (tools/interp_eval.py group_of)."""
    import interp_eval
    return interp_eval.group_of({"expect": expect, "scene": {"fight": True} if expect.get("handled_by") == "fight" else {}})


OUTCOMES = ("right", "misread", "no_reading", "no_row")       # a line is one of these: no_reading (the model failed) and no_row (the turn left no row to read) are no misread


def blank() -> dict:
    return {"of": 0, **{k: 0 for k in OUTCOMES}}


def new_counts() -> dict:
    return {"lines": 0, **{k: 0 for k in OUTCOMES}, "by_kind": {}}


def tally(counts: dict, kind: str, outcome: str) -> None:
    row = counts["by_kind"].setdefault(kind, blank())
    row["of"] += 1
    counts["lines"] += 1
    row[outcome] = row.get(outcome, 0) + 1
    counts[outcome] = counts.get(outcome, 0) + 1


def merge(into: dict, by_kind: dict) -> None:
    for kind, r in by_kind.items():
        row = into.setdefault(kind, {"of": 0} if "right" not in r else blank())
        for k, n in r.items():
            row[k] = row.get(k, 0) + n


# ------------------------------------------------------------------ what an arm needs
@contextlib.contextmanager
def arm_world(arm: Path):
    """An arm's own saves and logs under `arm`, in this process: the saves folder (storage.campaign.SAVES_DIR and MERAVIA_SAVES), every log
    path (tools/nightrun.py own_logs), MERAVIA_LOGS, and a console channel of its own; all put back after."""
    from storage import campaign
    from ui import console

    class Quiet(console.Channel):
        def write(self, text, end="\n"):
            pass

        def emit(self, args, sep, end, flush):
            pass

    saves_dir, logs = arm / "arm_saves", arm / "arm_logs"
    saves_dir.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    was_env = {k: os.environ.get(k) for k in ("MERAVIA_SAVES", "MERAVIA_LOGS")}
    was_dir = campaign.SAVES_DIR
    os.environ["MERAVIA_SAVES"], os.environ["MERAVIA_LOGS"] = str(saves_dir), str(logs)
    campaign.SAVES_DIR = saves_dir
    undo = nightrun.own_logs(logs)
    try:
        with console.use(Quiet()):
            yield saves_dir, logs
    finally:
        undo()
        campaign.SAVES_DIR = was_dir
        for k, v in was_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class Replies:
    """(f819) The fight reader's validated intents of the line being played (see fight_readings)."""

    def __init__(self):
        self.items: list = []


@contextlib.contextmanager
def fight_readings(replies: Replies):
    """(f819) What the fight's reader returns is kept for the line, as tools/interp_eval.py wraps sc.interpret: the validated intent, the same
    object in both tools. The class's method is put back after."""
    from scenes import combat_scene
    cls = combat_scene.CombatScene
    was = cls.interpret

    def interpret(self, text):
        out = was(self, text)
        replies.items.append(("CombatIntent", out.model_dump(exclude_defaults=True)))
        return out
    cls.interpret = interpret
    try:
        yield
    finally:
        cls.interpret = was


class Record:
    """One arm's record, a row at a time (JSON lines), so a run that is stopped leaves what it had."""

    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.f = path.open("w", encoding="utf-8", newline="\n")

    def row(self, row: dict) -> None:
        self.f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        self.f.flush()

    def close(self) -> None:
        self.f.close()


def said(fact_dict: dict) -> str:
    return ", ".join(f"{k}={v!r}" if k != "hash" else f"{k}={str(v)[:12]}..." for k, v in fact_dict.items())


def thrown(why: str, seg: str, line: int, typed: str, expected: dict, found: dict, says: str) -> dict:
    return {"why": why, "segment": seg, "line": line, "typed": typed, "expected": expected, "found": found, "says": says}


from nightbot import Scripted


class Typist(Scripted):
    """The scripted player of tools/nightbot.py, typing a segment's lines; and, when a line has left a question open (the world asks, and the
    next line typed answers: scenes/world.py ask_next), the answer its `answers` carries, as that next line."""

    def __init__(self, seg_id: str, *a, **k):
        super().__init__(*a, **k)
        self.seg, self.sent, self.typed = seg_id, 0, None
        self.dropped: dict[int, dict] = {}                                    # (f830) what the stand-in could not give a line (a zone with the key off), by line
        self.answers: list[str] = []
        self.answering = False
        self.meta = {}

    def decide(self):
        follows = getattr(self.stub, "follows_script", False)
        if self.answers:                                                      # the answer is a line the game reads as any other
            self.answering = True
            if follows:
                self.stub.reading = self.stub.fight_reading = None            # (f830) an answer is read as the stand-in reads one by itself
            self.meta = {"segment": self.seg, "line": self.sent, "answer": True, "who": self.typed.get("who") or self.ws.acting}
            return self.answers.pop(0), "answer"
        self.answering = False
        line = self.lines.pop(0)
        self.typed, self.sent = line, self.sent + 1
        self.answers = list(line.get("answers") or [])
        self.meta = {"segment": self.seg, "line": self.sent, "who": line.get("who") or self.ws.acting}
        if follows:                                                           # (f830) the stand-in answers with this line's own expected reading
            expect = line["expect"]
            reading, self.dropped[self.sent] = stand_in_reading(expect) if model_read(expect) else (None, {})
            self.stub.reading, self.stub.fight_reading = (reading, None) if expect.get("handled_by") != "fight" else (None, reading)
        return str(line["say"]), "line"


class Arm:
    """One segment's play, line by line: after each line (and the answers it asked for), what it was read as against what it should be, and
    whether the route held. A question a line leaves open with no answer in the script, or an answer no question used, is a route break."""

    def __init__(self, seg, ws, store, run, bot, replies, rec, turn_log: Path):
        self.seg, self.ws, self.store, self.run, self.bot, self.replies, self.rec = seg, ws, store, run, bot, replies, rec
        self.turn_log, self.seen_rows, self.judged = turn_log, 0, 0
        self.out: dict | None = None
        self.counts = new_counts()
        self.turns: list[dict] = []                        # (f820) each line's seconds and what its turn sent back, for the time and the send-back tables
        self.who = ws.acting
        self.scripted = bool(getattr(bot.stub, "follows_script", False))        # (f830) the stand-in answered with the script's own readings
        self.differs: list[dict] = []                      # (f830) lines the game took or changed otherwise than the script said
        self.not_given: list[dict] = []                    # (f830) what the stand-in could not give a line, said plainly, never counted as the game's doing
        self.cur: dict | None = None                       # the line just typed: its turn's row, the turn log's rows, the questions it asked and their answers

    def log_rows(self) -> list[dict]:
        if not self.turn_log.exists():
            return []
        rows = [json.loads(l) for l in self.turn_log.read_text(encoding="utf-8").splitlines() if l.strip()]
        new, self.seen_rows = rows[self.seen_rows:], len(rows)
        return new

    def hook(self) -> str:
        """Run.stop_when: called before each line is typed, with the turn before it closed. A line just closed is held until its questions
        are answered from its `answers`; then it is judged and its route checked, and who types the next line is checked."""
        if self.bot.answering:                                                 # an answer's turn has closed: its row goes with the line's question
            logs, arow, p = self.log_rows(), (self.run.rows[-1] or {}), self.cur["prompts"][-1]
            mine = next((r for r in logs if r.get("text") == p["answer"]), None)
            got_by, want = (mine or {}).get("handled_by"), f"answer:{p['kind']}"
            p.update(handled_by=got_by, seconds=arow.get("seconds"))
            if arow.get("crashed"):                                            # a rolled-back turn restores the question: the next answer would be shifted by one
                self.cur["answer_bad"] = ("crash", {"crashed": True}, f"its answer {p['answer']!r} to {p['question']!r} failed on the game's own fault (crash.log) and the turn was rolled back")
            elif arow.get("hesitated"):
                self.cur["answer_bad"] = ("answer_failed", {"failed": True}, f"its answer {p['answer']!r} to {p['question']!r} was lost to a failed model call and the turn was rolled back")
            elif got_by != want:                                               # the game let the question go and read the answer as a new line: an unscripted action may have run
                self.cur["answer_bad"] = ("prompt", {"handled_by": got_by}, f"its answer {p['answer']!r} to {p['question']!r} was not taken as the answer (the game recorded "
                                          f"{got_by or 'no row'}, not {want}): the question was let go and the words read as a new line")
            self.answered(arow, logs, p)
            self.bot.answering = False
        elif self.bot.sent > self.judged:                                      # a scripted line's turn has closed
            self.judged = self.bot.sent
            self.cur = {"n": self.bot.sent, "trow": self.run.rows[-1], "logs": self.log_rows(), "replies": list(self.replies.items), "prompts": []}
            self.replies.items.clear()
        if self.cur is not None:
            line = self.seg["lines"][self.cur["n"] - 1]
            asked = self.store.load_question()
            if asked and self.bot.answers and not self.cur.get("answer_bad"):  # the world asked, and the line says what to answer: typed next, as a line
                self.cur["prompts"].append(self.prompt(asked, self.bot.answers[0], True))
                return ""
            if asked:                                                          # the world asked, and the script has no answer: the question is the break
                self.cur["prompts"].append(self.prompt(asked, None, False))
            self.judge(self.cur, line)
            self.cur = None
        if self.out is not None:
            return self.out["says"]
        nxt = self.bot.lines[0] if self.bot.lines else None
        if nxt is not None and nxt.get("who") and nxt["who"] != self.ws.acting:
            n = self.bot.sent + 1
            self.out = thrown("who", self.seg["id"], n, nxt["say"], {"who": nxt["who"]}, {"who": self.ws.acting},
                              f"segment {self.seg['id']!r} line {n} is typed by {nxt['who']!r} and this scene acts as {self.ws.acting!r}: not played")
            return self.out["says"]
        return "" if nxt is not None else "the script's last line is done"

    def prompt(self, asked: dict, answer, scripted: bool) -> dict:
        """(f830) A question left open: its words (none kept when the game asked it in her last paragraph: the lecture and waiting stages of the
        mentor, scenes/mentor_actions.py mentor_ask(..., "")), the stage it is at, and the last words shown, which is where such a question is."""
        shown = str(self.run.passage[-1] if self.run.passage else "")
        return {"question": asked.get("question", ""), "kind": asked.get("kind", ""), "stage": (asked.get("data") or {}).get("stage", ""), "shown_last": shown[:300],
                "answer": answer, "scripted": scripted}

    def answered(self, arow: dict, logs: list, p: dict) -> None:
        """(f820) An answer is a turn: its own row in the record (the time and send-back tables and the judge's sheet read it, keyed to its line)."""
        last = logs[-1] if logs else {}
        self.turns.append({"seconds": arow.get("seconds"), "shape": "answer", "sent_back": arow.get("sent_back"), "stand_ins": arow.get("stand_ins") or [],
                           "hesitated": bool(arow.get("hesitated"))})
        self.rec.row({"row": "answer", "reading_from": "answer", "segment": self.seg["id"], "n": self.cur["n"], "answer": p["answer"], "kind": p["kind"], "who": self.who,
                      "seconds": arow.get("seconds"), "first_word": arow.get("first_word"), "sent_back": arow.get("sent_back"), "stand_ins": arow.get("stand_ins") or [],
                      FIRST_RESULT: arow.get(FIRST_RESULT), FIRST_RESULT_BY: arow.get(FIRST_RESULT_BY),   # (f821) the answer turn's own stamp, from its night row
                      "hesitated": bool(arow.get("hesitated")), "crashed": bool(arow.get("crashed")), "told": arow.get("told"), "said": arow.get("said"),
                      "shown": last.get("shown"), "notes": arow.get("notes"), "outcomes": arow.get("outcomes")})

    def judge(self, cur: dict, line: dict) -> None:
        import interp_eval
        n, trow, mine_rows, prompts = cur["n"], cur["trow"], cur["logs"], cur["prompts"]
        unused = list(self.bot.answers)
        self.bot.answers = []
        tl = next((r for r in mine_rows if r.get("text") == line["say"] and r.get("handled_by") not in ("command", "unrecorded")), None)
        got = reading_of(tl, cur["replies"])
        expect = line["expect"]
        kind = kind_of(expect)
        why_no_row = ""
        problems = []
        if bool(trow.get("hesitated")):
            outcome = "no_reading"                                                    # the model failed and the turn was rolled back: no reading to judge
        elif tl is None:
            outcome = "no_row"
            why_no_row = ("the line was taken as a # command (its row is 'command')" if any(r.get("text") == line["say"] and r.get("handled_by") == "command" for r in mine_rows)
                          else f"no row of the turn log has the typed words as its text (rows of this turn: {[r.get('handled_by') for r in mine_rows] or 'none'})")
        else:
            dropped = self.bot.dropped.get(n, {})
            problems = interp_eval.judge(got, {**expect, "first": {k: v for k, v in (expect.get("first") or {}).items() if k not in dropped}} if dropped else expect)
            outcome = "misread" if problems else "right"
            if self.scripted:                                                         # (f830) the reader was the script: nothing here is the reader's right or wrong; what shows is the game's handling
                outcome = "scripted" if not problems else ("taken_by_other" if got["handled_by"] != (expect.get("handled_by") or "interpret") else "changed_by_game")
        by_it = got["handled_by"]
        given = (by_it == "fight" and expect.get("handled_by") == "fight") or (by_it == "interpret" and expect.get("handled_by") in (None, "interpret"))
        reading_from = reading_source(by_it, self.scripted, self.bot.stub is not None, given)
        not_given = self.bot.dropped.get(n, {}) if self.scripted else {}
        if not_given:
            self.not_given.append({"n": n, "say": line["say"], "fields": not_given})
        game_differs, problems = (problems, []) if self.scripted else ([], problems)
        if outcome in ("taken_by_other", "changed_by_game"):
            self.differs.append({"n": n, "say": line["say"], "expected": expect.get("handled_by") or "interpret", "was": got["handled_by"], "outcome": outcome, "words": game_differs})
        facts = facts_now(self.ws, self.store, self.who)
        miss = {k: v for k, v in (line.get("after") or {}).items() if not holds(k, v, facts[k])}
        crashed = bool(trow.get("crashed"))
        last = mine_rows[-1] if mine_rows else {}
        tally(self.counts, kind, outcome)
        self.turns.append({"seconds": trow.get("seconds"), "shape": "fight" if trow.get("combat") else kind, "sent_back": trow.get("sent_back"), "stand_ins": trow.get("stand_ins") or [], "hesitated": bool(trow.get("hesitated"))})
        self.rec.row({
            "row": "line", "segment": self.seg["id"], "n": n, "say": line["say"], "who": self.who, "expect": expect, "kind": kind,
            "got": got, "reading_from": reading_from, "stand_in_not_given": not_given, "game_differs": game_differs, "outcome": outcome, "misread": {"misread": True, "right": False}.get(outcome), "no_reading": outcome == "no_reading",
            "no_row": outcome == "no_row", "no_row_why": why_no_row, "problems": problems, "prompts": prompts,
            "seconds": trow.get("seconds"), "first_word": trow.get("first_word"), FIRST_RESULT: trow.get(FIRST_RESULT),
            FIRST_RESULT_BY: trow.get(FIRST_RESULT_BY),                               # (f821) read from nightrun's row, never computed twice
            "stand_ins": trow.get("stand_ins") or [], "stand_in": any(r.get("stand_in") for r in mine_rows),
            "sent_back": trow.get("sent_back"),                                       # (f820) what the turn sent back (tools/turn_counts.py)
            "result_alone": None,                                                     # not read yet (decision 2's mark is not built)
            "hesitated": bool(trow.get("hesitated")), "crashed": crashed, "told": trow.get("told"), "said": trow.get("said"),
            "shown": last.get("shown"), "notes": trow.get("notes"), "outcomes": trow.get("outcomes"), "state": trow.get("state"),
            "facts": facts, "route_break": bool(miss), "written": bool(line.get("written")), "source": line.get("source", ""),
        })
        sid, typed = self.seg["id"], line["say"]
        stray = [p for p in prompts if not p["scripted"]]
        bad = cur.get("answer_bad")
        if bad:
            self.out = thrown(bad[0], sid, n, typed, {"answer": f"answer:{prompts[-1]['kind']}"}, bad[1], f"segment {sid!r} line {n} ({typed!r}): {bad[2]}")
        elif crashed:
            self.out = thrown("crash", sid, n, typed, {}, {"crashed": True},
                              f"segment {sid!r} line {n} ({typed!r}): the game failed on its own fault (crash.log) and rolled the turn back")
        elif stray:
            self.out = thrown("prompt", sid, n, typed, {"answers": list(line.get("answers") or [])}, {"question": stray[0]["question"]},
                              f"segment {sid!r} line {n} ({typed!r}) left a question open that the line has no answer for: {stray[0]['question']!r}")
        elif unused:
            self.out = thrown("prompt", sid, n, typed, {"answers": list(line.get("answers") or [])}, {"unused": unused},
                              f"segment {sid!r} line {n} ({typed!r}) asked no question for the answers {unused!r} it carries")
        elif miss:
            exp, found = miss, {k: facts[k] for k in miss}
            self.out = thrown("route", sid, n, typed, exp, found,
                              f"segment {sid!r} left the route after line {n} ({typed!r}): expected {said(exp)}; found {said(found)}")


def make_start(seg: dict, name: str, saves_dir: Path, kept: Path, seed: int, stub):
    """The arm's session, as the segment begins: a level 1 character from the seed, made by tools/nightrun.py's begin_player (one way to make
    one; here at turn 0 and level 1 with the tutorial on unless the script says not, where the night run begins at turn 1, past it, with
    a party), or a kept save copied to a scratch folder of this arm's own. The game's own new game (the goddess's creation) is a third
    way no tool reproduces. Returns (session, scene)."""
    from engine.session import CampaignSession
    from npc.traits import load_traits
    from storage import saves
    folder = saves.scratch(name, saves_dir=saves_dir)
    st = seg["start"]
    if "save" in st:
        shutil.copyfile(Path(kept) / f"{st['save']}.db", folder / "campaign.db")
        session = CampaignSession.open(name)
        return session, session.scene(load_traits(), session.store.load_player())
    rng = random.Random(st["seed"])
    session = CampaignSession.open(name)
    nightrun.begin_player(session, st.get("cls", "warrior"), st["seed"], rng, 1, None, stub is not None, turn=0)
    ws = session.scene(load_traits(), session.store.load_player())
    if st.get("tutorial", True) is False:
        ws.player_of(ws.acting).mentor["never"] = True
    return session, ws


def sidecar_of(kept: Path, name: str) -> dict | None:
    f = Path(kept) / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None


def start_missing(seg: dict, kept: Path, live: bool) -> dict | None:
    """(f819) A start that cannot be made, as a thrown-out run: its kept save was never kept (the segment that keeps it was thrown out, or not
    played), nothing says what state it should be in, or it was made on the stand-in model and this run is on the real one."""
    st = seg["start"]
    if "save" not in st:
        return None
    name, db, sid = st["save"], Path(kept) / f"{st['save']}.db", seg["id"]
    if not db.is_file():
        return thrown("start", sid, 0, "", {"save": name}, {"save": None}, f"segment {sid!r} did not begin: its save {name!r} was not made ({db} is not there)")
    side = sidecar_of(kept, name)
    if side is None and st.get("hash") in (None, "", "kept"):
        return thrown("start", sid, 0, "", {"hash": "kept"}, {"hash": None},
                      f"segment {sid!r} did not begin: nothing says what state the save {name!r} should be in (no {name}.json beside it, and no hash in the script)")
    if live and (side or {}).get("made_on") == "stand-in":
        return thrown("start", sid, 0, "", {"made_on": "real model"}, {"made_on": "stand-in"},
                      f"segment {sid!r} did not begin: its save {name!r} was made on the stand-in model, and this run is on the real one")
    return None


def start_found(seg: dict, ws, store, digest: dict, kept: Path) -> dict | None:
    """The start's problem as a thrown-out run, or None: the facts and the state hash the segment says it begins from."""
    st = seg["start"]
    found_facts = facts_now(ws, store, ws.acting)
    expected = {k: v for k, v in (st.get("facts") or {}).items() if not holds(k, v, found_facts[k])}
    found = {k: found_facts[k] for k in expected}
    side = sidecar_of(kept, st["save"]) if "save" in st else None
    want = st.get("hash") or ("kept" if side else "")
    says = []
    if expected:
        says.append(f"expected {said(expected)}; found {said(found)}")
    if want:
        base = (side or {}).get("state") if want == "kept" else {"all": want}
        if base and base.get("all") != digest["all"]:
            tables = [t for t in digest if t != "all" and base.get(t) not in (None, digest[t])]
            says.append(f"the state hash is {digest['all'][:12]}..., not the {base['all'][:12]}... it should be"
                        + (f" (tables that differ: {', '.join(tables)})" if tables else ""))
            expected["hash"], found["hash"], found["tables"] = base["all"], digest["all"], tables
    if not says:
        return None
    return thrown("start", seg["id"], 0, "", expected, found, f"segment {seg['id']!r} did not begin from the expected state: " + "; ".join(says))


def opened_state(db: Path, saves_dir: Path) -> tuple[dict, dict]:
    """The state hash a start finds in this save, and the facts it stands in: opened as a start opens it (a scratch copy, the session, the scene), then closed."""
    from engine.session import CampaignSession
    from npc.traits import load_traits
    from storage import saves, statehash
    folder = saves.scratch("hour_keepcheck", saves_dir=saves_dir)
    shutil.copyfile(db, folder / "campaign.db")
    session = CampaignSession.open("hour_keepcheck")
    try:
        ws = session.scene(load_traits(), session.store.load_player())
        return statehash.digest(session.store), facts_now(ws, session.store, ws.acting)
    finally:
        session.close()


def opened_digest(db: Path, saves_dir: Path) -> dict:
    return opened_state(db, saves_dir)[0]


def stamp_save(kept: Path, name: str) -> Path:
    """(f819) The sidecar of a save made by hand (the owner played it to where a segment begins, and copied its campaign.db here as <name>.db):
    its state hash and facts as a start finds them, and made_on "by hand". A live run accepts such a save (only one whose sidecar says the
    stand-in made it is refused). "By hand" is the stamper's word and is not checked; a save that has a sidecar is never stamped over."""
    from storage import statehash
    kept = Path(kept)
    db, side = kept / f"{name}.db", kept / f"{name}.json"
    if not db.is_file():
        raise Refused(f"{db} is not there to stamp")
    if side.exists():
        raise Refused(f"{side} is already there: a save's state is stamped once")
    import tempfile
    with tempfile.TemporaryDirectory(prefix="hour_stamp_") as tmp, arm_world(Path(tmp)) as (saves_dir, _):
        state, facts = opened_state(db, saves_dir)
    side.write_text(json.dumps({"made": datetime.datetime.now().isoformat(timespec="seconds"), "made_on": "by hand", "from": {"stamped": True}, "state": state,
                                "facts": facts, "data": statehash.data_hashes()}, indent=1), encoding="utf-8", newline="\n")
    return side


HERE = "kept_here"        # where an arm that may be the one to keep its segment's end state puts it, until the run says which arm that is


def play_arm(seg: dict, folder: Path, kept: Path, seed: int, stub, live: bool, switch: dict | None = None, value=None, label: str = "control",
             pair: int = 0, keep: bool = False, script: str = "") -> dict:
    """One arm of one segment, in its own saves and logs under `folder`. Returns its entry for the summary (the record is folder/record.jsonl).
    A segment whose start cannot be made, or an arm that stops with lines unplayed for any reason of its own, is a run thrown out."""
    from storage import statehash
    rec = Record(folder / "record.jsonl")
    entry = {"segment": seg["id"], "arm": label, "pair": pair, "folder": str(folder), "record": str(rec.path), "thrown_out": None, "counts": None, "kept": None}
    head = {"row": "run", "tool": "hour_run", "segment": seg["id"], "arm": label, "pair": pair, "script": script, "switch": None, "value": value,
            "stub": stub is not None, "live": live, "lines": len(seg["lines"]), "tutorial": None, "start": {"kind": "save" if "save" in seg["start"] else "seed"}}
    counts, turns, differs, not_given = new_counts(), [], [], []
    reason, out, kept_at = "", None, None
    try:
        with contextlib.ExitStack() as stack:
            if switch is not None:
                stack.enter_context(flipped(switch, value))
                head["switch"] = seg.get("pair")
                if switch.get("reads"):                                              # what the game itself says the key is now, by its own accessor
                    head["switch_seen"] = reads_of(switch)()
            saves_dir, logs = stack.enter_context(arm_world(folder))
            stack.enter_context(contextlib.redirect_stdout(stack.enter_context((logs / "stdout.txt").open("w", encoding="utf-8"))))   # what the game prints itself
            if stub is not None:                                                    # the same seeds in every arm: the stand-in starts where it started
                stub.rng, stub.calls = random.Random(seed), {}
                import simlib
                simlib.NAME_COUNTER[0] = simlib.NARR_COUNTER[0] = simlib.MOMENT_COUNTER[0] = 0
            out = start_missing(seg, kept, live)
            if out is None and getattr(stub, "follows_script", False):
                out = unanswerable(seg)                                                # (f830) before a line is played: it is the script's own fault
            if out is not None:
                rec.row(head)
            else:
                session, ws = make_start(seg, f"hour_{seg['id']}", saves_dir, kept, seed, stub)
                store = session.store
                replies, run = Replies(), None
                try:
                    me = ws.player_of(ws.acting)
                    digest = statehash.digest(store)
                    head["start"].update(digest=digest, facts=facts_now(ws, store, ws.acting), save=seg["start"].get("save", ""))
                    head["tutorial"] = not bool(me.mentor.get("never"))
                    rec.row(head)
                    out = start_found(seg, ws, store, digest, kept)
                    if out is None:
                        from llm import backend
                        run = nightrun.Run(logs, SEGMENT_HOURS, len(seg["lines"]) + sum(len(l.get("answers") or []) for l in seg["lines"]), live=live)
                        bot = Typist(seg["id"], [dict(l) for l in seg["lines"]], ws, session.world, random.Random(seed * 7 + 1), stub, persona="", run=run, continuity=False)
                        run.bot, run.keep_told = bot, True
                        if stub is not None:
                            stub.bot = bot
                        arm = Arm(seg, ws, store, run, bot, replies, rec, logs / "turns_game.jsonl")
                        run.stop_when = arm.hook
                        run.install_console()
                        unwrap = run.install_client()
                        try:
                            with fight_readings(replies):
                                try:
                                    ws.run()
                                except Exception as e:                                   # the game raised: the arm is thrown out, at the line it was playing
                                    n = bot.sent
                                    if run.current is not None:
                                        run.current["error"] = f"{type(e).__name__}: {str(e)[:200]}"
                                        run.close_turn()
                                    arm.out = arm.out or thrown("error", seg["id"], n, (bot.typed or {}).get("say", ""), {}, {"error": f"{type(e).__name__}: {str(e)[:160]}"},
                                                                f"segment {seg['id']!r} line {n} ({(bot.typed or {}).get('say', '')!r}): the game raised {type(e).__name__}: {str(e)[:160]}")
                        finally:
                            unwrap()
                        out, counts, reason, turns, differs, not_given = arm.out, arm.counts, run.reason, arm.turns, arm.differs, arm.not_given
                        if out is None and (bot.lines or bot.answers or arm.cur is not None):     # it ended for a reason that is not the script's: the time limit, the model's failing
                            half = arm.cur is not None or bool(bot.answers)                  # the last line typed is not done: its answers are pending
                            n = bot.sent if half else bot.sent + 1
                            out = thrown("stopped", seg["id"], n, (bot.typed or {}).get("say", "") if half else bot.lines[0]["say"], {"lines": len(seg["lines"])},
                                         {"played": bot.sent, "pending_answers": list(bot.answers), "reason": reason},
                                         f"segment {seg['id']!r} stopped after {bot.sent} of {len(seg['lines'])} lines" + (f", the last with its answers {list(bot.answers)!r} not typed" if half else "")
                                         + f": {reason or 'no reason given'}")
                        if out is None and keep and seg.get("keep") and (switch is None or value == switch["off"]):
                            store.save_player(ws.player_of(ws.acting))
                            kept_at = keep_save(store, seg, folder / HERE, saves_dir, facts_now(ws, store, ws.acting), script, stub is not None)
                finally:
                    if run is not None:
                        try:
                            store.save_player(ws.player_of(ws.acting))
                        except Exception:
                            pass
                    session.close()
                    if run is not None:
                        run.finish({"segment": seg["id"], "arm": label, "stub": stub is not None, "seed": seed, "save": f"hour_{seg['id']}"})
    finally:
        if getattr(stub, "follows_script", False):
            counts = scripted_counts(counts)
        rec.row({"row": "end", "thrown_out": out, "counts": counts, "reason": reason, "kept": str(kept_at) if kept_at else None})
        rec.close()
    entry.update(thrown_out=out, counts=counts, kept=str(kept_at) if kept_at else None, start=head["start"], switch_seen=head.get("switch_seen"), turns=turns, differs=differs, not_given=not_given)
    return entry


def keep_save(store, seg: dict, dest: Path, saves_dir: Path, facts: dict, script: str, stand_in: bool) -> Path:
    """(f819) The segment's end state as a save for a later segment to begin from: an sqlite backup (as data/replay keeps a recording's start),
    and beside it the state hash a start finds in it (opened as a start opens it), the facts it stands in, and which model made it."""
    from storage import statehash
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    db, side = dest / f"{seg['keep']}.db", dest / f"{seg['keep']}.json"
    tmp = db.with_suffix(".tmp")
    out = sqlite3.connect(tmp)
    try:
        with store._lock:
            store._db.backup(out)
    finally:
        out.close()
    state = opened_digest(tmp, saves_dir)
    tmp.replace(db)
    side.write_text(json.dumps({"made": datetime.datetime.now().isoformat(timespec="seconds"), "made_on": "stand-in" if stand_in else "real model",
                                "from": {"script": script, "segment": seg["id"], "lines": len(seg["lines"])}, "state": state, "facts": facts,
                                "data": statehash.data_hashes()}, indent=1), encoding="utf-8", newline="\n")
    return db


# ------------------------------------------------------------------ the script, played
def refused(out, kept, keep: bool = False, stand_in: bool = False) -> str:
    """Why this run may not begin, or '': a folder inside the owner's (saves/, logs/, data/measured), or a stand-in run keeping saves in the
    repository's own folder of kept saves (a save made on the stand-in is no start for the real model)."""
    for p in (out, kept):
        why = refuses(p)
        if why:
            return why
    if keep and stand_in and Path(kept).resolve() == KEPT.resolve():
        return f"a run on the stand-in model does not keep saves in {KEPT}: name a folder of its own with --kept"
    return ""


def pair_differs(arms: list[dict]) -> dict | None:
    """(f819) The two arms of a pair begin from the same state, or the pair is no pair: their start hashes, as a thrown-out entry when they differ."""
    seen = [(a, (a.get("start") or {}).get("digest", {}).get("all")) for a in arms]
    seen = [(a, h) for a, h in seen if h]
    if len({h for _, h in seen}) <= 1:
        return None
    (a, ha), (b, hb) = seen[0], seen[-1]
    return thrown("start_differs", a["segment"], 0, "", {"hash": ha}, {"hash": hb},
                  f"segment {a['segment']!r} pair {a['pair']}: the {a['arm']} arm began from state {ha[:12]}... and the {b['arm']} arm from {hb[:12]}...: not one start") | {"pair": a["pair"], "arm": b["arm"]}


def run_script(script: dict, out, kept=KEPT, pairs: int = 0, stub=None, keep: bool = False, live: bool = False, only=None, say=None) -> dict:
    """Every segment played, each arm in its own folder under `out`. `pairs` > 0: a segment that names a switch is played that many pairs, off,
    on, off, on; the others once (the control). `keep`: a segment's end state is kept as the save its `keep` names: once, from the control
    arm of the first pair that is not rejected (or the single arm), never over a save already there, and from no arm thrown out. The summary
    is written whatever happens."""
    out, kept = Path(out), Path(kept)
    why = refused(out, kept, keep, stub is not None)
    if why:
        raise Refused(why)
    say = say or (lambda m: None)
    segs = [s for s in script["segments"] if not only or s["id"] in only]
    if keep:
        there = [s["keep"] for s in segs if s["keep"] and (kept / f"{s['keep']}.db").exists()]
        if there:
            raise Refused(f"{', '.join(there)} already kept in {kept}: remove the save to make it again (a kept save is what later segments begin from)")
    out.mkdir(parents=True, exist_ok=True)
    runs, rejected_pairs, where = [], set(), []
    try:
        for seg in segs:
            sw = (script["switches"] or {}).get(seg.get("pair")) if seg.get("pair") else None
            plan = [(k, arm) for k in range(1, pairs + 1) for arm in ("off", "on")] if (pairs and sw) else [(0, "control")]
            mine = []
            for k, arm in plan:
                folder = out / seg["id"] / (f"p{k}_{arm}" if k else "control")
                seed = int(seg["start"].get("seed", script.get("seed", 719)))
                e = play_arm(seg, folder, kept, seed, stub, live, switch=sw if k else None, value=(sw[arm] if k else None), label=arm, pair=k,
                             keep=keep, script=str(script.get("name", "")))
                mine.append(e)
                say(f"{seg['id']} {arm}{' pair ' + str(k) if k else ''}: " + (e["thrown_out"]["says"] if e["thrown_out"] else
                    f"{e['counts']['lines']} lines" + ("" if "misread" not in e["counts"] else f", {e['counts']['misread']} misread")))
            runs += mine
            for k in sorted({e["pair"] for e in mine if e["pair"]}):
                arms = [e for e in mine if e["pair"] == k]
                bad = [{**e["thrown_out"], "pair": k, "arm": e["arm"]} for e in arms if e["thrown_out"]]
                differ = None if bad else pair_differs(arms)
                if bad or differ:
                    rejected_pairs.add((seg["id"], k))
                    where += bad + ([differ] if differ else [])
            for e in mine:
                e["counted"] = not e["thrown_out"] and (e["segment"], e["pair"]) not in rejected_pairs
            chosen = next((e for e in mine if e["counted"] and e["kept"] and e["arm"] in ("control", "off")), None)
            for e in mine:                                                            # one save, from the first arm that counts; no other arm's
                if e is chosen:
                    kept.mkdir(parents=True, exist_ok=True)
                    for f in sorted(Path(e["kept"]).parent.iterdir()):
                        shutil.move(str(f), str(kept / f.name))
                    Path(e["kept"]).parent.rmdir()
                    e["kept"] = str(kept / f"{seg['keep']}.db")
                elif e["kept"]:
                    shutil.rmtree(Path(e["kept"]).parent, ignore_errors=True)
                    e["kept"] = None
    finally:
        by_arm = {}
        for e in runs:
            if e.get("counted"):
                merge(by_arm.setdefault(e["arm"], {}), e["counts"]["by_kind"])
        pairs_made = len({(e["segment"], e["pair"]) for e in runs if e["pair"]})
        summary = {"runs": runs, "by_arm": by_arm, "pairs": {"made": pairs_made, "rejected": len(rejected_pairs), "where": where},
                   **turn_tables(runs),
                   "thrown_out": [e["thrown_out"] for e in runs if e["thrown_out"]]}
        summary["first_result"] = first_results(runs)                          # (f821) row 3e's stamp, by arm
        if getattr(stub, "follows_script", False):                             # (f830) said in the summary, whatever reads it
            summary["readings_from"] = "script"
            summary["misreads"] = "not counted: the readings were the script's own, so nothing here measures the reader"
            if pairs_made:
                summary["pairs_note"] = "on the stand-in the arms' readings are the script's own: both arms got the same readings, except what an arm cannot be given (a zone with its key off, said above), so nothing here measures the switch"
        summary["made_on"] = "stand-in" if stub is not None else "real model"
        out.mkdir(parents=True, exist_ok=True)
        (out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=str), encoding="utf-8", newline="\n")
    return summary


def turn_tables(runs: list[dict]) -> dict:
    """(f820) The counted arms' turns (a line and each answer typed to a question): the time by shape and by segment, per arm, with the turns over
    the bar, and the send-backs by check and ending."""
    turns, by_seg = {}, {}
    for e in runs:
        if e.get("counted"):
            turns.setdefault(e["arm"], []).extend(e["turns"])
            by_seg.setdefault(e["arm"], {}).setdefault(e["segment"], []).extend(e["turns"])
    return {"time": {arm: turn_counts.shape_rows(ts) for arm, ts in turns.items()},
            "time_by_segment": {arm: {seg: turn_counts.time_row(t["seconds"] for t in ts) for seg, ts in by.items()} for arm, by in by_seg.items()},
            "send_backs": {arm: turn_counts.count(ts) for arm, ts in turns.items()}}


def first_results(runs: list[dict]) -> dict:
    """(f821) The first result of the turns by arm (each scripted line and each answer typed to a question), over the counted runs: seconds
    over what was seen (result lines and drawn panes), and with a pane handed to the runner counted as drawn, apart; with the panes handed,
    the turns with no result first, and the turns that failed (the model failed or the game crashed, rolled back) counted apart from them."""
    import latency
    out = {}
    for e in runs:
        if not e.get("counted"):
            continue
        rows = [json.loads(l) for l in Path(e["record"]).read_text(encoding="utf-8").splitlines() if l.strip()]
        lines = [r for r in rows if r.get("row") in ("line", "answer")]
        a = out.setdefault(e["arm"], {"seen": [], "all": [], "handed": 0, "none": 0, "failed": 0})
        for r in lines:
            t = r.get(FIRST_RESULT)
            if t is None:
                a["failed" if r.get("hesitated") or r.get("crashed") else "none"] += 1     # (f821) a failed turn is no turn without a result
                continue
            a["all"].append(t)
            if r.get(FIRST_RESULT_BY) == PANE_HANDED:
                a["handed"] += 1
            else:
                a["seen"].append(t)
    for a in out.values():
        for k in ("seen", "all"):
            v = a.pop(k)
            a[k] = {"n": len(v), "p50": latency.pct(v, .5) if v else None, "p90": latency.pct(v, .9) if v else None}
    return out


def report(summary: dict) -> str:
    lines = []
    for e in summary["runs"]:
        c = e["counts"] or {}
        lines.append(f"{e['segment']:<14}{e['arm']:<8}{('pair ' + str(e['pair'])) if e['pair'] else '':<8}" +
                     ("THROWN OUT: " + e["thrown_out"]["says"] if e["thrown_out"] else
                      (f"{c.get('lines', 0)} lines, readings the script's own (misreads not counted), {c.get('taken_by_other', 0)} taken by something other than the script said, "
                       f"{c.get('changed_by_game', 0)} changed by the game, {c.get('no_reading', 0)} unread, {c.get('no_row', 0)} with no row" if "misread" not in c else
                       f"{c.get('lines', 0)} lines, {c.get('misread', 0)} misread, {c.get('no_reading', 0)} unread, {c.get('no_row', 0)} with no row")
                      + ("" if e.get("counted") else " (in no count: its pair is rejected)")))
    for e in summary["runs"]:
        lines += [f"  {e['segment']} {e['arm']}: line {d['n']} ({d['say']!r}) " + (f"taken by something other than the script said: {d['was']}, where the script said {d['expected']}" if d["outcome"] == "taken_by_other"
                  else f"read by {d['was']} as the script said, then changed by the game: {'; '.join(d['words'])}") for d in e.get("differs") or []]
    for e in summary["runs"]:
        lines += [f"  {e['segment']} {e['arm']}: line {d['n']} ({d['say']!r}) the zone key is off in this arm: the stand-in gave the reading without the zone"
                  + (f" ({', '.join(f'{k} {v}' for k, v in d['fields'].items())})" if d["fields"] else "") for d in e.get("not_given") or []]
    p = summary["pairs"]
    lines.append(f"pairs: {p['made']} made, {p['rejected']} rejected" + "".join(f"\n  rejected: {w['says']} (pair {w['pair']}, {w['arm']})" for w in p["where"]))
    if summary.get("pairs_note"):
        lines.append(summary["pairs_note"])
    if summary.get("readings_from") == "script":
        lines.append("the readings were the script's own (the stand-in answered each line with its expected reading): misreads are not counted in this run, and it measures nothing about the reader")
    for arm, by in sorted(summary["by_arm"].items()) if summary.get("readings_from") != "script" else []:
        lines.append(f"misreads by kind, {arm} arms (counted runs): " + (", ".join(f"{k} {v['misread']}/{v['of']}" for k, v in sorted(by.items())) or "none"))
    for arm, by in sorted((summary.get("time") or {}).items()):                          # (f820) a turn's seconds by its shape (a line's kind, a fight, an answer), then by segment: the turns over the bar beside the median and p90
        lines += [f"turn seconds by shape, {arm} arms (counted runs; every line and every answer is a turn), " + turn_counts.time_line(shape, row) for shape, row in sorted(by.items())]
    for arm, by in sorted((summary.get("time_by_segment") or {}).items()):
        lines += [f"turn seconds by segment, {arm} arms, " + turn_counts.time_line(seg, row) for seg, row in sorted(by.items())]
    for arm, c in sorted((summary.get("send_backs") or {}).items()):
        lines += [f"send-backs, {arm} arms (counted runs):"] + turn_counts.table_lines(c)
    for arm, f in sorted((summary.get("first_result") or {}).items()):          # (f821) what was seen, apart from a handed pane counted as drawn
        at = lambda d: f"p50 {d['p50']} s, p90 {d['p90']} s over {d['n']}" if d["n"] else "none"
        lines.append(f"first result, {arm} arms: seen {at(f['seen'])}; with a pane handed to the runner counted as drawn {at(f['all'])}; "
                     f"panes handed {f['handed']}, turns with no result first {f['none']}, turns that failed {f['failed']} (every line and every answer is a turn)")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("script", help="the script (YAML)")
    ap.add_argument("--out", default="", help="where the runs' folders and summary.json go: a folder outside the repository's saves/, logs/ and data/measured")
    ap.add_argument("--kept", default="", help="the folder of kept saves (read from; default data/replay/hour_saves); --keep needs one named")
    ap.add_argument("--pairs", type=int, default=0, help="play each segment that names a switch this many pairs, off, on, off, on")
    ap.add_argument("--only", default="", help="only these segments, by id, comma-separated")
    ap.add_argument("--keep", action="store_true", help="keep each segment's end state as the save its `keep` names, in the folder --kept names")
    ap.add_argument("--check", action="store_true", help="read the script and say what is wrong with it; play nothing")
    ap.add_argument("--no-saves-check", action="store_true", help="with --check: a save that does not exist yet is no problem")
    ap.add_argument("--stamp", default="", help="write the sidecar (state hash, facts, made on 'by hand') of these saves in --kept, comma-separated, and do nothing else")
    ap.add_argument("--live", action="store_true", help="the real model (the game's own server, as the night run starts it); never the default")
    import runtime_cli
    runtime_cli.add_args(ap)
    a = ap.parse_args(argv)
    kept = Path(a.kept) if a.kept else KEPT
    if a.stamp:
        why = refuses(kept)
        try:
            if why:
                raise Refused(why)
            for name in [x for x in a.stamp.split(",") if x]:
                print(f"stamped {stamp_save(kept, name)}")
        except Refused as e:
            print(e)
            return 2
        return 0
    try:
        script = load_script(a.script, kept, check_saves=not (a.check and a.no_saves_check), only=[x for x in a.only.split(",") if x])
    except ScriptError as e:
        print(e)
        return 2
    if a.check:
        print(f"{Path(a.script).name}: {len(script['segments'])} segments, {sum(len(s['lines']) for s in script['segments'])} lines: no problem")
        return 0
    if not a.out:
        print("--out names where the runs go (a folder outside the repository's saves/, logs/ and data/measured)")
        return 2
    if a.keep and not a.kept:
        print("--keep needs --kept: the folder the saves are kept in is named, never the repository's own by default")
        return 2
    why = refused(a.out, kept, a.keep, not a.live)                         # before a server is started or anything is made
    if why:
        print(why)
        return 2
    server, stub = None, None
    try:
        if a.live:
            server = runtime_cli.load(a, out=Path(a.out) / "server", say=lambda m: print(m, flush=True))
        else:
            import simlib
            first = next((s for s in script["segments"] if "seed" in s["start"]), None)
            stub = follow_script(simlib.Stub((first or {"start": {}})["start"].get("cls", "warrior"), int(script["seed"])))     # (f830) the stand-in follows the script
            simlib.install(stub)
        summary = run_script(script, a.out, kept, pairs=a.pairs, stub=stub, keep=a.keep, live=a.live,
                             only=[x for x in a.only.split(",") if x], say=lambda m: print(m, flush=True))
    except Refused as e:
        print(e)
        return 2
    finally:
        if server is not None:
            server.close()
    print(report(summary))
    print(f"files: {a.out}")
    return 1 if summary["thrown_out"] else 0


if __name__ == "__main__":
    sys.exit(main())
