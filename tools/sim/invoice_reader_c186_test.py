"""Two independent counter readings can propose an actionable quote without authorizing a debit."""
import json
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from llm import invoice_reader
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


def exercise(tag, source, purpose, objection=None, *, pending=False, answer="", funds=550, now=False, mode="invoices"):
    with closing(simlib.campaign("invoice_" + tag, location="trading_square", seed=88, minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        actor = ws.acting
        seller = next(n for n in ws.present if n.role == "baker")
        regard.meet(seller, actor, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        buyer = ws.player_of(actor)
        buyer.character.coins = funds
        game.store.save_player(buyer, actor)
        calls = []

        def read(task, system, prompt, schema, **kwargs):
            data = json.loads(prompt)
            assert data["declaration"] == source and seller.id not in prompt
            assert data["terms"]["quantity"] == 2 and data["terms"]["total_copper"] == 30
            calls.append(schema.__name__)
            if schema is invoice_reader.CounterPurpose:
                return schema(purpose=purpose)
            assert schema is invoice_reader.CheckoutObjection and objection is not None
            assert "purpose" not in data and "prior_vote" not in data
            return schema(objection=objection)

        def submit(scene, line, key):
            assert game.store.input_outcomes.reserve(actor, key, line) == "accepted"
            scene.play(AcceptedInput(line, key, line))

        records = []
        with patch.object(invoice_reader, "generate", side_effect=read), outcome_adapter.installed(
                ws, source, records, mode, posted_checkout=True):
            submit(ws, source, tag)
        ws = game.reopen(opening=False)
        assert calls == (["CounterPurpose", "CheckoutObjection"] if objection else ["CounterPurpose"]), (tag, calls)
        assert game.store.load_player(actor).character.coins == funds - (30 if now else 0), tag
        q = (game.store.load_question(actor) or {}).get("data", {}).get("purchase_choice")
        assert bool(q) == pending, (tag, q, records)
        assert not game.store.load_question("other_actor")
        if not pending:
            return
        assert (q["count"], q["key"], q["actor"], q["seller"], q["unit_price"]) == (2, "trail_ration", actor, seller.id, 15)
        ws.enter("trading_square")
        submit(ws, answer, "reply")
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(actor, "reply", answer) == "duplicate"
        ws.play(AcceptedInput(answer, "reply", answer))
        after = game.store.load_player(actor).character
        accepts = answer == "Yes."
        assert after.coins == funds - (30 if accepts else 0)
        assert sum(i.quantity for i in after.inventory if i.good == "trail_ration") == (2 if accepts else 0)


simlib.install(simlib.Stub("warrior", 88))
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
informal = "I'd like two trail rations to call my own. My purse covers the asking price."
exercise("accept", informal, "take_goods", "none", pending=True, answer="Yes.")
exercise("decline", informal, "take_goods", "none", pending=True, answer="No.")
exercise("service", "Will you waterproof my two trail rations?", "service")
exercise("objection", "Seal my two trail rations in wax.", "take_goods", "different_exchange")
exercise("unclear", "Would two trail rations suit a long crossing?", "information")
exercise("unfunded", informal, "take_goods", "none", funds=20)
exercise("existing", "Two trail rations, please. Bill their listed price.", "take_goods", "none", now=True)
exercise("assisted", informal, "take_goods", pending=True, answer="Yes.", mode="assisted")
exercise("incorrect_nomination", "I brought two trail rations from home.", "take_goods",
         pending=True, answer="No.", mode="assisted")
print("PASS a real priced offer, separate objection, actor-private choice, decline, reopen and exact-once settlement")
