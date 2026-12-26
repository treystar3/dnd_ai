"""(f857) A person written in data (docs/design/48 "Who she is in the store"): their record made from a block of data, the same way for
every such person, by a maker that knows nothing of any one of them. The record stands in no place, has met nobody and remembers nothing;
what happens to them later is written by what happens."""
from __future__ import annotations

from npc.models import NPC

TEXTS = ("name", "people", "role", "gender", "tier", "rank", "epithet", "description", "personality", "voice")


def in_no_place(npc) -> bool:
    """A record (or an index row) in no place and not gone: nothing finds them by name or id until they stand somewhere."""
    return not npc.location and not npc.gone


def written() -> list[tuple[dict, object]]:
    """(f861) Every person written in data, each as (their block, the reader of where they stand with a character: a function of
    that character's record and the person's regard for them, or None): the one list the talk step finds a block by id in. Today
    one: data/world/mentor.yaml `npc`, with her lesson's reader."""
    from engine import mentor
    return [(mentor.M["npc"], mentor.stands_line)]


def written_as(npc_id: str) -> tuple[dict, object] | tuple[None, None]:
    """(f861) The block a person of this id is written from, and their reader; (None, None) for anyone the world made."""
    return next(((b, s) for b, s in written() if b.get("id") == npc_id), (None, None))


def own_of(npc_id: str) -> dict | None:
    """(f1054) The voice of a person written in data, their block's `own` (who, carries, shapes, exchanges); None for anyone without one."""
    block, _ = written_as(npc_id)
    return (block or {}).get("own")


def known_lines(block: dict, line: str) -> list[str]:
    """(f861) What a person written in data knows of their own (their block's `knows`), as lines a reply is handed: a row without
    `about` always; a row with `about` only when `line`, what was said to them, is about it (engine/relevance.py pick)."""
    from engine import relevance
    out = []
    for row in block.get("knows") or []:
        about = str(row.get("about") or "").strip()
        if about and not (line and relevance.pick(line, [about], 1)):
            continue
        out.append(" ".join(str(row["text"]).split()))
    return out


def make(block: dict, world, npc_id: str | None = None) -> NPC:
    """The record of the person `block` writes (its `id`, or `npc_id` when given): in no place, not gone, no regard, no memories, and the
    knowledge groups a person the world makes is given from their role (npc/life.py inner_life). A block with `voice` or `samples` keeps
    the voice it was written with (no kit habits, no rolled stance), as a person written by hand does. (f1054) Its `traits` and `concern`
    are theirs, never rolled."""
    from engine import circumstance, voices
    fields = {k: " ".join(str(block[k]).split()) for k in TEXTS if block.get(k) is not None}
    groups = ["everyone", *world.roles[fields["role"]].knowledge_groups]
    npc = NPC(id=npc_id or block["id"], location="", protected=bool(block.get("protected")), traits=list(block.get("traits") or ()),
              knowledge_groups=list(dict.fromkeys(g for g in groups if g)), **fields)
    circumstance.set_concern(npc, block.get("concern") or "", "written")
    if block.get("voice") or block.get("samples"):
        npc.speech = {"own_voice": True, "kit": {axis: voices.unmarked(axis) for axis in voices.AXES},
                      "samples": [" ".join(s.split()) for s in (block.get("samples") or [])][:5]}
    return npc
