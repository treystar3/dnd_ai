"""(c122) The faces a witness knows supply dialogue, while the player's own name knowledge stays theirs."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import equipment, inventory, items, memory, obligations, public_identity, regard, reply as reply_rules
from engine.domain_events import Theft
from llm.contracts import ActionIntent, NPCAnswer, QuestOffer, WorkOffer
from npc import life
from npc.models import NPC


def run():
    stub = simlib.Stub("ranger", 17)
    simlib.install(stub)
    simlib.quiet_console()
    game = simlib.campaign("cavalier_dialogue", cls="ranger", seed=17, location="trading_square", minutes=660)
    try:
        scene = game.scene
        scene.enter("trading_square")
        who = scene.acting
        state = scene.player_of(who)
        state.character.name = "Vexila Quorin"
        state.character.look_text = "A face marked with a gold scar."
        state.character.passives.append(Passive(id="m", name="M", description="d", tier="light", mechanic=public_identity.KEY))
        hood = items.make("warded_hood", "common", 1)
        state.character.inventory.append(hood)
        equipment.equip(state.character, hood)
        assert public_identity.bind(state, who, hood, "Grey Heron")
        alias = public_identity.visible_ref(state, who)
        ada = NPC(id="ada", name="Ada", role="guard", people="human", location=state.location)
        bran = ada.model_copy(deep=True, update={"id":"bran","name":"Bran"})
        for npc in [ada, bran]:
            regard.meet(npc, who, 5).knows_as = "Vexila Quorin"
            memory.keep(npc, "I saw {them} steal a garnet brooch.", day=1, turn=1, minute=8,
                        subject=alias, kind="witnessed")
            game.store.save_npc(npc)
        scene.present = scene.residents = [ada, bran]

        def request(npc):
            talk = scene.talk_request(npc, who, "Do you recognize me?", convo=[], stance="", decide=False)
            request = life.reply_request(npc, game.store, game.world, scene.catalog, **talk.args)
            return request.prompt.render(), request.context["known"]

        masked, known = request(bran)
        assert "Vexila Quorin" not in masked and "gold scar" not in masked and "vexila" not in known, masked
        assert "Grey Heron" not in masked and "heron" not in known
        assert "garnet brooch" in masked and "warded hood" in masked
        decided, spoken = [], []
        stub.decide_extra = lambda prompt, _: decided.append(prompt) or {"learned_name":"Grey Heron"}
        stub.speech_extra = lambda prompt, _: spoken.append(prompt) or {"speech":"Good morning."}
        words = "I am Grey Heron."
        with patch.dict(reply_rules.R, decide_then_speak=True):
            talk = scene.talk_request(bran, who, words, convo=[], stance="", said=words)
        assert talk.decision is not None
        life.converse(bran, game.store, game.world, scene.catalog, **talk.args)
        assert decided and spoken and all("Vexila Quorin" not in p and "gold scar" not in p for p in decided + spoken)
        assert "garnet brooch" in decided[-1] and regard.of(bran, alias).knows_as == "Grey Heron"
        reply = NPCAnswer(to=who, learned_name="Grey Heron")
        life.apply_answer(bran, game.store, reply, who, "I am Grey Heron", "small_talk", True, "", face=alias)
        assert regard.of(bran, who).knows_as == "Vexila Quorin" and regard.of(bran, alias).knows_as == "Grey Heron"
        assert regard.of(bran, who).name_known
        equipment.unequip(state.character, "head")
        public_identity.observe_change(state, who, alias, [ada])
        plain, known = request(bran)
        assert "Vexila Quorin" in plain and "gold scar" in plain and "vexila" in known
        assert "garnet brooch" not in plain and "Grey Heron" not in plain
        informed, known = request(ada)
        assert "Grey Heron" not in informed and "heron" not in known and "garnet brooch" in informed
        equipment.equip(state.character, hood)
        life.apply_answer(ada, game.store, reply, who, "I am Grey Heron", "small_talk", False, "", face=alias)
        equipment.unequip(state.character, "head")
        informed, known = request(ada)
        assert "Grey Heron" in informed and "heron" in known and "garnet brooch" in informed
        assert any(m.subject == alias for m in ada.memories)
        for npc in [ada, bran]:
            scene.record_work_offer(WorkOffer(task="unload the copper ingots", minutes=60, pay=25), npc)
            scene.record_quest_offer(QuestOffer(kind="hunt", what="wolf"), npc)
        plain_offer = obligations.current(game.store, "request", bran.id, who)
        private_title = plain_offer.data["terms"]["title"]
        assert "copper ingots" in request(bran)[0] and private_title in request(bran)[0]
        equipment.equip(state.character, hood)
        masked = request(bran)[0]
        assert "copper ingots" not in masked and private_title not in masked, masked
        assert "copper ingots" in request(ada)[0] and private_title in request(ada)[0]
        assert scene.request_of(bran) is None
        scene.take_personal(bran)
        assert not state.quests
        coins = state.character.coins
        scene.on_work(ActionIntent(kind="work", target=bran.id), "I'll help for a while.")
        assert state.character.coins == coins and game.store.load_entity(plain_offer.ref).state == "offered"
        scene.present = scene.residents = [ada, bran]
        game.store.meta.minutes += 1
        private_note = "Bran hired Vexila Quorin to unload the copper ingots."
        regard.own(bran, who).journal_note = private_note
        with patch.object(scene, "note_due", return_value=True), patch.object(life, "generate", wraps=life.generate) as asked:
            scene.on_talk(ActionIntent(kind="talk", target=bran.id, speech="Good morning."), "Good morning.")
        prompts = [call.args[2].render() for call in asked.call_args_list if hasattr(call.args[2], "render")]
        assert prompts and all(private_note not in text for text in prompts)
        assert game.store.load_entity(plain_offer.ref).state == "offered"
        scene.present = scene.residents = [ada, bran]
        scene.record_work_offer(WorkOffer(task="mend the cartwheel", minutes=30, pay=10), bran)
        assert "cartwheel" in request(bran)[0] and "copper ingots" not in request(bran)[0]
        scene.record_quest_offer(QuestOffer(kind="gather", what="salt"), bran)
        alias_offer = scene.request_of(bran)
        assert alias_offer and alias_offer["title"] != private_title
        scene.take_personal(bran)
        assert state.quests[-1]["id"] == alias_offer["id"] and game.store.load_entity(plain_offer.ref).state == "offered"
        assert obligations.find(game.store, str(alias_offer["id"])).owner == who
        equipment.unequip(state.character, "head")
        assert scene.request_of(bran)["title"] == private_title
        assert "copper ingots" in request(bran)[0] and "cartwheel" not in request(bran)[0]
        scene.to_pack(inventory.make_good(alias_offer["good"], alias_offer["count"]))
        assert scene.turn_in(bran.id) == [] and state.quests[-1]["id"] == alias_offer["id"]
        public_identity.observe_change(state, who, alias, [bran])
        assert scene.turn_in(bran.id) and state.character.coins > coins
        equipment.equip(state.character, hood)
        nell = NPC(id="nell", name="Nell", role="guard", people="human", location=state.location)
        game.store.save_npc(nell)
        scene.present = scene.residents = [nell]
        scene.notice(Theft(minute=scene.minutes, place=state.location, took=True, item="a silver knife",
                           witnesses=(nell.id,)), nell)
        firsthand = next(m for m in nell.memories if m.kind == "witnessed" and "silver knife" in m.text)
        assert firsthand.subject == alias and "{them}" in firsthand.text and "Grey Heron" not in firsthand.text
        assert public_identity.known_names(scene, nell, who, alias) == ("Grey Heron",)
        remote = NPC(id="tess", name="Tess", role="guard", people="human", location="willowmead")
        assert not public_identity.known_names(scene, remote, who, alias)
        assert not public_identity.linked(nell, who)
        print("PASS names, remembered faces, private offers and payments follow the observer's evidence")
    finally:
        game.close()


if __name__ == "__main__":
    run()
