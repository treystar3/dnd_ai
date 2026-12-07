"""Bind a current listed order and its accompanying payment instruction to the same exchange."""
import re

from engine import addressing, inventory, typed_trade
from scenes import purchase_terms


PRICE = re.compile(r"\b(?:the|your) (?:(listed|posted|marked|current|asking|standard|regular|usual) )?price\b")


def _directed_payment(sentence, terms, goods):
    words = inventory._said(sentence).removesuffix(".").removesuffix("!")
    if "@" in words:
        return False
    prices = list(PRICE.finditer(words))
    if len(prices) != 1:
        return False
    price = prices[0]
    if price[1] in {"usual", "regular", "standard"}:
        listed = goods.get((terms.seller, terms.kind, terms.key))
        if terms.kind != "ware" or not listed or listed[1].price != terms.unit_price:
            return False
    words = words[:price.start()] + "@amount" + words[price.end():]
    for phrase, role in (("my purse", "@purse"), ("my coins", "@purse"), ("my pocket", "@purse"),
                         ("you", "@seller"), ("me", "@buyer")):
        words = purchase_terms.mark(words, phrase, role)
    payer = re.match(r"^(?:i will|i'll|i) ", words)
    verb, _, objects = (words[payer.end():] if payer else words).partition(" ")
    args = purchase_terms.arguments(objects)
    if payer:
        return verb in {"pay", "give", "hand"} and args in (
            [("", "@seller"), ("", "@amount")], [("", "@amount"), ("to", "@seller")])
    if verb in {"charge", "bill", "debit"} and args == [("", "@buyer"), ("", "@amount")]:
        return True
    return verb in {"take", "deduct", "debit"} and args in (
        [("", "@amount"), ("from", "@purse")], [("", "@amount"), ("out of", "@purse")])


def proof(ws, source, rows, goods, speaker, terms):
    if not speaker or terms.actor != ws.acting or speaker != terms.seller or not typed_trade.live_quote(terms, rows):
        return None
    clauses = addressing.parts(source)
    if len(clauses) != 2 or any(p.quoted for p in clauses):
        return None
    # (c182) Both complete sentences must describe the same checkout. Keep their literal source in the receipt.
    order, tender = clauses
    normalized = source.replace(addressing.APOS, "'")
    before, matched, after = normalized.rpartition(tender.text)
    if not matched or after.strip() or before.strip() != order.text:
        return None
    sale = typed_trade.read_trade(order.text, rows, speaker=speaker)
    if sale.kind != "buy" or sale.quote != terms or not _directed_payment(tender.text, terms, goods):
        return None
    return dict(basis="posted_price_tender", order=source[:len(before)].strip(),
                tender=source[len(before):len(before) + len(matched)], payer=terms.actor, payee=terms.seller,
                total=terms.total)
