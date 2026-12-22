"""(f1021) What a talk leaves. A person's reply says, behind a gate of three values, whether the exchange leaves something true from now on that
either could be held to (llm/contracts.py _leaving, npc/prompts.py LEAVES_ASK); when it does, one standing fact on that person holds the
sentence, left by the character they spoke with (engine/lasting.py). It says what was said and binds no rule: no coin or thing moves on it,
no number is read out of it, nobody believes it for that, and it ends no other fact. A word someone has still to keep never ends by age."""
from __future__ import annotations

import re

from engine import holding, hygiene, lasting
from llm.contracts import AFTER, LEFT_KINDS

_GIVEN = LEFT_KINDS[3:5]                           # a promise of theirs and a thing they agreed to do: one kind, split by taste


def _alike(a: str, b: str) -> bool:
    return a == b or a in _GIVEN and b in _GIVEN


def _repeats(new: str, old: str) -> bool:
    """One thing said again: every word and number of the new sentence, by the game's own reduction, is among the old one's."""
    x, y = (holding.words(t) | set(re.findall(r"\d+", t)) for t in (new, old))
    return x <= y


def keep(ws, actor_id: str, npc, reply, line: str):
    """The fact this reply leaves on this person, or None: when it leaves nothing, the sentence is none the store takes, or the same thing
    already stands there. Whether this talk may leave one at all is its caller's to say, before the reply is asked."""
    if reply.after != AFTER[-1]:
        return None
    what = hygiene.undash(hygiene.unwrap(hygiene.unescape(reply.what)))            # as the gateway mends a field that is prose
    if any(_alike(f.data["source"].get("said", ""), reply.kind) and _repeats(what, f.data["what"])
           for f in ws.store.find_entities(kind="fact", state="standing", owner=actor_id, place=f"npc:{npc.id}")):
        return None
    try:
        page = lasting.L["receipts"]["said"].format(who=npc.label(actor_id), what=lasting.sentence(what))
        return lasting.leave(ws, actor_id, on=f"npc:{npc.id}", at="", what=what, late=page,
                             source={"said": reply.kind, "owes": reply.who_owes, "line": line})
    except lasting.Refused:
        return None
