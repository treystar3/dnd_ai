# The checks of doc 72a

Kept apart from the document so that it is not edited to record them. Each fact check was made by a fresh
`plan-reader` helper with the code open (Sonnet, by the project's rule for helpers that only read). Each build reader
was a fresh Opus helper told not to read this file or the fact checks. Every report is in this folder.

The bar (the owner, 2026-12-03): a fact check that finds no false claim, then one fresh reader who finds no must-fix,
both on text not edited since. After that the text is frozen, and changes are numbered amendments.

## The fact checks

| Check | What it read | The script's output made again | Right | Close | Wrong | Not checkable |
|---|---|---|---|---|---|---|
| `FC_B1` | The first text, whole | The same, line for line | 20 | 15 | 4 | 1 |
| `FC_B1b` | The text after the first corrections: every changed line, and the script against the pseudocode | The same | 32 | 15 | 3 | 1 |
| `FC_B1c` | The text after the second corrections: every changed line, and one pass for sections that disagree | The same | 33 | 8 | 1, in this file and not in the document | 1 |
| `FC_B1d` | The text after the first build reader's amendments: every changed line, and whether each of the reader's points is answered | The same | 38 | 9 | 1, a status sentence left stale by the changes | 1 |

## The build readers

| Reader | What it read | Verdict | Must-fix |
|---|---|---|---|
| `R1` | The text `FC_B1c` passed (sha256 `086546c8...`) | Buildable with small fixes: the module, the tests and the fence can be built; the comparison tool cannot | 1 |
| `R2` | The text `FC_B1d` passed, less one stale sentence (sha256 `57bea15a...`) | Buildable with small fixes | None |

## What each found wrong, and what was done

**`FC_B1`.**

- A possessive's "s" was counted as a word, so "the seer's cowl" picked an archmage's raiment (counted twice in the
  report). A word of one letter is now dropped; the case is in FACTS 8.
- A sentence said `targets.targets_for` lists a shop's wares. It does not. Corrected.
- A pointer to a note that was not there. Removed.

Among its fifteen near-misses were four that changed the design: a titled item lost to a plain one (the title is now
kept out of the name); two stacks of one thing were reported as a tie (now left out of `also`); `ws.can_store` is not
a pure read (then said; the box has since left the build); the census missed `inventory.pick_up` (now counted, 57).

**`FC_B1b`.**

- A stack could be listed twice in `also` when the best pick was a different thing. `also` is now checked against
  everything already in it; the case is in FACTS 8.
- "Five small functions": there are six. Corrected.
- My account of the first check miscounted its findings. It is replaced by this file.

Among its fifteen near-misses, one changed the design and five more changed wording or tests. The one: `whole_words`
gives up more than one case. A short word that is only the end of a longer name ("sword" for a longsword) finds
nothing under it. That is measured (FACTS 10) and put to the owner (section 9, item 3).

**`FC_B1c`.** Its answer to "is any statement in the changed lines false?" was no. Its one wrong finding was a
sentence of this file. Its seven near-misses were held back as amendments A1 to A7, so that the reader would read the
text the check passed.

**`R1`.** One must-fix: the comparison tool could not be built from the text (no recordings named, no way to stand
at a turn but a replay that writes a save, no table from each kind of action to its stores and finder order). Seven
should-fixes and five design concerns, all of them facts about the code. What was done, each as the reader proposed
unless said:

- The tool is out of B1. Section 5 says what it needs and that it is made in the first build that moves a handler.
- `reach` takes `actor_id`, the name `acting_character_630_test` looks for.
- A second character is tested now, with `simlib.stood_beside`. The document had said that must wait; it need not.
- The fence holds the count equal, not only capped.
- The plural rule of the second test row is written out.
- `words` drops a word whose key is one of the small words, so "picks" goes as "pick" does. Measured, FACTS 8.
- The "changes nothing" row also compares the player's record in memory.
- `ValueError`, frozen records, and how test files are named are said.
- The item box is out of `reach`. The reader proposed building the box check anew from the player's record; that
  would be a second copy of `can_store`'s rule, so the box waits for the build that gives that function a character.
- `Ref.thing` is said to be for reading; a worn thing's `Ref` carries its slot; two pieces of gear alike in all but
  their id are no tie (`inventory.alike`); the five `unambiguous` places are named as a difference to rule later.
- A1 to A7 were applied in the same edit.

**`FC_B1d`.** Its answer to "is any statement in the changed lines false?" was no, and it found each of the
reader's thirteen points answered, twelve soundly as proposed and one (the box) soundly in a different way. Its one
wrong finding was a status sentence in section 10 that the changes had left stale; that sentence is deleted, and
nothing else in the document was touched after the check.

**`R2`.** No must-fix: "Nothing below would stop a competent builder or lead them to build the wrong thing." It
found every function and field the document names to exist as described, and the pseudocode and the script to agree
line for line. Six should-fixes and six design concerns, held as amendments A17 to A22 below, with two it shares
with `FC_B1d` (the test files' number, the plural rule's wording).

## The text is frozen from here

- `72a_b1_one_resolver.md`, sha256 `57bea15a2322e3a055e17304407f5b70adcda7d0ccd71e33e8bd4ddbc7bcb6fd`
- `72a_b1_one_resolver/FACTS.md`, sha256 `81968dfbedc2104cdfc12d52ac339294cf8970c02905d09b5173f0c1354cbbbf`

It is the text `FC_B1d` read, less the one stale sentence, and the text `R2` read. It is not edited again. A builder
reads it together with the numbered amendments below.

## Numbered amendments to the frozen text

A8 to A16 are `FC_B1d`'s near-misses; A17 to A22 are `R2`'s; A23 and A24 come from the rehearsal of 2026-12-03 (see the
end of this file), and A25 from the follow-up builder review of the same day. None corrects a false statement.

**For a builder: the ones that change what is built.** `Ref`: A19, A21 and A25. The tests of `reach`: A17 and A18.
A test for `stem`: A22. The fence test's name: A15. The rest change a sentence only. `docs/design/72c_build_sheet.md`
has B1 with these in it.

| | Where | What is off | The amendment |
|---|---|---|---|
| A8 | 2 | "Test files are named as the project names them: a name, the feature's number": 451 of 948 test files carry a number | Say "as the newer ones are named" |
| A9 | 0.1, item 1 | "two records:" is followed by a list of three things, which reads as if they were the records | Name the records: `Ref` and `Found` |
| A10 | 3.1 | The item box lands "with the `store` kind, where the box is first needed": in doc 72, 3.7, `store` reads the pack and key items; the first kind that lists the box is `retrieve` | Say "with the `store` and `retrieve` kinds" |
| A11 | 3.1 | `Ref.thing`: things in hand are fresh copies too, and are not named with the ground and loose things | Add "things in hand" |
| A12 | 5 | "Only `drop`'s is written down": doc 72, 3.7, gives the stores for `store`, `retrieve` and `pick_up`; only `drop`'s finder order is written down | Say "only `drop`'s finder order" |
| A13 | 6 | The plural rule: the script leaves out a name whose part before " of " ends in "s"; the text says a name that ends in "s". Both leave out the same 17 | Say "whose part before \" of \" already ends in s" |
| A14 | 10 | "Measuring changed the design ... four more after the fresh reader": two of the four (the box, the parameter's name) came from the reader's reading, not from measuring | Say "the checks and the reader changed the design" |
| A15 | 2 | The fence test is called `finder_census_test` in section 7 and given no number | Its name takes the feature's number when the build starts |
| A16 | 2 | That no count of `line_patterns_648_test` moves in B1 is an expectation, not checked | Already marked as one; the builder runs the test |
| A17 | 6, the second-character row | `simlib.stood_beside` copies the first character's record whole, so the copy starts with the first one's worn things and key items under the same ids; and the text does not say how to put things at the other place | The test empties the copy's `equipment` and `key_items` and gives it its own; it puts a ground item and a loose thing at the other place inside `ws.operation`, with `inventory.leave_on_ground` and `store.save_place`, and with `objects.make`, as `acting_character_630_test` does |
| A18 | 6, the "changes nothing" row | It can pass with nothing to tidy | Before the digest is taken the place holds a ground item older than `ground_days` and a loose thing that has faded |
| A19 | 3, `Ref` and `Found` | "A frozen record" does not say how two are compared; `thing` cannot be hashed | A frozen dataclass; `thing` is left out of comparing and hashing; `also` is a tuple |
| A20 | 1 and 8 | `objects.find` is said to read a thing's "description"; the field is `data["what"]` | Name the field |
| A21 | 3, `Ref` | A `Ref` does not say whose store it is, or which place: "pack" and an id do not name the character, nor "ground" and an id the place. With several players that is not enough, and `same_lot` would take two characters' torches for one lot | `Ref` gains `owner` (the `actor_id`; "" for the ground and for loose things, as doc 72b section 2 gives it) and `place` (the place id, for ground and loose things; else ""), and `same_lot` compares both. **Confirmed by the owner, 2026-12-03: "Yes a reference should carry its owner and place."** B1 is built with it |
| A23 | 3.1, 4 and 9, item 3 | "'I drop my sword' finds a longsword today" was measured on the words with no punctuation. A typed line often ends in a full stop. Today's finders split a line at spaces and keep the stop on the last word, so "I drop my sword." finds nothing today, and so does "I drop the torch."; the rule reads runs of letters and is not touched by punctuation `[RUN: S16a, S16c, S16d]` | Say so beside the two losses of section 4: they are losses only for a line with no punctuation after the word, and the rule mends the other case. It bears on item 3 of section 9 |
| A24 | 1 | The counts for today's `inventory.find` (188 of 190, 165 of 173) are for a pack whose base items are named by their base. On the same 190 things made by the game's own functions ("copper longsword") today's finder picks 186 and 163; the rule picks 190 and 173 on both `[RUN: script 7]` | Say that today's count moves with how the pack is named |
| A25 | 3, `Ref` | A19 says `thing` is left out of comparing. Doc 72b's A41 found that is not enough for what both documents say of a `Ref`: two are equal when owner, store, place and id are equal `[RUN]` | `name`, `extra`, `n`, `thing` and `slot` are all left out of comparing and hashing. The record as it stands is in `docs/design/72c_build_sheet.md`, section 2 |
| A22 | 6 | The "-ve" rule gives common verbs new keys ("give" becomes "gif"). None is inside a name today | A test: the key of every verb the game's kinds of action answer to is not a name word's key, nor inside one |

## Where it stands

**The bar is met for this text, with two things said plainly.** One sentence was deleted between the last fact
check and the second reader, and nothing was added. And "no must-fix" is not "no fixes": fifteen amendments stand
above, one of which (A21) the owner has since confirmed. (Eighteen with A23, A24 and A25.)

What has not been done: nothing is built, and the owner has not approved the build.

**The rehearsal of 2026-12-03** (`72b_b2_to_b5_amended/RUN.md`). Section 3 was typed out as code a second time, with A19
and A21 in, in a scratch copy of the tree, and run: `reach` on a real save for all six stores, for a second character
standing elsewhere, and with an old ground item and a faded thing there (the save's digest is unchanged); and
`resolve` under real handlers and on a pack of gear named as the game names it. Each block of section 3 ran as
written on the cases played.
It gave amendments A23 and A24, and confirmed the count of the two tables of section 1 for the rule. The existing
tests section 2 names were then run on the scratch build, at the owner's word: `owned_state_633`,
`acting_character_630`, `determinism_439`, `channel_580` and `built_check_775` pass. `line_patterns_648` fails for
one place only, the search in `words`, which is reached because doc 72b's handler hands it the typed line; B1 alone
hands it nothing, so A16 stands as an expectation. `imports_514` passes its import checks and fails one other check
on today's code too, for a reason that is not this build's (`RUN.md`): the branch named the old model server in
eight lines. Two of them were in this folder, one in `FC_B1.md` and one in `FC_B1b.md`, where each report described
that test. At the owner's word they are reworded ("the old client"), so those two reports differ from what their
checkers wrote by those words. The frozen text is unchanged (sha256 `57bea15a...`).

Noted by `R2` for later builds, and not amendments to this one: `ws.minutes` is the scene's clock, the one read in
`reach` that is not through the character named; `reach` reads the ground from the save, which is right only while
a handler loads, changes and saves a place in one go; `equipment.find` takes a number for a pack item and `resolve`
drops digits, so the equip kinds are not a straight swap; `stem` leans on `inventory._stem`, which others use too.
