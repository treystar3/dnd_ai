"""(f481) Offers and obligations between a person and a character, kept in the registry (engine/entities.py, the save's entities table)
with a lifecycle each (data/rules/lifecycles.yaml offer and obligation) and families in data/rules/obligations.yaml. GOALS.md S2: nothing
ends by age. A work offer is withdrawn when the working day is over, when the character leaves the town or when other work is offered in
its place; a request is released when the character says no, or when a new conversation opens without a yes; a contract is fulfilled
at the hand-in, broken when walked away from, or released when the one it was for is gone. Each end is said with a reason a person
could give (one of several lines, drawn from a die of the holder's own), and may leave the holder a memory of it.

The holder is in links (npc), the character in data.with always and in owner while it is open (entities.move clears owner on a final
state). Each row's `key` is the id the night's measures have always used: work:<npc>, request:<npc>, the contract's own id."""
from __future__ import annotations

from pathlib import Path

import yaml
from core import yamlio

ROOT = Path(__file__).resolve().parent.parent
_F: dict | None = None


def rules() -> dict:
    global _F
    if _F is None:
        _F = yamlio.safe_load((ROOT / "data" / "rules" / "obligations.yaml").read_text(encoding="utf-8")) or {}
    return _F


def family(name: str) -> dict:
    return (rules().get("families") or {})[name]


def open_(store, fam: str, holder: str, who: str, title: str, minute: int, terms: dict | None = None, key: str = "", *, ref: str = "", face: str = ""):
    """A new offer or obligation of a family, from the person `holder` to the character `who` (or theirs to the holder, for a contract),
    in its kind's first state. `terms` is what it is (a job's task, pay and minutes; a request's posting)."""
    from engine import entities, streams
    kind = family(fam)["kind"]
    if ref and store.load_entity(ref) is not None:
        raise ValueError(f"Obligation already exists: {ref}")
    while not ref:
        ref = f"obl:{streams.new_id(8, 'obl')}"
        if store.load_entity(ref) is not None:
            ref = ""                                        # repeated dice after a reload must not overwrite another obligation
    links = {"hire": holder.split(":", 1)[1]} if holder.startswith("hire:") else {"npc": holder} if holder else {}   # (part 2) a hire's, by id
    return entities.begin(store, kind, ref, title[:120], minute, owner=who, links=links,
                          data={"family": fam, "with": who, "title": title, "terms": dict(terms or {}), "key": key or f"{fam}:{holder}",
                                **({"face": face} if face and face != who else {})})


def holder_of(e) -> str:
    """Whose it is: a person's id, or hire:<id> for a hire's."""
    return f"hire:{e.links['hire']}" if e.links.get("hire") else e.links.get("npc", "")


def _mine(e, fam: str | None, holder: str | None, who: str | None) -> bool:
    return (fam is None or e.data.get("family") == fam) and (holder is None or holder_of(e) == holder) \
        and (who is None or e.data.get("with") == who)


def current(store, fam: str, holder: str | None = None, who: str | None = None):
    """The open offer or obligation of this family from this holder (with this character), or None."""
    kind = family(fam)["kind"]
    start = "offered" if kind == "offer" else "active"
    rows = [e for e in store.find_entities(kind=kind, state=start) if _mine(e, fam, holder, who)]
    return rows[-1] if rows else None


def presented(store, fam: str, npc, who: str, face: str = ""):
    """(c122) The holder addresses the face they made the offer to. Older rows belong to the ordinary face."""
    from engine import public_identity
    rows = store.find_entities(kind=family(fam)["kind"], state="offered")
    mine = [row for row in reversed(rows) if _mine(row, fam, npc.id, who)]
    matching = next((row for row in mine if row.data.get("face", who) == (face or who)), None)
    return matching or (mine[0] if mine and public_identity.linked(npc, who) else None)


def addressed(scene, fam: str, npc, who: str = ""):
    from engine import public_identity
    actor = who or scene.acting
    return presented(scene.store, fam, npc, actor, public_identity.face_of(scene, actor))


def open_ones(store, fam: str | None = None, holder: str | None = None, who: str | None = None) -> list:
    """Every open offer and obligation, oldest first, of a family, holder or character when asked."""
    out = [e for e in store.find_entities(kind="offer", state="offered") + store.find_entities(kind="obligation", state="active")
           if _mine(e, fam, holder, who)]
    return sorted(out, key=lambda e: (e.since, e.ref))


def find(store, key: str):
    """The open one whose measures key this is (a contract's id), or None."""
    return next((e for e in open_ones(store) if e.data.get("key") == key), None)


def reason(e, to: str, cause: str) -> str:
    """The line this end is said with: one of the family's, drawn from a die of the holder's own (engine/streams.py keyed)."""
    from engine import streams
    lines = (((family(e.data["family"]).get("reasons") or {}).get(to) or {}).get(cause)) or [cause.replace("_", " ")]
    return streams.keyed("obligation", e.links.get("npc", ""), e.ref, len(e.history)).choice(list(lines))


def close(store, e, to: str, cause: str, minute: int, npc=None, day: int = -1, turn: int = 0, remember: bool = True):
    """End it: moved to `to` (refused when its lifecycle does not allow it), with the reason said for `cause`, and what the holder keeps
    of it remembered (data: remember) on `npc` when given (the caller saves it), else on the record."""
    from engine import clock, entities, memory
    if e is None:
        return None
    day = clock.day(minute) if day < 0 else day
    turn = turn or store.meta.turn
    why = reason(e, to, cause)
    e.data = {**e.data, "cause": cause}
    entities.move(store, e, to, minute, why)
    line = (family(e.data["family"]).get("remember") or {}).get(to) if remember else None
    holder = e.links.get("npc", "")
    if line and holder:
        n = npc if npc is not None else (store.load_npc(holder) if store.npc_exists(holder) else None)
        if n is not None and not n.gone:
            memory.keep(n, line.replace("{title}", e.data.get("title", "")), day=day, turn=turn, kind="experienced",
                        subject=e.data.get("face", e.data.get("with", "")), about=f"obl:{e.data.get('key', '')}", minute=minute, importance=2)
            if npc is None:
                store.save_npc(n)
    return e


def off_work(world, npc, minute: int, since: int) -> bool:
    """(f878) The in-hours test of a work offer, shared with a deal (scenes/shop_actions.py deal_lapsed): the holder's trade keeps
    hours, the minute is outside them, and an hour has passed since it was opened."""
    from engine import clock
    return npc.role in world.roles and not clock.in_hours(minute, world.roles[npc.role].hours) and minute - since >= 60


def lapse(ws) -> list:
    """(the world's own operation, each line) Work offers that no longer stand are withdrawn, for a reason: the one who offered it is off
    work for the day, or the character has left their town. (f900) So is a deal card of the acting character's that no longer stands
    (scenes/shop_actions.py deal_lapsed), and the narrator is told (lapse_deal). Returns what was withdrawn."""
    from engine import pulse
    out = []
    for e in open_ones(ws.store, "bribe", who=ws.acting):        # (part 2) paid to look away: kept once the time bought has passed
        if ws.minutes >= int((e.data.get("terms") or {}).get("until", 0)):
            close(ws.store, e, "fulfilled", "term_kept", ws.minutes)
            out.append(e)
    asked = getattr(ws, "_errand", None)
    for e in open_ones(ws.store, "errand", who=ws.acting):       # (part 2) an errand's ask is answered on the next line, or let lie
        if not asked or f"hire:{asked[0].get('id', '')}" != holder_of(e):
            close(ws.store, e, "released", "no_answer", ws.minutes)
            out.append(e)
    here = pulse.town_of(ws.world, ws.player.location) if ws.player.location in ws.world.places else ""
    for e in open_ones(ws.store, "work", who=ws.acting):
        holder = e.links.get("npc", "")
        n = ws.store.load_npc(holder) if holder and ws.store.npc_exists(holder) else None
        if n is None or n.gone:
            close(ws.store, e, "withdrawn", "gone", ws.minutes)
        elif n.location in ws.world.places and pulse.town_of(ws.world, n.location) != here:
            close(ws.store, e, "withdrawn", "left_town", ws.minutes)
        elif off_work(ws.world, n, ws.minutes, e.since):
            close(ws.store, e, "withdrawn", "day_over", ws.minutes)
        else:
            continue
        out.append(e)
    for e in open_ones(ws.store, "deal", who=ws.acting):
        if why := ws.deal_lapsed(e, ws.acting):
            ws.lapse_deal(ws.acting, e, why)                     # (f900) its buyer, their shift or the character gone: closed, and told
            out.append(e)
    trim(ws.store, ws.minutes)
    import config
    if config.LODGING_AGREEMENTS:
        from scenes import lodging_agreement
        out.extend(lodging_agreement.lapse(ws))
    return out


def trim(store, minute: int) -> int:
    """Final rows older than keep_days are removed (what the holder remembers of them stays). Returns how many."""
    keep = int(rules().get("keep_days", 30)) * 1440
    gone = 0
    from engine import entities
    for kind in ("offer", "obligation"):
        for e in store.find_entities(kind=kind):
            expires = (e.data.get("terms") or {}).get("expires") if e.data.get("family") == "shop_quote" else None
            if e.state == "offered" and expires is not None and minute - expires > keep:
                # (c182) Keep expired terms for a returning buyer only within the existing history window.
                close(store, e, "withdrawn", "day_over", expires, remember=False)
            if entities.final(e) and minute - e.since > keep:
                store.delete_entity(e.ref)
                gone += 1
    return gone


def for_state(store, who: str, quests=()) -> list[dict]:
    """What is owed between the world and the character `who`, in the shape the night's measures have always read: {id, kind, holder,
    title, state}. The contracts in hand are 'taken'; an open work offer 'open'; an open request 'offered'."""
    out = [{"id": q["id"], "kind": q.get("kind", ""), "holder": q.get("issuer", "") or "guild", "title": q.get("title", ""), "state": "taken"}
           for q in quests]
    for e in open_ones(store, who=who):
        fam = e.data.get("family")
        if fam in ("work", "request"):
            out.append({"id": e.data.get("key", e.ref), "kind": fam, "holder": e.links.get("npc", ""), "title": e.data.get("title", "")[:80],
                        "state": "open" if fam == "work" else "offered"})
    return out


def closed_since(store, minute: int) -> list[dict]:
    """Offers and obligations that ended at or after `minute`, as {id, state, reason}: the night's `closed` (C5 counts them apart from
    what vanished with no reason)."""
    from engine import entities
    out = []
    for kind in ("offer", "obligation"):
        for e in store.find_entities(kind=kind):
            if entities.final(e) and e.since >= minute:
                out.append({"id": e.data.get("key", e.ref), "ref": e.ref, "state": e.state,
                            "reason": (e.history[-1][3] if e.history else "")[:120], "cause": e.data.get("cause", "")})
    return out


def problems() -> list[str]:
    from engine import entities
    bad = []
    for name, kind in (("agreement_offer", "offer"), ("agreement", "obligation")):
        spec = (rules().get("families") or {}).get(name) or {}
        cap = spec.get("open_cap")
        if spec.get("kind") != kind or type(cap) is not int or cap < 1:
            bad.append(f"obligations.yaml {name}: requires a {kind} with a positive open_cap")
    for name, spec in (rules().get("families") or {}).items():
        kind = spec.get("kind")
        if kind not in entities.L:
            bad.append(f"obligations.yaml {name}: kind '{kind}' has no lifecycle")
            continue
        finals = set(entities.L[kind].get("final") or [])
        for to, causes in (spec.get("reasons") or {}).items():
            if to not in finals:
                bad.append(f"obligations.yaml {name}: reasons for '{to}', which is not a final state of {kind}")
            for cause, lines in (causes or {}).items():
                if not isinstance(cause, str):
                    bad.append(f"obligations.yaml {name}: {to}.{cause} is read as {cause!r}, not a word: quote it")
                if not lines or not all(isinstance(l, str) and l.strip() for l in lines):
                    bad.append(f"obligations.yaml {name}: {to}.{cause} needs at least one line")
        for to in (spec.get("remember") or {}):
            if to not in finals:
                bad.append(f"obligations.yaml {name}: remember for '{to}', which is not a final state of {kind}")
    if not isinstance(rules().get("keep_days"), int):
        bad.append("obligations.yaml keep_days: needs a whole number")
    return bad
