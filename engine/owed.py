"""(f910) What someone about to speak with a character is told of what is still owed between them, and of what this turn did not do
between them (docs/design/84 A1; the owner's D2: as docs/design/40 part 3 computes it for the narrator, from the turn's rows and what
the step could have written). One function for a townsperson's reply and remark (scenes/world.py talk_request) and a companion's
answer (scenes/party_actions.py hire_talk). The words are data/rules/reply.yaml `owed`. Lines for the request alone: it only reads,
and writes, shows and keeps nothing."""
from __future__ import annotations

from engine import holding, ledger, quests, techniques
from engine import reply as reply_rules

PARTY = ("to", "by", "healer")            # where a row of the turn names the other party: a gift's or a coin's, a payer, a healer


def lines(ws, who: str, listener) -> list[str]:
    """For the character `who` and `listener`, the one about to speak with them (a townsperson's record, or a companion's, a dict):
    each key item `who` holds that is meant for them (the delivery's own test, meant_for); each job of `who`'s they settle, not
    finished or done and not yet handed in; then each line of what this turn did not do between `who` and them, said only to one who
    could be its row's other party, and unless a row of the turn says it happened. A companion is never an item's or a job's."""
    O = reply_rules.R["owed"]
    hire = isinstance(listener, dict)
    me = None if hire else record(ws, who)
    jobs = settled_by(ws, me, listener) if me is not None else []
    out = [] if me is None else carried(ws, who, listener, O)
    out += [O["ready" if ready else "open"].format(title=q["title"]) for q, ready in jobs]
    if fought(ws):                            # (f910) a fight's acts are no rows of the turn yet: nothing is said of what it did not do
        return out
    them = str(listener["id"]) if hire else listener.id
    could = {"anyone": True, "settles": bool(jobs), "heals": bool(techniques.healing(listener.get("role", "") if hire else listener.role))}
    return out + [s["says"] for s in O["not_done"].values() if could[s["to"]] and not happened(who, them, s["rows"])]


def record(ws, who: str):
    try:
        return ws.player_of(who)
    except ValueError:
        return None                                        # (f910) a character this scene holds no record for: none to read, as f875's


def carried(ws, who: str, npc, O: dict) -> list[str]:
    return [O["carried"].format(item=r.name) for r in holding.reach(ws, who, ("key",)) if ws.meant_for(npc, r.thing, who)]


def settled_by(ws, me, npc) -> list[tuple[dict, bool]]:
    """The jobs of the record `me` that `npc` settles, each with whether it is done (quests.done: ready to hand in): the guild's clerk
    a guild job, the one who asked for it any other (as turn_in pays), and the one a delivery goes to."""
    clerk = ws.clerk_here()
    return [(q, quests.done(q, me.character.inventory, me.quests)) for q in me.quests
            if (q.get("guild") and clerk is not None and clerk.id == npc.id) or (not q.get("guild") and q.get("issuer") == npc.id)
            or q.get("to_id") == npc.id]


def happened(who: str, them: str, kinds) -> bool:
    """A row of this turn of one of `kinds` (a kind, or kind.why for coin) between the character `who` and the one whose id is
    `them`. A row that names no character, or no other party, may be theirs, and counts: nothing is said that a row might belie."""
    bare = lambda x: str(x).removeprefix("hire:")
    for r in ledger.this_turn():
        if r["kind"] not in kinds and f"{r['kind']}.{r.get('why', '')}" not in kinds:
            continue
        party = next((r[k] for k in PARTY if r.get(k)), None)
        if (r.get("of") or who) == who and (party is None or bare(party) == bare(them)):
            return True
    return False


def fought(ws) -> bool:
    """A fight is on, or over and not yet left, or one ended in this turn (scenes/combat_scene.py marks the turn's `ran`)."""
    return getattr(ws, "combat", None) is not None or "fight" in (getattr(ws, "ran", None) or ())
