"""(f935) The first character, under its default id and with versioned actor rows off (the single player's game), whose save row another
writer re-saved as a different character mid-sitting: the next operation writes nothing over the newer row and a failed operation never
loads the other character into the scene. The sitting ends at the main menu as f921 ends it for a renamed character.

1. The row re-saved under another id by a second connection to the save, before: a typed look, #places, #menu, a Character pane
   selection, the opening, the game's loop (run). Each: nothing leaves the scene, ROW_LOST once, to_menu, play False, the newer row byte for byte now and
   after reopening, no operation record, the scene's record still the first character's.
2. The row re-saved under another id after an operation's body failed, as its transaction rolled back: give_back meets it.
3. Control of another kind: the renamed first character (erlen, as f921's case 1) behaves as f921 made it, typed and at the reload.
4. Negative control: a first character whose record never read a row (unsaved) plays a line, and the line stands.
5. Same-id control: the row re-saved by the second connection under the SAME id with one field changed is not a lost row: the next
   typed line and the next #places stand, no ROW_LOST, no menu.
6. Versioned actor rows on, the first character under its default id: the row re-saved under another id before a typed look.
7. Re-entry through asked_operation: the line's operation stood down to ask the model outside, the row was taken over while it was
   asked (no operation open), and the attempt run again meets it at its entry.
8. The row taken over inside the operation, between the entry's read and the commit, by the second connection: what SQLite says to
   the scene's write is the game's fault, rolled back, and give_back's reload meets the lost row.
Run: python tools/sim/first_row_935_test.py"""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
simlib.install(simlib.Stub("mage", 935))
from core.models import Ability
from engine import operation as _op
from scenes import character_controls
from scenes.world import WorldScene
from storage.playerstable import FIRST
from ui import console

LINE = WorldScene.ROW_LOST
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


shown = simlib.quiet_console()
notes = lambda: [t for k, t in shown if k == "note"]
check("the first character's id is the default one", FIRST == "player", FIRST)


def attempt(fn):
    try:
        return fn(), None
    except Exception as e:                                   # the bug's other face: a StalePlayer out through main.guarded
        return None, f"{type(e).__name__}: {e}"


def elsewhere(store, new_id, change=None):
    """Another writer: a second connection to the same save re-saves the first row as `new_id` (and `change` made to it). Returns the
    row it wrote."""
    with closing(type(store).open_or_create(store.root.name, store.root.parent)) as other:
        rec = other.load_player()
        rec.character.id = new_id
        if change:
            change(rec)
        other.save_player(rec)
        return other.player_text("player")


def sitting(tag, rename=""):
    """A first character with an ability for the Character pane, saved, opened again; under its default id unless `rename`."""
    game = simlib.campaign(f"first_row_935_{tag}", cls="mage", seed=9, location="trading_square")
    first = game.store.load_player()
    if rename:
        first.character.id = rename
    sense = Ability(id="read_currents", name="Read Currents", description="You sense nearby magic.", effect="utility", reach="extended",
                    resource="mana", context="out_of_combat", field_use="detect_magic", tier="light", cost=5, cooldown=0)
    first.character.actives, first.character.prepared = [sense], [sense.id]
    game.store.save_player(first)
    scene = game.reopen(opening=False)
    if tag != "opening":
        scene.opening()
    assert scene.acting == (rename or FIRST) and not game.store.versioned_actor_rows
    return game, scene


def outcome(label, game, scene, act, newer_of, *, ends=True):
    """Runs `act` with every operation begun kept; `newer_of()` is the newer row, read once the act is over."""
    opened, real_begin = [], _op.begin
    steps, said0 = game.store.meta.steps, len(notes())
    with patch.object(_op, "begin", lambda *a, **k: opened.append(real_begin(*a, **k)) or opened[-1]):
        got, err = attempt(act)
    said, newer = notes()[said0:], newer_of()
    check(f"{label}: nothing leaves the scene", err is None, err)
    check(f"{label}: the line once, the menu asked for", said.count(LINE) == 1 and scene.to_menu is True, (said, scene.to_menu))
    check(f"{label}: no other note (no retry line, no Saved.)", said == [LINE], said)
    if ends:
        check(f"{label}: play ends the loop", got is False, got)
    check(f"{label}: the newer row stands, byte for byte", newer is not None and game.store.player_text("player") == newer)
    check(f"{label}: no operation record committed", all(game.store.find_operation(o.id) is None for o in opened),
          [o.kind for o in opened if game.store.find_operation(o.id) is not None])
    check(f"{label}: the scene's record is not the other character's", scene.player.character.id != "other", scene.player.character.id)
    game.reopen(opening=False)
    check(f"{label}: ...the newer row and the count after the save is opened again", game.store.player_text("player") == newer
          and game.store.meta.steps == steps, (game.store.meta.steps, steps))
    game.close()
    return got


# ---- 1. the row re-saved under another id before an input, versioning off, acting as "player"
def run_quietly(scene):
    """The game's loop from its start: a prompt asked for would mean the sitting went on."""
    asked = []
    console.put("ask", lambda *a, **k: asked.append(1) or "quit")
    scene.run()
    return not asked


for tag in ("typed", "places", "menu", "pane", "opening", "run"):
    game, scene = sitting(tag)
    token = next(iter(character_controls.choices(scene, FIRST)), "0" * 24) if tag == "pane" else ""
    newer = elsewhere(game.store, "other")
    act = {"typed": lambda: scene.play("I look around."), "places": lambda: scene.play("#places"), "menu": lambda: scene.play("#menu"),
           "pane": lambda: scene.play(dict(pane="character", action="use_ability", choice=token)), "opening": scene.opening,
           "run": lambda: run_quietly(scene)}[tag]
    got = outcome(f"first row lost, {tag}", game, scene, act, lambda: newer, ends=tag not in ("opening", "run"))
    if tag == "run":
        check("first row lost, run: the sitting asks for nothing more", got is True, got)


# ---- 2. the row re-saved under another id at a failed operation's reload (give_back), and 3's control of the renamed first character
def lost_at_reload(label, rename=""):
    game, scene = sitting("reload_" + (rename or "first"), rename)
    lose, newer = [], []
    real_rollback = scene.session.rollback

    def rollback_then_lost(ws, op_id=""):
        real_rollback(ws, op_id)
        if lose and not newer:                               # the transaction is rolled back: the row is free to another writer
            newer.append(elsewhere(game.store, "other"))

    def failing_body(text):
        lose.append(1)
        raise RuntimeError("fixture: the body fails")
    scene.take_line = failing_body
    with patch.object(scene.session, "rollback", rollback_then_lost):
        outcome(label, game, scene, lambda: scene.play("I look around."), lambda: newer[0] if newer else None)
    check(f"{label}: the body failed and the row was taken over at the reload", lose and newer, (lose, newer))


lost_at_reload("first row lost at the reload")

game, scene = sitting("renamed_typed", "erlen")
newer = elsewhere(game.store, "other")
outcome("control, renamed first character, typed", game, scene, lambda: scene.play("I look around."), lambda: newer)
lost_at_reload("control, renamed first character, at the reload", "erlen")


# ---- 5. same-id control: the same character's row changed elsewhere is no lost row (a typed line rebases first, turn(); a command
# does not, so its operation's entry meets the changed row itself)
for tag, line in (("typed", "I look around."), ("places", "#places")):
    game, scene = sitting("same_id_" + tag)
    said0 = len(notes())
    elsewhere(game.store, FIRST, lambda rec: setattr(rec.character, "pronoun", "she" if rec.character.pronoun != "she" else "he"))
    got, err = attempt(lambda: scene.play(line))
    said = notes()[said0:]
    check(f"same id changed elsewhere, {tag}: the input stands, no lost row, no menu", err is None and got is True
          and scene.stood is not False and LINE not in said and scene.to_menu is False, (err, got, scene.stood, said))
    check(f"same id changed elsewhere, {tag}: the row still the first character's",
          __import__("json").loads(game.store.player_text("player"))["character"]["id"] == FIRST)
    game.close()


# ---- 6. versioned actor rows on, the first character under its default id
game, scene = sitting("versioned")
game.store._shared_actor_rows = True                         # the property's cache: on, as a shared support's save has it
newer = elsewhere(game.store, "other")
outcome("first row lost, versioned rows on, typed", game, scene, lambda: scene.play("I look around."), lambda: newer)


# ---- 7. the row taken over while the line's operation stood down to ask the model; the re-run's entry meets it
from engine import asked as _asked
game, scene = sitting("asked")
asked_once, newer = [], []
real_take = scene.take_line


def ask_outside():
    newer.append(elsewhere(game.store, "other"))            # no operation open: the row is free to another writer
    return "answer"


def body_that_asks(text):
    asked_once.append(_asked.call("fixture", "f935_fixture_ask", ask_outside, outside=True))
    return real_take(text)


scene.take_line = body_that_asks
outcome("first row lost while asked outside, at the re-run's entry", game, scene, lambda: scene.play("I look around."),
        lambda: newer[0] if newer else None)
check("...the model was asked outside (the row taken then) and the re-run never reached its body", newer and asked_once == [],
      (newer, asked_once))


# ---- 8. the row taken over between the entry's read and the commit: the commit's first write meets the newer row
import traceback
game, scene = sitting("inside")
newer, faults, lost_at = [], [], []
real_talk, real_abandon, real_lost = scene.save_talk, scene.abandon, scene.row_lost


def writer_at_commit():
    if not newer:                                            # the body is done, the commit's writes not yet made: the other writer
        newer.append(elsewhere(game.store, "other"))
    return real_talk()


scene.save_talk = writer_at_commit
scene.abandon = lambda *a, **k: (faults.append(sys.exc_info()[1]), real_abandon(*a, **k))[1]
scene.row_lost = lambda: (lost_at.append(traceback.extract_tb(sys.exc_info()[2])[-1].name if sys.exc_info()[2] else ""), real_lost())[1]
outcome("first row lost inside the operation", game, scene, lambda: scene.play("I look around."), lambda: newer[0] if newer else None)
check("...the other writer stood, and the scene's write was refused by the save (the game's fault, rolled back)", newer and faults
      and "locked" in str(faults[0]), [repr(f) for f in faults])
check("...give_back's reload met the lost row", lost_at == ["give_back"], lost_at)


# ---- 4. negative control: a first character whose record never read a row plays a line
from engine.session import CampaignSession
from npc.traits import load_traits
from storage import saves
from storage.campaign import PlayerState
saves.scratch("first_row_935_unsaved")
session = CampaignSession.open("first_row_935_unsaved")
session.store.meta.seed, session.store.meta.turn, session.store.meta.minutes = 15, 1, 600
session.store.save_meta()
char, _ = simlib.make_character("warrior", __import__("random").Random(15))
fresh = PlayerState(character=char, location="trading_square")
fresh.mentor["never"] = True
scene = session.scene(load_traits(), fresh)
check("unsaved: the record never read a row", fresh._host_row is None and scene.acting == FIRST)
said0 = len(notes())
got, err = attempt(lambda: scene.play("I look around."))
said = notes()[said0:]
check("unsaved first character: the line plays and stands, no lost row", err is None and got is True and scene.stood is not False
      and LINE not in said and scene.to_menu is False, (err, got, scene.stood, said))
check("unsaved first character: its row is written by the line", session.store.load_player().character.id == FIRST)
session.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
