"""A seller's actual speech and remembered promises agree with the terms a buyer can take."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard, voices
from ui import console
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_SpokenPrice(self, prompt, kwargs):
        return {"offered": self.read_as_goods, "count": 1, "amount_words": self.amount, "scope": self.scope}

    def a_AuditVerdict(self, prompt, kwargs):
        return {"matches": True, "reason": "The buyer is speaking to the baker."}


def case(name, draft, buys, *, false_read=True, amount="eight copper", normal=False, scope="goods_offer",
         prior="", line="Tell me about your flour.", ware="flour"):
    with closing(simlib.campaign("seller_publication_" + name, location="trading_square", seed=88, minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        actor = ws.acting
        seller = next(n for n in ws.present if n.role == "baker")
        regard.meet(seller, actor, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        customer = ws.player_of(actor)
        customer.character.coins = 550
        if prior:
            customer.character.inventory.append(inventory.make_good(ware))
        game.store.save_player(customer, actor)
        starting_count = sum(i.quantity for i in customer.character.inventory if i.good == ware)
        reader.read_as_goods, reader.amount, reader.scope = false_read, amount, scope
        if prior:
            reader.reply_extra = {"speech": "The paper has a crease."}
            reader.plan = [{"kind": "talk", "target": seller.id, "speech": prior}]
            ws.play(prior)
        reader.plan = [{"kind": "talk", "target": seller.id, "speech": line}]
        reader.reply_extra = {"speech": draft, "remember": "I agreed to bind the parcel in red cord."}
        shown = simlib.quiet_console()
        console.put("npc_says", lambda who, s, *_, **kw: shown.append(("speech", s)))
        console.put("dialogue", lambda *a, **kw: shown.extend(("speech", str(s)) for s in a))
        request = AcceptedInput(line, "counter", line)
        assert game.store.input_outcomes.reserve(actor, request.request_id, str(request)) == "accepted"
        with patch.object(voices, "heard", wraps=voices.heard) as heard:
            ws.play(request)
            public = " ".join(str(s) for _, s in shown)
            remembered_speech = [str(c.args[-1]) for c in heard.call_args_list]
            conversation = str(ws.convo)
        ws = game.reopen(opening=False)
        offers = obligations.open_ones(game.store, "shop_quote", holder=seller.id, who=actor)
        if normal or buys:
            assert draft in public and draft in remembered_speech and draft in conversation, (name, public, remembered_speech)
        else:
            assert draft not in public and draft not in conversation and draft not in remembered_speech, (name, public)
            assert "price covers only" in public.lower(), public
            assert not any("red cord" in m["text"] for m in game.store.npc_memories(seller.id))
            assert draft not in str(game.store.load_story())
        assert len(offers) == int(buys)
        ws.enter("trading_square")
        reader.plan = [{"kind": "buy", "target": seller.id, "ware": ware}]
        accepted = AcceptedInput("I accept your offer.", "accept", "I accept your offer.")
        assert game.store.input_outcomes.reserve(actor, accepted.request_id, str(accepted)) == "accepted"
        ws.play(accepted)
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(actor, accepted.request_id, str(accepted)) == "duplicate"
        ws.play(accepted)
        buyer = game.store.load_player(actor).character
        assert (buyer.coins, sum(i.quantity for i in buyer.inventory if i.good == ware)) == (
            (542, starting_count + 1) if buys else (550, starting_count))


reader = Reader("warrior", 88)
simlib.install(reader)
inventory.RULES["verify_purchase_authority"] = True
case("false_fee", "I'll bind a sack of flour in red cord for eleven copper.", False, amount="eleven copper")
case("known_fee", "I'll bind a sack of flour in red cord for eight copper.", False, false_read=False, scope="other_offer")
case("missed_goods", "For eight copper, a sack of flour is yours.", True, false_read=False, scope="unknown")
case("false_history", "She paid eight copper for a sack of flour, and I'll bind it in red cord.", False,
     false_read=False, scope="reported")
case("prior_owned_goods", "I can do that for fifteen copper.", False, amount="fifteen copper", ware="trail_ration",
     prior="My trail ration has a torn wrapper.", line="What would you charge to reseal it?")
case("goods", "Fair enough, one sack of flour is yours for eight copper.", True)
case("color", "Cold wind over the square today.", False, normal=True)
print("PASS seller draft, approved page, overheard speech, memory, offer, acceptance and duplicate after reload")
