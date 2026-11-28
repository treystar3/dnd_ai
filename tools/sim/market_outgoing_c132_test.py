"""The ordinary give and sell steps cannot turn a qualified bargain into a transfer."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard


class Reading(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The step matches."}


reader = Reading("warrior", 8)
simlib.install(reader)
failed = []


def exercise(name, line, action, item, *, delta_coin=0, delta_goods=0, partner=True, enabled=True,
             place="tilted_plough", role="innkeeper", good="wine", question=None, given_to=None):
    game = simlib.campaign("market_outgoing_" + name + "_c132_test", seed=8, minutes=120, location=place)
    ws = game.scene
    ws.enter(place)
    npc = next(n for n in ws.present if n.role == role)
    regard.meet(npc, ws.acting, ws.minutes)
    regard.of(npc, ws.acting).trust = 90
    ws.store.save_npc(npc)
    ws.partner = npc if partner else None
    me = ws.player_of(ws.acting)
    me.character.coins = 5000
    lot = inventory.make_good(good, 3)
    me.character.inventory.append(lot)
    before = sum(i.quantity for i in me.character.inventory if i.good == good)
    ws.store.save_player(me)
    inventory.RULES["bind_typed_trades"] = enabled
    reader.gift_addressee = "" if name == "nonmerchant" else None
    reader.plan = [{"kind": action, "target": npc.id, "item": item, "count": 1}]
    if action == "buy":
        reader.plan[0]["ware"] = item
    if delta_coin == "price":
        delta_coin = ws.sell_total(lot, npc, 1)
    if question:
        data = {"actor": ws.acting, "npc": npc.id, "target": npc.id, "uid": lot.uid, "item": item,
                "amount": 100, "count": 1, "buyers": [npc.id]}
        ws.store.save_question({"kind": question, "question": "Which terms?", "data": data})
    shown = simlib.quiet_console()
    ws.play(line.replace("{name}", npc.label(ws.acting)))
    after = ws.store.load_player(ws.acting).character
    diff = (after.coins - 5000, sum(i.quantity for i in after.inventory if i.good == good) - before)
    ok = diff == (delta_coin, delta_goods) and ws.stood and not ws.world_failures()
    if given_to:
        recipient = next(n for n in ws.present if n.role == given_to)
        receipts = [s for kind, s in shown if kind == "ledger" and s.startswith("Gave ")]
        ok = ok and receipts == [f"Gave wine to {recipient.label(ws.acting)}."] and ws.partner.id == recipient.id
    print(("PASS " if ok else "FAIL ") + name + " " + repr(diff), file=sys.__stdout__)
    if not ok:
        failed.append(name)
    game.close()


exercise("conditional_goods", "I'll give you my wine if you include a room with the meal.", "give", "wine")
exercise("conditional_tip", "I'll give you a silver as a tip if you save me the window seat.", "give", "a silver")
exercise("unearned_tip", "I'll tip you two copper once I've seen the bill.", "give", "two copper")
exercise("conditional_sale", "I sell my wine to you provided you deliver my letter.", "sell", "wine")
exercise("mixed", "I give you my wine and you give me a torch.", "give", "wine")
exercise("gift", "I give you my wine.", "give", "wine", delta_goods=-1)
exercise("named", "I hand my wine to {name}.", "give", "wine", partner=False, delta_goods=-1)
exercise("tip", "I give you a silver as a tip.", "give", "a silver", delta_coin=-100)
exercise("wrong_count", "I give you two copper as a gift.", "give", "a silver", delta_coin=-2)
exercise("unaddressed", "I give you my wine.", "give", "wine", partner=False)
exercise("default_conditional", "I'll give you my wine if you include a room with the meal.", "give", "wine", enabled=False)
exercise("nonmerchant", "I hand over my wine as thanks for yesterday's help.", "give", "wine",
         place="parth_temple", role="priest", delta_goods=-1)
exercise("mixed_recipient", "I give my wine to the smith on condition that he mends my kettle first.", "give", "wine",
         place="parth", role="farmer", partner=False)
exercise("mixed_gift", "I give my wine to the smith.", "give", "wine", delta_goods=-1,
         place="parth", role="farmer", partner=False, given_to="smith")
exercise("mixed_nonmerchant", "I give my wine to the miller.", "give", "wine", delta_goods=-1,
         place="parth", role="smith", partner=False, given_to="miller")
for candidate in (False, True):
    exercise("listed_" + str(candidate), "I buy a jar of wine at the listed price.", "buy", "wine", delta_goods=1,
             delta_coin=-25, enabled=candidate)
    exercise("sale_" + str(candidate), "I sell my dried fish to {name}.", "sell", "dried fish",
             enabled=candidate, good="dried_fish", place="trading_square", role="tinker",
             delta_coin=0 if candidate else "price", delta_goods=0 if candidate else -1)
exercise("pending_tip", "A tip, if you'll reserve the table.", "give", "a silver", question="coin_for")
exercise("pending_goods", "Yes, provided she brings the room too.", "give", "wine", question="give_wanted")
exercise("pending_mixed", "Yes, provided he finishes the ironwork.", "give", "wine", question="give_wanted",
         place="parth", role="farmer", partner=False)
exercise("pending_sale", "{name}", "sell", "dried fish", good="dried_fish", place="trading_square",
         role="tinker", question="sale_buyer")
exercise("listed_qualifier", "I buy a jar of wine at the listed price provided it includes delivery.", "buy", "wine")
sys.exit(bool(failed))
