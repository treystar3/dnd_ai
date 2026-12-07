"""(c183) A named destination in speech can never authorize a journey on its own."""
import json
import sys
from contextlib import closing

sys.path.insert(0, ".")
import config
import simlib
from engine import operation, regard
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_LocalJourney(self, request, options):
        assert operation.current() is None
        frame = json.loads(request)
        assert frame["declaration"] == self.line and "plan" not in frame
        return {"clauses": self.clauses}

    def a_AuditMeaning(self, request, options):
        return {"meaning": "The character walks to the inn."}

    def a_JourneyDependency(self, request, options):
        assert operation.current() is None
        return self.dependency

    def a_AuditVerdict(self, request, options):
        return {"matches": True, "reason": "The route is clear."}

    def a_NPCReply(self, request, options):
        self.briefs.append(request)
        return super().a_NPCReply(request, options)


def clause(words, use, destination=""):
    return dict(words=words, use=use, destination=destination)


reader = Reader("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
config.LOCAL_JOURNEY_AUTHORITY = True
inn = "tilted_plough"
walk = {"kind": "move", "destination": inn}
ask = {"kind": "talk", "speech": "Can you point me there?"}


def exercise(label, parts, proposed, outcome, *, directions=False, source=None, clarify=False, dependency=None):
    line = source or " ".join(row["words"] for row in parts)
    with closing(simlib.campaign("journey_c183_" + label, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.opening()
        actor = ws.acting
        npc = next(n for n in ws.present if n.role == "chandler")
        regard.meet(npc, actor, ws.minutes)
        ws.store.save_npc(npc)
        ws.partner = npc
        reader.line, reader.clauses, reader.briefs = line, parts, []
        reader.dependency = dependency
        reader.plan = [dict(row, target=npc.id) if row["kind"] == "talk" else row for row in proposed]
        request = AcceptedInput(line, "route-choice", line)
        assert game.store.input_outcomes.reserve(actor, request.request_id, line) == "accepted"
        ws.play(request)
        def state():
            return game.store.load_player(actor).location, game.store.meta.minutes
        assert state() == outcome, (label, state(), outcome)
        if directions:
            assert any("5 minutes" in brief and "Tilted Plough" in brief for brief in reader.briefs), (label, reader.briefs)
        if clarify:
            assert game.store.load_question(actor), label
        ws = game.reopen(opening=False)
        assert state() == outcome
        assert game.store.input_outcomes.reserve(actor, request.request_id, line) == "duplicate"
        ws.play(request)
        assert state() == outcome


query = "Which turning leads to the Tilted Plough?"
background = "My boots are staying right here."
depart = "I set off for the Tilted Plough."
exercise("directions", [clause(query, "ask_way", inn), clause(background, "background")], [walk], ("trading_square", 122), directions=True)
exercise("go", [clause(depart, "travel", inn)], [ask], (inn, 125))
exercise("keep_clock", [clause(query, "ask_way", inn), clause(background, "background")],
         [ask, {"kind": "wait", "wait_minutes": 30}], ("trading_square", 122), directions=True)
exercise("ask_and_go", [clause(query, "ask_way", inn), clause(depart, "travel", inn)], [walk], (inn, 127), directions=True)
exercise("lying_reader", [clause(query, "travel", inn)], [walk], ("trading_square", 120), clarify=True)
exercise("omitted_condition", [clause(depart, "travel", inn)], [walk], ("trading_square", 120),
         source=depart + " Only once the bridge is repaired.", clarify=True)
exercise("reader_treats_explanation_as_wait", [clause(query, "ask_way", inn), clause("I'm here for a friend.", "wait")],
         [ask, {"kind": "wait"}], ("trading_square", 122), directions=True)
exercise("unconditional_outcomes", [clause("I wait five minutes.", "wait"),
         clause("Then I head to the Tilted Plough whatever the bell does.", "conditional_travel", inn)],
         [{"kind": "wait", "wait_minutes": 5}, walk], (inn, 130),
         dependency=dict(predicate="irrespective", condition="whatever the bell does", governed="I head to the Tilted Plough",
                         destination_words="the Tilted Plough", area_words="", subject_words=""))
exercise("location_condition", [clause(query, "ask_way", inn),
         clause("If the inn is in Parth, I'll head there.", "conditional_travel", "parth")], [ask, walk],
         (inn, 127), directions=True, dependency=dict(predicate="inside", condition="If the inn is in Parth",
             governed="I'll head there", destination_words="there", area_words="Parth", subject_words="the inn"))
exercise("external_condition", [clause(query, "ask_way", inn),
         clause("If the wheelwright is in Parth, I'll head there.", "conditional_travel", "parth")], [ask, walk],
         ("trading_square", 122), directions=True, dependency=dict(predicate="unknown", condition="If the wheelwright is in Parth",
             governed="I'll head there", destination_words="there", area_words="Parth", subject_words="the wheelwright"))
for label, area_clause, expected in (
        ("postposed_home", "I'll head there if it's in Parth.", (inn, 127)),
        ("different_region", "If it's in Riverhaven, I'll head there.", ("trading_square", 122)),
        ("real_negative", "Unless it's in Riverhaven, I'll head there.", (inn, 127)),
        ("other_person", "If my sister is in Parth, I'll head there.", ("trading_square", 122)),
        ("extra_condition", "If it's in Parth and my sister is ready, I'll head there.", ("trading_square", 122))):
    exercise(label, [clause(query, "ask_way", inn), clause(area_clause, "conditional_travel", "parth")],
             [ask, walk], expected, directions=True,
             dependency=dict(predicate="independent_now", condition="", governed=area_clause, destination_words="there",
                             area_words="Parth", subject_words="it"))
for label, qualifier, goes in (
        ("choice_of_time", "at dawn or at dusk", False),
        ("approval", "once the porter agrees", False),
        ("rain_either_way", "whether it rains or not", True),
        ("compound_concession", "whatever the porter says after my brother arrives", False)):
    motion = "I walk to the Tilted Plough"
    line = f"{motion}, {qualifier}."
    exercise(label, [clause(line, "conditional_travel", inn)], [walk],
             (inn, 125) if goes else ("trading_square", 120),
             dependency=dict(predicate="irrespective", condition=qualifier, governed=motion, destination_words="the Tilted Plough"))
print("PASS chosen journeys and route questions retain their words, addressee, cost and reopened result")
