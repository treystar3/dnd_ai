"""Bringing NPCs to life: populating places, promoting NPCs when met, and conversation turns.

Everything the model proposes is checked here before it touches saved state.
"""

import dataclasses
import random
from collections import Counter
from contextlib import suppress
import re
import config

from llm.contracts import NPCProfile, NPCReply, ResidentSet, says_name
from llm.gateway import LLMError, generate
from npc import land, names, prompts
from npc.models import NPC, Memory
from npc.traits import TraitCatalog, assign_traits, npc_rng
from storage.campaign import CampaignStore
from engine import money, clock, items, weather
from core.models import Item
from ui import console
from world.loader import World
from engine import streams



def _plain_ok(npc) -> list[str]:
    """(f714) [""] when this person talks without contractions (their voice kit or their tongue), so stiff speech is theirs; else []."""
    from engine import voice_profile
    return [] if voice_profile.contracts({"speech": npc.speech or {}}) else [""]


def _unique_id(store: CampaignStore, name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "npc"
    candidate, n = base, 2
    while store.npc_exists(candidate):
        candidate, n = f"{base}_{n}", n + 1
    return candidate


def _wares(store, world, npc) -> list:
    """(f545) What they sell: what they hold of a good first, sold until it is gone, then their trade's own list
    (engine/situation_parts.py wares)."""
    from engine import situation_parts
    return situation_parts.wares(store, world, npc)


FIRST_BATCH = 4          # how many residents the blocking call on arrival creates; the rest are made while the player reads


def _wanted(store: CampaignStore, world: World, place_id: str, state) -> dict:
    """How many of each trade the place is to have: as written, with those the world has added (arrivals, camps, refugees:
    extra_roles), a post a disaster emptied left empty for a while."""
    wanted = dict(world.places[place_id].residents)
    for role, n in state.extra_roles.items():
        wanted[role] = wanted.get(role, 0) + n
    from engine import events
    for role in events.vacant_roles(store, place_id, store.meta.minutes):
        wanted.pop(role, None)          # a post emptied by a disaster stays empty for a while before someone takes it up
    return wanted


def _plan(store: CampaignStore, world: World, place_id: str):
    """Who this place still needs: (state, the residents it has, the slots to fill)."""
    state = store.load_place(place_id)
    existing = [store.load_npc(i) for i in state.residents]
    existing = [n for n in existing if not n.gone]
    have = {}
    for n in existing:
        have[n.role] = have.get(n.role, 0) + 1
    wanted = _wanted(store, world, place_id, state)
    missing = {role: count - have.get(role, 0) for role, count in wanted.items() if count > have.get(role, 0)}
    peoples = world.peoples_at(place_id)
    rng = random.Random(f"{store.meta.seed}:place:{place_id}:{len(existing)}")
    slots = []
    taken = store.npc_names()
    anchors = _anchors_wanted(store, world, place_id)
    for role, count in missing.items():
        for _ in range(count if peoples else 0):
            people = rng.choices(list(peoples), weights=list(peoples.values()))[0]
            anchor = anchors.pop(role, None)
            name, gender = names.pick(people, taken, rng)
            if anchor and anchor.name and anchor.name not in taken:
                name = anchor.name
            taken.append(name)
            desc = world.roles[role].description + (f" In this town: {anchor.note}" if anchor and anchor.note else "")
            slots.append((role, desc, people, name, gender))
            if anchor:
                _ANCHOR_SLOTS[(place_id, name)] = anchor.note or anchor.role
    return state, existing, missing, slots


_ANCHOR_SLOTS: dict[tuple[str, str], str] = {}      # (place, name) -> the anchor's note, between planning and making


def _anchors_wanted(store: CampaignStore, world: World, place_id: str) -> dict:
    """(f317) The town's anchors (data/world/towns/<id>.yaml) whose role this place fills and who are not yet made: role -> Anchor."""
    t = world.town(place_id)
    if not t or not t.anchors:
        return {}
    from engine import retrieval
    made = {store.load_npc(r.id).anchor for r in retrieval.people_in_town(store, world, t.id)}      # the living only: a lost anchor is made again
    roles_here = set(world.places[place_id].residents)
    out = {}
    for a in t.anchors:
        if a.role in roles_here and (a.note or a.role) not in made and a.role not in out:
            out[a.role] = a
    return out


def _first_slots(store: CampaignStore, world: World, slots: list, count: int) -> list:
    """The few worth making before the scene is described: people on shift now, those who serve the player (a clerk, an innkeeper, a smith) first."""
    def rank(slot):
        role = world.roles[slot[0]]
        serves = bool(role.sells or role.stock or role.buys or role.commissions or role.relics or slot[0].startswith("guild_"))
        anchor = any(n == slot[3] for _, n in _ANCHOR_SLOTS)                     # (f317) the town's anchors are made first
        return (not anchor, not clock.in_hours(store.meta.minutes, role.hours), not serves)
    return sorted(slots, key=rank)[:count] if len(slots) > count else slots


def town_lines(store: CampaignStore, world: World, place_id: str) -> list[str]:
    """What the people of this town are told about it (engine/towns.py, f316). Read on the main thread; the model call may run elsewhere."""
    from engine import towns
    return towns.resident_lines(world, place_id, towns.condition(store, world, place_id, store.meta.minutes))


def _ask(place, world: World, slots: list, town: list[str] = ()) -> ResidentSet:
    """The model call for a set of residents. Touches no game state, so it can run on a background thread."""
    return generate(
        "populate_place", prompts.RESIDENTS_SYSTEM,
        prompts.residents_request(place, world.summary, slots, town), ResidentSet, max_tokens=3000,
        validation_context={"slots": len(slots)},
    )


def _apply(store: CampaignStore, world: World, catalog: TraitCatalog | None, place_id: str, slots: list, result: ResidentSet) -> list[NPC]:
    """Turn the model's answer into saved people and add them to the place."""
    from engine import doings
    state = store.load_place(place_id)
    existing = [n for n in (store.load_npc(i) for i in state.residents) if not n.gone]
    npcs = []
    taken = {n.activity for n in existing}
    wanted = _wanted(store, world, place_id, state)                  # (f545's review) as _plan counted it, extra_roles and all
    have = Counter(n.role for n in existing)
    for r in sorted(result.residents, key=lambda r: r.slot):
        role, _, people, name, gender = slots[r.slot - 1]
        anchor_of = _ANCHOR_SLOTS.get((place_id, name), "")
        if have[role] >= int(wanted.get(role, 0)) or anchor_of and any(n.anchor == anchor_of for n in existing):
            _ANCHOR_SLOTS.pop((place_id, name), None)      # (f545's review) filled meanwhile (a situation made them): never two
            continue
        if name in store.npc_names():
            continue
        have[role] += 1
        npc = NPC(
            id=_unique_id(store, name), name=name, gender=gender, people=people, role=role,
            location=place_id, epithet=r.epithet.strip(), description=r.description.strip(),
        )
        npc.activity = doings.doing_for(npc, store.meta.seed, store.meta.minutes, taken)      # (f348) the engine's, from birth; it turns with the day
        taken.add(npc.activity)
        anchor = _ANCHOR_SLOTS.pop((place_id, name), "")
        if anchor:                                           # (f317) one of the town's anchors: named for what they are, never removed by the world
            npc.anchor, npc.protected = anchor, True
        if catalog:
            assign_traits(npc, catalog, npc_rng(store.meta.seed, npc.id))
        inner_life(npc, store, world)                        # (f334) the engine's share of a person, from birth
        store.save_npc(npc)
        npcs.append(npc)
    console.debug(f"populated {place_id}: {', '.join(f'{n.name} ({n.role})' for n in npcs)}")
    if not state.populated:
        state.first_visit_day = clock.day(store.meta.minutes)
    state.populated = True
    state.residents = [n.id for n in existing] + [n.id for n in npcs]
    store.save_place(state)
    return existing + npcs


def prepare_residents(store, world, place_id):
    _, _, _, slots = _plan(store, world, place_id)
    if slots:
        return slots, _ask(world.places[place_id], world, slots, town_lines(store, world, place_id))
    return None


def place_residents(store, world, catalog, place_id, pending):
    return _apply(store, world, catalog, place_id, *pending)


def populate_place(store: CampaignStore, world: World, place_id: str, catalog: TraitCatalog | None = None,
                   first_batch: int | None = None) -> list[NPC]:
    """Generate a place's residents the first time it is entered - and later, anyone the world files add to it.
    With first_batch, only that many are made now (see _first_slots); start_backfill makes the rest."""
    from npc import backfill
    backfill.settle(store, world, catalog, place_id)
    state, existing, missing, slots = _plan(store, world, place_id)
    if state.populated and not missing:
        return existing
    if slots:
        console.busy_text("People go about their day.")          # (f423) the waiting indicator's words, not a line of the story
        if first_batch:
            slots = _first_slots(store, world, slots, first_batch)
        return _apply(store, world, catalog, place_id, slots, _ask(world.places[place_id], world, slots, town_lines(store, world, place_id)))
    if not state.populated:
        state.first_visit_day = clock.day(store.meta.minutes)
    state.populated = True
    state.residents = [n.id for n in existing]
    store.save_place(state)
    return existing


def unfinished(store: CampaignStore, world: World, place_id: str) -> bool:
    """Whether people are still missing from a place that has been entered."""
    state, _, _, slots = _plan(store, world, place_id)
    return state.populated and bool(slots)


def motive_roll(npc: NPC, store: CampaignStore) -> bool:
    """Whether this person has an active goal. Most don't - decided once, by their traits."""
    from engine.pulse import P
    m = P["motives"]
    chance = m["base_chance"] + sum(m["trait_shift"].get(t, 0) for t in npc.traits)
    return npc_rng(store.meta.seed, npc.id + ":motive").random() < max(0.0, min(0.9, chance))


def inner_life(npc: NPC, store: CampaignStore, world: World) -> None:
    """(f334) The engine's share of a person, given at birth so a town has texture before anyone in it is spoken to: the circles they
    hear news from, and - for the share their traits allow (motive_roll) - a goal in the engine's words (data/rules/pulse.yaml
    drift.motives.seeds). The rest start the clock by which the drift (engine/drift.py) may hand them one later. The model's share -
    personality, voice, concern, the goal in their own words - still waits for the first real conversation (promote). Once only."""
    from engine import drift
    if not npc.knowledge_groups:
        groups = ["everyone", world.locals_group(npc.location), *world.roles[npc.role].knowledge_groups]
        npc.knowledge_groups = list(dict.fromkeys(g for g in groups if g))
    if npc.motive or npc.motive_done_at >= 0 or npc.motive_since:
        return
    now = store.meta.minutes
    if motive_roll(npc, store):
        npc.motive = drift.motive_for(npc, world, drift.rules().get("motives") or {}, npc_rng(store.meta.seed, npc.id + ":goal"))
        npc.motive_since = now
    else:
        npc.motive_done_at = now


def promote(npc: NPC, store: CampaignStore, world: World, catalog: TraitCatalog) -> None:
    """First real interaction: roll traits, set knowledge, and generate personality. Once only. (f334) The engine's goal, when they
    have one, is kept in meaning: the profile restates it in their own words."""
    if npc.tier != "background":
        return
    prepare_profile(npc, store, world, catalog)
    store.save_npc(npc)
    console.debug(f"promoted {npc.name}: traits {npc.traits}; knows {npc.knowledge_groups}")
    console.debug(f"  personality: {npc.personality} | concern: {npc.concern}")


def prepare_profile(npc: NPC, store: CampaignStore, world: World, catalog: TraitCatalog) -> None:
    """(c208) Prepare an unsaved person's profile so a first conversation can commit it with the reply."""
    if npc.tier != "background":
        return
    if not npc.traits:
        assign_traits(npc, catalog, npc_rng(store.meta.seed, npc.id))
    inner_life(npc, store, world)                            # an older save's person, or one made without a catalogue
    has_motive = bool(npc.motive) or motive_roll(npc, store)
    from engine import voices
    ensure_speech(npc, store, world)                         # (f350) how they talk is the engine's: the profile is written to agree with it
    profile = generate(
        "npc_profile", prompts.PROFILE_SYSTEM,
        prompts.profile_request(npc, world.places[npc.location].name, catalog.describe(npc.traits), has_motive,
                                town_lines(store, world, npc.location) + ([f"WHO THEY ARE IN THIS TOWN: {npc.anchor}"] if npc.anchor else []),
                                motive_so_far=npc.motive, how=voices.lines(voices.kit_of(npc.speech))),
        NPCProfile, temperature=0.8,
    )
    npc.personality, npc.voice = profile.personality, profile.voice
    if not npc.concern_from:                                 # (f317) a concern a matter gave them stays
        from engine import circumstance                      # (f483) their own, from who they are
        circumstance.set_concern(npc, profile.concern, "profile")
    if not npc.first_description and npc.description:        # (f483) how they first looked, kept through any revision
        npc.first_description = npc.description
    npc.motive = (profile.motive.strip() or npc.motive) if has_motive else ""
    if npc.motive and not npc.motive_since:
        npc.motive_since = store.meta.minutes
    npc.tier = "known"


def ensure_speech(npc: NPC, store: CampaignStore, world: World) -> dict:
    """(f350) Their speech profile and voice kit, once: the kit drawn to differ from everyone else's in their town (engine/voices.py). The
    town's kits are only read when theirs is still to be drawn."""
    from engine import voice_profile, voices
    taken = () if voices.kit_of(npc.speech) else voices.kits_in_town(store, world, npc)
    return voice_profile.ensure_npc(npc, npc_rng(store.meta.seed, npc.id), world.places[npc.location].region, taken)


def _circle(npc: NPC, store: CampaignStore, world: World) -> list:
    """(f827) The people this person knows by name, in order: those of their place and of their community, the gone only of their
    community. social_circle lists them; source_names names them."""
    from engine import retrieval
    community = world.locals_group(npc.location)
    rows = {r.id: r for r in retrieval.people_at(store, npc.location, gone=None, exclude=(npc.id,))}      # those here, and the community
    for r in retrieval.community(store, world, community, exclude=(npc.id,)):
        rows.setdefault(r.id, r)
    ours = lambda r: bool(community) and world.locals_group(r.location) == community
    return [r for r in rows.values() if ours(r) or (not r.gone and r.location == npc.location)]


def circle_names(npc: NPC, store: CampaignStore, world: World) -> dict[str, str]:
    """(f827) The people this person knows by name, by id: those social_circle lists (PEOPLE YOU KNOW)."""
    return {r.id: r.name for r in _circle(npc, store, world)}


def source_names(npc: NPC, store: CampaignStore, world: World):
    """(f827) How this person names whom a thing they remember came from (engine/memory.py held): a character by the name they know
    them by (their view, engine/regard.py), else ""; a townsperson by name only when they know them by name (circle_names), else "";
    anything else, no person (the town, the guild): None. Nothing is read until a row asks."""
    from engine import regard
    known: dict = {}

    def name(source: str):
        if source in npc.regard:
            return regard.of(npc, source).knows_as or ""
        if not store.npc_exists(source):
            return None
        if "ids" not in known:
            known["ids"] = circle_names(npc, store, world)
        return known["ids"].get(source, "")
    return name


def social_circle(npc: NPC, store: CampaignStore, world: World) -> tuple[list[str], list[str]]:
    """Who this NPC works alongside, and who else in their community they know by name."""
    community = world.locals_group(npc.location)
    here, known = [], []
    from engine import routines
    seed, now = store.meta.seed, store.meta.minutes
    for other in _circle(npc, store, world):                      # (f827) the rule shared with source_names
        line = f"{other.name}, the {other.role.replace('_', ' ')}"
        if other.gone:
            known.append(f"{line} - no longer here: {other.gone}")
            continue
        usual = routines.usual_line(world, seed, other)                                 # (f352) 'at the Tilted Plough most evenings'
        if other.location == npc.location:
            on_shift = clock.in_hours(now, world.roles[other.role].hours) and not routines.away(world, seed, other, now)
            if on_shift:
                here.append(line)
            elif routines.away(world, seed, other, now):
                known.append(f"{line} (works here; {usual}, and that is where they are at this hour)")
            else:
                known.append(f"{line} (works here, but has gone home for now" + (f"; {usual}" if usual else "") + ")")
        elif community and world.locals_group(other.location) == community:
            known.append(f"{line} (usually at {world.places[other.location].name}" + (f"; {usual}" if usual else "") + ")")
    return here, known


def note_mentions(speaker: NPC, speech: str, store: CampaignStore, who: str) -> list[str]:
    """People the speaker named aloud who the character `who` has not met (or does not know by name) are noted as heard of by that
    character (f480: on their view), with what was said. Matches a full name, or a first name of 5+ letters that only one person has.
    Returns the names newly noted."""
    from engine import regard
    import re
    text = " ".join(speech.split())
    if not text:
        return []
    from engine import retrieval
    added = []
    for row in retrieval.named_in(store, text, exclude=(speaker.id,)):            # the index's names against the words; nothing parsed
        if row.heard_of or (row.met_player and row.name_known_to_player):     # by the index (any character): a cheap first pass
            if not store.npc_exists(row.id):
                continue
            seen = regard.of(store.load_npc(row.id), who)
            if seen.heard_of or (seen.met and seen.name_known):
                continue
        first = row.name.split()[0]
        m = re.search(r"\b(?:" + "|".join([re.escape(row.name), re.escape(first)]) + r")\b", text, re.I)
        if not m:
            continue
        o = store.load_npc(row.id)                        # only the one named is read in full
        sentences = re.split(r"(?<=[.!?])\s+", text)
        line = next((s for s in sentences if m.group(0).lower() in s.lower()), text)
        regard.own(o, who).heard_of = {"by": speaker.label(who), "day": clock.day(store.meta.minutes), "line": line[:200].strip(),
                                       "source": speaker.id, "certainty": "hearsay"}          # (f482) a name heard is hearsay, with its teller
        store.save_npc(o)
        added.append(o.name)
    return added


def _offered(store, npc, who: str, face: str = "") -> dict | None:
    """(f481) The work this person has offered the character and that still stands (engine/obligations.py), for WORK YOU HAVE OFFERED."""
    from scenes.work_actions import offer_open
    return offer_open(store, npc, who, face)


def _sells(store, world, npc, wares) -> list[str]:
    """What they sell, as their words have it: at the prices the scene gave (f418), else the list's own."""
    if wares is not None:
        return wares
    return ([f"{w.name}: {money.words(w.price)}" for w in _wares(store, world, npc)]
            + [f"{i['name']} ({i['rarity']} work, level {i['item_level']}): "
               f"{money.words(items.price(Item.model_validate(i)))}" for i in npc.stock]
            + ([f"commissions: you make {', '.join(world.roles[npc.role].commissions)} gear to order"]
               if world.roles[npc.role].commissions else []))


def _brief(npc, store, world, convo, player_text, rng, who, decision=None):
    """(f726) What one reply is made from, whichever request carries it: the lore that bears on the line and the line naming the
    rest (engine/brief.py), the people they know, how they talk for this reply, what they said lately. decision (f724): the
    engine's decision for this reply (engine/reply.py), made whole here: the town's pieces for the line, the move, what they
    could share."""
    import types
    from engine import banter, matters, voice_profile
    from engine import circumstance                         # (f483) by the circles they were raised among and the place they live now
    every = world.facts_known_by(circumstance.groups(world, npc)) + matters.clue_facts(store, world, npc)      # (f317) what they know of the town's matters
    from engine import brief                                # (f486) the lore that bears on this line, every clue held, and the rest named
    whole, maybe = decision.around if decision is not None else ((), ())
    picked, index = brief.lore(every, player_text, [w for _, w in convo], also=maybe, whole=whole)
    _, people_known = social_circle(npc, store, world)
    rng = rng or streams.get("scene")
    ensure_speech(npc, store, world)                                                                      # (f347, f350) where they were raised, how they talk
    voice = voice_profile.resident_lines(npc, rng, char_id=who)
    if decision is not None:                                # (f724) the move on a die of its own: no other draw moves
        from engine import reply as _reply
        _reply.settle(decision, npc, picked, streams.keyed("move", npc.id, f"{npc.id}", len(convo)))
    recent = [s for h, s in zip(npc.heard[-6:], npc.said[-6:]) if not banter.asked_again(player_text, [h])]   # the same question may get much the same answer
    return types.SimpleNamespace(picked=picked, index=index, people=people_known, voice=voice, recent=recent)


def _request(npc, store, world, catalog, convo, player_text, extra, truth_text, stance, rng, worn, wares, who, pronoun, promised=False, exemplars="",
             face="", plain=False, question=None, waits="", did=""):
    """(f487) A townsperson's request for one reply, whichever contract it goes under: the lore for the line, how they talk, what they
    sell, the request itself; promised (f493): what was said may promise them something, so the reply asks what; question (f1055): theirs
    and still open, so it asks what the line answers; waits (f1057): they wait on a word, so it asks whether the line is it. Returns
    (prompt, facts, recent)."""
    from engine import banter, brief
    b = _brief(npc, store, world, convo, player_text, rng, who)
    extra = list(extra) + ([b.index] if b.index else [])
    voice_fact, voice_lines, material = b.voice
    prompt = prompts.conversation_prompt(
            npc, world.places[npc.location], catalog.describe(npc.traits), b.picked, convo, player_text,
            [world.places[p].name for p in world.neighbors(npc.location)], [], b.people,      # (f313) who is here comes with the truth text
            clock.now_line(store.meta.minutes, weather.describe(store.meta.seed, store.meta.minutes)[1].lower()),   # (f477) no day number
            _sells(store, world, npc, wares),
            extra, land.land_lines(world, npc.location) if brief.asked("land", player_text, npc.role) else [], truth_text=truth_text,   # (f486) when asked
            stance=stance, voice_fact=voice_fact, voice_lines=voice_lines, material=material,
            unsaid=banter.unsaid_rule(list(npc.said), player_text), worn=list(worn), now=store.meta.minutes, who=who,
            work=_offered(store, npc, who, face), pronoun=pronoun, promised=promised, exemplars=exemplars,
            source_name=source_names(npc, store, world),                                     # (f827) how they name whom a memory came from
            plain=plain,                                                                      # (f1033)
            question=question,                                                                # (f1055)
            waits=waits,                                                                      # (f1057)
            did=did,                                                                          # (f1185)
        )
    return prompt, b.picked, b.recent


def carries(speech: str, text: str) -> bool:
    """The speech carries the fact: it shares enough of the fact's own words (a fact merely claimed is not learned). (f723) One rule,
    for a fact revealed here and for the live gate's count of news said unasked. (f997) One shared word tells nothing."""
    words = set(re.findall(r"[a-z]{5,}", str(text or "").lower()))
    return bool(words) and len(words & set(re.findall(r"[a-z]{5,}", str(speech or "").lower()))) >= min(3, max(2, len(words) // 4), len(words))


def reply_request(npc: NPC, store: CampaignStore, world: World, catalog: TraitCatalog, convo: list[tuple[str, str]], player_text: str,
                  extra: list[str] = (), truth_text: str = "", known=frozenset(), stance: str = "", rng: random.Random | None = None,
                  worn: list[str] = (), house=(), wares: list[str] | None = None, *, who: str, pronoun: str = "", given_also: list[str] = (),
                  exemplars: str = "", noted: bool = False, said: str | None = None, perceived=None, face: str = "", voice=None,
                  beside: tuple[str, ...] = (), did: str = "", **_):
    """(f850) The request one reply is asked by, built and not asked (converse asks it): the system prompt, the typed request, the
    contract and the checks' context. voice (f1033): the words are to be written as a passage after, so the reply also says what kind
    of line it answers (npc/voiced.py). beside (f1057): what they do in the fight they are at. The rest of what converse takes (a decision,
    the story's rules) is no part of the request."""
    import types
    from engine import brief, regard, voices
    from llm import contracts
    from npc import unasked
    aloud = said is None or bool(said.strip())
    promised = brief.promised(player_text) and aloud                   # (f493) only when the line may make one
    npc = perceived or npc
    question = unasked.open_to(regard.of(npc, who), store.meta.minutes) if aloud else {}      # (f1055) theirs, still open to the one who speaks
    waits = next((b for b in beside[:1] if aloud and b in ("waits", "waits_all", "near")), "")                                          # (f1057) on a word, and this line may be it
    prompt, facts, recent = _request(npc, store, world, catalog, convo, player_text, extra, truth_text, stance, rng, worn, wares, who, pronoun,
                                     promised, exemplars, face=face, plain=voice is not None, question=question, waits=waits, did=did)
    context = {"known": known, "recent": [] if beside else recent,       # (f1093) in a fight the same warning may be given twice
               "last": npc.said[-1] if npc.said else "",                 # (f349) no opener twice running
               "given_also": list(given_also),              # (f486) the town's list, for the checks, given or not
               "kit": voices.kit_of(npc.speech), "house": set(house), "worn": list(worn),      # (f350) their kit; how everyone here talks; the worn words
               "uncontracted_ok": _plain_ok(npc)}                                                                   # (f714)
    system = prompts.CONVERSATION_SYSTEM
    # (f1029) with a place for a note and none to write, a reply ran on in it
    contract = contracts.reply_contract(promised, noted, unasked.U["answer_chars"] if question else 0, waits)
    if voice is not None:                                   # (f1033)
        from npc import voiced
        system = voiced.system_for(system)
        contract = contracts.heard_contract(contract, tuple(voiced.V["kinds"]), tuple(voiced.V["needs"]))
        context.update(kit={}, uncontracted_ok=[])          # (f1033) no kit was told, so none is asked of the words
    context["wage_minute"] = store.meta.minutes
    return types.SimpleNamespace(system=system, prompt=prompt, contract=contract, context=context, facts=facts,
                                 relaxed={"known": known, "wage_minute": store.meta.minutes})


def draft_reply(request, reason: str = ""):
    """(c208) A checked answer can be discarded before anyone remembers it."""
    return generate("npc_conversation", request.system + reason, request.prompt, request.contract,
                    temperature=0.8, max_tokens=config.PROSE_MAX_TOKENS,
                    validation_context=request.context, relaxed_context=request.relaxed)


def in_their_part(draft, beside: tuple[str, ...]):
    """(f1055) A reply of someone standing by a fight, asked for once more when it promises to act in it as the game has not decided (GOALS.md;
    engine/reply.py oversteps). What they say then stands."""
    from engine import reply as _reply
    reply = draft("")
    if over := _reply.oversteps(reply.speech, *beside):
        with suppress(LLMError):
            return draft(f" {over}")
    return reply


def converse(
    npc: NPC,
    store: CampaignStore,
    world: World,
    catalog: TraitCatalog,
    convo: list[tuple[str, str]],
    player_text: str,
    extra: list[str] = (),
    truth_text: str = "",
    known=frozenset(),
    stance: str = "",
    rng: random.Random | None = None,
    worn: list[str] = (),
    house: set[str] | list[str] = (),
    wares: list[str] | None = None,
    *,
    who: str,
    pronoun: str = "",
    given_also: list[str] = (),
    exemplars: str = "",
    decision=None,
    story=None,
    fair=None,
    noted: bool = False,
    said: str | None = None,
    perceived=None,
    face: str = "",
    voice=None,
    beside: tuple[str, ...] = (),
    did: str = "",
    clear: bool | None = None,
) -> tuple[NPCReply, list[str]]:
    """One conversation turn. Returns the reply and the ids of facts the player learned. truth_text is this person's view of the moment
    from the truth layer (engine/truth.py, f313): who is here, what the town has, the board, happenings, news; known is the words of the
    names the scene allows (f315) - the gateway sends back a reply that names anyone or anywhere else. stance (f347) is how they are for
    this conversation (scenes/world.py rolls it when the talk begins); rng draws this reply's lines on how they talk. wares (f418): what they
    sell at what the game will charge (scenes/inventory_actions.py wares_said); without it, the list's own prices. noted (f808): a
    journal note is due (scenes/world.py note_due). said (f825): the words said aloud in the step, "" when none (scenes/markup.py
    spoken); None, the line is the words. voice (f1033): what the scene hands over for the words to be written as a passage
    (scenes/world.py voice_for), None for a reply shown as it is decided. beside (f1055): the fight they stand by (beside_fight)."""
    from engine import brief
    promised = brief.promised(player_text) and (said is None or bool(said.strip()))   # (f493) only when the line may make one; (f825) said
    if decision is not None:                                # (f726) decide, then speak: the words are asked for with the decision made
        return speak(npc, store, world, catalog, convo, player_text, extra, truth_text, known, stance, rng, worn, house, wares, who, pronoun,
                     given_also, exemplars, decision, story, fair, promised, said, perceived, face)
    req = reply_request(perceived or npc, store, world, catalog, convo, player_text, extra, truth_text, known, stance, rng, worn, house, wares, who=who,
                        pronoun=pronoun, given_also=given_also, exemplars=exemplars, noted=noted, said=said, face=face, voice=voice, beside=beside, did=did)
    def draft(reason):
        return draft_reply(req, reason)

    reply = in_their_part(draft, beside)
    facts = req.facts
    if reply.they_are_clear:                                # (f1057) the word they wait on in a fight is said, never asked
        from npc import unasked
        reply.they_are_clear = not unasked.all_questions(player_text if said is None else said)
    if clear is not None and beside[:1] and beside[0] in ("waits", "waits_all"):      # (f1186) the fight's own reading of the line, before words are found for it
        reply.they_are_clear = clear
    if voice is not None:                                   # (f1033) decided; the words written before anything reads them
        from npc import voiced
        if voice.own:                                       # (f1055) a fact of the world is theirs to answer from as well
            voice = dataclasses.replace(voice, know=(*voice.know, *((f.id, " ".join(f.text.split())) for f in facts)))
        if text := voiced.passage(npc, reply, voice, req.context):
            reply.passage, reply.speech, reply.gesture = text, voiced.words(text), ""
            if voice.own:                                   # (f1055) in words found again a name may be given that the reply did not give, or not be
                reply.told_own_name = says_name(reply.speech, npc.name)
    from engine import partings
    partings.remember(npc, player_text, reply.speech)

    by_id = {f.id: f for f in facts}
    revealed = [r for r in reply.reveals if r in by_id and carries(reply.speech, by_id[r].text)]
    dropped = set(reply.reveals) - set(revealed) - {i for i, _ in (voice.know if voice else ())}
    if dropped:
        console.debug(f"ignored reveals {npc.name} does not know: {sorted(dropped)}")

    step, seen = apply_answer(npc, store, reply.answers(who)[0], who, player_text, reply.intent, reply.told_own_name, reply.speech, said, face=face,
                              earlier=[words for h, words in convo if h == "Stranger"])
    now_told = told_in(voice, reply)
    from engine.convo import is_question
    from npc import authored, voiced
    seen.told = list(dict.fromkeys([*seen.told, *now_told]))
    asks = is_question(authored.uncalled(player_text, npc.name))      # (f1166) what they asked for, and neither what was told beside it nor what a word that asks nothing brought out
    seen.drew = list(dict.fromkeys([*seen.drew, *(i for i in now_told if asks and (i in voice.asked or i in reply.reveals and i != voice.brings[0]))]))      # (f1123) not what they brought up
    if authored.written_as(npc.id)[0] and (aloud := voiced.aloud(player_text if said is None else said, player_text, npc.name)):      # (f1145) to be spoken of again, later that day
        seen.lines = [*seen.lines, aloud][-int(voiced.V["unasked"]["keeps_lines"]):]
    store.save_npc(npc)

    console.debug(
        f"{npc.name}: intent={reply.intent} trust {seen.trust} ({step:+d}) reveals={revealed} "
        f"remember={reply.remember!r}"
    )
    return reply, revealed


def speak(npc: NPC, store: CampaignStore, world: World, catalog: TraitCatalog, convo: list[tuple[str, str]], player_text: str, extra, truth_text,
          known, stance, rng, worn, house, wares, who: str, pronoun, given_also, exemplars, decision, story=None, fair=None, promised=False,
          aloud: str | None = None, perceived=None, face: str = ""):
    """(f726) Decide, then speak (docs/design/28_phase4_plan.md A4). The reading settles what they do with the line (decide); then
    they are asked only to say it: who they are, what is plainly around them, what was said, and last the decision in plain
    words and what they tell (npc/prompts.py speak_prompt). The answer is speech and a gesture. What the reply means is taken
    from the decision by the one commit path (apply_answer): what was learned is what was decided and the speech carries (a
    piece of the town's is never kept by its id, which is its place in today's window); their name is known when the speech
    gives it, decided or not. exemplars: this call's lines of how such talk sounds, or a function of the decision that draws them. Returns the
    reply as the scene reads one, and the ids learned."""
    from engine import banter, brief, partings, voices
    from engine import reply as _reply
    from llm import contracts
    speaker = npc
    npc = perceived or speaker
    b = _brief(npc, store, world, convo, player_text, rng, who, decision)
    sells = _sells(store, world, npc, wares)
    decide(npc, store, world, convo, player_text, stance, decision, who, pronoun, promised, story, fair, sells, face)
    voice_fact, voice_lines, material = b.voice
    prompt = prompts.speak_prompt(
        npc, world.places[npc.location], catalog.describe(npc.traits), convo, player_text,
        [world.places[p].name for p in world.neighbors(npc.location)], b.people,
        clock.now_line(store.meta.minutes, weather.describe(store.meta.seed, store.meta.minutes)[1].lower()), sells, list(extra),
        land.land_lines(world, npc.location) if brief.asked("land", player_text, npc.role) else [], truth_text=truth_text, stance=stance,
        voice_fact=voice_fact, voice_lines=voice_lines, material=material, unsaid=banter.unsaid_rule(list(npc.said), player_text),
        worn=list(worn), now=store.meta.minutes, who=who, work=_offered(store, npc, who, face), pronoun=pronoun,
        exemplars=exemplars(decision) if callable(exemplars) else exemplars, does=_reply.words(decision), tells=_reply.told(decision),
        source_name=source_names(npc, store, world))                                         # (f827)
    wage = {"wage_minute": store.meta.minutes, "wage_task": decision.answer.offers_work.task if decision.answer.offers_work else ""}
    said = generate(
        "npc_conversation", prompts.SPEAK_SYSTEM, prompt, contracts.NPCSpeech, temperature=0.8, max_tokens=config.PROSE_MAX_TOKENS,
        validation_context={**wage, "known": known, "recent": b.recent, "last": npc.said[-1] if npc.said else "", "given_also": list(given_also),
                            "kit": voices.kit_of(npc.speech), "house": set(house), "worn": list(worn), "uncontracted_ok": _plain_ok(npc)},
        relaxed_context={**wage, "known": known},
    )
    ans = decision.answer
    npc = speaker
    partings.remember(npc, player_text, said.speech)
    by = {c.id: c for c in decision.candidates}
    revealed = [i for i in decision.shares if i in by and by[i].kind in ("lore", "clue") and carries(said.speech, by[i].text)]
    named = bool(re.search(rf"(?<![A-Za-z]){re.escape(npc.name.split()[0])}(?![a-z])", said.speech))   # by the words, whatever was read
    step, seen = apply_answer(npc, store, ans, who, player_text, decision.intent, named, said.speech, aloud, face=face)
    store.save_npc(npc)
    console.debug(f"{npc.name}: intent={decision.intent} trust {seen.trust} ({step:+d}) reveals={revealed} remember={ans.remember!r}")
    made = contracts.NPCReplyPromised if getattr(ans, "ASKS_PROMISE", False) else NPCReply
    return made.model_construct(speech=said.speech, gesture=said.gesture, intent=decision.intent, reveals=list(revealed), trust_change=ans.trust_change,
                                told_own_name=named, learned_player_name=ans.learned_name, remember=ans.remember, gives=ans.gives,
                                offers_work=ans.offers_work, offers_quest=ans.offers_quest, journal_note=ans.journal_note,
                                they_promised=ans.they_promised), revealed


def decide(npc: NPC, store: CampaignStore, world: World, convo: list[tuple[str, str]], player_text: str, stance: str, decision, who: str,
           pronoun: str = "", promised: bool = False, story=None, fair=None, sells: list[str] = (), face: str = ""):
    """(f725) The reading of the line before they speak (docs/design/28_phase4_plan.md A3): one small call for what only reading
    it can settle, given the engine's decision so far (the move, what they would share), its answer written into the decision
    after the engine's checks (engine/reply.py take). story, fair: the scene's rules of what may be given and of an honest offer
    of work. (f726) It is given what they remember of this character and what they sell, and writes the journal note when one
    is due. When the model's reading fails, the engine's own candidates are the whole decision (fallback), and they speak all
    the same."""
    from engine import memory as _memory
    from engine import reply as _reply
    from llm import contracts
    G = _reply.R["decide"]
    could, forced = _reply.offered(decision), _reply.must(decision)
    free = [c.id for c in could if c.id not in forced]
    most = min(len(free), _reply.most(decision.move))
    prompt = prompts.decide_request(npc, world.places[npc.location], convo[-int(G["lines"]):], player_text, stance, _reply.says(decision.move),
                                    could, most, list(decision.given), who=who, work=_offered(store, npc, who, face), pronoun=pronoun,
                                    promised=promised, forced=forced, sells=list(sells),
                                    memories=prompts.memories(npc, store.meta.minutes, int(G["memories"]), keep=lambda m: _memory.of(m, who),
                                                              facing=who, source_name=source_names(npc, store, world)),     # (f827)
                                    now=store.meta.minutes,
                                    note=decision.note)
    try:
        got = generate("npc_decide", prompts.DECIDE_SYSTEM, prompt, contracts.decision_contract(free, most, promised, bool(decision.note)),
                       temperature=float(G["temperature"]), max_tokens=int(G["max_tokens"]))
    except LLMError as e:                                   # only the model's failure: a replay's parting (an Interrupt) passes through
        console.debug(f"{npc.name}: the reading of the line failed ({str(e)[:80]}); the engine's candidates stand")
        return _reply.fallback(decision, contracts.NPCAnswer(to=who))
    return _reply.take(decision, got, who, story, fair)


def apply_answer(npc: NPC, store: CampaignStore, ans, who: str, words: str, intent: str, told_own_name: bool, speech: str,
                 said: str | None = None, *, face: str = "", earlier: list[str] = ()):
    """(f487) What one reply means for one character `who`, the one commit path of NPCReply (its one block) and NPCReplyMany (a block
    each): their trust, their meeting, the name they gave in their own words, when they last spoke, the names the speech mentioned to
    them, what they promised, what to remember of them. Returns (the trust step, their view). (f825) said: the words said aloud, ""
    when none: the claims (a name given, a promise, what they were told) are read from them alone; None, `words` are what was said. (f1055) earlier: what they
    said before in this talk, for an answer to what this person asked is often read a line late."""
    import types as _types
    from engine import regard, trust as _trust
    observed = face or who
    step = _trust.after_talk(npc, _types.SimpleNamespace(intent=intent, trust_change=ans.trust_change), clock.day(store.meta.minutes), observed,
                             store.meta.minutes)                                      # (f362) the engine moves trust from what happened
    seen = regard.of(npc, observed)
    if step:
        from engine import canon
        canon.journal("trust", who, npc.id, f"{npc.name}'s trust moved {step:+d} to {seen.trust}", step=step, trust=seen.trust)

    seen = regard.meet(npc, observed, store.meta.minutes)
    if told_own_name:
        regard.own(npc, who).name_known = True
    heard = words if said is None else said                 # (f825) a claim is the player's only in the words said aloud
    claimed = (ans.learned_name or "").strip()
    if len(claimed) > 1 and re.search(rf"(?<!\w){re.escape(claimed.lower())}(?!\w)", (heard or "").lower()):      # (f1166) a letter of a guessing game is no name
        seen.knows_as, seen.knows_as_source = claimed, "self"
        from engine import memory                            # (f482) what they were told, by whom: a claim, never a fact
        memory.keep(npc, f"{{them}} told me their name is {claimed}.", day=clock.day(store.meta.minutes), turn=store.meta.turn, kind="told",
                    subject=observed, source=observed, about=f"name:{observed}", minute=store.meta.minutes)
    elif claimed:
        console.debug(f"ignored name '{claimed}': the player never said it")

    seen.last_talk_at = store.meta.minutes                   # (f382) when they last spoke: the next talk, long after, is a return
    for name in note_mentions(npc, speech, store, who):
        console.debug(f"{npc.name} named {name}: noted as heard of")
    if said is not None and not said.strip():               # (f825) nothing said: nothing promised or told
        return step, seen
    if (ans.they_promised or "").strip():                   # (f486, G4) a promise made to them in words: theirs to remember, a claim
        from engine import memory
        memory.keep(npc, f"{{them}} promised me: {ans.they_promised.strip()}", day=clock.day(store.meta.minutes), turn=store.meta.turn,
                    kind="promise_heard", subject=observed, source=observed, minute=store.meta.minutes, importance=2)
    if (ans.remember or "").strip():                        # (f482) what this talk gave them to keep: what they were told, by whom
        from engine import memory
        memory.keep(npc, ans.remember.strip(), day=clock.day(store.meta.minutes), turn=store.meta.turn, kind="told", subject=observed,
                    source=observed, minute=store.meta.minutes)
    from npc import unasked                                 # (f1055) what they answered of what this person asked them, and that question closed
    if (question := unasked.open_to(seen, store.meta.minutes)) and (kept := unasked.answered(ans.they_answered, heard, *earlier)):
        seen.answers, seen.asked = {**seen.answers, question["id"]: {"words": kept, "minute": store.meta.minutes}}, {}
    return step, seen


def told_in(voice, reply) -> list[str]:
    """(f1094) What they know of their own that a reply told, by id: what its words hold, whoever picked it. (f1104) What they have words of their
    own for, or brought up, is told when it is those words that were said."""
    from npc import unasked
    if not voice:
        return []
    aloud, brought = unasked.spoken(reply.speech), dict([voice.brings])
    own = [i for i in reply.reveals if reply.passage and i not in voice.marks and (i in voice.says or i in brought)]
    knew = dict(voice.know)                                  # (f1133) said in words of their own, it is told by what it is
    answers = [voice.marks[i] for i in reply.reveals if i in voice.marks]      # (f1155) the same words tell two things: it is the one they answered with
    shared = lambda ways: any(unasked.holds_it(aloud, {*ways} & {*mine}) for mine in answers)
    return [*(i for i in own if any(unasked.told_so(aloud, x) for x in (voice.says.get(i), brought.get(i), knew.get(i)) if x)), *(i for i, ways in voice.marks.items() if unasked.holds_it(aloud, ways) and (i in reply.reveals or not shared(ways) or unasked.holds_it(aloud, {*ways}.difference(*answers))))]


def converse_many(npc: NPC, store: CampaignStore, world: World, catalog: TraitCatalog, convo: list[tuple[str, str]], speakers: list,
                  extra: list[str] = (), truth_text: str = "", known=frozenset(), stance: str = "", rng: random.Random | None = None,
                  worn: list[str] = (), house=(), wares: list[str] | None = None, pronouns: dict | None = None, given_also: list[str] = (),
                  exemplars: str = ""):
    """(f487) Two or more characters to one townsperson in one line: `speakers` is [(character id, how they are known, their words)].
    What is said aloud comes once; each character has a block of what it means for them (NPCReplyMany), committed through the one path
    (apply_answer) against each one's own view. One speaker is converse() as ever. With brief.yaml many_addressees: flat_each, one
    NPCReply per speaker in order instead (the named fallback, chosen from the night's measure). Returns (reply, revealed) for one call,
    or a list of them for flat_each."""
    from engine import brief, regard
    if len(speakers) < 2:
        cid, _label, words = speakers[0]
        return converse(npc, store, world, catalog, convo, words, extra, truth_text, known, stance, rng, worn, house, wares, who=cid,
                        pronoun=(pronouns or {}).get(cid, ""), given_also=given_also, exemplars=exemplars)
    if brief.rules().get("many_addressees", "one_call") == "flat_each":
        return [converse(npc, store, world, catalog, convo, words, extra, truth_text, known, stance, rng, worn, house, wares, who=cid,
                         pronoun=(pronouns or {}).get(cid, ""), given_also=given_also, exemplars=exemplars) for cid, _label, words in speakers]
    ids = [cid for cid, _, _ in speakers]
    words = {cid: w for cid, _, w in speakers}
    said = " ".join(f'{label} ({cid}): "{w}"' for cid, label, w in speakers)
    block = ("THE ONES YOU ARE TALKING WITH (give each one block in answers, by their id): "
             + "; ".join(f"{cid}: {label}, {prompts.trust_words(regard.of(npc, cid).trust)}"
                         + (f", speak of them as {(pronouns or {}).get(cid)}" if (pronouns or {}).get(cid) else "") for cid, label, _ in speakers))
    promised = brief.promised(*words.values())               # (f493) the blocks' promise field only when a line may make one
    prompt, facts, recent = _request(npc, store, world, catalog, convo, said, list(extra) + [block], truth_text, stance, rng, worn, wares,
                                     ids[0], (pronouns or {}).get(ids[0], ""), promised, exemplars)
    from engine import voices
    from llm import contracts
    reply = generate(
        "npc_conversation", prompts.CONVERSATION_SYSTEM, prompt, contracts.many_reply(ids, promised), temperature=0.8,
        max_tokens=config.PROSE_MAX_TOKENS,
        validation_context={"known": known, "recent": recent, "last": npc.said[-1] if npc.said else "", "given_also": list(given_also),
                            "kit": voices.kit_of(npc.speech), "house": set(house), "worn": list(worn), "to": ids, "words": words,
                            "uncontracted_ok": _plain_ok(npc)},                                                                   # (f714)
        relaxed_context={"known": known, "to": ids, "words": words},
    )
    from engine import partings
    partings.remember(npc, said, reply.speech)
    by_id = {f.id: f for f in facts}
    revealed = [r for r in reply.reveals if r in by_id and carries(reply.speech, by_id[r].text)]   # (f997) the one rule
    for ans in sorted(reply.answers, key=lambda a: ids.index(a.to)):     # in the order they spoke
        apply_answer(npc, store, ans, ans.to, words[ans.to], reply.intent, reply.told_own_name, reply.speech)
    store.save_npc(npc)
    return reply, revealed


def manner(npc: NPC, catalog: TraitCatalog, store: CampaignStore) -> str:
    """How someone comes across from a distance, from their traits. Rolls traits for older saves that lack them."""
    if not npc.traits:
        assign_traits(npc, catalog, npc_rng(store.meta.seed, npc.id))
        if store.writable():
            store.save_npc(npc)
        else:
            store.save_npc_later(npc)                     # (f470) read during the understanding, outside any operation: the next operation saves it
    return ", ".join(t.replace("_", " ") for t in npc.traits)


PARTING = re.compile(
    r"\b(good ?bye|farewell|good (day|night|morning|evening|luck|journey)|fare ye well|fare thee well|safe (travels|journey|road)|"
    r"take care|be (off|gone)|off with you|go (away|on with you)|begone|leave me|let me be|leave it be|get (out|lost|away)|"
    r"(i|we)('ve| have)? (got|have|must|need to|gotta) (work|go|be)|i('m| am) (busy|leaving|going)|must be (going|off)|"
    r"(see|catch) you|until next|till next|that('s| is) (all|enough)|enough (of|talk)|no more|nothing more to (say|add)|"
    r"don't (bother|waste)|stop (bothering|pestering)|piss off|shove off|walk away|and now,? if you|if you('ll| will) excuse me|excuse me)\b",
    re.IGNORECASE)


def has_parting(speech: str) -> bool:
    """Whether what an NPC said actually ends the talk: a goodbye, an excuse, a flat dismissal. Nobody walks off in silence."""
    return bool(PARTING.search(speech))
