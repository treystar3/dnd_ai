"""(c162) A flattened look can still bind the physical method and the public subject in the declaration."""
import contextlib
import io
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import clock, features, ledger, objects


class Reader(simlib.Stub):
    def a_FocusedInspection(self, prompt, request):
        return self.focused

    def a_MaterialInspection(self, prompt, request):
        facts = json.loads(prompt)
        assert facts["declaration"] == self.line and not game.store._db.in_transaction
        assert all(secret not in prompt for secret in self.hidden)
        self.candidates = facts["visible"]
        return self.reading

    def a_InspectionEvidence(self, prompt, request):
        facts = json.loads(prompt)
        assert not game.store._db.in_transaction
        return self.authority or {"examines_now": True, "subject_words": self.reading.get("object_words", ""),
                                  "supports_detail": True, "evidence_quote": facts["observation"]}

    def a_ObjectHandling(self, prompt, request):
        assert not game.store._db.in_transaction
        return self.handling

    def a_Clarify(self, prompt, request):
        return {"speaker": "narrator", "line": "Which one did you mean?"}

    def a_ObservationPage(self, prompt, request):
        self.publication = json.loads(prompt)
        return {"conveys_observation": True, "adds_or_contradicts": False, "unsupported_details": []}

    def a_UnresolvedObservationPage(self, prompt, request):
        verdict = self.a_ObservationPage(prompt, request)
        return {**verdict, "leaves_question_open": self.bad_answer not in self.publication["page"]}

    def a_FollowupObservationPage(self, prompt, request):
        verdict = self.a_ObservationPage(prompt, request)
        unsupported = self.bad_answer and self.bad_answer in self.publication["page"]
        return {**verdict, "answer": "unsupported" if unsupported else "open", "source_quote": "",
                "answer_words": self.good_answer or self.publication["page"]}

    def a_ObservationLimit(self, prompt, request):
        self.publication = {**self.publication, "page": json.loads(prompt)["continuation"]}
        return {"conveys_uncertainty": self.bad_answer not in self.publication["page"], "asserts_answer_or_new_fact": False}

    def a_Narration(self, prompt, request):
        if self.bad_answer and self.question in prompt:
            return {"text": self.good_answer if "previous_draft" in prompt else self.bad_answer}
        if '"inspected_in_place": true' in prompt and "shutter" in prompt:
            return {"text": "The oak shutter screens a lamp." if "screens a lamp" in prompt else "The linen shutter covers a basin."}
        return {"text": next((s for s in self.hidden if s in prompt), "A shaft of light crosses the floor.")}


stub = Reader("warrior", 23)
stub.authority = None
stub.bad_answer = stub.good_answer = stub.question = ""
stub.handling = {"inspect_in_place": False, "keeps_object": False, "source_words": "", "method_words": "", "detail_words": ""}
stub.hidden = ("Five shallow pits follow the rim. The center is smooth.",
               "One willow strip has been replaced with copper wire.")
simlib.install(stub)
shown = simlib.quiet_console()


def exercise(game):
    config.INVESTIGATION_EVIDENCE = config.OBSERVATION_PAGE_TRIAL = True
    scene = game.scene
    place = "tilted_plough"
    scene.enter(place)
    actor = scene.acting
    plate = features.register(scene, place, "the sounding plate", "ledge", "A black iron disc rests against the wall.",
                              "known", "authored", extra={"holds": "clue", "clue": stub.hidden[0]})
    lid = features.register(scene, place, "the creel lid", "ledge", "A woven oval rests on the bench.",
                            "known", "authored", extra={"holds": "clue", "clue": stub.hidden[1]})
    loose = objects.make(game.store, place, "tin whistle", "A tin whistle lies by the bench.", minute=scene.minutes)

    def play(line, **action):
        shown.clear()
        stub.line, stub.publication, stub.candidates = line, {}, []
        stub.plan = [action or {"kind": "look", "summary": line}]
        start = scene.minutes
        scene.play(line)
        assert scene.stood, (line, scene.line_failed)
        return str(shown), scene.minutes - start

    def observe(ref, words, method, detail=""):
        stub.reading = {"purpose": "observe", "subject_ref": ref, "object_words": words,
                        "method_words": method, "detail_words": detail}

    def saved(part):
        return features.observation(game.store.load_entity(part.ref), actor)

    play("I go to the sounding plate.", kind="move", destination=plate.ref)
    before = stub.calls.get("MaterialInspection", 0)
    play("I look around.", kind="look")
    assert stub.calls.get("MaterialInspection", 0) == before and not saved(plate)
    play("I look at the sounding plate.", kind="look", target=plate.ref)
    assert stub.calls.get("MaterialInspection", 0) == before and not saved(plate)
    play("I look at the tin whistle.", kind="look", seek=loose.ref)
    assert stub.calls.get("MaterialInspection", 0) == before and not saved(plate)

    stub.reading = {"purpose": "other", "method_words": "sight along", "detail_words": "pitting"}
    stub.authority = {"examines_now": True, "subject_words": "the sounding plate", "supports_detail": True,
                      "evidence_quote": "Five shallow pits follow the rim."}
    line = "I sight along the sounding plate for pitting."
    page, elapsed = play(line, kind="look", destination=plate.ref, speech=line, summary=line)
    assert saved(plate) and stub.hidden[0] in page and elapsed == 10, ("generic look discarded a named public inspection",
                                                                      saved(plate), elapsed, page)
    assert stub.publication["requested_method"] == "sight along" and stub.publication["requested_detail"] == "pitting"
    assert len([r for r in ledger.last() if r["kind"] == "found" and r["ref"] == plate.ref]) == 1
    scene = game.reopen()
    assert saved(plate)["text"] == stub.hidden[0] and game.store.inspection_focus(actor, None) == plate.ref
    stub.reading = {"purpose": "other", "method_words": "count the pits", "detail_words": "are any of them deeper"}
    stub.authority = {"examines_now": True, "subject_words": "the pits", "supports_detail": False, "evidence_quote": ""}
    line = "I count the pits; are any of them deeper?"
    stub.bad_answer = "All five pits have exactly the same depth."
    stub.good_answer = "Five pits break the rim. Their shadows give you no reliable measure of their depth."
    stub.question = "are any of them deeper"
    page, elapsed = play(line, kind="look", speech=line, summary="Compare the depths of the pits.")
    assert stub.publication.get("unestablished") == "are any of them deeper" and elapsed == clock.LOOK_MINUTES
    assert stub.bad_answer not in page and stub.good_answer in page, "the comparison settled a detail absent from the evidence"
    stub.reading = {"purpose": "other", "method_words": "turn it over", "detail_words": "Is the back pitted too?"}
    stub.authority = {"examines_now": True, "subject_words": plate.name, "supports_detail": True,
                      "evidence_quote": "Five shallow pits follow the rim."}
    stub.bad_answer = "The same pattern lies on the back."
    stub.good_answer = "Five pits follow the rim. You still cannot make out their pattern on the back."
    stub.question = "Is the back pitted too?"
    config.OBSERVATION_PAGE_TRIAL = False
    line = "I turn it over. Is the back pitted too?"
    page, elapsed = play(line, kind="look", speech=line, summary=line)
    assert stub.publication.get("followup_question") == stub.question and elapsed == clock.LOOK_MINUTES, page
    assert stub.bad_answer not in page and stub.good_answer in page and not any(r["kind"] == "found" for r in ledger.last())
    config.OBSERVATION_PAGE_TRIAL = True
    stub.bad_answer = stub.good_answer = stub.question = ""
    assert not any(r["kind"] == "found" for r in ledger.last())
    stub.authority = None
    stub.focused = {"action": "inspect", "subject_ref": plate.ref, "object_words": "its"}
    observe(plate.ref, "its", "peer into", "pits")
    page, elapsed = play("I peer into its pits one at a time.")
    assert stub.hidden[0] in page and elapsed == clock.LOOK_MINUTES and not any(r["kind"] == "found" for r in ledger.last())
    observe(plate.ref, "its", "search", "my lost cufflink")
    stub.reading["purpose"] = "separate_quarry"
    page, _ = play("I search its pits for my lost cufflink.")
    assert not stub.publication and stub.hidden[0] not in page and not any(r["kind"] == "found" for r in ledger.last())

    play("I go to the creel lid.", kind="move", destination=lid.ref)
    observe(lid.ref, "the creel lid", "brace the creel lid against my knee", "splits")
    page, elapsed = play("I brace the creel lid against my knee and search its weave for splits.")
    assert saved(lid) and stub.hidden[1] in page and elapsed == 10, "same-input reference lost its named antecedent"
    assert game.store.inspection_focus(actor, None) == lid.ref and stub.publication["requested_detail"] == "splits"

    observe(lid.ref, "woven oval", "tilt my head", "substitutions")
    page, elapsed = play("I tilt my head beside the woven oval, looking for substitutions in the weave.")
    assert stub.hidden[1] in page and elapsed == clock.LOOK_MINUTES and not any(r["kind"] == "found" for r in ledger.last())

    def withheld(line):
        if scene.pending_clarify:
            play("I look at the creel lid.", kind="look")
        assert not scene.pending_clarify
        page, elapsed = play(line)
        assert stub.candidates and not elapsed and not stub.publication and not any(s in page for s in stub.hidden), line

    observe(lid.ref, "the creel lid", "count every strand", "wire")
    withheld("I feel the creel lid for wire.")
    observe(lid.ref, "the creel lid", "feel", "wire")
    withheld("I do not feel the creel lid for wire.")
    observe(lid.ref, "the creel lid", "feel", "wire")
    play("I look at the creel lid.", kind="look")
    calls = stub.calls.get("MaterialInspection", 0)
    line = 'I quote the maker: "I feel the creel lid for wire."'
    page, _ = play(line, kind="look", speech=line, destination=lid.ref)
    assert stub.calls.get("MaterialInspection", 0) == calls and not stub.publication and stub.hidden[1] not in page
    line = "I feel the creel lid for wire."
    page, elapsed = play(line, kind="look", speech=line, destination=plate.ref)
    assert not elapsed and not stub.publication and not any(fact in page for fact in stub.hidden)
    observe(plate.ref, "the sounding plate", "trace", "pitting")
    page, elapsed = play("I trace the sounding plate for pitting.")
    assert not elapsed and stub.hidden[0] not in page and any(r["kind"] == "refused" for r in ledger.last())

    stub.reading = {"purpose": "other", "subject_ref": "", "object_words": "", "method_words": "", "detail_words": ""}
    with patch.object(scene, "on_other", wraps=scene.on_other) as creative:
        play("I mime the creel lid opening like a great fish mouth.", kind="other")
    assert creative.called and not stub.publication, "an unrelated improvisation was replaced with inspection"
    observe(lid.ref, "the creel lid", "feel all around", "my lost silver button")
    stub.reading["purpose"] = "separate_quarry"
    page, _ = play("I feel all around the creel lid for my lost silver button.")
    assert not stub.publication and stub.hidden[1] not in page, "a missing loose item became an observation"
    observe(lid.ref, "the creel lid", "feel", "the tin whistle")
    withheld("I feel under the creel lid for the tin whistle.")

    twin = objects.make(game.store, place, "creel lid", "Another woven oval rests at the bench.", minute=scene.minutes)
    observe(lid.ref, "the creel lid", "feel", "damage")
    withheld("I feel the creel lid for damage.")
    assert {entry["ref"] for entry in stub.candidates} >= {lid.ref, twin.ref}

    ochre = features.register(scene, place, "the brewer's ochre calibrator ring", "ledge",
                             "A copper boss projects from the rim.", "known", "authored",
                             extra={"holds": "clue", "clue": "Brown resin has hardened against the copper."})
    azure = features.register(scene, place, "the brewer's azure calibrator ring", "ledge",
                             "A copper boss is set into the rim.", "known", "authored",
                             extra={"holds": "clue", "clue": "A white chalk line crosses the copper."})
    play("I go to the brewer's ochre calibrator ring.", kind="move", destination=ochre.ref)
    stub.reading = {"purpose": "other", "method_words": "study the curls in the copper boss",
                    "detail_words": "what has collected there"}
    stub.authority = {"examines_now": True, "subject_words": "the curls in the copper boss", "supports_detail": True,
                      "evidence_quote": "Brown resin has hardened against the copper."}
    page, elapsed = play("I angle the ochre calibrator ring into the light and study the curls in the copper boss for what has collected there.")
    assert saved(ochre) and not saved(azure) and elapsed == 10 and stub.publication.get("observed") == ochre.data["clue"], page
    play("I look around.", kind="look")
    page, elapsed = play("I angle the brewer's ochre calibrator ring and study the curls in the copper boss for what has collected there.")
    assert elapsed == clock.LOOK_MINUTES and stub.publication.get("observed") == ochre.data["clue"]
    stub.reading["subject_ref"] = ochre.ref
    for line in ("I brace the ochre calibrator ring against the azure calibrator ring and study the curls in the copper boss for what has collected there.",
                 "I angle the calibrator ring into the light and study the curls in the copper boss for what has collected there."):
        play("I go to the brewer's ochre calibrator ring.", kind="move", destination=ochre.ref)
        page, elapsed = play(line)
        assert not elapsed and not stub.publication and not saved(azure), line

    play("I go to the sounding plate.", kind="move", destination=plate.ref)
    stub.reading = {"purpose": "other", "method_words": "shade the sounding plate with my palm",
                    "detail_words": "whether its center is smooth"}
    stub.authority = {"examines_now": True, "subject_words": "the sounding plate",
                      "supports_detail": True, "evidence_quote": "The center is smooth."}
    page, elapsed = play("I shade the sounding plate with my palm to see whether its center is smooth.")
    supported = bool(stub.publication and stub.hidden[0] in page and elapsed == clock.LOOK_MINUTES)
    oak = objects.make(game.store, place, "oak shutter", "The oak shutter screens a lamp.", minute=scene.minutes)
    linen = objects.make(game.store, place, "linen shutter", "The linen shutter covers a basin.", minute=scene.minutes)
    line = "I lift the shutter to look behind it."
    stub.handling = {"inspect_in_place": True, "keeps_object": False, "source_words": "the shutter",
                     "method_words": "lift the shutter", "detail_words": "look behind it"}
    page, elapsed = play(line, kind="pick_up", item=oak.name)
    ambiguous = bool(scene.pending_clarify and not elapsed and "oak shutter" in page and "linen shutter" in page
                     and all(game.store.load_entity(e.ref).state == "here" for e in (oak, linen)))
    assert supported and ambiguous, ("conflicting label lost an independently grounded inspection", supported,
                                     "ambiguous in-place inspection moved an object", ambiguous)
    scene = game.reopen()
    stub.handling["source_words"] = "oak"
    page, elapsed = play("The oak one. Leave the other in place.", kind="pick_up", item=linen.name)
    assert "screens a lamp" in page and "covers a basin" not in page and elapsed == clock.LOOK_MINUTES
    assert all(game.store.load_entity(e.ref).state == "here" for e in (oak, linen))

    stub.handling["source_words"] = "the shutter"
    play(line, kind="pick_up", item=oak.name)
    assert scene.pending_clarify
    stub.handling = {"inspect_in_place": False, "keeps_object": True, "source_words": "linen shutter",
                     "method_words": "collect the linen shutter", "detail_words": ""}
    play("I collect the linen shutter for my pack.", kind="pick_up", item=linen.name)
    assert game.store.load_entity(linen.ref).owner == actor and game.store.load_entity(oak.ref).state == "here"

    tile = objects.make(game.store, place, "ivory tile", "The ivory tile has two dimples.", made_by="authored")
    comb = objects.make(game.store, place, "cedar comb", "A strand of twine binds its teeth.", made_by="authored")
    def handling(subject, method, detail="", inspect=True):
        stub.handling = dict(inspect_in_place=inspect, keeps_object=False, source_words=subject,
                             method_words=method, detail_words=detail)

    compound = "I turn the ivory tile to examine its dimples, then pick up the cedar comb."
    handling("ivory tile", "turn", "dimples")
    stub.plan = [dict(kind="look", target=tile.name, summary="Examine the ivory tile."),
                 dict(kind="pick_up", item=comb.name, summary="Pick up the cedar comb.")]
    def compound_page(prompt, request):
        return {"text": tile.data["what"] if '"inspected_in_place": true' in prompt else "You take the cedar comb."}

    shown.clear()
    with patch.object(scene, "audit_plan", wraps=scene.audit_plan) as audit, patch.object(stub, "a_Narration", compound_page):
        scene.play(compound)
    compound_ok = (audit.called and game.store.load_entity(comb.ref).owner == actor
                   and game.store.load_entity(tile.ref).state == "here" and tile.data["what"] in str(shown)
                   and "You take the cedar comb." in str(shown))
    handling("clay tile", "turn", "dimples")
    page, elapsed = play("I turn the clay tile so I can examine its dimples.", kind="look", target="clay tile")
    absent_ok = not elapsed and not stub.publication and "two dimples" not in page
    handling("tile", "turn", "dimples")
    page, elapsed = play("I turn the clay tile and examine the dimples.", kind="look", target=tile.name)
    assert not elapsed and not stub.publication, "a shortened object quote stripped a conflicting qualifier"
    handling("ivory tile", "beat", inspect=False)
    play("I beat out a rhythm on the ivory tile.", kind="pick_up", item=tile.name)
    drum_ok = game.store.load_entity(tile.ref).state == "here"
    assert compound_ok and absent_ok and drum_ok, ("compound plan preserved and audited", compound_ok,
                                                  "absent qualified referent withheld", absent_ok, "unrequested pickup blocked", drum_ok)

    play("I look around.", kind="look")
    brass = objects.make(game.store, place, "brass basin screen", "Tiny curls of soap cling to the brass.", made_by="authored")
    alder = objects.make(game.store, place, "alder cradle screen", "A strip of blue cloth lines the alder.", made_by="authored")
    method = "tip the screen and peer beneath it"
    probe = "I " + method + "."
    handling("", method)
    stub.plan = [dict(kind="pick_up", item=alder.name, summary=probe), dict(kind="look", summary=probe)]
    before = scene.minutes
    scene.play(probe)
    choices = scene.pending_clarify or {}
    assert set(choices.get("inspection_objects", ())) == {alder.ref, brass.ref} and scene.minutes == before
    scene = game.reopen()
    assert scene.pending_clarify["inspection_method"] == method
    stub.handling = {"inspect_in_place": False, "keeps_object": True, "source_words": "alder",
                     "method_words": "pick up", "detail_words": ""}
    def screen_page(prompt, request):
        return {"text": brass.data["what"]}
    with patch.object(stub, "a_Narration", screen_page):
        page, elapsed = play("The brass one over the basin.", kind="pick_up", item=alder.name)
    assert elapsed == clock.LOOK_MINUTES and brass.data["what"] in page and alder.data["what"] not in page
    assert all(game.store.load_entity(e.ref).state == "here" for e in (alder, brass))
    assert game.store.inspection_focus(actor, None) == brass.ref
    handling("", method)
    page, elapsed = play(probe, kind="pick_up", item=brass.name)
    assert not elapsed and scene.pending_clarify["inspection_method"] == method
    stub.handling = {"inspect_in_place": False, "keeps_object": True, "source_words": "alder cradle screen",
                     "method_words": "collect", "detail_words": ""}
    play("I collect the alder cradle screen for my pack.", kind="pick_up", item=alder.name)
    assert game.store.load_entity(alder.ref).owner == actor and game.store.load_entity(brass.ref).state == "here"

    reed = objects.make(game.store, place, "reed fan", "The reed fan hangs beside the kiln on a clay peg.", made_by="authored")
    silk = objects.make(game.store, place, "silk fan", "The silk fan hangs beside the loom on a clay peg.", made_by="authored")
    secret = "A lost seal is inside the silk lining."
    silk.data["private_account"] = secret
    game.store.save_entity(silk)
    fan_method = "tilt the fan and examine its edge"
    fan_probe = "I " + fan_method + "."
    def ask_fan():
        handling("", fan_method)
        page, elapsed = play(fan_probe, kind="pick_up", item=silk.name)
        assert not elapsed and set(scene.pending_clarify["inspection_objects"]) == {reed.ref, silk.ref}

    def landmarks(prompt, request):
        facts = json.loads(prompt)
        assert secret not in prompt and not game.store._db.in_transaction
        answer = facts["answer"]
        return {"matches": [{"index": i, "quote": obj.data["what"]} for i, obj in enumerate((reed, silk))
                            if "peg" in answer or "at the kiln" in answer and obj.ref == reed.ref]}

    ask_fan()
    scene = game.reopen()
    listener = scene.present[0]
    from engine import regard
    before_trust = regard.of(game.store.load_npc(listener.id), actor).trust
    with patch.object(stub, "a_ObjectChoiceEvidence", landmarks, create=True), patch.object(scene, "on_talk", wraps=scene.on_talk) as spoken:
        for reply in ("The one under the kiln.", "The one at the clay peg."):
            page, elapsed = play(reply, kind="talk", target=listener.id, speech=reply)
            assert not elapsed and not spoken.called and scene.pending_clarify["text"] == fan_probe
            assert set(scene.pending_clarify["inspection_objects"]) == {reed.ref, silk.ref} and secret not in page
        with patch.object(stub, "a_Narration", lambda p, r: {"text": reed.data["what"]}):
            reply = "The one at the kiln."
            page, elapsed = play(reply, kind="talk", target=listener.id, speech=reply)
        assert not spoken.called and elapsed == clock.LOOK_MINUTES and reed.data["what"] in page and secret not in page
        assert regard.of(game.store.load_npc(listener.id), actor).trust == before_trust and game.store.inspection_focus(actor, None) == reed.ref
        ask_fan()
        play(f'I tell {listener.label(actor)}, "Good evening."', kind="talk", target=listener.id, speech="Good evening.")
        assert spoken.called and not scene.pending_clarify


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("material_inspection_c162", seed=23, minutes=620, location="tilted_plough")
    try:
        exercise(game)
    finally:
        game.close()
print("PASS restored public targets, same-input references, separate quarry, scope, reach and held-out methods")
