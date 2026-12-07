"""A merchant's unit and total prices come from the quantity the buyer actually named."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from ui import console
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The buyer addressed this seller."}


def run(key, question, draft, *, binding=False, verbatim=False):
    with closing(simlib.campaign("shelf_math_" + key, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        buyer = ws.player_of(ws.acting)
        buyer.character.coins = 550
        game.store.save_player(buyer, ws.acting)
        seller = next(n for n in ws.present if n.role == "baker")
        regard.meet(seller, ws.acting, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        model.plan = [dict(kind="talk", target=seller.id, speech=question)]
        model.reply_extra = {"speech": draft, "remember": "" if verbatim else "I promised that the entire order costs ninety."}
        shown = simlib.quiet_console()
        console.put("npc_says", lambda name, line, *a, **kw: shown.append(("speech", line)))
        console.put("dialogue", lambda *parts, **kw: shown.extend(("speech", str(s)) for s in parts))
        ws.play(question)
        public = " ".join(str(s) for _, s in shown).casefold()
        if binding or verbatim:
            assert draft.casefold() in public, public
        else:
            assert "ninet" not in public and "ninet" not in str(ws.convo).casefold(), public
            assert "15 copper" in public and "45 copper" in public and "three trail rations" in public, public
            if key.startswith("wrong"):
                assert draft.casefold() not in public and draft.casefold() not in str(ws.convo).casefold()
        ws = game.reopen(opening=False)
        assert not any("ninety" in m["text"] for m in game.store.npc_memories(seller.id))
        assert "ninety" not in str(game.store.load_story()).casefold()
        assert game.store.load_player(ws.acting).character.coins == 550
        offers = obligations.open_ones(game.store, "shop_quote", holder=seller.id, who=ws.acting)
        assert len(offers) == int(binding)
        if offers:
            quote = offers[0].data["terms"]["listing"]
            assert (quote["key"], quote["count"], quote["unit_price"]) == ("trail_ration", 3, 15)
        ws.enter("trading_square")
        model.plan = [dict(kind="buy", target=seller.id, ware="flour")]
        request = AcceptedInput("I accept your offer.", "price-answer", "I accept your offer.")
        assert game.store.input_outcomes.reserve(ws.acting, request.request_id, str(request)) == "accepted"
        ws.play(request)
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(ws.acting, request.request_id, str(request)) == "duplicate"
        ws.play(request)
        money = game.store.load_player(ws.acting).character.coins
        assert money == (505 if binding else 550), (money, shown[-15:])


model = Reader("warrior", 88)
simlib.install(model)
inventory.RULES["verify_purchase_authority"] = True
question = "If three trail rations cost at most forty copper, I'll buy them."
run("wrong_sum", question, "Trail rations are fifteen copper each. That's ninety in all.")
run("wrong_unit", question, "Those trail rations cost forty five copper each, or ninety in total.")
run("no_denominations", question, "Fifteen apiece and ninety for the order.")
run("correct_information", question, "They are fifteen copper apiece. The three come to forty five copper.")
run("refused_work", "Could you mend my trail ration wrapper?", "I cannot mend a wrapper here.", verbatim=True)
run("accurate_unit", "Tell me about your trail rations.", "A trail ration costs fifteen copper.", verbatim=True)
run("correct_binding", "Can you offer me three trail rations?", "Three trail rations are yours for forty five copper.", binding=True)
print("PASS verified unit and total for the actual quantity, unfunded drafts, binding offer, memory and reopened acceptance")
