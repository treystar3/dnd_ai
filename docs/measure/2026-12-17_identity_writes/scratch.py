"""Shared isolation for the December 17 report. Run each probe file as a script."""
import io
import os
import sys
import tempfile
from contextlib import contextmanager, redirect_stdout
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root))
scratch = tempfile.TemporaryDirectory(prefix="meravia-write-audit-")
for key in tuple(os.environ):
    if key.startswith("DND_"):
        del os.environ[key]
os.environ.update(MERAVIA_NO_SERVER="1", MERAVIA_SAVES=scratch.name + "/db",
                  MERAVIA_LOGS=scratch.name + "/out")
os.chdir(scratch.name)

import simlib
from npc.models import NPC


@contextmanager
def game(name, **options):
    stub = simlib.Stub("warrior", 1)
    with simlib.install(stub):
        seen = simlib.quiet_console(("note", "ledger", "narrate", "say", "npc_says", "dialogue"))
        g = simlib.campaign(name, **options)
        try:
            yield g, g.scene, stub, seen
        finally:
            g.close()


def play(scene, words):
    with redirect_stdout(io.StringIO()):
        scene.play(words)
    assert not scene.line_failed and not scene.line_world_failed, (words, scene.last_failure)


def merchant(scene, name="Lina"):
    who = scene.acting
    here = scene.player_of(who).location
    npc = NPC(id=name.lower(), name=name, people="human", role="merchant", location=here)
    scene.store.save_npc(npc)
    place = scene.store.load_place(here)
    place.populated = True
    place.residents.append(npc.id)
    scene.store.save_place(place)
    scene.present = scene.residents = [npc]
    return npc


def guest(g, who="guest"):
    from storage.campaign import PlayerState
    from random import Random
    other, _ = simlib.make_character("mage", Random(2))
    other.id = who
    row = PlayerState(character=other, location=g.player.location)
    row.mentor["never"] = True
    g.store.save_player(row, who)
    return g.store.load_player(who)


def finish():
    os.chdir(root)
    scratch.cleanup()
