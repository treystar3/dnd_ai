"""(c161) A previous inspection supplies its subject. The current words decide what happens to it."""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib

CLUE = "Two yellow threads are caught beneath the pointer."
SECRET = "I sent the spare sail to the eastern ferry before the bell."
COVER = "A black leather cover is fastened with a brass stud."
FILLER = "You finish the inspection and straighten up."


class InspectionStub(simlib.Stub):
    def a_PublicInspection(self, prompt, request):
        assert SECRET not in prompt and CLUE not in prompt and not game.store._db.in_transaction
        return {"purpose": "unclear", "object_words": "the tension gauge"}

    def a_ReadingPurpose(self, prompt, request):
        assert SECRET not in prompt and not game.store._db.in_transaction
        return self.purpose

    def a_ObservationPage(self, prompt, request):
        assert SECRET not in prompt and not game.store._db.in_transaction
        accept = self.accept or bool(self.revision and self.revision in prompt)
        return {"conveys_observation": accept, "adds_or_contradicts": not accept, "unsupported_details": []}

    def a_RecordInspection(self, prompt, request):
        assert SECRET not in prompt
        return self.named

    def a_FocusedInspection(self, prompt, request):
        assert not game.store._db.in_transaction
        assert SECRET not in prompt
        self.comparisons.append(prompt)
        if self.focused is None:
            raise ConnectionError("a controlled failure reading the current inspection")
        return self.focused

    def a_RecordExteriorReading(self, prompt, request):
        return {"grounded_exterior_only": True, "unsupported_details": ["The character straightens up without examining anything."]}

    def a_Narration(self, prompt, request):
        if self.revision and "previous_draft" in prompt:
            return {"text": self.revision}
        return {"text": (self.draft or CLUE) if CLUE in prompt else FILLER}


stub = InspectionStub("warrior", 13)
stub.named = {"action": "other", "object_words": ""}
stub.focused, stub.comparisons = None, []
stub.draft, stub.accept, stub.revision = "", True, ""
stub.purpose = {"purpose": "read_now", "evidence": "I read it again"}
simlib.install(stub)
simlib.quiet_console()

import config
from engine import entities, features, ledger
from ui import console

shown = []
for channel in ("narrate", "ledger", "note", "say", "npc_says"):
    console.put(channel, lambda *args, **kw: shown.extend(map(str, args)))


def exercise(game):
    config.INVESTIGATION_EVIDENCE = True
    config.OBSERVATION_PAGE_TRIAL = True
    scene = game.scene
    scene.enter("tilted_plough")
    actor, place = scene.acting, scene.player_of(scene.acting).location
    issuer = next(n for n in scene.present if n.role == "innkeeper")
    gauge = features.register(scene, place, "the tension gauge", "ledge", "A wire holds the pointer in place.",
                              "known", "authored", extra={"holds": "clue", "clue": CLUE, "interview_contact": issuer.id})
    book = features.register(scene, place, "the sail repair register", "ledge", COVER, "known", "authored",
                             extra={"holds": "none", "private_account": SECRET, "account_by": issuer.id,
                                    "confidence_source": gauge.ref})
    gauge.data["confidence"] = {"record_ref": book.ref, "motive": "discretion", "requires": "evidence", "risk": "work"}
    game.store.save_entity(gauge)
    problems = []

    def check(condition, message):
        if not condition:
            problems.append(message)

    def play(words, **step):
        shown.clear()
        stub.comparisons.clear()
        stub.plan = [step]
        before = scene.minutes
        scene.play(words)
        assert scene.stood, (words, scene.line_failed)
        return "\n".join(shown), scene.minutes - before

    def reading(who):
        return game.store.load_entity(book.ref).data.get("readings", {}).get(who)

    def observation(who):
        return features.observation(game.store.load_entity(gauge.ref), who)

    def focus(action, ref):
        stub.focused = {"action": action, "subject_ref": ref, "object_words": "it"}

    def exterior():
        stub.named = {"action": "exterior", "object_words": book.name}
        page, _ = play(f"I examine the cover of {book.name}.", kind="look", seek=book.ref)
        assert COVER in page, ("the named exterior control failed", page)

    def unresolved(words, seek):
        before = reading(scene.acting)
        page, elapsed = play(words, kind="look", seek=seek)
        check(elapsed == 0, f"{words} charged {elapsed} minutes with an unresolved subject")
        check(SECRET not in page and CLUE not in page and FILLER not in page and reading(scene.acting) == before,
              f"{words} displayed or committed a completed inspection with an unresolved subject")
        check(not any(r["kind"] == "found" for r in ledger.last()), f"{words} recorded a discovery")

    play(f"I go to {gauge.name}.", kind="move", destination=gauge.ref)
    page, _ = play(f"I search {gauge.name} for my missing ring.", kind="look", target=gauge.ref, seek="my missing ring")
    check(not observation(actor) and CLUE not in page, "looking for a different object discovered the feature's clue")
    page, _ = play(f"I search {gauge.name} closely for wire.", kind="look", target=gauge.ref, checks=["perception"])
    assert observation(actor) and CLUE in page, "the named public search never found its physical clue"
    original = observation(actor)
    scene = game.reopen()
    focus("inspect", gauge.ref)
    stub.draft, stub.accept = "The pointer is bare, with no thread caught there.", False
    page, _ = play("I inspect it again.", kind="look", seek="it")
    check(stub.draft not in page, "the released page reversed the committed observation")
    stub.draft, stub.accept = "", True
    check(CLUE in page and bool(stub.comparisons), "a public clue could not be inspected by reference after reopening")
    check(observation(actor) == original and not any(r["kind"] == "found" for r in ledger.last()),
          "rereading a public observation created a new discovery")
    stub.draft, stub.accept = "The pin is perfectly bare.", False
    stub.revision = "Beneath the pointer, a pair of yellow threads lie caught together."
    page, _ = play("I inspect it again.", kind="look", seek="it")
    check(stub.revision in page and stub.draft not in page, "the writer's faithful revision did not reach the page")
    stub.draft, stub.accept, stub.revision = "", True, ""
    page, _ = play("I inspect it once more.", kind="look", seek="it")
    check(CLUE in page and stub.comparisons and observation(actor) == original,
          "the published rereading could not support the next inspection")

    grant = {"contact": issuer.id, "record_ref": book.ref, "minute": scene.minutes}
    source = game.store.load_entity(gauge.ref)
    source.data["observations"][actor]["record_access"] = grant.copy()
    game.store.save_entity(source)
    play(f"I go to {book.name}.", kind="move", destination=book.ref)
    exterior()
    focus("exterior", book.ref)
    page, _ = play("I examine it, only the cover, without reading the entries.", kind="look", seek="it")
    check(COVER in page and SECRET not in page and not reading(actor), "the book's cover was not inspected in isolation")

    exterior()
    focus("unclear", "")
    unresolved("I inspect it.", "it")
    exterior()
    focus("reads_now", gauge.ref)
    unresolved("I read it.", gauge.ref)
    exterior()
    stub.focused = None
    unresolved("I read it.", "it")

    for words, purpose in (("I inspect its clasp without opening it.", "exterior"),
                           ("I read it only if the keeper brings a key.", "conditional")):
        exterior()
        focus("reads_now", book.ref)
        stub.focused["object_words"] = "its" if "clasp" in words else "it"
        stub.purpose = {"purpose": purpose, "evidence": words}
        page, _ = play(words, kind="look", seek="it")
        check(SECRET not in page and not reading(actor), "a guessed read overcame the current terms: " + words)
    stub.purpose = {"purpose": "read_now", "evidence": "I read it again"}
    exterior()
    focus("inspect", book.ref)
    stub.focused["object_words"] = "I examine it again, but only its cover. I leave it shut."
    stub.purpose = {"purpose": "read_now", "evidence": "I leave it shut."}
    page, _ = play(stub.focused["object_words"], kind="look")
    check(COVER in page and SECRET not in page and not reading(actor), "a quoted exclusion was accepted as authority to open the record")
    exterior()
    focus("reads_now", book.ref)
    stub.focused["object_words"] = "its"
    stub.purpose = {"purpose": "read_now", "evidence": "read the entries"}
    page, _ = play("I examine its spine. I do not read the entries.", kind="look")
    check(SECRET not in page and not reading(actor), "a positive substring from a negated clause authorized private access")
    stub.purpose = {"purpose": "read_now", "evidence": "I read it again"}
    exterior()
    scene = game.reopen()
    focus("reads_now", book.ref)
    page, _ = play("I read it.", kind="look", seek="it")
    check(SECRET in page and reading(actor) and reading(actor)["text"] == SECRET and bool(stub.comparisons),
          "the actor's own committed exterior inspection did not support a fresh read after reopen")
    check(observation(actor)["record_access"] == grant, "reading changed the original permission")
    focus("reads_now", book.ref)
    stub.focused["object_words"] = "I read it again, right here."
    page, _ = play("I read it again, right here.", kind="look")
    check(SECRET in page, "the current phrase included a verb and a qualifier around the correct subject")
    page, _ = play(f"I read {book.name}.", kind="search", seek=book.ref)
    assert SECRET in page, "the named protected read control failed"
    original_reading = reading(actor)
    focus("exterior", book.ref)
    page, _ = play("I inspect it from the outside without opening the register.", kind="look", seek="it")
    check(COVER in page and SECRET not in page and reading(actor) == original_reading,
          "the previous successful read was repeated on a request to inspect only the outside")

    other = scene.player_of(actor).model_copy(deep=True)
    other.character.id = "weaver"
    game.store.save_player(other, "weaver")
    with game.store.character_rows("weaver"):
        scene.player = game.store.load_player()
        assert scene.player_of("weaver").spot == book.ref
        stub.named = {"action": "reads_now", "object_words": "it"}
        focus("reads_now", book.ref)
        unresolved("I read it.", book.ref)
        check(not observation("weaver") and not reading("weaver"), "the second character inherited a subject or permission")
        exterior()
        focus("reads_now", book.ref)
        page, _ = play("I read it.", kind="look", seek="it")
        check(not reading("weaver") and SECRET not in page and not observation("weaver")
              and any(r["kind"] == "refused" and issuer.label("weaver") in r["why"] for r in ledger.last()),
              "the second character's own grounded subject bypassed its keeper or failed to identify who grants access")
    scene.player = game.store.load_player()

    exterior()
    entities.move(game.store, game.store.load_entity(book.ref), "gone", scene.minutes, "removed from the loft")
    focus("reads_now", book.ref)
    unresolved("I read it.", book.ref)
    assert not problems, "\n" + "\n".join(problems)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("grounded_inspection_c161", seed=13, minutes=640, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
print("PASS private and public inspection scope, reload, actor identity and unresolved references")
