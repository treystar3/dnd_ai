"""(c200) A numbered answer spends only the terms this actor was shown."""
from contextlib import closing
import sys
import json
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib

simlib.install(simlib.Stub("warrior", 200))
shown = simlib.quiet_console()
from core.interrupts import Interrupt
from engine import actor, folio_seal
from scenes import declaration_play
from scenes import declaration_question
from ui.gui.bridge import Bridge
from ui.gui.handoff import AcceptedInput
from ui.gui.projection import public_receipts


def submit(ws, req, text):
    assert ws.store.input_outcomes.reserve(ws.acting, req, text) == "accepted"
    ws.play(AcceptedInput(text, req, text))
    assert not ws.last_crash, ws.last_failure
    return [row for op in ws.store.input_outcomes.get(ws.acting, req)["operations"]
            for row in op["result_facts"].get("declaration", ())]


def selected(arm):
    name = "declaration_question_c200_" + arm
    with closing(simlib.campaign(name, location="parth")) as game:
        ws = game.scene
        ws.open_world()
        thing = folio_seal.enroll_fixture(ws, ws.acting)
        roles = {row["role"] + "_uid": row["uid"] for row in folio_seal.materials(ws, ws.acting)}
        choices = [(label, "folio", folio_seal.prepare(ws, ws.acting, thing.ref, action, **roles))
                   for label, action in (("Fit a tamper seal with one wax and one hair", "seal"),
                                         ("Decorate with one wax and one hair", "decorate"))]
        shown.clear()
        with actor.bind(ws.actor):
            declaration_question.ask(ws, "I mark the folio.", choices)
        private = ws.store.load_question(ws.acting)
        assert private and "1." in private["question"] and "2." in private["question"]
        assert not any(uid in private["question"] for uid in roles.values())
        assert not ws.store.load_question("other_seat")
        if arm == "stale":
            current = game.store.load_entity(thing.ref)
            current.data["closure"]["revision"] += 1
            game.store.save_entity(current)
    with closing(simlib.campaign(name, fresh=False)) as game:
        ws = game.scene
        time = ws.minutes
        if arm != "cancel":
            submit(ws, "unselected", "yes")
            assert ws.store.load_question(ws.acting) and len(folio_seal.materials(ws, ws.acting)) == 2
        answer = "the second one" if arm in {"work", "stale"} else "cancel"
        rows = submit(ws, "pick-one", answer)
        assert not ws.store.load_question(ws.acting)
        if arm == "cancel":
            assert not rows and ws.minutes == time and len(folio_seal.materials(ws, ws.acting)) == 2
        elif arm == "work":
            assert len(rows) == 1 and rows[0]["action"] == "decorate" and rows[0]["indicator"] == "none"
            assert rows[0]["decorated"] and ws.minutes == time + 2 and not folio_seal.materials(ws, ws.acting)
            raw = ws.store.input_outcomes.get(ws.acting, "pick-one")
            public = public_receipts([raw], ws.acting)[0]
            page = json.dumps(public)
            assert not any(uid in page for uid in roles.values()) and thing.ref not in page, "private binding sent to a screen"
            actual = next(op["result"] for op in public["operations"] if op["result"])
            assert "2 min" in actual and "wax" in actual and "hair" in actual
            context = [line["text"] for turn in ws.store.recent_inputs(ws.acting, None) for line in turn["shown"]]
            assert any("wax" in line and "2 min" in line for line in context), "printed result absent from actor's page history"
            assert ws.store.input_outcomes.reserve(ws.acting, "pick-one", answer) == "duplicate"
            ws.play(AcceptedInput(answer, "pick-one", answer))
            assert ws.minutes == time + 2
        else:
            assert len(rows) == 1 and rows[0]["status"] == "unresolved"
            assert ws.minutes == time and len(folio_seal.materials(ws, ws.acting)) == 2


def four_screens():
    ids = ("player", "quay_friend", "clerk_inside", "remote_visitor")
    with closing(simlib.campaign("declaration_question_c200_screens", location="parth")) as game, closing(Bridge()) as bridge:
        store = game.store
        for cid, place in zip(ids[1:], ("parth", "trading_square", "willowmead")):
            guest = store.load_player().model_copy(deep=True)
            guest.character.id, guest.character.name, guest.location = cid, cid.split("_")[0].capitalize(), place
            store.save_player(guest, cid)
        with bridge.campaign(game.name, "player", outcomes=store.input_outcomes):
            bridge.install()
            try:
                scenes, tickets = {}, {}
                for cid in ids:
                    with store.character_rows(cid):
                        scenes[cid] = game.session.scene(game.catalog, store.load_player(), out=bridge.page)
                    gate = bridge.seat(cid)
                    screen = gate.grant()
                    tickets[cid] = screen, gate.claim(screen, gate.state(), "seat" + cid)
                ws = scenes["player"]
                ws.open_world()
                thing = folio_seal.enroll_fixture(ws, ws.acting)
                roles = {row["role"] + "_uid": row["uid"] for row in folio_seal.materials(ws, ws.acting)}
                options = [("Mark the outside", "folio", folio_seal.prepare(ws, ws.acting, thing.ref, "decorate", **roles))]
                with actor.bind(ws.actor), ws.input("I mark the folio.", "line"), ws.operation("clarify", "I mark the folio."):
                    declaration_question.ask(ws, "I mark the folio.", options)
                question = store.load_question("player")["question"]
                actual = submit(ws, "select", "1")[0]["text"]
                bridge.flush_text()
                boxes = {cid: bridge.screen_view(*ticket)["snapshot"] for cid, ticket in tickets.items()}
                assert all(snapshot is not None for snapshot in boxes.values())
                def texts(snapshot):
                    return "".join(row["event"].get("text", "") for row in snapshot["story"])
                assert "Mark the outside" in texts(boxes["player"]) and actual in texts(boxes["player"])
                for cid, box in boxes.items():
                    seen = json.dumps(box)
                    assert not any(uid in seen for uid in roles.values()) and thing.ref not in seen
                    public = declaration_play.view(scenes[cid]).public
                    assert not any(uid in json.dumps(public) for uid in roles.values())
                    if cid != "player":
                        assert "Mark the outside" not in seen and actual not in seen
                        assert not store.load_question(cid)
                        prior = json.dumps(store.recent_inputs(cid, None))
                        assert actual not in prior and question not in prior
                    if cid in {"clerk_inside", "remote_visitor"}:
                        assert not any(r["key"] == "ferry" for r in public["subjects"])
                peer = scenes["quay_friend"]
                peer.crash_after_commit = "action:look"
                try:
                    submit(peer, "see-mark", "Inspect the dispatch folio.")
                except Interrupt:
                    pass
                else:
                    raise AssertionError("expected a committed inspection without delivery")
                kept = next(row for row in store.unshown().values() if row["kind"] == "action:look")
                withheld = next(args[0] for name, args, _ in kept["calls"] if name == "note")
                assert withheld not in str(store.recent_inputs(peer.acting, None))
                assert not ws.recover_unshown()
                assert peer.recover_unshown() and not peer.recover_unshown()
                assert withheld in str(store.recent_inputs(peer.acting, None))
                assert all(withheld not in str(store.recent_inputs(cid, None)) for cid in ids if cid != peer.acting)
            finally:
                bridge.uninstall()


if __name__ == "__main__":
    with patch.object(config, "DECLARATION_READING", "graph"):
        for arm in ("cancel", "work", "stale"):
            selected(arm)
        four_screens()
    print("ok actor-local exact selection, cancellation, reload, stale terms and request retry")
