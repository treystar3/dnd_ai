"""A scoped ruling can offer one native change to the named object; selection rechecks its state (c209)."""
import json
import re
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import config
import simlib
from engine import act, actor, objects
from llm.contracts import ActChange, ActRuling, ActStakes
from storage import material_writes
from ui import console
from ui.gui.handoff import AcceptedInput


def result(effect="broken", **changes):
    fields = dict(sense="yes", needs=[], requires=[], stakes=ActStakes(), place_effect=None, fail="",
                  uses=["o1"], answer="It resists.", changes=[ActChange(target="o1", becomes=effect, because="skill")])
    return ActRuling.model_validate({**fields, **changes}, context=dict(most=2, fails=list(act.A["fails"])))


def run():
    from scenes import contract_ruling
    with patch.object(config, "ACTION_CONTRACT_PILOT", True), simlib.install(simlib.Stub("warrior", 112)), closing(
            simlib.campaign("scoped_ruling_c209", seed=112, location="tilted_plough")) as game:
        simlib.quiet_console()
        ws = game.scene
        ws.enter("tilted_plough")
        item = objects.make(ws.store, "tilted_plough", "reed tube", "A length of hollow reed.")
        sibling = objects.make(ws.store, "tilted_plough", "reed tube", "A second length of reed.")
        source = "I try to crush the reed tube."
        occ = dict(method="Unknown", activity="alter_item", actor=ws.acting, ruling_eligible=True, scope="attempt", needs=None,
                   roles={"item":item.ref}, incarnations={"item":item.data["incarnation"]}, audience="ordinary",
                   source=source, problem="", delegated=[], desired_effect="", guard={}, grouping="ordered")
        with patch.object(act, "ask", return_value=result()) as ask:
            with ws.store.character_rows(ws.acting), actor.bind(ws.actor):
                status, options = contract_ruling.candidates(ws, occ)
                assert status == "ready" and len(options) == 1 and ask.call_count == 1
                _, who, targets, _, submitted = ask.call_args.args
                assert who == ws.acting and targets.codes() == ["o1"] and targets.rows[0].ref == item.ref and submitted == source
                assert ask.call_args.kwargs == {"scoped": True}
                assert "THE LAST PASSAGE:" not in act.request(ws, who, targets, source, source, scoped=True)
                assert "THE LAST PASSAGE:" in act.request(ws, who, targets, source, source)
                terms, = options
                assert terms["label"] and terms["method"] == "Ruling" and terms["becomes"] == "broken"
                for forbidden in ({"ruling_eligible":False}, {"method":"Place"}, {"scope":"future"},
                                  {"desired_effect":"Anything"}, {"actor":"elsewhere"}, {"guard":{"previous":0}}):
                    assert not contract_ruling.candidates(ws, {**occ, **forbidden})[1]
                assert ask.call_count == 1
                _, alternatives = contract_ruling.candidates(ws, {**occ, "source":"I try to concertina the reed tube."})
                alternate, = alternatives
                assert alternate["source_status"] == "unresolved" and "Available instead" in alternate["label"]
                with patch.object(act, "validate", return_value=act.Checked(False, result(), why="blocked")):
                    assert not contract_ruling.candidates(ws, occ)[1]
                assert not contract_ruling.candidates(ws, {**occ, "purpose":"so it carries a tune"})[1]
                for rejected in (result("destroyed"), result(stakes=ActStakes(check="climb")), result(requires=["fire"]),
                                 result(changes=[ActChange(target="o2", becomes="broken")]), result(sense="no")):
                    ask.return_value = rejected
                    assert not contract_ruling.candidates(ws, occ)[1]
                before = ask.call_count
                with material_writes.observe(ws.store, True):
                    pass
                def perform(terms, inject=False):
                    with ws.operation("test", "scoped ruling") as op:
                        with material_writes.observe(ws.store, True) as writes:
                            answer = contract_ruling.apply(ws, terms, occurrence=2)
                            if inject:
                                alien = ws.store.load_entity(sibling.ref)
                                alien.data["wrong"] = True
                                ws.store.save_entity(alien)
                            contract_ruling.verify_writes(ws, terms, answer, writes)
                    return op.state, {**answer, "failure":op.failure}
                assert perform(alternate)[1]["status"] == "stale"
                with patch.object(act, "validate", return_value=act.Checked(False, result(), why="blocked")):
                    assert perform(terms)[1]["status"] == "stale"
                rolled, _ = perform(terms, inject=True)
                assert rolled == "rolled_back" and ws.store.load_entity(item.ref).state == "here"
                assert "wrong" not in ws.store.load_entity(sibling.ref).data
                committed, answer = perform(terms)
                assert committed == "committed" and answer["status"] == "committed" and ask.call_count == before, (committed, answer)
                fact, = answer["facts"]
                assert fact["item"] == item.ref and fact["item_incarnation"] == item.data["incarnation"]
                assert ws.store.load_entity(item.ref).state == "broken" and ws.store.load_entity(sibling.ref).state == "here"
                assert perform(terms)[1]["status"] == "stale" and ask.call_count == before
        assert game.reopen().store.load_entity(item.ref).state == "broken"


def ordinary_input(alternative):
    from llm import action_reading
    from storage import action_programs
    from contract_reading_c209_test import occurrence
    with patch.object(config, "ACTION_CONTRACT_PILOT", True), simlib.install(simlib.Stub("warrior", 112)), closing(
            simlib.campaign(f"scoped_ruling_c209_play_{alternative}", seed=112, location="tilted_plough")) as game:
        simlib.quiet_console()
        ws = game.scene
        ws.enter("tilted_plough")
        tube = objects.make(ws.store, "tilted_plough", "reed tube", "A length of hollow reed.")
        minute = ws.minutes
        verb = "concertina" if alternative else "crush"
        raw = f"I try to {verb} the reed tube."
        def proposal(task, system, payload, schema, **options):
            view = json.loads(payload)
            alias = next(k for k,v in view["subjects"].items() if "reed tube" in v["label"])
            assert tube.ref not in payload and task == "interpret_action" and options["outside"]
            row = occurrence(raw, [("actor","I"),("attempt","try to"),("method",verb),
                                   ("item","the reed tube",alias)], method="Unknown", activity="alter_item", scope="attempt")
            return schema.model_validate({"alternatives":[{"occurrences":[row]}]})
        def submit(rid, text):
            assert ws.store.input_outcomes.reserve(ws.acting, rid, text) == "accepted"
            ws.play(AcceptedInput(text, rid, text))
            assert not ws.last_crash, ws.last_failure
        with patch.object(action_reading, "generate", side_effect=proposal) as read, patch.object(act, "ask", return_value=result()) as ask:
            submit("new-method", raw)
            q = ws.store.load_question(ws.acting)
            assert q and "Break" in q["question"] and "5 minutes" in q["question"], q
            assert ("Available instead" in q["question"]) == alternative
            pick, = re.findall(r"Choose [1-9]\d* from list [1-9]\d*", q["question"])
            assert ws.minutes == minute and ws.store.load_entity(tube.ref).state == "here"
            submit("selected", pick)
            assert read.call_count == ask.call_count == 1
            asserted, = action_programs.steps(ws.store, ws.acting, "new-method")
            assert asserted["status"] == "committed" and ws.minutes == minute + act.A["success_minutes"], asserted
            assert asserted["evidence"]["facts"][0]["item"] == tube.ref
            assert asserted["evidence"]["selected_alternative"] == alternative
            assert (asserted["evidence"]["source_status"] == "unresolved") == alternative
            from ui.gui.projection import public_receipts
            receipt = ws.store.input_outcomes.get(ws.acting, "selected")
            page, = public_receipts([receipt], ws.acting)
            own = next(op["result_facts"]["action_contract"] for op in page["operations"]
                       if "action_contract" in op.get("result_facts", {}))
            assert own["evidence"]["selected_alternative"] == alternative and own["clause"] == raw
            assert tube.ref not in json.dumps(own) and not public_receipts([receipt], "other-seat")
            assert game.reopen().store.load_entity(tube.ref).state == "broken"


def repeated_input(refused):
    from llm import action_reading
    from scenes import contract_ruling
    from contract_reading_c209_test import occurrence
    with patch.object(config, "ACTION_CONTRACT_PILOT", True), simlib.install(simlib.Stub("warrior", 113)), closing(
            simlib.campaign(f"scoped_ruling_c209_repeat_{refused}", seed=113, location="tilted_plough")) as game:
        simlib.quiet_console()
        ws = game.scene
        ws.opening()
        tube = objects.make(ws.store, "tilted_plough", "chalk tube", "The rim is narrow.")
        source = "I try to crush the chalk tube."
        def propose(task, system, message, schema, **options):
            view = json.loads(message)
            alias = next(k for k, v in view["subjects"].items() if "chalk tube" in v["label"])
            row = occurrence(source, [("actor","I"),("attempt","try to"),("method","crush"),
                                      ("item","the chalk tube",alias)], method="Unknown",activity="alter_item",scope="attempt")
            return schema.model_validate({"alternatives":[{"occurrences":[row]}]})
        def submit(key, text):
            assert ws.store.input_outcomes.reserve(ws.acting, key, text) == "accepted"
            ws.play(AcceptedInput(text, key, text))
            assert not ws.last_crash, ws.last_failure
        with patch.object(action_reading, "generate", side_effect=propose), patch.object(act, "ask", return_value=result(sense="no" if refused else "yes")) as ask:
            submit("first", source)
            assert ask.call_count == 1 and ws.store.load_act_rulings().get(ws.acting), "the first ruling was not kept"
            if not refused:
                assert ws.store.load_question(ws.acting)
                submit("declined", "No")
            else:
                assert not ws.store.load_question(ws.acting)
            ws = game.reopen()
            ws.recent_narration = ["A different onlooker tells a story."]
            submit("repeat", source)
            assert ask.call_count == 1, "an unchanged declined or denied act rerolled on reopen"
            assert bool(ws.store.load_question(ws.acting)) != refused
            entity = ws.store.load_entity(tube.ref)
            entity.data["what"] = "The rim has been reinforced."
            ws.store.save_entity(entity)
            submit("different-condition", source)
            assert ask.call_count == 2, "an object with different material terms inherited the prior ruling"
            unchanged = ws.store.load_act_rulings()
            with ws.store.character_rows(ws.acting), actor.bind(ws.actor):
                occ = dict(method="Unknown", activity="alter_item", actor=ws.acting, ruling_eligible=True, scope="attempt",
                           roles={"item":tube.ref}, incarnations={"item":tube.data["incarnation"]}, audience="ordinary", source=source)
                with ws.store.transaction():
                    objects.change(ws.store, entity, "destroyed", ws.minutes)
                    entity = objects.make(ws.store, "tilted_plough", "chalk tube", "The rim has been reinforced.")
                assert entity.ref == tube.ref and entity.data["incarnation"] != tube.data["incarnation"]
                occ["incarnations"]["item"] = entity.data["incarnation"]
                pending = []
                contract_ruling.candidates(ws, occ, remember=pending)
                assert ask.call_count == 3 and len(pending) == 1 and ws.store.load_act_rulings() == unchanged
                entity.data["what"] = "Another change before the offer is recorded."
                ws.store.save_entity(entity)
                with ws.operation("test", "changed before publication"):
                    contract_ruling.keep(ws, pending[0])
                assert ws.store.load_act_rulings() == unchanged
                ask.return_value = None
                pending = []
                assert not contract_ruling.candidates(ws, occ, remember=pending)[1] and not pending


if __name__ == "__main__":
    run()
    ordinary_input(False)
    ordinary_input(True)
    repeated_input(False)
    repeated_input(True)
    print("PASS scoped native ruling, material terms, stale selection, rollback and separate same-looking object")
