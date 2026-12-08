"""(f394) The parts of a place: where a player can go inside it (data/rules/features.yaml; GOAL.md: a world of places, not stages).

A wild place used to be a stage set: its description named "a second beach of glowing tidepools behind the first chamber" and "the dry
chamber", and Bumbo Claat walked to both and found walls the narrator made up, because nothing in the game knew they were there. A part
of a place is now a registry entity (kind feature, ref feature:<place>:<slug>): a name, a kind, what is there (`what`), the parts it
links to, how deep it lies, when it is open (the tide), and what it holds, rolled by the engine once, seeded.

Where parts come from, most authoritative first: the place's own list (places.yaml `features:`); the templates, which give a wild place
without one its first parts on the first visit; growth, a part at a time outward from where the player stands, when they go further in;
and adoption, when a passage of the narrator names one, or the player goes to one a place like this would have. Budgets keep the pace.
The player stands at a part (PlayerState.spot); everything here is the engine's, the model only tells it."""
from __future__ import annotations

from contextlib import nullcontext

import random
import re
from pathlib import Path
from string import Formatter

import config
import yaml
from core import yamlio

ROOT = Path(__file__).resolve().parent.parent
F = yamlio.safe_load((ROOT / "data" / "rules" / "features.yaml").read_text(encoding="utf-8"))
KIND_OF: dict[str, str] = {w: k for k, spec in F["kinds"].items() for w in spec["words"]}
PLAIN = set(F["plain"])
VERBAL_HEADS = set(F["verbal_heads"])
_HEADS = "|".join(re.escape(word) for word in sorted(KIND_OF, key=len, reverse=True))
_MENTION = re.compile(rf"\b(?=(?P<article>(?:the|an?)\s+)?(?P<name>(?:[a-z][a-z'-]*[ \t]+){{1,2}}?(?P<head>{_HEADS}))\b)", re.I)
_PLACE_GOVERNOR = re.compile(r"\b(?:at|by|on|in|inside|into|across|along|around|behind|beside|beyond|past|through|towards?|under|beneath|"
                             r"above|below|over|near|between|from|to|cross(?:ed)?|enter(?:ed)?|reach(?:ed)?|notice[ds]?|discover(?:ed)?)\s+$", re.I)
_AFTER_NOUN = set(("above across after against ahead along among and around as at before behind below beneath beside between beyond "
                   "by down from here in inside into near next of on or out outside over past that there through to toward towards under "
                   "until up upon when where which while with within").split())
_PLACE_PREDICATE = re.compile(r"(?:are|is|was|were|has|have|had|can|could|may|might|will|would|stood|lay|rose|ran|led|fed|"
                              r"(?:stand|lie|rise|run|lead|feed|wind|flow|open|join|pour|tumble|spill|roar|thunder|sparkle|gleam)s?)\Z")
STOP = {"the", "a", "an", "of", "to", "in", "into", "at", "on", "by", "from", "and", "toward", "towards", "back", "over", "through",
        "go", "walk", "head", "move", "darkest", "deepest", "furthest", "far", "pocket", "end", "edge", "threshold", "mouth", "part",
        "corner", "this", "that", "there", "here", "its", "their", "with", "where", "which", "some", "other", "you", "your", "we", "our"}
DEEPER = re.compile(r"\b(deeper|further|farther|inner|inside|on in|further in|beyond|the back of|explore|explore further|go on|keep going)\b", re.I)
NATURAL = {"coast", "cave", "ruin", "hollow", "grove", "spring", "shrine", "overlook", "ford", "camp", "wilds", "forest", "swamp", "mine",
           "hills", "mountain", "lake", "river", "marsh", "moor", "wood", "woods", "beach", "valley", "pass", "glade", "barrow", "crypt"}


def leaving(text: str, place) -> bool:
    """'beyond the caves', 'outside the wood', 'away from here': the words are about somewhere other than this place."""
    words = [w for w in re.findall(r"[a-z]+", place.name.lower()) if w not in STOP and len(w) >= 3] + ["here", "this place", "it"]
    plain = [w for w in PLAIN if w in place.name.lower() or w in ("cave", "caves", "wood", "woods")]
    names = "|".join(re.escape(w) for w in words + plain)
    return bool(re.search(rf"\b(beyond|outside|past|away from|out of|leave|leaving|elsewhere than)\s+(the\s+)?({names})\b", (text or "").lower()))


def ref_of(place_id: str, slug: str) -> str:
    return f"feature:{place_id}:{slug}"


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower().removeprefix("the ")).strip("_")[:40] or "part"


def walked_to(place) -> bool:
    """(f812) Whether a move goes to a known part of this place before anything else: everywhere but a road or a dungeon, which keep
    their own rules of movement."""
    return place is not None and place.type not in ("road", "dungeon")


def grows_here(place) -> bool:
    """Whether a place is made of parts: anything wild, or with its own list; never a town or a building in one."""
    if not walked_to(place):
        return False
    return bool(place.features) or bool(place.danger) or place.type in NATURAL or (place.biome not in (None, "urban") and not place.parent
                                                                                       and place.type not in ("town", "city", "village"))


def here(store, place_id: str) -> list:
    return [e for e in store.find_entities(kind="feature", place=place_id) if e.state != "gone"]


def depth(e) -> int:
    return int(e.data.get("depth", 0))


def observation(entity, actor_id: str) -> dict | None:
    """The actor's own inspection of this physical source, including exactly what they read."""
    return (entity.data.get("observations") or {}).get(actor_id)


def tracks_observations(entity) -> bool:
    # (c157) An enrolled source keeps its readers separate if the pilot is switched off.
    return config.INVESTIGATION_EVIDENCE or "observations" in entity.data


def can_observe(entity, actor_id: str) -> bool:
    if not entity.data.get("clue") or "confidence_source" in entity.data:
        return False
    if tracks_observations(entity):
        return observation(entity, actor_id) is None
    return not entity.data.get("read")


def can_read(entity, actor_id: str) -> bool:
    """An enrolled clue can be inspected again without another discovery."""
    if "confidence_source" in entity.data:
        return False
    return can_observe(entity, actor_id) or bool(entity.data.get("clue") and observation(entity, actor_id))


def record_of(source, record) -> bool:
    """Both ends of a witness's permission must identify the same physical record."""
    if not source or not record or source.kind != "feature" or record.kind != "feature" or record.state in ("unseen", "gone"):
        return False
    issuer = source.data.get("interview_contact")
    terms = source.data.get("confidence")
    account = record.data.get("private_account")
    return bool(source.ref != record.ref and isinstance(issuer, str) and issuer.strip() and record.name.strip()
                and isinstance(terms, dict) and terms.get("record_ref") == record.ref
                and record.data.get("confidence_source") == source.ref and record.data.get("account_by") == issuer
                and isinstance(account, str) and account.strip() and not record.data.get("clue"))


def has_record_access(row, contact, record_ref, minute):
    grant = row.get("record_access")
    return bool(record_ref and isinstance(grant, dict) and grant.get("contact") == contact
                and grant.get("record_ref") == record_ref and type(grant.get("minute")) is int
                and 0 <= grant["minute"] <= minute)


def account_line(reading: dict) -> str:
    return f"{reading['by']}: {reading['text']}"


def clue_target(entity, seek: str, local_search, clue_names) -> str:
    """Distinguish a general search here from an inspection of something this particular feature holds."""
    from engine.relevance import stem

    def terms(text):
        # (c157) Plural action nouns such as carvings carry two endings.
        return {stem(stem(w)) for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP}

    target = terms(seek)
    nearby = terms(" ".join(local_search))
    if seek.strip().lower() in local_search or (target and target <= nearby):
        return "spot"
    source = " ".join([entity.name, entity.data.get("what", ""), entity.data.get("clue", ""), *entity.data.get("tags", []),
                       *F["kinds"]["marks"]["words"], *clue_names])
    return "clue" if target and target <= terms(source) | nearby else ""


def journal_clues(store, actor_id: str, minute: int):
    """A legacy journal belonged to the original save slot. Its undated entries cannot prove who inspected them."""
    from storage.playerstable import FIRST
    primary_id = None
    for entity in store.find_entities(kind="feature"):
        if "confidence_source" in entity.data or "readings" in entity.data:
            if saved := entity.data.get("readings", {}).get(actor_id):
                # (c158) The attribution, name, place and words are those the reader actually saw.
                yield entity.model_copy(update={"name": saved["name"], "place": saved["place"]}), account_line(saved)
            continue
        if acquired := observation(entity, actor_id):
            yield entity, acquired["text"]
        elif entity.data.get("read") and entity.data.get("clue"):
            if primary_id is None:
                primary_id = store.load_player(FIRST).character.id
            if actor_id == primary_id:
                yield entity, entity.data["clue"].replace("{low_tide}", low_tide_text(minute))


# ---------- the tide

def tide(minutes: int) -> tuple[str, int]:
    """('low' | 'high', minutes until it turns)."""
    T = F["tide"]
    phase = (minutes - T["first_high"]) % T["period"]
    mid = T["period"] / 2
    if abs(phase - mid) <= T["low_half_width"]:
        return "low", int(mid + T["low_half_width"] - phase)
    until = (mid - T["low_half_width"] - phase) if phase < mid else (T["period"] - phase + mid - T["low_half_width"])
    return "high", int(until)


def low_tide_text(minutes: int) -> str:
    """When the water is next out, in plain words: 'from about 10 in the morning until about 3 in the afternoon'."""
    from engine import clock
    state, until = tide(minutes)
    start = minutes if state == "low" else minutes + until
    end = start + (until if state == "low" else 2 * F["tide"]["low_half_width"])

    def at(m: int) -> str:
        h = (m // 60) % 24
        return f"about {h % 12 or 12} {'in the morning' if h < 12 else 'in the afternoon' if h < 18 else 'at night'}"
    return ("now, until " + at(end)) if state == "low" else f"from {at(start)} until {at(end)}"


def now_of(e, minutes: int) -> dict[str, int]:
    """(f395) What an attempt has made of this part that still holds: {state: until} (0: until something undoes it)."""
    return {k: int(u) for k, u in (e.data.get("now") or {}).items() if k in F["becomes"] and (not u or int(u) > minutes)}


def change_description(e, becomes):
    shown = (F["becomes"].get(becomes) or {}).get("shows") or becomes
    return f"{e.name[0].upper() + e.name[1:]} is {shown} now"


def change_said(e, becomes: str, lasting: bool) -> str:
    """(f891) A change's row say, in the past (features.yaml said; closing an operable part, closing's): true after the change is over."""
    spec = F["becomes"].get(becomes)
    said = (spec["said"] if spec else F["closing"]["said"]).format(name=e.name)
    return said[:1].upper() + said[1:] + (", to last a while" if lasting else "") + "."


def change(ws, e, becomes: str, degree: str = "success", *, minutes: int | None = None, opening=None) -> str:
    """(f395) A part made different by an attempt (features.yaml becomes): kept on the part, told on the turn. The line told, or ''."""
    from engine import ledger
    spec = F["becomes"].get(becomes)
    closing = bool(e and becomes == "closed" and operable(e) and "physical_support" in e.data)
    if e is None or spec is None and not closing:
        return ""
    operating = closing or becomes == "opened" and operable(e)
    said = change_description(e, becomes)
    mechanical = None
    if operating:
        # (c183) Moving an operable panel never removes a bar, a collapse or another cause of obstruction.
        from engine import actor, operation, registered_opening
        op = operation.current()
        if (not op or not isinstance(opening, registered_opening.Opening) or not opening.authorized
                or (op.actor, op.text, op.revision_seen, e.ref) != (opening.actor, opening.source, opening.revision, opening.ref)
                or actor.actor_of(ws).character_id != opening.actor or not registered_opening.reachable(ws, opening.actor, e)
                or e.data["operable"]["position"] != ("open" if closing else "closed") or not obstruction(e, ws.minutes)[0]):
            return ""
        setting = "closed" if closing else "open"
        e.data["operable"] = {"initial_description": e.data.get("what", ""), **e.data["operable"], "position": setting}
        e.data["what"] = said + "."
        if "physical_support" in e.data:
            from engine import physical_placement
            mechanical = physical_placement.motion(ws, e, setting)
    now = dict(e.data.get("now") or {}) if operating else {
        k: u for k, u in (e.data.get("now") or {}).items() if k not in spec.get("undoes", []) and k != becomes}
    hours = ((spec or {}).get("hours", 0) if minutes is None else minutes / 60) / (2 if degree == "partial" else 1)
    if (spec or {}).get("shows"):
        now[becomes] = int(ws.minutes + hours * 60) if hours else 0
    e.data["now"] = now
    ws.store.save_entity(e)
    lasting = bool((spec or {}).get("shows") and hours)
    moved = " " + mechanical["text"] if mechanical and mechanical["text"] else ""
    said += (", for a while" if lasting else "") + "." + moved
    # (f891) the row's say is past; the present words returned are also a player line, the act's brief and the part's look
    ledger.add("changed", ref=e.ref, name=e.name, to=becomes, say=change_said(e, becomes, lasting) + moved,
               **({"actor": opening.actor} if operating else {"of": ws.acting}))
    return said


def operable(e):
    data = e.data.get("operable")
    return (isinstance(data, dict) and data.get("position") in {"open", "closed"}
            and data.get("motion") in {"lift", "swing", "slide"})


def obstruction(e, minutes: int, said: bool = False) -> tuple[bool, str]:
    for k, until in now_of(e, minutes).items():
        if F["becomes"][k].get("shuts"):
            from engine import clock
            if said:                                # (f891) the row's say: as it was, no span counted from a moment the reader cannot see
                way = F["becomes"][k]["said"].format(name=f"the way to {e.name}")      # (f891) the state's own past words
                return False, way[:1].upper() + way[1:] + "."
            return False, (f"The way to {e.name} is {F['becomes'][k]['shows']}"
                           + (f"; it should be passable again in about {clock.describe_duration(max(15, round((until - minutes) / 15) * 15))}." if until else "."))
    if e.data.get("open") == "low_tide":
        state, until = tide(minutes)
        if state == "high":
            from engine import clock
            if said:
                return False, f"The tide was in over the way to {e.name}."
            return False, (f"The tide is in over the way to {e.name}; the water should be out again in about "
                           f"{clock.describe_duration(max(15, round(until / 15) * 15))}.")
    return True, ""


def open_now(e, minutes: int, said: bool = False) -> tuple[bool, str]:
    """Whether the way to this part is open now; when not, why and when it opens, in the world's words. said: why, as the turn's record
    keeps it, in the past (f891)."""
    clear, reason = obstruction(e, minutes, said)
    if clear and operable(e) and e.data["operable"]["position"] == "closed":
        if said:                                    # (f891) closing's own past words, from data
            way = F["closing"]["said"].format(name=f"the way to {e.name}")
            return False, way[:1].upper() + way[1:] + "."
        return False, f"The way to {e.name} is closed."
    return clear, reason


# ---------- what a part holds

def roll_holds(world, store, place, kind: str, rng: random.Random, want: str = "") -> dict:
    """What a new part holds, by weight: a safe place grows no lairs or hazards; a lair is one of the place's own creatures."""
    from engine import encounters
    weights = dict(F["holds"])
    if not place.danger:
        weights.pop("lair", None); weights.pop("hazard", None)
    pick = want or rng.choices(list(weights), weights=list(weights.values()))[0]
    if pick == "lair":
        roster = encounters.ensure_roster(store, world, place.id) if place.danger else []
        if not roster:
            return {"holds": "none"}
        return {"holds": "lair", "creature": rng.choice(roster)}
    if pick == "cache":
        return {"holds": "cache", "sign": rng.choice(F["caches"])}
    if pick == "clue":
        return {"holds": "clue", "clue": rng.choice(F["clues"])}
    if pick == "hazard":
        h = rng.choice(F["hazards"])
        return {"holds": "hazard", "hazard": h["what"], "check": h["check"], "cost": h["cost"]}
    if pick == "resource":
        from engine import inventory
        goods = [g.id for g in inventory.GOODS.values() if place.biome and place.biome in (g.grows_in or [])]
        return {"holds": "resource", "good": rng.choice(goods)} if goods else {"holds": "none"}
    return {"holds": "none"}


# ---------- making parts

def register(ws, place_id: str, name: str, kind: str, what: str, state: str, origin: str, depth_: int = 0, links: list | None = None,
             extra: dict | None = None, rng: random.Random | None = None):
    """A part, kept: in the registry, in its first state, published. What it holds is rolled now unless the spec says."""
    from engine import entities, ledger
    place = ws.world.places[place_id]
    with ws.store.transaction() if getattr(ws.store, "contract_pilot", False) else nullcontext():
        ref = ref_of(place_id, slug(name))
        old = ws.store.load_entity(ref)
        if old is not None:
            return old
        rng = rng or random.Random(f"{ws.store.meta.seed}:{ref}")
        data = {"kind": kind, "what": what, "depth": depth_, "links": list(links or []), "origin": origin, "made": ws.minutes}
        data.update(extra or {})
        for k, v in roll_holds(ws.world, ws.store, place, kind, rng, want=data.get("holds", "")).items():
            data.setdefault(k, v)                                     # what the place's own list says is kept; the roll fills the rest
        e = entities.begin(ws.store, "feature", ref, name, ws.minutes, place=place_id, data=data)
        if getattr(ws.store, "contract_pilot", False) and operable(e):
            from engine import physical_placement
            mechanic = e.data["operable"]
            faces = physical_placement.RULES["native_faces"]
            physical_placement.initialize_support(ws.store, e, mechanic.get("site", e.ref),
                                                  moving=mechanic.get("moving", faces["moving"]),
                                                  frame=mechanic.get("frame", faces["frame"]))
            ws.store.save_entity(e)
        if state != "unseen":
            e = entities.move(ws.store, e, state, ws.minutes, origin)
        for other in data["links"]:                                    # a link goes both ways
            o = ws.store.load_entity(other)
            if o is not None and ref not in o.data.get("links", []):
                o.data["links"] = o.data.get("links", []) + [ref]
                ws.store.save_entity(o)
        if origin not in ("authored", "first_visit"):
            ledger.add("made", ref=ref, name=name, how=origin, of=ws.acting, say=f"{name} became a real part of {place.name}: {what}")
        return e


def ensure(ws, place_id: str) -> None:
    """A place's parts, made once: its own list, or the templates' first few for a wild place without one."""
    place = ws.world.places.get(place_id)
    if place and getattr(ws.store, "contract_pilot", False):
        from engine import objects, physical_placement
        objects.station_offcut(ws.store, place, ws.minutes, physical_placement.RULES["station_offcuts"])
        templates = physical_placement.RULES["interior_closures"].get(place.type)
        if templates and not place.features:
            # (c209) The building owns its seeded closure independently of any objects that players bring.
            rng = random.Random(f"{ws.store.meta.seed}:{place_id}:storage")
            row = rng.choice(templates)
            mechanic = dict(position="closed", motion=row["motion"], moving=row["moving"], frame=row["frame"], site="")
            register(ws, place_id, row["name"], "chamber", "", "known", "authored", depth_=1,
                     extra=dict(operable=mechanic, holds="none"))
            return
    if not grows_here(place) or here(ws.store, place_id):
        return
    if place.features:
        refs = {spec["id"]: ref_of(place_id, slug(spec["name"])) for spec in place.features}
        for spec in place.features:
            extra = {k: spec[k] for k in ("open", "clue", "tags", "entry", "operable") if k in spec}
            if spec.get("holds") or spec.get("entry"):
                extra["holds"] = spec.get("holds") or "none"          # the way in holds nothing unless the place says
            register(ws, place_id, spec["name"], spec["kind"], spec["what"], "known", "authored",
                     depth_=0 if spec.get("entry") else 1, links=[refs[l] for l in spec.get("links", []) if l in refs], extra=extra)
        return
    rng = random.Random(f"{ws.store.meta.seed}:{place_id}:first")
    entry = None
    for i in range(F["budget"]["first_visit"]):
        e = grow(ws, place_id, entry, rng, origin="first_visit", state="known" if i == 0 else "unseen")
        if e is None:
            break
        if i == 0:
            e.data["entry"] = True
            ws.store.save_entity(e)
            entry = e


def kinds_here(place) -> list[str]:
    return F["grows"].get(place.biome or "", F["grows"]["default"])


def room(ws, place_id: str) -> bool:
    """Whether the place may grow another part now: its whole budget, and its pace this hour."""
    have = here(ws.store, place_id)
    if len(have) >= F["budget"]["most"]:
        return False
    lately = [e for e in have if e.data.get("origin") not in ("authored", "first_visit") and ws.minutes - int(e.data.get("made", 0)) < 60]
    return len(lately) < F["budget"]["per_hour"]


def grow(ws, place_id: str, frm, rng: random.Random, origin: str = "grown", state: str = "known", deeper: bool = True):
    """A new part of the place, linked to `frm` and a step deeper: of a kind this place has, named for how it looks, holding what the
    engine rolls. None when the place is full or has grown its share this hour."""
    place = ws.world.places[place_id]
    if origin != "first_visit" and not room(ws, place_id):
        return None
    kinds = kinds_here(place)
    if deeper:
        kinds = [k for k in kinds if F["kinds"][k]["deeper"]] or kinds
    taken = {e.name for e in here(ws.store, place_id)}
    for _ in range(12):
        kind = rng.choice(kinds[:3] * 2 + kinds)                  # the first kinds listed are the likelier
        noun = F["kinds"][kind]["words"][0]
        name = f"the {rng.choice(F['looks'].get(kind, ['hidden']))} {noun}"
        if name not in taken:
            break
    else:
        return None
    d = depth(frm) + 1 if frm is not None else 0
    what = (f"A {name.removeprefix('the ')} {'further in, past ' + frm.name if frm is not None else 'at the edge of ' + place.name}.")
    return register(ws, place_id, name, kind, what, state, origin, depth_=d, links=[frm.ref] if frm is not None else [], rng=rng)


def adopt(ws, place_id: str, name: str, kind: str, origin: str, frm=None):
    """A part named into being (by the narrator, or by the player going to one a place like this would have): kept, within the budget.
    None when the place is full."""
    if not room(ws, place_id):
        return None
    frm = frm or spot_of(ws)
    what = f"{name[0].upper() + name[1:]}, part of {ws.world.places[place_id].name}."
    return register(ws, place_id, name, kind, what, "known", origin, depth_=depth(frm) + (1 if F["kinds"][kind]["deeper"] else 0) if frm else 1,
                    links=[frm.ref] if frm is not None else [])


# ---------- reading words

def named_part(phrase: str) -> tuple[str, str] | None:
    """('the rear tunnel', 'tunnel') for a phrase that names a part of a place by a kind's word with a word of its own before it; None for
    'the cave', 'the walls', a bare 'tunnel'."""
    words = re.findall(r"[a-z'-]+", (phrase or "").lower())
    for i in range(len(words) - 1, -1, -1):
        w = words[i]
        kind = KIND_OF.get(w)
        if not kind or w in PLAIN:
            continue
        mods = []
        for m in reversed(words[max(0, i - 2):i]):
            if m in STOP or m in KIND_OF or m in PLAIN or len(m) < 3:
                break
            mods.insert(0, m)
        if not mods:
            return None
        return "the " + " ".join(mods + [w]), kind
    return None


def narrated_parts(passage: str):
    """(c109) A destination phrase has a known role; a word embedded in a sentence needs evidence it heads a place name."""
    end = 0
    for match in _MENTION.finditer(passage):
        if match.start() < end:
            continue
        phrase = match["name"]
        proper = all(word[0].isupper() for word in phrase.split())
        if not match["article"] and not proper:
            continue
        named = named_part(phrase)
        if not named or named[0] != "the " + phrase.lower():
            continue
        if match["head"].lower() in VERBAL_HEADS and not proper:
            tail = passage[match.end("name"):match.end("name") + 40]
            following = re.match(r"[ \t]+([a-zA-Z'-]+)", tail)
            after = following[1].lower() if following else ""
            if not _PLACE_PREDICATE.fullmatch(after):
                if after and after not in _AFTER_NOUN:
                    continue
                governed = _PLACE_GOVERNOR.search(passage[max(0, match.start() - 20):match.start()])
                if not governed and phrase.lower().rsplit(" ", 1)[0] not in F["looks"].get(named[1], []):
                    continue
        end = match.end("name")
        yield named


def find(ws, phrase: str, place_id: str = ""):
    """The part of this place a phrase means, or None: by the words of its name, its kind's words breaking ties."""
    place_id = place_id or ws.player.location
    words = {w for w in re.findall(r"[a-z]+", (phrase or "").lower()) if w not in STOP and len(w) >= 3}
    if not words:
        return None
    best, score = None, 0
    for e in here(ws.store, place_id):
        own = {w for w in re.findall(r"[a-z]+", e.name.lower()) if w not in STOP}
        kind_words = set(F["kinds"].get(e.data.get("kind", ""), {}).get("words", []))
        tags = set(e.data.get("tags", []))
        said = {w for w in re.findall(r"[a-z]+", e.data.get("what", "").lower()) if len(w) >= 4 and w not in STOP}
        s = (3 * len(words & (own - kind_words)) + len(words & (own & kind_words)) + (1 if words & kind_words else 0)
             + 2 * len(words & tags) + len(words & said - own - tags))       # what it is and how it looks count too: 'the glowing pools'
        if s > score:
            best, score = e, s
    return best if score >= 3 or (best is not None and score >= 2 and len(words) <= 2) else None


def spot_of(ws):
    s = getattr(ws.player, "spot", "") or ""
    e = ws.store.load_entity(s) if s.startswith(f"feature:{ws.player.location}:") else None
    return e if e is not None and e.state != "gone" else None


def entry_of(ws, place_id: str):
    parts = here(ws.store, place_id)
    return next((e for e in parts if e.data.get("entry")), None) or next((e for e in parts if depth(e) == 0), None)


def at_entry(store, place, spot_ref):
    # (c200) A fixture at the landing cannot be touched from a different room in town.
    if not spot_ref:
        return True
    spot = store.load_entity(spot_ref)
    return bool(spot and spot.kind == "feature" and spot.place == place and spot.state != "gone" and spot.data.get("entry"))


# ---------- what writers are told

def lines(ws) -> list[str]:
    """The parts of this place the player knows, for the narrator and the interpreter: where they stand, what each is, what is closed."""
    at = spot_of(ws)
    out = []
    for e in sorted(here(ws.store, ws.player.location), key=depth):
        if e.state == "unseen" or not in_sight(ws, e):
            continue
        ok, why = open_now(e, ws.minutes)
        shows = [F["becomes"][k]["shows"] for k in now_of(e, ws.minutes) if F["becomes"][k].get("shows") and not F["becomes"][k].get("shuts")]
        what = e.data.get("what", "")
        if getattr(ws.store, "contract_pilot", False) and "physical_support" in e.data:
            from engine import physical_placement
            initial = e.data.get("operable", {}).get("initial_description", what)
            what = " ".join(filter(None, (initial, physical_placement.surface_description(e))))
        out.append(f"{e.name}{' (where the player stands)' if at is not None and e.ref == at.ref else ''}: {what}"
                   + (f" Now {', '.join(shows)}." if shows else "") + ("" if ok else f" Closed now: {why}"))
    return out


def in_sight(ws, e, who=None):
    if "physical_support" not in e.data:
        return True
    from engine import physical_placement
    return physical_placement.support_here(ws, who or ws.acting, e)


def offered(ws, place_id: str) -> list:
    """(f812) The parts of a place a character may be offered to go to, and the only ones an id resolves to: known, not gone; none
    on a road or in a dungeon, whose moves keep their own rules."""
    if not walked_to(ws.world.places.get(place_id)):
        return []
    return [e for e in here(ws.store, place_id) if e.state != "unseen" and in_sight(ws, e)]


def candidates(ws, parts=None) -> list[tuple[str, str]]:
    """(ref, label) of the parts of this place the player could go to, for the interpreter's PLACES."""
    if parts is None:
        parts = offered(ws, ws.player_of(ws.acting).location)
    return [(e.ref, f"{e.name} (a part of {ws.place.name})") for e in parts]


def reader_position(ws, actor_id, parts):
    """(c160) The character's present footing and personal leave, independent of any earlier account."""
    player = ws.player_of(actor_id)
    spot = next((p.name for p in parts if p.ref == player.spot), "")
    permissions = None
    for record in parts:
        ref = record.data.get("confidence_source")
        if not isinstance(ref, str) or not ref:
            continue
        source = ws.store.load_entity(ref)
        if record_of(source, record):
            if permissions is None:
                permissions = []
            holder = source.data["interview_contact"]
            if has_record_access(observation(source, actor_id) or {}, holder, record.ref, ws.minutes) and ws.store.npc_exists(holder):
                permissions.append(record.name)
    return spot, permissions


def resolve(ws, ref: str, place_id: str):
    """(f812) A part's id chosen from what was offered: (the part, "") when it is offered here, else (None, why not, in the player's
    words, features.yaml refused). An unseen part is not named, so as not to give it away."""
    e = next((x for x in offered(ws, place_id) if x.ref == ref), None)
    if e is not None:
        return e, ""
    x = ws.store.load_entity(ref)
    other = ws.world.places.get(x.place) if x is not None else None
    if x is None or x.kind != "feature" or x.state == "unseen":
        key = "unknown"
    elif x.state == "gone":
        key = "gone"
    else:
        key = "elsewhere" if x.place != place_id and other is not None else "unknown"
    from engine.names import cap_first
    return None, cap_first(F["refused"][key].format(name=x.name if x is not None else "", place=other.name if other is not None else ""))


def problems(world) -> list[str]:
    bad = [f"features.yaml verbal_heads: unknown feature word {word}" for word in sorted(VERBAL_HEADS - KIND_OF.keys())]
    for k, spec in F["becomes"].items():
        for u in spec.get("undoes", []):
            if u not in F["becomes"]:
                bad.append(f"features.yaml becomes {k}: undoes '{u}', which is not listed")
    for where, said in [*((f"becomes {k}", s.get("said")) for k, s in F["becomes"].items()), ("closing", (F.get("closing") or {}).get("said"))]:
        if not isinstance(said, str) or {f for _, f, _, _ in Formatter().parse(said) if f is not None} != {"name"}:   # (f891) the record's words
            bad.append(f"features.yaml {where}: needs a said that names {{name}} and nothing else: {said!r}")
    for k in F["kinds"]:
        if k not in F["looks"]:
            bad.append(f"features.yaml: kind '{k}' has no looks to name it by")
    for k in ("unknown", "gone", "elsewhere"):                     # (f812) every reason an offered id may not be gone to has its line
        said = (F.get("refused") or {}).get(k)
        if not isinstance(said, str) or not said.strip():
            bad.append(f"features.yaml refused: no line for '{k}'")
            continue
        try:
            said.format(name="x", place="y")
        except (KeyError, IndexError, ValueError):
            bad.append(f"features.yaml refused {k}: only {{name}} and {{place}} may be filled in: {said!r}")
    for biome, kinds in F["grows"].items():
        for k in kinds:
            if k not in F["kinds"]:
                bad.append(f"features.yaml grows {biome}: '{k}' is no kind")
    for p in world.places.values():
        ids = {s.get("id") for s in p.features}
        for s in p.features:
            for other, flags in s.get("walls", {}).items():
                if other == s.get("id") or other not in ids or not isinstance(flags, dict) or set(flags) - {"warded"} or not isinstance(flags.get("warded", False), bool):
                    bad.append(f"places.yaml {p.id}: invalid shared wall at {s.get('id')} toward {other}")
            if s.get("kind") not in F["kinds"]:
                bad.append(f"places.yaml {p.id}: part '{s.get('id')}' has no known kind ({s.get('kind')})")
            for l in s.get("links", []):
                if l not in ids:
                    bad.append(f"places.yaml {p.id}: part '{s.get('id')}' links to '{l}', which is not one of its parts")
            for k in s.get("now", []):
                if k not in F["becomes"]:
                    bad.append(f"places.yaml {p.id}: part '{s.get('id')}' starts '{k}', which features.yaml becomes does not list")
            if s.get("open") not in (None, "low_tide"):
                bad.append(f"places.yaml {p.id}: part '{s.get('id')}' opens at '{s.get('open')}', which the engine does not know")
    rule = F.get("chalk_door", {})
    if any(type(rule.get(k)) is not int or rule[k] < 1 for k in ("minutes", "cap")):
        bad.append("features.yaml chalk_door: minutes and cap must be positive whole numbers")
    if any(p.exterior_wall and not p.parent for p in world.places.values()):
        bad.append("places.yaml: an exterior wall needs an adjoining parent place")
    return bad
