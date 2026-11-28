"""An exterior inspection describes the physical object. A nearby landmark is no inspection."""
import contextlib
import io
import json
import sys

sys.path.insert(0, ".")
import simlib

APPEARANCE = "A spotted brown volume sits on a stand. Blue linen stitches hold the cover together."
SECRET = "I left the blue spindle beneath the cracked rain barrel."
FALSE = "The first entry names the surgeon who carried off the missing comb."
GOOD = "Blue linen stitches join the cover of the spotted brown volume."
FLOOR = "You bend down to search the floorboards."


class ExteriorStub(simlib.Stub):
    def a_ReadingPurpose(self, prompt, request):
        assert not game.store._db.in_transaction
        return {"purpose": "read_now", "evidence": "read each entry to myself"}

    def chat(self, **request):
        self.requests.append(json.dumps(request["messages"], ensure_ascii=False))
        return super().chat(**request)

    def a_RecordInspection(self, prompt, request):
        assert not game.store._db.in_transaction
        self.scopes.append(json.loads(prompt))
        return self.scope

    def a_Narration(self, prompt, request):
        public = "exterior" in prompt.casefold()
        self.writers.append((public, prompt))
        if public:
            assert not game.store._db.in_transaction
            if self.failure == "writer":
                raise ConnectionError("controlled exterior writer outage")
        return {"text": self.draft}

    def a_RecordExteriorReading(self, prompt, request):
        assert not game.store._db.in_transaction
        if self.failure == "reader":
            raise ConnectionError("controlled exterior reader outage")
        return {"grounded_exterior_only": json.loads(prompt)["page"] == GOOD, "unsupported_details": []}


stub = ExteriorStub("warrior", 5)
stub.requests, stub.scopes, stub.writers = [], [], []
stub.draft, stub.failure, stub.scope = FLOOR, "", {"action": "other", "object_words": ""}
simlib.install(stub)
simlib.quiet_console()
from engine import features, ledger
from ui import console

shown = []
for channel in ("narrate", "ledger", "note"):
    console.put(channel, lambda *args, channel=channel, **kw: shown.append((channel, " ".join(map(str, args)))))


def exercise(game):
    scene, store = game.scene, game.store
    scene.enter("tilted_plough")
    actor, place = scene.acting, scene.player_of(scene.acting).location
    npc = next(n for n in scene.present if n.role == "innkeeper")
    src = features.register(scene, place, "the knife shelf", "ledge", "A greasy shelf runs along the wall.", "known", "authored",
                            extra={"holds": "clue", "clue": "Three brass nails pierce the rail.", "interview_contact": npc.id})
    record = features.register(scene, place, "the dispatch book", "ledge", APPEARANCE, "known", "authored",
                               extra={"holds": "none", "account_by": npc.id, "private_account": SECRET, "confidence_source": src.ref})
    src.data["confidence"] = {"record_ref": record.ref, "motive": "duty", "requires": "firsthand evidence", "risk": "blame"}
    store.save_entity(src)
    scene.player_of(actor).spot = record.ref
    store.save_player(scene.player_of(actor))

    def play(raw, *, kind="look", seek=record.ref, draft=FALSE, scope="other", obj="", failure=""):
        stub.scope = {"action": scope, "object_words": obj}
        stub.draft, stub.failure = draft, failure
        shown.clear()
        stub.requests.clear()
        stub.scopes.clear()
        stub.writers.clear()
        stub.plan = [{"kind": kind, "seek": seek}]
        scene.play(raw)
        assert scene.stood is True and SECRET not in str(stub.requests), (raw, scene.line_failed)
        return [line for _, line in shown]

    def unread():
        assert not store.load_entity(record.ref).data.get("readings")
        assert not any(row.get("what") == "account" for row in ledger.last())
        assert SECRET not in str(scene.journal_data())

    cover = "I inspect the dispatch book. Only its cover, without reading the entries. Is the binding frayed?"
    stitch = "I study the stitching on the dispatch book. I keep it shut."
    for raw, draft, failure, expected in ((cover, FALSE, "", APPEARANCE), (stitch, FALSE, "", APPEARANCE),
                                          (cover, GOOD, "", GOOD), (stitch, GOOD, "reader", APPEARANCE),
                                          (cover, FALSE, "writer", APPEARANCE), (stitch, SECRET, "", APPEARANCE)):
        page = play(raw, draft=draft, failure=failure)
        assert expected in page and FALSE not in page and SECRET not in page, (raw, page)
        assert stub.scopes[-1]["action"] == raw
        assert stub.writers and all(public and APPEARANCE in prompt for public, prompt in stub.writers)
        assert all("HOW NARRATION SOUNDS HERE" in prompt for public, prompt in stub.writers)
        assert FALSE not in str(store.load_story()) and store.load_story()[1]["text"] == expected
        unread()
    print("PASS the cover is a real inspection; good exterior prose survives and rejected prose never reaches the page or saved story", file=sys.__stdout__)
    assert APPEARANCE in play(stitch, obj="the stitching")
    unread()

    for raw, kind, seek in (("I search the floor beside the dispatch book for a dropped earring.", "search", record.ref),
                            ("I look for a missing button on the stand beside the dispatch book.", "look", ""),
                            ("I polish my buckle at the counter.", "other", "")):
        page = play(raw, kind=kind, seek=seek, draft=FLOOR)
        assert APPEARANCE not in page and not any(public for public, prompt in stub.writers), (raw, page)
        unread()
    print("PASS the book as a landmark and unrelated actions retain their ordinary handlers", file=sys.__stdout__)

    src = store.load_entity(src.ref)
    grant = {"contact": npc.id, "record_ref": record.ref, "minute": scene.minutes}
    src.data["observations"] = {actor: {"text": src.data["clue"], "minute": scene.minutes, "record_access": grant}}
    store.save_entity(src)
    assert GOOD in play(cover, draft=GOOD, scope="exterior", obj="the dispatch book")
    unread()
    assert SECRET not in str(play("I read the scratched inscription on the stand.", scope="reads_now", obj="the stand", draft=FLOOR))
    unread()
    alias = "I turn the pages of the spotted brown volume on its stand and read each entry to myself."
    extra = features.register(scene, place, "the laundry book", "ledge", "A spotted brown volume rests near the basin.",
                              "known", "authored", extra={"holds": "none"})
    assert SECRET not in play(alias, scope="reads_now", obj="the spotted brown volume", draft=FLOOR)
    unread()
    extra.data["what"] = "A yellow book rests near the basin."
    store.save_entity(extra)
    assert SECRET in str(play(alias, scope="reads_now", obj="the spotted brown volume"))
    assert store.load_entity(record.ref).data["readings"][actor]["text"] == SECRET
    assert features.observation(store.load_entity(src.ref), actor)["record_access"] == grant
    print("PASS a unique published appearance identifies a deliberate authorized reading; a shared appearance identifies neither", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("record_exterior_c158", seed=5, minutes=640, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
print("ALL PASS")
