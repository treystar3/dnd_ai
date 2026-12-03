# Fact check of the rehearsal documents

Method tags: (C) counted, (R) read, (G) guessed. No guesses were needed.

| File | Statement | Verdict | Evidence |
|---|---|---|---|
| CHECKS 72b, RUN.md | 46 checks, 0 failed (script 1) | RIGHT (C) | out_r1_mover.txt: 46 `ok`, 0 `FAIL` |
| same | 36 / 0 (script 2) | RIGHT (C) | out_r2_page.txt: 36 ok, 0 FAIL |
| same | 13 / 0 (script 4) | RIGHT (C) | out_r4_binding.txt: 13 ok, 0 FAIL |
| same | 7 / 0 (script 6) | RIGHT (C) | out_r6_reach.txt: 7 ok, 0 FAIL |
| same | 40 scenarios; 11 the same, 29 differ | RIGHT (C) | scen_today/after.json: 40 keys. Same (page+all fields, ignoring stale rows of S19a, S19b, S20a/b, S23, where S20a/b differ in page): S05, S06, S11b, S11c, S11d, S16a, S16f, S19a, S19b, S21, S23 = 11; 29 differ |
| RUN.md table | every row's "today's page" / "page after" and "differs in" list | RIGHT (C) | compared all 40 rows against the JSON with a script (guild note removed); all agree, incl. S03, S08, S09, S13b, S14, S15, S16a/c/d, S18, S18b, S20b, S22 |
| RUN.md | S03: narrator told "venison x5" today, "x3 and x2" after | RIGHT (C) | scen_diff.txt S03 events |
| RUN.md | S13b page today "You leave the rope ladder where it is.", after "Left lying here...; You manage it." | RIGHT (C) | scen_*.json S13b |
| RUN.md | S14 refused as key item today, thing in hand set down after; S15 silverleaf dropped today, key-item refusal after | RIGHT (C) | JSON |
| RUN.md | S16a "I drop my sword." refused today and after; S16c no full stop drops longsword today, refused after; S16d "I drop the torch." refused today, dropped after | RIGHT (C) | JSON |
| RUN.md | S20b today key-item refusal, after nothing (A22) | RIGHT (C) | JSON; 72b CHECKS A22 line 134 |
| RUN.md | Trace 1: step 1 took two from A as new lot; both engine lines ahead of the passage; pack A x3, B x3; ground bare; row names A | RIGHT (C) | out_r2_page.txt lines 23-28; r2_page.py 210-240 |
| RUN.md | scan: 50 calls in 21 files; 18 direct writes in 9 files; 50 exemptions; none missed | RIGHT (C) | out_r5_today.txt |
| RUN.md | on the other copy on_drop and drop_object gone from the list | RIGHT (C) | out_r5_after.txt (on_drop -> [], drop_object -> []); also 47 calls in 21 files, 18 writes in 9, 48 exemptions as quoted |
| RUN.md | doc 72 gave "30 calls of six" and "21 direct writes in 12 files"; first agrees with scan, second counted files outside scan's directories | RIGHT (C,R) | doc 72 lines 204-205 quote it. Six inventory functions (add 5, take 9, take_item 5, move_lots 5, leave_on_ground 5, pick_up 1) = 30. Grep of today/ outside the scan dirs: simbot.py 2 writes, simlib.py 1 = 3 writes in 3 files, giving 21 in 12 |
| RUN.md | names pack: 190 of 190, 173 of 173; today 186, 163; doc 72a gave 188, 165 | RIGHT (C) | out_r7_names.txt; 72a lines 63-64 |
| RUN.md | edits to seven existing files | RIGHT (C) | apply_build.py edits: operation.py, world.py, trade_narration.py, outcome_prose.py, inventory.py, data_check.py, inventory_actions.py |
| RUN.md | what each script plays (1: sections 2 and 4, five branches; 4: rows of 3.4, 5.2, 6.5; 6: reach changes nothing and reads the named character; 7: names) | RIGHT (R) | script docstrings and check lines |
| RUN.md | "Python 3.14" | RIGHT (R) | python --version here gives 3.14.6 (the run's own interpreter is not recorded) |
| RUN.md | twenty-five tests asked, permission refused; list of tests | NOT CHECKABLE | the list in RUN.md names 16 plus "the tests that compare the data key"; the figure 25 and the refusal cannot be confirmed from files |
| RUN.md | scratch copies are git archives of 7917f51 | CLOSE (R) | worktree HEAD is 7917f51; the archive itself is not checkable |
| 72a CHECKS A23 / 72b A47 / RUN item 4 | today's finders split at spaces and keep the stop on the word, so "I drop my sword." cannot match through "sword." | RIGHT (R) | engine/inventory.py:248 `name.lower().replace("-", " ").split()`; scenes/inventory_actions.py:135 `name.lower().split()`; `w in text` is a substring test at 253 and 138, and "sword." is not a substring of "longsword" text |
| 72b A45 / RUN item 4 | `carried_named` accepts a thing in hand when every word said is a word of its name | RIGHT (R) | scenes/inventory_actions.py:435 `objects._words(words) <= objects._words(obj.name)`; the docstring at 432 says "named in full" |
| 72b CHECKS | `engine/reach.py` exists and is about what a speaker can lay hands on | RIGHT (R) | engine/reach.py line 1 docstring |
| 72 diff | doc 72b adds no data file in B2, adds data/rules/moves.yaml in B3 | RIGHT (R) | 72b section 3 "New: engine/results.py" only, no results.yaml anywhere in 72b; section 4 line 289 "data/rules/moves.yaml" |
| 72 diff | 72b section 5 binds when the handler starts, inside its operation | RIGHT (R) | 72b line 628 |
| 72 diff | 72a fence count 57 (section 7) | RIGHT (R) | 72a lines 382, 389 ("The count today is 57, in 13 files") |
| 72 diff | removed 3.2 text listed a "box" store, a "-fe" rule, no whole_words, parameter `actor` | RIGHT (R) | the removed lines of the diff (store "box"; rule for "fe"; `resolve(refs, phrase)`; `reach(ws, actor, among)`) |
| 72 diff | "B2 also changes ... five readers of rows" | RIGHT (R) | 72b lines 44, 218 |
| 72 diff | "four lines of this document ... were corrected (0.1 item 4, first two rows of section 2, ground rule 5)" | CLOSE (R) | those four are changed, but the diff also changes the thing_writes_test comment, two "since replaced" notes in section 10, and section 12 text |
| 72 diff | 72a/72b amendments, owner confirmed A21 on 2026-12-03 (00_start_here, 72a CHECKS, 72b A48) | NOT CHECKABLE | the owner's quote cannot be confirmed from files; the three documents agree with each other |
| frozen files | sha256 47c4b8f5... (72b), 57bea15a... (72a); neither modified | RIGHT (C) | sha256sum: 47c4b8f5fac9..., 57bea15a2322...; git status --short lists neither |
| 72b CHECKS | thirty-nine rows A10 to A48 | RIGHT (C) | 39 rows beginning `\| A`, A10..A48 consecutive |
| 72a CHECKS | seventeen rows A8 to A24 | RIGHT (C) | 17 rows, A8..A24 (A24 sits before A22 in the table) |
| 72a CHECKS A24 | today's find 186 and 163 on "copper longsword" pack | RIGHT (C) | out_r7_names.txt |
| 72a CHECKS rehearsal paragraph | reach on a real save for six stores, a second character elsewhere, digest unchanged | RIGHT (C) | out_r6_reach.txt; r6_reach.py:44, 70 |
| 72b CHECKS table | "2 differences not named, 1 statement about today's code wrong" | RIGHT | A46, A47 and A45; RUN.md section 4 lists exactly those three |
| 00_start_here | 72b "thirty-nine", 72a "seventeen" amendments; "two differences in drop not named" | RIGHT (C) | matches counts above |
| RUN_CODE.md | each of the 12 listings equals its scratch file | RIGHT (C) | python compare, CRLF normalised, trailing newline ignored: holding.py, results.py, moves.yaml, apply_build.py, r1, r2, r3_scenarios, r3_compare, r4, r5, r6, r7 all identical |
| RUN_CODE.md | run with PYTHONUTF8=1 from root of a scratch copy | NOT CHECKABLE | |

## WRONG

None found.

## CLOSE

1. docs/design/72_engine_plan.md section 12 says "four lines of this document ... were corrected (0.1 item 4, the first two rows of section 2, ground rule 5)". Those are corrected, but the diff also edits the `thing_writes_test` comment, two section 10 table rows ("since replaced") and section 12 itself. The count "four" is true only of the rows that were wrong.
2. RUN.md "Two copies of commit 7917f51": the commit is the worktree's HEAD, but the archive step is not visible in any file.

## Contradictions between the changed documents

None found. The counts (46/36/13/7; 11 and 29; 39 and 17 amendments; 190/173, 186/163, 188/165; 57) agree everywhere they appear. One thing to watch: RUN.md S13b cites "amendment A23" (doc 72b's A23), while the S16a row and the section 4 bullet cite "A23 of doc 72a"; both exist and mean different things, and each is labelled.

Dropped as not confirmable: 3 (the quote from the owner, the refused request for 25 tests, the PYTHONUTF8 setting).
