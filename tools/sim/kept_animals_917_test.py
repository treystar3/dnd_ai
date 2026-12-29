"""(f917) A kept animal with an owner is approached without a roll, (f1063) one met in the wild is not, and losing one says "it"."""
import sys
from dataclasses import replace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 917)
simlib.install(stub)
shown = simlib.quiet_console()

from engine import combat

NINE = {"goat", "mule", "pony", "draft_horse", "riding_horse", "warhorse", "camel", "mastiff", "cat"}


def play(ws, words, **intent):
    stub.plan = [intent]
    ws.turn(words)


def sight(ws, cid):
    cr = ws.world.bestiary[cid]
    f = combat.fighter_from_creature(cr, 1, "normal", "e1", cr.name, "far")
    ws.keep_quarry(ws.acting, "sight", cr, [f])


g = simlib.campaign("kept_917", cls="warrior", seed=29, minutes=60, location="south_fields")
w = g.scene
w.opening()
assert {c for c, cr in w.world.bestiary.items() if cr.kept} == NINE, "the kept list is exactly the nine"

for cid in ("goat", "mastiff"):
    sight(w, cid)
    with patch.object(w, "resolve", return_value="failure") as rolls:
        play(w, "I reach out and pet it.", kind="other", approach="close_in")
    assert not rolls.called, f"{cid}: a kept animal is approached without a roll"
    assert w.wildlife and not w.combat, f"{cid}: a kept animal is not lost"
    assert w.player_of(w.acting).field.get("approach", {}).get("close"), f"{cid}: the approach is recorded"
    w.forget_quarry(w.acting)

for cid in ("deer", "wolf"):
    sight(w, cid)
    with patch.object(w, "resolve", return_value="failure") as rolls:
        play(w, "I edge closer.", kind="other", approach="close_in")
    assert rolls.called, f"{cid}: a wild animal still rolls"
    w.combat = None
    w.forget_quarry(w.acting)

# (f1063) an owner is what a farm or a town implies: in the forest a goat and a dog are stalked as a deer is
from engine import encounters
where = {p: encounters.owned(w.world, w.world.bestiary["goat"], p) for p in ("south_fields", "parth", "greywood")}
assert where == {"south_fields": True, "parth": True, "greywood": False}, where
indoors = next(p for p in w.world.places.values() if p.parent == "parth" and not p.biome)
assert encounters.owned(w.world, w.world.bestiary["cat"], indoors.id), "a room in a town is in the town"
assert not encounters.owned(w.world, w.world.bestiary["deer"], "south_fields"), "a deer on a farm is nobody's"
from world.loader import Place
w.world.add_place(Place(id="stop_917", name="a stop on the road", type="road", region=w.world.places["parth"].region, biome="urban"))
assert not encounters.owned(w.world, w.world.bestiary["goat"], "stop_917"), "(f1064) a stop on the road takes its land from the nearer town, and is not in it"
w.player.location = "greywood"
for cid in ("goat", "mastiff"):
    sight(w, cid)
    with patch.object(w, "resolve", return_value="failure") as rolls:
        play(w, "I reach out and pet it.", kind="other", approach="close_in")
    assert rolls.called, f"{cid}: with no owner about, it is wild and rolls"
    w.combat = None
    w.forget_quarry(w.acting)
w.player.location = "south_fields"

sight(w, "goat")
with patch.object(w, "resolve", return_value="success") as rolls:
    play(w, "I call it over.", kind="other", approach="draw_closer")
assert rolls.called, "a lure on a kept animal still rolls"

# a kept animal approached is not "concealed" and the narrator is not told it is unseen
sight(w, "goat")
w.narrated = []
with patch.object(w, "narrate", side_effect=lambda line, *a, **k: w.narrated.append(line)):
    play(w, "I walk up to the goat.", kind="other", approach="close_in")
row = [r for r in __import__("engine.ledger", fromlist=["x"]).this_turn() if r.get("observation") == "close_in"] or [None]
told = " ".join(w.narrated)
assert "within reach" in told, told
assert "unseen" not in told.lower() and "Still unseen" not in told, told
assert row[0] is None or row[0].get("concealed") is False, row[0]
w.forget_quarry(w.acting)
g.close()

# the lines: one says "it", a pack says "them"
from engine import encounter_prose
from engine.encounter_prose import Observation

one = Observation("lost", "Raven", 1, False, False, False, True)
many = Observation("lost", "Wolf", 3, False, False, False, True)
assert one.summary() == "You lose sight of it.", one.summary()
assert many.summary() == "You lose sight of them.", many.summary()
assert replace(one, stage="lost_tracks").summary() == "You lose the trail."
assert one.summary() == encounter_prose.lost_line(1, False)
assert replace(one, person=True).summary() == "You lose sight of them.", "a lone person is not it"

# a lone bandit lost through the real path says "them", a lone raven "it"
from engine import ledger
g = simlib.campaign("kept_917b", cls="warrior", seed=31, minutes=60, location="greywood")
w = g.scene
w.opening()
for cid, line in (("bandit", "You lose sight of them."), ("raven", "You lose sight of it.")):
    sight(w, cid)
    ledger.begin()
    w.forget_quarry(w.acting)
    got = encounter_prose.read(w, w.acting, ledger.this_turn()).summary()
    assert got == line, (cid, got)

# the refusal on a stale attentive watch counts the step's own subjects, not the (gone) hunt
from llm import observation_reading as orr
choice = orr.WatchChoice(input_index=0, start=0, source="watch", duration_source="", duration_input=0, concealment_source="", until_rest=False, quarry=True)
for subjects, person, line in ((("a",), False, "You lose sight of it."), (("a",), True, "You lose sight of them."), (("a", "b"), False, "You lose sight of them.")):
    step = orr.AttentiveStep(kind="look", choice=choice, summary="watch", action_source="watch", method="observe_from_here")
    step._place, step._subjects, step._person, step._trail, step._viewer = "nowhere", subjects, person, False, w.acting
    shown.clear()
    w.halted = False
    w.run_step(0, [step], "I keep watching.")
    assert any(line in str(x) for x in shown), (subjects, person, shown)
g.close()
print("ok   kept animals", file=sys.__stdout__)
