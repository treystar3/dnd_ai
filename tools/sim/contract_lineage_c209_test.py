"""Causal refresh honors the player's own earlier writes and holds after an intervening writer (c209)."""
from contextlib import closing
from unittest.mock import patch

from action_program_c209_test import choices, submit
from contract_physical_c209_test import perform, seat
import config
import simlib
from core.interrupts import Interrupt
from llm import action_reading
from scenes import contract_physical
from storage import action_programs
from ui import console


def run(intervening):
    with closing(simlib.campaign("closure_sequence_" + str(intervening), seed=112, location="tilted_plough")) as game:
        ws = game.scene
        ws.opening()
        ws.enter("tilted_plough")
        door = next(row for row in contract_physical.public_subjects(ws, ws.acting).values() if "MoveClosure" in row["methods"])
        name = door["label"]
        words = f"I open {name}, then I close {name}."
        def clause(verb, setting, prefix):
            row = dict(method="MoveClosure", activity="", scope="now", audience="ordinary", grouping="ordered", parts=[])
            if prefix:
                row["parts"].append(dict(role="order", text=prefix))
            row["parts"] += [dict(role="actor", text="I"), dict(role="method", text=verb, value=setting),
                             dict(role="support", text=name, value="site1")]
            return row
        raw = {"alternatives":[{"occurrences":[clause("open","open",""), clause("close","closed","then")]}]}
        reply = action_reading.ContractReading.model_validate(raw)
        with patch.object(action_reading, "generate", return_value=reply):
            submit(ws, "declare", words)
        select, = choices(ws)
        if intervening:
            game.crash_after_commit("action:moveclosure")
            try:
                submit(ws, "initial_select", select)
            except Interrupt:
                pass
            else:
                raise AssertionError("missing interruption after the first closure transition")
            ws = game.reopen()
            other = seat(game, "visitor")
            for setting in ("closed", "open"):
                terms = contract_physical.prepare(other, "visitor", "MoveClosure", site=door["id"], setting=setting)
                assert perform(other, terms)["status"] == "committed"
            select, = choices(ws)
        submit(ws, "finish", select)
        records = action_programs.steps(ws.store, ws.acting, "declare")
        expected = ["committed", "stale" if intervening else "committed"]
        assert [r["status"] for r in records] == expected, [(r["status"], r["evidence"].get("text")) for r in records]
        actual = ws.store.load_entity(door["id"]).data["operable"]["position"]
        assert actual == ("open" if intervening else "closed")


if __name__ == "__main__":
    with simlib.install(simlib.Stub("warrior", 112)), patch.object(config, "ACTION_CONTRACT_PILOT", True):
        simlib.quiet_console()
        console.put("status_block", lambda *args, **kwargs: None)
        run(False)
        run(True)
        print("PASS causal terms across ordered acts, durable prefix and intervening writes")
