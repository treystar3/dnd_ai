"""(f1001) What an act leaves standing (data/rules/lasting.yaml; the lifecycle `fact`): the one module that writes a standing fact.

A fact is one registry row: a sentence that is true of a part of a place, a loose thing, a person or the place itself (links.on), who
left it (owner), and the very things and coin that stay there as part of it. Things go in and out by engine/holding.py move, coin by
engine/purse.py move, so nothing is copied and nothing is made; what a fact holds is in no pack, hand or purse and binds every rule that
asks those by its absence. A fact stands exactly while its support is there: its last thing taken, it ends in that same operation.

What a fact lets go of goes to the place's heap: a fact with data.loose, one everyone sees and one for each set of characters who share
a secret. A heap never ends by age or count, counts toward no cap, and ends when it holds nothing. No count ends a fact that shuts a way
or reveals a secret. A fact on a person ends when they are gone from the world (person_gone, called by the one writer of their row),
and one on a loose thing when the thing is moved or destroyed (thing_moved, called where every mover of one passes).

The row's place column is where it stands, but for a fact on a person it is the person's own ref ("npc:<id>"), since it goes where they
go: ask place_of(). A secret fact is perceived by the characters in data.known alone. Nothing is kept on this module, and every writer
runs inside its caller's operation, so a failed one takes the fact, the things and the coin back together."""
from __future__ import annotations

import re
from pathlib import Path
from string import Formatter

from core import yamlio
from engine import entities, holding, hygiene, inventory, money, objects, operation, purse, results, streams

L = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "lasting.yaml").read_text(encoding="utf-8"))
REASONS = {
    "not_held": "a thing this character does not have on them or cannot move from here, or not so many of it",
    "coin": "more coin than their purse holds",
    "not_here": "the part, thing or person is not where this character is",
    "empty": "no sentence", "too_long": "a sentence past what_most",
    "dash": "a dash in it", "machinery": "an id, a code or another trace of the machinery in it",
    "gone": "the fact stands no more", "unknown": "a fact this character cannot perceive from here",
}
_CODES = re.compile(r"\b(?:[a-z]+:[a-z0-9_]+|[pcforsk]\d+(?:\.\d+)?)\b")          # a registry ref, or a code of a ruling's list


class Refused(ValueError):
    """What was asked cannot stand, and nothing was written; `reason` is a key of REASONS."""

    def __init__(self, reason: str, what: str = "") -> None:
        super().__init__(f"{REASONS[reason]}{': ' + what if what else ''}")
        self.reason = reason


def enabled() -> bool:
    return L["enabled"]


# ---------- readers: nothing is written

def standing(store, fact):
    """A fact, or a fact's ref, as it stands in the save now; None when it stands no more."""
    e = store.load_entity(getattr(fact, "ref", fact))
    return e if e is not None and e.kind == "fact" and e.state == "standing" else None


def place_of(store, fact) -> str:
    """Where a fact stands now: its place, or for a fact on a person, where they are."""
    if not fact.place.startswith("npc:"):
        return fact.place
    npc = fact.place.split(":", 1)[1]
    return (store.load_npc(npc).location if store.npc_exists(npc) else "") or fact.data["made_at"]


def refs(store, fact) -> list[holding.Ref]:
    """Everything a fact holds but its coin, whoever knows of it."""
    things = [e for r in fact.data["things"] if (e := store.load_entity(r)) is not None and e.owner == fact.ref]
    return holding.kept_refs(fact, things)


def _holds(fact) -> bool:
    return bool(fact.data["items"] or fact.data["things"] or fact.data["coin"])


def _bare(fact) -> bool:
    """Nobody would miss it: it holds nothing and shuts nothing."""
    return not _holds(fact) and not fact.data["shuts"]


def _owed(fact) -> bool:
    """(f1021) A word given in a talk (engine/said.py) that someone has still to keep: nothing owed ends by age."""
    return fact.data["source"].get("owes", "nobody") != "nobody"


def _loose(fact) -> bool:
    return bool(fact.data.get("loose"))


BOUNDS = ("faded", "folded")     # (f1026) why a fact ended by its age or a count, never by a deed: nobody is told it is over


def _aged(fact, minute: int) -> bool:
    return _bare(fact) and not fact.data["secret"] and not _owed(fact) and minute - fact.since >= L["fade_days"] * 1440


def _at(store, place: str, people=None, state: str = "standing") -> list:
    """The facts standing (or ended, `state`) at a place and on the people there (those named, else everyone whose place it is), oldest first."""
    ids = [r.id for r in store.npc_rows(location=place, gone=False)] if people is None else people
    return store.find_entities(kind="fact", state=state, place=(place, *(f"npc:{i}" for i in ids)))


def _private(fact) -> bool:
    """A fact for those who know of it alone: a secret, or (f1021) a word said, known to whoever was there to hear it."""
    return fact.data["secret"] or bool(fact.data["source"].get("said"))


def _known(fact, viewer_id: str) -> bool:
    return not _private(fact) or viewer_id in fact.data["known"]


def here(store, place: str, viewer_id: str, minute: int | None = None, people=None) -> list:
    """The facts standing at a place that this character perceives, oldest first; with `minute`, never one past its days (fade() ends
    its row later). `people`: who is in the room, by id, when the caller knows; else those whose place it is."""
    return [f for f in _at(store, place, people) if _known(f, viewer_id) and not (minute is not None and _aged(f, minute))]


def on(store, ref: str, place: str = "") -> list:
    """Every fact that stands on a part, a thing, a person or a place, oldest first. `place`: where that is, when the caller has it."""
    kind, _, rest = ref.partition(":")
    if not place:
        e = store.load_entity(ref) if kind in ("feature", "object") else None
        place = rest if kind == "place" else ref if kind == "npc" else e.place if e is not None else ""
    return [f for f in store.find_entities(kind="fact", state="standing", place=place) if f.links["on"] == ref]


def shuts(store, part_ref: str, viewer_id: str = "", place: str = ""):
    """The newest fact that shuts this part, or None. It is shut to everyone, whoever knows why; with `viewer_id`, the newest that this
    character knows of."""
    return next((f for f in reversed(on(store, part_ref, place)) if f.data["shuts"] and (not viewer_id or _known(f, viewer_id))), None)


def way_shut(store, part, viewer_id: str = "") -> str:
    """(f1003) Why the way to a part is shut by what stands on it, for features.obstruction; "" when nothing does (shuts)."""
    fact = shuts(store, part.ref, viewer_id, part.place)
    return L["refused"]["way_shut"].format(name=part.name, what=fact.data["what"]) if fact is not None else ""


def held(store, place: str, viewer_id: str, people=None) -> list[holding.Ref]:
    """The things facts here hold that this character knows of, as the store `kept` (holding.reach): from what they left themselves
    first, so that of two alike a character picks up their own (f1003)."""
    found = here(store, place, viewer_id, people=people)
    return [r for f in sorted(found, key=lambda f: f.owner != viewer_id) for r in refs(store, f)]


def eyes(store, lots) -> dict:
    """(f1003) Whose eyes a row about these lots is for, as its fields (holding.for_eyes): those who know every secret that holds one."""
    hiding = [f for ref in {r.place for r in lots if r.store == "kept"} if (f := standing(store, ref)) is not None and f.data["secret"]]
    known = set.intersection(*(set(f.data["known"]) for f in hiding)) if hiding else set()
    return {"visible_to": [f"character:{c}" for c in sorted(known)]} if hiding else {}


def coin_here(ws, viewer_id: str, words: str = ""):
    """(f1003) The fact holding coin here that these words mean, among those this character knows of, or None: the one that shares most
    words with them, then their own, then the oldest."""
    found = [f for f in here(ws.store, ws.player_of(viewer_id).location, viewer_id, people=_people(ws, viewer_id)) if f.data["coin"]]
    said = holding.words(words)
    shared = lambda f: len(said & holding.words(f"{f.name} {f.data['at']} {f.data['called']} {f.data['what']}"))
    return max(found, key=lambda f: (shared(f), f.owner == viewer_id), default=None)


def _people(ws, actor_id: str) -> dict:
    from engine import presence
    return {n.id: n for n in presence.people_for(ws, actor_id)}


def lines(ws, viewer_id: str, to: str) -> list[tuple[str, str, str]]:
    """What stands where this character is, for a "ruling", the "narrator" or a "speaker": (code, ref, one line of words), a shut way
    first, then the newest, as many as lasting.yaml shows them. A person speaking is told no secret, and not who left what."""
    W, found = L["words"], _perceives(ws, viewer_id)
    if to == "speaker":
        found = [f for f in found if not f.data["secret"]]
    out = []
    for i, f in enumerate(_shown(found, to), 1):
        name = _name(ws.store, f, viewer_id)
        where = ", ".join(x for x in (name if f.place.startswith("npc:") else "", f.data["at"]) if x) or name
        things = _held_words(ws.store, f)
        notes = [W["holds"].format(what=things)] if things else []
        notes += [W["shuts"]] if f.data["shuts"] else []
        notes += [W["secret"]] if f.data["secret"] else []
        said = spoken_to(ws, f, viewer_id, to)
        notes += [said] if said else [W["yours"]] if f.owner == viewer_id and to != "speaker" else []
        out.append((f"k{i}", f.ref, f"{where}: {f.data['what']}" + (f" [{'; '.join(notes)}]" if notes else "")))
    return out


def _perceives(ws, viewer_id: str) -> list:
    """(f1004) What stands where this character is and they know of, oldest first."""
    return here(ws.store, ws.player_of(viewer_id).location, viewer_id, ws.minutes, _people(ws, viewer_id))


def _shown(found: list, to: str) -> list:
    """(f1004) As many as lasting.yaml shows this reader, a shut way first, then the newest."""
    return sorted(reversed(found), key=lambda f: not f.data["shuts"])[:L["shown"][to]]


def spoken(ws, fact, whom: str, to: str, them: str = "", who: str = "") -> str:
    """(f1021) The record a word of a talk is: when it was said, and between whom and whom; "" for any other fact. `whom`: the person it is
    on, as this reader has them; `them`: the character who left it, "" for the reader's own (lasting.yaml spoken); `who` puts the time."""
    from engine import clock
    if not fact.data["source"].get("said"):
        return ""
    T = L["spoken"]
    return T["mark"].format(when=clock.ago(fact.since, ws.minutes, who), whom=whom, them=them or T[to])


def _them(fact, viewer_id: str, to: str) -> str:
    """(f1021) Whose talk it was, to a character: "" for their own. No character's name is another's to read."""
    return "" if fact.owner == viewer_id else L["spoken"]["other"].format(me=L["spoken"][to])


def spoken_to(ws, fact, viewer_id: str, to: str) -> str:
    """(f1021) spoken() for a character: in a ruling, or for the narrator or the reader of their line."""
    return spoken(ws, fact, _name(ws.store, fact, viewer_id), to, _them(fact, viewer_id, to))


def memory_of(fact, npc_id: str) -> str:
    """What a person who saw a fact made remembers of it ({them}: whoever did it, as they know them): a deed seen, or (f1021) a word heard."""
    T, on = L["spoken"], fact.links["on"] == f"npc:{npc_id}"
    line = T["talk" if on else "heard"] if fact.data["source"].get("said") else L["told"]["memory"]
    return line.format(them="{them}", what=fact.data["what"])


def _name(store, fact, viewer_id: str) -> str:
    """What a fact is on, as this character knows it: a person's name is not everyone's to read."""
    npc = fact.place.partition(":")[2] if fact.place.startswith("npc:") else ""
    return store.load_npc(npc).label(viewer_id) if npc and store.npc_exists(npc) else fact.name


def _named(store, fact) -> list[str]:
    """Everything a fact holds, in words."""
    things = [r.name if holding.is_loose(r) else inventory.label(r.thing) for r in refs(store, fact)]
    return things + ([money.words(fact.data["coin"])] if fact.data["coin"] else [])


def _held_words(store, fact) -> str:
    """(f1004) The same for whoever is told of it: so many by name and the rest by count, or "" when it holds nothing."""
    things, most = _named(store, fact), L["named_most"]
    return ", ".join([*things[:most], L["words"]["more"].format(n=len(things) - most)] if len(things) > most else things)


def _line(store, fact, whom: str, *marks: str, said: str = "") -> str:
    """(f1004) A fact in a request: its sentence, where it stands and what it holds; the heap, by its things first. `whom`: what it is on,
    as the one being told calls it. `said` (f1021): the record of a word said (spoken), in place of where it stands."""
    T, kind, at, things = L["told"], fact.links["on"].partition(":")[0], fact.data["at"], _held_words(store, fact)
    if _loose(fact):
        said = T["heap"].format(name=fact.name, things=things, what=fact.data["what"])
        parts = [said[:1].upper() + said[1:]]
    elif said:
        parts = [fact.data["what"], f"({said})"]
    else:
        way = "at"
        if kind == "npc":
            way, where = "borne", ", ".join(x for x in (whom, at) if x)
        elif at:
            way, where = "as_said" if at.split()[0].lower() in T["place_words"].split() else "at", at
        elif kind == "object":
            way, where = "borne", whom
        else:
            where = "" if kind == "place" else whom
        parts = [fact.data["what"], T[way].format(where=where) if where else "", f"({L['words']['holds'].format(what=things)})" if things else ""]
    return hygiene.undash(" ".join(x for x in (*parts, *marks) if x), count=False)


def _block(to: str, rows: list[str]) -> str:
    """(f1004) A request's block, a line for each fact; "" when there is none, so the request stays as it was."""
    return "".join([f"{L['told'][to]}:\n", *(f"  {row}\n" for row in rows)]) if rows else ""


def told(ws, viewer_id: str, to: str) -> str:
    """(f1004) The block of what stands where this character is, for the "narrator" or the "reader" of what they type. (f1026) The narrator is
    also told what ended here lately: their own earlier passage may still have it so."""
    hidden = L["told"]["hidden"] if to == "narrator" else ""
    over = _block("ended", _ended(ws, viewer_id)) if to == "narrator" and enabled() else ""
    return _block(to, [_line(ws.store, f, _name(ws.store, f, viewer_id), hidden if f.data["secret"] else "", said=spoken_to(ws, f, viewer_id, to))
                       for f in _shown(_perceives(ws, viewer_id), "narrator")]) + over


def _ended(ws, viewer_id: str) -> list[str]:
    """(f1026) What ended where this character is within the last hours, of the facts they knew while those stood (they left it, were there
    when it was left, or came upon it: `known`), newest first and each once, as it was told while it stood: never a heap's, a word said in
    a talk, one that stands here again, or one its age or a count ended."""
    place, people = ws.player_of(viewer_id).location, _people(ws, viewer_id)
    again = {f.data["what"] for f in _at(ws.store, place, people)}
    lately = [f for f in _at(ws.store, place, people, "ended") if viewer_id in f.data["known"] and not _loose(f) and f.data["what"] not in again
              and not f.data["source"].get("said") and f.history[-1][3] not in BOUNDS    # a word was still said; a bound is no deed
              and ws.minutes - f.since <= L["ended_told_hours"] * 60]                   # an ended row's `since` is the minute it ended
    return list(dict.fromkeys(_line(ws.store, f, _name(ws.store, f, viewer_id)) for f in sorted(reversed(lately), key=lambda f: -f.since)))[:L["ended_told"]]


def knowledge(fact):
    """(f1004) A fact as the truth layer holds one: open to all, or a secret or a word said to the people of the world who
    were there."""
    from engine import truth
    return truth.Fact("standing", fact.data["what"], frozenset(f"npc:{i}" for i in fact.data["seen"]) if _private(fact) else frozenset({"all"}),
                      id=fact.ref)


def memory_key(ref: str) -> str:
    """(f1004) What a memory of a fact is about; never the bare ref, whose "fact:" would make it a thing held to tell (memory.HELD)."""
    return f"lasting:{ref}"


def _did(ws, npc, fact, facing: str) -> tuple[str, bool]:
    """(f1004) The face this person saw make it ("" when they know of none), and whether that is the one in front of them (c122)."""
    from engine import public_identity
    state, key = public_identity.state_for(ws, facing), memory_key(fact.ref)
    did = next((m.subject for m in npc.memories if m.about == key), None)
    if did is None:                                                      # past the window their record carries
        did = "" if state is not None and state.public_persona else fact.owner
    return did, did == public_identity.visible_ref(state, facing)


def _saw(ws, npc, fact, facing: str) -> str:
    """(f1004) That this person saw it made, and by the one in front of them only when that is the face they saw do it."""
    if fact.data["source"].get("said") or npc.id not in fact.data["seen"]:
        return ""
    return L["told"]["saw" if _did(ws, npc, fact, facing)[1] else "saw_done"]


def _heard(ws, npc, fact, whom: str, facing: str) -> str:
    """(f1021) spoken() for a person of the world: the other one by the name they know that face by, and by none when they
    no longer know who it was."""
    from engine import regard
    T = L["spoken"]
    did, same = _did(ws, npc, fact, facing)
    them = "" if same else regard.of(npc, did).knows_as or T["other"].format(me=T["speaker"]) if did else T["someone"]
    return spoken(ws, fact, whom, "speaker", them, npc.id)


def told_person(ws, npc, facing: str) -> str:
    """(f1004) The block of what stands for a person of the world who is about to speak to the character `facing`: what truth.Viewer
    says they know of the facts on them, on the others there and at the place."""
    from engine import public_identity, truth
    beside = facing if public_identity.state_for(ws, facing) is not None else ws.acting   # one here by a sheet alone, no record yet (c122)
    people = {**_people(ws, beside), npc.id: npc}
    viewer = truth.viewer_for_npc(npc, ws.world)
    found = [f for f in _at(ws.store, ws.player_of(beside).location, people) if not _aged(f, ws.minutes) and viewer.sees(knowledge(f))]

    def whom(f) -> str:
        nid = f.links["on"].partition(":")[2] if f.links["on"].startswith("npc:") else ""
        if nid == npc.id:
            return L["told"]["you"]
        return people[nid].name or people[nid].label("") if nid in people else f.name     # as WHO IS HERE has them (truth.View.present_lines)
    return _block("speaker", [_line(ws.store, f, whom(f), _saw(ws, npc, f, facing), L["told"]["unseen"] if f.data["secret"] else "",
                                    said=_heard(ws, npc, f, whom(f), facing))
                              for f in _shown(found, "speaker")])


# ---------- the one writer

def sentence(text, need: bool = True) -> str:
    """Words a player could read, or Refused."""
    said = " ".join(str(text or "").split())
    if not said:
        if need:
            raise Refused("empty")
        return ""
    if len(said) > L["what_most"]:
        raise Refused("too_long", said[:40])
    if hygiene.DASH.search(said):
        raise Refused("dash", said)
    if _CODES.search(said) or hygiene.problem("", {"text": said}) != ("", ""):
        raise Refused("machinery", said)
    return said


def _anchor(ws, actor_id: str, ref: str, people: dict) -> tuple[str, str]:
    """(the place column, the name) of what a new fact is on: Refused unless it is where this character is."""
    store, place = ws.store, ws.player_of(actor_id).location
    kind, _, rest = str(ref or "").partition(":")
    if kind == "place" and rest == place:
        return place, ws.world.places[place].name if place in ws.world.places else L["words"]["this_place"]
    if kind == "npc" and rest in people:
        return ref, people[rest].label(actor_id)
    if kind in ("feature", "object"):
        e = store.load_entity(ref)
        if (e is not None and e.kind == kind and e.place == place
                and (e.state in objects.LYING if kind == "object" else e.state not in ("unseen", "gone"))):
            return place, e.name
    raise Refused("not_here", str(ref))


def _begin(store, minute: int, name: str, place: str, on: str, what: str, *, made_at: str, known: list, owner: str = "", secret: bool = False,
           **data):
    """The one builder of a fact's row, holding nothing yet."""
    ref = ""
    while not ref or store.load_entity(ref) is not None:                 # a reopened stream can repeat (c313)
        ref = f"fact:{streams.new_id(8, stream='facts')}"
    op = operation.current()
    source = {**data.pop("source", {}), "op": op.id if op is not None else ""}
    return entities.begin(store, "fact", ref, name, minute, place=place, owner=owner, links={"on": on}, data={
        "what": what, "at": "", "shuts": False, "secret": secret, "called": "", "rough": False, "items": [], "things": [], "coin": 0,
        "known": known, "seen": [], "made_at": made_at, **data, "source": source})


def leave(ws, actor_id: str, *, on: str, at: str, what: str, things=(), coin: int = 0, shuts: bool = False, secret: bool = False,
          called: str = "", rough: bool = False, source: dict | None = None,
          late: str = ""):
    """This character's act leaves something true of `on` ("feature:...", "object:...", "npc:<id>" or "place:<id>", where they are): the
    sentence `what`, in words `at` where, with the `things` that stay as part of it (holding.Refs of theirs worn, in the pack or in hand, a
    Ref's `n` how many of a stack; or lying here and light enough to move, f1008, and nobody else's) and `coin` copper from their purse. Refused, with
    nothing written, when any of it cannot stand.
    `source` keeps what the ruling said (reads, line); its `seen` names who saw it, else everyone present did. `late` (f1021): a line for the
    page, shown where it now is. Returns the fact."""
    holding.require_operation(ws, actor_id)
    store, me, people = ws.store, ws.player_of(actor_id), _people(ws, actor_id)
    source = dict(source or {})
    seen = source.pop("seen", None)
    what, at, called = sentence(what), sentence(at, need=False), sentence(called, need=False)
    place, name = _anchor(ws, actor_id, on, people)
    things = list(things)
    if len({holding.key(r) for r in things}) != len(things):
        raise Refused("not_held", "one thing named twice")
    for r in things:
        live = holding.unowned(ws, actor_id, r.id) if r.store == "lying" else holding.holds(ws, actor_id, r)
        if live is None or type(r.n) is not int or not 1 <= r.n <= live.n:
            raise Refused("not_held", r.name)
    if type(coin) is not int or coin < 0 or coin > me.character.coins:
        raise Refused("coin", str(coin))

    there = _characters(store, me.location) if source.get("said") or not secret else set()  # (f1021) they heard it; (f1026) or saw it left
    fact = _begin(store, ws.minutes, name, place, on, what, made_at=me.location, known=sorted({actor_id, *there}), owner=actor_id, secret=bool(secret),
                  at=at, shuts=bool(shuts), called=called, rough=bool(rough), seen=sorted(people) if seen is None else list(seen), source=source)
    eyes = holding.for_eyes(fact)
    results.result("changed", {"what": name}, of=actor_id, ref=fact.ref, say=what, carry=True, late=late, passage_only=not (things or coin or late), **eyes)
    for r in things:
        if holding.move(ws, actor_id, r, "kept", r.n, reach_to="none", fact=fact.ref).delivered != r.n:
            raise RuntimeError(f"{r.name} was held and did not move")      # checked above: the whole operation goes back
    if coin:
        fact = standing(store, fact)
        words = money.words(coin)
        purse.move(me.character, -coin, "put_by", facts={"what": words}, line=L["receipts"]["coin_left"].format(amount=words),
                   say=f"The player put by {words} at {name}.", own_receipt=True, **eyes)
        fact.data["coin"] = coin
        store.save_entity(fact)
        store.save_player(me)
    if place.startswith("npc:"):
        _cap(ws, actor_id, lambda: store.find_entities(kind="fact", state="standing", place=place), L["per_person"], fact.ref)
    fade(ws, actor_id, me.location, keep=fact.ref)
    _cap(ws, actor_id, lambda: [f for f in store.find_entities(kind="fact", state="standing", owner=actor_id) if _holds(f)],
         L["holding_most"], fact.ref)
    return standing(store, fact)


def _characters(store, place: str) -> set[str]:
    return {c.character.id for c in store.characters() if c.location == place}


def unheard(ws, actor_id: str, fact) -> tuple[list[str], list[str]]:
    """(f1021) Who is here now and does not know what was said: the characters at the place, and the people present, by id."""
    here_now = _characters(ws.store, ws.player_of(actor_id).location) | {actor_id}
    return sorted(here_now - set(fact.data["known"])), sorted(set(_people(ws, actor_id)) - set(fact.data["seen"]))


def heard_again(ws, actor_id: str, fact) -> None:
    """(f1021) What a fact holds is said again in the same words: whoever hears it now for the first time knows it too."""
    from engine.domain_events import HeardAgain, publish
    holding.require_operation(ws, actor_id)
    characters, people = unheard(ws, actor_id, fact)
    if characters or people:
        fact.data["known"], fact.data["seen"] = [*fact.data["known"], *characters], [*fact.data["seen"], *people]
        ws.store.save_entity(fact)
    if people:
        publish(HeardAgain(minute=ws.minutes, ref=fact.ref, heard=tuple(people)))


def _perceived(ws, actor_id: str, fact):
    live = standing(ws.store, fact)
    if live is None:
        raise Refused("gone")
    people = _people(ws, actor_id)
    if live.ref not in {f.ref for f in here(ws.store, ws.player_of(actor_id).location, actor_id, people=people)}:
        raise Refused("unknown")
    return live


def end(ws, actor_id: str, fact, *, things: str = "taken", why: str = "") -> list[dict]:
    """This character ends a fact they perceive here. What it holds goes to them ("taken": an item to the pack, a loose thing to the
    hand, coin to the purse) or lies there for anyone ("left", and what does not fit them): the place's open heap. That heap itself
    stands while it holds anything. Returns the rows it declared."""
    if things not in ("taken", "left"):
        raise ValueError(f"what a fact holds is taken or left, not {things!r}")
    op = holding.require_operation(ws, actor_id)
    fact, first = _perceived(ws, actor_id, fact), len(op.rows)
    if things == "taken":
        for r in refs(ws.store, fact):
            _take(ws, actor_id, r)
        fact = standing(ws.store, fact)
        if fact.data["coin"]:
            _take_coin(ws, actor_id, fact, fact.data["coin"])
    if _holds(fact) and _loose(fact) and not fact.data["secret"]:
        return op.rows[first:]
    _let_go(ws.store, actor_id, fact, why, ws.minutes, line="left", openly=True, sees=True)
    return op.rows[first:]


def take(ws, actor_id: str, fact, ref: holding.Ref) -> holding.Transfer:
    """One held thing taken out by this character, to the pack or the hand; the transfer says why when it was not ("heavy", "full",
    "no_room", "gone"). A fact that holds nothing after it ends in this same operation."""
    holding.require_operation(ws, actor_id)
    fact = _perceived(ws, actor_id, fact)
    if ref.place != fact.ref:
        return holding.Transfer(ref.n, why="gone")
    transfer = _take(ws, actor_id, ref)
    if transfer.delivered and not _holds(live := standing(ws.store, fact)):
        _finish(ws.store, actor_id, live, f"{ref.name} was taken", ws.minutes, told=True)
    return transfer


def take_coin(ws, actor_id: str, fact, amount: int | None = None) -> int:
    """(f1003) Coin taken out of a fact to this character's purse: as much as `amount`, else all of it. Returns how much. A fact that
    holds nothing after it ends in this same operation."""
    holding.require_operation(ws, actor_id)
    fact = _perceived(ws, actor_id, fact)
    coin = fact.data["coin"] if amount is None else min(amount, fact.data["coin"])
    if coin > 0:
        _take_coin(ws, actor_id, fact, coin)
        if not _holds(fact):
            _finish(ws.store, actor_id, fact, "the coin was taken", ws.minutes, told=True)
    return coin


def met(ws, actor_id: str, part):
    """(f1003) This character is stopped by what shuts a part, and so knows of it from now on, secret or not. Returns the fact, or None."""
    fact = shuts(ws.store, part.ref, place=part.place)
    if fact is not None and not _known(fact, actor_id):
        holding.require_operation(ws, actor_id)
        fact.data["known"].append(actor_id)
        ws.store.save_entity(fact)
    return fact


def fade(ws, actor_id: str, place: str, *, keep: str = "") -> list[dict]:
    """What no longer stands at a place this character is at, or has come to: a fact past its days, one on a part or a thing that is gone,
    and what is past the place's cap. leave() calls it, and every arrival (scenes/world.py enter). Returns the rows it declared."""
    store = ws.store
    if not (found := _at(store, place)):
        return []
    op = holding.require_operation(ws, actor_id)
    first = len(op.rows)
    for f in found:
        if _lost(store, f):
            _let_go(store, actor_id, f, "what it was on is gone", ws.minutes, line="folded", openly=False, sees=_sees(ws, actor_id, f))
        elif _aged(f, ws.minutes):
            _finish(store, actor_id, f, BOUNDS[0], ws.minutes, told=False)
        elif not _private(f) and not _loose(f) and actor_id not in f.data["known"]:     # (f1026) who has stood where it stands knows it: told when it ends
            f.data["known"].append(actor_id)
            store.save_entity(f)
    _cap(ws, actor_id, lambda: store.find_entities(kind="fact", state="standing", place=place), L["per_place"], keep)
    return op.rows[first:]


def person_gone(store, npc_id: str, last_place: str) -> None:
    """A person has left the world for good (storage/campaign.py save_npc, the one writer of their row): what stood on them ends, and what
    it held is in a heap where they last were, or where it was left on them. Told to the character acting, when it happens before them."""
    for f in store.find_entities(kind="fact", state="standing", place=f"npc:{npc_id}"):
        _support_gone(store, f, "the one it was on is gone", last_place or f.data["made_at"])


def thing_moved(store, thing, to: str) -> None:
    """(f1003) A loose thing is on its way to `to`, a state of its lifecycle, or "elsewhere" in the same place (engine/objects.py displace,
    which every mover of one passes): what stood on it ends, but for a thing that breaks, is mended or is found where it lies, and but for
    what this same operation left on a thing it also moved there, or put in a fact's keeping (f1008): that ends when it is taken out."""
    if to in objects.LYING:
        return
    op = operation.current()
    for f in on(store, thing.ref, thing.place):
        if not (to in ("elsewhere", "kept") and op is not None and f.data["source"]["op"] == op.id):
            _support_gone(store, f, "what it was on was moved or is gone", f.place)


def _support_gone(store, fact, why: str, place: str) -> None:
    """What a fact was on is there no more, whoever's doing that is. Told to the character acting, when it happens before them."""
    from engine import actor
    me = actor.current().player if operation.current() is not None else None
    _let_go(store, me.character.id if me else "", fact, why, store.meta.minutes, line="folded", openly=False,
            sees=bool(me) and me.location == place and _known(fact, me.character.id), place=place)


def _lost(store, fact) -> bool:
    """Whether the part or the loose thing a fact is on is there no more."""
    kind = fact.links["on"].partition(":")[0]
    if kind not in ("feature", "object"):
        return False
    e = store.load_entity(fact.links["on"])
    return e is None or (e.state == "gone" if kind == "feature" else e.place != fact.place or e.state not in (*objects.LYING, "kept"))


def _sees(ws, actor_id: str, fact) -> bool:
    place = ws.player_of(actor_id).location
    return fact.ref in {f.ref for f in here(ws.store, place, actor_id, people=_people(ws, actor_id))}


def _cap(ws, actor_id: str, rows, most: int, keep: str) -> None:
    """Past a count the oldest bare facts end, those no secret first; then the oldest that hold something are folded into the heap, and a
    word still owed (f1021) goes last of all. One
    that shuts a way, a heap and the fact just left are never touched, so a place can stand over its count by those alone."""
    found = [f for f in rows() if not _loose(f)]
    spare = [f for f in found if f.ref != keep and not f.data["shuts"]]
    spare.sort(key=lambda f: (_owed(f), _holds(f), f.data["secret"] and not _holds(f)))
    for f in spare[:max(0, len(found) - most)]:
        if _holds(f):
            _let_go(ws.store, actor_id, f, BOUNDS[1], ws.minutes, line="folded", openly=False, sees=_sees(ws, actor_id, f))
        else:
            _finish(ws.store, actor_id, f, BOUNDS[0], ws.minutes, told=False)


def _take(ws, actor_id: str, ref):
    to = "hand" if holding.is_loose(ref) else "pack"
    return holding.move(ws, actor_id, ref, to, ref.n, room=ws.pack_slots() if to == "pack" else None)


def _take_coin(ws, actor_id: str, fact, coin: int) -> None:
    words, me, mine = money.words(coin), ws.player_of(actor_id), fact.owner == actor_id     # (f1025) only the one who put it by takes it back
    purse.move(me.character, coin, "put_by", facts={"what": words}, line=L["receipts"]["coin_back" if mine else "coin_taken"].format(amount=words),
               say=f"The player took {'back ' if mine else ''}{words}.", own_receipt=True, **holding.for_eyes(fact))
    fact.data["coin"] -= coin
    ws.store.save_entity(fact)
    ws.store.save_player(me)


def _let_go(store, actor_id: str, fact, why: str, minute: int, *, line: str, openly: bool, sees: bool, place: str = "") -> None:
    """A fact ends and what it holds goes to the heap where it stood: everyone's when it was public or let go `openly`, else that of the
    same few who knew of it. `sees`: the acting character perceives it, and is told by the receipt `line`; nobody else is."""
    if _holds(fact):
        place, hidden = place or place_of(store, fact), fact.data["secret"] and not openly
        what, known = ", ".join(_named(store, fact)), sorted(fact.data["known"]) if hidden else []
        heap = next((f for f in store.find_entities(kind="fact", state="standing", place=place) if _loose(f) and f.ref != fact.ref
                     and f.data["secret"] == hidden and sorted(f.data["known"]) == known), None)
        if heap is None:
            H = L["heap"]
            heap = _begin(store, minute, H["name"], place, f"place:{place}", H["hidden" if hidden else "open"], made_at=place, known=known,
                          secret=hidden, loose=True)
        holding.pour(store, fact, heap)
        if sees:
            said = L["receipts"]["hidden" if hidden else line].format(what=what)
            results.result("left", {"what": what}, of=actor_id, cause=why, ref=heap.ref, line=said, say=said, carry=True, **holding.for_eyes(heap))
    _finish(store, actor_id, fact, why, minute, told=sees)


def _finish(store, actor_id: str, fact, why: str, minute: int, told: bool) -> None:
    """The row ends with its reason. Only the last few ended are kept."""
    if told and not _loose(fact):
        results.result("changed", {"what": _name(store, fact, actor_id)}, of=actor_id, ref=fact.ref, say=f"No longer so: {fact.data['what']}",
                       carry=True, cause=why, **holding.for_eyes(fact))
    entities.move(store, fact, "ended", minute, why)
    past = [f for f in store.find_entities(kind="fact", state="ended", place=fact.place) if f.ref != fact.ref]
    for old in sorted(past, key=lambda f: f.since)[:max(0, len(past) + 1 - L["ended_kept"])]:
        store.delete_entity(old.ref)


# ---------- the startup check

NUMBERS = ("what_most", "named_most", "per_place", "per_person", "holding_most", "ended_kept", "ended_told", "ended_told_hours", "fade_days", "seen_weight")
SHOWN = ("ruling", "narrator", "speaker")
FILLED = {"receipts": {"coin_left": {"amount"}, "coin_back": {"amount"}, "coin_taken": {"amount"}, "left": {"what"}, "folded": {"what"}, "hidden": {"what"},
                       "said": {"who", "what"}},
          "refused": {"way_shut": {"name", "what"}, "no_room": {"what"}},
          "heap": {"name": set(), "open": set(), "hidden": set()},
          "words": {"holds": {"what"}, "more": {"n"}, "shuts": set(), "secret": set(), "yours": set(), "this_place": set()},
          "spoken": {"mark": {"when", "whom", "them"}, "narrator": set(), "reader": set(), "ruling": set(), "speaker": set(), "other": {"me"}, "someone": set(),
                     "talk": {"them", "what"}, "heard": {"them", "what"}},
          "told": {"narrator": set(), "reader": set(), "speaker": set(), "at": {"where"}, "borne": {"where"}, "as_said": {"where"}, "place_words": set(),
                   "you": set(), "hidden": set(), "saw": set(), "saw_done": set(), "unseen": set(), "heap": {"name", "things", "what"}, "memory": {"them", "what"}, "ended": set()}}


def problems(D: dict | None = None) -> list[str]:
    """(engine/data_check.py) lasting.yaml's shape, and the lifecycle this module moves a fact through."""
    D = L if D is None else D
    whole = lambda v: type(v) is int and v > 0
    bad = [f"lasting.yaml {k}: is no key of it" for k in sorted(set(D) - {"enabled", "shown", "block_most", *NUMBERS, *FILLED})]
    if type(D.get("enabled")) is not bool:
        bad.append("lasting.yaml enabled: needs true or false")
    bad += [f"lasting.yaml {k}: needs a whole number above 0" for k in NUMBERS if not whole(D.get(k))]
    bad += [f"lasting.yaml shown.{k}: needs a whole number above 0" for k in SHOWN if not whole((D.get("shown") or {}).get(k))]
    for part, table in FILLED.items():
        for k, needs in table.items():
            line = (D.get(part) or {}).get(k)
            try:
                ok = isinstance(line, str) and line.strip() and not hygiene.DASH.search(line) \
                    and {f for _, f, _, _ in Formatter().parse(line) if f is not None} == needs
            except ValueError:
                ok = False
            if not ok:
                bad.append(f"lasting.yaml {part}.{k}: needs a line filled from {sorted(needs) or 'nothing'}, with no dash")
    if not bad and D["ended_told"] > D["ended_kept"]:
        bad.append("lasting.yaml ended_told: no more than ended_kept, whose rows it is read from")
    if not bad:                                                          # (f1004) a cap raised has its blocks' size looked at again
        for to, most in (("narrator", "narrator"), ("reader", "narrator"), ("speaker", "speaker")):
            need = len(D["told"][to]) + D["shown"][most] * 2 * D["what_most"]
            need += len(D["told"]["ended"]) + D["ended_told"] * D["what_most"] if to == "narrator" else 0
            given = (D.get("block_most") or {}).get(to)
            if not whole(given) or given < need:
                bad.append(f"lasting.yaml block_most.{to}: needs a whole number, at least the {need} characters its caps let sentences and places fill")
    spec = entities.L.get("fact") or {}
    if spec.get("start") != "standing" or spec.get("final") != ["ended"] or (spec.get("moves") or {}).get("standing") != ["ended"]:
        bad.append("lifecycles.yaml fact: begins standing and ends ended")
    return bad
