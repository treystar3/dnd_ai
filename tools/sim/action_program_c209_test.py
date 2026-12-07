"""(c209) An admitted multi-action input keeps each native result across interruption and reopen."""
import re
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import config
import simlib
from core.interrupts import Interrupt
from engine import checks
from engine.action_contracts import BoundGoal
from llm import action_reading
from ui import console
from ui.gui.handoff import AcceptedInput

SOURCE = 'I play dice with the innkeeper for 7 copper. Then I tell the innkeeper "Well played."'
PICK = re.compile(r"Choose [1-9]\d* from list [1-9]\d*")


def choices(ws):
    q = ws.store.load_question(ws.acting) or {}
    return PICK.findall(q.get("question", ""))


def submit(ws, rid, text):
    assert ws.store.input_outcomes.reserve(ws.acting, rid, text) == "accepted"
    ws.play(AcceptedInput(text, rid, text))
    assert not ws.last_crash, ws.last_failure
    return ws.store.input_outcomes.get(ws.acting, rid)


def frozen(ws, keeper):
    first, second = SOURCE.split(" Then ")
    wager = BoundGoal("Wagered", ws.acting, keeper.id, first, stake=7, stake_words="7 copper", target_words="the innkeeper")
    speech = BoundGoal("Said", ws.acting, keeper.id, second, words="Well played.", target_words="the innkeeper")
    rows = [dict(id=i, source=g.source, actor=ws.acting, method=g.method, activity="", goal=g.record(), roles={"target":keeper.id},
                 scope="now", grouping="ordered", audience="ordinary", guard={}, problem="", ranges=[], incarnations={},
                 relation="", setting="", delegated=[], desired_effect="") for i,g in enumerate((wager,speech))]
    return SimpleNamespace(plans=(tuple(rows),), goal=None, recovery=None, legacy=(), proposed=(), problem="")


def multi_step():
    with closing(simlib.campaign("action_program_c209", seed=88, location="tilted_plough", minutes=120)) as game:
        ws = game.scene
        ws.opening()
        keeper = next(n for n in ws.present if n.role == "innkeeper")
        coins, before = ws.player_of(ws.acting).character.coins, ws.minutes
        with patch.object(action_reading, "read", return_value=frozen(ws, keeper)) as read, patch.object(checks, "roll", return_value=("failure", 98)) as roll:
            submit(ws, "original", SOURCE)
            controls = choices(ws)
            assert len(controls) == 1, "the compound reading disappeared before native terms could be offered"
            assert ws.minutes == before and not roll.called
            game.crash_after_commit("action:gamble")
            try:
                submit(ws, "selection", controls[0])
            except Interrupt:
                pass
            else:
                raise AssertionError("expected interruption after native wager")
            ws = game.reopen()
            assert ws.player_of(ws.acting).character.coins == coins - 7 and roll.call_count == 1
            resume, = choices(ws)
            assert resume != controls[0]
            submit(ws, "old-control", controls[0])
            assert choices(ws) == [resume]
            submit(ws, "finish", resume)
            assert read.call_count == 1 and roll.call_count == 1 and not choices(ws)
            from storage import action_programs
            results = action_programs.steps(ws.store, ws.acting, "original")
            assert [r["effect"] for r in results] == ["Wagered","Said"], results
            assert results[1]["evidence"]["words"] == "Well played."
            assert ws.player_of(ws.acting).character.coins == coins - 7
            assert not choices(game.reopen())


def discovery_enrollment():
    with patch.object(config, "ACTION_CONTRACT_DISCOVERY", False):
        with closing(simlib.campaign("exact_offers_c209", seed=31, location="tilted_plough", minutes=120)) as game:
            assert game.scene.store.contract_pilot and not game.scene.store.contract_discovery
            with patch.object(config, "ACTION_CONTRACT_DISCOVERY", True):
                assert not game.reopen().store.contract_discovery


def dependent_authority():
    from scenes import contract_program
    plan = dict(scope="now", grouping="ordered")
    prior = [{"ordinal": 0, "status": "stale", "occurrence": plan},
             {"ordinal": 1, "status": "committed", "occurrence": dict(plan, grouping="independent")}]
    assert not contract_program._guard(None, plan, prior)
    assert contract_program._guard(None, dict(plan, grouping="independent"), prior)
    assert not contract_program._guard(None, dict(plan, grouping="independent", needs=0), prior)
    substitute = dict(prior[0], status="committed", evidence={"source_status": "unresolved"})
    assert not contract_program._guard(None, dict(plan, needs=0), [substitute])
    guard = dict(id=2, grouping="ordered", guard={"previous": 0}, needs=0,
                 ranges=[{"role": "guard", "text": "if I see"}, {"role": "guard_item", "text": "the ring"},
                         {"role": "guard_relation", "text": "on the ground"}])
    label = contract_program._step_label(dict(occurrence=guard, label="Speak to the baker"))
    assert "if I see the ring on the ground" in label and "requires completion of act 1" in label


def corrupt_history_rolls_back():
    from storage import action_programs
    with closing(simlib.campaign("wrong_step_c209", seed=88, location="tilted_plough", minutes=120)) as game:
        ws = game.scene
        ws.opening()
        keeper = next(n for n in ws.present if n.role == "innkeeper")
        with patch.object(action_reading, "read", return_value=frozen(ws, keeper)):
            submit(ws, "first", SOURCE)
        selected, = choices(ws)
        normal = action_programs.record
        before = ws.player_of(ws.acting).character.coins

        def stray(store, op, plan, ordinal, receipt):
            normal(store, op, plan, ordinal, receipt)
            store.execute("INSERT INTO action_steps VALUES (?,?,?,?,?,?)", ("another-seat", plan, 0, 1, "stray", "{}"))

        with patch.object(action_programs, "record", side_effect=stray), patch.object(checks, "roll", return_value=("failure", 98)):
            assert ws.store.input_outcomes.reserve(ws.acting, "pick", selected) == "accepted"
            ws.play(AcceptedInput(selected, "pick", selected))
        assert ws.last_crash and "authorized occurrence" in ws.last_failure, ws.last_failure
        ws = game.reopen()
        assert ws.player_of(ws.acting).character.coins == before and choices(ws) == [selected]
        assert not action_programs.steps(ws.store, "another-seat", "first")
        assert not action_programs.steps(ws.store, ws.acting, "first")


if __name__ == "__main__":
    with simlib.install(simlib.Stub("warrior", 88)), patch.object(config, "ACTION_CONTRACT_PILOT", True):
        simlib.quiet_console()
        console.put("status_block", lambda *args, **kwargs: None)
        multi_step()
        discovery_enrollment()
        dependent_authority()
        corrupt_history_rolls_back()
        print("PASS durable compound action, interrupted prefix, authorized resume and single native settlement")
