"""A nearby place in the input may be an avoided destination or someone else's journey."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import config
import simlib
from unittest.mock import patch
from engine import inventory, regard
from ui import console
from ui.gui.handoff import AcceptedInput


class Reading(simlib.Stub):
    def a_SequenceOwnership(self, request, options):
        return {"choice": self.interval_choice}

    def a_LocalJourney(self, request, options):
        return {"clauses": self.routes}

    def a_JourneyDependency(self, request, options):
        return self.dependency

    def a_AuditMeaning(self, request, options):
        return {"meaning": "The initial interpretation stands."}

    def a_AuditVerdict(self, request, options):
        return {"matches": True, "reason": "The proposed interpretation stands."}

    def a_MarketDeedScopes(self, request, options):
        return {"independent": True, "clauses": [part["words"] for part in self.routes]}


reader = Reading("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
config.LOCAL_JOURNEY_AUTHORITY = True
SQUARE, TOWER, INN = "trading_square", "watch_tower", "tilted_plough"
WALK = {"kind": "move", "destination": TOWER}
BUY = {"kind": "buy", "target": "baker", "ware": "flour", "count": 1}


def route(words, use="travel", destination=TOWER, listener=""):
    return dict(words=words, use=use, destination=destination, listener=listener)


def play(key, parts, primary, places, *, bought=(0,), speaker="", forbidden="", dependency=None, source="", minutes=None,
         truncate_wait=False):
    with closing(simlib.campaign("local_authority_" + key, seed=88, location=SQUARE, minutes=120)) as game:
        ws = game.scene
        ws.opening()
        actor = ws.acting
        buyer = ws.player_of(actor)
        buyer.character.coins = 550
        game.store.save_player(buyer, actor)
        companion = buyer.model_copy(deep=True)
        companion.character.id, companion.character.name = "rhea", "Rhea"
        game.store.save_player(companion, "rhea")
        people = {n.role: n for n in ws.present}
        for who in people.values():
            regard.meet(who, actor, ws.minutes)
            game.store.save_npc(who)
        ws.partner = people["baker"]
        def real(steps, field):
            return [dict(step, **{field: people[step[field]].id}) if step.get(field) in people else step for step in steps]
        reader.plan = real(primary, "target")
        reader.routes = real(parts, "listener")
        reader.dependency = dependency
        shown = []
        console.put("npc_says", lambda name, line, *_, **kw: shown.append((name, line)))
        console.put("dialogue", lambda before, name, line, after, **kw: shown.append((name, line)))
        source = source or " ".join(p["words"] for p in parts)
        submitted = AcceptedInput(source, key, source)
        assert game.store.input_outcomes.reserve(actor, key, source) == "accepted"
        if truncate_wait:
            normal_wait = ws.on_wait
            def shortened(intent, text):
                normal_wait(intent, text, length=2)
                if truncate_wait == "compensate":
                    ws.advance(5)
            with patch.object(ws, "on_wait", shortened):
                ws.play(submitted)
        else:
            ws.play(submitted)
        receipt = game.store.input_outcomes.get(actor, key)
        assert receipt and receipt["state"] in ("complete", "partial"), receipt
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(actor, key, source) == "duplicate"
        ws.play(submitted)
        loaded = game.store.load_player(actor)
        assert loaded.location in places, (key, loaded.location, places)
        if minutes is not None:
            assert game.store.meta.minutes == minutes, (key, game.store.meta.minutes)
        assert game.store.load_player("rhea").location == SQUARE
        quantity = sum(i.quantity for i in loaded.character.inventory if i.good == "flour")
        assert quantity in bought and loaded.character.coins == 550 - 8 * quantity, (quantity, loaded.character.coins)
        if speaker:
            assert any(who == people[speaker].label(actor) for who, _ in shown), (key, shown)
        if forbidden:
            assert all(who != people[forbidden].label(actor) for who, _ in shown), (key, shown)


go = "I walk to the watch tower."
ask = "Baker, which road goes to the watch tower?"
shop = "I buy one sack of flour."
talk = {"kind": "talk", "target": "baker", "speech": ask}
cases = [
    ("salute_then_go", [route("I salute the baker", "address", "", "baker"), route("then I head to the watch tower")],
     [dict(talk, speech="I salute the baker"), WALK], {TOWER},
     {"source":"I salute the baker, then I head to the watch tower.", "minutes":127}),
    ("report_then_go", [route("I tell the baker to wait", "address", "", "baker"), route("then head to the watch tower")],
     [dict(talk, speech="I tell the baker to wait"), WALK], {SQUARE},
     {"source":"I tell the baker to wait, then head to the watch tower."}),
    ("finite_wait_regardless", [route("I'll give it five minutes for the fog to lift", "wait", ""),
        route("then head to the watch tower"), route("clear or not.", "background", "")],
     [{"kind":"wait", "wait_minutes":5}, WALK], {TOWER},
     {"source":"I'll give it five minutes for the fog to lift, then head to the watch tower, clear or not.", "minutes":130,
      "dependency":dict(predicate="irrespective", condition="clear or not", governed="then head to the watch tower",
                        destination_words="the watch tower", subject_words="", area_words="")}),
    ("conditional_wait_not_elapsed", [route("If the fog lifts I wait five minutes", "wait", ""),
        route("then head to the watch tower"), route("clear or not.", "background", "")],
     [{"kind":"wait", "wait_minutes":5}, WALK], {SQUARE},
     {"source":"If the fog lifts I wait five minutes, then head to the watch tower, clear or not.",
      "dependency":dict(predicate="irrespective", condition="clear or not", governed="then head to the watch tower",
                        destination_words="the watch tower", subject_words="", area_words="")}),
    ("third_party_decides", [route("I give the baker five minutes to grant permission", "wait", ""),
        route("then head to the watch tower"), route("clear or not.", "background", "")],
     [{"kind":"wait", "wait_minutes":5}, WALK], {SQUARE},
     {"source":"I give the baker five minutes to grant permission, then head to the watch tower, clear or not.",
      "dependency":dict(predicate="irrespective", condition="clear or not", governed="then head to the watch tower",
                        destination_words="the watch tower", subject_words="", area_words="")}),
    ("approval_not_a_weather_wait", [route("I'll give it five minutes for the captain to approve", "wait", ""),
        route("then head to the watch tower"), route("clear or not.", "background", "")],
     [{"kind":"wait", "wait_minutes":5}, WALK], {SQUARE},
     {"source":"I'll give it five minutes for the captain to approve, then head to the watch tower, clear or not.",
      "dependency":dict(predicate="irrespective", condition="clear or not", governed="then head to the watch tower",
                        destination_words="the watch tower", subject_words="", area_words="")}),
    ("alternate_times", [route("I wait five minutes", "wait", ""), route("then head to the watch tower"),
        route("today or tomorrow.", "background", "")], [{"kind":"wait", "wait_minutes":5}, WALK], {SQUARE},
     {"source":"I wait five minutes, then head to the watch tower, today or tomorrow.",
      "dependency":dict(predicate="irrespective", condition="today or tomorrow", governed="then head to the watch tower",
                        destination_words="the watch tower", subject_words="", area_words="")}),
    ("another_traveler", [route("Rhea is walking to the watch tower.")], [WALK], {SQUARE}, {}),
    ("delegated", [route("I send the chandler to the watch tower.")], [WALK], {SQUARE}, {}),
    ("faithful_primary_report", [route("My sister is walking to the watch tower.")],
     [dict(talk, speech="My sister is walking to the watch tower.")], {SQUARE}, {}),
    ("recollection", [route("I remember walking to the watch tower.")], [WALK], {SQUARE}, {}),
    ("deferred", [route("I will head to the watch tower after my sister arrives.")], [WALK], {SQUARE}, {}),
    ("valid_condition_wrong_traveler", [
        route("If the watch tower is in Parth, Rhea will walk to the watch tower.", "conditional_travel")], [WALK], {SQUARE},
     {"dependency": {"predicate": "inside", "condition": "If the watch tower is in Parth",
                     "governed": "Rhea will walk to the watch tower", "destination_words": "the watch tower",
                     "area_words": "Parth", "subject_words": "the watch tower"}}),
    ("unnamed", [route("I sit on the bench and polish my boots.", "other_action", "")], [WALK], {SQUARE}, {}),
    ("avoided_endpoint", [route("I walk to the watch tower, away from the Tilted Plough.", destination=INN)],
     [WALK], {SQUARE, TOWER}, {}),
    ("wrong_listener", [route(ask, "ask_way", listener="tinker")], [talk], {SQUARE}, {"forbidden": "tinker"}),
    ("mixed_other_traveler", [route(shop, "other_action", ""), route("My sister leaves for the watch tower.", "background")],
     [BUY, WALK], {SQUARE}, {"bought": (0, 1)}),
    ("chosen_motion", [route(go)], [WALK], {TOWER}, {}),
    ("chosen_listener", [route(ask, "ask_way", listener="baker")], [talk], {SQUARE}, {"speaker": "baker"}),
    ("independent_purchase_and_motion", [route(shop, "other_action", ""), route(go)], [BUY, WALK], {TOWER}, {"bought": (1,)}),
]
failures = []
for label, parts, primary, locations, options in cases:
    try:
        play(label, parts, primary, locations, **options)
    except AssertionError as error:
        failures.append((label, str(error)))
        print("FAIL", label, str(error), file=sys.__stdout__)
    else:
        print("PASS", label, file=sys.__stdout__)
assert not failures, failures

config.RESOLVED_JOURNEY_SEQUENCE = True
reader.interval_choice = "self_now"
start = "I spend seven minutes catching my breath"
finish = "then walk to the Tilted Plough."
def sequence(label, opening, where, elapsed, *, shorten=False):
    play(label, [route(opening, "wait", ""), route(finish, destination=INN)],
         [{"kind": "wait", "wait_minutes": 7}, {"kind": "move", "destination": INN}], {where},
         source=opening + ", " + finish, minutes=120 + elapsed, truncate_wait=shorten)

sequence("rest_then_go", start, INN, 12)
sequence("shortened_interval", start, SQUARE, 2, shorten=True)
sequence("compensated_interval", start, SQUARE, 7, shorten="compensate")
sequence("delegate_actor", "I have the guard take seven minutes to rest", SQUARE, 0)
sequence("extra_material_deed", "I spend seven minutes sketching the gate", SQUARE, 0)
sequence("role_error", "I tell my brother to spend seven minutes catching his breath", SQUARE, 0)
sequence("condition_error", "If the bell rings I spend seven minutes catching my breath", SQUARE, 0)
reader.interval_choice = "another_or_unclear"
sequence("uncorroborated", "I allow seven minutes for the messenger", SQUARE, 0)
print("PASS chosen sequence uses the actor's committed interval, withholds another person's wait and rechecks elapsed time")
