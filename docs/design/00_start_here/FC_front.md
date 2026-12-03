# Fact check of docs/design/00_start_here.md (worktree codex/trial-62)

Method: each row's document opened; git checked with `git log --all` (942 subjects); c-features by tools/sim/*_cNNN_test.py. M rows: first 15 lines of the main-checkout file only. Doc line numbers are in the worktree unless marked (main).

Coverage: every docs/design/*.md in the worktree has a row. Files with no row: none (00_start_here.md is the page itself). Claims dropped as not confirmable: 4 (listed as NOT CHECKABLE below). The section 3.1 row for 0.1/0.2 and the "off" switches of Codex rows were only spot-checked (config.py:2-7 shows c198 and c208 flags default off).

## Section 1

| Claim | Verdict | Evidence |
|---|---|---|
| Gemma 4 12B | RIGHT | AGENTS.md:3, CLAUDE.md:3 |
| RTX 3060 12 GB "is the least card" | CLOSE | GOALS.md:218 and :229 name a second minimum card, Radeon RX 7600 XT 16 GB, beside the 3060 |
| 60 s of model time for the longest turn | RIGHT | GOALS.md:229 |
| Engine decides every number; model's writing checked | RIGHT | CLAUDE.md:3 |
| Several players is a goal | RIGHT | GOALS.md:136 |
| Decisions stand until changed; may be challenged | RIGHT | CLAUDE.md:9 (owner, 2026-11-24) |

## Section 2

| Claim | Verdict | Evidence |
|---|---|---|
| play/faults: about 94,000 lines of Python outside tools | RIGHT | counted 94,364 in 288 files (git show play/faults:) |
| "Features up to f868" | WRONG | latest committed feature is f867 (61b06eb, 2026-11-27). f868 exists only as untracked tools/sim/hunt_taken_868_test.py in the main checkout; no commit subject starts f868 |
| trial = working line as on 2026-11-27 | RIGHT | merge-base is e3171af (2026-11-27); trial lacks only f867 |
| c100 to c209 sandbox, c210 trial | RIGHT | tests *_c1xx..c209_test.py exist; c210 road_*_c210 tests |
| "plus design documents 49 to 70" | CLOSE | docs 62 and 62a are not on the trial branch (they are M files) |
| About 38,000 lines more than the working line | RIGHT | 132,551 - 94,364 = 38,187 |
| 17,800 reachable only through switches | RIGHT (as quoted) | docs/design/70_engine_map.md:72 gives the same figure (by file size, with overlap; FC_A.md:12 says so). Not independently counted |
| "Not approved for merging" | RIGHT | doc 64:659, doc 70:135 |
| main: stale, behind the working line, base of nothing | CLOSE | main (16fbd7d) is not an ancestor of play/faults: it is 126 commits behind and 8 commits ahead (git rev-list --count). No other branch contains it |
| Main checkout holds nine design documents in no branch | WRONG | the table marks 8 files (29, 30, 31, 35, 42 gate, 44, 62, 62a) as M; all are .md. The other main-only item is a yaml (42_hour_script_draft.yaml) |
| Sandbox rule `[owner, 2026-11-30]` | RIGHT (see rules list) | doc 64:659 |
| "Which tree the rewrite stands on is not decided (doc 70, decision 1)" | RIGHT | doc 70:514-521 |
| Page lives on the trial branch, untracked | RIGHT | git status: 00_start_here.md untracked |

## Section 3

| Claim | Verdict | Evidence |
|---|---|---|
| 3.1 Eight rules, doc 45 s2, 2026-11-24 | RIGHT | doc 45:96-98; GOALS.md:156 |
| 3.1 Doc 63 requirement, 2026-12-01 | RIGHT | doc 63:3 (a requirement, not a build plan) |
| 3.1 Doc 70 s0.2 bar, 2026-12-03, list content | RIGHT | doc 70:27-35 ("owner approved, 2026-12-03"). Note doc 70:5 says nothing in the doc is approved |
| 3.1 Doc 70 s0.1 owner's words, 2026-12-03 | RIGHT | doc 70:16-25 |
| 3.2 Doc 42 approved 2026-11-23, scope frozen | RIGHT | doc 42:3-6; GOALS.md:161 |
| 3.2 "41 of its 75 rows built, 30 planned, by its own table" | WRONG | the order-of-work table (doc 42:700-1172) has 73 status rows: 42 built (40 "built,", 1 "built", H10 "the escapes built"), 30 planned, 3d "written", R7 "counted, not built". No total of 75 stated in doc 42 |
| 3.2 Doc 48 approved 2026-11-25; step 1m of doc 42 | RIGHT | doc 48:3-5; doc 42:780 |
| 3.2 "12 of 25 rows built, by doc 42's table" | RIGHT | doc 42:786-810: 25 M rows, 12 built (M1..M9, M11) and 13 planned. (M20-M26 are not rows in that table.) |
| 3.2 Log is 48_build_log.md | RIGHT | file exists, head says so |
| 3.2 Rewrite under way [owner 2026-12-02], trial 62 (c210), switch off, gate not passed | RIGHT | doc 64:39-43, :81 |
| 3.2 No plan approved; proposals docs 67 to 70 | RIGHT | docs 67-70 headers ("Nothing in it is approved") |
| 3.2 Doc 39 approved 2026-11-22, never built | RIGHT | doc 39:8; GOALS.md:162; doc 42:100 and row 4f "planned" (a slice is planned, not built) |
| 3.2 Not settled: doc 42 rows go on while rewrite planned (doc 70 decision 7) | CLOSE | doc 70:534 decision 7 asks whether feature work on the working line pauses while kinds are moved, not while the rewrite is planned |
| 3.3 Eight decisions, doc 70 s9; "tree, switches, moving the handlers, and five more" | RIGHT | doc 70:514-535 |
| 3.3 Nine, eleven, eight questions in docs 67 s18, 68 s9, 69 s10 | RIGHT | doc 67:1819 (9 items), doc 68:1010 (11 rows), doc 69:1039 (rows 1,2,2a,3 to 7 = 8) |
| 3.3 Doc 43 written, not yet read by owner | RIGHT | doc 42:726 |
| 3.3 Doc 35 draft with questions; main only | RIGHT | (main) 35_play_first.md:3-5 |
| 3.3 Doc 44 "none of this will be built until later" [owner 2026-11-24] | RIGHT | (main) 44_phone_play.md:5-6. Recorded only there |

## Section 4

| Row | Verdict | Evidence |
|---|---|---|
| Docs 42, 48, 48_build_log | RIGHT | exist |
| Doc 70 s3.1 / S01; 3.7 / S02; 3.3 / S03; 3.4-3.6 / S06; 3.8 / S05; 3.9 / S04 | RIGHT | doc 70 headings :206,:306,:249,:272-291,:326,:346; S-file titles match |
| Several players: doc 45 s2, S07 | RIGHT | S07 title "what assumes one player" |
| Model calls: S10, doc 36 | RIGHT | S10 "every call to the language model" |
| Tests row: doc 27, S06, S08 | RIGHT | S08 "History, switches and tests" (doc 70:55) |
| "Surveys S01 to S10 are in docs/design/70_engine_map/ ... describe trial branch on 2026-12-03" | RIGHT | ten S files; S08:15 HEAD 7a91655 dated 2026-12-03 (the folder also holds FC_A.md, FC_B.md) |
| Docs 20, 27 "both built"; 38 built; 34 built; 43 proposal | RIGHT | see section 5 |
| docs/measure/ (332 files); docs/play/ blind plays | RIGHT | 332 files by find; docs/play holds blind play journals |

## Section 5 (every row)

W = on play/faults (git cat-file) and branch; T = branch only; M = main only.

| Doc | File / tree | What it is | State | Note | Verdict and evidence |
|---|---|---|---|---|---|
| 01 | W ok | ok | report | recs went to doc 14 | RIGHT. doc 14:4 turns docs 01/02/05 into features; GOALS.md:202 |
| 02 | W ok | ok | part built | built outside fights, not in fights | RIGHT. doc 02:3 "a proposal"; doc 14 builds outside fights; doc 43 is the fights plan |
| 03 | W ok | ok | built | f559, f569 | RIGHT. f559 b2b2e03 fixes both bugs; f569 3ca6703 "doc 03's related finding" |
| 04 | W ok | ok | built | f558 | RIGHT. 01dc618 |
| 05 | W ok | ok | part built | steps 1,2,6 built; 3 and 4 never planned | CLOSE. built: f589 (1), f592 (2), f640 (6); but steps 5 and 7 are also unbuilt (doc 14:298, doc 20:560); 3 and 4 "wait for a plan never written" (doc 41:90). Say "3, 4, 5 and 7 not built" |
| 06 | W ok | ok | superseded | in part by 17; 45 reopens it | RIGHT. doc 06:3; doc 45:627-641 |
| 07 | W ok | ok | report | | RIGHT |
| 08 | W ok | ok | superseded | in part by 17 and 45; first milestone built | RIGHT. GOALS.md:157, doc 45:34, :854 (M0 built in 14 features) |
| 09 | W ok | ok | part built | A done and measured; B and C open | CLOSE. A2 "did not hold" (doc 09:72-73), A5 and A4 not shown measured; B is not all open: B3 f793 built behind switch (doc 36), B4/A6 built then closed as failed (doc 28:423), B1 facts half is doc 40 step 0 (f806) |
| 09a | W ok | ok | built | f583 | RIGHT. 8a18b76; doc 09a:9 approved 2026-11-11 |
| 10 | W ok | ok | unclear | named in old roadmap; no approval, no build found | CLOSE. ROADMAP.md:3,21,31 order doc 10 step 1 in "agreed with the owner 2026-11-10"; no build found (no tools/persona code) |
| 11 | W ok | ok | unclear | same | CLOSE. same (ROADMAP.md:21,32). No build: only engine/data_check.py:1355 mentions the "planned Send logs" |
| 12 | W ok | ok | report | | RIGHT |
| 13 | W ok | ok | built | under doc 20's numbers, f628 to f641 | CLOSE. doc 13 numbered f578-f592; f578-f581 were built under their own numbers, f582/f583 became f589/f590 (doc 14:12), the rest f628-f641 (doc 20:8). f639 is named only inside f640's subject |
| 14 | W ok | ok | built | f589 to f603; "nothing built" line stale | RIGHT. doc 14:3 "nothing built"; all f589-f603 have commits |
| 15 | W ok | ok | report | | RIGHT |
| 16 | W ok | ok | built | f598 | RIGHT. 54cefbf |
| 17 | W ok | ok | superseded | in part by 45; first milestone built | RIGHT. doc 17:1-2 revised by doc 45; doc 45:854 |
| 18 | W ok | ok | built | f615 to f622; part D became doc 19 | RIGHT. all eight have commits; doc 19:4 |
| 19 | W ok | ok | part built | f623-f627 built, called by nothing; "leave it for now" [owner 2026-11-14] | RIGHT. doc 19:9-10, :665; GOALS.md:183 (the owner's words: "We will leave it for now") |
| 20 | W ok | ok | built | f628 to f641 | RIGHT. doc 20:8 ("all fourteen"); 13 of 14 subjects found, f639 inside f640 |
| 21 | W ok | ok | part built | A to D and F built; E to doc 40; G, H waiting | RIGHT. doc 21:3, doc 40:99; 67 of 68 features f642-f709 exist; G/H: doc 21:523, :616 |
| 22 | W ok | ok | built | f710 | RIGHT |
| 23 | W ok | ok | built | f711 | RIGHT |
| 24, 24b, 24c | W ok (3 files) | ok | built | f712 | RIGHT. a2eeb9d, 55a437b |
| 25 | W ok | ok | built | f713 to f716 | RIGHT. f713 1476860, f714 c4b6b51, f715-716 ad6f7e0 |
| 26 | W ok | ok | report | 1-5 became doc 27; 6-10 no plan | CLOSE. 1-5 became doc 27 (doc 27:3). "6 to 10 have no plan": NOT CHECKABLE (an absence; no document found that plans them, none found that says so) |
| 27 | W ok | ok | built | f717-f722; "nothing below is built" stale | RIGHT. doc 27:4 |
| 28 | W ok | ok | part built | f723-f729; A6 closed as failed; combat replaced by doc 43 | RIGHT. doc 28:423; doc 43:3-4 |
| 29, 30, 31 | M (files exist in main; ignored by .gitignore:59,61,63) | "One reader plan; engaging talk; no with yes" ok | unclear | not read for this page | WRONG on state. (main) doc 29:3 "proposed, waiting on the owner" (and doc 41:138 says mark doc 29 superseded; doc 39 replaced it); doc 30:1-3 "a thinking paper ... builds nothing"; doc 31:3 "Proposed; nothing is built until the owner approves". So 29 superseded, 30 and 31 proposal. The "ignore rule" is right |
| 32 | W ok | ok | report | 584 findings | RIGHT. doc 32:12 |
| 33 | W ok | ok | part built | phases 1,2,3,6 built; rest not approved, rests on replaced plans | RIGHT. doc 33:138,182,236,339; doc 41:50,63 |
| 34 | W ok | ok | built | f768 to f774 | RIGHT. all seven commits |
| 35 | M (not ignored, untracked) | ok | proposal | draft of 2026-11-21; nothing applied | CLOSE. (main) doc 35:3-4 draft of 21 Nov, nothing applied: right; but doc 42:3-4 says doc 42 "replaces doc 35 ... never approved", so superseded fits the definitions better |
| 36 | W ok | ok | part built | one of three; switch off | RIGHT. f793 built (d95c4ed); f794/f795 no commit; doc 36:38 switch ships empty |
| 37 | W ok | ok | part built | three of six; f798 never built | RIGHT (incomplete). f796, f797, f799 built; f798, f800, f801 have no commit (f800 moved to doc 40 step 3, doc 40:150); doc 42:34 confirms f798 |
| 38 | W ok | ok | built | f802-f806 | RIGHT |
| 39 | W ok | ok | approved, unbuilt | approved 2026-11-22 | RIGHT. doc 39:8; doc 42:100 ("nothing of doc 39 is built"), row 4f planned |
| 40 | W ok | ok | part built | step 0 built (f806); 1-6 not recorded | RIGHT. doc 40:116-122; 4b, 4c planned in doc 42 |
| 41 | W ok | ok | report | quote | RIGHT. doc 41:176 |
| 42 | W ok | ok | in force | approved 2026-11-23; frozen | RIGHT |
| 42 gate | M ok | ok | report | written 2026-11-24 | RIGHT. (main) 42_phase1_gate.md:3 |
| 43 | W ok | ok | proposal | not yet read by owner | RIGHT. doc 43:3; doc 42:726 |
| 44 | M ok | ok | proposal | planning only; "until later" | RIGHT. (main) 44_phone_play.md:3-5 |
| 44a | T ok | ok | part built | "built through c140" | RIGHT. doc 44a:7; tests c137-c140 exist |
| 45 | W ok | ok | in force | eight rules bind; staged work unbuilt | RIGHT. doc 45:96-98; GOALS.md:156; doc 45:970 |
| 46 | W ok | ok | report | rows owner approved are doc 42's H rows | RIGHT. doc 46:3-5; H rows in doc 42:767 |
| 47 | W ok | ok | report | doc 48 followed it | RIGHT. doc 48:5 |
| 48 | W ok | ok | in force | approved 2026-11-25 | RIGHT. doc 48:3; GOALS.md:151 |
| 48 log | W ok | ok | report | | RIGHT |
| 49 | T ok | ok | part built | tests for 5 of 12 groups | RIGHT. c113-c124: tests exist for c114, c118, c119, c121, c122 only |
| 50 | T ok | ok | built, off | c125 | RIGHT. observation_*_c125 tests; doc 50:3. "off" not independently confirmed |
| 51 | T ok | ok | part built | first steps (c125); off | RIGHT (switch not independently confirmed) |
| 52 | T ok | ok | proposal | c127 not found | RIGHT. no *_c127_test; doc 64:848 "build status unconfirmed for c127" |
| 53 | T ok | ok | proposal | | RIGHT. doc 53:3 |
| 54 | T ok | ok | proposal | review file | RIGHT. doc 54:3; 54_game_master_build_review.md exists |
| 55 | T ok | ok | proposal | "Not built as designed" (doc 64) | RIGHT. doc 55:3; doc 64:445-447 (a line for 55 and 56 together) |
| 56 | T ok | ok | proposal | same | RIGHT |
| 57 | T ok | ok | part built | c155 to c164, most off | RIGHT. tests c155-c164 exist; doc 57:5 "opt-in" |
| 58 | T ok | ok | part built | first increment, c165-c169 | RIGHT. doc 58:106-131; tests c165-c169 |
| 59 | T ok | ok | part built | c175 to c193 in part | RIGHT. tests exist for many of c175-c193 (not each number) |
| 60 | T ok | ok | part built | c198, c199, off; review file | CLOSE. tests c198/c199 exist and config.py:7 flag defaults off, but doc 64:848 says build status unconfirmed for c198; doc 60:3 is "Build proposal" |
| 61 | T ok | ok | part built | c208, c209, off; failed live 0 of 109; doc not updated | RIGHT. doc 64:332, :454; config.py:2 pilot env flag |
| 62, 62a | M ok | ok | proposal | written 2026-12-01; trial 62 built from it | CLOSE. (main) 62:3 "Revised 2026-12-01" after a first draft (earlier); 62a dated 2026-12-01. "Written 2026-12-01" is the revision date |
| 63 | T ok | ok | in force | a requirement; nothing built | CLOSE. doc 63:3 "A requirement for the new engine ... not a build plan"; "in force" is defined as approved-and-being-built or a standing rule, which this is not strictly |
| 64 | T ok | ok | report | 2026-12-02 | RIGHT |
| 65 | T ok | ok | report | recommendation moved into doc 67 | RIGHT. doc 67:1851 cites doc 65 |
| 66 | T ok | ok | proposal | | RIGHT. doc 66:5 |
| 66a | T ok | ok | superseded | by doc 68, itself a proposal | RIGHT. doc 66a:5 "if the owner approves that one" |
| 67 | T ok | ok | proposal | | RIGHT |
| 68 | T ok | ok | proposal | | RIGHT |
| 69 | T ok | ok | proposal | | RIGHT |
| 70 | T ok | ok | proposal | eight decisions | RIGHT. doc 70:5, :514 |
| README | W ok | ok | report | "Stale: there are 75" | CLOSE. README lists 01-11 (+ROADMAP, review): right. 75 = the .md files in docs/design on this branch excluding 00_start_here.md; with the 8 main-only files there are 83 |
| ROADMAP | W ok | ok | part built | "Stale: stops at doc 20 (docs 41 and 64 say so)" | CLOSE. doc 41:51 says it stops at doc 20; doc 64:856 says it "lists as future what is built", not that it stops at 20. ROADMAP.md:25 was amended on 2026-11-24 |
| meravia_review | W ok | ok | report | doc 01 corrects parts | RIGHT. README line; doc 01:8 |

## Section 6

| Claim | Verdict | Evidence |
|---|---|---|
| ROADMAP and README stale | RIGHT | doc 64:856 |
| Docs 14, 27 and 33 carry an opening "nothing built" line above their "as built" sections | CLOSE | doc 14:3, doc 27:4, doc 33:6 have the line; docs 27 (:167,:231,:374) and 33 (:138,:182,:339) have "as built" sections; doc 14 has none (the only "built" mention is :171) |
| Line numbers and counts older than a week: search again | NOT CHECKABLE | advice |
| Docs 68 and 69 lean on code the working line lacks (doc 70 s1.2) | RIGHT | doc 70:118-135 |
| Unbuilt phases of doc 33 rest on replaced plans (doc 41) | RIGHT | doc 41:50,63 |
| A "built" in a Codex doc without its switch | NOT CHECKABLE | advice |
| This page, if s7 not in force | NOT CHECKABLE | statement of intent |

## WRONG and CLOSE: what the page should say

WRONG
1. Section 2: "Features up to f868" -> "up to f867 committed (f868 is uncommitted in the main checkout)".
2. Section 2: "nine design documents ... in no branch" -> eight files (29, 30, 31, 35, 42 gate, 44, 62, 62a).
3. Section 3.2: "41 of its 75 rows built, 30 planned" -> 73 status rows: 42 built, 30 planned, 1 written (3d), 1 counted-not-built (R7).
4. Section 5 rows 29/30/31: state "unclear, not read" -> doc 29 superseded (by doc 39; doc 41:138), docs 30 and 31 proposal.

CLOSE
- S1 "RTX 3060 is the least card" -> also RX 7600 XT 16 GB (GOALS.md:218).
- S2 trial has docs 49 to 70 -> except 62 and 62a. main is diverged (8 ahead, 126 behind), not only behind.
- S3.2 decision 7 is about pausing feature work on the working line while kinds are moved.
- Rows 05 (steps 3, 4, 5, 7 unbuilt), 09 (B partly built: B3 f793 off, B4 built then closed, B1 facts half doc 40 step 0), 10 and 11 (roadmap orders them; "no approval" is arguable), 13 (also f578-f581, f589-f590), 26 (6 to 10 claim not checkable), 35 (doc 42 says it replaces doc 35), 60 (doc 64 says c198 build unconfirmed), 62 (revised, not written, 2026-12-01), 63 ("in force" fits the definition loosely), README ("75" excludes the 8 main-only files), ROADMAP (doc 64 does not say it stops at doc 20), S6 doc 14 (has no "as built" section).

## Owner rules and decisions: where recorded

| Rule on the page | Recorded at |
|---|---|
| Decisions may be challenged (2026-11-24) | CLAUDE.md:9 |
| Eight rules, 2026-11-24 | GOALS.md:156; doc 45:96-98 |
| Several steps one at a time, 2026-12-01 | doc 63:3 only (not GOALS.md) |
| Doc 70 bar and owner's words, 2026-12-03 | doc 70:16-35 only (a first draft; not GOALS.md) |
| Rewrite under way, 2026-12-02 | doc 64:39, :81 |
| Codex branches are a sandbox, 2026-11-30 | doc 64:659, doc 70:135; not in GOALS.md, CLAUDE.md or AGENTS.md (doc 64 appendix E_handoff_check.md:54 says the same) |
| Doc 42 approved 2026-11-23 | GOALS.md:161 |
| Doc 48 approved 2026-11-25 | GOALS.md:151; doc 48:3 |
| Doc 39 approved 2026-11-22 | GOALS.md:162; doc 39:8 |
| "Leave it for now", 2026-11-14 | GOALS.md:183; doc 19:10 |

NOT RECORDED IN THE REPO (committed files, any branch): the doc 44 quote "None of this will be built until later" [owner, 2026-11-24]. It stands only in the untracked main-checkout file docs/design/44_phone_play.md:5-6, and in no GOALS.md row, doc 45 or doc 64 (grep found none).
