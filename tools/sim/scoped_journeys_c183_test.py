"""Selective local policies leave ordinary play on the normal interpreter and keep the actor's conditions on admitted steps."""
import sys
from contextlib import closing, nullcontext
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from llm import outcome_reader
from scenes import inference_frame, scoped_journey
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_SourceRoutePolicy(self, request, options):
        return self.policy

    def a_SequenceOwnership(self, request, options):
        return {"choice": "self_now"}

    def a_AuditMeaning(self, request, options):
        return {"meaning": "The declaration is carried out as proposed."}

    def a_AuditVerdict(self, request, options):
        return {"matches": True}


SQUARE, END = "trading_square", "guild_house"
WALK = {"kind": "move", "destination": END}
WAIT = {"kind": "wait", "wait_minutes": 4}
move = "I walk to the adventurers' guild house"
stay = "I remain here"
condition = "If the baker is present, "
policy = condition + move + ". Otherwise " + stay + "."
inverse = condition + stay + ". Otherwise " + move + "."
rest = "I spend four minutes resting, then walk to the guild house."


def submit(ws, key, words):
    assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
    req = AcceptedInput(words, key, words)
    ws.play(req)
    return req


def exercise(case, words, kinds, result, *, invert=False, stale=False, speaker="", policy_read=False,
             guarded_stay=False, sequence=False, false_branch=False, composed=False):
    reader = Reader("warrior", 88)
    with simlib.install(reader), closing(simlib.campaign("scoped_" + case, seed=88, minutes=120, location=SQUARE)) as game:
        ws = game.scene
        ws.opening()
        who = ws.acting
        partner = next(n for n in ws.present if n.role == "baker")
        ws.partner = partner
        if speaker:
            line = "Where do you recommend I go?"
            reader.reply_extra = {"speech": speaker}
            reader.plan = [dict(kind="talk", target=partner.id, speech=line)]
            submit(ws, "speech", line)
        _, refs = outcome_reader.menu(inference_frame.build(ws))
        subject = next(k for k, v in refs.items() if v["kind"] == "person" and v["id"] == partner.id)
        endpoint = next(k for k, v in refs.items() if v["kind"] == "place" and v["id"] == END)
        reader.policy = dict(test="person_here", subject=subject, when_true="stay" if invert else "walk_"+endpoint,
                             when_false="walk_"+endpoint if invert else "stay")
        reader.plan = [dict(s, target=partner.id, speech=words) if s["kind"] == "talk" else s for s in kinds]
        reader.calls.clear()
        before = game.store.meta.minutes
        records = []
        comparison = outcome_adapter.installed(ws, words, records, "composed") if composed else nullcontext()
        if stale:
            actual = ws.store.load_operations
            def foreign_record():
                prior = actual()
                return dict(prior, revision=prior["revision"] + 1, ops=[*prior["ops"],
                            {"revision": prior["revision"] + 1, "actor": "another_character", "steps": 999}])
            checker = scoped_journey.Scope.current
            def unrelated(scope, scene):
                assert not checker(scope, type("OtherCharacter", (), {"acting": "linn"})())
                with patch.object(scene.store, "load_operations", side_effect=foreign_record):
                    return checker(scope, scene)
            with comparison, patch.object(scoped_journey.Scope, "current", unrelated):
                request = submit(ws, case, words)
        else:
            with comparison:
                request = submit(ws, case, words)
        receipt = game.store.input_outcomes.get(who, case)
        ops = [o for o in receipt["operations"] if o["kind"].startswith("action:")]
        end = game.store.load_player(who).location
        assert end == result, (case, end, result, ops)
        assert reader.calls.get("SourceRoutePolicy", 0) == int(policy_read), (case, reader.calls)
        if composed:
            assert records and records[0]["origin"] == ("ordinary_fallback" if false_branch else "routes"), (case, records)
        assert ("SequenceOwnership" in reader.calls) == sequence and "LocalJourney" not in reader.calls, (case, reader.calls)
        if guarded_stay:
            assert any(r.get("selected") == "stay" for o in ops for r in o["rows"]), (case, ops)
        if sequence and result == END:
            assert game.store.meta.minutes == before + 4 + ws.world.travel_minutes(SQUARE, END)
        if kinds == [{"kind":"talk"}]:
            assert any(o["kind"] == "action:talk" and o["stood"] for o in ops), (case, ops)
        if false_branch or stale:
            assert game.store.meta.minutes == before
        elapsed = game.store.meta.minutes
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(who, case, words) == "duplicate"
        ws.play(request)
        assert (game.store.load_player(who).location, game.store.meta.minutes) == (result, elapsed)


simlib.quiet_console()
failures = []
with patch.object(config, "SCOPED_JOURNEYS", True, create=True), patch.object(config, "LOCAL_JOURNEY_AUTHORITY", False):
    cases = [
        ("ordinary", "It's the guild house for me today.", [WALK], END, {}),
        ("speech", "Has any mail come from the guild house?", [{"kind":"talk"}], SQUARE, {}),
        ("policy", policy, [WALK], END, dict(policy_read=True)),
        ("inversion", inverse, [WALK], SQUARE, dict(policy_read=True, invert=True, guarded_stay=True)),
        ("unbound_condition", policy.replace("present", "ready to retire"), [WALK], SQUARE, dict(policy_read=True, false_branch=True)),
        ("wrong_vote", policy, [WALK], SQUARE, dict(policy_read=True, invert=True, false_branch=True)),
        ("composed_once", policy, [WALK], END, dict(policy_read=True, composed=True)),
        ("composed_rejected", policy, [WALK], SQUARE, dict(policy_read=True, invert=True, false_branch=True, composed=True)),
        ("stale", policy, [WALK], SQUARE, dict(policy_read=True, stale=True)),
        ("rest", rest, [WAIT, WALK], END, dict(sequence=True)),
        ("stale_before_rest", rest, [WAIT, WALK], SQUARE, dict(sequence=True, stale=True)),
        ("other_wait", rest.replace("I spend", "My uncle spends"), [WAIT, WALK], SQUARE, dict(false_branch=True)),
        ("dropped_wait", rest, [WALK], SQUARE, dict(false_branch=True)),
        ("speaker", "I head there.", [WALK], END, dict(speaker="Visit the adventurers' guild house.")),
        ("unknown_speaker", "I head there.", [WALK], SQUARE, dict(false_branch=True)),
    ]
    for name, text, primary, endpoint, opts in cases:
        try:
            exercise(name, text, primary, endpoint, **opts)
        except (AssertionError, ImportError) as e:
            failures.append((name, str(e)[:480]))
        else:
            print("PASS", name, file=sys.__stdout__)
assert not failures, failures
