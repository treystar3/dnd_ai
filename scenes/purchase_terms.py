"""Reconcile who gives the shop goods and who gives the coin, from complete source spans."""
from dataclasses import dataclass
import re

from engine import inventory, money, typed_trade
from scenes import trade_narration


NUMBERS = "|".join(re.escape(trade_narration._spoken(n)).replace(r"\ ", r"[ -]") for n in reversed(range(1, 100)))
UNITS = "|".join(re.escape(coin) for coin, _, _ in money.VALUES)
COINS = re.compile(rf"\b(?:{NUMBERS}|[0-9]+|a|an) (?:{UNITS})\b", re.I)
COSTS = re.compile(rf"{COINS.pattern}(?:(?:, | and ){COINS.pattern})*", re.I)
OBJECT = re.compile(r"(?:(out of|from|to|for|at|with|into|off) )?(@lot|@work|@amount|@unit|@buyer|@seller|@purse|@each)(?: |$)")
BUYER_ORDER = {"buy", "purchase", "order", "take"}
PAYS = {"pay", "spend", "hand", "give"}
BILLS = {"charge", "bill", "debit", "deduct"}
PRICE_ONSET = r"(?:only if|if|provided(?: that)?|as long as)"


@dataclass(frozen=True)
class PriceRequirement:
    relation: str
    copper: int
    source: str
    basis: str

    def permits(self, terms):
        priced = terms.unit_price if self.basis == "unit" else terms.total
        return priced <= self.copper if self.relation == "maximum" else priced == self.copper


def price_requirement(source, relation, amount_words, lot, count):
    """Read the economic predicate separately from whether today's catalog satisfies it."""
    amount = trade_narration.quoted_amount(amount_words)
    if relation not in {"maximum", "exact"} or amount is None or not amount_words or source.count(amount_words) != 1:
        return None
    value = re.escape(amount_words.casefold())
    text = source.strip(" ,.!").casefold()
    if relation == "exact":
        checkout = re.fullmatch(rf"(at|for) {value}( in all)?", text)
        if checkout:
            if checkout[1] == "at" and count != 1 and not checkout[2]:
                return None
            return PriceRequirement(relation, amount, source, "total")
    value_subject = rf"(?:the price|it|they|{re.escape(lot.casefold())})"
    total_subject = rf"(?:(?:the|their|its) (?:total|total price)|{value_subject})"
    if count == 2:
        total_subject = rf"(?:the pair|{total_subject})"
    onset = rf"(?:{PRICE_ONSET} )?"
    copula = r"(?:is|are|costs?|comes? to)"
    comparison = (rf"(?:(?:at most|no more than|up to) {value}|{value} (?:or less|or fewer|maximum))"
                  if relation == "maximum" else rf"(?:exactly )?{value}")
    if re.fullmatch(rf"{onset}(?:{total_subject} {copula} )?{comparison}(?: in (?:all|total))?", text):
        return PriceRequirement(relation, amount, source, "total")
    unit_subject = r"(?:each(?: one)?|the unit price|the price per (?:item|unit))"
    if (re.fullmatch(rf"{onset}{unit_subject} {copula} {comparison}", text)
            or re.fullmatch(rf"{onset}(?:{value_subject} {copula} )?{comparison} (?:each|apiece|per (?:item|unit))", text)):
        return PriceRequirement(relation, amount, source, "unit")
    return None


def mark(source, span, role):
    return re.sub(rf"(?<!\w){re.escape(span)}(?!\w)", role, source) if span else source


def arguments(words):
    result = []
    while words:
        match = OBJECT.match(words)
        if not match:
            return None
        result.append((match[1] or "", match[2]))
        words = words[match.end():]
    return result


def names_reference(words, listing_names, count):
    """Does this whole definite description fit the number and a noun of this grounded listing?"""
    words = inventory._said(words)
    if words in {"it", "this", "that"}:
        return count == 1
    if words in {"them", "these", "those", "both"}:
        return count == 2 if words == "both" else count > 1
    determiner, _, noun = words.partition(" ")
    if determiner not in {"the", "this", "that", "these", "those"} or not noun:
        return False
    if determiner != "the" and (determiner in {"this", "that"}) != (count == 1):
        return False
    for label in listing_names:
        name = inventory._said(label)
        if not name:
            continue
        head = name.partition(" of ")[0].partition(" for ")[0]
        for description in (name, head, head.split()[-1]):
            if noun == (description if count == 1 else typed_trade._plural(description)):
                return True
    return False


@dataclass(frozen=True)
class PaymentPurpose:
    kind: str
    words: str
    object_words: str
    start: int
    end: int

    def evidence(self, occurrence):
        return dict(kind=self.kind, words=self.words, object_words=self.object_words, occurrence=occurrence)


def bind_purpose(source, words, object_words, outcome, lot, names, count, *, selected):
    """Anchor a single literal occurrence. Only the checked noun may stand for a transfer."""
    body = words[4:] if words.casefold().startswith("for ") else words
    reference = object_words or body
    if not body or not reference or reference not in body:
        return None
    refs = list(re.finditer(rf"(?<![\w’']){re.escape(reference)}(?![\w’'])", source))
    purposes = list(re.finditer(rf"(?<![\w’']){re.escape(body)}(?![\w’'])", source))
    if len(refs) != 1 or len(purposes) != 1:
        return None
    obj, phrase = refs[0], purposes[0]
    if not (phrase.start() <= obj.start() and obj.end() <= phrase.end()):
        return None
    if inventory._said(reference) != inventory._said(lot) and not (selected and names_reference(reference, names, count)):
        return None
    if obj.span() == phrase.span():
        if outcome not in (None, "ownership"):
            return None
        return PaymentPurpose("ownership", words, reference, *obj.span())
    # (c182) A named activity involving a lot can explain a fee, but cannot deliver the lot.
    if outcome in {"service", "bundle", "unknown"} and phrase.end() == obj.end():
        activity = source[phrase.start():obj.start()].strip()
        if re.fullmatch(r"(?:[\w'-]+ing(?: (?:of|on))?|(?:a |an |the )?[\w'-]+ (?:of|on))", activity, re.I):
            kind = "service" if outcome == "service" else "ambiguous"
            return PaymentPurpose(kind, words, reference, *phrase.span())
    return None


def roles(source, lot, terms, seller_names, *, addressed, purpose=None, shelf_words=""):
    """Identify the direction and consideration from every argument of each clause."""
    text = inventory._said(source)
    if "@" in text or inventory.negated(text):
        return None
    if purpose is None:
        text = mark(text, inventory._said(lot), "@lot")
    else:
        token = "@lot" if purpose.kind == "ownership" else "@work"
        text = inventory._said(source[:purpose.start] + token + source[purpose.end:])
    if shelf_words:
        text = mark(text, inventory._said(shelf_words), "@amount")
    stated = []
    def amount(match):
        value = trade_narration.quoted_amount(match[0])
        stated.append(dict(source=match[0], copper=value))
        if value is not None and purpose and purpose.kind != "ownership":
            return "@amount"
        if value == terms.total:
            return "@amount"
        return "@unit" if value == terms.unit_price else "@conflict"
    text = COSTS.sub(amount, text)
    for name in sorted(seller_names, key=len, reverse=True):
        text = mark(text, inventory._said(name), "@seller")
    if addressed:
        text = mark(text, "you", "@seller")
    for phrase, role in (("my purse", "@purse"), ("my pocket", "@purse"), ("my coins", "@purse"),
                         ("me", "@buyer"), ("myself", "@buyer"),
                         ("apiece", "@each"), ("each", "@each")):
        text = mark(text, phrase, role)
    text = re.sub(r"\b(?:in (?:all|total)|altogether|right now|now|please)\b", "", text)
    clauses = [c.strip(" ,") for c in re.split(r"[.!;]|\band\b", text) if c.strip(" ,")]
    acts = []
    for clause in clauses:
        words = " ".join(clause.replace(",", " ").split())
        nominal = arguments(words)
        if addressed and nominal in ([("", "@lot")], [("", "@lot"), ("for", "@buyer")]):
            acts.append("selection")
            continue
        head = re.match(r"(?:(?:for|at|with) (@amount|@unit) )?", words)
        prefix = head[1]
        words = words[head.end():].strip()
        if words.startswith("@seller "):
            words = words.removeprefix("@seller ").removeprefix("can ").removeprefix("may ")
        buyer = re.match(r"^(?:i will|i'll|i|let @buyer) ", words)
        if buyer:
            words = words[buyer.end():]
        action, _, rest = words.partition(" ")
        args = arguments(rest)
        if args is None:
            return None
        if prefix:
            args.insert(0, ("for", prefix))
        if not args:
            return None
        if any((o == "@lot" and p not in {"", "for"} or o == "@seller" and p not in {"from", "to", ""} or
                o == "@buyer" and p not in {"", "for", "to", "from"} or o == "@purse" and p not in {"", "from", "out of", "off"} or
                o in {"@unit", "@amount"} and p not in {"", "at", "for", "with"})
               for p, o in args):
            return None
        objects = {o for _, o in args}
        if len(objects) != len(args) or {"@amount", "@unit"} <= objects:
            return None
        if "@work" in objects and ("for", "@work") not in args:
            return None
        names_lot = "@lot" in objects
        has_money = "@amount" in objects or {"@unit", "@each"} <= objects
        if "@unit" in objects and not has_money:
            return None
        if "@each" in objects and "@unit" not in objects and terms.count > 1:
            return None
        if buyer and action in BUYER_ORDER and ("", "@lot") in args:
            if any(o == "@seller" and p != "from" or o == "@buyer" and p not in {"for", "to"} or
                   o == "@purse" or o in {"@amount", "@unit"} and not p
                   for p, o in args):
                return None
            act = "purchase"
        elif (action == "sell" and not buyer and ("", "@lot") in args and
              not objects & {"@seller", "@purse"} and any(o == "@buyer" and p in {"", "to"} for p, o in args)):
            act = "purchase"
        elif not buyer and action in {"give", "hand"} and ("", "@lot") in args and not has_money and any(
                o == "@buyer" and p in {"", "to"} for p, o in args):
            act = "selection"
        elif buyer and action in PAYS and has_money:
            if "@seller" not in objects and not (addressed and (("for", "@lot") in args or ("for", "@work") in args)) or any(
                    o == "@seller" and p not in {"", "to"} or o == "@buyer" for p, o in args):
                return None
            act = "purchase" if ("for", "@lot") in args else "payment"
        elif not buyer and action in BILLS | {"take"} and has_money and {"@buyer", "@purse"} & objects:
            if any(o == "@seller" or o == "@buyer" and p in {"to", "for"} for p, o in args):
                return None
            act = "purchase" if ("for", "@lot") in args else "payment"
        else:
            return None
        if act == "payment" and names_lot:
            return None
        if "@work" in objects:
            if act != "payment":
                return None
            act = "fee"
        acts.append(act)
    return acts, stated


def reconcile(source, lot, terms, seller_names, *, addressed, shelf_words=""):
    details = roles(source, lot, terms, seller_names, addressed=addressed, shelf_words=shelf_words)
    if not details:
        return None
    acts, stated = details
    if acts == ["purchase"] or acts == ["selection", "payment"]:
        return {"basis": "declaration_roles", "stated_amounts": stated, "lot": lot}
    if acts == ["selection"]:
        return {"basis": "unresolved", "lot": lot, "unqualified_selection": True}
    return None


def committed_roles(words, lot, quote, row, *, shelf_words=""):
    # (c186) Permission for a seller to act does not instruct a checkout, even if the exchange roles match.
    clause = inventory._said(words)
    if shelf_words:
        price = re.escape(inventory._said(shelf_words))
        clause = re.sub(rf"^(?:at|for) {price},?\s+", "", clause)
    subject = clause.partition(" ")[0]
    if row and subject in BILLS | {"i", "i'll", "sell", "take"}:
        return reconcile(words, lot, quote, row.seller_names, addressed=True, shelf_words=shelf_words)
    return None
