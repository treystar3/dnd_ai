"""(c155) A promise about the result of work cannot silently become payment for time spent."""
import sys
from dataclasses import replace

sys.path.insert(0, ".")
import config
import simlib
from engine import objects, operation
from scenes import agreement_reader as reader, lodging_agreement

keeper = {"id": "host", "name": "Ann", "role": "innkeeper", "eligible": True}
lathe = {"ref": "lathe", "name": "the foot lathe", "state": "here", "incarnation": 0}
ctx = reader.ReadingScene("worker", "inn", 3, "host", (keeper,), (), (lathe,))
arms = reader.schema_for(ctx).model_json_schema()["$defs"]
assert "New0mend" in arms and lathe["ref"] in arms["New0mend"]["properties"]["object_ref"]["enum"], (
    "the grammar cannot represent the requested restoration of an intact workpiece")
missing = reader.schema_for(replace(ctx, objects=())).model_json_schema()["$defs"]
assert "" in missing["New0mend"]["properties"]["object_ref"]["enum"], "the unseen workpiece cannot be proposed"


class Reader(simlib.Stub):
    chosen = {}
    basis = {}
    checks = []

    def a_AgreementPlan(self, request, settings):
        return {"actions": [self.chosen]}

    def a_WorkBasis(self, request, settings):
        self.checks.append((request, operation.current()))
        return self.basis


stub = Reader("warrior", 8)
simlib.install(stub)
page = simlib.quiet_console()
config.LODGING_AGREEMENTS = True


def examine(label, name, state, task, initial, independent, expect, object_words="", tool="", words=None, reward="a bed"):
    game = simlib.campaign("object_terms_c155_" + label, seed=8, minutes=600, location="tilted_plough")
    try:
        scene, store = game.scene, game.store
        scene.enter("tilted_plough")
        host = next(n for n in scene.present if n.role == "innkeeper")
        obj = None
        with scene.operation("test", "what is on the inn floor"):
            if state:
                obj = objects.make(store, "tilted_plough", name, minute=scene.minutes)
                if state == "broken":
                    objects.change(store, obj, "broken", scene.minutes)
            if tool:
                objects.make(store, "tilted_plough", tool, minute=scene.minutes)
        line = words or ("Could I earn a bed by " + task + "?")
        stub.chosen = dict(kind="talk", purpose="offer", source=line, task=task, performance=initial, reward="lodging",
                           stance="own", issuer=host.id, suitable=True)
        if initial == "mend":
            stub.chosen.update(object_words=name, object_ref=obj.ref if obj else "")
        stub.basis = {"basis": independent, "object_words": object_words, "reward_words": reward}
        stub.checks.clear()
        page.clear()
        before = scene.minutes
        scene.play(line)
        assert not scene.last_crash, scene.last_failure
        offers = lodging_agreement.candidates(scene, scene.acting)
        shown = " ".join(str(s) for _, s in page).lower()
        if expect == "unavailable":
            assert not offers and not scene.player_of(scene.acting).room and scene.minutes == before, (label, offers, shown)
            assert "not agreed" in shown and "offer is open" not in shown, (label, shown)
            if obj:
                assert name in shown and "intact" in shown, (label, shown)
        else:
            assert len(offers) == 1 and offers[0]["performance"] == expect, (label, offers, shown)
        if initial == "mend" and state:
            assert not stub.checks, (label, "an explicit physical request was audited a second time")
        else:
            assert len(stub.checks) == 1 and stub.checks[0][1] is None and line in stub.checks[0][0], (label, stub.checks)
        print("PASS", label)
    finally:
        game.close()


examine("stool_control", "stool", "here", "putting the stool back into service",
        "shift", "object_result", "unavailable", "the stool")
examine("intact", "foot lathe", "here", "making the foot lathe run true again", "mend", "", "unavailable")
examine("intact_wrong_mode", "foot lathe", "here", "making the foot lathe run true again",
        "shift", "object_result", "unavailable", "foot lathe")
examine("absent", "foot lathe", "", "making the foot lathe run true again", "mend", "object_result", "unavailable", "foot lathe")
examine("absent_wrong_mode", "foot lathe", "", "making the foot lathe run true again",
        "shift", "object_result", "unavailable", "foot lathe")
examine("broken", "foot lathe", "broken", "making the foot lathe run true again", "mend", "", "mend")
examine("activity", "pewter cups", "here", "washing the pewter cups", "shift", "labor", "shift")
examine("equipment", "pewter cups", "", "washing the mugs with the brush", "shift", "labor", "shift", tool="brush")
examine("labor_misread_as_result", "linen", "", "folding the linen", "mend", "labor", "shift")
examine("absent_uncertain", "waterwheel", "", "getting the waterwheel turning", "mend", "unclear", "unavailable")
examine("bare_work_is_not_an_exchange", "cask", "", "Rehoop the cask", "mend", "labor", "unavailable",
        words="Rehoop the cask.", reward="the cask")
