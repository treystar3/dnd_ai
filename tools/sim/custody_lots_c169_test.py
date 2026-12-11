"""(c169) A transfer conserves the selected objects, their origins and both holders' inventories."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.models import Item
from engine import inventory as inv
from npc.models import NPC


def herb(uid, n, origin="upland"):
    return Item(uid=uid, base="goods", good="silverleaf", name="silverleaf",
                quantity=n, origin=origin, source="the pass", trait={"notes": ["dried"]})


def snapshot(bag):
    return [item.model_dump() for item in bag]


def refused(source, destination, uid, count, capacity, **kwargs):
    before = snapshot(source), snapshot(destination)
    with patch.object(inv.streams, "new_id", side_effect=AssertionError("a refusal consumed an id")):
        assert inv.move_lots(source, destination, uid, count, capacity, **kwargs) == []
    assert (snapshot(source), snapshot(destination)) == before


old = dict(id="keeper", name="Cora", people="human", role="smith", location="forge",
           memories=[{"day": 1, "turn": 2, "text": "Received a ring."}])
npc = NPC.model_validate(old)
assert npc.possessions == [] and npc.possession_givers == {}
assert "possessions" not in npc.model_dump() and "possession_givers" not in npc.model_dump()
ring = Item(uid="a1", name="Silver ring", base="ring", rarity="rare",
            source="Mira", relic={"name": "Shale", "uses": 2}, reforged=True)
twin = ring.model_copy(deep=True, update={"uid": "a2", "source": "Vera"})
bag = [twin, ring]
assert inv.find(bag, "silver ring") is None
assert inv.find(bag, "silver ring from Mira") == ring
assert inv.find(bag, "silver ring", unambiguous=True) is None
with patch.object(inv.streams, "new_id", side_effect=AssertionError("a whole lot changed identity")):
    assert inv.move_lots(bag, npc.possessions, ring.uid, 1, 1) == [ring]
assert bag == [twin] and npc.possessions == [ring]
npc.possession_givers[ring.uid] = "mira"
saved = NPC.model_validate_json(npc.model_dump_json())
assert saved.possessions == [ring] and saved.possession_givers == {"a1": "mira"}
assert NPC.model_validate(old).possessions == []
refused(bag, saved.possessions, twin.uid, 1, 1)
refused(bag, [], twin.uid, 2, 2)

first, other, spare, distinct = herb("first", 2), herb("other", 3, "valley"), herb("spare", 4), herb("distinct", 3)
distinct.trait["notes"].append("fresh")
source, target = [distinct, other, spare, first], [herb("held", 1)]
assert inv.find([spare, first], "silverleaf", unambiguous=True) == spare
assert inv.find(source, "silverleaf", unambiguous=True) is None
for bad_count in (0, -1, True, 1.5, 7):
    refused(source, target, first.uid, bad_count, 10)
refused(source, target, "absent", 1, 10)
refused(source, target, first.uid, 4, 2)
refused(source, target, first.uid, 4, 10, eligible_uids={"first", "other"})
refused(source, target, first.uid, 1, 10, eligible_uids={"spare"})
refused(source, source, first.uid, 1, 10)
refused([first, first.model_copy()], target, first.uid, 1, 10)
refused(source, [first.model_copy()], first.uid, 1, 10)

before = snapshot(source), snapshot(target)
try:
    with patch.object(inv.streams, "new_id", side_effect=RuntimeError("split interrupted")):
        inv.move_lots(source, target, first.uid, 4, 3)
except RuntimeError:
    pass
else:
    raise AssertionError("a partially moved lot requires a new id")
assert (snapshot(source), snapshot(target)) == before

with patch.object(inv.streams, "new_id", side_effect=["spare", "cut"]):
    moved = inv.move_lots(source, target, first.uid, 4, 3)
assert [(it.uid, it.quantity) for it in moved] == [("first", 2), ("cut", 2)]
assert target[0].uid == "held" and target[1:] == moved
assert [(it.uid, it.quantity) for it in source] == [("distinct", 3), ("other", 3), ("spare", 2)]
assert moved[1].model_dump(exclude={"uid"}) == spare.model_dump(exclude={"uid"})
moved[1].trait["notes"].append("delivered")
assert spare.trait == {"notes": ["dried"]}
with patch.object(inv.streams, "new_id", side_effect=AssertionError("return changed object identity")):
    assert inv.move_lots(target, source, "cut", 2, 4, eligible_uids={"cut"}) == [moved[1]]
assert target == [herb("held", 1), first] and source[-1].uid == "cut"
print("Custody lots conserve inventory, identity and provenance.")
