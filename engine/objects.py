"""(f592) Things in the world as saved entities (docs/design/05 section 5.2; data/rules/objects.yaml).

A thing a ruling makes for an attempt is an entity of kind `object` (lifecycle in data/rules/lifecycles.yaml), ref
`object:<place>:<slug>`, lying at its place (`here`), carried by a character (`carried`, the owner its id), hidden or broken where it
lies; destroyed or gone, its row is deleted. The place keeps its words as a mark while it lies there.
Its tags (cover, heavy, flammable, ...) are read from the words of its name and what it is (heavy and climbable from its name alone,
f1014), so a ruling can be checked against what a thing can do. Unowned things the world made are capped per place and fade when nobody touches them; carried ones are capped per
character. Every function takes the character's id, never the one player.
"""
from __future__ import annotations

import random
import re
from pathlib import Path

import config
from core import yamlio
from core.models import Entity
from engine import entities

O = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "objects.yaml").read_text(encoding="utf-8"))
LYING = ("here", "broken")                     # what can be seen where it lies (a hidden thing is found first)
_STOP = {"the", "a", "an", "of", "some", "my", "that", "this", "it", "up", "pick", "take", "grab", "lift", "and", "to", "from"}


def _words(text: str) -> set[str]:
    return {w.rstrip("s") if len(w) > 3 else w for w in re.findall(r"[a-z]+", (text or "").lower()) if w not in _STOP}


def _own_words(name: str) -> str:
    """(f839) A name with its possessors dropped: "the miller's boy" is a boy."""
    return re.sub("[a-z]+['\u2019]s\\b", " ", (name or "").lower())


def _head(name: str) -> str:
    """(f839) The word a name is a name of: its last word, or its last before a join ("a breastplate of steel" is a breastplate),
    unless that word is a measure (objects.yaml name_measures): then the last word before the next join ("a bottle of wine from the
    cellar" is wine)."""
    joins = set(O.get("name_joins") or ())
    measures = {w for m in O.get("name_measures") or () for w in _words(m)}
    said = [w for w in re.findall(r"[a-z]+", _own_words(name)) if w not in _STOP or w in joins]
    parts, part = [], []
    for w in said:
        if w in joins and part:
            parts.append(part)
            part = []
        elif w not in joins:
            part.append(w)
    parts += [part] if part else []
    if not parts:
        return ""
    word = parts[0][-1]
    if next(iter(_words(word)), "") in measures and len(parts) > 1:
        word = parts[1][-1]
    return next(iter(_words(word)), "")


def same_thing(a: str, b: str, head: bool = True) -> bool:
    """(f839) Whether two names are one thing, by the game's own words (_words): every word of the shorter is among the longer's, and
    (head) both name the same kind of thing ("the breastplate" is "a steel breastplate"; "steel ingot", "steel" and "sword belt" are
    not). head=False for a person's own name, where "Bea" is "Bea Lockhope". Stricter than find(), which takes one shared word."""
    x, y = _words(_own_words(a)), _words(_own_words(b))
    small, big = (x, y) if len(x) <= len(y) else (y, x)
    return bool(small) and small <= big and (not head or _head(a) == _head(b))


def needs_failed_item(tried: str, needed: str) -> bool:
    """(c102) Failing to take a filled vessel also fails to obtain the vessel itself."""
    if same_thing(tried, needed):
        return True
    outer, of, contents = " ".join(_own_words(tried).split()).partition(" of ")
    if not of or not contents or "of" in _own_words(needed).split():
        return False
    kind = _head(outer)
    if kind not in O["tags"]["container"] and kind not in O["name_vessels"]:
        return False
    return same_thing(outer, needed)


def tags_for(name: str, what: str = "") -> list[str]:
    """What a thing can be used as or for, by the words of its name and what it is (objects.yaml tags)."""
    named = set(O.get("of_the_name") or ())                # (f1014) what it is, never where the sentence says it lies
    own, said = _words(name), _words(f"{name} {what}")
    return [t for t, ws in (O.get("tags") or {}).items() if (own if t in named else said) & {w.rstrip("s") for w in ws}]


_COUNTS = r"(?:the|a|an|some|one|two|three|four|five|six|several|a few|a pair of|\d+)"


def name_of(name: str) -> str:
    """'the' and what the thing is, with the article or count it came with taken off: 'some salt' is 'the salt'."""
    bare = re.sub(rf"^(?:{_COUNTS}\s+)+", "", (name or "").strip(), flags=re.I).strip()
    return f"the {bare}" if bare else "the thing"


def nothing_named(name: str) -> bool:
    """(f1019) Whether no thing is left of a name once its count and article are off."""
    return not _words(name) or re.fullmatch(rf"(?:{_COUNTS}(?:\s+|$))+", name.strip(), re.I) is not None


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", re.sub(r"^(the|a|an|some)\s+", "", (name or "").strip().lower())).strip("_")[:40] or "thing"


def make(store, place: str, name: str, what: str = "", made_by: str = "ruled", minute: int = 0, part: str = "", owner: str = "",
         mark: str = "") -> Entity:
    """A thing, kept where it lies; a second of the same name at the same place gets its own ref. Unowned ones past the place's cap go,
    the oldest untouched first. `mark`: the words the place keeps of it (its marks), taken off when it leaves."""
    with store.transaction():
        base = f"object:{place}:{_slug(name_of(name))}"
        ref, n = base, 1
        while store.load_entity(ref) is not None:
            n += 1
            ref = f"{base}:{n}"
        name = name_of(name)
        e = entities.begin(store, "object", ref, name, minute, place=place, owner=owner,
                           data={"what": (what or "").strip(), "tags": tags_for(name, what), "made_by": made_by, "part": part,
                                 "touched": minute, "how": made_by, "mark": mark,
                                 "instance": store.next_object_incarnation()})
        if getattr(store, "contract_pilot", False):
            from engine import physical_placement
            physical_placement.initialize_item(store, e)
            if "physical_item" in e.data:
                e.data["physical_item"]["birth"] = "native"
                # (c209) A room-wide mark would disclose a loose object's position outside the viewer's reach.
                _unmark(store, e)
                store.save_entity(e)
        trim(store, place, minute, keep=ref)
        return store.load_entity(ref) or e


def station_offcut(store, place, minute, stock):
    stations = sorted(place.stations.keys() & stock.keys())
    if not stations:
        return
    with store.transaction():
        state = store.load_place(place.id)
        if state.workshop_offcut_born:
            return
        rng = random.Random(f"{store.meta.seed}:{place.id}:workshop")
        row = rng.choice(stock[rng.choice(stations)])
        state.workshop_offcut_born = True
        store.save_place(state)
        make(store, place.id, row["name"], row["what"], made_by="workshop", minute=minute)


def _unmark(store, e) -> None:
    """A thing gone from where it was made takes its words off that place, so no passage tells it lying there still; words another
    thing lying there shares stay."""
    mark, place = e.data.get("mark", ""), e.place
    e.data["mark"] = ""
    if not mark or not place:
        return
    if any(o.ref != e.ref and (o.data.get("mark") or "").lower() == mark.lower() for o in here(store, place)):
        return
    st = store.load_place(place)
    kept = [m for m in st.marks if m.lower() != mark.lower()]
    if kept != st.marks:
        st.marks = kept
        store.save_place(st)


def lying_unmarked(store, place: str, now: int | None = None, *, viewer=None) -> list[str]:
    """The things lying at a place that its marks do not tell (set down there, or their words since dropped from the place), as the
    narrator is given them."""
    marks = {m.lower() for m in store.load_place(place).marks}
    from engine import markers
    out = []
    for e in here(store, place, now):
        if "physical_item" in e.data:
            from engine import physical_placement
            if viewer is not None and physical_placement.item_here(viewer, viewer.acting, e):
                position = physical_placement.observed(store, e)
                appearance = e.data.get("what") if e.data["physical_item"].get("birth") == "native" else ""
                out.append(" ".join(filter(None, (position, appearance))))
            continue
        condition = condition_of(e)
        if (e.data.get("mark") or "").lower() in marks and not (config.LODGING_AGREEMENTS and condition or e.data.get("configured")):
            continue
        if markers.enabled() and markers.visible(store, e, now or 0):
            appearance = e.data.get("what") if e.data.get("configured") else ""
            out.append(" ".join(filter(None, (markers.description(e, ""), appearance))))
        else:
            out.append(e.name + (f" ({condition})" if condition else "") + (f": {e.data['what']}" if e.data.get("what") else ""))
    return out


def configure(store, e, previous: str, old_value: str, new_value: str, minute: int) -> str:
    """Replace one attested setting in the public appearance of this same object (c162)."""
    if (not old_value or not new_value or e.data.get("what") != previous or previous.count(old_value) != 1
            or old_value.casefold() == new_value.casefold()):
        return ""
    appearance = previous.replace(old_value, new_value, 1)
    if previous in (e.data.get("mark") or ""):
        _unmark(store, e)
    e.data.update(what=appearance, configured=True, touched=minute)
    store.save_entity(e)
    return appearance


def condition_of(e) -> str:
    """The visible condition of a thing follows its actual changes, including a repair that still holds (c155)."""
    if e.state == "broken":
        return "broken"
    return e.data.get("condition", "") if config.LODGING_AGREEMENTS else ""


def _faded(e, now: int) -> bool:
    return (not e.owner and e.data.get("made_by") != "authored"
            and now - int(e.data.get("touched", e.since)) >= int(O["fade_days"]) * 1440)


def here(store, place: str, now: int | None = None) -> list[Entity]:
    """The things lying at a place that can be seen, oldest first; with `now`, never one that has faded (trim takes its row later)."""
    rows = store.find_entities(kind="object", state=LYING, place=place)
    return [e for e in rows if not _faded(e, now)] if now is not None else rows


def within_reach(ws, actor_id):
    """A mounted object's supporting room limits what this actor can see on the ground (c201)."""
    from engine import physical_placement
    return [e for e in here(ws.store, ws.player_of(actor_id).location, ws.minutes)
            if "physical_item" not in e.data or physical_placement.item_here(ws, actor_id, e)]


def carried(store, cid: str) -> list[Entity]:
    """The things a character carries that are no item of the pack."""
    return store.find_entities(kind="object", state="carried", owner=cid)


def find(things: list, phrase: str):
    """The thing a phrase means among these, by the words of its name, then of what it is; None when none is meant."""
    words = _words(phrase)
    if not words:
        return None
    best, score = None, 0
    for e in things:
        own, said = _words(e.name), _words(e.data.get("what", ""))
        s = 3 * len(words & own) + len(words & said - own)
        if s > score:
            best, score = e, s
    return best if score >= 3 else None


def _lifted(store, e, to: str) -> None:
    """A thing leaves where it lies for a hand or a fact's keeping: its words come off the place, and that it was broken stays with it."""
    displace(store, e, to)
    _unmark(store, e)
    if config.LODGING_AGREEMENTS and e.state == "broken":
        e.data["condition"] = "broken"


def heavy(e) -> bool:
    """Too heavy to be moved from where it lies."""
    return "heavy" in e.data.get("tags", [])


def take(store, e, cid: str, minute: int) -> str:
    """A character picks a thing up: '' when carried, else why not ('heavy', 'full')."""
    if heavy(e):
        return "heavy"
    if len(carried(store, cid)) >= int(O["carried_most"]):
        return "full"
    _lifted(store, e, "carried")
    e.owner = cid
    if "physical_item" in e.data:
        from engine import physical_placement
        physical_placement._set(e, "hand")
    e.data["touched"] = minute
    entities.move(store, e, "carried", minute, "picked up")
    return ""


def keep(store, e, holder: str, place: str, minute: int) -> None:
    """(f1001) A thing carried, or lying here (f1008), stays as part of what stands here (engine/lasting.py): the fact holds it, and it is
    neither in a hand nor lying about, so it is not picked up, trimmed or faded until the fact lets it go."""
    _lifted(store, e, "kept")
    e.owner, e.place = holder, place
    e.data["touched"] = minute
    entities.move(store, e, "kept", minute, "left as part of what stands here")


def hand_on(store, e, holder: str, place: str) -> None:
    """(f1001) A kept thing goes from one standing fact to another."""
    if e.state != "kept":
        raise ValueError(f"{e.ref} is {e.state}, not kept")
    e.owner, e.place = holder, place
    store.save_entity(e)


def drop(store, e, place: str, minute: int) -> None:
    """A character sets a thing down where they stand: it lies there, nobody's (the cap and the fading apply to it again)."""
    displace(store, e)
    if "physical_item" in e.data and getattr(store, "contract_pilot", False) and e.owner:
        from engine import actor
        live = actor.current().player
        holder = live if live and live.character.id == e.owner else store.load_player(e.owner)
        e.data["part"] = holder.spot if holder and holder.location == place else ""
    e.owner, e.place = "", place
    e.data["touched"] = minute
    entities.move(store, e, "here", minute, "set down")
    if config.LODGING_AGREEMENTS and e.data.get("condition") == "broken":
        entities.move(store, e, "broken", minute, "set down")
    trim(store, place, minute, keep=e.ref)


def change(store, e, to: str, minute: int, why: str = "", *, actor_id: str = "", effect: str = ""):
    """A thing broken, hidden, found or destroyed, as its lifecycle allows (ValueError when it does not; picking up is take()).
    Destroyed or gone, its row is deleted: nothing of it is left to find."""
    if to == "carried":
        raise ValueError("a thing is carried by take(), which names who carries it")
    if to not in (entities.L["object"].get("moves") or {}).get(e.state, []):
        raise ValueError(f"an object cannot go from {e.state} to {to}")
    before = e.state
    if config.LODGING_AGREEMENTS:
        if to == "broken":
            e.data["condition"] = "broken"
        elif before == "broken" and to == "here":
            if effect == "mended":
                e.data["condition"] = "mended"
            else:
                e.data.pop("condition", None)
    displace(store, e, to)
    if to in ("gone", "destroyed"):
        _unmark(store, e)
    e.data["touched"] = minute
    entities.move(store, e, to, minute, why)
    if entities.final(e):
        if config.LODGING_AGREEMENTS and e.data.get("incarnation"):
            from scenes import lodging_agreement
            cause = "faded" if to == "gone" and why == "faded" else to
            lodging_agreement.release_object(store, e.ref, e.data["incarnation"], cause, minute)
        store.delete_entity(e.ref)
    if config.LODGING_AGREEMENTS and actor_id and effect and e.data.get("incarnation"):
        from engine import object_work
        return object_work._record(actor_id, e, before, effect)


def trim(store, place: str, minute: int, *, keep: str = "") -> int:
    """Unowned, unauthored things at a place: those untouched past fade_days go, then the oldest untouched past per_place. Returns how
    many went."""
    rows = [e for e in store.find_entities(kind="object", state=("here", "hidden", "broken"), place=place)
            if not e.owner and e.data.get("made_by") != "authored"]
    # (c269) Count the object just placed against the cap while protecting it for this trim.
    others = [e for e in rows if e.ref != keep]
    gone = [e for e in others if _faded(e, minute)]
    oldest = sorted((e for e in others if e not in gone), key=lambda e: (int(e.data.get("touched", e.since)), e.ref))
    gone += oldest[:max(0, len(rows) - len(gone) - int(O["per_place"]))]
    for e in gone:
        change(store, e, "gone", minute, "faded")
    return len(gone)


def displace(store, e, to: str = "elsewhere") -> None:
    """A sign ceases to mark its spot when the sign or its anchor is displaced (c151), and what stands on a thing ends when it is moved
    (f1003). `to`: the state it is on its way to, or "elsewhere" in the same place."""
    from engine import lasting
    lasting.thing_moved(store, e, to)
    e.data.pop("placement", None)
    if "physical_item" in e.data:
        from engine import physical_placement
        physical_placement.displaced(e)
    for other in here(store, e.place):
        if (other.data.get("placement") or {}).get("anchor") == e.ref:
            other.data.pop("placement")
            store.save_entity(other)


def problems() -> list[str]:
    """(f592) objects.yaml's shape: tags as lists of words, the caps whole numbers above 0, and the lifecycle's states the code uses."""
    bad = []
    words = O.get("marker_words") or {}
    if type(O.get("marker_relations")) is not bool or any(
            not isinstance(words.get(k), list) or not words[k] or not all(isinstance(w, str) and w for w in words[k])
            for k in ("place", "relations", "postures", "fixtures")):
        bad.append("objects.yaml marker_relations needs a switch and marker_words needs placement and landmark vocabulary")
    from string import Formatter
    for key in ("absent_anchor", "absent_item", "ambiguous", "immovable", "full", "failed", "placed", "visible", "yours", "none", "unconfirmed"):
        line = (O.get("marker_text") or {}).get(key)
        required = {"name", "position"} if key in ("placed", "visible", "yours") else set()
        try:
            if not isinstance(line, str) or not line or {k for _, k, _, _ in Formatter().parse(line) if k is not None} != required:
                raise ValueError
        except ValueError:
            bad.append(f"objects.yaml marker_text.{key}: needs a line with fields {sorted(required)}")
    for t, ws in (O.get("tags") or {}).items():
        if not (isinstance(ws, list) and ws and all(isinstance(w, str) and w for w in ws)):
            bad.append(f"objects.yaml tags.{t}: needs a list of words")
    of_name = O.get("of_the_name")
    if not isinstance(of_name, list) or not all(isinstance(t, str) and t in (O.get("tags") or {}) for t in of_name):
        bad.append("objects.yaml of_the_name: needs a list of tags from tags")
    for k in ("per_place", "carried_most", "fade_days"):
        v = O.get(k)
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"objects.yaml {k}: needs a whole number above 0")
    for k in ("name_joins", "name_measures", "name_vessels"):
        J = O.get(k)
        if not (isinstance(J, list) and J and all(isinstance(w, str) and re.fullmatch(r"[a-z]+", w) for w in J)):
            bad.append(f"objects.yaml {k}: needs a list of plain words")
    if "heavy" not in (O.get("tags") or {}):
        bad.append("objects.yaml tags: needs 'heavy' (a heavy thing is never carried off)")
    spec = entities.L.get("object") or {}
    need = {"here", "carried", "kept", "hidden", "broken", "destroyed", "gone"}
    if not need <= set(spec.get("states") or ()):
        bad.append(f"lifecycles.yaml object: needs the states {sorted(need)}")
    return bad
