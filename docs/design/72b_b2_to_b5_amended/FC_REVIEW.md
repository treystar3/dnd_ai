# Fact check of the documentation changes (worktree meravia-trial-62, HEAD 9cc4a19)

Method marks: [counted] I counted it by script or grep; [read] I read it in the file; [guessed] inferred, not confirmed.
Frozen docs: sha256 of 72b_b2_to_b5_amended.md begins 47c4b8f5 and of 72a_b1_one_resolver.md begins 57bea15a: unchanged [counted].
Old model server name: searched case-blind in all six changed files and 72c: no hit [counted] (k: RIGHT).
Dropped: 0 claims dropped as unconfirmable except those marked NOT CHECKABLE below (3).

## Table of statements checked

| File | Statement | Verdict | Evidence |
|---|---|---|---|
| 72c s2 | Ref compares owner, store, place, id; name/extra/n/thing/slot out | RIGHT | tree/engine/holding.py:35-45 [read] |
| 72c s2 | Transfer: tuples; things, rows out of compare/hash; status worked out | RIGHT | holding.py:131-147 [read] |
| 72c s2 | asked: n for four pairs; ground to pack = entry's quantity | CLOSE | holding.py:325 uses lying.quantity (right), but refusal returns use nothing(1, ...) at :302, :334, :355 (see CLOSE 1) [read] |
| 72c s2 | Bound: ref, also, how = by name / handed on / nothing | RIGHT | holding.py:375-411 [read] |
| 72c s2 | Debit/Credit store may be "possessions" | RIGHT | 72b_b2_to_b5_amended.md:119 [read] |
| 72c s3 | rows for stem/words/resolve, reach/item_ref/same_lot, result (A28), closure/first_marker/lines_before, five readers (A10, A31), stood_standin (A52) | RIGHT | holding.py, results.py:8-27, world.py:1928-1937, 2087-2097, 2570-2575, apply_build.py:48-75 [read] |
| 72c s3 | trim(store, place, minute, keep="") never removes keep; drop and make pass it | RIGHT | tree/engine/objects.py:307-317, 272, 123 [read] |
| 72c s3 | MOVES/PAIRS/problems/line_of: one key `moves`, yamlio, plain dicts, faults listed | RIGHT | holding.py:154-192; moves.yaml [read] |
| 72c s3 | take_lots refuses n<1 and bad reach; lots with quantity<1 left out | RIGHT | holding.py:203-211 [read] |
| 72c s3 | `move` checks in order: owner, pair, room, n, reach, op actor, save, then second look | RIGHT | holding.py:251-271 [read] |
| 72c s3 | move block text (written out) | RIGHT | matches holding.py:250-270, 368-370 [read] |
| 72c s3 | earlier reads only "action:" operations | RIGHT | holding.py:387 [read] |
| 72c s3 | previous_step and bind's last lines | RIGHT | holding.py:390-411 [read] |
| 72c s3 | on_drop/on_discard "Nothing" changed | RIGHT | tree on_drop equals 72b 6.2 shape [read] |
| 72c s4 | pack to ground: take_item(exact), leave_on_ground, merged under first id, place then row | RIGHT | holding.py:276-296, 218, 226-235 [read] |
| 72c s4 | ground to pack: add then take_from_ground; no_room; note | RIGHT | holding.py:298-329 [read] |
| 72c s4 | lying to hand: objects.take, gone/heavy/full | RIGHT | holding.py:331-339; objects.py:240-256 [read] |
| 72c s4 | hand to lying: objects.drop, never trimmed by the cap (A50) | RIGHT | holding.py:341-347; objects.py:272 [read] |
| 72c s4 | lying to pack: change to gone, make_good, add; no line; non-good raises | RIGHT | holding.py:349-366, PAIRS None [read] |
| 72c s4 | lines "Left here...", "Now in the pack", "Now in hand", "Left lying here" | RIGHT | moves.yaml [read] |
| 72c s4 | "asked is n" column for lying-hand, lying-pack | CLOSE | see CLOSE 1 |
| 72c s5 B1 | amendments 72a A8-A25 all placed; code A19,A21,A25; tests A15,A17,A18,A22 | RIGHT | all 18 rows of 72a CHECKS read; none missing [read] |
| 72c s5 B1 | tests owned_state_633, acting_character_630, determinism_439, channel_580, built_check_775 pass | RIGHT | named_after4.txt [read] |
| 72c s5 B2 | code A10, A28, A31, A52; tests A29, A30, A52; edited files | RIGHT | CHECKS rows; apply_build.py:20-75 [read] |
| 72c s5 B2 | executor_463, page_order_722, part_line_715, gargoyle_467 pass | RIGHT | named_after4.txt [read] |
| 72c s5 B3 | code list A32 A35 A37 A38 A39 A41 A42 A44 A50 A51 A56 A57 A58 | WRONG | A43 (a code change: unknown reach raises) is in no list; and A61 (changes the rule built in tools/purity.py) is only in a range, see WRONG 2 [counted: A43 appears 0 times in 72c] |
| 72c s5 B3 | tests A34, A40, A50, A51, A56, A57, A58; "six faults" | RIGHT | A57 names 6 (no-line pair, brace, unlisted fact, bare {}, format, conversion) [read] |
| 72c s5 B3 | sentence only A11 A12 A24 A33 A59 A60 | RIGHT | CHECKS rows [read] |
| 72c s5 B3 | told_661, data_check_once_776, datahash_tools_785, row_keys_622 pass; budget_data_459 and isolation_456 fail on data key only | RIGHT | named_after4.txt; isolation out: "data hash is the golden's"; budget out: "golden ... hash" [read] |
| 72c s5 B4 | code A26, A55; tests A19, A55; sentence A13 A15 A16; A27 | RIGHT | CHECKS rows [read] |
| 72c s5 B5 | tests A18 A21 A25; sentence A17 A20 A22 A23 A45 A46 A47 A49 | RIGHT | CHECKS rows [read] |
| 72c s5 B5 | actor_632 fails until 792 lowered to 789 | RIGHT | suite_after4/actor_632_test.py.out line 44: ({'scenes': 789,...}, {'scenes': 792,...}); tests/actor_632 LEFT = 792 [read] |
| 72c s5 B5 | line_patterns_648 fails until one RAISED line for engine/holding.py; objects_592, questions_460, outcome_prose_c102, intent_fields_646 pass | RIGHT | line_patterns out; named_after4.txt [read] |
| 72c s6 | decision recorded in doc 69 (2026-12-02) | RIGHT | 69_step2_result_first.md:13, :1044 [read] |
| 72c s6 | open questions cite 72b s10 items 2,3,5,6,7,8,9; R_B3 Q2 and Q3; 72a s9; A22, A27, A50, A52, A53; doc 72 s9 and appendix A | RIGHT | 72b:933-957; R_B3.md:94-100; 72a:420-438; 72_engine_plan.md:385, 431 [read] |
| 72c s6 | move_lots, exact take_item, interchangeable_lots, operation.transfer not on play/faults | RIGHT | grep in C:/Users/tstil/Projects/dnd_ai/engine: no def move_lots, no interchangeable_lots, no def transfer; take_item has no `exact` [read] |
| 72c s7.1 | trace of drop two torches then pick up | RIGHT | out_r2_page.txt "7 step 1/7/9/10" ok; r1_mover.py:72 (also empty); page order ok [read] |
| 72c s7.1 | step between moves nothing: nothing handed on [run script 9] | RIGHT | out_r9_after F5 ok, before FAIL [read] |
| 72c s7.2 | five asked, three held, passage lost: receipt alone; before "That's done." | RIGHT | out_r9_before/after F3 [read] |
| 72c s7.2 | "as today's page does [run]" | CLOSE | see CLOSE 3 |
| 72c s7.3 | today: ambiguous name is "Kept."; no question, no move | RIGHT | today/scenes/inventory_actions.py give_goods:1044-1058 [read] |
| 72c s7.3 | failed reply rolls back whole gift; line_stood_644_test has the check; today played both ways | RIGHT | tools/sim/line_stood_644_test.py:236-240; out_r10_today.txt G1/G2 [read] |
| 72c s7.3 | note "Not quite. Say it once more." | RIGHT | out_r10_today.txt [read] |
| 72c s8 | reviews paths, 9cc4a19 | RIGHT | docs/reviews/2026-12-03_engine_plan_72_72a_builder_review.md exists [read] |
| 72c s0/s1 | eighteen for 72a, fifty-two for 72b | RIGHT | [counted] 18 rows A8-A25 and 52 rows A10-A61 beginning `\| A` |
| doc 72 diff | 50 calls in 21 files, 18 writes in 9 files, 50 exemptions | RIGHT | out_r5_today.txt [counted] |
| doc 72 diff | 2, 5, 4 writes of three unseen forms (11) | RIGHT | out_r11_writers.txt [counted] |
| doc 72 diff | 23 of 24 pass; imports_514 fails on one line of a tool's file; 924 of 948 not run | RIGHT | named_today2 (22/24, row_keys failed only for missing `cryptography`), named_today3 (row_keys ok, imports_514 fails on tools/relief_bench_models.txt:8); 948 test files in tools/sim [counted] |
| doc 72 diff | B3 adds no new kind of row: left, gained, carried exist | RIGHT | engine/ledger.py:34,37,38 [read] |
| doc 72 diff | new on_drop is one function where today there are three | RIGHT | today: carried_named, drop_object, on_drop; tree: on_drop only [read] |
| doc 72 diff | THING_WRITES now names .pack; exemption carries a count | RIGHT (as design) | consistent with r11 [read] |
| doc 72 diff | pick-up row: gone does not bind again; A55 | RIGHT | 72b:643, 826; CHECKS A55 [read] |
| doc 72 diff | item 6 list: fourteen rows of 72b 6.3 | RIGHT | [counted] 14 table rows |
| doc 72 line 500 (unchanged, same section as the new bullet) | "No block of pseudocode was wrong." | WRONG (contradiction) | RUN.md:57-59 and 72b CHECKS "What it found" retract this sentence |
| 00_start_here diff | 72a row: eighteen amendments | RIGHT | [counted] |
| 00_start_here diff | 72b row: fifty-two amendments, twelve from second review, eight faults | RIGHT | [counted] A50-A61 = 12; CHECKS "found eight things" |
| 00_start_here diff | 72b row: "no block of it was wrong, two differences..." | WRONG (contradiction) | same retraction; see WRONG 3 |
| 00_start_here diff | 72c row | RIGHT | matches 72c content |
| 72a CHECKS A25 | thing not enough; five fields out of compare | RIGHT | holding.py:35-45; 72b A41 [read] |
| 72a CHECKS | "A8 to A16 ...; A25 from follow-up"; "Eighteen with A23, A24, A25" | RIGHT | [counted] |
| 72b CHECKS A50 | trim: order (touched, ref), removes from front, cap 6 in data/rules/objects.yaml | RIGHT | objects.py:313-314; objects.yaml:18 per_place: 6 [read] |
| 72b CHECKS A50 | R_B3 raised it | RIGHT | R_B3.md:55-57 |
| 72b CHECKS A50 | failing before the fix | RIGHT | out_r9_before F1 FAIL x3 |
| 72b CHECKS A51 | three pairs wrote asked as 1; fix | RIGHT | out_r9_before F2: asked=1 delivered=1 [read] |
| 72b CHECKS A52 | today's page reads the same [RUN: script 9, on both copies] | CLOSE | see CLOSE 3 |
| 72b CHECKS A53 | not applied; both orders measured in RUN.md | RIGHT | out_r10_after O1-O4 [read] |
| 72b CHECKS A54 | gift rolled back today; line_stood_644_test; run both ways | RIGHT | see 72c s7.3 |
| 72b CHECKS A55 | previous_step | RIGHT | holding.py:390-392; F5 [read] |
| 72b CHECKS A56 | move raises when op actor differs; test-owned op passes | RIGHT | holding.py:264-266; F7 ok x2 [read] |
| 72b CHECKS A57 | PAIRS facts; Formatter().parse; faults | RIGHT | holding.py:154-188 [read] |
| 72b CHECKS A58 | reach refused at entry of take_lots and move | RIGHT | holding.py:206, 262 [read] |
| 72b CHECKS A59 | frozen 72b opening says "3.3 to 3.7"; doc 72 calls replaced sections "3.3 to 3.6" | RIGHT | 72b_b2_to_b5_amended.md:3-5; 72_engine_plan.md:160 [read] |
| 72b CHECKS A60 | sentences in 72b s11 | RIGHT | 72b:959-965 [read] |
| 72b CHECKS A61 | 11 writes of three forms | RIGHT | out_r11_writers.txt |
| 72b CHECKS | "sixteen of twenty-two failed before, none after" | RIGHT | [counted] 16 FAIL / 6 ok before; 22 ok after |
| 72b CHECKS | "A50 to A58 change the code of B2, B3 and B4" | CLOSE | see CLOSE 2 |
| 72b CHECKS | fifty-two rows A10-A61 | RIGHT | [counted] |
| RUN.md "What ran" table | counts 46, 36, 13, 7, 22, "0 (16 before)" | RIGHT | [counted] out_r1 46, out_r2 36, out_r4 13, out_r6 7, out_r9 22/16 |
| RUN.md "After the follow-up review" | table of six findings, before/after | RIGHT | out_r9_before/after [read] |
| RUN.md | today's gift G1/G2 lines; four page orders O1-O4 | RIGHT | out_r10_today/after.txt identical text [read] |
| RUN.md | writers listing, 11 | RIGHT | out_r11_writers.txt |
| RUN.md | "same results as the tables above ... but for S13a and S13b" | CLOSE | item 4 line 73 still says 11 same / 29 differ; r3_compare on the JSON counts 9 same / 31 differ (S19a/S19b differ in the raw JSON but the doc's table calls them "the same" under its masking); see CLOSE 4 |
| RUN.md "The project's own tests, run" | "On today's copy {passed0} of 24 pass; on the scratch build {passed1} of 24 ... ({FIRST0} and {FIRST1} on the first run" | WRONG | unfilled template placeholders at RUN.md:231-232 [read, grep] |
| RUN.md tests table | rows vs named files | RIGHT except line number | passes/fails match named_today2/3 and named_after4 |
| RUN.md tests table | "engine/holding.py line 31 (the search in words)" | WRONG | suite_after4/line_patterns_648_test.py.out: `engine/holding.py:32 words re`; tree holding.py:32 [read] |
| RUN.md tests | imports_514 fails on one line of tools file | RIGHT | tools/relief_bench_models.txt:8 |
| RUN.md tests | 19 of 24 on the scratch build; 23 of 24 today | RIGHT (numbers) but not stated in the doc, see above | named_after4 "19/24"; today 22+1 [counted] |
| RUN.md item 1 | every block played ran as written on the cases played; retraction | RIGHT | scripts 1,2,4,6 all ok [counted] |
| RUN.md item 6 | 50 calls in 21 files, 18 writes in 9 files, 50 exemptions; on_drop/drop_object gone on the other copy | RIGHT | out_r5_today/after [counted] |
| RUN.md item 6 | doc 72 "30 calls of six functions" agrees; "11 files not 12" | NOT CHECKABLE | the six functions are not named; the old text is not in the tree [guessed consistent: 18 writes + 3 in simbot/simlib = 21] |
| RUN_CODE.md | 16 listings equal the 16 scratch files | RIGHT | [counted] byte-equal after CRLF/trailing newline normalising: holding.py 411, results.py 27, moves.yaml 7, apply_build 154, apply_fixes 141, r1 292, r2 365, r3 241, r3_compare 25, r4 213, r5 99, r6 83, r7 28, r9 236, r10 110, r11 53 |
| RUN_CODE.md map | "game's own code, called and not changed: everything the two new modules import" | WRONG | holding.py imports engine.inventory, engine.objects and engine.operation; the edit lists change all three (apply_build.py:23, :77; apply_fixes.py:24-37) |
| RUN_CODE.md map | edit lists tied to 7917f51; a mismatching edit stops the script | RIGHT | apply_*.py exit(1) on a match count != 1 [read] (7917f51 is not named in the scripts, only in RUN.md:18; commit has the same code as HEAD, only docs differ [counted]) |
| RUN_CODE.md map | in_step_order switch and lines_wait exist in world.py | RIGHT | tree world.py:1906, 1931 |

## WRONG

1. RUN.md:231-232. The text reads "On today's copy {passed0} of 24 pass; on the scratch build {passed1} of 24 ... They were {FIRST0} and {FIRST1}". These are unfilled template slots. The facts: today's copy 23 of 24 pass (22 on the first run, 23 after row_keys_622 was re-run with the package installed; imports_514 fails); the scratch build 19 of 24 (actor_632, budget_data_459, isolation_456, imports_514, line_patterns_648 fail). The first-run numbers are 22 of 24 for today; the scratch first run is not in the files I read (named_after.txt / named_after2.txt not read). [read]
2. 72c section 5, B3 "Changes the code". A43 (72b CHECKS: an unknown reach raises ValueError) is missing from the sheet altogether (A58 cites it but the sheet never lists A43). A61 appears only in the range "A10 to A61" in section 1 and is not placed under any build, though B3 builds the rule in tools/purity.py that A61 changes (alias `.pack`, per-function counts that may only fall). [counted: A43 occurs 0 times, A61 once]
3. 00_start_here.md row 72b (an added line) says "no block of it was wrong". 72b CHECKS ("What it found" now reads "Each block the scripts played ran as written, on the cases they played ... 'no block of pseudocode was wrong' went too far") and RUN.md:57-59 retract it. The correct fact: each block the scripts played ran as written on the cases played; three amendments were not enforced by the code as it ran and four faults lay on cases no script played (A50-A58). The same stale sentence stands in 72_engine_plan.md:500 ("No block of pseudocode was wrong.", unchanged by the diff, two bullets above the new bullet that says the second review found eight faults). 72a CHECKS:132 says "No block of section 3 was wrong" while the new A25 says 72a's own `Ref` text was not enough. [read]
4. RUN.md tests table: "engine/holding.py line 31 (the search in `words`)". The test output says `engine/holding.py:32`; in the scratch file the search is on line 32. [read]
5. RUN_CODE.md map, first bullet: not true of imports. The two new modules import `engine.inventory`, `engine.objects` and `engine.operation`, and the edit lists change each of them (`take_from_ground`, `trim`/`drop`/`make`, the `moved` and `first_next` fields). Correct: "called, with the changes the edit lists make". [read]

## CLOSE

1. 72c s2 and s4: "`asked` is `n` for four pairs". In the code the success paths do so, but three refusal returns write `asked` as 1: `nothing(1, "gone")` for ground to pack (holding.py:302), `nothing(1, why)` for lying to hand (:334) and `nothing(1, "no_room")` for lying to pack (:355). Status is "none" either way, so no table cell of s4 misleads in effect. [read]
2. 72b CHECKS (end): "A50 to A58 change the code of B2, B3 and B4". A53 is "not applied", and A54 changes a trace, not code. A50-A52 and A55-A58 do. [read]
3. A52 and 72c 7.2: "Today's page reads the same [RUN: script 9, on both copies]". Script 9 was run only on the scratch build (it calls `holding.move`, which today lacks). The evidence for today is script 3, scenario S13a: today's page is the "Left here" line then a narrate line that script 3 masks as "(passage)"; the stand-in text on today's code is `stood_any` ("That's done." and its kin) by the lines in data/rules/failures.yaml, which I read but did not see printed. The claim is probably right; the label of the evidence is not. [read, partly guessed]
4. RUN.md line 73 ("11 came out the same and 29 differed") is of the first run. The summary at line 224 says only S13a and S13b changed, which moved from "same page" to "differs in: page, rows". The table's own "the same" count is 11 and unchanged because S13a and S13b already differed in rows. r3_compare on scen_today.json and scen_after.json reports 9 the same and 31 differing, because the raw JSON compares per-lot quantities and ids the doc's masking leaves out (the RUN_CODE map says so). Two different counting rules, neither stated beside the 11/29. [counted]

## Documents that contradict each other

- "No block of pseudocode was wrong": 00_start_here.md:192, 72_engine_plan.md:500, 72a CHECKS.md:132 versus 72b CHECKS "What it found" and RUN.md item 1.
- RUN.md:10 says the counts in the tables are those of the scratch build as it stands now; line 73 (11 same, 29 differ) is the first run's.
- Otherwise the amendment counts (18, 52, 12, eight), the 16-of-22, the 23-of-24 and 19-of-24, 792 and 789, and the 50/21/18/9 numbers agree across 72, 72c, 00_start_here, CHECKS and RUN.md (apart from the unfilled placeholder).
