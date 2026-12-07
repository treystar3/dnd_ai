"""Wrong argument or trigger cannot authorize the reader's offered effect in either arm (c200)."""
import json
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import ferry_order, folio_seal, objects
from llm import declaration_graph
from ui import console
from ui.gui.handoff import AcceptedInput


simlib.install(simlib.Stub("warrior", 209))
simlib.quiet_console()


def submit(ws, request, text):
    assert ws.store.input_outcomes.reserve(ws.acting, request, text) == "accepted"
    ws.play(AcceptedInput(text, request, text))
    assert not ws.last_crash, ws.last_failure
    receipt = ws.store.input_outcomes.get(ws.acting, request)
    return [row for op in receipt["operations"] for row in op["result_facts"].get("declaration", [])]


def predict(text, arm, method, target, act, effect, *, purpose, evidence="", lots=(), trigger=None):
    def generate(task, system, user, schema, **kwargs):
        data = json.loads(user)
        assert data["source"] == text
        subject = next(row["key"] for row in data["subjects"] if target in [row["name"], *row["aliases"]])
        condition = {}
        if trigger:
            kind, name, words = trigger
            person = next(row["key"] for row in data["subjects"] if row["name"] == name)
            condition = dict(kind=kind, subject=person, target=name, words=words)
        if arm == "graph":
            node = dict(refs=list(range(len(declaration_graph.phrases(text)))), actor="self", actor_words="I",
                        authority="now", method=method, subject=subject, target=target, act=act, property=effect,
                        purpose=purpose, effect_words=evidence, means=[key for key, _ in lots],
                        means_words=[word for _, word in lots], condition=condition)
            return schema.model_validate(dict(scope="enrolled", nodes=[node]))
        pick = dict(offer=f"{act}/{effect}", choice="do", method=method, target=target, want=effect, why=purpose,
                    effect_words=evidence, using=[word for _, word in lots], when=condition)
        return schema.model_validate(dict(scope="enrolled", picks=[pick]))
    return patch.object(declaration_graph, "generate", side_effect=generate)


def folio(arm):
    with closing(simlib.campaign("declaration_binding_folio_" + arm, location="parth")) as game:
        ws = game.scene
        ws.open_world()
        objects.make(ws.store, "parth", "canvas envelope", "A canvas envelope.", made_by="authored")
        lot_ids = {row["uid"] for row in folio_seal.materials(ws, ws.acting)}
        before = ws.minutes
        evidence = "a later opening will show"
        for i, noun in enumerate(("the canvas envelope underneath the dispatch folio",
                                  "the canvas envelope that came out of the dispatch folio",
                                  "the dispatch folio carrying case", "the dispatch folio")):
            text = f"I seal {noun} with wax and horsehair so {evidence}."
            with predict(text, arm, "seal", "dispatch folio", "seal", "tamper_evidence",
                         purpose=evidence, evidence=evidence, lots=[("wax", "wax"), ("hair", "horsehair")]):
                result = submit(ws, f"folio{i}", text)
            if i < 3:
                assert result and result[0]["status"] == "unresolved", (arm, text, result)
                assert ws.minutes == before and {r["uid"] for r in folio_seal.materials(ws, ws.acting)} == lot_ids
            else:
                assert result[0]["indicator"] == "intact" and len(result[0]["spent"]) == 2
        ws = game.reopen(opening=False)
        assert submit(ws, "open", "Open the dispatch folio.")[0]["indicator"] == "broken"


def next_boarding(ws, arm, extra=""):
    text = "I hold the ferry rope, then let go the next time Bel boards" + extra + "."
    parts = declaration_graph.phrases(text)
    split = next(i for i, part in enumerate(parts) if "let go" in part)
    def generate(task, system, user, schema, **kwargs):
        person = next(row["key"] for row in json.loads(user)["subjects"] if row["name"] == "Bel")
        trigger = dict(kind="next_board", subject=person, target="Bel", words="the next time Bel boards")
        if arm == "graph":
            shared = dict(actor="self", subject="ferry", purpose="Hold until released.")
            first = dict(**shared, refs=list(range(split)), method="hold", actor_words="I", target="ferry rope",
                         authority="now", act="hold", property="tethered")
            second = dict(**shared, refs=list(range(split, len(parts))), method="let go", target="",
                          parent=0, relation="sequence", authority="conditional", act="release",
                          property="rope_released", condition=trigger)
            return schema.model_validate(dict(scope="enrolled", nodes=[first, second]))
        first = dict(offer="hold/tethered", choice="do", method="hold", target="ferry rope", want="tethered",
                     why="Hold now.", through=split - 1)
        second = dict(offer="release/rope_released", choice="do_if", method="let go", target="", want="rope_released",
                      why="Release later.", when=trigger)
        return schema.model_validate(dict(scope="enrolled", picks=[first, second]))
    with patch.object(declaration_graph, "generate", side_effect=generate):
        return submit(ws, "next" + str(bool(extra)), text)


def ferry(arm):
    with closing(simlib.campaign("declaration_binding_ferry_" + arm, location="parth")) as game:
        ws = game.scene
        ws.open_world()
        for name in ("Bel", "Oda"):
            guest = game.store.load_player().model_copy(deep=True)
            guest.character.id, guest.character.name = name.lower(), name
            game.store.save_player(guest, guest.character.id)
        for i, (suffix, quote) in enumerate((
            ("until Bel rings the bell", "until Bel rings the bell"),
            ("until Oda says Bel is aboard", "until Oda says Bel is aboard"),
            ("until Bel has not boarded", "until Bel has not boarded"),
            ("until Bel boards after Oda", "until Bel boards"),
            ("until Bel boards twice", "until Bel boards twice"),
            ("until Bel next boards", "until Bel next boards"),
            ("unless Bel boards", None),
            ("until Bel is aboard", "until Bel is aboard"),
        )):
            text = f"I hold the ferry rope {suffix}."
            trigger = ("until_aboard", "Bel", quote) if quote else None
            with predict(text, arm, "hold", "ferry rope", "hold", "tethered", purpose="Keep hold.", trigger=trigger):
                result = submit(ws, f"hold{i}", text)
            state = ferry_order.view(ws.store, ws.acting, "ferry:parth")
            if suffix != "until Bel is aboard":
                assert result and result[0]["status"] == "unresolved", (arm, text, result)
                assert not state["tethered"] and "order" not in state
            else:
                assert state["holding"] and state["order"]["condition"] == "until_aboard"
        for name in ("oda", "bel"):
            with game.store.character_rows(name):
                peer = game.session.scene(game.catalog, game.store.load_player(name), out=console.channel())
                assert submit(peer, "board", "Board the ferry.")[0]["aboard"]
            assert ferry_order.view(ws.store, ws.acting, "ferry:parth")["holding"] == (name == "oda")
        ws = game.reopen(opening=False)
        state = ferry_order.view(ws.store, ws.acting, "ferry:parth")
        assert state["order"]["state"] == "fulfilled" and not state["tethered"]
        assert next_boarding(ws, arm, " with Oda")[0]["status"] == "unresolved"
        assert next_boarding(ws, arm)[0]["order_state"] == "armed", "a prior boarding cannot trigger the next one"
        with game.store.character_rows("bel"):
            peer = game.session.scene(game.catalog, game.store.load_player("bel"), out=console.channel())
            submit(peer, "leave", "Leave the ferry.")
            submit(peer, "board-again", "Board the ferry.")
        assert ferry_order.view(ws.store, ws.acting, "ferry:parth")["order"]["state"] == "fulfilled"


def offshore(arm):
    with closing(simlib.campaign("declaration_binding_offshore_" + arm, location="parth")) as game:
        ws = game.scene
        ws.open_world()
        shore_ref = folio_seal.public(ws, ws.acting)[0]["ref"]
        folio_seal.enroll(ws.store, "parth", ref="object:shore_atlas", name="quay atlas")
        carried = folio_seal.enroll(ws.store, "parth", ref="object:captains_book", name="captain's book")
        assert not objects.take(ws.store, carried, ws.acting, ws.minutes)
        submit(ws, "aboard", "Board the ferry.")
        submit(ws, "away", "Launch the ferry.")
        ws = game.reopen(opening=False)
        assert [obj["ref"] for obj in folio_seal.public(ws, ws.acting)] == [carried.ref]
        def elsewhere(words, view, **kwargs):
            names = {row["name"] for row in view["subjects"]}
            assert "dispatch folio" not in names and "quay atlas" not in names
            return declaration_graph.Reading(scope="elsewhere", nodes=[])
        with patch.object(declaration_graph, "read", side_effect=elsewhere):
            with patch.object(ws, "interpret", side_effect=AssertionError("shore work reached the generic reader")):
                for i, words in enumerate(("Open the dispatch folio.", "I flip through the dispatch folio.",
                                           "I thumb through the quay atlas.", "Open the unknown binder.")):
                    refused = submit(ws, f"shore{i}", words)[0]
                    assert refused["status"] == "unresolved" and refused["reason"] == "unavailable"
        assert ws.store.load_entity(shore_ref).data["closure"]["position"] == "closed"
        assert submit(ws, "carried", "Open the captain's book.")[0]["closure"] == "open"
        submit(ws, "return", "Moor the ferry.")
        assert submit(ws, "land", "Open the dispatch folio.")[0]["closure"] == "open"


if __name__ == "__main__":
    for arm in ("graph", "direct"):
        with patch.object(config, "DECLARATION_READING", arm):
            folio(arm)
            ferry(arm)
            offshore(arm)
    print("ok both declaration formats require the chosen object and the player's actual boarding predicate")

