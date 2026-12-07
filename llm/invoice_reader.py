"""Propose an actual seller's exchange and independently challenge what this buyer authorized."""
import json
import re
from typing import Literal

from pydantic import BaseModel, PrivateAttr

from llm import choice_reader, outcome_reader
from llm.gateway import generate


class CounterPurpose(BaseModel):
    purpose: Literal["take_goods", "information", "service", "offer", "other"]


class CheckoutObjection(BaseModel):
    objection: Literal["none", "different_exchange", "wrong_person", "new_terms", "unresolved",
                       "other_deed", "no_present_order"]


class InvoiceReading(outcome_reader.OutcomeReading):
    _invoice: dict = PrivateAttr(default_factory=dict)


def accepted_total(source, lot_words):
    from scenes import trade_narration
    words = " ".join(source.casefold().split()).removesuffix(".").removesuffix("!")
    terms = re.fullmatch(r"i (?:accept|agree to) (?:your|the|that) (?:(?:personal|agreed|standing|quoted) )?"
                         r"(?:offer|price|quote|terms) of (.+?) for (.+)", words)
    if not terms or terms[2] != " ".join(lot_words.casefold().split()):
        return None
    return trade_narration.quoted_amount(terms[1])


def read(source, frame, *, challenge=True):
    view, refs, lot, quoted, target, listener, seller, goods = choice_reader.counter(source, frame)
    terms = dict(seller=seller, goods=goods, quantity=lot.count, unit_copper=lot.unit_price, total_copper=lot.total)
    amount = accepted_total(source, quoted)
    offers = [o for o in frame.get("offers", ()) if
              (o["seller"], o["kind"], o["item"], o["count"], o["total_copper"]) ==
              (lot.seller, lot.kind, lot.key, lot.count, amount)]
    selected_offer = offers[0] if len(offers) == 1 else None
    if selected_offer:
        terms.update(unit_copper=selected_offer["unit_copper"], total_copper=amount)
    request = dict(declaration=source, terms=terms)
    if conversation := view.get("conversation"):
        request["conversation"] = conversation
    purpose = generate("interpret_action",
        "You are listening to a customer at a shop counter. Read their entire latest turn. What do they want this "
        "seller to do now? take_goods means hand the stated quantity to the customer in exchange for its current "
        "price. information means answer a question. service means do work involving something. offer means consider "
        "different terms. other includes a report, an unresolved condition, another actor or several distinct acts. "
        "A customer can accept the seller's present price in their own words. A shelf price alone supplies no consent.",
        json.dumps(request, ensure_ascii=False), CounterPurpose, temperature=0, retries=0, max_tokens=55)
    if purpose.purpose == "other":
        raise outcome_reader.UnboundReading("no single current counter instruction", purpose)
    evidence = {}
    if purpose.purpose == "take_goods" and challenge:
        # (c186) The second reading sees the proposed real transaction but never the first reader's answer.
        objection = generate("interpret_action",
            "The proposed exchange would debit the customer the listed TOTAL right now. The customer would receive "
            "exactly this quantity of the seller's goods, and nothing else would happen. Check the entire latest "
            "turn for an objection to that proposal. different_exchange covers work on goods or a fee for a service; "
            "wrong_person covers orders for someone else to act or pay; new_terms covers a counteroffer; unresolved "
            "covers an unmet or unknown condition; other_deed covers an omitted act or question; no_present_order "
            "covers mention, permission, refusals, history and later intentions. Return none only if this customer "
            "presently orders the whole exchange on these actual terms and it answers the whole declaration.",
            json.dumps(request, ensure_ascii=False), CheckoutObjection, temperature=0, retries=0, max_tokens=65)
        if objection.objection != "none":
            raise outcome_reader.UnboundReading("the proposed exchange was challenged", objection)
    if purpose.purpose == "take_goods":
        evidence = dict(terms=terms, named=quoted, readings=2 if challenge else 1)
        if amount is not None:
            evidence["personal_offer"] = selected_offer["id"] if selected_offer else ""
    effect = {"take_goods":"acquire", "service":"service", "information":"address", "offer":"bid"}[purpose.purpose]
    deed = outcome_reader.OutcomeDeed(words=source, effect=effect, who="self", timing="now",
        target=target if effect in {"acquire", "bid"} else listener, listener=listener,
        amount=lot.count, condition="", price_words="")
    result = InvoiceReading(deeds=[deed])
    result._invoice = evidence
    return result, refs
