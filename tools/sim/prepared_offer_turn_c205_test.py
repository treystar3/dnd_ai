"""(c205) A complete offer carries the developer-independent presentation and real execution through ordinary play."""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from deed_marks_c204_test import CAVE, DRY, STATION, seed_station, submit
from engine import deed_marks
from llm import offer_selection
from scenes import rule_offers
from tools import declaration_trial as bench


def run():
    screens = bench.make_screens()
    stub = simlib.Stub("warrior", 205)
    with patch.object(config, "PREPARED_OFFER_TRIAL", True), patch.object(config, "DEED_FIRST_TRIAL", False), simlib.install(stub), closing(
            simlib.campaign("prepared_offer_turn_c205", location=CAVE)) as game:
        seed_station(game, screens)
        maker = bench.scene_for(game, "player", screens)
        cards = rule_offers.options(maker)
        arrow = next(c for c in cards if c.action == "inscribe" and c.offer.placement == "surface" and c.offer.direction_ref == DRY)
        observed = []
        def wrong(words, public, current):
            observed.append(public)
            return offer_selection.Pick("matched", next(c for c in current if c.terms() == arrow.terms()))
        mistaken = "Keep the chalk while you look at the chamber."
        with patch.object(offer_selection, "choose", side_effect=wrong):
            submit(maker, stub, "mistaken", mistaken, dict(kind="look"))
        initial = deed_marks.view(maker, "player")
        assert len(initial["materials"]) == 1 and initial["mark"] is None
        assert maker.store.load_question("player")["data"]["prepared_offers"]
        assert "band" not in observed[0] and "the chalk fragment" in observed[0]["carried"]
        submit(maker, stub, "decline", "No", dict(kind="look"))
        assert not maker.store.load_question("player")
        assert deed_marks.view(maker,"player")["mark"] is None
        from offer_controls_c205_test import find_displayed
        from scenes import witness_publication
        original = "Draw a chalk arrow toward the dry chamber so I can find my way home."
        with patch.object(offer_selection, "choose", side_effect=wrong):
            submit(maker, stub, "inscribe", original, dict(kind="look"))
        selection = find_displayed(maker, lambda label: "dry chamber" in label)
        game.reopen(opening=False)
        maker = bench.scene_for(game, "player", screens)
        with patch.object(witness_publication, "observed_page", wraps=witness_publication.observed_page) as writing:
            submit(maker, stub, "accept_mark", selection, dict(kind="look"))
        assert any(call.args[2] == original and call.args[1].get("selected_offer") == arrow.label
                   for call in writing.call_args_list), writing.call_args_list
        assert "home" not in str(deed_marks.view(maker, "player")["mark"])
        game.reopen(opening=False)
        visitor = bench.scene_for(game, "nera", screens)
        def follow(words, public, current):
            routes = [c for c in current if c.action == "follow"]
            assert len(routes) == 1
            return offer_selection.Pick("matched", routes[0])
        stay = "I am staying here. Where does that point?"
        with patch.object(offer_selection, "choose", side_effect=follow):
            submit(visitor, stub, "mistaken_move", stay, dict(kind="look"))
        assert visitor.store.load_player("nera").spot == STATION
        submit(visitor, stub, "stay", "No", dict(kind="look"))
        with patch.object(offer_selection, "choose", side_effect=follow):
            submit(visitor, stub, "follow", "Take the way the mark indicates.", dict(kind="look"))
        selection = find_displayed(visitor, lambda label: "follow" in label)
        with patch.object(witness_publication, "observed_page", wraps=witness_publication.observed_page) as writing:
            submit(visitor, stub, "accept_follow", selection, dict(kind="look"))
        assert any(call.args[2] == "Take the way the mark indicates." and "home" not in str(call.args[1])
                   for call in writing.call_args_list)
        assert visitor.store.load_player("nera").spot == DRY and visitor.store.load_player("player").spot == STATION
        assert any(op.result_facts.get("deed_arrival",{}).get("to") == DRY for op in visitor.line_ops)
        assert not rule_offers.options(visitor)
    print("PASS model-proposed debit, decline and reopened cross-seat follow using a bound offer")


if __name__ == "__main__":
    run()
