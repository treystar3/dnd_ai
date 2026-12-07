"""A grounded purchase keeps its buyer, goods and price condition through settlement."""
import sys
from contextlib import closing, contextmanager, nullcontext
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor as acting_actor, inventory, money, regard, typed_trade
from llm import outcome_reader
from scenes import inference_frame, purchase_declaration, typed_market
from scenes.world import Interrupt
from tools import outcome_adapter
from ui import console
from ui.gui.handoff import AcceptedInput


class Stub(simlib.Stub):
    def a_AuditVerdict(self, prompt, options):
        return {"matches": True}


def submit(ws, words, ident, ware, count, *, effect="acquire", condition="", price="", interrupt=False):
    actor = ws.acting
    _, refs = outcome_reader.menu(inference_frame.build(ws))
    seller = ws.partner.id
    target = next(key for key, row in refs.items() if row.get("seller") == seller and row.get("id") == ware)
    listener = next(key for key, row in refs.items() if row.get("id") == seller)
    deed = dict(words=words, effect=effect, who="self", timing="conditional" if condition else "now",
                target=target, listener=listener, amount=count, condition=condition, price_words=price)
    request = AcceptedInput(words, ident, words)
    assert ws.store.input_outcomes.reserve(actor, ident, words) == "accepted"
    shown.clear()
    with patch.object(outcome_reader, "generate", return_value=outcome_reader.OutcomeReading(deeds=[deed])), \
         patch.object(purchase_declaration, "read_declaration", return_value=None) as second_reader, \
         outcome_adapter.installed(ws, words, [], "outcomes", posted_checkout=True):
        try:
            ws.play(request)
        except Interrupt:
            assert interrupt, ident
        else:
            assert not interrupt, ident
    assert ws.acting == actor
    return request, ws.store.input_outcomes.get(actor, ident), list(shown), second_reader.call_count


def scene_for(game, actor):
    return game.scene if game.scene.acting == actor else game.session.scene(
        game.catalog, game.store.load_player(actor), out=console.channel())


def at_counter(game, actor, role):
    ws = scene_for(game, actor)
    ws.enter("trading_square")
    seller = next(npc for npc in ws.present if npc.role == role)
    regard.meet(seller, actor, ws.minutes)
    ws.store.save_npc(seller)
    ws.partner = seller
    return ws


@contextmanager
def stow_before_purchase(game, ws, witness):
    operation = ws.operation
    second_scene = scene_for(game, witness)
    committed = []

    def open_operation(kind, *args, **kwargs):
        if kind == "action:buy" and not committed:
            with acting_actor.bind(second_scene.actor), game.store.character_rows(witness), \
                 second_scene.operation("test:stow", "I stow my salt.") as second:
                second_scene.to_pack(inventory.make_good("salt"))
            assert second.state == "committed"
            committed.append(second.id)
        return operation(kind, *args, **kwargs)

    with patch.object(ws, "operation", side_effect=open_operation):
        yield
    assert len(committed) == 1 and game.store.find_operation(committed[0])["actor"] == witness


def exercise(name, words, count, *, ware="trail_ration", condition="", price="", bought=0, quote=0,
             listed=False, other=False, held=0, interrupt=False, concurrent=False, unmet=None, false_draft=""):
    with closing(simlib.campaign("purchase_handoff_" + name, location="trading_square", minutes=120, seed=88)) as game:
        main = game.scene.acting
        shopper = game.scene.player_of(main)
        shopper.character.coins = 100
        visitor = shopper.model_copy(deep=True)
        visitor.character.id = "visitor"
        actor, witness = ("visitor", main) if other else (main, "visitor")
        if held:
            player = visitor if other else shopper
            player.character.inventory.append(inventory.make_good(ware, held))
        game.store.save_player(shopper, main)
        game.store.save_player(visitor, "visitor")
        role = "baker" if ware == "trail_ration" else "chandler"
        ws = at_counter(game, actor, role)
        seller = ws.partner.id
        if listed:
            first, initial, displayed, _ = submit(ws, "How much for three bandages?", "ask", ware, 3, effect="price")
            assert ("note", "three bandages: 60 copper") in displayed, displayed
            game.reopen(opening=False)
            ws = at_counter(game, actor, role)
            assert ws.store.input_outcomes.get(actor, first.request_id) == initial
        if interrupt:
            ws.crash_after_commit = "action:buy"
        hook = stow_before_purchase(game, ws, witness) if concurrent else nullcontext()
        writer = patch.object(model, "a_Narration", return_value={"text": false_draft}) if false_draft else nullcontext()
        with hook, writer as write, patch.object(ws, "narrate", wraps=ws.narrate) as narrate:
            request, receipt, page, rereads = submit(ws, words, name, ware, count, condition=condition, price=price, interrupt=interrupt)
        game.reopen(opening=False)
        reopened = scene_for(game, actor)
        if interrupt:
            shown.clear()
            assert reopened.recover_unshown()
            page += shown
            receipt = game.store.input_outcomes.get(actor, name)
        saved = game.store.load_player(actor).character
        total = bought * (15 if ware == "trail_ration" else 20)
        received = sum(i.quantity for i in saved.inventory if i.good == ware)
        assert (saved.coins, received) == (100 - total, held + bought), (name, saved.coins, page)
        paid = [op for op in receipt["operations"] if op.get("purchase", {}).get("observed", {}).get("debit")]
        visible = " ".join(line for _, line in page)
        if bought:
            assert len(paid) == 1 and rereads == 0, (name, paid, rereads)
            assert paid[0]["stood"] and paid[0]["result_facts"] == dict(bought=ware, quantity=bought, paid=total, seller=seller)
            assert (paid[0]["purchase"]["terms"]["buyer"], paid[0]["purchase"]["terms"]["seller"]) == (actor, seller)
            assert any(kind == "ledger" and "paid " + money.fmt(total).casefold() in line.casefold()
                       and ware.replace("_", " ") in line and money.fmt(saved.coins) in line
                       for kind, line in page), page
            if false_draft:
                prompts = [call.args[0] for call in write.call_args_list]
                assert false_draft not in visible, (name, page)
                assert any(money.words(total) in prompt or money.fmt(total) in prompt for prompt in prompts), prompts
        else:
            assert not paid and "paid " not in visible.casefold(), page
            if quote:
                assert any(str(quote) + " copper" in line and ("bandage" if ware == "bandage" else "ration") in line
                           for _, line in page), (name, page)
            if unmet:
                basis, ceiling = unmet
                briefs = [call.args[0] for call in narrate.call_args_list if call.args]
                assert any(basis in brief and any(term.kind == "quote" and term.amounts == (quote, ceiling)
                           for term in getattr(brief, "terms", ())) for brief in briefs), briefs
                assert "yet to accept" not in visible.casefold(), page
        bystander = game.store.load_player(witness).character
        assert bystander.coins == 100 and not any(i.good == ware for i in bystander.inventory)
        if concurrent:
            assert any(i.good == "salt" for i in bystander.inventory)
        assert receipt == game.store.input_outcomes.get(actor, name)
        assert game.store.input_outcomes.reserve(actor, name, words) == "duplicate"
        reopened.play(request)
        assert saved == game.store.load_player(actor).character and receipt == game.store.input_outcomes.get(actor, name)


def cap(name, limit, **expected):
    condition = f"provided the pair costs no more than {limit} copper"
    exercise(name, "I'll buy two trail rations " + condition + ".", 2, condition=condition,
             price=f"no more than {limit} copper", **expected)


def conflicting_prices(name, words, unit_price, *, reopen, explicit_offer=False):
    with closing(simlib.campaign("handoff_same_lot_" + name, location="trading_square", minutes=120, seed=88)) as game:
        actor = game.scene.acting
        ws = at_counter(game, actor, "baker")
        buyer = ws.player_of(actor)
        buyer.character.coins = 100
        ws.store.save_player(buyer, actor)
        terms = typed_trade.Quote(actor, buyer.location, ws.partner.id, "ware", "flour", 3, unit_price)
        promised = typed_market.offer(ws, terms, "three sacks of flour", binding=True)
        _, _, page, _ = submit(ws, "How much for three sacks of flour?", "price", "flour", 3, effect="price")
        assert ("note", "three sacks of flour: 24 copper") in page, page
        if reopen:
            game.reopen(opening=False)
            ws = at_counter(game, actor, "baker")
        accepted, receipt, page, _ = submit(ws, words, "response", "flour", 3)
        ws = game.reopen(opening=False)
        saved = game.store.load_player(actor).character
        quantity = sum(item.quantity for item in saved.inventory if item.good == "flour")
        debit = 100 - saved.coins
        if explicit_offer:
            assert (debit, quantity) == (terms.total, 3), (name, debit, quantity, page)
        else:
            assert (debit, quantity) in {(0, 0), (24, 3)}, (name, debit, quantity, page)
            if not debit:
                assert game.store.load_entity(promised.ref).state == "offered"
                if "three sacks" in words:
                    refusal = " ".join(line.casefold() for _, line in page)
                    assert "three sacks of flour" in refusal and "a sack of flour" not in refusal, page
        paid = [op["purchase"]["observed"]["debit"] for op in receipt["operations"] if op.get("purchase", {}).get("observed")]
        assert paid == ([debit] if debit else []), (name, paid, page)
        assert game.store.input_outcomes.reserve(actor, "response", words) == "duplicate"
        ws.play(accepted)
        assert receipt == game.store.input_outcomes.get(actor, "response") and saved == game.store.load_player(actor).character


def unrelated_offer(stale):
    with closing(simlib.campaign("handoff_other_offer_" + str(stale), location="trading_square", minutes=120, seed=88)) as game:
        actor = game.scene.acting
        ws = at_counter(game, actor, "baker")
        seller = ws.partner.id
        buyer = ws.player_of(actor)
        buyer.character.coins = 100
        ws.store.save_player(buyer, actor)
        terms = typed_trade.Quote(actor, buyer.location, seller, "ware", "flour", 1, 5)
        promise = typed_market.offer(ws, terms, "a sack of flour", binding=True)
        _, _, page, _ = submit(ws, "How much for three trail rations?", "price", "trail_ration", 3, effect="price")
        assert ("note", "three trail rations: 45 copper") in page
        game.reopen(opening=False)
        ws = at_counter(game, actor, "baker")
        quote = ws.quote_ware

        def current_price(npc, item, *args, **kwargs):
            result = quote(npc, item, *args, **kwargs)
            return result.model_copy(update={"price": result.price + 4}) if item.id == "trail_ration" else result

        with patch.object(ws, "quote_ware", side_effect=current_price) if stale else nullcontext():
            yes, receipt, page, _ = submit(ws, "Yes.", "assent", "flour", 1)
        game.reopen(opening=False)
        ws = at_counter(game, actor, "baker")
        customer = ws.store.load_player(actor).character
        assert customer.coins == 100 and not any(item.good in {"flour", "trail_ration"} for item in customer.inventory), page
        assert ws.store.load_entity(promise.ref).state == "offered"
        assert ws.store.input_outcomes.reserve(actor, "assent", str(yes)) == "duplicate"
        ws.play(yes)
        assert ws.store.input_outcomes.get(actor, "assent") == receipt
        words = "I accept your offer for a sack of flour."
        named, final, page, _ = submit(ws, words, "explicit", "flour", 1)
        game.reopen(opening=False)
        saved = game.store.load_player(actor).character
        assert saved.coins == 95 and sum(item.quantity for item in saved.inventory if item.good == "flour") == 1, page
        assert not any(item.good == "trail_ration" for item in saved.inventory)
        assert game.store.input_outcomes.reserve(actor, "explicit", words) == "duplicate"
        game.scene.play(named)
        assert game.store.input_outcomes.get(actor, "explicit") == final and game.store.load_player(actor).character == saved


model = Stub("warrior", 88)
simlib.install(model)
shown = simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True

cap("boundary", "thirty", bought=2)
cap("over", "twenty-nine", quote=30, unmet=("total", 29))
cap("recovery", "forty", bought=2, interrupt=True)
cap("concurrent_revision", "forty", concurrent=True, quote=30)
exercise("other_buyer", "I'll buy two bandages if their total is at most forty copper.", 2, ware="bandage",
         condition="if their total is at most forty copper", price="at most forty copper", other=True, bought=2)
exercise("unit_cap", "I'll buy two bandages if they cost no more than twenty copper each.", 2, ware="bandage",
         condition="if they cost no more than twenty copper each", price="no more than twenty copper each", bought=2)
exercise("unit_cap_over", "I'll buy two bandages if they cost no more than nineteen copper each.", 2, ware="bandage",
         condition="if they cost no more than nineteen copper each", price="no more than nineteen copper each",
         quote=40, unmet=("unit price", 19))
exercise("conflicting_unit", "I'll buy two bandages if they cost no more than twenty copper each in total.", 2, ware="bandage",
         condition="if they cost no more than twenty copper each in total", price="no more than twenty copper each")
exercise("marked_shelf", "I will take two bandages at the marked price.", 2, ware="bandage", price="at the marked price", bought=2)
exercise("listed_shelf", "Charge me the listed price for two bandages.", 2, ware="bandage", price="the listed price", bought=2)
exercise("wrong_paid_prose", "Charge me the listed price for two bandages.", 2, ware="bandage", price="the listed price", bought=2,
         false_draft="You slide three copper pieces across the counter. The chandler hands you two bandages.")
exercise("fronted_shelf", "At the marked price, I'll buy two bandages.", 2, ware="bandage", price="the marked price", bought=2)
exercise("fronted_condition", "If the pair costs no more than forty copper, I'll buy two bandages.", 2, ware="bandage",
         condition="If the pair costs no more than forty copper", price="no more than forty copper", bought=2)
exercise("personal_order", "Two bandages for me, provided the pair costs no more than forty copper.", 2, ware="bandage",
         condition="provided the pair costs no more than forty copper", price="no more than forty copper", bought=2)
exercise("shelf_other_payer", "Charge my brother the listed price for two bandages.", 2, ware="bandage", price="the listed price")
exercise("shelf_fee", "Charge me the listed price for sterilizing my two bandages.", 2, ware="bandage", price="the listed price", held=2)
exercise("different_payer", "I'll buy two bandages if the bill goes to my brother.", 2, ware="bandage",
         condition="if the bill goes to my brother", other=True)
exercise("service", "I'll pay for sterilizing my two bandages if the total is at most forty copper.", 2, ware="bandage",
         condition="if the total is at most forty copper", price="at most forty copper", held=2)
exercise("misread_quantity", "I'll buy three bandages if their total is at most forty copper.", 2, ware="bandage",
         condition="if their total is at most forty copper", price="at most forty copper")
exercise("omitted_qualification", "I'll buy two bandages if their total is at most forty copper and my brother pays.",
         2, ware="bandage", condition="if their total is at most forty copper", price="at most forty copper")
exercise("same_lot", "I'll take all three at that price.", 3, ware="bandage", listed=True, price="at that price", bought=3)
exercise("changed_lot", "I'll take two at that price.", 2, ware="bandage", listed=True, price="at that price", quote=40)
exercise("changed_reply", "Yes, but only two.", 2, ware="bandage", listed=True, quote=40)
exercise("bare_yes", "Yes.", 3, ware="bandage", listed=True)
unrelated_offer(False)
unrelated_offer(True)
conflicting_prices("quote", "I accept the quote.", 12, reopen=False)
conflicting_prices("quote_named", "I accept the quote for three sacks of flour.", 12, reopen=True)
conflicting_prices("personal", "I accept your offer.", 5, reopen=True, explicit_offer=True)
print("PASS source-bound purchase handoff, correct party, terms, page, recovery and retry")
