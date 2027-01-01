"""Resolve the lots reachable by one character and move the one selected."""
from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from itertools import chain
from string import Formatter

from core import paths, yamlio
from core.models import Entity, Item, KeyItem
from engine import actions, actor, features, inventory, items, objects, operation, refusals, results


SMALL = frozenset(objects._STOP | {"leave"})
DOWN_VERBS = ("put", "set", "lay")
_SITE_TERMS = (frozenset(objects.O["relation_words"]) | set(objects.O["name_joins"])
               | {"into", "onto", "inside", "outside", "underneath"}) - {"of", "from", "for", "to", "with", "without"}
_AT_SITE = re.compile(r"\b(?:" + "|".join(re.escape(term) for term in sorted(_SITE_TERMS, key=len, reverse=True)) + r")\b", re.I)
_EXCEPTION = re.compile(r"\b(?:except|but|not|without|keeping|other\s+than|apart\s+from|rather\s+than|instead\s+of)\b", re.I)
_LOT_CONTEXT = re.compile(r"\b(?:as|while|when|once|before|after|if|unless)\b", re.I)
# (f1176) "without wanting to drop it", "without letting it drop": the deed not done. A subject after "without" starts a deed of its own.
_RELUCTANT = re.compile(r"\bwithout\b(?:(?!\b(?:i|we)\b)[^,;.])*\b(?:to|letting(?:\s+[\w'-]+){1,3})\s+$", re.I)
IT = re.compile(r"\b(?:it|them)\b", re.I)
_ARTICLE = re.compile(r"^(?:the|an?)\s+", re.I)
_VAGUE = re.compile(r"\b(?:them|ones?|all|both|each|rest|others?|another|everything|something|anything|things?|lot|"
                    r"first|second|last|these|those|mine)\b", re.I)
STORES = ("hand", "pack", "worn", "key", "ground", "lying")
PAIRS = {("hand", "lying"): {"what"}, ("pack", "ground"): {"what", "days"}, ("lying", "hand"): {"what"},
         ("lying", "pack"): {"what"}, ("ground", "pack"): {"what"}}
REACHES = ("none", "same", "like")
_TABLE = yamlio.safe_load((paths.BUNDLE / "data/rules/moves.yaml").read_text(encoding="utf-8"))
_ROWS = _TABLE.get("moves") if isinstance(_TABLE, dict) else None
if not isinstance(_ROWS, list):
    _ROWS = []  # (c269) The startup check reports missing routes even when the table is absent.
MOVES = {(r["from"], r["to"]): r for r in _ROWS if isinstance(r, dict)
         and isinstance(r.get("from"), str) and isinstance(r.get("to"), str)}


def problems(rows=None) -> list[str]:
    bad, seen = [], set()
    for row in _ROWS if rows is None else rows:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in ("from", "to", "line")):
            bad.append("moves.yaml needs from, to and line as text")
            continue
        pair, line = (row["from"], row["to"]), row["line"]
        if pair not in PAIRS or pair in seen:
            bad.append(f"moves.yaml unknown or repeated route {pair}")
            continue
        seen.add(pair)
        try:
            fields = [(key, spec, conversion) for _, key, spec, conversion in Formatter().parse(line) if key is not None]
            if ({key for key, _, _ in fields} != PAIRS[pair] or any(spec or conv for _, spec, conv in fields)
                    or "—" in line or "–" in line):
                raise ValueError
        except ValueError:
            bad.append(f"moves.yaml invalid receipt for {pair}, expected {sorted(PAIRS[pair])}")
    return bad + [f"moves.yaml missing route {pair}" for pair in sorted(PAIRS.keys() - seen)]


@dataclass(frozen=True)
class Ref:
    """A lot's identity is its owner, store, place and id. The remaining fields describe the read."""
    owner: str
    store: str
    place: str
    id: str
    name: str = field(compare=False)
    extra: str = field(compare=False)
    n: int = field(compare=False)
    thing: Entity | Item | KeyItem = field(compare=False)
    slot: str = field(default="", compare=False)
    where: str = field(default="", compare=False)  # (f1178) The part of the place it lies at, by name; "" in the open.


@dataclass(frozen=True)
class Found:
    ref: Ref | None
    also: tuple[Ref, ...] = ()


@dataclass(frozen=True)
class Bound:
    ref: Ref | None = None
    also: tuple[Ref, ...] = ()
    how: str = "nothing"
    refusal: str = ""
    n: int = 0  # (f1177) How many a bare "it" or "them" means; 0 leaves it to the reader's count.


@dataclass(frozen=True)
class Said:
    """(c307) Only own words qualify a lot. A scoped prohibition can still veto a repaired reading."""
    text: str
    how: str
    negated: tuple[str, ...] = ()
    split_object: str | None = None
    line: str = ""  # (f928) For how "none": the object words of the pieces that carry the step's verb, or "" when the line holds an if, unless or holding-back word.
    held_back: bool = False  # (f930) The step's own words hold it back (a denial; a condition does not count), not a missing thing: pick 5.
    whole: str = field(default="", compare=False)  # (f1176) The line as typed.


@dataclass(frozen=True)
class Debit:
    owner: str
    store: str
    place: str
    id: str
    n: int


@dataclass(frozen=True)
class Credit(Debit):
    """The ID and increment at the destination."""


def key(x: Ref | Debit | Credit) -> tuple[str, str, str, str]:
    return x.owner, x.store, x.place, x.id


@dataclass(frozen=True)
class Transfer:
    asked: int
    delivered: int = 0
    debits: tuple[Debit, ...] = ()
    credits: tuple[Credit, ...] = ()
    things: tuple[Item | Entity, ...] = field(default=(), compare=False)
    why: str = ""
    rows: tuple[dict, ...] = field(default=(), compare=False)

    @property
    def status(self) -> str:
        if not self.delivered:
            return "none"
        return "all" if self.delivered == self.asked else "part"


def stem(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    key = inventory._stem(word)
    if len(key) >= 4 and key.endswith("ve"):
        return key[:-2] + "f"
    if len(key) >= 4 and key.endswith("ff"):
        return key[:-1]
    return key


def words(text: str | None) -> set[str]:
    keys = set()
    for word in re.findall(r"[a-z]+", (text or "").lower()):
        if len(word) > 1 and word not in SMALL:
            key = stem(word)
            if key not in SMALL:
                keys.add(key)
    return keys


def head(text: str | None) -> str:
    """(f1064) The word of a phrase that says what the thing is: "dispatch" in "the captain's dispatch for Kent"."""
    said = re.split(r"\s(?:for|from|of|to|with|that|which|in|on)\b", (text or "").strip().lower())[0]
    return next((w for word in reversed(re.findall(r"[a-z]+", said)) for w in words(word)), "")


def item_ref(owner: str, store: str, place: str, it: Item, slot: str = "", *, world=None, where: str = "") -> Ref:
    extra = " ".join(part for part in (it.title, it.good, it.material, it.source, *inventory.origin_terms(it, world),
                                       items.base_of(it).name) if part)
    return Ref(owner, store, place, it.uid, it.name, extra, it.quantity, it, slot, where)


def reach(ws, actor_id: str, among: Iterable[str]) -> list[Ref]:
    """List just the requested stores, in order, from the named character's record and location."""
    player = ws.player_of(actor_id)
    character = player.character
    place = player.location
    refs = []
    for store in among:
        if store == "hand":
            refs.extend(Ref(actor_id, store, "", e.ref, e.name, "", 1, e)
                        for e in objects.carried(ws.store, actor_id))
        elif store == "pack":
            refs.extend(item_ref(actor_id, store, "", it, world=ws.world) for it in character.inventory)
        elif store == "worn":
            refs.extend(item_ref(actor_id, store, "", it, slot, world=ws.world) for slot, it in character.equipment.items())
        elif store == "key":
            refs.extend(Ref(actor_id, store, "", k.id, k.name, "", 1, k) for k in character.key_items)
        elif store == "ground":
            state = ws.store.load_place(place)
            refs.extend(item_ref("", store, place, it, world=ws.world, where=features.name_in(ws.store, place, row.get("part", "")))
                        for it, row in zip(inventory.ground_items(state, ws.minutes), state.ground))
        elif store == "lying":
            refs.extend(Ref("", store, place, e.ref, e.name, "", 1, e, where=features.name_in(ws.store, place, e.data.get("part", "")))
                        for e in objects.here(ws.store, place, ws.minutes))
        else:
            raise ValueError(f"unknown item store {store!r}")
    return refs


def ground_labels(ws, actor_id: str) -> list[str]:
    """(f1178) The piles lying where this character is, each with the part it lies at, for the lists a model is sent."""
    return [inventory.label(r.thing) + (f" (at {r.where})" if r.where else "") for r in reach(ws, actor_id, ("ground",))]


def lying_like(ws, actor_id: str, bound: Bound, clause: str, n: int) -> list[Ref]:
    """(f1178) What was chosen and what the words fit as well, narrowed to those whose place or description the words name best.
    What this character put down in this line comes first or last, and only as far as the count needs."""
    ref, said = bound.ref, words(clause)
    like = [ref, *(r for r in bound.also if r.store == ref.store)]
    if ref.store == "ground":
        like = [r for r in reach(ws, actor_id, ("ground",)) if r in like or _looks(r.thing) == _looks(ref.thing)]

    def told(r):
        place = words(r.where or "open") - words(r.name)
        own = place | words(r.thing.data.get("what", "") if r.store == "lying" else "") - words(r.name)
        return bool(place) and place <= said, sum(len(w) > 2 for w in own & said)
    best = max(map(told, like))
    like = [r for r in like if told(r) == best]
    at = features.spot_of(ws, ws.player_of(actor_id))
    put = [r for _, refs in put_down(ws, actor_id, like) for r in refs if r.where == (at.name if at else "")]
    others = [r for r in like if r not in put]
    # "Drop my sword and take the sword" is a swap where the two differ; "it" and "them", or two just alike, are what was put down.
    back = [r for r in put if IT.search(clause) or r.store == "ground" and any(_alike(r.thing, o.thing) for o in others)]
    lots: list[Ref] = []
    for tier in (back, others, [r for r in put if r not in back]):
        if sum(r.n for r in lots) < n:
            lots += tier
    return lots


def _looks(it: Item) -> tuple:
    """(f1178) All a player is told of a lot: two that differ only in quality are told apart by where they lie."""
    return *inventory.kind_key(it), it.title, it.source, it.origin


def _alike(a: Item, b: Item) -> bool:
    return inventory.interchangeable_lots(a, b) or inventory.alike(a, b)


def same_lot(a: Ref, b: Ref) -> bool:
    if (a.owner, a.store, a.place) != (b.owner, b.store, b.place):
        return False
    if not isinstance(a.thing, Item) or not isinstance(b.thing, Item):
        return False
    return _alike(a.thing, b.thing)


def shared_words(asked: set[str], candidates: set[str], whole_words: bool = False) -> set[str]:
    """(c307) Step attribution and name ranking must recognize the same partial nouns."""
    shared = asked & candidates
    if not whole_words:
        shared.update(w for w in asked - shared if len(w) >= 3 and any(w in c for c in candidates))
    return shared


def resolve(refs: Iterable[Ref], phrase: str | None, whole_words: bool = False) -> Found:
    """Rank full names before partial matches, keeping distinct ties in input order."""
    asked = words(phrase)
    if not asked:
        return Found(None)
    leaders: list[Ref] = []
    best_rank = (False, 0, 0)
    for ref in refs:
        own = words(ref.name)
        candidates = own | words(ref.extra)
        shared = shared_words(asked, candidates, whole_words)
        if not shared:
            continue
        full = bool(own) and own <= asked
        rank = (full, len(own) if full else 0, len(shared))
        if rank > best_rank:
            leaders = [ref]
            best_rank = rank
        elif rank == best_rank and all(not same_lot(ref, old) for old in leaders):
            leaders.append(ref)
    if not leaders:
        return Found(None)
    return Found(leaders[0], tuple(leaders[1:]))


def _mask_names(refs: list[Ref], text: str) -> str:
    """(c307) Words inside a complete name, such as 'tome of the second circle', belong to the name."""
    lower = text.casefold()
    names = {ref.name for ref in refs if " " in ref.name and ref.name.casefold() in lower}
    if not names:
        return text
    pattern = "|".join(re.escape(name) for name in sorted(names, key=len, reverse=True))
    return re.sub(r"(?<!\w)(?:" + pattern + r")(?!\w)", lambda m: "x" * len(m[0]), text, flags=re.I)


def _object_head(refs: list[Ref], text: str) -> str:
    head = _AT_SITE.split(_mask_names(refs, text), maxsplit=1)[0]
    return _EXCEPTION.split(head, maxsplit=1)[0]


def _object_phrase(refs: list[Ref], text: str) -> str:
    """(c307) Cut at an exception before removing vague words such as 'other'."""
    head = _object_head(refs, text)
    phrase = text[:len(head)]
    for word in reversed(list(_VAGUE.finditer(head))):
        phrase = phrase[:word.start()] + phrase[word.end():]
    return phrase.strip()


def keys_named(refs: Iterable[Ref], item: str) -> list[Ref]:
    """(f919) The key items a phrase names: every word said is a word of the name; else (f1064) the one whose name holds the thing said."""
    refs, asked, thing = list(refs), words(item), head(item)
    if named := [r for r in refs if asked and asked <= words(r.name)]:
        return named
    named = [r for r in refs if thing and thing in words(r.name)]
    return named if len(named) == 1 else []


def by_name(refs: Iterable[Ref], item: str | None, clause: str | None) -> Found:
    if (item or "").strip():
        refs = list(refs)
        found = resolve(refs, item)
        if found.ref is not None and found.ref.store == "key":      # (f919) a key item is meant by its name, never by a stray word of it
            keys = keys_named((r for r in refs if r.store == "key"), item)
            found = resolve([r for r in refs if r.store != "key" or r in keys], item)
        return found
    asked = words(clause)
    if not asked:
        return Found(None)
    eligible = (ref for ref in refs if (own := words(ref.name)) and own <= asked)
    return resolve(eligible, clause, whole_words=True)


def deed_verb(kind: str) -> re.Pattern | None:
    """(c307) The action separates its object words from the deed, including split 'put down'."""
    action = actions.BY_KIND.get(kind)
    if action is None:
        return None
    forms = [re.escape(v) for v in (kind, *action.verbs, *action.words)]
    if kind == "drop":
        forms.append(r"(?P<down_verb>" + "|".join(DOWN_VERBS) + r")(?=\b.*\bdown\b)")
    return re.compile(r"(?<!\w)(?:" + "|".join(forms) + r")(?!\w)", re.I)


def _operative(verb: re.Pattern, text: str) -> re.Match | None:
    """(f1176) The first deed verb that no "without" holds back."""
    return next((m for m in verb.finditer(text) if not _RELUCTANT.search(text[:m.start()])), None)


def split_verb_object(object_words: str, mask: str | None = None) -> str:
    """(c307) A leading particle opens the object. A trailing particle closes it before any modifiers."""
    syntax = object_words if mask is None else mask
    if leading := re.match(r"\s*down\b", syntax, re.I):
        return object_words[leading.end():].strip()
    # Names are masked by the scene. With bare words, the second 'down' in 'griffon down down' is the verb's.
    if trailing := re.search(r"\bdown\b(?:\s+down\b)*", syntax, re.I):
        return object_words[:trailing.end() - len("down")].strip()
    return object_words.strip()


def _public_names():
    stock = chain(inventory.GOODS.values(), items.CATALOG.values(), items.MATERIALS.values(), items.GEMS.values())
    return chain((entry.name for entry in stock), *objects.O["tags"].values())


def _known_item_name(asked: set[str]) -> bool:
    """(c307) B1 recognizes these public names even when there is no physical reference in reach."""
    return any(shared_words(asked, words(name), whole_words=True) for name in _public_names())


def _typed_noun(refs: list[Ref], object_words: str) -> str:
    """(f929) The typed noun as the log shows it: its words in order, less articles and the like."""
    phrase = inventory.asked_part(_object_phrase(refs, object_words))
    return " ".join(w for w in re.findall(r"[a-z]+", phrase.lower()) if len(w) > 1 and w not in SMALL and stem(w) not in SMALL)


def _object_candidates(refs: list[Ref], object_words: str, *, whole_words=False) -> tuple[set[Ref], set[str]]:
    """(c307) A location cannot supply an object; a source or family can refine its name."""
    qualified = _object_phrase(refs, object_words)
    noun = inventory.asked_part(qualified)
    asked = words(noun)
    found = resolve(refs, noun, whole_words=whole_words) if asked else Found(None)
    if found.ref is None:
        return set(), asked
    if found.also:
        found = resolve((found.ref, *found.also), qualified, whole_words=whole_words)
    return {found.ref, *found.also}, asked


def missing_lot_name(bag: list[Item], name: str, clause: str, world=None) -> bool:
    """(c312) Lot selection gets a step's clause without its action kind. Only its object can contradict the read."""
    refs = [item_ref("", "", "", it, world=world) for it in bag]
    mask = _mask_names(refs, clause)
    verbs = (deed_verb(kind) for kind in ("drop", "pick_up", "use", "give", "sell", "store", "retrieve"))
    verb = min((m for pattern in verbs if (m := _operative(pattern, mask))), key=lambda m: m.start(), default=None)
    start = verb.end() if verb else 0
    end = _LOT_CONTEXT.search(mask, start)
    obj = clause[start:end.start() if end else None]
    if verb and verb.lastgroup == "down_verb":
        obj = split_verb_object(obj, mask[start:start + len(obj)])
    typed, asked = _object_candidates(refs, obj, whole_words=verb is None)
    if not typed:
        if (rest := asked - words(name)) and not _known_item_name(rest):
            # (f929) Today's lot choice lets the reader's item stand for an unknown noun, as bind does: logged, pick 4.
            op = operation.current()
            step = op.kind.removeprefix("action:") if op is not None and op.kind.startswith("action:") else ""
            refusals.unknown_noun(actor.who(), step, name, _typed_noun(refs, obj), clause)
        return bool(asked and _known_item_name(asked - words(name)))
    # (c312) Keep ordinals inside a complete name, even for an absent tome. Extra words do not weaken the name.
    full = words(inventory.asked_part(obj[:len(_object_head(refs, obj))]))
    if not full or full == words(name):
        return False
    public = max((len(keys) for label in _public_names() if (keys := words(label)) <= full), default=0)
    if not public:
        return False
    # (c312) "Oil" can stand for "lamp oil". Its modifier "lamp" names a different object.
    labels = (label for it in bag for label in (*inventory.lot_names(it, world), items.base_of(it).name))
    names = chain((name,), (term for label in labels for term in (label, inventory.asked_head(label))))
    return not any(len(keys) >= public and keys <= full for keys in map(words, names))


def _said_in_full(refs: list[Ref], item: str, *texts: str | None) -> str:
    """(f1176) The one longer name these words hold where the reader gave a shorter one: "the silver longsword" read as "longsword", "my rope
    ladder" read as "rope" with a rope held too. The step's own words first, then the line's; not where the shorter name is said by itself."""
    names = {_ARTICLE.sub("", r.name) for r in refs if words(item) < words(r.name)}
    for text in filter(None, texts):
        said = [name for name in names if re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.I)]
        rest = re.sub("|".join(re.escape(name) for name in sorted(said, key=len, reverse=True)) or r"(?!)", " ", text, flags=re.I)
        if words(item) <= words(rest):
            return item
        if len(said) == 1:
            return said[0]
    return item


def piles(lots: list[Ref]) -> list[list[Ref]]:
    """(f1177) These gathered into groups one move can take: piles just like each other together, a loose thing alone."""
    groups: list[list[Ref]] = []
    for ref in lots:
        group = next((g for g in groups if ref.store == g[0].store == "ground" and _alike(ref.thing, g[0].thing)), None)
        groups.append([ref]) if group is None else group.append(ref)
    return groups


def put_down(ws, actor_id: str, refs: list[Ref]) -> list[tuple[int, list[Ref]]]:
    """(f1177) Which of these this character's earlier steps of this line put where they lie, the newest step first."""
    live = {key(ref): ref for ref in refs}
    return [(op.index, [live[key(c)] for t in op.moved for c in t.credits if key(c) in live])
            for op in reversed(ws.line_ops) if op.actor == actor_id]


def handed_on(ws, actor_id: str, refs: list[Ref], item: str | None, clause: str) -> Bound | None:
    """(f1177) D10: "it" is what this character last moved in this line, while it still lies there: in the step just before,
    or in an earlier one when the reader names it too. None where the words name another thing."""
    head = _object_head(refs, clause)
    pronoun = IT.search(head)
    if not pronoun or resolve(refs, head, whole_words=True).ref is not None:
        return None
    steps = put_down(ws, actor_id, refs)
    if (item or "").strip():
        meant = resolve([ref for _, put in steps for ref in put], item).ref
        steps = [(i, like) for i, put in steps if (like := [ref for ref in put if ref == meant or meant and same_lot(ref, meant)])]
    else:
        steps = [(i, put) for i, put in steps if put and i == operation.current().index - 1]
    put = [ref for _, refs_ in (steps[:1] if pronoun[0].lower() == "it" else steps) for ref in refs_]
    if not put:
        return None
    part_of_them = re.search(r"\bof\s+" + pronoun[0], head)         # "two of them": the reader's count, never past what was put down
    return Bound(put[0], tuple(put[1:]), "handed on", n=0 if part_of_them else sum(ref.n for ref in put))


def bind(ws, actor_id: str, kind: str, item: str | None, said: Said, among: Iterable[str]) -> Bound:
    if said.how == "withheld" or said.how == "none" and not said.line:
        return Bound()
    refs = reach(ws, actor_id, among)
    if said.how == "own" and (it := handed_on(ws, actor_id, refs, item, said.text)):
        return it
    holder = {} if "ground" not in among else {"holder": inventory.ground_names(ws.world.places.get(ws.player_of(actor_id).location))
                                               | {r.where.casefold().removeprefix("the ") for r in refs if r.where}}
    named = bool((item or "").strip())
    clause = said.text if said.how == "own" else None
    if named:
        # The rest of the line speaks only for a step without a noun of its own: "keep the rope ladder and drop the coil" is the coil.
        item = _said_in_full(refs, item, clause, said.whole if not clause or IT.search(clause) else None)
    object_words = said.split_object if clause else None
    if clause and object_words is None:
        verb = deed_verb(kind)
        mask = _mask_names(refs, clause)
        if verb and (operative := _operative(verb, mask) or _operative(verb, clause)):
            end = _LOT_CONTEXT.search(mask, operative.end())        # (f1176) "as the lamp flickers" names nothing dropped (c312)
            object_words = clause[operative.end():end.start() if end else None]
            if operative.lastgroup == "down_verb":
                object_words = split_verb_object(object_words)
    if not named:
        # (c307) Only the object can identify either the kind or its particular lot.
        if clause and object_words is None and not (verb and verb.search(clause)):
            object_words = clause                                   # (f1176) "throw away the torch": no listed verb, D9's whole own clause
        clause = _object_phrase(refs, object_words) if object_words else None
    found = by_name(refs, item, clause)
    ref, also = found.ref, found.also
    if ref is None:
        return Bound()
    read = {ref, *also}
    if said.how == "none" and resolve(read, said.line).ref is None:
        return Bound()  # (f928) Words not tied to the step: the reader's item stands only where the line names it.
    for negated in said.negated:
        denied, named_words = _object_candidates(refs, negated)
        if not named_words or not read.isdisjoint(denied):
            return Bound(how="denied")                              # (f1176) held back by the step's own words, not a missing thing: pick 5
    typed, unknown = set(), ""
    if clause and named:
        # (c307) Without a recognized verb, "let the lamp fall" names a lamp but "fall" cannot name Featherfall.
        unlisted = object_words is None
        typed, named_words = _object_candidates(refs, clause if unlisted else object_words, whole_words=unlisted)
        if unlisted and words(item) <= named_words:
            typed = set()                                           # (f1176) "let go of the sword": the reader's own word was typed
        elif named_words and not typed and _known_item_name(named_words):
            return Bound(how="another lot")
        elif not typed and named_words - words(item):
            unknown = _typed_noun(refs, clause if unlisted else object_words)  # (f929) pick 4: the reader's item stands, logged
    if isinstance(ref.thing, Item):
        matched_kind = inventory.kind_key(ref.thing)

        def same_kind(other):
            return isinstance(other.thing, Item) and inventory.kind_key(other.thing) == matched_kind

        lots = [other for other in refs if other.store == ref.store and same_kind(other)]
        if typed and read.isdisjoint(typed.intersection(lots)):
            return Bound()
        # (c307) B1 understands irregular plurals; B3 chooses between lots of its match.
        # (f1176) The reader's own word first: "the axe" can be the battleaxe held.
        for name in dict.fromkeys((item if named else ref.thing.name, ref.thing.name)):
            selection = inventory.select_lot([lot.thing for lot in lots], name, clause=clause, world=ws.world, **holder)
            if selection.item is not None or selection.refusal:
                break
        if selection.refusal:
            return Bound(refusal=selection.refusal)
        if selection.unavailable or selection.item is None:
            return Bound(how="another lot")
        ref = next(lot for lot in lots if lot.thing is selection.item)
        also = tuple(other for other in also if not same_kind(other))
    elif ref.store in ("hand", "lying") and (inventory.is_good(ref.name) or not words(ref.name) <= words(item if named else clause)):
        # (c273) "the shortsword called Harbour" is no hilt: a name that only touches the thing's own yields to a lot that is not here.
        lots = [other.thing for other in refs if isinstance(other.thing, Item)]
        if inventory.select_lot(lots, item or "", clause=clause, world=ws.world, **holder).unavailable:
            return Bound(how="another lot")
    if typed and ref not in typed and not any(same_lot(ref, other) for other in typed):
        return Bound()
    if named and not typed and not words(ref.name) <= words(item) and any(
            words(r.name) <= words(item) for r in reach(ws, actor_id, ("worn",))):
        return Bound()                                              # (f1176) "draw the dagger and drop it": the dagger is worn, no other blade is meant
    if unknown:
        refusals.unknown_noun(actor_id, kind, item, unknown, said.text)
    return Bound(ref, also, "by name")


def _identity(entity: Entity) -> tuple[str, int] | None:
    # (c269) Pre-enrolled objects have the pilot's birth tag, in a different namespace.
    key = "instance" if "instance" in entity.data else "incarnation"
    value = entity.data.get(key)
    return (key, value) if type(value) is int and value > 0 else None


def _drop_pack(ws, who, first, n, reach_to, template):
    player = ws.player_of(who)
    bag, place = player.character.inventory, player.location
    state, at = ws.store.load_place(place), features.spot_of(ws, player)
    occupied = {it.uid for it in inventory.ground_items(state, ws.minutes)}
    reserved = occupied | {lot.uid for lot in bag}
    if first.good and first.good not in inventory.GOODS:
        raise ValueError(f"unknown good {first.good!r}")
    candidates = [first]
    if n > first.quantity and reach_to != "none":
        candidates = (inventory.pieces_of(bag, first, n) if inventory.stack_size(first) == 1 else     # (f980) gear answers a count too
                      candidates + [lot for lot in bag if lot is not first and inventory.interchangeable_lots(first, lot)])

    plan = []
    left = n
    for lot in candidates:
        if (not lot.uid or type(lot.quantity) is not int or lot.quantity < 1
                or inventory.stack_size(lot) == 1 and lot.quantity != 1):
            raise ValueError(f"invalid stock for pack lot {lot.uid!r}")
        amount = min(left, lot.quantity)
        plan.append((lot, amount))
        left -= amount
        if not left:
            break

    operation.current().unfinished_move = True
    groups, debits = [], []
    for lot, amount in plan:
        piece = inventory.take_item(bag, lot, amount, exact=True)
        if piece is None:
            raise ValueError(f"invalid stock for pack lot {lot.uid!r}")
        debits.append(Debit(who, "pack", "", lot.uid, amount))
        group = next((g for g in groups if inventory.interchangeable_lots(g, piece)), None)
        if group is None:
            uid = piece.uid
            if uid in occupied or (uid != lot.uid and uid in reserved):
                uid = items.new_uid(reserved=reserved)
            reserved.add(uid)
            occupied.add(uid)
            groups.append(piece.model_copy(update={"uid": uid}))
        else:
            group.quantity += amount

    credits, rows = [], []
    for piece in groups:
        inventory.leave_on_ground(state, piece, ws.minutes, at.ref if at else "")
        credits.append(Credit("", "ground", place, piece.uid, piece.quantity))
    ws.store.save_place(state)
    ws.store.save_player(player)
    gear = inventory.stack_size(first) == 1
    for piece in [inventory.as_one(groups)] if gear else groups:                   # (f980) alike pieces of gear are told as one
        what = inventory.label(piece)
        shown = inventory.label(piece, origin=True)
        operation.transfer(who, "out", what)
        rows.append(results.result("left", {"what": what}, of=who, item=piece.uid, count=piece.quantity,
                                   cause="set_down", line=template.format(what=shown, days=inventory.RULES["ground_days"]),
                                   say=f"The player set down {what}.", carry=True))
    return Transfer(n, n - left, tuple(debits), tuple(credits), tuple(groups), "short" if left else "", tuple(rows))


def _move_object(ws, who, held, to, n, template):
    entity, place = held.thing, ws.player_of(who).location
    what = entity.name
    operation.current().unfinished_move = True
    if to == "hand":
        why = objects.take(ws.store, entity, who, ws.minutes)
        if why:
            return Transfer(n, why=why)
        credit = Credit(who, to, "", held.id, 1)
        row = results.result("carried", {"what": what}, of=who, ref=held.id, line=template.format(what=what),
                             say=f"The player picked up {what}.", carry=True)
        operation.transfer(who, "in", what, row)
    else:
        at = features.spot_of(ws, ws.player_of(who))
        objects.drop(ws.store, entity, place, ws.minutes, at.ref if at else "")
        credit = Credit("", to, place, held.id, 1)
        operation.transfer(who, "out", what)
        row = results.result("left", {"what": what}, of=who, cause="set_down", ref=held.id,
                             line=template.format(what=what), say=f"The player set down {what}.", carry=True)
    debit = Debit(held.owner, held.store, held.place, held.id, 1)
    return Transfer(n, 1, (debit,), (credit,), (entity,), "" if n == 1 else "short", (row,))


def _into_pack(ws, who, held, n, room, template, also):
    player = ws.player_of(who)
    bag = player.character.inventory
    state = ws.store.load_place(player.location)
    ground = inventory.ground_items(state, ws.minutes)
    occupied = {it.uid for it in ground}
    if any(not it.uid for it in bag) or len({it.uid for it in bag}) != len(bag):
        raise ValueError("missing or duplicate receiving pack lot ID")
    pile = held.store == "ground"
    if pile:
        source = held.thing
        lots = [source, *(lot for lot in ground if lot.uid in {ref.id for ref in also} - {source.uid} and _alike(source, lot))]
        if any(not lot.uid or lot.good and lot.good not in inventory.GOODS or lot.quantity < 1
               or inventory.stack_size(lot) == 1 and lot.quantity != 1 for lot in lots):
            raise ValueError(f"invalid stock for ground lot {source.uid!r}")
    else:
        good = inventory.is_good(held.thing.name)
        if good not in inventory.GOODS:
            raise ValueError("only a loose catalogue good can enter the pack")
        source = inventory.make_good(good)
        lots = [source]
    credited, debits, left = Counter(), [], 0
    op = operation.current()
    op.unfinished_move = True
    for lot in lots:
        if not (offered := min(n - sum(credited.values()) - left, lot.quantity)):
            break
        increments = {}
        whole = pile and offered == lot.quantity                    # (f1177) D19: gear comes back as itself too
        leftover = inventory.add(bag, lot.model_copy(update={"quantity": offered}), room, credited=increments,
                                 keep_uid=whole, reserved_ids=occupied - {lot.uid} if whole else occupied)
        left += leftover.quantity if leftover else 0
        if went := sum(increments.values()):
            credited += Counter(increments)
            debits.append(Debit(held.owner, held.store, held.place, lot.uid if pile else held.id, went))
            if pile:
                inventory.take_from_ground(state, lot.uid, went)
    delivered, rows = sum(credited.values()), []
    if delivered:
        if pile:
            ws.store.save_place(state)
        else:
            objects.change(ws.store, held.thing, "gone", ws.minutes, "taken into the pack")
        ws.store.save_player(player)
        what = inventory.label(source.model_copy(update={"quantity": delivered}))
        row = results.result("gained", {"what": what}, of=who, item=next(iter(credited)), count=delivered,
                             lots=list(credited), quantities=dict(credited), line=template.format(what=what),
                             say=f"The player picked up {what}.", carry=True)
        operation.transfer(who, "in", what, row)
        rows.append(row)
    if left:
        what = inventory.label(source.model_copy(update={"quantity": left})) if pile else objects.name_of(held.name)
        rows.append(results.result("left", {"what": what}, of=who, item=held.id, count=left,
                                   cause="no_room", note=f"No room in your pack, so you leave {what} where it lies.",
                                   say=f"The player left {what} there for lack of room.", carry=True))
        operation.transfer(who, "left", what)                       # (f1177) S4: no passage may pocket it
    credits = tuple(Credit(who, "pack", "", uid, amount) for uid, amount in credited.items())
    by_id = {it.uid: it for it in bag}
    why = "no_room" if left else "short" if delivered < n else ""
    return Transfer(n, delivered, tuple(debits), credits, tuple(by_id[uid] for uid in credited), why, tuple(rows))


def verify_move_row(ws, op) -> None:
    """(c269) A caught stale or unsaved-seat error must still prevent the outer player save."""
    slot = ws.store.active_player_slot
    who = ws.acting
    with ws.store.character_rows(who) as saved:
        if (not saved or ws.store.active_player_slot != slot or op.move_origin != (id(ws), slot)
                or op.actor and (op.actor != who or actor.current() is not ws.actor) or operation.current() is not op):
            raise ValueError("the operation must own the character's save row")
    if op.unfinished_move:
        raise ValueError("incomplete inventory transfer")
    ws.store.require_current_pack(ws.player_of(who))


def move(ws, actor_id: str, ref: Ref, to: str, n: int = 1, reach_to: str = "like", room: int | None = None,
         also: Iterable[Ref] = ()) -> Transfer:
    """(c269) Recheck a selected lot in its actor's save operation before giving credit for moving it. `also`: the other piles
    just like it that a count from the ground may go on to (f1177)."""
    op = operation.current()
    if op is not None and op.move_origin is not None:
        op.verify_move_row = True
    pair = (ref.store, to)
    if pair not in PAIRS or reach_to not in REACHES or type(n) is not int or n <= 0:
        raise ValueError("invalid route, reach or quantity")
    if to == "pack" and (type(room) is not int or room < 0):
        raise ValueError("pack entry requires a nonnegative slot limit")
    if (not actor_id or op is None or op.actor != actor_id
            or op.move_origin is None or op.move_origin[0] != id(ws)):
        raise ValueError("a transfer requires the character's bound operation")
    verify_move_row(ws, op)
    if ref.owner != (actor_id if ref.store in ("hand", "pack") else ""):
        raise ValueError("the selected store belongs to another character")
    live = reach(ws, actor_id, (ref.store,))
    if ref.store == "pack" and len({r.id for r in live}) != len(live):
        raise ValueError("duplicate pack lot ID")
    held = next((r for r in live if r == ref), None)
    if held is None:
        return Transfer(n, why="gone")
    template = MOVES[pair]["line"]
    if ref.store == "pack":
        transfer = _drop_pack(ws, actor_id, held.thing, n, reach_to, template)
    elif ref.store in ("hand", "lying"):
        identity = _identity(held.thing)
        if identity is None or _identity(ref.thing) != identity:
            return Transfer(n, why="gone")
        transfer = (_into_pack(ws, actor_id, held, n, room, template, also) if to == "pack"
                    else _move_object(ws, actor_id, held, to, n, template))
    else:
        transfer = _into_pack(ws, actor_id, held, n, room, template, also)
    if transfer.credits:
        op.moved.append(transfer)
    op.unfinished_move = False
    return transfer
