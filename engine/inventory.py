"""The pack, the item box and the ground: stacking, slots, finding items by name, goods and recipes.

Goods (herbs, food, consumables) and raw materials stack; gear takes a slot per piece.
"""

import re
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


def _stem(w: str) -> str:
    """A word as one of its kind: 'sacks' and 'sack', 'torches' and 'torch', 'leaves' and 'leaf'."""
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
    return Item(uid=streams.new_id(10), base="goods", name=g.name, good=good_id, quantity=quantity)


def stack_size(item: Item) -> int:
    if item.good:
        return GOODS[item.good].stack
    if item.base == "raw_material":
        return RAW_STACK
    return 1


def same_stack(a: Item, b: Item) -> bool:
    return stack_size(a) > 1 and (a.base, a.good, a.material, a.rarity) == (b.base, b.good, b.material, b.rarity)


def label(item: Item) -> str:
    name = items.display_name(item)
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


def add(bag: list[Item], item: Item, capacity: int, *, credited: dict[str, int] | None = None) -> Item | None:
    """Put an item (or stack) into a bag. Returns whatever did not fit, or None."""
    left = item.quantity
    if stack_size(item) > 1:
        for have in bag:
            if left and same_stack(have, item) and have.quantity < stack_size(have):
                room = stack_size(have) - have.quantity
                moved = min(room, left)
                have.quantity += moved
                if credited is not None:
                    credited[have.uid] = moved
                left -= moved
    while left and len(bag) < capacity:
        moved = min(stack_size(item), left)
        stack = item.model_copy(update={"uid": streams.new_id(10), "quantity": moved})
        bag.append(stack)
        if credited is not None:
            credited[stack.uid] = moved
        left -= moved
    return item.model_copy(update={"quantity": left}) if left else None


def fits(bag: list[Item], item: Item, capacity: int) -> bool:
    """(f417) Whether all of it would go in, without putting it there: a road find is told as taken only when it will be."""
    left = item.quantity
    if stack_size(item) > 1:
        left -= sum(max(0, stack_size(have) - have.quantity) for have in bag if same_stack(have, item))
    return left <= 0 or (capacity - len(bag)) * stack_size(item) >= left


def interchangeable_lots(first: Item, other: Item) -> bool:
    """(c169) Units drawn from distinct lots can substitute for one another only with their full provenance intact."""
    ignored = {"uid", "quantity"}
    return (stack_size(first) > 1 and (first.base, first.good) == (other.base, other.good)
            and first.model_dump(exclude=ignored) == other.model_dump(exclude=ignored))


def find(bag: list[Item], name: str, *, unambiguous: bool = False) -> Item | None:
    """The best match for something the player named: 'the draught', 'wolf hides', 'my old sword'."""
    words = [w.rstrip("s") for w in name.lower().replace("-", " ").split() if w not in ("the", "my", "a", "an", "some", "of")]
    best, best_score = None, 0
    ambiguous = False
    for it in bag:
        text = f"{items.display_name(it)} {it.good} {it.material} {items.base_of(it).name}".lower().replace("_", " ")
        score = sum(1 for w in words if w and w in text)
        if score > best_score:
            best, best_score, ambiguous = it, score, False
        elif unambiguous and score == best_score and best is not None:
            if not interchangeable_lots(best, it):
                ambiguous = True
    return None if ambiguous else best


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
            new_uid = streams.new_id(10)
            while new_uid in ids:
                new_uid = streams.new_id(10)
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
    if stack_size(first) == 1:
        bag.remove(first)
        return first
    wanted, got = max(1, count), 0
    for have in [b for b in bag if same_stack(b, first)]:
        moved = min(have.quantity, wanted - got)
        have.quantity -= moved
        got += moved
        if have.quantity <= 0:
            bag.remove(have)
        if got >= wanted:
            break
    return first.model_copy(update={"quantity": got}) if got else None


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
    """Items still lying in a place; drops ones that have been there too long."""
    limit = RULES["ground_days"] * 1440
    state.ground = [g for g in state.ground if now - g["minute"] < limit]
    return [Item.model_validate(g["item"]) for g in state.ground]


def leave_on_ground(state, item: Item, now: int) -> None:
    ground_items(state, now)                     # (f492) what has lain too long goes whenever the ground is written, not when it is read
    state.ground.append({"item": item.model_dump(), "minute": now})


def pick_up(state, name: str, now: int) -> Item | None:
    ground_items(state, now)
    bag = [Item.model_validate(g["item"]) for g in state.ground]
    found = find(bag, name)
    if not found:
        return None
    for g in state.ground:
        if g["item"]["uid"] == found.uid:
            state.ground.remove(g)
            break
    return found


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
