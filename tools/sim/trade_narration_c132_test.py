"""The real narrator request carries the terms that held and the disposition of the goods."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import inventory, money


class Reader(simlib.Stub):
    def a_Narration(self, request, args):
        self.event = request.split("GAME EVENT: ", 1)[1].split("\n", 1)[0]
        return super().a_Narration(request, args)


stub = Reader("warrior", 7)
simlib.install(stub)
failed = []


def check(label, passed):
    print(("PASS " if passed else "FAIL ") + label)
    if not passed:
        failed.append(label)


def purchase(enabled, gear=False):
    location = "parth" if gear else "tilted_plough"
    game = simlib.campaign(f"trade_narration_{int(enabled)}_{int(gear)}_c132_test", seed=7,
                           minutes=0, location=location)
    try:
        ws = game.scene
        ws.enter(location)
        who = ws.player_of(ws.acting)
        who.character.coins = 100_000
        shown = simlib.quiet_console()
        inventory.RULES["bind_typed_trades"] = enabled
        if gear:
            seller, item, price = ws.stock_here()[0]
            ws.buy_stock_item(seller, item, price)
        else:
            seller = next(person for person in ws.present if person.role == "innkeeper")
            item = next(w for w in ws.wares_of(seller) if w.id == "wine")
            ws.buy_ware(seller, item)
        paid = 100_000 - who.character.coins
        check("purchase charged and showed model narration", paid > 0 and any(k == "narrate" for k, _ in shown))
        check("settlement sum in writer event follows arm", (money.words(paid) in stub.event) == enabled)
        check("the seller and goods reach the writer", seller.label(ws.acting) in stub.event and item.name in stub.event)
        if enabled:
            check("carried purchase reaches writer", "pack" in stub.event and bool(who.character.inventory))
    finally:
        game.close()


for arm in (False, True):
    for stock in (False, True):
        purchase(arm, stock)

from scenes import trade_narration

pending = trade_narration.open_offer("May", "a coil of rope", 101)
check("open proposal keeps seller, item and exact offer",
      "May" in pending and "a coil of rope" in pending and money.words(101) in pending)
check("open proposal leaves both sides' property in place",
      "open" in pending and "paid" in pending and "delivered" in pending)
raise SystemExit(bool(failed))
