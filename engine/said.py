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


def _words(sentence: str) -> set[str]:
    """A sentence by the game's own reduction, with its numbers."""
    return holding.words(sentence) | set(re.findall(r"\d+", sentence))


def keep(ws, actor_id: str, npc, reply, line: str):
    """The fact this reply leaves on this person, or None: when it leaves nothing, the sentence is none the store takes, or the same thing
    already stands there. Said again in the same words, it is known to whoever hears it now; a shortened repeat is a fact of its own only
    when someone here never heard the longer one. Whether this talk may leave one at all is its caller's to say, before the reply is asked."""
    if reply.after != AFTER[-1]:
        return None
    what = hygiene.undash(hygiene.unwrap(hygiene.unescape(reply.what)))            # as the gateway mends a field that is prose
    standing = [f for f in ws.store.find_entities(kind="fact", state="standing", owner=actor_id, place=f"npc:{npc.id}")
                if _alike(f.data["source"].get("said", ""), reply.kind)]
    for f in standing:
        if _words(what) == _words(f.data["what"]):
            lasting.heard_again(ws, actor_id, f)
            return None
    if any(_words(what) < _words(f.data["what"]) and not any(lasting.unheard(ws, actor_id, f)) for f in standing):
        return None
    try:
        page = lasting.L["receipts"]["said"].format(who=npc.label(actor_id), what=lasting.sentence(what))
        return lasting.leave(ws, actor_id, on=f"npc:{npc.id}", at="", what=what, late=page,
                             source={"said": reply.kind, "owes": reply.who_owes, "line": line})
    except lasting.Refused:
        return None
