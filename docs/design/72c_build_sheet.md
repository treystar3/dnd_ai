# 72c. The build sheet for B1 to B5

**Replaced (2026-12-03).** Doc 72, section 4, is the one place a builder reads builds B1 to B5. This sheet is kept
as the record of the earlier gathering.


**What this is.** One current hand-off for a builder. The follow-up builder review of 2026-12-03 asked for it ("give
the newcomer one current handoff"). Docs 72a and 72b are frozen, and what was learned after each freeze stands
beside them as numbered amendments: eighteen for doc 72a and fifty-two for doc 72b. That is too many to apply from
memory. This sheet says in one place what the records and the functions are now, what each build must do, and what
waits on the owner.

**What it is not.** It adds no decision and no design. Doc 72a with its amendments governs B1. Doc 72b with its
amendments governs B2 to B5. Doc 72 keeps the fence, B6, the next kinds and the later stages. Where this sheet and
those differ, they stand, and the difference is a fault in this sheet to report.

**Status.** A proposal, like the documents it gathers. Nothing in it is approved or built. Written on 2026-12-03
at the owner's word ("Yes, write them").

**How claims are marked.** `[run]` played on the scratch build; the record is `72b_b2_to_b5_amended/RUN.md` and the
code as it ran is `RUN_CODE.md` beside it. `[read]` read in the code or in a test. `[owner]` the owner's words.
`[mine]` my judgment. `A41` and the like are amendments of doc 72b unless "72a" stands before them.

---

## 1. What governs what

| Build | The text | Its amendments | Read with it |
|---|---|---|---|
| B1, one resolver | `72a_b1_one_resolver.md`, section 3 | `72a_b1_one_resolver/CHECKS.md`, A8 to A25 | Section 2 of this sheet for the record `Ref` |
| B2, a result is declared | `72b_b2_to_b5_amended.md`, section 3 | `72b_b2_to_b5_amended/CHECKS.md`, A10 to A61 | Sections 3 and 5 here |
| B3, one mover | The same, sections 2 and 4 | The same | Sections 2 to 5 here; the fence in doc 72, "3.3 to 3.6" |
| B4, binding | The same, section 5 | The same | Section 5 here |
| B5, `drop` moved | The same, section 6 | The same | Sections 5 and 7 here |
| The fence, B6, the next three kinds, later stages | `72_engine_plan.md` | None: it is not frozen | |

The pseudocode with every amendment in it, as code that ran, is `RUN_CODE.md`: the files `engine/holding.py` and
`engine/results.py`, and two lists of exact edits (`apply_build.py`, then `apply_fixes.py`). It is a rehearsal and
not the build: it has no tests of its own, no fence and no feature number.

---

## 2. The records, as they stand

```
Ref            one thing a character holds or can reach. A frozen dataclass.
    owner      the character's id for hand, pack, worn and key; "" for the ground and for a loose thing
    store      "hand" | "pack" | "worn" | "key" | "ground" | "lying"
    place      for "ground" and "lying", the id of the place it lies at; else ""
    id         the thing's own id in that store: Item.uid, KeyItem.id or Entity.ref
               # Two Refs are equal, and hash alike, when these four are equal. The five below say what was
               # seen when reach ran, and take no part in comparing (A41; 72a A19, A21, A25).
    name       its own name, without title or count
    extra      other words it answers to (an item's title, good, material and base name), or ""
    n          how many: an item's quantity; 1 for anything else
    thing      the record as loaded when reach ran. For reading only.
    slot       for a worn thing, the slot it is worn in; else ""

Found          what resolve returns
    ref        the Ref meant, or none
    also       a tuple: the other Refs that ranked exactly the same and are not another lot of the same thing

Debit, Credit  units that left a store, and units that arrived in one
    owner, store, place, id, n          as in Ref; store may also be "possessions" for what a resident holds

Transfer       what a move did. A frozen dataclass. Its sequences are tuples (A38); `things` and `rows` take no
               part in comparing or hashing (A42).
    asked      what the caller asked for: `n`. One pair differs: for (ground, pack) the whole entry is asked
               for, and `asked` is its quantity (A51). A refusal says what was asked for as well.
    delivered  how many reached the store asked for
    debits     the lots really debited, the chosen lot first
    credits    the lots really credited. Every one names a thing that is there when move returns (A50).
    things     the records now at the store asked for, one for each credit there
    why        "" | "gone" | "heavy" | "full" | "no_room" | "short"
    rows       the rows it wrote
    status     worked out: "none" if delivered == 0;  "all" if delivered == asked;  else "part"

Bound          what bind returns
    ref, also  as in Found
    how        "by name" | "handed on" | "nothing"
```

---

## 3. The functions, as they stand

| Function | Where its text is | What the amendments changed |
|---|---|---|
| `stem(w)`, `words(text)`, `resolve(refs, phrase, whole_words=false)` | 72a, section 3 | Nothing |
| `reach(ws, actor_id, among)`, `item_ref(owner, store, place, it, slot)`, `same_lot(a, b)` | 72a, section 3; 72b, section 2 | They fill and compare `owner` and `place` (72a A21, confirmed by the owner) |
| `result(kind, facts, *, of, line="", note="", cause="", **fields)` | 72b, 3.2 | Giving both a line and a note raises; a kind the ledger does not know raises, as in `ledger.add` (A28) |
| The closure `held` in `hold`; `first_marker(op)`; `lines_before(op, m)` | 72b, 3.2 | Nothing. A53 holds a second way to order a mixed line, ready if the owner rules for it |
| The five readers that skip a shown row | 72b, 3.2 | In `receipt_with_rows` the condition goes on the last branch only (A10). In `outcome_prose.read` it tests the row, not the dict built from it (A31) |
| `stood_standin` | 72b, 3.2 | When a shown row with facts stands and no other row is left to tell, it returns no line: the receipt stands alone (A52, the owner's to rule) |
| `objects.trim(store, place, minute, keep="")` | `engine/objects.py`, today | New in B3: it never removes the thing named in `keep`; `objects.drop` and `objects.make` pass the thing they placed (A50) |
| `take_from_ground(state, uid, n, now)` | 72b, 4.2 | Nothing |
| `MOVES`, `PAIRS`, `REACHES`, `problems(rows=none)`, `line_of(rule, **facts)` | 72b, 4.1 and 4.2 | The file is one key, `moves`, holding rows `{from, to, line}` (A44), loaded through `core/yamlio` and kept as plain dicts (A39). `PAIRS` gives each pair the facts its line may name, or none when it shows no line (A32, A57). `problems` also faults a pair with no row, a pair given twice, an unclosed brace, a bare `{}`, a format or a conversion (A35, A57) |
| `take_lots(bag, uid, n, reach_to)`, `like`, `merged` | 72b, 4.2 | At its entry it refuses a count below one and a reach that is not "none", "same" or "like" (A37, A58). Lots with a quantity below one are left out of the others (A37) |
| `in_save(ws, actor_id)`, `save(ws, actor_id)` | 72b, 4.2 | Nothing |
| `move(ws, actor_id, ref, to, n=1, reach_to="like", room=none)` | 72b, 4.2 | Its checks at entry, in order: whose store; the pair; `room` for the pack; a count of at least one; the reach; the operation's actor (A56); the save. Then the second look. `asked` is `n` for four pairs (A51) |
| `key(x)`, `earlier(ws, actor_id)` | 72b, section 5 | `earlier` reads only operations whose kind begins "action:" (A26) |
| `previous_step(ws, actor_id)` | New (A55) | The transfers of the step just before this one |
| `bind(ws, actor_id, kind, item, text, among)` | 72b, section 5 | What is handed on comes from `previous_step` only (A55). That part lands with `pick_up` (A27, the owner's to confirm) |
| `on_drop(self, intent, text, *, chosen=none)`, `on_discard(self, intent, text)` | 72b, 6.2 | Nothing |

**`move`'s order of checks, written out.**

```
move(ws, actor_id, ref, to, n=1, reach_to="like", room=none) -> Transfer
    if ref.owner not in ("", actor_id): raise ValueError          # a thing in someone else's store
    if (ref.store, to) has no row in MOVES, or is not in PAIRS: raise ValueError
    if to == "pack" and room is none: raise ValueError            # the caller says how many slots that pack has
    if n < 1: raise ValueError                                    # A37, A51
    if reach_to not in REACHES: raise ValueError                  # A58
    op = operation.current()
    if op is not none and op.actor and op.actor != actor_id: raise ValueError      # A56
    if not in_save(ws, actor_id): raise ValueError
    held = the first r of reach(ws, actor_id, (ref.store,)) with r.id == ref.id and r.place == ref.place
    want = ref.n if (ref.store, to) == ("ground", "pack") else n         # what a refusal says was asked for (A51)
    if held is none: return nothing(want, "gone")
    ... the five branches of doc 72b, 4.2, with `asked` as section 4 below gives it; where a branch returns
        nothing(1, ...) in that text, it returns nothing(want, ...) ...
    if op is not none and t.credits: op.moved.append(t)
    return t
```

**`bind`'s last lines, written out** (A55).

```
previous_step(ws, actor_id) -> list of Transfer
    steps = [ op for op in ws.line_ops if op.kind begins "action:" ]
    return steps[-1].moved if steps and steps[-1].actor == actor_id else []

    # in bind, after resolve found nothing by name:
    verbs = { stem(v) for v in actions.BY_KIND[kind].verbs }
    step = previous_step(ws, actor_id)
    last = { key(c) for c in step[-1].credits } if step else {}
    handed = [ r for r in refs if key(r) in last ]
    if words(phrase) - verbs is empty and handed and every r of handed is handed[0] or same_lot with it:
        return Bound(handed[0], (), "handed on")
    return Bound(none, (), "nothing")
```

---

## 4. What each pair of stores promises

The mover has five pairs, each a branch written by hand. Before a sixth is added, its row of this table is written
first `[the review's second decision]`.

| Pair | Today's writer it calls | What `asked` is | Why it can fall short | The id where it ends | Origin | What is saved | The line |
|---|---|---|---|---|---|---|---|
| pack to ground | `inventory.take_item(exact=True)` for each lot, then `leave_on_ground` | `n` | "gone"; "short" when fewer are held, or when gear is asked for in a number | A whole lot keeps its id. A part gets a new one. Pieces one can stand for another lie as one entry under the first one's id | Kept: lots of different origin lie apart | The place, then the character's own row | "Left here: {what}. Items left behind vanish after {days} days." |
| ground to pack | `inventory.add`, then `take_from_ground` | The entry's quantity; `n` is not read | "gone"; "no_room", for a part or for all of it | The pack stack's id: a stack topped up keeps its own, a new stack gets a new one | Lost when it joins a stack, as today (72b, section 10, item 3) | The place, then the character's own row | "Now in the pack: {what}."; a note for what did not fit |
| lying to hand | `objects.take` | `n`; one thing moves | "gone", "heavy", "full"; "short" when `n` is above one | The thing's own ref | None to keep | The thing's own record | "Now in hand: {what}." |
| hand to lying | `objects.drop` | `n`; one thing moves | "gone"; "short" when `n` is above one | The thing's own ref. The cap never takes it in the same call (A50) | None to keep | The thing's own record | "Left lying here: {what}." |
| lying to pack | `objects.change` to gone, `inventory.make_good`, `inventory.add` | `n`; one thing moves | "gone", "no_room"; a thing that is not a good raises | A pack stack's id | A new good has none | The thing's record goes; then the character's own row | None |

For every pair `[run: scripts 1 and 9]`:

- **One operation.** The move, its rows and its lines belong to the step's own operation. If that operation rolls
  back, the rows, their `shown` marks and the held lines go with it.
- **Whose row, whose page.** A row's `of` is the character named. The page belongs to the operation's actor, and
  `move` refuses when that is a different character (A56). An operation no character opened, as a test's own is,
  passes.
- **The item box** is no pair yet. Both of its directions land with `store` and `retrieve`.

---

## 5. Each build: what is built, and what the amendments ask

### B1 (doc 72a)

- **New:** `engine/holding.py` with `SMALL`, `stem`, `words`, `Ref`, `Found`, `reach`, `item_ref`, `same_lot`,
  `resolve`; a test file for the rule; a test file for the count of finder calls (57). **Edited:** nothing.
- **Changes the code:** `Ref` as section 2 gives it, and `also` a tuple (72a A19, A21, A25).
- **Changes a test:** the second character is given its own worn things, key items and place (72a A17). The
  "changes nothing" row starts with an old ground item and a faded thing (72a A18). A row that no verb's key is a
  name word's key (72a A22). The fence test takes the feature's number (72a A15).
- **Changes a sentence only:** 72a A8 to A14, A16, A20, A23, A24.
- **Existing tests, run on the scratch build** `[run]`: `owned_state_633`, `acting_character_630`,
  `determinism_439`, `channel_580` and `built_check_775` pass.
- **Waits on the owner:** whether B1 is built, and on which tree.

### B2 (doc 72b, section 3)

- **New:** `engine/results.py`. **Edited:** `engine/operation.py` (two fields), `scenes/world.py` (the closure,
  `first_marker`, `lines_before`, `stood_standin`, `line_standin`, `recover_unshown`), `scenes/trade_narration.py`,
  `engine/outcome_prose.py`.
- **Changes the code:** A10, A28, A31, A52.
- **Changes a test:** how to get a `waited` entry (A29); a row for a single action whose narration is told at once
  (A30); the rows for a lost passage now expect the receipt alone (A52).
- **Existing tests** `[run]`: `executor_463`, `page_order_722`, `part_line_715` and `gargoyle_467` pass unchanged.
- **Waits on the owner:** A52 (does the receipt stand alone when the passage is lost) and A53 (the order of a line
  that mixes a moved kind and an unmoved one).

### B3 (doc 72b, sections 2 and 4)

- **New:** the mover and its helpers in `engine/holding.py`; `data/rules/moves.yaml`; the rule in
  `tools/purity.py`. **Edited:** `engine/inventory.py` (`take_from_ground`), `engine/data_check.py` (it calls
  `holding.problems`), `engine/objects.py` (`trim`, and the two calls of it: A50). The recordings and the fight
  fixtures are re-stamped last.
- **Changes the code:** A32, A35, A37, A38, A39, A41, A42, A43, A44, A50, A51, A56, A57, A58, and A61 for the rule
  in `tools/purity.py`. A36 is not needed (A48).
- **Changes a test:** the `save` row uses a second character with a saved row of its own (A34). Rows are added
  for: a `Ref` whose owner is someone else; reach "none"; a loose thing that is not a good; the plain case of a
  loose good taken into the pack (A40); a thing set down, and a thing made, at a place at its cap (A50); two asked
  for and one moved, for each of the three pairs that move one thing (A51); a move for another character inside
  the acting character's operation (A56); the six faults of the startup check and an unknown reach (A57, A58). The
  check of meaning (4.4) no longer assumes a place under its cap.
- **Changes a sentence only:** A11, A12, A24, A33, A59, A60. A14 changed the script behind `FACTS.md`, and is done.
- **Existing tests** `[run]`: `told_661`, `data_check_once_776`, `datahash_tools_785` and `row_keys_622` pass.
  `budget_data_459` and `isolation_456` fail on the data key until the re-stamp, and on nothing else.
- **Waits on the owner:** the three new lines; how far a drop reaches past the chosen lot; gear whose quantity is
  not one; whether every ground entry gets a fresh id; whether a loose raw material goes to the hand or the pack;
  and A50's difference (section 6).

### B4 (doc 72b, section 5)

- **Edited:** `engine/holding.py` gains `key`, `earlier`, `previous_step` and `bind`.
- **Changes the code:** A26, A55. With A27, B4 is `bind` by name and the handler's shape, and the part that hands
  a thing on lands with `pick_up`, the first kind that can use it.
- **Changes a test:** the two-step row is B5's, and a staged operation binds its actor (A19); a row that a step
  between the move and the "it" stops the hand-on (A55).
- **Changes a sentence only:** A13, A15, A16.
- **Waits on the owner, before it is built:** how a whole typed line is matched when the reader names no thing, and
  A27.

### B5 (doc 72b, section 6)

- **Edited:** `scenes/inventory_actions.py` (`on_drop` and `on_discard` as 6.2 gives them; `drop_object` and
  `carried_named` deleted), the count test of doc 72a, `tools/sim/line_patterns_648_test.py`,
  `tools/sim/actor_632_test.py`, the fence's list of exemptions.
- **Changes the code:** nothing beyond 6.2.
- **Changes a test:** the trial path's mark (A18); "before and after" is recorded from today's code first (A21);
  three rows for more asked than held, gear in a number, and the whole line (A25).
- **Changes a sentence only:** A17, A20, A22, A23, A45, A46, A47, A49.
- **Existing tests** `[run]`: `intent_fields_646` passes. `actor_632` fails until its number is lowered from 792 to
  789. `line_patterns_648` fails until one line is added to its `RAISED` table for `engine/holding.py`; no number
  there is lowered (A49). `objects_592`, `questions_460` and `outcome_prose_c102` pass unchanged.
- **Waits on the owner:** each difference of 72b 6.3 and of 72a section 4 a fix or a fault, with A22, A23, A46 and
  A47.

---

## 6. The owner's decisions

**Made.**

| Decision | When | Where it lands |
|---|---|---|
| A reference carries its owner and its place | 2026-12-03 `[owner]` | `Ref`, section 2 |
| In a line of several steps, an engine line that names a protected row comes before the line's one passage | 2026-12-02 `[owner]`, recorded in doc 69 | B2 |
| After B5, one unfamiliar action is taken end to end before the other kinds are moved | 2026-12-03 `[owner]` | Doc 72, section 7 and 7.1. It changes nothing in B1 to B5 |
| The builds stand on the trial branch. Final: its whole suite ran on a scratch copy (941 of 948) and the owner accepted the seven explanations | 2026-12-03 `[owner]` | Every build. Doc 72, section 9; `72_engine_plan/SUITE.md` |
| An improvised act's change is named by its ruling, checked by the engine and kept as a lasting fact | 2026-12-03 `[owner]` | The stage after B5. It changes nothing in B1 to B5 |
| The first case for that stage: a quarterstaff slid through the handles of a pair of doors, with a staff leaned beside them as the case that must shut nothing | 2026-12-03 `[owner]` | Doc 72, section 7.1. It changes nothing in B1 to B5 |
| The trial feature c201: its list of verbs stops judging what the player meant; what it enforced is kept | 2026-12-03 `[owner]` | Doc 72, section 7.1. It changes nothing in B1 to B5 |
| Doors get two sides in stage 4. Stage 4 proves the engine's half with a correct ruling supplied; tying intent to the player's clause comes later | 2026-12-03 `[owner]` | Doc 72, section 9; doc 73. It changes nothing in B1 to B5 |

**Open, by the build each one holds.**

| Before | The question | Where it is set out |
|---|---|---|
| A push of the branch | Five test files fail on the trial branch as it stands, all for upkeep; the project's rule is that the suite passes before a push | `72_engine_plan/SUITE.md` |
| B1 | Is it built | 72a, section 9 |
| B2 | When a passage is lost and its row is already shown, does the receipt stand alone | A52 |
| B2 | In a line that mixes a moved kind and an unmoved one, does a receipt keep the order of the steps | 72b, section 10, item 7; A53 |
| B3 | The cap for loose things never takes the thing just set down or just made; another goes in its stead. And should the cap apply at all to a thing a character set down | A50 |
| B3 | The three new lines | Doc 72, appendix A |
| B3 | How far a drop reaches past the chosen lot | 72b, section 10, item 2 |
| B3 | Gear whose quantity is not one: a fault, or dropped whole as today | 72b, section 10, item 8 |
| B3 | Does every ground entry get a fresh id (today's drops can leave two under one) | `R_B3`, question 2 |
| B3 | A loose raw material: to the hand as today, or into the pack | `R_B3`, question 3 |
| B4 | How a whole typed line is matched when the reader names no thing. Punctuation changes the weight of it (A47) | 72a, section 9, item 3; 72b, section 10, item 6 |
| B4 | Does the hand-on rule land with `pick_up` | A27 |
| B5 | Each difference of 72b 6.3 and 72a section 4: a fix or a fault | 72b, section 10, item 5 |
| B5 | A thing a trial path marked that is not carried: nothing is said, as today. Should that silence stay | A22; scenario S20b of `RUN.md` |
| Later | The pack forgets where a unit came from once it is stacked | 72b, section 10, item 3 |
| Later | A pack's size worked out for a character named | 72b, section 10, item 9 |

---

## 7. Three turns, written out

### 7.1 A drop, and a step that depends on it `[run: script 2]`

The pack holds two stacks of torches, A and B, three each. The line is read as two steps: drop two torches (item
"torches", count 2), then pick it back up (item "it"). The reading was supplied by the script; no model read the
line. `pick_up` is not moved by these builds, so step 2 ran a handler written in the shape of doc 72b, section 5.

1. Step 1 binds "torches" to A. `also` is empty: the two stacks can stand for each other.
2. `move` takes two from A as a new lot. Row: `left`, what "torch x2", of the character, cause "set_down", the new
   lot's id, count 2. Line: "Left here: torch x2. Items left behind vanish after 3 days."
3. Step 2 finds nothing named by "it". The step just before it credited one thing on the ground here, so that is
   handed on.
4. `move` to the pack: the pack takes both on stack A. Row: `gained`, the id of A, count 2. Line: "Now in the
   pack: torch x2."
5. Pack: A x3, B x3. Ground: bare. Both lines are shown ahead of the line's one passage.

With a step between that moves nothing ("drop the torch, look at the lamp, then pick it up"), nothing is handed
on `[run: script 9]`, so the pick-up refuses in its own words.

### 7.2 Five asked for, three held, and the passage lost `[run: script 9]`

1. `bind` finds the stack. `move(n=5)` takes all three: asked 5, delivered 3, status "part", why "short".
2. Row: `left`, what "torch x3", count 3. Line: "Left here: torch x3. Items left behind vanish after 3 days."
3. The handler narrates what lies there ("torch x3"), and the passage cannot be written.
4. The stand-in finds the row already shown and nothing else to tell. With A52 it adds no line: the page is the
   receipt alone. Without A52 the page adds a line such as "That's done.", as today's page does `[run: script 10,
   on both copies]`.

### 7.3 A gift to a resident: two paths `[on paper, but for what today does]`

`give` is not moved by these builds. Doc 72b's section 8 ran two paths together and was wrong about the last step
(A54). They are apart here.

**The name is ambiguous.** The pack holds venison from a wolf and venison from a boar. "Venison" fits both and
they are different things, so `also` is not empty. The gift is kept ("Kept."), as today. No question is asked and
nothing moves. Where a unit came from is not a word a thing answers to, so these two lots cannot be told apart by
name at all: a gift of one of them needs the choice handed on, from a pane or from an earlier step.

**Lot B was chosen.** The handler is handed `chosen`, the `Ref` of the boar's lot.

1. If the goods are wanted for a contract, the game asks first. The question keeps the `Ref`'s owner, store and
   id, and the count. On the answer that `Ref` is handed on again.
2. Leave to give is asked of the model outside the transaction, as today; the operation runs again with the answer
   and with the same `Ref`.
3. `move`, reach "same": two of B leave the pack, and the resident holds a new lot of two, from a boar. The mover
   looks again first; if the lot or the resident has gone, nothing moves.
4. One `given` row with the line "Gave venison x2 to <name>.", marked shown. The line is held until the operation
   commits.
5. The reply is written inside the same operation, as today.
6. **If the reply cannot be written, the whole operation is rolled back, as today:** the save is as it was, the
   goods are still carried, the row and its mark are gone, and the held line is never shown. The player reads one
   line that the turn was not taken (today: "Not quite. Say it once more."). `line_stood_644_test` holds today's
   game to this, and I played today's gift both ways, the reply written and the reply failed `[run: script 10]`.

A gift that outlived a failed reply would need the custody and the reply in two operations and a rule for what the
next load tells. Nobody has asked for that, and it is not proposed.

---

## 8. Where the evidence is

- `72b_b2_to_b5_amended/RUN.md`: what was run, on what, and what it showed and did not.
- `72b_b2_to_b5_amended/RUN_CODE.md`: the code as it ran, the edits one by one, and every script.
- `72a_b1_one_resolver/CHECKS.md` and `72b_b2_to_b5_amended/CHECKS.md`: every check, every reader's verdict with
  the text it read, and every amendment in the order it was made.
- The two builder reviews: `docs/reviews/2026-12-03_engine_plan_72_72a_builder_review.md` in the main checkout,
  and the follow-up at revision `9cc4a19`, kept outside the repository with the reviewer's other write-ups.

**What none of it covers.** A live model. The other 924 test files of the suite. The fence as the rule it will be.
A replay of the kept recordings. `pick_up`, `store`, `retrieve` and `give`. And nothing here is a hold: these five
builds make ordinary item actions agree with themselves, and where holds enter is doc 72's later stages.
