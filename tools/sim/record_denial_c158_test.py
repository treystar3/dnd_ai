"""An unread document's refusal stays usable if the writer or its page reader fails."""
import contextlib
import io
import json
import sys

sys.path.insert(0, ".")
import simlib


FILLER = "[scene x]"
INVENTED = "In the margin you make out a prayer asking the mason to conceal a silver pin."
GOOD = "The guild master keeps a hand on the cover. You will have to ask for permission before you can read it."
SECRET = "I left the copper bowl beside a flowering hawthorn."


class Stub(simlib.Stub):
    draft = GOOD
    failure = ""

    def a_ReadingPurpose(self, prompt, request):
        assert not game.store._db.in_transaction
        return {"purpose": "read_now", "evidence": "read the inkstand register"}

    def a_RecordInspection(self, prompt, request):
        assert not game.store._db.in_transaction
        return {"action": "reads_now", "object_words": "the inkstand register"}

    def a_Narration(self, prompt, request):
        if "unread" in prompt.casefold() or "without permission" in prompt.casefold():
            self.writer.append((game.store._db.in_transaction, prompt))
            if self.failure == "writer":
                raise ConnectionError("controlled refusal writer outage")
            return {"text": self.draft}
        return {"text": "You cross the boards to the inkstand."}

    def a_RecordDenialReading(self, prompt, request):
        self.readers.append((game.store._db.in_transaction, prompt))
        if self.failure == "reader":
            raise ConnectionError("controlled refusal checker outage")
        data = json.loads(prompt)
        return {"remains_unread": data["page"] == GOOD, "next_step": data["page"] == GOOD,
                "adds_contents_or_delivery": "mason" in data["page"]}


stub = Stub("warrior", 11)
stub.writer, stub.readers = [], []
simlib.install(stub)
simlib.quiet_console()
from core.interrupts import Interrupt
from engine import features, ledger
from ui import console

shown = []
for channel in ("narrate", "say", "ledger", "note"):
    console.put(channel, lambda *args, channel=channel, **kwargs: shown.append((channel, " ".join(map(str, args)))))


def exercise(game):
    scene = game.scene
    scene.enter("guild_house")
    place, actor = scene.player_of(scene.acting).location, scene.acting
    issuer = next(n for n in scene.present if n.role == "guild_master")
    public = features.register(scene, place, "the pantry rail", "ledge", "There is a cut in the rail.", "known", "authored",
                               extra={"holds": "clue", "clue": "The fresh cut exposes a copper fleck.", "interview_contact": issuer.id})
    record = features.register(scene, place, "the inkstand register", "ledge", "A paper register rests on a writing stand.",
                               "known", "authored", extra={"holds": "none", "private_account": SECRET, "account_by": issuer.id,
                               "confidence_source": public.ref})
    public.data["confidence"] = {"record_ref": record.ref, "motive": "duty", "requires": "evidence", "risk": "blame"}
    game.store.save_entity(public)
    scene.player_of(actor).spot = record.ref
    game.store.save_player(scene.player_of(actor))

    def play(draft=GOOD, failure="", *, approach=False, crash=False):
        stub.draft, stub.failure = draft, failure
        stub.writer.clear()
        stub.readers.clear()
        shown.clear()
        stub.plan = [{"kind": "search", "seek": record.ref}]
        words = "I read the inkstand register."
        if approach:
            stub.plan.insert(0, {"kind": "move", "destination": record.ref})
            words = "I walk to the inkstand register and read the inkstand register."
        if crash:
            scene.crash_after_commit = "action:search"
        scene.play(words)
        assert scene.stood is True and sum(row["kind"] == "refused" for row in ledger.last()) == 1, (
            scene.stood, ledger.last(), [(op.kind, op.failure) for op in scene.line_failed], shown)
        assert not game.store.load_entity(record.ref).data.get("readings") and not features.observation(game.store.load_entity(public.ref), actor)
        assert SECRET not in str(stub.writer + stub.readers + shown) and SECRET not in str(game.store.load_story())
        return [line for channel, line in shown if channel == "narrate"]

    for draft, fail in ((FILLER, ""), (INVENTED, ""), (SECRET, ""), (GOOD, "reader"), (GOOD, "writer")):
        page = play(draft, fail)
        assert any("speak with " + issuer.label(actor) in line.lower() for line in page), (draft, fail, page)
        assert draft not in page and game.store.load_story()[1]["text"] in page
        assert stub.writer and not any(tx for tx, _ in stub.writer + stub.readers), "the model ran inside SQLite"
        assert stub.readers or fail == "writer" or draft in (FILLER, SECRET)
    print("PASS filler, invented content, writer and checker outages keep the committed refusal actionable", file=sys.__stdout__)
    assert GOOD in play()
    assert game.store.load_story()[1]["text"] == GOOD and len(stub.writer) == len(stub.readers) == 1
    print("PASS a grounded model-written denial reaches the page unchanged", file=sys.__stdout__)

    scene.player_of(actor).spot = public.ref
    game.store.save_player(scene.player_of(actor))
    assert any("go to the inkstand register" in line.lower() for line in play(FILLER))
    page = play(INVENTED, approach=True)
    assert scene.player_of(actor).spot == record.ref and len(page) >= 2
    assert "cross the boards" in page[0] and "speak with " + issuer.label(actor) in page[-1].lower(), page
    assert not any(tx for tx, _ in stub.writer + stub.readers)
    assert game.store.load_story()[1]["text"] == page[-1]
    print("PASS the approach and refusal remain in order on a compound line and after saving", file=sys.__stdout__)

    closed = game.store.load_entity(record.ref)
    closed.data["open"] = "low_tide"
    now = next(t for t in range(scene.minutes, scene.minutes + 2000) if not features.open_now(closed, t)[0])
    game.store.meta.minutes = now
    game.store.save_meta()
    game.store.save_entity(closed)
    expected = features.open_now(closed, now)[1]
    assert expected in play(INVENTED)
    try:
        play(INVENTED, crash=True)
    except Interrupt:
        pass
    else:
        raise AssertionError("missed the simulated interruption")
    visible_before = list(shown)
    scene = game.reopen()
    assert any("tide" in line.lower() and "water should be out" in line.lower() for _, line in shown[len(visible_before):])
    assert not game.store.unshown() and not game.store.load_entity(record.ref).data.get("readings")
    print("PASS the existing timed-barrier explanation survives an interruption immediately after commit", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("record_denial_c158", seed=11, minutes=640, location="guild_house")
    try:
        exercise(game)
    finally:
        game.close()
print("ALL PASS")
