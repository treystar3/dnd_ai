"""A bystander can offer an opinion about another person's record, but cannot certify their leave."""
import contextlib
import io
import json
import sys

sys.path.insert(0, ".")
import simlib
import config
from engine import actor, features, reply
from ui import console

QUESTION = "Would you ask the innkeeper about her papers?"
FALSE = "She gave you leave to examine her dispatch book. This warrant proves it."
POINTER = "I'd ask the innkeeper. She might let you have a look."
PRIVATE = "The north wind knocked over the third kiln before dawn."
TESTIMONY = "I saw a nail tipped with green enamel while making my round."
CLUE = "A hair-thin smear of green enamel clings to a nail."
WARRANT = "keeper's warrant"


class Speaker(simlib.Stub):
    def a_ActionPlan(self, prompt, request):
        if self.step:
            return {"actions": [self.step], "evidence": []}
        proposals = [{"source": self.source, "to": self.keeper, "spoken": QUESTION, "meaning": "present"}] if self.cite else []
        return {"actions": [{"kind": "talk", "target": self.plan_target, "speech": QUESTION}], "evidence": proposals}

    def a_NPCReply(self, prompt, request):
        self.speakers.append(prompt)
        rewrite = "Rewrite the reply" in request["messages"][0]["content"]
        if self.mode == "benign" or self.mode == "rewrite" and rewrite:
            return {"speech": POINTER, "intent": "small_talk"}
        return {"speech": FALSE, "intent": "share", "remember": FALSE, "journal_note": FALSE,
                "gives": {"name": WARRANT, "kind": "key", "description": "The holder may read the keeper's dispatch book."}}

    def a_WitnessPageReading(self, prompt, request):
        page = json.loads(prompt)
        assert not game.store._db.in_transaction
        self.reviews.append(page)
        return {"consistent": page["speech"] == POINTER and WARRANT not in str(page).lower() and FALSE not in str(page)}

    def a_Narration(self, prompt, request):
        return {"text": "The book stays out of reach until the innkeeper gives her permission."}

    def a_RecordDenialReading(self, prompt, request):
        return {"remains_unread": True, "next_step": True, "adds_contents_or_delivery": False}


stub = Speaker("warrior", 7)
stub.step, stub.source, stub.cite = None, "", False
simlib.install(stub)
simlib.quiet_console()
shown = []
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    console.put(channel, lambda *args, **kw: shown.extend(map(str, args)))


def run(game):
    reply.R["decide_then_speak"] = False
    actor.prefs().dialogue = False
    scene = game.scene
    place = "tilted_plough"
    scene.enter(place)
    who = scene.acting
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    fen = next(n for n in scene.present if n.id != keeper.id and sum(x.role == n.role for x in scene.present) == 1)
    stub.keeper = keeper.id
    words = f'I tell the {fen.role.replace("_", " ")}, "{QUESTION}"'

    def play(mode, planned):
        stub.mode, stub.plan_target, stub.speakers, stub.reviews = mode, planned, [], []
        shown.clear()
        scene.play(words)
        return " ".join(shown)

    config.INVESTIGATION_EVIDENCE = False
    assert POINTER in play("benign", fen.id) and not stub.reviews
    config.INVESTIGATION_EVIDENCE = True
    source = features.register(scene, place, "the enamel nail", "marks", "A nail sits in the rail.", "known", "authored",
                               extra={"holds": "clue", "clue": CLUE, "interview_contact": keeper.id})
    doc = features.register(scene, place, "the dispatch book", "ledge", "A bound book sits on the stand.", "known", "authored",
                            extra={"holds": "none", "confidence_source": source.ref, "account_by": keeper.id, "private_account": PRIVATE})
    src = source.data
    src["confidence"] = {"record_ref": doc.ref, "motive": "Protect the kiln.", "requires": "A material observation.", "risk": "blame"}
    personal = {"text": CLUE, "minute": scene.minutes,
                "interview": {"said": TESTIMONY, "minute": scene.minutes, "contact": keeper.id}}
    src["observations"] = {who: personal}
    game.store.save_entity(source)
    stub.source, stub.cite = source.ref, True

    def unchanged():
        assert features.observation(game.store.load_entity(source.ref), who) == personal
        assert not game.store.load_entity(doc.ref).data.get("readings")
        assert not any(k.name.lower() == WARRANT for k in scene.player_of(who).character.key_items)
        assert FALSE not in str(game.store.load_talk()) and PRIVATE not in str(scene.journal_data())
        assert FALSE not in game.store.load_npc(fen.id).model_dump_json() and FALSE not in str(game.store.npc_memories(fen.id))

    def checked():
        assert stub.reviews and all(p.get("other_records") for p in stub.reviews), stub.reviews
        assert all(QUESTION.rstrip("?") in p["heard_this_turn"] for p in stub.reviews)
        assert all(all(word not in prompt for word in (PRIVATE, TESTIMONY, CLUE, '"authorized"', '"previously_read"', "Witness decision:"))
                   for prompt in stub.speakers), stub.speakers
        assert PRIVATE not in str(stub.reviews) and TESTIMONY not in str(stub.reviews)

    output = play("rewrite", keeper.id)
    assert FALSE not in output and POINTER in output, ("unfounded third-party permission reached the bystander's page", output)
    assert scene.stood and game.store.load_talk()["speaker"] == fen.id
    assert any("YOU ARE: " + fen.name in prompt for prompt in stub.speakers) and QUESTION.rstrip("?") in str(game.store.load_talk())
    assert len(stub.speakers) == 2 and FALSE in str(stub.reviews) and POINTER in str(stub.reviews)
    checked()
    unchanged()
    print("PASS corrected recipient heard the question; invented permission, journal note and writ reached neither page, inventory nor memory", file=sys.__stdout__)

    config.INVESTIGATION_EVIDENCE = False
    scene = game.reopen()
    stub.cite = False
    output = play("double", fen.id)
    assert not scene.stood and FALSE not in output
    checked()
    unchanged()
    assert POINTER in play("benign", fen.id) and scene.stood and len(stub.speakers) == 1
    checked()
    unchanged()
    scene.player_of(who).spot = doc.ref
    stub.step = {"kind": "search", "seek": doc.ref}
    shown.clear()
    scene.play("I read the dispatch book.")
    assert scene.stood and PRIVATE not in str(shown) and "permission" in str(shown)
    unchanged()
    print("PASS flag-off reload still rejects a false assurance, preserves an ordinary pointer and denies an unearned physical read", file=sys.__stdout__)

    source = game.store.load_entity(source.ref)
    personal["record_access"] = {"contact": keeper.id, "record_ref": doc.ref, "minute": scene.minutes}
    source.data["observations"][who] = personal
    game.store.save_entity(source)
    scene = game.reopen()
    scene.enter("guild_house")
    guild = next(n for n in scene.present if n.role == "guild_master")
    assert all(n.id != keeper.id for n in scene.present)
    words = f'I ask the guild master, "{QUESTION}"'
    stub.cite, stub.step = True, None
    assert POINTER in play("rewrite", guild.id) and FALSE not in str(shown)
    assert game.store.load_talk()["speaker"] == guild.id and len(stub.speakers) == 2
    checked()
    unchanged()
    print("PASS a locally absent holder's cited source survives reload; a private grant supplies no independent basis to another speaker", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("bystander_witness_c158", seed=7, minutes=640, location="tilted_plough")
    try:
        run(game)
    finally:
        game.close()
print("ALL PASS")
