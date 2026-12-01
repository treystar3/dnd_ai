"""Hand a validated counter instruction to the normal settlement authority before another reader can reinterpret it."""
from dataclasses import asdict, replace
import re

from engine import addressing, inventory, typed_trade
from llm.contracts import ActionIntent
from scenes import checkout_tender, material_declaration, purchase_declaration, purchase_proposal, purchase_terms, typed_market


_LOT = r"(?:the |your )?@lot"
_TERMS = r"(?:the |your )?(?:(?:current|listed|posted|marked|asking|shelf|total) )?(?:price|cost|total)"
_VALUE = r"(?:cost(?: me| us)?|come to|add up to|set me back)"
_PRICE_QUESTIONS = tuple(re.compile(pattern) for pattern in (
    rf"how much (?:for|is|are) {_LOT}",
    rf"(?:what(?: is|'s)|what would be) {_TERMS} (?:of|for) {_LOT}",
    rf"(?:how much|what) (?:do|does|would|will) {_LOT} {_VALUE}",
    rf"(?:how much|what) (?:do|would|will) (?:you (?:charge(?: me| us)?|ask)|i (?:owe(?: you)?|pay)) for {_LOT}",
    rf"(?:how much|what) (?:does|would|will) it cost (?:to buy|for) {_LOT}",
    rf"what (?:does|would|will) (?:the|your) (?:till|register) (?:show|read) for {_LOT}",
))


def listed_price_question(source, lot, terms, rows):
    # (c194) The entire question must price the seller's lot, including every quantity and qualification.
    row = typed_trade.available_listing(terms, rows)
    words = inventory._said(source)
    if not row or "@" in words:
        return False
    lot_words = inventory._said(lot)
    bare = lot_words.removeprefix("the ")
    if terms.count == 1 and bare not in row.names and any(bare == typed_trade._plural(name) for name in row.names):
        return False
    words = purchase_terms.mark(words, lot_words, "@lot").rstrip(".!?")
    address, comma, rest = words.partition(",")
    if comma and any(address in (label, label.removeprefix("the ")) for label in map(inventory._said, row.seller_names)):
        words = rest.strip()
    words = words.removeprefix("please ").removesuffix(", please")
    return any(pattern.fullmatch(words) for pattern in _PRICE_QUESTIONS)


def selection(words, rows, speaker, q, lot):
    direct = purchase_declaration.counter_read(words, rows, speaker)
    if direct.kind == "buy" and direct.quote == q:
        return True
    # (c186) Courtesy may surround an exact selection. A substantive qualifier still belongs to the order.
    parts = [part.strip() for part in inventory._said(words).rstrip(".!").split(",")]
    if len(parts) == 2 and (parts[0] in {"please", "if you please"} or parts[1] in {"please", "if you please"}):
        return inventory._said(lot) in parts
    return False


def tender(words, q, goods):
    if checkout_tender._directed_payment(words, q, goods):
        return True
    verb, _, amount = inventory._said(words).rstrip(".!").partition(" ")
    if verb not in purchase_terms.BILLS:
        return False
    subject, _, price = amount.partition(" ")
    if subject == ("its" if q.count == 1 else "their"):
        amount = "the " + price
    marked = checkout_tender.PRICE.fullmatch(amount)
    return bool(marked and marked[1] in {"listed", "posted", "marked", "current", "asking"})


def source_proof(source, q, lot, rows, goods):
    parts = addressing.parts(source)
    if not 1 <= len(parts) <= 2 or any(p.quoted or "?" in p.text for p in parts):
        return None
    if not material_declaration.complete_spans(source.replace(addressing.APOS, "'"), [p.text for p in parts]):
        return None
    row = typed_trade.available_listing(q, rows)
    roles = purchase_terms.committed_roles(source, lot, q, row) if len(parts) == 1 else None
    if roles and roles["basis"] == "declaration_roles":
        return {"proof":"complete_exchange_roles", "stated_amounts":roles["stated_amounts"]}
    if len(parts) == 2 and selection(parts[0].text, rows, q.seller, q, lot) and tender(parts[1].text, q, goods):
        return {"proof":"selection_and_posted_tender", "selection":parts[0].text, "tender":parts[1].text}
    return None


def callbacks(ws, declaration, *, allow_checkout=True):
    selected = None

    def nominate(reading, refs, record):
        nonlocal selected
        if not allow_checkout and not (len(reading.deeds) == 1 and reading.deeds[0].effect == "price"):
            return
        trace = {"status":"outside_scope"}
        record["posted_checkout"] = trace
        if len(reading.deeds) != 1:
            return
        deed = reading.deeds[0]
        item = refs.get(deed.target, {})
        listener = refs.get(deed.listener, {})
        conditional = deed.effect == "acquire" and deed.timing == "conditional" and bool(deed.condition)
        if (deed.words != declaration or deed.effect not in {"acquire", "price"} or deed.who != "self"
                or not conditional and (deed.timing != "now" or deed.condition) or item.get("kind") != "goods" or
                (deed.listener and (listener.get("kind"), listener.get("id")) != ("person", item["seller"]))):
            return
        q = typed_trade.Quote(ws.acting, ws.player_of(ws.acting).location, item["seller"], item["ware_kind"],
                              item["id"], deed.amount, item["unit_copper"])
        selected = q, trace, getattr(reading, "_invoice", {}), deed, item.get("displayed_price")
        trace["status"] = "nominated"

    def prepare(scene, source, plan):
        if selected is None or scene is not ws or source != declaration or len(plan) != 1:
            return None
        expected, trace, invoice, deed, displayed = selected
        effect = deed.effect
        if (ws.acting != expected.actor or ws.player_of(ws.acting).location != expected.place
                or not ws.partner or ws.partner not in ws.present or ws.partner.gone or ws.partner.id != expected.seller
                or plan[0].target != expected.seller):
            return None
        if effect == "price":
            if plan[0].kind != "talk" or plan[0].speech != declaration:
                return None
        elif plan[0].kind != "buy" or plan[0].ware != expected.key or (expected.count and plan[0].count != expected.count):
            return None
        rows, goods = typed_market.catalog(ws, ws.acting, refresh=False)
        if effect == "acquire":
            proposal = purchase_proposal.from_reading(deed, expected, rows, goods, displayed)
            if proposal:
                mode = proposal.settlement(ws, rows, goods)
                proof = proposal.evidence()
                plan[0]._counter_occurrence = purchase_declaration.Prepared(
                    expected.actor, declaration, source, ws.store.revision(), mode, expected, proof, proposal=proposal)
                trace.update(status="handed_to_authority", mode=mode, terms=asdict(expected), proof=proof)
                return plan
            if deed.condition or deed.timing != "now":
                return None
        actual, lot = purchase_declaration.listed_lot(source, rows, expected.seller)
        if (not actual or (expected.count and expected.count != actual.count)
                or replace(actual, count=expected.count, unit_price=expected.unit_price) != expected
                or not typed_market.physical(actual, goods)):
            return None
        if effect == "price":
            if not listed_price_question(source, lot, actual, rows):
                return None
            evidence = dict(basis="listed_price_inquiry", lot_words=lot)
            plan[0]._counter_occurrence = purchase_declaration.Prepared(ws.acting, source, source, ws.store.revision(),
                                                                        "price", actual, evidence)
            trace.update(status="handed_to_authority", mode="price", terms=asdict(actual), proof="complete_listed_price_question")
            return plan
        proof = source_proof(source, actual, lot, rows, goods)
        if not proof and not invoice:
            return None
        personal = [(entry, q) for entry, q in typed_market.binding_offers(ws, ws.acting, rows)
                    if q.seller == actual.seller and q.key == actual.key and q.kind == actual.kind
                    and entry.data["terms"].get("offered") is None]
        mode = "buy"
        offer_ref = ""
        if "personal_offer" in invoice:
            from llm import invoice_reader
            amount = invoice_reader.accepted_total(source, lot)
            matches = [(entry, q) for entry, q in personal if q.count == actual.count and q.total == amount]
            if len(matches) == 1 and matches[0][0].ref == invoice["personal_offer"]:
                # (c186) A complete acceptance of a particular seller promise can use only that original obligation.
                entry, actual = matches[0]
                mode, offer_ref = "saved_payment", entry.ref
                proof = {"proof": "accepted_personal_terms", "agreed_total_copper": amount}
            else:
                mode, proof = "price", {"proof": "unavailable_personal_terms"}
        elif not typed_trade.live_quote(actual, rows):
            mode = "unsettled"
        elif actual.unit_price != expected.unit_price or any(q.unit_price != actual.unit_price for _, q in personal):
            mode = "price"
        elif not proof:
            if ws.player_of(actual.actor).character.coins < actual.total:
                return None
            mode = "disputed"
        if not proof:
            # (c186) A proposed checkout may show exact terms. Only a fresh player answer pays.
            origin = "two_readings_propose_invoice" if invoice["readings"] == 2 else "one_reading_proposes_invoice"
            proof = dict(proof=origin, unqualified_selection=mode == "disputed", proposal=invoice)
        data = dict(proof, basis="scoped_posted_checkout", source=source, actor=actual.actor, seller=actual.seller,
                    lot_words=lot, total_copper=actual.total)
        step = ActionIntent(kind="buy", target=actual.seller, ware=actual.key, count=actual.count)
        step._counter_occurrence = purchase_declaration.Prepared(ws.acting, source, source, ws.store.revision(), mode, actual, data,
                                                                offer_ref=offer_ref)
        trace.update(status="handed_to_authority", mode=mode, terms=asdict(actual), proof=proof["proof"])
        return [step]

    return nominate, prepare
