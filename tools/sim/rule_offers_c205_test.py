"""A complete local rule offer can be selected without recreating its arguments (c205)."""
import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import deed_marks
from scenes import rule_offers
from tools import declaration_trial as bench
from deed_handover_fixture_c204 import stage
from deed_marks_c204_test import BEACH, CAVE, DRY, STATION, perform, seed_station, snapshot, submit


def frozen(card):
    return json.loads(json.dumps(card.terms()))


def markings():
    stub, screens = simlib.Stub("warrior", 205), bench.make_screens()
    with simlib.install(stub), closing(simlib.campaign("rule_offers_c205_marks", location=CAVE)) as game:
        piece = seed_station(game, screens)
        maker, second, third, fourth = [bench.scene_for(game, who, screens) for who in bench.SEATS]
        before = snapshot(game)
        with patch.object(deed_marks, "view", wraps=deed_marks.view) as viewed:
            cards = rule_offers.options(maker)
        assert viewed.call_count <= 1, "one local snapshot for all physical offers"
        assert snapshot(game) == before
        arrows = [c for c in cards if c.action == "inscribe" and c.offer.shape == "arrow"]
        assert {c.offer.direction_ref for c in arrows} == {DRY, BEACH}
        assert len({c.label for c in cards}) == len(cards)
        for card in cards:
            native = card.offer
            assert card.requires_selection == (card.action == "inscribe")
            assert native.actor == maker.acting
            assert native == deed_marks.prepare(maker, maker.acting, native.action, surface_ref=native.surface_ref,
                                               material_ref=native.material_ref, shape=native.shape,
                                               placement=native.placement, direction_ref=native.direction_ref)
            assert frozen(card) == card.terms()
            assert not any(ref in card.label for ref in (STATION, DRY, BEACH, piece))
        assert not any(c.action == "follow" for c in cards)
        assert all(c.action != "inscribe" for c in rule_offers.options(second))
        assert not rule_offers.options(third) and not rule_offers.options(fourth)
        alternate = next(c for c in cards if c.action == "inscribe" and
                         (c.offer.shape, c.offer.placement) == ("dot", "low_dry"))
        assert "dot" in alternate.label and "low" in alternate.label and "chalk" in alternate.label
        chosen = next(c for c in arrows if c.offer.direction_ref == BEACH and c.offer.placement == "waterline")
        assert "waterline" in chosen.label and "beach" in chosen.label and "chalk" in chosen.label
        original = frozen(chosen)
        look = next(c for c in cards if c.action == "inspect")
        assert perform(maker, look.offer)["status"] == "no_mark"
        fresh = next(c for c in rule_offers.options(maker) if c.terms() == original)
        assert fresh.offer != chosen.offer, "current runtime grant despite unrelated operation"
        assert perform(maker, fresh.offer)["status"] == "marked"
        assert not any(c.terms() == original for c in rule_offers.options(maker))
        game.reopen(opening=False)
        witness = bench.scene_for(game, second.acting, screens)
        follow, = [c for c in rule_offers.options(witness) if c.action == "follow"]
        assert follow.offer.actor == witness.acting and "beach" in follow.label
        assert follow.requires_selection
        assert follow.offer.action == "inspect"
        marked = game.store.load_entity(STATION)
        marked.data["deed_mark"]["direction_ref"] = DRY
        game.store.save_entity(marked)
        assert not any(c.terms() == follow.terms() for c in rule_offers.options(witness))
        assert snapshot(game)["positions"][witness.acting][1] == STATION


def contracts():
    with simlib.install(simlib.Stub("warrior", 802)), closing(
            simlib.campaign("rule_offers_c205_jobs", seed=802, location="guild_house", minutes=145)) as game:
        ws = game.scene
        stage(ws, with_second=True)
        cards = rule_offers.options(ws)
        assert len(cards) == 2 and all(c.action == "quest_offer" for c in cards)
        assert all(c.requires_selection for c in cards)
        flour = next(c for c in cards if c.offer.item == "flour")
        choice = flour.offer
        assert all(x in flour.label for x in (choice.item, str(choice.count), choice.title, choice.recipient_label, str(choice.xp)))
        assert choice.terms().items() <= flour.terms().items()
        assert json.loads(json.dumps(flour.terms())) == flour.terms()
        assert len({c.label for c in cards}) == 2
        ws.player_of(ws.acting).quests[1]["title"] = "New terms for the mill"
        assert not any(c.terms() == flour.terms() for c in rule_offers.options(ws))


def partial_observations():
    from llm import offer_selection

    stub, screens = simlib.Stub("warrior", 205), bench.make_screens()
    with patch.object(config, "PREPARED_OFFER_TRIAL", True), simlib.install(stub), closing(
            simlib.campaign("rule_offers_c205_observation", location=CAVE)) as game:
        seed_station(game, screens)
        observer = bench.scene_for(game, "nera", screens)
        def compare(key, expected):
            def choose(words, public, cards):
                return offer_selection.Pick("matched", next(c for c in cards if c.action == "compare"))
            with patch.object(offer_selection, "choose", side_effect=choose):
                submit(observer, stub, key, "How does today's water compare to any earlier mark?", dict(kind="look"))
            fact = next(op.result_facts["deed_surface"] for op in observer.line_ops if "deed_surface" in op.result_facts)
            assert fact["status"] == expected and fact["current_band"] == "low"
            with observer.store.character_rows(observer.acting):
                page = observer.store.load_story()[0][-1].lower()
            assert "low" in page and ("no mark" if expected == "no_mark" else "no earlier water level") in page, page
        compare("clean", "no_mark")
        maker = bench.scene_for(game, "player", screens)
        dot = next(c for c in rule_offers.options(maker) if c.action == "inscribe" and
                   (c.offer.shape, c.offer.placement) == ("dot", "surface"))
        assert "current_band" not in perform(maker, dot.offer)
        physical_read = next(c for c in rule_offers.options(observer) if c.action == "inspect")
        assert "current_band" not in perform(observer, physical_read.offer)
        compare("dot", "no_reference")


def marked_gate():
    from llm import offer_selection
    from scenes import witness_publication
    from offer_controls_c205_test import find_displayed

    stub, screens = simlib.Stub("warrior", 205), bench.make_screens()
    with patch.object(config, "PREPARED_OFFER_TRIAL", True), simlib.install(stub), closing(
            simlib.campaign("rule_offers_c205_sliding_gate", location=CAVE)) as game:
        seed_station(game, screens)
        gate = game.store.load_entity(DRY)
        gate.data["operable"] = {"position": "closed", "motion": "slide"}
        gate.data["what"] = "When the gate is shut, a red sign hangs across this room."
        game.store.save_entity(gate)
        maker = bench.scene_for(game, "player", screens)
        maker.play("Options")
        maker.play(find_displayed(maker, lambda s: "arrow" in s and "dry chamber" in s))
        assert snapshot(game)["mark"]["medium"] == "chalk"
        game.reopen(opening=False)
        reader = bench.scene_for(game, "nera", screens)
        cards = rule_offers.options(reader)
        test_route, = [c for c in cards if c.action == "route_status"]
        assert not test_route.requires_selection and not any(c.action == "follow" for c in cards)
        def inspect_route(words, public, options):
            return offer_selection.Pick("matched", next(c for c in options if c.action == "route_status"))
        with patch.object(offer_selection, "choose", side_effect=inspect_route):
            submit(reader, stub, "test_blockage", "I try to follow this arrow.", dict(kind="look"))
        with reader.store.character_rows(reader.acting):
            reason = reader.store.load_story()[0][-1]
        assert "closed" in reason.lower() and "dry chamber" in reason.lower(), reason
        assert game.store.load_player("nera").spot == STATION
        gate = game.store.load_entity(DRY)
        gate.data["operable"]["position"] = "open"
        game.store.save_entity(gate)
        reopened = perform(reader, test_route.offer)
        assert reopened["status"] == "route_open" and game.store.load_player("nera").spot == STATION
        assert test_route.terms() not in [c.terms() for c in rule_offers.options(reader)]
        with patch.object(witness_publication, "observed_page", wraps=witness_publication.observed_page) as told:
            reader.play("Options")
            reader.play(find_displayed(reader, lambda s: "follow" in s and "dry chamber" in s))
        assert game.store.load_player("nera").spot == DRY
        _, facts, _ = told.call_args.args
        assert "red sign" not in str(facts) and "chalk" in str(facts) and "open" in str(facts), facts
        arrival = next(op.result_facts["deed_arrival"] for op in reader.line_ops if "deed_arrival" in op.result_facts)
        assert arrival["access"]["open"] and arrival["to"] == DRY and "band" not in arrival["access"]


if __name__ == "__main__":
    markings()
    contracts()
    partial_observations()
    marked_gate()
    print("c205 complete actor-bound rule offers passed")

