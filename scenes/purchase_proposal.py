"""Bind a reader's single physical purchase to the customer's words and the engine's own terms."""
from dataclasses import asdict, dataclass, replace
import re

from engine import addressing, inventory, typed_trade
from scenes import checkout_tender, purchase_reference, purchase_terms, typed_market


@dataclass(frozen=True)
class PurchaseProposal:
    terms: typed_trade.Quote
    order_words: str
    lot_words: str
    requirement: purchase_terms.PriceRequirement | None = None
    displayed: typed_trade.Quote | None = None
    accepts_displayed: bool = False
    shelf_words: str = ""

    def evidence(self):
        return dict(basis="bound_purchase_proposal", purpose="ownership", payer=self.terms.actor,
                    payee=self.terms.seller, recipient=self.terms.actor, order=self.order_words, lot=self.lot_words,
                    requirement=asdict(self.requirement) if self.requirement else None,
                    displayed=asdict(self.displayed) if self.displayed else None, accepts_displayed=self.accepts_displayed,
                    shelf_words=self.shelf_words)

    def settlement(self, ws, rows, goods):
        terms = self.terms
        if (ws.acting != terms.actor or ws.player_of(terms.actor).location != terms.place
                or not ws.partner or ws.partner.id != terms.seller or ws.partner not in ws.present or ws.partner.gone
                or not typed_trade.live_quote(terms, rows) or not typed_market.physical(terms, goods)):
            return "unsettled"
        if self.displayed:
            from scenes import inference_frame
            previous = inference_frame.last_price_answer(ws, terms.seller, rows, goods)
            if not previous or disclosed_terms(terms, previous) != self.displayed:
                return "unsettled"
            if not self.accepts_displayed:
                return "price"
        if self.requirement and not self.requirement.permits(terms):
            return "price"
        # (c197) The public shelf cannot silently supersede a conflicting personal price.
        if any(q.seller == terms.seller and q.kind == terms.kind and q.key == terms.key
               and q.unit_price != terms.unit_price and entry.data["terms"].get("offered") is None
               for entry, q in typed_market.binding_offers(ws, terms.actor, rows)):
            return "price"
        return "buy"


def disclosed_terms(terms, shown):
    if (shown.get("seller"), shown.get("kind"), shown.get("item")) != (terms.seller, terms.kind, terms.key):
        return None
    if type(shown.get("count")) is not int or type(shown.get("total_copper")) is not int:
        return None
    prior = replace(terms, count=shown["count"])
    return prior if prior.total == shown["total_copper"] else None


def capped_order(deed, terms, lot, row):
    parts = addressing.parts(deed.words)
    if len(parts) != 1 or parts[0].quoted or "?" in deed.words:
        return None
    text = deed.words.strip().rstrip(".!").rstrip()
    onset = re.search(rf"\b{purchase_terms.PRICE_ONSET}\b", text, re.I)
    if not onset:
        return None
    if onset.start():
        order, condition = text[:onset.start()].rstrip(" ,"), text[onset.start():]
    else:
        condition, _, order = text.partition(",")
        order = order.strip()
    if not deed.condition or deed.condition.strip(" ,.!") not in condition or not order:
        return None
    proof = purchase_terms.committed_roles(order, lot, terms, row)
    roles = purchase_terms.roles(order, lot, terms, row.seller_names, addressed=True)
    personal_selection = roles and roles[0] == ["selection"] and re.search(r"\bfor (?:me|myself)\b", order, re.I)
    if not personal_selection and (not proof or proof["basis"] != "declaration_roles"):
        return None
    amounts = list(purchase_terms.COSTS.finditer(condition))
    if len(amounts) != 1:
        return None
    amount = amounts[0].group()
    if not deed.price_words or deed.price_words not in condition or amount not in deed.price_words:
        return None
    for relation in ("maximum", "exact"):
        requirement = purchase_terms.price_requirement(condition, relation, amount, lot, terms.count)
        if requirement:
            return PurchaseProposal(terms, order, lot, requirement=requirement)
    return None


def from_reading(deed, terms, rows, goods, shown):
    from scenes import purchase_declaration

    row = typed_trade.available_listing(terms, rows)
    if (not row or terms.unit_price != row.unit_price or not typed_market.physical(terms, goods)
            or not deed.amount or terms.count != deed.amount):
        return None
    if deed.timing == "conditional":
        actual, lot = purchase_declaration.listed_lot(deed.words, rows, terms.seller)
        if actual == terms:
            return capped_order(deed, terms, lot, row)
    elif deed.timing == "now" and not deed.condition:
        choice = purchase_reference.selection(deed.words, deed.amount, row, shown)
        if choice and (prior := disclosed_terms(terms, shown)):
            named = purchase_declaration.counter_read(deed.words, rows, terms.seller)
            if named.kind == "buy" and named.quote == terms:
                # (c197) Naming and ordering a fresh lot independently does not accept a previous total.
                _, lot = purchase_declaration.listed_lot(deed.words, rows, terms.seller)
                return PurchaseProposal(terms, deed.words, lot)
            return PurchaseProposal(terms, deed.words, choice.words, displayed=prior, accepts_displayed=choice.accept_total)
        parts = addressing.parts(deed.words)
        if len(parts) != 1 or parts[0].quoted or "?" in deed.words:
            return None
        prices = list(re.finditer(checkout_tender.PRICE.pattern, deed.words, re.I))
        if len(prices) == 1 and (prices[0][1] or "").casefold() in {"listed", "posted", "marked", "current", "asking"}:
            actual, lot = purchase_declaration.listed_lot(deed.words, rows, terms.seller)
            if actual == terms:
                words = prices[0].group()
                proof = purchase_terms.committed_roles(deed.words, lot, terms, row, shelf_words=words)
                if proof and proof["basis"] == "declaration_roles":
                    return PurchaseProposal(terms, deed.words, lot, shelf_words=words)
    return None
