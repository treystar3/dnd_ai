"""Selected native acts keep separate deed histories across choices, interruption and reopen (c209)."""
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import patch

from action_program_c209_test import SOURCE, choices, config, frozen, simlib, submit
from contract_physical_c209_test import ColdReader
from core.interrupts import Interrupt
from llm import action_reading
from scenes import contract_dialogue, contract_physical
from ui import console


def program_history():
    with simlib.install(simlib.Stub("warrior", 88)), closing(
            simlib.campaign("contract_deed_history", seed=88, location="tilted_plough", minutes=120)) as game:
        ws = game.scene
        ws.opening()
        who = ws.acting
        keeper = next(n for n in ws.present if n.role == "innkeeper")
        with patch.object(action_reading, "read", return_value=frozen(ws, keeper)):
            submit(ws, "issued", SOURCE)
        original = ws.line_ops[0].steps
        offered, = ws.store.deeds_for(who, original)
        assert (offered["kind"], offered["fate"], offered["source"]) == ("choice", "awaiting_choice", SOURCE), offered
        game.crash_after_commit("action:gamble")
        try:
            submit(ws, "pick", choices(ws)[0])
        except Interrupt:
            pass
        else:
            raise AssertionError("wager did not reach its native commit")
        ws = game.reopen()
        a, b = ws.store.deeds_for(who, original)
        assert (a["kind"], a["fate"], b["kind"], b["fate"]) == ("gamble", "committed", "talk", "unconfirmed"), (a,b)
        submit(ws, "finish", choices(ws)[0])
        ws = game.reopen(False)
        rows = ws.store.deeds_for(who, original)
        first, second = SOURCE.split(" Then ")
        assert [(r["ordinal"], r["occurrence"], r["kind"], r["source"], r["fate"]) for r in rows] == [
            (0, 1, "gamble", first, "committed"), (1, 2, "talk", second, "committed")], rows
        assert all(r["plan"] == "issued" and r["selection"] and r["actor"] == who for r in rows)
        assert len(set(rows[0]["operations"] + rows[1]["operations"])) == 2
        assert not ws.store.deeds_for("other-seat", original)

        with patch.object(action_reading, "read", return_value=frozen(ws, keeper)):
            submit(ws, "new-offer", SOURCE)
        second_submission = ws.line_ops[0].steps
        with patch.object(contract_dialogue, "prepare", return_value=None):
            submit(ws, "new-pick", choices(ws)[0])
        a, b = game.reopen(False).store.deeds_for(who, second_submission)
        assert a["fate"] == "committed" and a["effect"] == "Wagered", (a, b)
        assert b["fate"] == "unperformed" and b["reason"] == "stale" and "resolved_kind" not in b, b
        assert len(a["operations"]) == len(b["operations"]) == 1 and a["operations"] != b["operations"]


def physical_history():
    reader = ColdReader("warrior", 112)
    reader.reads = []
    with simlib.install(reader), closing(
            simlib.campaign("contract_pickup_history", seed=112, location="trading_square", minutes=150)) as game:
        ws = game.scene
        ws.opening()
        item, = [r for r in contract_physical.public_subjects(ws, ws.acting).values() if r["kind"] == "item"]
        text = f"I take {item['label']}."
        submit(ws, "pickup", text)
        original = ws.line_ops[0].steps
        submit(ws, "confirm", choices(ws)[0])
        entry, = game.reopen(False).store.deeds_for(ws.acting, original)
        assert (entry["kind"], entry["resolved_kind"], entry["source"], entry["fate"]) == ("take", "take", text, "committed"), entry
        assert entry["intent"]["roles"] == {"item":item["id"]}
        reading = SimpleNamespace(plans=(), legacy=(), goal=None, recovery=None, proposed=())
        with patch.object(action_reading, "read", return_value=reading):
            ws = game.scene
            submit(ws, "unknown", "I consider the impossible.")
        held, = ws.store.deeds_for(ws.acting, ws.line_ops[0].steps)
        assert held["kind"] == "unresolved" and held["fate"] == "unperformed" and held["reason"] == "hold", held


if __name__ == "__main__":
    with patch.object(config, "ACTION_CONTRACT_PILOT", True):
        simlib.quiet_console()
        console.put("status_block", lambda *args, **kwargs: None)
        program_history()
        physical_history()
        print("PASS original authority, per-occurrence receipts and an interrupted selection survive reopening")
