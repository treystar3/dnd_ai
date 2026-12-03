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

## The text is frozen from here

- `72b_b2_to_b5_amended.md`, sha256 `eace219ddb569766c3c45f38e980228a3fd15ef1b8c887df0f02a27189df550c`
- `72b_b2_to_b5_amended/FACTS.md`, sha256 `35824ed57ac3d106d6d24d76c9a8427f39d9cd6f87a8a15abd6098bee77888a1`

## Numbered amendments to the frozen text

`FC_C`'s near-misses. None corrects a false statement.

| | Where | What is off | The amendment |
|---|---|---|---|
| A1 | 1 | Of the four callers that pass `exact=True`, two pass it only for lots handed back by an earlier step (using an item, reading a tome); two always do | Say so |
| A2 | 4.3 | "`acting_character_630_test` fails it": that test flags reads of the scene's player, place and acting id, and would not flag a call of `ws.pack_slots()` | Say that the test of 4.5 that reads `move`'s source is what holds it |
| A3 | 4.3 | "A drop of more than is held ... says so": only the `Transfer` says so (`status` "part", `why` "short"); the player reads what was dropped | Say "the `Transfer` says so" |
| A4 | 6.2, 6.3 | The branch for a trial path's choice (`_material_object`) differs from today in two ways not listed: today the key-item refusal runs before it, and a marked thing that is not carried is passed over in silence; after, no key check runs on that branch and it says "You aren't carrying that." | List both in 6.3 |
| A5 | 6.2 | `cap_first` is used and not said to exist | It is `engine/names.py`'s, as `on_drop` uses it today |
| A6 | 5 | "r is in just" compares a `Ref` with a set of tuples | Write "the (owner, store, place, id) of r is in just" |
| A7 | 5.1, 7 | "by owner, store, place and id": `move` looks the thing up by store, place and id among what that character can reach, and checks the owner separately | Say so |
| A8 | 5 | The handler shape reads `status == "none"` as "it has gone". For the pick-up pairs "none" can also be heavy, full or no room | The shape reads `t.why`; a kind with those pairs says what it does for each |
| A9 | 3.2 | `result` given a field named `kind` or `facts` raises; not said | Say so |

## Where it stands

The fact-check half of the bar is met for this text. The build readers' half is recorded below when it is done.
