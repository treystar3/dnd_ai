"""(c269) The remaining item writers are counted by function until their ordinary verbs migrate."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tools import purity

sample = """
from engine import inventory as bag
from engine.objects import take as lift
import engine.equipment as gear

def move(ws):
    bag.take(ws.pack, "cord")
    lift(ws.store, obj, who, minute)
    gear.equip(piece)
    ws.player.character.inventory.append(piece)
    ws.pack[0] = piece
    ws.equipment = {}
    other.take(ws.pack)
"""
rel = "scenes/fixture.py"
sites = purity.thing_writes_in(sample, rel)
assert len(sites["move"]) == 6, sites
assert purity.thing_writes_in(sample, "engine/holding.py") == {}
assert purity.thing_writes_in(sample, "engine/objects.py") == {}
relative = """
from . import inventory as bag
from .objects import take as lift
def move():
    bag.take(pack, "cord")
    lift(store, obj, who, minute)
"""
assert len(purity.thing_writes_in(relative, "engine/fixture.py").get("move", [])) == 2
assert purity.thing_count_problems({(rel, "move"): 6}, {})  # new writer
assert purity.thing_count_problems({(rel, "move"): 6}, {(rel, "move"): 5})
assert purity.thing_count_problems({}, {(rel, "move"): 1})
assert purity.thing_count_problems({(rel, "move"): 1}, {(rel, "move"): 2})
assert not purity.thing_count_problems({(rel, "move"): 6}, {(rel, "move"): 6})
assert not (bad := purity.thing_writes()), bad
print("ALL PASS")
