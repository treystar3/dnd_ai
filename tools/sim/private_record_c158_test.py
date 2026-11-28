"""An issuer's permission opens a particular physical account for its reader."""
import contextlib
import io
import json
import sys

sys.path.insert(0, ".")
import simlib


class ReaderStub(simlib.Stub):
    def a_ReadingPurpose(self, prompt, request):
        assert not game.store._db.in_transaction
        line = json.loads(prompt)["declaration"]
        return {"purpose": "read_now" if "cast my eyes over" in line else "unclear", "evidence": line}

    def chat(self, **request):
        self.requests.append((request["format"].get("title"), [m["content"] for m in request["messages"]]))
        return super().chat(**request)

    def a_Narration(self, prompt, request):
        self.narrations.append(prompt)
        if "permission" in prompt.lower() and "cannot read" in prompt.lower():
            return {"text": "The cover stays shut. Ask the innkeeper for permission to open it."}
        if self.invent:
            return {"text": "An added line accuses the town baker of taking the lamp."}
        return {"text": "Dust stirs along the sill."}

    def a_RecordInspection(self, prompt, request):
        assert not game.store._db.in_transaction, "the physical inspection called the model inside its transaction"
        if "cast my eyes over" in prompt:
            return {"action": "reads_now", "object_words": "the porter book"}
        return {"action": "other", "object_words": ""}

    def a_RecordDenialReading(self, prompt, request):
        grounded = "Ask the innkeeper for permission" in json.loads(prompt)["page"]
        return {"remains_unread": grounded, "next_step": grounded, "adds_contents_or_delivery": False}


stub = ReaderStub("warrior", 7)
stub.requests, stub.narrations = [], []
stub.invent = False
simlib.install(stub)
simlib.quiet_console()
import config
from engine import entities, features, ledger
from core.interrupts import Interrupt
from ui import console

outputs = []
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note", "panel"):
    console.put(channel, lambda *args, channel=channel, **kw: outputs.append((channel, args)))

SECRET = "I carried the blue spindle upstairs while the bell was still ringing."
seen_by = set()


def play(scene, words, **step):
    stub.plan = [step]
    outputs.clear()
    stub.requests.clear()
    stub.narrations.clear()
    scene.play(words)
    assert scene.stood is True, (words, scene.line_failed)
    for title, messages in stub.requests:
        for message in messages:
            if SECRET in message:
                # (c160) Only the reader's prior published ledger excerpt is available to their action interpreter.
                assert scene.acting in seen_by and title == "ActionPlan", (words, title, scene.acting)
                before, section = message.split("RECENT SUBMISSIONS", 1)
                heading, encoded, after = section.split("\n", 2)
                history = json.loads(encoded)
                receipts = [p["text"] for entry in history for p in entry["shown"] if p["kind"] == "ledger"]
                assert any(SECRET in receipt for receipt in receipts)
                for entry in history:
                    entry["shown"] = [p for p in entry["shown"] if p["kind"] != "ledger"]
                assert SECRET not in str((before, heading, history, after))
    if any(channel == "ledger" and SECRET in str(args) for channel, args in outputs):
        seen_by.add(scene.acting)
    return list(outputs)


def exercise(game):
    config.INVESTIGATION_EVIDENCE = True
    scene = game.scene
    scene.enter("tilted_plough")
    store = game.store
    actor = scene.acting
    contact = next(n for n in scene.present if n.role == "innkeeper")
    author = contact.label(actor)
    place = scene.player_of(actor).location
    public = features.register(scene, place, "the patched footrail", "ledge", "A brass nail is bent sideways.",
                               "known", "authored", extra={"holds": "clue", "clue": "A tuft of green felt catches on the nail.",
                               "interview_contact": contact.id})
    record = features.register(scene, place, "the porter book", "ledge", "A leather book lies on a writing stand.",
                               "known", "authored", extra={"holds": "none", "confidence_source": public.ref,
                               "private_account": SECRET, "account_by": contact.id})
    public.data["confidence"] = {"record_ref": record.ref, "motive": "discretion", "requires": "evidence", "risk": "work"}
    store.save_entity(public)
    other = scene.player_of(actor).model_copy(deep=True)
    other.character.id = "fenn"
    store.save_player(other, "fenn")

    def grant(who, **replacements):
        src = store.load_entity(public.ref)
        observation = src.data.setdefault("observations", {}).setdefault(who, {"text": src.data["clue"], "minute": scene.minutes})
        observation["record_access"] = {"contact": contact.id, "record_ref": record.ref, "minute": scene.minutes, **replacements}
        store.save_entity(src)

    def inspect(**step):
        return play(scene, "I read the porter book.", **({"kind": "search", "seek": record.name} | step))

    def reading(who):
        return store.load_entity(record.ref).data.get("readings", {}).get(who)

    def journal():
        return [line for line in scene.journal_data()["facts"] if SECRET in line]

    play(scene, "I walk to the porter book.", kind="move", destination=record.ref)
    assert scene.player_of(actor).spot == record.ref and not reading(actor)
    denied = inspect()
    assert not reading(actor) and not journal() and SECRET not in str(denied)
    assert any(row["kind"] == "refused" and author in row["why"] for row in ledger.last()), (
        "reading before permission did not identify the issuer who can open the record", ledger.last())
    assert "permission" in str(denied)
    print("PASS an unearned read names the next move without supplying the account", file=sys.__stdout__)

    grant(actor, contact="wrong_person")
    inspect()
    assert not reading(actor)
    grant(actor, record_ref=public.ref)
    inspect()
    assert not reading(actor)
    grant(actor)
    record = store.load_entity(record.ref)
    record.data["account_by"] = "another_author"
    store.save_entity(record)
    inspect()
    assert not reading(actor)
    del record.data["account_by"]
    store.save_entity(record)
    inspect()
    assert not reading(actor)
    record.data["account_by"] = contact.id
    store.save_entity(record)
    src = store.load_entity(public.ref)
    src.data["confidence"]["record_ref"] = public.ref
    store.save_entity(src)
    inspect()
    assert not reading(actor)
    src.data["confidence"]["record_ref"] = record.ref
    store.save_entity(src)
    print("PASS issuer, grant, source and record must refer to each other", file=sys.__stdout__)

    play(scene, "I walk to the patched footrail.", kind="move", destination=public.ref)
    assert scene.player_of(actor).spot == public.ref
    inspect()
    assert not reading(actor)
    play(scene, "I walk to the porter book.", kind="move", destination=record.ref)
    assert scene.player_of(actor).spot == record.ref
    unrelated = "I search the floor beside the porter book for my dropped earring."
    for seek in ("my dropped earring", "", record.ref):
        assert SECRET not in str(play(scene, unrelated, kind="search", seek=seek)) and not reading(actor)
    assert SECRET not in str(play(scene, "I look around.", kind="look")) and not reading(actor)
    assert SECRET not in str(play(scene, "I polish the porter book.", kind="other", summary="polish the book")) and not reading(actor)
    assert SECRET not in str(play(scene, "If the keeper leaves, I read the porter book.", kind="look", seek=record.ref)) and not reading(actor)
    assert SECRET not in str(play(scene, '"I read the porter book."', kind="search", seek=record.ref)) and not reading(actor)
    print("PASS arriving, looking around and seeking another thing never spend the grant", file=sys.__stdout__)

    with store.character_rows("fenn") as ok:
        assert ok
        scene.player = store.load_player()
        play(scene, "I walk to the porter book.", kind="move", destination=record.ref)
        assert SECRET not in str(inspect(kind="look")) and not journal() and not reading("fenn")
    scene.player = store.load_player()
    config.INVESTIGATION_EVIDENCE = False
    minute = scene.minutes
    stub.invent = True
    try:
        seen = inspect(kind="look", checks=["perception"], mark="A false mark invented by the reader.")
    finally:
        stub.invent = False
    assert "accuses the town baker" not in str(seen) and not stub.narrations
    assert "A false mark invented by the reader." not in store.load_place(place).marks
    exact = [args[0] for channel, args in seen if channel == "ledger" and SECRET in args[0]]
    assert len(exact) == 1 and author in exact[0] and record.name in exact[0], seen
    assert all(SECRET not in str(args) for channel, args in seen if channel != "ledger")
    first = reading(actor)
    assert first["text"] == SECRET and first["by"] == author and first["contact"] == contact.id and first["minute"] == minute
    original = journal()
    assert len(original) == 1 and author in original[0] and record.name in original[0].lower()
    assert SECRET not in str(store.load_story()) and SECRET not in str(ledger.last())
    grant_before = features.observation(store.load_entity(public.ref), actor)["record_access"].copy()
    inspect(kind="other", seek="", summary="read the porter book")
    assert reading(actor) == first and journal() == original and not any(row["kind"] == "found" for row in ledger.last())
    assert features.observation(store.load_entity(public.ref), actor)["record_access"] == grant_before
    print("PASS a granted physical read publishes the attributed words once and keeps them out of prose", file=sys.__stdout__)

    scene = game.reopen()
    store = game.store
    assert journal() == original and reading(actor) == first
    play(scene, "I look around.", kind="look")
    assert SECRET not in str(outputs) and SECRET not in str(store.load_story())
    with store.character_rows("fenn"):
        scene.player = store.load_player()
        assert not journal() and SECRET not in str(inspect())
        grant("fenn")
        scene.crash_after_commit = "action:search"
        try:
            play(scene, "I cast my eyes over the porter book.", kind="search", seek=record.ref)
        except Interrupt:
            pass
        else:
            raise AssertionError("the action did not reach the crash after its commit")
        assert reading("fenn") and SECRET not in str(outputs)
        assert any("cast my eyes over" in str(prompts) and "physical record" in str(prompts) for _, prompts in stub.requests)
    outputs.clear()
    scene = game.reopen()
    store = game.store
    assert scene.acting == actor and SECRET not in str(outputs) and store.unshown()
    with store.character_rows("fenn"):
        scene.player = store.load_player()
        outputs.clear()
        assert scene.recover_unshown() and not scene.recover_unshown()
        assert sum(SECRET in str(args) for channel, args in outputs if channel == "ledger") == 1
        assert len(journal()) == 1
    scene.player = store.load_player()
    record = store.load_entity(record.ref)
    record.data["private_account"] = "A later addition in a different hand."
    record.name = "the rebound book"
    record.place = "trading_square"
    store.save_entity(record)
    entities.move(store, record, "gone", scene.minutes, "retired")
    entities.move(store, store.load_entity(public.ref), "gone", scene.minutes, "retired")
    scene = game.reopen()
    store = game.store
    assert journal() == original
    assert SECRET not in str(store.journal_tail(80)) and SECRET not in str(store.load_story())
    print("PASS separate readers, a later edition, retired sources, reload and switch off preserve the original journals", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("private_record_c158", seed=7, minutes=640, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
print("ALL PASS")
