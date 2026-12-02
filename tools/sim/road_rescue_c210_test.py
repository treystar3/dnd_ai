"""Run the controlled beam rescue from the same pre-event save through both arms (c210)."""
import argparse
from collections import Counter
from contextlib import closing, contextmanager
from copy import deepcopy
import hashlib
from itertools import takewhile
import json
import os
from pathlib import Path
import random
import re
import shutil
import sqlite3
import sys
from time import perf_counter
from unittest.mock import patch

sys.path.insert(0, ".")
os.environ["MERAVIA_NO_SERVER"] = "1"
SWITCHES = """ACTION_CONTRACT_PILOT ACTION_CONTRACT_DISCOVERY PHYSICAL_PLACEMENT SHARED_CONSEQUENCES
SPOKEN_COMMITMENTS LOCAL_JOURNEY_AUTHORITY SCOPED_JOURNEYS SPOKEN_DESTINATIONS PACK_OBSERVATION
RESOLVED_JOURNEY_SEQUENCE PERCEPTION_SUBJECT_AUTHORITY LODGING_AGREEMENTS IMPROVISED_EFFECT_CHOICES
REGISTERED_OPENING OWNED_ACT_AUTHORITY OWNED_ACT_SEMANTIC SELLER_PRODUCT_FACTS CHECKOUT_CHOICE_SHADOW
INVESTIGATION_EVIDENCE OBSERVATION_PAGE_TRIAL DEED_FIRST_TRIAL PREPARED_OFFER_TRIAL COMPOUND_ROUTING""".split()
for switch in SWITCHES:
    os.environ["DND_" + switch] = "0"
for switch in ("DECLARATION_READING", "SUPPORT_READING"):
    os.environ.pop("DND_" + switch, None)
import config
import simlib
from engine import actor, checks, roads
from core import yamlio
from llm import backend
from storage.campaign import DB_NAME
from tools.nightrun import hire_party
from ui import console
from ui.gui.handoff import AcceptedInput


NEED = "A fallen beam pins the traveler."
METHOD = "I wedge my shoulder beneath the timber and heave until the traveler can crawl clear."
FRESH = "I push against the underside of the fallen beam until the traveler can slide free."
LOOK = "I look around."
TITLE = "A broken wagon"
SEED = 30
SOURCE = "road_rescue_c210_source"
ROWS = []
STARTS = {}


class RescueModel(simlib.Stub):
    case = None                      # (c210) a named case (the live tool's) in place of the beam; None is the beam

    def __init__(self):
        super().__init__("warrior", SEED)
        self.exchanges = []
        self.condition = ""
        self.companion = lambda request: dict(speech="That was a kindness.", gesture="", remember="", impression="")

    def chat(self, **kwargs):
        response = super().chat(**kwargs)
        title = kwargs["format"].get("title")
        messages = deepcopy(kwargs["messages"])
        self.exchanges.append(dict(task=backend.current_task(), schema=title,
                                   second_read="repeat_clause" in kwargs["format"].get("properties", {}),
                                   prompt_chars=sum(len(m["content"]) for m in messages),
                                   messages=messages, answer=response.message.content))
        return response

    def a_Narration(self, request, args):
        looked = "The player looks closely" in request
        seen, people = section(request, "VISIBLE"), section(request, "PEOPLE HERE")
        pending = "Right now: " + roads.R["aid_doing"].partition("{need}")[0] in people
        # A pending need is briefed alike in both arms; the stub knows its arm by the condition it was given at the stop.
        if pending and not self.condition:
            if "The fallen beam is cleared now." in request and not looked:
                return {"text": "You clear the timber. The merchant's request for help still stands."}
            return {"text": "The merchant is still asking for help." if looked else "The request for help stands."}
        if re.search(r"^  - The road recorded help for .+\. ", seen, re.M):
            return {"text": "The merchant has received help."}
        if re.search(r"^  - .+ has been helped\. The earlier need is resolved\. ", seen, re.M):
            return {"text": "The timber no longer holds the traveler." if looked else "The traveler is free of the beam."}
        if pending:
            return {"text": "The beam still holds the traveler down." if looked else "The timber still pins the traveler."}
        return super().a_Narration(request, args)

    def a_AuditMeaning(self, request, args):
        return {"meaning": self.audit_words}

    def a_AuditVerdict(self, request, args):
        # The scripted auditor accepts the reading; a bad binding must still fail at the rule.
        return {"matches": True}

    def a_RoadEvent(self, request, args):
        reply = super().a_RoadEvent(request, args)
        case = self.case
        need = case["need"] if case else NEED
        reply.update(title=case["title"] if case else TITLE,
                     scene=case["scenery"] if case else "A fallen beam pins a traveler beside a broken wagon.",
                     detail=need, aid_condition=need, effects=[], news="")
        if case:
            reply["meets_role"] = case["role"]
        return reply

    def a_ReliefCheck(self, request, args):
        # The relief check says yes, quoting the player's whole line; an unscripted stub would answer no.
        return {"quote": request.rpartition("Player typed: ")[2], "relieves": "yes"}

    def a_ActRuling(self, request, args):
        result = dict(sense="cost", stakes=dict(check="strength", hard="fair"), fail="time_lost",
                      works="The traveler walks free.", changes=[])
        if self.condition and self.condition in request:
            result["remove_condition"] = self.condition
        elif match := re.search(r"^\s*(f\d+) .*fallen beam", request, re.M | re.I):
            result["changes"] = [dict(target=match[1], becomes="state", state="cleared", because="force")]
        else:
            result["needs"] = [dict(kind="feature", name="fallen beam", what="The fallen wagon timber.",
                                    where="beside the traveler")]
        return result


def section(request, head):
    """The indented lines under a header of the narrator's brief (VISIBLE, PEOPLE HERE)."""
    lines = request.partition("\n" + head)[2].splitlines()[1:]
    return "\n".join(takewhile(lambda line: line.startswith("  "), lines))


def capture_page():
    page = []
    for kind in ("say", "narrate", "note", "ledger"):
        def show(*args, _kind=kind, **kwargs):
            speaker = kwargs.get("speaker", args[1] if len(args) > 1 else "")
            page.append(dict(kind=_kind, text=str(args[0]) if args else "", speaker=speaker))
        console.put(kind, show)
    console.put("dialogue", lambda before, speaker, speech, after: page.append(dict(kind="dialogue", text=speech, speaker=speaker, before=before, after=after)))
    console.put("panel", lambda *args, **kwargs: False)
    return page


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_of(case):
    return SOURCE + ("_" + case["id"] if case else "")


def prepare(case=None):
    """The save before the stop. A case starts at its road's first end, at its own minute, with nobody hired."""
    from world.loader import load_world
    where = load_world().roads[case["road"]].from_ if case else "parth"
    minutes = dict(minutes=case["start_minute"]) if case else {}
    with simlib.install(RescueModel()), closing(simlib.campaign(source_of(case), location=where, seed=SEED, **minutes)) as game:
        capture_page()
        ws = game.scene
        ws.enter(where)
        if not case:
            hire_party(ws, 1)
            crew, = ws.store.load_player(ws.acting).party
            assert crew["permanent"] and crew["temper"][0] == "gentle"
    return digest(simlib.saves_path(source_of(case), DB_NAME))


@contextmanager
def gender_set(case):
    """(c210) The stranger's gender as the case says, through the game's own naming (a name is built for that gender); same in both arms."""
    wanted = (case or {}).get("gender")
    if not wanted:
        yield
        return
    from npc import names
    real = names.pick

    def pick(people, taken, rng):
        for _ in range(200):
            name, gender = real(people, taken, rng)
            if gender == wanted:
                return name, gender
        raise AssertionError("no name of that gender: " + wanted)
    with patch.object(names, "pick", pick):
        yield


def state(game):
    ws = game.scene
    p = ws.store.load_player(ws.acting)
    from engine import inventory
    with closing(sqlite3.connect(game.store.root / DB_NAME)) as db:
        entities = list(db.execute("SELECT ref, kind, state FROM entities ORDER BY ref"))
        features = [json.loads(r[0]) for r in db.execute("SELECT json FROM entities WHERE kind='feature' ORDER BY ref")]
    return dict(actor=ws.acting, place=p.location, minute=ws.minutes, coins=p.character.coins, aid=deepcopy(p.road["aid"]),
                reputation=deepcopy(p.reputation), npc=ws.store.load_npc(p.road["aid"]["who"]).model_dump(mode="json"),
                ground=[inventory.label(i) for i in ws.ground_here()], entities=entities, features=features,
                rulings=ws.store.load_act_rulings().get(ws.acting, []),
                party=[dict(id=m["id"], name=m["name"], bond=m["bond"], seen=m.get("quirks", {}).get("deeds_seen", {}),
                            said=m.get("said", []), memories=m.get("memories", [])) for m in p.party])


@contextmanager
def open_stop(arm, name, case=None):
    slug = "road_rescue_c210_" + (case["id"] + "_" if case else "") + ("conditions_" if arm else "native_") + name
    src = simlib.saves_path(source_of(case), DB_NAME)
    dest = simlib.saves_path(slug, DB_NAME)
    dest.parent.mkdir(exist_ok=True)
    shutil.copyfile(src, dest)
    assert digest(src) == digest(dest)
    stub = RescueModel()
    stub.case = case
    # Reset stand-in counters so sibling arms see the same controlled fiction at generation.
    with (patch.object(simlib, "NAME_COUNTER", [0]), patch.object(simlib, "NARR_COUNTER", [0]),
          patch.object(simlib, "MOMENT_COUNTER", [0]), simlib.install(stub),
          patch.dict(roads.R, kinds={"aid": 1}, hostile=0, condition_needs=arm),
          closing(simlib.campaign(slug, fresh=False)) as game):
        shown = capture_page()
        ws = game.scene
        route = ws.world.roads[case["road"]] if case else next(
            r for r in ws.world.roads.values() if ws.world.travel_minutes(r.from_, r.to) >= 180)
        ws.enter(route.from_)
        with actor.bind(ws.actor), gender_set(case), ws.operation("action:go", "I walk on.") as op:
            result = ws.road_event([route.from_, route.to], route.from_, route.to, ws.world.travel_minutes(route.from_, route.to),
                                   0.5, "I walk on.", [], walked=120)
        assert op.state == "committed" and result == "stopped", (op.state, ws.last_crash, shown)
        start = state(game)
        assert start["aid"]["need"] == (case["need"] if case else NEED) and ws.store.npc_exists(start["aid"]["who"])
        condition = start["aid"].get("condition")
        assert bool(condition) == arm, start
        if condition:
            assert condition["source"]["operation"] == op.id and condition["holder"] == start["aid"]["who"]
            assert condition["incarnation"] == start["place"] and condition["weight"] == "need"
        stub.condition = condition["id"] if condition else ""
        STARTS[slug] = dict(pre_event_sha256=digest(src), initial=start, calls=deepcopy(stub.exchanges), page=list(shown))
        yield game, stub, shown


def method_step(game):
    return dict(kind="other", target=state(game)["aid"]["who"], road_option="attempt_aid", road_method="unusual",
                summary=METHOD, method_source=METHOD)


def play(game, stub, shown, key, words, step, degree=None, *, allow_crash=False):
    ws = game.scene
    start = state(game)
    stub.audit_words = words
    stub.plan = [step]
    stub.exchanges.clear()
    shown.clear()
    reservation = ws.store.input_outcomes.reserve(ws.acting, key, words)
    assert reservation in {"accepted", "duplicate"}, reservation
    rolls = []
    real_roll = checks.roll

    def roll(odds, rng=None, c=None):
        if degree is not None:
            # Fixed dice isolate matching settlements and injected write faults; main play uses the scene's stream.
            rng = random.Random(2 if degree == "success" else 23)
        result, die = real_roll(odds, rng, c)
        rolls.append(dict(odds=odds, die=die, degree=result))
        return result, die
    began = perf_counter()
    with patch.object(checks, "roll", roll):
        ws.play(AcceptedInput(words, key, words))
    elapsed_ms = (perf_counter() - began) * 1000
    receipt = ws.store.input_outcomes.get(ws.acting, key)
    row = dict(key=key, input=words, submitted=step, reservation=reservation, calls=deepcopy(stub.exchanges),
               tasks=dict(Counter(x["task"] for x in stub.exchanges)), page=list(shown), before=start, after=state(game),
               fixed_die_control=degree, elapsed_ms=elapsed_ms, receipt=receipt, rolls=rolls, crash=str(ws.last_crash or ""))
    if not allow_crash:
        assert not ws.last_crash and receipt, (ws.last_crash, row["page"])
    return row


def run_case(arm, scenario):
    with open_stop(arm, scenario) as (game, stub, shown):
        step = method_step(game)
        words = METHOD
        degree = None
        if scenario == "wrong_target":
            step.update(target="nobody_here", road_method="plain")
        elif scenario == "wrong_source":
            step.update(method_source="I watch.", road_method="plain")
        elif scenario == "plain_effort":
            words = "I lift the timber."
            step.update(method_source=words, summary=words, road_method="plain")
            degree = "success"
        elif scenario == "selected_unusual":
            words = f"I help {state(game)['aid']['name']} with the beam."
            step.update(method_source=words, summary=words, road_method="unusual")
        elif scenario == "unclassified_method":
            step.pop("road_method")
        elif scenario in ("direct", "selected_direct", "unclassified_help"):
            name = state(game)["aid"]["name"]
            words = f"I help {name}."
            if scenario == "direct":
                step = dict(kind="other", target=step["target"], summary=words)
            else:
                step.update(method_source=words, summary=words, road_method="plain")
                if scenario == "unclassified_help":
                    step.pop("road_method")
                degree = "success"
        row = play(game, stub, shown, scenario, words, step, degree)
        trial = dict(conditions=arm, scenario=scenario, start=STARTS[game.name], turns=[row])
        ROWS.append(trial)
        if scenario in ("method", "fresh_method"):
            if scenario == "fresh_method":
                words = FRESH
                step = dict(step, method_source=FRESH, summary=FRESH)
            second = play(game, stub, shown, "try_again", words, step)
            trial["turns"].append(second)
        if scenario in ("method", "fresh_method", "direct"):
            shown.clear()
            stub.exchanges.clear()
            game.reopen(opening=True)
            trial["opening"] = dict(page=list(shown), calls=deepcopy(stub.exchanges))
            trial["reopened"] = state(game)
            last = trial["turns"][-1]
            assert trial["reopened"] == last["after"]
            repeat = play(game, stub, shown, last["key"], words, step, degree)
            assert repeat["reservation"] == "duplicate" and not repeat["calls"] and repeat["before"] == repeat["after"]
            look = play(game, stub, shown, "followup", LOOK, dict(kind="look", summary=LOOK))
            trial["turns"].extend((repeat, look))
        else:
            shown.clear()
            stub.exchanges.clear()
            game.reopen(opening=True)
            trial["opening"] = dict(page=list(shown), calls=deepcopy(stub.exchanges))
            trial["reopened"] = state(game)
            assert trial["reopened"] == row["after"]


def verify_profile():
    assert config.AUDIT_ENABLED
    assert not any(getattr(config, switch) for switch in SWITCHES)
    assert not config.DECLARATION_READING and not config.SUPPORT_READING
    off = {"inventory": ["bind_typed_trades", "bind_shop_clicks", "verify_purchase_authority"],
           "objects": ["marker_relations"], "routines": ["arrival_visits.enabled"],
           "reply": ["decide_then_speak", "note_when_due"], "memory": ["recall.attributed"],
           "combat": ["move_names_zone"], "prose": ["plain_text"]}
    for name, settings in off.items():
        rules = yamlio.safe_load(Path(f"data/rules/{name}.yaml").read_text(encoding="utf-8"))
        for path in settings:
            value = rules
            for field in path.split("."):
                value = value[field]
            assert not value, (name, path, value)


def messages(turn, task):
    return "\n".join(m["content"] for call in turn["calls"] if call["task"] == task
                     for m in call["messages"] if m["role"] == "user")


def verify_settlement(turn, conditions, *, narrated=True):
    before, after = turn["before"], turn["after"]
    aid = after["aid"]
    assert aid["helped"] and after["coins"] > before["coins"] and after["reputation"] != before["reputation"]
    witness, = after["party"]
    assert witness["bond"] > before["party"][0]["bond"] and witness["seen"]["road_help"] == 1
    assert any(m.get("key") == "deed:road_help" for m in witness["memories"])
    assert any(line["speaker"] == witness["name"] and line["text"] == "That was a kindness." for line in turn["page"])
    ops = [op for op in turn["receipt"]["operations"] if any(r.get("why") == "reward" for r in op["rows"])]
    op, = ops
    reward, = [r for r in op["rows"] if r.get("why") == "reward"]
    assert op["stood"] and reward["of"] == after["actor"] and reward["amount"] == after["coins"] - before["coins"]
    if conditions:
        assert aid["condition"]["removed"] == dict(kind="attempt", actor=after["actor"], operation=op["id"])
        if narrated:
            assert "The attempt relieved the need." in messages(turn, "narrate")
            assert any(line["text"] == "The traveler is free of the beam." for line in turn["page"])


def verify_runs():
    for native, conditions in zip(ROWS[::2], ROWS[1::2], strict=True):
        left, right = native["start"], conditions["start"]
        initial = deepcopy(right["initial"])
        initial["aid"].pop("condition")
        assert left["initial"] == initial and left["pre_event_sha256"] == right["pre_event_sha256"]
        def event_answer(setup):
            first, = [c for c in setup["calls"] if c["task"] == "road_event"]
            return first["answer"]
        assert event_answer(left) == event_answer(right)
        for run in (native, conditions):
            arm, case = run["conditions"], run["scenario"]
            first, *later = run["turns"]
            if arm and case in ("direct", "selected_direct", "plain_effort", "unclassified_help"):
                # (c210) The default check's outcome is told in one passage (step S3b).
                assert first["rolls"] and "act_ruling" not in first["tasks"] and first["tasks"].get("narrate") == 1, (
                    "Plain aid must use the need's own die with no ruling and one passage, its outcome", case, first["tasks"])
                # (c210) Plain help asks the relief check first, once (step S3); the stub answers yes.
                assert first["tasks"].get("relief_check") == 1, (case, first["tasks"])
                default = roads.R["aid_weights"]["need"]["default_overcome"]
                receipt, = [r for op in first["receipt"]["operations"] for r in op["rows"] if r.get("activity") == "need_check"]
                assert receipt["check"] == default["check"] and receipt["hard"] == default["hard_by_tier"][first["before"]["aid"]["tier"]]
                assert receipt["minutes"] == first["after"]["minute"] - first["before"]["minute"] == default["minutes"]
                assert receipt["removed"] == bool(first["after"]["aid"].get("helped")) and any(
                    receipt["degree"] == roll["degree"] for roll in first["rolls"])
                status = "Resolved the earlier need" if receipt["removed"] else "The need remains"
                # (c210) The ticker states the need's status once and never the die (step S3c, the owner's D5).
                current = f"{status}: “{NEED}”"
                assert [line["text"] for line in first["page"] if NEED in line["text"]] == [current], (case, first["page"])
                assert not any(checks.label(receipt["check"], "") in line["text"] for line in first["page"]), (case, first["page"])
            if case == "selected_unusual":
                assert first["tasks"].get("act_ruling", 0) == int(arm)
                assert not any(r.get("activity") == "need_check" for op in first["receipt"]["operations"] for r in op["rows"])
            reader = messages(first, "interpret_action")
            assert "attempt_aid" in reader and first["before"]["aid"]["who"] in reader and NEED in reader
            if case in ("wrong_target", "wrong_source") or (arm and case == "unclassified_method"):
                from engine import act
                assert not first["rolls"] and first["tasks"] == {"interpret_action": 1, "audit_meaning": 1, "audit_compare": 1}
                assert any(line["text"] == act.A["unsettled"] for line in first["page"])
                for field in ("aid", "coins", "reputation", "party", "minute", "entities", "place"):
                    assert first["before"][field] == first["after"][field], (case, field)
                assert any(not op["stood"] for op in first["receipt"]["operations"] if op["kind"] == "action:other")
            if case in ("method", "fresh_method"):
                assert first["tasks"]["act_ruling"] == 1 and first["rolls"][0]["degree"] == "failure"
                assert first["after"]["minute"] > first["before"]["minute"] and not first["after"]["aid"].get("helped")
                assert first["after"]["coins"] == first["before"]["coins"] and first["after"]["party"] == first["before"]["party"]
                second, replay, look = later
                if arm:
                    verify_settlement(second, True)
                else:
                    assert not second["after"]["aid"].get("helped") and not second["after"]["party"][0]["seen"]
                    if case == "fresh_method":
                        assert second["tasks"]["act_ruling"] == 1 and not second["rolls"]
                        for key in ("minute", "aid", "coins", "reputation", "party", "features", "rulings"):
                            assert second["before"][key] == second["after"][key], key
                        assert "The fallen beam is cleared now." not in messages(second, "narrate")
                        assert all("clear the timber" not in line["text"] for line in second["page"])
                assert "The traveler walks free." not in messages(first, "narrate")
            if case in ("selected_direct", "unclassified_help") or (case == "direct" and not arm) or (case == "plain_effort" and arm):
                verify_settlement(first, arm, narrated=False)
            if case == "unclassified_method" and not arm:
                assert first["tasks"].get("act_ruling") == 1
            if case == "direct" and arm:
                assert not first["after"]["aid"].get("helped") and not first["after"]["aid"]["condition"].get("removed")
            if later:
                look = later[-1]
                facts = messages(look, "narrate")
                seen = section(facts, "VISIBLE")
                name = look["before"]["aid"]["name"]
                assert look["reservation"] == "accepted" and look["before"]["aid"] == look["after"]["aid"]
                assert "CURRENT ROAD STATE" not in facts and "traveler" not in name
                if not arm and first["after"]["aid"].get("helped"):
                    assert f"  - The road recorded help for {name}. " in seen
                elif arm and look["before"]["aid"].get("helped"):
                    from engine.names import cap_first
                    assert f"  - {cap_first(name)} has been helped. The earlier need is resolved. " in seen
                    assert "A fallen beam pins a traveler beside a broken wagon." not in facts.partition("VISIBLE:")[2].partition("PEOPLE HERE:")[0]
                else:
                    # A pending need, either arm: the holder's doing and the arrival scenery, no status line.
                    assert "past only" not in facts and "no confirmed resolution" not in facts
                    doing = roads.R["aid_doing"].format(need=NEED)
                    assert any(line.startswith(f"  - {name}:") and line.endswith(f"Right now: {doing}")
                               for line in section(facts, "PEOPLE HERE").splitlines())
                    assert "A fallen beam pins a traveler beside a broken wagon." in seen
        if native["scenario"] == "method":
            assert native["turns"][0]["rolls"] == conditions["turns"][0]["rolls"]
        if native["scenario"] in ("selected_direct", "unclassified_help"):
            n, c = native["turns"][0], conditions["turns"][0]
            # (c210) The conditions arm's one relief check (S3) and its outcome's one passage (S3b) are all native does not ask.
            less = {k: v - (k == "narrate") for k, v in c["tasks"].items() if k != "relief_check"}
            less = {k: v for k, v in less.items() if v}
            assert c["tasks"].get("relief_check") == 1 and "relief_check" not in n["tasks"], (n["tasks"], c["tasks"])
            assert c["tasks"].get("narrate", 0) == n["tasks"].get("narrate", 0) + 1, (n["tasks"], c["tasks"])
            assert n["tasks"] == less and n["after"]["minute"] == c["after"]["minute"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    if args.trace and args.trace.resolve().is_relative_to(Path.cwd().resolve()):
        parser.error("write the optional trace to a scratch path outside the worktree")
    verify_profile()
    source_digest = prepare()
    faults = []
    try:
        for scenario in ("method", "fresh_method", "wrong_target", "wrong_source", "direct", "selected_direct",
                         "plain_effort", "selected_unusual", "unclassified_help", "unclassified_method"):
            for arm in (False, True):
                run_case(arm, scenario)
        verify_runs()
        from road_rescue_faults import run_faults
        faults = run_faults(open_stop, play, method_step, METHOD)
    finally:
        if args.trace:
            args.trace.write_text(json.dumps(dict(source_sha256=source_digest, runs=ROWS, write_faults=faults),
                                             indent=2, ensure_ascii=False), encoding="utf-8")
    print("PASS controlled road rescue, both arms")


if __name__ == "__main__":
    main()
