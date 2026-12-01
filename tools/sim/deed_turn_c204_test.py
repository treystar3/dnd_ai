"""(c204) A proposed effect and the resulting page belong to the actor who submitted the line."""
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import simlib
from deed_marks_c204_test import CAVE, DRY, STATION, seed_station, snapshot, submit
from engine import deed_marks
from llm import deed_reading as dr
from tools import declaration_trial as bench


def run():
    stub = simlib.Stub("warrior", 204)
    screens = bench.make_screens()
    with patch.object(config, "DEED_FIRST_TRIAL", True), simlib.install(stub), closing(
            simlib.campaign("deed_turn_c204", location=CAVE)) as game:
        medium = seed_station(game, screens)
        maker = bench.scene_for(game, "player", screens)
        from scenes import deed_first, quest_handover
        prompts = []
        def capture(text, public):
            prompts.append(public)
            return dr.Deed(mode="other", act=text)
        for jobs in ([], [object()]):
            with patch.object(quest_handover, "choices", return_value=jobs):
                assert deed_first.prepare(maker, "rest", reader=capture,
                                          grounder=lambda *_: dr.Binding(action="ordinary")) is None
        assert prompts[0] == prompts[1] and "the chalk fragment" in prompts[0]["carried"]
        words = "With chalk, draw a line on the wall at the waterline so my friend can find the first chamber."
        reading = dr.Deed(mode="do", act="draw", form="line", form_words="line", material="chalk",
                          support="wall", level="waterline", level_words="at the waterline",
                          purpose="so my friend can find the first chamber")
        offer = dr.Binding(action="inscribe", surface_ref=STATION, material_ref=medium,
                           shape="line", placement="waterline")
        before = snapshot(game)
        def issue(scene, key, words, deed, proposal):
            with patch.object(dr, "read", return_value=deed), patch.object(dr, "ground", return_value=proposal):
                submit(scene, stub, key, words, dict(kind="look"))
        issue(maker, "unpermitted", words, reading, offer.model_copy(update={"shape":"arrow","direction_ref":DRY}))
        assert snapshot(game)["mark"] is None and snapshot(game)["materials"] == before["materials"]
        issue(maker, "clarify", words, reading, dr.Binding(action="ambiguous"))
        assert maker.store.load_question("player")["data"]["deed_first"]
        issue(maker, "chosen", words, reading, offer)
        after = snapshot(game)
        assert after["mark"] == {"shape":"line","placement":"waterline","direction_ref":"","band":"low"}, after
        assert not after["materials"]["player"]
        assert not maker.store.load_question("player")
        assert maker.store.input_outcomes.get("player", "chosen") is not None
        game.reopen(opening=False)
        visitor = bench.scene_for(game, "nera", screens)
        assert deed_marks.view(visitor, "nera")["mark"] == after["mark"]
        ask = "I inspect the wall."
        issue(visitor, "see", ask, dr.Deed(mode="observe", act="inspect", support="wall"),
              dr.Binding(action="inspect", surface_ref=STATION))
        records = [op for op in visitor.line_ops if "deed_surface" in op.result_facts]
        assert records and records[-1].result_facts["deed_surface"]["status"] == "inspected"
        with visitor.store.character_rows("nera"):
            page = visitor.store.load_story()[0][-1]
        assert "water" in page.lower() and "friend" not in page.lower(), page
        entrant = bench.scene_for(game, "corin", screens)
        submit(entrant, stub, "enter", "I walk to the first chamber.", dict(kind="move", destination=STATION))
        with entrant.store.character_rows("corin"):
            arrived = entrant.store.load_story()[0][-1]
        assert entrant.store.load_player("corin").spot == STATION
        assert "line" in arrived.lower() and "water" in arrived.lower() and "friend" not in arrived.lower(), arrived
        leave = "I walk to the dry chamber."
        with patch.object(dr, "read", return_value=dr.Deed(mode="do", act="walk", travel="walk")), patch.object(
                dr, "ground", return_value=dr.Binding(action="ordinary")):
            submit(entrant, stub, "leave", leave, dict(kind="move", destination=DRY))
        arrived = next(op.result_facts["deed_arrival"] for op in entrant.line_ops if "deed_arrival" in op.result_facts)
        assert arrived["from"] == STATION and arrived["to"] == DRY and arrived["visible_mark"] == ""
    print("PASS accepted wrong binding, actual inscription, second seat page and reopened save")


if __name__ == "__main__":
    run()
