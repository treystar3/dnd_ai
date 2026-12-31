"""Checks that can judge an ordinary draft from evidence captured by its caller."""
from __future__ import annotations

import sys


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
    """(f1221) What this passage, or this person's reply, tells as done that the engine did not record, as the game's own model reads it
    (engine/story_reader.py): for the tool that scores the check. In play engine/story_count.py has it read beside the turn. It counts only:
    no draft is sent back for it, and the player sees no change. With no model to read with it is refused, never taken for nothing found."""
    from engine import story_reader
    from llm import backend
    if not story_reader.here():
        raise RuntimeError("the story check reads with the game's own model: start a llama-server and set DND_BACKEND=llama and DND_LLAMA_URL")
    with backend.lane("background", session="story check"):
        finds = story_reader.read(text, record, speaker)
    if finds is None:
        print("a passage could not be read (the answer was cut off): it counts as one with no find", file=sys.stderr)
    return finds or []
