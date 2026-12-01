"""(c200) The object's ordinary closure, and the pack that actually supplied its mark."""
from contextlib import closing
import json
import sys

sys.path.insert(0, ".")
import simlib

simlib.install(simlib.Stub("warrior", 200))
simlib.quiet_console()
from engine import actor, folio_seal as seal, inventory, objects
from core.models import Entity
from ui import console


def commit(ws, offer, *, interrupt=False):
    with ws.store.character_rows(ws.acting) as bound, actor.bind(ws.actor):
        assert bound
        with ws.input("fixture", "opening"), ws.operation("command:folio", "fixture") as op:
            result = seal.execute(ws, offer)
            if interrupt:
                raise RuntimeError("simulated interruption before commit")
        assert op.state == ("rolled_back" if interrupt else "committed"), (op.state, op.failure)
    return result


def preparation(ws, ref, action, **lots):
    offer = seal.prepare(ws, ws.acting, ref, action, **lots)
    assert offer is not None
    return offer


def supply(ws):
    return {row["role"] + "_uid": row["uid"] for row in seal.materials(ws, ws.acting)}


def row_inventory(store, who, ids):
    return {lot.uid: lot.quantity for lot in store.load_player(who).character.inventory if lot.uid in ids}


def public_row(ws, ref):
    return next((row for row in seal.public(ws, ws.acting) if row["ref"] == ref), None)


def new_seat(game, who, place):
    player = game.store.load_player().model_copy(deep=True)
    player.character.id = who
    player.character.inventory.clear()
    player.location = place
    game.store.save_player(player, who)
    with game.store.character_rows(who):
        return game.session.scene(game.catalog, game.store.load_player(who), out=console.channel())


def persistence(action, opened):
    campaign = f"folio_c200_{action}_{opened}"
    with closing(simlib.campaign(campaign, location="parth")) as game:
        ws = game.scene
        ref = seal.enroll_fixture(ws, ws.acting).ref
        alternate = seal.enroll(game.store, "parth", ref="object:music_case", name="the instrument case")
        assert public_row(ws, ref) and public_row(ws, alternate.ref)
        lots = supply(ws)
        assert set(lots) == {"wax_uid", "hair_uid"} and len(set(lots.values())) == 2
        offer = preparation(ws, alternate.ref, action, **lots)
        before = ws.minutes
        assert offer.minutes == 2 and offer.ready
        assert len(row_inventory(game.store, ws.acting, lots.values())) == 2
        result = commit(ws, offer)
        assert result["status"] == "achieved" and ws.minutes == before + 2
        assert {r["uid"]: r["quantity"] for r in result["spent"]} == {uid: 1 for uid in lots.values()}
        assert not row_inventory(game.store, ws.acting, lots.values())
        assert result["indicator"] == ("intact" if action == "seal" else "none")
        assert result["decorated"] is (action == "decorate")
        assert commit(ws, offer)["status"] == "unresolved" and ws.minutes == before + 2
        seal.enroll_fixture(ws, ws.acting)
        assert not supply(ws), "reopening setup restocked a spent pair"
        guest = new_seat(game, "silent_guest", "willowmead")
        assert not public_row(guest, alternate.ref) and seal.prepare(guest, guest.acting, alternate.ref, "inspect") is None
        guest.player_of(guest.acting).location = "parth"
        game.store.save_player(guest.player_of(guest.acting), guest.acting)
        assert commit(guest, preparation(guest, ref, "open"))["indicator"] == "none"
        if opened:
            assert commit(guest, preparation(guest, alternate.ref, "open"))["closure"] == "open"
            assert commit(guest, preparation(guest, alternate.ref, "close"))["closure"] == "closed"
    with closing(simlib.campaign(campaign, fresh=False)) as game:
        ws = game.scene
        ref = "object:music_case"
        observed = commit(ws, preparation(ws, ref, "inspect"))
        expected = "broken" if action == "seal" and opened else "intact" if action == "seal" else "none"
        assert observed["indicator"] == expected and observed["decorated"] is (action == "decorate")
        assert observed["closure"] == "closed" and observed["minutes"] == 0 and not observed["spent"]
        assert "silent_guest" not in json.dumps([observed, game.store.load_entity(ref).model_dump(), public_row(ws, ref)])
        assert not row_inventory(game.store, ws.acting, lots.values())
        print("ok", action, "opened" if opened else "never opened", expected)


def boundaries():
    with closing(simlib.campaign("folio_c200_edges", location="parth")) as game:
        ws = game.scene
        ref = seal.enroll_fixture(ws, ws.acting).ref
        actor_row = ws.player_of(ws.acting)
        room = Entity(ref="feature:inner:archives", kind="feature", name="inner archives", place=actor_row.location)
        game.store.save_entity(room)
        actor_row.spot = room.ref
        assert not public_row(ws, ref), "a different room can see the landing's folio"
        actor_row.spot = ""
        lots = supply(ws)
        before = ws.minutes
        for wrong in ({}, {"wax_uid": lots["wax_uid"]}, {"wax_uid": lots["hair_uid"], "hair_uid": lots["wax_uid"]}):
            result = commit(ws, preparation(ws, ref, "seal", **wrong))
            assert result["status"] == "unresolved" and result["minutes"] == 0 and not result["spent"]
        assert seal.prepare(ws, ws.acting, ref, "lock", **lots) is None
        immutable = preparation(ws, ref, "seal", **lots)
        assert commit(ws, preparation(ws, ref, "open"))["closure"] == "open"
        assert not preparation(ws, ref, "seal", **lots).ready
        assert commit(ws, preparation(ws, ref, "close"))["closure"] == "closed"
        assert commit(ws, immutable)["status"] == "unresolved", "an open/reclose race reused authority for an earlier revision"
        offer = preparation(ws, ref, "seal", **lots)
        commit(ws, offer, interrupt=True)
        assert commit(ws, preparation(ws, ref, "inspect"))["indicator"] == "none"
        assert len(row_inventory(game.store, ws.acting, lots.values())) == 2 and ws.minutes == before
        consumed_elsewhere = game.store.load_player()
        original = next(i for i in consumed_elsewhere.character.inventory if i.uid == lots["hair_uid"])
        original.uid = "lookalike_hair"
        game.store.save_player(consumed_elsewhere)
        stale = commit(ws, offer)
        assert stale["status"] == "unresolved" and not stale["spent"] and ws.minutes == before
        assert row_inventory(game.store, ws.acting, lots.values()) == {lots["wax_uid"]: 1}
        assert set(supply(ws)) == {"wax_uid"}
        subject = game.store.load_entity(ref)
        objects.take(game.store, subject, "distant_carrier", ws.minutes)
        assert seal.prepare(ws, ws.acting, ref, "inspect") is None and not public_row(ws, ref)
        print("ok wrong material, uncommitted preparation, stale object, interruption, stale lot and custody")


def transferred_pair():
    with closing(simlib.campaign("folio_c200_transfer", location="parth")) as game:
        ws = game.scene
        ref = seal.enroll_fixture(ws, ws.acting).ref
        lots = supply(ws)
        receiver = new_seat(game, "weaver", "parth")
        giver, recipient = game.store.load_player(ws.acting), receiver.player_of(receiver.acting)
        for uid in lots.values():
            assert inventory.move_lots(giver.character.inventory, recipient.character.inventory, uid, 1, receiver.pack_slots())
        with game.store.transaction():
            game.store.save_player(giver, ws.acting)
            game.store.save_player(recipient, receiver.acting)
        assert supply(receiver) == lots
        result = commit(receiver, preparation(receiver, ref, "seal", **lots))
        assert result["status"] == "achieved" and len(result["spent"]) == 2
        print("ok both chosen lots follow actual custody")


if __name__ == "__main__":
    assert seal.problems() == []
    for act in ("seal", "decorate"):
        for fork in (False, True):
            persistence(act, fork)
    boundaries()
    transferred_pair()
