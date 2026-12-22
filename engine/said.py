"""(f1021) What a talk leaves. A person's reply says, behind a gate of three values, whether the exchange leaves something true from now on that
either could be held to (llm/contracts.py _leaving, npc/prompts.py LEAVES_ASK); when it does, one standing fact on that person holds the
sentence, left by the character they spoke with (engine/lasting.py). It says what was said and binds no rule: no coin or thing moves on it,
no number is read out of it, nobody believes it for that, and it ends no other fact. A word someone has still to keep never ends by age."""
from __future__ import annotations

from engine import lasting
from llm.contracts import AFTER, LEFT_KINDS

_GIVEN = LEFT_KINDS[3:5]                           # a promise of theirs and a thing they agreed to do: one kind, split by taste


def _alike(a: str, b: str) -> bool:
    return a == b or a in _GIVEN and b in _GIVEN


def keep(ws, actor_id: str, npc, reply, said: str, line: str):
    """The fact this reply leaves on this person, or None: when it leaves nothing, nothing was said aloud, the sentence is none the store
    takes, or the same thing already stands there (by the test two memories are held to)."""
    from engine import party
    if reply.after != AFTER[-1] or not said.strip():
        return None
    standing = [f for f in ws.store.find_entities(kind="fact", state="standing", owner=actor_id, place=f"npc:{npc.id}")
                if _alike(f.data["source"].get("said", ""), reply.kind)]
    if party._same_memory(reply.what, [f.data["what"] for f in standing]) is not None:
        return None
    try:
        page = lasting.L["receipts"]["said"].format(who=npc.label(actor_id), what=lasting.sentence(reply.what))
        return lasting.leave(ws, actor_id, on=f"npc:{npc.id}", at="", what=reply.what, late=page,
                             source={"said": reply.kind, "owes": reply.who_owes, "line": line})
    except lasting.Refused:
        return None
