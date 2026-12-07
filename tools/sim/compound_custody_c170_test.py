"""(c170) Custody checks keep a condition intact and ground the recipient's answer in an actual transfer."""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import inventory, quests, regard
from scenes import compound_turn, custody_return


def run(flag):
    stub = simlib.Stub("warrior", 8)
    simlib.install(stub)
    simlib.quiet_console()
    config.COMPOUND_ROUTING = True
    inventory.RULES["bind_typed_trades"] = flag
    game = simlib.campaign(f"compound_custody_c170_{int(flag)}", seed=8, minutes=600, location="tilted_plough")
    try:
        ws = game.scene
        ws.enter("tilted_plough")
        player = ws.player_of(ws.acting)
        player.party = [dict(id="ha", name="Leya Ash", role="fighter", level=3, permanent=True, active=True)]
        player.party_mode = "with"
        player.character.inventory = [inventory.make_good("torch", 7)]
        keeper = next(n for n in ws.present if n.role == "innkeeper")
        regard.set_trust(keeper, ws.acting, 70, "fixture")
        game.store.save_npc(keeper)
        game.store.save_player(player)
        guard = "Only if the first torch stayed in my pack"
        traces = []
        def gift(payload, _):
            data = json.loads(payload)
            traces.append(data)
            address = next((k for k, names in data["people"].items() if "innkeeper" in names), "")
            opposed = guard in data["declaration"] and data.get("prior_result", {}).get("transfer")
            opposed = opposed or ("separate personal gift" in data["declaration"] and data.get("ready_contract"))
            return dict(decision="withhold" if opposed else "give_now", recipient=address, addressed_as="innkeeper",
                        count=data["proposed_transfer"]["count"])
        def take_back(payload, _):
            data = json.loads(payload)
            traces.append(data)
            opposed = guard in data["declaration"] and data.get("prior_result", {}).get("transfer")
            return dict(meaning="mention" if opposed else "ask_now", holder=keeper.id, address_words="innkeeper",
                        lot=data["gift_lots"][0]["id"], count=1)
        facts = []
        def review(payload, _):
            facts.append(json.loads(payload)["outcome"])
            return dict(matches=True, prior_hearing_claims=[])
        stub.a_ScopedGiftInstruction, stub.a_ReturnRequest, stub.a_CustodyReading = gift, take_back, review
        stub.a_HolderChoice = lambda *_: dict(choice="give_now")
        prefix = "I give the innkeeper my first torch."
        first = dict(source=prefix, mode="act", kind="give", to=[keeper.id], item="torch")
        actual_gate = compound_turn.condition
        def credulous_gate(scene, step):
            if not step._compound.depends_on:
                return actual_gate(scene, step)
            prior = next(op for op in scene.line_ops if op.compound_occurrence == 1 and op.state == "committed")
            row = next(r for r in prior.rows if r["kind"] == "given")
            step._compound_result = dict(operation=prior.id, actor=prior.actor, target=row["to"], item="torch",
                                         count=row["count"], effect="give", transfer=True, success=True, declined=False)
            step._compound_prerequisite_met = True
            return "ready"
        for kind, deed in (("give", "I hand the innkeeper another torch."),
                           ("return", "I ask the innkeeper to return a torch.")):
            source = guard + ", " + deed
            second = dict(source=source, mode="act" if kind == "give" else "return", to=[keeper.id], item="torch",
                          after=1, requires="transfer", guard=guard, deed=deed)
            if kind == "give":
                second["kind"] = kind
            else:
                second["speech"] = deed
            stub.a_CompoundPlan = lambda *_: dict(parts=[first, second])
            before = inventory.count_of(ws.player_of(ws.acting).character.inventory, "torch")
            with patch.object(compound_turn, "condition", credulous_gate):
                ws.play(prefix + " " + source)
            assert traces[-1]["declaration"] == source, (kind, traces)
            proof = traces[-1]["prior_result"]
            assert (proof["actor"], proof["target"], proof["item"], proof["count"]) == (ws.acting, keeper.id, "torch", 1)
            assert inventory.count_of(game.store.load_player().character.inventory, "torch") == before - 1
            assert facts and any("torch" in fact.lower() for fact in facts), facts
            ws = game.reopen()
        player = ws.player_of(ws.acting)
        case = quests._quest("gather", "F", "Fetch the lamp gear", ws.minutes, good="torch", count=2)
        case.update(guild=False, issuer=keeper.id, issuer_name=keeper.name)
        player.quests = [case]
        game.store.save_player(player)
        before = inventory.count_of(player.character.inventory, "torch"), player.character.coins
        stable = game.store.load_npc(keeper.id)
        count = len(facts)
        prepared = []
        prepare_give = ws.prepare_give
        def inspect_prepared(step, text):
            prepare_give(step, text)
            assert step._scoped_gift
            prepared.append(custody_return.CustodyPage.for_intent(step, text, scene=ws).fact)
        stub.a_CompoundPlan = lambda *_: dict(parts=[first])
        with patch.object(ws, "prepare_give", inspect_prepared), patch.object(ws, "on_talk", wraps=ws.on_talk) as talk:
            ws.play(prefix)
        saved = game.store.load_player()
        assert (inventory.count_of(saved.character.inventory, "torch"), saved.character.coins) == before
        assert saved.quests == [case] and not game.store.load_question()
        assert game.store.load_npc(keeper.id).possessions == stable.possessions
        assert prepared == ["No gift was transferred to you."]
        assert not talk.called and len(facts) == count, "a protected lot elicited an unearned gift answer"
        rows = game.store.load_operations()["ops"][-1]["rows"]
        assert all(r["kind"] != "given" for r in rows)
        player = ws.player_of(ws.acting)
        other = quests._quest("gather", "F", "Stock the dispensary", ws.minutes, good="healing_draught", count=1)
        other.update(guild=False, issuer=keeper.id, issuer_name=keeper.name)
        player.quests.insert(0, other)
        player.character.inventory.append(inventory.make_good("healing_draught", 1))
        game.store.save_player(player)
        text = "I hand the innkeeper two torches."
        distinct = "I give the innkeeper two torches as a separate personal gift."
        stub.a_CompoundPlan = lambda *_: dict(parts=[{**first, "source": distinct, "count": 2}])
        ws.play(distinct)
        assert [q["id"] for q in game.store.load_player().quests] == [other["id"], case["id"]]
        assert game.store.load_player().character.coins == before[1]
        stub.a_CompoundPlan = lambda *_: dict(parts=[{**first, "source": text, "count": 2}])
        assert ws.market_people_here()
        ws.play(text)
        committed = next(op for op in ws.line_ops if op.compound_occurrence == 1 and op.state == "committed")
        result = compound_turn.receipt_of(committed)
        ws = game.reopen()
        saved = ws.player_of(ws.acting)
        ops = [op for op in game.store.load_operations()["ops"] if op["text"] == text and op.get("source_occurrence")]
        assert len(ops) == 1
        delivered = [row for row in ops[0]["rows"] if row["kind"] == "given"]
        if flag:
            assert saved.quests == [other, case] and (inventory.count_of(saved.character.inventory, "torch"), saved.character.coins) == before
            assert not delivered
        else:
            assert saved.quests == [other], saved.quests
            assert saved.character.coins == before[1] + quests.reward(case["letter"], False)[0]
            assert inventory.count_of(saved.character.inventory, "torch") == before[0] - 2
            assert len(delivered) == 1 and delivered[0]["count"] == 2 and delivered[0]["contract"] == case["id"]
            assert delivered[0]["of"] == ws.acting and delivered[0]["to"] == keeper.id
            assert delivered[0]["say"] in facts and case["title"] in delivered[0]["say"]
            assert (result["effect"], result["contract"], result["reward_copper"]) == (
                "handin", case["id"], saved.character.coins - before[1])
        assert inventory.count_of(saved.character.inventory, "healing_draught") == 1
        assert game.store.load_npc(keeper.id).possessions == stable.possessions
    finally:
        game.close()


for setting in (False, True):
    run(setting)
print("PASS qualified custody, partial surrender, exact single-job settlement, typed-market protection and true reply facts")
