# The checks of doc 72b

Kept apart from the document so that it is not edited to record them. Each fact check was made by a fresh
`plan-reader` helper with the code open (Sonnet, by the project's rule for helpers that only read). Each build reader
is a fresh Opus helper told not to read this file, the fact checks or the surveys' conclusions. Every report is in
this folder.

The bar (the owner, 2026-12-03): a fact check that finds no false claim, then one fresh reader who finds no must-fix,
both on text not edited since. After that the text is frozen, and changes are numbered amendments.

## The fact checks

| Check | What it read | The script's output made again | Right | Close | Wrong | Not checkable |
|---|---|---|---|---|---|---|
| `FC_A` | The first text: sections 1, 2, 4, 7, 8, and the script against the pseudocode | The same | 28 | 15 | 7 (five different faults) | 0 |
| `FC_B` | The first text: sections 3, 5, 6, 9, 10, 11, and one pass for sections that disagree | Section 3 of it, the same | 23 | 16 | 5 | 1 |
| `FC_C` | The corrected text: every changed line, the pseudocode read as code, and whether each earlier finding is answered | The same | 34 | 9 | 0 | 2 |
| `FC_D` | The text amended after the build readers: every changed line, the pseudocode read as code, and whether each of the readers' points is answered | The same | 37 | 9 | 0 | 1 |
| `FC_E` | Section 4 as changed after `R_B2B3` (about forty lines) | The same | 23 | 4 | 2 (one false sentence, in two places) | 0 |
| `FC_F` | The ten lines corrected after `FC_E` | The same | 10 | 2 | 1, in this file and not in the document | 0 |
| `FC_RUN` | Every line changed or added after the rehearsal (doc 72, both `CHECKS.md` files, the front page, `RUN.md`), against the rehearsal's outputs and the code; and that each listing of `RUN_CODE.md` is the file that ran | Not made again: it read the outputs | 34 | 2 | 0 | 3 |

## What each found wrong, and what was done

**`FC_A`.**

- **A thing on the ground was given two owners.** The text gave every `Ref` the acting character as owner, and gave a
  ground `Debit` or `Credit` no owner. `bind` matched on owner, so "it" could never be the thing just dropped, and
  trace 1 failed as written. The script had hidden it by building ground `Ref`s the second way. Now a thing on the
  ground or lying loose is nobody's, in all three records; `FC_B` found the same fault from the other side.
- **A guard the project's own fence forbids.** `move` began by comparing `actor_id` with `ws.acting`.
  `acting_character_630_test` fails any function that takes an `actor_id` and reads the scene's own character. The
  guard is gone. `move` is now handed the pack's size by its caller and checks that the save holds the character.
- **Trace 1's numbers were not the script's.** The script dropped lot B; the text bound and dropped lot A. The script
  now binds first and drops what was bound, so the trace is measured.
- **Where the gift's model call runs.** The text, following the survey `S_MOVE`, said it runs inside the operation.
  It is asked outside the transaction, and the operation runs again with the answer. Section 8 is corrected, and its
  advice to move the call is withdrawn. `S_MOVE` section 6 is wrong on this point and is kept as it was written.
- **"As every handler reaches it."** Four callers pass `exact=True`. Said now.

**`FC_B`.**

- The owner fault above.
- **A test the new handler would have failed.** `intent_fields_646_test` reads each handler's source for the fields
  of the intent it uses. The first text passed the whole intent to `bind`, so `on_drop` no longer read `intent.item`.
  `bind` now takes the item's text, and the handler reads the field.
- **What recovery shows.** The text said recovery after a crash adds a line such as "You manage it." Only the stand-in
  for a lost passage does. Corrected.
- **Who adds to the held list.** The text said one closure is the only place that adds to it. It is the only place
  that adds lines; three other functions add markers and `waited` entries. Corrected.
- **This file did not exist.** It does now.

Near-misses that changed the design: a drop of more than is held now says so (`why` is "short"); a move that
credited nothing is not offered to a later step; the trial path's choice (`_material_object`) is honoured as a
choice handed on, so the build does not wait on stage 0; the re-stamp of the recordings belongs to B3, which adds
the data files.

**`FC_C`.** Its answer: no statement in the changed lines is false, and the corrected pseudocode holds together as
code. It walked `move`, `save`, `in_save`, `bind` and the new `on_drop` and `on_discard` by hand. It found every
wrong finding of the first two checks answered. Its nine near-misses are held back as amendments A1 to A9, so that
the build readers read the text the check passed.

## The build readers

Both read the text `FC_C` passed (sha256 `eace219d...`), blind to this file and to the fact checks.

| Reader | Builds | Verdict | Must-fix |
|---|---|---|---|
| `R_B2B4` | B2 | Buildable with small fixes | None |
| `R_B2B4` | B4 | Buildable with small fixes | 1: three rows of its tests table test handlers that do not exist until B5 |
| `R_B3B5` | B3 | Buildable with small fixes | None |
| `R_B3B5` | B5 | Buildable with small fixes | 1: a test row for a pane's command reaching `drop`, which nothing in the code does |
| `R_B4B5`, on the text `FC_D` passed (sha256 `8750f600...`) | B4 | Buildable with small fixes | None |
| `R_B4B5`, the same | B5 | Buildable with small fixes | None |
| `R_B2B3`, the same text | B2 | Buildable with small fixes | None |
| `R_B2B3`, the same | B3 | Buildable with small fixes | 1: the mover's four lines were put in `told.yaml`, where an existing test demands three lines for every kind |
| `R_B3`, on the text `FC_F` passed (sha256 `47c4b8f5...`) | B3 | Buildable with small fixes | None |

So at that text B2 and B3 met the bar and B4 and B5 did not, each by one row of a tests table.

`R_B2B4` walked the changed closure against every function that touches the held lists and found no order in which
the line lands wrong or the mark is left set. `R_B3B5` walked the five branches of `move` against today's helpers
and found no wrong debit, no lost unit and no unsaved change.

## What was done after the readers

The two must-fixes, the readers' other points, and `FC_C`'s nine held-back near-misses, in one edit:

- The three B4 rows are B5's now, stated against `on_drop` and `on_discard`; the pane row is replaced by one that
  reaches `drop` two real ways (typed, and handed on by `discard`).
- `bind` hands on what the newest move put there, so a pick-up split over two stacks still hands on; `earlier`
  takes the character; the limits of the rule are said (a handler is given the whole line; small-word items).
- A shown row is passed over by the five readers and not marked told by them; said.
- Two cautions on B2 are said: a line placed first is shown again if the game closes between showing and telling,
  as anything before a marker is today; and while kinds are moved one at a time a later step's line can show before
  an earlier step's. The second is put to the owner.
- `move`: a pair with no branch raises; a loose good is checked for room before the thing is taken; a pack with two
  lots under one id is a fault and is not called "gone"; what `move` does not have yet (a recipient, a slot) is said.
- The four line keys are quoted with their words.
- B5: the trial path's thing that is not carried is passed over in silence, as today; three differences are added to
  the list (whole lines matched strictly, the key check on the trial path, where "Salvaged" lands); two count tests
  the build must lower are named.
- `FC_C`'s A1 to A9 are applied.

The script was changed with it (the hand-on rule) and its output made again.

**`FC_D`.** Its answer: no statement in the changed lines is false, and the amended pseudocode holds together as
code. It walked the eleven binding cases through the document's `bind` by hand and got what the script prints. It
found every must-fix and should-fix of both readers answered. Its nine near-misses are held back as amendments A10
to A18, so that the next reader reads the text the check passed.

## The text is frozen from here

- `72b_b2_to_b5_amended.md`, sha256 `8750f60041ed763081e735f0f3fc6250bc7d9c2e7800560b559e1f947fb3352c`
- `72b_b2_to_b5_amended/FACTS.md`, sha256 `13338c3c081cd410f7381d06c9619df4a513d4ea36d379b76566990f15b5dafa`

## Numbered amendments to the frozen text

A1 to A9 were applied with the readers' points. These are `FC_D`'s near-misses. None corrects a false statement.

| | Where | What is off | The amendment |
|---|---|---|---|
| A10 | 3.2 | "The condition goes in each reader's filter": `receipt_with_rows` has no filter; it is a chain of branches, and its first three mark rows told | In `receipt_with_rows` the condition goes on the last branch only, the one that makes a plain line from a row with facts |
| A11 | 4.2 | The comment on the raise in `take_lots` names one cause, two lots under one id. The exact path also refuses a lot whose good is not in the data, gear whose quantity is not one, and a lot with a quantity below one | Say "the exact take refused a lot that is there: a fault in the pack" |
| A12 | 4.3 | "One case of it is not a shortage": for a count above one of gear the `Transfer` still has `status` "part" and `why` "short" | Say that the `Transfer` reads short there too, though the player holds more |
| A13 | 5, FACTS 3 | `pick_up` has no verbs in the game's data, so its rows of FACTS 3 are bound through the small words alone | Say so beside the verbs |
| A14 | FACTS (script) | The script's `take_lots` passes over a lot the exact take refuses; the document raises. No case of FACTS reaches it | Make the script raise |
| A15 | 7, step 7 | "`earlier` gives the one credit": `earlier` returns the transfers, and `bind` reads their credits | Say "the newest transfer has one credit" |
| A16 | 7, step 2 | "by owner, store and id": `move` looks by store, place and id and then checks whose it is | Say so |
| A17 | 0.2, the title of 6 | "`drop` and `discard` moved": 6.2 says `discard` is not a moved kind; only its use of `drop_object` changes | Say "`drop` moved, and `discard` where it leans on it" |
| A18 | 6.5 | No test row plays the trial path's choice (`_material_object`) | Add: a thing a trial path marked is set down; one marked and not carried is passed over in silence |
| A19 | 5.2, last row | In B4 no handler calls `bind` or `move`, so a line of two steps cannot be played; and an operation opened by hand has no actor unless one is bound, so `earlier` would pass over it `[R_B4B5]` | The row is B5's, played as a typed line. In B4 the staged form binds the actor around the operation (`actor.bind(actor.actor_of(ws))`) |
| A20 | 6.4 | The line added to `line_patterns_648_test`'s `RAISED` table must begin with the feature's number; none is given | It is the number the build is given when it starts (doc 72, ground rule 6) |
| A21 | 6.5, first row | "Played before and after": today's code is deleted in the same build | The expected stores and words are recorded from today's code before the edit and asserted after |
| A22 | 6.3, row 14 | "The marked thing is in hand" is not sure: a trial path can mark a thing lying here. Today, with no pack match and a key item of a like name, the key-item refusal is said; otherwise nothing is said. After, nothing is said either way | Reword the row so |
| A23 | 6.3 | "When the passage cannot be written the page reads as it does today" holds for a pack drop. For a thing in hand set down, today the stand-in makes a line from its row; after, the page shows "Left lying here: <name>." and then a plain line | Name it as a difference |
| A24 | 4.3 | The exact path also refuses a good that is no longer in the data, and gear whose quantity is not one. Today's default path drops such gear whole and fails outright on such a good (so R_B4B5's "drops both" was wrong for the good; FACTS 1 runs both); the mover would raise for both | Applied in section 4.3. Whether the gear case is a fault is the owner's |
| A25 | 6.5 | No row pins: more asked than held; gear asked for with a count above one; "I drop my sword" once the whole-line question is ruled | Add the three rows |
| A26 | 5, `earlier` | `ws.line_ops` also holds the world's own operations, under the same actor, and is emptied at every input, commands included | `earlier` reads only the player's own steps: operations whose kind begins "action:" |
| A27 | 5 | In B5 the parts of `bind` that read the line's earlier moves cannot fire in play: `drop` credits the ground and loose things, and `drop` and `discard` bind among hand, pack and key | **I recommend** `earlier` and the handed-on rule land with `pick_up`, the first kind that can use them, and B4 is `bind` by name and the handler's shape. The owner's to confirm (R_B4B5's question 4) |

**`R_B4B5`.** No must-fix for B4 or B5: "I found nothing that would stop a competent builder or lead them to build
the wrong thing." It walked every case of `drop` and `discard` against today's code and found each to match today
or to be named in 6.3, but for two it adds (A22, A23). Its eight should-fixes and one of its design concerns are
amendments A19 to A27 above.

**`R_B2B3`.** The owner asked for one more blind read of B2 and B3 ("Yes have b2 and b3 one more blind read").
B2: no must-fix. It walked the changed closure against the real one and found the order kept, the mark taken only
by a `ledger` line, the recovery replaying the line once, and no reader of rows that the table of five misses.
B3: one must-fix. The text put the mover's four lines in `data/rules/told.yaml`, one line each, and
`told_661_test` fails any kind there with fewer than three. Doc 72a's first check had noticed those keys held one
line each and judged it harmless because the startup check passes; the test does not.

**What was done after `R_B2B3`, in section 4 only.** Sections 3, 5 and 6 are as their readers passed them.

- The four lines live with the pairs in `data/rules/moves.yaml`, as plain strings, the way today's line lives in
  its handler. `told.yaml` is not touched. A startup check of the new file is named (`holding.problems()`).
- The check for a pair with no branch is moved up beside the table look-up, and made at startup as well.
- The wording on gear with a count above one, and on what else the exact path refuses, is made to say what the
  code does. The check of meaning says what is counted for the hand and for loose things.
- The script raises where the document raises. Its output is unchanged.

**`FC_E`** then checked those lines. One sentence was false, in two places: that today's default path "drops" a lot
whose good is gone from the game's data. It fails with an error. I had taken the sentence from a reader's report
without a second look. It is corrected, and the script now runs both cases it concerns (FACTS 1). Three of its
near-misses were applied with it: a noun put back, the startup check given the rows and one named list of pairs
that `move` reads too, and a line allowed to name only the facts its own pair passes.

`R_B2B3`'s three should-fixes for B2 are held back as amendments A28 to A30, so that B2 stays the text it was read
at:

| | Where | What is off | The amendment |
|---|---|---|---|
| A28 | 3.2, `result` | The comment on `fields` is garbled, and what happens when both `line` and `note` are given is not said | A kind that is not one of the ledger's raises, as in `ledger.add`; giving both `line` and `note` raises `ValueError` |
| A29 | 3.4, row 3 | The row with a `waited` entry does not say how to get one | A later step calls `ws.flush()` inside its own operation, with nothing said before it, and then narrates |
| A30 | 3.4 | No row pins a single action whose narration is told at once: a result line said after it comes after it | Add the row |
| A31 | 3.2, the readers | In `engine/outcome_prose.py` the second place builds a new dict from the row | The condition tests the row, not the dict built from it |
| A32 | 4.1, `PAIRS` | "{what} for all": the branch for a loose good taken into the pack never asks for a line, so a line written on that row would pass the startup check and never be shown `[FC_F]` | That pair passes no fact, and its line must be "" |
| A33 | 4.3 | "The exact path refuses" a lot whose good is gone: `take_lots` can fail on such a lot before the exact take, where it asks whether another lot is like it `[FC_F]` | Say that the move fails on such a lot, wherever it is first asked |
| A34 | 4.5, the `save` row | The test as described cannot fail: with one character in the save, a plain save writes the same row `[R_B3]` | Stand a second character beside the first (`simlib.stood_beside`), give it a saved row of its own, and move a thing into its pack: its row changes and the first character's does not |
| A35 | 4.1, `holding.problems` | It does not catch a pair of `PAIRS` with no row in the file, or a pair given twice | Add both faults |
| A36 | 4, header | `move` reads `ref.owner` and `ref.place`. Doc 72a's own text has a `Ref` without them; they come from its amendment A21 and from section 2 here | If B1 was built without them, B3 adds `owner` and `place` to `Ref` as section 2 gives them, and makes `same_lot` compare them |
| A37 | 4.2, `take_lots` | A lot with a quantity below one among the others makes the exact take refuse after earlier lots were taken; and a count below one gives nothing, which reads as "gone" | Leave lots with a quantity below one out of `others`; a count below one raises `ValueError` |
| A38 | 2, `Transfer` | Its fields are tuples and the pseudocode passes lists | They are made tuples when the `Transfer` is built |
| A39 | 4.1 | How the file is loaded is not said | Through `core/yamlio.safe_load` at import, as `engine/told.py` loads its file, and kept as plain dicts (two tests fail a game module that does otherwise). The dash check is `engine/told.py`'s own kind of check, written in `holding`, since `holding` cannot import `data_check` |
| A40 | 4.5 | No row pins: a `Ref` whose owner is someone else is refused; reach "none"; a loose thing that is not a good is refused by the pack pair (a raw material is one such); the plain case of a loose good taken into the pack | Add the four rows |

**`R_B3`.** No must-fix: "I found nothing that would stop a competent builder, lead them to build wrong code, or
turn an existing test red without the specification saying what to do." It walked the five branches against the
functions they call and found no wrong debit, no unit lost or made and no line left unfilled, and it went through
the existing tests and checks the additions touch. Its six should-fixes and the behaviours it found unpinned are
amendments A34 to A40.

It also raised things that are not amendments to this build. The ground can already hold two entries under one id
(today's drops leave them), and a `Ref` cannot tell them apart; a fresh id for every ground entry would end that,
and it is put to the owner. A thing set down at a place already at its cap for loose things can be tidied away at
once by today's `objects.drop`. And each pair is kept in step by hand in three places.

## The rehearsal: the pseudocode run

The owner, 2026-12-03, before handing the plan to a reviewer: "I want you to go through and double check your pseudo
code for accuracy". Every check above was a reading. This one ran it. The pseudocode of docs 72a and 72b was typed out
as code in a scratch copy of the tree, with every amendment applied, and played against the game's real functions by
seven scripts; the same forty drop and discard scenarios were played on today's code and compared. The record is
`RUN.md`, and the code as it ran is `RUN_CODE.md`, both in this folder. No file of the project was changed.

| What ran | Checks | Failed |
|---|---|---|
| The records, `reach`, and the five branches of `move` on a real save | 46 | 0 |
| `result`, the changed closure, the stand-in, the recovery at load, `bind`, the new `on_drop` and `on_discard`, trace 1, all through typed lines | 36 | 0 |
| The rows of 3.4, 5.2 and 6.5 not played by the script above | 13 | 0 |
| Doc 72a's `reach`: it changes nothing, and it reads the character named | 7 | 0 |
| Forty scenarios on today's code and on the scratch build | 11 the same, 29 differ | 2 differences not named, 1 statement about today's code wrong |
| Twenty-four of the project's own tests, the ones the documents make claims about, on both copies | 23 pass on today's code, 19 on the scratch build | 1 sentence of 6.4 wrong (A49); 1 fails on today's code too, for a reason that is not the plan's |

**What it found.** No block of pseudocode was wrong: each ran as written with the amendments applied, and did what
its section says. Four places had to be made exact to run (A41 to A44). The table of differences in 6.3 holds, with
two additions (A46, A47) and one correction to how today's code is described (A45). A47 bears on a decision that is
the owner's: how a whole typed line is matched.

**Its write-up was fact-checked** (`FC_RUN`): no false statement in the changed or added lines; it counted the checks
and compared all forty rows of the scenario table with the two dumps. One of its two near-misses is applied in doc
72 (a sentence that named four corrected lines where there were more).

**The project's own tests.** A first request to run them in the scratch copy was refused by the permission system,
and I did not go around it. The owner then said "Yes, run them". Twenty-four test files were run on both copies.
Every claim the documents make of them held, but for one sentence (A49). The four that fail only on the scratch
build are the four the documents tell a builder to attend to: `actor_632` (its count falls from 792 to 789),
`line_patterns_648` (one new place, `engine/holding.py` line 31, wants a line in `RAISED`), and `budget_data_459`
and `isolation_456` (the data key, until the re-stamp). The tests that pin the held output and the three that play
a drop or a discard pass unchanged.

One fails on today's code as well, and is not about the plan. `imports_514` found the old model server named in
eight lines of the branch, seven of them in documents (two in doc 72a's folder) and one in a tool's file. At the
owner's word the seven document lines were reworded, and the test now fails on the tool's one line alone, which is
the owner's to settle. `row_keys_622` could not run until the owner installed the `cryptography` package the
branch asks for; it then passed on both copies, so A39's claim of it is run and not only read. `RUN.md` has the
table.

| | Where | What is off | The amendment |
|---|---|---|---|
| A41 | 2, `Ref` | "Two Refs are equal when owner, store, place and id are equal" is true only if `name`, `extra`, `n` and `slot` are left out of comparing as `thing` is; the text leaves out only `thing` `[RUN]` | All five are left out of comparing and hashing |
| A42 | 2, `Transfer` | Its `things` and `rows` hold records that cannot be hashed (a row is a dict) `[RUN]` | They are left out of comparing and hashing, as `Ref.thing` is |
| A43 | 4.2, `like` | What a reach other than "none", "same" and "like" does is not said `[RUN]` | It raises `ValueError` |
| A44 | 4.1 | The shape of `data/rules/moves.yaml` is not given `[RUN]` | One key, `moves`, holding a list of rows, each `{from, to, line}` |
| A45 | 6.1, steps 3 and 5, and `on_discard` | "A thing in hand named in full" is `carried_named`'s own description and not what it does. It accepts a thing in hand when every word said is a word of its name: "the ladder" and "the rope" both name a rope ladder in hand today `[RUN: S08, S09]` | Say so. "Loosely" (step 5) is a phrase with a word the name lacks |
| A46 | 6.3 | One difference in the model's prompts is not listed: for a drop from lots of different origin the narrator is told each ("venison x3 and venison x2"), where today it is told five of one `[RUN: S03]` | Add the row |
| A47 | 6.3, "Which thing is meant"; 10, item 6 | "'I drop my sword' drops a longsword today" holds only when no punctuation follows the word. Today's finders split a line at spaces and keep a full stop or comma on the word before it. So "I drop my sword." is refused today as well as after, and "I drop the torch." is refused today and drops the torch after `[RUN: S16a, S16c, S16d]` | Name both: the loss from matching a whole line strictly is smaller than the text says, and there is one more fix. Doc 72a's A23 says the same of its sections 3.1 and 4 |
| A49 | 6.4, first point | "This build lowers `scenes/inventory_actions.py`": it does not. No file's count in `line_patterns_648_test` falls, because the searches the old `on_drop` reached are in files other handlers still reach. The build raises `engine/holding.py` by one place (the search in `words`) `[RUN: the test, run]` | Say that one line is added to `RAISED` for `engine/holding.py`, and no number is lowered |
| A48 | 10, item 1; A36 | Both ask whether a reference carries its owner and its place | **The owner, 2026-12-03: "Yes a reference should carry its owner and place."** B1 is built with them (doc 72a's A21), and A36 is not needed |

Noted, and not an amendment: `engine/reach.py` exists and is about another thing (what a speaker can lay hands on).
The new `holding.reach` does not clash with it, but the two share a name.

## The text is frozen from here

- `72b_b2_to_b5_amended.md`, sha256 `47c4b8f5fac9936080d0f931c2823e66747e2d20c93fcd599f01212c901162d7`
- `72b_b2_to_b5_amended/FACTS.md`, sha256 `d4fb66058a793c68c9e8d340bd94547c4957b6bff61902ab5126d506fa6dd663`

The rehearsal changed neither file.

## Where it stands

**The bar is met for all four builds.** For each, a fact check found no false statement in its text, and then a
fresh reader who had seen nothing of the project found no must-fix, on text not edited between the two:

| Build | Its last clean fact check | Its reader with no must-fix |
|---|---|---|
| B2 | `FC_D` | `R_B2B3` |
| B3 | `FC_F`, on the lines corrected after `FC_E` | `R_B3` |
| B4 | `FC_D` | `R_B4B5` |
| B5 | `FC_D` | `R_B4B5` |

Three things said plainly. Section 4 (B3) was edited after B2, B4 and B5 were read; those three do not call
anything that changed in it but the mover's line, whose words are the same. Every verdict was "buildable with small
fixes", none "as written": forty numbered amendments stand above (A10 to A49), and a builder reads them with
the text. And section 10 of the document holds what is the owner's to decide; two of those are wanted before B4 is
built (how a whole typed line is matched, and A27). Item 1 of that section is answered (A48).

What has not been done: nothing is built. The pseudocode has now been run, in a scratch copy, on a real save and
through typed lines (the rehearsal above), and twenty-four of the project's own tests have been run against it. The
rest of the suite has not, the fence has not been written as the rule it will be, and the kept recordings have not
been replayed.
