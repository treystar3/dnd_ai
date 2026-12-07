"""Diagnose whether an outcome proposal can earn a persisted price confirmation through existing authority."""
from engine import typed_trade
from scenes import purchase_declaration, purchase_terms


def grounded_order(words, rows, speaker, quote, lot):
    direct = purchase_declaration.counter_read(words, rows, speaker)
    if direct.kind == "buy" and direct.quote == quote:
        return "complete_listing_selection"
    row = typed_trade.available_listing(quote, rows)
    roles = purchase_terms.committed_roles(words, lot, quote, row)
    return roles["basis"] if roles and roles["basis"] == "declaration_roles" else ""


def order_proof(deed, rows, speaker, quote, lot):
    if deed.timing == "now" and not deed.condition:
        return grounded_order(deed.words, rows, speaker, quote, lot)
    if deed.timing != "conditional" or not deed.condition or deed.words.count(deed.condition) != 1:
        return ""
    before, _, after = deed.words.partition(deed.condition)
    sides = [s.strip(" \t\r\n,.!") for s in (before, after)]
    orders = [s for s in sides if s]
    costs = list(purchase_terms.COSTS.finditer(deed.condition))
    if len(orders) != 1 or len(costs) != 1 or not grounded_order(orders[0], rows, speaker, quote, lot):
        return ""
    # (c186) Reuse the game's closed arithmetic predicates. A cited price or a model vote cannot establish one.
    for relation in ("maximum", "exact"):
        price = purchase_declaration.Restriction(source=deed.condition, kind=relation, amount=costs[0].group())
        if purchase_declaration.price_satisfied(price, quote, lot):
            return "satisfied_" + relation
    return ""


def callbacks(ws, declaration):
    """The accepted primary nomination and the ordinary assessment meet only within this submission."""
    selected = None

    def nominate(reading, refs, record):
        nonlocal selected
        trace = {"status": "ineligible"}
        record["checkout_recovery"] = trace
        if len(reading.deeds) != 1:
            return
        deed = reading.deeds[0]
        item, listener = refs.get(deed.target, {}), refs.get(deed.listener, {})
        if (deed.effect != "acquire" or deed.who != "self" or deed.timing not in {"now", "conditional"}
                or deed.words != declaration or not deed.amount or item.get("kind") != "goods"
                or (deed.listener and (listener.get("kind"), listener.get("id")) != ("person", item["seller"]))):
            return
        q = typed_trade.Quote(ws.acting, ws.player_of(ws.acting).location, item["seller"], item["ware_kind"],
                             item["id"], deed.amount, item["unit_copper"])
        selected = deed.model_copy(deep=True), q, trace
        trace["status"] = "ordinary_authority_not_intercepted"

    def review(scene, source, rows, speaker, terms, lot, ordinary):
        if selected is None or scene is not ws:
            return ordinary
        deed, q, trace = selected
        allowed, evidence, guards = ordinary
        trace["ordinary_basis"] = evidence.get("basis")
        if allowed or evidence.get("unqualified_selection"):
            trace["status"] = "ordinary_authority_decided"
            return ordinary
        trace["status"] = "declined"
        if guards or evidence.get("payment_purpose") or evidence.get("question"):
            trace["reason"] = "ordinary_read_has_question_purpose_or_prerequisite"
            return ordinary
        if (source != declaration or q != terms or speaker != q.seller or not ws.partner or ws.partner.id != q.seller
                or ws.partner not in ws.present or ws.partner.gone or ws.acting != q.actor):
            trace["reason"] = "source_actor_or_counter_changed"
            return ordinary
        if ws.player_of(q.actor).character.coins < q.total or not typed_trade.live_quote(q, rows):
            trace["reason"] = "funds_or_stock_unavailable"
            return ordinary
        named, cited = purchase_declaration.listed_lot(source, rows, speaker)
        if named != q or cited != lot or not (basis := order_proof(deed, rows, speaker, q, lot)):
            trace["reason"] = "unproved_order_or_condition"
            return ordinary
        trace.update(status="confirmation_proposed", source=source, basis=basis, total_copper=q.total)
        return False, dict(evidence, basis="diagnostic_checkout_confirmation", source=source, proof=basis,
                           unqualified_selection=True), ()

    return nominate, review
