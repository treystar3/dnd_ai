"""(f485, Bundle D R8) Who is here to hear what is said: the characters in the scene, the hires present and awake, and Maren when she is
at the player's side. What is said aloud goes to every hearer (a hire's talk to the others travelling along; a name a character gives
to the townsfolk standing by); someone not here, downed or fallen hears nothing of it.

A bystander keeps what they heard said aloud as a heard row: the name a character gave (a claim, like any told name, and hearsay to
them: they heard it, they were not introduced), and a fact told that they did not know (the owner's decision of 2026-11-03, Q6)."""
from __future__ import annotations

import re
from pathlib import Path

import yaml
from core import yamlio
from engine import actor, party

ROOT = Path(__file__).resolve().parent.parent
_V: dict | None = None


def _rules() -> dict:
    global _V
    if _V is None:
        _V = (yamlio.safe_load((ROOT / "data" / "rules" / "voice.yaml").read_text(encoding="utf-8")) or {}).get("conversation") or {}
    return _V


def lines_cap() -> int:
    """The most lines a conversation's record keeps (voice.yaml conversation.lines)."""
    return int(_rules().get("lines", 60))


def hire_here(state, member, *, assisting=False) -> bool:
    """A hire must be awake and within reach. A hire ordered to hold can hear there, but retains that order."""
    if not member.get("active", True) or member.get("fallen") or member.get("down"):
        return False
    if not party.stationed_here(state, member.get("station")):
        return False
    if member.get("held_at") or state.party_mode == "hold":
        held_at = member.get("held_at") or state.party_hold_at
        return not assisting and state.location == held_at
    return True


def hires(ws, actor_id=None, *, assisting=False) -> list[dict]:
    state = ws.player_of(actor.actor_of(ws).character_id if actor_id is None else actor_id)
    return [m for m in state.party if hire_here(state, m, assisting=assisting)]


def companions_here(state) -> list:
    """(c177) Only an active animal at the acting character's exact station lends its own abilities."""
    return [c for c in state.character.companions if c.active and party.stationed_here(state, c.station)]


def townsfolk(ws, actor_id, residents, visitors, cast, routine_ids, asleep):
    """Build a character's physical roster without assigning doings, opening conversations, or changing the save."""
    from engine import clock, court, entities, quarry, routines
    state = ws.player_of(actor_id)
    place, now, seed = state.location, ws.minutes, ws.store.meta.seed
    on_stop = (state.road or {}).get("id") == place
    contact = ws.open_contact(actor_id)
    present = {n.id: n for n in residents if not n.gone and
               (on_stop or (n.id == contact or clock.in_hours(now, ws.world.roles[n.role].hours)
                            and not routines.away(ws.world, seed, n, now, cast))
                and n.away_until <= now and court.visible(ws, n, actor_id))}
    bound = ws.escorted(actor_id)
    for npc in residents:
        if npc.id in bound and not npc.gone:
            present.setdefault(npc.id, npc)
    for nid in bound:
        if nid not in present and ws.store.npc_exists(nid):
            npc = ws.store.load_npc(nid)
            if not npc.gone:
                present[nid] = npc
    for row in entities.walking(ws.store):
        nid = row.links.get("npc")
        if nid and nid not in present and nid not in bound and ws.store.npc_exists(nid):
            npc = ws.store.load_npc(nid)
            if not npc.gone and npc.location == place:
                present[nid] = npc
    for nid, until, at in visitors:
        if nid not in present and until > now and at == place and ws.store.npc_exists(nid):
            npc = ws.store.load_npc(nid)
            if not npc.gone:
                present[nid] = npc
    routine_here = set()
    for nid in routine_ids:
        if nid not in present and ws.store.npc_exists(nid):
            npc = ws.store.load_npc(nid)
            if not npc.gone and npc.away_until <= now and court.visible(ws, npc, actor_id):
                present[nid] = npc
                routine_here.add(nid)
    room = [place, quarry.position_detail(state)]
    for nid, prisoner in state.prisoners.items():
        if "held_at" in prisoner:
            if prisoner["held_at"] != room:
                present.pop(nid, None)
            elif nid not in present:
                present[nid] = ws.store.load_npc(nid)
    for nid in asleep:
        present.pop(nid, None)
    return list(present.values()), routine_here


def sleeping_people(ws) -> set[str]:
    from engine import mercy
    asleep = mercy.sleepers(ws.store, ws.minutes)
    return {ref[4:] for ref in asleep if ref.startswith("npc:")} | {row["bound_npc"] for row in asleep.values() if row.get("bound_npc")}


def _roster_at(ws, actor_id, visits):
    from engine import routines, threads
    location = ws.player_of(actor_id).location
    residents = ws.store.load_npcs(ws.store.load_place(location).residents)
    _, cast = threads.street_now(ws.store.load_world_state() or {}, ws.world, location, ws.minutes)
    routine_ids = routines.visitor_ids(ws.store, ws.world, ws.store.meta.seed, location, ws.minutes, cast)
    people, _ = townsfolk(ws, actor_id, residents, visits, cast, routine_ids, sleeping_people(ws))
    return people


def people_at_station(ws, actor_id):
    """(c208) Verify an action's listener or opponent from the saved positions of both parties."""
    from engine import quarry
    if actor.actor_of(ws).character_id != actor_id or ws.combat:
        return []
    state = ws.player_of(actor_id)
    station = (state.location, quarry.position_detail(state))
    stored = ws.store.load_player(actor_id)
    if (stored.location, quarry.position_detail(stored)) != station:
        return []
    visits = ws.store.load_visitors()
    unavailable = {m["npc"] for m in state.party if m.get("npc") and not hire_here(state, m)}
    return [n for n in _roster_at(ws, actor_id, visits) if n.id not in unavailable
            and quarry.npc_position(ws, actor_id, n.id, visitors=visits) == station]


def people_for(ws, actor_id):
    """(c177) An act sees the named character's neighbours, including when this scene's foreground is somewhere else."""
    state = ws.player_of(actor_id)
    foreground = actor.actor_of(ws).character_id
    if actor_id == foreground:
        people = ws.present
    else:
        visits = ws.visitors if state.location == ws.player_of(foreground).location else ws.store.load_visitors()
        people = _roster_at(ws, actor_id, visits)
    unavailable = {m["npc"] for m in state.party if m.get("npc") and not hire_here(state, m, assisting=True)}
    return [npc for npc in people if not npc.gone and npc.id not in unavailable]


def names_someone(ws, actor_id: str, name: str) -> bool:
    """(f1019) Whether a name is that of someone here, or of a thing of theirs ("the innkeeper's ledger", "the keys of Stask"): each person by
    their name, their trade and what this character calls them, a hire by name, and each character by their own name and the one they go by."""
    from engine import objects, public_identity
    mine = ws.player_of(actor_id)
    known = [x for n in people_for(ws, actor_id) for x in (n.name, n.label(actor_id), n.role.replace("_", " "))]
    known += [m.get("name", "") for m in hires(ws, actor_id)]
    known += [x for c in ws.store.characters() if c.location == mine.location
              for x in (c.character.name, public_identity.display_name(c, c.character.id, public_identity.visible_ref(c, c.character.id)))]
    owners = [*re.findall(r"(.+?)['\u2019]s?(?=\s)", name), *name.split(" of ")[1:]]
    return any(said and said <= objects._words(x) or objects.same_thing(one, x)
               for one in (name, *owners) for said in [objects._words(objects._own_words(one))] for x in known if x)


def hearers(ws) -> list[str]:
    """Everyone who hears what is said here, by id: each character, each hire here and awake (hire:<id>), Maren at the player's side."""
    out = [c.id for c in ws.characters()]
    out += [f"hire:{m['id']}" for m in hires(ws) if m.get("id")]
    if getattr(ws, "mentor_with_you", lambda: False)():
        out.append("maren")
    return out


def bystanders(ws, speaker) -> list:
    """The townsfolk here who are not the one spoken with: they hear what is said aloud."""
    sid = getattr(speaker, "id", speaker)
    return [n for n in ws.present if n.id != sid and not getattr(n, "gone", "")]


def overheard_name(ws, speaker, who: str, name: str) -> list[str]:
    """A character gave their name aloud to `speaker`: each bystander who did not know it keeps it, heard (a heard row, from the
    character, about their name; their view of the character heard of the name, as hearsay). Returns the ids of those who kept it."""
    from engine import clock, memory, regard
    kept = []
    for n in bystanders(ws, speaker):
        seen = regard.of(n, who)
        if seen.knows_as or seen.name_known or (seen.heard_of or {}).get("as") == name:
            continue
        mine = regard.own(n, who)
        mine.heard_of = {"as": name, "by": "their own words, overheard", "day": clock.day(ws.minutes), "line": "", "source": who,
                         "certainty": memory.certainty("heard")}
        memory.keep(n, f"I heard {{them}} give their name as {name}.", day=clock.day(ws.minutes), turn=ws.store.meta.turn, kind="heard",
                    subject=who, source=who, about=f"name:{who}", minute=ws.minutes)
        ws.store.save_npc(n)
        kept.append(n.id)
    return kept


def overheard_facts(ws, speaker, facts: list) -> list[str]:
    """A fact said aloud by `speaker`: each bystander who did not know it keeps it, heard from the speaker. `facts`: world facts (id,
    text). Returns the bystanders who kept something."""
    from engine import circumstance, clock, memory
    kept = []
    for n in bystanders(ws, speaker):
        knew = {f.id for f in ws.world.facts_known_by(circumstance.groups(ws.world, n))}
        new = [f for f in facts if f.id not in knew]
        for f in new:
            memory.keep(n, f"I heard it said: {f.text}", day=clock.day(ws.minutes), turn=ws.store.meta.turn, kind="heard", subject="",
                        source=getattr(speaker, "id", ""), about=f"fact:{f.id}", minute=ws.minutes)
        if new:
            ws.store.save_npc(n)
            kept.append(n.id)
    return kept
