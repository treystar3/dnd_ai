"""An order and its posted-price tender describe one exchange for this customer."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from scenes import purchase_declaration
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The customer wants the selected goods."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The purchase was proposed."}


def exercise(name, line, *, quantity=0, key="trail_ration", count=2, coins=550, plus=0):
    reader = Reader("warrior", 88)
    with simlib.install(reader), patch.dict(inventory.RULES, verify_purchase_authority=True), closing(
            simlib.campaign("checkout_tender_c182_" + name, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        buyer = ws.acting
        seller = next(n for n in ws.present if any(w.id == "flour" for w in ws.wares_of(n)))
        ws.partner = seller
        regard.meet(seller, buyer, ws.minutes)
        ws.store.save_npc(seller)
        customer = ws.player_of(buyer)
        customer.character.coins = coins
        ws.store.save_player(customer, buyer)
        reader.plan = [dict(kind="buy", ware=key, target=seller.id, count=count)]
        submitted = AcceptedInput(line, name, line)
        expected = (coins - quantity * ({"flour": 8, "trail_ration": 15}[key] + plus), quantity)
        ordinary = ws.quote_ware

        def quote(npc, ware, *args, **kwargs):
            current = ordinary(npc, ware, *args, **kwargs)
            return current.model_copy(update={"price": current.price + plus}) if ware.id == key else current

        def holdings():
            char = game.store.load_player(buyer).character
            return char.coins, sum(item.quantity for item in char.inventory if item.good == key)

        with patch.object(ws, "quote_ware", side_effect=quote), patch.object(
                purchase_declaration, "inspect", return_value=(False, {"basis": "declined"}, ())) as reader_call:
            assert game.store.input_outcomes.reserve(buyer, name, line) == "accepted"
            ws.play(submitted)
        assert holdings() == expected, (holdings(), expected)
        receipt = game.store.input_outcomes.get(buyer, name)
        reads = [op["purchase_authority"]["reading"] for op in receipt["operations"] if op.get("purchase_authority")]
        checked = [r for r in reads if r.get("basis") == "posted_price_tender"]
        if quantity:
            proof, = checked
            assert (proof["payer"], proof["payee"], proof["total"]) == (buyer, seller.id, coins - expected[0])
            assert proof["order"] + " " + proof["tender"] == line
            assert not reader_call.called
        elif coins >= 30:
            assert not checked, checked
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(buyer, name, line) == "duplicate"
        ws.play(submitted)
        assert holdings() == expected


simlib.quiet_console()
order = "I buy two trail rations."
fee = "Deduct the listed price from my coins."
cases = [
    ("listed", order + " " + fee, {"quantity": 2}),
    ("posted", "Buy a sack of flour. I pay you the posted price.", {"key":"flour", "count":1, "quantity":1}),
    ("regular", "I purchase one trail ration. Bill me the regular price.", {"count":1, "quantity":1}),
    ("exact_source", "I\u2019ll buy one trail ration. I will hand you the asking price.", {"quantity":1}),
    ("model_changes_quantity", order + " I will pay the posted price to you.", {"count":1, "quantity":2}),
    ("regular_changed", order + " Bill me the regular price.", {"plus":4}),
    ("two_listings", "I buy two trail rations and a sack of flour. " + fee, {}),
    ("external", "The carter buys two trail rations. " + fee, {}),
    ("wrong_exchange", order + " Take the marked price out of my purse and refund me the balance.", {}),
    ("quoted_order", '"I will buy two trail rations." ' + fee, {}),
    ("embedded_role", order + " Take @amount from my purse at the posted price.", {}),
    ("sister", order + " Deduct the listed price from my sister's purse.", {}),
    ("different_payer", order + " My sister will pay you the posted price.", {}),
    ("return", order + " Return the posted price to me.", {}),
    ("order_reported", "He asks me to buy two trail rations. " + fee, {}),
    ("tender_quoted", order + ' She says, "Deduct the listed price from my coins."', {}),
    ("negated", "I will not buy two trail rations. " + fee, {}),
    ("ask", "Should I buy two trail rations? " + fee, {}),
    ("conditional_order", "If my sister agrees, I buy two trail rations. " + fee, {}),
    ("conditional_pay", order + " Deduct the listed price from my coins only when the barge arrives.", {}),
    ("after", order + " " + fee + " Only if you agree to wrap both.", {}),
    ("deferred", order + " Bill me the regular price tomorrow.", {}),
    ("different_price", order + " Bill me fourteen copper.", {}),
    ("different_thing", order + " Bill me the listed price for stitching my bag.", {}),
    ("swapped_arguments", order + " Take my purse for the listed price.", {}),
    ("opposite", order + " Pay me the listed price.", {}),
    ("poor", order + " " + fee, {"coins": 7}),
]
errors = []
for name, words, options in cases:
    try:
        exercise(name, words, **options)
    except AssertionError as error:
        errors.append((name, str(error)))
    else:
        print("PASS", name, file=sys.__stdout__)
assert not errors, errors
