"""(f943) A first arrival is told as a first arrival, though the place was peopled before the character came (a second saved character
in the same campaign, or a place peopled by an earlier visit of another's). enter() sets `revisit` (the PLACE has been peopled) and
`first_arrival` (THIS character has not been here); both can hold. Then the arrival carries no changed-doings lines ("who has moved on
since") and the narrator is not told "the player has been here before". The same character's second arrival still has both.
Marks: [red] fails before the fix; [pinned] holds before and after.
Cases: a town (parth), and a building inside a town (tilted_plough), each peopled first and then entered by a character that has not been there.
Run: python tools/sim/first_arrival_943_test.py"""
import os
import random
import sys
from pathlib import Path

os.environ["MERAVIA_NO_SERVER"] = "1"
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simlib
from storage.campaign import CampaignStore, PlayerState
from world.loader import load_world
from npc.traits import load_traits
from scenes.world import WorldScene
from engine import doings
from ui import console

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)

import shutil
shutil.rmtree("saves/first_arrival_943", ignore_errors=True)
simlib.install(simlib.Stub("warrior", 1))
world = load_world()
store = CampaignStore.open_or_create("first_arrival_943"); store.meta.seed = 3; store.save_meta()
char, _ = simlib.make_character("warrior", random.Random(2))
store.save_player(PlayerState(character=char, location="parth"))
console.put("narrate", lambda text: None)
MARK = "Somebody has moved on to something else."
doings.changed_lines = lambda changes, who=None: [MARK]          # a change to tell, whoever the character is

ws = WorldScene(store, world, load_traits(), store.load_player())
for place in ("parth", "tilted_plough"):
    ws.enter(place)                                              # an earlier visit peoples the place
    ws._arrival_lines = []
    ws.player.visited.remove(place)                              # this character has not been here: the place is peopled, the visit is new
    other = "guild_house" if place == "parth" else "parth"
    ws.enter(other)
    ws._arrival_lines = []
    ws.enter(place)
    check(f"[setup] {place}: the place is peopled and the visit is new", ws.revisit and ws.first_arrival)
    check(f"[red] {place}: the first arrival has no changed-doings line", MARK not in (ws.__dict__.get("_arrival_lines") or []), ws._arrival_lines)
    check(f"[red] {place}: the narrator is not told the player has been here before", "been here before" not in ws.brevity(), ws.brevity())
    ws._arrival_lines = []
    ws.enter(other)
    ws._arrival_lines = []
    ws.enter(place)
    check(f"[pinned] {place}: the second arrival is a return", ws.revisit and not ws.first_arrival)
    check(f"[pinned] {place}: it has the changed-doings line", MARK in (ws.__dict__.get("_arrival_lines") or []), ws._arrival_lines)
    check(f"[pinned] {place}: the narrator is told they were here before", "been here before" in ws.brevity(), ws.brevity())

shutil.rmtree("saves/first_arrival_943", ignore_errors=True)
print("\nFAILED: " + ", ".join(bad) if bad else "\nALL PASS")
sys.exit(1 if bad else 0)
