# The rehearsal: the pseudocode of docs 72a and 72b, run

**What this is.** The owner's word of 2026-12-03, before handing the plan to a reviewer: "I want you to go through and
double check your pseudo code for accuracy". Seven blind readers and ten fact checks had read the pseudocode of the
two documents against the code. None had run it. So I typed it out as code, with every numbered amendment applied,
and ran it against the game's real functions.

**What it is not.** It is not the build. It has no tests of its own in `tools/sim`, no fence, no feature number, and
nobody has reviewed it against `GOALS.md`. It was made to find where the pseudocode is wrong, and it is thrown away.
`RUN_CODE.md`, beside this file, keeps the code as it ran so that a reviewer can see exactly what was checked.

## How it was done

- Two copies of commit `7917f51` were made outside the repository with `git archive`, in a scratch folder. No file of
  the project was changed, and nothing was run in the worktree or in the main folder.
- One copy was left as it is: "today".
- In the other, "after", the pseudocode was typed out: `engine/holding.py` (doc 72a section 3 with its A19 and A21, and
  doc 72b sections 2, 4 and 5), `engine/results.py` (3.2), `data/rules/moves.yaml` (4.1), and the edits to seven
  existing files that sections 3, 4 and 6 name. `RUN_CODE.md` has all of it, edit by edit.
- Seven scripts then played it. They use the project's own test harness (`simlib`): a real save, a real scene, real
  operations and typed lines, with the harness's stand-in for the model. No model, no server and no card was used.
- The same forty drop and discard scenarios were played on both copies and compared (script 3).
- Then, at the owner's word ("Yes, run them"), the 24 of the project's own tests that the documents make claims about
  were run on both copies with the project's runner (`tools/run_suite.py --only ...`). Each copy was first made a git
  folder of its own (`git init`), because nine of those tests list the game's files with `git ls-files`.

## What ran

| | Script | What it plays | Checks | Failed |
|---|---|---|---|---|
| 1 | `r1_mover.py` | Sections 2 and 4: the records, `reach`, and all five branches of `move` on a real save | 46 | 0 |
| 2 | `r2_page.py` | Sections 3, 5, 6 and 7 through typed lines: `result`, the changed closure, the stand-in, the recovery at load, `bind`, the new `on_drop` and `on_discard`, trace 1 | 36 | 0 |
| 3 | `r3_scenarios.py` | Forty scenarios on today's copy and on the other, compared | 40 on each | see below |
| 4 | `r4_binding.py` | The rows of 3.4, 5.2 and 6.5 not played by script 2 | 13 | 0 |
| 5 | `r5_fence.py` | The fence of doc 72 written as a scan, over both copies | a count | see below |
| 6 | `r6_reach.py` | Doc 72a section 6: `reach` changes nothing, and reads the character named | 7 | 0 |
| 7 | `r7_names.py` | Doc 72a's two headline counts, on a pack of gear named as the game names it | a count | see below |

## What it showed

**1. No block of pseudocode was wrong.** Every function of docs 72a and 72b ran as written once the numbered
amendments were applied, and did what its section says `[measured: scripts 1, 2, 4, 6]`. That covers what had only been
read before: the operation around a move, the rows and their lines, saving to the named character's row, the change
to the code that holds the turn's output, the five readers that skip a shown row, the recovery at load, and binding
against a line's earlier steps.

**2. Four places where the text had to be made exact to run.** None changed what the code does. They are amendments
A41 to A44 in `CHECKS.md`: which fields of a `Ref` are compared; that a `Transfer`'s records are left out of hashing;
what an unknown reach does; the shape of the new data file.

**3. Trace 1 is measured now** `[measured: script 2]`. "I drop two torches, then pick it back up" was played as one
typed line of two steps. Step 1 took two from stack A as a new lot and showed "Left here: torch x2. Items left behind
vanish after 3 days." Step 2 was bound to that lot as "handed on", the pack took both on stack A, and the row named
stack A. The pack ended as A x3 and B x3 and the ground bare. Both engine lines were shown ahead of the line's one
passage. `pick_up` is not moved by these builds, so step 2 was a handler written in the shape of section 5.

**4. The table of differences (6.3) holds, with two additions and one correction** `[measured: script 3]`. Of forty
scenarios, 11 came out the same on both copies and 29 differed. Every difference is one the documents
name, but for these:

- **Not listed: what the narrator is told of a drop from lots of different origin.** Today "venison x5"; after,
  "venison x3 and venison x2". It follows from rows 4 and 8, and is amendment A46.
- **Not listed, and it bears on a decision of the owner's: punctuation in a whole typed line.** When the reader names
  no thing, today's finder splits the line at spaces and keeps a full stop or a comma on the word before it. So "I
  drop the torch." finds nothing today and is refused; after, the torch is dropped. And "I drop my sword." is refused
  today as well as after: the loss that docs 72a and 72b give for matching a whole line strictly is real only for a
  line with no punctuation after the word ("I drop my sword" with no full stop drops the longsword today). Amendment
  A47 here, and A23 of doc 72a.
- **A correction: `carried_named`.** Section 6.1 says it finds "a thing in hand named in full". That is the
  function's own description, and not what it does: it accepts a thing in hand when every word said is a word of its
  name. So "the ladder" and "the rope" both name a rope ladder in hand today. Amendment A45.

**5. Two cases the documents had walked by hand are measured** `[measured: script 3, S14 and S15]`. A name that fits a
key item and a thing in hand equally: refused as a key item today, the thing in hand set down after. A name that fits
a key item better than a pack item ("the silver amulet", with silverleaf in the pack): today the silverleaf is
dropped; after, it is refused as a key item.

**6. The fence's rule is well defined, and its first run is counted** `[measured: script 5]`. Written as a scan from
the text of doc 72, on today's copy it finds 50 calls of the stores' writing functions in 21 files and 18 direct
writes to a character's lists in 9 files: 50 exemptions by file and function. I looked for writes its wording would
miss (a `del` of an item, `update`, an augmented assignment) and found none in the tree. On the other copy `on_drop`
and `drop_object` are gone from the list, as 6.4 says. Doc 72 gave "30 calls of six of those functions" and "21
direct writes in 12 files". The first agrees with the scan. The second is the scan's 18 and three more in the test
harness (`simbot.py`, `simlib.py`), which the fence does not scan; I count 11 files, not 12, eight of them in
`engine/` and `scenes/` as doc 72 says.

**7. Doc 72a's rule on gear named as the game names it** `[measured: script 7]`. Doc 72a's pack named each base item
by its base ("longsword"). On a pack of the same 190 things made by the game's own functions ("copper longsword"),
the rule still picks 190 of 190 names and 173 of 173 plurals. Today's `inventory.find` picks 186 and 163 there, where
doc 72a's pack gave 188 and 165: today's count moves with how the pack is named, and the rule's does not.

## The forty scenarios

"(passage)" is a line in the narrator's voice: a passage, or the line that opens a recovery at load. A page that reads
the same can still differ in the record ("rows"). One note about the town's guild, shown on the first turn of both
copies, is left out. S19a shows nothing because the game was closed there; S19b is the load that follows.

| Scenario | Today's page | The page after | Compared | Where the documents name it |
|---|---|---|---|---|
| S01 drop one torch of two stacks | Left here: torch. Items left behind vanish after 3 days.; (passage) | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S02 drop five torches from two stacks | You aren't carrying that. | Left here: torch x5. Items left behind vanish after 3 days.; (passage) | differs in: what the narrator is told, ground, pack, page, rows | doc 72a section 4: a plural now finds its thing ("torches"). With the name "torch" the two agree (S02b) |
| S02b drop five of 'torch' from two stacks | Left here: torch x5. Items left behind vanish after 3 days.; (passage) | Left here: torch x5. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S03 drop five venison of two origins | Left here: venison x5. Items left behind vanish after 3 days.; (passage) | Left here: venison x3. Items left behind vanish after 3 days.; Left here: venison x2. Items left behind vanish after 3 days.; (passage) | differs in: what the narrator is told, ground, page, rows | 6.3 rows 4, 5 and 8. **Not listed:** the narrator is told each lot (amendment A46) |
| S04 drop five when three are held | You aren't carrying that. | Left here: torch x3. Items left behind vanish after 3 days.; (passage) | differs in: what the narrator is told, ground, pack, page, rows | doc 72a section 4: the plural. With the name "torch" the two agree (S04b) |
| S04b drop five of 'torch' when three are held | Left here: torch x3. Items left behind vanish after 3 days.; (passage) | Left here: torch x3. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S04c a count of nothing | Left here: torch. Items left behind vanish after 3 days.; (passage) | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S05 drop a key item | Silver amulet is a key item. You can't drop it. | Silver amulet is a key item. You can't drop it. | the same |  |
| S06 drop a thing not carried | You aren't carrying that. | You aren't carrying that. | the same |  |
| S07 drop the rope ladder: in hand, with a rope in the pack | (passage) | Left lying here: the rope ladder.; (passage) | differs in: page, rows | 6.3 rows 2 and 6 |
| S08 drop the rope: a rope ladder in hand, a rope in the pack | (passage) | Left here: rope. Items left behind vanish after 3 days.; (passage) | differs in: what the narrator is told, ground, hand, lying, pack, page, rows | doc 72a section 4, first row; 6.3 "Which thing is meant" |
| S09 drop the ladder: in hand, named loosely | (passage) | Left lying here: the rope ladder.; (passage) | differs in: page, rows | 6.3 rows 2 and 6 |
| S10 look, then drop a torch | (passage); Left here: torch. Items left behind vanish after 3 days. | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: page, rows | 6.3 rows 1 and 5 |
| S11a discard a torch | Left here: torch. Items left behind vanish after 3 days.; (passage) | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S11b discard a thing not held | You don't have that. | You don't have that. | the same |  |
| S11c discard a key item | Silver amulet is a key item. Discard it for good? (y/n) | Silver amulet is a key item. Discard it for good? (y/n) | the same |  |
| S11d ...answered no | Kept. | Kept. | the same |  |
| S12a discard the ladder: in hand, loosely, no pack match | (passage) | Left lying here: the rope ladder.; (passage) | differs in: page, rows | 6.3 rows 2 and 6 |
| S12b discard the rope: a rope ladder in hand, a rope in the pack | (passage) | Left here: rope. Items left behind vanish after 3 days.; (passage) | differs in: what the narrator is told, ground, hand, lying, pack, page, rows | doc 72a section 4, first row; 6.3 on `discard` |
| S12c discard the rope ladder: in hand in full, a rope in the pack | (passage) | Left lying here: the rope ladder.; (passage) | differs in: page, rows | 6.3 rows 2 and 6 |
| S13a pack drop, the passage cannot be written | Left here: torch. Items left behind vanish after 3 days.; (passage) | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5. The page is the same, as 6.3 says |
| S13b hand drop, the passage cannot be written | You leave the rope ladder where it is. | Left lying here: the rope ladder.; You manage it. | differs in: page, rows | amendment A23 |
| S14 a name that fits a key item and a thing in hand equally | Brass key is a key item. You can't drop it. | Left lying here: the brass lamp.; (passage) | differs in: what the narrator is told, hand, lying, page, rows | 6.3 "Which thing is meant": walked by hand before, measured now |
| S15 a name that fits a key item better than a pack item | Left here: silverleaf. Items left behind vanish after 3 days.; (passage) | Silver amulet is a key item. You can't drop it. | differs in: what the narrator is told, ground, pack, page, rows | 6.3 "Which thing is meant": walked by hand before, measured now |
| S16a the whole line, no item named: I drop my sword | You aren't carrying that. | You aren't carrying that. | the same | The same, and that is new: today refuses this line too, because of its full stop (amendment A47) |
| S16b the whole line, no item named: I drop the torch by the door | Left here: torch. Items left behind vanish after 3 days.; (passage) | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S16c the whole line, no full stop: I drop my sword | Left here: copper longsword. Items left behind vanish after 3 days.; (passage) | You aren't carrying that. | differs in: what the narrator is told, ground, pack, page, rows | 6.3 "Which thing is meant": the whole line matched strictly |
| S16d the whole line, the thing last before a full stop: I drop the torch. | You aren't carrying that. | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: what the narrator is told, ground, pack, page, rows | **Not listed** (amendment A47) |
| S16e the whole line, no full stop: I drop the torch | Left here: torch. Items left behind vanish after 3 days.; (passage) | Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5 |
| S16f the whole line names nothing held: she leaves it | You aren't carrying that. | You aren't carrying that. | the same |  |
| S17 two longswords, drop two | Left here: copper longsword. Items left behind vanish after 3 days.; (passage) | Left here: copper longsword. Items left behind vanish after 3 days.; (passage) | differs in: rows | 6.3 row 5; one piece is set down in both, as 4.3 says |
| S18 gear dropped with the salvage perk | Salvaged: 1 copper.; Left here: copper longsword. Items left behind vanish after 3 days.; (passage) | Left here: copper longsword. Items left behind vanish after 3 days.; Salvaged: 1 copper.; (passage) | differs in: page, rows | 6.3 rows 3 and 5 |
| S18b a later step, with the perk | (passage); Salvaged: 1 copper.; Left here: copper longsword. Items left behind vanish after 3 days. | Left here: copper longsword. Items left behind vanish after 3 days.; (passage); Salvaged: 1 copper. | differs in: page, rows | 6.3 rows 1, 3 and 5 |
| S19a pack drop, the game closed after the commit | nothing | nothing | the same |  |
| S19b ...the recovery at load | (passage); Left here: torch. Items left behind vanish after 3 days. | (passage); Left here: torch. Items left behind vanish after 3 days. | the same |  |
| S20a a thing a trial path marked, in hand | (passage) | Left lying here: the rope ladder.; (passage) | differs in: page | 6.3 row 2 |
| S20b a thing a trial path marked, not carried, with a key item of a like name and no pack match | Rope ladder token is a key item. You can't drop it. | nothing | differs in: page | amendment A22 |
| S21 look, then drop a thing not held | (passage); You aren't carrying that. | (passage); You aren't carrying that. | the same |  |
| S22 drop a wooden torch (none), pick up the torch on the floor, drop it | You aren't carrying that.; (passage); Left here: torch. Items left behind vanish after 3 days. | You aren't carrying that.; Left here: torch. Items left behind vanish after 3 days.; (passage) | differs in: page, rows | 6.3 rows 1 and 5 |
| S23 a thing in hand set down elsewhere | (the thing's state was read) | (the thing's state was read) | the same |  |

## The project's own tests, run

A first request to run them was refused by the permission system, and I did not go around it. The owner then said
"Yes, run them". Twenty-four test files were run (the twenty-fifth name I had given, "purity", is the name of no test
file). On today's copy 23 of 24 pass; on the scratch build 19 of 24 `[measured]`. (They were 22 and
18 on the first run, before the owner installed a package one test needs.)

| Test | Today's copy | The scratch build | What the documents say of it | |
|---|---|---|---|---|
| `owned_state_633` | passes | passes | Doc 72a section 2: the new module must pass (constants only, no cache) | Holds |
| `acting_character_630` | passes | passes | Doc 72a section 2; 72b 4.3: no function that takes `actor_id` reads the scene's own character | Holds |
| `determinism_439`, `channel_580`, `built_check_775` | passes | passes | Doc 72a section 2: any new game file must pass | Holds |
| `imports_514` | FAILS | FAILS | Doc 72a section 2: any new game file must pass | Its import checks pass on both copies. One other check fails on both, for a reason that is not the plan's (below) |
| `told_661` | passes | passes | 72b 4.1: `told.yaml` is not touched | Holds |
| `data_check_once_776`, `datahash_tools_785` | passes | passes | A39 and `R_B3`: the new data file, loaded through `yamlio` and named by game code, passes | Holds |
| `row_keys_622` | passes | passes | A39: the rows kept as plain dicts pass | Holds. It could not run at first, for want of a package (below) |
| `intent_fields_646` | passes | passes | 72b 5.1 and 6.4: the new `on_drop` and `on_discard` must pass | Holds |
| `actor_632` | passes | FAILS | 72b 6.4: the count of `self.player` in `scenes/` falls, and the number in the test is lowered | Holds: 792 falls to 789 |
| `line_patterns_648` | passes | FAILS | 72b 6.4: the build lowers `scenes/inventory_actions.py`, raises `engine/holding.py`, and adds a line to `RAISED` | Half right. One new place, `engine/holding.py` line 31 (the search in `words`), needs the `RAISED` line. No file's count fell: the words about `scenes/inventory_actions.py` are wrong (amendment A49) |
| `budget_data_459`, `isolation_456` | passes | FAILS | Doc 72, ground rule 5: the new data file moves the key the recordings are stamped with, so they are re-stamped | Holds: both fail on that key and on nothing else |
| `recorder_440` | passes | passes | No document text. A reader's note (`R_B3`) said it compares that key with the recordings | It makes a recording of its own, so it passes. The note was wrong |
| `console_bytes_579` | passes | passes | `R_B3`: it reports the change and carries on | Holds |
| `executor_463`, `page_order_722`, `part_line_715`, `gargoyle_467` | passes | passes | 72b 3.4: the tests that pin the held output today | Hold: the changed closure and the five readers break none |
| `objects_592`, `questions_460`, `outcome_prose_c102` | passes | passes | 72b 6.4: the tests known to play a drop or a discard | Hold: none needs a change |

**Every claim the documents make of these tests held, but for one sentence** (A49). The four that fail only on the
scratch build are the four the documents say a builder must attend to: one number to lower, one line to add to a
table, and the re-stamp.

**One failure is on today's copy as well, and is not about the plan.** `imports_514` has a check that the old model
server is named nowhere in the project but a few listed places. Eight lines of the trial branch named it: seven in
documents (doc 64 and its appendix B, a survey of doc 66, and two of doc 72a's fact-check reports) and one in
`tools/relief_bench_models.txt`, a download address. The owner said "yes reword them", and the seven document lines
were reworded the same day. Run again with the documents as they are now, the test fails on that one line of the
tool's file and nothing else, on both copies `[measured]`. That file is not mine to change. The project's rule is
that the whole suite passes before a push, so the line is the owner's to settle: the same address in
`data/runtime/server.yaml` is let through by the test, and this file is not.

**`row_keys_622` could not run at first.** The trial branch asks for the `cryptography` package (`requirements.txt`,
c140) and this machine's Python did not have it. The owner installed it, and the test passes on both copies.

## What it did not cover

- **The rest of the project's suite was not run:** 24 of its 948 test files were. A test that reads every game file
  could still object to the new files.
- **The fence was a scratch scan**, not the new rule in `tools/purity.py`.
- **The kept recordings were not replayed**, and nothing was re-stamped. The new data file moves the key they are
  stamped with (ground rule 5).
- **No live model.** The harness's stand-in read the lines and wrote the passages.
- **`pick_up`, `store`, `retrieve` and `give` are not moved**, so trace 2 is still on paper.
- It ran on one machine, under Windows, with Python 3.14.

## The raw output of scripts 5 and 7

```
tree: today
calls of the store functions outside the store files and the mover: 50 in 21 files
    equipment.equip 2
    equipment.unequip 2
    inventory.add 5
    inventory.leave_on_ground 5
    inventory.move_lots 5
    inventory.pick_up 1
    inventory.remove_goods 2
    inventory.take 9
    inventory.take_item 5
    objects.change 6
    objects.drop 3
    objects.make 2
    objects.take 3
direct writes to a character's lists, as the rule words them: 18 in 9 files
    .equipment[..] = 2
    .inventory = 4
    .inventory.append 1
    .key_items = 3
    .key_items.append 6
    .key_items.remove 2
exemptions the first run would list (file, function), calls and writes together: 50
writes the rule's wording does NOT name: 0
store functions imported by their bare name (the scan would not see a call of them): []
    on_drop -> ['inventory.leave_on_ground', 'inventory.take']
    on_discard -> []
    drop_object -> ['objects.drop']
    carried_named -> []
    salvage -> []
    to_pack -> ['inventory.add', 'inventory.leave_on_ground']
```

On the other copy:

```
calls of the store functions outside the store files and the mover: 47 in 21 files
direct writes to a character's lists, as the rule words them: 18 in 9 files
exemptions the first run would list (file, function), calls and writes together: 48
```

```
objects_592
questions_460
outcome_prose_c102
```
