"""(c205) Only a currently displayed consequence can spend this character's resource."""
import re
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from deed_marks_c204_test import CAVE, DRY, STATION, seed_station, snapshot
from deed_handover_fixture_c204 import stage
from scenes import offer_controls
from tools import declaration_trial as bench
from ui import console


def open_list(scene, pane):
    view = visible_panel(pane)
    assert view.get("prepared_offers") == "Options"
    scene.play(view["prepared_offers"])


def visible_panel(pane):
    screen = bench.make_screens()["player"]
    with console.use(screen):
        pane()
    panels = [value["data"] for _, kind, value in screen.shown if kind == "panel"]
    assert panels
    return panels[0]


def find_displayed(scene, matches):
    for _ in range(12):
        question = scene.store.load_question(scene.acting)
        assert question and question["data"]["prepared_offers"]
        words = question["question"]
        for line in words.splitlines():
            choice = re.match(r"(Choose \d+ from list \d+)\s+[·:]\s*(.+)", line)
            if choice and matches(choice[2].casefold()):
                return choice[1]
        assert "'More options'" in words, words
        scene.play("More options")
    raise AssertionError("the offered action did not appear")


def marks():
    screens = bench.make_screens()
    with simlib.install(simlib.Stub("warrior", 204)), closing(simlib.campaign("prepared_controls_c205", location=CAVE)) as game:
        medium = seed_station(game, screens)
        maker = bench.scene_for(game, "player", screens)
        choose_arrow = lambda line: "arrow" in line and "dry chamber" in line
        from scenes import deed_first, rule_offers
        vocabulary = rule_offers.options(maker)
        assert len(vocabulary) > offer_controls.PAGE_SIZE + 1
        words = "I could try several of those."
        subset = deed_first._step(maker, words, "present_offers", tuple(vocabulary[1:]))
        with patch.object(deed_first, "prepare", return_value=subset):
            maker.play(words)
        assert not maker.store.load_question("player") and not snapshot(game)["mark"]
        assert any("browse the full list" in str(value) for _, _, value in screens["player"].shown)
        open_list(maker, maker.show_places)
        assert maker.store.load_question("player")["data"]["prepared_offers"]["next"]
        with game.store.transaction():
            piece = game.store.load_entity(medium)
            piece.data["incarnation"] = game.store.next_object_incarnation()
            game.store.save_entity(piece)
        maker.play("More options")
        assert not maker.store.load_question("player") and not snapshot(game)["mark"], "paging crossed a changed catalog"
        open_list(maker, maker.show_places)
        first = find_displayed(maker, choose_arrow)
        before = snapshot(game)
        maker.play("Yes")
        assert snapshot(game)["materials"] == before["materials"]
        second_seat = bench.scene_for(game, "nera", screens)
        second_seat.play(first)
        assert not snapshot(game)["mark"] and maker.store.load_question("player")
        maker.play("No")
        maker.play(first)
        assert not snapshot(game)["mark"] and not maker.store.load_question("player")
        open_list(maker, maker.show_places)
        stale = find_displayed(maker, choose_arrow)
        with game.store.transaction():
            piece = game.store.load_entity(medium)
            piece.data["incarnation"] = game.store.next_object_incarnation()
            game.store.save_entity(piece)
        maker.play(stale)
        assert not snapshot(game)["mark"] and snapshot(game)["materials"] == before["materials"]
        open_list(maker, maker.show_places)
        selected = find_displayed(maker, choose_arrow)
        game.reopen(opening=False)
        maker = bench.scene_for(game, "player", screens)
        maker.play(selected)
        stamped = snapshot(game)
        assert stamped["mark"]["shape"] == "arrow" and stamped["mark"]["direction_ref"] == DRY, stamped
        assert medium not in stamped["materials"]["player"]
        assert any(op.result_facts.get("prepared_choice", {}).get("offer_op") for op in maker.line_ops)
        maker.play(selected)
        assert snapshot(game)["mark"] == stamped["mark"]
        assert not maker.store.load_question("player")
        visitor = bench.scene_for(game, "nera", screens)
        open_list(visitor, visitor.show_places)
        follow = find_displayed(visitor, lambda line: "follow" in line)
        visitor.play(follow)
        assert game.store.load_player("nera").spot == DRY
        assert game.store.load_player("player").spot == STATION


def guild():
    with simlib.install(simlib.Stub("warrior", 802)), closing(
            simlib.campaign("prepared_guild_c205", seed=802, location="guild_house", minutes=145)) as game:
        scene = game.scene
        clerk, salt = stage(scene, with_second=True)
        from deed_handover_fixture_c204 import snapshot as holdings
        before = holdings(scene, scene.acting)
        open_list(scene, scene.show_quests)
        view = visible_panel(scene.show_board)
        rows = view["prepared_choices"]["rows"]
        assert all(set(row) == {"label", "input"} for row in rows)
        flour = next(row["input"] for row in rows if "flour" in row["label"].lower())
        scene.play(flour)
        after = holdings(scene, scene.acting)
        assert after["goods"]["salt"] == before["goods"]["salt"]
        assert after["goods"].get("flour", 0) < before["goods"]["flour"]
        assert after["quests"] == [salt] and after["coins"] > before["coins"]
        assert not scene.store.load_question(scene.acting)
        scene.play(flour)
        assert holdings(scene, scene.acting) == after


if __name__ == "__main__":
    with patch.object(config, "PREPARED_OFFER_TRIAL", True), patch.object(config, "DEED_FIRST_TRIAL", True):
        marks()
        guild()
    print("PASS ordinary menu, actor, decline, stale, reopen, single debit, later movement and selected job")
