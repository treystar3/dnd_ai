"""Unfunded orders and buying a mount carry their actual result to the guarded writer."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import inventory, items, money
from llm.contracts import ActionIntent
from scenes.trade_narration import ActionOutcome


failed = []
def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        failed.append(label)


simlib.install(simlib.Stub("warrior", 8))
inventory.RULES["bind_typed_trades"] = True
game = simlib.campaign("trade_funds_c128_test", seed=8, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    simlib.quiet_console()
    customer = scene.player_of(scene.acting)
    customer.character.coins = 2
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    wine = next(w for w in scene.wares_of(keeper) if w.id == "wine")
    events = []
    scene.narrate = lambda event, *args: events.append(event)
    scene.buy_ware(keeper, wine, "I buy the wine.")
    check("an unfunded ware order preserves purse and inventory and reports the known seller and price",
          customer.character.coins == 2 and not customer.character.inventory
          and isinstance(events[-1], ActionOutcome) and keeper.label(scene.acting) in events[-1]
          and money.words(scene.quote_ware(keeper, wine).price) in events[-1])
    gear = items.make_raw("iron")
    scene.buy_stock_item(keeper, gear, 65, "I buy the iron.")
    check("unaffordable physical stock has the same protection", isinstance(events[-1], ActionOutcome)
          and gear.name in events[-1] and "65 copper" in events[-1] and customer.character.coins == 2)
    customer.location = "eldervale"
    customer.character.level = 10
    (first, cost), (second, cost2), *_ = scene.stable_stock()
    customer.character.coins = cost + cost2 + 10
    for mount, price in ((first, cost), (second, cost2)):
        scene.mount_buy(ActionIntent(kind="buy", ware=mount["name"]), "I buy the mount.")
        check("a bought mount carries price and whether it is now ridden: " + mount["name"],
              isinstance(events[-1], ActionOutcome) and mount["name"] in events[-1]
              and money.words(price) in events[-1] and
              (("rid" in events[-1].lower()) if mount is first else ("saddle" not in events[-1].lower())))
    check("two prices paid once and the first mount is still ridden",
          customer.character.coins == 10 and customer.mount == first["id"] and len(customer.mounts) == 2)
finally:
    game.close()
raise SystemExit(bool(failed))
