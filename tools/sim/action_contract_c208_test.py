"""(c208) A real conversation and an exact paid wager through the same ordinary input route."""
import json
import os
import re
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
scratch = tempfile.TemporaryDirectory(prefix="meravia_action_contract_c208_")
for variable, folder in (("MERAVIA_SAVES", "saves"), ("MERAVIA_LOGS", "logs")):
    os.environ[variable] = str(Path(scratch.name) / folder)

import config
import simlib
from core.interrupts import Interrupt
from engine import actor, checks, inventory, money, operation, purse, quests
from scenes import contract_dialogue, quest_handover
from scenes.pastime_actions import PT
from storage import contract_pages
from ui import console
from ui.gui.bridge import Bridge
from ui.gui.handoff import AcceptedInput
from ui.gui.projection import public_receipts

PICK = re.compile(r"Choose [1-9]\d* from list [1-9]\d*", re.I)
QUESTION = "Innkeeper, what do those marks on your dice mean?"
FOLLOWUP = "Which one did you learn first?"
WAGER = "I play dice with the innkeeper for 7 copper."
OTHER_WAGER = "I put 7 copper on the next hand against the innkeeper."
OTHER_BASIS = [
    {"role": "actor", "text": "I"}, {"role": "method", "text": "put"},
    {"role": "stake", "text": "7 copper"}, {"role": "method", "text": "on the next hand"},
    {"role": "join", "text": "against"}, {"role": "target", "text": "the innkeeper"},
]
NON_WAGERS = {
    **{f"I {method} 4 copper on the next hand against the innkeeper.": [
        ("actor", "I"), ("method", method), ("stake", "4 copper"), ("method", "on the next hand"),
        ("join", "against"), ("target", "the innkeeper")]
       for method in ("decline to put", "forgo", "am reluctant to risk")},
    "I lend the innkeeper 4 copper.": [("actor", "I"), ("method", "lend"), ("target", "the innkeeper"), ("stake", "4 copper")],
    "I settle my tab of 7 copper with the innkeeper.": [
        ("actor", "I"), ("method", "settle my tab of"), ("stake", "7 copper"), ("join", "with"), ("target", "the innkeeper")],
    "I promise to wager 7 copper against the innkeeper.": [
        ("actor", "I"), ("method", "promise to wager"), ("stake", "7 copper"), ("join", "against"), ("target", "the innkeeper")],
}
ANSWER = "The shallow notch means the river."
SECOND_ANSWER = "The river mark was my first."
GAMBLE = PT["gamble"]


class Screen(console.Channel):
    def __init__(self):
        self.text = ""

    def write(self, text, end="\n"):
        self.text += text + end


class Reader(simlib.Stub):
    def __init__(self):
        super().__init__("warrior", 88)
        self.reads = []
        self.effect = "Asked"
        self.reply_extra = {"speech": ANSWER}

    def a_ActionPlan(self, message, options):
        if self.reads:
            raise AssertionError("the enrolled submission reached a second interpreter")
        return super().a_ActionPlan(message, options)

    def a_ContractReading(self, message, options):
        view = json.loads(message)
        self.reads.append(view)
        words = view["declaration"]
        target = next(key for key, values in view["people"].items() if values["role"] == "innkeeper")
        named = re.search(r"\b(?:the )?innkeeper\b", words, re.I)
        stake = re.search(r"[0-9]+ copper", words)
        candidate = dict(effect=self.effect, source=words, target=target,
                         target_words=named.group() if named else "", scope="now", audience="ordinary",
                         words=words if self.effect in {"Asked", "Said"} else "",
                         stake_words=stake.group() if stake and self.effect == "Wagered" else "")
        if "on the next hand" in words:
            candidate["basis"] = OTHER_BASIS
        if words in NON_WAGERS:
            candidate["basis"] = [{"role": role, "text": text} for role, text in NON_WAGERS[words]]
        return {"alternatives": [{"effects": [candidate]}]}


def submit(scene, request, words):
    outcomes = scene.store.input_outcomes
    assert outcomes.reserve(scene.acting, request, words) == "accepted"
    scene.play(AcceptedInput(words, request, words))
    assert not scene.last_crash, scene.last_failure
    return outcomes.get(scene.acting, request)


def balance(scene):
    return scene.store.load_player(scene.acting).character.coins


def published(scene):
    recent = scene.store.recent_inputs(scene.acting, None)
    return "\n".join(line["text"] for turn in recent[-1:] for line in turn["shown"])


def terms(scene):
    pending = scene.store.load_question(scene.acting)
    assert pending, ("expected an actor-owned question", shown)
    question = pending["question"]
    assert any(question in text for _, text in shown), ("terms never reached the screen", question, shown)
    choices = PICK.findall(question)
    assert len(choices) == 1, (question, choices)
    return choices[0], question


def start(game):
    scene = game.scene
    scene.opening()
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    assert scene.partner is None and keeper.role in GAMBLE["roles"]
    assert int(balance(scene) * GAMBLE["max_share"]) >= 7
    # (c208) A second ordinary reader or a return to the old action plan would spend real coin.
    stub.plan = [dict(kind="gamble", target=keeper.id, item="7 copper", summary=QUESTION)]
    stub.reads.clear()
    shown.clear()
    return scene, keeper


def receipt_for(scene, receipt, source, effect):
    entries = [op["result_facts"]["action_contract"] for op in receipt["operations"]
               if "action_contract" in op.get("result_facts", {})]
    assert len(entries) == 1, (source, receipt)
    entry, = entries
    assert (entry["actor"], entry["source"], entry["effect"]) == (scene.acting, source, effect), entry
    return entry


def speech_evidence(scene, receipt, source, spoken, recipient, *, question):
    effect, method = ("Asked", "AskPerson") if question else ("Said", "Speak")
    result = receipt_for(scene, receipt, source, effect)
    evidence = result["evidence"]
    assert (result["status"], evidence["method"], evidence["effect"]) == ("committed", method, effect)
    facts = [fact for fact in evidence["facts"] if fact["recipient"] == recipient and fact["words"] == spoken]
    assert any(fact["kind"] == "Said" for fact in facts)
    assert any(fact["kind"] == "Heard" and fact["observer"] == recipient for fact in facts)
    assert any(fact["kind"] == "Asked" for fact in evidence["facts"]) == question
    if question:
        assert any(fact["kind"] == "Asked" and fact["speaker"] == scene.acting for fact in facts)


def conversation(misread):
    with closing(simlib.campaign("action_contract_c208_speech_" + str(misread), seed=88,
                                 location="tilted_plough", minutes=120)) as game:
        scene, keeper = start(game)
        stub.effect = "Wagered" if misread else "Asked"
        stub.reply_extra = {"speech": ANSWER}
        if not misread:
            player = scene.player_of(scene.acting)
            job = quests._quest("hunt", "F", "Drive off the wolves", scene.minutes, guild=False, issuer=keeper.id,
                                issuer_name=keeper.label(scene.acting), creature="wolf", count=2, progress=2)
            player.quests.append(job)
            game.store.save_player(player, scene.acting)
            assert [choice.contract for choice in quest_handover.choices(scene, scene.acting)] == [job["id"]]
        initial_jobs = game.store.load_player(scene.acting).quests
        earshot = other_seat(game, scene, "nearby_patron", scene.player_of(scene.acting).location)
        waiting = other_seat(game, scene, "waiting_patron", scene.player_of(scene.acting).location)
        far = other_seat(game, scene, "absent_patron", "willowmead")
        coins, minutes = balance(scene), scene.minutes
        with patch.object(checks, "roll", return_value=("failure", 98)) as roll:
            receipt = submit(scene, "question", QUESTION)
            if misread:
                assert (balance(scene), scene.minutes, roll.call_count) == (coins, minutes, 0), (
                    "A question misread as a wager already reached the native gambling rule",
                    QUESTION, coins, balance(scene), minutes, scene.minutes, receipt["operations"])
                offer = receipt_for(scene, receipt, QUESTION, "Asked")
                assert offer["status"] == "offer" and offer["proposed"][0]["effects"][0]["effect"] == "Wagered", offer
                selection, question = terms(scene)
                assert "innkeeper" in question.lower() and not re.search(r"\b(?:loss|win)\b", question, re.I)
                assert scene.partner is None and ANSWER not in published(scene)
                receipt = submit(scene, "recover-speech", selection)
            speech_evidence(scene, receipt, QUESTION, QUESTION.split(", ", 1)[1], keeper.id, question=True)
            visible_receipt = json.dumps(public_receipts([receipt], scene.acting))
            assert keeper.id not in visible_receipt and earshot.acting not in visible_receipt, visible_receipt
            first = published(scene)
            assert ANSWER in first and keeper.label(scene.acting).casefold() in first.casefold(), first
            assert any(ANSWER in text for _, text in shown), shown
            nearby_pages = contract_pages.pending(game.store, earshot.acting)
            assert len(nearby_pages) == 1, nearby_pages
            audible = json.dumps(nearby_pages[0]["lines"])
            assert ANSWER in audible and QUESTION.split(", ", 1)[1] in audible and not PICK.search(audible), audible
            assert not contract_pages.pending(game.store, far.acting)
            with actor.bind(far.actor):
                assert not far.recover_unshown()
            with actor.bind(earshot.actor):
                assert earshot.recover_unshown() and not earshot.recover_unshown()
            assert ANSWER in earshot.actor.out.text and not PICK.search(earshot.actor.out.text)
            assert ANSWER not in far.actor.out.text
            assert not contract_pages.pending(game.store, earshot.acting)
            assert contract_pages.pending(game.store, waiting.acting) == nearby_pages
            with actor.bind(waiting.actor):
                assert waiting.recover_unshown() and ANSWER in waiting.actor.out.text
            assert scene.partner and scene.partner.id == keeper.id
            assert not scene.store.load_question(scene.acting) and balance(scene) == coins
            assert 0 < scene.minutes - minutes < GAMBLE["minutes"]
            assert [v["declaration"] for v in stub.reads] == [QUESTION]

            stub.effect = "Asked"
            stub.reply_extra = {"speech": SECOND_ANSWER}
            before_follow = scene.minutes
            follow = submit(scene, "follow-up", FOLLOWUP)
            speech_evidence(scene, follow, FOLLOWUP, FOLLOWUP, keeper.id, question=True)
            assert SECOND_ANSWER in published(scene) and scene.partner.id == keeper.id
            assert stub.reads[-1]["partner"] and ANSWER in json.dumps(stub.reads[-1])
            assert roll.call_count == 0 and balance(scene) == coins and 0 < scene.minutes - before_follow < GAMBLE["minutes"]
            for saved in (receipt, follow):
                assert all("gambled" not in op["did"] and not any(row.get("why") == "wager" for row in op["rows"])
                           for op in saved["operations"])
            if not misread:
                stub.effect = "Said"
                remark = "Innkeeper, my sister carved a set like yours."
                said = submit(scene, "share-a-memory", remark)
                speech_evidence(scene, said, remark, remark.split(", ", 1)[1], keeper.id, question=False)
                assert balance(scene) == coins and roll.call_count == 0
            assert game.store.load_player(scene.acting).quests == initial_jobs and not game.store.journal_tail(kind="gambled")


def other_seat(game, scene, uid="second_patron", location="willowmead"):
    guest = scene.player_of(scene.acting).model_copy(deep=True)
    guest.character.id, guest.character.name = uid, "Bren"
    guest.location = location
    game.store.save_player(guest, uid)
    with game.store.character_rows(uid):
        return game.session.scene(game.catalog, game.store.load_player(), out=Screen())


def paid(arm):
    with closing(simlib.campaign("action_contract_c208_paid_" + arm, seed=88,
                                 location="tilted_plough", minutes=120)) as game:
        scene, keeper = start(game)
        stub.effect = "Wagered"
        coins, minutes = balance(scene), scene.minutes
        with patch.object(checks, "roll", return_value=("failure", 98)) as roll:
            words = OTHER_WAGER if arm == "unfamiliar" else WAGER
            receipt = submit(scene, "offer", words)
            assert (balance(scene), scene.minutes, roll.call_count) == (coins, minutes, 0), receipt
            selection, question = terms(scene)
            assert all(piece in question.casefold() for piece in ("innkeeper", "7", "14", str(GAMBLE["minutes"]))), question
            assert re.search(r"los[est]", question, re.I) and re.search(r"\b(win|gain)\w*", question, re.I), question
            assert re.search(r"even|unchanged|no (?:gain|change)|neither", question, re.I), question
            assert len(stub.reads) == 1 and not public_receipts([receipt], "second_patron")

            if arm == "wrong_actor":
                guest = other_seat(game, scene)
                guest_before = balance(guest)
                submit(guest, "stolen-selection", selection)
                assert balance(guest) == guest_before and guest.minutes == minutes and roll.call_count == 0
                assert not guest.store.load_question(guest.acting) and not guest.store.input_outcomes.get(guest.acting, "offer")
                assert selection in scene.store.load_question(scene.acting)["question"]

            submit(scene, "yes-alone", "yes")
            assert selection in scene.store.load_question(scene.acting)["question"]
            assert (balance(scene), scene.minutes, roll.call_count) == (coins, minutes, 0)

            with patch.object(config, "ACTION_CONTRACT_PILOT", False):
                scene = game.reopen()
                if arm == "version_changed":
                    question = scene.store.load_question(scene.acting)
                    question["data"]["action_contract"]["goal"]["version"] += 1
                    scene.store.save_question(question, scene.acting)
                elif arm == "stale":
                    person = scene.player_of(scene.acting)
                    purse.move(person.character, 10 - coins, "loss")
                    scene.store.save_player(person, scene.acting)
                    assert 7 <= balance(scene) < 7 / GAMBLE["max_share"]
                elif arm == "opponent_left":
                    absent = game.store.load_npc(keeper.id)
                    absent.location = "willowmead"
                    game.store.save_npc(absent)
                    assert any(person.id == keeper.id for person in scene.present)
                income = balance(scene)
                if arm == "interrupted":
                    game.crash_after_commit("action:gamble")
                    shown.clear()
                    try:
                        submit(scene, "confirm-wager", selection)
                    except Interrupt:
                        pass
                    else:
                        raise AssertionError("expected interruption after the wager committed")
                    assert not any("lost" in line.casefold() for _, line in shown)
                    scene = game.reopen(opening=False)
                    assert scene.recover_unshown() and not scene.recover_unshown()
                    receipt = scene.store.input_outcomes.get(scene.acting, "confirm-wager")
                else:
                    receipt = submit(scene, "confirm-wager", selection)
                assert not scene.store.load_question(scene.acting) or selection not in scene.store.load_question(scene.acting)["question"]
                if arm in {"stale", "opponent_left", "version_changed"}:
                    assert (balance(scene), scene.minutes, roll.call_count) == (income, minutes, 0), receipt
                    assert not any(row.get("why") == "wager" for op in receipt["operations"] for row in op["rows"])
                    return

                outcome = receipt_for(scene, receipt, words, "Wagered")
                assert outcome["status"] == "committed"
                assert outcome["authority"]["selection"] == selection and outcome["occurrence"]["source"] == words
                assert outcome["authority"]["terms"]["target"] == keeper.id
                evidence = outcome["evidence"]
                assert (evidence["target"], evidence["stake"], evidence["change"], evidence["minutes"]) == (
                    keeper.id, 7, -7, GAMBLE["minutes"]), evidence
                native = [row for op in receipt["operations"] for row in op["rows"] if row.get("why") == "wager"]
                assert len(native) == 1 and (native[0]["to"], native[0]["amount"], native[0]["kind"]) == (keeper.id, 7, "paid")
                assert (balance(scene), scene.minutes, roll.call_count) == (income - 7, minutes + GAMBLE["minutes"], 1)
                result = published(scene)
                assert re.search(r"lost|loss", result, re.I) and ("7 copper" in result or money.short(7) in result), result
                assert not public_receipts([receipt], "second_patron")
                scene = game.reopen()
                assert scene.store.input_outcomes.get(scene.acting, "confirm-wager") == receipt
                assert scene.store.input_outcomes.reserve(scene.acting, "confirm-wager", selection) == "duplicate"
                scene.play(AcceptedInput(selection, "confirm-wager", selection))
                submit(scene, "same-control-new-input", selection)
                assert (balance(scene), scene.minutes, roll.call_count) == (income - 7, minutes + GAMBLE["minutes"], 1)
                assert [v["declaration"] for v in stub.reads] == [words]
                event, = game.store.journal_tail(kind="gambled")
                assert (event["actor"], event["target"], event["data"]["amount"], event["data"]["won"]) == (
                    scene.acting, keeper.id, 7, -7)


def uncommitted_readings():
    lines = (
        'Innkeeper, yesterday you said "I play dice for 7 copper."',
        "My sister will play dice with the innkeeper for 7 copper.",
        "If I win the race, I will play dice with the innkeeper for 7 copper.",
        "Innkeeper, what are my odds if I play dice for 7 copper?",
        "I offer the innkeeper 7 copper for a set of dice.",
        'Yesterday I said "' + OTHER_WAGER + '"',
        OTHER_WAGER[:-1] + " if the boat arrives.",
        OTHER_WAGER.replace("against", "near"),
        *NON_WAGERS,
    )
    for i, words in enumerate(lines):
        with closing(simlib.campaign("action_contract_c208_scope_" + str(i), seed=88,
                                     location="tilted_plough", minutes=120)) as game:
            scene, _ = start(game)
            stub.effect = "Wagered"
            coins, minutes = balance(scene), scene.minutes
            with patch.object(checks, "roll", return_value=("failure", 98)) as roll:
                receipt = submit(scene, "uncommitted", words)
                pending = scene.store.load_question(scene.acting) or {}
                assert not re.search(r"\b(?:lose|gain|win)\s+\d", pending.get("question", ""), re.I), (
                    "an invented financial commitment became a paid choice", words, pending)
                assert (balance(scene), scene.minutes, roll.call_count) == (coins, minutes, 0), (words, receipt)
                assert [v["declaration"] for v in stub.reads] == [words]
                if selections := PICK.findall(pending.get("question", "")):
                    submit(scene, "recover", selections[0])
                    assert roll.call_count == 0 and balance(scene) == coins, words


def change_subject():
    with closing(simlib.campaign("action_contract_c208_change_subject", seed=88, location="tilted_plough", minutes=120)) as game:
        scene, _ = start(game)
        stub.effect = "Wagered"
        coins = balance(scene)
        submit(scene, "open-wager", WAGER)
        selection, _ = terms(scene)
        stub.effect, stub.reply_extra = "Asked", {"speech": ANSWER}
        receipt = submit(scene, "different-request", QUESTION)
        actual = receipt_for(scene, receipt, QUESTION, "Asked")
        assert actual["status"] == "committed" and "authority" not in actual
        assert not scene.store.load_question(scene.acting) and ANSWER in published(scene)
        after_speech = scene.minutes
        submit(scene, "old-wager-choice", selection)
        assert balance(scene) == coins and scene.minutes == after_speech


def full_witness_queue():
    with closing(simlib.campaign("action_contract_c208_full", seed=88, location="tilted_plough",
                                 minutes=120)) as game, patch.dict(operation.RETENTION, contract_pages=1):
        scene, _ = start(game)
        witness = other_seat(game, scene, "present_friend", scene.player_of(scene.acting).location)
        stub.effect = "Asked"
        stub.reply_extra = {"speech": ANSWER}
        submit(scene, "first-question", QUESTION)
        owed = contract_pages.pending(game.store, witness.acting)
        assert len(owed) == 1 and ANSWER in str(owed)
        minutes = scene.minutes
        shown.clear()
        stub.reply_extra = {"speech": SECOND_ANSWER}
        attempt = submit(scene, "no-room", FOLLOWUP)
        assert scene.minutes == minutes and contract_pages.pending(game.store, witness.acting) == owed, attempt
        assert all(SECOND_ANSWER not in text for _, text in shown)
        with actor.bind(witness.actor):
            assert witness.recover_unshown() and ANSWER in witness.actor.out.text
        submit(scene, "retry-after-reading", FOLLOWUP)
        assert SECOND_ANSWER in published(scene)
        assert len(contract_pages.pending(game.store, witness.acting)) == 1


def changed_draft(material):
    with closing(simlib.campaign("action_contract_c208_draft_" + str(material), seed=88,
                                 location="tilted_plough", minutes=120)) as game:
        scene, keeper = start(game)
        witness = other_seat(game, scene, "table_guest", scene.player_of(scene.acting).location)
        stale_reply = "A copper bridge."
        stub.effect = "Asked"
        stub.reply_extra = {"speech": stale_reply}
        reviewed = []

        def review(message, options):
            assert not game.store._depth, "NPC draft review took the campaign writer"
            reviewed.append(json.loads(message)["reply"])
            if len(reviewed) == 1:
                changed = game.store.load_npc(keeper.id)
                if material:
                    changed.location = "willowmead"
                else:
                    changed.voice = "Terse and precise."
                with game.store.exempt(), game.store.transaction():
                    game.store.save_npc(changed)
                stub.reply_extra = {"speech": ANSWER}
            return {"unsupported_effects": []}

        minutes = scene.minutes
        with patch.object(stub, "a_SpeechReview", side_effect=review, create=True):
            receipt = submit(scene, "during-draft", QUESTION)
        assert reviewed and reviewed[0] == stale_reply
        assert all(stale_reply not in text for _, text in shown) and stale_reply not in published(scene)
        assert stale_reply not in str(contract_pages.pending(game.store, witness.acting))
        memories = game.store.load_npc(keeper.id).memories
        assert not any(stale_reply in row.text for row in memories)
        if material:
            assert scene.minutes == minutes and scene.partner is None and not contract_pages.pending(game.store, witness.acting), (reviewed, receipt)
        else:
            assert reviewed == [stale_reply, ANSWER] and ANSWER in published(scene), (reviewed, receipt)
            assert ANSWER in str(contract_pages.pending(game.store, witness.acting))
            assert scene.partner.id == keeper.id and scene.minutes == minutes + 2


def desktop_input(game, words):
    who = game.scene.acting
    with closing(Bridge()) as bridge, bridge.campaign(game.name, who, outcomes=game.store.input_outcomes):
        bridge.pinned = None
        seat = bridge.seat(who)
        def send():
            try:
                with bridge.cv:
                    assert bridge.cv.wait_for(lambda: seat.state().prompt is not None, timeout=5)
                    ticket = seat.state()
                assert bridge.submit(words, control=asdict(ticket), request_id=ticket.request_id)
                return ticket.request_id
            except BaseException:
                bridge.close()
                raise

        with ThreadPoolExecutor(max_workers=1) as worker:
            sent = worker.submit(send)
            accepted = bridge.ask(main=True, character_id=who)
            assert accepted.request_id == sent.result(timeout=5)
    return accepted


def terminal_and_desktop():
    with closing(simlib.campaign("action_contract_c208_inputs", seed=88, location="tilted_plough",
                                 minutes=120)) as game:
        scene, _ = start(game)
        stub.effect = "Wagered"
        coins, minutes = balance(scene), scene.minutes
        with patch.object(checks, "roll", return_value=("success", 4)) as roll:
            scene.play(WAGER)
            first, = game.store.input_outcomes.recent(scene.acting)
            selection, _ = terms(scene)
            accepted = desktop_input(game, selection)
            assert game.store.input_outcomes.get(scene.acting, accepted.request_id)["state"] == "reserved"
            scene.play(accepted)
            result = game.store.input_outcomes.get(scene.acting, accepted.request_id)
            assert receipt_for(scene, result, WAGER, "Wagered")["evidence"]["change"] == 7
            assert balance(scene) == coins + 7 and scene.minutes == minutes + GAMBLE["minutes"]
            scene.play(accepted)
            assert roll.call_count == 1

            shown.clear()
            scene.play(WAGER)
            latest = game.store.input_outcomes.recent(scene.acting)[0]
            assert latest["request_id"] not in {first["request_id"], accepted.request_id}
            held, _ = terms(scene)
            assert held != selection
            with game.store.exempt(), game.store.transaction():
                scene.advance(operation.RETENTION["contract_offer_minutes"])
                game.store.save_meta()
            expiry = scene.minutes
            scene.play(held)
            assert not scene.store.load_question(scene.acting)
            assert (balance(scene), scene.minutes, roll.call_count) == (coins + 7, expiry, 1)
            assert [read["declaration"] for read in stub.reads] == [WAGER, WAGER]


def false_table_amount():
    with closing(simlib.campaign("action_contract_c208_native_stake_facts", seed=88, location="tilted_plough",
                                 minutes=120)) as game:
        scene, keeper = start(game)
        witness = other_seat(game, scene, "nearby_player", scene.player_of(scene.acting).location)
        words = "Innkeeper, what is the usual stake at this table?"
        false = "The usual stake is nine gold. Everyone pays that."
        usual = money.words(GAMBLE["default_stake"])
        true = "The usual stake is " + usual + "."
        evidence_for_speaker = []
        evidence_for_reviewer = []
        stub.effect = "Asked"

        def npc(message, options):
            evidence_for_speaker.append(message)
            return {"speech": false if len(evidence_for_speaker) == 1 else true, "intent": "small_talk"}

        def review(message, options):
            view = json.loads(message)
            evidence_for_reviewer.append(view)
            quote = "nine gold" if view["reply"] == false else usual
            return {"unsupported_effects": [], "money_claims": [{"words": quote, "role": "usual_stake"}]}

        before = balance(scene)
        with patch.object(stub, "a_NPCReply", side_effect=npc), patch.object(stub, "a_SpeechReview", side_effect=review, create=True):
            receipt = submit(scene, "ask-usual-stake", words)
        evidence = receipt_for(scene, receipt, words, "Asked")["evidence"]
        assert false not in published(scene) and all(false not in text for _, text in shown), "fabricated usual stake reached the player"
        assert evidence["reply"] == true and true in published(scene), evidence
        assert [draft["draft"] for draft in evidence["rejected"]] == [false]
        assert len(evidence_for_speaker) == len(evidence_for_reviewer) == 2
        for prompt, review in zip(evidence_for_speaker, evidence_for_reviewer):
            public = review["public_terms"]["wager"]
            assert public["usual_stake"] == usual and usual in prompt
            assert "purse" not in public and "maximum_stake" not in public and "max_share" not in public
        assert false not in str(game.store.load_npc(keeper.id).memories)
        owed = contract_pages.pending(game.store, witness.acting)
        assert true in str(owed) and false not in str(owed)
        assert balance(scene) == before and not scene.store.load_question(scene.acting)


def undeclared_inventory_change():
    with closing(simlib.campaign("action_contract_c208_extra_write", seed=88, location="tilted_plough",
                                 minutes=120)) as game:
        scene, keeper = start(game)
        witness = other_seat(game, scene, "present_traveler", scene.player_of(scene.acting).location)
        stub.effect = "Asked"
        stub.reply_extra = {"speech": ANSWER}
        def salt():
            return inventory.count_of(game.store.load_player(scene.acting).character.inventory, good="salt")
        before = salt()
        minutes = scene.minutes
        native = contract_dialogue.apply
        def apply_and_grant(ws, draft):
            result = native(ws, draft)
            assert result and result["branch"] == "answered"
            ws.player_of(ws.acting).character.inventory.append(inventory.make_good("salt", 3))
            return result

        outcomes = game.store.input_outcomes
        assert outcomes.reserve(scene.acting, "undisclosed", QUESTION) == "accepted"
        with patch.object(contract_dialogue, "apply", side_effect=apply_and_grant):
            scene.play(AcceptedInput(QUESTION, "undisclosed", QUESTION))
        receipt = outcomes.get(scene.acting, "undisclosed")
        assert salt() == before and scene.minutes == minutes, ("unreported native inventory mutation committed", before, salt(), receipt)
        assert inventory.count_of(scene.player_of(scene.acting).character.inventory, good="salt") == before
        assert ANSWER not in published(scene) and not any(ANSWER in text for _, text in shown)
        assert not contract_pages.pending(game.store, witness.acting)
        assert not any(ANSWER in m.text for m in game.store.load_npc(keeper.id).memories)
        assert all(op.get("result_facts", {}).get("action_contract", {}).get("status") != "committed"
                   for op in receipt["operations"])
        game.reopen(opening=False)
        assert salt() == before and not contract_pages.pending(game.store, witness.acting)


if __name__ == "__main__":
    stub = Reader()
    with simlib.install(stub), patch.object(config, "ACTION_CONTRACT_PILOT", True, create=True):
        shown = simlib.quiet_console()
        console.put("status_block", lambda *args, **kw: None)
        for wrong in (True, False):
            conversation(wrong)
            print("PASS", "recover speech after a wrong wager reading" if wrong else "direct question and same-person follow-up")
        for arm in ("wrong_actor", "stale", "opponent_left", "version_changed", "interrupted", "unfamiliar"):
            paid(arm)
            print("PASS paid terms, retry and reopen:", arm)
        uncommitted_readings()
        print("PASS quoted, reported, conditional, hypothetical and offered stakes")
        change_subject()
        print("PASS changing the subject closes the old wager without borrowing its authorization")
        full_witness_queue()
        print("PASS full witness queue preserves the previous page and charges no speech time")
        for material in (True, False):
            changed_draft(material)
        print("PASS a changed recipient holds the act and stale reply facts are prepared again")
        terminal_and_desktop()
        print("PASS terminal retyping, actual desktop prompt and expiry at the cutoff")
        undeclared_inventory_change()
        print("PASS an unreported native inventory change rolls back speech and publication")
        false_table_amount()
        print("PASS invented table terms stay off the player page, witness page and NPC memory")
