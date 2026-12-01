"""(c199) The support reader must respect a chosen instrument and leave other actions to their owner."""
from contextlib import closing
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib

stub = simlib.Stub("warrior", 223)
simlib.install(stub)
shown = simlib.quiet_console()

from engine import inventory, shared_support
from llm import support_reader
from ui.gui.handoff import AcceptedInput


def clause(words, stance, method, *, target="", site="", means="", good="", intent, limitations=()):
    return dict(words=words, stance=stance, method=method, target=target, means=means,
                agent="self" if stance == "attempt" else "unknown", actor_words="I" if stance == "attempt" else "",
                site=site, good=good, intent=intent, limitations=list(limitations))


def submit(key, words, clauses, proposal, ordinary, *, planks=0):
    def answer(task, system, user, schema, **settings):
        assert json.loads(user)["source"] == words
        if clauses is None:
            raise support_reader.LLMError("unavailable declaration reader")
        if schema is support_reader.Declaration:
            row = {"clauses": clauses}
        else:
            row = {"proposals": [proposal]}
        return schema.model_validate(row, context=settings["validation_context"])

    with patch.object(config, "SHARED_CONSEQUENCES", True), patch.object(config, "SUPPORT_READING", "compare"), \
            closing(simlib.campaign("support_authority_" + key, location="parth", seed=223)) as game:
        ws = game.scene
        ws.open_world()
        ws.enter(shared_support.RULES["site"]["near"])
        me = ws.player_of(ws.acting)
        if planks:
            me.character.inventory.append(inventory.make_good("sawn_planks", planks))
        ws.store.save_player(me)
        before = ws.minutes
        shown.clear()
        with patch.object(support_reader, "generate", side_effect=answer), patch.object(stub, "plan", [ordinary]), \
                patch("engine.checks.roll", return_value=("success", 1)):
            assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
            ws.play(AcceptedInput(words, key, words))
        assert not ws.last_crash, ws.last_crash
        receipt = ws.store.input_outcomes.get(ws.acting, key)
        work = [r for op in receipt["operations"] for r in op["result_facts"].get("shared_support", [])]
        page = list(shown)
        reopened = game.reopen(opening=False)
        return reopened.minutes - before, work, page


def run():
    site = shared_support.RULES["site"]["name"]
    words = "I gauge the crossing with the surveyor's dynamometer."
    tool = "the surveyor's dynamometer"
    attempted = clause(words, "attempt", "gauge", target="crossing", site=site, means=tool,
                       intent="measure how much weight it can bear using the surveyor's instrument")
    observe = dict(mode="observe", mechanism="test_capacity", evidence=[0], target="crossing", means=tool,
                   site=site, good="", goal="current_capacity", limitations=[])
    inspection = submit("instrument", words, [attempted], observe, dict(kind="other", summary=words))

    report, act = "The crossing is behind me.", "I wait ten minutes."
    words = report + " " + act
    clauses = [clause(report, "report", "", target="crossing", site=site, intent="report my position"),
               clause(act, "attempt", "wait", intent="let ten minutes pass")]
    other = dict(mode="unrelated", mechanism="other", evidence=[0, 1], target="", means="", site="",
                 good="", goal="other", limitations=[])
    waiting = submit("landmark", words, clauses, other, dict(kind="wait", wait_minutes=10, summary=act))
    words = "I wait ten minutes beside the crossing."
    outage_wait = submit("outage", words, None, None, dict(kind="wait", wait_minutes=10, summary=words))

    deed = "I prop the crossing with my sawn planks"
    guard = "if I can keep more than two sawn planks"
    words = f"{deed} {guard}."
    clauses = [clause(deed, "attempt", "prop", target="crossing", site=site, means="sawn planks", good="sawn_planks",
                      intent="prop up the crossing"),
               clause(guard + ".", "condition", "keep", means="sawn planks", good="sawn_planks",
                      intent="I must have more than two left", limitations=[guard])]
    reinforcement = dict(mode="reinforce", mechanism="structural_brace", evidence=[0, 1], target="crossing",
                         means="sawn planks", site=site, good="sawn_planks", goal="improve", limitations=[guard],
                         terms=[dict(words=guard, kind="retain_units", amount=2, good="sawn_planks")])
    reserve = submit("strict", words, clauses, reinforcement, dict(kind="other", summary=words), planks=3)

    failures = []
    minutes, work, page = inspection
    if minutes or any(row["status"] == "achieved" or row["capacity_after"] for row in work):
        failures.append(("an unavailable instrument produced a paid observation", inspection))
    if any("cannot support a traveler" in line for _, line in page):
        failures.append(("the instrument disclosed the support's unobserved limit", page))
    if waiting[0] != 10 or waiting[1]:
        failures.append(("a background report reassigned the independent wait to a physical support", waiting))
    if outage_wait[0] != 10 or outage_wait[1]:
        failures.append(("an unavailable support reader swallowed an unrelated wait", outage_wait))
    if reserve[0] or any(row["quantity_spent"] for row in reserve[1]):
        failures.append(("a strict reserve of more than two units was spent down to two", reserve))
    assert not failures, failures


if __name__ == "__main__":
    run()
    print("PASS chosen instrument, strict reserve, and unrelated waits with and without a support reading")
