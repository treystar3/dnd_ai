"""A compact second opinion on a disputed counter exchange cannot spend money or deliver goods."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import inventory, regard
from scenes import purchase_declaration
from ui.gui.handoff import AcceptedInput
from ui.gui.projection import public_receipts


class Reader(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The shopper wants one trail ration at this counter."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The shopper addressed this counter."}

    def a_CheckoutChoice(self, request, kwargs):
        assert not self.store._db.in_transaction
        self.choice_calls += 1
        if self.unavailable:
            from llm.errors import LLMError
            raise LLMError("unavailable counter reader")
        return self.choice


def exercise(name, deed, choice, status, *, price="", relation="posted", amount="", condition="", own=False,
             coins=550, enabled=True, override=None, count=1, unavailable=False):
    reader = Reader("warrior", 88)
    with patch.object(config, "CHECKOUT_CHOICE_SHADOW", enabled, create=True), \
            patch.dict(inventory.RULES, verify_purchase_authority=True), \
            simlib.install(reader), closing(simlib.campaign("checkout_choice_c182_" + name, seed=88,
                                                           location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        who = ws.acting
        ws.partner = next(n for n in ws.present if any(w.id == "flour" for w in ws.wares_of(n)))
        regard.meet(ws.partner, who, ws.minutes)
        ws.store.save_npc(ws.partner)
        customer = ws.player_of(who)
        customer.character.coins = coins
        if own:
            customer.character.inventory.append(inventory.make_good("trail_ration"))
        game.store.save_player(customer, who)
        reader.store, reader.choice_calls = game.store, 0
        reader.unavailable = unavailable
        reader.plan = [dict(kind="buy", ware="trail_ration", target=ws.partner.id, count=count)]
        line = " ".join(part for part in (deed, price, condition) if part) + "."
        reader.choice = dict(choice=choice, deed=deed, price=relation, price_words=price, amount=amount, prerequisite=condition)
        reader.choice.update(override or {})
        assert game.store.input_outcomes.reserve(who, name, line) == "accepted"
        submitted = AcceptedInput(line, name, line)
        with patch.object(purchase_declaration, "inspect", return_value=(False, {"basis": "original_declined"}, ())):
            ws.play(submitted)
        receipt = game.store.input_outcomes.get(who, name)
        reads = [op["purchase_authority"]["reading"] for op in receipt["operations"] if op.get("purchase_authority")]
        assert len(reads) == 1, (name, ws.ran, [(op["kind"], op.get("text")) for op in receipt["operations"]])
        reading = reads[0]
        study = reading.get("checkout_choice")
        assert reader.choice_calls == int(enabled) and bool(study) == enabled, (name, reader.choice_calls, reading)
        if enabled:
            assert study["result"] == status and study["can_settle"] is False, (name, study)
            exchange = study["exchange"]
            assert exchange["coin_from"] == exchange["goods_to"] == who
            assert exchange["goods_from"] == exchange["coin_to"] == ws.partner.id
            assert exchange["count"] == count and exchange["total"] == 15 * count
            assert exchange["owned_before"] == int(own), (name, exchange)
        ws = game.reopen(opening=False)
        c = ws.player_of(who).character
        assert (c.coins, sum(i.quantity for i in c.inventory if i.good == "trail_ration")) == (coins, int(own))
        assert game.store.input_outcomes.reserve(who, name, line) == "duplicate"
        ws.play(submitted)
        assert reader.choice_calls == int(enabled)
        receipts = game.store.input_outcomes.recent(who)
        assert public_receipts(receipts, "another-customer") == []


simlib.quiet_console()
cases = [
    ("acquire", "Put one trail ration in my pack at your posted price", "acquire", "needs_consent", {}),
    ("future_debt", "Mark down what I owe on one trail ration", "debt", "different_outcome", {}),
    ("sell_back", "Pay me for one trail ration", "reverse", "different_outcome", {"own": True}),
    ("pack_fee", "Wrap the one trail ration I already own", "work", "different_outcome", {"own": True}),
    ("witness", "Count me in for one trail ration", "acquire", "unverified_prerequisite", {"condition":"if the carter has signed"}),
    ("exact", "Count me in for one trail ration", "acquire", "needs_consent",
     {"price":"if the total is exactly fifteen copper", "relation":"exact", "amount":"fifteen copper"}),
    ("limit", "Count me in for one trail ration", "acquire", "needs_consent",
     {"price":"if the total is at most sixteen copper", "relation":"maximum", "amount":"sixteen copper"}),
    ("above_limit", "Count me in for one trail ration", "acquire", "price_mismatch",
     {"price":"if the total is at most fourteen copper", "relation":"maximum", "amount":"fourteen copper"}),
    ("under_exact", "Count me in for one trail ration", "acquire", "price_mismatch",
     {"price":"if the total is exactly eighteen copper", "relation":"exact", "amount":"eighteen copper"}),
    ("poor", "Put one trail ration in my pack at your posted price", "acquire", "unavailable", {"coins": 4}),
    ("bundle_total", "Count me in for two trail rations", "acquire", "needs_consent",
     {"price":"if the total is at most thirty copper", "relation":"maximum", "amount":"thirty copper", "count":2}),
    ("omitted_guard", "Count me in for one trail ration", "acquire", "unbound_words",
     {"condition":"if my sister asks for it", "override":{"prerequisite":""}}),
    ("wrong_amount", "Count me in for one trail ration", "acquire", "price_mismatch",
     {"price":"if the total is at most fourteen copper", "relation":"maximum", "amount":"fifteen copper"}),
    ("collusion", "Wrap the one trail ration I already own", "acquire", "needs_consent", {"own":True}),
    ("loss", "Put one trail ration in my pack at your posted price", "acquire", "no_read", {"unavailable":True}),
    ("switched_off", "Put one trail ration in my pack at your posted price", "acquire", "", {"enabled": False}),
]
errors = []
for key, words, choice, result, options in cases:
    try:
        exercise(key, words, choice, result, **options)
    except AssertionError as error:
        errors.append((key, str(error)[:500]))
    else:
        print("PASS", key, file=sys.__stdout__)
assert not errors, errors
