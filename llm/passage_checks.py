"""Checks that can judge an ordinary draft from evidence captured by its caller."""
from __future__ import annotations


def inspect(result, callbacks, can_retry: bool, sent: bool, earlier: str) -> tuple[list[dict], str]:
    """(c149) All checks see the same draft and share one retry inside the existing gateway budget."""
    from engine import budget

    rows, reasons = [], []
    for check in callbacks if isinstance(callbacks, (tuple, list)) else (callbacks,):
        mode, issue = check(result)
        if mode not in ("count", "retry"):
            continue
        name = getattr(check, "__qualname__", type(check).__name__)
        outcome = "clear"
        if earlier:
            outcome = "rejected_elsewhere"
        elif issue:
            if mode == "count":
                outcome = "counted"
            elif sent:
                outcome = "second_stands"
            elif can_retry and budget.room_for_passage():
                outcome = "retry"
                reasons.append(issue)
            else:
                outcome = "no_retry"
        rows.append({"check": name, "mode": mode, "reason": issue, "decision": outcome})
    return rows, " ".join(dict.fromkeys(reasons))



def story(text: str, record: dict, speaker: str = "") -> list[dict]:
    """(f1191) What this passage, or this person's reply, tells as done that the engine did not record (engine/story_prose.py). It counts
    only: no draft is sent back for it, and the player sees no change."""
    from engine import story_prose
    return story_prose.read(text, record, speaker)
