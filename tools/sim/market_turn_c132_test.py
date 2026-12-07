"""The buyer's own words and the seller's actual quote authorize a typed shop purchase."""
import sys
sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard

class Reading(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The buyer wants the purchase on the reader's terms."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The purchase matches."}


reader = Reading("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
failed = []


def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        failed.append(label)


def start(name, fresh=True):
    game = simlib.campaign("market_turn_" + name + "_c132_test", seed=8, location="tilted_plough", fresh=fresh)
    scene = game.scene
    scene.enter("tilted_plough")
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    if fresh:
        regard.meet(keeper, scene.acting, scene.minutes)
        scene.store.save_npc(keeper)
        customer = scene.player_of(scene.acting)
        customer.character.coins = 5000
        customer.character.stamina = 1
        scene.store.save_player(customer)
    simlib.quiet_console()
    return game, scene, keeper


def play(scene, keeper, text, kind="buy", ware="meal", count=1):
    reader.plan = [{"kind": kind, "ware": ware, "count": count, "target": keeper.id}]
    before = scene.store.load_player().character.coins
    scene.play(text)
    return before - scene.store.load_player().character.coins


for word, kind in (("only if she includes a room", "buy"), ("provided we split the cost", "haggle")):
    game, scene, keeper = start(kind)
    before = scene.store.load_player()
    debit = play(scene, keeper, "I buy the meal " + word, kind)
    after = scene.store.load_player()
    check(kind + " misreading a condition cannot spend or feed the buyer", debit == 0 and not after.room
          and after.character.stamina == before.character.stamina)
    game.close()

game, scene, keeper = start("order")
check("the actual one-line order chooses the meal despite a misread item and count",
      play(scene, keeper, "I buy the meal.", ware="room", count=5) == 15
      and not scene.store.load_player().room)
game.close()

game, scene, keeper = start("quote")
check("asking the price changes no purse", play(scene, keeper, "How much for the meal?") == 0)
check("the saved quote is an offer from this keeper to this buyer",
      len(obligations.open_ones(scene.store, "shop_quote", keeper.id, scene.acting)) == 1)
game.close()
game, scene, keeper = start("quote", fresh=False)
check("reopened list quote settles only once at the original price",
      play(scene, keeper, "I accept the price.") == 15 and play(scene, keeper, "I accept the price.") == 0)
game.close()

for case in ("price", "another question", "leaving", "offered"):
    game, scene, keeper = start(case.replace(" ", "_"))
    line = "I offer one copper for the meal." if case == "offered" else "How much for the meal?"
    check(case + " setup spends nothing", play(scene, keeper, line) == 0)
    if case == "price":
        scene.haggle_factor = 2.0
    if case == "another question":
        scene.store.save_question({"kind": "allocate", "question": "Confirm?", "data": {"args": ""}})
        scene.play("no")
    if case == "leaving":
        scene.enter("parth")
        scene.enter("tilted_plough")
    check(case + " gives no authority to charge the buyer", play(scene, keeper, "I accept the price.") == 0)
    game.close()

# (c132) A model-supplied addressee cannot narrow a "yes" that names no one.
game, scene, keeper = start("choice")
cook = next(n for n in scene.present if n.role == "cook")
regard.meet(cook, scene.acting, scene.minutes)
scene.store.save_npc(cook)
for seller, key in ((keeper, "room"), (cook, "meal")):
    play(scene, seller, f"How much for the {key} from {seller.label(scene.acting)}?", ware=key)
check("two sellers each made an actual quote", len(obligations.open_ones(scene.store, "shop_quote", who=scene.acting)) == 2)
check("the model naming one of two sellers cannot authorize a bare yes",
      play(scene, keeper, "Yes.", ware="room") == 0 and not scene.store.load_player().room)
check("explicitly accepting the cook's price chooses the meal even when the reader guesses the keeper",
      play(scene, keeper, f"I accept the price from {cook.label(scene.acting)}.", ware="room") == 15
      and not scene.store.load_player().room)
game.close()

# (c132) Buying through the other visible control retires the spoken quote for that item.
from ui import console
game, scene, keeper = start("pane")
inventory.RULES["bind_shop_clicks"] = True
pages = []
console.put("panel", lambda name, data: pages.append(data) is None if name == "shop" else False)
play(scene, keeper, "How much for the meal?")
scene.play("#shop")
seller = next(row for row in pages[-1]["sellers"] if row["id"] == keeper.id)
meal = next(row for row in seller["wares"] if row["key"] == "meal")
scene.play(meal["buy_command"])
check("the pane purchase closes the spoken quote and cannot be charged again by an unqualified yes",
      scene.store.load_player().character.coins == 4985 and play(scene, keeper, "Yes.") == 0
      and not obligations.open_ones(scene.store, "shop_quote", keeper.id, scene.acting))
game.close()

# (c132) The typed-only arm also owns the second customer's close.
game, scene, keeper = start("purses")
buyer = simlib.stood_beside(scene, "second")
buyer.character.coins = 9000
scene.store.save_player(buyer, "second")
primary = scene.store.player_text()
scene.player = buyer
inventory.RULES["bind_shop_clicks"] = False
console.put("ask", lambda *args, **kwargs: "quit")
scene.run()
check("the second customer's whole sitting including quit keeps both saved characters",
      scene.store.player_text() == primary and scene.store.load_player("second").character.id == "second")
game.close()

sys.exit(bool(failed))
