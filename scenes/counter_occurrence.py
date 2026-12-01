"""One counter instruction may be read as both a deed and the words used to give it."""
import re
from dataclasses import replace

from engine import addressing, convo, inventory, typed_trade
from llm.contracts import ActionIntent
from scenes import checkout_tender, purchase_declaration, purchase_terms, typed_market


def prepare(ws, step, plan, original):
    occurrence = getattr(step, "_counter_occurrence", None)
    if occurrence is None:
        return purchase_declaration.prepare(ws, step, plan, original)
    ws.flush_prepared_records()
    return replace(occurrence, revision=ws.store.revision())


def prior_selection(ws, source, rows, speaker):
    # (c182) A buyer may identify a previously discussed lot and accept its price. Both sentences belong to that exchange.
    origin = (ws.acting, ws.player_of(ws.acting).location, speaker)
    if getattr(ws, "_conversation_origin", None) != origin or len(ws.convo) < 2 or ws.convo[-1][0] != ws.partner.name:
        return None
    parts = addressing.parts(source)
    if len(parts) != 2 or any(p.quoted or p.text.endswith("?") for p in parts):
        return None
    words = inventory._said(parts[0].text).rstrip(".!")
    picked = re.fullmatch(r"((?:this|that)(?:'s| is)|(?:these|those) are) (.+?)(?: (?:that )?i (?:want(?:ed)?|mean|meant))?", words)
    payment = inventory._said(parts[1].text).rstrip(".!")
    price = checkout_tender.PRICE.search(payment)
    if not picked or not price or not re.fullmatch(r"(?:let(?:'s| us) (?:settle|trade)|i(?:'ll| will)? (?:pay|accept)|i agree)(?: (?:at|to))? @price",
                                                    payment[:price.start()] + "@price" + payment[price.end():]):
        return None
    previous, _ = purchase_declaration.listed_lot(ws.convo[-2][1], rows, speaker)
    row = typed_trade.available_listing(previous, rows)
    if (row and (picked[1] in {"these are", "those are"}) == (previous.count > 1)
            and purchase_terms.names_reference(picked[2], row.names, previous.count)):
        return previous, price.group() == "your price"
    return None


def separate_question(ws, source, rows, speaker):
    parts = addressing.parts(source)
    if len(parts) != 2 or any(p.quoted for p in parts):
        return None
    order, question = (p.text for p in parts)
    if not convo.is_question(question) or typed_trade._CONDITION.search(" " + question.casefold()):
        return None
    read = purchase_declaration.counter_read(order, rows, speaker)
    if read.kind != "buy" or not typed_trade.live_quote(read.quote, rows):
        return None
    steps = [ActionIntent(kind="buy", target=speaker, ware=read.quote.key, count=read.quote.count),
             ActionIntent(kind="talk", target=speaker, speech=question)]
    if (typed_market.scope_independent_deeds(ws, source, steps) and
            [s._source_clause for s in steps] == [order, question]):
        return steps
    return None


def coalesce(ws, source, plan):
    if len(plan) != 2 or {s.kind for s in plan} != {"talk", "buy"} or not ws.partner or ws.partner not in ws.present or ws.partner.gone:
        return None
    speaker = ws.partner.id
    talk = next(s for s in plan if s.kind == "talk")
    if (inventory._said(talk.speech) != inventory._said(source) or
            any(s.force or s.mark or s.checks or s.ability or s.seek or
                any(ref and ref != speaker for ref in (s.target, s.destination)) for s in plan)):
        return None
    rows, goods = typed_market.catalog(ws, ws.acting, refresh=False)
    stock = [r for r in rows if r.seller == speaker and typed_market.physical(r, goods)]
    quote, lot = purchase_declaration.listed_lot(source, stock, speaker)
    read = purchase_declaration.counter_read(source, stock, speaker)
    personal_price = False
    if read.kind == "buy" and read.quote == quote:
        mode, basis = "buy", "complete_listing_selection"
    elif quote and purchase_declaration.preference_words(source, lot):
        mode, basis = "disputed", "addressed_preference"
    elif selection := prior_selection(ws, source, stock, speaker):
        quote, personal_price = selection
        mode, basis = "disputed", "prior_discussed_selection"
    else:
        return separate_question(ws, source, stock, speaker)
    if not typed_trade.live_quote(quote, stock):
        return None
    # (c182) The echoed words are the whole order. Its receipt owns the public answer for this occurrence.
    step = ActionIntent(kind="buy", target=speaker, ware=quote.key, count=quote.count)
    ref = ""
    if personal_price:
        eligible = [(entry, q) for entry, q in typed_market.binding_offers(ws, ws.acting, rows)
                    if (q.seller, q.kind, q.key, q.count) == (speaker, quote.kind, quote.key, quote.count)
                    and entry.data["terms"].get("offered") is None]
        if len(eligible) == 1:
            entry, quote = eligible[0]
            mode, ref = "saved_payment", entry.ref
    evidence = dict(basis=basis, source=source, unqualified_selection=mode == "disputed")
    step._counter_occurrence = purchase_declaration.Prepared(ws.acting, source, source, ws.store.revision(),
                                                            mode, quote, evidence, offer_ref=ref)
    return [step]
