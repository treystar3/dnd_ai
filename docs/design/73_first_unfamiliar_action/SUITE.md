# The project's own tests on the scratch copy of stage 4, 2026-12-03

**Why.** The owner's word: run the relevant existing suites on the isolated scratch copy with the stand-in model,
then the full suite once the first failures are traced; keep the existing assertions and the kept recordings as
they are; for each meaningful difference say what a player could do before, what happens now and which rule
caused it; group failures that share a cause.

**On what.** Two copies, both outside the repository, each given a git index so that tests which list files can.
One is the scratch build of builds B1 to B5 alone ("the earlier build"). The other is the same with doc 73's
design typed in ("the stage 4 copy"). A test that fails on both is not stage 4's doing. No assertion was edited
and no recording was re-stamped or re-recorded in either copy. The runner used the stand-in model and reported
the project's logs and recordings untouched each time.

## The numbers `[suite]`

| Run | On | Passed |
|---|---|---|
| The whole suite | The trial branch as it stands (doc 72's `SUITE.md`, earlier the same day) | 941 of 948 |
| 166 tests picked by name for what stage 4 touches | The earlier build | 159 |
| The same 166 | The stage 4 copy, first time | 153 |
| The whole suite | The earlier build | 930 of 948 |
| The whole suite | The stage 4 copy, first time | 923 of 948 |
| The whole suite | The stage 4 copy, after the mends below | 924 of 948 |

**Eighteen tests fail on both copies, and six more on the stage 4 copy only.**

## The six that fail only on the stage 4 copy, by cause

**Cause 1: no check of intent stands where the verb list stood, for a move. One test.**
`improv_outcome_c201`, its case "wrong_place". The line is "I move the ivory plaque to the door." and the supplied
ruling moves the plaque to the slate slab. Today the verb list refuses it: the part in the ruling is not the part
in the line. On the stage 4 copy the ruling is carried out. This is the gap the owner has already ruled on: the
new placing is held back from live play until the safeguard of intent is ready.

**Cause 2: what the act's model is asked has changed. Five tests.**
Three things differ in a request for an act's ruling. In every one, the list of changes says `moved` lands "on
resource, object, item" where it said "on resource, object", and the grammar the model writes against offers
`held_by`. When the typed line speaks of gear the character wears or carries, that gear is in the list of things
with a code: "copper longsword (worn, main hand)" `[run: both copies asked the same thing, and compared]`. And
where a thing has been put at a part or keeps one in a state, the lines for that part and that thing say so.

- `road_offer_c210`: eight pins of a request's or a grammar's fingerprint against the trial branch's. Seven in
  the first run; the eighth, the grammar's, came with `held_by`.
- `budget_cached_538`, `narrow_reads_641`, `stand_in_518`, `think_ab_533`: each replays the kept recording
  `stub_short`, and it no longer replays whole. The first two give the reason: "call 58 (input 27, 'ActRuling'):
  the game asked in other words than the recording". `stand_in_518` reports 26 of its 41 inputs matched.

A player sees nothing of this by itself. It means every kept recording with an act in it has to be made again
when this is built.

## Six faults the tests found in my scratch code

Five made a test fail the first time, and the sixth (the first row) was found while tracing one of them. None
was a choice of the design. All are mended in what `RUN_CODE.md` holds, and the tests then pass.

| Test | The fault | The mend |
|---|---|---|
| `act_595` | I had put the rule for carrying on shoving: an act could no longer move a heavy thing lying in the place to a part of it, which it can today. The crates of this test's case are heavy, so my check refused their move for weight before any other reason. The test went on failing after this was mended, for the fault in the next row | Only carrying is refused for weight |
| `act_595` | The rule that a placing needs no roll was applied before the checks. A ruling whose only change was a move lost its roll even when the checks then dropped the move, and a climb ended as nothing at all | The rule is applied after the checks, over the changes that stand (doc 73, 5.6) |
| `objects_592` | The pick-up told the narrator less than today's does: not that a loose thing is carried in the hand; and a heavy thing and full hands were refused flat where today they are narrated | Told as today tells it |
| `act_grammar_606` | `held_by` was in the contract and not in the grammar the model writes against: the model could not have written it | The grammar offers it on a change of state |
| `owned_state_633` | The rehearsal's own probe was a list in the game's module, written after import | The probe lives in the rehearsal scripts |
| `night_crashes_492` | The minute a thing ages from was lifted to zero when it was below zero, so a thing left before the clock's start never aged | A thing that never kept a state ages from its own minute |

The second is the one that mattered: it was a fault in the order of a rule, not a slip of typing, and no run of
mine had shown it.

## Each meaningful difference

"Before" is today's game, the trial branch as it stands.

| | What a player could do before | What happens now | The rule that changed it | Shown by |
|---|---|---|---|---|
| 1 | Type a line that moves a thing to one part, and get a ruling that moves it to another: the game refused it and nothing moved | The ruling is carried out: the thing goes where the ruling says | The verb list is no longer asked for a move (the owner's ruling on c201), and no check of intent stands in for it yet. This is why the new placing is held back from live play | The test `improv_outcome_c201`, case "wrong_place" |
| 2 | Climb a stack of crates under a ruling that also, wrongly, moved the crates to a barred door: the verb list dropped the move, and the climb was rolled | The move is refused because the barred door cannot be got to, and the climb is rolled as before. Had the door been reachable, the move would have stood, as in row 1 | A thing is put only at a part the character can get to (5.6, `check`) | The test `act_595`, traced; it passes |
| 3 | Put a thing you hold, wear or carry in the pack at a part of the place: refused. An act could only move a thing already lying there | It is put there, by the mover, under its own id | `moved` may be made to a thing in any of the character's stores (5.6) | Runs W1 (worn), W7 (from the pack), E13 (from the hand) |
| 4 | Take any thing lying in the place, wherever you stand | A thing at one face of a way that is shut is seen and taken only from that face: "Nothing of that kind is within your reach here." Where nothing is shut, as before | Reach is from where the character stands (5.2, `with_it`) | Runs W3, S1, S3 |
| 5 | Walk to the cellar while its doors are barred | Refused at the doors, when a thing keeps their way shut. The walker comes up to the doors and a step's minutes pass. A way round is not taken unless it is as short | A walk takes a shortest way and is stopped by what is shut on it (5.2, `route`) | Runs W4, S1, S2 |
| 6 | Walk to a part behind a part that is blocked, flooded or collapsed | Refused, where the links say the one lies behind the other. Left open by the owner (R3) | The same rule, for a part shut in itself | Run E19 |
| 7 | Force doors open with one act and clear a bar, a blockage and a collapse together | While a thing keeps the way shut, the attempt is refused whole, and a blockage beside it stays. With no thing there the old rule is untouched: that half is read in the code, not run | An attempt to open is refused while a cause still shuts the way (5.6, `check`) | Run W4, for a bar and a blockage |
| 8 | Have the placing of a thing rolled as hard as the model ruled | Putting a thing in reach, and a state it keeps, are done without a roll. Any other act is rolled as ruled | How hard is the engine's, over the changes that stand (5.6, `no_roll`) | Run E18 |
| 9 | Leave gear on the ground for three days, or a loose thing for thirty, and it is gone | Not while it keeps a part in a state. After that it ages as before | One fact, `holds_until`, read by every rule of age and the cap (5.5) | Run E12 |
| 10 | Drop gear and pick it up: it comes back under another id | It comes back as itself | A piece of gear is put in the pack under its own id (5.4) | Runs W5, W9 |
| 11 | Nothing | Taking a thing tells what that ended: "No longer barred: the doors." | `released` (5.5) | Runs W5, E8, E13 |

**Rows 3 to 11 are pinned by no existing test.** The suite passes with them. They are shown only by the
rehearsal's own runs (`RUN.md`), and each needs a test of its own in a build sheet.

## The kept recordings

They were left as they are. Every test that replays one fails on both copies, the earlier build included: at the
data key, because both builds add data, or at the page, because builds B2 and B5 put a receipt where there was
none. On the stage 4 copy the recording `stub_short` also parts at its first act ruling (cause 2). So the
recordings cannot say yet what stage 4 changes in recorded play. That needs them re-stamped and made again in a
copy, which was not done.

## The eighteen that fail on both copies

Not stage 4's. Six are known from doc 72's `SUITE.md`: five that fail on the trial branch itself, and one that
skips any folder whose path holds the word "scratch". The other twelve fail on the scratch build of B1 to B5, and
this is the first time the whole suite has run on it. By the first failing line of each, not traced further:

- six on the data key: `budget_data_459`, `datahash_split_718`, `isolation_456`, `layers_517`, `rebless_keeps_732`,
  and `load_and_slow_526`, whose replay matches every input and fails on the key alone;
- two that replay a kept recording whose page now differs: `golden_replay`, `rerun_end_731`;
- two that pin what builds B1 to B5 change: `actor_632`, a count that falls, and `line_patterns_648`, which
  wants a line in its table for the new file that reads the whole typed line;
- two that compare with a git commit, which a copy with an index and no commit does not have:
  `relief_game_check_c210`, `remark_850`.

## What this does not show

- Anything about the real model: every run used the stand-in.
- What the recordings would say once made again.
- That no other test would move if the three builds were built one at a time, or on the branch itself and not on
  a copy that already holds B1 to B5.

## Later the same day: the fourth round, and stage 4a alone `[suite]`

More runs of the whole suite, each on a fresh copy, with the stand-in model, and with assertions and recordings
kept as they are. They are the runs doc 72 (`72_engine_plan.md`) cites. The suite was run again after each change
to the scratch code, and the numbers did not move.

| Run | On | Passed |
|---|---|---|
| The whole suite | Stage 4 whole, after the fourth round of the rehearsal: the rules of doc 72, sections 8 and 9 | 925 of 948 |
| The whole suite | Stage 4a alone: doc 72, section 8 | 930 of 948 |
| Both again | After: a thing dropped with no part named lies where the character stands | 930 and 925 |
| Both again | After: the pick-up binds through `bind`, and "it" is handed on | 930 and 925 |
| Both again | After: a thing lying broken is seen and taken, and keeps nothing | 930 and 925 |
| Stage 4a alone | After: the act's own move of a lying thing ends what it kept | 930 of 948 |
| Both again | After: the wider guard on a plain change, the stopped walk and the ending said once | 930 and 925 |
| Both again | After: what other code leaves on the ground lies where the character stands, and two callers pass the store | 929 and 925. The one more that failed on stage 4a alone is `town_memory_484`, a comparison of two timings; run alone on the same copy it passed three times |
| Both again | After: `place` reads the part again after the move | 930 and 925 |
| Both again | 2026-12-04, after the owner's three rulings were typed in: the departure check where a journey sets out, and the narrator's sentence for magic sensed across a bar (doc 72, 8.15; the builds as doc 72 specifies them) | 930 and 925 |

**Stage 4 whole: five tests fail there and not on the build of B1 to B5.** `improv_outcome_c201` passes now: the
engine refuses a placing whose part the typed line does not name (doc 72, 9.2, C2), which is what the test's case
"wrong_place" asks. The five that are left are cause 2 above: the act's model is asked in other words
(`road_offer_c210`, `budget_cached_538`, `narrow_reads_641`, `stand_in_518`, `think_ab_533`).

**Stage 4a alone: the same eighteen fail as on the build of B1 to B5, and no other.** Stage 4a changes no contract,
no grammar and no list of changes in any request to a model, and nothing in play calls its placing. So the five
tests of cause 2 pass there. That is the line between the two milestones: everything that makes those five fail
is stage 4b's.

**What above is of the third draft and no longer holds.** The numbers 923 and 924, and "six". Row 1 of "Each
meaningful difference" is closed by the check of names. Row 6's rule is gone: a part shut in itself is left as
today (run E17 of `RUN.md`). Row 4 now reads: a thing on the other side of a way that a thing keeps shut is
neither seen nor taken; where nothing is shut, the whole place, as before. The section numbers "5.x" are those of
doc 73's third draft; doc 72's sections 8 and 9 replace them.

**After the review of 2026-12-04 (doc 72, 12).** The review's changes were typed into both scratch builds and the
whole suite run on each: 930 of 948 on stage 4a alone and 925 on stage 4 whole, failing the very files they failed
before. A first run with the instance number kept under the key `incarnation` failed two more, the tests of the
switched-off pilots c154 and c155, which read that key as 0 until they bind a thing; the number now has a key of its
own, `instance`, and both pass.

**After a review handoff of 2026-12-04 (doc 72, 12).** Its corrections were typed into both scratch builds and
the whole suite run on each: 930 of 948 on stage 4a alone and 925 on stage 4 whole, the same files as before. A
run of their first form, since reworked, failed `nights_529` once on stage 4 whole, on a port already in use; it
passed alone, all 18 of its checks.
