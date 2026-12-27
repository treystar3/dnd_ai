"""The save's version, and how an older save is brought up to date.

The rules: a new database is created at the baseline schema (storage.campaign.SCHEMA_V1) and nothing else; every change to the schema or
to what a record means after that is a step here, and only here, so an old database is never half-shaped by the current schema before its
own steps run. PRAGMA user_version says which steps a database has had; open_or_create() runs the rest in order, each in its own
transaction, after taking a backup of the database as it was. A save from a newer build than this one is refused (SaveTooNew), and so
is one a step fails on (SaveNotMigrated, f640: the step's writes are taken back and the save is left at the last step that stood). Add a step
whenever a record changes shape or meaning (a new table, an index, a renamed field, a value that now means something else); a default on a
pydantic field covers a field that is merely new.

Each step is (version, description, function(store)). The function sees the store as it is and may read and write anything, including
DDL through store.execute()."""
from __future__ import annotations

from storage import input_outcomes


def _v1_initial(store) -> None:
    """The first database layout. Nothing to change: records imported from the file layout are already in this shape."""


def _v2_memory_rows(store) -> None:
    """What people remember moves out of their records into npc_memory rows (a record carries only a window from then on), and the event
    journal table is created."""
    from storage.campaign import SCHEMA_V2
    from npc.models import NPC
    for stmt in [s.strip() for s in SCHEMA_V2.split(";") if s.strip()]:
        store.execute(stmt)
    rows = store._db.execute("SELECT id, json FROM npcs").fetchall()
    for i, j in rows:
        n = NPC.model_validate_json(j)
        for m in n.memories:
            m.id = None
        store.save_npc(n)


def _v3_battlefield(store) -> None:
    """Combat moved from range bands to the battlefield (zones, rows, engagement). A fight saved mid-round under the old model cannot
    be carried over, so it is discarded and the player resumes outside it; everything else is untouched."""
    store.save_combat(None)


def _v4_meravia(store) -> None:
    """The world was renamed: Rivia was a placeholder, and the world is Meravia. What the model wrote into a save under the old name -
    people's memories and moods, the journal, the narration kept for the recap, thread and news lines, the player's own record - is
    carried over to the new one, so nobody in an old campaign still speaks of a land that is no longer called that. Whole words only:
    'trivial' is not touched."""
    import re
    word, upper = re.compile(r"\bRivia\b"), re.compile(r"\bRIVIA\b")

    def fix(v):
        return upper.sub("MERAVIA", word.sub("Meravia", v)) if isinstance(v, str) and v else v
    for table, key, cols in (("kv", "key", ("json",)), ("places", "id", ("json",)), ("npcs", "id", ("json", "motive", "mood")),
                             ("npc_memory", "id", ("text",)), ("event_log", "seq", ("text", "data", "action"))):
        if not store._db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone():
            continue
        found = store._db.execute(f"SELECT {key}, {', '.join(cols)} FROM {table} WHERE "
                                  + " OR ".join(f"{c} LIKE '%rivia%'" for c in cols)).fetchall()
        for row in found:
            new = [fix(v) for v in row[1:]]
            if new != list(row[1:]):
                store.execute(f"UPDATE {table} SET {', '.join(f'{c} = ?' for c in cols)} WHERE {key} = ?", (*new, row[0]))


def _v5_lethoria(store) -> None:
    """The capital was renamed: Valecourt is Lethoria. Unlike the world's name (v4), the capital's name is also an id - the city and
    the places inside it (lethoria_guild, lethoria_palace...), the knowledge group of its people, its lore facts, a home there - so
    every text column of every table is carried over, ids and index columns included: where the player stands, where people live,
    what they know, whose memories are whose, the journal's actors and targets, what the model wrote. Whole words only; a prefix of
    an id ('valecourt_guild', 'home_valecourt') counts as a word."""
    import re
    rules = ((re.compile(r"(?<![A-Za-z])Valecourt(?![a-z])"), "Lethoria"), (re.compile(r"(?<![A-Za-z])valecourt(?![a-z])"), "lethoria"),
             (re.compile(r"VALECOURT"), "LETHORIA"))

    def fix(v):
        if not isinstance(v, str) or not v:
            return v
        for rx, to in rules:
            v = rx.sub(to, v)
        return v
    tables = [r[0] for r in store._db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")]
    for table in tables:
        cols = [r[1] for r in store._db.execute(f"PRAGMA table_info({table})") if (r[2] or "").upper() == "TEXT"]
        if not cols:
            continue
        found = store._db.execute(f"SELECT rowid, {', '.join(cols)} FROM {table} WHERE "          # LIKE ignores case, so every form is found
                                  + " OR ".join(f"{c} LIKE '%valecourt%'" for c in cols)).fetchall()
        for row in found:
            new = [fix(v) for v in row[1:]]
            if new != list(row[1:]):
                store.execute(f"UPDATE {table} SET {', '.join(f'{c} = ?' for c in cols)} WHERE rowid = ?", (*new, row[0]))


def _v6_maren_voice(store) -> None:
    """(f374) Maren, once the lesson is over, is a person written by hand: her record takes her own personality, voice and rank and a
    speech profile with no drawn habits (engine/voices.py own), replacing the townsperson's voice kit an older build drew for her, with
    lines she has said to this player or, when there are few, lines written in her voice. A save where she is not yet a person of the
    world is untouched."""
    if not store.npc_exists("maren"):
        return
    import re
    from engine import mentor, voices
    player = store.load_player() if store.player_exists() else None     # (f747) a record that does not read stops the step
    npc, written = store.load_npc("maren"), mentor.M["npc"]
    npc.personality, npc.voice, npc.rank = " ".join(written["personality"].split()), written["voice"], written.get("rank", "")
    said = [" ".join(t.split()) for who, t in (player.mentor.get("chat", ()) if player else ()) if who == "Maren"]
    said = [t for t in said if "#" not in t and not re.search(r"(?<![A-Za-z])'[^']{3,60}'(?![A-Za-z])", t) and 8 <= len(t.split()) <= 45]   # not a command taught
    npc.speech = voices.own(said[-4:] + [s for s in written.get("samples", ()) if s not in said])
    store.save_npc(npc)


def _v7_maren_moves_on(store) -> None:
    """(f382) Maren no longer waits at the guild hall once the lesson is over: she has left Parth on the capital's work. A save where she
    was made a person of the world by an older build (f374 to f381) has her taken out of the hall's residents and marked gone. (f1058) In
    lines of its own: what anyone's leaving ties off now (engine/pulse.py leave_town) is in the registry, which comes with v9."""
    if not store.npc_exists("maren"):
        return
    from engine import mentor, pulse
    from world.loader import authored                 # (f451) the one parse of the written world, never a second
    npc = store.load_npc("maren")
    if npc.gone:
        return
    npc.gone = mentor.M["npc"]["gone"]
    store.save_npc(npc)
    stood = store.load_place(npc.location)
    if npc.id in stood.residents:
        stood.residents.remove(npc.id)
        store.save_place(stood)
    minutes = getattr(store.meta, "minutes", 0) or 0
    pulse.journal_gone(store, npc, npc.gone, minutes, dead=False)
    state = store.load_world_state()
    pulse.add_news(state, mentor.M["npc"]["news"], pulse.town_of(authored(), mentor.M["gate"]["place"]), minutes, ["everyone"])
    store.save_world_state(state)


def _v8_hire_pronouns(store) -> None:
    """(f385) Every hire keeps she or he: the roster drew a gender with each name and never kept it, so the narrator called one hire she,
    he and they in one fight. An older save's hires get theirs back from their week's roster, drawn again (engine/party.py pronoun_of);
    a tamed companion gets one once."""
    if not store.player_exists():                     # (f747) no player is nothing to do; a record that does not read stops the step
        return
    player = store.load_player()
    from engine import party
    for m in player.party:
        party.pronoun_of(m, store.meta.seed, player.party_used)
    for c in player.character.companions:
        party.companion_pronoun(c)
    store.save_player(player)


def _v9_entities(store) -> None:
    """(f392) The registry. Nothing is moved into it: what it keeps is registered as it happens (engine/entities.py), and an older save
    simply starts with it empty."""
    from storage.campaign import SCHEMA_V3
    for stmt in [s.strip() for s in SCHEMA_V3.split(";") if s.strip()]:
        store.execute(stmt)


def typed_memory(store) -> None:
    """(f478) npc_memory's typed columns and their indexes: added by v10 to an older save, and made with a new one (storage/campaign.py)."""
    for col, ddl in (("subject", "TEXT NOT NULL DEFAULT ''"), ("source", "TEXT NOT NULL DEFAULT ''"), ("about", "TEXT NOT NULL DEFAULT ''"),
                     ("minute", "INTEGER NOT NULL DEFAULT -1"), ("times", "INTEGER NOT NULL DEFAULT 1"),
                     ("state", "TEXT NOT NULL DEFAULT ''")):                     # (f483) a knows row's: held, or told:<character ids>
        have = {r[1] for r in store._db.execute("PRAGMA table_info(npc_memory)").fetchall()}
        if col not in have:
            store._db.execute(f"ALTER TABLE npc_memory ADD COLUMN {col} {ddl}")
    store._db.execute("CREATE INDEX IF NOT EXISTS npc_memory_kind ON npc_memory (npc_id, kind, minute)")
    store._db.execute("CREATE INDEX IF NOT EXISTS npc_memory_subject ON npc_memory (npc_id, subject)")


def _v10_memory_kinds(store) -> None:
    """(f478) What people remember, typed: each row says what it is (experienced, witnessed, noticed, heard, told, own_life...), whom it
    is about (subject), who said it (source), what it is about (about, so a repeat counts up) and when to the minute. Old rows are typed
    the least-work way (GOALS.md S8): "(my own life) " rows become own_life with the prefix stripped (it was machinery in the text); a
    row the world wrote with no turn (turn -1) is about no one: an anchor's "I dealt with ... myself" is their own life, a disaster
    lived through is experienced; every other row was something the player did, experienced, about the player."""
    typed_memory(store)
    store.execute("UPDATE npc_memory SET kind = 'own_life', subject = '', text = substr(text, 15) WHERE text LIKE '(my own life) %'")
    store.execute("UPDATE npc_memory SET kind = 'own_life', subject = '' WHERE kind = 'event' AND turn = -1 AND text LIKE 'I dealt with %'")
    store.execute("UPDATE npc_memory SET kind = 'experienced', subject = '' WHERE kind = 'event' AND turn = -1")
    store.execute("UPDATE npc_memory SET kind = 'experienced', subject = 'player' WHERE kind = 'event'")


def _v11_hire_memories(store) -> None:
    """(f479) A hire's memories leave the player's record for rows under hire:<id>, typed as a townsperson's are: what they lived with
    the player experienced, a fact the player told them told (by the player), weight as importance, key as about, count as times. Each
    keeps its stamped day. The record then carries only the window the party reads, rebuilt from the rows when the player is loaded."""
    import json
    from engine import memory
    raw = store._kv_text("player")
    if not raw:
        return
    body = json.loads(raw)
    for m in body.get("party") or []:
        if not m.get("id"):
            continue
        for x in m.get("memories") or []:
            r = memory.hire_row(x, "player")             # (f630) the one character an older save had
            store._db.execute("INSERT INTO npc_memory (npc_id, day, turn, kind, importance, text, subject, source, about, minute, times) "
                              "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (f"hire:{m['id']}", r["day"], r["turn"], r["kind"], r["importance"],
                                                                         r["text"], r["subject"], r["source"], r["about"], r["minute"], r["times"]))
        m.pop("memories", None)
    store._db.execute("UPDATE kv SET json = ? WHERE key = 'player'", (json.dumps(body, ensure_ascii=False),))


def _v12_regard(store) -> None:
    """(f480) A person's view of the player becomes their view of one character, by id: trust, met, the name they were given and whether
    they know theirs, when they last spoke, the journal's note, Easy Company and who named them first leave the record's top level for
    regard["player"] (npc/models.py legacy_regard: only what differs from a new acquaintance's, so a person nobody met keeps none). The
    index columns are unchanged: with one character they hold that character's view."""
    import json
    from npc.models import legacy_regard
    for nid, raw in store._db.execute("SELECT id, json FROM npcs ORDER BY id").fetchall():
        body = json.loads(raw)
        moved = legacy_regard(body)
        if moved is not body:
            moved.setdefault("regard", {})                          # as save_npc writes it: every record carries its views, none or some
            store._db.execute("UPDATE npcs SET json = ? WHERE id = ?", (json.dumps(moved, ensure_ascii=False), nid))


def _v13_offers(store) -> None:
    """(f481) A person's standing work offer and request leave their record for the registry: each an offer (data/rules/lifecycles.yaml),
    from them to the one character there was then, still offered (an old work offer's hour is gone: GOALS.md S2, nothing ends by age; the
    world withdraws it for a reason on the next line if the day is over or the player has left the town). The ids are fixed by the person
    and the family, so the step is the same every time it runs."""
    import json
    from core.models import Entity
    for nid, raw in store._db.execute("SELECT id, json FROM npcs ORDER BY id").fetchall():
        body = json.loads(raw)
        work, ask = body.pop("work_offer", None), body.pop("quest_offer", None)
        for fam, terms, title in (("work", work, (work or {}).get("task", "")), ("request", ask, (ask or {}).get("title", ""))):
            if not terms:
                continue
            t = {k: v for k, v in dict(terms).items() if k != "until"}
            e = Entity(ref=f"obl:{nid}:{fam}", kind="offer", name=str(title)[:120], state="offered", since=0, owner="player", links={"npc": nid},
                       data={"family": fam, "with": "player", "title": str(title), "terms": t, "key": f"{fam}:{nid}"},
                       history=[[0, "", "offered", "brought forward from an older save"]])
            store._db.execute("INSERT OR REPLACE INTO entities (ref, kind, state, place, owner, deadline, json) VALUES (?, ?, ?, ?, ?, ?, ?)",
                              (e.ref, e.kind, e.state, e.place, e.owner, 0, e.model_dump_json()))
        if work is not None or ask is not None or "work_offer" in raw or "quest_offer" in raw:
            store._db.execute("UPDATE npcs SET json = ? WHERE id = ?", (json.dumps(body, ensure_ascii=False), nid))


def _v14_knows(store) -> None:
    """(f483) What a person knows of a matter becomes their own: npc_memory gains its state column (typed_memory), and every clue held
    in a matter still open becomes a knows row of its holder's (about thread:<id>:<n>, from themselves, held, or told:player when its
    words were found), dated when the matter opened. A clue whose holder is gone from the save is left to the matter."""
    import json
    typed_memory(store)
    raw = store._kv_text("world_state")
    if not raw:
        return
    from engine import clock
    have = {r[0] for r in store._db.execute("SELECT id FROM npcs").fetchall()}
    for th in json.loads(raw).get("threads") or []:
        if th.get("status") != "active":
            continue
        t = int(th.get("opened", th.get("made", 0)) or 0)
        for i, c in enumerate(th.get("clues") or []):
            nid, about = c.get("npc") or "", f"thread:{th.get('id')}:{i}"
            if nid not in have or store._db.execute("SELECT 1 FROM npc_memory WHERE npc_id = ? AND kind = 'knows' AND about = ? AND forgotten = 0",
                                                    (nid, about)).fetchone():
                continue
            store._db.execute("INSERT INTO npc_memory (npc_id, day, turn, kind, importance, text, subject, source, about, minute, times, state) "
                              "VALUES (?, ?, -1, 'knows', 2, ?, '', 'self', ?, ?, 1, ?)",
                              (nid, clock.day(t), str(c.get("text", "")), about, t, "told:player" if c.get("found") else "held"))


def _v15_effect_rows(store) -> None:
    """(f507) A fight's statuses, buffs, curses and ground effects became rows of the fight's own record (engine/effects.py), and a
    fight row of another shape is refused rather than read in part. A fight saved mid-round under the old shape is let go of, as v3
    did, and a notice left that the next load tells once (failures.yaml fight_let_go): the fight is lost, never the game."""
    store.let_fight_go()


def _v16_world_count(store) -> None:
    """(f547's fifth and sixth reviews) The world keeps its own count of what happens (engine/deeds.py tick): every deed is numbered,
    and each person of a situation keeps how far they have answered each character (answered_seq). An older save's deeds are numbered
    in ledger order; a person's answered point is the last deed before the minute they took the stance they hold, as that save read it
    then; a way's marks (kept safe, told, trusted) are placed by their minute where they carry one, else as the latest."""
    import json
    raw = store._kv_text("world_state")
    if not raw:
        return
    state = json.loads(raw)
    rows = state.get("deeds") or []
    n = int(state.get("seq") or 0)
    for d in rows:
        if d.get("seq") is None:
            n += 1
            d["seq"] = n
    state["seq"] = max(n, max((int(d.get("seq") or 0) for d in rows), default=0))

    def before(minute: int) -> int:
        return max((int(d["seq"]) for d in rows if int(d.get("minute") or 0) < minute), default=0)
    for th in state.get("threads") or []:
        for a in th.get("parts") or []:
            if a.get("kind") == "person" and a.get("willing_at") and not a.get("answered_seq"):
                a["answered_seq"] = {b: before(int(t)) for b, t in a["willing_at"].items()}
        for p in th.get("paths") or []:
            if p.get("protected") and p.get("protected_seq") is None:
                p["protected_seq"] = before(int(p.get("protected_at") or 0) + 1) if p.get("protected_at") is not None else state["seq"]
            for need in ("told", "trusted"):
                if p.get(need) and p.get(f"{need}_seq") is None:
                    p[f"{need}_seq"] = state["seq"]
    store._put("world_state", json.dumps(state))


def _v17_tables(store) -> None:
    """(f640) The world's four lists and the player's record leave the small table for tables of their own (storage/worldtables.py,
    storage/playerstable.py): each list's items become rows in the list's order, the record moves as it was, and the store reads
    and writes the tables from here on."""
    from storage import playerstable, worldtables
    worldtables.adopt(store)
    playerstable.adopt(store)


def _v18_maren_talked(store) -> None:
    """(f840) Maren's mark `last_voice` (she had spoken last) gives way to one of the player's own talk to her:
    the old mark is dropped from every character's record and the new one starts unset, so nothing she said of her own accord is read
    as the player's talk. No player, a record with no mentor, or a second run: nothing to do."""
    import json
    for who in store._players.ids():
        text = store._players.text(who)
        body = json.loads(text) if text else None
        if isinstance(body, dict) and isinstance(body.get("mentor"), dict) and "last_voice" in body["mentor"]:
            body["mentor"].pop("last_voice")
            store._players.put(body, who)


def _v19_maren_approach(store) -> None:
    """(f859) Her meeting is one approach that holds no question: an open question of hers is cleared, a character at the old stages
    `invite` or `sign` is at `met` (the signing then moves them on as it does from `met`), and the keys only those stages kept (`since`,
    `walked_off`) are dropped. A second run: nothing to do."""
    import json
    asked = store.load_question() or {}
    if asked.get("kind") == "mentor":
        store.clear_question()
    for who in store._players.ids():
        text = store._players.text(who)
        body = json.loads(text) if text else None
        m = body.get("mentor") if isinstance(body, dict) else None
        if not isinstance(m, dict):
            continue
        was = dict(m)
        if m.get("stage") in ("invite", "sign"):
            m["stage"] = "met"
        for k in ("since", "walked_off"):
            m.pop(k, None)
        if m != was:
            store._players.put(body, who)


def _v20_maren_board(store) -> None:
    """(f862) At `board` her record stands at the hall, and the old flow carries her only from the taking: for every character at
    `board`, a party row of hers (the old lesson had her hired there) is dropped, so her record is not stood beside it, and the keys only
    her reminder kept (`reminded`, `waited`, `waited_at`) go. The taking puts the row back, as it always did. A character at any other
    stage, or a second run: nothing to do."""
    import json
    for who in store._players.ids():
        text = store._players.text(who)
        body = json.loads(text) if text else None
        m = body.get("mentor") if isinstance(body, dict) else None
        if not isinstance(m, dict) or m.get("stage") != "board":
            continue
        was = json.dumps(body, sort_keys=True)
        for k in ("reminded", "waited", "waited_at"):
            m.pop(k, None)
        body["party"] = [x for x in (body.get("party") or []) if not (isinstance(x, dict) and x.get("story") == "maren")]
        if json.dumps(body, sort_keys=True) != was:
            store._players.put(body, who)


def _v21_input_outcomes(store) -> None:
    input_outcomes.install(store)


def _v22_posting_title(store) -> None:
    """(f867) Her posting's title no longer names her: the old closing " (with <a name>)" is struck from the stored posting on a
    character's record, from a held contract marked `mentor`, and from the open contract obligation made for it (its name and its
    title). Nothing else is read or changed (journal lines stay as they were); a second run finds nothing to strike."""
    import json
    import re
    tail = re.compile(r" \(with [^()]+\)$")                    # the old form itself: no read of today's data, which may rename her

    def struck(title):
        return tail.sub("", title) if isinstance(title, str) else title
    hers = set()                                              # the ids of the held contracts marked `mentor`: her obligation is the one that holds one
    for who in store._players.ids():
        text = store._players.text(who)
        body = json.loads(text) if text else None
        if not isinstance(body, dict):
            continue
        was = json.dumps(body, sort_keys=True)
        post = (body.get("mentor") or {}).get("posting") if isinstance(body.get("mentor"), dict) else None
        for q in [post] + list(body.get("quests") or []):
            if isinstance(q, dict) and q.get("mentor"):
                if "title" in q:
                    q["title"] = struck(q["title"])
                hers.add(str(q.get("id")))
        if json.dumps(body, sort_keys=True) != was:
            store._players.put(body, who)
    for ref, raw in store._db.execute("SELECT ref, json FROM entities WHERE kind = 'obligation'").fetchall():
        e = json.loads(raw)
        d = e.get("data") or {}
        if d.get("family") != "contract" or str((d.get("terms") or {}).get("quest")) not in hers:
            continue
        name, title = struck(e.get("name")), struck(d.get("title"))
        if (name, title) != (e.get("name"), d.get("title")):
            e["name"], d["title"] = name, title
            store._db.execute("UPDATE entities SET json = ? WHERE ref = ?", (json.dumps(e, ensure_ascii=False), ref))


# (f1056) what the old lesson kept on the character, and nothing after it reads
OLD_LESSON = ("briefed", "found", "chat", "spoke_at", "said", "opened", "troll", "spared_wolves", "convo", "since_gesture", "talked_to_her")


def _v23_maren_goes_along(store) -> None:
    """(f1056) She goes along as herself (docs/design/87, "Older saves"). In the middle of the old lesson she was a row in the character's
    party and her record stood in no place: the row goes, and she stands beside them and goes along by a row of her own, in a fight as
    out of one; of two characters at it, with the first. One whose party a death let go in the middle of it has no such row: she waits for
    them at the guild house. What she has handed over is marked, so that it is not handed over twice. Who had her name by the old lesson's
    own mark (`introduced`) has it by her record, at any step. Her traits and what is on her mind are as she is written, where they had been
    rolled, and standing in the town she has the days there that a meeting gives her. What a character told her in a lesson that is not over
    is hers to remember, as the old end of it kept it: the first four things. With her gone only the party's row goes, and what the old
    lesson kept for itself. A save from before f857 has no record of her: where a character has met her it gets here the one its opening
    would have made."""
    import json
    from core.models import Entity
    from engine import along, circumstance, clock, memory, mentor, pulse, regard
    from npc import authored
    from world.loader import authored as world
    minute = store.meta.minutes
    beats = json.loads(store.load_combat() or "{}").get("fight", {}).get("mentor_beats", [])
    given = ["draught", *(i for beat, i in (("floor", "second"), ("hurt", "hers")) if beat in beats)]
    walks = store.load_entity("goes_along:maren") is not None
    # by id, in the order they were first saved: whether they have her name; how she goes along, and where she stands; what they told her
    met, hunts, told = {}, {}, {}
    for who in store._players.ids():
        text = store._players.text(who)
        body = json.loads(text) if text else {}
        me, lesson = (body.get("character") or {}).get("id", who), body.get("mentor") or {}
        party, named = body.get("party") or [], bool(lesson.get("introduced"))
        others = [x for x in party if not (isinstance(x, dict) and x.get("story") == "maren")]
        if lesson.get("stage") != "done" and any(key in lesson for key in OLD_LESSON):
            told[me] = [t for by, t in lesson.get("chat", []) if by == "Player" and t.strip()][:4]
            body["mentor"] = {k: v for k, v in lesson.items() if k not in OLD_LESSON}
            store._players.put(body, who)
        if named or told.get(me) or len(others) < len(party):
            met[me] = named
        if len(others) == len(party):
            if lesson.get("stage") in mentor.WALKS and not walks:
                hunts[me] = ("waiting", "guild_house")
            continue
        hunts[me] = ("along", body["location"])
        body["party"] = others
        if not others:
            body["party_mode"] = "with"                       # as when the last of a party leaves it (services/party.py dismiss)
        body["mentor"].update(at=body["location"], given=given)      # they stand there already: the opening is no arrival
        store._players.put(body, who)
    block, kept = mentor.M["npc"], store.npc_exists("maren")
    if not (met or kept):
        return
    her = store.load_npc("maren") if kept else authored.make(block, world())
    if her.gone:
        return
    for who, named in met.items():
        seen = regard.own(her, who)
        seen.met, seen.name_known = True, seen.name_known or named
    for who, words in told.items():
        for t in words:
            memory.keep(her, f"{{them}} told me: {t[:160]}", day=clock.day(minute), minute=minute, turn=store.meta.turn, kind="told", subject=who, source=who)
    her.traits = list(block["traits"])
    circumstance.set_concern(her, block["concern"], "written")
    if her.location and her.id not in along.held(store) and any(seen.met for seen in her.regard.values()):
        pulse.stay_for(her, mentor.M["stays"]["met"], minute)
    store.save_npc(her)
    if not hunts:
        return
    who = min(hunts, key=lambda me: hunts[me][0] != "along")
    state, place = hunts[who]
    pulse.move_npc(store, her, place)
    store.save_entity(Entity(ref="goes_along:maren", kind="goes_along", name=her.name, pronoun="she", people=her.people, state=state, since=minute,
                             place=place, owner=who, links={"npc": "maren"}, data={"range": ["parth", "greywood"], "set_down": "guild_house"},
                             history=[[minute, "", state, "brought forward from an older save"]]))


MIGRATIONS: list[tuple[int, str, callable]] = [
    (1, "one SQLite file per campaign, with an index over people", _v1_initial),
    (2, "memories as rows (npc_memory) with a window on the record; the event journal", _v2_memory_rows),
    (3, "combat on the battlefield (zones, rows, engagement); a fight in progress under range bands is discarded", _v3_battlefield),
    (4, "the world renamed from Rivia to Meravia in everything the model wrote into the save", _v4_meravia),
    (5, "the capital renamed from Valecourt to Lethoria, its ids with it", _v5_lethoria),
    (6, "Maren after the lesson keeps the voice she was written with", _v6_maren_voice),
    (7, "Maren leaves Parth once the lesson is over, on the capital's work", _v7_maren_moves_on),
    (8, "every hire keeps the pronoun they were drawn with", _v8_hire_pronouns),
    (9, "the registry of who someone is and what has become of them", _v9_entities),
    (10, "memories typed: what each is, whom it is about, who said it, what it is about, and when", _v10_memory_kinds),   # (f478)
    (11, "a hire's memories as rows of their own, the player's record carrying only the window", _v11_hire_memories),      # (f479)
    (12, "a person's view of the player kept as their view of one character, by id", _v12_regard),                          # (f480)
    (13, "work offered and requests made kept as offers that end for a reason", _v13_offers),                               # (f481)
    (14, "what a person knows of a matter kept as their own, past the matter's end", _v14_knows),                          # (f483)
    (15, "a fight's statuses, buffs, curses and ground as rows of its record; a fight saved under the old shape is let go", _v15_effect_rows),   # (f507)
    (16, "the world's own count of what happens: deeds numbered, and how far each person has answered each character", _v16_world_count),   # (f547)
    (17, "the world's matters, deeds, news and effects, and the player's record, kept in tables of their own", _v17_tables),   # (f640)
    (18, "Maren's older mark last_voice is dropped from every player's mentor record; the player's talk to her is a mark of its own, "
         "and starts unset", _v18_maren_talked),   # (f840)
    (19, "Maren's meeting holds no question: hers is cleared, the stages invite and sign are met, and their keys go", _v19_maren_approach),   # (f859)
    (20, "a character waiting to take Maren's hunt has her party row and her reminder's keys dropped: she stands at the hall", _v20_maren_board),   # (f862)
    (21, "each character keeps the outcomes of their recent screen inputs", _v21_input_outcomes),   # (c138)
    (22, "Maren's posting, the contract held for it and its obligation lose the old '(with her name)' from their title", _v22_posting_title),   # (f867)
    (23, "Maren is no longer a row in the party of a character on her hunt: she stands beside them and goes along", _v23_maren_goes_along),   # (f1056)
]

CURRENT = MIGRATIONS[-1][0]
TABLED = 17                 # (f640) the step that moves the world and the player into their tables


def in_rows(store) -> None:
    """(f640) A save from before the tables is read where it kept them, the world's row and the player's, until its step moves
    them: the older steps that read or write either (v6, v7, v8) go through the store as they always did."""
    from storage.playerstable import RowPlayers
    from storage.worldrow import RowWorld
    store._world, store._players = RowWorld(store), RowPlayers(store)


class StepFailed(Exception):
    """(f640) A step raised: what it wrote is taken back, the steps before it stand, and the save is at the last of them."""

    def __init__(self, version: int, error: BaseException):
        super().__init__(f"the step to v{version} failed: {type(error).__name__}: {error}")
        self.version = version


def run(store) -> list[str]:
    """Bring the save to the current version. Returns what was done, one line per step."""
    done = []
    have = store.version
    if have < TABLED:
        in_rows(store)
    todo = [(v, w, s) for v, w, s in MIGRATIONS if v > have]
    if not todo:
        return done
    store.backup(f"v{have}")                              # as it was, in case a step commits a wrong transformation cleanly
    for version, what, step in todo:
        try:
            with store.transaction():
                step(store)
                store.set_version(version)
        except Exception as e:
            raise StepFailed(version, e) from e
        done.append(f"save brought to v{version}: {what}")
    return done
