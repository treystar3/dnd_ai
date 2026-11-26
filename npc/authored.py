"""(f857) A person written in data (docs/design/48 "Who she is in the store"): their record made from a block of data, the same way for
every such person, by a maker that knows nothing of any one of them. The record stands in no place, has met nobody and remembers nothing;
what happens to them later is written by what happens."""
from __future__ import annotations

from npc.models import NPC

TEXTS = ("name", "people", "role", "gender", "tier", "rank", "epithet", "description", "personality", "voice")


def not_yet_come(npc) -> bool:
    """A record (or an index row) not yet come into the world: in no place and not gone. Only a record made here is; every other living
    person is made at a place and moved from place to place. Nothing finds such a person by name or id until they have a place."""
    return not npc.location and not npc.gone


def make(block: dict, world, npc_id: str | None = None) -> NPC:
    """The record of the person `block` writes (its `id`, or `npc_id` when given): in no place, not gone, no regard, no memories, and the
    knowledge groups a person the world makes is given from their role (npc/life.py inner_life). A block with `voice` or `samples` keeps
    the voice it was written with (no kit habits, no rolled stance), as a person written by hand does."""
    from engine import voices
    fields = {k: " ".join(str(block[k]).split()) for k in TEXTS if block.get(k) is not None}
    groups = ["everyone", *world.roles[fields["role"]].knowledge_groups]
    npc = NPC(id=npc_id or block["id"], location="", protected=bool(block.get("protected")),
              knowledge_groups=list(dict.fromkeys(g for g in groups if g)), **fields)
    if block.get("voice") or block.get("samples"):
        npc.speech = {"own_voice": True, "kit": {axis: voices.unmarked(axis) for axis in voices.AXES},
                      "samples": [" ".join(s.split()) for s in (block.get("samples") or [])][:5]}
    return npc
