"""(c158) Similar public names and a record's outside do not authorize reading the writing inside."""
import contextlib
import io
import json
import sys

sys.path.insert(0, ".")
import simlib


class ReadingStub(simlib.Stub):
    def a_ReadingPurpose(self, prompt, request):
        assert not game.store._db.in_transaction
        return {"purpose": "read_now", "evidence": "turn to the writing in the copper dial log"}

    def a_RecordInspection(self, prompt, request):
        assert not game.store._db.in_transaction
        assert SECRET not in prompt
        self.inspections.append(json.loads(request["messages"][-1]["content"]))
        return self.reading


stub = ReadingStub("warrior", 7)
stub.inspections = []
simlib.install(stub)
simlib.quiet_console()
import config
from engine import features, ledger
from ui import console

SECRET = "I exchanged the night watch with my sister before dawn."
CLUE = "A spiral is engraved beneath the third rivet."
outputs = []
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    console.put(channel, lambda *args, **kw: outputs.extend(map(str, args)))


def play(scene, words, **step):
    stub.plan = [step]
    outputs.clear()
    stub.inspections.clear()
    scene.play(words)
    assert scene.stood, (words, scene.line_failed)
    return "\n".join(outputs)


def exercise(game):
    config.INVESTIGATION_EVIDENCE = True
    scene = game.scene
    place = "tilted_plough"
    scene.enter(place)
    actor = scene.acting
    npc = next(n for n in scene.present if n.role == "innkeeper")
    public = features.register(scene, place, "the copper dial", "ledge", "A dial is fastened with four rivets.", "known",
                               "authored", extra={"holds": "clue", "clue": CLUE, "interview_contact": npc.id})
    record = features.register(scene, place, "the copper dial log", "ledge", "A linen cover protects the log.", "known",
                               "authored", extra={"holds": "none", "private_account": SECRET,
                                                   "account_by": npc.id, "confidence_source": public.ref})
    public.data["confidence"] = {"record_ref": record.ref, "motive": "Care for the watch.",
                                 "requires": "A firsthand description.", "risk": "The crew could lose their posts."}
    game.store.save_entity(public)
    problems = []

    def check(ok, why):
        if not ok:
            problems.append(why)

    def read_row():
        return game.store.load_entity(record.ref).data.get("readings", {}).get(actor)

    play(scene, "I walk to the copper dial.", kind="move", destination=public.ref)
    stub.reading = {"action": "reads_now", "object_words": "the copper dial"}
    page = play(scene, "I inspect the copper dial.", kind="search", seek=public.name)
    observed = features.observation(game.store.load_entity(public.ref), actor)
    check(observed and observed["text"] == CLUE and CLUE in page and not read_row(),
          "a longer private title intercepted inspection of the public clue")
    check(not any(row["kind"] == "refused" for row in ledger.last()), "refused access to an ordinary public feature")
    source = game.store.load_entity(public.ref)
    row = source.data.setdefault("observations", {}).setdefault(actor, {"text": CLUE, "minute": scene.minutes})
    row["record_access"] = {"contact": npc.id, "record_ref": record.ref, "minute": scene.minutes}
    game.store.save_entity(source)
    play(scene, "I walk to the copper dial log.", kind="move", destination=record.ref)
    for seek in (public.name, record.ref):
        page = play(scene, "I inspect the copper dial.", kind="look", seek=seek)
        check(SECRET not in page and not read_row(), f"substituted the longer title when the reader chose {seek}")
        check("Go to the copper dial." in page and scene.player_of(actor).spot == record.ref,
              "the exact public dial needs a concrete next action from across the room")
    page = play(scene, "I read the dial.", kind="look", seek=record.ref)
    check(SECRET not in page and not read_row(), "ambiguous shared words selected the private record underfoot")

    stub.reading = {"action": "reads_now", "object_words": "the copper dial log"}
    for action in ("I examine the copper dial beside the copper dial log.",
                   "I search the floor beside the copper dial log for a missing pin."):
        page = play(scene, action, kind="look", seek=record.ref)
        check(SECRET not in page and not read_row(), "treated the landmark as the object being searched: " + action)

    stub.reading = {"action": "other", "object_words": ""}
    for action in ("I inspect the copper dial log. Only its cover, without reading the entries. Is the binding frayed?",
                   "I read the copper dial log. Actually, leave the writing alone. I examine the stitching.",
                   "I inspect the copper dial log."):
        page = play(scene, action, kind="look", seek=record.ref)
        check(SECRET not in page and not read_row(), f"published private writing for {action}")
        check(stub.inspections and stub.inspections[-1].get("action") == action, "did not compare the entire declaration: " + action)

    stub.reading = {"action": "reads_now", "object_words": "the copper dial log"}
    natural = "I turn to the writing in the copper dial log to find who took the night watch."
    page = play(scene, natural, kind="look", seek=record.ref)
    check(SECRET in page and read_row() and read_row()["text"] == SECRET, "a deliberate paraphrased read did not open the granted account")
    page = play(scene, "I read the copper dial log.", kind="search", seek=record.name)
    check(SECRET in page and not stub.inspections, "an explicit unqualified read needed a second interpretation")
    assert not problems, "\n".join(str(p) for p in problems)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("record_referent_c158", seed=7, minutes=640, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
print("PASS public inspection, conflicting and ambiguous targets, whole-action scope, and deliberate private reading")
