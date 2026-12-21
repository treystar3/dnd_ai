"""(f921) A sitting whose character's save row was taken over elsewhere ends at the main menu, never in a traceback, and never writes
over the newer row. A row that changed but still holds this character is rebased and saved, so both changes stand.

1. The row lost before an input (the first row saved under another id while the scene acts as its renamed first character): the
   opening, a typed line, a pane's view, #menu and a Character pane selection each end the sitting with one plain line.
2. The row lost only at a failed operation's reload (give_back): a second connection to the save writes the row under another id
   once the operation's transaction has rolled back, as session.rollback runs inside give_back.
3. The three saves made outside any operation (the opening, quit, #menu), with versioned actor rows off and on: another record
   changes a field of the same character just before the save (both changes stand), or saves the row as another character (nothing
   is written, the line is shown, no "Saved.").
4. Control: an untouched sitting writes the row a plain save writes and shows the lines it showed before.
5. Only a lost row is RowLost: another writer's change to the same character in a line's way is the retry line, and the next line
   plays; one met by the opening's own save (walking into one's house, versioned rows) is taken and the opening goes on.
6. A record that never read a row, opened where none is saved, is written as the old opening save wrote it: no RowLost.
7. A hire's memory not yet written survives another writer's change to the same character (refresh_player compares like for like).
8. Where play() finds the row before any operation (versioned rows on, or a guest with its own row), a row read and then taken over
   ends the sitting the same way; a record whose own row was never there (c131's unregistered buyer) is still told STALE_OFFER.
Run: python tools/sim/stale_player_921_test.py"""
import sys
from contextlib import closing, contextmanager
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
simlib.install(simlib.Stub("mage", 921))
from core.models import Ability
from engine import crashlog, memory, observation_answers
from engine import party as hires
from engine import operation as _op
from scenes import character_controls
from scenes.world import WorldScene
from storage import campaign as storage_campaign
from ui import console

LINE = "This character's save was changed somewhere else while you were playing. Nothing was written over it. Back to the main menu."
QUIT = "Saved. Run main.py again to continue."
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


shown = simlib.quiet_console()
notes = lambda: [t for k, t in shown if k == "note"]
crashes = []
check("the line is the scene's, word for word", getattr(WorldScene, "ROW_LOST", None) == LINE, getattr(WorldScene, "ROW_LOST", None))


def attempt(fn):
    """What an input did: its return, or the exception that left the scene."""
    try:
        return fn(), None
    except Exception as e:                                   # the bug: a StalePlayer out through main.guarded
        return None, f"{type(e).__name__}: {e}"


@contextmanager
def no_crash_log():
    real = crashlog.record
    with patch.object(crashlog, "record", lambda e, *a, **k: crashes.append(f"{type(e).__name__}: {e}") or real(e, *a, **k)):
        yield


# ---- 1. the row lost before an input
def lost_before(tag, later=False):
    """The first character saved as erlen in the first row and opened again; then the row saved as `other` by a record loaded apart
    (later: by the function returned in place of the newer row, called when the test chooses)."""
    game = simlib.campaign(f"stale_921_{tag}", cls="mage", seed=9, location="trading_square")
    first = game.store.load_player()
    first.character.id = "erlen"
    sense = Ability(id="read_currents", name="Read Currents", description="You sense nearby magic.", effect="utility", reach="extended",
                    resource="mana", context="out_of_combat", field_use="detect_magic", tier="light", cost=5, cooldown=0)
    first.character.actives, first.character.prepared = [sense], [sense.id]
    game.store.save_player(first)
    scene = game.reopen(opening=False)
    if tag != "opening":
        scene.opening()
    token = next(iter(character_controls.choices(scene, "erlen")), "0" * 24)

    def lose():
        other = game.store.load_player()
        other.character.id = "other"
        game.store.save_player(other)
        return game.store.player_text("player")
    assert scene.acting == "erlen"
    return game, scene, lose if later else lose(), token


def run_quietly(scene):
    """run() after the opening: a prompt asked for would mean the sitting went on."""
    asked = []
    console.put("ask", lambda *a, **k: asked.append(1) or "quit")
    scene.run()
    return not asked


for tag in ("opening", "run", "typed", "places", "menu", "pane"):
    game, scene, newer, token = lost_before(tag)
    steps, said0, crash0 = game.store.meta.steps, len(notes()), len(crashes)
    with no_crash_log():
        got, err = attempt({"opening": scene.opening, "run": lambda: run_quietly(scene), "typed": lambda: scene.play("I look around."),
                            "places": lambda: scene.play("#places"), "menu": lambda: scene.play("#menu"),
                            "pane": lambda: scene.play(dict(pane="character", action="use_ability", choice=token))}[tag])
    said = notes()[said0:]
    check(f"lost row, {tag}: nothing leaves the scene", err is None, err)
    check(f"lost row, {tag}: the line once, the menu asked for", said.count(LINE) == 1 and scene.to_menu is True, (said, scene.to_menu))
    check(f"lost row, {tag}: no retry line, no Saved., no crash log", len(said) == 1 and len(crashes) == crash0, (said, crashes[crash0:]))
    if tag in ("typed", "places", "menu", "pane"):
        check(f"lost row, {tag}: play ends the loop", got is False, got)
    if tag == "run":
        check("lost row, run: the sitting asks for nothing more", got is True, got)
    check(f"lost row, {tag}: the newer row stands, and its count", game.store.player_text("player") == newer and game.store.meta.steps == steps,
          (game.store.meta.steps, steps))
    game.reopen(opening=False)
    check(f"lost row, {tag}: ...and after the save is opened again", game.store.player_text("player") == newer and game.store.meta.steps == steps)
    game.close()


# ---- 2. the row lost only at a failed operation's reload
game = simlib.campaign("stale_921_give_back", seed=10, location="trading_square")
first = game.store.load_player()
first.character.id = "erlen"
game.store.save_player(first)
scene = game.reopen()
before, steps, said0, crash0 = game.store.player_text("player"), game.store.meta.steps, len(notes()), len(crashes)
lose, opened, newer = [], [], []
real_rollback, real_begin = scene.session.rollback, _op.begin


def elsewhere(store, change):
    """Another writer: a second connection to the same save."""
    with closing(type(store).open_or_create(store.root.name, store.root.parent)) as other:
        rec = other.load_player()
        change(rec)
        other.save_player(rec)
        return other.player_text("player")


def rollback_then_lost(ws, op_id=""):
    real_rollback(ws, op_id)
    if lose and not newer:                                   # the transaction is rolled back: the row is free to another writer
        newer.append(elsewhere(game.store, lambda rec: setattr(rec.character, "id", "other")))


def failing_body(text):
    lose.append(1)
    raise RuntimeError("fixture: the body fails")


scene.take_line = failing_body
with no_crash_log(), patch.object(scene.session, "rollback", rollback_then_lost), \
        patch.object(_op, "begin", lambda *a, **k: opened.append(real_begin(*a, **k)) or opened[-1]):
    got, err = attempt(lambda: scene.play("I look around."))
said = notes()[said0:]
check("lost at the reload: the body failed there and the row was taken over", lose and opened and newer, (lose, opened, newer))
check("lost at the reload: nothing leaves the scene, the loop ends", err is None and got is False, (err, got))
check("lost at the reload: the line once, the menu, no crash log", said == [LINE] and scene.to_menu is True and len(crashes) == crash0,
      (said, crashes[crash0:]))
check("lost at the reload: the failed operation leaves no record", opened and all(game.store.find_operation(o.id) is None for o in opened))
check("lost at the reload: the newer row and the count as they were", newer and game.store.player_text("player") == newer[0]
      and game.store.meta.steps == steps)
game.reopen(opening=False)
check("lost at the reload: ...after the save is opened again", newer and game.store.player_text("player") == newer[0] and game.store.meta.steps == steps)
game.close()


# ---- 3. the saves outside any operation
def outside(site, variant, versioned):
    name = f"stale_921_{site}_{variant}_{int(versioned)}"
    game = simlib.campaign(name, seed=11, location="trading_square")
    scene = game.reopen(opening=False)
    game.store._shared_actor_rows = versioned               # the property's cache: on, as a shared support's save has it
    if site != "opening":
        scene.opening()
    pronoun = game.store.load_player().character.pronoun
    assert pronoun != "she"
    newer = []

    def compete():
        rec = game.store.load_player()                     # a record loaded apart, saved by another writer
        if variant == "same":
            rec.character.pronoun = "she"                  # not the purse: the suite's turn check counts coin without a receipt
        else:
            rec.character.id = "other"
        game.store.save_player(rec)
        newer.append(game.store.player_text("player"))
        scene.player_of(scene.acting).character.name = "Pendrel"     # this scene's own pending change, to another field

    said0 = len(notes())
    if site == "opening":
        real = scene.restore_quarry
        scene.restore_quarry = lambda who: (real(who), compete())
        got, err = attempt(scene.opening)
    elif site == "quit":
        console.put("ask", lambda *a, **k: (compete(), "quit")[1])
        got, err = attempt(scene.run)
    else:
        real = observation_answers.position
        with patch.object(observation_answers, "position", lambda ws, when: (real(ws, when), when == "after" and compete())):
            got, err = attempt(lambda: scene.play("#menu"))
    said = notes()[said0:]
    label = f"{site}, {'versioned' if versioned else 'unversioned'}, {variant}"
    check(f"{label}: nothing leaves the scene", err is None and newer, err)
    saved = {"opening": [], "quit": [QUIT], "menu": ["Saved."]}[site]
    if variant == "same":
        check(f"{label}: the save's own line, as before", [s for s in said if s.startswith("Saved")] == saved and LINE not in said, said)
        game.reopen(opening=False)
        rec = game.store.load_player()
        check(f"{label}: the other writer's change and the scene's own both stand", rec.character.pronoun == "she" and
              rec.character.name == "Pendrel", (rec.character.pronoun, rec.character.name))
    else:
        check(f"{label}: the line once, no Saved., the menu", said.count(LINE) == 1 and not any(s.startswith("Saved") for s in said)
              and scene.to_menu is True, (said, scene.to_menu))
        check(f"{label}: nothing written over the newer row", game.store.player_text("player") == newer[0])
        game.reopen(opening=False)
        check(f"{label}: ...after the save is opened again", game.store.player_text("player") == newer[0])
    game.close()


for versioned in (False, True):
    for site in ("opening", "quit", "menu"):
        for variant in ("same", "other"):
            outside(site, variant, versioned)


# ---- 4. control: an untouched sitting
def plain_bytes(game):
    """The row is what a plain save of the same record writes."""
    text = game.store.player_text("player")
    game.store.save_player(game.store.load_player())
    return text == game.store.player_text("player")


for site in ("opening", "quit", "menu"):
    game = simlib.campaign(f"stale_921_control_{site}", seed=12, location="trading_square")
    scene = game.reopen(opening=False)
    if site != "opening":
        scene.opening()
    said0 = len(notes())
    if site == "opening":
        got, err = attempt(scene.opening)
    elif site == "quit":
        console.put("ask", lambda *a, **k: "quit")
        got, err = attempt(scene.run)
    else:
        got, err = attempt(lambda: scene.play("#menu"))
    said = notes()[said0:]
    check(f"control, {site}: as before", err is None and LINE not in said and (site != "menu" or (got is False and scene.to_menu)), (err, said))
    check(f"control, {site}: the save's own line", [s for s in said if s.startswith("Saved")] == {"opening": [], "quit": [QUIT], "menu": ["Saved."]}[site], said)
    check(f"control, {site}: the row a plain save writes", plain_bytes(game))
    game.close()

# ---- 8. the row found lost by play() itself
from engine import telling


def menu_through_run(scene, lose, newer):
    """#menu typed at the loop, the row taken over as it is typed: no telling saved after it."""
    asked, saved = [], []
    real = telling.save
    console.put("ask", lambda *a, **k: asked.append(1) or newer.append(lose()) or ("#menu" if len(asked) == 1 else "quit"))
    with patch.object(telling, "save", lambda ws: (saved.append(1) if asked else None, real(ws))[1]):
        scene.run()
    return len(asked) == 1, not saved


def found_by_play(label, game, scene, slot, lose, act):
    """`act` takes the row away itself when given a list (the loop's case); otherwise it is taken first."""
    newer = [] if act.__code__.co_argcount else [lose()]
    said0, crash0 = len(notes()), len(crashes)
    with no_crash_log():
        got, err = attempt((lambda: act(lose, newer)) if act.__code__.co_argcount else act)
    said = notes()[said0:]
    check(f"{label}: nothing leaves the scene", err is None, err)
    check(f"{label}: the line once, no other line, the menu", said[-1:] == [LINE] and said.count(LINE) == 1 and scene.to_menu is True
          and len(crashes) == crash0, said)
    check(f"{label}: the newer row as it was", newer and game.store.player_text(slot) == newer[0])
    return got


for tag in ("typed", "places", "menu", "pane"):
    game, scene, lose, token = lost_before("versioned_" + tag, later=True)
    game.store._shared_actor_rows = True
    got = found_by_play(f"lost row, versioned, {tag}", game, scene, "player", lose,
                        {"typed": lambda: scene.play("I look around."), "places": lambda: scene.play("#places"),
                         "menu": lambda lose, newer: menu_through_run(scene, lose, newer),
                         "pane": lambda: scene.play(dict(pane="character", action="use_ability", choice=token))}[tag])
    if tag == "menu":
        check("lost row, versioned, #menu: one input, then no telling saved", got == (True, True), got)
    else:
        check(f"lost row, versioned, {tag}: play ends the loop", got is False, got)
    game.close()

for tag in ("typed", "menu"):
    game = simlib.campaign(f"stale_921_guest_{tag}", seed=17, location="trading_square")
    host = game.scene
    guest_rec = simlib.stood_beside(host, "erlen")
    del host.player_of
    game.store.save_player(guest_rec, "erlen")
    guest = game.session.scene(game.catalog, game.store.load_player("erlen"), out=console.channel())
    host_row = game.store.player_text("player")

    def lose():
        taken = game.store.load_player("erlen")
        taken.character.id = "someone_else"
        game.store.save_player(taken, "erlen")
        return game.store.player_text("erlen")
    got = found_by_play(f"guest's own row lost, {tag}", game, guest, "erlen", lose,
                        (lambda: guest.play("I look around.")) if tag == "typed" else (lambda lose, newer: menu_through_run(guest, lose, newer)))
    if tag == "menu":
        check("guest's own row lost, #menu: one input, then no telling saved", got == (True, True), got)
    else:
        check("guest's own row lost, typed: play ends the loop", got is False, got)
    check(f"guest's own row lost, {tag}: the host's row untouched", game.store.player_text("player") == host_row)
    game.close()


# ---- 5. only a lost row is RowLost
RowLost = getattr(storage_campaign, "RowLost", None)
check("RowLost is a StalePlayer of its own", RowLost is not None and issubclass(RowLost, storage_campaign.StalePlayer))

game = simlib.campaign("stale_921_same_line", seed=13, location="trading_square")
scene = game.reopen()
game.store._shared_actor_rows = True
said0, changed = len(notes()), []
real_acts = scene.take_up_acts


def changed_in_the_line(text):
    if not changed:                                          # after the line's refresh, before its operation: another writer
        changed.append(elsewhere(game.store, lambda rec: setattr(rec.character, "pronoun", "she")))
    return real_acts(text)


scene.take_up_acts = changed_in_the_line
got, err = attempt(lambda: scene.play("I look around."))
said = notes()[said0:]
check("same character changed in a line: nothing leaves the scene, the line not taken", err is None and got is True and scene.stood is False,
      (err, got, scene.stood))
check("...told by the retry line, never the lost row, no menu", LINE not in said and scene.to_menu is False and said, said)
del scene.take_up_acts
got, err = attempt(lambda: scene.play("I look around."))
check("...and the next line plays, the other writer's change kept", err is None and got is True and scene.stood is not False
      and game.store.load_player().character.pronoun == "she", (err, got, scene.stood))
game.close()

game = simlib.campaign("stale_921_home", seed=14, location="parth")
rec = game.store.load_player()
rec.location = "home_parth"
rec.homes["parth"] = {"day": 1, "upgrades": ["garden", "hearth"], "last_garden": -1, "last_hearth": -1}
game.store.save_player(rec)
scene = game.reopen(opening=False)
scene.ensure_homes()
game.store._shared_actor_rows = True
real_home = scene.home_arrival
scene.home_arrival = lambda: (elsewhere(game.store, lambda rec: setattr(rec.character, "pronoun", "she")), real_home())   # after open_world
said0 = len(notes())
got, err = attempt(scene.opening)
said = notes()[said0:]
check("the opening meets a newer row of its own character (its house's save): no traceback, no lost row", err is None and LINE not in said
      and scene.to_menu is False, (err, said))
check("...its arrival told once", sum(t.startswith("From the garden") for t in said) == 1 and said.count("A hot meal at your own hearth restores you.") == 1,
      said)
rec = game.store.load_player()
check("...the other writer's change and the opening's own both stand", rec.character.pronoun == "she"
      and rec.homes["parth"]["last_hearth"] >= 0 and "home_parth" in rec.visited, (rec.character.pronoun, rec.homes["parth"], rec.visited))
game.close()


# ---- 6. a record that never read a row, opened where none is saved
from engine.session import CampaignSession
from npc.traits import load_traits
from storage import saves
from storage.campaign import PlayerState
saves.scratch("stale_921_unsaved")
session = CampaignSession.open("stale_921_unsaved")
session.store.meta.seed, session.store.meta.turn, session.store.meta.minutes = 15, 1, 600
session.store.save_meta()
char, _ = simlib.make_character("warrior", __import__("random").Random(15))
fresh = PlayerState(character=char, location="trading_square")
fresh.mentor["never"] = True
scene = session.scene(load_traits(), fresh)
said0 = len(notes())
got, err = attempt(lambda: scene.save_character(scene.acting))      # the opening's save, met with no row and nothing read
said = notes()[said0:]
check("a record that never read a row, none saved: written as the old opening save wrote it, no lost row", err is None and got is True
      and LINE not in said and scene.to_menu is False and session.store.load_player().character.id == fresh.character.id, (err, got, said))
session.close()


# ---- 7. a hire's unwritten memory across another writer's change
game = simlib.campaign("stale_921_hire", seed=16, location="trading_square")
rec = game.store.load_player()
rec.party = [{"id": "h9", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "memories": []}]
hires.remember(rec.party[0], 1, "The player shared bread with me on the road.")
game.store.save_player(rec)
scene = game.reopen(opening=False)
scene.opening()
hire = scene.player_of(scene.acting).party[0]
hires.remember(hire, 2, "The player paid me before I asked.")
elsewhere(game.store, lambda rec: setattr(rec.character, "pronoun", "she"))
console.put("ask", lambda *a, **k: "quit")
got, err = attempt(scene.run)
texts = [r["text"] for r in memory.records(game.store, "hire:h9")]
check("a hire's memory not yet written stands after another writer's change", err is None and "The player paid me before I asked." in texts
      and game.store.load_player().character.pronoun == "she", (err, texts))
game.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
