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

## Where it stands

The fact-check half of the bar is met for this text. A further build reader's verdict on B4 and B5 is recorded below
when it is done.
