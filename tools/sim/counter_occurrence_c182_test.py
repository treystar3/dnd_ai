"""A counter-order spoken verbatim has one occurrence even when the main reader returns two actions."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from ui import console
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The proposed steps match."}

    def a_MarketDeedScopes(self, request, kwargs):
        return {"independent": bool(self.parts), "clauses": self.parts}

    def a_PurchaseDeclaration(self, request, kwargs):
        return dict(authorized=True, order=self.source, lot=self.lot, question="", restrictions=[],
                    clauses=[dict(source=self.source, role="purchase", lot_words=self.lot,
                                  outcome="ownership", timing="now")])


def check(case, source, *, paid=0, question=False, distinct="", prior="", reverse=False, foreign=False,
          old_offer=False, other_actor=False, echo_distinct=False):
    with closing(simlib.campaign("counter_occurrence_" + case, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        actor = ws.acting
        buyer = ws.player_of(actor)
        buyer.character.coins = 550
        game.store.save_player(buyer, actor)
        seller = next(n for n in ws.present if n.role == "baker")
        regard.meet(seller, actor, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        model.source, model.lot = source, "three trail rations"
        model.parts = []
        if prior:
            model.plan = [dict(kind="talk", target=seller.id, speech=prior)]
            model.reply_extra = {"speech": "Three trail rations are yours for forty five copper." if old_offer
                                 else "The paper around each item is creased."}
            ws.play(prior)
            if other_actor:
                ws._conversation_origin = ("other", buyer.location, seller.id)
        distinct_response = "The guild house stands beyond the square."
        duplicate_response = "I am still holding all of it for you."
        model.reply_extra = {"speech": distinct_response if distinct else duplicate_response}
        talk = dict(kind="talk", destination=seller.id, speech=source if echo_distinct else distinct or source)
        buy = dict(kind="buy", destination=seller.id, ware="trail_ration", item="1", count=1)
        if foreign:
            talk["destination"] = next(n.id for n in ws.present if n.id != seller.id)
        if distinct:
            model.parts = [source.removesuffix(distinct).strip(), distinct]
        model.plan = [buy, talk] if reverse or distinct else [talk, buy]
        seen = simlib.quiet_console()
        console.put("npc_says", lambda name, line, *args, **kw: seen.append(("speaker", line)))
        console.put("dialogue", lambda *args, **kw: seen.extend(("speaker",str(arg)) for arg in args))
        ws.play(source)
        if paid or question or distinct:
            assert duplicate_response not in str(seen) and duplicate_response not in str(ws.convo), (case, seen)
        if distinct:
            assert distinct_response in str(seen) and distinct_response in str(ws.convo), (case, seen)
        ws = game.reopen(opening=False)
        wallet = game.store.load_player(actor).character.coins
        pending = game.store.load_question(actor)
        choice = (pending or {}).get("data", {}).get("purchase_choice")
        assert (wallet, bool(choice)) == (550 - paid, question), (case, wallet, pending, seen)
        assert bool(obligations.open_ones(game.store, "shop_quote", holder=seller.id, who=actor)) == (old_offer and not paid)
        if question:
            assert (choice["actor"], choice["seller"], choice["count"], choice["key"], choice["unit_price"]) == (
                actor, seller.id, 3, "trail_ration", 15), choice
            assert "45 copper" in pending["question"] and game.store.load_question("another") is None
            ws.enter("trading_square")
            answer = AcceptedInput("Yes.", "answer-once", "Yes.")
            assert game.store.input_outcomes.reserve(actor, answer.request_id, str(answer)) == "accepted"
            ws.play(answer)
            ws = game.reopen(opening=False)
            assert game.store.input_outcomes.reserve(actor, answer.request_id, str(answer)) == "duplicate"
            ws.play(answer)
            wallet = game.store.load_player(actor).character
            assert wallet.coins == 505 and sum(i.quantity for i in wallet.inventory if i.good == "trail_ration") == 3


model = Reader("warrior", 88)
simlib.install(model)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
results = []
for tag, line, args in [
    ("preference", "I would like three trail rations, please.", dict(question=True)),
    ("order", "I buy three trail rations.", dict(paid=45, reverse=True)),
    ("separate", "I buy a trail ration. Where is the guild house?", dict(paid=15, distinct="Where is the guild house?")),
    ("separate_echo", "I buy a trail ration. Where is the guild house?",
     dict(paid=15, distinct="Where is the guild house?", echo_distinct=True)),
    ("reported", "My neighbor said I need three trail rations.", {}),
    ("later", "I need three trail rations after closing.", {}),
    ("other_listener", "I need three trail rations.", dict(foreign=True)),
    ("prior", "Those are the rations I meant. I'll pay your price.",
     dict(prior="Have you put three trail rations aside for me?", question=True)),
    ("agreed", "Those are the rations I meant. I'll pay your price.",
     dict(prior="Have you put three trail rations aside for me?", old_offer=True, paid=45)),
    ("shelf", "Those are the rations I meant. I'll pay the current price.",
     dict(prior="Have you put three trail rations aside for me?", old_offer=True, question=True)),
    ("foreign_prior", "Those are the rations I meant. I'll pay your price.",
     dict(prior="Have you put three trail rations aside for me?", other_actor=True)),
    ("future_prior", "Those are the rations I meant. I'll pay your price after sunset.",
     dict(prior="Have you put three trail rations aside for me?")),
]:
    try:
        check(tag, line, **args)
        print("PASS", tag)
    except AssertionError as err:
        results.append(tag)
        print("FAIL", tag, err)
assert not results, results
