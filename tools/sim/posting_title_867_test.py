"""(f867) Her posting's title does not name her (docs/design/48, the owner's table of what is removed: "'(with {name})' on the posting |
Nothing"). The title is one line of data, "Hunt 3 wolves in the Greywood", formatted with nothing, so the board, the Quests pane, the
clerk's hand-in line and the reader's request show every viewer the same title. Held:
- the title as made, and as the data holds it: no placeholder, none of her name's words; no reader of {name} in a title in the code;
- the board's posting and the held contract carry that title, and the board data the pane is built from holds no word of her name;
- the reader's request for a character not given her name holds neither word of her name anywhere (the one f861 pinned as a debt);
- known loss, pinned: "take the hunt with <her name>" matched the old title by its words; on the new one her name's words match nothing;
- migration 22 on copies of a save at version 20: at `board` the stored posting, at `hunt` the held contract and its open obligation
  lose the old suffix, a quest not hers and a journal line stay as they were, a second run changes nothing.
Run: python tools/sim/posting_title_867_test.py"""
import json
import re
import sqlite3
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 867)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config                                                                              # noqa: E402
import ui.console as uc                                                                    # noqa: E402
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
LOGS = simlib.saves_path("posting_title_867_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
from engine import mentor, obligations, quests, regard, routines                           # noqa: E402
from storage import migrations                                                             # noqa: E402
from storage.campaign import CampaignStore                                                 # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NEW = "Hunt 3 wolves in the Greywood"
OLD = f"{NEW} (with {mentor.NAME})"
WORDS = mentor.NAME.split()
routines.away = lambda *a, **k: False


def has_name(text):
    return any(w in text for w in WORDS)


# ---------------------------------------------------------------- 1. the title as made, and no reader of {name} in a title
raw = Path("data/world/mentor.yaml").read_text(encoding="utf-8")
check("1. the data's title is the owner's words, with no placeholder", mentor.M["hunt"]["title"] == NEW and "{" not in mentor.M["hunt"]["title"],
      mentor.M["hunt"]["title"])
q = mentor.make_contract(0)
check("...the contract made holds that title, none of her name's words, and is hers by its mark", q["title"] == NEW and not has_name(q["title"]) and q.get("mentor"), q)
readers = []
for path in list(Path("engine").rglob("*.py")) + list(Path("scenes").rglob("*.py")) + list(Path("npc").rglob("*.py")):
    for i, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"""\[['"]title['"]\]\s*\.format\(|title['"]?\)?\s*\.format\(\s*name""", text):
            readers.append(f"{path}:{i}")
check("...and no reader of {name} in a title: nothing calls .format on a title with a name", not readers, readers)

# ---------------------------------------------------------------- 2. the board and the pane, for a viewer not given her name
g = simlib.campaign("posting_title_867", seed=867, location="guild_house", minutes=240, never_mentor=False)
ws = g.scene
ws.open_world()
simlib.notes_seen(ws)
ws.player.guild_rank = "F"
ws.player.mentor = {"stage": "board"}
ws.store.save_player(ws.player)
ws.enter("guild_house")
board = ws.ensure_board()
check("2. the board holds her one posting under the new title", len(board) == 1 and board[0]["title"] == NEW and ws.player.mentor["posting"]["title"] == NEW, board)
data = ws.board_data()
check("...the board data the pane is built from holds no word of her name", not has_name(json.dumps(data, default=str)), json.dumps(data, default=str)[:400])
word = "I take the hunt with " + mentor.NAME
got = ws.pick_posting(board, word)
check("3. known loss, pinned: 'take the hunt with <her name>' picks no posting now (her name's words match nothing in the title)", got is None, got)
check("...and 'take the hunt' and 'the wolf hunt' still pick it", ws.pick_posting(board, "take the hunt") is board[0] and ws.pick_posting(board, "the wolf hunt") is board[0])
g.close()

# ---------------------------------------------------------------- 4. migration 22 on copies of a save at version 20
JOURNAL = f"Took '{OLD}' from the board."
OTHER = "Wolves at my traps (with Maren Holt)"                 # not hers: not marked, so left alone


def old_save(name, stage):
    g = simlib.campaign(name, seed=867, location="greywood" if stage != "board" else "guild_house", minutes=240, never_mentor=False)
    w = g.scene
    w.open_world()
    w.player.guild_rank = "F"
    old = mentor.make_contract(w.minutes)
    old["title"] = OLD
    w.player.mentor = {"stage": "board" if stage == "board" else "hunt"}
    if stage == "board":
        w.player.mentor["posting"] = old
        w.player.quests = [{"id": "q_other", "kind": "hunt", "title": OTHER, "letter": "F"}]
    else:
        w.player.quests = [old, {"id": "q_other", "kind": "hunt", "title": OTHER, "letter": "F"}]
        holder = "maren" if stage == "hunt" else old["issuer"]  # taken in the wolves' fight, or at the board (the clerk opens it for the posting's issuer)
        obligations.open_(w.store, "contract", holder, w.acting, OLD, w.minutes, terms={"quest": old["id"]}, key=str(old["id"]))
        obligations.open_(w.store, "contract", "wenna", w.acting, "Wolves at my traps (with Maren Holt)", w.minutes, terms={"quest": "q_other"}, key="q_other")
    w.store.save_player(w.player)
    w.store.journal(w.minutes, "quest", w.acting, "", JOURNAL)
    g.close()
    db = sqlite3.connect(simlib.saves_path(name) / "campaign.db")
    db.execute("PRAGMA user_version = 20")
    db.commit()
    db.close()


def obligation_titles(st):
    return sorted((e.name, e.data.get("title", "")) for e in st.find_entities() if (e.data or {}).get("family") == "contract")


def everything(st):
    return {"players": {w: st._players.text(w) for w in st._players.ids()}, "ents": [e.model_dump_json() for e in st.find_entities()]}


check("4. migration 22 is a step, and the save's version is at or past it", migrations.CURRENT >= 22 and 22 in dict((v, f) for v, _, f in migrations.MIGRATIONS), migrations.CURRENT)
step = dict((v, f) for v, _, f in migrations.MIGRATIONS).get(22)
for stage in ("board", "hunt", "hunt_board"):
    name = f"posting_title_867_old_{stage}"
    old_save(name, stage)
    st = CampaignStore.open_or_create(name)
    p = st.load_player()
    titles = [x["title"] for x in p.quests]
    if stage == "board":
        check("...at board: the stored posting loses the suffix, a quest not hers keeps its title", st.version == migrations.CURRENT
              and p.mentor["posting"]["title"] == NEW and titles == [OTHER], (st.version, p.mentor, titles))
    else:
        obl = obligation_titles(st)
        check(f"...at {stage}: the held contract loses it, and its open obligation's name and text with it (whoever holds it), a quest not hers "
              "and its obligation keep their title", NEW in titles and OTHER in titles and OLD not in titles and obl == sorted([(NEW, NEW), (OTHER, OTHER)]), (titles, obl))
    check(f"...({stage}) the journal's line stays as history", any(r.get("text") == JOURNAL for r in st.journal_tail(50)), st.journal_tail(5))
    before = everything(st)
    if step:
        step(st)
    check(f"...({stage}) run again, nothing more changes", everything(st) == before)
    st.close()

# a save already at the new title, and one with no mentor record: nothing to do
name = "posting_title_867_new_save"
g = simlib.campaign(name, seed=867, location="guild_house", minutes=240, never_mentor=False)
g.scene.open_world()
g.close()
db = sqlite3.connect(simlib.saves_path(name) / "campaign.db")
db.execute("PRAGMA user_version = 20")
db.commit()
db.close()
st = CampaignStore.open_or_create(name)
before = everything(st)
if step:
    step(st)
check("...a save with no mentor posting or quest migrates, and the step run on it writes nothing", st.version == migrations.CURRENT and everything(st) == before)
st.close()

print("\nposting_title_867:", "FAILED " + str(bad) if bad else "all passed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
