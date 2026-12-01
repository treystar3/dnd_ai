"""Bind a customer's reply to the physical lot whose price they just saw."""
from dataclasses import dataclass
import re

from engine import inventory, typed_trade
from scenes import purchase_terms, trade_narration


@dataclass(frozen=True)
class Selection:
    words: str
    accept_total: bool


_ORDER = re.compile(r"(?:yes[, ]+)?i(?P<commit>['’]ll| will)? (?P<verb>buy|purchase|order|take) (?P<lot>.+)", re.I)
_REVISION = re.compile(r"(?:(?:yes[, ]+but|actually)[, ]+)?(?P<lot>(?:only|just) .+|.+ instead)", re.I)
_PRICE = re.compile(
    r"\b(?:at|for) (?:that|this|the same|the quoted|your quoted|your stated) "
    r"(?P<unit>unit )?(?P<term>price|total|rate)(?: (?P<each>each|apiece|per (?P<noun>.+)))?$", re.I)
_QUANTITY = re.compile(rf"(?:(?P<all>all) |(?:only|just) )?(?P<number>{purchase_terms.NUMBERS}|[0-9]+)"
                       r"(?: (?P<noun>.+))?$", re.I)


def _names_lot(words, count, previous, names):
    words = inventory._said(words).removesuffix(" instead")
    match = _QUANTITY.fullmatch(words)
    if not match:
        return count == previous and purchase_terms.names_reference(words, names, count)
    number = trade_narration.quoted_amount(match["number"] + " copper")
    if number != count or (match["all"] and count != previous):
        return False
    noun = match["noun"]
    if not noun:
        return True
    if noun.startswith("of "):
        return count <= previous and purchase_terms.names_reference(noun[3:], names, previous)
    return purchase_terms.names_reference("the " + noun, names, count)


def selection(source, count, row, disclosed):
    """Return the verbatim selection and whether the buyer accepted the previous whole-lot total."""
    if not row or not disclosed or (row.seller, row.kind, row.key) != (
            disclosed.get("seller"), disclosed.get("kind"), disclosed.get("item")):
        return None
    previous = disclosed.get("count")
    for size in (previous, count):
        quote = typed_trade.Quote(row.actor, row.place, row.seller, row.kind, row.key, size, row.unit_price)
        if not typed_trade.live_quote(quote, [row]):
            return None
    if type(disclosed.get("total_copper")) is not int or disclosed["total_copper"] != previous * row.unit_price:
        return None
    text = source.strip().rstrip(".!").strip()
    prefix, comma, rest = text.partition(",")
    price = _PRICE.fullmatch(prefix) if comma else None
    if price:
        text = rest.strip()
    order = _ORDER.fullmatch(text)
    match = order or _REVISION.fullmatch(text)
    if not match:
        return None
    words = match["lot"]
    tail = _PRICE.search(words)
    if tail:
        if price:
            return None
        price = tail
        words = words[:tail.start()].rstrip()
    if price:
        unit = price["noun"]
        if unit and inventory._said(unit) not in {"item", "unit"} and not purchase_terms.names_reference(
                "the " + unit, row.names, 1):
            return None
    if not _names_lot(words, count, previous, row.names):
        return None
    # (c197) The displayed sum covered that whole lot. A new quantity or a per-unit reading needs fresh terms.
    per_unit = price and (price["unit"] or price["each"] or price["term"].casefold() == "rate")
    buying = order and (order["verb"].casefold() != "take" or order["commit"] or price)
    accepts = bool(buying and count == previous and not per_unit)
    return Selection(words, accepts)
