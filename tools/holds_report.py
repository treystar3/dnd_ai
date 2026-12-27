"""(f922) python tools/holds_report.py SAVE [--minute N] [--json] [--character ID] [--include-ended]

What holds on each person and thing in a save, home by home (docs/design/72_engine_plan.md 5.2, docs/design/70_engine_map/S04_lasting_facts.md): the
first form of "what holds on a person or thing". Read only: the save is opened as a copy or immutable, never through CampaignStore
(whose opening makes the folder, sets the journal mode and migrates), and nothing in the save's folder is touched. SAVE is required.
Meant for a save the game has closed: a running game may checkpoint between the two copies of a waiting -wal, and the reading is then wrong.
Exit 0 read, 2 a save it cannot read without risk (plain message on stderr). Every fact line names its owner: character:<id>, npc:<id>,
place:<id>, entity:<ref>, fight:<id>; a character's facts are listed for every row of the players table, never as "the player"."""
import argparse
import json
import shutil
import sqlite3
import sys
import tempfile
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path

DB_NAME = "campaign.db"           # (f922) the name storage/campaign.py gives it, written here so this tool never imports a store
REQUIRED = ("kv", "places", "npcs")
HOMES = ("players", "entities", "effects")      # a save from before one of these tables is reported "table absent" for that home
FIRST = "player"                  # (f922) the id of the one character an older save keeps in its kv row


class Refused(Exception):
    """A save this tool will not read; the message is the plain line printed."""


# ------------------------------------------------------------------ opening, read only

def _db_path(arg: str) -> Path:
    path = Path(arg).resolve()                       # (f922) a file URI needs an absolute path
    if path.is_dir():
        path = path / DB_NAME
    if not path.is_file():
        raise Refused(f"no database at {path}")
    return path


def _stamp(path: Path, wal: Path):
    return [(x.stat().st_size, x.stat().st_mtime_ns) if x.exists() else None for x in (path, wal)]


@contextmanager
def _reader(path: Path):
    """(f922) A connection that can write nothing and leave no sidecar: immutable when no -wal is waiting, else a copy in a
    temporary folder (SQLite rebuilds its shared index only there)."""
    with ExitStack() as stack:
        def connect(uri):
            return stack.enter_context(closing(sqlite3.connect(uri, uri=True, isolation_level=None)))

        journal = Path(str(path) + "-journal")
        if journal.exists() and journal.stat().st_size:
            raise Refused("the save has a rollback journal waiting: the game did not close it cleanly")
        wal = Path(str(path) + "-wal")
        if wal.exists() and wal.stat().st_size:
            copy = Path(stack.enter_context(tempfile.TemporaryDirectory())) / DB_NAME
            seen = _stamp(path, wal)
            shutil.copyfile(path, copy)
            shutil.copyfile(wal, str(copy) + "-wal")
            if _stamp(path, wal) != seen:                 # (f922) the game wrote or checkpointed between the two copies
                raise Refused("the save changed while it was being copied: close the game and run again")
            db = connect(copy.as_uri() + "?mode=ro")
        else:
            db = connect(path.as_uri() + "?mode=ro&immutable=1")
        db.execute("PRAGMA query_only=ON")
        yield db


def _tables(db) -> set[str]:
    return {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def _load(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return None


def _rules(name: str):
    """A data/rules yaml file, or None when it or yaml is not at hand."""
    try:
        import yaml
        return yaml.safe_load((Path(__file__).resolve().parents[1] / "data" / "rules" / name).read_text("utf-8"))
    except Exception:
        return None


def _final_states() -> dict[str, set[str]] | None:
    """The final states of each kind of entity (data/rules/lifecycles.yaml), or None when the file or its shape is not readable."""
    data = _rules("lifecycles.yaml")
    if not isinstance(data, dict):
        return None
    out = {kind: set(spec.get("final") or ()) for kind, spec in data.items() if isinstance(spec, dict)}
    return out or None


def _decay_per_day() -> int | None:
    """Heat lost per day (data/rules/law.yaml, heat.decay_per_day), or None when it cannot be read."""
    data = _rules("law.yaml")
    value = ((data or {}).get("heat") or {}).get("decay_per_day") if isinstance(data, dict) else None
    return value if isinstance(value, int) else None


WAKE_HOUR = 8                      # (f922) engine/clock.py: day 1 begins at minute 0 of the 8th hour; written here so no engine import is made


# ------------------------------------------------------------------ the facts

class Facts:
    """The subjects found, each with the facts that hold and the facts that ended."""

    def __init__(self):
        self.subjects: dict[str, dict] = {}

    def add(self, owner: str, home: str, field: str, value, holds: bool, until=None, character: str = "", **more):
        kind, _, ident = owner.partition(":")
        s = self.subjects.setdefault(owner, {"owner": owner, "kind": kind, "id": ident, "info": "", "holds": [], "ended": []})
        fact = {"owner": owner, "home": home, "field": field, "value": value, "until": until, "character": character, **more}
        s["holds" if holds else "ended"].append(fact)


def _npcs(db, facts, minute):
    for npc_id, text in db.execute("SELECT id, json FROM npcs ORDER BY id"):
        n = _load(text)
        if not isinstance(n, dict):
            continue
        owner = f"npc:{npc_id}"
        if n.get("gone"):
            facts.add(owner, "npcs", "gone", n["gone"], True)
        away = n.get("away_until", -1)
        if isinstance(away, int) and away >= 0:
            facts.add(owner, "npcs", "away_until", away, away > minute, away)
        look = n.get("looks_away_until", -1)
        if isinstance(look, int) and look >= 0:
            facts.add(owner, "npcs", "looks_away_until", look, look > minute, look)
        if n.get("mood"):
            end = n.get("mood_until") or 0
            facts.add(owner, "npcs", "mood", n["mood"], end == 0 or end > minute, end or None, source=n.get("mood_source", ""))
        if n.get("concern"):
            state = n.get("concern_state", "")
            facts.add(owner, "npcs", "concern", n["concern"], state in ("", "active"), None, state=state, source=n.get("concern_from", ""))
        elif n.get("concern_state") and n["concern_state"] != "active":
            facts.add(owner, "npcs", "concern", "", False, None, state=n["concern_state"])
        for who, r in sorted((n.get("regard") or {}).items()):
            if isinstance(r, dict) and (r.get("met") or r.get("name_known") or r.get("knows_as") or r.get("trust", 50) != 50):
                facts.add(owner, "npcs", f"regard[{who}]", {k: r.get(k) for k in ("trust", "met", "knows_as")}, True, character=who)


def _entities(db, facts, minute, absent, notes):
    if "entities" not in _tables(db):
        absent.append("entities")
        return
    final = _final_states()
    if final is None:
        notes.append("lifecycles.yaml not readable, so every entity is listed as holding")
        final = {}
    for ref, kind, text in db.execute("SELECT ref, kind, json FROM entities ORDER BY ref"):
        e = _load(text)
        if not isinstance(e, dict):
            continue
        owner = f"entity:{ref}"
        who = e.get("owner") or ""
        state = e.get("state", "")
        facts.add(owner, "entities", "state", state, state not in final.get(kind, ()), None, character=who, since=e.get("since", 0),
                  kind=kind, place=e.get("place", ""))
        deadline = e.get("deadline") or 0
        if deadline:
            facts.add(owner, "entities", "deadline", deadline, deadline > minute, deadline, character=who)
        for cond, end in sorted((e.get("tags") or {}).items()):
            facts.add(owner, "entities", f"tags[{cond}]", end, not end or end > minute, end or None, character=who)
        for cond, end in sorted(((e.get("data") or {}).get("now") or {}).items()):
            facts.add(owner, "entities", f"now[{cond}]", end, not end or end > minute, end or None, character=who)
        # (f922) after stage 4a: print here, for a part, the causes of 8.2 (docs/design/72_engine_plan.md)


def _players(db, facts, minute, absent, notes):
    rows = []
    decay = _decay_per_day()
    if decay is None:
        notes.append("law.yaml not readable, so the stored heat is judged as it stands")
    today = (WAKE_HOUR * 60 + minute) // 1440 + 1
    if "players" in _tables(db):
        rows = [(cid, _load(text)) for cid, text in db.execute("SELECT character_id, json FROM players ORDER BY character_id")]
    else:
        absent.append("players")
        old = db.execute("SELECT json FROM kv WHERE key='player'").fetchone()
        if old:
            body = _load(old[0])
            rows = [((body.get("character") or {}).get("id") or FIRST, body)] if isinstance(body, dict) else []
    for cid, p in rows:
        if not isinstance(p, dict):
            continue
        owner = f"character:{cid}"
        facts.subjects.setdefault(owner, {"owner": owner, "kind": "character", "id": cid, "info": "", "holds": [], "ended": []})
        facts.subjects[owner]["info"] = f"at {p.get('location', '')}"
        for town, h in sorted((p.get("heat") or {}).items()):
            if isinstance(h, dict):
                stored = h.get("heat") or 0
                now_heat = stored if decay is None or not isinstance(h.get("day"), int) else max(0, stored - decay * max(0, today - h["day"]))
                live = bool(now_heat) or bool(h.get("open"))      # (f922) the engine's own end: daily decay; world_perks.heat_today is not applied
                facts.add(owner, "players", f"heat[{town}]", {**{k: h.get(k) for k in ("heat", "day", "case", "open", "issued") if k in h}, "heat_now": now_heat},
                          live, character=cid)
        for town, groups in sorted((p.get("standing") or {}).items()):
            for group, v in sorted((groups if isinstance(groups, dict) else {}).items()):
                value = v[0] if isinstance(v, list) and v else v
                if value:
                    facts.add(owner, "players", f"standing[{town}][{group}]", v, True, character=cid)
        if p.get("room"):
            until = p.get("room_until", -1)
            facts.add(owner, "players", "room", p["room"], until > minute, until, character=cid)
        for key, v in sorted((p.get("field") or {}).items()):
            if isinstance(v, dict) and isinstance(v.get("until"), int):
                facts.add(owner, "players", f"field.{key}", v, v["until"] > minute, v["until"], character=cid)
        aid = (p.get("road") or {}).get("aid") if isinstance(p.get("road"), dict) else None
        if isinstance(aid, dict):
            cond = aid.get("condition") if isinstance(aid.get("condition"), dict) else {}
            done = bool(aid.get("helped") or cond.get("removed"))
            facts.add(owner, "players", "road.aid", {k: aid.get(k) for k in ("who", "name", "need", "tier")}, not done, character=cid,
                      holder=f"npc:{aid.get('who', '')}", helped=bool(aid.get("helped")), condition=cond.get("id", ""),
                      removed=bool(cond.get("removed")))


def _places(db, facts, minute):
    for place, text in db.execute("SELECT id, json FROM places ORDER BY id"):
        ps = _load(text)
        for lock in (ps.get("locks") or []) if isinstance(ps, dict) else []:
            if isinstance(lock, dict):
                facts.add(f"place:{place}", "places", f"lock[{lock.get('id', '')}]", {k: lock.get(k) for k in ("name", "owner", "state", "jam", "change_day")},
                          lock.get("state") != "open")


def _effects(db, facts, minute, absent):
    rows = []
    if "effects" in _tables(db):
        rows = [_load(text) for _, text in db.execute('SELECT ord, json FROM effects ORDER BY ord')]
    else:
        absent.append("effects")
        old = db.execute("SELECT json FROM kv WHERE key='world'").fetchone()
        body = _load(old[0]) if old else None
        if isinstance(body, dict) and isinstance(body.get("effects"), list):
            rows = body["effects"]
    for row in rows:
        if isinstance(row, dict) and row.get("place"):
            until = row.get("until", 0)
            facts.add(f"place:{row['place']}", "effects", f"effect[{row.get('kind', '')}]",
                      {k: row.get(k) for k in ("value", "cause", "text", "good", "thread") if k in row}, until > minute, until)


def _owner_of_fighter(fid: str, name: str, characters: dict[str, str], refs: set[str]) -> str:
    """(f922) S04 section 3.2: the world's id for a fighter's id. "player" is the fight's first player fighter, whoever's character it is:
    it is settled only by the row, a name that one character of the players rows has (or the only character there is)."""
    if fid == "player":
        named = [cid for cid, n in characters.items() if n and n == name]
        if len(named) == 1:
            return f"character:{named[0]}"
        if len(characters) == 1:
            return f"character:{next(iter(characters))}"
        return ""
    if fid in characters:
        return f"character:{fid}"
    if fid.startswith("ally_npc_"):
        return f"npc:{fid[len('ally_npc_'):]}"
    if fid.startswith("ally_"):
        rest = fid[len("ally_"):]
        for kind in ("hire", "companion"):
            if f"{kind}:{rest}" in refs:
                return f"entity:{kind}:{rest}"
        return ""
    return f"npc:{fid}" if f"npc:{fid}" in refs else ""        # (f1059) a person of the world who fights by their own id


def _character_names(db) -> dict[str, str]:
    """Each character id of the players rows (or the older kv row) with their name."""
    rows = []
    if "players" in _tables(db):
        rows = [(cid, _load(text)) for cid, text in db.execute("SELECT character_id, json FROM players")]
    else:
        old = db.execute("SELECT json FROM kv WHERE key='player'").fetchone()
        body = _load(old[0]) if old else None
        if isinstance(body, dict):
            rows = [((body.get("character") or {}).get("id") or FIRST, body)]
    return {cid: str(((p.get("character") or {}) if isinstance(p, dict) else {}).get("name") or "") for cid, p in rows}


def _fight(db, facts, absent):
    row = db.execute("SELECT json FROM kv WHERE key='combat'").fetchone()
    body = _load(row[0]) if row else None
    fight = body.get("fight") if isinstance(body, dict) else None
    if not isinstance(fight, dict):
        return
    characters = _character_names(db)
    refs = {r for r, in db.execute("SELECT ref FROM entities")} if "entities" in _tables(db) else set()
    refs |= {f"npc:{npc_id}" for npc_id, in db.execute("SELECT id FROM npcs")}
    now = fight.get("round", 1)
    owner = f"fight:{fight.get('serial') or 'combat'}"
    facts.subjects.setdefault(owner, {"owner": owner, "kind": "fight", "id": owner.partition(':')[2], "info": f"round {now} at {fight.get('place', '')}",
                                      "holds": [], "ended": []})
    for part in ("fighters", "reserves", "ally_reserves"):
        for f in fight.get(part) or []:
            ident = f.get("identity") or {}
            fid = ident.get("id", "")
            world = _owner_of_fighter(fid, ident.get("name", ""), characters, refs)
            unknown = ("first player fighter (character not recorded in the row)" if fid == "player" else
                       f"{fid} (no hire or companion entity found)" if fid.startswith("ally_") and not fid.startswith("ally_npc_") else
                       "none (a fighter of this fight only)")
            for e in (f.get("carried") or {}).get("effects") or []:
                until = e.get("until") or 0
                facts.add(owner, "fight", f"effect[{e.get('id', '')}]", {k: e.get(k) for k in ("kind", "slot", "source", "left", "charges", "value")},
                          not until or until >= now, until or None, character=world.partition(":")[2] if world.startswith("character:") else "",
                          fighter=fid, world_owner=world or unknown, story_id=ident.get("story_id", ""))
    for e in fight.get("effects") or []:
        until = e.get("until") or 0
        facts.add(owner, "fight", f"mark[{e.get('id', '')}]", {k: e.get(k) for k in ("kind", "slot", "source", "target", "left", "value")},
                  not until or until >= now, until or None, fighter=e.get("target", ""))


def build(db, minute_override=None) -> dict:
    tables = _tables(db)
    missing = [t for t in REQUIRED if t not in tables]
    if missing:
        raise Refused(f"a schema this tool does not know: table {', '.join(missing)} absent")
    meta = db.execute("SELECT json FROM kv WHERE key='campaign'").fetchone()
    saved = (_load(meta[0]) if meta else None)
    saved = saved.get("minutes") if isinstance(saved, dict) else None
    minute = minute_override if minute_override is not None else (saved if isinstance(saved, int) else 0)
    facts, absent, notes = Facts(), [], []      # (f922) notes are rule files not read; absent holds table names only
    _npcs(db, facts, minute)
    _entities(db, facts, minute, absent, notes)
    _players(db, facts, minute, absent, notes)
    _places(db, facts, minute)
    _effects(db, facts, minute, absent)
    _fight(db, facts, absent)
    return {"minute": minute, "minute_from": "--minute" if minute_override is not None else "the save's clock",
            "absent": [f"{t}: table absent" for t in absent], "notes": notes, "subjects": [facts.subjects[k] for k in sorted(facts.subjects)]}


def narrow(report: dict, who: str) -> dict:
    """Only the facts that are this character's: their own record, a person's regard of them, what they own, their fighter."""
    out = []
    for s in report["subjects"]:
        mine = {k: [f for f in s[k] if f["character"] == who or f["owner"] == f"character:{who}"] for k in ("holds", "ended")}
        if mine["holds"] or mine["ended"] or s["owner"] == f"character:{who}":
            out.append({**s, **mine})
    return {**report, "subjects": out}


# ------------------------------------------------------------------ printing

def _line(f, ended=False):
    end = f" until {f['until']}" if f["until"] is not None else ""
    extra = "".join(f" {k}={v}" for k, v in f.items() if k not in ("owner", "home", "field", "value", "until", "character") and v not in ("", None))
    value = json.dumps(f["value"], ensure_ascii=False) if not isinstance(f["value"], str) else f["value"]
    return f"{f['owner']}  [{f['home']}] {f['field']} = {value}{end}{extra}" + ("  (ended)" if ended else "")


def text_of(report: dict, include_ended: bool) -> str:
    out = [f"minute {report['minute']} ({report['minute_from']})"]
    out += [f"note: {a}" for a in report["absent"] + report["notes"]]
    for s in report["subjects"]:
        if not s["holds"] and not (include_ended and s["ended"]):
            if s["kind"] in ("character", "fight"):
                out.append(f"{s['owner']}  {s['info']}  nothing holds")
            continue
        out.append(f"{s['owner']}" + (f"  {s['info']}" if s["info"] else ""))
        out += ["  " + _line(f) for f in s["holds"]]
        if include_ended:
            out += ["  " + _line(f, True) for f in s["ended"]]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="What holds on each person and thing in a save (read only).")
    ap.add_argument("save", help="a save folder or its database file (required: no default save is ever read)")
    ap.add_argument("--minute", type=int, help="read at this game minute instead of the save's clock")
    ap.add_argument("--json", action="store_true", help="print JSON, with ended facts under each subject's \"ended\"")
    ap.add_argument("--character", help="only the facts of this character id")
    ap.add_argument("--include-ended", action="store_true", help="list ended facts in text too")
    args = ap.parse_args(argv)
    try:
        with _reader(_db_path(args.save)) as db:
            report = build(db, args.minute)
    except Refused as e:
        print(f"holds_report: {e}", file=sys.stderr)
        return 2
    except sqlite3.Error as e:
        print(f"holds_report: the save could not be read ({e})", file=sys.stderr)
        return 2
    except (TypeError, AttributeError, ValueError, KeyError) as e:          # (f922) a row of a shape this tool does not know
        print(f"holds_report: the save holds a row of a shape this tool does not know ({type(e).__name__}: {e})", file=sys.stderr)
        return 2
    if args.character:
        report = narrow(report, args.character)
    print(json.dumps(report, ensure_ascii=False, indent=1) if args.json else text_of(report, args.include_ended))
    return 0


if __name__ == "__main__":
    sys.exit(main())
