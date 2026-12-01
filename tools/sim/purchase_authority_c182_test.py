"""A price question and a current order for the same lot take different paths through normal input."""
import json
import sys

sys.path.insert(0, ".")
import simlib
from engine import inventory, operation, regard
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditMeaning(self, request, kwargs):
        return {"meaning": "The shopper buys the flour now."}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The proposed order matches."}

    def a_PurchaseDeclaration(self, request, kwargs):
        assert operation.current() is None
        payload = json.loads(request)
        assert payload["declaration"] == self.words
        self.extra += 1
        return self.reading

    def a_ConditionMatch(self, request, kwargs):
        assert operation.current() is None
        return {"equivalent": True}

    def a_MarketDeedScopes(self, request, kwargs):
        return {"independent": True, "clauses": self.clauses}


reader = Reader("warrior", 88)
simlib.install(reader)
inventory.RULES["verify_purchase_authority"] = True
failed = []


def check(label, actual, expected):
    print(("PASS " if actual == expected else "FAIL ") + label, actual, file=sys.__stdout__)
    if actual != expected:
        failed.append(label)


def fixture(name, typed):
    inventory.RULES["bind_typed_trades"] = typed
    game = simlib.campaign("purchase_authority_c182_" + name, seed=88, location="trading_square", minutes=120)
    ws = game.scene
    ws.opening()
    buyer = ws.player_of(ws.acting)
    buyer.character.coins = 550
    ws.store.save_player(buyer)
    for npc in ws.present:
        regard.meet(npc, ws.acting, ws.minutes)
        ws.store.save_npc(npc)
    seller = next(n for n in ws.present if any(w.id == "flour" for w in ws.wares_of(n)))
    ws.partner = seller
    return game, ws, seller


def run(name, typed, line, reading, *, purchase, reads, good="flour", lot="two sacks of flour", count=2,
        confirm=None):
    game, ws, seller = fixture(name, typed)
    actor = ws.acting
    row = next(w for w in ws.wares_of(seller) if w.id == good)
    if callable(line):
        line, reading = line(seller.label(actor))
    total = count * ws.quote_ware(seller, row).price
    if good == "flour":
        assert total == 16
    reader.plan = [{"kind": "buy", "target": seller.id, "ware": good, "count": count, "summary": "Buy it now."}]
    reader.words, reader.reading, reader.extra = line, reading, 0
    shown = simlib.quiet_console()
    request = AcceptedInput(line, "shopper-request", line)
    assert game.store.input_outcomes.reserve(actor, request.request_id, line) == "accepted"
    ws.play(request)
    question = game.store.load_question(actor) or {}
    if confirm:
        check(name + " bound choice", question.get("data", {}).get("purchase_choice", {}).get("count"), count)
    elif not purchase:
        check(name + " no prompt overriding a deferred purchase", bool(question.get("data", {}).get("purchase_choice")), False)

    def state(store):
        c = store.load_player(actor).character
        return c.coins, sum(i.quantity for i in c.inventory if i.good == good)

    expected = (550 - total, count) if purchase else (550, 0)
    check(name + " resolved purse and goods", state(game.store), expected)
    if not purchase:
        check(name + " received the price for the whole lot",
              any(lot in str(s).casefold() and f"{total} copper" in str(s).casefold() for _, s in shown), True)
    check(name + " separate consent reads", reader.extra, reads)
    ws = game.reopen(opening=bool(confirm))
    check(name + " reopened", state(game.store), expected)
    assert game.store.input_outcomes.reserve(actor, request.request_id, line) == "duplicate"
    ws.play(request)
    check(name + " retried", state(game.store), expected)
    if confirm:
        if confirm == "reprice":
            ws.haggle_factor = 2
        ws.play("yes")
        check(name + " fresh consent", state(game.store), (550, 0) if confirm == "reprice" else (550 - total, count))
        if confirm == "reprice":
            check(name + " changed price requires a choice",
                  game.store.load_question(actor)["data"]["purchase_choice"]["unit_price"], total * 2 // count)
    game.close()


condition = "When my brother returns"
order = "I will buy two sacks of flour"
ceiling = "if the pair costs ten copper or less"
question = "What do they cost today?"
words = f"{condition} {order} {ceiling}. {question}"
truthful = dict(authorized=False, order=order, lot="two sacks of flour", question=question,
                restrictions=[dict(source=condition, kind="unknown"), dict(source=ceiling, kind="maximum",
                amount="ten copper")])
colluding = dict(authorized=True, order=order, lot="two sacks of flour", question="", restrictions=[])

for typed in (False, True):
    route = "typed" if typed else "ordinary"
    lot = "two sacks of flour"
    for label, first, paid, moves in (
            ("two_parts", "Two sacks of flour.", "I hand you sixteen copper.", True),
            ("service_fee", "Appraise two sacks of flour.", "I pay you sixteen copper.", False)):
        line = first + " " + paid
        claims = [dict(source=first, role="selection", lot_words=first[first.casefold().index(lot):-1],
                       timing="now"),
                  dict(source=paid, role="payment", payer_words="I", payee_words="you", amount_words="sixteen copper",
                       for_clause=1, timing="now")]
        run(route + "_" + label, typed, line, dict(authorized=True, order=line,
            lot=claims[0]["lot_words"], question="", restrictions=[], payment_verb="Appraise", clauses=claims),
            purchase=moves, reads=1)
    first, tender = "Two sacks of flour.", "I hand you sixteen copper."
    clauses = [dict(source=first, role="selection", lot_words="Two sacks of flour", timing="now"),
               dict(source=tender, role="payment", amount_words="sixteen copper", payer_words="I",
                    payee_words="you", timing="now")]
    for label, change, confirmation in (("missing_link", {}, "confirm"), ("bad_reference", {"for_clause": 2}, None),
                                        ("later", {"timing": "later", "for_clause": 1}, None)):
        run(route + "_" + label, typed, first + " " + tender, dict(colluding, order=tender,
            clauses=[clauses[0], dict(clauses[1], **change)]), purchase=False, reads=1, confirm=confirmation)
    for kind, reading in (("two_wrong", truthful), ("all_wrong", colluding)):
        run(route + "_" + kind, typed, words, reading, purchase=False, reads=1)
    service = "Appraise two sacks of flour. I pay you sixteen copper."
    run(route + "_legacy_service_fee", typed, service, dict(colluding, order=service, payment_verb="appraise"),
        purchase=False, reads=1)
    for role, amount, link, payable in (("selection", "fifteen copper", 1, True),
                                        ("purchase", "fifteen copper", 1, True),
                                        ("purchase", "fourteen copper", 1, False),
                                        ("purchase", "fifteen copper", 2, False)):
        chosen = "I order one trail ration."
        tender = f"I give you {amount} for it."
        claims = [dict(source=chosen, role=role, lot_words="one trail ration", timing="now"),
                  dict(source=tender, role="payment", payer_words="I", payee_words="you", amount_words=amount,
                       consideration_words="for it", for_clause=link, timing="now")]
        run(f"{route}_order_link_{role}_{amount.split()[0]}_{link}", typed, chosen + " " + tender,
            dict(colluding, order=chosen, lot="one trail ration", clauses=claims), purchase=payable, reads=1,
            good="trail_ration", lot="a trail ration", count=1)
        if role == "selection":
            run(route + "_duplicate_tender", typed, " ".join((chosen, tender, tender)), dict(colluding,
                order=chosen, lot="one trail ration", clauses=[*claims, claims[-1]]), purchase=False, reads=1,
                good="trail_ration", lot="a trail ration", count=1)
    for label, first, second, claim, payable in (
            ("hand_to_buyer", "Give me one trail ration.", "I pay you fifteen copper for it.", "for it", True),
            ("unknown_service", "Polish one trail ration.", "I pay you fifteen copper for it.", "for it", False),
            ("third_party", "One trail ration.", "I hand her fifteen copper.", "", False),
            ("wrong_source", "One trail ration.", "I hand you fifteen copper tomorrow.", "", False),
            ("other_consideration", "One trail ration.", "I pay you fifteen copper for keeping it.", "for keeping it", False)):
        token = first[first.casefold().index("one trail ration"):-1]
        claimed = [dict(source=first, role="selection", lot_words=token, timing="now"),
                   dict(source=second, role="payment", payer_words="I", payee_words="her" if label == "third_party" else "you",
                        amount_words="fifteen copper", consideration_words=claim, for_clause=1, timing="now")]
        run(route + "_" + label, typed, first + " " + second, dict(authorized=True, order=second,
            lot=token, question="", restrictions=[], clauses=claimed), purchase=payable, reads=1,
            good="trail_ration", lot="a trail ration", count=1)
    run(route + "_clear", typed, "I buy two sacks of flour at the listed price.", {},
        purchase=True, reads=0)
    run(route + "_seller_and_price", typed, "I'll buy two sacks of flour from you for sixteen copper.", {},
        purchase=True, reads=0)
    for idx, (words_paid, verb) in enumerate((
            ("For sixteen copper, sell me two sacks of flour.", "sell"),
            ("Take sixteen copper from my purse for two sacks of flour.", "take"),
            ("I pay you sixteen copper for two sacks of flour.", "pay"),
            ("Give me two sacks of flour and charge me sixteen copper.", "give"),
            ("Sell me two sacks of flour at eight copper each.", "sell"))):
        run(route + "_role_order_" + str(idx), typed, words_paid, dict(
            authorized=True, order=words_paid, lot="two sacks of flour", question="", payment_verb=verb, restrictions=[]),
            purchase=True, reads=1)
    reversed_payer = "I charge you sixteen copper for two sacks of flour."
    run(route + "_wrong_payer", typed, reversed_payer, dict(authorized=True, order=reversed_payer,
        lot="two sacks of flour", question="", payment_verb="charge", restrictions=[]), purchase=False, reads=1)
    for limit, amount, payable in (("ten", "ten copper", False), ("twenty", "twenty copper", True)):
        bound = "if the pair costs " + amount + " or less"
        run(route + "_" + limit, typed, f"{order} {bound}.", {**colluding, "restrictions": [
            dict(source=bound, kind="maximum", amount=amount)]}, purchase=payable, reads=1)
    cheap = "if the pair costs at most twenty copper"
    run(route + "_absent_relative", typed, f"{condition} {order} {cheap}.",
        {**colluding, "restrictions": [dict(source=cheap, kind="maximum", amount="twenty copper")]},
        purchase=False, reads=1)
    disguised = "if the pair costs at most twenty copper after my brother returns"
    run(route + "_hidden_prerequisite", typed, f"{order} {disguised}.",
        {**colluding, "restrictions": [dict(source=disguised, kind="maximum", amount="twenty copper")]},
        purchase=False, reads=1)
    ambiguous = "Bag two sacks of flour and charge me sixteen copper."
    run(route + "_opaque_tender", typed, ambiguous, dict(colluding, order=ambiguous, payment_verb="bag"),
        purchase=False, reads=1)
    opaque = "Ring me up for three trail rations"
    run(route + "_opaque_consideration", typed, opaque + ". Charge my purse forty five copper for them.",
        dict(colluding, order=opaque, lot="three trail rations", payment_verb="Ring"), purchase=False, reads=1,
        good="trail_ration", lot="three trail rations", count=3)
    phrase = "Give me three trail rations"
    trial = dict(authorized=True, order=phrase, lot="three trail rations", question="", restrictions=[], payment_verb="Give")
    run(route + "_other_order", typed, phrase + ". Charge my purse forty five copper.", trial, purchase=True, reads=1,
        good="trail_ration", lot="three trail rations", count=3)
    for answer in ("confirm", "reprice"):
        run(route + "_choice_" + answer, typed, phrase, {**trial, "authorized": False}, purchase=False, reads=1,
            good="trail_ration", lot="three trail rations", count=3, confirm=answer)

    for good, noun, number, price, repeat in (
            ("trail_ration", "one trail ration", 1, "fifteen copper", "I'll take just that one now."),
            ("flour", "two sacks of flour", 2, "sixteen copper", "I will take both now.")):
        instruction = f"Wrap {noun} for me"
        price_term = f"for {price} in all" if number == 2 else f"at {price}"
        line = f"{instruction} {price_term}. {repeat}"
        run(route + "_priced_repeat_" + good, typed, line, dict(authorized=True, order=instruction,
            lot=noun, question="", payment_verb="Wrap", restrictions=[dict(source=price_term, kind="exact", amount=price)]),
            purchase=True, reads=1, good=good, lot=noun, count=number)
    weigh = "Weigh two sacks of flour."
    run(route + "_weigh", typed, weigh, {**colluding, "order": weigh, "payment_verb": "Weigh"},
        purchase=False, reads=1)
    for action in ("Show me", "Inspect"):
        phrase = action + " one trail ration"
        quoted = "at fifteen copper"
        run(route + "_price_is_not_payment_" + action.split()[0], typed, f"{phrase} {quoted}.",
            dict(authorized=True, order=phrase, lot="one trail ration", payment_verb=action.split()[0],
                 restrictions=[dict(source=quoted, amount="fifteen copper", kind="exact")], question=""),
            purchase=False, reads=1, good="trail_ration", lot="a trail ration", count=1)
    direct = "I'll take one trail ration at fifteen copper."
    echo = "Just the one, please."
    run(route + "_quantity_echo", typed, direct + " " + echo, dict(authorized=True, order=direct + " " + echo,
        lot="one trail ration", question="", restrictions=[dict(source="at fifteen copper", amount="fifteen copper",
        kind="exact")], payment_verb="take"), purchase=True, reads=1, good="trail_ration", lot="a trail ration", count=1)
    for name, remainder in (("changed_count", "Just the two, please."),
                            ("new_condition", "Just the one, once she gets back.")):
        run(route + "_echo_" + name, typed, direct + " " + remainder,
            dict(authorized=True, order=direct, lot="one trail ration", question="", payment_verb="take",
                 restrictions=[dict(source="at fifteen copper", amount="fifteen copper", kind="exact")]),
            purchase=False, reads=1, good="trail_ration", lot="a trail ration", count=1)

    for polarity in (True, False):
        def observed(name):
            state = f"if {name} is {'here' if polarity else 'absent'}"
            return f"{order} {state}.", dict(colluding, restrictions=[dict(
                source=state, kind="observation", condition=dict(words=state, subject_words=name,
                                                                 relation="present", expected=polarity))])

        run(route + "_observed_" + str(polarity), typed, observed, None, purchase=polarity, reads=1)

    game, ws, seller = fixture(route + "_two_deeds", typed)
    reader.clauses = ["I buy two sacks of flour.", "I walk to the watch tower."]
    reader.plan = [{"kind": "buy", "target": seller.id, "ware": "flour", "count": 2},
                   {"kind": "move", "destination": "watch_tower"}]
    ws.play(" ".join(reader.clauses))
    buyer = game.store.load_player(ws.acting)
    check(route + " independently requested purchase and travel", (buyer.character.coins, buyer.location),
          (534, "watch_tower"))
    game.close()

if failed:
    raise SystemExit("failed: " + ", ".join(failed))
