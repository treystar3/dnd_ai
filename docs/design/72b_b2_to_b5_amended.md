# 72b. Builds B2 to B5, amended: what passes between them

**Evidence now, not the governing text (2026-12-03).** Doc 72, sections 4.3 to 4.6, hold builds B2 to B5 with every
amendment applied, and govern. This document, its `CHECKS.md` and its `RUN.md` are kept as the record of how they
were specified, checked and run.


**What this is.** The one amendment the builder review of 2026-12-03 asked for
(`docs/reviews/2026-12-03_engine_plan_72_72a_builder_review.md`, in the main checkout). It replaces sections 3.3 to
3.7 of doc 72: builds B2, B3, B4 and B5. Where it differs from doc 72, this stands. Build B1 is doc 72a with its
amendments.

**Status.** A proposal, written on 2026-12-03 at the owner's word ("Yes write the amendment then update the document
to be able to be built by blind readers b2-b5"). Nothing in it is approved or built. It changes no code.
`72b_b2_to_b5_amended/CHECKS.md` records what has checked it.

**How its facts were made.** The worked cases and both traces come from one read-only script, whose output is
`72b_b2_to_b5_amended/FACTS.md` with the script's text at its end. What the existing code does comes from two
surveys kept in the same folder, `S_OUT.md` (the turn's held output) and `S_MOVE.md` (lots, ids and saving), which
quote the code they describe.

---

## 0. Read this first

### 0.1 On one page

The review found that doc 72 let three things drift apart in one turn: the thing chosen, the change made, and the
result told. It was right, and I ran its main finding `[measured: FACTS 1]`. This document holds them together with
four rules, and rewrites the four builds to keep them.

1. **One identity from choice to record.** A thing is chosen as a `Ref` that says whose it is, which store, which
   place and which id. The mover takes from that lot first. It returns a `Transfer` that names the lots really
   debited and the lots really credited. A row keeps the id the thing has where it ended.
2. **A result and its line are one thing.** One call writes the row and shows its line, and marks the row as shown.
   Nothing else tells the player that row again: not the stand-in for a lost passage, not the recovery after a crash.
   The narrator is still given it.
3. **A choice is handed on in the open.** A handler binds for its own action and character when it starts. When one
   handler hands a choice to another it passes it as an argument. The mover looks the thing up again before it acts,
   and "it has gone" is a different answer from "nothing was meant".
4. **The character named is the one read, sized and saved.** The mover reads the character it is given and saves
   through the save's own way from an id to a row. It is handed the pack's size by its caller, who is the one able
   to work it out today.

### 0.2 What each build is now

| Build | Was, in doc 72 | Is, here | A player sees |
|---|---|---|---|
| B2 | `result` and `show_first`, which moved a line by reaching into two lists of the turn's output; `put_in_pack` gave every gain its facts | `result` asks the code that owns those lists to place the line (a few lines in `scenes/world.py`); a shown row is skipped by five readers; `to_pack` is left alone | Nothing |
| B3 | A mover that called today's helper and returned rows, an item and a reason | A mover that debits the chosen lot, returns a `Transfer`, is handed the pack's size, and saves to the named character's own row. Five pairs of stores; the item box waits for its own build | Nothing |
| B4 | A binding kept on the intent and reused | Binding at entry, handed on as an argument, with what the line's earlier steps moved | Nothing |
| B5 | `drop` moved, with a cache hit standing in for `discard` | `drop` and `discard` moved, with the differences named again | Yes, section 6 |

### 0.3 How to read the pseudocode, and how claims are marked

- It is not any one language. Indented lines belong to the line above them. `# today:` names an existing function; a
  builder calls it and does not write a second one. `NEW` marks what does not exist yet.
- `ws` is the scene object every handler has. `actor_id` is the acting character's id, `ws.acting` today.
- `[measured: FACTS n]` made by the script, section n of `FACTS.md`. `[read: S_OUT n]`, `[read: S_MOVE n]` quoted
  in that survey's section n. `[checked]` read by me in the trial branch on 2026-12-03. `[read: review]` the builder
  review. `[read: FC_A]`, `[read: FC_B]`, `[read: FC_C]` found by the fact check of that name, and `[read: R_B2B4]`,
  `[read: R_B3B5]`, `[read: R_B2B3]` by the build reader of that name; each report is beside this file. `[owner]` the
  owner's words.
  `[mine]` my judgment.

---

## 1. What today's helpers do `[measured: FACTS 1]`

Three facts a builder needs before anything else.

**`inventory.take_item`, on its default path, does not take from the stack that was chosen.** It walks the pack in
order and takes from the first stack the pack would stack the chosen one with. It returns a record that carries the
chosen stack's id. That is the path `inventory.take` uses, and so `on_drop`, `on_store` and `on_retrieve`. Four
callers pass `exact=True` instead: two trial paths always, and using an item and reading a tome when an earlier step
hands them lots `[read: FC_A, FC_C]`.

| The pack | Asked | The pack after | It returned |
|---|---|---|---|
| A: torch x3, B: torch x3 | 1 of B | A x2, B x3 | "B x1" |
| A: venison x3 from a wolf, B: venison x3 from a boar | 1 of B | A x2, B x3 | "B x1, from a boar" |
| The same | 5 of B | B x1 | "B x5, from a boar", though three of the five were the wolf's |
| A: torch x3 | 1 of A, twice | A x1 | two records, both with the id A, which the stack still has |

With `exact=True` the same helper takes from the chosen lot only, and gives a part of a lot a new id. Asked for more
than the lot holds, it takes nothing.

**`inventory.add` gives the thing a different id from the one it came with.** It tops up a stack that is there, under
that stack's id, and puts the rest in new stacks under new ids. The id the thing had before is in the pack nowhere
afterwards. Its `credited` map says which stacks got how many; today only a purchase asks for it `[read: S_MOVE 1]`.
It also tops up a stack that came from somewhere else, so a boar's venison added to a wolf's becomes a wolf's.

**`inventory.move_lots` is the project's exact helper.** It takes from the chosen lot first, reaches only to lots one
can stand for the other, keeps each lot's own record, changes nothing unless all of it can move, and returns the lots
as they are at the destination. A gift to a resident uses it today.

---

## 2. The records

One declaration of each, for all four builds and for B1.

```
Ref                                   # one thing a character holds or can reach. Doc 72a's, with A19 and A21 in.
    owner    whose store it is: the character's id for hand, pack, worn and key; "" for the ground and for a
             loose thing lying at a place
    store    "hand" | "pack" | "worn" | "key" | "ground" | "lying"
    place    for "ground" and "lying", the id of the place it lies at; else ""
    id       the thing's own id in that store: Item.uid, KeyItem.id, or Entity.ref
    name     its own name, without title or count
    extra    other words it answers to (an item's title, good, material and base name), or ""
    n        how many: an item's quantity; 1 for anything else
    thing    the record as loaded when reach ran. For reading only.
    slot     for a worn thing, the slot it is worn in; else ""
A frozen dataclass. `thing` is left out of comparing and hashing: two Refs are equal when owner, store, place and
id are equal.

Found                                 # what resolve returns (doc 72a)
    ref      the Ref meant, or none
    also     a tuple: the other Refs that ranked exactly the same and are not another lot of the same thing

Debit                                 # units that left a store
    owner    whose store, or "" for the ground and for loose things
    store    as in Ref, and "possessions" for what a resident holds
    place    the place id for "ground" and "lying"; else ""
    id       the id the lot had there
    n        how many
Credit                                # units that arrived in a store. The same five fields; `id` is the id the lot
                                      # has there now.
Transfer                              # what a move did. A frozen dataclass.
    asked      how many units were asked for
    delivered  how many reached the store that was asked for
    debits     a tuple of Debit, the chosen lot first
    credits    a tuple of Credit. Every unit debited is credited somewhere.
    things     the records now at the store asked for, one for each credit there
    why        "" | "gone" | "heavy" | "full" | "no_room" | "short"
    rows       the rows it wrote
    status     worked out, not kept: "none" if delivered == 0;  "all" if delivered == asked;  else "part"
```

**Doc 72a's `reach` fills the new fields.** A `Ref` is built as `Ref(owner, store, place, id, name, extra, n, thing,
slot)`, and `item_ref` becomes `item_ref(owner, store, place, it, slot)`. For hand, pack, worn and key: `owner =
actor_id` and `place = ""`. For the stores "ground" and "lying": `owner = ""` and `place = player.location`. A
thing on the ground is nobody's, so two characters who stand at one place name the same `Ref`. `same_lot` compares
owner and place as well as store. Nothing else in doc 72a changes.

**What a caller does with `Found`.** `ref` none: nothing held was named, and the action refuses in its own words.
`also` empty: one thing was meant. `also` not empty: different things fit equally, and what to do is the action's
own rule. An action that today asks `inventory.find(unambiguous=True)` and gets nothing on a tie refuses when `also`
is not empty. An action that today takes the first keeps doing so. Two stacks one can stand for the other, and two
pieces of gear alike in all but their id, are never in `also` (doc 72a). That is one difference for those callers:
today `inventory.find(unambiguous=True)` gives nothing for two such pieces of gear `[read: FC_A]`, so a gift of one
of two identical swords is kept; `resolve` returns the first. It is ruled when those kinds move.

---

## 3. Build B2: a result is declared

**New:** `engine/results.py`. **Edited:** `engine/operation.py` (two fields), `scenes/world.py` (the closure in
`hold`, two small helpers, three filters), `scenes/trade_narration.py` (one filter), `engine/outcome_prose.py` (the
same filter at two places). Nothing calls `result` until B3.

### 3.1 How the turn's output is held today `[read: S_OUT 1, 2]`

While an operation is open, each thing the game says goes through a closure, `held`, set up by `hold` in
`scenes/world.py`. It adds each call to `op.held`, the calls to make again when the operation commits, and it is
the one place that adds to `op.lines`, the same as plain text. Three kinds of entry in `op.held` have no line: a
marker, a `waited` entry, and the fight pane's two calls. Markers and `waited` entries are put into `op.held` by
three other functions (`owe_place`, `mark_passage`, `show_waiting`), and `flush` cuts the held list at the line's
marker and adds its tail back. A marker is where a passage will be told. When the operation commits, `release`
shows what stands before the first marker at once; what follows a marker waits behind that passage. While a line
of several steps is being collected and an earlier step's passage is still to tell, a later step begins with a
marker, so everything it says follows the line's one passage.

Rows are saved with the operation when it commits, as the same dicts the ledger holds, so a key put on a row before
the commit is saved with it `[read: S_OUT 3]`.

### 3.2 The pseudocode

```
# engine/operation.py: the Operation class gains two fields. Neither is saved.
    first_next: bool = False          # the next `ledger` line held goes ahead of the passage. Set only by result().
    moved: list = field(default_factory=list)      # the Transfers made in this operation, in order (section 4)

# engine/results.py  (NEW)
result(kind, facts, *, of, line="", note="", cause="", **fields) -> row      # give `line` or `note`, not both
    # `fields` are the row's other keys. One named kind or facts is an error, as it is for ledger.add.
    row = ledger.add(kind, facts, of=of, **fields)        # today: engine/ledger.py. It returns the row it keeps.
    if cause: row["cause"] = cause                        # why, when one kind of row has several: "set_down", "no_room"
    if line:
        op = operation.current()                          # today
        if op is not none: op.first_next = True
        try:
            console.ledger(line)                          # today: the game's small mechanical line
        finally:
            if op is not none: op.first_next = False      # whether or not anything held it
        row["shown"] = line
    else if note:
        console.note(note)                                # today: a bracketed note. It stays where it is said.
        row["shown"] = note
    return row

# scenes/world.py: the closure inside hold(). Today it appends to op.held, books the gate's tally, returns early
# for the fight pane, and appends the line's text to op.lines. After:
held(*a, _name=name, **k):
    first = _name == "ledger" and op.first_next
    if first: op.first_next = False
    m = first_marker(op) if first else none
    if m is none:  op.held.append((_name, a, k))
    else:          op.held.insert(m, (_name, a, k))
    <the tally and the fight pane's early return, unchanged>
    text = <the line's text, as today>
    if m is none:  op.lines.append(text)
    else:          op.lines.insert(lines_before(op, m), text)

first_marker(op) -> index of the first entry of op.held named "marker", of either kind, or none        # NEW
                    # line_mark, today, finds only the line's own marker; release stops at the first of any. So
                    # the line also goes ahead of a fight round's or an aftermath's marker in the same operation.
lines_before(op, m) -> how many entries of op.held[:m] have a line: all but those named "marker" or     # NEW
                       "waited", and the two of PANE
```

**The five readers that skip a shown row.** Each picks rows to turn into a plain line for the player. Each gains the
condition `and not row.get("shown")`, once, but for the last, which takes rows at two places:

| Reader | What it does today `[read: S_OUT 5]` |
|---|---|
| `stood_standin`, `scenes/world.py` | When a passage cannot be written: one line for each row of the turn with facts that is not told; with none, one line such as "You manage it." |
| `line_standin`, `scenes/world.py` | The same for a line's passage. It returns nothing when a step failed and no such row is left, so that the line which says a line was done in part speaks alone |
| The recovery at load, `recover_unshown`, `scenes/world.py` | Makes the saved calls again, then adds one line for each saved row with facts when the passage was never written |
| `receipt_with_rows`, `scenes/trade_narration.py` | When a purchase's written draft failed: one line for each row with facts that is not the purchase's own |
| `read`, `engine/outcome_prose.py` | Collects untold rows at two places (rows that only a passage shows, and the rows of the turn's transfers), which are said plainly when a draft contradicted the engine. The condition goes on both `[read: FC_B]` |

`told` is not touched. It is the narrator's mark: `ledger.told()` sets it as it hands a row's `say` to the narrator,
and a shown row is still handed over `[read: S_OUT 4]`. The condition goes in each reader's filter, so a shown row is
passed over there and is not marked told by it. If a later passage of the same turn is written, the narrator is
handed the row then, as it would have been `[read: R_B2B4]`.

### 3.3 Why this way

- **The line is placed by the code that owns the lists.** Doc 72 had a function outside `scenes/world.py` take
  entries out of both lists and put them back by copying that file's rules. Here the closure through which every
  line reaches the lists also knows the one new thing: a line that goes first. A new kind of output, or a change to
  markers, is made
  in one file.
- **No new kind of output.** A new one would have to be added in at least seven places: the console, the held names,
  the turn log, the recorder, the reader's page, the window's bridge and script, and a test that classes every
  output `[read: S_OUT 2]`. The line is an ordinary `ledger` line, shown as today.
- **`shown` is on the row, and set before the commit.** That is what is saved, and what the recovery at load reads
  `[read: S_OUT 1, 3]`. A row and its mark are taken back together if the operation rolls back.
- **`to_pack` is not touched.** Doc 72 gave every gain its facts at once, and a survey showed that changed what a
  player reads in three places and broke the code that renames finds (doc 72a's R1 survey). Here a row gets its facts
  and its line together, when its kind is moved. The 28 callers of `to_pack` write what they write today.

**One caution `[read: S_OUT 1]`.** `op.lines` and `op.held` are already in different orders after the function that
tells a line's passage (`flush`) has run in the same operation, and `lines_before` cannot mend that. `op.lines` is
saved, and read again only for a saved entry that has no `calls` key.

**A second caution `[read: R_B2B4]`.** If the game closes after an operation's lines were shown and before the line's
passage was told, the recovery at load makes every saved call of that operation again, so whatever stood before its
marker is shown a second time. That happens today to anything said before a marker. A line placed first joins it.

**And one thing a player will see while kinds are moved one at a time `[read: R_B2B4]`.** In a line of several
steps, a moved kind's line goes ahead of the passage, and an unmoved kind's line still waits behind it. So the
page can show a later step's line before an earlier step's. It ends when every kind that prints such a line is
moved. It is the owner's to accept or not (section 10).

### 3.4 Tests, each named by the fault it catches

Tests that pin this machinery today, to copy from `[read: S_OUT 7]`: `executor_463_test` (an operation holds a line
until its commit), `page_order_722_test` (the place of a line's one passage, the stand-in, the recovery),
`part_line_715_test` (`line_standin`), `gargoyle_467_test` (the recovery shows once).

| Test | The fault it catches |
|---|---|
| In a later step of a line of several steps, `result` with a line: the line is shown before the line's passage | The engine's line told after the prose `[owner, 2026-12-02]` |
| The same: the entry stands before the first marker in `op.held`, and its text at the matching place in `op.lines` | The second list left in the old order |
| The same, with a `waited` entry held before the marker | The count into `op.lines` off by one |
| In a line being collected, a step that narrates first and then calls `result`: the line still comes first | Order depending on which the handler called first |
| `result` with no operation open prints the line at once; with no line and no note it prints nothing | A crash, or a blank line, where nothing holds output |
| After `result` with a line, a `note` held next is appended as today, and `op.first_next` is false | The mark left set, so that an unrelated line jumps the passage |
| The row has `shown`, and the operation's saved record has it too | A mark that is lost at the commit |
| The passage cannot be written: the stand-in gives no line for a shown row, and "You manage it." or its like when every row is shown | The result said twice (the review's finding) |
| A step failed and the only row with facts is shown: `line_standin` returns nothing | The part-done line doubled |
| The game closes after the commit and before anything is shown (the harness's `crash_after_commit`): at load the held line is shown once and no line is made from the shown row | The result said twice at recovery (the review's finding) |
| A row written by `ledger.add` with facts and no line still gets its stand-in line | Rows that were never shown going silent |
| `ledger.told()` still returns the `say` of a shown row | The narrator losing a fact because the player was shown it |
| `result(..., cause="no_room")` puts `cause` on the row | A cause that is dropped |

---

## 4. Build B3: one mover

**New:** the mover and its helpers in `engine/holding.py`; `data/rules/moves.yaml`; a rule in `tools/purity.py`.
**Edited:** `engine/inventory.py` gains one function; `engine/data_check.py` calls the new file's check. Nothing
calls `move` until B5.

### 4.1 The five pairs

```
# data/rules/moves.yaml  (NEW). Each row is {from, to, line}: a pair of stores a thing may move between, and the
# engine's line for it ("" for none). A line may name {what}; the pack drop's may also name {days}.
    hand   -> lying:  "Left lying here: {what}."                                         # new
    pack   -> ground: "Left here: {what}. Items left behind vanish after {days} days."   # today's, word for word
    lying  -> hand:   "Now in hand: {what}."                                             # new
    lying  -> pack:   ""                                                                 # none, as today
    ground -> pack:   "Now in the pack: {what}."                                         # new
```

**The words live with the pairs, as plain strings,** the way today's line lives in its handler. They are not put in
`data/rules/told.yaml`: that file is for lines with several wordings, and `told_661_test` fails any kind there with
fewer than three lines `[read: R_B2B3]`. The three new lines are for the owner to read before they are played (doc 72,
appendix A, which gives them key names that are not used). Both directions of the item box are left out: they land
with the build that gives the question "is a box here" a character to ask it for (doc 72a, 3.1). The new file
changes the key the recordings and the fight fixtures are stamped with, so they are re-stamped last in this build
(doc 72, ground rule 5). The file is not one of those `data/rules/wording.yaml` lists as wording, so rewording one of
its lines later moves that key as a rule change does `[read: FC_E]`.

**The file is checked at startup,** as the other rule files are. `PAIRS` (NEW) is one constant in
`engine/holding.py`: the five pairs `move` has a branch for, each with the facts its line may name ({what} for all;
{days} for the pack drop). `holding.problems(rows=none)` (NEW), called from `engine/data_check.py` beside
`told.problems()`, reads the file's rows, or the rows a test hands it, and gives a fault for a row whose pair is not
in `PAIRS`, for a line that names a fact its pair does not pass, and for a dash in a line `[read: FC_E]`.

### 4.2 The pseudocode

```
# engine/inventory.py  (one NEW function, beside pick_up)
take_from_ground(state, uid, n, now) -> how many units left the ground
    ground_items(state, now)                              # today: drops what has lain too long, as pick_up does
    entry = the entry of state.ground whose item has this uid;  if none: return 0
    have = that item's quantity
    if n >= have: remove the entry;  return have
    set that item's quantity to have - n                  # the rest lies where it lay, under its id and its minute
    return n

# engine/holding.py  (NEW, beside doc 72a's functions)
MOVES = the rows of data/rules/moves.yaml, keyed by (from, to)
line_of(rule, **facts) = rule.line.format(**facts) if rule.line else ""

take_lots(bag, uid, n, reach_to) -> list of (piece, source id, how many)
    first = the lot of bag with this uid;  if none: return []
    others = [ lot for lot in bag, in order, if lot is not first and like(first, lot, reach_to) ]
    got = [];  left = n
    for lot in [first] + others:
        if left <= 0: break
        k = min(lot.quantity, left);  source = lot.uid
        piece = inventory.take_item(bag, lot, k, exact=True)      # today. The whole lot keeps its id; a part gets a new one.
        if piece is none: raise ValueError    # the exact take refused a lot that is there: a fault in the pack (4.3)
        got.append((piece, source, k));  left -= k
    return got
like(first, lot, reach_to) = false                                     if reach_to == "none"
                             inventory.interchangeable_lots(first, lot) if reach_to == "same"
                             inventory.same_stack(first, lot)           if reach_to == "like"

merged(pieces) -> pieces                      # pieces one can stand for another (interchangeable_lots) become one
                                              # piece under the first one's id, with their quantities summed

in_save(ws, actor_id) -> bool
    with ws.store.character_rows(actor_id) as mine: return mine        # today: storage/campaign.py. The save's own way
                                                                       # from a character's id to its row, the first
                                                                       # character's included.
save(ws, actor_id)
    with ws.store.character_rows(actor_id) as mine:
        if not mine: raise ValueError
        ws.store.save_player(ws.player_of(actor_id))      # inside the block it writes that character's row

move(ws, actor_id, ref, to, n=1, reach_to="like", room=none) -> Transfer
    if ref.owner not in ("", actor_id): raise ValueError  # a thing in someone else's store
    rule = MOVES.get((ref.store, to));  if rule is none: raise ValueError
    if (ref.store, to) not in PAIRS: raise ValueError     # the five pairs coded below; the startup check forbids it
    if to == "pack" and room is none: raise ValueError    # the caller says how many slots that pack has (4.3)
    if not in_save(ws, actor_id): raise ValueError        # nothing can be saved for a character the save lacks
    held = the first r of reach(ws, actor_id, (ref.store,)) with r.id == ref.id and r.place == ref.place
    if held is none: return nothing(n, "gone")            # it left that store, or that place, after it was chosen
    player = ws.player_of(actor_id);  c = player.character;  here = player.location
    now = ws.minutes;  store = ws.store;  pair = (ref.store, to)

    if pair == ("pack", "ground"):
        got = take_lots(c.inventory, ref.id, n, reach_to)
        if not got: return nothing(n, "gone")
        debits = [ Debit(actor_id, "pack", "", source, k) for piece, source, k in got ]
        pieces = merged([ piece for piece, source, k in got ])
        state = store.load_place(here)
        for piece in pieces: inventory.leave_on_ground(state, piece, now)          # today
        store.save_place(state);  save(ws, actor_id)
        rows = []
        for piece in pieces:
            operation.transfer(actor_id, "out", inventory.label(piece))             # today (c102)
            rows.append(result("left", {"what": inventory.label(piece)}, of=actor_id, cause="set_down",
                               item=piece.uid, count=piece.quantity,
                               line=line_of(rule, what=inventory.label(piece), days=inventory.RULES["ground_days"]),
                               say=inventory.label(piece) + " lies here now, set down by the player."))
        credits = [ Credit("", "ground", here, piece.uid, piece.quantity) for piece in pieces ]
        went = sum of credits' n
        t = Transfer(n, went, debits, credits, pieces, "" if went == n else "short", rows)    # fewer went than asked

    if pair == ("ground", "pack"):                        # the whole entry is asked for, as today
        state = store.load_place(here)
        lying = the Item of inventory.ground_items(state, now) with this uid;  if none: return nothing(1, "gone")
        credited = {}
        leftover = inventory.add(c.inventory, lying, room, credited=credited)              # today
        delivered = sum of credited's values
        rows = []
        if delivered:
            inventory.take_from_ground(state, ref.id, delivered, now)
            store.save_place(state);  save(ws, actor_id)
            kept = lying with quantity delivered
            row = result("gained", {"what": inventory.label(kept)}, of=actor_id, item=the first key of credited,
                         count=delivered, lots=the keys of credited, quantities=credited,
                         line=line_of(rule, what=inventory.label(kept)),
                         say=inventory.label(kept) + " is in the player's pack now.")
            operation.transfer(actor_id, "in", inventory.label(kept), row)
            rows.append(row)
        if leftover is not none:                          # it never left the ground
            rows.append(result("left", {"what": inventory.label(leftover)}, of=actor_id, cause="no_room",
                               item=ref.id, count=leftover.quantity,
                               note="No room in your pack, so you leave " + inventory.label(leftover)
                                    + " on the ground here.",
                               say=inventory.label(leftover) + " is LEFT LYING here: there was no room in the "
                                   "player's pack. Never show it taken, pocketed or carried."))
            operation.transfer(actor_id, "left", inventory.label(leftover))
        t = Transfer(lying.quantity, delivered,
                     [ Debit("", "ground", here, ref.id, delivered) ] if delivered else [],
                     [ Credit(actor_id, "pack", "", uid, k) for uid, k in credited.items() ],
                     the items of c.inventory whose uid is a key of credited,
                     "" if leftover is none else "no_room", rows)

    if pair == ("lying", "hand"):
        why = objects.take(store, held.thing, actor_id, now)       # today: "" | "heavy" | "full"
        if why: return nothing(1, why)                             # nothing moved. No row from the mover.
        row = result("carried", {"what": ref.name}, of=actor_id, ref=ref.id, line=line_of(rule, what=ref.name),
                     say="The player carries " + ref.name + " now, in hand.")
        operation.transfer(actor_id, "in", ref.name, row)
        t = Transfer(1, 1, [ Debit("", "lying", here, ref.id, 1) ], [ Credit(actor_id, "hand", "", ref.id, 1) ],
                     [ held.thing ], "", [ row ])

    if pair == ("hand", "lying"):
        objects.drop(store, held.thing, here, now)                 # today
        operation.transfer(actor_id, "out", ref.name)
        row = result("left", {"what": ref.name}, of=actor_id, cause="set_down", ref=ref.id,
                     line=line_of(rule, what=ref.name), say=ref.name + " lies here now, set down by the player.")
        t = Transfer(1, 1, [ Debit(actor_id, "hand", "", ref.id, 1) ], [ Credit("", "lying", here, ref.id, 1) ],
                     [ held.thing ], "", [ row ])

    if pair == ("lying", "pack"):
        good = inventory.is_good(ref.name)
        if good not in inventory.GOODS: raise ValueError           # the caller chose the wrong pair
        piece = inventory.make_good(good)                          # today
        if not inventory.fits(c.inventory, piece, room):           # today: asks without putting it there
            return nothing(1, "no_room")                           # nothing is changed and the thing still lies there
        objects.change(store, held.thing, "gone", now, "taken into the pack")      # today. First, as today.
        credited = {}
        inventory.add(c.inventory, piece, room, credited=credited)
        save(ws, actor_id)
        row = result("gained", {"what": inventory.label(piece)}, of=actor_id, item=the first key of credited, count=1,
                     lots=the keys of credited, quantities=credited,
                     say=inventory.label(piece) + " is in the player's pack now.")
        operation.transfer(actor_id, "in", inventory.label(piece), row)
        t = Transfer(1, 1, [ Debit("", "lying", here, ref.id, 1) ],
                     [ Credit(actor_id, "pack", "", uid, k) for uid, k in credited.items() ],
                     the items of c.inventory whose uid is a key of credited, "", [ row ])

    op = operation.current()
    if op is not none and t.credits: op.moved.append(t)   # only a move that put something somewhere
    return t

nothing(asked, why) = Transfer(asked, 0, (), (), (), why, ())
```

### 4.3 Each choice, and what it rests on

**The chosen lot is debited, and each lot debited is named.** `take_lots` asks today's exact path, one lot at a
time, the chosen one first `[measured: FACTS 2]`. `reach_to` says how far past it a move may go. `"like"` is what
today's default does, any stack the pack would stack it with; `"same"` is what a gift does, only lots one can stand
for the other; `"none"` is this lot only.

**What the ground gets.** Pieces that can stand for one another land as one entry; pieces that cannot land apart.
So five torches taken from two stacks lie as one stack of five, and five venison taken from a wolf's lot and a
boar's lie as three of one and two of the other, each still what it was `[measured: FACTS 2]`.

**A pick-up that does not fit leaves the rest where it lay.** Today the whole entry is taken off the ground and what
does not fit is laid down again as a new entry, with a new start to its days. Here the pack is asked first, and only
what it took leaves the ground `[measured: FACTS 2]`.

**A row keeps the id at the destination.** `item` is the id the thing has where it ended: the ground entry's, or the
pack stack's from `credited`. `lots` and `quantities` are written as a purchase's `gained` row writes them today
`[read: S_MOVE 1]`.

**The mover is handed the pack's size, and saves to the named character's own row.** `ws.pack_slots()` reads the
scene's own character's perks and companion `[read: S_MOVE 5]`, and a function that takes an `actor_id` is not to read
the scene's own character (`acting_character_630_test` fails one that reads its player, place or acting id). So
`move` does not ask, and a test that reads its source holds that (4.5) `[read: FC_C]`. The handler,
which acts for the scene's own character, passes `room=self.pack_slots()`. `save_player` with no row named writes the
active row, which for any other character is the first character's `[read: S_MOVE 4]`; `save` goes through
`character_rows`, the save's own way from an id to its row, so the write lands in the right one. A character the
save does not hold is refused before anything is changed. What is left for several players is one thing: a pack's
size worked out for a character named.

**`Transfer` is kept on the operation.** `op.moved` is how a later step of the same line learns what an earlier one
really moved (section 5). It is not saved: it serves the line being played.

**When fewer go than were asked for, the `Transfer` says so.** `status` is "part" and `why` is "short". The player
reads what was dropped, as today. It reads so for gear as well: a count above one still moves one piece, as today,
because a move reaches past the chosen lot only to a stack and gear does not stack; the `Transfer` is "part" and
"short" there though more are held `[read: R_B3B5, R_B2B3]`.

**A pack that holds two lots under one id is a fault, and is not called "gone".** The exact path refuses any take
from such a pack `[read: R_B3B5]`. `take_lots` raises, so the step fails as a fault of the game and is not told to
the player as "You aren't carrying that." The exact path refuses two other things as well: a lot whose good is no
longer in the game's data, and gear whose quantity is not one `[measured: FACTS 1]`. Today's default path fails
outright on the first (a `KeyError`) and drops the second whole. Whether the gear case is a fault is the owner's
(section 10).

**What `move` does not have yet `[read: R_B3B5]`.** No recipient and no slot: `give` and `equip` add them when they
are specified, and coin has its own mover. `room` is the size of the destination, whatever it is. `save` writes the
acting character's row; a move that changes another holder saves that one too. Each pair is a branch written by
hand, and a pair in the table with no branch raises. The rows' `say` texts name "the player", as today's do.

**What the pick-up pairs change against today is listed when `pick_up` is moved.** Known now `[read: FC_A]`: the
`gained` row gains `of`, `lots` and `quantities`; the rest of a stack that does not fit stays where it lay; a loose
good that does not fit stays a loose thing. And two things `take_object` does stay in the handler (the third, its refusal of
a thing whose data holds `physical_item`, went out with f984, which the owner approved 2026-12-25): its `failed` row when the thing is too heavy or the hands are full, and
its narration of each.

**Every id the mover mints moves the turn's later ids.** A part of a stack gets a new id from the game's id stream.
Today's default path mints none for a drop. So a recording that drops part of a stack will differ in every id drawn
after it in that turn, and is re-stamped (doc 72, ground rule 5) `[mine, from how the id stream is drawn]`.

### 4.4 The fence, and the check of meaning

The fence of doc 72, 3.4, stands as written there: a rule in `tools/purity.py` that names `engine/holding.py` as the
one file allowed to call the stores' writing functions, with every other caller of today on a list that may only
shrink. It checks where a write is made. It cannot see a wrong write made in the right file, which is what the
review found `[read: review]`. So the mover also has a check of what a move means, as tests:

```
for every drop and pick-up case of FACTS 2 (its `give` rows belong to section 8), and every pair of 4.1, on a scene:
    before = every lot, with its id and count, in every store the move reads or writes
             # for the hand and for loose things: each thing there, by its ref, counted as one
    t = move(...)
    after = the same
    assert the units debited equal the units credited
    assert each Debit names a lot that was there before, and that lot holds that many fewer after (or is gone)
    assert each Credit names a lot that is there after, and it holds at least that many
    assert the first Debit, when there is one, is the chosen lot
    assert no other lot changed                           # the cases start clean: nothing on the ground near the
                                                          # end of its days, the place under its cap for loose
                                                          # things. A move tidies those, as today's functions do.
    assert t.delivered counts only credits to the store asked for
```

### 4.5 Tests, each named by the fault it catches

| Test | The fault it catches |
|---|---|
| Two stacks alike, the second chosen, one dropped: the second loses it | The first like stack debited for the chosen one (the review's finding) |
| Venison of two origins, the boar's chosen, one dropped: a boar's unit lies on the ground and the wolf's lot is whole | A unit that changes what it is in transit |
| The same, five dropped with reach "like": three and two lie apart, each of its own origin; with reach "same": three lie there and `status` is "part" | Origins merged on the ground; a move that reaches further than it was allowed |
| Five torches from two stacks: one entry of five on the ground | Like lots left as scattered entries |
| A part of a stack dropped: the ground entry has an id the pack does not hold | Two things under one id |
| The check of meaning of 4.4, over every case | A wrong debit or credit inside the allowed file |
| `(ground, pack)` with room for part: the pack is credited, the rest lies under its old id with its old minute, one `gained` and one `left` row, `status` "part", `why` "no_room" | The remainder bounced and its days restarted; a part told as the whole |
| `(ground, pack)` with no room: nothing moved, a `left` row with cause "no_room" and the note, no line "Now in the pack", `status` "none" | The overflow told as taken |
| The `gained` row's `item` is the id of a stack in the pack; a `left` row's `item` is the id of an entry on the ground | A row that names an id the destination never held (the review's finding) |
| `(lying, hand)` with full hands or a heavy thing: nothing moved, no row, `why` returned | A failed taking recorded as a taking |
| `(lying, pack)` with a full pack: the thing still lies there and the pack is unchanged | A loose thing destroyed for a good that did not fit |
| A thing gone since it was chosen, and a ground thing chosen at another place: `status` "none", `why` "gone", nothing written | A stale choice acted on |
| A pair not in `moves.yaml` raises `ValueError`; `holding.problems(rows)` gives a fault for a row whose pair is not in `PAIRS`, for a line that names a fact its pair does not pass, and for a dash | A handler inventing a move; a table that says more than the code does |
| A pack that holds two lots under one id: `move` raises, and does not answer "gone" | A fault in the save told to the player as a thing not carried |
| `move` for a character the save does not hold (one stood beside the first with `simlib.stood_beside`) raises before anything changes | A write for a character that cannot be saved |
| A pair into the pack with no `room` given raises; the source of `move` reads neither `ws.acting` nor `ws.pack_slots` | A pack sized from the wrong character |
| Five dropped when three are held: three lie there, `status` "part", `why` "short" | A part told as the whole |
| `save` writes the acting character's row and no other, for a first character whose id is not the save's first id (the case `character_rows` exists for) | A save through the wrong row |
| Each move that credited something adds one `Transfer` to `op.moved`; a move that credited nothing adds none | A later step told of a move that did not happen |
| Each row a move writes has `of`, `facts.what`, `shown` when it has a line, and `cause` on a `left` row | A row the stand-in or the narrator cannot read truly |
| The fence's two lists are empty (doc 72, section 3), in a test file of this build's own | A new writer outside the mover |

---

## 5. Build B4: binding, and handing a choice on

**Edited:** `engine/holding.py` gains `bind` and `earlier`. No `prepare_<kind>` is written for these kinds.

```
Bound
    ref         the thing meant, or none
    also        the others that ranked the same
    how         "by name" | "handed on" | "nothing"

key(x) = (x.owner, x.store, x.place, x.id)              # of a Ref, a Debit or a Credit

earlier(ws, actor_id) -> list of Transfer
    the Transfers in op.moved, for each op in ws.line_ops whose actor is actor_id, oldest first
                                              # today: ws.line_ops is the line's operations that stood, in order,
                                              # filled at each commit and emptied when a new line is typed

bind(ws, actor_id, kind, item, text, among) -> Bound                                # NEW. `item` is intent.item.
    named = strip(item)
    phrase = named or text                    # as every handler does today; a blank item falls to the line
    before = earlier(ws, actor_id)
    just = { key(c) for t in before for c in t.credits }
    refs = reach(ws, actor_id, among)
    refs = [ r for r in refs if key(r) in just ] + [ r for r in refs if key(r) not in just ]
    found = resolve(refs, phrase, whole_words = not named)
    if found.ref is not none: return Bound(found.ref, found.also, "by name")
    verbs = { stem(v) for v in actions.BY_KIND[kind].verbs }       # today: the verbs each kind of action answers to
    last = { key(c) for c in before[-1].credits } if before else {}
    handed = [ r for r in refs if key(r) in last ]       # what the newest move put where this kind can reach
    if words(phrase) - verbs is empty and handed and every r of handed is handed[0] or same_lot with it:
        return Bound(handed[0], (), "handed on")
    return Bound(none, (), "nothing")
```

A handler of a moved kind has this shape.

```
on_<kind>(self, intent, text, *, chosen=none)                 # called inside the step's operation, as today
    ref = chosen
    if ref is none:
        b = holding.bind(self, self.acting, "<kind>", intent.item, text, among=<the stores this kind acts on>)
        if b.ref is none: self.refuse(<the words this handler uses today>);  return
        ref = b.ref
    <refuse, in today's words, a thing this kind cannot act on>
    t = holding.move(self, self.acting, ref, to=..., n=..., reach_to=..., room=<self.pack_slots() when to is the pack>)
    if t.status == "none": <say why not, by t.why, in this kind's own words>;  return
    <what else this kind does, reading t: a perk's hook, a clock, a deed>
    self.narrate(...)                                          # last. The engine's line is already ahead of it.
```

### 5.1 Each choice, and what it rests on

**Binding is done when the handler starts, inside its operation.** Doc 72 bound in `prepare_step` and kept the result
on the intent. The existing code changes an intent and passes it on: `on_use` sets `intent.item` and calls
`on_give`, and `give_goods` sets `intent.target` and calls `on_talk` `[checked]`. A binding kept on the intent would
ride along and be reused for another action. Binding only reads, so a handler does it for itself. Each step of a line
runs after the steps before it have committed `[read: S_MOVE 7]`, so it binds against what they really left.

**The handler reads `intent.item` itself and passes it.** `intent_fields_646_test` reads each handler's source for the
fields of the intent it uses, and fails a handler that is told a field it never reads `[read: FC_B]`.

**A choice is handed on as an argument.** When `discard` finds no key item named it hands the thing to `drop`
(section 6). It passes the `Ref` as `chosen`. The handlers are called by name with two arguments
(`scenes/world.py`), so a keyword with a default changes no caller `[checked]`.

**The mover looks again.** `move` finds the thing by store, place and id among what that character can reach, and
checks whose it is, before it acts (4.2), whoever chose
it and however long ago. "It has gone" comes back as `why == "gone"`, and the handler says so. It does not bind
again: a second look by name could pick a different thing, or fall into the handler's branch for scenery
`[read: review]`.

**What the line's earlier steps put there comes first.** A thing they credited to a store this kind reads is listed
first, so it wins a tie. And when the step's words name nothing at all once the kind's own verbs are taken out, and
the newest move put one thing there (or lots of one thing, as when a pick-up tops up one stack and opens another),
that is the thing `[measured: FACTS 3]`. It rests on the transfer and not on a list of pronouns.

Its limits `[measured: FACTS 3; read: R_B2B4]`. "then pick it back up" names nothing held and is not bound, because
"then" and "back" are words: a refusal, not a wrong act. A handler is given the whole typed line as its `text` unless
the step carries its own clause, so in a line of several steps the rule fires in practice when the reader's `item` is
itself a small word such as "it"; the rows of FACTS 3 with no item show the rule on a step's own words. An item made
only of small words or of the kind's verbs ("some", "drop") fires it too. And what is handed on is the lot that
received the units: after two torches go into a stack of three, "it" is that stack of five, and how many is still
the step's own count.

**No `prepare_<kind>` here.** `prepare_step` runs a kind's `prepare_<kind>` before its operation opens, with
writing fenced off; three kinds have one today (`ability`, `give`, `talk`) `[read: FC_B]`. None of the kinds moved
here needs one. A kind that settles its thing there hands the `Ref` to its handler as `chosen`, and the mover still
looks again. That is specified with the first such kind.

### 5.2 Tests

| Test | The fault it catches |
|---|---|
| The cases of FACTS 3, played on a scene | The rule drifting from its rehearsal |
| "it" with one thing just put there binds it; with two, or none, binds nothing | A guess between two things; a thing invented |
| A named thing that is not held binds nothing even when the step before put one thing there ("drop the lantern") | The handed-on thing taken for a different named one |
| A tie between a thing just put there and an older one that is not another lot of it: the newer is `ref`, the older is in `also` | Order that ignores what the line just did |
| One pick-up that topped up one stack and opened another, then "it": bound to the first of the two | A thing the line just moved refused because it lies in two lots |
| `earlier` for a character gives only the transfers of operations that character's entry opened | Another character's move handed on |
| In a line of two steps, step 2 binds against the pack as step 1 left it | A step bound against the turn's start |

---

## 6. Build B5: `drop` and `discard` moved

**Edited:** `scenes/inventory_actions.py` (`on_drop`, `on_discard`; `drop_object` and `carried_named` deleted), the
census test of doc 72a (its count falls), `tools/sim/line_patterns_648_test.py` (its table, see 6.4). It comes
after B1 to B4.

### 6.1 Today `[checked]`

`on_drop`, with `words = intent.item or text`:

```
1. if the pack has no match for words and a key item matches: refuse "<Name> is a key item. You can't drop it."
2. if a trial path set intent._material_object: set that thing in hand down.    # leaves in stage 0 (doc 72, section 6)
3. if a thing in hand is named in full (carried_named): set it down (drop_object):
       objects.drop;  operation.transfer(out);  a `left` row with facts and no `of`;  narrate. No engine line.
4. item = inventory.take(pack, words, max(1, intent.count))                     # the helper of section 1
5. if no item, and a thing in hand matches loosely: set it down, as in 3.
6. if still nothing: refuse "You aren't carrying that."
7. leave the item on the ground;  operation.transfer(out)
   self.salvage(item)        # a perk: gear dropped gives back one unit of its material, through to_pack
   save the place and the player
   console.ledger("Left here: <label>. Items left behind vanish after <N> days.")
   narrate "The player sets down <label> and leaves it here."
   No row for the item dropped.
```

`on_discard`: a key item named is asked about ("Discard it for good?"). Otherwise, if the pack or a thing in hand
named in full matches, it calls `on_drop`; else it tries `drop_object`, which sets a loosely matched thing down
there and then; else it refuses "You don't have that."

### 6.2 After

```
on_drop(self, intent, text, *, chosen=none)
    ref = chosen
    marked = getattr(intent, "_material_object", none)                          # step 2: a trial path's choice
    if ref is none and marked:                                                  # is a choice handed on, too
        ref = the Ref of holding.reach(self, self.acting, ("hand",)) whose id is marked
        if ref is none: return                                                  # as today: not a word
    if ref is none:
        b = holding.bind(self, self.acting, "drop", intent.item, text, among=("hand", "pack", "key"))
        if b.ref is none:
            self.refuse("You aren't carrying that.");  return                   # step 6, the same words
        ref = b.ref
    if ref.store == "key":
        k = ref.thing                                                           # step 1, the same words
        self.refuse(cap_first(k.name) + " is a " + ("quest" if k.kind == "quest" else "key")
                    + " item. You can't drop it.");  return
    to = "lying" if ref.store == "hand" else "ground"
    t = holding.move(self, self.acting, ref, to, n=max(1, intent.count), reach_to="like")
    if t.status == "none":
        self.refuse("You aren't carrying that.");  return                       # gone since it was chosen
    if to == "ground":
        for piece in t.things: self.salvage(piece)                              # the perk's hook, as today
        holding.save(self, self.acting)                                         # the hook may add to the pack
    what = ref.name if to == "lying" else " and ".join(inventory.label(piece) for piece in t.things)
    self.narrate("The player sets down " + what + " and leaves it here.", text)

on_discard(self, intent, text)                # not a moved kind. Only its use of drop_object changes.
    key = self.find_key(intent.item or text)                                    # as today
    if not key:
        b = holding.bind(self, self.acting, "discard", intent.item, text, among=("hand", "pack"))
        if b.ref is none:
            self.refuse("You don't have that.");  return                        # the same words
        self.on_drop(intent, text, chosen=b.ref);  return                       # handed on in the open
    <the question "Discard it for good?", unchanged>
```

`drop_object` and `carried_named` have no caller after this and are deleted with it. `cap_first` is
`engine/names.py`'s, as `on_drop` uses it today.

### 6.3 Every difference found, named

*On the page.*

| | Today | After | |
|---|---|---|---|
| 1 | In a line of several steps, "Left here: ..." waits behind the line's passage | The same words, before it | The owner's decision of 2026-12-02 |
| 2 | A thing in hand set down prints no engine line | "Left lying here: <name>." | A new line |
| 3 | With the salvage perk: "Salvaged: ..." then "Left here: ..." | "Left here: ..." then "Salvaged: ...". In a later step of a line of several steps, "Left here" goes ahead of the passage and "Salvaged" still waits behind it | The move comes first, and the perk prints its own line, which is not moved `[read: R_B3B5]` |
| 4 | Five of a thing dropped from two lots of different origin: one line, "Left here: <thing> x5" | Two lines, one for each origin | They lie apart (4.3) |

*In the record, the save and the model's prompts.*

| | Today | After | |
|---|---|---|---|
| 5 | A pack item dropped leaves no row | A `left` row with facts, `of`, cause, the ground entry's id and the count | Rule 1 |
| 6 | A thing in hand set down leaves a `left` row with no `of` | The same row with `of` and cause | |
| 7 | The unit comes off the first like stack in the pack, whichever was meant | Off the chosen lot | The review's finding `[measured: FACTS 1, 2]` |
| 8 | Five from two lots of different origin lie as five of the chosen lot's origin | As three and two, each its own | The same |
| 9 | A part of a stack lies under the id its stack still has in the pack | Under a new id | |
| 10 | With the perk, if the salvaged unit does not fit the pack it is laid on the ground and then lost: the place is saved from a copy loaded before it | It is kept: the place is saved before the perk runs | A fault of today's, mended in passing. It is rare: the gear just dropped has freed a slot, so it needs a pack already over its size `[read: FC_B]` |
| 11 | The reader's recent turns hold nothing for a pack drop | They hold the row's `say`, as for a thing set down from the hand today | |
| 12 | The narrator is told of a pack drop once, as the event; a person replying in the same turn is not told | The narrator's prompt holds it twice, as the game's fact and as the event; a person replying is told | As for a thing set down from the hand today |
| 13 | Ids drawn later in the turn | Differ after a part of a stack is dropped | 4.3 |
| 14 | A thing a trial path marked (`_material_object`) is set down after the key-item check has run | It is set down without that check | The marked thing is in hand, so no key item is in question `[read: FC_C]` |

When the passage cannot be written the page reads as it does today: the "Left here" line, then a plain line such as
"You manage it." At recovery after a crash the "Left here" line is shown once and nothing is added, also as today.
The row is shown, so no reader makes a second line from it (section 3). Doc 72 had this both ways; it is now one
way, and tested.

*Which thing is meant.* **When the reader names no thing, the whole typed line is matched on whole words only**
(`bind` passes `whole_words` so). "I drop my sword" drops a longsword today and is refused after. Doc 72a, section 9,
left that choice to the owner; this text takes the strict side, and it is to be ruled before B4 is built
(section 10) `[read: R_B3B5]`. Doc 72a, section 4, has these measured for the pack and the hand: "the rope" with a rope
ladder in hand now means the pack's rope; a plural now finds its thing; a name said in full now beats a longer name
listed first. Each is the owner's to rule a fix or a fault (doc 72a, section 9). Two more that involve key items
were walked by hand for doc 72 and not measured since: a name that fits a key item and a thing in hand equally now
sets the thing in hand down, where today it is refused as a key item; and a name that fits a key item better than a
pack item is now refused, where today the pack item is dropped.

*`discard`.* A thing that is not a key item goes to `drop` as today. One case changes: a thing in hand matched only
loosely is set down today inside `on_discard`'s own test, and only when the pack holds no match; after, hand and
pack are ranked together by the one rule.

### 6.4 What else the build touches `[read: doc 72a section 2; S_OUT 7]`

- `line_patterns_648_test` counts every search of a word or a pattern over the typed line, file by file, and a count
  may only fall unless a line in its `RAISED` table names the feature. `words` is such a search when `bind` hands it
  the line. This build lowers `scenes/inventory_actions.py` and raises `engine/holding.py`, and adds that line.
- The census of doc 72a, section 7, falls by the finder calls that leave `on_drop`, `on_discard`, `drop_object` and
  `carried_named`. The builder lowers the number in the test to what the test then counts.
- `actor_632_test` holds the count of `self.player` in `scenes/` equal to a number in the test. Today's `on_drop` and
  `drop_object` read `self.player` and the new code does not, so the number is lowered to what the test then counts
  `[read: R_B3B5]`.
- The fence's list of exemptions (B3; doc 72, section 3) will name `on_drop` and `drop_object`. This build takes
  those entries out, or the fence's check for exemptions that match no code fails `[read: R_B3B5]`.
- `intent_fields_646_test` reads each handler's source for the fields of the intent it uses `[read: FC_B]`. The new
  `on_drop` reads `intent.item` and `intent.count` in its own body, as section 5 says, and must still pass it.
- No kept recording holds a drop or a `left` row today `[read: FC_B]`, so none is re-stamped for the rows.
- Tests known to play a drop or a discard, to run first and read for what they assert: `objects_592_test`,
  `questions_460_test`, `outcome_prose_c102_test` `[read: S_MOVE 8]`. Three searches for the full list disagreed, so
  the builder makes it by a search for the actions and reads each hit.
- The trial path that set `_material_object` is gone (f983, 2026-12-25). Step 2 of 6.1, the `marked` lines of 6.2 and
  row 14 of 6.3 describe what no longer exists: B5 leaves them out.

### 6.5 Tests

| Test | The fault it catches |
|---|---|
| Each step of 6.1 but the second, played before and after: the same stores and the same words, but for the rows of 6.3 | The move changing what `drop` does |
| A line of two steps, "drop the torch, then head north": the walk still happens | A refusal or a binding that halts a line it did not halt |
| "drop the amulet" where it is a key item: refused, nothing moved | The key refusal lost |
| The same thing dropped by a typed `drop`, and by `discard` handing it on: the same stores, row and line after | A handler that works through one door only |
| `on_drop` handed `chosen` does not bind again; reached by a typed `drop`, it binds | A choice bound twice, or a delegation lost |
| After `on_drop` and after `on_discard`, the intent has no attribute it did not have before | A choice left riding on the intent (the review's finding) |
| A thing chosen, then gone before the move: "You aren't carrying that.", and no second look by name | Another thing substituted |
| "discard the torch" with no key item of that name: dropped as by `drop`; with nothing of that name: "You don't have that."; a key item: the question | `discard` losing its way when `drop_object` goes |
| `on_discard` hands `drop` a thing in hand; `drop` never looks at key items for it | A delegation that widens what may be chosen |
| A pack item dropped on a turn whose passage cannot be written: the page says "Left here" once and makes no second line of it | The result said twice |
| The same, with the game closed after the commit: at load it is shown once | The same, at recovery |
| The body of `on_drop` holds no finder call and no `console.ledger` | The kind sliding back |
| Dropping gear with the salvage perk: one unit of its material is in the pack, and it is saved | The perk's hook lost, or its gain unsaved |
| Five dropped from two lots: the narration names what really lies there | A passage told from what was asked and not what was done |

---

## 7. Trace 1: a drop, and a step that depends on it

The pack holds two stacks of torches, A and B, three each. The typed line is read as two steps: drop two torches (the
reader's `item` is "torches", count 2), then pick it back up (the reader's `item` is "it"). The script ran the parts
that need no scene `[measured: FACTS 4]`; the rest is read off sections 3 to 5.

**Step 1, in its own operation.**

1. `bind` lists the hand, the pack and key items. "torches" names A and B fully. They are stacks one can stand for
   the other, so `ref` is A and `also` is empty.
2. `move(ref=A, to="ground", n=2)`. It finds A again by owner, store and id. `take_lots` takes two from A: a new
   lot, here called new1. One piece, so one ground entry.
3. The place and the character are saved, in the operation's transaction.
4. `result` writes a `left` row: what "torch x2", of the actor, cause "set_down", item new1, count 2. Its line is
   "Left here: torch x2. Items left behind vanish after 3 days." The row is marked shown.
5. The `Transfer`: asked 2, delivered 2, debit the actor's pack A x2, credit the ground at this place new1 x2. It is
   kept on the operation.
6. The handler narrates. The operation commits. The line is shown, ahead of the line's passage.

**Step 2, in the next operation.** (`pick_up` is not moved by these builds. This is how it will run when it is.)

7. `earlier` gives the one credit: new1 on the ground here. `bind` for `pick_up` lists the ground; "it" names
   nothing; one thing was just put there; so `ref` is new1, "handed on".
8. `move(ref=new1, to="pack")`. The pack takes both, on top of stack A. The entry leaves the ground.
9. A `gained` row: item A, count 2, lots [A]. Line "Now in the pack: torch x2."
10. Pack: A x3, B x3. Ground: bare. Units out equalled units in at both steps.

**If the lot has gone when step 1 runs** (another character took it, when there are several). `move` finds no A:
`Transfer` asked 2, delivered 0, why "gone". The handler refuses with "You aren't carrying that." Nothing is written
but the refusal's own row. Step 2 then has no credit to be handed, binds nothing, and is refused in its turn.

**If the passage cannot be written.** The "Left here" line was shown at step 1's commit. The stand-in finds the
`left` row shown and makes no line of it; with no other row it says a line such as "You manage it.", as today.

**If the game closes after step 1's commit and before the telling.** At load the recovery makes the held calls
again, so "Left here: torch x2 ..." is shown once. The saved row has `shown`, so no second line is made from it.

---

## 8. Trace 2: a gift of two from a chosen lot to a resident

`give` is not moved by these builds. This trace is here because the review asked for a second example that `drop`
cannot give: a recipient, a count, lots that differ, a question, and a reply that can fail. It shows what the four
rules ask of the build that moves `give`, and where today's code already does it `[read: S_MOVE 6; checked]`.

The pack holds venison from two hunts, A from a wolf and B from a boar, three each. The player gives a resident two.

1. **Choosing.** `bind` among the pack, "venison": A and B rank the same and are different things, so `also` is not
   empty `[measured: FACTS 4]`. `give` asks `inventory.find(unambiguous=True)` today and keeps the goods on a tie
   ("Kept."). Under the contract of section 2 it does the same: it does not guess.
2. **A question, and coming back to it.** When the goods are wanted for a contract, and are not being handed in full
   to the one who pays for it, the game asks first. It keeps the target, the item's name and the count with the
   question; the answer builds a new intent from them. A name
   cannot tell A from B. The build that moves `give` keeps the `Ref`'s owner, store and id and the count with the
   question, and on the answer hands that `Ref` on as `chosen`. The mover looks again; if the lot has gone, or the
   resident has left, the answer is refused and nothing moves.
3. **Leave to give.** An ordinary gift asks `custody_give.authorized`, which asks the model. The call is made
   outside the transaction: the operation is one that may ask, so it rolls back, the answer is fetched, and it runs
   again from its start with the answer (`engine/asked.py`) `[read: FC_A]`. So f470 is kept today. (The survey
   `S_MOVE`, section 6, says the call runs inside the operation; that is wrong.) Because the operation runs twice,
   the build must choose the same thing both times: binding reads the same pack, so it does. Whether an ordinary
   gift costs that call at all is the owner's (doc 72, section 9, item 7).
4. **Moving.** The pair is pack to the resident's possessions, reach "same". It is `inventory.move_lots` as today:
   two of B. `Transfer`: asked 2, delivered 2, debit the actor's pack B x2, credit the resident's possessions new1
   x2, and what they hold is from a boar `[measured: FACTS 4]`. The giver of each lot credited is recorded, both
   records are saved, and the gift is noticed, as today.
5. **The result.** One `given` row for every gift: of, to, item new1, count 2, lots [new1], with the line "Gave
   venison x2 to <name>." marked shown. Today that row is written only on one of two paths, and the other prints the
   line with no row.
6. **Handing on to the reply.** Today `give_goods` changes the intent's target and speech and calls `on_talk`. The
   build passes what was given as an argument.
7. **If nothing can be delivered.** No room, not enough, or the lot gone: `move_lots` changes neither side
   `[measured: FACTS 1, 4]`. `Transfer` delivered 0 with its `why`; "Kept."; no `given` row.
8. **If the reply cannot be written.** The gift stands: custody moved before the recipient answers, as today. The
   line was shown and the row is marked, so the stand-in does not say it again.

**A hired companion.** Today a hurt hire uses a healing gift at once, and any other gift is kept as a label in a
short list on the hire, not as a thing that can be taken back. Those are the game's own ways of ending a gift. A
`Transfer` can say them truly, as a credit to a store named for what happened ("used", "kept as a memory"), and
nothing here asks for a hire to have a pack.

---

## 9. What these builds do not do

- **The item box**, both ways. It lands with `store` and `retrieve`.
- **`pick_up`, `store`, `retrieve`, `give`.** B3 builds the pairs `pick_up` will use; the kinds are moved in their
  own builds, each with its own differences named.
- **A comparison tool.** No kept recording holds a drop (6.4), so one would have nothing to read for this kind.
- **Holds.** Nothing in B1 to B5 is a hold. They make native item actions agree with themselves. Where holds enter,
  and how far they reach, is doc 72's later stages and the owner's to decide `[read: review, section 5]`.
- **The stand-in's words.** A `left` row now says why (`cause`), and no line is yet chosen by it. One set of six
  lines still serves a thing set down and a thing that did not fit (doc 72, appendix A). That is the owner's.

---

## 10. Yours to decide

1. **A reference says whose it is and where** (amendment A21 of doc 72a). The review says you confirmed this to its
   writer. This document is built on it. Say so to me, or say otherwise.
2. **How far a drop may reach past the chosen lot.** Today, to any stack the pack would stack it with, so "drop five
   venison" takes from two hunts. I kept that (`reach_to="like"`), with each lot truly recorded. The stricter rule
   stops at the chosen lot's own kind and drops three.
3. **The pack forgets where a unit came from once it is stacked** `[measured: FACTS 1]`. A boar's venison picked up
   into a wolf's stack becomes a wolf's. That is today's rule for the pack, not this plan's, and the mover does not
   change it. It matters if anything is to depend on origin.
4. **The three new lines** (doc 72, appendix A), and whether a loose good taken into the pack gets a line too.
5. **The differences of 6.3**, and those of doc 72a, section 4: each a fix or a fault.
6. **How a whole typed line is matched when the reader names no thing** (doc 72a, section 9, item 3). `bind` is
   written strict here: "I drop my sword" finds no longsword. It must be ruled before B4 is built.
7. **The order of the page while kinds are moved one at a time** (3.3). A moved kind's line goes ahead of the
   line's passage and an unmoved kind's still waits behind it, so a later step's line can show before an earlier
   step's. Accept that until all are moved, or hold moved lines back until then?
8. **Two small things the mover leaves as today, for you to rule when their kinds move** `[read: R_B2B3]`. The note
   for a thing that did not fit stays where it is said, behind the passage, while the line beside it goes ahead.
   And gear whose quantity is not one is refused by the exact path as a fault, where today it is dropped whole.
9. **The mover takes the pack's size from its caller.** That keeps today's one-character build honest, and it is
   compatible with several players. The work it leaves for them is one thing: pack size, and the perks behind it,
   worked out for a character named.

---

## 11. How far to trust this

- **The debit, credit and binding steps were run** on plain lists, by a script that anyone can run again. The scene
  around them was not: the operation, the rows and lines, saving, loose things in hand.
- **Section 3 changes the code that holds the turn's output.** It is small and it is in the file that owns the
  lists, but it is the turn, and it has been read, not run.
- **The existing code is described from two surveys and my own reading.** A helper's list is one search; where this
  document names a list (callers, tests) it says the builder makes it again.
- **The checks are recorded in `CHECKS.md`, beside this file.**
