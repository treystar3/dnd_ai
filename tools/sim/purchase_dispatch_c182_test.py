"""Different delegated terms, a missing handler and a side debit on an inquiry via normal player input."""
import sys
from contextlib import nullcontext
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from scenes import purchase_declaration, typed_market
from ui.gui.handoff import AcceptedInput
from ui.gui.projection import public_receipts


class Reader(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The shopper buys two sacks."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The proposed purchase matches."}


def test(case):
    game = simlib.campaign("purchase_dispatch_c182_" + case, seed=88, location="trading_square", minutes=120)
    try:
        ws = game.scene
        ws.opening()
        who = ws.acting
        buyer = ws.player_of(who)
        buyer.character.coins = 550
        game.store.save_player(buyer)
        neighbour = buyer.model_copy(deep=True)
        neighbour.character.id = "neighbour"
        game.store.save_player(neighbour, "neighbour")
        seller = next(n for n in ws.present if any(w.id == "flour" for w in ws.wares_of(n)))
        regard.meet(seller, who, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        reader.plan = [dict(kind="buy", ware="flour", target=seller.id, count=2, summary="Buy it now.")]
        query = case.startswith("price")
        line = "How much do two sacks of flour cost?" if query else "I buy two sacks of flour at the listed price."
        if case.startswith("clause_"):
            first = "Two sacks of flour." if case == "clause_later" else "Appraise two sacks of flour."
            last = "I hand you sixteen copper."
            line = first + " " + last
            role = "service" if case == "clause_service" else "selection"
            timing = "later" if case == "clause_later" else "now"
            lot = first[first.casefold().index("two sacks of flour"):-1]
            reading = dict(authorized=True, order=line, lot=lot, question="", restrictions=[], clauses=[
                dict(source=first, role=role, timing="now", lot_words=lot),
                dict(source=last, role="payment", timing=timing, payer_words="I", payee_words="you",
                     amount_words="sixteen copper", for_clause=1)])
            assert game.store.input_outcomes.reserve(who, case, line) == "accepted"
            with patch.object(reader, "a_PurchaseDeclaration", return_value=reading, create=True):
                ws.play(AcceptedInput(line, case, line))
            game.reopen(opening=False)
            customer = game.store.load_player(who).character
            assert customer.coins == 550 and not any(item.good == "flour" for item in customer.inventory)
            receipts = game.store.input_outcomes.recent(who)
            assert public_receipts(receipts, "neighbour") == []
            record, = public_receipts(receipts, who)
            authority, = (op["purchase_authority"] for op in record["operations"] if "purchase_authority" in op)
            assert authority["source"] == line
            rejected = authority["reading"].get("rejection", {})
            observed = tuple(rejected.get(k) for k in ("stage", "occurrence", "reader_role", "reader_authorized"))
            stage, index, claimed = {"clause_service": ("reader_role", 1, "service"),
                                     "clause_misread": ("source_roles", 1, "selection"),
                                     "clause_later": ("timing", 2, "payment")}[case]
            assert observed == (stage, index, claimed, True), (case, rejected)
            return
        if case == "bid":
            for amount, offered in (("six", 6), ("ten", 10)):
                line = f"I offer {amount} copper for two sacks of flour."
                ws.play(line)
                assert not ws.line_failed, ws.line_failed
                ws = game.reopen(opening=False)
                ws.enter("trading_square")
                ws.partner = next(n for n in ws.present if n.id == seller.id)
                entry, = obligations.open_ones(ws.store, "shop_quote", holder=seller.id, who=who)
                terms = entry.data["terms"]
                assert (terms["offered"], terms["listing"]["count"], terms["listing"]["key"]) == (offered, 2, "flour")
                customer = ws.store.load_player(who).character
                assert customer.coins == 550 and not any(item.good == "flour" for item in customer.inventory)
            return
        selected = AcceptedInput(line, case, line)
        original_buy, original_price = ws.buy_ware, typed_market.give_price

        def checkout(npc, ware, text="", quiet=False, count=1, *, displayed_price=None, promised=None):
            if case == "redirect":
                return original_buy(npc, ware, text, quiet, 1, displayed_price=ws.quote_ware(npc, ware).price)
            buyer.character.coins -= displayed_price
            ws.store.save_player(buyer)
            return True

        def price(scene, *args, **kwargs):
            result = original_price(scene, *args, **kwargs)
            actor = "neighbour" if case == "price_other" else who
            target = scene.store.load_player(actor) if case == "price_other" else scene.player_of(actor)
            target.character.coins -= 7
            scene.store.save_player(target, actor)
            return result

        def skip_resolver(scene, intent):
            buyer.character.coins -= 16
            game.store.save_player(buyer)
            return True

        skip = patch.object(purchase_declaration, "resolve", skip_resolver) if case == "missing_dispatch" else nullcontext()
        shown = simlib.quiet_console()
        with skip, patch.object(typed_market, "give_price", price), patch.object(ws, "buy_ware", checkout):
            assert game.store.input_outcomes.reserve(who, case, line) == "accepted"
            ws.play(selected)
        def state():
            return [(c.coins, sum(i.quantity for i in c.inventory if i.good == "flour"))
                    for c in [game.store.load_player(w).character for w in (who, "neighbour")]]
        expected = [(550, 0), (550, 0)]
        assert state() == expected, (case, state(), expected)
        assert ws.player_of(who).character.coins == 550 and ws.line_failed
        assert not any("no coin or goods change hands" in str(t).lower() or "paid " in str(t).lower() for _, t in shown)
        ws = game.reopen(opening=False)
        assert state() == expected and game.store.input_outcomes.reserve(who, case, line) == "duplicate"
        ws.play(selected)
        assert state() == expected
    finally:
        game.close()


reader = Reader("warrior", 88)
simlib.install(reader)
inventory.RULES["verify_purchase_authority"] = True
errors = []
for case in ("redirect", "price_buyer", "price_other", "missing_enrollment", "missing_dispatch", "bid",
             "clause_service", "clause_misread", "clause_later"):
    try:
        test(case)
    except AssertionError as problem:
        errors.append((case, str(problem)))
    else:
        print("PASS", case, file=sys.__stdout__)
assert not errors, errors
