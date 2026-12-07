"""Pay for the selected lot or ask for work on it through the ordinary counter."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The shopper wants the goods now."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The proposed trade matches."}

    def a_PurchaseDeclaration(self, request, kwargs):
        self.reads += 1
        return self.reading


def exercise(name, selected, paid, *, reference, purpose, outcome, buy, count=1, kind="ownership"):
    game = simlib.campaign("payment_purpose_c182_" + name, seed=88, location="trading_square", minutes=120)
    try:
        ws = game.scene
        ws.opening()
        buyer = ws.acting
        seller = next(n for n in ws.present if any(w.id == "flour" for w in ws.wares_of(n)))
        regard.meet(seller, buyer, ws.minutes)
        ws.store.save_npc(seller)
        ws.partner = seller
        current = ws.player_of(buyer)
        current.character.coins = 550
        ws.store.save_player(current)
        role = ws.world.roles[seller.role]
        flour = next(w for w in role.sells if w.id == "flour")
        barley = flour.model_copy(update={"id": "barley_sack", "name": "a sack of barley", "item": "trail_ration"})
        lot = selected.removesuffix(".")
        line = f"{selected} {paid}"
        reader.plan = [dict(kind="buy", target=seller.id, ware="flour", count=count)]
        reader.reads = 0
        reader.reading = dict(authorized=True, order=line, lot=lot, question="", restrictions=[], clauses=[
            dict(source=selected, role="selection", lot_words=lot, timing="now"),
            dict(source=paid, role="payment", payer_words="I", payee_words="you", timing="now", for_clause=1,
                 amount_words=paid.partition("you ")[2].partition(" for ")[0], consideration_words=purpose,
                 object_words=reference, outcome=outcome)])
        expected = (550 - 8 * count, count, 0) if buy else (550, 0, 0)

        def holdings():
            c = game.store.load_player(buyer).character
            return (c.coins, sum(i.quantity for i in c.inventory if i.good == "flour"),
                    sum(i.quantity for i in c.inventory if i.good == "trail_ration"))

        assert holdings() == (550, 0, 0)
        submitted = AcceptedInput(line, name, line)
        with patch.object(role, "sells", [*role.sells, barley]):
            assert game.store.input_outcomes.reserve(buyer, name, line) == "accepted"
            ws.play(submitted)
        assert reader.reads <= 1, (name, reader.reads)
        assert holdings() == expected, (name, holdings(), expected)
        receipt = game.store.input_outcomes.get(buyer, name)
        if kind:
            assert reader.reads == 1
            checked, = [op["purchase_authority"]["reading"] for op in receipt["operations"] if op.get("purchase_authority")]
            recorded = checked.get("payment_purpose", {})
            assert (recorded.get("kind"), recorded.get("object_words")) == (kind, reference), (name, checked)
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(buyer, name, line) == "duplicate"
        ws.play(submitted)
        assert holdings() == expected, (name, holdings(), expected)
    finally:
        game.close()


reader = Reader("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
cases = [
    ("one", "One sack of flour.", "I pay you eight copper for this sack.", "this sack", "for this sack", "ownership", True, 1, "ownership"),
    ("several", "Two sacks of flour.", "I pay you sixteen copper for those sacks.", "those sacks", "for those sacks", "ownership", True, 2, "ownership"),
    ("sewing", "One sack of flour.", "I pay you eight copper for sewing that sack.", "that sack", "for sewing that sack", "service", False, 1, "service"),
    ("appraisal", "One sack of flour.", "I pay you five copper for an appraisal of that sack.", "that sack", "for an appraisal of that sack", "service", False, 1, "service"),
    ("service_fee", "One sack of flour.", "I pay you twelve copper for sealing that sack.", "that sack", "for sealing that sack", "service", False, 1, "service"),
    ("mislabelled", "One sack of flour.", "I pay you eight copper for sewing that sack.", "that sack", "that sack", "ownership", False, 1, None),
    ("other", "One sack of flour.", "I pay you eight copper for that sack of barley.", "that sack of barley", "that sack of barley", "ownership", False, 1, None),
    ("wrong_count", "One sack of flour.", "I pay you eight copper for those sacks.", "those sacks", "those sacks", "ownership", False, 1, None),
    ("repeat", "One sack of flour.", "I pay you eight copper for that sack, reserving that sack.", "that sack", "that sack", "ownership", False, 1, None),
    ("qualified", "One sack of flour.", "I pay you eight copper for that sack after my sister returns.", "that sack", "that sack", "ownership", False, 1, None),
]
errors = []
for typed in (False, True):
    inventory.RULES["bind_typed_trades"] = typed
    for key, selected, tender, ref, purpose, outcome, buy, count, kind in cases:
        try:
            exercise(key, selected, tender, reference=ref, purpose=purpose, outcome=outcome, buy=buy, count=count, kind=kind)
        except AssertionError as exc:
            errors.append((typed, key, str(exc)))
        else:
            print("PASS", key, "typed" if typed else "ordinary", file=sys.__stdout__)
assert not errors, errors
