"""An admitted, fully sourced counter order can settle once without another language-model read."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard, typed_trade
from llm import outcome_reader
from scenes import inference_frame, purchase_declaration, typed_market
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


class Stub(simlib.Stub):
    def a_AuditVerdict(self, prompt, options):
        return {"matches": True, "reason": "This is the shopper at the counter."}


def exercise(tag, source, *, ware="trail_ration", count=3, debit=0, enabled=True, authority=False,
             ref_deed=None, ambiguous=False, repriced=False, standing=0, coins=550, attempted_total=None, recover=False):
    with closing(simlib.campaign("posted_checkout_" + tag, location="trading_square", minutes=120, seed=88)) as game:
        ws = game.scene
        ws.enter("trading_square")
        actor = ws.acting
        seller = next(n for n in ws.present if n.role == ("chandler" if ware == "bandage" else "baker"))
        regard.meet(seller, actor, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        if ambiguous:
            twin = seller.model_copy(deep=True, update={"id":"another_merchant"})
            ws.present.append(twin)
            game.store.save_npc(twin)
            ws.partner = None
        player = ws.player_of(actor)
        player.character.coins = coins
        game.store.save_player(player,actor)
        promised = None
        if standing:
            terms = typed_trade.Quote(actor, player.location, seller.id, "ware", ware, count, standing)
            promised = typed_market.offer(ws, terms, ware, binding=True)
        _, refs = outcome_reader.menu(inference_frame.build(ws))
        target = next(k for k,v in refs.items() if v["kind"] == "goods" and v["id"] == ware and v["seller"] == seller.id)
        listener = next(k for k,v in refs.items() if v["id"] == seller.id)
        proposal = dict(words=source, effect="acquire", who="self", timing="now", amount=count,
                        condition="", price_words="", target=target, listener=listener) | (ref_deed or {})
        records = []
        live_price = ws.quote_ware
        prices_changed = False
        def choose(*args, **kwargs):
            nonlocal prices_changed
            prices_changed = repriced
            return outcome_reader.OutcomeReading(deeds=[proposal])
        def price(npc, item, *args, **kwargs):
            quoted = live_price(npc, item, *args, **kwargs)
            return quoted.model_copy(update={"price":quoted.price + 2}) if prices_changed and item.id == ware else quoted
        request = AcceptedInput(source, tag, source)
        with patch.object(outcome_reader, "generate", side_effect=choose), \
             patch.object(ws, "quote_ware", side_effect=price), \
             patch.object(ws, "audit_plan", wraps=ws.audit_plan) as audit, \
             patch.object(purchase_declaration, "read_declaration", return_value=None) as reread, \
             outcome_adapter.installed(ws, source, records, "outcomes", posted_checkout=enabled, recover_checkout=recover):
            assert game.store.input_outcomes.reserve(actor, tag, source) == "accepted"
            ws.play(request)
        receipt = game.store.input_outcomes.get(actor, tag)
        proofs = [op["purchase_authority"]["reading"] for op in receipt["operations"] if op.get("purchase_authority", {}).get("mode") == "buy"]
        passed = [p for p in proofs if p.get("basis") == "scoped_posted_checkout"]
        assert bool(passed) == authority, (tag, proofs, records)
        if authority:
            assert audit.call_count == reread.call_count == 0, (tag, audit.call_count, reread.call_count)
            assert passed[0]["source"] == source and passed[0]["total_copper"] == (debit if attempted_total is None else attempted_total)
            assert (passed[0]["actor"], passed[0]["seller"]) == (actor, seller.id)
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(actor, tag, source) == "duplicate"
        ws.play(request)
        now = game.store.load_player(actor).character
        assert now.coins == coins-debit and sum(i.quantity for i in now.inventory if i.good == ware) == (count if debit else 0), (tag, now.coins)
        assert not (game.store.load_question(actor) or {}).get("data", {}).get("purchase_choice"), tag
        quotes = obligations.open_ones(game.store, "shop_quote", who=actor)
        assert [entry.ref for entry in quotes] == ([promised.ref] if promised else [])
        if promised:
            ws.enter(player.location)
            standing_offers = typed_market.binding_offers(ws, actor)
            assert any(entry.ref == promised.ref and q == terms for entry, q in standing_offers), (tag, standing_offers, quotes)
            words = "I accept your offer."
            accepted = AcceptedInput(words, "take-personal-quote", words)
            with patch.object(stub, "plan", [dict(kind="buy", target=seller.id, ware="flour")]):
                assert game.store.input_outcomes.reserve(actor, accepted.request_id, words) == "accepted"
                ws.play(accepted)
            ws = game.reopen(opening=False)
            assert game.store.input_outcomes.reserve(actor, accepted.request_id, words) == "duplicate"
            ws.play(accepted)
            now = game.store.load_player(actor).character
            assert now.coins == coins - standing * count and sum(i.quantity for i in now.inventory if i.good == ware) == count
        if authority:
            assert not game.store.load_question(actor)


stub = Stub("warrior", 88)
simlib.install(stub)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
order = "Three trail rations, please. Bill their listed price."
options = [
    ("baseline", order, {"enabled":False}),
    ("multiple", order, {"debit":45,"authority":True}),
    ("bandage", "One bandage, if you please. Deduct its marked price.", {"ware":"bandage","count":1,"debit":20,"authority":True}),
    ("seller_order", "Sell me a sack of flour.", {"ware":"flour","count":1,"debit":8,"authority":True}),
    ("different_service", "Three trail rations. Bill me for wrapping them.", {}),
    ("condition", "Three trail rations, if they are fresh. Bill their listed price.", {}),
    ("report", "My sister asked you to sell me three trail rations.", {}),
    ("permission", "You may sell me three trail rations.", {}),
    ("ability", "You can sell me three trail rations.", {}),
    ("combined_permission", "You may sell me three trail rations.", {"recover":True}),
    ("price_question", "What is the marked price of three trail rations?", {}),
    ("different_payer", "Three trail rations. Bill their listed price to my sister.", {}),
    ("contradictory_count", order, {"ref_deed":{"amount":2}}),
    ("wrong_lot_pronoun", "Three trail rations, please. Bill its marked price.", {}),
    ("ambiguous_counter", order, {"ambiguous":True,"ref_deed":{"listener":""}}),
    ("price_changed", order, {"repriced":True}),
    ("prior_discount", order, {"standing":10}),
    ("insufficient_coins", order, {"coins":44, "authority":True, "attempted_total":45}),
]
failures = []
for key, words, fields in options:
    try:
        exercise(key, words, **fields)
        print("PASS", key)
    except AssertionError as error:
        failures.append(key)
        print("FAIL", key, error)
assert not failures, failures
