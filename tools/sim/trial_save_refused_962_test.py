"""(f962) A campaign begun in the ended action-contract trial is refused, and nothing in its save is touched (infrastructure, pillar 7:
the player is told why). The trial's objects and questions cannot be played without the code Stage 0 cut 1 took out, and the owner
ruled that such saves are refused, not carried over. The class: any save holding the trial's version key, whatever else it holds and
whatever schema version it stands at. Held here:
- opened as the game opens it: refused in the fixed words, every row of every table and the schema version as they were, no backup
  made (no migration ran), and refused the same way a second time (the file lock was let go);
- the same save left at an older schema version is refused before any step brings it forward;
- the home page: not ready, with a state and a reason of its own; Continue opens another game that can be played, or none;
- a folder not marked as the player's game is moved aside by discard(), never erased, one left before it had a character included;
- the key alone decides: taken out, the save opens and a walk commits; an ordinary campaign opens as before.
Run: python tools/sim/trial_save_refused_962_test.py"""
import shutil
import sqlite3
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 962)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc                                                                   # noqa: E402
uc.put("status_block", lambda *a, **k: None)
from engine.session import CampaignSession                                                # noqa: E402
from storage import campaign as cmod                                                      # noqa: E402
from storage import migrations, saves                                                     # noqa: E402

KEY = "action_contract_version"
WORDS = ("This save was made with a trial of the game that has ended, so it was not opened. Nothing in it was changed. "
         "Start a new campaign, or play it in the version that made it.")
WHY = "made with a trial that has ended: only the version that made it can play it"
SQUARE = "trading_square"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def walk(ws, to):
    stub.plan = [{"kind": "move", "destination": to}]
    try:
        ws.play(f"Head over to the {to.replace('_', ' ')}.")
    finally:
        stub.plan = None
    return ws.stood, ws.player.location


def rows(name):
    """The whole save as it lies: its schema version, and every row of every table."""
    db = sqlite3.connect(f"file:{simlib.saves_path(name, cmod.DB_NAME).as_posix()}?mode=ro", uri=True)
    try:
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
        return {"version": db.execute("PRAGMA user_version").fetchone()[0],
                **{t: sorted(map(repr, db.execute(f'SELECT * FROM "{t}"'))) for t in tables}}
    finally:
        db.close()


def changed(a, b):
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def opened(name):
    """The save opened as the game opens it (the session: only it takes the file lock). The refusal's words, or "" when it opened."""
    try:
        session = CampaignSession.open(name)
    except cmod.SaveRefused as e:
        return str(e)
    session.close()
    return ""


def begun(name):
    """A campaign with one walk played, closed; listed as the player's game, as main.py lists one."""
    g = simlib.campaign(name, seed=962, location="parth", minutes=240)
    g.scene.enter("parth")
    simlib.notes_seen(g.scene)
    took = walk(g.scene, SQUARE)
    return g, took


# ---- a trial's save, as the trial left one
g, took = begun("trial_962")
check("(the save is a played one: its walk committed)", took == (True, SQUARE), took)
g.store._put(KEY, "1")
g.close()
shutil.copytree(simlib.saves_path("trial_962"), simlib.saves_path("trial_962_older"))
shutil.copytree(simlib.saves_path("trial_962"), simlib.saves_path("trial_962_unlisted"))
saves.touch("trial_962")
before = rows("trial_962")
said = opened("trial_962")
check("a save of the ended trial is refused in the fixed words", said == WORDS, said or "it opened")
check("...which are the module's own, with no dash character in them",
      getattr(cmod, "TRIAL_SAVE", None) == WORDS and not set(WORDS) & set("-\u2010\u2011\u2012\u2013\u2014\u2015"))
after = rows("trial_962")
check("...every row of every table is as it was", after == before, changed(before, after))
check("...and no migration ran: no backup was made", not list(simlib.saves_path("trial_962").glob("backups/*")))
said = opened("trial_962")
check("...opened a second time it is refused the same way (the file lock was let go)", said == WORDS, said or "it opened")

# ---- the same trial, a save left at an older schema version: refused before any step
db = sqlite3.connect(simlib.saves_path("trial_962_older", cmod.DB_NAME))
db.execute(f"PRAGMA user_version = {migrations.CURRENT - 1}")
db.close()
before = rows("trial_962_older")
said = opened("trial_962_older")
after = rows("trial_962_older")
check("at an older schema version it is refused before any step brings it forward", said == WORDS and after == before
      and not list(simlib.saves_path("trial_962_older").glob("backups/*")), (said or "it opened", changed(before, after)))

# ---- the home page
s = saves.summary("trial_962")
check("the home page lists it as not ready, with a state and a reason of its own",
      (s["ready"], s["state"], s["why"]) == (False, getattr(saves, "TRIAL", "no such state"), WHY), (s["ready"], s["state"], s["why"]))
check("Continue has nothing to open when it is the only game", saves.last() is None, saves.last())
g, took = begun("ordinary_962")
g.close()
saves.touch("ordinary_962")
saves.touch("trial_962")                                       # the one played last, and still not the one Continue opens
check("...and opens another game that can be played", (saves.last() or {}).get("name") == "ordinary_962", saves.last())

# ---- a folder not marked as a game: moved aside, never erased
before = rows("trial_962_unlisted")
gone = saves.discard("trial_962_unlisted")
aside = list(simlib.saves_path(saves.DELETED).glob("trial_962_unlisted_*"))
check("discard() moves an unlisted one aside with its database", gone is False and not simlib.saves_path("trial_962_unlisted").exists()
      and len(aside) == 1 and (aside[0] / cmod.DB_NAME).is_file(), (gone, aside))
check("...whole", len(aside) == 1 and rows(f"{saves.DELETED}/{aside[0].name}") == before)

# ---- left before it had a character: an ordinary one is erased, a trial's is moved aside
for name, trial in (("trial_962_begun", True), ("ordinary_962_begun", False)):
    session = CampaignSession.open(name)
    if trial:
        session.store._put(KEY, "1")
    session.close()
gone = saves.discard("trial_962_begun")
aside = list(simlib.saves_path(saves.DELETED).glob("trial_962_begun_*"))
check("discard() moves aside a trial's save that never had a character", gone is False
      and not simlib.saves_path("trial_962_begun").exists() and len(aside) == 1 and (aside[0] / cmod.DB_NAME).is_file(), (gone, aside))
check("...where an ordinary one is erased, as before", saves.discard("ordinary_962_begun") is True
      and not list(simlib.saves_path(saves.DELETED).glob("ordinary_962_begun_*")))

# ---- the key alone decides
db = sqlite3.connect(simlib.saves_path("trial_962", cmod.DB_NAME))
db.execute("DELETE FROM kv WHERE key = ?", (KEY,))
db.commit()
db.close()
g = simlib.campaign("trial_962", fresh=False)
took = walk(g.scene, "parth")
check("without the key the same save opens and a walk commits", took == (True, "parth"), took)
g.close()
check("an ordinary campaign opens", opened("ordinary_962") == "", opened("ordinary_962"))

check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
