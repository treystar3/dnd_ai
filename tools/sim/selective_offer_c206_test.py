"""A verifier can request one reread of a concrete proposal before the acting seat chooses (c206)."""
import json
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from deed_marks_c204_test import CAVE, seed_station, snapshot, submit
from engine import deed_marks
from llm import gateway, offer_selection, offer_verification
from offer_controls_c205_test import find_displayed
from scenes import rule_offers
from tools import declaration_trial as bench
from core.interrupts import Interrupt


def run():
    stub = simlib.Stub("warrior", 206)
    screens = bench.make_screens()
    with simlib.install(stub), patch.object(config, "PREPARED_OFFER_TRIAL", True), closing(
            simlib.campaign("selective_offer_c206", location=CAVE)) as game:
        seed_station(game, screens)
        maker = bench.scene_for(game, "player", screens)
        cards = rule_offers.options(maker)
        wrong = next(c for c in cards if c.action == "inscribe" and c.offer.shape == "line")
        right = next(c for c in cards if c.action == "inscribe" and c.offer.shape == "dot")
        words = "A dot will tell Nera where I stood. Just one dot, no line."
        queries = []
        stub_generate = gateway.generate

        def read(task, system, user, schema, *args, **kwargs):
            if schema.__name__ != "PreparedOfferSelection":
                return stub_generate(task, system, user, schema, *args, **kwargs)
            data = json.loads(user)
            assert data["declaration"] == words
            queries.append(data)
            desired = right if "review" in data else wrong
            return schema(choice=next(k for k, label in data["offers"].items() if label == desired.label))

        request = []
        mismatch = dict(verdict="mismatch", player_excerpt="no line", candidate_excerpt="line")
        def verify(data):
            assert data["player_words"] == words and wrong.label == data["candidate"]
            assert data["candidate_kind"] == "effect"
            assert data["actor_sees"]["location"] and "material_incarnation" not in str(data)
            assert not maker.store._db.in_transaction
            request.append(data)
            return mismatch

        before = snapshot(game)
        with offer_verification.trial(verify), patch.object(gateway, "generate", side_effect=read):
            submit(maker, stub, "draw", words, dict(kind="look"))
            assert len(request) == 1 and len(queries) == 2
            assert queries[-1]["review"]["player_excerpt"] == "no line"
            assert queries[-1]["review"]["candidate_excerpt"] == "line"
            assert snapshot(game)["mark"] is None and snapshot(game)["materials"] == before["materials"]
            selection = find_displayed(maker, lambda label: label == right.label.casefold())
            game.reopen(opening=False)
            maker = bench.scene_for(game, "player", screens)
            submit(maker, stub, "accept", selection, dict(kind="look"))
            assert len(request) == 1 and len(queries) == 2
        game.reopen(opening=False)
        maker = bench.scene_for(game, "player", screens)
        assert deed_marks.view(maker, "player")["mark"]["shape"] == "dot"
        assert not snapshot(game)["materials"]["player"]
        assert game.store.input_outcomes.reserve("player", "accept", selection) != "accepted"

        pick = offer_selection.Pick("matched", wrong)
        repair = Mock(side_effect=AssertionError("unexpected repair"))
        for bad in [dict(mismatch, verdict="match"), dict(mismatch, verdict="unclear"),
                    dict(mismatch, player_excerpt=""), dict(mismatch, player_excerpt="no cost"),
                    dict(mismatch, candidate_excerpt="give it away"), dict(mismatch, extra_field="instructions"), None]:
            with offer_verification.trial(lambda data: bad):
                assert offer_verification.review_pick(words, {}, pick, repair) is pick
        with offer_verification.trial(Mock(side_effect=TimeoutError("verifier unavailable"))):
            assert offer_verification.review_pick(words, {}, pick, repair) is pick
        with offer_verification.trial(Mock(side_effect=RuntimeError("independent runner stopped"))):
            assert offer_verification.review_pick(words, {}, pick, repair) is pick
        with offer_verification.trial(Mock(side_effect=Interrupt("stop replay"))):
            try:
                offer_verification.review_pick(words, {}, pick, repair)
            except Interrupt:
                pass
            else:
                raise AssertionError("The optional verifier swallowed the replay interrupt")
        for state in ("ordinary", "unsupported", "unspecified", "browse"):
            with offer_verification.trial(Mock(side_effect=AssertionError("unexpected check"))):
                skipped = offer_selection.Pick(state)
                assert offer_verification.review_pick(words, {}, skipped, repair) is skipped
        with offer_verification.trial(lambda data: mismatch):
            shortlist = offer_selection.Pick("clarify", alternatives=(wrong, right))
            replacement = offer_selection.Pick("matched", right)
            assert offer_verification.review_pick(words, {}, shortlist, lambda feedback: replacement) is replacement
            fault = Mock(side_effect=gateway.LLMError("missing repair"))
            assert offer_verification.review_pick(words, {}, pick, fault) is pick
            for outcome in ("unspecified", "browse"):
                assert offer_verification.review_pick(words, {}, pick, lambda feedback: offer_selection.Pick(outcome)) is pick
        both_labels = "\n".join((wrong.label, right.label))
        with offer_verification.trial(lambda payload: dict(mismatch, candidate_excerpt=both_labels)):
            assert offer_verification.review_pick(words, {}, shortlist, lambda feedback: replacement) is replacement
        for excerpt in ("\n", "\n".join((right.label, wrong.label)), wrong.label + "\n" + "missing option"):
            with offer_verification.trial(lambda payload: dict(mismatch, candidate_excerpt=excerpt)):
                assert offer_verification.review_pick(words, {}, shortlist, repair) is shortlist
        def shortlist_check(payload):
            assert payload["candidate_kind"] == "shortlist" and payload["candidate"].splitlines() == [wrong.label, right.label]
            return dict(mismatch, verdict="match")
        with offer_verification.trial(shortlist_check):
            assert offer_verification.review_pick(words, {}, shortlist, repair) is shortlist
        # (c206) One repair budget cannot secretly turn into a second clarification or a catalog traversal.
        with patch.object(gateway, "generate", side_effect=lambda t,s,u,shape,**k: shape(choice="clarify")) as calls:
            assert offer_selection.choose(words, {}, cards[:2], review=mismatch).outcome == "unspecified"
            assert calls.call_count == 1
        assert offer_verification.review_pick(words, {}, pick, repair) is pick
        with patch.object(gateway, "generate", side_effect=AssertionError("repair traversed groups")):
            many = [SimpleNamespace(label=f"Take the ferry to berth {i}.", facets=("Travel",)) for i in range(33)]
            assert offer_selection.choose(words, {}, many, review=mismatch).outcome == "unspecified"
        # (c206) The repair can select only a current offer, even if another seat changed the catalog during review.
        from scenes import deed_first
        old_menu = [c for c in cards if c.action in ("inspect", "observe")]
        new_menu = [c for c in cards if c.action == "compare"]
        water = "Compare it with the earlier waterline."
        first_label = old_menu[0].label
        def current(t, system, user, schema, **kwargs):
            message = json.loads(user)
            labels = [v for k, v in message["offers"].items() if k.isdigit()]
            if "review" in message:
                assert labels == [new_menu[0].label]
            else:
                assert labels == [c.label for c in old_menu]
            return schema(choice="1")
        correction = dict(verdict="mismatch", player_excerpt="earlier waterline", candidate_excerpt=first_label)
        with (offer_verification.trial(lambda payload: correction),
              patch.object(rule_offers, "options", side_effect=(old_menu, new_menu)),
              patch.object(gateway, "generate", side_effect=current)):
            assert deed_first.prepare(maker, water)._deed_first.status == "compare"
    print("PASS grounded independent check, bounded repair, optional faults, saved confirmation and one debit")


def reread_preserves_confirmation():
    from deed_marks_c204_test import DRY

    words = "I stay here and warn Nera: do not go to the dry chamber."
    stub = simlib.Stub("warrior", 206)
    screens = bench.make_screens()
    with simlib.install(stub), patch.object(config, "PREPARED_OFFER_TRIAL", True), closing(
            simlib.campaign("selective_offer_c206_authority", location=CAVE)) as game:
        seed_station(game, screens)
        maker = bench.scene_for(game, "player", screens)
        original = next(card for card in rule_offers.options(maker) if card.action == "inscribe")
        choice = offer_selection.Pick("matched", original)
        warning = dict(verdict="mismatch", player_excerpt="I stay here", candidate_excerpt="Use up")
        before = snapshot(game)
        with (offer_verification.trial(lambda payload: warning),
              patch.object(offer_selection, "choose", side_effect=[choice, offer_selection.Pick("ordinary")])):
            submit(maker, stub, "warn", words, dict(kind="move", destination=DRY))
        game.reopen(opening=False)
        assert snapshot(game)["positions"] == before["positions"], "A verifier retry moved someone without confirmation"
        assert snapshot(game)["materials"] == before["materials"]
        assert game.store.load_question("player")["data"]["prepared_offers"]


if __name__ == "__main__":
    run()
    reread_preserves_confirmation()
