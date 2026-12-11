"""(c270) A receiving slot and its receipt keep the exact saved lot and its actual increment."""
import sys
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from engine import actor, inventory as inv


def lot(uid, n, origin="", good="hearty_meal", **fields):
    return inv.make_good(good, n).model_copy(update=dict(uid=uid, origin=origin, **fields))


prey = lot("prey", 1, "prey_animal")
brute = lot("brute", 1, "brute_beast")
bag = [prey.model_copy()]
credits = {}
assert inv.add(bag, brute, 2, credited=credits) is None
assert [i.origin for i in bag] == ["prey_animal", "brute_beast"], "receiving erased the newly cooked brute family"
assert credits == {bag[1].uid: 1} and bag[1].uid != brute.uid
bag = [prey.model_copy()]
assert not inv.fits(bag, brute, 1) and inv.add(bag, brute, 1).model_dump() == brute.model_dump()
for field, value in dict(origin="brute_beast", source="earned", name="fine torch", description="tarred", title="Vigil", item_level=2).items():
    a = lot("A", 2, good="torch")
    b = a.model_copy(update={"uid": "B", field: value})
    assert not inv.fits([a], b, 1), field
    bag = [a]
    assert inv.add(bag, b, 2) is None and len(bag) == 2 and a.quantity == 2

simlib.install(simlib.Stub("warrior", 7))
simlib.quiet_console()
game = simlib.campaign("inventory_credit_c270", seed=7, location="guild_house")
try:
    ws = game.scene
    who = ws.acting
    player = ws.player_of(who)
    player.character.inventory = [lot("P", 9, good="torch")]
    game.store.save_player(player)
    incoming = lot("incoming", 13, good="torch")
    with patch.object(inv.streams, "new_id", side_effect=AssertionError("planning drew an ID")):
        assert not inv.fits(player.character.inventory, incoming, 2)
    with actor.bind(ws.actor), ws.store.character_rows(who), ws.operation("test:c270") as op:
        with patch.object(ws, "pack_slots", return_value=2):
            stowed = ws.to_pack(incoming)
    assert op.state == "committed", op.failure
    ws = game.reopen(opening=False)
    p = ws.store.load_player(who)
    first, second = p.character.inventory
    assert first.quantity == second.quantity == 10 and first.uid == "P"
    row, = [r for r in op.rows if r["kind"] == "gained"]
    assert row["item"] == first.uid and row["lots"] == [first.uid, second.uid] and row["quantities"] == {first.uid: 1, second.uid: 10}
    assert stowed.kept.uid == first.uid and stowed.kept.quantity == 11 and stowed.left.quantity == 2
    assert stowed.packed_ids == (first.uid, second.uid)
    ground = inv.ground_items(game.store.load_place(p.location), game.store.meta.minutes)
    assert [(i.uid, i.quantity) for i in ground] == [("incoming", 2)]
    from scenes.combat_scene import CombatScene
    aftermath = SimpleNamespace(ws=ws, name_of=CombatScene.name_of)
    copied = {incoming.uid: stowed.packed_ids}
    assert CombatScene.final_name(aftermath, stowed.kept, copied) == "torch x11"
    assert CombatScene.final_name(aftermath, stowed.left, copied) == "torch x2"
    words = ws.group_words([(prey, 1), (brute, 1)], origin=True)
    assert inv.label(prey, origin=True) in words and inv.label(brute, origin=True) in words and ws.sold_together(prey, brute), words
finally:
    game.close()
print("ALL PASS")
