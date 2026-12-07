"""(c157) An ordinary conversation can return to what this character told a witness about a physical source."""
import contextlib
import io
import sys

sys.path.insert(0, ".")
import simlib
from engine import features
from scenes import markup
from ui import console
import config


class InterviewStub(simlib.Stub):
    def a_ActionPlan(self, prompt, request):
        self.readers.append(prompt)
        plan = {"actions": [self.step]}
        if "evidence" in request["format"]["properties"]:
            plan["evidence"] = [self.reference] if self.reference else []
        return plan

    def a_NPCReply(self, prompt, request):
        self.speakers.append(prompt)
        if self.fail:
            raise ConnectionError("controlled speaker outage")
        if "Earlier words:" in prompt:
            return {"speech": "I remember your account. Who else saw it?", "intent": "small_talk"}
        if "Their words:" in prompt:
            return {"speech": "I will hear you out. Go on.", "intent": "small_talk"}
        return {"speech": "Show me what you found first.", "intent": "refuse"}


stub = InterviewStub("warrior", 7)
stub.readers, stub.speakers, stub.fail = [], [], False
simlib.install(stub)
simlib.quiet_console()
shown = []
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    console.put(channel, lambda *values, **kw: shown.append(" ".join(map(str, values))))
config.INVESTIGATION_EVIDENCE = True


def play(scene, raw, step, reference=None):
    stub.step, stub.reference = step, reference
    shown.clear()
    stub.readers.clear()
    stub.speakers.clear()
    scene.play(raw)
    return "\n".join(shown)


def exercise(game, place, role, name, finding, words, followup):
    config.INVESTIGATION_EVIDENCE = True
    scene = game.scene
    scene.enter(place)
    actor = scene.acting
    by_role = {npc.role: npc for npc in scene.present}
    assert role in by_role, list(by_role)
    contact = by_role[role]
    feature = features.register(scene, place, name, "ledge", "There are scratches here.", "known", "authored", 0,
                                extra={"holds": "clue", "clue": finding, "interview_contact": contact.id})

    def account():
        observed = features.observation(game.store.load_entity(feature.ref), actor)
        return (observed or {}).get("interview")

    def talk(question, meaning):
        step = {"kind": "talk", "target": contact.id, "speech": question}
        ref = {"source": feature.ref, "to": contact.id, "spoken": question, "meaning": meaning}
        return play(scene, f'I tell the {role.replace("_", " ")}, "{question}"', step, ref)

    page = talk("Can you tell me what happened?", "revisit")
    assert "Show me what you found first." in page and account() is None
    assert stub.readers and "Observations:" not in stub.readers[-1]
    assert stub.speakers and "Earlier words:" not in stub.speakers[-1] and finding not in stub.speakers[-1]

    play(scene, f"I walk to {name}.", {"kind": "move", "destination": feature.ref})
    assert scene.player_of(actor).spot == feature.ref
    play(scene, f"I search {name} and read its markings.", {"kind": "search", "seek": "clue"})
    assert features.observation(game.store.load_entity(feature.ref), actor)["text"] == finding
    assert account() is None

    if role == "innkeeper":
        stub.fail = True
        try:
            page = talk(words, "present")
        finally:
            stub.fail = False
        assert stub.speakers and "Their words:" in stub.speakers[-1]
        assert scene.stood is False and account() is None and "I will hear you out." not in page

    page = talk(words, "present")
    assert scene.stood is True and stub.readers and feature.ref in stub.readers[-1]
    audible = markup.scrub_speech(words, f'"{words}"')
    assert stub.speakers and "Their words:" in stub.speakers[-1] and audible in stub.speakers[-1]
    assert finding not in stub.speakers[-1] and "I will hear you out. Go on." in page
    saved = account()
    assert saved["contact"] == contact.id and saved["said"] == audible
    assert [contact.name, "I will hear you out. Go on."] in game.store.load_talk()["lines"]

    play(scene, "I step away from the conversation.", {"kind": "leave_conversation"})
    if role == "guild_master":
        # (c157) Earlier pilot saves kept the account before the lookup index existed.
        game.store._db.execute("DROP INDEX IF EXISTS feature_interview_contact")
        config.INVESTIGATION_EVIDENCE = False
    scene = game.reopen()
    assert not scene.convo and account() == saved
    page = talk(followup, "revisit")
    assert scene.stood is True and account() == saved
    brief = stub.speakers[-1]
    assert followup in brief and "Earlier words:" in brief and saved["said"] in brief and finding not in brief
    assert "I remember your account. Who else saw it?" in page
    print(f"PASS {role} heard only the account given and answered a new question after reopen", file=sys.__stdout__)


cases = [
    ("tilted_plough", "innkeeper", "the chipped lintel", "Three notches cross the lintel beside a tarnished rivet.",
     "I counted three notches over the door.", "Could someone have cut them after closing?"),
    ("guild_house", "guild_master", "the broken shelf", "Wet clay fills a split in the shelf beside the wax seal.",
     "The split in the shelf was full of wet clay.", "Who was on duty before the clay dried?"),
]
with contextlib.redirect_stdout(io.StringIO()):
    for case in cases:
        game = simlib.campaign("interview_play_c157_" + case[1], seed=7, minutes=640, location=case[0])
        try:
            exercise(game, *case)
        finally:
            game.close()
print("ALL PASS")
