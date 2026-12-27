"""(f922) tools/holds_report.py lists what holds on each person and thing in a save, read only: two characters' facts apart (never "you"), a
person's end passed is printed apart as ended, a place's lock, a world effect under its place and a character's road["aid"] each under
their own owner, a fight's effect rows matched to the world's ids, the save's bytes unchanged (also with a -wal waiting and on a kept
recording), a missing database or a rollback journal refused with code 2 and nothing written, and the tool opens no store."""
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from core.models import Entity
from engine import combat, effects, locks, worldstate
from ui import console

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

TOOL = Path("tools/holds_report.py").resolve()


def run(*args):
    env = {k: v for k, v in os.environ.items() if k not in ("MERAVIA_SAVES", "MERAVIA_LOGS")}        # the tool is given a save, never a default
    p = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=env, cwd=tempfile.gettempdir())
    return p.returncode, p.stdout, p.stderr


def report(*args):
    code, out, err = run(*args, "--json")
    return code, (json.loads(out) if code == 0 and out.strip() else None), err


def digests(folder):
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(folder).rglob("*")) if p.is_file()}


def facts(rep, owner, key="holds"):
    return [f for s in rep["subjects"] if s["owner"] == owner for f in s[key]]


def fields(rep, owner, key="holds"):
    return {f["field"] for f in facts(rep, owner, key)}


# ---- a save with facts of its own for each of two characters, made by the engine's own writers
console.put("combat_state", lambda data: False)
console.put("combat_panel", lambda lines: None)
game = simlib.campaign("holds_f922", minutes=600, location="guild_house")
ws, store = game.scene, game.store
ws.enter("guild_house")
c1, c2 = simlib.two_characters(ws)
ONE, TWO = ws.player.character.id, c2.id
people = sorted(ws.present, key=lambda n: n.id)
away, back = people[0], people[1]
away.away_until, back.away_until = 900, 400                       # one still away at minute 600, one back since minute 400
away.mood, away.mood_until = "wary", 800
away.concern, away.concern_state = "the missing ledger", "active"
store.save_npc(away)
store.save_npc(back)

p1 = ws.player
p1.field["haste"] = {"until": 900, "tier": "novice"}              # a field power of the first character
p1.field["shadow"] = {"until": 300, "tier": "novice"}             # one of theirs already over
p1.road = {"id": "road_f922", "aid": {"who": away.id, "name": "a woman at the ford", "need": "her cart is stuck in the mud", "tier": "novice"}}
p1.heat = {"ashford": {"heat": 30, "day": 1}}                  # no open case: the engine's daily decay is its only end
store.save_player(p1)
p2 = simlib.copy_for_guest(p1, TWO)
p2.field, p2.road = {}, None
p2.character.name = "Second Walker"                                  # two names, so a fighter can be named for one of them
p2.room, p2.room_until = "guild_house", 1500                     # a rented room of the second's
p2.heat = {"harrowmoor": {"heat": 30, "day": 2, "open": True}}
store.save_player(p2, TWO)

ps = store.load_place("guild_house")
ps.locks.append(locks.make("the strongroom door", away.id, "ordinary", ps.locks))
store.save_place(ps)
state = store.load_world_state()
worldstate.add_effect(state, {"kind": "closed", "place": "guild_house", "value": 0, "until": 1000, "text": "shut for the audit", "cause": "audit"})
worldstate.add_effect(state, {"kind": "prices", "place": "guild_house", "value": 10, "until": 300, "cause": "old shortage"})
worldstate.add_effect(state, {"kind": "tolls", "place": "guild_house", "value": 5, "until": 600, "cause": "ends this very minute"})
store.save_world_state(state)

# the registry: a hire who is past, a hire still with them under a timed tag, a feature with timed states and a deadline
store.save_entity(Entity(ref="hire:old_tam", kind="hire", name="Tam", state="dead", owner=ONE))
store.save_entity(Entity(ref="hire:tam", kind="hire", name="Tam the second", state="with", owner=TWO, tags={"limping": 900, "shaken": 300}))
store.save_entity(Entity(ref="feature:well", kind="feature", name="the well", state="known", place="guild_house", deadline=1200,
                         data={"now": {"lit": 900, "dim": 300}}))

# a fight under way: the foe has a status, the player's fighter a buff
creature = ws.world.bestiary["awakened_shrub"]
foe = combat.fighter_from_creature(creature, 1, "normal", "e1", "awakened shrub", "near")
foe.hp = foe.max_hp = 600
ws.wildlife = (creature, [foe])
stub.plan = [{"kind": "attack", "target": "awakened shrub"}]
ws.turn("I attack the shrub.")
stub.plan = None
fight = ws.combat.fight if ws.combat else None
if fight is not None:
    effects.put_status(next(f for f in fight.fighters if f.id == "e1"), "slowed", 3)
    effects.put_status(fight.player, "stunned", 2)
    fight.fighters.append(combat.fighter_from_creature(creature, 1, "normal", back.id, back.name, "near"))     # (f1059) a person of the world fights by their own id
    effects.put_status(fight.fighters[-1], "slowed", 3)
    store.save_combat(ws.combat.to_json())
check("setup: a fight is under way with rows laid by the engine's writers", fight is not None and store.load_combat() is not None)

# a copy taken while the store is open: its -wal is waiting, and one fact is written after a checkpoint so that only the -wal holds it
store._db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
p1.field["marker"] = {"until": 950, "tier": "novice"}
store.save_player(p1)
live = Path(tempfile.mkdtemp(prefix="holds_wal_"))
for suffix in ("", "-wal"):
    src = Path(str(Path(store.root, "campaign.db")) + suffix)
    if src.exists():
        shutil.copyfile(src, live / ("campaign.db" + suffix))
check("setup: the second copy has a non-empty -wal", (live / "campaign.db-wal").exists() and (live / "campaign.db-wal").stat().st_size > 0)
SAVE = Path(tempfile.mkdtemp(prefix="holds_save_"))
root = Path(store.root)
game.close()
for p in root.iterdir():
    if p.is_file() and not p.name.endswith(("-wal", "-shm")):
        shutil.copyfile(p, SAVE / p.name)

# ---- 1. two characters, each with their own facts, apart
before = digests(SAVE)
code, rep, err = report(SAVE)
check("the tool reads the save (exit 0)", code == 0 and rep is not None, (code, err))
rep = rep or {"subjects": []}
check("a field power is the first character's, listed under theirs", "field.haste" in fields(rep, f"character:{ONE}"), fields(rep, f"character:{ONE}"))
check("a rented room is the second's, listed under theirs", {"room", "heat[harrowmoor]"} <= fields(rep, f"character:{TWO}"), fields(rep, f"character:{TWO}"))
check("the second's facts never appear under the first", not ({"room", "heat[harrowmoor]"} & fields(rep, f"character:{ONE}", "holds") | fields(rep, f"character:{ONE}", "ended") & {"room"}))
check("the first's facts never appear under the second", not any(f.startswith("field.") or f == "road.aid" for f in fields(rep, f"character:{TWO}") | fields(rep, f"character:{TWO}", "ended")))
only = report(SAVE, "--character", TWO)[1]
check("--character narrows to that character's own facts", only is not None and all(f["character"] == TWO or f["owner"] == f"character:{TWO}"
      for s in only["subjects"] for k in ("holds", "ended") for f in s[k]) and "room" in fields(only, f"character:{TWO}") and not facts(only, f"character:{ONE}"))
kinds = {s["kind"] for s in rep["subjects"]}
check("no owner is 'you' or a bare 'player'", kinds <= {"character", "npc", "place", "entity", "fight"} and all(s["owner"].partition(":")[2] for s in rep["subjects"])
      and not any(s["owner"] in ("you", "player") for s in rep["subjects"]), kinds)

# ---- 2. an end passed
check("a person away until a minute to come holds now", "away_until" in fields(rep, f"npc:{away.id}"))
check("a person back since minute 400 is not in 'holds'", "away_until" not in fields(rep, f"npc:{back.id}") and "away_until" in fields(rep, f"npc:{back.id}", "ended"),
      (fields(rep, f"npc:{back.id}"), fields(rep, f"npc:{back.id}", "ended")))
check("a mood and a concern hold, each under its person", {"mood", "concern"} <= fields(rep, f"npc:{away.id}"))
check("a field power over at minute 300 is ended, not held", "field.shadow" in fields(rep, f"character:{ONE}", "ended") and "field.shadow" not in fields(rep, f"character:{ONE}"))
late = report(SAVE, "--minute", 1200)[1]
check("--minute moves the reading: the away person is back at 1200", late["minute"] == 1200 and "away_until" in fields(late, f"npc:{away.id}", "ended")
      and "away_until" not in fields(late, f"npc:{away.id}"))
code, text, _ = run(SAVE)
check("text mode leaves the ended apart, --include-ended shows them marked", "(ended)" not in text and "(ended)" in run(SAVE, "--include-ended")[1])

# ---- 3. a lock, a world effect and a road hold, each under the right owner
check("a place's lock is listed under the place", any(f["field"].startswith("lock[") for f in facts(rep, "place:guild_house")))
eff = [f for f in facts(rep, "place:guild_house") if f["field"].startswith("effect[")]
check("a world effect row is listed once, under its place; the old one is ended", [f["field"] for f in eff] == ["effect[closed]"]
      and "effect[prices]" in fields(rep, "place:guild_house", "ended"), eff)
aid = [f for f in facts(rep, f"character:{ONE}") if f["field"] == "road.aid"]
check("the road hold is the first character's, naming the person in need", len(aid) == 1 and aid[0]["value"]["who"] == away.id and aid[0]["holder"] == f"npc:{away.id}", aid)
check("the second character holds no road hold", "road.aid" not in fields(rep, f"character:{TWO}"))
fl = [s for s in rep["subjects"] if s["kind"] == "fight"]
rows = [f for s in fl for f in s["holds"]]
check("a fight's effect rows are listed under the fight, matched to world ids", fl and any(f["fighter"] == "e1" and f["value"]["kind"] == "slowed" for f in rows)
      and any(f["fighter"] == ONE and f["world_owner"] == f"character:{ONE}" for f in rows), rows)
check("...and one who fights by the id the world has them under is that person", {f["world_owner"] for f in rows if f["fighter"] == back.id} == {f"npc:{back.id}"}
      and {f["world_owner"] for f in rows if f["fighter"] == "e1"} == {"none (a fighter of this fight only)"}, rows)

# ---- 4. the bytes are unchanged
wal_before = digests(live)
code, wrep, err = report(live)
bare = Path(tempfile.mkdtemp(prefix="holds_bare_"))
shutil.copyfile(live / "campaign.db", bare / "campaign.db")                       # the same database without its -wal
brep = report(bare)[1]
check("the database alone lacks field.marker, so the copy's reading came from its -wal", brep is not None and "field.marker" not in fields(brep, f"character:{ONE}"))
check("a copy with a non-empty -wal is read, and sees what the -wal holds", code == 0 and wrep is not None and "field.marker" in fields(wrep, f"character:{ONE}"), (code, err))
check("the -wal copy's bytes are unchanged and no -shm or other file appeared", digests(live) == wal_before and not (live / "campaign.db-shm").exists(), sorted(digests(live)))
check("a save named by a relative path reads the same", report(SAVE.name)[1] == rep)
check("a database file named directly reads the same", report(SAVE / "campaign.db")[1] == rep)
check("the save's bytes and files are as they were after every run (folder, relative path, file, --minute, --character)", digests(SAVE) == before,
      (sorted(digests(SAVE)), sorted(before)))

# ---- an end at the very minute, a heat that has decayed, the registry
check("a world effect whose until is the save's minute is ended, not holding", "effect[tolls]" in fields(rep, "place:guild_house", "ended")
      and "effect[tolls]" not in fields(rep, "place:guild_house"))
heat1 = [f for f in facts(rep, f"character:{ONE}") if f["field"] == "heat[ashford]"]
check("a stored heat still above 0 holds, with the figure the engine would give", len(heat1) == 1 and heat1[0]["value"]["heat_now"] == 30, heat1)
cold = report(SAVE, "--minute", 20000)[1]
check("a heat the daily decay has taken to 0 is ended at a later minute", "heat[ashford]" in fields(cold, f"character:{ONE}", "ended")
      and "heat[ashford]" not in fields(cold, f"character:{ONE}") and "heat[harrowmoor]" in fields(cold, f"character:{TWO}"), fields(cold, f"character:{ONE}"))
check("the registry: a hire past its final state is ended, one with them holds", "state" in fields(rep, "entity:hire:old_tam", "ended")
      and "state" not in fields(rep, "entity:hire:old_tam") and "state" in fields(rep, "entity:hire:tam"), (fields(rep, "entity:hire:old_tam"), fields(rep, "entity:hire:tam")))
check("a timed tag holds until its minute then is ended", "tags[limping]" in fields(rep, "entity:hire:tam") and "tags[shaken]" in fields(rep, "entity:hire:tam", "ended"),
      (fields(rep, "entity:hire:tam"), fields(rep, "entity:hire:tam", "ended")))
check("a part's 'now' states and a deadline are read the same way", {"now[lit]", "deadline"} <= fields(rep, "entity:feature:well") and "now[dim]" in fields(rep, "entity:feature:well", "ended"),
      (fields(rep, "entity:feature:well"), fields(rep, "entity:feature:well", "ended")))
check("an entity's owner is the character it is marked for (--character)", "state" in fields(report(SAVE, "--character", TWO)[1], "entity:hire:tam"))
no_rules = Path(tempfile.mkdtemp(prefix="holds_norules_"))
(no_rules / "tools").mkdir()
shutil.copyfile(TOOL, no_rules / "tools" / "holds_report.py")
p_ = subprocess.run([sys.executable, str(no_rules / "tools" / "holds_report.py"), str(SAVE), "--json"], capture_output=True, text=True, encoding="utf-8", cwd=tempfile.gettempdir())
nrep = json.loads(p_.stdout) if p_.returncode == 0 else {"absent": [], "notes": []}
check("with the rules files not at hand the report says so, in its own list, with the exact text", sorted(nrep.get("notes", [])) == sorted(
    ["lifecycles.yaml not readable, so every entity is listed as holding", "law.yaml not readable, so the stored heat is judged as it stands"]), nrep.get("notes"))
check("a rule note is not a missing table: no 'table absent' in it, and none in the absent list", not any("table absent" in n for n in nrep.get("notes", []))
      and nrep["absent"] == [], nrep)
p_txt = subprocess.run([sys.executable, str(no_rules / "tools" / "holds_report.py"), str(SAVE)], capture_output=True, text=True, encoding="utf-8", cwd=tempfile.gettempdir())
check("the text form prints each note once, without the table suffix", "note: lifecycles.yaml not readable, so every entity is listed as holding\n" in p_txt.stdout + "\n"
      and "table absent" not in p_txt.stdout, p_txt.stdout[:300])

# ---- a fight's first fighter is "player" whichever character it is; marks and allies, on an edited copy of the recording
check("setup: the two characters have different names", p1.character.name != p2.character.name, (p1.character.name, p2.character.name))


def fight_copy(edit):
    d = Path(tempfile.mkdtemp(prefix="holds_fight_"))
    shutil.copyfile(SAVE / "campaign.db", d / "campaign.db")
    c = sqlite3.connect(d / "campaign.db")
    body = json.loads(c.execute("SELECT json FROM kv WHERE key='combat'").fetchone()[0])
    edit(body["fight"])
    c.execute("UPDATE kv SET json=? WHERE key='combat'", (json.dumps(body),))
    c.commit()
    c.close()
    return d


def rows_of(rep):
    return [f for s in rep["subjects"] if s["kind"] == "fight" for f in s["holds"]]


def second_leads(fight):
    first = next(f for f in fight["fighters"] if f["identity"]["id"] == "player")
    first["identity"]["name"] = p2.character.name                             # the fight was begun by the second character
    ghost = json.loads(json.dumps(first))
    ghost["identity"].update(id="ally_tam", name="Tam", side="ally")
    lost = json.loads(json.dumps(first))
    lost["identity"].update(id="ally_nobody", name="Nobody", side="ally")
    for f in (ghost, lost):
        f.setdefault("carried", {}).setdefault("effects", []).append({"id": "status:marked", "kind": "status", "slot": "marked", "source": "", "left": 2, "until": 0})
    fight["fighters"] += [ghost, lost]
    fight["round"] = 5
    fight["effects"] = [{"id": "m_old", "kind": "mark", "until": 2}, {"id": "m_live", "kind": "mark", "until": 9}, {"id": "m_open", "kind": "mark"}]


fc = fight_copy(second_leads)
frep = report(fc)[1]
fr = rows_of(frep)
lead = [f for f in fr if f["fighter"] == "player" and f["field"].startswith("effect[")]
check("the first player fighter is the character it is named for, not the one whose id is 'player'", lead and all(f["world_owner"] == f"character:{TWO}" for f in lead), lead)
by = {f["fighter"]: f["world_owner"] for f in fr if f["field"].startswith("effect[")}
check("an ally with a hire row is that hire; one with none is said to have none, not given a kind",
      by.get("ally_tam") == "entity:hire:tam" and "no hire or companion entity" in by.get("ally_nobody", "") and not by["ally_nobody"].startswith("companion:"), by)
check("a fight's own marks end with their round, like the fighters' rows", {"mark[m_live]", "mark[m_open]"} <= {f["field"] for f in fr}
      and "mark[m_old]" not in {f["field"] for f in fr}
      and any(f["field"] == "mark[m_old]" for s in frep["subjects"] for f in s["ended"]))
fc2 = fight_copy(lambda fight: next(f for f in fight["fighters"] if f["identity"]["id"] == "player")["identity"].update(name="Nobody At All"))
r2 = [f for f in rows_of(report(fc2)[1]) if f["fighter"] == "player" and f["field"].startswith("effect[")]
check("a first fighter the row cannot settle is said so, not pinned on a character", r2 and all(f["world_owner"].startswith("first player fighter") for f in r2), r2)

# ---- a row of a shape the tool does not know, and the older kv row of one character
shaped = Path(tempfile.mkdtemp(prefix="holds_shape_"))
shutil.copyfile(SAVE / "campaign.db", shaped / "campaign.db")
c = sqlite3.connect(shaped / "campaign.db")
c.execute("UPDATE players SET json=json_set(json, '$.heat', json('[1]'))")
c.commit()
c.close()
code, _, err = run(shaped)
check("a row of an unexpected shape exits 2 with a plain line, no traceback", code == 2 and err.strip() and "Traceback" not in err, (code, err))

# ---- a kept recording: the goldens' start.db are databases
kept = Path("data/replay/sessions/stub_short").resolve()
kept_before = digests(kept)
code, krep, err = report(kept / "start.db")
check("a kept recording's start.db is read, subjects listed", code == 0 and krep is not None and krep["subjects"], (code, err[:200]))
check("the kept recording's folder is byte for byte as it was", digests(kept) == kept_before)

# ---- 5. refusals write nothing
empty = Path(tempfile.mkdtemp(prefix="holds_none_"))
code, _, err = run(empty)
check("a missing database exits 2 with a plain message", code == 2 and err.strip() and "Traceback" not in err, (code, err))
check("and writes nothing in the folder", list(empty.iterdir()) == [])
journaled = Path(tempfile.mkdtemp(prefix="holds_jrn_"))
shutil.copyfile(SAVE / "campaign.db", journaled / "campaign.db")
(journaled / "campaign.db-journal").write_bytes(b"\x00" * 512)
jb = digests(journaled)
code, _, err = run(journaled)
check("a non-empty rollback journal exits 2 with a plain message", code == 2 and err.strip() and "Traceback" not in err, (code, err))
check("and writes nothing", digests(journaled) == jb)
odd = Path(tempfile.mkdtemp(prefix="holds_odd_"))
c = sqlite3.connect(odd / "campaign.db")
c.execute("CREATE TABLE kv (key TEXT PRIMARY KEY, json TEXT)")
c.commit()
c.close()
ob = digests(odd)
code, _, err = run(odd)
check("a schema it does not know names the absent table and exits 2", code == 2 and "places" in err and "Traceback" not in err, (code, err))
check("and writes nothing", digests(odd) == ob)
code, _, err = run()
check("no save given is refused: there is no default save", code != 0)

# ---- an older save: the tables it has not yet are reported absent, not crashed on
old = Path(tempfile.mkdtemp(prefix="holds_old_"))
shutil.copyfile(SAVE / "campaign.db", old / "campaign.db")
c = sqlite3.connect(old / "campaign.db")
c.execute("PRAGMA journal_mode=DELETE")
for t in ("players", "entities", "effects"):
    c.execute(f'DROP TABLE "{t}"')
c.execute("INSERT OR REPLACE INTO kv (key, json) VALUES ('player', ?)", (json.dumps({"character": {"id": "elder", "name": "Elder"}, "location": "guild_house",
                                                                                      "field": {"haste": {"until": 900}}}),))
c.commit()
c.close()
code, orep, err = report(old)
check("a save without players, entities and effects tables is reported 'table absent' for each", code == 0 and orep is not None
      and sorted(orep["absent"]) == ["effects: table absent", "entities: table absent", "players: table absent"], (code, err, orep and orep["absent"]))
check("the older kv row of one character is read under their own id", "field.haste" in fields(orep, "character:elder"), orep and [s["owner"] for s in orep["subjects"]])

# ---- 6. the tool opens no store
src = TOOL.read_text("utf-8")
mods = subprocess.run([sys.executable, "-c", "import sys, runpy; runpy.run_path(r'%s', run_name='probe'); "
                       "print(sorted(n for n in sys.modules if n.split('.')[0] in ('storage', 'engine', 'scenes', 'core', 'simlib')))" % TOOL],
                      capture_output=True, text=True, cwd=tempfile.gettempdir())
check("the tool, loaded, has imported nothing of storage, engine, scenes or core", mods.returncode == 0 and mods.stdout.strip() == "[]", (mods.stdout, mods.stderr[-200:]))
check("its source has no import of storage, engine, scenes or core", not re.search(r"^\s*(from|import)\s+(storage|engine|scenes|core)\b", src, re.M))

for d in (SAVE, live, empty, journaled, odd, old, bare, no_rules, fc, fc2, shaped):
    shutil.rmtree(d, True)
if bad:
    print("FAILED:", bad, file=sys.__stdout__)
    sys.exit(1)
print("all ok", file=sys.__stdout__)
