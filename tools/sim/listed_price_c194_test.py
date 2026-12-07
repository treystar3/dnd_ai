"""An experimental reader can request a price without acquiring the goods or making a promise."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from llm import outcome_reader
from scenes import inference_frame, typed_market
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


def exercise(role, ware, source, count, proposed_count, expect_quote):
    with closing(simlib.campaign("listed_price_" + ware + str(proposed_count), location="trading_square", minutes=120, seed=88)) as game:
        scene = game.scene
        scene.enter("trading_square")
        actor = scene.acting
        seller = next(person for person in scene.present if person.role == role)
        regard.meet(seller, actor, scene.minutes)
        game.store.save_npc(seller)
        scene.partner = seller
        _, refs = outcome_reader.menu(inference_frame.build(scene))
        target, item = next((key, row) for key, row in refs.items() if row.get("id") == ware and row.get("seller") == seller.id)
        listener = next(key for key, row in refs.items() if row.get("id") == seller.id)
        reading = outcome_reader.OutcomeReading(deeds=[dict(words=source, effect="price", timing="now", who="self",
                target=target, listener=listener, amount=proposed_count, condition="", price_words="")])
        original = game.store.load_player(actor).character
        records = []
        shown.clear()
        request = AcceptedInput(source, "check-list-price", source)
        with patch.object(outcome_reader, "generate", return_value=reading), outcome_adapter.installed(scene, source, records, "outcomes"):
            assert game.store.input_outcomes.reserve(actor, request.request_id, source) == "accepted"
            scene.play(request)
        receipt = game.store.input_outcomes.get(actor, request.request_id)
        answers = [op["purchase_authority"] for op in receipt["operations"] if op.get("purchase_authority", {}).get("answered")]
        if expect_quote:
            assert len(answers) == 1, (source, answers, shown)
            assert records[0]["posted_checkout"]["status"] == "handed_to_authority"
            answer, = answers
            assert answer["answered"] == dict(quantity=count, total_copper=count * item["unit_copper"])
            assert (answer["terms"]["actor"], answer["terms"]["seller"], answer["terms"]["key"]) == (actor, seller.id, ware)
            rows, goods = typed_market.catalog(scene, actor, refresh=False)
            from engine.typed_trade import Quote
            _, label = typed_market.names(scene, Quote(**answer["terms"]), goods)
            assert ("note", typed_market.price_line(label, count * item["unit_copper"])) in shown, shown
        else:
            assert records[0]["posted_checkout"]["status"] != "handed_to_authority", (source, records)
            assert all(a["terms"]["count"] == count for a in answers), (source, answers)
        reopened = game.reopen(opening=False)
        assert game.store.input_outcomes.get(actor, request.request_id) == receipt
        assert game.store.input_outcomes.reserve(actor, request.request_id, source) == "duplicate"
        reopened.play(request)
        after = game.store.load_player(actor).character
        assert (after.coins, after.inventory) == (original.coins, original.inventory)
        assert not obligations.open_ones(game.store, "shop_quote", who=actor)
        assert not (game.store.load_question(actor) or {}).get("data", {}).get("purchase_choice")


simlib.install(simlib.Stub("warrior", 88))
shown = simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
exercise("chandler", "bandage", "How much would three bandages come to?", 3, 3, True)
exercise("baker", "trail_ration", "What would the till show for two trail rations?", 2, 2, True)
exercise("baker", "trail_ration", "What would the till show for two trail rations?", 2, 4, False)
exercise("baker", "trail_ration", "How much would you charge to wrap the three trail rations I packed?", None, 3, False)
exercise("baker", "trail_ration", "What would two baskets of three trail rations cost?", None, 3, False)
exercise("chandler", "bandage", "How much for two bandages delivered to the tower?", None, 2, False)
exercise("baker", "trail_ration", "Would two trail rations cost less at the next stall?", None, 2, False)
exercise("chandler", "bandage", "What would two bandages cost me tomorrow?", None, 2, False)
exercise("baker", "trail_ration", "What is your asking price for a pair of trail rations?", 2, 2, True)
print("PASS listed price authority, page, duplicate and reopen")

