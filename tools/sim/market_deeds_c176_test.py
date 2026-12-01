"""Independent market deeds keep their own words, costs and order during an ordinary turn."""
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, operation, regard
from llm.contracts import ActionIntent
from scenes import typed_market


class Reading(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The planned actions match."}

    def a_MarketDeedScopes(self, request, kwargs):
        assert operation.current() is None
        return {"independent": self.independent, "clauses": self.clauses}


reader = Reading("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True


def start(label):
    game = simlib.campaign("market_deeds_c176_" + label, seed=8, minutes=120, location="tilted_plough")
    ws = game.scene
    ws.enter("tilted_plough")
    seller = next(npc for npc in ws.present if npc.role == "innkeeper")
    regard.meet(seller, ws.acting, ws.minutes)
    ws.store.save_npc(seller)
    ws.partner = seller
    buyer = ws.player_of(ws.acting)
    buyer.character.coins = 1000
    ws.store.save_player(buyer)
    return game, ws, seller.id


def turn(ws, declaration, steps, clauses, independent=True):
    reader.plan, reader.clauses, reader.independent = steps, clauses, independent
    simlib.quiet_console()
    ws.play(declaration)
    assert ws.stood and not ws.world_failures()


def buy(seller, ware):
    return {"kind": "buy", "target": seller, "ware": ware}


def held(ws, good):
    return sum(i.quantity for i in ws.store.load_player(ws.acting).character.inventory if i.good == good)


def wallet(ws):
    return ws.store.load_player(ws.acting).character.coins


def purchase_and_travel():
    game, ws, seller = start("journey")
    wine = held(ws, "wine")
    clauses = ["I buy a jar of wine", "walk to the watch tower."]
    turn(ws, "I buy a jar of wine and then walk to the watch tower.",
         [buy(seller, "wine"), {"kind": "move", "destination": "watch_tower"}], clauses)
    ws = game.reopen(opening=False)
    assert wallet(ws) == 975 and held(ws, "wine") == wine + 1 and ws.player_of(ws.acting).location == "watch_tower"
    game.close()


def two_orders():
    game, ws, seller = start("orders")
    wine = held(ws, "wine")
    clauses = ["I buy a jar of wine.", "I buy the meal."]
    turn(ws, "I buy a jar of wine. Then I buy the meal.", [buy(seller, "wine"), buy(seller, "meal")], clauses)
    assert wallet(ws) == 960 and held(ws, "wine") == wine + 1 and ws.ran.count("buy") == 2
    game.close()


def query_and_purchase():
    game, ws, seller = start("question")
    wine = held(ws, "wine")
    clauses = ["How much for the meal?", "I buy a jar of wine."]
    turn(ws, "How much for the meal? Then I buy a jar of wine.", [buy(seller, "meal"), buy(seller, "wine")], clauses)
    assert wallet(ws) == 975 and held(ws, "wine") == wine + 1
    submission = ws.store.meta.steps
    ws = game.reopen(opening=False)
    history = ws.store.deeds_for(ws.acting, submission)
    assert [(r["occurrence"], r["effect"], r["fate"]) for r in history] == [
        (1, "quote", "resolved_differently"), (2, "purchase", "committed")]
    assert [r["source"] for r in history] == clauses
    game.close()


def omitted_condition():
    game, ws, seller = start("omission")
    turn(ws, "I might buy a jar of wine after you press my coat, then walk to the watch tower.",
         [buy(seller, "wine"), {"kind": "move", "destination": "watch_tower"}],
         ["buy a jar of wine", "walk to the watch tower."])
    assert wallet(ws) == 1000 and ws.player_of(ws.acting).location == "tilted_plough"
    game.close()


def question_punctuation():
    game, ws, seller = start("punctuation")
    turn(ws, "I buy the meal? Then I buy a jar of wine.",
         [buy(seller, "meal"), buy(seller, "wine")], ["I buy the meal", "I buy a jar of wine."])
    assert wallet(ws) == 1000
    game.close()


def repeated_order():
    game, ws, seller = start("repeated")
    wine = held(ws, "wine")
    clause = "I buy a jar of wine."
    turn(ws, clause + " " + clause, [buy(seller, "wine"), buy(seller, "wine")], [clause, clause])
    assert wallet(ws) == 950 and held(ws, "wine") == wine + 2
    turn(ws, clause, [buy(seller, "wine"), buy(seller, "wine")], [clause, clause])
    assert wallet(ws) == 925 and held(ws, "wine") == wine + 3
    game.close()


def shared_terms():
    game, ws, seller = start("shared")
    turn(ws, "I buy the meal and a jar of wine together for ten copper.",
         [buy(seller, "meal"), buy(seller, "wine")],
         ["I buy the meal", "a jar of wine together for ten copper."], independent=False)
    assert wallet(ws) == 1000
    game.close()


def another_customer():
    game, ws, seller = start("purses")
    first = ws.player_of(ws.acting)
    second = simlib.stood_beside(ws, "second", location="watch_tower")
    second.character.coins = 500
    ws.store.save_player(second, second.character.id)
    regard.meet(ws.partner, second.character.id, ws.minutes)
    ws.store.save_npc(ws.partner)
    text = "I buy the meal. Then I buy a jar of wine."
    reader.clauses = ["I buy the meal.", "I buy a jar of wine."]
    reader.independent = True
    steps = [ActionIntent(**buy(seller, ware)) for ware in ("meal", "wine")]
    assert typed_market.bound_steps(ws, text, steps) == steps
    assert typed_market.catalog(ws, second.character.id) == ([], {})
    op = SimpleNamespace(actor=second.character.id, text=text, kind="action:buy")
    ws.plan_now = steps
    with patch.object(operation, "current", return_value=op), patch.object(typed_market, "settle") as settle:
        assert typed_market.handle(ws, second.character.id, steps[0], reader.clauses[0], inferred_purchase=True)
        assert not settle.called
        ws.player = second
        with patch.object(ws, "refuse") as refused:
            assert typed_market.handle(ws, second.character.id, steps[0], reader.clauses[0], inferred_purchase=True)
            refused.assert_called_once_with(ws.STALE_OFFER)
        assert not settle.called
    assert ws.store.load_player(first.character.id).character.coins == 1000
    assert ws.store.load_player(second.character.id).character.coins == 500
    game.close()


failed = []
for check in [purchase_and_travel, two_orders, query_and_purchase, omitted_condition, question_punctuation,
              repeated_order, shared_terms, another_customer]:
    try:
        check()
    except AssertionError:
        failed.append(check.__name__)
        print("FAIL", check.__name__, file=sys.__stdout__)
    else:
        print("PASS", check.__name__, file=sys.__stdout__)
assert not failed, failed
