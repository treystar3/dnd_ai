"""An actor's ordinary control for choosing complete consequences supplied by the rules."""
import hashlib
import json
import re
from collections import Counter

import config
from engine import operation
from ui import console

PAGE_SIZE = 8
PICK = re.compile(r"choose [1-9][0-9]* from list [1-9][0-9]*")


def _words(text):
    return " ".join(text.casefold().strip().rstrip(".!").split())


def add_to_panel(ws, data):
    if not config.PREPARED_OFFER_TRIAL or ws.combat:
        return
    asked = ws.store.load_question(ws.acting) or {}
    pending = asked.get("data", {}).get("prepared_offers", {})
    if pending.get("actor") == ws.acting:
        data["prepared_choices"] = {
            "rows": [{"label": row["label"], "input": row["selection"]} for row in pending["rows"]],
            "next": pending["next"], "back": bool(pending["page"])}
        data["prepared_offers"] = "Options"
    else:
        from scenes import rule_offers
        if rule_offers.options(ws):
            data["prepared_offers"] = "Options"


def terminal_hint(data):
    if data.get("prepared_offers"):
        console.note("Type 'Options' to see the actions available here.")


def prepare(ws, text, asked):
    from scenes.deed_first import _step
    pending = (asked or {}).get("data", {}).get("prepared_offers")
    words = _words(text)
    if words == "options":
        return _step(ws, text, "browse_offers", 0)
    if PICK.fullmatch(words):
        return _step(ws, text, "choose_offer")
    if pending:
        if words == "no":
            return _step(ws, text, "decline_offers")
        if words == "more options" and pending["next"]:
            return _step(ws, text, "browse_offers", pending["page"] + 1)
        if words == "previous options" and pending["page"]:
            return _step(ws, text, "browse_offers", pending["page"] - 1)
        if words in ("more options", "previous options", "yes"):
            return _step(ws, text, "repeat_offers")
    return None


def _label(card):
    return " ".join(card.label.split())


def _ask(ws, cards, page, duplicates, catalog, declaration):
    op = operation.current()
    if not cards:
        ws.refuse("There are no available actions on this list.")
        return
    distinct = {}
    for card in cards:
        distinct.setdefault(_label(card).casefold(), card)
    cards = list(distinct.values())
    page = min(page, (len(cards) - 1) // PAGE_SIZE)
    start = page * PAGE_SIZE
    rows = []
    lines = []
    for n, card in enumerate(cards[start:start + PAGE_SIZE], 1):
        label = _label(card)
        if label.casefold() in duplicates:
            lines.append(f"{label} · Several choices have these details and cannot be distinguished.")
            continue
        selection = f"Choose {n} from list {ws.store.revision() + 1}"
        rows.append({"label": label, "selection": selection, "terms": card.terms()})
        lines.append(f"{selection} · {label}")
    after = start + PAGE_SIZE < len(cards)
    if after:
        lines.append("Type 'More options' to see the next page.")
    if page:
        lines.append("Type 'Previous options' to return to the preceding page.")
    lines.append("Type the choice shown, or 'No' to decline.")
    op.undone = "clarification"
    # (c205) Store displayed terms with this seat; a changing catalog cannot give the same row a new effect.
    data = {"prepared_offers": {"actor": ws.acting, "offer_op": op.id, "rows": rows,
                                "page": page, "next": after, "catalog": catalog}}
    if declaration:
        data["prepared_offers"]["declaration"] = declaration
    ws.ask_next("clarify", "\n".join(lines), data=data)


def _choose(ws, step, asked, text):
    from scenes import deed_first, quest_handover, rule_offers
    pending = (asked or {}).get("data", {}).get("prepared_offers", {})
    proof = next((row for row in pending.get("rows", ()) if _words(row["selection"]) == _words(text)), None)
    if pending.get("actor") != ws.acting or not proof:
        if pending.get("actor") == ws.acting:
            ws.ask_next("clarify", asked["question"], data=asked["data"])
        else:
            ws.refuse("That choice is no longer available.")
        return
    matches = [card for card in rule_offers.options(ws) if card.terms() == proof["terms"]]
    if len(matches) != 1:
        ws.refuse("The circumstances of that action have changed.")
        return
    card, = matches
    op = operation.current()
    op.result_facts["prepared_choice"] = {"offer_op": pending["offer_op"], "terms": proof["terms"]}
    if card.action == "quest_offer":
        settlement = quest_handover.Selection(card.offer, proof["selection"], pending["offer_op"], op.id)
        if not ws.turn_in(card.offer.recipient, selection=settlement):
            ws.refuse("The circumstances of that action have changed.")
        return
    step._deed_first = deed_first.Decision(ws.acting, card.action, card.offer)
    # (c205) The selection authorizes the rule; the acting player's own declaration explains their method to the writer.
    step._offer_declaration = pending.get("declaration", "")
    step._selected_offer = card.label
    deed_first.execute(ws, step, text)


def execute(ws, step, text):
    from scenes import rule_offers
    decision = step._deed_first
    status = decision.status
    if status not in {"browse_offers", "present_offers", "choose_offer", "repeat_offers", "decline_offers"}:
        return False
    previous = getattr(step, "_replaces_question", None)
    if status == "choose_offer":
        _choose(ws, step, previous, text)
    elif status == "repeat_offers" and previous:
        ws.ask_next("clarify", previous["question"], data=previous["data"])
    elif status == "decline_offers":
        console.note("Kept.")
    elif status in ("browse_offers", "present_offers"):
        cards = rule_offers.options(ws)
        counts = Counter(_label(card).casefold() for card in cards)
        duplicates = {label for label, count in counts.items() if count > 1}
        all_terms = [card.terms() for card in cards]
        catalog = hashlib.sha256(json.dumps(all_terms, sort_keys=True).encode()).hexdigest()
        page = 0
        if status == "browse_offers":
            page = decision.offer
            if _words(text) != "options":
                old = (previous or {}).get("data", {}).get("prepared_offers", {})
                if old.get("catalog") != catalog:
                    ws.refuse("The available actions have changed. Type 'Options' to see the new list.")
                    return True
        else:
            wanted = {json.dumps(card.terms(), sort_keys=True) for card in decision.offer}
            matches = [card for card, terms in zip(cards, all_terms) if json.dumps(terms, sort_keys=True) in wanted]
            if len(matches) != len(decision.offer):
                ws.refuse("The circumstances of that action have changed.")
                return True
            if len(matches) <= PAGE_SIZE:
                cards = matches
            elif len(matches) != len(cards):
                ws.refuse("Several actions fit. Type 'Options' to browse the full list, or describe which one you mean.")
                return True
        _ask(ws, cards, page, duplicates, catalog, text if status == "present_offers" else "")
    return True
