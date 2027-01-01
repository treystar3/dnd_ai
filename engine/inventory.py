"""The pack, the item box and the ground: stacking, slots, finding items by name, goods and recipes.

Goods (herbs, food, consumables) and raw materials stack; gear takes a slot per piece.
"""

import itertools
import re
from dataclasses import dataclass
from pathlib import Path

import yaml
from core import yamlio
from pydantic import BaseModel

from core.models import Item
from engine import items
from engine import streams

ROOT = Path(__file__).resolve().parent.parent
RULES = yamlio.safe_load((ROOT / "data" / "rules" / "inventory.yaml").read_text(encoding="utf-8"))
RAW_STACK = 10
MADE_TO_ORDER = "made to order"     # (f972) the source of a piece a crafter made for the player: never "your own work"


class Good(BaseModel):
    id: str
    name: str
    kind: str                       # herb | food | consumable | book
    price: int
    stack: int = 10
    restores: dict[str, float] = {}
    feeds: float = 0                # hunger cleared when eaten (engine/needs.py)
    cures: list[str] = []
    combat: bool = False
    grows_in: dict[str, float] = {}
    drops_from: list[str] = []
    description: str = ""
    rank: int = 0                   # a book (f397): the spell rank it teaches (engine/spells.py)
    mass: bool = False              # (f545's review) said as a mass ("some salt"), never counted ("three salts")


class Ingredient(BaseModel):
    good: str = ""
    kind: str = ""
    meat: bool = False      # any food that comes from a creature (goods with drops_from): what a cooked meal is made of
    count: int = 1


class Recipe(BaseModel):
    id: str
    makes: dict[str, int]
    ingredients: list[Ingredient]


GOODS = {g["id"]: yamlio.row(Good, g, "goods.yaml")           # (f622) no key the model does not know
         for g in yamlio.safe_load((ROOT / "data" / "world" / "goods.yaml").read_text(encoding="utf-8"))}
RECIPES = {r["id"]: yamlio.row(Recipe, r, "recipes.yaml")
           for r in yamlio.safe_load((ROOT / "data" / "rules" / "recipes.yaml").read_text(encoding="utf-8"))}
for _r in RECIPES.values():
    for _g in list(_r.makes) + [i.good for i in _r.ingredients if i.good]:
        if _g not in GOODS:
            raise ValueError(f"recipes.yaml {_r.id}: unknown good '{_g}'")


def good_named(name: str) -> str:
    """(f545) The good a name means, as find() would match it among one of every good, without minting an item for each (which drew
    one id per good from the ids stream, so every good added moved the ids of every later thing in that turn). "" when none."""
    words = [w.rstrip("s") for w in name.lower().replace("-", " ").split() if w not in ("the", "my", "a", "an", "some", "of")]
    best, best_score = "", 0
    base = items.CATALOG["goods"].name
    for gid, g in GOODS.items():
        text = f"{g.name} {gid}  {base}".lower().replace("_", " ")
        score = sum(1 for w in words if w and w in text)
        if score > best_score:
            best, best_score = gid, score
    return best


# (f980) The game's own things whose name ends in one of these keep the e in the singular: "handaxes" is a handaxe, "boxes" a box.
E_NOUNS = {word for name in (*(b.name for b in items.CATALOG.values()), *(g.name for g in GOODS.values()))
           for word in re.findall(r"[a-z]+", name.lower()) if word.endswith(("che", "she", "sse", "xe"))}


def _stem(w: str) -> str:
    """A word as one of its kind: 'sacks' and 'sack', 'torches' and 'torch', 'leaves' and 'leaf'."""
    if w[:-1] in E_NOUNS and w.endswith("s"):
        return w[:-1]
    if w.endswith("ves") and len(w) > 4:
        return w[:-3] + "f"
    if w.endswith(("ches", "shes", "sses", "xes")) and len(w) > 4:
        return w[:-2]
    return w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w


def _plain_words(text: str) -> list[str]:
    import re
    return [_stem(w) for w in re.findall(r"[a-z]+", (text or "").lower().replace("_", " "))]


def _head(name: str) -> str:
    """The word a good's name is: its last, or the one before "of" ("lamp oil" is oil; a "tome of the second circle" a tome)."""
    w = _plain_words(name)
    return (w[:w.index("of")] or w)[-1] if "of" in w else (w[-1] if w else "")


AFTER_HEAD = r"[,;!?.]|\b(?:for|with|to|until|till|tonight|from|so|please|that|which|because|at|in|near|by)\b"


def asked_part(text: str) -> str:
    """(f655) What is asked for, less a phrase after it that says for whom, how long, where or why ("a room for the night": a room)."""
    import re
    low = " ".join((text or "").lower().replace("_", " ").split())
    m = re.search(AFTER_HEAD, low)
    return (low[:m.start()].strip() if m and low[:m.start()].strip() else low)


def asked_head(text: str) -> str:
    """(f655) The word a request or a ware's name ends in, before any such phrase ("rope to climb with": rope; "a sack of salt": salt)."""
    w = _plain_words(asked_part(text))
    return w[-1] if w else ""


FORMS = {_stem(w) for w in RULES.get("good_forms") or ()}
TRIFLES = {_stem(w) for w in RULES.get("trifles") or ()}
_SMALL = {"of", "the", "a", "an", "some", "two", "three", "few", "and", "for", "with", "from", "to", "at", "in", "on", "by", "per", "or",
          "one", "your", "my", "their", "her", "his", "its", "our", "night", "day"}


def is_good(name: str) -> str:
    """(f545) The good a thing someone hands over IS, or "" when it only mentions one. It is that good when it names one (a word of the
    good's name, whole) and ends in that good's own word or a form or measure of a good ("a jar of wine", "two sacks of salt",
    "moonpetal flowers", "venison jerky", "a clove of garlic"); it is not when it ends in another thing ("a rope ladder", "a
    cloth-wrapped key", "a sealed letter" is no sealed codex) or is a trifle of one ("a scrap of cloth", "a length of rope"). A raw
    material by name is no story object either (data/world/materials.yaml): its own name answers with a material's id prefixed. A
    stack's count as label() writes it ("candles x3") is no part of what it is."""
    words = _plain_words(re.sub(r"\s+x\d+\s*$", "", name or ""))
    if not words:
        return ""
    head = words[-1]
    first = words[:words.index("of")] if "of" in words else []
    if set(first) & TRIFLES:
        return ""
    best, size = "", 0
    for gid, g in GOODS.items():
        own = {w for w in _plain_words(g.name) + _plain_words(gid) if w not in _SMALL}
        hits = own & set(words)
        if hits and (head == _head(g.name) or head in FORMS) and len(hits) > size:
            best, size = gid, len(hits)
    if best:
        return best
    for m in items.MATERIALS.values():
        mw = _plain_words(m.name)
        if mw and all(w in words for w in mw):
            return f"material:{m.id}"
    return ""


def good_name(found: str) -> str:
    """(f680) The name of what is_good found: a good's own name, or a raw material's ("material:<id>")."""
    if found.startswith("material:"):
        m = items.MATERIALS.get(found.split(":", 1)[1])
        return m.name if m is not None else found.split(":", 1)[1].replace("_", " ")
    return GOODS[found].name if found in GOODS else found.replace("_", " ")


def category_word(cat: str) -> str:
    """A category as a sentence says it: "trade goods", never "trade"."""
    return {"trade": "trade goods"}.get(cat, cat)


def ware_words(ware) -> set[str]:
    """(f545's review) The words a ware is known by: its id's and its good's name, and its own name's but the measure it is sold in
    ("a sack of salt" is salt, never "sack", which names grain as well)."""
    out = set(_plain_words(ware.id))
    if ware.kind == "item" and ware.item in GOODS:
        out |= set(_plain_words(GOODS[ware.item].name))
    out |= {w for w in _plain_words(ware.name) if w not in FORMS}
    return {w for w in out if w not in _SMALL and len(w) > 2}


def make_good(good_id: str, quantity: int = 1) -> Item:
    g = GOODS[good_id]
    return Item(uid=items.new_uid(), base="goods", name=g.name, good=good_id, quantity=quantity)


def stack_size(item: Item) -> int:
    if item.good:
        return GOODS[item.good].stack
    if item.base == "raw_material":
        return RAW_STACK
    return 1


def label(item: Item, *, origin: bool = False) -> str:
    name = items.display_name(item, origin=origin)
    return f"{name} x{item.quantity}" if item.quantity > 1 else name


def gained_say(label: str) -> str:
    """(f891) A gain's row say, in the past: still true once a later step or turn has used, sold or dropped the thing."""
    return f"{label} went into the player's pack."


def unit_value(item: Item) -> int:
    return GOODS[item.good].price if item.good else items.price(item)


def category(item: Item) -> str:
    if item.good:
        return GOODS[item.good].kind
    if item.base == "raw_material":
        m = items.material_of(item)
        return m.family if m else "material"
    b = items.base_of(item)
    if b.is_weapon:
        return "weapon"
    return "jewelry" if b.slot in ("neck", "ring") else "armor"


def plan_add(bag: list[Item], item: Item, capacity: int) -> tuple[list[tuple[Item | None, int]], int]:
    """(c270) Plan the actual receiving slots without changing a lot or drawing an ID."""
    plan = []
    left = item.quantity
    size = stack_size(item)
    if size > 1:
        for have in bag:
            if left <= 0:
                break
            if have.quantity < size and interchangeable_lots(have, item):
                moved = min(size - have.quantity, left)
                plan.append((have, moved))
                left -= moved
    for _ in range(capacity - len(bag)):
        if left <= 0:
            break
        moved = min(size, left)
        plan.append((None, moved))
        left -= moved
    return plan, left


def add(bag: list[Item], item: Item, capacity: int, *, credited: dict[str, int] | None = None,
        keep_uid: bool = False, reserved_ids=()) -> Item | None:
    """Apply the receiving plan and return the part that did not fit."""
    plan, left = plan_add(bag, item, capacity)
    occupied = {it.uid for it in bag} | set(reserved_ids)
    for stack, moved in plan:
        if stack is None:
            uid = item.uid if keep_uid and len(plan) == 1 and not left and item.uid not in occupied else ""
            if not uid:
                uid = items.new_uid(reserved=occupied | {item.uid})
            occupied.add(uid)
            stack = item.model_copy(deep=True, update={"uid": uid, "quantity": moved})
            bag.append(stack)
        else:
            stack.quantity += moved
        if credited is not None:
            credited[stack.uid] = moved
    return item.model_copy(update={"quantity": left}) if left else None


def fits(bag: list[Item], item: Item, capacity: int) -> bool:
    """(f417) Whether all of it would go in, without putting it there: a road find is told as taken only when it will be."""
    _, left = plan_add(bag, item, capacity)
    return left == 0


def interchangeable_lots(first: Item, other: Item) -> bool:
    """(c169) Units drawn from distinct lots can substitute for one another only with their full provenance intact."""
    ignored = {"uid", "quantity"}
    return (stack_size(first) > 1 and (first.base, first.good) == (other.base, other.good)
            and first.model_dump(exclude=ignored) == other.model_dump(exclude=ignored))


same_stack = interchangeable_lots   # (c270) Counting, spending and receiving use the same physical stacks.


def by_uid(bag: list[Item], uid: str) -> Item | None:
    matches = [it for it in bag if it.uid == uid]
    return matches[0] if len(matches) == 1 and matches[0].quantity > 0 else None


@dataclass(frozen=True)
class LotSelection:
    item: Item | None = None
    choices: tuple[str, ...] = ()
    unavailable: bool = False
    qualified: bool = False
    lots: tuple[str, ...] = ()          # (f1235) the uid each choice stands for, in the same order

    @property
    def question(self) -> str:
        """(f1235) The refusal with each choice numbered: asked where the next line can answer it."""
        each = [f"{i}. {c}" for i, c in enumerate(self.choices, 1)]
        return "" if len(each) < 2 else "Which one: " + ", ".join(each[:-1]) + " or " + each[-1] + "?"

    @property
    def refusal(self) -> str:
        if len(self.choices) < 2:
            return ""
        return "Which one: " + ", ".join(self.choices[:-1]) + " or " + self.choices[-1] + "?"


def _origin_tables(world):
    if world is None:
        from world.loader import authored
        world = authored()
    cached = hasattr(world, "cache")
    families = world.cache("lot_origins") if cached else {}
    things = world.cache("lot_thing_names") if cached else {}
    if families:
        return families, things
    from engine import behaviors
    terms = {f: [f.replace("_", " ")] for f in behaviors.FAMILIES}
    for good in GOODS.values():
        for creature in good.drops_from:
            beast = world.bestiary.get(creature)
            if beast:
                terms.setdefault(beast.family, [beast.family.replace("_", " ")]).extend(
                    (creature.replace("_", " "), beast.name.casefold(), good.name))
                # (f956) A good's own name among its beasts' terms is also a thing's whole name: "one venison" counts venison.
                things[good.name] = True
    families.update((family, tuple(dict.fromkeys(names))) for family, names in terms.items())
    return families, things


def _family_names(world):
    return _origin_tables(world)[0]


def _counted_things(phrase, own_names, holder, world):
    """(f956) The thing names not typed in a bracket: after "one" they are counted, not an origin; the bracket is _qualifiers' to read."""
    bracketed = {_tokens(value) for marker, value, _ in _qualifiers(phrase, own_names, holder, world) if marker == "("}
    return {term for term in _origin_tables(world)[1] if _tokens(term) not in bracketed}


def origin_terms(item: Item, world=None) -> tuple[str, ...]:
    """(c270) A saved family also answers to the creatures and ingredients that yield it."""
    return _family_names(world).get(item.origin, (item.origin.replace("_", " "),)) if item.origin else ()


def _own_names(item):
    catalog = items.material_of(item) if item.base == "raw_material" else GOODS.get(item.good)
    return tuple(dict.fromkeys((item.name, catalog.name if catalog else item.name)))


def _plural_noun(name):
    from engine.quests import plural
    end = min((i for prep in (" of ", " for ") if (i := name.find(prep)) >= 0), default=len(name))
    return plural(name[:end]) + name[end:]


def _noun_forms(names, plurals):
    return tuple(dict.fromkeys((*names, *(_plural_noun(n) for n in names)))) if plurals else tuple(names)


def _origin_labels(own, origins, plurals, things=()):
    """(f956) Each origin label, its family word, and whether that word leads the label or ends it."""
    nouns = dict.fromkeys((*own, *(_head(noun) for noun in own), "one"))
    nouns = _noun_forms(nouns, plurals)
    for term in origins:
        for noun in nouns:
            yield f"{term} {noun}", term, True
            if noun != "one" or term not in things:
                # (f956) Read as words, "one (venison)" is "one venison", a count of a thing; a typed bracket is read by _qualifiers.
                yield f"{noun} ({term})", term, False
            yield f"{noun} from {term}", term, False
            yield f"{noun} from the {term}", term, False


def _from_origins(own, origins, plurals, things=()):
    return (label for label, _, _ in _origin_labels(own, origins, plurals, things))


def lot_names(item: Item, world=None, *, plurals=False) -> tuple[str, ...]:
    """(c270) Complete references to this stock, also used by the merchant's whole-gift check."""
    return _lot_labels(item, world, plurals, ())


def _lot_labels(item, world, plurals, things):
    own = _own_names(item)
    nouns = _noun_forms(own, plurals)
    names = [*nouns, items.origin_name(item), items.display_name(item, origin=True)]
    good = GOODS.get(item.good)
    if good and good.kind == "food":
        names.extend(_noun_forms((_head(good.name),), plurals))
    if item.title:
        names.append(item.title)
        for noun in nouns:
            names.extend((f"{noun} called {item.title}", f"{noun} named {item.title}"))
    if item.source:
        for noun in nouns:
            names.extend((f"{noun} from {item.source}", f"{noun} ({item.source})"))
    if item.origin:
        names.extend(_from_origins(own, origin_terms(item, world), plurals, things))
    return tuple(dict.fromkeys(name for name in names if name))


def _tokens(text: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[^\W_]+", text.casefold()))


def _spans(words, term):
    size = len(term)
    return ((i, i + size) for i in range(len(words) - size + 1) if size and words[i:i + size] == term)


def lot_quantity(item: Item, clause: str, world=None) -> int | None:
    """(c270) Only a quantity immediately before a complete reference counts toward this transfer."""
    from engine import figures
    words = _tokens(clause)
    starts = {start for label in lot_names(item, world, plurals=True)
              for start, _ in _spans(words, _tokens(label)) if start}
    for start in sorted(starts):
        word = words[start - 1]
        if word in figures.WORD_NUM:
            return figures.WORD_NUM[word]
        if word.isdecimal():
            try:
                return int(word)
            except ValueError:
                return None
    return None


def _origin_spans(words, own, origins, things):
    """(f956) Where a thing's origin labels stand in the words: (start, end, label, whether its family word lies inside one of the
    thing's own names as typed)."""
    own_spans = {span for name in _noun_forms(own, True) for span in _spans(words, _tokens(name))}
    for label, term, leads in _origin_labels(own, origins, True, things):
        size, label = len(_tokens(term)), _tokens(label)
        for start, end in _spans(words, label):
            at = start if leads else end - size
            yield start, end, label, any(a <= at and at + size <= b for a, b in own_spans)


def _family_spans(words, own_names, world, things):
    mentioned = {term for terms in _family_names(world).values() for term in terms if any(_spans(words, _tokens(term)))}
    if not mentioned:
        return
    for names in own_names:
        for start, end, _, inside in _origin_spans(words, names, mentioned, things):
            # (f956) A family word inside the thing's own name is part of it: the wolf of wolf hide, the venison of "venison one".
            if not inside:
                yield start, end


def kind_key(item: Item):
    if item.good or item.base == "raw_material":
        return item.base, item.good, item.material
    return item.base, item.material, item.name.casefold()


def _named_kinds(stock, phrase, *, full_only):
    words = _tokens(phrase)
    if not words:
        return [], 0
    partial = [w.rstrip("s") for w in words if w not in ("the", "my", "a", "an", "some", "of")]
    best, kinds = (0, 0), []
    for item, names in stock:
        if full_only:
            terms = names
        else:
            ordinary_names = {_tokens(label) for label in _noun_forms(_own_names(item), True)}
            terms = (term for term in names if term not in ordinary_names)
        full = max((len(term) for term in terms if any(_spans(words, term))), default=0)
        score = 0
        if not full_only:
            ordinary = f"{items.display_name(item)} {item.good} {item.material} {items.base_of(item).name}".lower().replace("_", " ")
            score = sum(1 for w in partial if w and w in ordinary)
        rank = (full, score)
        if rank > best:
            best, kinds = rank, [kind_key(item)]
        elif rank == best and rank != (0, 0) and kind_key(item) not in kinds:
            kinds.append(kind_key(item))
    return kinds, best[0]


LOT_QUALIFIER = re.compile(r"\b(called|named|from|with)\s+|\(", re.I)
LABEL_END = re.compile(r"\s+(?:" + AFTER_HEAD + r"|\b(?:I|before|after|while)\b)", re.I)
PACK_NAMES = frozenset({"pack", "bag"})
STASH_NAMES = frozenset({"box", "item box", "stash"})


def _qualifiers(phrase, own_names, holder, world):
    """(c270) A title or supplier is a constraint even after its last lot has gone."""
    marks = list(LOT_QUALIFIER.finditer(phrase))
    if not marks:
        return
    heads = {word for names in own_names for noun in names if noun
             for word in (_head(noun), _tokens(noun)[-1])} | {"one"}
    ends = {form for head in heads for form in _noun_forms((head,), True)}
    for match in marks:
        before = _tokens(phrase[:match.start()])
        noun = next((i for i in range(len(before) - 1, -1, -1) if before[i] in ends), None)
        if noun is None:
            continue
        between = before[noun + 1:]
        prepared = bool(between and between[-1] in {"made", "cooked", "prepared"})
        if between and not prepared and between[0] not in {"i", "we", "you", "he", "she", "they", "that", "which"}:
            continue
        marker = (match[1] or "(").lower()
        value = _said(phrase[match.end():])
        closer = ")" if marker == "(" else {'"': '"', "“": "”", "'": "'", "‘": "’"}.get(value[:1])
        if closer:
            value = (value if marker == "(" else value[1:]).partition(closer)[0]
        bare = value.removeprefix("the ").removeprefix("my ").rstrip(".!?")
        if marker == "from" and bare.removesuffix(" here") in holder:
            continue
        if marker == "from" and bare.endswith(" hunt"):
            yield "hunt", bare.removesuffix(" hunt").removeprefix("our "), True
            continue
        if marker == "with" and not prepared and not any(_matches_label(bare, term, False)
                for family in _family_names(world).values() for term in family):
            continue
        yield marker, value, bool(closer)


def _matches_label(value, label, exact):
    text = _said(label)
    if not text or not value.startswith(text):
        return False
    rest = value[len(text):]
    return not rest or (not exact and (rest[0] in ".,;!?)" or bool(LABEL_END.match(rest))))


def _qualified_lots(candidates, phrase, world, holder):
    eligible = set(range(len(candidates)))
    qualifiers = list(_qualifiers(phrase, (_own_names(it) for it, _ in candidates), holder, world))
    for marker, value, exact in qualifiers:
        matching = set()
        for index, (it, _) in enumerate(candidates):
            if marker in {"called", "named"}:
                labels = (it.title,)
            elif marker in {"hunt", "with"}:
                labels = origin_terms(it, world)
            else:
                labels = (it.source, *origin_terms(it, world))
            if any(_matches_label(value, label, exact) or
                   (marker in {"from", "with"} and _matches_label(value.removeprefix("the "), label, exact))
                   for label in labels):
                matching.add(index)
        eligible &= matching
    return eligible, bool(qualifiers)


def _narrow_lots(candidates, phrase, world, holder, first_kind=None):
    own_names = {_own_names(it) for it, _ in candidates}
    words, things = _tokens(phrase), _counted_things(phrase, own_names, holder, world)
    family_spans = list(_family_spans(words, own_names, world, things))
    eligible, qualified = _qualified_lots(candidates, phrase, world, holder)
    qualified = qualified or bool(family_spans) or any(it.title and any(_spans(words, _tokens(it.title))) for it, _ in candidates)
    if first_kind and not qualified:
        eligible = {i for i in eligible if kind_key(candidates[i][0]) == first_kind}
    own = {}
    for it, names in candidates:
        own.setdefault(kind_key(it), set()).add(names[0])
    hits = {}
    for i, (it, names) in enumerate(candidates):
        if i not in eligible:
            continue
        terms = names if len(own[kind_key(it)]) > 1 else names[1:]
        own_words = {_tokens(name) for name in _noun_forms(_own_names(it), True)}
        # (f956) As in _family_spans: "venison one" in "the venison, one at a time" names no lot of venison.
        within = {(start, end, label) for start, end, label, inside
                  in _origin_spans(words, _own_names(it), origin_terms(it, world), things) if inside and label not in own_words}
        for term in terms:
            for span in _spans(words, term):
                if (*span, term) in within:
                    continue
                hits.setdefault(span, set()).add(i)
    # (c270) A named family may already be gone; a remaining serving cannot stand in for it.
    for span in family_spans:
        hits.setdefault(span, set())
    if not eligible:
        return [], True, qualified
    for (start, end), lots in hits.items():
        if not any((a, b) != (start, end) and a <= start and end <= b for a, b in hits):
            if not lots:
                return [], True, qualified
            eligible &= lots
    return [it for i, (it, _) in enumerate(candidates) if i in eligible], False, qualified


def choose_lot(lots, *, unambiguous=False, qualified=False) -> LotSelection:
    if not lots:
        return LotSelection()
    first = lots[0]
    if unambiguous:
        same = all(interchangeable_lots(first, it) or alike(first, it) for it in lots[1:])
    else:
        same = all((first.name, first.origin, first.title, first.source) == (it.name, it.origin, it.title, it.source)
                   for it in lots[1:])
    if same:
        return LotSelection(first, qualified=qualified)
    first_of = {}
    for it in lots:
        first_of.setdefault(items.display_name(it, origin=True) + (f" ({it.source})" if it.source else ""), it.uid)
    return LotSelection(choices=tuple(first_of), lots=tuple(first_of.values()), qualified=qualified)


def select_lot(bag: list[Item], name: str, *, clause: str | None = None, world=None,
               unambiguous: bool = False, holder=PACK_NAMES) -> LotSelection:
    """(c270) The reader can name the good; only the step's own words can distinguish its lots."""
    if clause == "" or (not bag and clause is None):
        return LotSelection()
    said = name if clause is None else clause
    things = _counted_things(said, {_own_names(it) for it in bag}, holder, world)
    stock = [(it, tuple(dict.fromkeys(_tokens(label) for label in _lot_labels(it, world, True, things)))) for it in bag]
    read, _ = _named_kinds(stock, name, full_only=False)
    if read and clause:
        from engine import holding
        if holding.missing_lot_name(bag, name, clause, world):
            return LotSelection(unavailable=True)
    heard, heard_length = _named_kinds(stock, said, full_only=True) if clause is not None or not read else ([], 0)
    kinds = read or heard
    if not kinds:
        if clause:
            possible = {_own_names(it) for it in bag}
            possible.update((good.name,) for good in GOODS.values())
            possible.update((base.name,) for base in items.CATALOG.values())
            return LotSelection(unavailable=any(_qualifiers(clause, possible, holder, world)) or
                                any(_family_spans(_tokens(clause), possible, world, things)))
        return LotSelection()
    if read and heard:
        common = [kind for kind in read if kind in heard]
        if not common:
            return LotSelection()
        # (c270) A more specific name in this clause settles a tied reading.
        if len(read) > 1:
            named, named_length = _named_kinds(stock, name, full_only=True)
            if heard != named or heard_length > named_length:
                kinds = common
    candidates = [(it, labels) for it, labels in stock if kind_key(it) in kinds]
    narrowed, unavailable, qualified = _narrow_lots(candidates, said, world, holder, None if unambiguous else kinds[0])
    if unavailable or not narrowed:
        return LotSelection(unavailable=True)
    return choose_lot(narrowed, unambiguous=unambiguous, qualified=qualified)


def find(bag: list[Item], name: str, *, unambiguous: bool = False) -> Item | None:
    """The best match for something the player named: 'the draught', 'wolf hides', 'my old sword'."""
    return select_lot(bag, name, unambiguous=unambiguous).item


def fight_healer(bag: list[Item]) -> Item | None:
    """(f854) The first thing in the bag usable in a fight that restores health: what a hand-over falls back on, and what the
    first-time notes name."""
    return next((i for i in bag if i.good in GOODS and GOODS[i.good].combat and "health" in GOODS[i.good].restores), None)


def take(bag: list[Item], name: str, count: int = 1) -> Item | None:
    """Remove up to count of the named item from a bag (across stacks). Returns what was removed."""
    first = find(bag, name)
    return take_item(bag, first, count) if first else None


def stacked_count(bag: list[Item], item: Item) -> int:
    """(f822) How many of this item the bag holds, across the stacks it stacks with (one for a thing that does not stack)."""
    return sum(b.quantity for b in bag if same_stack(b, item)) if stack_size(item) > 1 else 1


def alike(a: Item, b: Item) -> bool:
    """(f822) Two pieces of gear the same in everything but the uid: nothing a player can see tells them apart."""
    return a.model_dump(exclude={"uid"}) == b.model_dump(exclude={"uid"})


def plan_lot_move(source: list[Item], destination: list[Item], uid: str, count: int, capacity: int,
                  *, eligible_uids: set[str] | None = None) -> tuple[str, list[tuple[Item, int]]]:
    """(c170) Before requesting consent, distinguish available custody from enough space for its actual lots."""
    if source is destination or not uid or type(count) is not int or count <= 0:
        return "unavailable", []
    ids = {lot.uid for lot in source + destination}
    if len(ids) != len(source) + len(destination):
        return "unavailable", []
    eligible = [lot for lot in source if eligible_uids is None or lot.uid in eligible_uids]
    first = next((lot for lot in eligible if lot.uid == uid), None)
    if first is None or (first.good and first.good not in GOODS):
        return "unavailable", []
    candidates = [first]
    if stack_size(first) > 1 and count > first.quantity:
        candidates.extend(lot for lot in eligible if lot.uid != uid
                          and interchangeable_lots(first, lot))
    elif stack_size(first) == 1 and first.quantity != 1:
        return "unavailable", []
    elif stack_size(first) == 1 and count > 1:                 # (f980) "both daggers": pieces nothing tells apart
        candidates.extend(lot for lot in eligible if lot.uid != uid and alike(first, lot))

    plan = []
    left = count
    for lot in candidates:
        if lot.quantity < 1:
            return "unavailable", []
        amount = min(left, lot.quantity)
        plan.append((lot, amount))
        left -= amount
        if left == 0:
            break
    if left:
        return "unavailable", []
    if len(destination) + len(plan) > capacity:
        return "capacity", []
    return "ready", plan


def move_lots(source: list[Item], destination: list[Item], uid: str, count: int, capacity: int,
              *, eligible_uids: set[str] | None = None) -> list[Item]:
    """(c169) Move an exact quantity between holders, keeping each lot's identity and provenance. Empty means neither bag changed."""
    _, plan = plan_lot_move(source, destination, uid, count, capacity, eligible_uids=eligible_uids)
    if not plan:
        return []
    ids = {lot.uid for lot in source + destination}

    moved = []
    for lot, amount in plan:
        if amount == lot.quantity:
            moved.append(lot)
        else:
            new_uid = items.new_uid(reserved=ids)
            moved.append(lot.model_copy(deep=True, update={"uid": new_uid, "quantity": amount}))

    for lot, amount in plan:
        if amount == lot.quantity:
            source.remove(lot)
        else:
            lot.quantity -= amount
    destination.extend(moved)
    return moved


def take_item(bag: list[Item], first: Item, count: int = 1, *, exact=False) -> Item | None:
    """(f822) take() for an item already found: up to count of it, across the stacks it stacks with."""
    if exact:
        moved = move_lots(bag, [], first.uid, count, 1, eligible_uids={first.uid})
        return moved[0] if moved else None
    first = by_uid(bag, first.uid)
    if first is None:
        return None
    if stack_size(first) == 1:
        bag.remove(first)
        return first
    wanted = max(1, count)
    if wanted < first.quantity:
        occupied = {it.uid for it in bag}
        uid = items.new_uid(stream="lot_splits", reserved=occupied)
        piece = first.model_copy(deep=True, update={"uid": uid, "quantity": wanted})
        first.quantity -= wanted
        return piece
    bag.remove(first)
    got = first.quantity
    for have in list(bag):
        if got == wanted:
            break
        if not interchangeable_lots(first, have):
            continue
        moved = min(have.quantity, wanted - got)
        have.quantity -= moved
        got += moved
        if have.quantity <= 0:
            bag.remove(have)
    return first if got == first.quantity else first.model_copy(update={"quantity": got})


def pieces_of(bag: list[Item], first: Item, count: int) -> list[Item]:
    """(f980) The lots a count of this item takes: a stack is one lot, gear is a piece each, alike to the first."""
    if stack_size(first) > 1:
        return [first]
    return [first, *(it for it in bag if it.uid != first.uid and alike(first, it))][:max(1, count)]


def take_pieces(bag: list[Item], first: Item, count: int = 1) -> list[Item]:
    """(f980) take_item() for a count that gear answers too: up to count of it, as one stack or as so many alike pieces."""
    return [got for lot in pieces_of(bag, first, count) if (got := take_item(bag, lot, count))]


def as_one(pieces: list[Item]) -> Item:
    """(f980) Alike pieces as one lot, for the words that tell of them; never stored."""
    return pieces[0].model_copy(update={"quantity": sum(p.quantity for p in pieces)})


def matches(item: Item, good: str = "", kind: str = "", meat: bool = False) -> bool:
    if not item.good:
        return False
    g = GOODS[item.good]
    return item.good == good or bool(kind and g.kind == kind) or bool(meat and g.kind == "food" and g.drops_from)


def count_of(bag: list[Item], good: str = "", kind: str = "", meat: bool = False) -> int:
    return sum(i.quantity for i in bag if matches(i, good, kind, meat))


def remove_goods(bag: list[Item], good: str = "", kind: str = "", count: int = 1, meat: bool = False) -> list[Item]:
    """Take the ingredients out of the bag. Returns the stacks they came from, for whatever the product inherits from them (an origin)."""
    taken = []
    for have in [i for i in bag if matches(i, good, kind, meat)]:
        moved = min(have.quantity, count)
        have.quantity -= moved
        count -= moved
        taken.append(have)
        if have.quantity <= 0:
            bag.remove(have)
        if count <= 0:
            break
    return taken


def can_craft(bag: list[Item], recipe: Recipe) -> list[str]:
    """Missing ingredients, as words. Empty when the recipe can be made."""
    missing = []
    for ing in recipe.ingredients:
        have = count_of(bag, ing.good, ing.kind, ing.meat)
        if have < ing.count:
            what = GOODS[ing.good].name if ing.good else ("any meat" if ing.meat else f"any {ing.kind}")
            missing.append(f"{ing.count - have} more {what}")
    return missing


def find_recipe(name: str) -> Recipe | None:
    key = name.lower().replace(" ", "_").rstrip("s")
    for r in RECIPES.values():
        names = [r.id] + [GOODS[g].name for g in r.makes]
        if any(key in n.replace(" ", "_") or n.replace(" ", "_").rstrip("s") in key for n in names):
            return r
    return None


def ground_items(state, now: int) -> list[Item]:
    """Items still lying in a place; drops ones that have been there too long. (f1177) No two piles answer to one id."""
    limit, seen = RULES["ground_days"] * 1440, set()
    state.ground = [g for g in state.ground if now - g["minute"] < limit]
    for g in state.ground:
        uid = g["item"]["uid"]
        g["item"]["uid"] = next(u for u in itertools.chain([uid], (f"{uid}~{n}" for n in itertools.count(2))) if u not in seen)
        seen.add(g["item"]["uid"])
    return [Item.model_validate(g["item"]) for g in state.ground]


def leave_on_ground(state, item: Item, now: int, part: str = "") -> Item:
    """The pile as it lies there: (f1177) under an id of its own when its old one already lies there, (f1178) at a part of the place."""
    state.ground.append({"item": item.model_dump(), "minute": now, **({"part": part} if part else {})})
    return ground_items(state, now)[-1]          # (f492) what has lain too long goes whenever the ground is written, not when it is read


def take_from_ground(state, uid: str, count: int) -> None:
    """(c269) Debit one stored pile in place so a remainder keeps its age and identity."""
    matches = [row for row in state.ground if row["item"]["uid"] == uid]
    available = Item.model_validate(matches[0]["item"]).quantity if len(matches) == 1 else 0
    if not 0 < count <= available:
        raise ValueError("ground debit no longer matches the receiving credits")
    row = matches[0]
    if count == available:
        state.ground.remove(row)
    else:
        row["item"]["quantity"] = available - count


def ground_names(place):
    surfaces = {"ground", "floor"}
    location = {f"{surface} of the {name.casefold().removeprefix('the ')}"
                for surface in surfaces for name in (place.name, place.type)} if place else set()
    return surfaces | location


WORD_LISTS = ("gift_words", "no_price_words", "answer_gives", "answer_fillers", "negations")


def _said(text: str) -> str:
    """(f845) The typed words as the lists are matched against them: case blind, curly quotes made plain, spaces single."""
    return " ".join((text or "").lower().replace("\u2019", "'").replace("\u2018", "'").split())


def _holds(text: str, key: str, rules: dict | None = None) -> bool:
    low = _said(text)
    return any(re.search(rf"(?<![\w']){re.escape(_said(w))}(?![\w'])", low) for w in (rules or RULES).get(key) or ())


def said_clauses(text: str) -> list[str]:
    """(f845) The typed words as clauses: split at stops, commas and "but"."""
    return [c.strip() for c in re.split(r"[,.;!?:]+|\s+but\s+", _said(text)) if c.strip()]


def _unnegated(clause: str, form: str) -> bool:
    """(f845) The form stands in the clause, whole, with none of inventory.yaml negations in the two words before it."""
    nots = {_said(w) for w in RULES.get("negations") or ()}
    for m in re.finditer(rf"(?<![\w']){re.escape(_said(form))}(?![\w'])", clause):
        before = clause[:m.start()].split()[-2:]
        if not any(w in nots or w.endswith("n't") or " ".join(before[i:]) in nots for i, w in enumerate(before)):
            return True
    return False


def gift_said(text: str) -> bool:
    """(f845) The line's own words call coin a gift (inventory.yaml gift_words), never in a negation ("not as a gift")."""
    return any(_unnegated(c, w) for c in said_clauses(text) for w in RULES.get("gift_words") or ())


def _strip_fillers(clause: str) -> str:
    """(f845) A clause with the fillers (inventory.yaml answer_fillers) taken off both ends."""
    fills = sorted((_said(w) for w in RULES.get("answer_fillers") or ()), key=len, reverse=True)
    c, last = clause.strip(), None
    while c != last:
        last = c
        for f in fills:
            if c == f:
                return ""
            if c.startswith(f + " "):
                c = c[len(f):].strip()
            if c.endswith(" " + f):
                c = c[:-len(f)].strip()
    return c


def answer_gives(text: str, nos=()) -> bool:
    """(f845) An answer to the coin question that gives it: every clause one of inventory.yaml answer_gives whole, or a filler, at least
    one giving form, and one leading no allowed (a clause of `nos`' single words: "No, it's a gift", "Nah, he earned it")."""
    forms = {_said(w) for w in RULES.get("answer_gives") or ()}
    single_no = {_said(w) for w in nos if _said(w) and " " not in _said(w)}
    gave = seen = False
    for whole in said_clauses(text):
        c = _strip_fillers(whole)
        if whole in forms or c in forms:
            gave = seen = True
            continue
        if not c:
            continue
        if c in forms:
            gave = seen = True
        elif not seen and set(c.split()) <= single_no:
            seen = True
        else:
            return False
    return gave


def negated(text: str) -> bool:
    """(f845) A clause of the answer holds one of inventory.yaml negations, or a word ending in n't."""
    nots = {_said(w) for w in RULES.get("negations") or ()}
    return any(w in nots or w.endswith("n't") or f"{p} {w}" in nots for c in said_clauses(text)
               for p, w in zip([""] + c.split(), c.split()))


def no_price_said(text: str) -> bool:
    """(f845) The words make coin no payment for a ware at its price nor a fee (inventory.yaml no_price_words), as before f845."""
    return _holds(text, "no_price_words")


def word_problems(rules: dict | None = None) -> list[str]:
    """(f845) For engine/data_check.py: each list is there, words of text, none twice, none with a dash."""
    from engine.failures import DASH
    d = RULES if rules is None else rules
    bad = []
    for key in WORD_LISTS:
        words = d.get(key)
        if not isinstance(words, list) or not words or not all(isinstance(w, str) and w.strip() for w in words):
            bad.append(f"inventory.yaml {key}: needs a list of words or phrases")
            continue
        if len({_said(w) for w in words}) != len(words):
            bad.append(f"inventory.yaml {key}: a word is there twice")
        bad += [f"inventory.yaml {key}: '{w}' carries a dash" for w in words if DASH.search(w)]
    return bad
