"""A shopper can take the seller's exact offer until the shift ends, including across a load."""
import sys
from contextlib import contextmanager
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import clock, inventory, obligations, regard, situation_parts
import config
from scenes import typed_market
from ui import console


class Reading(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return dict(matches=True, reason="The player addressed the seller.")

    def a_SpokenPrice(self, request, kwargs):
        assert not self.scene.store._db.in_transaction
        return dict(offered=self.promise, count=2, amount_words="six copper")


reader = Reading("warrior", 8)
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
ACCEPT = "I accept your price."


@contextmanager
def campaign(name, typed):
    inventory.RULES["bind_typed_trades"] = typed
    game = simlib.campaign(f"purchase_quote_c182_{int(typed)}_{name}", seed=8, minutes=120, location="tilted_plough")
    try:
        ws = game.scene
        ws.enter("tilted_plough")
        npc = next(n for n in ws.present if n.role == "innkeeper")
        regard.meet(npc, ws.acting, ws.minutes)
        ws.store.save_npc(npc)
        ws.player_of(ws.acting).character.coins = 550
        ws.store.save_player(ws.player_of(ws.acting), ws.acting)
        ws.partner = npc
        situation_parts.give_stock(ws.store, npc, "wine", 3, "test_vintner", ws.minutes)
        ws.haggle_factor = 3 / inventory.GOODS["wine"].price
        yield game, ws, npc.id
    finally:
        game.close()


def play(ws, seller, text, kind, ware="room"):
    reader.scene = ws
    reader.plan = [dict(kind=kind, target=seller, ware=ware) if kind == "buy" else
                   dict(kind=kind, target=seller, speech=text)]
    shown = simlib.quiet_console()
    console.put("npc_says", lambda name, words, *_, **kw: shown.append(("speaker", words)))
    console.put("dialogue", lambda *args, **kw: shown.extend(("speech", str(part)) for part in args))
    ws.play(text)
    assert not ws.world_failures(), ws.world_failures()
    return " ".join(line for _, line in shown)


def speak(ws, seller, promise=True, lot="two measures of wine"):
    reader.promise = promise
    speech = (f"I'll sell you {lot} for six copper." if promise else
              "They paid six copper for two measures of wine in Parth.")
    reader.reply_extra = {"speech": speech}
    shown = play(ws, seller, "Tell me about your wine.", "talk")
    assert speech in shown, shown
    return obligations.open_ones(ws.store, "shop_quote", holder=seller, who=ws.acting)


def holdings(ws, actor=None):
    c = ws.store.load_player(actor or ws.acting).character
    return c.coins, sum(i.quantity for i in c.inventory if i.good == "wine")


def reopen(game):
    ws = game.reopen(opening=False)
    ws.enter("tilted_plough")
    ws.haggle_factor = 4 / inventory.GOODS["wine"].price
    return ws


def honor(typed):
    with campaign("honor", typed) as (game, ws, seller):
        before = holdings(ws)
        offer, = speak(ws, seller)
        assert offer.data["terms"]["listing"]["count"] == 2 and before == holdings(ws)
        reader.reply_extra = {"speech": "Rain before evening, if those clouds hold."}
        play(ws, seller, "Do you think it will rain?", "talk")
        ws.enter("parth")
        ws.enter("tilted_plough")
        ws = reopen(game)
        play(ws, seller, ACCEPT, "buy")
        assert holdings(ws) == (before[0] - 6, before[1] + 2), holdings(ws)
        ws = reopen(game)
        play(ws, seller, ACCEPT, "buy")
        assert holdings(ws) == (before[0] - 6, before[1] + 2)


def identified_offer(typed):
    with campaign("identified", typed) as (game, ws, seller):
        speak(ws, seller, lot="two jars of wine")
        ws = reopen(game)
        minute = ws.minutes
        shown = play(ws, seller, "I accept your offer for one jar of wine.", "talk")
        assert "no coin or goods change hands" in shown.casefold() and holdings(ws) == (550, 0), shown
        assert ws.minutes == minute, "the misclassified refusal used conversation time"
        for suffix in ("one jar of wine", "two barrels of wine", "two jars of wine after sundown", "two jars of wine?"):
            play(ws, seller, "I accept your offer for " + suffix, "buy", "wine")
            assert holdings(ws) == (550, 0), suffix
        play(ws, seller, "I accept your offer for two jars of wine.", "buy", "wine")
        assert holdings(ws) == (544, 2), holdings(ws)
        ws = reopen(game)
        assert holdings(ws) == (544, 2)


def pay_for_prior_lot(typed):
    with campaign("pay_for_prior", typed) as (game, ws, seller):
        offer, = speak(ws, seller, lot="two jars of wine")
        ws = reopen(game)
        reader.reply_extra = {"speech": "Good to see you again."}
        play(ws, seller, "Good evening, innkeeper.", "talk")
        payee = ws.store.load_npc(seller).label(ws.acting)
        for noun, price, expected in (("that jar", "six", 550), ("those jars", "eight", 550),
                                      ("those jars", "six", 544)):
            line = f"I pay {payee} {price} copper for {noun}."
            clause = dict(source=line, role="payment", timing="now", payer_words="I", payee_words=payee,
                          amount_words=price + " copper", consideration_words=noun, object_words=noun,
                          outcome="ownership")
            reply = dict(authorized=True, order=line, lot=noun, question="", restrictions=[], clauses=[clause])
            with patch.object(reader, "a_PurchaseDeclaration", create=True, return_value=reply):
                shown = play(ws, seller, line, "buy", "room")
            assert holdings(ws) == (expected, 0 if expected == 550 else 2), (noun, price, shown, holdings(ws))
        ws = reopen(game)
        assert holdings(ws) == (544, 2) and ws.store.load_entity(offer.ref).state == "taken"


def ambiguous_prior_payment(typed):
    with campaign("prior_topic", typed) as (game, ws, seller):
        offer, = speak(ws, seller, lot="two jars of wine")
        ws = reopen(game)
        reader.reply_extra = {"speech": "I can arrange ribbon for the same fee."}
        play(ws, seller, "Could they be tied with ribbon?", "talk")
        payee = ws.store.load_npc(seller).label(ws.acting)
        line = f"I pay {payee} six copper for them."
        reply = dict(authorized=True, order=line, lot="them", restrictions=[], question="", clauses=[
            dict(source=line, role="payment", timing="now", payer_words="I", payee_words=payee,
                 amount_words="six copper", consideration_words="them", object_words="them", outcome="ownership")])
        with patch.object(reader, "a_PurchaseDeclaration", create=True, return_value=reply):
            shown = play(ws, seller, line, "buy", "room")
        assert holdings(ws) == (550, 0) and ws.store.load_entity(offer.ref).state == "offered", shown
        assert "what you're paying for" in shown and "6 copper" in shown, shown
        ws = reopen(game)
        saved = ws.store.load_question(ws.acting)
        assert saved["data"]["payment_focus"]["offer_ref"] == offer.ref
        play(ws, seller, "yes", "buy", "room")
        assert holdings(ws) == (550, 0)
        play(ws, seller, "for two jars of wine", "buy", "room")
        assert holdings(ws) == (544, 2) and ws.store.load_entity(offer.ref).state == "taken"


def expired(typed, *, aged=False):
    from storage.campaign import JOURNAL_CHECK, JOURNAL_KEEP
    with campaign("expired_aged" if aged else "expired", typed) as (game, ws, seller):
        before = holdings(ws)
        speak(ws, seller)
        ws = reopen(game)
        ws.store.meta.minutes += clock.MINUTES_PER_DAY
        ws.store.save_meta()
        if aged:
            last = ws.store._db.execute("SELECT max(seq) FROM event_log").fetchone()[0]
            ws.store._db.executemany("INSERT INTO event_log(seq, minute, kind) VALUES (?, 0, 'old')",
                                     [(seq,) for seq in range(last + 1, JOURNAL_KEEP + JOURNAL_CHECK)])
            ws.store._db.commit()
        shown = play(ws, seller, ACCEPT, "buy")
        assert holdings(ws) == before and "8 copper" in shown and "wine" in shown, shown
        if aged:
            assert ws.store._db.execute("SELECT min(seq) FROM event_log").fetchone()[0] == JOURNAL_CHECK + 1
        ws = reopen(game)
        play(ws, seller, ACCEPT, "buy")
        assert holdings(ws) == (before[0] - 8, before[1] + 2)


def expired_aged(typed):
    expired(typed, aged=True)


def different_buyer(typed):
    with campaign("customer", typed) as (game, ws, seller):
        first, before = ws.acting, holdings(ws)
        speak(ws, seller)
        second = simlib.stood_beside(ws, "second")
        ws.store.save_player(second, "second")
        ws.player = second
        play(ws, seller, ACCEPT, "buy")
        assert holdings(ws, "second") == before and holdings(ws, first) == before


def missing(typed):
    with campaign("short", typed) as (game, ws, seller):
        before = holdings(ws)
        speak(ws, seller)
        ws = reopen(game)
        situation_parts.take_stock(ws.store, seller, "wine", 2, ws.minutes)
        shown = play(ws, seller, ACCEPT, "buy", "meal")
        assert holdings(ws) == before and ws.STALE_OFFER in shown, shown
        # Once that source is exhausted the keeper also stocks ordinary wine under a different key.
        situation_parts.take_stock(ws.store, seller, "wine", 1, ws.minutes)
        play(ws, seller, ACCEPT, "buy", "wine")
        assert holdings(ws) == before


def substituted(typed):
    with campaign("substitute", typed) as (game, ws, seller):
        before = holdings(ws)
        speak(ws, seller)
        ws = reopen(game)
        situation_parts.take_stock(ws.store, seller, "wine", 3, ws.minutes)
        npc = ws.store.load_npc(seller)
        situation_parts.give_stock(ws.store, npc, "wine", 5, "other_shipment", ws.minutes)
        shown = play(ws, seller, ACCEPT, "buy", "wine")
        assert holdings(ws) == before and ws.STALE_OFFER in shown, shown


def scoped(typed, price_term=""):
    with campaign("scoped", typed) as (game, ws, seller):
        before = holdings(ws)
        speak(ws, seller)
        ws = reopen(game)
        buyer = ws.player_of(ws.acting)
        buyer.party = [dict(id="ivy", name="Ivy Reed", role="fighter", level=3, pronoun="she", permanent=True, active=True)]
        buyer.party_mode = "with"
        ws.store.save_player(buyer, ws.acting)
        ws.partner = next(n for n in ws.present if n.id == seller)
        context = "Ivy can carry the wine."
        order = "I buy two wines " + price_term + "." if price_term else ACCEPT
        detail = dict(item="wines", count=2, price_words=price_term, price_relation="previous") if price_term else {}
        parts = [dict(source=context, mode="permission"), dict(source=order, mode="act", kind="buy", to=[seller], **detail)]
        with patch.object(config, "COMPOUND_ROUTING", True), patch.object(reader, "a_CompoundPlan", create=True,
                return_value=dict(parts=parts)) as compound, patch.object(reader, "a_PurchaseAuthority", create=True,
                return_value=dict(authorized=True, basis="previous_quote")):
            shown = play(ws, seller, context + " " + order, "buy")
        expected = before if "after" in price_term else (before[0] - 6, before[1] + 2)
        assert compound.called and holdings(ws) == expected, (shown, ws.last_failure)


def scoped_price(typed):
    scoped(typed, "at the price you quoted")


def scoped_condition(typed):
    scoped(typed, "at the price you quoted after my cousin arrives")


def observation(typed):
    with campaign("observation", typed) as (game, ws, seller):
        before = holdings(ws)
        assert not speak(ws, seller, False)
        play(ws, seller, "How much for two measures of wine?", "buy", "wine")
        assert not obligations.open_ones(ws.store, "shop_quote", seller, ws.acting)
        ws = reopen(game)
        play(ws, seller, ACCEPT, "buy", "wine")
        assert holdings(ws) == before


def unbound_tender(typed):
    with campaign("unbound_tender", typed) as (game, ws, seller):
        shown = play(ws, seller, "I'll pay you seven copper for that parcel.", "buy")
        assert "No coin or goods change hands" in shown and ws.STALE_OFFER not in shown, shown
        assert holdings(ws) == (550, 0)
        assert holdings(reopen(game)) == (550, 0)


def legacy(typed):
    with campaign("legacy", typed) as (game, ws, seller):
        before = holdings(ws)
        row = next(r for r in typed_market.catalog(ws, ws.acting)[0] if r.seller == seller and r.key == "stock:wine")
        listing = dict(actor=ws.acting, place=row.place, seller=seller, kind=row.kind, key=row.key, count=2, unit_price=3)
        obligations.open_(ws.store, "shop_quote", seller, ws.acting, "wine", ws.minutes,
                          dict(listing=listing, shift=typed_market.shift(ws, seller), offered=None))
        ws = reopen(game)
        shown = play(ws, seller, ACCEPT, "buy")
        assert holdings(ws) == before and "8 copper" in shown, shown


failed = []
for trial in (False, True):
    for case in (honor, identified_offer, pay_for_prior_lot, ambiguous_prior_payment, expired, expired_aged,
                 different_buyer, missing, substituted, scoped, scoped_price, scoped_condition, observation, legacy, unbound_tender):
        try:
            case(trial)
        except (AssertionError, ValueError) as problem:
            failed.append((case.__name__, trial, str(problem)))
            print("FAIL", *failed[-1], file=sys.__stdout__)
        else:
            print("PASS", case.__name__, trial, file=sys.__stdout__)
sys.exit(bool(failed))

