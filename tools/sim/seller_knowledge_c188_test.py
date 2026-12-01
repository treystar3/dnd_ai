"""Ordinary seller speech has the posted price and the actual description of each ware on that counter."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import inventory, money, obligations, regard, reply
from ui import console
from ui.gui.handoff import AcceptedInput


class Seller(simlib.Stub):
    def answer(self, user):
        self.requests.append(user)
        if self.ask_price in user.split("THEY SAY:")[-1]:
            return f"Two bolts of cloth cost {self.posted_pair}."
        words = "I would have to look more closely."
        if all(inventory.GOODS[key].description in user for key in ("grain", "cloth")):
            words = "There is barley and rye in the grain sack. The bolt is undyed."
        return words

    def a_NPCReply(self, user, schema):
        return dict(super().a_NPCReply(user, schema), speech=self.answer(user))

    def a_NPCSpeech(self, user, schema):
        return dict(super().a_NPCSpeech(user, schema), speech=self.answer(user))


def visit(enabled, split=False):
    reader = Seller("warrior", 61)
    reader.requests = []
    with (patch.object(config, "SELLER_PRODUCT_FACTS", enabled), patch.dict(reply.R, decide_then_speak=split),
          patch.dict(inventory.RULES, verify_purchase_authority=True), simlib.install(reader),
          closing(simlib.campaign(f"counter_description_c188_{int(enabled)}_{int(split)}", seed=61,
                                  location="ironvein_trading", minutes=240)) as game):
        ws = game.scene
        ws.enter("ironvein_trading")
        merchant = next(n for n in ws.present if n.role == "merchant")
        regard.meet(merchant, ws.acting, ws.minutes)
        ws.partner = merchant
        game.store.save_npc(merchant)
        cloth = next(w for w in ws.wares_of(merchant) if w.item == "cloth")
        reader.ask_price = "What do two bolts of cloth cost together?"
        reader.posted_pair = money.words(2 * ws.quote_ware(merchant, cloth).price)
        shown = simlib.quiet_console()
        console.put("dialogue", lambda before, speaker, speech, after, **kw: shown.append(("speech", speech)))
        console.put("npc_says", lambda label, speech, *a, **kw: shown.append(("speech", speech)))
        before = ws.player_of(ws.acting).character
        balance, owned = before.coins, [i.uid for i in before.inventory]
        def play(tag, line, proposed=None):
            reader.plan = [proposed or dict(kind="talk", target=merchant.id, speech=line)]
            assert ws.store.input_outcomes.reserve(ws.acting, tag, line) == "accepted"
            ws.play(AcceptedInput(line, tag, line))
        question = "What grains fill that sack? Is your bolt of cloth dyed?"
        play("two-questions", question)
        request = reader.requests[-1]
        assert question in request
        for ware in ws.wares_of(merchant):
            assert f"{ware.name}: {money.words(ws.quote_ware(merchant, ware).price)}" in request
        if enabled:
            assert all(inventory.GOODS[key].description in request for key in ("grain", "cloth")), "Missing public grain/cloth facts"
            assert inventory.GOODS["candles"].description not in request, "Another seller's merchandise leaked"
            assert any("barley and rye" in words and "undyed" in words for kind, words in shown if kind == "speech"), shown
        else:
            assert inventory.GOODS["grain"].description not in request
        show_before = len(shown)
        play("condition", "Will you guarantee this cloth never shrinks? I won't buy it without that guarantee.",
             dict(kind="buy", target=merchant.id, ware="cloth", count=1))
        assert not any("never shrinks" in words for kind, words in shown[show_before:] if kind == "speech")
        start = len(shown)
        play("pair-price", reader.ask_price)
        assert any(reader.posted_pair in words for _, words in shown[start:]), shown[start:]
        restored = game.reopen(opening=False).player_of(ws.acting).character
        assert (restored.coins, [i.uid for i in restored.inventory]) == (balance, owned)
        assert not obligations.open_ones(game.store, "shop_quote", who=ws.acting)
        print("PASS" if enabled else "DEFAULT", "two independent product questions, exact posted prices, no invented guarantee or payment")


visit(False)
visit(True)
visit(True, split=True)
