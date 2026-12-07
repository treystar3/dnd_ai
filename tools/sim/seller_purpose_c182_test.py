"""A spoken service price cannot turn into an offer of ownership at the same price."""
import hashlib
import sys

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from ui import console


class Reader(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The customer addressed this seller."}

    def a_SpokenPrice(self, request, kwargs):
        self.price_reads += 1
        return dict(offered=True, count=1, amount_words=self.amount_words)


def check(case, speech, offers_goods, ware="flour"):
    game = simlib.campaign("seller_purpose_c182_" + case, seed=88, location="trading_square", minutes=120)
    try:
        ws = game.scene
        ws.enter("trading_square")
        buyer = ws.acting
        npc = next(n for n in ws.present if any(w.id == "flour" for w in ws.wares_of(n)))
        regard.meet(npc, buyer, ws.minutes)
        ws.store.save_npc(npc)
        ws.partner = npc
        customer = ws.player_of(buyer)
        customer.character.coins = 550
        ws.store.save_player(customer)
        item = next(w for w in ws.wares_of(npc) if w.id == ware)
        price = ws.quote_ware(npc, item).price
        reader.amount_words = {8: "eight copper", 15: "fifteen copper"}[price]
        words = "Tell me about your " + ware.replace("_", " ") + "."
        reader.plan = [dict(kind="talk", target=npc.id, speech=words)]
        reader.reply_extra = {"speech": speech}
        reader.price_reads = 0
        shown = simlib.quiet_console()
        console.put("npc_says", lambda name, line, *_, **kw: shown.append(("speech", line)))
        console.put("dialogue", lambda *args, **kw: shown.extend(("speech", str(part)) for part in args))
        ws.play(words)
        if offers_goods or case == "price":
            assert any(speech in str(line) for _, line in shown), (case, shown)
        else:
            assert all(speech not in str(line) for _, line in shown), (case, shown)
            assert any("price covers only" in str(line).lower() for _, line in shown), (case, shown)
        ws = game.reopen(opening=False)
        offers = obligations.open_ones(ws.store, "shop_quote", holder=npc.id, who=buyer)
        ws.enter("trading_square")
        reader.plan = [dict(kind="buy", target=npc.id, ware=ware)]
        ws.play("I accept your offer.")
        game.reopen(opening=False)
        customer = game.store.load_player(buyer).character
        state = customer.coins, sum(i.quantity for i in customer.inventory if i.good == ware)
        assert (len(offers), state) == (int(offers_goods), (550 - price, 1) if offers_goods else (550, 0)), (case, len(offers), state)
        if offers_goods:
            assert reader.price_reads == 0 and offers[0].data["terms"].get("speech_hash") == hashlib.sha256(speech.encode("utf8")).hexdigest()
    finally:
        game.close()


reader = Reader("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
errors = []
for case, speech, goods, *ware in (
    ("service", "I'll seal a sack of flour for eight copper.", False),
    ("nested", "I'll sell you the sealing of a sack of flour for eight copper.", False),
    ("condition", "I'll sell you a sack of flour for eight copper after the miller returns.", False),
    ("price", "A sack of flour costs eight copper.", False),
    ("quantity", "I can sell you two sacks of flour for eight copper.", False),
    ("selling", "I can sell you one sack of flour for eight copper.", True),
    ("yours", "For eight copper, the sack of flour is yours.", True),
    ("buyer", "You can have a sack of flour for eight copper.", True),
    ("ack", "Aye. You may buy one sack of flour for eight copper.", True),
    ("shift", "I'll take eight copper for a sack of flour until the end of my shift.", True),
    ("held", "I'll part with a trail ration for fifteen copper. That offer stands until closing time.", True, "trail_ration"),
    ("aside", "Fair enough, a trail ration is yours for fifteen copper until I close.", True, "trail_ration"),
    ("separate_condition", "Aye. You may buy one sack of flour for eight copper. Only after dark.", False),
    ("other_service", "I'll sell you a sack of flour for eight copper. That includes mending your apron.", False),
    ("other_price", "I'll part with a trail ration for fifteen copper. Ten copper extra for the wrapper.", False, "trail_ration"),
    ("other_shift", "You may buy a trail ration for fifteen copper until my brother closes.", False, "trail_ration"),
    ("other_end", "A sack of flour is yours for eight copper until midday.", False),
    ("tomorrow", "You may buy one sack of flour for eight copper tomorrow, until closing time.", False),
    ("reverse", "I offer eight copper for a sack of flour.", False),
    ("reverse_take", "I'll take a trail ration for fifteen copper.", False, "trail_ration"),
    ("held_goods", "Of course. You can have this sack of flour for eight copper to take home.", True),
    ("owned_goods", "I can offer my trail ration to you for fifteen copper.", True, "trail_ration"),
    ("keep_goods", "That trail ration is yours to carry away for fifteen copper.", True, "trail_ration"),
    ("purchase_option", "My trail ration is yours to purchase for fifteen copper.", True, "trail_ration"),
    ("compound_fee", "That trail ration is yours for fifteen copper to sharpen my knife.", False, "trail_ration"),
    ("my_service", "I'll sell my inspection of that trail ration to you for fifteen copper.", False, "trail_ration"),
    ("purpose_fee", "This sack of flour is yours for eight copper to take home for three copper more.", False),
):
    try:
        check(case, speech, goods, *ware)
    except AssertionError as error:
        errors.append((case, str(error)))
    else:
        print("PASS", case, file=sys.__stdout__)
assert not errors, errors
