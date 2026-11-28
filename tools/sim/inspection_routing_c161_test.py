"""(c161) Inspection references leave separately identified subjects to their own ordinary actions."""
import contextlib
import io
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib

from engine import features, ledger, objects

CLUE = "Two twisted wire loops hold the faceplate on."
PRIVATE = "The steward lent the blue dye to the sailmaker."
SECOND = "The evening shift drew four hundred fathoms of cord."


class Reader(simlib.Stub):
    def a_FocusedInspection(self, prompt, request):
        return self.focused

    def a_RecordInspection(self, prompt, request):
        return self.legacy

    def a_ReadingPurpose(self, prompt, request):
        assert not game.store._db.in_transaction
        line = json.loads(prompt)["declaration"]
        return {"purpose": self.purpose or ("exterior" if "outside" in line else "read_now"), "evidence": line}

    def a_RecordExteriorReading(self, prompt, request):
        return {"grounded_exterior_only": False, "unsupported_details": []}

    def a_Narration(self, prompt, request):
        return {"text": CLUE if CLUE in prompt else "The shadows stretch across the floor."}


stub = Reader("warrior", 29)
stub.purpose = ""
simlib.install(stub)
shown = simlib.quiet_console()
import config


def exercise(game):
    config.INVESTIGATION_EVIDENCE = True
    scene = game.scene
    place = "tilted_plough"
    scene.enter(place)
    actor = scene.acting
    keeper = next(n for n in scene.present if n.role == "innkeeper")

    def part(name, appearance, **extra):
        return features.register(scene, place, name, "ledge", appearance, "known", "authored", extra=extra)

    def pair(clue_name, book_name, declaration):
        source = part(clue_name, "A tin faceplate is fixed to the wood.", holds="clue", clue=CLUE, interview_contact=keeper.id)
        book = part(book_name, "A bundle of pages lies under a canvas flap.", holds="none", confidence_source=source.ref,
                    account_by=keeper.id, private_account=declaration)
        source.data["confidence"] = {"record_ref": book.ref, "motive": "care", "requires": "evidence", "risk": "exposure"}
        game.store.save_entity(source)
        return source, book

    drum, book = pair("the sounding drum", "the steward's folio", PRIVATE)
    rack, second = pair("the rope rack", "the tally book", SECOND)
    loose = objects.make(game.store, place, "alabaster spindle", "An alabaster spindle lies by the stand.", minute=scene.minutes)
    held = objects.make(game.store, place, "brass thimble", "A brass thimble catches the light.", minute=scene.minutes)
    assert not objects.take(game.store, held, actor, scene.minutes)
    failures = []

    def check(test, detail):
        if not test:
            failures.append(detail)

    def play(line, **action):
        shown.clear()
        stub.plan = [action]
        start = scene.minutes
        scene.play(line)
        assert scene.stood, (line, scene.line_failed)
        return str(shown), scene.minutes - start

    def cover():
        stub.legacy = {"action": "exterior", "object_words": book.name}
        page, _ = play(f"I examine the cover of {book.name}.", kind="look", seek=book.ref)
        assert book.data["what"] in page

    def focus(action, words, ref):
        stub.focused = {"action": action, "object_words": words, "subject_ref": ref}

    play(f"I go to {drum.name}.", kind="move", destination=drum.ref)
    saved = game.store.load_entity(drum.ref)
    saved.data["now"] = {"collapsed": 0}
    game.store.save_entity(saved)
    reason = features.open_now(saved, scene.minutes)[1]
    page, elapsed = play(f"I search {drum.name} for marks.", kind="search", seek=drum.ref)
    check(reason in page and not elapsed and CLUE not in page and not features.observation(game.store.load_entity(drum.ref), actor)
          and any(row["kind"] == "refused" and row["why"] == reason.rstrip(".") for row in ledger.last()),
          "a direct search of an inaccessible tracked clue did not return the barrier before discovery")
    saved.data["now"] = {}
    game.store.save_entity(saved)
    cover()
    focus("other", "it", "")
    page, _ = play(f"I inspect it for scratches, by which I mean {drum.name}.", kind="search", seek=drum.ref)
    check(CLUE in page and features.observation(game.store.load_entity(drum.ref), actor),
          "the player's explicit replacement of the earlier subject lost the search of the sounding drum")
    focus("inspect", "it", drum.ref)
    page, _ = play("I inspect it for wire loops.", kind="look", seek="wire loops")
    check(CLUE in page, "the detail sought on the identified drum was mistaken for a different physical subject")
    page, elapsed = play("I search it for my missing earring.", kind="search", target=drum.ref, seek="my missing earring")
    check(CLUE not in page and not elapsed, "the focused search replaced its separate quarry with a rereading of the drum")
    play(f"I search {drum.name}.", kind="search", seek=drum.ref)
    page, _ = play(f"I inspect it, specifically {loose.name}.", kind="look", seek=loose.ref)
    check(CLUE not in page, "a contradictory scope reading published the old clue for a newly named loose object")

    for obj in (loose, held):
        cover()
        focus("other", "it", obj.ref if obj == held else "")
        with patch.object(scene, "on_look", wraps=scene.on_look) as look:
            page, _ = play(f"I examine it for damage, specifically {obj.name}.", kind="look", seek=obj.ref if obj == held else obj.name)
        check(look.called and not any(s in page for s in (PRIVATE, SECOND)), f"could not look at {obj.name}")
    cover()
    n = stub.calls.get("FocusedInspection", 0)
    with patch.object(scene, "on_look", wraps=scene.on_look) as look:
        play(f"I examine {loose.name} and check it for chips.", kind="look", seek=loose.name)
    check(look.called and stub.calls.get("FocusedInspection", 0) == n,
          "a secondary pronoun in an explicitly named object's description invoked the previous inspection")

    for seek in ("potters' sleeves", ""):
        cover()
        focus("other", "their", "")
        with patch.object(scene, "on_other", wraps=scene.on_other) as attempt:
            page, _ = play("I examine their sleeves to tell which of the potters worked with red clay.", kind="other", seek=seek)
        check(attempt.called and PRIVATE not in page, f"a clothing inspection lost its ordinary ruling with seek={seek!r}")
    cover()
    focus("other", "it", "")
    page, elapsed = play("I read it.", kind="other")
    check(elapsed == 0 and PRIVATE not in page and not game.store.load_entity(book.ref).data.get("readings"),
          "an ungrounded 'other' answer acted on the private subject")

    for source, record in ((drum, book), (rack, second)):
        saved = game.store.load_entity(source.ref)
        saved.data.setdefault("observations", {})[actor] = {
            "text": CLUE, "minute": scene.minutes,
            "record_access": {"contact": keeper.id, "record_ref": record.ref, "minute": scene.minutes}}
        game.store.save_entity(saved)
    play(f"I go to {book.name}.", kind="move", destination=book.ref)
    stub.legacy = {"action": "reads_now", "object_words": book.name}
    page, _ = play(f"I examine {book.name}'s cover without reading the entries.", kind="look", seek=book.ref)
    check(book.data["what"] in page and PRIVATE not in page and not game.store.load_entity(book.ref).data.get("readings"),
          "a named exterior restriction did not survive a wrong private-scope reading")
    stub.purpose = "conditional"
    page, elapsed = play(f"I consult {book.name} only when the steward lends me a lantern.", kind="search", seek=book.ref)
    check(not elapsed and PRIVATE not in page and not game.store.load_entity(book.ref).data.get("readings")
          and not any(row["kind"] == "refused" for row in ledger.last()),
          "a qualified named read changed state or charged time before its condition was settled")
    stub.purpose = ""
    stub.legacy = {"action": "reads_now", "object_words": book.name}
    page, elapsed = play(f"I read {book.name} if the keeper signals twice.", kind="look", seek=book.ref)
    check(PRIVATE not in page and not elapsed and not game.store.load_entity(book.ref).data.get("readings"),
          "a second reader's positive label bypassed an unresolved condition on a named record")
    cover()
    stub.plan = [{"kind": "wait", "wait_until": "night"}, {"kind": "look", "seek": book.ref}]
    shown.clear()
    before = scene.minutes
    scene.play(f"I read {book.name} if the steward turns over the hourglass.")
    check(scene.minutes == before and PRIVATE not in str(shown) and scene.pending_clarify,
          "the planner turned a prerequisite into waiting time before attempting the inspection")
    for line, pointer in (("I want to read it now.", "it"), ("I look over its entries.", "its"),
                          ("I run my finger down its writing to find what the steward signed.", "its writing")):
        cover()
        focus("reads_now", pointer, book.ref)
        stub.legacy = {"action": "other", "object_words": ""}
        page, _ = play(line, kind="look", seek="it")
        check(PRIVATE in page, f"the new request could not read the previously inspected folio: {line}")

    stub.legacy = {"action": "reads_now", "object_words": book.name}
    page, _ = play(f"I read {book.name} to see if the steward signed it.", kind="look", seek=book.ref)
    check(PRIVATE in page, "a question about the entry was treated as a prerequisite to reading")

    play(f"I go to {second.name}.", kind="move", destination=second.ref)
    cover()
    focus("reads_now", "it", book.ref)
    stub.legacy = {"action": "reads_now", "object_words": "it"}
    page, _ = play("I turn it to the light and read its last entry.", kind="look", seek="it")
    check(SECOND not in page and not game.store.load_entity(second.ref).data.get("readings"),
          "a reference to the remote folio disclosed the other permitted book underfoot")
    cover()
    focus("other", second.name, second.ref)
    stub.legacy = {"action": "exterior", "object_words": second.name}
    page, _ = play(f"I examine it, {second.name}, from the outside.", kind="look", seek=second.ref)
    check(second.data["what"] in page and game.store.inspection_focus(actor, None) == second.ref and SECOND not in page,
          "two independently grounded readings could not switch to the other book's exterior")
    cover()
    focus("other", book.name, second.ref)
    page, elapsed = play(f"I examine it, {second.name}, from the outside.", kind="look", seek=second.ref)
    check(not elapsed and not game.store.inspection_focus(actor, None) and SECOND not in page,
          "conflicting named and resolved private targets authorized the other book")
    assert not failures, "\n" + "\n".join(failures)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("inspection_routing_c161", seed=29, minutes=650, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
print("PASS named subjects, open rulings, indirect inspection language and guarded record identity")
