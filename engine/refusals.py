"""Refusals (f321): every time the game fails to act on a line the player typed, it is a bug with a budget. Each one is written to
logs/refusals.jsonl with the line, where it happened and why, counted for the session (#refusals), and - where the world can - turned
into a one-line question asked in character instead of a system note.

Kinds: audit_failed (the plan could not be made sense of twice), audit_unsure (f332: the plan was flagged as risky and the check itself
could not be made, so it did not run), talk_whom (words said to no one in particular with several people here), model_down (the model
server failed or timed out on a call and a written fallback was used), bad_answer (f449: the server answered, every answer was refused,
and a written fallback was used), clarify_failed (the question was asked, and the answer still could not be read), undone (f332: a line
named more things than the game does at once, and the rest were not done), silent (f385: the turn showed the player nothing at all; the
actions that ran are kept, so the handler that went quiet can be given its own reason), refused (f416: a step the game said no to, through
the scene's refuse(), so every refusal the page shows is here), request_refused (f516: the server refused the request before it read
it, too big for the model's context or invalid, and a written fallback was used: the request's fault, counted apart from an outage),
ruling_failed (f559: an improvised act's ruling could not be made, so it was asked back instead of rolled unruled). unknown_noun
(f929: a typed noun no item name knows, where the reader's item was chosen for the step; the handler may still refuse the step
after, and the row's op joins it to the turn's outcome; logged for testers to settle the owner's pick 4, never shown, and left out of
the summary: it is no refusal). The file is trimmed like the other logs (config.LOG_MAX_MB,
LOG_KEEP_ENTRIES), so a long campaign never grows it without bound, unless config.KEEP_FULL_LOGS (f907)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import config
from core import paths
from engine import actor
from ui import console

SESSION: list[dict] = []


def path() -> Path:
    """refusals.jsonl: config.REFUSALS_LOG_PATH placed by core.paths, beside the exe in a built game (f777)."""
    return paths.written(config.REFUSALS_LOG_PATH)


def note(kind: str, text: str, why: str = "", place: str = "", turn: int = -1, asked: str = "") -> None:
    row = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "turn": turn, "actor": actor.who(), "kind": kind, "text": text,
           "why": why, "place": place, "asked": asked}       # (f629) who acted: the bound actor (the gateway's refusals have no scene to ask)
    SESSION.append(row)
    console.debug(f"refusal ({kind}): {text[:80]!r} - {why[:120]}")
    _file(row)


def unknown_noun(actor_id: str, step: str, item: str, noun: str, text: str) -> None:
    """(f929) Owner's pick 4: the reader's item was chosen for a noun no item name knows (chosen, not yet acted on). One row a step,
    and none on the page."""
    from engine import operation
    op = operation.current()
    where = op.id if op is not None else ""
    if any(r["kind"] == "unknown_noun" and (r["op"], r["actor"], r["text"]) == (where, actor_id, text) for r in SESSION[-8:]):
        return
    row = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "turn": -1, "actor": actor_id, "kind": "unknown_noun",
           "text": text, "why": "", "place": "", "asked": "", "step": step, "item": item, "noun": noun, "op": where}
    SESSION.append(row)
    _file(row)


def _file(row: dict) -> None:
    if not config.REFUSALS_LOG:
        return
    try:
        p = path()
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        from llm.gateway import trim_log
        trim_log(p)
    except OSError:
        pass


def summary() -> str:
    refused = [r for r in SESSION if r["kind"] != "unknown_noun"]   # (f929) acted on, so no refusal
    if not refused:
        return "No refusals this session."
    lines = [f"{len(refused)} refusal(s) this session (logs/refusals.jsonl keeps them all):"]
    for r in refused[-12:]:
        lines.append(f"  turn {r['turn']}: [{r['kind']}] {r['text'][:60]!r}" + (f" - asked: {r['asked'][:60]!r}" if r["asked"] else f" - {r['why'][:80]}"))
    return "\n".join(lines)
