"""An addressed customer's present preference can open one exact purchase question without spending coin."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from scenes import purchase_declaration
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The buyer orders flour."}

    def a_PurchaseDeclaration(self, request, kwargs):
        return {"authorized": True, "order": self.source, "lot": self.lot, "question": "", "restrictions": [],
                "clauses": [{"source": self.source, "role": "purchase", "lot_words": self.lot,
                             "outcome": "ownership", "timing": "now"}]}


def exercise(key, line, *, confirm=False, no_reader=False):
    with closing(simlib.campaign("counter_selection_" + key, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        actor = ws.acting
        seller = next(n for n in ws.present if n.role == "baker")
        regard.meet(seller, actor, ws.minutes)
        game.store.save_npc(seller)
        ws.partner = seller
        who = ws.player_of(actor)
        who.character.coins = 550
        game.store.save_player(who, actor)
        lot = "two sacks of flour"
        reader.source, reader.lot = line, lot
        reader.plan = [{"kind": "buy", "target": seller.id, "ware": "room", "count": 6}]
        if no_reader:
            with patch.object(purchase_declaration, "read_declaration", return_value=None):
                ws.play(line)
        else:
            ws.play(line)
        assert game.store.load_player(actor).character.coins == 550
        ws = game.reopen(opening=False)
        asked = game.store.load_question(actor)
        assert bool(asked) == confirm, (key, asked)
        if confirm:
            terms = asked["data"]["purchase_choice"]
            assert (terms["actor"], terms["key"], terms["count"], terms["seller"]) == (actor, "flour", 2, seller.id)
            assert "16 copper" in asked["question"] and game.store.load_question("other") is None, asked
            ws.enter("trading_square")
            yes = AcceptedInput("Yes.", "this-quote", "Yes.")
            assert game.store.input_outcomes.reserve(actor, yes.request_id, str(yes)) == "accepted"
            ws.play(yes)
            ws = game.reopen(opening=False)
            assert game.store.input_outcomes.reserve(actor, yes.request_id, str(yes)) == "duplicate"
            ws.play(yes)
            held = game.store.load_player(actor).character
            assert (held.coins, sum(i.quantity for i in held.inventory if i.good == "flour")) == (534, 2)


reader = Reader("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
for key, source, yes in (
        ("need", "I need two sacks of flour, please.", True),
        ("desire", "I would like two sacks of flour.", True),
        ("reported", "My brother said I need two sacks of flour.", False),
        ("future", "I need two sacks of flour after closing.", False),
        ("price", "How much would two sacks of flour be?", False),
        ("service", "I need two sacks of flour sewn shut.", False),
        ("owned", "I need my two sacks of flour back.", False),
        ("secondary", "I need two sacks of flour and the key to your stall.", False)):
    exercise(key, source, confirm=yes)
exercise("missing", "I would like two sacks of flour.", no_reader=True)
print("PASS source-grounded preference, actor-bound quote, reloaded acceptance, duplicate and six unrelated intentions")
