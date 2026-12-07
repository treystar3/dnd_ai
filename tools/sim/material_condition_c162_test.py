"""(c162) A declared physical prerequisite governs the act, including after earlier committed steps."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import inventory, ledger, objects

REJECT = "Your fingers close on the strand, but the spool slips away."
ACCEPT = "The tally is still out of your hands. You leave the spool where it lies."


class Reader(simlib.Stub):
    def a_Narration(self, prompt, request):
        if "pick up the copper spool" in prompt:
            return {"text": ACCEPT if '"previous_draft":' in prompt else REJECT}
        return super().a_Narration(prompt, request)

    def a_ConfigurationPage(self, prompt, request):
        facts = json.loads(prompt)
        assert not game.store._db.in_transaction
        self.page_facts = facts
        bad = facts["page"] == REJECT
        return dict(conveys_result=True, depicts_withheld_attempt=bad, unsupported_claims=[])

    def a_MaterialCoverage(self, prompt, request):
        assert not game.store._db.in_transaction
        return {"clauses": self.clauses}

    def a_TransferCoverage(self, prompt, request):
        assert not game.store._db.in_transaction
        return {"transfers": [c for c in self.clauses if c["kind"] == "action"]}

    def a_ConditionMatch(self, prompt, request):
        return {"equivalent": "chimes" not in prompt}

    def a_CustodyAuthorization(self, prompt, request):
        import json
        effects = json.loads(prompt)["effects"]
        return {"authorized": [e["index"] for e in effects if "touch" not in e["deed"]]}

    def a_OrdinaryQualification(self, prompt, request):
        return {"reading": "ordinary" if "after all" in prompt else "dependent"}


stub = Reader("warrior", 37)
simlib.install(stub)
shown = simlib.quiet_console()
config.INVESTIGATION_EVIDENCE = True
game = simlib.campaign("material_condition_c162", seed=37, minutes=610, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    actor = scene.acting
    key = objects.make(game.store, "tilted_plough", "ivory tally", "A smooth tally lies here.", made_by="authored")
    spool = objects.make(game.store, "tilted_plough", "copper spool", "A small spool lies here.", made_by="authored")
    condition = "if I am carrying the ivory tally"
    deed = "pick up the copper spool"
    line = condition + ", " + deed + "."
    gated = dict(kind="action", source=line, deed=deed, action_kind="pick_up", object_words="copper spool",
                 condition=dict(words=condition, subject_words="ivory tally", ref=key.ref, relation="held", expected=True))
    stub.plan = [dict(kind="pick_up", item=spool.name)]
    stub.clauses = [gated]
    before = scene.minutes
    scene.play(line)
    assert game.store.load_entity(spool.ref).state == "here" and scene.minutes == before, "unmet prerequisite still picked up the spool"
    assert not scene.pending_clarify and any(r["kind"]=="refused" for r in ledger.last()), "known false condition needs a disposition"
    assert any(ACCEPT in words for _, words in shown) and all(REJECT not in words for _, words in shown), "published an attempt that never began"
    assert stub.page_facts["prerequisite"] == condition and stub.page_facts["performed"] is False
    assert game.store.load_story()[1]["physical_publication"] == "model"
    touch = "touch the copper spool with one finger"
    lies = "if the ivory tally lies here"
    mistaken = dict(gated, source=lies + ", " + touch + ".", deed=touch,
                    condition=dict(words=lies, subject_words=key.name, ref=key.ref, relation="on_ground", expected=True))
    stub.plan = [dict(kind="other", summary=touch)]
    stub.clauses = [mistaken]
    scene.play(mistaken["source"])
    assert game.store.load_entity(spool.ref).state == "here", "touching a spool authorized taking it"
    prefix = "I pick up the ivory tally"
    stub.plan = [dict(kind="pick_up", item=key.name), dict(kind="pick_up", item=spool.name)]
    stub.clauses = [dict(kind="action", source=prefix, deed="pick up", action_kind="pick_up", object_words="ivory tally"),
                    dict(gated, deed="pick up", condition=dict(gated["condition"], ref="", subject_words='"the ivory tally"'))]
    scene.play(prefix + "; " + line)
    assert game.store.load_entity(key.ref).owner == actor
    assert game.store.load_entity(spool.ref).owner == actor, "second step did not use the newly committed holding"
    scene = game.reopen()
    assert all(game.store.load_entity(e.ref).owner == actor for e in (key, spool))
    mixed = "if I am carrying the ivory tally and the clock chimes"
    deed = "drop the copper spool"
    conditional_drop = mixed + ", " + deed + "."
    stub.plan = [dict(kind="drop", item=spool.name)]
    stub.clauses = [dict(kind="action", source=conditional_drop, deed=deed, action_kind="drop", object_words="copper spool",
                         condition=dict(words=mixed, subject_words="ivory tally", ref=key.ref, relation="held", expected=True))]
    scene.play(conditional_drop)
    assert game.store.load_entity(spool.ref).owner == actor, "a true half of a condition authorized the whole request"
    # (c162) A model cannot authorize an unconditional prefix by dropping a player's qualification.
    stub.plan = [dict(kind="drop", item=spool.name)]
    stub.clauses = [dict(kind="action", source="drop the copper spool", deed="drop the copper spool", action_kind="drop", object_words="copper spool")]
    scene.play("Only if the miller gives the signal, drop the copper spool.")
    assert game.store.load_entity(spool.ref).owner == actor, "an omitted prerequisite became permission"
    moonpetal = inventory.make_good("moonpetal")
    me = scene.player_of(actor)
    me.character.inventory.append(moonpetal)
    scene.store.save_player(me)
    clause = "if I carry the " + moonpetal.name
    wording = clause + ", " + deed + "."
    stub.clauses = [dict(kind="action", source=wording, deed=deed, action_kind="drop", object_words="copper spool",
                         condition=dict(words=clause, subject_words=moonpetal.name, ref="stock:" + moonpetal.uid, relation="held"))]
    scene.play(wording)
    assert game.store.load_entity(spool.ref).state == "here", "the guard ignored an item in the actual pack"
    duplicate = objects.make(game.store, "tilted_plough", moonpetal.name, "There is a second here.", made_by="authored")
    wording = condition + ", drop the " + moonpetal.name + "."
    stub.plan = [dict(kind="drop", item=moonpetal.name)]
    stub.clauses = [dict(gated, source=wording, deed="drop the " + moonpetal.name, action_kind="drop", object_words=moonpetal.name)]
    scene.play(wording)
    assert game.store.load_entity(duplicate.ref).state == "here" and any(i.uid == moonpetal.uid for i in scene.pack)
    for words, elapsed in (("I wait ten minutes after all.", 10), ("I wait ten minutes after the miller waves.", 0)):
        stub.plan = [dict(kind="wait", wait_minutes=10)]
        stub.clauses = [dict(kind="other", source=words)]
        before = scene.minutes
        scene.play(words)
        assert scene.minutes - before == elapsed, (words, scene.minutes - before)
finally:
    game.close()
print("PASS declared prerequisites, dependent physical actions and save")
