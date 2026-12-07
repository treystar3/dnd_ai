"""An advisory choice on a counter's exact proposed exchange, recorded only in the shopper's receipt."""
import json
from typing import Literal

from pydantic import BaseModel

from engine import typed_trade
from llm.gateway import LLMError, generate
from scenes import material_declaration, purchase_terms


class CheckoutChoice(BaseModel):
    choice: Literal["acquire", "price", "work", "debt", "reverse", "other", "unsure"]
    deed: str
    price: Literal["posted", "exact", "maximum", "unknown"] = "posted"
    price_words: str = ""
    amount: str = ""
    prerequisite: str = ""


def second_opinion(ws, source, rows, goods, q, lot):
    from scenes.purchase_declaration import Restriction, price_satisfied
    row = typed_trade.available_listing(q, rows)
    buyer = ws.player_of(q.actor).character
    thing = goods[q.seller, q.kind, q.key][1]
    owned = 0
    for item in [*buyer.inventory, *buyer.equipment.values()]:
        if (q.kind == "stock" and item.uid == q.key or q.kind == "ware" and
                (thing.kind == "item" and item.good == thing.item or
                 thing.kind == "material" and item.base == "raw_material" and item.material == thing.item)):
            owned += item.quantity
    exchange = dict(coin_from=q.actor, goods_to=q.actor, goods_from=q.seller, coin_to=q.seller,
                    place=q.place, kind=q.kind, key=q.key, count=q.count, unit=q.unit_price, total=q.total,
                    balance=buyer.coins, owned_before=owned)
    record = dict(exchange=exchange, can_settle=False)
    try:
        read = generate("audit_compare", "Choose what this shopper wants from the exact counter exchange shown. "
                        "acquire means the buyer becomes owner of this lot in return for paying its total. "
                        "price asks the terms, work pays for a job, debt acknowledges money owed, reverse means the "
                        "seller pays the shopper. Copy the whole deed, the complete price requirement and any other "
                        "prerequisite separately, verbatim, covering the source. Copy a stated coin amount with unit. "
                        "Never infer consent from possession, shelf terms or the ability to pay.",
                        json.dumps(dict(source=source, lot_words=lot, proposed_exchange=exchange), ensure_ascii=False),
                        CheckoutChoice, temperature=0, retries=0, outside=True)
    except LLMError:
        return dict(record, result="no_read")
    record["reading"] = read.model_dump(exclude_defaults=True)
    parts = sorted([p for p in (read.deed, read.price_words, read.prerequisite) if p], key=source.find)
    # (c182) A price condition can be solved against the till. Other contingencies remain unverified.
    if not material_declaration.complete_spans(source, parts) or not read.deed or lot not in read.deed:
        result = "unbound_words"
    elif read.choice != "acquire":
        result = "different_outcome"
    elif read.prerequisite:
        result = "unverified_prerequisite"
    elif not row or row.unit_price != q.unit_price or buyer.coins < q.total:
        result = "unavailable"
    elif purchase_terms.COSTS.search(read.deed):
        result = "unverified_price"
    elif read.price in {"exact", "maximum"}:
        term = Restriction(source=read.price_words, kind=read.price, amount=read.amount)
        result = "needs_consent" if price_satisfied(term, q, lot) else "price_mismatch"
    elif read.price != "posted" or read.price_words or read.amount:
        result = "unverified_price"
    else:
        result = "needs_consent"
    return dict(record, result=result)
