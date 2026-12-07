"""A room's saved expiry, a buyer's actual payment and the goods' custody survive publication."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import clock, inventory, regard, typed_trade
from scenes import trade_narration as trade, typed_market

reader = simlib.Stub("warrior", 7)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
failed = []


def check(label, result):
    print(("PASS " if result else "FAIL ") + label, file=sys.__stdout__)
    if not result:
        failed.append(label)


game = simlib.campaign("stay_outcome_c148", seed=7, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    keeper = next(p for p in scene.present if p.role == "innkeeper")
    regard.meet(keeper, scene.acting, scene.minutes)
    scene.store.save_npc(keeper)
    actor = scene.player_of(scene.acting)
    actor.character.coins = 800
    scene.store.save_player(actor)
    shown = simlib.quiet_console()
    room = next(w for w in scene.wares_of(keeper) if w.kind == "room")
    events = []
    original = scene.narrate
    scene.narrate = lambda event, *args: events.append(event)
    scene.buy_ware(keeper, room, "I buy a room.")
    scene.narrate = original
    until = actor.room_until
    check("the outcome carries the saved deadline as a game minute", bool(until) and
          getattr(events[-1].terms[0], "room_until", None) == until)
    check("the purchase tells the actual day and checkout hour", clock.clock_time(until) in events[-1].public)
    stay = events[-1]
    honest = f"You pay {keeper.label(scene.acting)} 50 copper for {room.name}. The room is yours until ten tomorrow morning."
    check("equivalent spoken time conveys the same deadline", trade.checkable(stay, honest))
    check("a later hour cannot extend the stay", not trade.checkable(stay, honest.replace("ten tomorrow morning", "noon tomorrow")))
    check("a quoted hour on the wrong day also fails", not trade.checkable(stay, honest.replace("ten tomorrow morning", "10:00 AM today")))
    balance = actor.character.coins
    scene.advance(until - scene.minutes - 60)
    scene.store.save_player(actor)
    shown.clear()
    scene.buy_ware(keeper, room, "I buy a room.", quiet=True)
    screen = " ".join(str(line) for _, line in shown)
    check("asking for the already owned room next morning says today and charges nothing",
          "today" in screen and clock.clock_time(until) in screen and "tomorrow" not in screen
          and actor.character.coins == balance and actor.room_until == until)
    recovered = trade.recovered(trade.recovery_receipt(stay), scene.minutes)
    check("an unshown purchase reopened the next morning uses the day it is read", "today" in recovered and "tomorrow" not in recovered)
    scene.store.save_player(actor)
finally:
    game.close()

game = simlib.campaign("stay_outcome_c148", seed=7, location="tilted_plough", fresh=False)
try:
    scene = game.scene
    scene.enter("tilted_plough")
    keeper = next(p for p in scene.present if p.role == "innkeeper")
    scene.partner = keeper
    reader.plan = [{"kind": "talk", "target": keeper.id, "speech": "When does my room expire?"}]
    shown = simlib.quiet_console()
    scene.play("When does my room expire?")
    screen = " ".join(str(line) for _, line in shown)
    check("after reload an ordinary question states the saved expiry without spending",
          clock.clock_time(until) in screen and "today" in screen
          and scene.store.load_player().character.coins == balance)
    from llm.contracts import ActionIntent
    speaker = ActionIntent(kind="talk", target=keeper.id)
    for line in ("When was my room painted?", "When does checkout training begin?", "If I get another room, when would it expire?"):
        check("an unrelated question stays available for conversation: " + line,
              not typed_market.lodging_question(scene, scene.acting, speaker, line))
finally:
    game.close()

keeper, item = "the ferryman", "a coil of rope"
bid = trade.open_offer(keeper, item, 2)
wrong = "You pay the ferryman 2 copper for a coil of rope."
check("assent can name the seller's price in their own words",
      typed_trade.read_trade("I accept your price.", []).kind == "accept"
      and typed_trade.read_trade("I agree to that quote.", []).kind == "accept")
check("asking, negating or restricting assent grants nothing",
      all(typed_trade.read_trade(line, []).kind != "accept" for line in
          ("Would I accept your price?", "I won't accept your price.", "I accept your price only if my friend gets a meal.")))
check("a reader cannot turn a bid into payment", not trade.checkable(bid, wrong))
check("a stored seller quote cannot report a completed payment",
      not trade.checkable(trade.seller_quote(keeper, item, 2), wrong))
check("mentioning an offer does not allow an unpaid handoff",
      not trade.checkable(bid, "You offer the ferryman 2 copper for a coil of rope. You pocket the rope."))
packed = trade.purchase(keeper, item, 37, "They put it in their pack.", custody="pack")
check("payment followed by seller retaining the item is withheld",
      not trade.checkable(packed, "You pay the ferryman 37 copper for a coil of rope. The ferryman keeps the rope."))
check("payment followed by actual pack custody accepts supported model prose",
      trade.checkable(packed, "The ferryman gathers your 37 copper in his palm. A coil of rope settles into your pack."))
ground = trade.purchase(keeper, item, 37, "They have no room in their pack for it: it is set down here.", custody="ground")
check("lack of pack space is not a claim the buyer packed the item",
      trade.checkable(ground, "You pay the ferryman 37 copper for a coil of rope. You have no room in your pack. It is set down here."))

game = simlib.campaign("unbound_order_c148", seed=7, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    regard.meet(keeper, scene.acting, scene.minutes)
    scene.store.save_npc(keeper)
    scene.partner = keeper
    shown = simlib.quiet_console()
    speech = []
    scene.on_talk = lambda intent, line: speech.append(line)
    for line, commercial in (("I’ll take both for seventy-five copper.", True),
                             ("I buy the pair of blue lanterns.", True),
                             ("I purchase a brass lamp from the innkeeper.", True),
                             ("I buy your story.", False),
                             ("I buy time by asking about the weather.", False),
                             ("I’ll take both stories with me.", False),
                             ("I’ll take both shifts for the cook.", False)):
        reader.plan = [{"kind": "talk", "target": keeper.id, "speech": line}]
        before = scene.store.load_player(scene.acting)
        shown.clear()
        scene.play(line)
        after = scene.store.load_player(scene.acting)
        receipt = any("no coin or goods change hands" in text.lower() for _, text in shown)
        check(line, receipt == commercial and (line in speech) != commercial and not scene.world_failures()
              and before.character.coins == after.character.coins and before.character.inventory == after.character.inventory
              and before.room_until == after.room_until)
    reader.plan = [{"kind": "talk", "target": keeper.id, "speech": "I buy a jar of wine."}]
    purse = scene.store.load_player(scene.acting).character.coins
    scene.play("I buy a jar of wine.")
    paid = scene.store.load_player(scene.acting).character
    check("a named single item still settles exactly once through a talk interpretation",
          purse - paid.coins == 25 and sum(i.quantity for i in paid.inventory if i.good == "wine") == 1)
finally:
    game.close()

raise SystemExit(bool(failed))
