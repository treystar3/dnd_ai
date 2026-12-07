"""A service fee or an unresolved payment purpose does not silently become an order for goods."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The shopper wants to buy a sack of flour."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The order is clear."}

    def a_PurchaseDeclaration(self, request, kwargs):
        return self.payment

    def a_TradePassage(self, request, kwargs):
        self.drafts += 1
        return {"text": "The baker promises to finish the sewing before dusk.", "gesture": None}

    def a_OutcomeReading(self, request, kwargs):
        return {"sequence": ["unsettled"], "covers_every_fact": True, "invented_or_reversed": False,
                "gesture_safe": True}


def holdings(game):
    buyer = game.store.load_player().character
    return buyer.coins, sum(i.quantity for i in buyer.inventory if i.good == "flour")


def shop(case, typed):
    inventory.RULES["bind_typed_trades"] = typed
    game = simlib.campaign(f"payment_routing_{case}_{typed}", seed=88, location="trading_square", minutes=120)
    scene = game.scene
    scene.opening()
    buyer = scene.player_of(scene.acting)
    buyer.character.coins = 550
    game.store.save_player(buyer)
    seller = next(n for n in scene.present if any(w.id == "flour" for w in scene.wares_of(n)))
    regard.meet(seller, scene.acting, scene.minutes)
    game.store.save_npc(seller)
    scene.partner = seller
    reader.plan = [dict(kind="buy", target=seller.id, ware="flour", count=1)]
    return game, scene


def fee_read(amount, purpose, outcome):
    choice = "One sack of flour."
    payment = f"I pay you {amount} copper for {purpose}."
    line = choice + " " + payment
    reader.payment = dict(authorized=True, order=line, lot="One sack of flour", question="", restrictions=[],
        clauses=[dict(source=choice, role="selection", timing="now", lot_words="One sack of flour"),
                 dict(source=payment, role="payment", timing="now", payer_words="I", payee_words="you",
                      amount_words=amount + " copper", consideration_words="for " + purpose,
                      object_words="that sack", outcome=outcome, for_clause=1)])
    return line


def service(typed):
    game, scene = shop("service", typed)
    try:
        line = fee_read("five", "an appraisal of that sack", "service")
        shown = simlib.quiet_console()
        drafts = reader.drafts
        scene.play(line)
        assert holdings(game) == (550, 0) and not game.store.load_question(scene.acting)
        assert any("appraisal" in str(t).lower() and "include" in str(t).lower() for _, t in shown), shown
        assert reader.drafts > drafts and not any("finish the sewing" in str(t) for _, t in shown)
        game.reopen(opening=False)
        assert holdings(game) == (550, 0)
        assert "appraisal" in game.store.load_story()[1]["text"].lower()
    finally:
        game.close()


def clarify(typed, pay_for_work=False):
    game, scene = shop("clarify_" + str(pay_for_work), typed)
    try:
        scene.play(fee_read("eight", "sewing that sack", "unknown"))
        assert holdings(game) == (550, 0)
        question = game.store.load_question(scene.acting)
        assert question and "paying for" in question["question"], question
        assert game.store.load_question("visitor") is None
        scene = game.reopen()
        scene.play("yes")
        assert holdings(game) == (550, 0) and game.store.load_question(scene.acting) == question
        if pay_for_work:
            reader.plan = [dict(kind="buy", target=question["data"]["purchase_choice"]["seller"], ware="room", count=1)]
            shown = simlib.quiet_console()
            scene.play("For sewing that sack.")
            assert any("include sewing that sack" in str(t) for _, t in shown), shown
            scene = game.reopen()
            assert holdings(game) == (550, 0) and game.store.load_question(scene.acting) is None
            return
        request = AcceptedInput("For a sack of flour.", "purpose-answer", "For a sack of flour.")
        assert game.store.input_outcomes.reserve(scene.acting, request.request_id, str(request)) == "accepted"
        scene.play(request)
        assert holdings(game) == (542, 1) and game.store.load_question(scene.acting) is None, holdings(game)
        scene = game.reopen()
        assert game.store.input_outcomes.reserve(scene.acting, request.request_id, str(request)) == "duplicate"
        scene.play(request)
        assert holdings(game) == (542, 1)
    finally:
        game.close()


reader = Reader("warrior", 88)
reader.drafts = 0
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
failed = []
for typed in (False, True):
    for check, args in ((service, ()), (clarify, (False,)), (clarify, (True,))):
        try:
            check(typed, *args)
            print("PASS", check.__name__, typed, args, file=sys.__stdout__)
        except AssertionError as exc:
            failed.append((check.__name__, typed, args, str(exc)))
            print("FAIL", *failed[-1], file=sys.__stdout__)
assert not failed, failed
