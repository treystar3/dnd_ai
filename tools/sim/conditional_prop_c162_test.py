"""(c162) A requested setting changes in place only under its complete, current prerequisite."""
import json
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import clock, ledger, objects
from llm.contracts import ActionIntent
from scenes import physical_request


FREE = "The signal vane slides freely along its guide."
JAMMED = "The signal vane is jammed in its guide."
SETTING = "Its brass bead rests in the upper slot."
OTHER_FACT = "The rim carries three rivets."
DEED = "slide the brass bead into the lower slot"
CONDITION = "if the vane can slide"
LINE = f"Inspect the signal vane. Only {CONDITION}, {DEED}. Otherwise leave it alone."
PASSAGE = "You press the bead along its guide until it slips into the lower slot."
BAD_PAGE = "You carry the vane outside and throw it away."


class Reader(simlib.Stub):
    def a_ConfigurationProposal(self, prompt, request):
        assert not game.store._db.in_transaction
        if self.competing:
            return self.competing
        return dict(kind="adjust", object_words="signal vane", inspection="Inspect the signal vane",
                    prerequisite="Only " + CONDITION, deed=DEED, alternative="Otherwise leave it alone",
                    old_value="upper", new_value="lower")

    def a_ConfigurationAuthority(self, prompt, request):
        assert not game.store._db.in_transaction
        source = json.loads(prompt)["declaration"]
        return dict(effect=getattr(self, "effect", "setting"), complete="do not" not in source and "hand it" not in source)

    def a_ConfigurationReview(self, prompt, request):
        assert not game.store._db.in_transaction
        if self.competing:
            return self.delta
        appearance = json.loads(prompt)["appearance"]
        return dict(supported_delta=True, condition="unmet" if JAMMED in appearance else "met",
                    evidence=JAMMED if JAMMED in appearance else FREE)

    def a_TransferCoverage(self, prompt, request):
        return {"transfers": self.transfers}

    def a_CustodyAuthorization(self, prompt, request):
        return {"authorized": self.authorized}

    def a_ConditionMatch(self, prompt, request):
        return {"equivalent": True}

    def a_Narration(self, prompt, request):
        if '"performed":' in prompt:
            assert not game.store._db.in_transaction
            if '"performed": true' in prompt and '"previous_draft":' in prompt:
                return {"text": PASSAGE}
            return {"text": BAD_PAGE}
        return super().a_Narration(prompt, request)

    def a_ConfigurationPage(self, prompt, request):
        assert not game.store._db.in_transaction
        page = json.loads(prompt)["page"]
        return dict(conveys_result=page == PASSAGE, depicts_withheld_attempt=False,
                    unsupported_claims=[] if page == PASSAGE else ["Carrying the vane away"])

    def a_InspectedConfigurationPage(self, prompt, request):
        facts = json.loads(prompt)
        return dict(**self.a_ConfigurationPage(prompt, request), covers_questions=True,
                    answers=[dict(question_words=facts["inspection_request"], status="established",
                                  page_words=facts["page"], source_quote=facts["observed"])])


stub = Reader("warrior", 91)
stub.competing = None
stub.transfers = stub.authorized = []
simlib.install(stub)
shown = simlib.quiet_console()
config.INVESTIGATION_EVIDENCE = True
game = simlib.campaign("conditional_prop_c162", seed=91, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    actor, place = scene.acting, scene.player_of(scene.acting).location
    original = " ".join((FREE, SETTING, OTHER_FACT))
    changed = original.replace("upper", "lower")
    original_mark = f"signal vane: {original}"
    scene.add_mark(original_mark)
    vane = objects.make(game.store, place, "signal vane", original, made_by="authored", mark=original_mark)
    vane.data["private_owner_record"] = "in trust"
    game.store.save_entity(vane)
    stub.plan = [dict(kind="look", summary="Inspect the signal vane"), dict(kind="pick_up", item=vane.name)]
    baseline = scene.minutes
    scene.play(LINE)
    saved = game.store.load_entity(vane.ref)
    assert saved.data["what"] == changed, "the original conditional request did not change the saved configuration"
    assert saved.data["private_owner_record"] == "in trust" and saved.place == place and saved.state == "here" and not saved.owner
    assert scene.minutes == baseline + clock.OTHER_MINUTES, "the adjustment pays its ordinary action cost once"
    assert any(row["kind"] == "changed" and row["ref"] == vane.ref for row in ledger.last())
    assert any(kind == "narrate" and PASSAGE in words for kind, words in shown)
    scene = game.reopen()
    ambient = [*game.store.load_place(place).marks, *objects.lying_unmarked(game.store, place, scene.minutes)]
    assert any(changed in line for line in ambient) and all("upper slot" not in line for line in ambient)
    blocked = original.replace(FREE, JAMMED)
    saved = game.store.load_entity(vane.ref)
    saved.data["what"] = blocked
    game.store.save_entity(saved)
    stub.plan = [dict(kind="pick_up", item=vane.name)]
    baseline = scene.minutes
    scene.play(LINE)
    assert game.store.load_entity(vane.ref).data["what"] == blocked and scene.minutes == baseline
    assert any(kind == "narrate" and JAMMED in words for kind, words in shown)
    assert any(row.get("physical_publication") == "saved_appearance" for row in ledger.last())
    assert not any(BAD_PAGE in words for _, words in shown)
    assert not scene.pending_clarify and not any(row["kind"] in {"changed", "made"} for row in ledger.last())
    saved = game.store.load_entity(vane.ref)
    saved.data["what"] = original
    game.store.save_entity(saved)
    for line in (LINE + " Actually, do not touch it.", LINE + " Then hand it to the clerk."):
        scene.play(line)
        assert game.store.load_entity(vane.ref).data["what"] == original and scene.minutes == baseline
    assert [o.ref for o in objects.here(game.store, place)] == [vane.ref] and not objects.carried(game.store, actor)
    for mismatch in ({"actor": "another_character"}, {"location": "inn"}, {"revision": -1}, {"appearance": blocked},
                     {"state": "carried"}, {"ref": "object:absent"}):
        steps = physical_request.prepare(scene, LINE, [ActionIntent(kind="other")])
        steps[0]._physical_request = replace(steps[0]._physical_request, **mismatch)
        with patch.object(physical_request, "prepare", return_value=steps):
            scene.play(LINE)
        assert game.store.load_entity(vane.ref).data["what"] == original and scene.minutes == baseline, mismatch

    seal = objects.make(game.store, place, "wax seal", "A wax seal rests on the sill.", made_by="authored")
    spoon = objects.make(game.store, place, "pewter spoon", "The pewter spoon lies on the boards.", made_by="authored")
    condition = "if I am carrying the wax seal"
    deed = "pick up the pewter spoon"
    wording = condition + ", " + deed + "."
    def transfer(source, deed, subject, guard=None):
        return dict(source=source, deed=deed, object_words=subject, action_kind="pick_up", condition=guard)
    guard = dict(words=condition, subject_words="wax seal", ref=seal.ref, relation="held", expected=True)
    stub.transfers = [transfer(wording, deed, "pewter spoon", guard)]
    stub.authorized = [0]
    stub.plan = [dict(kind="pick_up", item=spoon.name)]
    stub.competing = dict(kind="adjust", object_words="pewter spoon", inspection="", prerequisite=condition, deed=deed,
                          alternative="", old_value="lies on the boards", new_value="pick up")
    stub.delta = dict(supported_delta=False, condition="unmet", evidence="lies on the boards")
    scene.play(wording)
    assert game.store.load_entity(spoon.ref).state == "here" and scene.minutes == baseline
    assert any(row["kind"] == "refused" and condition in row["say"] for row in ledger.last()), ledger.last()
    assert not any("physical_publication" in row and row.get("why") == "lies on the boards" for row in ledger.last())

    prefix = "I pick up the wax seal"
    stub.competing.update(object_words="wax seal", inspection=prefix, old_value="the wax seal", new_value="the pewter spoon")
    stub.delta = dict(supported_delta=True, condition="met", evidence=prefix)
    stub.transfers.insert(0, transfer(prefix, prefix, "wax seal"))
    stub.authorized = [0, 1]
    stub.plan = [dict(kind="pick_up", item=seal.name), *stub.plan]
    scene.play(prefix + "; " + wording)
    assert {e.ref for e in objects.carried(game.store, actor)} == {seal.ref, spoon.ref}, "both authorized transfers must stand"
    assert game.store.load_entity(spoon.ref).data["what"] == "The pewter spoon lies on the boards."

    touch = "touch the brass bead in the upper slot"
    wording = condition + ", " + touch + "."
    stub.competing.update(object_words="brass bead", inspection="", deed=touch, old_value="upper", new_value="brass")
    stub.effect = "other"
    stub.delta = dict(supported_delta=True, condition="met", evidence="upper slot")
    stub.transfers = [transfer(wording, touch, "brass bead", guard)]
    stub.authorized = []
    bead = objects.make(game.store, place, "brass bead", "The brass bead sits in the upper slot.", made_by="authored")
    stub.plan = [dict(kind="pick_up", item=bead.name)]
    baseline = scene.minutes
    scene.play(wording)
    assert game.store.load_entity(bead.ref).state == "here" and scene.minutes == baseline
    assert game.store.load_entity(bead.ref).data["what"] == "The brass bead sits in the upper slot."
finally:
    game.close()
print("PASS conditional in-place configurations, complete authority and persistent public appearance")
