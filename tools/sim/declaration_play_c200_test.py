"""(c200) A paid declaration has a later, independently playable consumer."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from ui.gui.handoff import AcceptedInput
from ui import console
from llm import declaration_graph
from scenes import declaration_play

stub = simlib.Stub("warrior", 200)
simlib.install(stub)
shown = simlib.quiet_console()


def submit(scene, request, words):
    assert scene.store.input_outcomes.reserve(scene.acting, request, words) == "accepted"
    scene.play(AcceptedInput(words, request, words))
    assert not scene.last_crash, scene.last_failure
    receipt = scene.store.input_outcomes.get(scene.acting, request)
    return [row for op in receipt["operations"] for row in op["result_facts"].get("declaration", [])]


def run():
    with patch.object(config, "DECLARATION_READING", "graph", create=True), closing(
            simlib.campaign("declaration_play_c200", location="parth", seed=200)) as game:
        scene = game.scene
        scene.open_world()
        result = submit(scene, "look-at-folio", "Inspect the dispatch folio.")
        assert result and result[0]["action"] == "inspect", "ordinary inspection never reached the folio owner"
        assert result[0]["indicator"] == "none" and result[0]["closure"] == "closed"
        source = "Lay the horsehair in wax across the dispatch folio so a later opening will show."
        raw = dict(scope="enrolled", nodes=[dict(refs=list(range(len(declaration_graph.phrases(source)))),
                   actor="self", authority="now", method="Lay", subject="folio", target="dispatch folio",
                   act="seal", property="tamper_evidence", purpose="a later opening will show", effect_words="a later opening will show",
                   means=["hair", "wax"], means_words=["horsehair", "wax"])])
        def inject(words, view, *, arm):
            assert words == source
            read = declaration_graph.normalize(words, view, raw, arm=arm)
            assert read and read.scope == "enrolled"
            return read
        wrong = {**raw, "nodes": [dict(raw["nodes"][0], act="decorate", property="decoration", purpose="decorate the cover")]}
        with patch.object(declaration_graph, "read", side_effect=lambda words, view, **kw:
                          declaration_graph.normalize(words, view, wrong, **kw)):
            assert not submit(scene, "wrong-double-read", source)
        assert len(declaration_play.view(scene).lots) == 2 and game.store.load_question(scene.acting)
        submit(scene, "decline", "Cancel")
        assert game.store.load_question(scene.acting) is None
        with patch.object(declaration_graph, "read", side_effect=inject) as reader:
            work = submit(scene, "bind", source)
        assert reader.call_count == 1 and work[0]["indicator"] == "intact"
        assert len(work[0]["spent"]) == 2 and work[0]["minutes"] == 2
        assert game.store.input_outcomes.reserve(scene.acting, "bind", source) == "duplicate"
        assert not declaration_play.view(scene).lots
        guest = game.store.load_player().model_copy(deep=True)
        guest.character.id, guest.character.name = "guest", "Aren"
        game.store.save_player(guest, "guest")
        with game.store.character_rows("guest"):
            other = game.session.scene(game.catalog, game.store.load_player("guest"), out=console.channel())
            with patch.object(declaration_graph, "read", side_effect=AssertionError("ordinary controls called the reader")):
                assert submit(other, "open", "Open the dispatch folio.")[0]["indicator"] == "broken"
                assert submit(other, "close", "Close the dispatch folio.")[0]["closure"] == "closed"
        scene = game.reopen(opening=False)
        seen = submit(scene, "inspect-again", "Inspect the dispatch folio.")[0]
        assert seen["indicator"] == "broken" and seen["closure"] == "closed" and "Aren" not in seen["text"]
        assert not declaration_play.view(scene).lots
        with patch.object(declaration_graph, "read", return_value=declaration_graph.Reading(scope="elsewhere", nodes=[])):
            rejected = submit(scene, "unsupported", "Make the dispatch folio identify whoever opens it.")
            assert rejected and rejected[0]["status"] == "unresolved", "escaped into the generic ruling"


if __name__ == "__main__":
    run()
    print("PASS declarations through the ordinary game turn")

