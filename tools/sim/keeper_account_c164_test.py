"""(c164) Only the holder and an authorized reader can discuss what their entry actually records."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import actor, features, obligations, reply
from ui import console


ENTRY = "I folded the receipt inside the green wrapper. The parcel was already sealed."
CHANGED = "A new shipment came in while the scales were being repaired."
QUESTION = "My cousin swears it was a trap. Which wrapper did you use, and who sealed the parcel?"
ANSWER = "The wrapper was green. I can't tell you who sealed it."
INVENTED = "My brother sealed it while the reeve watched."
ORDINARY = "What else would you like to ask?"
MEMORY = "I prefer the green wrapper."
WORK = "Could you use a hand with the green wrappers?"
OFFER = "I can pay you to sort wrappers by the kitchen."


class Keeper(simlib.Stub):
    def a_ActionPlan(self, prompt, request):
        return {"actions": self.plan}

    def a_MaterialCoverage(self, prompt, request):
        return {"clauses": [dict(kind="private_message", source=self.raw, recipients=self.recipients, speech=QUESTION)]}

    def a_PrivateVoice(self, prompt, request):
        return {"delivery": "speaks", "called": " and ".join(self.recipients),
                "private": True, "recipients": self.recipients}

    def a_KeeperInquiry(self, prompt, request):
        data = json.loads(prompt)
        self.routes.append(data)
        assert not game.store._db.in_transaction and CHANGED not in prompt
        assert ENTRY in prompt
        units = list(data["units"].items())
        if data["heard"] == QUESTION:
            return {"units": [dict(unit=int(key), purpose="background" if i == 0 else "record_question",
                                   record=0 if i == 0 else 1) for i, (key, _) in enumerate(units)]}
        if data["heard"].endswith("Give me the parcel."):
            return {"units": [dict(unit=int(units[0][0]), purpose="record_question", record=1)]}
        return {"units": [dict(unit=int(key), purpose="other", record=0) for key, _ in units]}

    def a_NPCReply(self, prompt, request):
        self.writers.append(prompt)
        line = ORDINARY
        if self.offer:
            return {"speech": OFFER, "intent": "help", "offers_work": {"task": "sort wrappers", "pay": 40, "minutes": 30}}
        if ENTRY in prompt:
            revised = "Rewrite the reply" in request["messages"][0]["content"]
            line = ANSWER if revised and not self.double else "The wrapper was green. " + INVENTED
        return {"speech": line, "intent": "small_talk", "remember": MEMORY if self.keep else "", **(
            {"remember": ENTRY, "journal_note": ENTRY, "told_own_name": True} if ENTRY in prompt else {})}

    def a_WitnessPageReading(self, prompt, request):
        page = json.loads(prompt)
        assert not game.store._db.in_transaction
        self.checks.append(page)
        return {"consistent": INVENTED not in page["speech"]}

    def a_KeeperPageReading(self, prompt, request):
        page = json.loads(prompt)
        assert not game.store._db.in_transaction
        self.checks.append(page)
        false = INVENTED in page["speech"]
        return {"consistent": True, "covers_questions": True, "answers": [
            {"question_words": "Which wrapper", "status": "established", "page_words": "green",
             "source_quote": "green wrapper"},
            {"question_words": "who sealed the parcel", "status": "unsupported" if false else "open",
             "page_words": INVENTED if false else "can't tell you who sealed it", "source_quote": ""}]}


stub = Keeper("warrior", 7)
simlib.install(stub)
shown = []
simlib.quiet_console()
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    console.put(channel, lambda *args, **kw: shown.extend(map(str, args)))


def exercise(game):
    config.INVESTIGATION_EVIDENCE = True
    reply.R["decide_then_speak"] = False
    actor.prefs().dialogue = False
    scene = game.scene
    place = "tilted_plough"
    scene.enter(place)
    store, who = game.store, scene.acting
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    other = next(n for n in scene.present if n.role == "cook")
    source = features.register(scene, place, "the torn wrapper", "marks", "Torn paper hangs from the shelf.",
                               "known", "authored", extra={"holds": "clue", "clue": "One corner bears a wax seal.",
                                                           "interview_contact": keeper.id})
    book = features.register(scene, place, "the receipt roll", "ledge", "A roll lies by the scales.", "known", "authored",
                             extra={"holds": "none", "confidence_source": source.ref, "account_by": keeper.id,
                                    "private_account": ENTRY})
    terms = dict(record_ref=book.ref, motive="Protect the buyers.", requires="A concrete observation.", risk="Unjust blame.")
    grant = dict(contact=keeper.id, record_ref=book.ref, minute=scene.minutes)
    source.data.update(confidence=terms, observations={who: dict(text=source.data["clue"], minute=scene.minutes, record_access=grant)})
    store.save_entity(source)
    other_actor = scene.player_of(who).model_copy(deep=True)
    other_actor.character.id = "rowan"
    store.save_player(other_actor, "rowan")

    def question(*listeners, private=True, alone=False, eligible=False, separate_wait=False, double=False, words=QUESTION):
        stub.writers, stub.checks, stub.routes = [], [], []
        stub.recipients = [person.label(scene.acting) for person in listeners]
        stub.raw = ('I whisper to ' if private else 'I tell ') + ' and '.join(stub.recipients) + f', "{words}"'
        stub.plan = [dict(kind="talk", target=listeners[0].id, speech=words)]
        stub.keep, stub.offer = words == MEMORY, words == WORK
        stub.double = double
        previous_grant = features.observation(store.load_entity(source.ref), who).get("record_access")
        if separate_wait:
            stub.raw += " Then I wait four minutes."
            stub.plan.append(dict(kind="wait", wait_minutes=4))
        shown.clear()
        with patch.object(scene, "present", list(listeners) if alone else scene.present):
            scene.play(stub.raw)
        assert stub.writers and stub.checks and scene.stood, (stub.raw, shown, stub.calls)
        assert CHANGED not in str((stub.writers, stub.checks, shown))
        assert INVENTED not in str(shown) and INVENTED not in str(store.load_talk())
        if double:
            assert len(stub.routes) == 1
            previous_line = next(line for line in scene.journal_data()["facts"] if ENTRY in line)
            assert previous_line in shown and ANSWER not in shown
            assert ENTRY not in str((store.load_story()[0], store.load_talk(), store.load_npc(keeper.id).said))
            assert ENTRY in str(store.recent_inputs(scene.acting, None)[-1]["shown"])
            assert not any(op["kind"] == "action:talk" for op in store.load_operations()["ops"] if op["steps"] == store.meta.steps)
        elif eligible:
            assert len(stub.routes) == 1
            account = stub.checks[0].get("turn_account", {})
            assert ENTRY in str(account.get("observed", [])), ("the keeper and page checker lacked their saved entry", account)
            assert account["declaration"] == QUESTION and account["limits"] and not account["changed"]
            assert all(json.dumps(account, ensure_ascii=False) in p for p in stub.writers)
            assert all(p["turn_account"] == account for p in stub.checks)
            assert len(stub.writers) == 2 and ANSWER in shown
            assert ANSWER in str(store.recent_inputs(scene.acting, None)[-1]["shown"])
            assert ANSWER not in str(store.load_story()[0]) and ANSWER not in str(store.load_talk())
            saved = store.load_npc(keeper.id)
            assert ANSWER not in saved.said and ENTRY not in str(store.npc_memories(keeper.id))
            assert ENTRY not in str(saved.regard)
        else:
            if private and (len(listeners) > 1 or listeners[0].id != keeper.id or scene.acting != who):
                assert not stub.routes
            assert all(secret not in str((stub.writers, stub.checks, shown)) for secret in (ENTRY, ANSWER))
            assert (OFFER if stub.offer else ORDINARY) in shown
        assert features.observation(store.load_entity(source.ref), who).get("record_access") == previous_grant

    question(keeper)
    scene.player_of(who).spot = book.ref
    stub.plan = [dict(kind="search", seek=book.name)]
    scene.play("I read the receipt roll.")
    book = store.load_entity(book.ref)
    assert book.data["readings"][who]["text"] == ENTRY
    book.data["private_account"] = CHANGED
    store.save_entity(book)
    scene = game.reopen()
    store = game.store
    question(keeper, other)
    question(other)
    question(keeper, private=False)
    with store.character_rows("rowan") as ok:
        assert ok
        scene.player = store.load_player()
        question(keeper)
        assert "rowan" not in store.load_entity(book.ref).data["readings"]
    scene.player = store.load_player()
    scene.end_conversation()
    question(keeper, eligible=True)
    shown.clear()
    scene = game.reopen()
    store = game.store
    assert ANSWER in shown
    assert not scene.convo
    pending = obligations.open_(store, "request", keeper.id, who, "return the empty sack", scene.minutes - 1)
    question(keeper, eligible=True)
    assert obligations.current(store, "request", keeper.id, who).ref == pending.ref
    assert ANSWER in stub.writers[0]
    question(keeper, private=False)
    with store.character_rows("rowan") as ok:
        assert ok
        scene.player = store.load_player()
        assert ANSWER not in str(store.load_story())
        question(keeper)
    scene.player = store.load_player()
    question(other)
    question(keeper, private=False, alone=True, words=MEMORY)
    assert any(m.text == MEMORY and m.source == who for m in store.npc_memories(keeper.id))
    question(keeper, private=False, alone=True, words="I love a green wrapper. Where is the mill?")
    question(keeper, private=False, alone=True, words="Could you give me the green wrapper?")
    question(keeper, private=False, alone=True, words="Which wrapper did you use? Give me the parcel.")
    question(keeper, private=False, alone=True, words="Where can I buy green paint?")
    question(keeper, private=False, alone=True, words=WORK)
    from scenes.work_actions import offer_open
    assert offer_open(store, keeper, who)["task"] == "sort wrappers"
    before = store.load_entity(book.ref).data["readings"].copy()
    question(keeper, double=True)
    shown.clear()
    scene = game.reopen()
    store = game.store
    assert next(line for line in scene.journal_data()["facts"] if ENTRY in line) in shown
    assert store.load_entity(book.ref).data["readings"] == before
    with store.character_rows("rowan") as ok:
        assert ok and ENTRY not in str(store.load_story()) and ENTRY not in str(store.recent_inputs("rowan", None))
    config.INVESTIGATION_EVIDENCE = False
    question(keeper, private=False, alone=True, eligible=True, separate_wait=True)
    assert any(op["kind"] == "action:wait" for op in store.load_operations()["ops"])
    gesture = "points to the green wrapper"
    receipt = dict(reader=who, holder=keeper.id, words=QUESTION, record=book.ref)
    scene.show_speech(keeper.label(who), SimpleNamespace(speech="", gesture=gesture), keeper, keeper_reply=receipt)
    recent, saved = store.load_story()
    assert saved["keeper_reply"] == receipt and gesture in saved["text"] and gesture not in str(recent)
    source = store.load_entity(source.ref)
    features.observation(source, who).pop("record_access")
    store.save_entity(source)
    question(keeper, private=False, alone=True)
    assert store.load_entity(book.ref).data["readings"][who]["text"] == ENTRY
    print("PASS the same saved entry and its limits ground an eligible keeper and checker, after reading and reload.")
    print("PASS permission alone, a second actor, other holders, a public room and a shared whisper receive no entry.")
    print("PASS unrelated memories and job offers, separate deeds, flag-off grants and a wordless private receipt.")
    print("PASS a continuing keeper retains the prior request. After two rejected drafts the original reader alone sees the saved journal entry.")


def omitted_detail():
    from scenes.witness_publication import KeeperPageReading, WitnessPage
    account = dict(declaration=QUESTION, observed=[ENTRY])
    review = WitnessPage([], lambda *_: None, lambda _: "", heard=QUESTION, turn_account=account)
    row = dict(question_words="who sealed the parcel", page_words="can't tell", status="open", source_quote="")
    known = dict(question_words="Which wrapper", page_words="green", status="established", source_quote="green wrapper")
    for covers, answers in [(False, [row]), (True, [dict(known, status="omitted"), row]),
                            (True, [dict(known, source_quote="the blue wrapper"), row]),
                            (True, [dict(known, source_quote="S99", page_words="P1"), row])]:
        with patch("scenes.witness_publication.generate", return_value=KeeperPageReading(
                consistent=True, covers_questions=covers, answers=answers)):
            assert not review.accepts(ANSWER)
    with patch("scenes.witness_publication.generate", return_value=KeeperPageReading(
            consistent=True, covers_questions=True, answers=[dict(known, page_words="P1", source_quote="S1"),
                                                           dict(row, page_words="P2")])):
        assert review.accepts(ANSWER)
    print("PASS omitted supported answers and quotations absent from the entry cannot certify the page.")


def routed_purposes():
    from scenes.witness_confidence import KeeperInquiry, _inquiry
    entries = {1: ("one", {"name": "the receipt roll", "text": ENTRY})}
    mixed = "In the receipt roll, where was the parcel? Give me a key."
    one = dict(unit=1, purpose="record_question", record=1)
    results = [([one], None), ([one, one], None), ([one, dict(unit=2, purpose="other", record=0)], None),
               ([one, dict(unit=2, purpose="unclear", record=0)], None)]
    for parts, expected in results:
        with patch("llm.gateway.generate", return_value=KeeperInquiry(units=parts)):
            assert _inquiry(mixed, entries, "", {}) == expected
    words = "Regarding the receipt roll, where was the parcel and who saw the wrapping?"
    for selected, expected in [(1, (1, False)), (0, (1, True)), (7, None)]:
        parts = [dict(unit=i, purpose="record_question", record=selected) for i in (1, 2)]
        with patch("llm.gateway.generate", return_value=KeeperInquiry(units=parts)) as read:
            assert _inquiry(words, entries, "", {}) == expected
            assert json.loads(read.call_args.args[2])["heard"] == words
    print("PASS an addressed two-part query survives its topic prefix; missing, duplicated or independent units keep ordinary speech.")


def selecting_among_records():
    from scenes.witness_confidence import KeeperInquiry, keeper_account
    titles = ("the bell register", "the mill survey", "the choir list", "the repair book", "the quarry log")
    npc = SimpleNamespace(id="clerk", name="Mary", label=lambda _: "the clerk")
    records = {name: SimpleNamespace(ref=name, data={"readings": {"guest": dict(name=name, minute=i, by="clerk",
               text="I wrote " + name + ".", place="hall")}}) for i, name in enumerate(titles)}
    store = SimpleNamespace(inspection_focus=lambda *_: titles[-1], load_story=lambda: ([], {}),
                            load_entity=records.get)
    scene = SimpleNamespace(acting="guest", input_count=None, store=store)
    rows = [dict(actor="guest", contact="clerk", record_ref=key, previously_read=True, authorized=True) for key in records]
    words = "The quarry log was incomplete. In your bell register, which entry was last?"
    def select(task, system, prompt, schema, **kwargs):
        choices = {r["title"]: int(i) for i, r in json.loads(prompt)["entries"].items()}
        assert titles[0] in choices and titles[-1] in choices
        return KeeperInquiry(units=[dict(unit=1, purpose="background", record=0),
                                    dict(unit=2, purpose="record_question", record=choices[named])])
    for named, expected_result in ((titles[0], False), (titles[-1], True)):
        with patch("llm.gateway.generate", side_effect=select):
            account = keeper_account(scene, "guest", npc, words, rows, private=True, shared=False)
            assert account and account[1]["record"] == titles[0] and account[3] == expected_result
    store.load_story = lambda: ([], dict(type="narration", text="The clerk points.", keeper_reply=dict(
        reader="guest", holder=npc.id, record=titles[0], words="Which door?")))
    named = titles[0]
    with patch("llm.gateway.generate", side_effect=select):
        followup = keeper_account(scene, "guest", npc, words, rows, private=True, shared=False)
        assert ("Mary", "The clerk points.") not in followup[2]
    print("PASS a named older record survives the limit, and a different cited title cannot replace it.")


game = simlib.campaign("keeper_account_c164", seed=7, minutes=640, location="tilted_plough")
try:
    exercise(game)
    omitted_detail()
    routed_purposes()
    selecting_among_records()
finally:
    game.close()
