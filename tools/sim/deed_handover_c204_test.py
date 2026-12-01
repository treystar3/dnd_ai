"""(c204) Speaking to a payer and settling one particular job have different authority."""
import sys
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from engine import leveling, quests
from llm.contracts import ActionIntent


def run():
    from deed_handover_fixture_c204 import stage, snapshot
    from scenes import quest_handover

    with patch.object(config, "DEED_FIRST_TRIAL", True), simlib.install(simlib.Stub("warrior", 802)), closing(
            simlib.campaign("deed_handover_c204", seed=802, location="guild_house", minutes=145)) as game:
        scene = game.scene
        clerk, salt = stage(scene, with_second=True)
        simlib.quiet_console()
        actor = scene.acting
        before = snapshot(scene, actor)
        other = scene.player_of(actor).model_copy(deep=True)
        other.character.id, other.character.name = "reed", "Reed"
        scene.store.save_player(other, "reed")
        other_before = snapshot(scene, "reed")
        assert quest_handover.choices(scene, "reed") == []
        question = "Who had access to the original before it was copied?"
        for words in (question, "If I hand these in tomorrow, who pays?", "Would you like my salt?"):
            talk = ActionIntent(kind="talk", target=clerk, speech=words)
            scene.prepare_talk(talk, words)
            scene.on_talk(talk, words)
            scene.on_talk(talk, words)
            assert snapshot(scene, actor) == before, words
        choices = quest_handover.choices(scene, actor)
        selected = next(c for c in choices if c.contract == salt)
        assert len(choices) == 2 and selected.count == 2
        assert not scene.turn_in(clerk, delivery=selected), "eligibility alone is no authority to spend"
        words = "I hand the clerk both measures of salt to settle the salt contract."
        def offer(choice):
            scene.asked_operation("action:look", words, lambda op: quest_handover.preview(scene, choice))
            return scene.store.load_question(actor)["data"]["selection"]

        for altered in (replace(selected, actor="reed"), replace(selected, recipient="someone_else"),
                        replace(selected, count=1), replace(selected, revision=selected.revision - 1)):
            quest_handover.preview(scene, altered)
            assert not scene.store.load_question(actor)
        assert snapshot(scene, actor) == before
        old = offer(selected)
        job = next(q for q in scene.player_of(actor).quests if q["id"] == salt)
        job["multiplier"] = 2
        scene.store.save_player(scene.player_of(actor), actor)
        scene.play(old)
        assert snapshot(scene, actor) == before, "settlement terms changed after the read"
        job["multiplier"] = 1
        scene.store.save_player(scene.player_of(actor), actor)
        selected = next(c for c in quest_handover.choices(scene, actor) if c.contract == salt)
        selection = offer(selected)
        scene.play(selection)
        after = snapshot(scene, actor)
        assert after["goods"].get("salt", 0) == before["goods"].get("salt", 0) - 2
        assert after["goods"].get("flour", 0) == before["goods"].get("flour", 0)
        assert set(after["quests"]) == set(before["quests"]) - {salt}
        spent_xp = sum(leveling.xp_to_next(level) for level in range(before["level"], after["level"]))
        assert after["coins"] == before["coins"] + selected.coins
        assert after["xp"] + spent_xp == before["xp"] + selected.xp
        assert any(row["contract"] == salt and row["count"] == 2 for row in after["receipts"])
        scene = game.reopen(opening=False)
        scene.enter(scene.player_of(actor).location)
        scene.play(selection)
        assert snapshot(scene, actor) == after, "reopening and retrying cannot consume the other finished job"
        second, = quest_handover.choices(scene, actor)
        assert second.item == "flour"
        direct = ActionIntent(kind="give", target=clerk, item="flour", count=1)
        words = "I give the guild clerk the flour for the miller's contract."
        scene.asked_operation("action:give", words, lambda op: scene.on_give(direct, words))
        assert snapshot(scene, actor) == after
        scene.play(scene.store.load_question(actor)["data"]["selection"])
        final = snapshot(scene, actor)
        assert final["quests"] == [] and final["coins"] == after["coins"] + second.coins
        assert [row["contract"] for row in final["receipts"]] == [salt, second.contract]

        record = scene.player_of(actor)
        hunt = quests._quest("hunt", "F", "Cull the ridge wolves", scene.minutes, creature="wolf", count=2, progress=2)
        record.quests.append(hunt)
        scene.store.save_player(record, actor)
        before_claim = snapshot(scene, actor)
        scene.prepare_talk(ActionIntent(kind="talk", target=clerk), question)
        assert snapshot(scene, actor) == before_claim
        claim, = quest_handover.choices(scene, actor)
        assert claim.public()["transfer_kind"] == "claim_completed_work" and claim.count == 0
        words = "I report that the ridge wolves are gone and collect the reward for that job."
        scene.play(offer(claim))
        paid = snapshot(scene, actor)
        assert paid["quests"] == [] and paid["goods"] == before_claim["goods"]
        assert paid["coins"] == before_claim["coins"] + claim.coins
        assert snapshot(scene, "reed") == other_before
    print("PASS incidental speech, independently scoped settlement, stale terms and retry after reopen")


def play_offer():
    from deed_handover_fixture_c204 import stage, snapshot
    from llm import deed_reading

    with patch.object(config, "DEED_FIRST_TRIAL", True), simlib.install(simlib.Stub("warrior", 802)), closing(
            simlib.campaign("deed_quote_c204", seed=802, location="guild_house", minutes=145)) as game:
        scene = game.scene
        clerk, salt = stage(scene, with_second=True)
        actor = scene.acting
        page = simlib.quiet_console()
        before = snapshot(scene, actor)

        def proposal(words, act):
            reading = deed_reading.Deed(mode="do", act=act, convey=act, goods="salt", recipient="the clerk",
                                        recipient_name="the guild clerk", count=2)
            with patch.object(deed_reading, "read", return_value=reading), patch.object(
                    deed_reading, "ground", return_value=deed_reading.Binding(action="handover", job="0")):
                scene.play(words)
            assert not scene.last_crash, scene.last_failure
            pending = scene.store.load_question(actor)
            assert pending and pending["kind"] == "clarify" and pending["data"].get("quest_handover"), page
            assert any(pending["question"] in line for _, line in page)
            assert "salt" in pending["question"] and "guild clerk" in pending["question"]
            assert "310 XP" in pending["question"] and "7 silver" in pending["question"]
            assert snapshot(scene, actor) == before, "a model's proposal alone spent the player's goods"
            return pending["data"]["selection"]

        wrong = "I show the clerk my salt but keep both measures in my hand."
        first = proposal(wrong, "show")
        scene.play("Yes.")
        assert snapshot(scene, actor) == before
        scene.play("No.")
        assert not scene.store.load_question(actor)
        words = "I hand the clerk my two measures of salt for the posted salt job."
        second = proposal(words, "hand")
        assert first != second
        scene.play(first)
        assert snapshot(scene, actor) == before, "an old option accepted a later proposal"
        scene = game.reopen(opening=False)
        scene.enter(scene.player_of(actor).location)
        scene.play(second)
        after = snapshot(scene, actor)
        assert set(after["quests"]) == set(before["quests"]) - {salt} and after["coins"] == before["coins"] + 750
        assert after["receipts"][0]["to"] == clerk and not scene.store.load_question(actor)
        assert any("Completed:" in line and "salt" in line for _, line in page), page
        payment, = [row for op in scene.store.load_operations()["ops"] for row in op["rows"]
                    if row["kind"] == "received" and row.get("contract") == salt]
        assert scene.store.find_operation(payment["offer_op"])["text"] == words
        scene.play(second)
        assert snapshot(scene, actor) == after, "replaying a spent selection moved money"
        print("PASS controlled wrong handover proposal, explicit selected settlement, reopen and stale selector")
        for _, line in page:
            if "Settle offer" in line or "Completed:" in line:
                print(line)


if __name__ == "__main__":
    run()
    play_offer()
