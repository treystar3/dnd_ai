"""(c170) Each material act and each listener receives only its own part of a declaration."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import inventory, pools, regard
from llm.contracts import ActionIntent
from scenes import custody_return


class Reader(simlib.Stub):
    def a_GiftInstruction(self, payload, kwargs):
        data = json.loads(payload)
        self.checked.append(data)
        recipient = next((key for key, aliases in data["people"].items() if self.address.casefold() in aliases), "")
        return dict(decision="withhold" if "only for" in data["declaration"] else "give_now",
                    recipient=recipient, addressed_as=self.address)

    def a_ScopedGiftInstruction(self, payload, kwargs):
        read = self.a_GiftInstruction(payload, kwargs)
        return {**read, "count": getattr(self, "read_count", json.loads(payload)["proposed_transfer"]["count"])}

    def a_ReturnRequest(self, payload, kwargs):
        data = json.loads(payload)
        self.checked.append(data)
        return dict(meaning="ask_now", holder=self.holder, address_words=self.address,
                    lot=self.lot, count=self.return_count)

    def a_HolderChoice(self, payload, kwargs):
        self.choices.append(json.loads(payload))
        return dict(choice=self.choice)

    def a_CustodyReading(self, payload, kwargs):
        data = json.loads(payload)
        self.verdicts.append(data)
        writing = str(data["speech"]) + str(data["other_writing"])
        if "I tended you earlier" in writing:
            return dict(matches=any("tended" in word for word in data["past_events"]), prior_hearing_claims=[])
        return dict(matches="healed the wound" not in writing, prior_hearing_claims=[])


def scoped(scene, kind, mode, source, target, **kw):
    item, count = kw.pop("item", "torch"), kw.pop("count", 1)
    intent = ActionIntent(kind=kind, target=target, item=item, count=count)
    values = dict(actor=scene.acting, source=source, deed=source, occurrence=2, mode=mode, recipients=(target,),
                  target=target, audience=(target,), terms=(), guard="", requires="none", depends_on=0,
                  item=item, count=count)
    intent._compound = SimpleNamespace(**(values | kw))
    intent._source_clause = source
    return intent


def run(flag):
    reader = Reader("warrior", 8)
    reader.checked, reader.choices = [], []
    simlib.install(reader)
    simlib.quiet_console()
    inventory.RULES["bind_typed_trades"] = flag
    game = simlib.campaign(f"compound_domains_c170_{int(flag)}", seed=8, minutes=600, location="tilted_plough")
    try:
        scene = game.scene
        scene.enter("tilted_plough")
        actor = scene.acting
        player = scene.player_of(actor)
        player.party = [dict(id=key, name=name, role="fighter", level=3, permanent=True, active=True, pronoun="she")
                        for key, name in (("h01", "Yana Finch"), ("h02", "Dena Crouch"))]
        player.party_mode = "with"
        player.character.inventory = [inventory.make_good("torch", 8)]
        game.store.save_player(player)
        npc = next(n for n in scene.present if n.role == "innkeeper")
        regard.set_trust(npc, actor, 70, "fixture")
        game.store.save_npc(npc)
        reader.address, reader.holder = "innkeeper", npc.id
        private = "Yana, the locket is beneath the millstone."
        src = "Innkeeper, here are two torches for you to keep."
        scene.last_text = private + " " + src
        scene.line_plan = [ActionIntent(kind="talk"), ActionIntent(kind="give")]

        def give(intent):
            scene.prepare_give(intent, intent._source_clause)
            scene.step, scene.plan_now = intent, [scene.line_plan[0], intent]
            def settle(_):
                if flag and scene.market_transfer_blocked(intent, intent._source_clause):
                    return
                scene.on_give(intent, intent._source_clause)
            with patch.object(scene, "on_talk"), patch.object(scene, "narrate"):
                scene.asked_operation("action:give", scene.last_text, settle)

        def stock():
            return sum(i.quantity for i in game.store.load_player().character.inventory)

        give(scoped(scene, "give", "act", src, npc.id, count=2))
        assert stock() == 6 and sum(i.quantity for i in game.store.load_npc(npc.id).possessions) == 2
        receipts = game.store.load_operations()["ops"][-1]["rows"]
        assert any(r["kind"] == "given" and r["to"] == npc.id and r["of"] == actor and r["count"] == 2 for r in receipts)
        assert reader.checked and private not in str(reader.checked)
        give(scoped(scene, "give", "act", src, npc.id, terms=("only for three silver",)))
        assert stock() == 6 and "only for three silver" in str(reader.checked[-1])
        reader.read_count = 2
        give(scoped(scene, "give", "act", src, npc.id, count=1))
        assert stock() == 6, "The proposed count contradicted the requested two."
        del reader.read_count
        for changes in (dict(actor="visitor"), dict(recipients=("hire:h01",)), dict(count=25),
                        dict(mode="permission"), dict(target="absent"), dict(item="sword")):
            step = scoped(scene, "give", "act", src, npc.id, count=2)
            for key, value in changes.items():
                setattr(step._compound, key, value)
            give(step)
            assert stock() == 6, changes
        step = scoped(scene, "give", "act", src, npc.id, count=12)
        give(step)
        assert stock() == 6
        reader.address = "Yana"
        src = "I hand my two torches to Yana."
        give(scoped(scene, "give", "act", src, "hire:h01", count=2))
        assert stock() == 4
        assert "torch" in str(game.store.load_player().party[0]["given"])
        assert sum(i.quantity for i in game.store.load_npc(npc.id).possessions) == 2
        reader.address = "innkeeper"
        reader.lot = game.store.load_npc(npc.id).possessions[0].uid
        src = "Innkeeper, would you return my torch?"
        step = scoped(scene, "talk", "return", src, npc.id)
        scene.last_text = private + " " + src
        reader.return_count, reader.choice = 1, "keep"
        decision = custody_return.prepare(scene, step, src)
        assert decision and decision.status == "keep" and not decision.uid
        assert private not in str(reader.choices) and private not in str(reader.checked)
        reader.choice = "uncertain"
        unsure = custody_return.prepare(scene, step, src)
        assert unsure.status != decision.status and not unsure.uid
        reader.choice, reader.return_count = "give_now", 2
        count_before = len(reader.choices)
        withheld = custody_return.prepare(scene, step, src)
        assert withheld and not withheld.uid and len(reader.choices) == count_before
        reader.return_count = 1
        yes = custody_return.prepare(scene, step, src)
        assert yes and yes.uid == reader.lot and yes.count == 1
        count_before = len(reader.choices)
        with patch.object(scene, "pack_slots", return_value=1):
            full = custody_return.prepare(scene, step, src)
        assert full.status == "capacity" and not full.uid and len(reader.choices) == count_before
        ambiguous = scoped(scene, "talk", "return", "Would you return my torch?", npc.id)
        ambiguous._compound_answer = "innkeeper"
        clarified = custody_return.prepare(scene, ambiguous, ambiguous._source_clause)
        assert clarified.uid == reader.lot and reader.checked[-1]["player_answer_to_who"] == "innkeeper"
        with patch.object(scene, "chime_in", wraps=scene.chime_in) as chime:
            scene.hire_talk(player.party[0], private, audience=("hire:h01",))
        chime.assert_not_called()
        scene = game.reopen(opening=False)
        player = scene.player_of(scene.acting)
        assert private in str(player.party[0]["talk"]) and private not in str(player.party[1])
        seen = []
        def reply(prompt):
            seen.append(prompt)
            return dict(speech="Maybe the cart has passed already.", gesture="", remember="", impression="")
        reader.companion = reply
        public = "Did the wagon reach the bridge?"
        scene.hire_talk(player.party[1], public, audience=("hire:h01", "hire:h02"))
        assert seen and private not in str(seen)
        assert public in str(player.party[0]["talk"]) and public in str(player.party[1]["talk"])
        ordinary = scoped(scene, "talk", "speech", public, npc.id)
        assert custody_return.CustodyPage.for_intent(ordinary, public) is not None, "ordinary speech needs a consequence check"
        healer = player.party[0]
        healer["role"] = "priest"
        health = pools.maximum(player.character, "health")
        words = "Yana, could you put those salves to work?"
        reader.verdicts = []
        for status in ("full", "treated", "cooldown"):
            player.character.health = float(health if status == "full" else health / 2)
            before = scene.minutes
            page = scene.tend_for_reply(healer, words)
            assert bool(healer.get("tended_at")) == (status != "full")
            assert scene.minutes - before == (10 if status == "treated" else 0)
            if status == "treated":
                assert pools.current(player.character, "health") > health / 2 and "restored" in page.fact
                previous = healer["tended_at"]
            elif status == "cooldown":
                assert pools.current(player.character, "health") == health / 2 and healer["tended_at"] == previous
            else:
                assert pools.current(player.character, "health") == health
            replies = []
            def tend_reply(prompt):
                replies.append(prompt)
                wrong = (len(replies) == 1 and status != "treated")
                return dict(speech="I healed the wound." if wrong else "I'll put these away for the moment.",
                            gesture="", remember="I healed the wound." if wrong else "", impression="")
            reader.companion = tend_reply
            with patch.object(scene, "companion_show") as show:
                scene.hire_talk(healer, words, audience=("hire:h01",), page_review=page)
            assert len(replies) == (1 if status == "treated" else 2), (status, replies)
            show.assert_called_once()
            assert page.fact in replies[0] and "healed the wound" not in str(healer["talk"])
        for who, expects_past in (("hire:h01", True), (npc.id, False)):
            step = scoped(scene, "talk", "speech", public, who)
            past = custody_return.CustodyPage.for_intent(step, public, scene=scene)
            assert past.accepts("I tended you earlier.") == expects_past
            assert past.accepts("I can fetch salve if you want it.")
            assert not past.accepts("I healed the wound.")
        scene.enter("tilted_plough")
        step = scoped(scene, "talk", "speech", public, npc.id)
        step.speech = public
        accepted = "I saw its rear wheel pass."
        drafts = []
        def local_reply(prompt, kwargs):
            drafts.append(prompt)
            return dict(speech=accepted if len(drafts) > 1 else "I healed the wound.", gesture="")
        reader.speech_extra = local_reply
        reader.decide_extra = dict(remember="I healed the wound.")
        from engine import reply as reply_rules
        reply_rules.R["decide_then_speak"] = flag
        reader.a_NPCReply = lambda prompt, kw: {**local_reply(prompt, kw), "intent": "small_talk"}
        def speak(_):
            scene.step = step
            scene.on_talk(step, public)
        receipt, _ = scene.asked_operation("action:talk", public, speak)
        assert receipt.state == "committed" and len(drafts) == 2, (receipt.failure, drafts)
        saved = game.store.load_npc(npc.id)
        assert accepted in saved.said and "healed the wound" not in str(saved.memories) + str(saved.said)
        reader.speech_extra = lambda *_: dict(speech="I healed the wound.", gesture="")
        reader.a_NPCReply = lambda *_: dict(intent="small_talk", speech="I healed the wound.", remember="I healed the wound.")
        receipt, _ = scene.asked_operation("action:talk", public, speak)
        saved = game.store.load_npc(npc.id)
        assert receipt.state == "committed" and receipt.undone
        assert "healed the wound" not in str(saved.memories) + str(saved.said)
        player = scene.player_of(scene.acting)
        player.party.append(dict(id="h03", name="Linn Rook", role="fighter", level=3, permanent=True, active=True))
        everyone = ("hire:h01", "hire:h02", "hire:h03")
        chosen = (everyone[0], everyone[2])
        words = "Yana and Linn, keep your place beside the water trough."
        assert scene.party_scoped_order("hold", chosen, everyone, words)
        assert [m["id"] for m in player.party if m.get("held_at")] == ["h01", "h03"]
        assert all(words in str(m.get("talk")) for m in player.party)
        assert not scene.party_scoped_order("follow", (everyone[0], "hire:absent"), everyone, "Follow.")
        assert [m["id"] for m in player.party if m.get("held_at")] == ["h01", "h03"]
        assert scene.party_scoped_order("hold", everyone, everyone, "Stay here.")
        assert scene.party_scoped_order("follow", chosen, chosen, "Walk at my shoulder.")
        player = game.store.load_player()
        assert player.party_mode == "with" and [m["id"] for m in player.party if m.get("held_at")] == ["h02"]
        assert "Walk at my shoulder." not in str(player.party[1]["talk"])
        import config
        from scenes import custody_address
        config.COMPOUND_ROUTING = True
        scene = game.reopen()
        names = list(custody_address.visible_people(scene, scene.acting))
        words = "Three chalk circles mark the ford."
        source = f'I call to everyone, "{words}"'
        audience = [everyone[0], *(who for who in names if who != everyone[0])]
        reader.a_CompoundPlan = lambda *_: dict(parts=[dict(source=source, speech=words, mode="speech",
                                                            hearing="public", to=audience)])
        reader.companion = lambda *_: dict(speech="I remember that crossing.", gesture="", remember="", impression="")
        scene.play(source)
        scene = game.reopen()
        for hire in scene.player_of(scene.acting).party:
            assert sum(t == words for _, t in hire["talk"]) == 1, hire
        for local in scene.present:
            assert sum(m.kind == "heard" and m.text == words for m in local.memories) == 1, local.id
        source = "Yana, Linn, wait by the whitewashed gate."
        reader.a_CompoundPlan = lambda *_: dict(parts=[dict(source=source, speech=source, mode="party",
                                                            command="hold", to=list(chosen))])
        scene.play(source)
        saved = game.store.load_player()
        assert all(m.get("held_at") == saved.location for m in saved.party)
        assert all(sum(t == source for _, t in m.get("talk", ())) == int(f"hire:{m['id']}" in chosen) for m in saved.party)
        words = "The north stair smells of beeswax."
        source = f'I call to everyone, "{words}"'
        reader.a_CompoundPlan = lambda *_: dict(parts=[dict(source=source, speech=words, mode="speech",
                                                            hearing="public", to=audience)])
        reader.companion = lambda *_: dict(speech="I healed the wound.", gesture="", remember="I healed the wound.", impression="")
        scene.play(source)
        scene = game.reopen()
        for hire in scene.player_of(scene.acting).party:
            assert sum(t == words for _, t in hire["talk"]) == 1, ("rejected reply swallowed the real words", hire["id"])
            assert "I healed the wound" not in str(hire)
        for local in scene.present:
            assert sum(m.kind == "heard" and m.text == words for m in local.memories) == 1, local.id
        pack = scene.player_of(scene.acting).character.inventory
        first, returned = (inventory.make_good("healing_draught", 3) for _ in range(2))
        first.source, returned.source = "shop", "from my sister"
        pack[:] = [first, returned]
        source = "I use the draught myself."
        step = scoped(scene, "use", "act", source, "", item="draught")
        step._compound_returned_lots = [returned.uid]
        used = []
        def consume(item, *, effects):
            assert effects == {"item": item.uid, "good": item.good, "consumer": scene.acting}
            used.append(item.source)
            return "used"
        with patch.object(scene, "narrate"), patch.object(scene, "frugal_save", return_value=False), \
                patch.object(scene, "consume", side_effect=consume):
            scene.on_use(step, source)
            assert used == ["from my sister"] and (first.quantity, returned.quantity) == (3, 2)
            step._compound_returned_lots = ["no-longer-in-pack"]
            scene.on_use(step, source)
            assert used == ["from my sister"] and (first.quantity, returned.quantity) == (3, 2)
    finally:
        game.close()


for trade in (True, False):
    run(trade)
print("PASS scoped gifts, returns, exact returned-item use, party orders, hearing and voiced tending under both trade settings")
