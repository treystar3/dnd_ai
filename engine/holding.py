"""Resolve the lots reachable by one character and move the one selected."""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from itertools import chain
from string import Formatter

from core import paths, yamlio
from core.models import Entity, Item, KeyItem
from engine import actions, actor, inventory, items, objects, operation, refusals, results


SMALL = frozenset(objects._STOP | {"leave"})
DOWN_VERBS = ("put", "set", "lay")
_SITE_TERMS = (frozenset(objects.O["marker_words"]["relations"]) | set(objects.O["name_joins"])
               | {"into", "onto", "inside", "outside", "underneath"}) - {"of", "from", "for", "to", "with", "without"}
_AT_SITE = re.compile(r"\b(?:" + "|".join(re.escape(term) for term in sorted(_SITE_TERMS, key=len, reverse=True)) + r")\b", re.I)
_EXCEPTION = re.compile(r"\b(?:except|but|not|without|keeping|other\s+than|apart\s+from|rather\s+than|instead\s+of)\b", re.I)
_LOT_CONTEXT = re.compile(r"\b(?:as|while|when|once|before|after|if|unless)\b", re.I)
_VAGUE = re.compile(r"\b(?:them|ones?|all|both|each|rest|others?|another|everything|something|anything|things?|lot|"
                    r"first|second|last|these|those|mine)\b", re.I)
STORES = ("hand", "pack", "worn", "key", "ground", "lying", "kept")
PAIRS = {("hand", "lying"): {"what"}, ("pack", "ground"): {"what", "days"}, ("lying", "hand"): {"what"},
         ("lying", "pack"): {"what"}, ("ground", "pack"): {"what"},
         ("worn", "kept"): {"what", "where"}, ("pack", "kept"): {"what", "where"}, ("hand", "kept"): {"what", "where"},
         ("hand", "spent"): {"what"}, ("pack", "spent"): {"what"}, ("worn", "spent"): {"what"},
         ("lying", "kept"): {"what", "where"}, ("kept", "pack"): {"what"}, ("kept", "hand"): {"what"}}
REACHES = ("none", "same", "like")
_TABLE = yamlio.safe_load((paths.BUNDLE / "data/rules/moves.yaml").read_text(encoding="utf-8"))
_ROWS = _TABLE.get("moves") if isinstance(_TABLE, dict) else None
if not isinstance(_ROWS, list):
    _ROWS = []  # (c269) The startup check reports missing routes even when the table is absent.
MOVES = {(r["from"], r["to"]): r for r in _ROWS if isinstance(r, dict)
         and isinstance(r.get("from"), str) and isinstance(r.get("to"), str)}


def _receipt(line, needs: set[str]) -> bool:
    """A receipt filled from exactly these fields, plainly, with no dash in it."""
    try:
        fields = [(key, spec, conversion) for _, key, spec, conversion in Formatter().parse(line) if key is not None]
    except (TypeError, ValueError):
        return False
    return {key for key, _, _ in fields} == needs and not any(spec or conv for _, spec, conv in fields) and "—" not in line and "–" not in line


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
        if not _receipt(line, PAIRS[pair]):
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
    between: tuple[Ref, ...] = ()              # (f1003) the lots a refusal asks which of


@dataclass(frozen=True)
class Said:
    """(c307) Only own words qualify a lot. A scoped prohibition can still veto a repaired reading."""
    text: str
    how: str
    negated: tuple[str, ...] = ()
    split_object: str | None = None
    line: str = ""  # (f928) For how "none": the object words of the pieces that carry the step's verb, or "" when the line holds an if, unless or holding-back word.
    held_back: bool = False  # (f930) The step's own words hold it back (a denial; a condition does not count), not a missing thing: pick 5.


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


def item_ref(owner: str, store: str, place: str, it: Item, slot: str = "", *, world=None) -> Ref:
    extra = " ".join(part for part in (it.title, it.good, it.material, it.source, *inventory.origin_terms(it, world),
                                       items.base_of(it).name) if part)
    return Ref(owner, store, place, it.uid, it.name, extra, it.quantity, it, slot)


def _lying(place: str, e: Entity) -> Ref:
    return Ref("", "lying", place, e.ref, e.name, "", 1, e)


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
            ground = inventory.ground_items(ws.store.load_place(place), ws.minutes)
            refs.extend(item_ref("", store, place, it, world=ws.world) for it in ground)
        elif store == "lying":
            refs.extend(_lying(place, e) for e in objects.here(ws.store, place, ws.minutes))
        elif store == "kept":
            from engine import lasting, presence
            refs.extend(lasting.held(ws.store, place, actor_id, people=[n.id for n in presence.people_for(ws, actor_id)]))
        else:
            raise ValueError(f"unknown item store {store!r}")
    return refs


def same_lot(a: Ref, b: Ref) -> bool:
    if (a.owner, a.store, a.place) != (b.owner, b.store, b.place):
        return False
    if not isinstance(a.thing, Item) or not isinstance(b.thing, Item):
        return False
    return inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing)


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


def by_name(refs: Iterable[Ref], item: str | None, clause: str | None) -> Found:
    if (item or "").strip():
        return resolve(refs, item)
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


def counted(name: str | None) -> list[tuple[str, str]]:
    """(f1006) What the game counts that this names, as (what it is, its id): a good, a material, a gem, a piece of gear. By the kind of
    thing named, so a steel longsword is a longsword and an iron gate is nothing counted. These come from the game's own sources alone."""
    name = " ".join((name or "").replace("_", " ").split())
    good = inventory.is_good(name)
    found = [("good", good)] if good in inventory.GOODS else []
    asked = words(name)
    for what, table in (("material", items.MATERIALS), ("gem", items.GEMS), ("gear", items.CATALOG)):
        for x in table.values():
            if what == "gear" and x.slot == "none":
                continue
            if any(own and words(own) <= asked and objects.same_thing(own, name) for own in (x.name, getattr(x, "label", ""))):
                found.append((what, x.id))
    return found


def counted_elsewhere(ws, actor_id: str, name: str | None, here: tuple[str, ...] = ()) -> bool:
    """(f1006) Whether this names a thing the game counts that is not in this character's keeping (pack, hand, worn), nor (f1025) in
    the stores `here` where the step's handler looks."""
    found = counted(name)
    if not found:
        return False
    gear = [words(own) for what, i in found if what == "gear" for own in (items.CATALOG[i].name, items.CATALOG[i].label) if own]
    for ref in reach(ws, actor_id, ("worn", "pack", "hand", *here)):
        if is_loose(ref):
            if objects.same_thing(name, ref.name):
                return False
        elif {("good", ref.thing.good), ("material", ref.thing.material if ref.thing.base == "raw_material" else ""),
              ("gear", ref.thing.base)} & set(found):
            return False
        elif not ref.thing.good and any(shared_words(w, own := words(items.base_of(ref.thing).name) | words(ref.name)) == w for w in gear):
            return False                                        # "my staff" is the quarterstaff they hold
    return True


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
    verb = min((m for pattern in verbs if (m := pattern.search(mask))), key=lambda m: m.start(), default=None)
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


def bind(ws, actor_id: str, kind: str, item: str | None, said: Said, among: Iterable[str]) -> Bound:
    if said.how == "withheld" or said.how == "none" and not said.line:
        return Bound()
    refs = reach(ws, actor_id, among)
    named = bool((item or "").strip())
    clause = said.text if said.how == "own" else None
    object_words = said.split_object if clause else None
    if clause and object_words is None:
        verb = deed_verb(kind)
        if verb and (operative := verb.search(_mask_names(refs, clause)) or verb.search(clause)):
            object_words = clause[operative.end():]
            if operative.lastgroup == "down_verb":
                object_words = split_verb_object(object_words)
    if not named:
        # (c307) Only the object can identify either the kind or its particular lot.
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
            return Bound()
    typed, unknown = set(), ""
    if clause and named:
        # (c307) Without a recognized verb, "let the lamp fall" names a lamp but "fall" cannot name Featherfall.
        unlisted = object_words is None
        typed, named_words = _object_candidates(refs, clause if unlisted else object_words, whole_words=unlisted)
        if named_words and not typed and _known_item_name(named_words):
            return Bound()
        if not typed and named_words - words(item):
            unknown = _typed_noun(refs, clause if unlisted else object_words)  # (f929) pick 4: the reader's item stands, logged
    if isinstance(ref.thing, Item):
        matched_kind = inventory.kind_key(ref.thing)

        def same_kind(other):
            return isinstance(other.thing, Item) and inventory.kind_key(other.thing) == matched_kind

        lots = [other for other in refs if other.store == ref.store and same_kind(other)]
        if typed and read.isdisjoint(typed.intersection(lots)):
            return Bound()
        # (c307) B1 understands irregular plurals; B3 chooses between lots of its match.
        selection = inventory.select_lot([lot.thing for lot in lots], ref.thing.name, clause=clause, world=ws.world)
        if selection.refusal:
            return Bound(refusal=selection.refusal, between=tuple(lots))
        if selection.unavailable or selection.item is None:
            return Bound()
        ref = next(lot for lot in lots if lot.thing is selection.item)
        also = tuple(other for other in also if not same_kind(other))
    if typed and ref not in typed and not any(same_lot(ref, other) for other in typed):
        return Bound()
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
    state = ws.store.load_place(place)
    occupied = {it.uid for it in inventory.ground_items(state, ws.minutes)}
    reserved = occupied | {lot.uid for lot in bag}
    if first.good and first.good not in inventory.GOODS:
        raise ValueError(f"unknown good {first.good!r}")
    candidates = [first]
    if n > first.quantity and reach_to != "none":
        candidates.extend(lot for lot in bag if lot is not first and inventory.interchangeable_lots(first, lot))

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
        inventory.leave_on_ground(state, piece, ws.minutes)
        credits.append(Credit("", "ground", place, piece.uid, piece.quantity))
    ws.store.save_place(state)
    ws.store.save_player(player)
    for piece in groups:
        what = inventory.label(piece)
        operation.transfer(who, "out", what)
        rows.append(results.result("left", {"what": what}, of=who, item=piece.uid, count=piece.quantity,
                                   cause="set_down", line=template.format(what=what, days=inventory.RULES["ground_days"]),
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
        objects.drop(ws.store, entity, place, ws.minutes)
        credit = Credit("", to, place, held.id, 1)
        operation.transfer(who, "out", what)
        row = results.result("left", {"what": what}, of=who, cause="set_down", ref=held.id,
                             line=template.format(what=what), say=f"The player set down {what}.", carry=True)
    debit = Debit(held.owner, held.store, held.place, held.id, 1)
    return Transfer(n, 1, (debit,), (credit,), (entity,), "" if n == 1 else "short", (row,))


def _into_pack(ws, who, held, n, room, template):
    player = ws.player_of(who)
    bag = player.character.inventory
    state = ws.store.load_place(player.location)
    ground = inventory.ground_items(state, ws.minutes)
    occupied = {it.uid for it in ground}
    if any(not it.uid for it in bag) or len({it.uid for it in bag}) != len(bag):
        raise ValueError("missing or duplicate receiving pack lot ID")
    pile = held.store == "ground"
    if pile:
        if sum(it.uid == held.id for it in ground) != 1:
            raise ValueError("duplicate selected ground lot ID")
        source = held.thing
        if (not source.uid or source.good and source.good not in inventory.GOODS or source.quantity < 1
                or inventory.stack_size(source) == 1 and source.quantity != 1):
            raise ValueError(f"invalid stock for ground lot {source.uid!r}")
        offered = min(n, source.quantity)
        whole = offered == source.quantity and inventory.stack_size(source) > 1
        if whole:
            occupied.discard(source.uid)
    else:
        good = inventory.is_good(held.thing.name)
        if good not in inventory.GOODS:
            raise ValueError("only a loose catalogue good can enter the pack")
        source = inventory.make_good(good)
        offered, whole = 1, False
    increments = {}
    op = operation.current()
    op.unfinished_move = True
    leftover = inventory.add(bag, source.model_copy(update={"quantity": offered}), room,
                             credited=increments, keep_uid=whole, reserved_ids=occupied)
    delivered = sum(increments.values())
    debits, rows = (), []
    if delivered:
        if pile:
            inventory.take_from_ground(state, held.id, delivered)
            ws.store.save_place(state)
        else:
            objects.change(ws.store, held.thing, "gone", ws.minutes, "taken into the pack")
        ws.store.save_player(player)
        debits = (Debit(held.owner, held.store, held.place, held.id, delivered),)
        what = inventory.label(source.model_copy(update={"quantity": delivered}))
        row = results.result("gained", {"what": what}, of=who, item=next(iter(increments)), count=delivered,
                             lots=list(increments), quantities=increments, line=template.format(what=what),
                             say=f"The player picked up {what}.", carry=True)
        operation.transfer(who, "in", what, row)
        rows.append(row)
    if leftover and pile:
        what = inventory.label(leftover)
        rows.append(results.result("left", {"what": what}, of=who, item=held.id, count=leftover.quantity,
                                   cause="no_room", note=f"No room in your pack, so you leave {what} on the ground here.",
                                   say=f"The player left {what} on the ground for lack of room.", carry=True))
    credits = tuple(Credit(who, "pack", "", uid, amount) for uid, amount in increments.items())
    by_id = {it.uid: it for it in bag}
    why = "no_room" if leftover else "short" if delivered < n else ""
    return Transfer(n, delivered, debits, credits, tuple(by_id[uid] for uid in increments), why, tuple(rows))


def is_loose(ref: Ref) -> bool:
    """A thing of the world, carried in the hand or lying about, and no item of the pack."""
    return isinstance(ref.thing, Entity)


def kept_refs(fact: Entity, things: Iterable[Entity]) -> list[Ref]:
    """(f1001) What a standing fact holds, as lots: its items by their own ids, then its loose things. The fact is their place."""
    held = [item_ref("", "kept", fact.ref, Item.model_validate(d)) for d in fact.data["items"]]
    return held + [Ref("", "kept", fact.ref, e.ref, e.name, "", 1, e) for e in things]


def _off_them(ws, who, held, n) -> Item:
    """The item itself, out of the slot it is worn in, or so many of its lot out of the pack (a part of a stack by a new id)."""
    character = ws.player_of(who).character
    moved = (character.equipment.pop(held.slot) if held.store == "worn"
             else inventory.take_item(character.inventory, held.thing, min(n, held.thing.quantity), exact=True))
    if moved is None:
        raise ValueError(f"invalid stock for pack lot {held.id!r}")
    ws.store.save_player(ws.player_of(who))
    return moved


def _use_up(ws, who, held, n, template):
    """(f1016) A character's own thing is gone for good in the doing of an act."""
    operation.current().unfinished_move = True
    if is_loose(held):
        objects.change(ws.store, held.thing, "gone", ws.minutes, "used up")
        moved, what, count = held.thing, held.name, 1
    else:
        moved = _off_them(ws, who, held, n)
        what, count = inventory.label(moved), moved.quantity
    operation.transfer(who, "out", what)
    row = results.result("spent", {"what": what}, of=who, item=held.id, count=count, line=template.format(what=what),
                         say=f"The player used up {what}.", carry=True)
    return Transfer(n, count, (Debit(held.owner, held.store, held.place, held.id, count),), (), (moved,), "" if count == n else "short", (row,))


def _into_fact(ws, who, held, fact, n, template):
    """(f1001) The thing itself goes into the fact's keeping: the lot by its own id (a part of a stack by a new one), or the loose
    thing's row with the fact as its holder. One lying here goes in unless it is too heavy to move (f1008)."""
    player, what = ws.player_of(who), held.name
    if held.store == "lying" and objects.heavy(held.thing):
        return Transfer(n, why="heavy")
    operation.current().unfinished_move = True
    if is_loose(held):
        objects.keep(ws.store, held.thing, fact.ref, player.location, ws.minutes)
        fact.data["things"].append(held.id)
        moved, uid, count = held.thing, held.id, 1
    else:
        moved = _off_them(ws, who, held, n)
        uid, what, count = moved.uid, inventory.label(moved), moved.quantity
        fact.data["items"].append(moved.model_dump(mode="json"))
    ws.store.save_entity(fact)
    if held.owner:                                     # (f1008) what lay here was never theirs to be without
        operation.transfer(who, "out", what)
    row = results.result("left", {"what": what}, of=who, cause="kept", ref=fact.ref, item=uid, count=count,
                         line=template.format(what=what, where=fact.name), say=f"The player left {what} at {fact.name}.", carry=True,
                         **for_eyes(fact))
    return Transfer(n, count, (Debit(held.owner, held.store, held.place, held.id, count),), (Credit("", "kept", fact.ref, uid, count),),
                    (moved,), "" if count == n else "short", (row,))


def for_eyes(fact) -> dict:
    """A secret fact's rows are for the characters who know of it, and (f1021) a word's for everyone who heard it."""
    said = fact.data["source"].get("said")
    heard = [f"npc:{n}" for n in fact.data["seen"]] if said else []
    return {"visible_to": [*(f"character:{c}" for c in fact.data["known"]), *heard]} if said or fact.data["secret"] else {}


def _out_of_fact(ws, who, held, fact, to, n, room, template):
    """(f1001) A held thing taken back: an item to the pack, a loose thing to the hand."""
    loose = is_loose(held)
    if loose != (to == "hand"):
        raise ValueError("a loose thing goes to the hand, an item to the pack")
    operation.current().unfinished_move = True
    if loose:
        why = objects.take(ws.store, held.thing, who, ws.minutes)
        if why:
            return Transfer(n, why=why)
        what, count, increments = held.name, 1, {held.id: 1}
        fact.data["things"] = [r for r in fact.data["things"] if r != held.id]
    else:
        player, lot, increments = ws.player_of(who), held.thing, {}
        piece = lot.model_copy(deep=True, update={"quantity": min(n, lot.quantity)})
        ground = inventory.ground_items(ws.store.load_place(player.location), ws.minutes)
        inventory.add(player.character.inventory, piece, room, credited=increments, keep_uid=piece.quantity == lot.quantity,
                      reserved_ids={it.uid for it in ground})
        count = sum(increments.values())
        if not count:
            return Transfer(n, why="no_room")
        ws.store.save_player(player)
        what, left = inventory.label(piece.model_copy(update={"quantity": count})), lot.quantity - count
        fact.data["items"] = [d if d["uid"] != lot.uid else {**d, "quantity": left} for d in fact.data["items"] if d["uid"] != lot.uid or left]
    ws.store.save_entity(fact)
    mine = fact.owner == who                                 # (f1025) only the one who left it takes it back
    row = results.result("carried" if loose else "gained", {"what": what}, of=who, ref=fact.ref, item=next(iter(increments)), count=count,
                         line=(template if mine else MOVES[("lying", to)]["line"]).format(what=what),
                         say=f"The player took {'back ' if mine else ''}{what}.", carry=True, **for_eyes(fact))
    operation.transfer(who, "in", what, row)
    return Transfer(n, count, (Debit("", "kept", fact.ref, held.id, count),), tuple(Credit(who, to, "", uid, k) for uid, k in increments.items()),
                    (held.thing,), "" if count == n else "short", (row,))


def pour(store, fact, into) -> None:
    """(f1001) Everything one standing fact holds goes to another by its own identity: no character's hand is in it, so no seat is asked."""
    for ref in fact.data["things"]:
        objects.hand_on(store, store.load_entity(ref), into.ref, into.place)
    for part in ("items", "things", "coin"):
        into.data[part] += fact.data[part]
        fact.data[part] = type(fact.data[part])()
    store.save_entity(fact)
    store.save_entity(into)


def holds(ws, actor_id: str, ref: Ref) -> Ref | None:
    """(f1001) The character's own thing this ref names, as it is now, or None: worn, in the pack or in the hand, and the same thing."""
    if ref.store not in ("worn", "pack", "hand") or ref.owner != actor_id:
        return None
    live = [r for r in reach(ws, actor_id, (ref.store,)) if r == ref]
    if len(live) != 1 or ref.store == "hand" and (_identity(live[0].thing) is None or _identity(live[0].thing) != _identity(ref.thing)):
        return None
    return live[0]


def movable(ws, actor_id: str, thing_ref: str) -> Ref | None:
    """(f1008) A loose thing lying in this character's reach, as the lot a standing fact can take, or None: what is too heavy stays."""
    e = next((e for e in objects.within_reach(ws, actor_id) if e.ref == thing_ref and _identity(e) and not objects.heavy(e)), None)
    return _lying(ws.player_of(actor_id).location, e) if e is not None else None


def on_ground(ws, actor_id: str, name: str) -> Ref | None:
    """(f1019) The item lying on the ground here that a name means: one the name is a name of, never one that only shares a word with it."""
    known = lambda it: (*inventory.lot_names(it, ws.world), items.base_of(it).name)
    return resolve((r for r in reach(ws, actor_id, ("ground",)) if any(objects.same_thing(name, x) for x in known(r.thing))), name).ref


def unowned(ws, actor_id: str, thing_ref: str) -> Ref | None:
    """(f1017) A loose thing here that an act may simply take up or put elsewhere: movable, and nobody's but theirs. Another's is taken
    only by the steal action, with all that follows it; one fixed at a spot has a hand's own rules."""
    lot = movable(ws, actor_id, thing_ref)
    return lot if lot is not None and lot.thing.owner in ("", actor_id) and "physical_item" not in lot.thing.data else None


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


def require_operation(ws, actor_id: str):
    """(c269) The open operation, which must be this character's own on this scene and its save row."""
    op = operation.current()
    if (not actor_id or op is None or op.actor != actor_id
            or op.move_origin is None or op.move_origin[0] != id(ws)):
        raise ValueError("a transfer requires the character's bound operation")
    verify_move_row(ws, op)
    return op


def move(ws, actor_id: str, ref: Ref, to: str, n: int = 1, reach_to: str = "like", room: int | None = None, fact: str = "") -> Transfer:
    """(c269) Recheck a selected lot in its actor's save operation before giving credit for moving it. (f1001) `fact`: the standing
    fact a thing goes into; one that comes out names its fact as its place. Who may take or end a fact is engine/lasting.py's to say."""
    op = operation.current()
    if op is not None and op.move_origin is not None:
        op.verify_move_row = True
    pair = (ref.store, to)
    if pair not in PAIRS or reach_to not in REACHES or type(n) is not int or n <= 0:
        raise ValueError("invalid route, reach or quantity")
    if to == "pack" and (type(room) is not int or room < 0):
        raise ValueError("pack entry requires a nonnegative slot limit")
    if bool(fact) != (to == "kept"):
        raise ValueError("a thing goes into a standing fact, and only there")
    op = require_operation(ws, actor_id)
    if ref.owner != (actor_id if ref.store in ("hand", "pack", "worn") else ""):
        raise ValueError("the selected store belongs to another character")
    standing = None
    if "kept" in pair:
        from engine import lasting
        standing = lasting.standing(ws.store, fact or ref.place)
        if standing is None:
            return Transfer(n, why="gone")
    live = lasting.refs(ws.store, standing) if ref.store == "kept" else reach(ws, actor_id, (ref.store,))
    if ref.store == "pack" and len({r.id for r in live}) != len(live):
        raise ValueError("duplicate pack lot ID")
    held = next((r for r in live if r == ref), None)
    if held is None:
        return Transfer(n, why="gone")
    template = MOVES[pair]["line"]
    if ("kept" in pair or to == "spent") and is_loose(held):
        if _identity(held.thing) is None or _identity(ref.thing) != _identity(held.thing):
            return Transfer(n, why="gone")
    if to == "kept":
        transfer = _into_fact(ws, actor_id, held, standing, n, template)
    elif to == "spent":
        transfer = _use_up(ws, actor_id, held, n, template)
    elif ref.store == "kept":
        transfer = _out_of_fact(ws, actor_id, held, standing, to, n, room, template)
    elif ref.store == "pack":
        transfer = _drop_pack(ws, actor_id, held.thing, n, reach_to, template)
    elif ref.store in ("hand", "lying"):
        identity = _identity(held.thing)
        if identity is None or _identity(ref.thing) != identity:
            return Transfer(n, why="gone")
        transfer = (_into_pack(ws, actor_id, held, n, room, template) if to == "pack"
                    else _move_object(ws, actor_id, held, to, n, template))
    else:
        transfer = _into_pack(ws, actor_id, held, n, room, template)
    if transfer.credits or to == "spent" and transfer.delivered:
        op.moved.append(transfer)
    op.unfinished_move = False
    return transfer
