"""Read typed buying terms against the current catalog before a purchase can move coin."""
from dataclasses import dataclass
import re

from engine import figures, inventory, money, quests


@dataclass(frozen=True, slots=True)
class Listing:
    actor: str
    place: str
    seller: str
    kind: str
    key: str
    unit_price: int
    available: int | None
    names: tuple[str, ...]
    seller_names: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Quote:
    actor: str
    place: str
    seller: str
    kind: str
    key: str
    count: int
    unit_price: int

    @property
    def total(self) -> int:
        return self.count * self.unit_price


@dataclass(frozen=True, slots=True)
class Proposal:
    actor: str
    place: str
    seller: str
    kind: str
    key: str
    count: int
    offered_total: int


@dataclass(frozen=True, slots=True)
class TradeRead:
    kind: str = ""
    quote: Quote | None = None
    proposal: Proposal | None = None
    needs_terms: bool = False


@dataclass(frozen=True, slots=True)
class MerchantGift:
    recipient: str
    uid: str = ""
    count: int = 0
    coins: int = 0
    refusal: str = ""


_BUY = re.compile(r"(?:(?:i |i will |i'll |i would like to |i'd like to )?(?P<purchase>buy|purchase)|(?:i'll|i will) take|(?:i )?order) (?P<item>.+)")
_GIVE = re.compile(r"(?:(?:i|i'll|i will) )?(give|hand|tip) (.+)")
_ASK = re.compile(r"(?:how much (?:for|is|are)|what(?: is|'s) the price of) (.+)")
_COST = re.compile(r"what (?:do|does) (.+) cost")
_OFFER = re.compile(r"(?:(?:i offer|i will pay|i'll pay|would you take) )?(.+?) for (.+)")
_ASSENT = re.compile(r"(?:yes|deal|i accept|i(?:'ll| will) take it|"
                     r"i (?:accept|agree to) (?:the|your|that) (?:offer|price|quote|terms))")
_CONDITION = re.compile(r",?\s+(?:only (?:if|when)|if|when|after|unless|as long as|provided(?: that)?|"
                        r"on (?:the )?(?:condition|understanding) that)\s+")
_ALSO = re.compile(r",?\s+(?:and then|then|and)\s+(?:i\s+)?(eat it|drink it|look (?:around|about)(?: the room)?)$")
_NEXT = re.compile(r"(?:,?\s+(?:and then|then)|[.;]\s*(?:then)?)\s+(?:i\s+)?(ask .+|leave (?:the |this ).+)$")
_ANOTHER_SPEECH = re.compile(r"(?:[.!?;]\s*|,?\s+(?:and then|then|and)\s+)(?:i |we )?(?:ask|tell|say|speak)\b")
_GRATITUDE = re.compile(r" (?:as thanks|in gratitude|in thanks) for "
                        r"(?:your (?:help|kindness)|[a-z]+ing (?:my|our|the|your|her|his|their) [a-z]+)"
                        r"(?: yesterday| earlier)?$")


def _words(text: str) -> str:
    return " ".join(text.casefold().replace("’", "'").split())


def item_names(key: str, name: str) -> tuple[str, ...]:
    """The whole catalog label and its plain key, without an opening article."""
    labels = (key.replace("_", " "), name)
    return tuple(dict.fromkeys(re.sub(r"^(?:a|an|the) ", "", _words(label)) for label in labels if label.strip()))


def _number(word: str) -> int | None:
    if not re.fullmatch(r"[1-9][0-9]*", word):
        return figures.WORD_NUM.get(word)
    try:
        return int(word)
    except ValueError:
        return None


def coin_amount(words: str) -> int | None:
    count, _, coin = words.partition(" ")
    n = 1 if count in {"a", "an"} else _number(count)
    if n and any(coin == denomination for denomination, _, _ in money.VALUES):
        return money.to_smallest(**{coin: n})
    return None


def _plural(name: str) -> str:
    head, rest = re.fullmatch(r"(.+?)( (?:of|for) .+)?", name).groups()
    return quests.plural(head) + (rest or "")


def _quantity(wanted: str, bare: bool, articles: tuple[str, ...]):
    first, _, rest = wanted.partition(" ")
    number = _number(first)
    if bare and number is None:
        return None
    count = number if number is not None else 1
    if not 1 <= count <= inventory.RULES["most_at_once"]:
        return None
    noun = rest if number is not None or first in articles else wanted
    return count, noun


def _names_lot(noun, names, count):
    names = tuple(_words(label) for label in names if label.strip())
    return noun in names or (count > 1 and any(noun == _plural(label) for label in names))


def names_offered_lot(words: str, quote: Quote, listings, title: str) -> bool:
    quantity = _quantity(words, False, ("a", "an", "the"))
    if not quantity or quantity[0] != quote.count:
        return False
    if quantity == _quantity(_words(title), False, ("a", "an", "the")):
        return True
    return any(
        (row.seller, row.kind, row.key) == (quote.seller, quote.kind, quote.key)
        and _names_lot(quantity[1], row.names, quote.count) for row in listings)


def _order(words: str, listings, bare: bool, speaker: str = ""):
    wanted, addressed, seller = words.partition(" from ")
    lot = _quantity(wanted, bare, ("a", "an", "the"))
    if lot is None:
        return None
    count, noun = lot
    matches = []
    for row in listings:
        if addressed and seller not in tuple(_words(label) for label in row.seller_names):
            continue
        if not addressed and speaker and row.seller != speaker:
            continue
        if _names_lot(noun, row.names, count):
            matches.append(row)
    if len(matches) != 1:
        return None
    row = matches[0]
    if row.unit_price < 0 or (row.available is not None and row.available < count):
        return None
    return row, count


def read_gift(text: str, recipients, held, *, world=None) -> MerchantGift | None:
    """Bind the whole gift to one addressed recipient and one actual lot or explicit cash gift."""
    words = _words(text)
    match = _GIVE.fullmatch(words.removesuffix(".").removesuffix("!"))
    if match is None:
        return None
    verb, body = match.groups()
    body = _GRATITUDE.sub("", body)
    addressed = set()
    for person, aliases in recipients.items():
        for alias in aliases:
            name = _words(alias)
            if body.startswith(name + " "):
                addressed.add((person, body.removeprefix(name + " ")))
            elif body.endswith(" to " + name):
                addressed.add((person, body.removesuffix(" to " + name)))
    if len(addressed) != 1:
        return None
    recipient, what = addressed.pop()
    tip = verb == "tip"
    for purpose in (" as a tip", " as a gift"):
        if what.endswith(purpose):
            what = what.removesuffix(purpose)
            tip = True
            break
    amount = coin_amount(what)
    if amount is not None:
        return MerchantGift(recipient, coins=amount) if tip else None
    lot = _quantity(what, False, ("a", "an", "my", "the"))
    if verb == "tip" or lot is None:
        return None
    count, noun = lot
    matches = [it for it in held if _names_lot(noun, inventory.lot_names(it, world, plurals=count > 1), count)]
    choice = inventory.select_lot(matches, noun, clause=noun, world=world, unambiguous=True)
    if choice.refusal:
        return MerchantGift(recipient, refusal=choice.refusal)
    if choice.item is not None and inventory.stacked_count(held, choice.item) >= count:
        return MerchantGift(recipient, uid=choice.item.uid, count=count)
    return None


def offered_amount(words: str) -> int | None:
    number, _, coin = words.rpartition(" ")
    parts = number.replace("-", " ").split()
    if len(parts) == 2:
        tens, units = (figures.WORD_NUM.get(part, 0) for part in parts)
        if 20 <= tens <= 90 and tens % 10 == 0 and 1 <= units <= 9:
            return coin_amount(f"{tens + units} {coin}")
    return coin_amount(words)


def _form(text: str) -> tuple[str, str, int | None, bool, bool] | None:
    words = _words(text)
    question = words.endswith("?")
    if words.endswith((".", "!", "?")):
        words = words[:-1].rstrip()
    if _ASSENT.fullmatch(words) and not question:
        return "accept", "", None, False, False
    ask = _ASK.fullmatch(words) or _COST.fullmatch(words)
    buy = _BUY.fullmatch(words.removesuffix(", please"))
    offer = _OFFER.fullmatch(words)
    amount = None
    if ask:
        kind, item = "ask", ask[1]
    elif offer and (amount := offered_amount(offer[1])) is not None:
        kind, item = "offer", offer[2]
    elif question:
        return None
    elif buy:
        kind, item = "buy", buy["item"].removesuffix(" at the listed price")
        before, _, after = item.rpartition(" for ")
        if (amount := offered_amount(after)) is not None:
            kind, item = "offer", before
    elif words.endswith(", please") and words.startswith(("a ", "an ", "the ")):
        return "buy", words.removesuffix(", please"), None, False, False
    elif _number(words.partition(" ")[0]) is not None:
        kind, item = "buy", words
    else:
        return None
    counted = _number(item.partition(" ")[0]) is not None or item.startswith(("a pair of ", "the pair of "))
    explicit = kind == "offer" or bool(buy and (buy["item"].endswith(" at the listed price") or buy["purchase"] and counted))
    return kind, item, amount, (kind == "buy" and not buy), explicit


def trade_form(text: str) -> bool:
    """Whether this line could need a listing or open quote. Matching the form grants nothing."""
    return _form(text) is not None


def read_trade(text: str, listings, *, speaker: str = "") -> TradeRead:
    """Read the entire original line. Only a listed buy can authorize an immediate settlement."""
    form = _form(text)
    if form is None:
        return TradeRead()
    kind, item, amount, bare, explicit = form
    if kind == "accept":
        return TradeRead(kind)
    resolved = _order(item, listings, bare=bare, speaker=speaker)
    if resolved is None:
        _, _, seller = item.rpartition(" from ")
        named_seller = kind == "buy" and seller and any(
            _words(label) == seller for row in listings for label in row.seller_names)
        return TradeRead(needs_terms=explicit or bool(named_seller))
    row, count = resolved
    if kind == "offer":
        proposal = Proposal(row.actor, row.place, row.seller, row.kind, row.key, count, amount)
        return TradeRead(kind, proposal=proposal)
    return TradeRead(kind, Quote(row.actor, row.place, row.seller, row.kind, row.key, count, row.unit_price))


def purchase_clauses(text: str):
    """(c129) An attached condition can only invite a counter. Only a complete independent tail can authorize its purchase."""
    words = _words(text).removesuffix(".").removesuffix("!")
    separate = _NEXT.search(words)
    if separate:
        first = words[:separate.start()]
        if _BUY.fullmatch(first) and not _CONDITION.search(first):
            return first, "also", separate[1]
    halves = _CONDITION.split(words, maxsplit=1)
    if len(halves) == 2 and halves[1]:
        order = re.sub(r"^i would (buy|purchase)\b", r"i \1", halves[0])
        form = _form(order)
        if form and form[0] in ("buy", "offer"):
            return order, "condition", halves[1]
    tail = _ALSO.search(words)
    if tail and _BUY.fullmatch(words[:tail.start()]):
        return words[:tail.start()], "also", tail[1]
    return text, "", ""


def separate_speech(text: str) -> bool:
    return bool(_ANOTHER_SPEECH.search(_words(text)))


def mentioned_listing(text: str, listings, speaker: str = ""):
    """(c129) A catalog reference can identify what a refusal concerns. It supplies no authority to trade."""
    words = _words(text)
    found = [r for r in listings if (not speaker or r.seller == speaker) and
             any(re.search(rf"(?<!\w){re.escape(_words(name))}(?!\w)", words) for name in r.names)]
    return found[0] if len(found) == 1 else None


def suggested_listing(text: str, listings, model_ware: str, speaker: str = ""):
    """(c129) For an unlisted polite order the reader can nominate a listed alternative, never debit it."""
    words = _words(text).removesuffix(".").removesuffix("!")
    if not re.fullmatch(r"(?:a|an|the) [\w' ]+, please", words):
        return None
    # (c129) Only one exact catalog match at the addressed counter, even when the reading is confident.
    matched = _order(model_ware, listings, bare=False, speaker=speaker)
    if matched is None or matched[1] != 1:
        return None
    row, count = matched
    return Quote(row.actor, row.place, row.seller, row.kind, row.key, count, row.unit_price)


def available_listing(quote: Quote, listings) -> Listing | None:
    """(c182) A posted price may change while the seller still has the identical promised lot."""
    if not isinstance(quote, Quote) or type(quote.count) is not int or not 1 <= quote.count <= inventory.RULES["most_at_once"]:
        return None
    if type(quote.unit_price) is not int or quote.unit_price < 0:
        return None
    matches = [row for row in listings if (row.actor, row.place, row.seller, row.kind, row.key) ==
               (quote.actor, quote.place, quote.seller, quote.kind, quote.key)]
    if len(matches) != 1:
        return None
    row = matches[0]
    return row if row.available is None or row.available >= quote.count else None


def live_quote(quote: Quote, listings) -> bool:
    row = available_listing(quote, listings)
    return row is not None and quote.unit_price == row.unit_price


def accept_trade(text: str, quotes, listings, *, actor: str, place: str, speaker: str = "") -> Quote | None:
    """Only the speaker's sole open quote, or the sole quote here, can be accepted."""
    if read_trade(text, ()).kind != "accept":
        return None
    eligible = [q for q in quotes if isinstance(q, Quote) and q.actor == actor and q.place == place
                and (not speaker or q.seller == speaker)]
    if len(eligible) == 1 and live_quote(eligible[0], listings):
        return eligible[0]
    return None
