"""(c209) A fully specified position can be checked against its requested future effect."""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import config
import simlib
from engine import features, objects
from scenes import contract_physical as rules


def exact_placement():
    with closing(simlib.campaign("exact_placement_c209", seed=112, location="tilted_plough")) as game:
        ws = game.scene
        ws.enter("tilted_plough")
        support = next(e for e in features.here(game.store, "tilted_plough") if features.operable(e))
        with ws.operation("test", "portable subject"):
            item = objects.make(game.store, "tilted_plough", "a tin washer", minute=ws.minutes)
        occ = dict(actor=ws.acting, roles=dict(item=item.ref, support=support.ref), setting="",
                   incarnations=dict(item=item.data["incarnation"], support=support.data["incarnation"]))
        for effect, right, wrong in (("FallsOnOpening", "pinched", "moving"), ("TravelsOnOpening", "moving", "fixed")):
            partial = dict(occ, method="", activity="position", relation="", delegated=["relation"], desired_effect=effect)
            explicit = dict(partial, method="Place", relation=right, delegated=[])
            with patch.object(rules.REGISTRY, "solve", side_effect=AssertionError("Direct acts do not run discovery")):
                exact = rules.compile_result(ws, ws.acting, explicit, discovery=False)
                assert exact["status"] == "ready" and len(exact["terms"]) == 1, exact
                for refused in (dict(explicit, relation=wrong), dict(explicit, relation=""), dict(explicit, delegated=["relation"])):
                    assert not rules.compile(ws, ws.acting, refused, discovery=False), refused
            found, = rules.compile(ws, ws.acting, partial)
            native, = exact["terms"]
            assert native == found and found["relation"] == right, (native, found)
            assert item.name in found["label"] and rules.PUBLIC_EFFECTS[effect]["description"] in found["label"]
            assert not rules.compile(ws, ws.acting, partial, discovery=False)
        assert game.store.load_entity(support.ref).data["operable"]["position"] == "closed"
        assert game.store.load_entity(item.ref).data["physical_item"]["relation"] == "floor"


if __name__ == "__main__":
    with simlib.install(simlib.Stub("warrior", 112)), patch.object(config, "ACTION_CONTRACT_PILOT", True):
        simlib.quiet_console()
        exact_placement()
    print("c209 exact proposals: future effects, alternate placement, source-bound relation and index-free verification passed")
