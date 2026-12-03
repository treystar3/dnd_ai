# Facts for builds B2 to B5, made by script

Made by `b25_facts.py` (its text is at the end of this file) from the tree it was run in. Nothing here is typed by hand.
Ids of one to three characters are made up by the script; an id the game mints is shown as new1, new2 and so on.

## 1. What today's helpers do to lots and ids

`inventory.take_item(bag, first, count)` is what `inventory.take` ends in, and so what `on_drop`, `on_store` and `on_retrieve` use.

| Case | Before | The call | After | What it returned |
|---|---|---|---|---|
| Two stacks alike; the second is chosen | A: torch x3, B: torch x3 | take 1 of B | A: torch x2, B: torch x3 | B x1 |
| Two stacks that differ in where they came from; the second is chosen | A: venison x3 (wolf), B: venison x3 (boar) | take 1 of B | A: venison x2 (wolf), B: venison x3 (boar) | B x1 (boar) |
| The same two; more than the chosen one holds | A: venison x3 (wolf), B: venison x3 (boar) | take 5 of B | B: venison x1 (boar) | B x5 (boar) |
| Two takes from one stack | A: torch x3 | take 1 of A, twice | A: torch x1 | A x1, then A x1: two records with the id the stack still has |
| The same helper with `exact=True` | A: torch x3, B: torch x3 | take 1 of B | A: torch x3, B: torch x2 | new1 x1 |
| `exact=True`, the whole lot | A: torch x3, B: torch x3 | take 3 of B | A: torch x3 | B x3 |
| `exact=True`, more than the lot holds | A: torch x3, B: torch x3 | take 5 of B | A: torch x3, B: torch x3 | None |
| `exact=True`, a thing that does not stack | S: longsword x1 | take 1 of S | empty | S x1 |
| A good that is no longer in the game's data | X: relic jam x2 | take 1 of X | default path: raised KeyError | `exact=True`: returned None; the bag after: X: relic jam x2 |
| Gear whose quantity is not one | X: longsword x2 | take 1 of X | default path: returned X x2; the bag after: empty | `exact=True`: returned None; the bag after: X: longsword x2 |

For venison from a wolf and venison from a boar, `same_stack` is True and `interchangeable_lots` is False. For two stacks of torches they are True and True.

`inventory.add(bag, item, capacity, credited=map)` is how a thing enters a pack or a box.

| Case | The bag before | Added | The bag after | The `credited` map | Returned (did not fit) |
|---|---|---|---|---|---|
| Tops up a stack that is there | D: torch x2 | S: torch x4 | D: torch x6 | D x4 | nothing |
| No stack of it there | empty | S: torch x4 | new1: torch x4 | new1 x4 | nothing |
| A thing that does not stack | empty | S: longsword x1 | new1: longsword x1 | new1 x1 | nothing |
| More than a stack holds | D: torch x8 | S: torch x5 | D: torch x10, new1: torch x3 | D x2, new1 x3 | nothing |
| No slot free, the stack nearly full | D: torch x8 | S: torch x5 | D: torch x10 | D x2 | x3 |
| No slot free at all | D: longsword x1 | S: torch x5 | D: longsword x1 | empty | x5 |
| Tops up a stack that came from elsewhere | D: venison x2 (wolf) | S: venison x1 (boar) | D: venison x3 (wolf) | D x1 | nothing |

A stack of torches holds 10; of venison 10. `inventory.RULES['ground_days']` is 3.

`inventory.move_lots(source, destination, uid, count, capacity)` is how a gift reaches a resident today.

| Case | The pack before | Theirs before | The call | The pack after | Theirs after | Returned |
|---|---|---|---|---|---|---|
| Part of the chosen lot | A: torch x3, B: torch x3 | empty | move 2 of B | A: torch x3, B: torch x1 | new1: torch x2 | new1 x2 |
| More than the chosen lot, a like lot beside it | A: torch x3, B: torch x3 | empty | move 5 of B | A: torch x1 | B: torch x3, new1: torch x2 | B x3, new1 x2 |
| More than the chosen lot, the other from elsewhere | A: venison x3 (wolf), B: venison x3 (boar) | empty | move 5 of B | A: venison x3 (wolf), B: venison x3 (boar) | empty | nothing: neither bag changed |
| They have no room | A: torch x3 | T: longsword x1 | move 2 of A | A: torch x3 | T: longsword x1 | nothing: neither bag changed |
| They hold a stack of it already | A: torch x3 | T: torch x2 | move 2 of A | A: torch x1 | T: torch x2, new1: torch x2 | new1 x2 |

## 2. The mover's debit and credit steps, run

Each row runs the functions `drop`, `pick_up` and `give` of this script, which are doc 72b's pseudocode for those moves without the scene around them. `like`, `same` and `none` are how far a move may reach past the chosen lot: to any stack the pack would stack it with, only to lots one can stand for the other, or not at all.

| Move | Before | Asked | After | The transfer |
|---|---|---|---|---|
| drop | pack: A: torch x3, B: torch x3 | 1 of B, reach `like` (two stacks alike, the second chosen) | pack: A: torch x3, B: torch x2. Ground: new1: torch x1 | asked 1, delivered 1 (all). Debits: hero's pack, B x1. Credits: the ground at square, new1 x1. Units out equal units in: yes |
| drop | pack: A: venison x3 (wolf), B: venison x3 (boar) | 1 of B, reach `like` (the lots differ in where they came from) | pack: A: venison x3 (wolf), B: venison x2 (boar). Ground: new1: venison x1 (boar) | asked 1, delivered 1 (all). Debits: hero's pack, B x1. Credits: the ground at square, new1 x1. Units out equal units in: yes |
| drop | pack: A: torch x3, B: torch x3 | 5 of B, reach `like` (more than the chosen lot) | pack: A: torch x1. Ground: B: torch x5 | asked 5, delivered 5 (all). Debits: hero's pack, B x3; hero's pack, A x2. Credits: the ground at square, B x5. Units out equal units in: yes |
| drop | pack: A: venison x3 (wolf), B: venison x3 (boar) | 5 of B, reach `same` (more than the chosen lot, the other from elsewhere) | pack: A: venison x3 (wolf). Ground: B: venison x3 (boar) | asked 5, delivered 3 (part), why short. Debits: hero's pack, B x3. Credits: the ground at square, B x3. Units out equal units in: yes |
| drop | pack: A: venison x3 (wolf), B: venison x3 (boar) | 5 of B, reach `like` (more than the chosen lot, the other from elsewhere) | pack: A: venison x1 (wolf). Ground: B: venison x3 (boar), new1: venison x2 (wolf) | asked 5, delivered 5 (all). Debits: hero's pack, B x3; hero's pack, A x2. Credits: the ground at square, B x3; the ground at square, new1 x2. Units out equal units in: yes |
| drop | pack: A: torch x3 | 5 of A, reach `like` (more than the pack holds) | pack: empty. Ground: A: torch x3 | asked 5, delivered 3 (part), why short. Debits: hero's pack, A x3. Credits: the ground at square, A x3. Units out equal units in: yes |
| drop | pack: S: longsword x1 | 1 of S, reach `like` (a thing that does not stack) | pack: empty. Ground: S: longsword x1 | asked 1, delivered 1 (all). Debits: hero's pack, S x1. Credits: the ground at square, S x1. Units out equal units in: yes |
| drop | pack: A: torch x3 | 1 of Z, reach `like` (the lot is gone) | pack: A: torch x3. Ground: bare | asked 1, delivered 0 (none), why gone. Debits: none. Credits: none. Units out equal units in: yes |
| pick up | ground: G: torch x4. Pack: P: torch x2, 20 slots | G (room for all) | pack: P: torch x6. Ground: bare | asked 4, delivered 4 (all). Debits: the ground at square, G x4. Credits: hero's pack, P x4. Units out equal units in: yes |
| pick up | ground: G: torch x5. Pack: P: torch x8, 1 slots | G (room for part) | pack: P: torch x10. Ground: G: torch x3 | asked 5, delivered 2 (part), why no_room. Debits: the ground at square, G x2. Credits: hero's pack, P x2. Units out equal units in: yes |
| pick up | ground: G: torch x5. Pack: S: longsword x1, 1 slots | G (no room) | pack: S: longsword x1. Ground: G: torch x5 | asked 5, delivered 0 (none), why no_room. Debits: none. Credits: none. Units out equal units in: yes |
| pick up | ground: G: longsword x1. Pack: empty, 20 slots | G (a thing that does not stack) | pack: new1: longsword x1. Ground: bare | asked 1, delivered 1 (all). Debits: the ground at square, G x1. Credits: hero's pack, new1 x1. Units out equal units in: yes |
| pick up | ground: G: torch x5. Pack: empty, 20 slots | Z (it is gone) | pack: empty. Ground: G: torch x5 | asked 1, delivered 0 (none), why gone. Debits: none. Credits: none. Units out equal units in: yes |
| pick up | ground: G: torch x5. Pack: empty, 20 slots | G (it has lain past its days) | pack: empty. Ground: bare | asked 1, delivered 0 (none), why gone. Debits: none. Credits: none. Units out equal units in: yes |
| give | pack: A: torch x3, B: torch x3. Theirs: empty | 2 of B (part of the chosen lot) | pack: A: torch x3, B: torch x1. Theirs: new1: torch x2 | asked 2, delivered 2 (all). Debits: hero's pack, B x2. Credits: resident's possessions, new1 x2. Units out equal units in: yes |
| give | pack: A: torch x3, B: torch x3. Theirs: empty | 5 of B (more than the chosen lot, a like lot beside it) | pack: A: torch x1. Theirs: B: torch x3, new1: torch x2 | asked 5, delivered 5 (all). Debits: hero's pack, B x3; hero's pack, A x2. Credits: resident's possessions, B x3; resident's possessions, new1 x2. Units out equal units in: yes |
| give | pack: A: torch x3. Theirs: empty | 5 of A (more than is held) | pack: A: torch x3. Theirs: empty | asked 5, delivered 0 (none), why short. Debits: none. Credits: none. Units out equal units in: yes |
| give | pack: A: torch x3. Theirs: T: longsword x1 | 2 of A (they have no room) | pack: A: torch x3. Theirs: T: longsword x1 | asked 2, delivered 0 (none), why no_room. Debits: none. Credits: none. Units out equal units in: yes |
| give | pack: A: torch x3. Theirs: empty | 1 of Z (the lot is gone) | pack: A: torch x3. Theirs: empty | asked 1, delivered 0 (none), why gone. Debits: none. Credits: none. Units out equal units in: yes |

## 3. Binding, run

`bind` of this script is doc 72b's, on plain lists. The pack holds torches (T) and a longsword (S); a torch (G) lies on the ground. The verbs of `drop` are drop, discard; of `pick_up`, .

| The step | The reader's `item` | The step's words | What the newest move before it put there | Bound | How |
|---|---|---|---|---|---|
| drop | torch | "I drop a torch" | nothing | T: torch | by name |
| drop | lantern | "I drop the lantern" | nothing | nothing | nothing |
| pick_up | it | "pick it up" | G on the ground | G: torch | handed on |
| pick_up | (none) | "pick it up" | G on the ground | G: torch | handed on |
| pick_up | (none) | "then pick it back up" | G on the ground | nothing | nothing |
| pick_up | lantern | "pick up the lantern" | G on the ground | nothing | nothing |
| drop | it | "drop it" | T in the pack | T: torch | handed on |
| drop | it | "drop it" | T and S in the pack | nothing | nothing |
| drop | it | "drop it" | torches, into stack T and a new stack N | T: torch | handed on |
| drop | it | "drop it" | nothing | nothing | nothing |
| drop | torch | "drop the torch" | U, a second torch, in the pack | U: torch (also T) | by name |

## 4. The two traces of doc 72b, run

**Drop, then a step that depends on it.** The pack holds two stacks of torches, A and B, three each. The line is read as two steps: drop, item "torches", count 2; then pick up, item "it".

- Start. Pack: A: torch x3, B: torch x3. Ground: bare.
- Step 1 binds "torches" among the pack: A: torch x3 (by name); ranked the same and a different thing: none.
- Step 1, drop 2 of A. asked 2, delivered 2 (all). Debits: hero's pack, A x2. Credits: the ground at square, new1 x2. Units out equal units in: yes.
  Pack: A: torch x1, B: torch x3. Ground: new1: torch x2.
- Step 2 is read as pick up, item "it". Bound: new1: torch x2 (handed on).
- Step 2, pick it up. asked 2, delivered 2 (all). Debits: the ground at square, new1 x2. Credits: hero's pack, A x2. Units out equal units in: yes.
  Pack: A: torch x3, B: torch x3. Ground: bare.

**The same drop when the chosen lot has gone before the step runs.**

- asked 2, delivered 0 (none), why gone. Debits: none. Credits: none. Units out equal units in: yes. Pack: A: torch x3. Ground: bare. Nothing was written.

**A gift of two from a chosen lot to a resident.** The pack holds venison from two hunts, A (wolf) and B (boar), three each.

- Start. Pack: A: venison x3 (wolf), B: venison x3 (boar). Theirs: empty.
- Binding "venison" among the pack: A: venison (wolf), and also B (boar). Two different things fit equally, so a gift does not guess. Say the player's answer chose B.
- Give 2 of B. asked 2, delivered 2 (all). Debits: hero's pack, B x2. Credits: resident's possessions, new1 x2. Units out equal units in: yes.
  Pack: A: venison x3 (wolf), B: venison x1 (boar). Theirs: new1: venison x2 (boar).

**The same gift when they have no room, and when the lot has gone.**

- No room. asked 2, delivered 0 (none), why no_room. Debits: none. Credits: none. Units out equal units in: yes. Pack: A: venison x3 (wolf), B: venison x3 (boar). Theirs: T: longsword x1. Nothing was written.
- Gone. asked 2, delivered 0 (none), why gone. Debits: none. Credits: none. Units out equal units in: yes. Pack: A: venison x3 (wolf). Theirs: empty. Nothing was written.

## The script

```python
"""Read-only rehearsal for builds B2 to B5 (doc 72b). Run from the root of the tree it reads:

    PYTHONUTF8=1 python <this file> > FACTS.md

It imports pure modules (engine.inventory, engine.items, engine.actions, core.models), builds packs, a patch of ground
and a resident's possessions in memory, and runs on them (a) today's helpers as the handlers call them and (b) the
debit, credit and binding steps of doc 72b, typed out from its pseudocode. It opens no save, no scene and no database,
and writes only to stdout. It is a rehearsal on paper's behalf, not the build: the parts that need a scene (the
operation, the rows and their lines, saving, loose things in hand) are not here.
"""
import re
import sys
from collections import namedtuple
from types import SimpleNamespace

sys.path.insert(0, ".")
from core.models import Item  # noqa: E402
from engine import actions, inventory as inv, items  # noqa: E402

out = []
P = out.append
NOW = 1000
HERO, HERE = "hero", "square"

# ------------------------------------------------------------------ doc 72b, section 2: the records
Debit = namedtuple("Debit", "owner store place id n")     # what left: whose, which store, where, the id it had there, how many
Credit = namedtuple("Credit", "owner store place id n")   # what arrived: whose, which store, where, the id it has there, how many
Transfer = namedtuple("Transfer", "asked delivered debits credits things why rows")


def status(t):
    if t.delivered == 0:
        return "none"
    return "all" if t.delivered == t.asked else "part"


def nothing(asked, why):
    return Transfer(asked, 0, (), (), (), why, ())


# ------------------------------------------------------------------ doc 72b, section 4: the debit and credit steps
def like(first, lot, spill):
    if spill == "none":
        return False
    return inv.interchangeable_lots(first, lot) if spill == "same" else inv.same_stack(first, lot)


def take_lots(bag, uid, n, spill):
    """Debit up to n units, the lot named first. Returns [(piece, source id, how many)]."""
    first = next((lot for lot in bag if lot.uid == uid), None)
    if first is None:
        return []
    order = [first] + [lot for lot in bag if lot is not first and like(first, lot, spill)]
    got, left = [], n
    for lot in order:
        if left <= 0:
            break
        k = min(lot.quantity, left)
        source = lot.uid
        piece = inv.take_item(bag, lot, k, exact=True)       # today: the exact-lot path (inventory.move_lots)
        if piece is None:
            raise ValueError("the exact take refused a lot that is there")
        got.append((piece, source, k))
        left -= k
    return got


def merged(pieces):
    """Pieces one can stand for another become one piece under the first one's id; the rest stay apart."""
    kept = []
    for piece in pieces:
        same = next((o for o in kept if inv.interchangeable_lots(o, piece)), None)
        if same is None:
            kept.append(piece)
        else:
            same.quantity += piece.quantity
    return kept


def take_from_ground(state, uid, n, now):
    """doc 72b: NEW in engine/inventory.py, beside pick_up. How many units left the ground."""
    inv.ground_items(state, now)                               # today: drops what has lain too long, as pick_up does
    entry = next((g for g in state.ground if g["item"]["uid"] == uid), None)
    if entry is None:
        return 0
    have = entry["item"]["quantity"]
    if n >= have:
        state.ground.remove(entry)
        return have
    entry["item"]["quantity"] = have - n                       # the rest lies where it lay, under its id and its minute
    return n


def drop(pack, state, uid, n, spill="like"):
    """(pack, ground)."""
    got = take_lots(pack, uid, n, spill)
    if not got:
        return nothing(n, "gone")
    debits = tuple(Debit(HERO, "pack", "", source, k) for _, source, k in got)
    pieces = merged([piece for piece, _, _ in got])
    for piece in pieces:
        inv.leave_on_ground(state, piece, NOW)
    credits = tuple(Credit("", "ground", HERE, piece.uid, piece.quantity) for piece in pieces)
    went = sum(c.n for c in credits)
    return Transfer(n, went, debits, credits, tuple(pieces), "" if went == n else "short", ())


def pick_up(state, pack, uid, capacity):
    """(ground, pack): the whole entry is asked for; what does not fit never leaves the ground."""
    lying = next((it for it in inv.ground_items(state, NOW) if it.uid == uid), None)
    if lying is None:
        return nothing(1, "gone")
    asked = lying.quantity
    credited = {}
    leftover = inv.add(pack, lying, capacity, credited=credited)
    delivered = sum(credited.values())
    if delivered:
        take_from_ground(state, uid, delivered, NOW)
    debits = (Debit("", "ground", HERE, uid, delivered),) if delivered else ()
    credits = tuple(Credit(HERO, "pack", "", u, k) for u, k in credited.items())
    things = tuple(it for it in pack if it.uid in credited)
    return Transfer(asked, delivered, debits, credits, things, "" if leftover is None else "no_room", ())


def give(pack, theirs, uid, n, capacity, to="resident"):
    """(pack, a resident's possessions): exact lots, all or nothing (today: inventory.move_lots)."""
    before = {lot.uid: lot.quantity for lot in pack}
    moved = inv.move_lots(pack, theirs, uid, n, capacity)
    if not moved:
        how, _ = inv.plan_lot_move(pack, theirs, uid, n, capacity)
        return nothing(n, "gone" if uid not in before else ("no_room" if how == "capacity" else "short"))
    after = {lot.uid: lot.quantity for lot in pack}
    debits = [Debit(HERO, "pack", "", u, q - after.get(u, 0)) for u, q in before.items() if q - after.get(u, 0)]
    debits.sort(key=lambda d: d.id != uid)                     # the chosen lot first
    credits = tuple(Credit(to, "possessions", "", lot.uid, lot.quantity) for lot in moved)
    return Transfer(n, sum(c.n for c in credits), tuple(debits), credits, tuple(moved), "", ())


def conserved(t):
    return sum(d.n for d in t.debits) == sum(c.n for c in t.credits)


# ------------------------------------------------------------------ doc 72a, section 3 (as amended): the naming rule
SMALL = {"the", "a", "an", "of", "some", "my", "that", "this", "it", "up", "pick", "take", "grab", "lift", "and", "to",
         "from", "leave"}


def stem(w):
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    r = inv._stem(w)
    if len(r) >= 4 and r.endswith("ve"):
        r = r[:-2] + "f"
    elif len(r) >= 4 and r.endswith("ff"):
        r = r[:-1]
    return r


def words(text):
    low = (text or "").lower().replace("_", " ").replace("-", " ")
    return {stem(w) for w in re.findall(r"[a-z]+", low) if len(w) > 1 and w not in SMALL and stem(w) not in SMALL}


Ref = namedtuple("Ref", "owner store place id name extra n thing slot")


def item_ref(owner, store, place, it):
    return Ref(owner, store, place, it.uid, it.name, f"{it.title} {it.good} {it.material} {items.base_of(it).name}", it.quantity, it, "")


def same_lot(a, b):
    return ((a.owner, a.store, a.place) == (b.owner, b.store, b.place) and isinstance(a.thing, Item) and isinstance(b.thing, Item)
            and (inv.interchangeable_lots(a.thing, b.thing) or inv.alike(a.thing, b.thing)))


def resolve(refs, phrase, whole_words=False):
    asked = words(phrase)
    best_ref, best_rank, also = None, None, []
    for r in refs:
        own = words(r.name)
        more = own | words(r.extra)
        shared = {w for w in asked if w in more or (not whole_words and len(w) >= 3 and any(w in m for m in more))}
        if not shared:
            continue
        full = bool(own) and own <= asked
        rank = (1 if full else 0, len(own) if full else 0, len(shared))
        if best_rank is None or rank > best_rank:
            best_ref, best_rank, also = r, rank, []
        elif rank == best_rank and not any(same_lot(x, r) for x in [best_ref] + also):
            also.append(r)
    return best_ref, also


# ------------------------------------------------------------------ doc 72b, section 5: binding
def key_of(x):
    return (x.owner, x.store, x.place, x.id)


def bind(refs, kind, item, text, before=()):
    """Returns (ref or None, also, how). `before`: the line's earlier Transfers, oldest first."""
    named = (item or "").strip()
    phrase = named or text
    just = {key_of(c) for tr in before for c in tr.credits}
    refs = [r for r in refs if key_of(r) in just] + [r for r in refs if key_of(r) not in just]
    ref, also = resolve(refs, phrase, whole_words=not named)
    if ref is not None:
        return ref, also, "by name"
    verbs = {stem(v) for v in actions.BY_KIND[kind].verbs}
    last = {key_of(c) for c in before[-1].credits} if before else set()
    handed = [r for r in refs if key_of(r) in last]
    if not (words(phrase) - verbs) and handed and all(r is handed[0] or same_lot(handed[0], r) for r in handed):
        return handed[0], [], "handed on"
    return None, [], "nothing"


# ------------------------------------------------------------------ helpers for the printout
def good(gid, uid, q, origin=""):
    return Item(uid=uid, base="goods", name=inv.GOODS[gid].name, good=gid, quantity=q, origin=origin)


def gear(bid, name, uid):
    return Item(uid=uid, base=bid, name=name)


class Ids:
    """Made-up ids are shown as they are; ids the game mints are shown as new1, new2 ... in the order first seen."""
    def __init__(self):
        self.seen = {}

    def __call__(self, uid):
        if len(uid) <= 3:
            return uid
        return self.seen.setdefault(uid, f"new{len(self.seen) + 1}")


def show_bag(bag, ids):
    return ", ".join(f"{ids(i.uid)}: {i.name} x{i.quantity}" + (f" ({i.origin})" if i.origin else "") for i in bag) or "empty"


def show_ground(state, ids):
    return ", ".join(f"{ids(g['item']['uid'])}: {g['item']['name']} x{g['item']['quantity']}"
                     + (f" ({g['item']['origin']})" if g["item"].get("origin") else "") for g in state.ground) or "bare"


def where(x):
    return f"{x.owner}'s {x.store}" if x.owner else f"the {x.store} at {x.place}"


def show_t(t, ids):
    d = "; ".join(f"{where(x)}, {ids(x.id)} x{x.n}" for x in t.debits) or "none"
    c = "; ".join(f"{where(x)}, {ids(x.id)} x{x.n}" for x in t.credits) or "none"
    return (f"asked {t.asked}, delivered {t.delivered} ({status(t)}){', why ' + t.why if t.why else ''}. "
            f"Debits: {d}. Credits: {c}. Units out equal units in: {'yes' if conserved(t) else 'NO'}")


P("# Facts for builds B2 to B5, made by script")
P("")
P("Made by `b25_facts.py` (its text is at the end of this file) from the tree it was run in. Nothing here is typed by hand.")
P("Ids of one to three characters are made up by the script; an id the game mints is shown as new1, new2 and so on.")
P("")

# ------------------------------------------------------------------ 1. today's helpers
P("## 1. What today's helpers do to lots and ids")
P("")
P("`inventory.take_item(bag, first, count)` is what `inventory.take` ends in, and so what `on_drop`, `on_store` and `on_retrieve` use.")
P("")
P("| Case | Before | The call | After | What it returned |")
P("|---|---|---|---|---|")
ids = Ids()
bag = [good("torch", "A", 3), good("torch", "B", 3)]
b4 = show_bag(bag, ids)
r = inv.take_item(bag, bag[1], 1)
P(f"| Two stacks alike; the second is chosen | {b4} | take 1 of B | {show_bag(bag, ids)} | {ids(r.uid)} x{r.quantity} |")
ids = Ids()
bag = [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")]
b4 = show_bag(bag, ids)
r = inv.take_item(bag, bag[1], 1)
P(f"| Two stacks that differ in where they came from; the second is chosen | {b4} | take 1 of B | {show_bag(bag, ids)} | "
  f"{ids(r.uid)} x{r.quantity} ({r.origin}) |")
ids = Ids()
bag = [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")]
b4 = show_bag(bag, ids)
r = inv.take_item(bag, bag[1], 5)
P(f"| The same two; more than the chosen one holds | {b4} | take 5 of B | {show_bag(bag, ids)} | "
  f"{ids(r.uid)} x{r.quantity} ({r.origin}) |")
ids = Ids()
bag = [good("torch", "A", 3)]
r1 = inv.take_item(bag, bag[0], 1)
r2 = inv.take_item(bag, bag[0], 1)
P(f"| Two takes from one stack | A: torch x3 | take 1 of A, twice | {show_bag(bag, ids)} | {ids(r1.uid)} x1, then {ids(r2.uid)} x1: "
  f"two records with the id the stack still has |")
ids = Ids()
bag = [good("torch", "A", 3), good("torch", "B", 3)]
r = inv.take_item(bag, bag[1], 1, exact=True)
P(f"| The same helper with `exact=True` | A: torch x3, B: torch x3 | take 1 of B | {show_bag(bag, ids)} | {ids(r.uid)} x{r.quantity} |")
ids = Ids()
bag = [good("torch", "A", 3), good("torch", "B", 3)]
r = inv.take_item(bag, bag[1], 3, exact=True)
P(f"| `exact=True`, the whole lot | A: torch x3, B: torch x3 | take 3 of B | {show_bag(bag, ids)} | {ids(r.uid)} x{r.quantity} |")
ids = Ids()
bag = [good("torch", "A", 3), good("torch", "B", 3)]
r = inv.take_item(bag, bag[1], 5, exact=True)
P(f"| `exact=True`, more than the lot holds | A: torch x3, B: torch x3 | take 5 of B | {show_bag(bag, ids)} | {r} |")
ids = Ids()
bag = [gear("longsword", "longsword", "S")]
r = inv.take_item(bag, bag[0], 1, exact=True)
P(f"| `exact=True`, a thing that does not stack | S: longsword x1 | take 1 of S | {show_bag(bag, ids)} | {ids(r.uid)} x{r.quantity} |")
for label, lot in (("A good that is no longer in the game's data", Item(uid="X", base="goods", name="relic jam", good="relic_jam", quantity=2)),
                   ("Gear whose quantity is not one", Item(uid="X", base="longsword", name="longsword", quantity=2))):
    res = []
    for exact in (False, True):
        bag = [lot.model_copy()]
        try:
            r = inv.take_item(bag, bag[0], 1, exact=exact)
            res.append((f"returned {r.uid} x{r.quantity}" if r else "returned None") + f"; the bag after: {show_bag(bag, Ids())}")
        except Exception as e:
            res.append(f"raised {type(e).__name__}")
    P(f"| {label} | X: {lot.name} x{lot.quantity} | take 1 of X | default path: {res[0]} | `exact=True`: {res[1]} |")
P("")
a, b = good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")
P(f"For venison from a wolf and venison from a boar, `same_stack` is {inv.same_stack(a, b)} and `interchangeable_lots` is "
  f"{inv.interchangeable_lots(a, b)}. For two stacks of torches they are {inv.same_stack(good('torch', 'A', 3), good('torch', 'B', 3))} and "
  f"{inv.interchangeable_lots(good('torch', 'A', 3), good('torch', 'B', 3))}.")
P("")
P("`inventory.add(bag, item, capacity, credited=map)` is how a thing enters a pack or a box.")
P("")
P("| Case | The bag before | Added | The bag after | The `credited` map | Returned (did not fit) |")
P("|---|---|---|---|---|---|")
for label, start, piece, cap in (
        ("Tops up a stack that is there", [good("torch", "D", 2)], good("torch", "S", 4), 20),
        ("No stack of it there", [], good("torch", "S", 4), 20),
        ("A thing that does not stack", [], gear("longsword", "longsword", "S"), 20),
        ("More than a stack holds", [good("torch", "D", 8)], good("torch", "S", 5), 20),
        ("No slot free, the stack nearly full", [good("torch", "D", 8)], good("torch", "S", 5), 1),
        ("No slot free at all", [gear("longsword", "longsword", "D")], good("torch", "S", 5), 1),
        ("Tops up a stack that came from elsewhere", [good("venison", "D", 2, "wolf")], good("venison", "S", 1, "boar"), 20)):
    ids = Ids()
    bag = list(start)
    b4 = show_bag(bag, ids)
    cred = {}
    left = inv.add(bag, piece, cap, credited=cred)
    P(f"| {label} | {b4} | {ids(piece.uid)}: {piece.name} x{piece.quantity}{' (' + piece.origin + ')' if piece.origin else ''} | "
      f"{show_bag(bag, ids)} | {', '.join(ids(u) + ' x' + str(k) for u, k in cred.items()) or 'empty'} | "
      f"{'x' + str(left.quantity) if left else 'nothing'} |")
P("")
P(f"A stack of torches holds {inv.stack_size(good('torch', 'x', 1))}; of venison {inv.stack_size(good('venison', 'x', 1))}. "
  f"`inventory.RULES['ground_days']` is {inv.RULES['ground_days']}.")
P("")
P("`inventory.move_lots(source, destination, uid, count, capacity)` is how a gift reaches a resident today.")
P("")
P("| Case | The pack before | Theirs before | The call | The pack after | Theirs after | Returned |")
P("|---|---|---|---|---|---|---|")
for label, start, theirs0, uid, n, cap in (
        ("Part of the chosen lot", [good("torch", "A", 3), good("torch", "B", 3)], [], "B", 2, 20),
        ("More than the chosen lot, a like lot beside it", [good("torch", "A", 3), good("torch", "B", 3)], [], "B", 5, 20),
        ("More than the chosen lot, the other from elsewhere", [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")], [], "B", 5, 20),
        ("They have no room", [good("torch", "A", 3)], [gear("longsword", "longsword", "T")], "A", 2, 1),
        ("They hold a stack of it already", [good("torch", "A", 3)], [good("torch", "T", 2)], "A", 2, 20)):
    ids = Ids()
    pack, theirs = list(start), list(theirs0)
    p4, t4 = show_bag(pack, ids), show_bag(theirs, ids)
    moved = inv.move_lots(pack, theirs, uid, n, cap)
    P(f"| {label} | {p4} | {t4} | move {n} of {uid} | {show_bag(pack, ids)} | {show_bag(theirs, ids)} | "
      f"{', '.join(ids(m.uid) + ' x' + str(m.quantity) for m in moved) or 'nothing: neither bag changed'} |")
P("")

# ------------------------------------------------------------------ 2. the mover's steps
P("## 2. The mover's debit and credit steps, run")
P("")
P("Each row runs the functions `drop`, `pick_up` and `give` of this script, which are doc 72b's pseudocode for those moves without the "
  "scene around them. `like`, `same` and `none` are how far a move may reach past the chosen lot: to any stack the pack would stack it "
  "with, only to lots one can stand for the other, or not at all.")
P("")
P("| Move | Before | Asked | After | The transfer |")
P("|---|---|---|---|---|")


def run_drop(label, start, uid, n, spill):
    ids = Ids()
    pack, state = list(start), SimpleNamespace(ground=[])
    b4 = show_bag(pack, ids)
    t = drop(pack, state, uid, n, spill)
    P(f"| drop | pack: {b4} | {n} of {uid}, reach `{spill}` ({label}) | pack: {show_bag(pack, ids)}. Ground: {show_ground(state, ids)} | {show_t(t, ids)} |")


run_drop("two stacks alike, the second chosen", [good("torch", "A", 3), good("torch", "B", 3)], "B", 1, "like")
run_drop("the lots differ in where they came from", [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")], "B", 1, "like")
run_drop("more than the chosen lot", [good("torch", "A", 3), good("torch", "B", 3)], "B", 5, "like")
run_drop("more than the chosen lot, the other from elsewhere", [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")], "B", 5, "same")
run_drop("more than the chosen lot, the other from elsewhere", [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")], "B", 5, "like")
run_drop("more than the pack holds", [good("torch", "A", 3)], "A", 5, "like")
run_drop("a thing that does not stack", [gear("longsword", "longsword", "S")], "S", 1, "like")
run_drop("the lot is gone", [good("torch", "A", 3)], "Z", 1, "like")


def run_pick(label, ground, start, uid, cap, age=0):
    ids = Ids()
    state = SimpleNamespace(ground=[{"item": g.model_dump(), "minute": NOW - age} for g in ground])
    pack = list(start)
    b4 = f"ground: {show_ground(state, ids)}. Pack: {show_bag(pack, ids)}, {cap} slots"
    t = pick_up(state, pack, uid, cap)
    P(f"| pick up | {b4} | {uid} ({label}) | pack: {show_bag(pack, ids)}. Ground: {show_ground(state, ids)} | {show_t(t, ids)} |")


run_pick("room for all", [good("torch", "G", 4)], [good("torch", "P", 2)], "G", 20)
run_pick("room for part", [good("torch", "G", 5)], [good("torch", "P", 8)], "G", 1)
run_pick("no room", [good("torch", "G", 5)], [gear("longsword", "longsword", "S")], "G", 1)
run_pick("a thing that does not stack", [gear("longsword", "longsword", "G")], [], "G", 20)
run_pick("it is gone", [good("torch", "G", 5)], [], "Z", 20)
run_pick("it has lain past its days", [good("torch", "G", 5)], [], "G", 20, age=inv.RULES["ground_days"] * 1440)


def run_give(label, start, theirs0, uid, n, cap):
    ids = Ids()
    pack, theirs = list(start), list(theirs0)
    b4 = f"pack: {show_bag(pack, ids)}. Theirs: {show_bag(theirs, ids)}"
    t = give(pack, theirs, uid, n, cap)
    P(f"| give | {b4} | {n} of {uid} ({label}) | pack: {show_bag(pack, ids)}. Theirs: {show_bag(theirs, ids)} | {show_t(t, ids)} |")


run_give("part of the chosen lot", [good("torch", "A", 3), good("torch", "B", 3)], [], "B", 2, 20)
run_give("more than the chosen lot, a like lot beside it", [good("torch", "A", 3), good("torch", "B", 3)], [], "B", 5, 20)
run_give("more than is held", [good("torch", "A", 3)], [], "A", 5, 20)
run_give("they have no room", [good("torch", "A", 3)], [gear("longsword", "longsword", "T")], "A", 2, 1)
run_give("the lot is gone", [good("torch", "A", 3)], [], "Z", 1, 20)
P("")

# ------------------------------------------------------------------ 3. binding
P("## 3. Binding, run")
P("")
P("`bind` of this script is doc 72b's, on plain lists. The pack holds torches (T) and a longsword (S); a torch (G) lies on the ground. "
  f"The verbs of `drop` are {', '.join(actions.BY_KIND['drop'].verbs)}; of `pick_up`, {', '.join(actions.BY_KIND['pick_up'].verbs)}.")
P("")
P("| The step | The reader's `item` | The step's words | What the newest move before it put there | Bound | How |")
P("|---|---|---|---|---|---|")
pack = [good("torch", "T", 3), gear("longsword", "longsword", "S")]
ground = [good("torch", "G", 2)]
pack_refs = [item_ref(HERO, "pack", "", it) for it in pack]
ground_refs = [item_ref("", "ground", HERE, it) for it in ground]
put_g = (Credit("", "ground", HERE, "G", 2),)
put_t = (Credit(HERO, "pack", "", "T", 3),)
put_two = (Credit(HERO, "pack", "", "T", 3), Credit(HERO, "pack", "", "S", 1))
for kind, item, text, refs, earlier, what in (
        ("drop", "torch", "I drop a torch", pack_refs, (), "nothing"),
        ("drop", "lantern", "I drop the lantern", pack_refs, (), "nothing"),
        ("pick_up", "it", "pick it up", ground_refs, put_g, "G on the ground"),
        ("pick_up", "", "pick it up", ground_refs, put_g, "G on the ground"),
        ("pick_up", "", "then pick it back up", ground_refs, put_g, "G on the ground"),
        ("pick_up", "lantern", "pick up the lantern", ground_refs, put_g, "G on the ground"),
        ("drop", "it", "drop it", pack_refs, put_t, "T in the pack"),
        ("drop", "it", "drop it", pack_refs, put_two, "T and S in the pack"),
        ("drop", "it", "drop it", pack_refs + [item_ref(HERO, "pack", "", good("torch", "N", 2))],
         (Credit(HERO, "pack", "", "T", 2), Credit(HERO, "pack", "", "N", 2)), "torches, into stack T and a new stack N"),
        ("drop", "it", "drop it", pack_refs, (), "nothing"),
        ("drop", "torch", "drop the torch", pack_refs + [item_ref(HERO, "pack", "", good("torch", "U", 1, "x"))], (Credit(HERO, "pack", "", "U", 1),),
         "U, a second torch, in the pack")):
    ref, also, how = bind(refs, kind, item, text, [SimpleNamespace(credits=earlier)] if earlier else [])
    P(f"| {kind} | {item or '(none)'} | \"{text}\" | {what} | {ref.id + ': ' + ref.name if ref else 'nothing'}"
      f"{' (also ' + ', '.join(x.id for x in also) + ')' if also else ''} | {how} |")
P("")

# ------------------------------------------------------------------ 4. the two traces
P("## 4. The two traces of doc 72b, run")
P("")
P("**Drop, then a step that depends on it.** The pack holds two stacks of torches, A and B, three each. The line is read as two "
  "steps: drop, item \"torches\", count 2; then pick up, item \"it\".")
P("")
ids = Ids()
pack, state = [good("torch", "A", 3), good("torch", "B", 3)], SimpleNamespace(ground=[])
P(f"- Start. Pack: {show_bag(pack, ids)}. Ground: {show_ground(state, ids)}.")
refs = [item_ref(HERO, "pack", "", it) for it in pack]
ref1, also1, how1 = bind(refs, "drop", "torches", "I drop two torches", ())
P(f"- Step 1 binds \"torches\" among the pack: {ref1.id}: {ref1.name} x{ref1.n} ({how1}); ranked the same and a different thing: "
  f"{', '.join(x.id for x in also1) or 'none'}.")
t1 = drop(pack, state, ref1.id, 2, "like")
P(f"- Step 1, drop 2 of {ref1.id}. {show_t(t1, ids)}.")
P(f"  Pack: {show_bag(pack, ids)}. Ground: {show_ground(state, ids)}.")
refs = [item_ref("", "ground", HERE, it) for it in inv.ground_items(state, NOW)]
ref, also, how = bind(refs, "pick_up", "it", "pick it back up", [t1])
P(f"- Step 2 is read as pick up, item \"it\". Bound: {ids(ref.id)}: {ref.name} x{ref.n} ({how}).")
t2 = pick_up(state, pack, ref.id, 20)
P(f"- Step 2, pick it up. {show_t(t2, ids)}.")
P(f"  Pack: {show_bag(pack, ids)}. Ground: {show_ground(state, ids)}.")
P("")
P("**The same drop when the chosen lot has gone before the step runs.**")
P("")
ids = Ids()
pack, state = [good("torch", "A", 3)], SimpleNamespace(ground=[])
t = drop(pack, state, "B", 2, "like")
P(f"- {show_t(t, ids)}. Pack: {show_bag(pack, ids)}. Ground: {show_ground(state, ids)}. Nothing was written.")
P("")
P("**A gift of two from a chosen lot to a resident.** The pack holds venison from two hunts, A (wolf) and B (boar), three each.")
P("")
ids = Ids()
pack, theirs = [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")], []
P(f"- Start. Pack: {show_bag(pack, ids)}. Theirs: {show_bag(theirs, ids)}.")
refs = [item_ref(HERO, "pack", "", it) for it in pack]
ref, also, how = bind(refs, "give", "venison", "I give her two of the venison", ())
P(f"- Binding \"venison\" among the pack: {ref.id}: {ref.name} ({ref.thing.origin}), and also {', '.join(x.id + ' (' + x.thing.origin + ')' for x in also) or 'none'}. "
  f"Two different things fit equally, so a gift does not guess. Say the player's answer chose B.")
t = give(pack, theirs, "B", 2, 20)
P(f"- Give 2 of B. {show_t(t, ids)}.")
P(f"  Pack: {show_bag(pack, ids)}. Theirs: {show_bag(theirs, ids)}.")
P("")
P("**The same gift when they have no room, and when the lot has gone.**")
P("")
ids = Ids()
pack, theirs = [good("venison", "A", 3, "wolf"), good("venison", "B", 3, "boar")], [gear("longsword", "longsword", "T")]
t = give(pack, theirs, "B", 2, 1)
P(f"- No room. {show_t(t, ids)}. Pack: {show_bag(pack, ids)}. Theirs: {show_bag(theirs, ids)}. Nothing was written.")
ids = Ids()
pack, theirs = [good("venison", "A", 3, "wolf")], []
t = give(pack, theirs, "B", 2, 20)
P(f"- Gone. {show_t(t, ids)}. Pack: {show_bag(pack, ids)}. Theirs: {show_bag(theirs, ids)}. Nothing was written.")
P("")
P("## The script")
P("")
P("```python")
P(open(__file__, encoding="utf-8").read().rstrip())
P("```")
sys.stdout.write("\n".join(out) + "\n")
```
