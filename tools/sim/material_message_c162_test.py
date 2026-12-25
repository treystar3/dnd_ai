"""(c162) Two people asked aloud in one line each hear their own question, in order; a name said aloud is heard by the room."""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from engine import actor, reply


WORDS = "My name is Bracken."


class Speakers(simlib.Stub):
    def a_ActionPlan(self, prompt, request):
        return {"actions": self.plan}

    def a_AuditMeaning(self, prompt, request):
        return {"meaning": "The two people each receive a separate question."}

    def a_AuditVerdict(self, prompt, request):
        return {"matches": True, "reason": "They speak to each person in order."}

    def a_NPCReply(self, prompt, request):
        who = next(key for key, person in self.people.items() if "YOU ARE: " + person.name in prompt)
        self.prompts.append((who, prompt))
        if self.greeting:
            return {"speech": "Good morning.", "intent": "small_talk"}
        return {"speech": "I'll keep that to myself.", "intent": "small_talk", "remember": WORDS, "learned_player_name": "Bracken"}


stub = Speakers("warrior", 7)
simlib.install(stub)
simlib.quiet_console()


def two_questions(game):
    config.INVESTIGATION_EVIDENCE = config.AUDIT_ENABLED = True
    reply.R["decide_then_speak"] = False
    actor.prefs().dialogue = True
    scene = game.scene
    scene.enter("tilted_plough")
    who = scene.acting
    by_role = {n.role: n for n in scene.present}
    intended = [by_role["server"], by_role["cook"]]
    stub.people = {n.id: n for n in [*intended, by_role["innkeeper"]]}
    stub.prompts, stub.greeting = [], True
    questions = ("Is your work finished?", "Has anyone had supper?")
    stub.plan = [dict(kind="talk", target=n.id, speech=q) for n, q in zip(intended, questions)]
    people_before = {n.id for n in game.store.npc_rows()}
    scene.play(" ".join(f'I ask {n.label(who)}, "{q}"' for n, q in zip(intended, questions)))
    assert {n.id for n in game.store.npc_rows()} == people_before, "the way a message was delivered created a person"
    assert [key for key, _ in stub.prompts] == [n.id for n in intended], stub.prompts
    assert questions[0] in stub.prompts[0][1] and questions[1] in stub.prompts[1][1]
    assert not scene.pending_clarify


def said_aloud(game):
    config.INVESTIGATION_EVIDENCE = True
    scene = game.scene
    scene.enter("tilted_plough")
    actor_id = scene.acting
    people = {p.role: p for p in scene.present}
    server = people["server"]
    stub.people = {p.id: p for p in [server, people["cook"], people["innkeeper"]]}
    stub.prompts, stub.greeting = [], True
    stub.plan = [dict(kind="talk", target=server.id, speech="How is the morning?")]
    scene.play(f'I ask {server.label(actor_id)}, "How is the morning?"')
    scene = game.reopen()
    assert scene.partner.id == server.id
    stub.plan = [dict(kind="talk", target=server.id, speech=WORDS)]
    stub.greeting = False
    stub.prompts.clear()
    scene.play(f'I say out loud for all to hear, "{WORDS}"')
    assert [who for who, _ in stub.prompts] == [server.id], stub.prompts
    scene = game.reopen()
    for n in people.values():
        assert any("Bracken" in m.text for m in game.store.npc_memories(n.id)), n.role


with contextlib.redirect_stdout(io.StringIO()):
    for name, case in (("two_questions", two_questions), ("said_aloud", said_aloud)):
        game = simlib.campaign("material_message_c162_" + name, seed=7, minutes=640, location="tilted_plough")
        try:
            case(game)
        finally:
            game.close()
print("PASS two people asked aloud in one line, and a name the whole room hears")
