# Second fact check (follow-up to FC_REVIEW.md), worktree meravia-trial-62

Marks: [counted] by script or grep, [read] read in the file, [guessed] inferred. Dropped as unconfirmable: 0 (3 items marked NOT CHECKABLE).
Frozen: sha256 of 72b_b2_to_b5_amended.md begins 47c4b8f5, of 72a_b1_one_resolver.md 57bea15a: unchanged [counted]. No file under docs/design holds the forbidden word, case blind [counted].

## Part 1: the nine earlier findings (paths relative to docs/design/)

| # | Finding | Now | Where |
|---|---|---|---|
| WRONG 1 | Unfilled slots in RUN.md | ANSWERED | 72b_b2_to_b5_amended/RUN.md:241-242 reads "23 of 24 ... 19 of 24 ... 22 and 18 on the first run"; no `{name}` slot remains [counted by regex]. Numbers: named_today2 22/24, named_today3 row_keys ok + imports_514 fail = 23, named_after4 19/24, named_after2 18/24 [counted] |
| WRONG 2 | A43 and A61 missing from the B3 list | ANSWERED | 72c_build_sheet.md:199-200 lists A43 and "A61 for the rule in tools/purity.py" [read] |
| WRONG 3 | "no block ... was wrong" stands | ANSWERED | 00_start_here.md:191-192, 72_engine_plan.md:500, 72a CHECKS.md:132 now say each block ran as written on the cases played. The phrase survives only as a quote (72b CHECKS.md:219, :289; RUN.md:57) [counted by regex] |
| WRONG 4 | "holding.py line 31" | ANSWERED | RUN.md:256 and 72b CHECKS.md:231 say "the search in `words`"; no line number of a scratch file is given in any docs/design .md except FC_REVIEW.md, which reports it [counted] |
| WRONG 5 | Map said the game's code is not changed | ANSWERED | RUN_CODE.md:8-11 lists eight changed files. diff of today/ against tree/ shows exactly engine/{operation,inventory,objects,data_check,outcome_prose}.py and scenes/{world,trade_narration,inventory_actions}.py differ (simlib identical) [counted] |
| CLOSE 1 | Refusals wrote asked as 1 | ANSWERED | holding.py:270 `want`, :272, :303 use it; :280, :335, :356 use n (equal for those pairs). 72c:65 and :117-118, 72b CHECKS A51 say so. Three checks failed in out_r9_mid, 25 ok / 0 FAIL in out_r9_after [counted] |
| CLOSE 2 | "A50 to A58" overstated | ANSWERED | 72b CHECKS.md:~326 now "A50 to A52 and A55 to A58" [read] |
| CLOSE 3 | Evidence label "script 9 on both copies" | ANSWERED | Script 10 now measures P1 on both copies (out_r10_today and out_r10_after, text identical to the RUN.md block); label changed in 72c (7.2 step 4) and in CHECKS A52 and RUN.md table row 3 [read, counted] |
| CLOSE 4 | 11 same / 29 differ, rule unstated | PARTLY ANSWERED | RUN.md:73 now says rows of S19a, S19b, S20a, S20b, S23 are left out; with that rule I count 11 same / 29 differ [counted]. The raw count (9 / 31) is still not given, and S23 has no `rows` key at all, so "the rows the script dumps for them are an earlier scenario's" is not true of S23 (see table) |

## Part 2: statements in the added lines

| File | Statement | Verdict | Evidence |
|---|---|---|---|
| 72c:65 | A refusal says what was asked for as well | RIGHT | holding.py:272, 280, 303, 335, 356 [read] |
| 72c:117-118 | `want = ref.n if (ref.store,to)==("ground","pack") else n`, set after the `held` lookup, before `if held is none` | RIGHT | holding.py:269-272 [read] |
| 72c block | order: owner, pair, room, n, reach, op actor, save, held, want | RIGHT | holding.py:251-270 [read] |
| 72c:118-120 | Where 72b returns nothing(1, ...) it returns nothing(want, ...) | RIGHT | 72b lines 395, 426, 446 are the three nothing(1,..); code uses want at 303 and n at 335, 356 (same value) [read] |
| 72c:199-200 | B3 code list adds A43 and A61 (purity rule) | RIGHT | CHECKS A43 "It raises ValueError" (:246), A61 changes the fence rule (:285) [read] |
| 72c:292-294 | trace step 4 "[run: script 10, on both copies]" | RIGHT | out_r10 P1 both copies [counted] |
| 72c section 5 / 72a | every 72a A8-A25 placed | RIGHT | B1 lists A8-A14, A15, A16, A17, A18, A19, A20, A21, A22, A23, A24, A25 [counted] |
| 72c section 5 / 72b | every 72b A10-A61 placed or named | CLOSE | A14 of 72b ("FACTS (script)": make the script raise) is named nowhere as 72b's; the only "A14" in the sheet is 72a's (line 176) and the range at :26 is 72a's. All other 72b amendments (A10-A13, A15-A61) are placed [counted] |
| 72_engine_plan:498-500 | each block the scripts played ran as written, on the cases played | RIGHT | RUN.md scripts 1, 2, 4, 6 ok [read] |
| 00_start_here:191-192 | same sentence, 72a and 72b rows | RIGHT | same |
| 72a CHECKS:132 | each block of section 3 ran as written on the cases played | RIGHT | r1, r6, r7 outputs [read] |
| 72b CHECKS:101 (FC_REVIEW row) | "about 93 right, 4 close, 5 wrong, 3 not checkable" | CLOSE | FC_REVIEW.md table has 81 RIGHT-type rows, 6 CLOSE, 6 WRONG rows (4+2 contradiction rows), 1 NOT CHECKABLE row; its own header says "(3)" for the last. The WRONG/CLOSE totals match the report's findings sections (5, 4); the other two do not match the table [counted] |
| 72b CHECKS:~231 | line_patterns_648: one new place, the search in `words` | RIGHT | line_patterns out `holding.py:32 words re` [read] |
| 72b CHECKS A51 | refusal is nothing(n, why); ground to pack the quantity the Ref saw | RIGHT | holding.py:270 uses ref.n; success path uses lying.quantity (:326), a value that can differ if the pile changed, not a contradiction of the text [read] |
| 72b CHECKS A52 | "[RUN: script 10, on both copies]" | RIGHT | out_r10 P1 [counted] |
| 72b CHECKS:289-293 | "five wrong, four near-misses ... Four of the five were in what I had just written (" then lists five items | CLOSE | the parenthesis lists five; two of the five (72_engine_plan:500, 72a CHECKS:132) were old text, not just written. "Three checks that failed first" is RIGHT (3 FAIL in out_r9_mid) [counted] |
| 72b CHECKS:~326 | A50 to A52 and A55 to A58 change the code of B2, B3, B4 | RIGHT | A53 not applied, A54 trace only [read] |
| RUN.md:43 | script 9: 25 checks, 0 failing | RIGHT | out_r9_after 25 ok, 0 FAIL [counted] |
| RUN.md:73 | 11 same / 29 differ with five scenarios' rows left out | RIGHT | recount from scen JSONs: 11 / 29 [counted] |
| RUN.md:73-74 | "Five scenarios end outside a turn, so the rows the script dumps for them are an earlier scenario's" | CLOSE | S19a, S19b, S20a, S20b rows are "raw copper gained", plausibly an earlier scenario's [guessed]; S23 dumps no rows at all (r3_scenarios.py:237) [read] |
| RUN.md:165 | 16 of 22 failed before, none now | RIGHT | out_r9_before 16 FAIL / 6 ok [counted] |
| RUN.md:179-181 | three more checks added; failed, now pass; 25 | RIGHT | out_r9_mid 3 FAIL, 22 ok; out_r9_after 25 ok [counted] |
| RUN.md table row 2 | refusal said asked 1 before, says asked 2 after | RIGHT | out_r9_mid FAIL lines "Transfer(asked=1..." ; out_r9_after F2 ok x3 [read] |
| RUN.md table row 3 | today's page reads the same (script 10) | RIGHT | today P1 "You get it done." as a plain line; the doc says "a plain line such as"; the earlier scratch line was "That's done." |
| RUN.md:197-202 | P1 block text | RIGHT | identical to out_r10_today/after P1 [read] |
| RUN.md:241-242 | 23 of 24, 19 of 24, 22 and 18 first run | RIGHT | [counted] |
| RUN.md:223 | line_patterns row, "the search in words" | RIGHT | [read] |
| RUN_CODE.md | 16 listings equal their scratch files | RIGHT | all 16 byte-equal after CRLF and trailing-newline normalising (holding 412 lines incl. fence start, apply_fixes 157) [counted] |
| RUN_CODE.md map | eight changed files, named; simlib not changed | RIGHT | diff -rq today tree [counted] |
| RUN_CODE.md map | stand-in pick_up handler in scripts 2 and 4; in_step_order and lines_wait in world.py | RIGHT | r2_page.py:51, r4_binding.py:31, tree world.py:1906, :1931 [read] |
| RUN_CODE.md map | scratch copy of commit 7917f51 | NOT CHECKABLE | commit exists in the project repo (cat-file: commit); the scratch tree has no git history [read] |
| 72b CHECKS/RUN | "none wrong" quoting | RIGHT | present only as quotes |

## WRONG

None found in the added lines.

## CLOSE

1. 72c section 5 does not name 72b's A14 (script: make `take_lots` raise); only 72a's A14 appears. It changes no build code, so no builder is misled, but "every amendment is in" is not exactly true. [counted]
2. 72b CHECKS.md FC_REVIEW row (line ~101): 93 right and 3 not checkable do not match the FC_REVIEW.md table (81 / 1) [counted]. The prose after it says "Four of the five" and lists five. [read]
3. RUN.md:73-74: S23 has no rows to leave out; the other four "an earlier scenario's" rows are [guessed]. The raw comparison (9 same / 31 differ) is not given beside the 11 / 29. [counted]

## Checks a to f

a. No unfilled slot in RUN.md [counted]. b. RUN_CODE listings equal; map true [counted]. c. 72a A8-A25 all placed; 72b all but A14; move block matches code including `want` [counted, read]. d. Present-tense claim gone in all three files [counted]. e. No scratch line number given as fact [counted]. f. Frozen hashes unchanged, forbidden word absent [counted].
