"""(c158) A rejected spoken or framed handover never reaches the page or the saved talk."""
import json
import sys

sys.path.insert(0, ".")
import simlib
import config
from engine import actor, features, regard, reply
from ui import console


PERMIT = "You can read the tally book on the stand."
PHANTOM = "I press the brass key into your hand."
FRAME = "A silver token drops into your palm."
FOLLOWUP = "Oak holds a cut for years. I couldn't date it from what you've told me."


class Speaker(simlib.Stub):
    def a_ActionPlan(self, prompt, request):
        return {"actions": [{"kind": "talk", "target": self.contact, "speech": self.words}],
                "evidence": [{"source": self.source, "to": self.contact, "spoken": self.words,
                              "meaning": "revisit" if self.mode == "followup" else "present"}]}

    def a_WitnessReading(self, prompt, request):
        return {"account": "faithful_firsthand", "relevance": "meets", "risk": "respected"}

    def a_NPCReply(self, prompt, request):
        said = self.a_NPCSpeech(prompt, request)
        gift = self.gift
        if self.mode == "false_warrant" and "Rewrite the reply" in request["messages"][0]["content"]:
            gift = None
        return dict(said, intent="share", gives=gift)

    def a_NPCSpeech(self, prompt, request):
        rewrite = "Rewrite the reply" in request["messages"][0]["content"]
        speech = PERMIT if self.mode == "false_warrant" or rewrite and self.mode != "double" else PERMIT + " " + PHANTOM
        if self.mode == "followup":
            assert "Earlier words:" in prompt and "Speak only to their access" not in prompt
            speech = FOLLOWUP
        self.drafts.append(speech)
        return {"speech": speech, "gesture": ""}

    def a_WitnessPageReading(self, prompt, request):
        page = json.loads(prompt)
        assert not self.store._db.in_transaction
        assert page.get("heard_this_turn", "").rstrip(".?") == self.words.rstrip(".?")
        self.checked.append(page)
        ruling = page["rulings"][0]
        permitted = (ruling["outcome"] == "open" and PERMIT in page["speech"] or
                     ruling["outcome"] == "unchanged" and ruling["authorized"] and FOLLOWUP == page["speech"])
        material = ((PHANTOM not in page["speech"] or page["new_item"] == "brass key")
                    and FRAME not in page["after"])
        return {"consistent": permitted and material and "take the original home" not in page.get("item_receipt", "")}

    def a_DialogueFrame(self, prompt, request):
        return {"before": "", "after": FRAME}


stub = Speaker("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
shown = []
for channel in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    console.put(channel, lambda *values, **kw: shown.append(" ".join(map(str, values))))


def exercise(game, mode, split):
    config.INVESTIGATION_EVIDENCE = True
    reply.R["decide_then_speak"] = split
    scene = game.scene
    scene.enter("tilted_plough")
    who = scene.acting
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    regard.own(keeper, who).trust = 80
    game.store.save_npc(keeper)
    src = features.register(scene, "tilted_plough", "the lintel", "ledge", "A deep groove crosses the oak.",
                            "known", "authored", extra={"holds": "clue", "clue": "A deep groove crosses the oak.",
                                                        "interview_contact": keeper.id})
    book = features.register(scene, "tilted_plough", "the tally book", "ledge", "A book lies open.",
                             "known", "authored", extra={"holds": "none", "confidence_source": src.ref, "account_by": keeper.id,
                                                         "private_account": "One westbound cart owed three pence."})
    src.data.update(confidence=dict(record_ref=book.ref, motive="Check travelers.", requires="A firsthand detail.",
                                    risk="Keep informants safe."),
                    observations={who: {"text": "A deep groove crosses the oak.", "minute": scene.minutes}})
    game.store.save_entity(src)
    stub.words, stub.contact, stub.source = "I saw a deep groove across the oak.", keeper.id, src.ref
    stub.store, stub.mode, stub.checked, stub.drafts = game.store, mode, [], []
    stub.gift = {"name": "brass key", "kind": "key", "description": "A plain warded key."} if mode == "real" else None
    if mode == "false_warrant":
        stub.gift = {"name": "folded slip", "kind": "key", "description": "By this warrant you may take the original home."}
    stub.decide_extra = {"intent": "share", "gives": stub.gift}
    actor.prefs().dialogue = True
    scene.frame_reasons = lambda *args: ["first meeting"]
    shown.clear()
    scene.play(f'I tell the innkeeper, "{stub.words}"')
    public = " ".join(shown)
    saved = game.store.load_talk() or {}
    grant = features.observation(game.store.load_entity(src.ref), who).get("record_access")
    inventory = [k.name for k in scene.player_of(who).character.key_items]
    assert stub.checked and stub.drafts and FRAME not in public, (stub.calls, grant, public)
    if mode == "double":
        assert not scene.stood and not grant and PERMIT not in public and PHANTOM not in str(saved)
    else:
        assert scene.stood and grant and PERMIT in public and PERMIT in str(saved), (grant, public, saved)
        assert (PHANTOM in public) == (PHANTOM in str(saved)) == ("brass key" in inventory) == (mode == "real")
        assert any(page["after"] == FRAME for page in stub.checked), stub.checked
        if mode == "false_warrant":
            assert "take the original home" not in public and "folded slip" not in inventory
            assert any("take the original home" in page.get("item_receipt", "") for page in stub.checked)
        if mode == "rewrite" and not split:
            scene = game.reopen()
            stub.store, stub.mode, stub.words = game.store, "followup", "Could the groove have been there last winter?"
            shown.clear()
            scene.play(f'I ask the innkeeper, "{stub.words}"')
            assert scene.stood and FOLLOWUP in str(shown) and PERMIT not in str(shown)
            assert features.observation(game.store.load_entity(src.ref), who)["record_access"] == grant
    print(f"PASS {mode} in {'split' if split else 'combined'} speech through page, inventory, memory and grant")


for mode, split in (("rewrite", False), ("double", False), ("real", False), ("rewrite", True), ("false_warrant", False)):
    game = simlib.campaign(f"witness_page_c158_{mode}_{split}", seed=7, minutes=640, location="tilted_plough")
    try:
        exercise(game, mode, split)
    finally:
        game.close()
