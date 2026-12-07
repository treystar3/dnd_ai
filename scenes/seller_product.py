"""A public product description can survive the rejection of a seller's commercial assertions (c188)."""
import re

from engine import addressing, hygiene, inventory, objects, typed_trade
from scenes import purchase_terms


def catalog_descriptions(wares):
    """(c188) A speaker can cite the public description of merchandise actually on their counter."""
    return [f"Catalog description of {ware.name}: {good.description}"
            for ware in wares if ware.kind == "item" and (good := inventory.GOODS.get(ware.item)) and good.description]


def description(source, heard, requested, rows, goods):
    normalized = lambda words: " ".join(words.casefold().replace("’", "'").split())
    if not heard or normalized(heard) not in normalized(source):
        return ""
    if requested is None or requested.kind != "ware":
        return ""
    row = typed_trade.available_listing(requested, rows)
    if not row:
        return ""
    _, ware = goods[row.seller, row.kind, row.key]
    good = inventory.GOODS.get(ware.item) if ware.kind == "item" else None
    if not good or not good.description:
        return ""

    names = {label for name in row.names for label in (name, typed_trade._plural(name)) if label}
    named = "|".join(re.escape(name) for name in sorted(names, key=len, reverse=True))
    subject = rf"(?:it|they|these|those|this|that|(?:the |your |these |those |this |that )?(?:{named}))"
    makeup = rf"what (?:is|are) {subject} (?:made|[\w']+(?:ed|en)) (?:of|from)|(?:what|which) materials? (?:are|go) (?:in|into) {subject}"
    contents = rf"what (?:is|goes) (?:in|into|inside) {subject}|what (?:does|do) {subject} contain|(?:what|which) ingredients? (?:are|go) (?:in|into) {subject}"
    public = hygiene.undash(good.description, count=False)
    vessel_names = {*objects.O["name_vessels"], *objects.O["tags"]["container"]}
    packaging = bool(set(re.findall(r"[a-z]+", public.casefold())) & vessel_names)
    modifier = re.search(rf"\b([a-z-]+) {re.escape(good.name.casefold())}\b", public.casefold())
    qualified_goods = modifier and modifier[1] not in {"of", "a", "an", "the", "with", "for", "in"}
    price_topic = rf"\b(?:price|cost|quote) (?:of|for) (?:your |the )?(?:{named}) (?:on|in|at) (?:your |the |this )?[\w'-]+[.!?;]?$"
    parts = addressing.parts(normalized(heard).replace("what's", "what is").replace("what're", "what are"))
    for index, (sentence, quoted) in enumerate(parts):
        if quoted or not sentence.endswith("?"):
            continue
        ask = sentence[:-1].strip()
        # (c188) A demonstrative inherits the preceding product, including the item of a specifically posted price.
        if not re.search(rf"\b(?:{named})\b", ask) and not (
                index and not parts[index - 1].quoted and re.search(rf"\b(?:{named})[.!?;]?$|{price_topic}", parts[index - 1].text)):
            continue
        if re.fullmatch(rf"what (?:does|do) {subject} look like", ask):
            return public
        if qualified_goods and re.fullmatch(makeup, ask):
            return public
        if (good.feeds or qualified_goods) and re.fullmatch(contents, ask):
            return public
        if packaging and re.fullmatch(r"(?:can|could|would) you describe (?:its|their) (?:container|packaging)", ask):
            return public
        measure = re.fullmatch(rf"how (long|heavy) (?:is|are) {subject}", ask)
        if measure:
            unit = r"(?:feet|foot|inches|yards)" if measure[1] == "long" else r"(?:pounds?|ounces?)"
            if re.search(rf"\b(?:{purchase_terms.NUMBERS}|\d+)\s+{unit}\b", public, re.I):
                return public
    return ""
