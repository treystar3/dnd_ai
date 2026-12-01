"""A diagnostic semantic nomination may earn an exact purchase question only with an independently proved exchange."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from llm import outcome_reader
from scenes import inference_frame, purchase_declaration
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditVerdict(self, question, options):
        return {"matches": True, "reason": "The player is at the counter."}


def exercise(key, text, *, enabled=True, condition="", amount=3, want=False, immediate=False,
             owned=False, coins=550, changed=False, good="trail_ration"):
    with closing(simlib.campaign("recover_c186_" + key, seed=88, location="trading_square", minutes=120)) as game:
        ws = game.scene
        ws.enter("trading_square")
        actor = ws.acting
        partner = next(n for n in ws.present if n.role == "baker")
        regard.meet(partner, actor, ws.minutes)
        game.store.save_npc(partner)
        ws.partner = partner
        buyer = ws.player_of(actor)
        buyer.character.coins = coins
        if owned:
            buyer.character.inventory.append(inventory.make_good("trail_ration"))
        game.store.save_player(buyer, actor)
        _, refs = outcome_reader.menu(inference_frame.build(ws))
        target = next(k for k,r in refs.items() if r.get("seller") == partner.id and r["id"] == good)
        listener = next(k for k,r in refs.items() if r["id"] == partner.id)
        deed = dict(words=text, effect="acquire", timing="conditional" if condition else "now", who="self",
                    target=target, listener=listener, amount=amount, price_words="", condition=condition)
        records = []
        with patch.object(outcome_reader, "generate", return_value=outcome_reader.OutcomeReading(deeds=[deed])), \
             patch.object(purchase_declaration, "read_declaration", return_value=None), \
             outcome_adapter.installed(ws, text, records, "outcomes", recover_checkout=enabled):
            submission = AcceptedInput(text, key, text)
            assert game.store.input_outcomes.reserve(actor, key, text) == "accepted"
            ws.play(submission)
        assert records and records[0]["origin"] == "outcomes", records
        ws = game.reopen(opening=False)
        assert game.store.load_player(actor).character.coins == coins - (45 if immediate else 0)
        asked = (game.store.load_question(actor) or {}).get("data", {})
        assert bool(asked.get("purchase_choice")) == want, (key, asked, records)
        if not want:
            return
        assert records[0]["checkout_recovery"]["status"] == "confirmation_proposed", records
        frozen = asked["purchase_choice"]
        assert (frozen["actor"], frozen["seller"], frozen["key"], frozen["count"], frozen["unit_price"]) == (
            actor, partner.id, "trail_ration", 3, 15)
        assert not game.store.load_question("another")
        ws.enter("trading_square")
        price = ws.quote_ware
        def repriced(npc, ware, *args, **kw):
            live = price(npc, ware, *args, **kw)
            return live.model_copy(update={"price":live.price + 3}) if changed and ware.id == "trail_ration" else live
        yes = AcceptedInput("Yes.", "answer", "Yes.")
        with patch.object(ws, "quote_ware", side_effect=repriced):
            assert game.store.input_outcomes.reserve(actor, yes.request_id, str(yes)) == "accepted"
            ws.play(yes)
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(actor, yes.request_id, str(yes)) == "duplicate"
        ws.play(yes)
        wallet = game.store.load_player(actor).character
        assert wallet.coins == coins - (0 if changed else 45)
        assert sum(i.quantity for i in wallet.inventory if i.good == "trail_ration") == (0 if changed else 3)


reader = Reader("warrior", 88)
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
order = "Sell me three trail rations."
guard = "if the total is at most forty five copper"
bad = "if the total is at most thirty copper"
unproved = "if my sister arrives before evening"
cases = [
    ("baseline", order, {"enabled":False}),
    ("order", order, {"want":True}),
    ("fresh_price", order, {"want":True,"changed":True}),
    ("direct", "I buy three trail rations.", {"immediate":True}),
    ("cap", f"I'll buy three trail rations {guard}.", {"condition":guard, "want":True}),
    ("too_dear", f"I'll buy three trail rations {bad}.", {"condition":bad}),
    ("unsupported_condition", f"I'll buy three trail rations {unproved}.", {"condition":unproved}),
    ("uncited_condition", f"I'll buy three trail rations {unproved}.", {}),
    ("unproved_fallback", "I'll buy two sacks of flour if sixteen copper covers the pair. If it doesn't, keep them.",
     {"condition":"if sixteen copper covers the pair","good":"flour","amount":2}),
    ("question", "Would three trail rations cost forty five copper?", {}),
    ("owned", "Will you carry my three trail rations for forty five copper?", {"owned":True}),
    ("reported", "My sister said to sell me three trail rations.", {}),
    ("another_payer", "Sell my sister three trail rations.", {}),
    ("declined", "Do not sell me three trail rations.", {}),
    ("wrong_count", order, {"amount":1}),
    ("poor", order, {"coins":44}),
]
failed = []
for key, line, options in cases:
    try:
        exercise(key, line, **options)
        print("PASS", key)
    except AssertionError as error:
        print("FAIL", key, error)
        failed.append(key)
assert not failed, failed
