# The rehearsal's code, as it ran

A rehearsal, not the build (see `RUN.md`). Each file is given whole. The scripts were run from the root of a
scratch copy of commit `7917f51`, with `PYTHONUTF8=1`. Lines here are as long as they were when they ran.

**A map.**

- **The game's own code** is called as it stands at that commit, but for the exact edits of the two lists below. They
  change eight files: `engine/operation.py`, `engine/inventory.py`, `engine/objects.py`, `engine/data_check.py`,
  `engine/outcome_prose.py`, `scenes/world.py`, `scenes/trade_narration.py` and `scenes/inventory_actions.py`. The harness
  `simlib` is not changed.
- **Typed out from the documents:** `engine/holding.py` and `engine/results.py` below, as they stand with every amendment and
  the follow-up review's corrections in; `data/rules/moves.yaml`; and the two lists of exact edits to existing files. The first
  list is docs 72b's own edits. The second is the corrections. They are tied to commit `7917f51`: on another revision an edit
  may not match, and the script stops.
- **Made for the rehearsal only, and no part of any build:** every script `r1` to `r11`; in script 2 and script 4, the
  stand-in handler for `pick_up`; in `scenes/world.py`, the switch `in_step_order` and its helper `lines_wait`, which exist to
  show the owner two page orders side by side.
- **What the comparison of scenarios leaves out (script 3):** ids are masked, a passage is shown as a mark and not as its
  words, and a row's per-lot quantities are not compared. Exact ids and quantities are checked in scripts 1 and 9.

## The new module, `engine/holding.py`

```
"""REHEARSAL ONLY (scratch copy). Docs 72a and 72b typed out as code, amendments applied, to find where the pseudocode is wrong.
Every place where the text had to be bent to run is marked BENT with its reason."""
from __future__ import annotations

import re
import string
from dataclasses import dataclass, field
from pathlib import Path

from core import yamlio
from engine import actions, inventory, items, objects, operation
from engine.results import result

SMALL = frozenset({"the", "a", "an", "of", "some", "my", "that", "this", "it", "up", "pick", "take", "grab", "lift", "and", "to", "from",
                   "leave"})
STORES = ("hand", "pack", "worn", "key", "ground", "lying")


def stem(w: str) -> str:
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    r = inventory._stem(w)
    if len(r) >= 4 and r.endswith("ve"):
        r = r[:-2] + "f"
    elif len(r) >= 4 and r.endswith("ff"):
        r = r[:-1]
    return r


def words(text: str) -> set[str]:
    low = (text or "").lower().replace("_", " ").replace("-", " ")
    return {stem(w) for w in re.findall(r"[a-z]+", low) if len(w) > 1 and w not in SMALL and stem(w) not in SMALL}


@dataclass(frozen=True)
class Ref:
    owner: str
    store: str
    place: str
    id: str
    name: str = field(compare=False)
    extra: str = field(compare=False)
    n: int = field(compare=False)
    thing: object = field(compare=False, hash=False)
    slot: str = field(compare=False, default="")


@dataclass(frozen=True)
class Found:
    ref: Ref | None
    also: tuple = ()


def item_ref(owner: str, store: str, place: str, it, slot: str) -> Ref:
    return Ref(owner, store, place, it.uid, it.name,
               it.title + " " + it.good + " " + it.material + " " + items.base_of(it).name, it.quantity, it, slot)


def reach(ws, actor_id: str, among) -> list[Ref]:
    player = ws.player_of(actor_id)
    c = player.character
    out = []
    for store in among:
        if store not in STORES:
            raise ValueError(f"no such store: {store}")
        if store == "hand":
            out += [Ref(actor_id, "hand", "", e.ref, e.name, "", 1, e, "") for e in objects.carried(ws.store, actor_id)]
        if store == "pack":
            out += [item_ref(actor_id, "pack", "", it, "") for it in c.inventory]
        if store == "worn":
            out += [item_ref(actor_id, "worn", "", it, slot) for slot, it in c.equipment.items()]
        if store == "key":
            out += [Ref(actor_id, "key", "", k.id, k.name, "", 1, k, "") for k in c.key_items]
        if store == "ground":
            out += [item_ref("", "ground", player.location, it, "")
                    for it in inventory.ground_items(ws.store.load_place(player.location), ws.minutes)]
        if store == "lying":
            out += [Ref("", "lying", player.location, e.ref, e.name, "", 1, e, "")
                    for e in objects.here(ws.store, player.location, ws.minutes)]
    return out


def _is_item(x) -> bool:
    from core.models import Item
    return isinstance(x, Item)


def same_lot(a: Ref, b: Ref) -> bool:
    return (a.store == b.store and a.owner == b.owner and a.place == b.place and _is_item(a.thing) and _is_item(b.thing)
            and (inventory.interchangeable_lots(a.thing, b.thing) or inventory.alike(a.thing, b.thing)))


def resolve(refs, phrase: str, whole_words: bool = False) -> Found:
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
        elif rank == best_rank and not same_lot(best_ref, r) and not any(same_lot(x, r) for x in also):
            also.append(r)
    return Found(best_ref, tuple(also))


# ---------------------------------------------------------------- B3: the mover

@dataclass(frozen=True)
class Debit:
    owner: str
    store: str
    place: str
    id: str
    n: int


@dataclass(frozen=True)
class Credit:
    owner: str
    store: str
    place: str
    id: str
    n: int


@dataclass(frozen=True)
class Transfer:
    asked: int
    delivered: int
    debits: tuple
    credits: tuple
    things: tuple = field(compare=False, hash=False)
    why: str = ""
    rows: tuple = field(default=(), compare=False, hash=False)

    @property
    def status(self) -> str:
        return "none" if self.delivered == 0 else "all" if self.delivered == self.asked else "part"


def _transfer(asked, delivered, debits, credits, things, why, rows) -> Transfer:
    return Transfer(asked, delivered, tuple(debits), tuple(credits), tuple(things), why, tuple(rows))     # A38


def nothing(asked: int, why: str) -> Transfer:
    return Transfer(asked, 0, (), (), (), why, ())


PAIRS = {("hand", "lying"): ("what",), ("pack", "ground"): ("what", "days"), ("lying", "hand"): ("what",),
         ("lying", "pack"): None, ("ground", "pack"): ("what",)}        # the facts a pair's line may name; None: it shows no line
REACHES = ("none", "same", "like")
_ROWS = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "moves.yaml").read_text(encoding="utf-8"))["moves"]
MOVES = {(r["from"], r["to"]): r for r in _ROWS}


def problems(rows=None) -> list[str]:
    rows = _ROWS if rows is None else rows
    bad, seen = [], set()
    for r in rows:
        pair = (r.get("from"), r.get("to"))
        if pair not in PAIRS:
            bad.append(f"moves.yaml {pair}: no such move")
            continue
        if pair in seen:
            bad.append(f"moves.yaml {pair}: given twice")                                               # A35
        seen.add(pair)
        line = r.get("line") or ""
        if PAIRS[pair] is None:
            if line:
                bad.append(f"moves.yaml {pair}: that move shows no line, so its line must be empty")
            continue
        try:
            fields = [(name, spec, conv) for _, name, spec, conv in string.Formatter().parse(line) if name is not None]
        except ValueError:
            bad.append(f"moves.yaml {pair}: a brace in the line is not closed")
            continue
        for name, spec, conv in fields:
            if name not in PAIRS[pair] or spec or conv:
                bad.append(f"moves.yaml {pair}: the line names {{{name}}} in a way that move does not pass")
        if chr(0x2014) in line or chr(0x2013) in line:
            bad.append(f"moves.yaml {pair}: a dash in the line")
    bad += [f"moves.yaml: no row for {pair}" for pair in PAIRS if pair not in seen]                     # A35
    return bad


def line_of(rule, **facts) -> str:
    return rule["line"].format(**facts) if rule["line"] else ""


def like(first, lot, reach_to: str) -> bool:
    if reach_to == "none":
        return False
    if reach_to == "same":
        return inventory.interchangeable_lots(first, lot)
    return inventory.same_stack(first, lot)                   # "like"; take_lots and move refuse any other reach at their entry


def take_lots(bag, uid: str, n: int, reach_to: str) -> list:
    if n < 1:
        raise ValueError("a count below one")                 # A37
    if reach_to not in REACHES:
        raise ValueError(f"no such reach: {reach_to}")
    first = next((lot for lot in bag if lot.uid == uid), None)
    if first is None:
        return []
    others = [lot for lot in bag if lot is not first and lot.quantity >= 1 and like(first, lot, reach_to)]   # A37
    got, left = [], n
    for lot in [first] + others:
        if left <= 0:
            break
        k = min(lot.quantity, left)
        source = lot.uid
        piece = inventory.take_item(bag, lot, k, exact=True)
        if piece is None:
            raise ValueError("the exact take refused a lot that is there: a fault in the pack")
        got.append((piece, source, k))
        left -= k
    return got


def merged(pieces) -> list:
    out = []
    for p in pieces:
        for i, q in enumerate(out):
            if inventory.interchangeable_lots(q, p):
                out[i] = q.model_copy(update={"quantity": q.quantity + p.quantity})
                break
        else:
            out.append(p)
    return out


def in_save(ws, actor_id: str) -> bool:
    with ws.store.character_rows(actor_id) as mine:
        return bool(mine)


def save(ws, actor_id: str) -> None:
    with ws.store.character_rows(actor_id) as mine:
        if not mine:
            raise ValueError(f"the save holds no character {actor_id!r}")
        ws.store.save_player(ws.player_of(actor_id))


def move(ws, actor_id: str, ref: Ref, to: str, n: int = 1, reach_to: str = "like", room=None) -> Transfer:
    if ref.owner not in ("", actor_id):
        raise ValueError("a thing in someone else's store")
    rule = MOVES.get((ref.store, to))
    if rule is None:
        raise ValueError(f"no move from {ref.store} to {to}")
    if (ref.store, to) not in PAIRS:
        raise ValueError(f"no branch for {ref.store} to {to}")
    if to == "pack" and room is None:
        raise ValueError("a move into the pack needs its size")
    if n < 1:
        raise ValueError("a count below one")
    if reach_to not in REACHES:
        raise ValueError(f"no such reach: {reach_to}")
    op = operation.current()
    if op is not None and op.actor and op.actor != actor_id:
        raise ValueError("a move is made in the acting character's own operation")
    if not in_save(ws, actor_id):
        raise ValueError(f"the save holds no character {actor_id!r}")
    held = next((r for r in reach(ws, actor_id, (ref.store,)) if r.id == ref.id and r.place == ref.place), None)
    want = ref.n if (ref.store, to) == ("ground", "pack") else n      # the whole entry is asked for there
    if held is None:
        return nothing(want, "gone")
    player = ws.player_of(actor_id)
    c, here = player.character, player.location
    now, store, pair = ws.minutes, ws.store, (ref.store, to)

    if pair == ("pack", "ground"):
        got = take_lots(c.inventory, ref.id, n, reach_to)
        if not got:
            return nothing(n, "gone")
        debits = [Debit(actor_id, "pack", "", source, k) for piece, source, k in got]
        pieces = merged([piece for piece, source, k in got])
        state = store.load_place(here)
        for piece in pieces:
            inventory.leave_on_ground(state, piece, now)
        store.save_place(state)
        save(ws, actor_id)
        rows = []
        for piece in pieces:
            operation.transfer(actor_id, "out", inventory.label(piece))
            rows.append(result("left", {"what": inventory.label(piece)}, of=actor_id, cause="set_down",
                               item=piece.uid, count=piece.quantity,
                               line=line_of(rule, what=inventory.label(piece), days=inventory.RULES["ground_days"]),
                               say=inventory.label(piece) + " lies here now, set down by the player."))
        credits = [Credit("", "ground", here, piece.uid, piece.quantity) for piece in pieces]
        went = sum(cr.n for cr in credits)
        t = _transfer(n, went, debits, credits, pieces, "" if went == n else "short", rows)

    if pair == ("ground", "pack"):
        state = store.load_place(here)
        lying = next((it for it in inventory.ground_items(state, now) if it.uid == ref.id), None)
        if lying is None:
            return nothing(want, "gone")
        credited = {}
        leftover = inventory.add(c.inventory, lying, room, credited=credited)
        delivered = sum(credited.values())
        rows = []
        if delivered:
            inventory.take_from_ground(state, ref.id, delivered, now)
            store.save_place(state)
            save(ws, actor_id)
            kept = lying.model_copy(update={"quantity": delivered})
            row = result("gained", {"what": inventory.label(kept)}, of=actor_id, item=next(iter(credited)),
                         count=delivered, lots=list(credited), quantities=credited,
                         line=line_of(rule, what=inventory.label(kept)),
                         say=inventory.label(kept) + " is in the player's pack now.")
            operation.transfer(actor_id, "in", inventory.label(kept), row)
            rows.append(row)
        if leftover is not None:
            rows.append(result("left", {"what": inventory.label(leftover)}, of=actor_id, cause="no_room",
                               item=ref.id, count=leftover.quantity,
                               note="No room in your pack, so you leave " + inventory.label(leftover) + " on the ground here.",
                               say=inventory.label(leftover) + " is LEFT LYING here: there was no room in the "
                                   "player's pack. Never show it taken, pocketed or carried."))
            operation.transfer(actor_id, "left", inventory.label(leftover))
        t = _transfer(lying.quantity, delivered,
                      [Debit("", "ground", here, ref.id, delivered)] if delivered else [],
                      [Credit(actor_id, "pack", "", uid, k) for uid, k in credited.items()],
                      [it for it in c.inventory if it.uid in credited],
                      "" if leftover is None else "no_room", rows)

    if pair == ("lying", "hand"):
        why = objects.take(store, held.thing, actor_id, now)
        if why:
            return nothing(n, why)
        row = result("carried", {"what": ref.name}, of=actor_id, ref=ref.id, line=line_of(rule, what=ref.name),
                     say="The player carries " + ref.name + " now, in hand.")
        operation.transfer(actor_id, "in", ref.name, row)
        t = _transfer(n, 1, [Debit("", "lying", here, ref.id, 1)], [Credit(actor_id, "hand", "", ref.id, 1)],
                      [held.thing], "" if n == 1 else "short", [row])

    if pair == ("hand", "lying"):
        objects.drop(store, held.thing, here, now)
        operation.transfer(actor_id, "out", ref.name)
        row = result("left", {"what": ref.name}, of=actor_id, cause="set_down", ref=ref.id,
                     line=line_of(rule, what=ref.name), say=ref.name + " lies here now, set down by the player.")
        t = _transfer(n, 1, [Debit(actor_id, "hand", "", ref.id, 1)], [Credit("", "lying", here, ref.id, 1)],
                      [held.thing], "" if n == 1 else "short", [row])

    if pair == ("lying", "pack"):
        good = inventory.is_good(ref.name)
        if good not in inventory.GOODS:
            raise ValueError("the caller chose the wrong pair")
        piece = inventory.make_good(good)
        if not inventory.fits(c.inventory, piece, room):
            return nothing(n, "no_room")
        objects.change(store, held.thing, "gone", now, "taken into the pack")
        credited = {}
        inventory.add(c.inventory, piece, room, credited=credited)
        save(ws, actor_id)
        row = result("gained", {"what": inventory.label(piece)}, of=actor_id, item=next(iter(credited)), count=1,
                     lots=list(credited), quantities=credited,
                     say=inventory.label(piece) + " is in the player's pack now.")
        operation.transfer(actor_id, "in", inventory.label(piece), row)
        t = _transfer(n, 1, [Debit("", "lying", here, ref.id, 1)],
                      [Credit(actor_id, "pack", "", uid, k) for uid, k in credited.items()],
                      [it for it in c.inventory if it.uid in credited], "" if n == 1 else "short", [row])

    if op is not None and t.credits:
        op.moved.append(t)
    return t


# ---------------------------------------------------------------- B4: binding

@dataclass(frozen=True)
class Bound:
    ref: Ref | None
    also: tuple
    how: str


def key(x) -> tuple:
    return (x.owner, x.store, x.place, x.id)


def earlier(ws, actor_id: str) -> list:
    return [t for op in ws.line_ops if op.actor == actor_id and op.kind.startswith("action:") for t in op.moved]   # A26


def previous_step(ws, actor_id: str) -> list:
    steps = [op for op in ws.line_ops if op.kind.startswith("action:")]
    return list(steps[-1].moved) if steps and steps[-1].actor == actor_id else []


def bind(ws, actor_id: str, kind: str, item, text: str, among) -> Bound:
    named = (item or "").strip()                              # BENT: the text says strip(item); intent.item can be None
    phrase = named or text
    before = earlier(ws, actor_id)
    just = {key(c) for t in before for c in t.credits}
    refs = reach(ws, actor_id, among)
    refs = [r for r in refs if key(r) in just] + [r for r in refs if key(r) not in just]
    found = resolve(refs, phrase, whole_words=not named)
    if found.ref is not None:
        return Bound(found.ref, found.also, "by name")
    verbs = {stem(v) for v in actions.BY_KIND[kind].verbs}
    step = previous_step(ws, actor_id)
    last = {key(c) for c in step[-1].credits} if step else set()
    handed = [r for r in refs if key(r) in last]
    if not (words(phrase) - verbs) and handed and all(r is handed[0] or same_lot(handed[0], r) for r in handed):
        return Bound(handed[0], (), "handed on")
    return Bound(None, (), "nothing")
```

## The new module, `engine/results.py`

```
"""REHEARSAL ONLY (scratch copy). Doc 72b section 3.2 typed out as code."""
from __future__ import annotations

from engine import ledger, operation
from ui import console


def result(kind: str, facts: dict, *, of: str, line: str = "", note: str = "", cause: str = "", **fields) -> dict:
    if line and note:
        raise ValueError("give a line or a note, not both")        # A28
    row = ledger.add(kind, facts, of=of, **fields)
    if cause:
        row["cause"] = cause
    if line:
        op = operation.current()
        if op is not None:
            op.first_next = True
        try:
            console.ledger(line)
        finally:
            if op is not None:
                op.first_next = False
        row["shown"] = line
    elif note:
        console.note(note)
        row["shown"] = note
    return row
```

## The new data file, `data/rules/moves.yaml`

```
# REHEARSAL ONLY (scratch copy). Doc 72b section 4.1.
moves:
  - {from: hand, to: lying, line: "Left lying here: {what}."}
  - {from: pack, to: ground, line: "Left here: {what}. Items left behind vanish after {days} days."}
  - {from: lying, to: hand, line: "Now in hand: {what}."}
  - {from: lying, to: pack, line: ""}
  - {from: ground, to: pack, line: "Now in the pack: {what}."}
```

## The edits to existing files, one exact replacement each (`apply_build.py`)

```
"""Apply docs 72b's edits to existing files, in the SCRATCH COPY only. Each edit is one exact replacement that must match once."""
import io
import sys

root = sys.argv[1]
assert "scratchpad" in root.replace("\\", "/"), "scratch copy only"


def edit(rel, old, new, count=1):
    p = root + "/" + rel
    s = io.open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    old, new = old.replace("\n", nl), new.replace("\n", nl)
    n = s.count(old)
    if n != count:
        print("EDIT FAILED (%d matches, wanted %d) in %s: %r" % (n, count, rel, old[:70]))
        sys.exit(1)
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("edited", rel)


# B2: engine/operation.py, two fields
edit("engine/operation.py",
     "    relief: dict = field(default_factory=dict, repr=False)  # (c210)",
     "    first_next: bool = False\n    moved: list = field(default_factory=list)\n"
     "    relief: dict = field(default_factory=dict, repr=False)  # (c210)")

# B2: scenes/world.py, the closure and its two helpers
edit("scenes/world.py",
     "            def held(*a, _name=name, **k):\n"
     "                op.held.append((_name, a, k))\n",
     "            def held(*a, _name=name, **k):\n"
     "                first = _name == \"ledger\" and op.first_next\n"
     "                if first:\n"
     "                    op.first_next = False\n"
     "                m = self.first_marker(op) if first else None\n"
     "                if m is None:\n"
     "                    op.held.append((_name, a, k))\n"
     "                else:\n"
     "                    op.held.insert(m, (_name, a, k))\n")
edit("scenes/world.py",
     "                op.lines.append(turnlog._shown_text(_name, a, k) if _name in turnlog.SHOWN_KINDS else \" \".join(str(x) for x in a))   # says True)\n",
     "                text = turnlog._shown_text(_name, a, k) if _name in turnlog.SHOWN_KINDS else \" \".join(str(x) for x in a)\n"
     "                if m is None:\n"
     "                    op.lines.append(text)\n"
     "                else:\n"
     "                    op.lines.insert(self.lines_before(op, m), text)\n")
edit("scenes/world.py",
     "    @staticmethod\n    def line_mark(op) -> int | None:\n",
     "    @staticmethod\n    def first_marker(op) -> int | None:\n"
     "        return next((i for i, (name, a, k) in enumerate(op.held) if name == \"marker\"), None)\n\n"
     "    def lines_before(self, op, m: int) -> int:\n"
     "        return sum(1 for name, a, k in op.held[:m] if name not in (\"marker\", \"waited\") and name not in self.PANE)\n\n"
     "    @staticmethod\n    def line_mark(op) -> int | None:\n")

# B2: the five readers
edit("scenes/world.py",
     "        rows = [r for r in ledger.this_turn() if r.get(\"facts\") and not r.get(\"told\")]\n        for r in rows:\n",
     "        rows = [r for r in ledger.this_turn() if r.get(\"facts\") and not r.get(\"told\") and not r.get(\"shown\")]\n        for r in rows:\n")
edit("scenes/world.py",
     "        if self.line_failed and not [r for r in ledger.this_turn() if r.get(\"facts\") and not r.get(\"told\")]:\n",
     "        if self.line_failed and not [r for r in ledger.this_turn() if r.get(\"facts\") and not r.get(\"told\") and not r.get(\"shown\")]:\n")
edit("scenes/world.py",
     "rows = [r for r in rec.get(\"rows\", []) if r.get(\"facts\") and not (r.get(\"wait_line\") and op_id in delivered_waits)]",
     "rows = [r for r in rec.get(\"rows\", []) if r.get(\"facts\") and not r.get(\"shown\") and not (r.get(\"wait_line\") and op_id in delivered_waits)]")
edit("scenes/trade_narration.py",
     "        elif row.get(\"facts\"):\n            lines.extend(failures.stood_lines([row], rng))\n",
     "        elif row.get(\"facts\") and not row.get(\"shown\"):\n            lines.extend(failures.stood_lines([row], rng))\n")
edit("engine/outcome_prose.py",
     "        elif row.get(\"passage_only\") and row.get(\"facts\") and not row.get(\"told\") and row.get(\"of\", actor_id) == actor_id:",
     "        elif row.get(\"passage_only\") and row.get(\"facts\") and not row.get(\"told\") and not row.get(\"shown\") and row.get(\"of\", actor_id) == actor_id:")
edit("engine/outcome_prose.py",
     "                if row and not row.get(\"told\"):\n",
     "                if row and not row.get(\"told\") and not row.get(\"shown\"):\n")

# B3: engine/inventory.py, one function; engine/data_check.py, the startup check
edit("engine/inventory.py",
     "WORD_LISTS = (\"gift_words\",",
     "def take_from_ground(state, uid: str, n: int, now: int) -> int:\n"
     "    ground_items(state, now)\n"
     "    entry = next((g for g in state.ground if g[\"item\"][\"uid\"] == uid), None)\n"
     "    if entry is None:\n"
     "        return 0\n"
     "    have = entry[\"item\"][\"quantity\"]\n"
     "    if n >= have:\n"
     "        state.ground.remove(entry)\n"
     "        return have\n"
     "    entry[\"item\"][\"quantity\"] = have - n\n"
     "    return n\n\n\n"
     "WORD_LISTS = (\"gift_words\",")
edit("engine/data_check.py",
     "    bad += told.problems()                                             # (f661) what the engine decided, told to the player\n",
     "    bad += told.problems()                                             # (f661) what the engine decided, told to the player\n"
     "    from engine import holding\n"
     "    bad += holding.problems()\n")

# B5: scenes/inventory_actions.py
edit("scenes/inventory_actions.py",
     "    def on_discard(self, intent, text: str) -> None:\n"
     "        key = self.find_key(intent.item or text)\n"
     "        if not key:\n"
     "            if inv.find(self.pack, intent.item or text) or self.carried_named(intent.item or text) is not None \\\n"
     "                    or self.drop_object(intent.item or text, text):\n"
     "                if inv.find(self.pack, intent.item or text) or self.carried_named(intent.item or text) is not None:\n"
     "                    self.on_drop(intent, text)\n"
     "                return\n"
     "            self.refuse(\"You don't have that.\")\n"
     "            return\n",
     "    def on_discard(self, intent, text: str) -> None:\n"
     "        from engine import holding\n"
     "        key = self.find_key(intent.item or text)\n"
     "        if not key:\n"
     "            b = holding.bind(self, self.acting, \"discard\", intent.item, text, among=(\"hand\", \"pack\"))\n"
     "            if b.ref is None:\n"
     "                self.refuse(\"You don't have that.\")\n"
     "                return\n"
     "            self.on_drop(intent, text, chosen=b.ref)\n"
     "            return\n")
s = io.open(root + "/scenes/inventory_actions.py", encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"
a = s.index("    def carried_named(self, words: str):")
b = s.index("    def on_pick_up(self, intent, text: str) -> None:")
new = (
    "    def on_drop(self, intent, text: str, *, chosen=None) -> None:\n"
    "        from engine import holding\n"
    "        ref = chosen\n"
    "        marked = getattr(intent, \"_material_object\", None)\n"
    "        if ref is None and marked:\n"
    "            ref = next((r for r in holding.reach(self, self.acting, (\"hand\",)) if r.id == marked), None)\n"
    "            if ref is None:\n"
    "                return\n"
    "        if ref is None:\n"
    "            b = holding.bind(self, self.acting, \"drop\", intent.item, text, among=(\"hand\", \"pack\", \"key\"))\n"
    "            if b.ref is None:\n"
    "                self.refuse(\"You aren't carrying that.\")\n"
    "                return\n"
    "            ref = b.ref\n"
    "        if ref.store == \"key\":\n"
    "            k = ref.thing\n"
    "            self.refuse(f\"{cap_first(k.name)} is a {'quest' if k.kind == 'quest' else 'key'} item. You can't drop it.\")\n"
    "            return\n"
    "        to = \"lying\" if ref.store == \"hand\" else \"ground\"\n"
    "        t = holding.move(self, self.acting, ref, to, n=max(1, intent.count), reach_to=\"like\")\n"
    "        if t.status == \"none\":\n"
    "            self.refuse(\"You aren't carrying that.\")\n"
    "            return\n"
    "        if to == \"ground\":\n"
    "            for piece in t.things:\n"
    "                self.salvage(piece)\n"
    "            holding.save(self, self.acting)\n"
    "        what = ref.name if to == \"lying\" else \" and \".join(inv.label(piece) for piece in t.things)\n"
    "        self.narrate(f\"The player sets down {what} and leaves it here.\", text)\n\n").replace("\n", nl)
io.open(root + "/scenes/inventory_actions.py", "w", encoding="utf-8", newline="").write(s[:a] + new + s[b:])
print("edited scenes/inventory_actions.py (on_drop; carried_named and drop_object gone)")
```

## The corrections after the follow-up review, one exact replacement each (`apply_fixes.py`)

```
"""The corrections the follow-up builder review of 2026-12-03 asked for, applied to the SCRATCH BUILD only, on top of apply_build.py.
Each is one exact replacement that must match once. The edits to engine/holding.py are already in the listing of that file in
RUN_CODE.md; they are kept here to show what each correction changed. Run afresh, this script wants engine/holding.py as it
stood before them (RUN_CODE.md at revision 9cc4a19)."""
import io
import sys

root = sys.argv[1]
assert "scratchpad" in root.replace("\\", "/"), "scratch copy only"


def edit(rel, old, new):
    p = root + "/" + rel
    s = io.open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    old, new = old.replace("\n", nl), new.replace("\n", nl)
    n = s.count(old)
    if n != 1:
        print("EDIT FAILED (%d matches) in %s: %r" % (n, rel, old[:70]))
        sys.exit(1)
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("edited", rel)


# ---- finding 1: the cap never takes the thing just placed (engine/objects.py: trim, and its two callers)
edit("engine/objects.py",
     "def trim(store, place: str, minute: int) -> int:\n",
     "def trim(store, place: str, minute: int, keep: str = \"\") -> int:\n")
edit("engine/objects.py",
     "    gone = [e for e in rows if _faded(e, minute)]\n"
     "    keep = sorted((e for e in rows if e not in gone), key=lambda e: (int(e.data.get(\"touched\", e.since)), e.ref))\n"
     "    gone += keep[:max(0, len(keep) - int(O[\"per_place\"]))]\n",
     "    gone = [e for e in rows if _faded(e, minute) and e.ref != keep]\n"
     "    stay = sorted((e for e in rows if e not in gone), key=lambda e: (int(e.data.get(\"touched\", e.since)), e.ref))\n"
     "    gone += [e for e in stay if e.ref != keep][:max(0, len(stay) - int(O[\"per_place\"]))]\n")
edit("engine/objects.py",
     "        entities.move(store, e, \"broken\", minute, \"set down\")\n    trim(store, place, minute)\n",
     "        entities.move(store, e, \"broken\", minute, \"set down\")\n    trim(store, place, minute, keep=e.ref)\n")
edit("engine/objects.py",
     "        trim(store, place, minute)\n        return store.load_entity(ref) or e\n",
     "        trim(store, place, minute, keep=ref)\n        return store.load_entity(ref) or e\n")

# ---- finding 3: the stand-in when every row with facts is already shown (scenes/world.py)
edit("scenes/world.py",
     "        return failures.stood_lines(rows, rng) if rows else [failures.stood_any(rng)]\n",
     "        if rows:\n"
     "            return failures.stood_lines(rows, rng)\n"
     "        if any(r.get(\"facts\") and r.get(\"shown\") and not r.get(\"told\") for r in ledger.this_turn()):\n"
     "            return []\n"
     "        return [failures.stood_any(rng)]\n")
# the other way to order a mixed line, for the owner to compare (off unless a probe turns it on)
edit("scenes/world.py",
     "                first = _name == \"ledger\" and op.first_next\n",
     "                first = _name == \"ledger\" and op.first_next and not (getattr(self, \"in_step_order\", False) and self.lines_wait())\n")
edit("scenes/world.py",
     "    def lines_before(self, op, m: int) -> int:\n",
     "    def lines_wait(self) -> bool:\n"
     "        return any(e[3] for e in self.waiting) or any(e[3] for e in self.passages)\n\n"
     "    def lines_before(self, op, m: int) -> int:\n")

# ---- findings 2, 5, 7 and 8 (engine/holding.py)
edit("engine/holding.py",
     "from dataclasses import dataclass, field\n",
     "import string\nfrom dataclasses import dataclass, field\n")
edit("engine/holding.py",
     "PAIRS = {(\"hand\", \"lying\"): (\"what\",), (\"pack\", \"ground\"): (\"what\", \"days\"), (\"lying\", \"hand\"): (\"what\",),\n"
     "         (\"lying\", \"pack\"): (), (\"ground\", \"pack\"): (\"what\",)}                                           # A32: lying->pack passes none\n",
     "PAIRS = {(\"hand\", \"lying\"): (\"what\",), (\"pack\", \"ground\"): (\"what\", \"days\"), (\"lying\", \"hand\"): (\"what\",),\n"
     "         (\"lying\", \"pack\"): None, (\"ground\", \"pack\"): (\"what\",)}        # the facts a pair's line may name; None: it shows no line\n"
     "REACHES = (\"none\", \"same\", \"like\")\n")
edit("engine/holding.py",
     "        line = r.get(\"line\") or \"\"\n"
     "        for name in re.findall(r\"\\{(\\w*)\\}\", line):\n"
     "            if name not in PAIRS[pair]:\n"
     "                bad.append(f\"moves.yaml {pair}: the line names {{{name}}}, which that move does not pass\")\n",
     "        line = r.get(\"line\") or \"\"\n"
     "        if PAIRS[pair] is None:\n"
     "            if line:\n"
     "                bad.append(f\"moves.yaml {pair}: that move shows no line, so its line must be empty\")\n"
     "            continue\n"
     "        try:\n"
     "            fields = [(name, spec, conv) for _, name, spec, conv in string.Formatter().parse(line) if name is not None]\n"
     "        except ValueError:\n"
     "            bad.append(f\"moves.yaml {pair}: a brace in the line is not closed\")\n"
     "            continue\n"
     "        for name, spec, conv in fields:\n"
     "            if name not in PAIRS[pair] or spec or conv:\n"
     "                bad.append(f\"moves.yaml {pair}: the line names {{{name}}} in a way that move does not pass\")\n")
edit("engine/holding.py",
     "def take_lots(bag, uid: str, n: int, reach_to: str) -> list:\n    if n < 1:\n        raise ValueError(\"a count below one\")                 # A37\n",
     "def take_lots(bag, uid: str, n: int, reach_to: str) -> list:\n    if n < 1:\n        raise ValueError(\"a count below one\")                 # A37\n"
     "    if reach_to not in REACHES:\n        raise ValueError(f\"no such reach: {reach_to}\")\n")
edit("engine/holding.py",
     "    if not in_save(ws, actor_id):\n        raise ValueError(f\"the save holds no character {actor_id!r}\")\n    held = next(",
     "    if n < 1:\n        raise ValueError(\"a count below one\")\n"
     "    if reach_to not in REACHES:\n        raise ValueError(f\"no such reach: {reach_to}\")\n"
     "    op = operation.current()\n"
     "    if op is not None and op.actor and op.actor != actor_id:\n"
     "        raise ValueError(\"a move is made in the acting character's own operation\")\n"
     "    if not in_save(ws, actor_id):\n        raise ValueError(f\"the save holds no character {actor_id!r}\")\n    held = next(")
edit("engine/holding.py",
     "        t = _transfer(1, 1, [Debit(\"\", \"lying\", here, ref.id, 1)], [Credit(actor_id, \"hand\", \"\", ref.id, 1)],\n"
     "                      [held.thing], \"\", [row])\n",
     "        t = _transfer(n, 1, [Debit(\"\", \"lying\", here, ref.id, 1)], [Credit(actor_id, \"hand\", \"\", ref.id, 1)],\n"
     "                      [held.thing], \"\" if n == 1 else \"short\", [row])\n")
edit("engine/holding.py",
     "        t = _transfer(1, 1, [Debit(actor_id, \"hand\", \"\", ref.id, 1)], [Credit(\"\", \"lying\", here, ref.id, 1)],\n"
     "                      [held.thing], \"\", [row])\n",
     "        t = _transfer(n, 1, [Debit(actor_id, \"hand\", \"\", ref.id, 1)], [Credit(\"\", \"lying\", here, ref.id, 1)],\n"
     "                      [held.thing], \"\" if n == 1 else \"short\", [row])\n")
edit("engine/holding.py",
     "        t = _transfer(1, 1, [Debit(\"\", \"lying\", here, ref.id, 1)],\n"
     "                      [Credit(actor_id, \"pack\", \"\", uid, k) for uid, k in credited.items()],\n"
     "                      [it for it in c.inventory if it.uid in credited], \"\", [row])\n",
     "        t = _transfer(n, 1, [Debit(\"\", \"lying\", here, ref.id, 1)],\n"
     "                      [Credit(actor_id, \"pack\", \"\", uid, k) for uid, k in credited.items()],\n"
     "                      [it for it in c.inventory if it.uid in credited], \"\" if n == 1 else \"short\", [row])\n")
edit("engine/holding.py",
     "    op = operation.current()\n    if op is not None and t.credits:\n        op.moved.append(t)\n    return t\n",
     "    if op is not None and t.credits:\n        op.moved.append(t)\n    return t\n")
edit("engine/holding.py",
     "    verbs = {stem(v) for v in actions.BY_KIND[kind].verbs}\n"
     "    last = {key(c) for c in before[-1].credits} if before else set()\n",
     "    verbs = {stem(v) for v in actions.BY_KIND[kind].verbs}\n"
     "    step = previous_step(ws, actor_id)\n"
     "    last = {key(c) for c in step[-1].credits} if step else set()\n")
edit("engine/holding.py",
     "def bind(ws, actor_id: str, kind: str, item, text: str, among) -> Bound:\n",
     "def previous_step(ws, actor_id: str) -> list:\n"
     "    steps = [op for op in ws.line_ops if op.kind.startswith(\"action:\")]\n"
     "    return list(steps[-1].moved) if steps and steps[-1].actor == actor_id else []\n\n\n"
     "def bind(ws, actor_id: str, kind: str, item, text: str, among) -> Bound:\n")
edit("engine/holding.py",
     "def like(first, lot, reach_to: str) -> bool:\n"
     "    if reach_to == \"none\":\n        return False\n"
     "    if reach_to == \"same\":\n        return inventory.interchangeable_lots(first, lot)\n"
     "    if reach_to == \"like\":\n        return inventory.same_stack(first, lot)\n"
     "    raise ValueError(f\"no such reach: {reach_to}\")            # BENT: the text gives no fourth case; a builder must choose what a typo does\n",
     "def like(first, lot, reach_to: str) -> bool:\n"
     "    if reach_to == \"none\":\n        return False\n"
     "    if reach_to == \"same\":\n        return inventory.interchangeable_lots(first, lot)\n"
     "    return inventory.same_stack(first, lot)                   # \"like\"; take_lots and move refuse any other reach at their entry\n")
# ---- finding 2, finished after the fact check of these corrections: a refusal also says what was asked for
edit("engine/holding.py",
     "    if held is None:\n        return nothing(n, \"gone\")\n",
     "    want = ref.n if (ref.store, to) == (\"ground\", \"pack\") else n      # the whole entry is asked for there\n"
     "    if held is None:\n        return nothing(want, \"gone\")\n")
edit("engine/holding.py",
     "        if lying is None:\n            return nothing(1, \"gone\")\n",
     "        if lying is None:\n            return nothing(want, \"gone\")\n")
edit("engine/holding.py",
     "        if why:\n            return nothing(1, why)\n",
     "        if why:\n            return nothing(n, why)\n")
edit("engine/holding.py",
     "            return nothing(1, \"no_room\")\n",
     "            return nothing(n, \"no_room\")\n")
print("fixes applied")
```

## Script 1, `r1_mover.py`

```
"""Rehearsal 1: doc 72b sections 2 and 4 (the records, reach, the mover) on a real scene and save, in the scratch copy."""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 4)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import holding, inventory as inv, ledger, objects, operation, ruling, features
from llm.contracts import Ruling

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "  <- " + str(x)[:600], file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("rehearsal_72b_mover", location="parth")
ws, store = g.scene, g.store
me, here = ws.acting, ws.player.location
def C():
    return ws.player.character


ws.narrate = lambda event, text="": None
print("goods sample:", [k for k in inv.GOODS if "torch" in k or "venison" in k or "wine" in k][:8], "pack slots", ws.pack_slots(), "pack", len(C().inventory),
      file=sys.__stdout__)


def pack(*lots):
    C().inventory[:] = list(lots)
    store.save_player(ws.player)


def lot(good, n, **more):
    return inv.make_good(good, n).model_copy(update=more) if more else inv.make_good(good, n)


def ground():
    return [(g_["item"]["uid"], g_["item"]["quantity"], g_["item"].get("origin", ""), g_["minute"]) for g_ in store.load_place(here).ground]


def clear_ground():
    st = store.load_place(here)
    st.ground = []
    store.save_place(st)


def ref_of(store_name, uid):
    return next(r for r in holding.reach(ws, me, (store_name,)) if r.id == uid)


def moved(ref, to, **k):
    del shown[:]
    with ws.operation("action:drop", "rehearsal") as op:
        ledger.begin()
        t = holding.move(ws, me, ref, to, **k)
        return t, list(op.rows), list(op.moved), list(op.lines)


# ---- reach and the records
a, b = lot("torch", 3), lot("torch", 3)
pack(a, b)
refs = holding.reach(ws, me, ("hand", "pack", "worn", "key", "ground", "lying"))
check("reach: a pack Ref carries owner, store, place, id, n", any(r.owner == me and r.store == "pack" and r.place == "" and r.id == b.uid and r.n == 3 for r in refs))
check("reach: a Ref hashes and compares by owner, store, place, id", len({ref_of("pack", a.uid), ref_of("pack", a.uid)}) == 1)
check("same_lot: two like stacks", holding.same_lot(ref_of("pack", a.uid), ref_of("pack", b.uid)))
f = holding.resolve(holding.reach(ws, me, ("pack",)), "torches")
check("resolve: 'torches' picks the first stack, also empty", f.ref.id == a.uid and f.also == (), f)

# ---- row 1: two stacks alike, the second chosen, one dropped
t, rows, mv, lines = moved(ref_of("pack", b.uid), "ground", n=1)
gr = ground()
check("drop 1 of B: B loses it, A whole", [(i.uid == a.uid, i.quantity) for i in C().inventory] == [(True, 3), (False, 2)] and C().inventory[1].uid == b.uid,
      [(i.uid, i.quantity) for i in C().inventory])
check("...the ground entry has an id the pack does not hold", len(gr) == 1 and gr[0][0] not in {i.uid for i in C().inventory} and gr[0][1] == 1, gr)
check("...Transfer: asked 1, delivered 1, status all, debit B x1, credit ground", t.asked == 1 and t.delivered == 1 and t.status == "all" and t.why == ""
      and t.debits == (holding.Debit(me, "pack", "", b.uid, 1),) and t.credits == (holding.Credit("", "ground", here, gr[0][0], 1),), t)
r = rows[0] if rows else {}
check("...one left row: of, facts.what, cause, item is the ground id, count, shown, say", len(rows) == 1 and r["kind"] == "left" and r.get("of") == me
      and r["facts"] == {"what": "torch"} and r.get("cause") == "set_down" and r.get("item") == gr[0][0] and r.get("count") == 1
      and r.get("shown", "").startswith("Left here: torch. Items left behind vanish after") and "say" in r, r)
check("...the line reached the page once", [x for x in shown if x[0] == "ledger"] and len([x for x in shown if "Left here" in str(x[1])]) == 1, shown)
check("...op.moved holds the Transfer; op.transfers has the out flow", mv == [t], mv)
check("...the saved pack agrees", [(i.uid, i.quantity) for i in store.load_player().character.inventory] == [(a.uid, 3), (b.uid, 2)])
print("    line:", r.get("shown"), "| say:", r.get("say"), file=sys.__stdout__)

# ---- rows 2, 3: venison of two origins
clear_ground()
w, bo = lot("venison", 3, origin="wolf"), lot("venison", 3, origin="boar")
pack(w, bo)
check("same_stack holds across origins, interchangeable_lots does not", inv.same_stack(w, bo) and not inv.interchangeable_lots(w, bo))
t, rows, mv, lines = moved(ref_of("pack", bo.uid), "ground", n=1)
check("boar's chosen, one dropped: a boar's unit lies there and the wolf's lot is whole", [(x[1], x[2]) for x in ground()] == [(1, "boar")]
      and [(i.origin, i.quantity) for i in C().inventory] == [("wolf", 3), ("boar", 2)], (ground(), [(i.origin, i.quantity) for i in C().inventory]))
clear_ground()
w, bo = lot("venison", 3, origin="wolf"), lot("venison", 3, origin="boar")
pack(w, bo)
t, rows, mv, lines = moved(ref_of("pack", bo.uid), "ground", n=5, reach_to="like")
check("five with reach like: three boar and two wolf lie apart", sorted((x[1], x[2]) for x in ground()) == [(2, "wolf"), (3, "boar")], ground())
check("...two rows, two lines, debits chosen first, status all", len(rows) == 2 and t.status == "all" and [d.id for d in t.debits] == [bo.uid, w.uid]
      and [d.n for d in t.debits] == [3, 2] and len([x for x in shown if "Left here" in str(x[1])]) == 2, (rows, t))
check("...the wolf's last unit keeps its id in the pack", [(i.uid, i.quantity) for i in C().inventory] == [(w.uid, 1)], [(i.uid, i.quantity) for i in C().inventory])
clear_ground()
w, bo = lot("venison", 3, origin="wolf"), lot("venison", 3, origin="boar")
pack(w, bo)
t, rows, mv, lines = moved(ref_of("pack", bo.uid), "ground", n=5, reach_to="same")
check("five with reach same: three lie there, status part, why short", [(x[1], x[2]) for x in ground()] == [(3, "boar")] and t.status == "part" and t.why == "short"
      and t.asked == 5 and t.delivered == 3, (ground(), t))

# ---- row 4: five torches from two stacks: one entry of five
clear_ground()
a, b = lot("torch", 3), lot("torch", 3)
pack(a, b)
t, rows, mv, lines = moved(ref_of("pack", b.uid), "ground", n=5)
check("five torches from two stacks lie as one entry of five", [x[1] for x in ground()] == [5] and len(rows) == 1 and rows[0]["facts"]["what"] == "torch x5", (ground(), rows))
check("...the entry's id is B's own (the whole lot kept its id), and the pack holds A x1", ground()[0][0] == b.uid and [(i.uid, i.quantity) for i in C().inventory] == [(a.uid, 1)],
      (ground(), b.uid, [(i.uid, i.quantity) for i in C().inventory]))

# ---- more asked than held
clear_ground()
a = lot("torch", 3)
pack(a)
t, rows, mv, lines = moved(ref_of("pack", a.uid), "ground", n=5)
check("five dropped when three are held: three lie there, part, short", [x[1] for x in ground()] == [3] and t.status == "part" and t.why == "short" and C().inventory == [], (ground(), t))

# ---- (ground, pack)
gid = ground()[0][0]
t, rows, mv, lines = moved(ref_of("ground", gid), "pack", room=ws.pack_slots())
check("pick up the entry: pack credited, ground bare, one gained row with lots and quantities, line 'Now in the pack'",
      ground() == [] and sum(i.quantity for i in C().inventory) == 3 and len(rows) == 1 and rows[0]["kind"] == "gained" and rows[0]["item"] in {i.uid for i in C().inventory}
      and rows[0].get("lots") == [rows[0]["item"]] and rows[0].get("count") == 3 and rows[0].get("shown") == "Now in the pack: torch x3." and t.status == "all", (ground(), rows, t))
check("...Transfer: debit ground, credit the actor's pack under the pack's id", t.debits == (holding.Debit("", "ground", here, gid, 3),)
      and t.credits == (holding.Credit(me, "pack", "", rows[0]["item"], 3),) and [x.uid for x in t.things] == [rows[0]["item"]], t)

# room for part: the pack is full but for one stack with room for 2
stack = inv.GOODS["torch"].stack
slots = ws.pack_slots()
filler = [lot("venison", 1, origin=f"o{i}") for i in range(slots - 1)]
part = lot("torch", stack - 2)
pack(*filler, part)
st = store.load_place(here)
lying = lot("torch", 5)
st.ground = [{"item": lying.model_dump(), "minute": ws.minutes - 100}]
store.save_place(st)
t, rows, mv, lines = moved(ref_of("ground", lying.uid), "pack", room=slots)
check("room for part: the pack is credited 2, the rest lies under its old id with its old minute", part.quantity == stack and ground() == [(lying.uid, 3, "", ws.minutes - 100)],
      (part.quantity, stack, ground(), len(C().inventory), slots))
check("...one gained and one left row, status part, why no_room, the note shown", [r["kind"] for r in rows] == ["gained", "left"] and t.status == "part" and t.why == "no_room"
      and rows[1].get("cause") == "no_room" and rows[1].get("item") == lying.uid and rows[1].get("count") == 3 and rows[1]["shown"].startswith("No room in your pack")
      and rows[0]["item"] == part.uid and rows[0]["count"] == 2, (rows, t))
check("...asked is the whole entry (5), delivered 2", t.asked == 5 and t.delivered == 2, t)
# no room at all
t, rows, mv, lines = moved(ref_of("ground", lying.uid), "pack", room=slots)
check("no room: nothing moved, a left row with cause no_room and its note, no 'Now in the pack', status none, not offered to a later step",
      ground() == [(lying.uid, 3, "", ws.minutes - 100)] and [r["kind"] for r in rows] == ["left"] and t.status == "none" and t.why == "no_room"
      and not any("Now in the pack" in str(x[1]) for x in shown) and mv == [], (ground(), rows, t, mv))

# ---- gone, and a ground thing chosen at another place
stale = ref_of("ground", lying.uid)
clear_ground()
t, rows, mv, lines = moved(stale, "pack", room=slots)
check("a ground thing gone since it was chosen: none, gone, nothing written", t.status == "none" and t.why == "gone" and rows == [] and mv == [], (t, rows))
import dataclasses
st = store.load_place(here)
st.ground = [{"item": lying.model_dump(), "minute": ws.minutes}]
store.save_place(st)
elsewhere = dataclasses.replace(ref_of("ground", lying.uid), place="some_other_place")
t, rows, mv, lines = moved(elsewhere, "pack", room=slots)
check("a ground thing chosen at another place: none, gone", t.status == "none" and t.why == "gone" and rows == [], (t, rows))
clear_ground()
a = lot("torch", 3)
pack(a)
stale = ref_of("pack", a.uid)
pack()
t, rows, mv, lines = moved(stale, "ground", n=1)
check("a pack thing gone since it was chosen: none, gone", t.status == "none" and t.why == "gone" and rows == [], (t, rows))

# ---- the guards
a = lot("torch", 3)
pack(a)
ra = ref_of("pack", a.uid)


def raises(fn, exc=ValueError):
    got = []
    with ws.operation("action:drop", "rehearsal"):
        ledger.begin()
        try:
            fn()
            got.append(False)
        except exc:
            got.append(True)
        except Exception as e:
            got.append(repr(e))
    return got[0]


before = (store.load_player().model_dump_json(), store.load_place(here).model_dump_json())
check("a pair not in the table raises", raises(lambda: holding.move(ws, me, ra, "hand")) is True)
gref = None
st = store.load_place(here)
st.ground = [{"item": lot("torch", 1).model_dump(), "minute": ws.minutes}]
store.save_place(st)
gref = holding.reach(ws, me, ("ground",))[0]
check("a pair into the pack with no room given raises", raises(lambda: holding.move(ws, me, gref, "pack")) is True)
check("a Ref whose owner is someone else raises", raises(lambda: holding.move(ws, me, dataclasses.replace(ra, owner="another"), "ground")) is True)
check("a count below one raises (A37)", raises(lambda: holding.move(ws, me, ra, "ground", n=0)) is True)
other = simlib.stood_beside(ws, "another")
check("move for a character the save does not hold raises before anything changes",
      raises(lambda: holding.move(ws, "another", dataclasses.replace(ra, owner="another"), "ground")) is True
      and [(i.uid, i.quantity) for i in other.character.inventory] == [(a.uid, 3)], [(i.uid, i.quantity) for i in other.character.inventory])
del ws.player_of
clear_ground()
dup = lot("torch", 2).model_copy(update={"uid": a.uid})
pack(a, dup)
res = raises(lambda: holding.move(ws, me, ref_of("pack", a.uid), "ground", n=1))
check("a pack with two lots under one id: move raises, and does not answer gone", res is True, res)
pack(a)
check("reach with an unknown store raises", raises(lambda: holding.reach(ws, me, ("box",))) is True)
check("reach for an unknown character raises", raises(lambda: holding.reach(ws, "nobody", ("pack",))) is True)

# ---- loose things: (lying, hand), (hand, lying), (lying, pack)
def rule(**k):
    return Ruling.model_validate({"answer": "", **k}, context={"capabilities": list(ruling.C), "becomes": list(features.F["becomes"])})


def make(name, what="left here"):
    with ws.operation("test", "make room"):
        ledger.begin()
        ruling.make_room(ws, me, rule(sense="yes", needs=[{"kind": "thing", "name": name, "what": what}]))
    return next(r for r in holding.reach(ws, me, ("lying",)) if holding.words(name) <= holding.words(r.name))


lad = make("a rope ladder", "left by a carter, frayed at one end")
check("reach: a loose thing is nobody's, at this place", lad.owner == "" and lad.store == "lying" and lad.place == here and lad.n == 1, lad)
t, rows, mv, lines = moved(lad, "hand")
e = store.load_entity(lad.id)
check("(lying, hand): carried, its owner the character, one carried row with of, ref, line 'Now in hand'", e.state == "carried" and e.owner == me and len(rows) == 1
      and rows[0]["kind"] == "carried" and rows[0].get("of") == me and rows[0].get("ref") == lad.id and rows[0].get("shown") == f"Now in hand: {lad.name}."
      and t.debits == (holding.Debit("", "lying", here, lad.id, 1),) and t.credits == (holding.Credit(me, "hand", "", lad.id, 1),), (e.state, rows, t))
print("    line:", rows[0].get("shown") if rows else None, file=sys.__stdout__)
hand = next(r for r in holding.reach(ws, me, ("hand",)) if r.id == lad.id)
check("reach: a thing in hand is the character's", hand.owner == me and hand.place == "", hand)
t, rows, mv, lines = moved(hand, "lying")
e = store.load_entity(lad.id)
check("(hand, lying): lies here, nobody's, one left row with of, cause, ref, line 'Left lying here'", e.state == "here" and e.owner == "" and e.place == here and len(rows) == 1
      and rows[0]["kind"] == "left" and rows[0].get("of") == me and rows[0].get("cause") == "set_down" and rows[0].get("ref") == lad.id
      and rows[0].get("shown") == f"Left lying here: {lad.name}.", (e.state, e.owner, rows))
print("    line:", rows[0].get("shown") if rows else None, file=sys.__stdout__)

# heavy, and full hands
import config as _cfg
lying_now = next(r for r in holding.reach(ws, me, ("lying",)) if r.id == lad.id)
ent = store.load_entity(lad.id)
ent.data.setdefault("tags", []).append("heavy")
with ws.operation("test", "tag"):
    store.save_entity(ent)
lying_now = next(r for r in holding.reach(ws, me, ("lying",)) if r.id == lad.id)
t, rows, mv, lines = moved(lying_now, "hand")
check("(lying, hand) with a heavy thing: nothing moved, no row, why heavy", t.status == "none" and t.why == "heavy" and rows == [] and store.load_entity(lad.id).state == "here", (t, rows))

# (lying, pack): a loose thing that is a good
pack()
wine = make("a jar of wine", "set down by a porter")
good = inv.is_good(wine.name)
print("    is_good of", repr(wine.name), "->", repr(good), file=sys.__stdout__)
if good in inv.GOODS:
    full = [lot("venison", 1, origin=f"o{i}") for i in range(slots)]
    pack(*full)
    t, rows, mv, lines = moved(wine, "pack", room=slots)
    check("(lying, pack) with a full pack: the thing still lies there and the pack is unchanged", t.status == "none" and t.why == "no_room" and rows == []
          and store.load_entity(wine.id) is not None and store.load_entity(wine.id).state == "here" and len(C().inventory) == slots, (t, rows))
    pack()
    t, rows, mv, lines = moved(wine, "pack", room=slots)
    gone = store.load_entity(wine.id)
    check("(lying, pack): the thing is gone, the good is in the pack, a gained row with no line and no shown", gone is None and len(C().inventory) == 1
          and rows and rows[0]["kind"] == "gained" and rows[0]["item"] == C().inventory[0].uid and "shown" not in rows[0] and t.status == "all", (gone, rows, t))
else:
    check("a loose thing that is a good could be made for the rehearsal", False, good)
t_bad = raises(lambda: holding.move(ws, me, next(r for r in holding.reach(ws, me, ("lying",)) if r.id == lad.id), "pack", room=slots))
check("(lying, pack) for a thing that is not a good raises", t_bad is True, t_bad)

# ---- save: the named character's own row
a = lot("torch", 3)
pack(a)
check("in_save: true for the scene's own character, false for one the save lacks", holding.in_save(ws, me) and not holding.in_save(ws, "another"))

print("\nFAILED:" if bad else "\nall ok", bad, file=sys.__stdout__)
```

## Script 2, `r2_page.py`

```
"""Rehearsal 2: doc 72b sections 3, 5, 6 and 7 through real typed lines (the stub reads and narrates), in the scratch copy."""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from core.interrupts import Interrupt
from core.models import KeyItem
from engine import holding, inventory as inv, ledger, operation
from engine.results import result
from llm.gateway import LLMError
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "  <- " + str(x)[:900], file=sys.__stdout__)
    if not ok:
        bad.append(n)


def say(*a):
    print("    ", *a, file=sys.__stdout__)


shown = simlib.quiet_console()
g = simlib.campaign("rehearsal_72b_page", seed=4, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
me = ws.acting
real_look, real_wait, real_narration = ws.on_look, ws.on_wait, stub.a_Narration
here = ws.player.location


def C():
    return ws.player.character


def page():
    """The page: a passage as P, every other shown thing as (kind, text)."""
    return ["P" if k == "narrate" else t for k, t in shown]


def play(text, plan, look=None, wait=None, pick=None):
    stub.plan = plan
    if look:
        ws.on_look = look
    if wait:
        ws.on_wait = wait
    real_pick = ws.on_pick_up
    if pick:
        ws.on_pick_up = pick
    del shown[:]
    try:
        return ws.turn(text)
    finally:
        ws.on_look, ws.on_wait, ws.on_pick_up = real_look, real_wait, real_pick
        stub.plan = None


def pack(*lots):
    C().inventory[:] = list(lots)
    store.save_player(ws.player)


def ground():
    return [(x["item"]["uid"], x["item"]["quantity"]) for x in store.load_place(here).ground]


def clear_ground():
    st = store.load_place(here)
    st.ground = []
    store.save_place(st)


seen = {}


def step_a(intent, text):
    console.note("A1")
    ws.narrate("The player looks the square over.")
    console.note("A2")


def step_r(intent, text):                                   # a later step that declares a result with a line, then narrates
    seen["row"] = result("left", {"what": "a marker stone"}, of=ws.acting, cause="set_down", line="R-LINE", say="A marker stone lies here now.")
    op = operation.current()
    seen["first_next_after"] = op.first_next
    seen["held_names"] = [h[0] for h in op.held]
    seen["lines"] = list(op.lines)
    console.note("B1")
    ws.narrate("The player waits by the well.")
    console.note("B2")
    seen["held_names2"] = [h[0] for h in op.held]
    seen["lines2"] = list(op.lines)


def step_nr(intent, text):                                  # narrates first, then declares
    console.note("B1")
    ws.narrate("The player waits by the well.")
    seen["row"] = result("left", {"what": "a marker stone"}, of=ws.acting, cause="set_down", line="R-LINE", say="A marker stone lies here now.")
    op = operation.current()
    seen["held_names"] = [h[0] for h in op.held]
    seen["lines"] = list(op.lines)


ONE, TWO = [{"kind": "wait"}], [{"kind": "look"}, {"kind": "wait"}]

# ---- B2, 3.4
out = play("I wait by the well.", ONE, wait=step_r)
check("3.4 one action: the result's line, then its note, then the passage, then the later note", page()[:4] == ["R-LINE", "B1", "P", "B2"], page())
out = play("I look the square over and wait by the well.", TWO, step_a, step_r)
p = page()
check("3.4 row 1: in a later step the result's line is shown before the line's passage", out is True and p.index("R-LINE") < p.index("P"), p)
say("page:", p[:8])
check("3.4 row 2: the entry stands before the first marker in op.held, and its text at the matching place in op.lines",
      seen["held_names"] == ["ledger", "marker"] and seen["lines"] == ["R-LINE"] and seen["held_names2"][:2] == ["ledger", "marker"]
      and seen["lines2"] == ["R-LINE", "B1", "B2"], (seen["held_names"], seen["lines"], seen["held_names2"], seen["lines2"]))
check("3.4 row 6: after result the mark is not left set", seen["first_next_after"] is False)
check("3.4 row 7: the row has shown", seen["row"].get("shown") == "R-LINE" and seen["row"].get("cause") == "set_down", seen["row"])
rec = [r for o in store.load_operations()["ops"] for r in o.get("rows", []) if r.get("shown") == "R-LINE"]
check("3.4 row 7: ...and the operation's saved record has it too", len(rec) >= 1, [o.get("rows") for o in store.load_operations()["ops"][-3:]])
out = play("I look the square over and wait by the well.", TWO, step_a, step_nr)
p = page()
check("3.4 row 4: a step that narrates first and then calls result: the line still comes first", p.index("R-LINE") < p.index("P")
      and seen["held_names"][0] == "ledger" and seen["lines"][0] == "R-LINE", (p, seen["held_names"], seen["lines"]))
check("...each line shown once", p.count("R-LINE") == 1 and p.count("B1") == 1, p)

del shown[:]
row = result("left", {"what": "x"}, of=me, line="OUTSIDE")
check("3.4 row 5: result with no operation open prints the line at once", page() == ["OUTSIDE"] and row.get("shown") == "OUTSIDE", page())
del shown[:]
row = result("left", {"what": "x"}, of=me)
check("3.4 row 5: ...with no line and no note it prints nothing and marks nothing", page() == [] and "shown" not in row, (page(), row))
try:
    result("left", {"what": "x"}, of=me, line="a", note="b")
    both = False
except ValueError:
    both = True
check("A28: both a line and a note raises", both)


# the passage cannot be written
def lost(u, k):
    raise RuntimeError("the passage could not be written")


def step_only(intent, text):
    seen["row"] = result("left", {"what": "a marker stone"}, of=ws.acting, cause="set_down", line="R-LINE", say="A marker stone lies here now.")
    ws.narrate("The player waits by the well.")


def step_plain(intent, text):
    seen["row"] = ledger.add("left", {"what": "a marker stone"}, of=ws.acting, say="A marker stone lies here now.")
    ws.narrate("The player waits by the well.")


stub.a_Narration = lost
out = play("I wait by the well.", ONE, wait=step_only)
p = page()
check("3.4 row 8: the passage cannot be written: no stand-in line for the shown row, and the receipt stands alone when every row is shown",
      p.count("R-LINE") == 1 and len([x for x in shown if x[0] == "narrate"]) == 0, shown)
say("page:", shown)
out = play("I wait by the well.", ONE, wait=step_plain)
check("3.4 row 11: a row written by ledger.add with facts and no line still gets its stand-in line",
      any(k == "narrate" and "marker stone" in t for k, t in shown), shown)
say("page:", shown)
stub.a_Narration = real_narration


def told_probe(intent, text):
    result("left", {"what": "a marker stone"}, of=ws.acting, line="R-LINE", say="A marker stone lies here now.")
    seen["told"] = ledger.told()


out = play("I wait by the well.", ONE, wait=told_probe)
check("3.4 row 12: ledger.told() still returns the say of a shown row", "A marker stone lies here now." in seen["told"], seen["told"])

# crash after the commit
ws.crash_after_commit = "action:wait"
try:
    play("I wait by the well.", ONE, wait=step_only)
    died = False
except Interrupt:
    died = True
owed = len(store.unshown())
del shown[:]
told = ws.recover_unshown()
p = [t for k, t in shown]
check("3.4 row 10: closed after the commit: at load the held line is shown once and no line is made from the shown row",
      died and owed >= 1 and told and p.count("R-LINE") == 1 and not any("marker stone" in str(t) for t in p), (died, owed, shown))
say("recovered page:", shown)
ws.crash_after_commit = None

# ---- B5: typed lines through the new on_drop
torch_stack = inv.GOODS["torch"].stack
a, b = inv.make_good("torch", 3), inv.make_good("torch", 3)
pack(a, b)
clear_ground()
out = play("I drop a torch.", [{"kind": "drop", "item": "torch", "count": 1}])
p = page()
rows = [r for r in ledger.last() if r["kind"] == "left"] or [r for r in ledger.this_turn() if r["kind"] == "left"]
check("6: 'drop a torch' sets one down from the first stack, shows 'Left here' then the passage", out is True and p and str(p[0]).startswith("Left here: torch.")
      and "P" in p and [(i.uid, i.quantity) for i in C().inventory] == [(a.uid, 2), (b.uid, 3)] and [q for _, q in ground()] == [1], (out, p, ground()))
check("6.3 row 5: a pack item dropped leaves a left row with facts, of, cause, the ground entry's id and the count", len(rows) == 1 and rows[0].get("of") == me
      and rows[0]["facts"] == {"what": "torch"} and rows[0].get("cause") == "set_down" and rows[0].get("item") == ground()[0][0] and rows[0].get("count") == 1, rows)
say("page:", p[:4])

# trace 1: drop two torches, then pick it back up (pick_up in the shape of section 5)
a, b = inv.make_good("torch", 3), inv.make_good("torch", 3)
pack(a, b)
clear_ground()


def pick_after(intent, text):
    bd = holding.bind(ws, ws.acting, "pick_up", intent.item, text, among=("ground", "lying"))
    seen["bound"] = bd
    seen["earlier"] = holding.earlier(ws, ws.acting)
    if bd.ref is None:
        ws.refuse("Nothing like that lies here.")
        return
    seen["t2"] = holding.move(ws, ws.acting, bd.ref, "pack", room=ws.pack_slots())
    ws.narrate("The player picks it back up.", text)


out = play("I drop two torches, then pick it back up.", [{"kind": "drop", "item": "torches", "count": 2}, {"kind": "pick_up", "item": "it"}], pick=pick_after)
p = page()
bd, t2 = seen.get("bound"), seen.get("t2")
check("7 step 1: two taken from A as a new lot", out is True and len(seen.get("earlier", [])) == 1 and seen["earlier"][0].debits == (holding.Debit(me, "pack", "", a.uid, 2),), seen.get("earlier"))
check("7 step 7: bind for pick_up hands on what the newest move put on the ground", bd is not None and bd.how == "handed on" and bd.ref is not None and bd.ref.store == "ground", bd)
check("7 steps 8 to 10: the pack takes both on stack A; pack A x3, B x3; the ground bare", t2 is not None and t2.status == "all"
      and [(i.uid, i.quantity) for i in C().inventory] == [(a.uid, 3), (b.uid, 3)] and ground() == [], (t2, [(i.uid, i.quantity) for i in C().inventory], ground()))
check("7 step 9: a gained row: item A, count 2, lots [A]; line 'Now in the pack: torch x2.'", t2 is not None and t2.rows and t2.rows[0].get("item") == a.uid
      and t2.rows[0].get("count") == 2 and t2.rows[0].get("lots") == [a.uid] and t2.rows[0].get("shown") == "Now in the pack: torch x2.", t2 and t2.rows)
check("7: both engine lines are shown ahead of the line's one passage", "P" in p and all(p.index(x) < p.index("P") for x in p if str(x).startswith(("Left here", "Now in the pack"))), p)
say("page:", p[:6])

# a later step: 6.3 row 1
a = inv.make_good("torch", 3)
pack(a)
clear_ground()
out = play("I look the square over and drop a torch.", [{"kind": "look"}, {"kind": "drop", "item": "torch", "count": 1}], look=step_a)
p = page()
check("6.3 row 1: in a line of several steps 'Left here' is shown before the line's passage", out is True and any(str(x).startswith("Left here") for x in p)
      and next(i for i, x in enumerate(p) if str(x).startswith("Left here")) < p.index("P"), p)
say("page:", p[:6])

# key item
C().key_items.append(KeyItem(id="k1", name="silver amulet", description="a keepsake"))
store.save_player(ws.player)
a = inv.make_good("torch", 3)
pack(a)
clear_ground()
out = play("I drop the amulet.", [{"kind": "drop", "item": "amulet", "count": 1}])
check("6.5: 'drop the amulet' where it is a key item: refused in today's words, nothing moved",
      any("Silver amulet is a key item. You can't drop it." in str(t) for k, t in shown) and ground() == [] and len(C().key_items) == 1, shown)
out = play("I drop the lantern.", [{"kind": "drop", "item": "lantern", "count": 1}])
check("6.5: a thing not carried: 'You aren't carrying that.'", any("You aren't carrying that." in str(t) for k, t in shown) and ground() == [], shown)

# discard
out = play("I discard a torch.", [{"kind": "discard", "item": "torch", "count": 1}])
p = page()
check("6.5: 'discard the torch' with no key item of that name: dropped as by drop", any(str(x).startswith("Left here: torch.") for x in p) and [q for _, q in ground()] == [1], (p, ground()))
out = play("I discard the lantern.", [{"kind": "discard", "item": "lantern", "count": 1}])
check("6.5: discard with nothing of that name: 'You don't have that.'", any("You don't have that." in str(t) for k, t in shown), shown)
out = play("I discard the amulet.", [{"kind": "discard", "item": "amulet", "count": 1}])
check("6.5: discard a key item: the question", any("Discard it for good?" in str(t) for k, t in shown), shown)
ws.turn("no")

# more asked than held, and the narration names what lies there
a = inv.make_good("torch", 3)
pack(a)
clear_ground()
events = []
real_narrate = ws.narrate
ws.narrate = lambda event, text="": (events.append(event), real_narrate(event, text))[1]
out = play("I drop five torches.", [{"kind": "drop", "item": "torches", "count": 5}])
check("A25: five asked, three held: three lie there and the narration names three", [q for _, q in ground()] == [3] and any("torch x3" in str(e) for e in events), (ground(), events))
w, bo = inv.make_good("venison", 3).model_copy(update={"origin": "wolf"}), inv.make_good("venison", 3).model_copy(update={"origin": "boar"})
pack(w, bo)
clear_ground()
del events[:]
out = play("I drop five venison.", [{"kind": "drop", "item": "venison", "count": 5}])
p = page()
check("6.3 row 4: five from two lots of different origin: two lines, one for each origin", len([x for x in p if str(x).startswith("Left here")]) == 2 and sorted(q for _, q in ground()) == [2, 3], (p, ground()))
check("6.5 last row: the narration names what really lies there", events and "venison x3 and venison x2" in str(events[-1]), events)
say("narration event:", events[-1] if events else None)
ws.narrate = real_narrate

# the passage cannot be written for a pack drop, and a crash after its commit
a = inv.make_good("torch", 3)
pack(a)
clear_ground()
stub.a_Narration = lost
out = play("I drop a torch.", [{"kind": "drop", "item": "torch", "count": 1}])
stub.a_Narration = real_narration
p = [t for k, t in shown]
check("6.5: a pack drop whose passage cannot be written: 'Left here' once, and no other line",
      len([x for x in p if str(x).startswith("Left here")]) == 1 and len([1 for k, t in shown if k == "narrate"]) == 0, shown)
say("page:", shown)
a = inv.make_good("torch", 3)
pack(a)
clear_ground()
ws.crash_after_commit = "action:drop"
try:
    play("I drop a torch.", [{"kind": "drop", "item": "torch", "count": 1}])
    died = False
except Interrupt:
    died = True
del shown[:]
ws.recover_unshown()
p = [t for k, t in shown]
check("6.5: the same, with the game closed after the commit: at load it is shown once", died and len([x for x in p if str(x).startswith("Left here")]) == 1
      and not any(k == "narrate" and "torch" in str(t).lower() for k, t in shown[1:]), (died, shown))
say("recovered page:", shown)
ws.crash_after_commit = None

# the intent gains no attribute
import types
a = inv.make_good("torch", 3)
pack(a)
it = types.SimpleNamespace(item="torch", count=1)
with ws.operation("action:drop", "I drop a torch"):
    ledger.begin()
    ws.on_drop(it, "I drop a torch")
check("6.5: after on_drop the intent has no attribute it did not have before", sorted(vars(it)) == ["count", "item"], vars(it))
it = types.SimpleNamespace(item="torch", count=1)
with ws.operation("action:discard", "I discard a torch"):
    ledger.begin()
    ws.on_discard(it, "I discard a torch")
check("6.5: ...and after on_discard", sorted(vars(it)) == ["count", "item"], vars(it))

# the whole line, when the reader names nothing
from engine import items as _items
sword = next((bid for bid, bse in _items.CATALOG.items() if "longsword" == bse.name.lower()), None)
say("longsword base:", sword)

# save: the named character's own row (A34)
other = simlib.stood_beside(ws, "another")
other.character.inventory[:] = []
store.save_player(other, who="another")
first_before = store.load_player().model_dump_json()
st = store.load_place(here)
lying = inv.make_good("torch", 2)
st.ground = [{"item": lying.model_dump(), "minute": ws.minutes}]
store.save_place(st)
err = None
with ws.operation("action:pick_up", "rehearsal"):
    ledger.begin()
    try:
        rr = next(r for r in holding.reach(ws, "another", ("ground",)) if r.id == lying.uid)
        t = holding.move(ws, "another", rr, "pack", room=20)
    except Exception as e:
        err = repr(e)
try:
    saved_other = store.load_player("another")
    other_pack = [(i.good, i.quantity) for i in saved_other.character.inventory]
except Exception as e:
    other_pack = repr(e)
check("A34: a move into a second character's pack changes that character's saved row and not the first's", err is None and other_pack == [("torch", 2)]
      and store.load_player().model_dump_json() == first_before, (err, other_pack))
del ws.player_of

print("\nFAILED:" if bad else "\nall ok", bad, file=sys.__stdout__)
```

## Script 3, `r3_scenarios.py`

```
"""Rehearsal 3: the same drop and discard scenarios played on today's tree and on the scratch build, dumped for a diff.
It uses typed lines and the scene's state only, so it runs on both. argv[1]: where to write the dump."""
import json
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from core.interrupts import Interrupt
from core.models import KeyItem
from engine import inventory as inv, items, ledger, objects

shown = simlib.quiet_console()
g = simlib.campaign("rehearsal_72b_scen", seed=4, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
here = ws.player.location
real_narration = stub.a_Narration
events = []
real_narrate = ws.narrate
ws.narrate = lambda event, text="": (events.append(str(event)), real_narrate(event, text))[1]
out = {}


def C():
    return ws.player.character


def reset(*lots, keys=()):
    with ws.operation("test", "reset"):
        for e in objects.carried(store, ws.acting) + objects.here(store, here):
            store.delete_entity(e.ref)
        st = store.load_place(here)
        st.ground = []
        store.save_place(st)
    C().inventory[:] = list(lots)
    C().key_items[:] = list(keys)
    store.save_player(ws.player)
    store.clear_question() if hasattr(store, "clear_question") else None


def in_hand(name):
    with ws.operation("test", "make"):
        e = objects.make(store, here, name, "", minute=ws.minutes)
    with ws.operation("action", "pick up"):
        ledger.begin()
        ws.on_pick_up(types.SimpleNamespace(item=name, count=1), "I pick up " + name)
    return e.ref


def lot(good, n, **more):
    it = inv.make_good(good, n)
    return it.model_copy(update=more) if more else it


def dump(name, result=None):
    rows = []
    for r in ledger.last():
        if r["kind"] in ("left", "gained", "carried", "refused", "failed"):
            rows.append({k: (r[k] if k not in ("item", "ref", "lots", "quantities") else "<id>") for k in sorted(r)
                         if k in ("kind", "of", "facts", "cause", "count", "item", "ref", "shown", "say", "step", "why", "lots")})
    out[name] = {
        "result": str(result),
        "page": [[k, ("<passage>" if k == "narrate" and not t.startswith(("You ", "Before", "To pick", "A moment")) else t)] for k, t in shown],
        "events": list(events),
        "pack": [[i.good or i.name, i.quantity, i.origin] for i in C().inventory],
        "ground": [[x["item"].get("good") or x["item"]["name"], x["item"]["quantity"], x["item"].get("origin", "")] for x in store.load_place(here).ground],
        "hand": sorted(e.name for e in objects.carried(store, ws.acting)),
        "lying": sorted(e.name for e in objects.here(store, here)),
        "keys": [k.name for k in C().key_items],
        "rows": rows,
    }


def play(name, text, plan, before=None):
    stub.plan = plan
    del shown[:], events[:]
    try:
        if before:
            before()
        res = ws.turn(text)
    except Interrupt:
        res = "INTERRUPT"
    except Exception as e:
        res = "ERROR " + repr(e)
    finally:
        stub.plan = None
    dump(name, res)


def drop(item, count=1):
    return [{"kind": "drop", "item": item, "count": count}]


AMULET = KeyItem(id="k1", name="silver amulet", description="a keepsake")

reset(lot("torch", 3), lot("torch", 3))
play("S01 drop one torch of two stacks", "I drop a torch.", drop("torch"))
reset(lot("torch", 3), lot("torch", 3))
play("S02 drop five torches from two stacks", "I drop five torches.", drop("torches", 5))
reset(lot("venison", 3, origin="wolf"), lot("venison", 3, origin="boar"))
play("S03 drop five venison of two origins", "I drop five venison.", drop("venison", 5))
reset(lot("torch", 3))
play("S04 drop five when three are held", "I drop five torches.", drop("torches", 5))
reset(lot("torch", 3), keys=[AMULET])
play("S05 drop a key item", "I drop the amulet.", drop("amulet"))
reset(lot("torch", 3))
play("S06 drop a thing not carried", "I drop the lantern.", drop("lantern"))
rope = next((gd.id for gd in inv.GOODS.values() if gd.name.lower() == "rope"), None) or next(gd.id for gd in inv.GOODS.values() if "rope" in gd.name.lower())
reset(lot(rope, 1))
in_hand("a rope ladder")
play("S07 drop the rope ladder: in hand, with a rope in the pack", "I drop the rope ladder.", drop("the rope ladder"))
reset(lot(rope, 1))
in_hand("a rope ladder")
play("S08 drop the rope: a rope ladder in hand, a rope in the pack", "I drop the rope.", drop("the rope"))
reset(lot("torch", 3))
in_hand("a rope ladder")
play("S09 drop the ladder: in hand, named loosely", "I drop the ladder.", drop("the ladder"))
reset(lot("torch", 3))
play("S10 look, then drop a torch", "I look around and drop a torch.", [{"kind": "look"}, {"kind": "drop", "item": "torch", "count": 1}])
reset(lot("torch", 3))
play("S11a discard a torch", "I discard a torch.", [{"kind": "discard", "item": "torch", "count": 1}])
reset(lot("torch", 3))
play("S11b discard a thing not held", "I discard the lantern.", [{"kind": "discard", "item": "lantern", "count": 1}])
reset(lot("torch", 3), keys=[AMULET])
play("S11c discard a key item", "I discard the amulet.", [{"kind": "discard", "item": "amulet", "count": 1}])
play("S11d ...answered no", "no", None)
reset(lot("torch", 3))
in_hand("a rope ladder")
play("S12a discard the ladder: in hand, loosely, no pack match", "I discard the ladder.", [{"kind": "discard", "item": "the ladder", "count": 1}])
reset(lot(rope, 1))
in_hand("a rope ladder")
play("S12b discard the rope: a rope ladder in hand, a rope in the pack", "I discard the rope.", [{"kind": "discard", "item": "the rope", "count": 1}])
reset(lot(rope, 1))
in_hand("a rope ladder")
play("S12c discard the rope ladder: in hand in full, a rope in the pack", "I discard the rope ladder.", [{"kind": "discard", "item": "the rope ladder", "count": 1}])


def lost(u, k):
    raise RuntimeError("the passage could not be written")


reset(lot("torch", 3))
stub.a_Narration = lost
play("S13a pack drop, the passage cannot be written", "I drop a torch.", drop("torch"))
stub.a_Narration = real_narration
reset(lot("torch", 3))
in_hand("a rope ladder")
stub.a_Narration = lost
play("S13b hand drop, the passage cannot be written", "I drop the rope ladder.", drop("the rope ladder"))
stub.a_Narration = real_narration

reset(lot("torch", 3), keys=[KeyItem(id="k2", name="brass key", description="a key")])
in_hand("a brass lamp")
play("S14 a name that fits a key item and a thing in hand equally", "I drop the brass.", drop("brass"))
reset(lot("silverleaf", 2), keys=[AMULET])
play("S15 a name that fits a key item better than a pack item", "I drop the silver amulet.", drop("silver amulet"))
reset(items.make("longsword", "common", 1))
play("S16a the whole line, no item named: I drop my sword", "I drop my sword.", drop(""))
reset(lot("torch", 3))
play("S16b the whole line, no item named: I drop the torch by the door", "I drop the torch by the door.", drop(""))
reset(items.make("longsword", "common", 1))
play("S16c the whole line, no full stop: I drop my sword", "I drop my sword", drop(""))
reset(lot("torch", 3))
play("S16d the whole line, the thing last before a full stop: I drop the torch.", "I drop the torch.", drop(""))
reset(lot("torch", 3))
play("S16e the whole line, no full stop: I drop the torch", "I drop the torch", drop(""))
reset(lot("silverleaf", 2))
play("S16f the whole line names nothing held: she leaves it", "she leaves it", drop(""))
reset(lot("torch", 3), lot("torch", 3))
play("S02b drop five of 'torch' from two stacks", "I drop five torches.", drop("torch", 5))
reset(lot("torch", 3))
play("S04b drop five of 'torch' when three are held", "I drop five torches.", drop("torch", 5))
reset(lot("torch", 3))
play("S04c a count of nothing", "I drop a torch.", [{"kind": "drop", "item": "torch"}])
reset(items.make("longsword", "common", 1), items.make("longsword", "common", 1))
play("S17 two longswords, drop two", "I drop two longswords.", drop("longswords", 2))
reset(items.make("longsword", "common", 1))
real_has = ws.has
ws.has = lambda mid: 0.0 if mid == "salvager" else real_has(mid)
play("S18 gear dropped with the salvage perk", "I drop the longsword.", drop("longsword"))
reset(lot("torch", 3))
play("S18b a later step, with the perk", "I look around and drop the longsword.", [{"kind": "look"}, {"kind": "drop", "item": "longsword", "count": 1}],
     before=lambda: (C().inventory.append(items.make("longsword", "common", 1)), store.save_player(ws.player)))
ws.has = real_has

reset(lot("torch", 3))
ws.crash_after_commit = "action:drop"
play("S19a pack drop, the game closed after the commit", "I drop a torch.", drop("torch"))
ws.crash_after_commit = None
del shown[:], events[:]
try:
    ws.recover_unshown()
    dump("S19b ...the recovery at load")
except Exception as e:
    out["S19b ...the recovery at load"] = "ERROR " + repr(e)

# the trial path's mark
reset(lot("torch", 3))
ref = in_hand("a rope ladder")
it = types.SimpleNamespace(item="the rope ladder", count=1, _material_object=ref)
del shown[:], events[:]
with ws.operation("action", "I drop the rope ladder"):
    ledger.begin()
    ws.on_drop(it, "I drop the rope ladder")
dump("S20a a thing a trial path marked, in hand")
reset(lot("torch", 3), keys=[KeyItem(id="k3", name="rope ladder token", description="a token")])
it = types.SimpleNamespace(item="the rope ladder", count=1, _material_object="object:nowhere:nothing")
del shown[:], events[:]
with ws.operation("action", "I drop the rope ladder"):
    ledger.begin()
    ws.on_drop(it, "I drop the rope ladder")
dump("S20b a thing a trial path marked, not carried, with a key item of a like name and no pack match")

# c102's two scenarios
reset(lot("torch", 3))
play("S21 look, then drop a thing not held", "I look around and drop my brass brooch.", [{"kind": "look"}, {"kind": "drop", "item": "brass brooch", "summary": "drop the brass brooch"}])
reset()
st = store.load_place(here)
inv.leave_on_ground(st, inv.make_good("torch"), ws.minutes)
store.save_place(st)
play("S22 drop a wooden torch (none), pick up the torch on the floor, drop it",
     "I try dropping my wooden torch, pick up the torch on the floor and drop it by the door.",
     [{"kind": "drop", "item": "wooden torch", "summary": "drop a torch"}, {"kind": "pick_up", "item": "torch", "summary": "pick up a torch"},
      {"kind": "drop", "item": "torch", "summary": "drop a torch"}])
# 592's: set down elsewhere
reset(lot("torch", 3))
in_hand("a rope ladder")
elsewhere = next(p for p in ws.world.places if p != here and ws.world.places[p].type not in ("road",))
ws.player.location = elsewhere
del shown[:], events[:]
with ws.operation("action", "I drop the ladder"):
    ledger.begin()
    ws.on_drop(types.SimpleNamespace(item="the ladder", count=1), "I drop the ladder")
lad = next((e for e in store.find_entities(kind="object") if "ladder" in e.name), None)
out["S23 a thing in hand set down elsewhere"] = {"state": lad.state if lad else None, "place_is_elsewhere": bool(lad and lad.place == elsewhere), "owner": lad.owner if lad else None}
ws.player.location = here

json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1, sort_keys=True)
print("scenarios:", len(out), file=sys.__stdout__)
```

## ...and its comparison, `r3_compare.py`

```
import json
import sys

a = json.load(open(sys.argv[1], encoding="utf-8"))
b = json.load(open(sys.argv[2], encoding="utf-8"))
same = []
for name in sorted(a):
    x, y = a[name], b.get(name)
    if x == y:
        same.append(name)
        continue
    print("=" * 4, name)
    if not isinstance(x, dict) or not isinstance(y, dict):
        print("   today:", x)
        print("   after:", y)
        continue
    for k in sorted(set(x) | set(y)):
        if x.get(k) != y.get(k):
            print("  ", k)
            print("      today:", json.dumps(x.get(k))[:1500])
            print("      after:", json.dumps(y.get(k))[:1500])
print()
print("THE SAME IN BOTH:", len(same))
for n in same:
    print("   ", n, "| page:", json.dumps(a[n].get("page") if isinstance(a[n], dict) else a[n])[:300])
```

## Script 4, `r4_binding.py`

```
"""Rehearsal 4: the rows of doc 72b sections 3.4, 5.2 and 6.5 not yet played, on the scratch build."""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from engine import holding, inventory as inv, ledger, objects, operation
from engine.results import result
from llm.gateway import LLMError
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "  <- " + str(x)[:900], file=sys.__stdout__)
    if not ok:
        bad.append(n)


def say(*a):
    print("    ", *a, file=sys.__stdout__)


shown = simlib.quiet_console()
g = simlib.campaign("rehearsal_72b_bind", seed=4, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
me, here = ws.acting, ws.player.location
real = {k: getattr(ws, k) for k in ("on_look", "on_wait", "on_pick_up")}
real_narration = stub.a_Narration
seen = {}


def C():
    return ws.player.character


def reset(*lots, ground=()):
    with ws.operation("test", "reset"):
        for e in objects.carried(store, me) + objects.here(store, here):
            store.delete_entity(e.ref)
        st = store.load_place(here)
        st.ground = [{"item": it.model_dump(), "minute": ws.minutes - 10} for it in ground]
        store.save_place(st)
    C().inventory[:] = list(lots)
    store.save_player(ws.player)


def play(text, plan, **handlers):
    stub.plan = plan
    for k, v in handlers.items():
        setattr(ws, k, v)
    del shown[:]
    seen.clear()
    try:
        return ws.turn(text)
    finally:
        for k, v in real.items():
            setattr(ws, k, v)
        stub.plan = None


def page():
    return ["P" if k == "narrate" else t for k, t in shown]


def lot(good, n, **more):
    it = inv.make_good(good, n)
    return it.model_copy(update=more) if more else it


def pick_after(intent, text):
    bd = holding.bind(ws, ws.acting, "pick_up", intent.item, text, among=("ground", "lying"))
    seen["bound"] = bd
    seen["earlier_me"] = holding.earlier(ws, ws.acting)
    seen["earlier_other"] = [t for op in ws.line_ops if op.actor == "another" for t in op.moved]
    seen["kinds"] = [(op.kind, op.actor, len(op.moved)) for op in ws.line_ops]
    if bd.ref is None:
        ws.refuse("Nothing like that lies here.")
        return
    seen["t2"] = holding.move(ws, ws.acting, bd.ref, "pack", room=ws.pack_slots())
    ws.narrate("The player picks it up.", text)


PICK_IT = {"kind": "pick_up", "item": "it"}

# ---- 5.2
reset(lot("venison", 3, origin="wolf"), lot("venison", 3, origin="boar"))
play("I drop five venison, then pick it up.", [{"kind": "drop", "item": "venison", "count": 5}, PICK_IT], on_pick_up=pick_after)
check("5.2 'it' with two different things just put there binds nothing", seen["bound"].ref is None and seen["bound"].how == "nothing", seen.get("bound"))
reset(lot("torch", 3), ground=[lot("torch", 1)])
play("I look around, then pick it up.", [{"kind": "look"}, PICK_IT], on_pick_up=pick_after)
check("5.2 'it' with nothing just put there binds nothing", seen["bound"].ref is None, seen.get("bound"))
reset(lot("torch", 3))
play("I drop a torch, then pick up the lantern.", [{"kind": "drop", "item": "torch", "count": 1}, {"kind": "pick_up", "item": "the lantern"}], on_pick_up=pick_after)
check("5.2 a named thing that is not held binds nothing though the step before put one thing there", seen["bound"].ref is None, seen.get("bound"))
old = lot("venison", 1, origin="wolf")
reset(lot("venison", 1, origin="boar"), ground=[old])
play("I drop the venison, then pick up venison.", [{"kind": "drop", "item": "venison", "count": 1}, {"kind": "pick_up", "item": "venison"}], on_pick_up=pick_after)
bd = seen["bound"]
check("5.2 a tie between a thing just put there and an older one: the newer is ref, the older is in also",
      bd.ref is not None and bd.ref.thing.origin == "boar" and [r.thing.origin for r in bd.also] == ["wolf"] and bd.how == "by name", bd)
check("5.2 earlier gives only this character's own steps", len(seen["earlier_me"]) == 1 and seen["earlier_other"] == [], seen.get("kinds"))
say("line_ops:", seen.get("kinds"))

# a pick-up that tops up one stack and opens another, then "drop it"
stack = inv.GOODS["torch"].stack
reset(lot("torch", stack - 1), ground=[lot("torch", 3)])


def pick_named(intent, text):
    bd = holding.bind(ws, ws.acting, "pick_up", intent.item, text, among=("ground", "lying"))
    seen["t1"] = holding.move(ws, ws.acting, bd.ref, "pack", room=ws.pack_slots())
    ws.narrate("The player picks up the torches.", text)


binds = []
real_bind = holding.bind
holding.bind = lambda *a, **k: (binds.append(a[2]), real_bind(*a, **k))[1]
play("I pick up the torches, then drop it.", [{"kind": "pick_up", "item": "torches"}, {"kind": "drop", "item": "it", "count": 1}], on_pick_up=pick_named)
t1 = seen.get("t1")
packed = [(i.quantity) for i in C().inventory]
check("5.2 one pick-up topped up one stack and opened another", t1 is not None and len(t1.credits) == 2 and [c.n for c in t1.credits] == [1, 2], t1)
check("5.2 ...then 'it' is bound to the first of the two: one unit leaves the topped-up stack", packed == [stack - 1, 2]
      and [x["item"]["quantity"] for x in store.load_place(here).ground] == [1], (packed, store.load_place(here).ground))
say("page:", page()[:6])

# ---- 6.5: chosen is not bound again; a typed drop binds once; discard binds once and drop not at all
reset(lot("torch", 3))
del binds[:]
play("I drop a torch.", [{"kind": "drop", "item": "torch", "count": 1}])
check("6.5 reached by a typed drop, on_drop binds once", binds == ["drop"], binds)
reset(lot("torch", 3))
del binds[:]
play("I discard a torch.", [{"kind": "discard", "item": "torch", "count": 1}])
check("6.5 on_discard binds once and on_drop, handed chosen, does not bind again", binds == ["discard"], binds)
holding.bind = real_bind

# a thing chosen, then gone before the move; another stack of the same name must not be substituted
a, b = lot("torch", 3), lot("torch", 3, origin="x")
reset(a, b)
stale = next(r for r in holding.reach(ws, me, ("pack",)) if r.id == a.uid)
C().inventory.remove(a)
store.save_player(ws.player)
del shown[:]
with ws.operation("action:drop", "I drop a torch"):
    ledger.begin()
    ws.on_drop(types.SimpleNamespace(item="torch", count=1), "I drop a torch", chosen=stale)
check("6.5 a thing chosen, then gone before the move: 'You aren't carrying that.', and no second look by name",
      any("You aren't carrying that." in str(t) for k, t in shown) and [(i.uid, i.quantity) for i in C().inventory] == [(b.uid, 3)]
      and store.load_place(here).ground == [], (shown, [(i.uid, i.quantity) for i in C().inventory]))

# ---- (lying, hand) with full hands
reset()
with ws.operation("test", "make"):
    made = [objects.make(store, here, f"a brass lamp number {w}", "", minute=ws.minutes) for w in ("one", "two", "three", "four", "five")]
whys = []
with ws.operation("action:pick_up", "rehearsal") as op:
    ledger.begin()
    for r in holding.reach(ws, me, ("lying",)):
        whys.append(holding.move(ws, me, r, "hand").why)
    rows = [r["kind"] for r in op.rows]
check("4.5 (lying, hand) with full hands: four carried, the fifth not, no row for it, why full", whys == ["", "", "", "", "full"] and rows == ["carried"] * 4
      and len(objects.carried(store, me)) == 4, (whys, rows))

# ---- 3.4 row 3: a waited entry held before the marker
def step_a(intent, text):
    console.note("A1")
    ws.narrate("The player looks the square over.")
    console.note("A2")


def flush_then(intent, text):
    ws.flush(text)
    ws.narrate("The player waits by the well.")
    result("left", {"what": "a marker stone"}, of=ws.acting, line="R-LINE", say="A marker stone lies here now.")
    op = operation.current()
    seen["held"] = [h[0] for h in op.held]
    seen["lines"] = ["P" if x not in ("R-LINE", "A1", "A2") else x for x in op.lines]


reset()
out = play("I look the square over and wait by the well.", [{"kind": "look"}, {"kind": "wait"}], on_look=step_a, on_wait=flush_then)
check("3.4 row 3: with a waited entry held before the marker, the line stands before the marker and at the matching place in op.lines",
      seen.get("held") == ["narrate", "waited", "ledger", "marker"] and seen.get("lines") == ["P", "R-LINE"], (seen.get("held"), seen.get("lines")))
say("held:", seen.get("held"), "lines:", seen.get("lines"), "page:", page()[:7])


# ---- 3.4 row 9: a step failed and the only row with facts is shown
def lost(u, k):
    raise RuntimeError("the passage could not be written")


def step_shown(intent, text):
    result("left", {"what": "a marker stone"}, of=ws.acting, line="R-LINE", say="A marker stone lies here now.")
    ws.narrate("The player looks the square over.")


def step_fails(intent, text):
    raise LLMError("the model failed")


stub.a_Narration = lost
out = play("I look the square over and wait by the well.", [{"kind": "look"}, {"kind": "wait"}], on_look=step_shown, on_wait=step_fails)
stub.a_Narration = real_narration
p = [(k, t) for k, t in shown]
check("3.4 row 9: a step failed and the only row with facts is shown: no stand-in line of the row, and no 'You manage it.' beside the part-done line",
      out == "part" and sum(1 for k, t in p if t == "R-LINE") == 1 and not any("marker stone" in str(t) for k, t in p if k == "narrate"), (out, p))
say("page:", p)

print("\nFAILED:" if bad else "\nall ok", bad, file=sys.__stdout__)
```

## Script 5, `r5_fence.py`

```
"""Rehearsal 5: the fence of doc 72 (section 3.3 to 3.6) written out as a scan, to see whether the rule is well defined and what its
first run finds; and what the rule as worded would miss. Reads files only. argv[1]: the tree to scan."""
import ast
import collections
import sys
from pathlib import Path

root = Path(sys.argv[1])
ALLOWED = ("engine/holding.py",)
STORE_FILES = ("engine/inventory.py", "engine/objects.py", "engine/equipment.py")
CALLS = {"inventory": {"add", "take", "take_item", "move_lots", "remove_goods", "leave_on_ground", "pick_up", "take_from_ground"},
         "objects": {"take", "drop", "change", "make"},
         "equipment": {"equip", "unequip"}}
LISTS = {"inventory", "stash", "key_items", "equipment"}
METHODS = {"append", "remove", "pop", "insert", "extend", "clear"}
OTHER_METHODS = {"update", "setdefault", "sort", "reverse", "popitem", "__setitem__", "__delitem__"}
DIRS = ("engine", "scenes", "npc", "services", "character")


def names_of(tree):
    """local name -> store module, for every import of a store module in the file, wherever it is written."""
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "engine":
            for a in node.names:
                if a.name in CALLS:
                    out[a.asname or a.name] = a.name
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.startswith("engine.") and a.name.split(".")[1] in CALLS and a.asname:
                    out[a.asname] = a.name.split(".")[1]
        if isinstance(node, ast.ImportFrom) and node.module in ("engine.inventory", "engine.objects", "engine.equipment"):
            for a in node.names:
                if a.name in CALLS[node.module.split(".")[1]]:
                    out["BARE:" + (a.asname or a.name)] = node.module.split(".")[1]
    return out


def owner_fn(tree):
    spans = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            spans.append((node.lineno, node.end_lineno, node.name))
    def fn(line):
        best = [s for s in spans if s[0] <= line <= s[1]]
        return max(best, key=lambda s: s[0])[2] if best else "<module>"
    return fn


calls, writes, missed, bare = [], [], [], []
for d in DIRS:
    for p in sorted((root / d).rglob("*.py")):
        rel = p.relative_to(root).as_posix()
        if rel in ALLOWED or rel in STORE_FILES:
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        names, fn = names_of(tree), owner_fn(tree)
        bare += [(rel, k) for k in names if k.startswith("BARE:")]
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                f = node.func
                if isinstance(f.value, ast.Name) and names.get(f.value.id) and f.attr in CALLS[names[f.value.id]]:
                    calls.append((rel, fn(node.lineno), names[f.value.id] + "." + f.attr))
                if isinstance(f.value, ast.Attribute) and f.value.attr in LISTS:
                    if f.attr in METHODS:
                        writes.append((rel, fn(node.lineno), "." + f.value.attr + "." + f.attr))
                    elif f.attr in OTHER_METHODS:
                        missed.append((rel, fn(node.lineno), "." + f.value.attr + "." + f.attr))
            targets = []
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
                targets = [node.target]
            for t in targets:
                for x in (t.elts if isinstance(t, (ast.Tuple, ast.List)) else [t]):
                    if isinstance(x, ast.Attribute) and x.attr in LISTS:
                        (writes if isinstance(node, ast.Assign) else missed).append(
                            (rel, fn(node.lineno), "." + x.attr + (" =" if isinstance(node, ast.Assign) else " augmented or annotated =")))
                    if isinstance(x, ast.Subscript) and isinstance(x.value, ast.Attribute) and x.value.attr in LISTS:
                        writes.append((rel, fn(node.lineno), "." + x.value.attr + "[..] ="))
            if isinstance(node, ast.Delete):
                for x in node.targets:
                    if isinstance(x, ast.Subscript) and isinstance(x.value, ast.Attribute) and x.value.attr in LISTS:
                        missed.append((rel, fn(node.lineno), "del ." + x.value.attr + "[..]"))

print("tree:", root.name)
print("calls of the store functions outside the store files and the mover:", len(calls), "in", len({c[0] for c in calls}), "files")
for k, v in sorted(collections.Counter(c[2] for c in calls).items()):
    print("   ", k, v)
print("direct writes to a character's lists, as the rule words them:", len(writes), "in", len({w[0] for w in writes}), "files")
for k, v in sorted(collections.Counter(w[2] for w in writes).items()):
    print("   ", k, v)
print("exemptions the first run would list (file, function), calls and writes together:", len({(x[0], x[1]) for x in calls + writes}))
print("writes the rule's wording does NOT name:", len(missed))
for m in sorted(set(missed)):
    print("   ", m)
print("store functions imported by their bare name (the scan would not see a call of them):", bare)
for who in ("on_drop", "on_discard", "drop_object", "carried_named", "salvage", "to_pack"):
    print("   ", who, "->", sorted({x[2] for x in calls + writes if x[1] == who}))
```

## Script 6, `r6_reach.py`

```
"""Rehearsal 6: the two rows of doc 72a section 6 about `reach` that had only been read: it changes nothing, and it reads the
character named. On the scratch build."""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from core.models import KeyItem
from engine import holding, inventory as inv, items, objects
from storage import statehash

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "  <- " + str(x)[:700], file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("rehearsal_72a_reach", seed=4, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
me, here = ws.acting, ws.player.location
c = ws.player.character
c.inventory[:] = [inv.make_good("torch", 3), items.make("longsword", "common", 1)]
c.key_items[:] = [KeyItem(id="k1", name="silver amulet", description="a keepsake")]
store.save_player(ws.player)
days = inv.RULES["ground_days"]
with ws.operation("test", "set"):
    st = store.load_place(here)
    st.ground = [{"item": inv.make_good("venison", 1).model_dump(), "minute": ws.minutes - days * 1440 - 5},
                 {"item": inv.make_good("wine", 1).model_dump(), "minute": ws.minutes - 5}]
    store.save_place(st)
    fresh = objects.make(store, here, "a brass lamp", "", minute=ws.minutes)
    old = objects.make(store, here, "a cracked jug", "", minute=ws.minutes)
    old.data["touched"] = ws.minutes - (int(objects.O["fade_days"]) + 1) * 1440
    old.since = old.data["touched"]
    store.save_entity(old)
    carried = objects.make(store, here, "a rope ladder", "", minute=ws.minutes)
    objects.take(store, carried, me, ws.minutes)
before = (statehash.digest(store), ws.player.model_dump())
refs = holding.reach(ws, me, ("hand", "pack", "worn", "key", "ground", "lying"))
after = (statehash.digest(store), ws.player.model_dump())
check("reach changes nothing: the save's digest and the player's record are equal before and after, with an old ground item and a faded thing there",
      before == after and len(store.load_place(here).ground) == 2)
by = {}
for r in refs:
    by.setdefault(r.store, []).append(r)
check("reach lists each store asked for in the order asked", [r.store for r in refs] == sorted([r.store for r in refs], key=("hand", "pack", "worn", "key", "ground", "lying").index))
check("...the ground entry that has lain too long is left out, the fresh one listed", [r.name for r in by.get("ground", [])] == ["wine"], [r.name for r in by.get("ground", [])])
check("...the faded loose thing is left out, the fresh one listed", sorted(r.name for r in by.get("lying", [])) == ["the brass lamp"], [r.name for r in by.get("lying", [])])
check("...a worn thing carries its slot; a key item its id; a thing in hand is the character's",
      all(r.slot for r in by.get("worn", [])) and by["key"][0].id == "k1" and by["hand"][0].owner == me and by["hand"][0].place == "",
      (by.get("worn"), by.get("key"), by.get("hand")))
print("    worn:", [(r.slot, r.name) for r in by.get("worn", [])], "| pack:", [(r.name, r.n, r.extra) for r in by["pack"]], file=sys.__stdout__)

# a second character, with its own pack, standing elsewhere
elsewhere = next(p for p in ws.world.places if p != here and ws.world.places[p].type not in ("road",))
other = simlib.stood_beside(ws, "another", location=elsewhere)
other.character.inventory[:] = [inv.make_good("silverleaf", 2)]
other.character.equipment.clear()
other.character.key_items[:] = []
with ws.operation("test", "set"):
    st = store.load_place(elsewhere)
    inv.leave_on_ground(st, inv.make_good("candles", 1) if "candles" in inv.GOODS else inv.make_good("torch", 1), ws.minutes)
    store.save_place(st)
    objects.make(store, elsewhere, "a tin whistle", "", minute=ws.minutes)
r2 = holding.reach(ws, "another", ("hand", "pack", "worn", "key", "ground", "lying"))
check("reach for a second character lists that character's things and what lies where it stands, and none of the first's",
      [r.name for r in r2 if r.store == "pack"] == ["silverleaf"] and not [r for r in r2 if r.store in ("hand", "worn", "key")]
      and len([r for r in r2 if r.store == "ground"]) == 1 and [r.name for r in r2 if r.store == "lying"] == ["the tin whistle"]
      and all(r.owner == "another" for r in r2 if r.store == "pack") and all(r.place == elsewhere for r in r2 if r.store in ("ground", "lying")),
      [(r.store, r.owner, r.place, r.name) for r in r2])
del ws.player_of
try:
    holding.reach(ws, "nobody", ("pack",))
    ok = False
except ValueError:
    ok = True
check("reach for an id the scene holds no character for raises ValueError", ok)
print("\nFAILED:" if bad else "\nall ok", bad, file=sys.__stdout__)
```

## Script 7, `r7_names.py`

```
"""Rehearsal 7: doc 72a's two headline counts, made again with the scratch build's own engine/holding.py (a second typing-out of
section 3, with owner and place on a Ref), to see that it agrees with FACTS 3 and 5."""
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 3))
simlib.quiet_console()
from engine import holding, inventory as inv, items, quests

pack = [inv.make_good(g) for g in inv.GOODS]
pack += [items.make(b, "common", 1) for b in items.CATALOG if b not in ("goods", "raw_material")]
pack += [items.make_raw(m) for m in items.MATERIALS]
refs = [holding.item_ref("player", "pack", "", it, "") for it in pack]
names = [it.name for it in pack]
print("items:", len(pack), "different names:", len(set(names)), file=sys.__stdout__)
own = sum(1 for r in refs if holding.resolve(refs, r.name).ref is r)
today = sum(1 for it in pack if inv.find(pack, it.name) is it)
print("each name typed as itself picks that item: the rule", own, "of", len(refs), "| today's inventory.find", today, "of", len(pack), file=sys.__stdout__)
n = good = good_today = 0
for r, it in zip(refs, pack):
    head, sep, tail = r.name.partition(" of ")
    if head.endswith("s"):
        continue
    plural = quests.plural(head) + sep + tail
    n += 1
    good += holding.resolve(refs, plural).ref is r
    good_today += inv.find(pack, plural) is it
print("each name typed as its plural picks that item: the rule", good, "of", n, "| today's inventory.find", good_today, "of", n, file=sys.__stdout__)
```

## Script 9, `r9_corrections.py`

```
"""Rehearsal 9: one check for each correction the follow-up builder review of 2026-12-03 asked for. Each must FAIL on the scratch
build as it stood at the first rehearsal and pass once the correction is in. Run from the scratch build's root."""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from engine import holding, inventory as inv, ledger, objects, operation
from llm.gateway import LLMError
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "  <- " + str(x)[:700], file=sys.__stdout__)
    if not ok:
        bad.append(n)


def say(*a):
    print("    ", *a, file=sys.__stdout__)


shown = simlib.quiet_console()
g = simlib.campaign("rehearsal_72b_fixes", seed=4, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
me, here = ws.acting, ws.player.location
real = {k: getattr(ws, k) for k in ("on_look", "on_wait", "on_pick_up")}
real_narration = stub.a_Narration
seen = {}


def C():
    return ws.player.character


def reset(*lots, ground=()):
    with ws.operation("test", "reset"):
        for e in objects.carried(store, me) + store.find_entities(kind="object", place=here):
            store.delete_entity(e.ref)
        st = store.load_place(here)
        st.ground = [{"item": it.model_dump(), "minute": ws.minutes - 10} for it in ground]
        store.save_place(st)
    C().inventory[:] = list(lots)
    store.save_player(ws.player)


def play(text, plan, **handlers):
    stub.plan = plan
    for k, v in handlers.items():
        setattr(ws, k, v)
    del shown[:]
    seen.clear()
    try:
        return ws.turn(text)
    finally:
        for k, v in real.items():
            setattr(ws, k, v)
        stub.plan = None


def page():
    return [(k, t) for k, t in shown if not t.startswith("Parth has an adventurers' guild")]


def lost(u, k):
    raise RuntimeError("the passage could not be written")


def in_op(fn, kind="action:drop"):
    out = []
    with ws.operation(kind, "rehearsal") as op:
        ledger.begin()
        try:
            out.append(fn())
        except Exception as e:
            out.append(e)
        out.append(list(op.rows))
    return out[0], out[1] if len(out) > 1 else []


# ---- finding 1: the cap never takes the thing just set down, or just made
reset()
with ws.operation("test", "make"):
    apple = objects.make(store, here, "an apple", "", minute=ws.minutes)
with ws.operation("action:pick_up", "take"):
    ledger.begin()
    objects.take(store, store.load_entity(apple.ref), me, ws.minutes)
with ws.operation("test", "make six"):
    for w in ("one", "two", "three", "four", "five", "six"):
        objects.make(store, here, f"a zinc pot {w}", "", minute=ws.minutes)
ref = next(r for r in holding.reach(ws, me, ("hand",)) if r.id == apple.ref)
t, rows = in_op(lambda: holding.move(ws, me, ref, "lying"))
after = store.load_entity(apple.ref)
lying = sorted(e.name for e in objects.here(store, here, ws.minutes))
check("F1 a thing set down at a place at its cap, all touched this minute, lies there after", after is not None and after.state == "here"
      and "the apple" in lying and len(lying) == int(objects.O["per_place"]), (after and after.state, lying))
check("F1 ...and every Credit of the Transfer names a thing that is there", not isinstance(t, Exception)
      and all(store.load_entity(c.id) is not None for c in t.credits), t)
with ws.operation("test", "make at the cap"):
    made = objects.make(store, here, "an anvil of air", "", minute=ws.minutes)
check("F1 a thing made at a place at its cap is there after it is made", store.load_entity(made.ref) is not None
      and len(objects.here(store, here, ws.minutes)) == int(objects.O["per_place"]), sorted(e.name for e in objects.here(store, here, ws.minutes)))

# ---- finding 2: asked is what was asked, for every pair
reset()
with ws.operation("test", "make"):
    lamp = objects.make(store, here, "a brass lamp", "", minute=ws.minutes)
lref = next(r for r in holding.reach(ws, me, ("lying",)) if r.id == lamp.ref)
t, rows = in_op(lambda: holding.move(ws, me, lref, "hand", n=2), "action:pick_up")
check("F2 (lying, hand) asked for two: asked 2, delivered 1, part, short", not isinstance(t, Exception) and (t.asked, t.delivered, t.status, t.why) == (2, 1, "part", "short"), t)
href = next(r for r in holding.reach(ws, me, ("hand",)) if r.id == lamp.ref)
t, rows = in_op(lambda: holding.move(ws, me, href, "lying", n=2))
check("F2 (hand, lying) asked for two: asked 2, delivered 1, part, short", not isinstance(t, Exception) and (t.asked, t.delivered, t.status, t.why) == (2, 1, "part", "short"), t)
href = next(r for r in holding.reach(ws, me, ("lying",)) if r.id == lamp.ref)
t, rows = in_op(lambda: holding.move(ws, me, href, "hand", n=1), "action:pick_up")
check("F2 ...and asked for one it is all, with no why", not isinstance(t, Exception) and (t.asked, t.delivered, t.status, t.why) == (1, 1, "all", ""), t)
t, rows = in_op(lambda: holding.move(ws, me, next(r for r in holding.reach(ws, me, ("hand",)) if r.id == lamp.ref), "lying", n=0))
check("F2 a count below one raises for a thing in hand too", isinstance(t, ValueError), t)
t, rows = in_op(lambda: holding.move(ws, me, next(r for r in holding.reach(ws, me, ("hand",)) if r.id == lamp.ref), "lying"))
heavy = store.load_entity(lamp.ref)
heavy.data.setdefault("tags", []).append("heavy")
with ws.operation("test", "tag"):
    store.save_entity(heavy)
t, rows = in_op(lambda: holding.move(ws, me, next(r for r in holding.reach(ws, me, ("lying",)) if r.id == lamp.ref), "hand", n=2), "action:pick_up")
check("F2 a refusal says what was asked for too: two asked for, too heavy: asked 2, delivered 0, none, heavy",
      not isinstance(t, Exception) and (t.asked, t.delivered, t.status, t.why) == (2, 0, "none", "heavy"), t)
reset(*[inv.make_good("venison", 1).model_copy(update={"origin": f"o{i}"}) for i in range(ws.pack_slots())])
with ws.operation("test", "make"):
    wine = objects.make(store, here, "a jar of wine", "", minute=ws.minutes)
t, rows = in_op(lambda: holding.move(ws, me, next(r for r in holding.reach(ws, me, ("lying",)) if r.id == wine.ref), "pack", n=2,
                                      room=ws.pack_slots()), "action:pick_up")
check("F2 ...two asked for, a full pack: asked 2, delivered 0, none, no_room",
      not isinstance(t, Exception) and (t.asked, t.delivered, t.status, t.why) == (2, 0, "none", "no_room"), t)
reset(ground=[inv.make_good("torch", 4)])
gone_ref = holding.reach(ws, me, ("ground",))[0]
st_ = store.load_place(here)
st_.ground = []
store.save_place(st_)
t, rows = in_op(lambda: holding.move(ws, me, gone_ref, "pack", room=ws.pack_slots()), "action:pick_up")
check("F2 ...an entry of four gone from the ground since it was chosen: asked 4, the whole entry, delivered 0, gone",
      not isinstance(t, Exception) and (t.asked, t.delivered, t.status, t.why) == (4, 0, "none", "gone"), t)

# ---- finding 3: the stand-in when every row with facts is already shown
reset(inv.make_good("torch", 3))
stub.a_Narration = lost
play("I drop five torches.", [{"kind": "drop", "item": "torch", "count": 5}])
p = page()
check("F3 five asked, three dropped, the passage lost: the receipt stands alone, with no line that says it is done",
      [k for k, t_ in p] == ["ledger"] and p[0][1].startswith("Left here: torch x3."), p)
say("page:", p)


def only_narrates(intent, text):
    ws.narrate("The player waits by the well.")


def plain_row(intent, text):
    ledger.add("left", {"what": "a marker stone"}, of=ws.acting, say="A marker stone lies here now.")
    ws.narrate("The player waits by the well.")


play("I wait.", [{"kind": "wait"}], on_wait=only_narrates)
p = page()
check("F3 a step with no row at all, the passage lost: still one plain line that the deed stands", [k for k, t_ in p] == ["narrate"], p)
play("I wait.", [{"kind": "wait"}], on_wait=plain_row)
p = page()
check("F3 a row with facts and no line, the passage lost: still its own stand-in line", any(k == "narrate" and "marker stone" in t_ for k, t_ in p), p)
stub.a_Narration = real_narration

# ---- finding 5: what is handed on comes from the step just before, and from no earlier one
def pick_after(intent, text):
    b = holding.bind(ws, ws.acting, "pick_up", intent.item, text, among=("ground", "lying"))
    seen["bound"] = (b.how, b.ref.name if b.ref else None)
    ws.refuse("(probe)")


reset(inv.make_good("torch", 3))
with ws.operation("test", "make"):
    objects.make(store, here, "a brass lamp", "", minute=ws.minutes)
play("I drop the torch, look at the lamp, then pick it up.",
     [{"kind": "drop", "item": "torch", "count": 1}, {"kind": "look"}, {"kind": "pick_up", "item": "it"}], on_pick_up=pick_after)
check("F5 drop the torch, look at the lamp, pick it up: 'it' is not bound to the torch", seen.get("bound") == ("nothing", None), seen.get("bound"))
reset(inv.make_good("torch", 3))
play("I drop the torch, then pick it up.", [{"kind": "drop", "item": "torch", "count": 1}, {"kind": "pick_up", "item": "it"}], on_pick_up=pick_after)
check("F5 drop the torch, then pick it up: 'it' is still handed on from the step just before", seen.get("bound") == ("handed on", "torch"), seen.get("bound"))

# ---- finding 7: a move is made in the acting character's own operation
other = simlib.stood_beside(ws, "another")
other.character.inventory[:] = []
store.save_player(other, who="another")


def moves_for_another(intent, text):
    st = store.load_place(here)
    lying_ = inv.make_good("torch", 2)
    inv.leave_on_ground(st, lying_, ws.minutes)
    store.save_place(st)
    rr = next(r for r in holding.reach(ws, "another", ("ground",)) if r.id == lying_.uid)
    seen["actor"] = operation.current().actor
    try:
        holding.move(ws, "another", rr, "pack", room=20)
        seen["raised"] = False
    except ValueError:
        seen["raised"] = True
    console.note("(probe)")


play("I wait.", [{"kind": "wait"}], on_wait=moves_for_another)
check("F7 a move for another character inside the acting character's operation raises", seen.get("raised") is True and seen.get("actor") == me, seen)
st = store.load_place(here)
st.ground = []
lying2 = inv.make_good("torch", 2)
inv.leave_on_ground(st, lying2, ws.minutes)
store.save_place(st)
with ws.operation("action:pick_up", "rehearsal") as op:
    ledger.begin()
    act = op.actor
    try:
        holding.move(ws, "another", next(r for r in holding.reach(ws, "another", ("ground",)) if r.id == lying2.uid), "pack", room=20)
        ok7 = True
    except Exception as e:
        ok7 = repr(e)
check("F7 ...and inside an operation no character opened (a test's own), it still moves and saves that character's row (A34)",
      ok7 is True and act == "" and [(i.good, i.quantity) for i in store.load_player("another").character.inventory] == [("torch", 2)], (ok7, act))
del ws.player_of

# ---- finding 8: the startup check and the reach
def rows_with(pair, line):
    out = [dict(r) for r in holding._ROWS]
    for r in out:
        if (r["from"], r["to"]) == pair:
            r["line"] = line
    return out


check("F8 the file as it is has no fault", holding.problems() == [], holding.problems())
check("F8 a line on the pair that never shows one is a fault", holding.problems(rows_with(("lying", "pack"), "Now in the pack.")) != [])
check("F8 an unmatched brace is a fault at startup", holding.problems(rows_with(("pack", "ground"), "Left here: {what")) != [])
check("F8 a fact with a format or a conversion is a fault", holding.problems(rows_with(("pack", "ground"), "Left here: {what!r} {days:>3}")) != [])
check("F8 a bare {} is a fault", holding.problems(rows_with(("pack", "ground"), "Left here: {}")) != [])
check("F8 doubled braces are let through, and print as one", holding.problems(rows_with(("pack", "ground"), "Left here: {what} {{so}}")) == []
      and holding.line_of({"line": "Left here: {what} {{so}}"}, what="torch", days=3) == "Left here: torch {so}")
bag = [inv.make_good("torch", 3)]
try:
    holding.take_lots(bag, bag[0].uid, 1, "sideways")
    r8 = False
except ValueError:
    r8 = True
check("F8 an unknown reach raises even when the pack holds one lot", r8 and bag[0].quantity == 3, bag[0].quantity)
reset(inv.make_good("torch", 3))
pref = holding.reach(ws, me, ("pack",))[0]
t, rows = in_op(lambda: holding.move(ws, me, pref, "ground", n=1, reach_to="sideways"))
check("F8 ...and move refuses it before anything changes", isinstance(t, ValueError) and C().inventory[0].quantity == 3, t)

print("\nFAILED:" if bad else "\nall ok", bad, file=sys.__stdout__)
```

## Script 10, `r10_gift_and_order.py`

```
"""Rehearsal 10: two things the follow-up review asked to be shown, not argued.
(a) Today's gift when the recipient's reply cannot be written (finding 4). Runs on either copy; it touches no new code. The scene
    is set up as tools/sim/line_stood_644_test.py sets its own up (a hall, its clerk and one other person), and a reply is failed
    the same way, at the model's door.
(b) The two ways to order the page of a line that mixes a moved kind and an unmoved one (finding 3). Scratch build only.
argv[1]: "today" or "after"."""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
from engine import inventory as inv, mentor
from ui import console

AFTER = sys.argv[1] == "after"
shown = simlib.quiet_console()
real = simlib.below()
FAIL = {"titles": set()}


def chat(**k):
    if k["format"].get("title") in FAIL["titles"]:
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


held = simlib.stand_in(chat=chat, embed=None)
g = simlib.campaign("rehearsal_gift_" + sys.argv[1], cls="warrior", seed=3, minutes=120, location="guild_house")
ws, store = g.scene, g.store
ws.enter("guild_house")
stub.plan = [{"kind": "look"}]
ws.turn("I look around.")
stub.plan = None
me, here = ws.acting, ws.player.location


def say(*a):
    print(*a, file=sys.__stdout__)


def page():
    return [(k, "(passage)" if k == "narrate" and len(t) > 90 else t) for k, t in shown]


# ---- (a) a gift, and a gift whose reply fails
clerk = ws.clerk_here()
npc = sorted((n for n in ws.present if n.id != getattr(clerk, "id", "")), key=lambda n: n.id)[0]
stub.gift_addressee = npc.role.replace("_", " ")
good = mentor.M["hunt"]["potion"]
thing = inv.GOODS[good].name


def gift(fail):
    ws.player.character.inventory[:] = [inv.make_good(good, 1)]
    store.save_player(ws.player)
    held0 = sorted((i.good, i.quantity) for i in store.load_npc(npc.id).possessions)
    stub.plan = [{"kind": "give", "target": npc.id, "item": thing, "summary": "a gift"}]
    FAIL["titles"] = {"NPCReply"} if fail else set()
    del shown[:]
    try:
        out = ws.turn(f"I give the {stub.gift_addressee} my {thing}.")
    finally:
        FAIL["titles"], stub.plan = set(), None
    pack = [(i.good, i.quantity) for i in store.load_player().character.inventory]
    held1 = sorted((i.good, i.quantity) for i in store.load_npc(npc.id).possessions)
    return out, pack, held0 == held1, page()


out, pack, same, p = gift(True)
say("G2 a gift, the reply NOT written: the turn stood ->", out, "| the giver's pack", pack, "| the resident's goods unchanged:", same)
say("   page:", p[:5])
out, pack, same, p = gift(False)
say("G1 the same gift, the reply written: the turn stood ->", out, "| the giver's pack", pack, "| the resident's goods unchanged:", same)
say("   page:", p[:5])

# ---- (a2) five asked for, three held, and the passage lost: what the page reads
real_narration = stub.a_Narration


def lost(u, k):
    raise RuntimeError("the passage could not be written")


ws.player.character.inventory[:] = [inv.make_good("torch", 3)]
store.save_player(ws.player)
stub.plan, stub.a_Narration = [{"kind": "drop", "item": "torch", "count": 5}], lost
del shown[:]
try:
    ws.turn("I drop five torches.")
finally:
    stub.plan, stub.a_Narration = None, real_narration
say("P1 five torches asked for, three held, the passage lost. Page:", [t for k, t in shown])
st0 = store.load_place(here)
st0.ground = []
store.save_place(st0)

if not AFTER:
    sys.exit(0)

# ---- (b) a line of two steps: an unmoved kind that prints a line after its passage is asked for, then a drop
real_look = ws.on_look


def look_with_a_late_line(intent, text):
    console.note("A1 (the first step's line, said before its passage is asked for)")
    ws.narrate("The player looks the hall over.")
    console.ledger("A2 (the first step's own result line, said after)")


def two_steps(in_step_order, look):
    ws.player.character.inventory[:] = [inv.make_good("torch", 3)]
    store.save_player(ws.player)
    st = store.load_place(here)
    st.ground = []
    store.save_place(st)
    ws.in_step_order = in_step_order
    if look:
        ws.on_look = look
    stub.plan = [{"kind": "look"}, {"kind": "drop", "item": "torch", "count": 1}]
    del shown[:]
    try:
        ws.turn("I look the hall over and drop a torch.")
    finally:
        ws.on_look, stub.plan, ws.in_step_order = real_look, None, False
    return [t if k != "narrate" else "(passage)" for k, t in page()]


say("O1 as doc 72b has it, the first step prints a result line late:", two_steps(False, look_with_a_late_line))
say("O2 in step order,     the first step prints a result line late:", two_steps(True, look_with_a_late_line))
say("O3 as doc 72b has it, the first step prints nothing late:      ", two_steps(False, None))
say("O4 in step order,     the first step prints nothing late:      ", two_steps(True, None))
```

## Script 11, `r11_writers.py`

```
"""Rehearsal 11: the writers of a pack that the fence's wording does not see (finding 6). Reads files only. argv[1]: the tree.
It looks for three forms the first scan did not: a write through the scene's alias `.pack`; a write through a bare name that is
a pack or a bag; and a count changed on an item (`x.quantity = ...`, `+=`, `-=`), outside the stores' own files and the mover."""
import ast
import collections
import sys
from pathlib import Path

root = Path(sys.argv[1])
SKIP = ("engine/inventory.py", "engine/objects.py", "engine/equipment.py", "engine/holding.py")
DIRS = ("engine", "scenes", "npc", "services", "character")
METHODS = {"append", "remove", "pop", "insert", "extend", "clear"}
BARE = {"pack", "bag", "inventory", "stash", "possessions"}
found = collections.defaultdict(list)


def fn_of(tree):
    spans = [(n.lineno, n.end_lineno, n.name) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]

    def f(line):
        best = [s for s in spans if s[0] <= line <= s[1]]
        return max(best, key=lambda s: s[0])[2] if best else "<module>"
    return f


for d in DIRS:
    for p in sorted((root / d).rglob("*.py")):
        rel = p.relative_to(root).as_posix()
        if rel in SKIP:
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        fn = fn_of(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in METHODS:
                v = node.func.value
                if isinstance(v, ast.Attribute) and v.attr == "pack":
                    found["through the alias .pack"].append(f"{rel} {fn(node.lineno)}: .pack.{node.func.attr}")
                if isinstance(v, ast.Name) and v.id in BARE:
                    found["through a bare name"].append(f"{rel} {fn(node.lineno)}: {v.id}.{node.func.attr}")
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AugAssign) else []
            for t in targets:
                if isinstance(t, ast.Attribute) and t.attr == "quantity":
                    found["a count changed on an item"].append(f"{rel} {fn(node.lineno)}: .quantity")
                if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Attribute) and t.value.attr == "pack":
                    found["through the alias .pack"].append(f"{rel} {fn(node.lineno)}: .pack[..] =")
total = 0
for kind in ("through the alias .pack", "through a bare name", "a count changed on an item"):
    rows = sorted(set(found[kind]))
    total += len(found[kind])
    print(f"{kind}: {len(found[kind])} writes in {len({r.split()[0] for r in rows})} files")
    for r in rows:
        print("   ", r)
print("writes the fence's wording does not see, of these three forms:", total)
```
