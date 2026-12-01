"""(c201) A saved relationship follows its two physical supports through the ordinary opening."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import actor, features, physical_placement as physical, registered_opening
from scenes import placement_reading
from ui import console
from ui.gui.handoff import AcceptedInput


def submit(ws, key, words):
    assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
    ws.play(AcceptedInput(words, key, words))
    assert not ws.last_crash, ws.last_failure
    receipt = ws.store.input_outcomes.get(ws.acting, key)
    return [r for op in receipt["operations"] for r in op["result_facts"].get("physical_placement", [])]


def seat(game, who, place="parth", spot=""):
    player = game.store.load_player().model_copy(deep=True)
    player.character.id, player.character.name, player.location, player.spot = who, who.capitalize(), place, spot
    game.store.save_player(player, who)
    return game.session.scene(game.catalog, game.store.load_player(who), out=console.channel())


CASE = dict(closure_ref="feature:parth:locker", closure_name="linen locker", moving_name="brass lid",
            frame_name="oak rim", support_ref="feature:parth:stone", support_name="stone shelf",
            item_ref="object:parth:ribbon", item_name="green ribbon", motion="lift")


def state(game):
    obj = game.store.load_entity(CASE["item_ref"])
    return obj.data["incarnation"], obj.state, obj.owner, obj.data["physical_item"].copy()


def consume(ws, offer, interrupt=False):
    with ws.store.character_rows(ws.acting), actor.bind(ws.actor), ws.input("fixture", "opening"):
        with ws.operation("command:fixture", "fixture") as op:
            result = physical.execute(ws, offer)
            if interrupt:
                raise RuntimeError("interrupt before the physical motion commits")
        assert op.state == ("rolled_back" if interrupt else "committed"), op.failure
    return result


def boundaries():
    stub = simlib.Stub("warrior", 201)
    with simlib.install(stub), patch.object(config, "PHYSICAL_PLACEMENT", True), closing(
            simlib.campaign("physical_placement_c201_edges", location="parth")) as game:
        ws = game.scene
        simlib.quiet_console()
        physical.enroll_fixture(game.store, "parth", **CASE, holder=ws.acting)
        subject, closure = CASE["item_ref"], CASE["closure_ref"]
        offer = physical.prepare(ws, ws.acting, "place", subject, closure, "pinched")
        nera = seat(game, "nera")
        proposed_open = placement_reading.PlacementReading(action="open", authority="self", method_words="open",
                                                           support_words="linen locker")
        with patch.object(placement_reading, "read", return_value=proposed_open):
            refused = submit(nera, "uncertain_agency", "I theoretically open the linen locker.")[0]
        assert refused["status"] == "unresolved" and game.store.load_entity(closure).data["operable"]["position"] == "closed"
        assert consume(nera, offer)["status"] == "unresolved"
        assert consume(ws, offer)["status"] == "achieved"
        assert consume(ws, offer)["status"] == "unresolved"
        opened = physical.prepare(nera, nera.acting, "open", support_ref=closure)
        before = state(game)
        consume(nera, opened, interrupt=True)
        assert state(game) == before and game.store.load_entity(closure).data["operable"]["position"] == "closed"
        assert consume(nera, opened)["moved"] == [subject]
        assert consume(nera, physical.prepare(nera, nera.acting, "close", support_ref=closure))["status"] == "achieved"
        assert consume(nera, opened)["status"] == "unresolved", "the room was opened and reclosed after this grant"
        assert state(game)[3]["relation"] == "floor"
        from scenes import placement_play
        lie = placement_reading.PlacementReading(action="elsewhere", authority="withheld")
        with patch.object(placement_reading, "read", return_value=lie):
            assert submit(nera, "wrong_reader", "Pick up the green ribbon from the chandelier.")[0]["status"] == "unresolved"
            assert placement_play.prepare(nera, "Ask the guard about the green ribbon.") is None
            assert placement_play.prepare(nera, "Look at the mat beside the linen locker.") is None
        other = seat(game, "neighbour", spot="feature:parth:other_room")
        from engine import targets
        assert all(e.ref not in {subject, closure, CASE["support_ref"]} for e in targets.targets_for(other, other.acting).rows)
        assert all("ribbon" not in row and "locker" not in row for row in [*other.lying_here(), *features.lines(other)])
        assert "ribbon" in ws.lying_here()[0]
        with patch.object(config, "PHYSICAL_PLACEMENT", False):
            assert submit(nera, "old_save", "Inspect the green ribbon.")[0]["relation"] == "floor"
        from engine import objects
        outsider = seat(game, "irene", "willowmead")
        local = objects.make(game.store, "willowmead", "silk ribbon", "", made_by="authored", minute=ws.minutes)
        stub.plan = [dict(kind="pick_up", item="silk ribbon")]
        with patch.object(placement_reading, "read", side_effect=AssertionError("a distant surface claimed an ordinary object")):
            submit(outsider, "same_head", "Pick up the silk ribbon.")
        acquired = game.store.load_entity(local.ref)
        assert acquired.state == "carried" and acquired.owner == outsider.acting, acquired
        assert state(game)[1:3] == ("here", "")


def run(relation, *, registered=False):
    with simlib.install(simlib.Stub("warrior", 201)), patch.object(config, "PHYSICAL_PLACEMENT", True), closing(
            simlib.campaign(f"physical_placement_c201_{relation}_{registered}", location="parth")) as game:
        shown = simlib.quiet_console()
        ws = game.scene
        physical.enroll_fixture(game.store, "parth", **CASE, holder=ws.acting)
        physical.enroll_fixture(game.store, "parth", **{**CASE, "closure_ref":"feature:parth:cabinet",
            "closure_name":"map cabinet", "moving_name":"birch panel", "frame_name":"iron frame",
            "support_ref":"feature:parth:plinth", "support_name":"waxed plinth",
            "item_ref":"object:parth:card", "item_name":"blue card"})
        ident = state(game)[0]
        actors = {"nera":seat(game, "nera"), "corin":seat(game, "corin"), "ivo":seat(game, "ivo", "willowmead"),
                  "guest":seat(game, "guest", spot="feature:parth:other_room")}
        with patch.object(ws, "show_exits", wraps=ws.show_exits) as exits, patch.object(ws, "narrate", wraps=ws.narrate) as tell:
            local = submit(ws, "discover", "Look around.")[0]["text"]
        assert exits.call_count == 1 and tell.call_count, "the pilot hid the ordinary description and ways out"
        for name in ("green ribbon", "stone shelf", "oak rim", "brass lid"):
            assert name in local.lower(), local
        for outside in ("ivo", "guest"):
            result = submit(actors[outside], "remote", "Inspect the green ribbon.")[0]
            assert result["status"] == "unresolved" and "ribbon" not in result["text"]
        assert submit(actors["nera"], "other_hand", "Inspect the green ribbon.")[0]["status"] == "unresolved"
        position_words, support_words, frame_words = {
            "pinched": ("between the brass lid and the oak rim", "brass lid", "oak rim"),
            "fixed": ("on the stone shelf", "stone shelf", ""),
            "moving": ("on the brass lid", "brass lid", ""),
        }[relation]
        source = f"I place the green ribbon {position_words}."
        reading = placement_reading.PlacementReading(action="place", authority="self", method_words="place",
            item_words="green ribbon", support_words=support_words, frame_words=frame_words,
            position_words=position_words, relation=relation)
        with patch.object(placement_reading, "read", return_value=reading):
            placed = submit(ws, "place", source)[0]
        assert placed["status"] == "achieved" and placed["relation"] == relation, placed
        ws = game.reopen(opening=False)
        assert state(game)[0] == ident and state(game)[1:3] == ("here", "")
        nera, corin = seat(game, "nera"), seat(game, "corin")
        other = submit(nera, "other_open", "Open the map cabinet.")[0]
        assert other["moved"] == [] and state(game)[3]["relation"] == relation
        if registered:
            with game.store.character_rows(nera.acting), actor.bind(nera.actor), nera.input("fixture", "opening"), nera.operation(
                    "command:fixture", "fixture") as op:
                feature = game.store.load_entity(CASE["closure_ref"])
                permit = registered_opening.Opening(feature.ref, True, nera.acting, op.text, op.revision_seen)
                assert features.change(nera, feature, "opened", opening=permit)
        else:
            result = submit(nera, "open", "Open the linen locker.")[0]
            assert result["status"] == "achieved", result
            assert (CASE["item_ref"] in result["moved"]) == (relation in ("pinched", "moving"))
        assert game.store.load_entity(CASE["closure_ref"]).data["operable"]["position"] == "open"
        assert submit(nera, "close", "Close the linen locker.")[0]["status"] == "achieved"
        seen = submit(corin, "inspect", "Inspect the green ribbon.")[0]
        expected = "floor" if relation == "pinched" else relation
        assert seen["relation"] == expected and seen["source"] in seen["position"]
        assert "nera" not in seen["text"].lower() and seen["position"] in seen["text"]
        wrong = "the waxed plinth" if relation == "fixed" else "the stone shelf"
        assert submit(corin, "wrong", f"Take the green ribbon from {wrong}.")[0]["status"] == "unresolved"
        assert state(game)[1:3] == ("here", "")
        if relation == "fixed":
            pickup_reading = placement_reading.PlacementReading(action="take", authority="self", item_words="green ribbon",
                method_words="collect", support_words="stone shelf", position_words="on the stone shelf", relation="fixed")
            embedded = "I collect the green ribbon from the velvet purse on the stone shelf."
            with patch.object(placement_reading, "read", return_value=pickup_reading):
                result = submit(corin, "nested", embedded)[0]
            assert result["status"] == "unresolved" and state(game)[1:3] == ("here", ""), (embedded, result)
            pickup = "I collect the green ribbon from the stone shelf."
            with patch.object(placement_reading, "read", return_value=pickup_reading.model_copy(update={"position_words":"from"})):
                took = submit(corin, "pick", pickup)[0]
        else:
            pickup = f"Take the green ribbon from {seen['source']}."
            took = submit(corin, "pick", pickup)[0]
        assert took["status"] == "achieved" and took["item"] == CASE["item_ref"]
        assert game.store.input_outcomes.reserve(corin.acting, "pick", pickup) == "duplicate"
        assert submit(corin, "again", pickup)[0]["status"] != "achieved"
        game.reopen(opening=False)
        physical.enroll_fixture(game.store, "parth", **CASE)
        assert state(game)[:3] == (ident, "carried", "corin")
        assert len([e for e in game.store.find_entities(kind="object", owner="corin") if e.ref == CASE["item_ref"]]) == 1
        assert shown


if __name__ == "__main__":
    for relation in ("pinched", "fixed", "moving"):
        run(relation)
    run("pinched", registered=True)
    boundaries()
    print("PASS ordinary controls, shared feature writer, actual custody, precise retrieval and reopen")
