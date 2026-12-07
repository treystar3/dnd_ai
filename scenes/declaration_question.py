"""An actor's numbered choices keep the exact physical commitments that were offered."""
from dataclasses import asdict

import config
from engine import ferry_order, folio_seal, questions
from scenes.camp_actions import ORDINALS


TYPES = {"ferry": ferry_order.FerryChoice, "folio": folio_seal.Offer}


def ask(ws, source, candidates):
    from scenes import declaration_play
    rows = []
    for label, owner, offer in candidates:
        if not label.strip() or not isinstance(offer, TYPES.get(owner, ())) or offer.actor != ws.acting:
            raise ValueError("a numbered declaration needs a named offer bound to the acting seat")
        rows.append(dict(label=label, owner=owner, offer=asdict(offer)))
    if not rows or len({r["label"].casefold() for r in rows}) != len(rows):
        raise ValueError("each numbered alternative needs a distinct public label")
    labels = [r["label"] for r in rows] + [declaration_play.WORDING["cancel"]]
    question = "\n".join(f"{i}. {label}" for i, label in enumerate(labels, 1))
    data = dict(text=source, question=question, declaration_actor=ws.acting, commitments=rows)
    def show():
        ws.ask_next("clarify", question, data=data)
        declaration_play.record_note(ws, question)
    ws.clarify_commit(source, show)


def resolve(ws, text, asked):
    """Return (claimed, plan). A fresh deed goes back to the usual reader without inheriting the earlier scope."""
    from scenes import declaration_play

    def cancel():
        ws.clarify_commit(text, lambda: setattr(ws, "pending_clarify", None))
        ws.handled(text, "answer:clarify", audit="declaration_cancelled")
        return True, None

    if config.DECLARATION_READING not in {"graph", "direct"} or asked["declaration_actor"] != ws.acting:
        return cancel()
    rows = asked["commitments"]
    answer = text.strip().casefold().rstrip(".!").rstrip()
    words = answer.removeprefix("the ").removesuffix(" one")
    index = ORDINALS.get(words)
    for n, row in enumerate(rows, 1):
        label = row["label"].strip().casefold().rstrip(".!").rstrip()
        if answer in (label, f"{n}. {label}"):
            index = n
            break
    if words in {str(i) for i in range(1, len(rows) + 2)}:
        index = int(words)
    if words == "cancel" or words in questions.Q["no"] or index == len(rows) + 1:
        return cancel()
    if index and 1 <= index <= len(rows):
        row = rows[index - 1]
        offer = TYPES[row["owner"]](**row["offer"])
        if offer.actor != ws.acting:
            return cancel()
        # (c200) The selected version and material lots travel unchanged to the owner's commit check.
        step = declaration_play.step(ws.acting, asked["text"], row["owner"], offer)
        ws.handled(text, "answer:clarify", audit="declaration_selected", selected=index)
        return True, [step]
    if (questions.own_deed(text) or questions.command(text)
            or declaration_play.requested_control(text, declaration_play.view(ws))):
        ws.clarify_commit(text, lambda: setattr(ws, "pending_clarify", None))
        return False, None
    def repeat():
        ws.ask_again({"question": asked["question"]})
        declaration_play.record_note(ws, asked["question"])
    ws.clarify_commit(text, repeat)
    ws.handled(text, "answer:clarify", audit="declaration_unselected")
    return True, None
